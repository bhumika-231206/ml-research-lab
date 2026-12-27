"""Reproducible evaluation studies. No network calls, external datasets or secrets."""
from __future__ import annotations

import numpy as np
from scipy.special import expit
from scipy.stats import ks_2samp
from sklearn.compose import ColumnTransformer
from sklearn.datasets import load_digits
from sklearn.ensemble import RandomForestClassifier
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, brier_score_loss, log_loss, roc_auc_score
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEEDS = (11, 23, 37, 41, 53, 67, 79, 83, 97, 101)


def metrics(y, p):
    """Evaluate probabilities, with a fixed 0.5 decision threshold."""
    p = np.asarray(p)
    return {
        "accuracy": float(accuracy_score(y, p >= 0.5)),
        "auroc": float(roc_auc_score(y, p)),
        "brier": float(brier_score_loss(y, p)),
        "log_loss": float(log_loss(y, np.clip(p, 1e-12, 1 - 1e-12))),
    }


def group_data(seed, groups=160, rows=12):
    """A latent entity effect drives repeated observations; group ID is an identifier."""
    rng = np.random.default_rng(seed)
    group = np.repeat(np.arange(groups), rows)
    latent = rng.normal(0, 2.5, groups)
    signal = rng.normal(size=len(group))
    y = rng.binomial(1, expit(0.55 * signal + latent[group]))
    return np.column_stack([signal, group]), y, group


def group_splits(y, group, seed):
    indices = np.arange(len(y))
    row = train_test_split(indices, test_size=0.25, random_state=seed, stratify=y)
    held = next(GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=seed).split(
        indices, y, group))
    return {"row": row, "group": held}


def leakage_trial(seed):
    x, y, group = group_data(seed)
    result = {}
    for split, (train, test) in group_splits(y, group, seed).items():
        result[f"{split}_overlap"] = int(len(set(group[train]) & set(group[test])))
        for name, columns in (
            ("signal", [("signal", StandardScaler(), [0])]),
            ("identifier", [("signal", StandardScaler(), [0]),
                            ("group", OneHotEncoder(handle_unknown="ignore"), [1])]),
        ):
            model = make_pipeline(ColumnTransformer(columns),
                                  LogisticRegression(C=10, max_iter=1000))
            model.fit(x[train], y[train])
            result[f"{split}_{name}"] = metrics(y[test], model.predict_proba(x[test])[:, 1])
    return result


def calibration_splits(y, seed):
    index = np.arange(len(y))
    train, remainder = train_test_split(index, test_size=0.40, random_state=seed, stratify=y)
    cal, test = train_test_split(remainder, test_size=0.50, random_state=seed, stratify=y[remainder])
    return train, cal, test


def calibration_trial(seed):
    """Classify digits 0–4 versus 5–9; fit calibrators only on a held-out partition."""
    x, digits = load_digits(return_X_y=True)
    y = (digits >= 5).astype(int)
    train, cal, test = calibration_splits(y, seed)
    model = RandomForestClassifier(n_estimators=100, min_samples_leaf=2, random_state=seed, n_jobs=1)
    model.fit(x[train], y[train])
    pc = model.predict_proba(x[cal])[:, 1]
    pt = model.predict_proba(x[test])[:, 1]
    # Platt-style logistic calibration on the log odds of the original probabilities.
    def logit(p):
        p = np.clip(p, 1e-6, 1 - 1e-6)
        return np.log(p / (1 - p)).reshape(-1, 1)
    sigmoid = LogisticRegression(C=1000, max_iter=1000).fit(logit(pc), y[cal])
    isotonic = IsotonicRegression(out_of_bounds="clip").fit(pc, y[cal])
    predictions = {"raw": pt, "sigmoid": sigmoid.predict_proba(logit(pt))[:, 1],
                   "isotonic": isotonic.predict(pt)}
    return {name: metrics(y[test], p) for name, p in predictions.items()}


def drift_sample(rng, n, shift=0.0, reverse=False):
    """Covariate shift changes nuisance-feature distribution; concept shift reverses signal."""
    x = rng.normal(size=(n, 2))
    x[:, 1] += shift
    log_odds = (-1 if reverse else 1) * 2 * x[:, 0]
    return x, rng.binomial(1, expit(log_odds))


def drift_trial(seed):
    rng = np.random.default_rng(seed)
    x, y = drift_sample(rng, 3000)
    ref, _ = drift_sample(rng, 1500)
    model = make_pipeline(StandardScaler(), LogisticRegression()).fit(x, y)
    result = {}
    for name, shift, reverse in (("reference", 0, False), ("covariate", 2, False),
                                 ("concept", 0, True)):
        test, target = drift_sample(rng, 1500, shift, reverse)
        report = metrics(target, model.predict_proba(test)[:, 1])
        # Bonferroni correction for the two prespecified marginal features.
        p = [float(ks_2samp(ref[:, j], test[:, j]).pvalue) for j in range(2)]
        report["feature_alarm"] = int(min(p) < 0.05 / 2)
        report["min_ks_p"] = min(p)
        result[name] = report
    return result


def run_studies(seeds=SEEDS):
    from research_lab.advanced import ADVANCED_STUDIES

    studies = dict(group_leakage=leakage_trial, calibration=calibration_trial, drift=drift_trial)
    studies.update(ADVANCED_STUDIES)
    return {
        name: [{"seed": seed, "measurements": trial(seed)} for seed in seeds]
        for name, trial in studies.items()
    }
