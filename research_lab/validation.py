"""Independent real-data validation on bundled Wine and Iris benchmarks."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from sklearn.datasets import load_iris, load_wine
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, f1_score, log_loss
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from research_lab.experiments import SEEDS
from research_lab.report import summarize

DATASETS = {"wine": load_wine, "iris": load_iris}


def dataset_receipt(x, y):
    return {"rows": len(x), "features": x.shape[1], "class_counts": np.bincount(y).tolist(),
            "sha256": hashlib.sha256(np.asarray(x, dtype="<f8").tobytes() +
                                     np.asarray(y, dtype="<i8").tobytes()).hexdigest()}


def test_conditions(x_train, x_test, seed):
    rng = np.random.default_rng(seed)
    missing = x_test.copy()
    missing[rng.random(x_test.shape) < .2] = np.nan
    shifted = x_test.copy()
    shifted[:, :2] += np.std(x_train[:, :2], axis=0)
    return {"clean": x_test.copy(), "missing20": missing, "shift2": shifted}


def trial(name, seed):
    x, y = DATASETS[name](return_X_y=True)
    train, test = train_test_split(np.arange(len(y)), test_size=.30, random_state=seed, stratify=y)
    models = {
        "prior": make_pipeline(SimpleImputer(strategy="median"), DummyClassifier(strategy="prior")),
        "logistic": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                                  LogisticRegression(max_iter=1000)),
        "forest": make_pipeline(SimpleImputer(strategy="median"),
                                RandomForestClassifier(n_estimators=100, min_samples_leaf=2,
                                                       n_jobs=1, random_state=seed)),
    }
    groups = test_conditions(x[train], x[test], seed)
    result = {}
    for label, model in models.items():
        model.fit(x[train], y[train])
        for condition, xt in groups.items():
            p = model.predict_proba(xt)
            pred = model.classes_[np.argmax(p, axis=1)]
            result[label+"_"+condition] = {
                "macro_f1": float(f1_score(y[test], pred, average="macro", zero_division=0)),
                "balanced_accuracy": float(balanced_accuracy_score(y[test], pred)),
                "log_loss": float(log_loss(y[test], p, labels=model.classes_)),
            }
    return result


def evidence(seeds=SEEDS):
    studies = {name: [{"seed": s, "measurements": trial(name, s)} for s in seeds] for name in DATASETS}
    return {"schema_version": 2, "seeds": list(seeds), "trials": studies,
            "summary": summarize(studies),
            "datasets": {name: dataset_receipt(*loader(return_X_y=True)) for name, loader in DATASETS.items()}}


def render(e):
    lines = ["# Independent real-data validation", "",
             "Means ± sample SD across repeated stratified splits; overlapping test sets are not independent.",
             "Clean observations are real; missingness and shifts are artificial stress tests.", "",
             "| Dataset | Rows | Features | Class counts |", "|---|---:|---:|---|"]
    for name, meta in sorted(e["datasets"].items()):
        lines.append(f"| {name} | {meta['rows']} | {meta['features']} | {meta['class_counts']} |")
    for name, conditions in sorted(e["summary"].items()):
        lines += ["", f"## {name.title()}", "", "| Model / condition | Macro F1 | Balanced accuracy | Log loss |",
                  "|---|---:|---:|---:|"]
        for model, metrics in sorted(conditions.items()):
            cells = [f"{metrics[m]['mean']:.3f} ± {metrics[m]['sd']:.3f}"
                     for m in ("macro_f1", "balanced_accuracy", "log_loss")]
            lines.append("| "+model+" | "+" | ".join(cells)+" |")
    return "\n".join(lines)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results/validation"))
    args = parser.parse_args()
    result = evidence()
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output/"evidence.json").write_text(json.dumps(result, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    (args.output/"README.md").write_text(render(result), encoding="utf-8")
    print(f"Generated {len(result['trials'])} benchmarks × {len(result['seeds'])} seeds")


if __name__ == "__main__":
    main()
