"""Eight controlled CPU studies, using the original lab's pinned dependencies."""
from __future__ import annotations

import pickle
from time import perf_counter_ns

import numpy as np
from scipy.special import expit
from sklearn.base import clone
from sklearn.datasets import load_digits, make_classification
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import (accuracy_score, average_precision_score, f1_score,
                             mean_absolute_error, precision_score, recall_score,
                             roc_auc_score)
from sklearn.model_selection import (GridSearchCV, StratifiedKFold, TimeSeriesSplit,
                                     train_test_split)
from sklearn.neighbors import NearestNeighbors
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def partitions(y, seed):
    """Fit/validation/test 60/20/20, stratified and disjoint."""
    tr, rest = train_test_split(np.arange(len(y)), test_size=.4, stratify=y, random_state=seed)
    va, te = train_test_split(rest, test_size=.5, stratify=y[rest], random_state=seed)
    return tr, va, te


def logistic(**kw):
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, **kw))


def smote_train(x, y, seed):
    """One explicit SMOTE-style implementation, balancing a binary training set only."""
    labels, counts = np.unique(y, return_counts=True)
    minority, majority = labels[np.argmin(counts)], labels[np.argmax(counts)]
    a = x[y == minority]
    needed = int(max(counts) - min(counts))
    if needed == 0:
        return x.copy(), y.copy()
    if len(a) < 2:
        raise ValueError("Need at least two minority observations")
    k = min(5, len(a)-1)
    neighbors = NearestNeighbors(n_neighbors=k+1).fit(a).kneighbors(a, return_distance=False)
    rng = np.random.default_rng(seed)
    start = rng.integers(len(a), size=needed)
    other = np.array([rng.choice(neighbors[i][neighbors[i] != i]) for i in start])
    synthetic = a[start] + rng.random((needed, 1)) * (a[other] - a[start])
    return np.vstack([x, synthetic]), np.concatenate([y, np.full(needed, minority)])


def best_threshold(y, p):
    grid = np.linspace(.01, .99, 99)
    return float(max(grid, key=lambda t: (f1_score(y, p >= t, zero_division=0), -abs(t-.5))))


def classification(y, p, t):
    pred = p >= t
    return dict(average_precision=float(average_precision_score(y, p)),
                auroc=float(roc_auc_score(y, p)),
                f1=float(f1_score(y, pred, zero_division=0)),
                precision=float(precision_score(y, pred, zero_division=0)),
                recall=float(recall_score(y, pred, zero_division=0)),
                threshold=float(t))


def imbalance_trial(seed):
    x, y = make_classification(n_samples=2400, n_features=12, n_informative=5,
                               weights=[.95, .05], flip_y=.01, random_state=seed)
    tr, va, te = partitions(y, seed)
    scaler = StandardScaler().fit(x[tr])
    a, b, c = (scaler.transform(x[i]) for i in (tr, va, te))
    sx, sy = smote_train(a, y[tr], seed)
    result = {}
    for name, tx, ty, weight in (("unweighted", a, y[tr], None),
                                 ("class_weight", a, y[tr], "balanced"),
                                 ("smote", sx, sy, None)):
        m = LogisticRegression(class_weight=weight, max_iter=1000).fit(tx, ty)
        pv, pt = m.predict_proba(b)[:, 1], m.predict_proba(c)[:, 1]
        result[name+"_fixed"] = classification(y[te], pt, .5)
        result[name+"_tuned"] = classification(y[te], pt, best_threshold(y[va], pv))
    return result


def temporal_data(seed):
    rng = np.random.default_rng(seed)
    t = np.arange(900)
    # An evolving slope, seasonal component and persistent innovations.
    y = .015*t + .00009*np.maximum(t-450, 0)**2 + 2*np.sin(2*np.pi*t/24)
    y += rng.normal(0, .8, len(t))
    # Forecast y[t] from information available at t-1, including known time.
    idx = np.arange(24, len(t))
    x = np.column_stack([idx, np.sin(2*np.pi*idx/24), np.cos(2*np.pi*idx/24),
                         y[idx-1], y[idx-24]])
    return x, y[idx], idx


def temporal_trial(seed):
    x, y, _ = temporal_data(seed)
    base = make_pipeline(StandardScaler(), Ridge(alpha=10))
    # Different estimands: interpolation on mixed history versus deployment into the future.
    tr, te = train_test_split(np.arange(len(y)), test_size=.25, random_state=seed)
    random_mae = mean_absolute_error(y[te], clone(base).fit(x[tr], y[tr]).predict(x[te]))
    cut = int(.75*len(y))
    # Pre-cutoff rolling validation; all folds strictly chronological.
    candidates = [.1, 1., 10., 100.]
    cv = list(TimeSeriesSplit(n_splits=4, gap=1).split(x[:cut]))
    def score(alpha):
        return np.mean([mean_absolute_error(y[b], make_pipeline(StandardScaler(), Ridge(alpha=alpha))
                        .fit(x[a], y[a]).predict(x[b])) for a, b in cv])
    alpha = min(candidates, key=score)
    model = make_pipeline(StandardScaler(), Ridge(alpha=alpha)).fit(x[:cut], y[:cut])
    return {"random_interpolation": {"mae": float(random_mae)},
            "chronological": {"mae": float(mean_absolute_error(y[cut:], model.predict(x[cut:]))),
                              "rolling_validation_mae": float(score(alpha))},
            "last_observation": {"mae": float(mean_absolute_error(y[cut:], x[cut:, 3]))}}


def tuning_trial(seed):
    x, y = make_classification(n_samples=420, n_features=30, n_informative=5,
                               flip_y=.12, random_state=seed)
    outer = StratifiedKFold(n_splits=4, shuffle=True, random_state=seed)
    grid = {"logisticregression__C": np.logspace(-3, 3, 13).tolist()}
    outer_scores, inner_scores, default_scores, chosen = [], [], [], []
    for i, (tr, te) in enumerate(outer.split(x, y)):
        inner = StratifiedKFold(n_splits=3, shuffle=True, random_state=seed+i+1)
        search = GridSearchCV(logistic(), grid, scoring="roc_auc", cv=inner, n_jobs=1).fit(x[tr], y[tr])
        outer_scores.append(roc_auc_score(y[te], search.predict_proba(x[te])[:, 1]))
        inner_scores.append(search.best_score_)
        chosen.append(np.log10(search.best_params_["logisticregression__C"]))
        default_scores.append(roc_auc_score(y[te], logistic().fit(x[tr], y[tr]).predict_proba(x[te])[:, 1]))
    return {"inner_selected": {"auroc": float(np.mean(inner_scores))},
            "nested_outer": {"auroc": float(np.mean(outer_scores)), "mean_log10_c": float(np.mean(chosen))},
            "default_outer": {"auroc": float(np.mean(default_scores))}}


def subgroup_metrics(y, pred, g):
    tpr = [recall_score(y[g == j], pred[g == j], zero_division=0) for j in (0, 1)]
    fpr = [float(np.mean(pred[(g == j) & (y == 0)])) for j in (0, 1)]
    return {"accuracy": float(accuracy_score(y, pred)), "tpr_gap": float(abs(tpr[0]-tpr[1])),
            "fpr_gap": float(abs(fpr[0]-fpr[1])), "group0_tpr": float(tpr[0]),
            "group1_tpr": float(tpr[1])}


def fairness_trial(seed):
    rng = np.random.default_rng(seed)
    n = 3000
    g = rng.integers(0, 2, n)
    latent = rng.normal(size=n)
    y = rng.binomial(1, expit(2*latent - .5*g))
    # Group 1's signal is noisier; group IDs are not fitted as predictors.
    x = np.column_stack([latent + rng.normal(size=n)*(.3+1.5*g), rng.normal(size=n)])
    tr, va, te = partitions(y, seed)
    model = logistic().fit(x[tr], y[tr])
    pv, pt = model.predict_proba(x[va])[:, 1], model.predict_proba(x[te])[:, 1]
    t = best_threshold(y[va], pv)
    # Prespecified equal opportunity target: pooled validation TPR at global threshold.
    target = recall_score(y[va], pv >= t)
    thresholds = []
    for j in (0, 1):
        mask = (g[va] == j) & (y[va] == 1)
        thresholds.append(min(np.linspace(.01, .99, 99),
                              key=lambda v: (abs(np.mean(pv[mask] >= v)-target), abs(v-t))))
    return {"global_threshold": subgroup_metrics(y[te], pt >= t, g[te]),
            "group_thresholds": subgroup_metrics(y[te], pt >= np.asarray(thresholds)[g[te]], g[te])}


def explain_trial(seed):
    rng = np.random.default_rng(seed)
    z = rng.normal(size=1600)
    x = np.column_stack([z + rng.normal(0, .1, len(z)), z + rng.normal(0, .1, len(z)),
                         rng.normal(size=(len(z), 4))])
    y = rng.binomial(1, expit(2*z))
    tr, te = train_test_split(np.arange(len(y)), test_size=.3, stratify=y, random_state=seed)
    m = RandomForestClassifier(n_estimators=80, min_samples_leaf=8, n_jobs=1,
                               random_state=seed).fit(x[tr], y[tr])
    xt = x[te]
    base = roc_auc_score(y[te], m.predict_proba(xt)[:, 1])
    def importance(cols):
        drops = []
        for _ in range(8):
            perm = rng.permutation(len(xt))
            perturbed = xt.copy()
            perturbed[:, cols] = xt[perm][:, cols]
            drops.append(base-roc_auc_score(y[te], m.predict_proba(perturbed)[:, 1]))
        return float(np.mean(drops))
    scores = [importance([i]) for i in range(x.shape[1])]
    joint = importance([0, 1])
    return {"feature_a": {"auc_drop": scores[0]}, "feature_b": {"auc_drop": scores[1]},
            "joint_signal": {"auc_drop": joint}, "noise_mean": {"auc_drop": float(np.mean(scores[2:]))},
            "individual_ranking": {"a_ranks_above_b": float(scores[0] >= scores[1]),
                                   "signal_in_top_two": float(set(np.argsort(scores)[-2:]) == {0, 1})}}


def conformal_quantile(scores, alpha=.1):
    """Finite-sample split-conformal order statistic; no interpolation."""
    n = len(scores)
    k = int(np.ceil((n+1)*(1-alpha)))
    if k > n:
        raise ValueError("Calibration set too small for finite interval")
    return float(np.partition(np.asarray(scores), k-1)[k-1])


def uncertainty_trial(seed):
    rng = np.random.default_rng(seed)
    x = rng.uniform(-2, 2, (1800, 1))
    g = (x[:, 0] >= 0).astype(int)
    y = np.sin(2*x[:, 0]) + rng.normal(size=len(x))*(.2+1.4*g)
    tr, va, te = partitions(g, seed)
    m = RandomForestRegressor(n_estimators=80, min_samples_leaf=20, n_jobs=1,
                              random_state=seed).fit(x[tr], y[tr])
    residual = abs(y[va]-m.predict(x[va]))
    actual = abs(y[te]-m.predict(x[te]))
    q = conformal_quantile(residual)
    gs = np.array([conformal_quantile(residual[g[va] == j]) for j in (0, 1)])
    def measure(width):
        hit = actual <= width
        return {"coverage": float(np.mean(hit)), "mean_width": float(np.mean(2*width)),
                "low_noise_coverage": float(np.mean(hit[g[te] == 0])),
                "high_noise_coverage": float(np.mean(hit[g[te] == 1]))}
    return {"global": measure(np.full(len(te), q)), "group_conditional": measure(gs[g[te]])}


def inference_trial(seed):
    x, digits = load_digits(return_X_y=True)
    y = (digits >= 5).astype(int)
    tr, te = train_test_split(np.arange(len(y)), test_size=.25, stratify=y, random_state=seed)
    models = {"logistic": logistic(),
              "random_forest": RandomForestClassifier(n_estimators=80, max_depth=8,
                                                     n_jobs=1, random_state=seed)}
    result = {}
    for name, model in models.items():
        m = model.fit(x[tr], y[tr])
        p = m.predict_proba(x[te])[:, 1]
        report = {"auroc": float(roc_auc_score(y[te], p)),
                  "serialized_bytes": float(len(pickle.dumps(m, protocol=5)))}
        for size in (1, 128):
            batch = x[te[:size]]
            for _ in range(5):
                m.predict_proba(batch)
            timings = []
            for _ in range(21):
                start = perf_counter_ns()
                m.predict_proba(batch)
                timings.append((perf_counter_ns()-start)/1000)
            report[f"latency_us_batch{size}"] = float(np.median(timings))
            report[f"p90_us_batch{size}"] = float(np.percentile(timings, 90))
        result[name] = report
    return result


def feature_trial(seed):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(420, 120))
    # Exactly six known signals, other 114 independent noise features.
    y = rng.binomial(1, expit(x[:, :6] @ np.array([1.5, -1.4, 1.2, -.8, .6, -.4])))
    tr, va, te = partitions(y, seed)
    full = logistic().fit(x[tr], y[tr])
    candidates = [4, 6, 12, 24, 60]
    def pipeline(k):
        return make_pipeline(SelectKBest(f_classif, k=k), StandardScaler(), LogisticRegression(max_iter=1000))
    fits = [pipeline(k).fit(x[tr], y[tr]) for k in candidates]
    best = max(range(len(fits)), key=lambda i: roc_auc_score(y[va], fits[i].predict_proba(x[va])[:, 1]))
    selected = fits[best]
    support = set(np.flatnonzero(selected.named_steps["selectkbest"].get_support()))
    truth = set(range(6))
    oracle = logistic().fit(x[tr, :6], y[tr])
    # Stability measured via a second, independent bootstrap of the fit partition.
    boot = rng.choice(tr, len(tr), replace=True)
    other = pipeline(candidates[best]).fit(x[boot], y[boot])
    support2 = set(np.flatnonzero(other.named_steps["selectkbest"].get_support()))
    return {"all_features": {"auroc": float(roc_auc_score(y[te], full.predict_proba(x[te])[:, 1]))},
            "validation_selected": {"auroc": float(roc_auc_score(y[te], selected.predict_proba(x[te])[:, 1])),
                                    "selected_count": float(len(support)), "signal_recall": len(support & truth)/6,
                                    "bootstrap_jaccard": len(support & support2)/len(support | support2)},
            "oracle_signal": {"auroc": float(roc_auc_score(y[te], oracle.predict_proba(x[te, :6])[:, 1]))}}


ADVANCED_STUDIES = {
    "imbalance": imbalance_trial, "temporal": temporal_trial, "nested_tuning": tuning_trial,
    "subgroup_fairness": fairness_trial, "explainability": explain_trial,
    "conformal_uncertainty": uncertainty_trial, "cpu_inference": inference_trial,
    "feature_selection": feature_trial,
}
