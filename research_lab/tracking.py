"""Local append-only SQLite experiment registry; no server or credentials."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sqlite3

from research_lab.report import summarize


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def validate(e):
    if e.get("schema_version") != 2 or not e.get("seeds") or not e.get("trials"):
        raise ValueError("Unsupported or empty evidence schema")
    if len(set(e["seeds"])) != len(e["seeds"]):
        raise ValueError("Duplicate seeds")
    for name, rows in e["trials"].items():
        if [row["seed"] for row in rows] != e["seeds"]:
            raise ValueError(f"Seed order mismatch: {name}")
        def flatten(m):
            return {(condition, metric): value for condition, data in m.items()
                    for metric, value in (data.items() if isinstance(data, dict) else [("", data)])}
        keys = set(flatten(rows[0]["measurements"]))
        for row in rows:
            values = flatten(row["measurements"])
            if set(values) != keys or not all(isinstance(v, (int, float)) and math.isfinite(v)
                                               for v in values.values()):
                raise ValueError(f"Invalid metric schema or non-finite measurement: {name}")
    if summarize(e["trials"]) != e["summary"]:
        raise ValueError("Summary does not match trial measurements")
    return e


def load_bundle(core, validation, environment=None):
    packages = {}
    for label, path in (("core", core), ("validation", validation)):
        packages[label] = validate(json.loads(Path(path).read_text(encoding="utf-8")))
    if packages["core"]["seeds"] != packages["validation"]["seeds"]:
        raise ValueError("Core and validation seeds differ")
    if packages["core"]["trials"].keys() & packages["validation"]["trials"].keys():
        raise ValueError("Study names overlap")
    packages["environment"] = json.loads(Path(environment).read_text(encoding="utf-8")) if environment else {}
    return packages


def digest(bundle):
    return hashlib.sha256(canonical(bundle).encode("utf-8")).hexdigest()


def connect(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute("""CREATE TABLE IF NOT EXISTS runs (
               run_id TEXT PRIMARY KEY, recorded_at TEXT NOT NULL,
               label TEXT NOT NULL, evidence TEXT NOT NULL)""")
    return db


def register(path, bundle, label):
    run_id = digest(bundle)
    with connect(path) as db:
        db.execute("INSERT OR IGNORE INTO runs VALUES (?, ?, ?, ?)",
                   (run_id, datetime.now(timezone.utc).isoformat(), label, canonical(bundle)))
    return run_id


def history(path):
    with connect(path) as db:
        rows = db.execute("SELECT run_id, recorded_at, label, evidence FROM runs ORDER BY recorded_at, run_id").fetchall()
    result = []
    for run_id, recorded_at, label, data in rows:
        bundle = json.loads(data)
        if digest(bundle) != run_id:
            raise ValueError(f"Stored evidence hash mismatch: {run_id}")
        result.append({"id": run_id, "recorded_at": recorded_at, "label": label, "bundle": bundle})
    return result


def comparable(metric):
    return "_us_batch" not in metric and metric != "serialized_bytes"


def compare(old, new):
    result = []
    for section in ("core", "validation"):
        a, b = old[section], new[section]
        if a["seeds"] != b["seeds"] or a.get("datasets") != b.get("datasets"):
            raise ValueError("Different seeds or dataset receipts; not directly comparable")
        if a["summary"].keys() != b["summary"].keys():
            raise ValueError("Study schemas differ")
        for study, conditions in a["summary"].items():
            if conditions.keys() != b["summary"][study].keys():
                raise ValueError("Condition schemas differ")
            for condition, metrics in conditions.items():
                if metrics.keys() != b["summary"][study][condition].keys():
                    raise ValueError("Metric schemas differ")
                for metric, old_value in metrics.items():
                    v = b["summary"][study][condition][metric]["mean"]
                    result.append({"study": study, "condition": condition, "metric": metric,
                                   "reference": old_value["mean"], "candidate": v,
                                   "delta": round(v-old_value["mean"], 8), "portable": comparable(metric)})
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", type=Path, default=Path(".lab/runs.sqlite3"))
    sub = p.add_subparsers(dest="command", required=True)
    imp = sub.add_parser("import")
    imp.add_argument("--core", type=Path, default=Path("results/evidence.json"))
    imp.add_argument("--validation", type=Path, default=Path("results/validation/evidence.json"))
    imp.add_argument("--environment", type=Path, default=Path("results/environment.json"))
    imp.add_argument("--label", default="Local run")
    sub.add_parser("list")
    cmp = sub.add_parser("compare")
    cmp.add_argument("reference")
    cmp.add_argument("candidate")
    args = p.parse_args()
    if args.command == "import":
        print(register(args.db, load_bundle(args.core, args.validation, args.environment), args.label))
    else:
        runs = history(args.db)
        if args.command == "list":
            for r in runs:
                print(r["id"], r["recorded_at"], r["label"])
        else:
            by_id = {r["id"]: r["bundle"] for r in runs}
            print(json.dumps(compare(by_id[args.reference], by_id[args.candidate]), indent=2))


if __name__ == "__main__":
    main()
