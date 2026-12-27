"""Generate a self-contained interactive offline research dashboard."""
import argparse
import json
from pathlib import Path

from research_lab.tracking import canonical, digest, history, load_bundle


def build(template, runs):
    if not runs:
        raise ValueError("At least one run required")
    # Escape script-ending sequences, even if a local run label contains HTML.
    payload = canonical(runs).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    if template.count("__LAB_DATA__") != 1:
        raise ValueError("Dashboard template placeholder missing or duplicated")
    return template.replace("__LAB_DATA__", payload)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", type=Path)
    p.add_argument("--output", type=Path, default=Path("dashboard/index.html"))
    args = p.parse_args()
    bundle = load_bundle("results/evidence.json", "results/validation/evidence.json",
                         "results/environment.json")
    reference = {"id": digest(bundle), "label": "Committed reference", "recorded_at": None, "bundle": bundle}
    runs = [reference]
    if args.db:
        runs += [r for r in history(args.db) if r["id"] != reference["id"]]
    template = Path("dashboard/template.html").read_text(encoding="utf-8")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(build(template, runs), encoding="utf-8")
    print(f"Dashboard generated: {len(runs)} run(s)")


if __name__ == "__main__":
    main()
