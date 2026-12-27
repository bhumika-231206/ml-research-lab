"""Run, validate, register and render all research evidence with one command."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

from research_lab.dashboard import build
from research_lab.tracking import compare, history, load_bundle, register
from research_lab.verify import verify


def execute(output, db, dashboard):
    output = Path(output)
    # Prevent accidental overwrites of frozen evidence.
    if output.resolve() == Path("results").resolve() or Path("results").resolve() in output.resolve().parents:
        raise ValueError("Use a separate output directory, not frozen results")
    env = dict(os.environ)
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        env[key] = "1"
    for module, target in (("research_lab.report", output), ("research_lab.validation", output/"validation")):
        subprocess.run([sys.executable, "-m", module, "--output", str(target)], check=True, env=env)
    ref = load_bundle("results/evidence.json", "results/validation/evidence.json", "results/environment.json")
    candidate = load_bundle(output/"evidence.json", output/"validation/evidence.json", output/"environment.json")
    for section in ("core", "validation"):
        if ref[section].get("datasets") != candidate[section].get("datasets"):
            raise ValueError("Dataset fingerprint changed")
        verify(ref[section], candidate[section])
    changes = compare(ref, candidate)
    ref_id = register(db, ref, "Committed reference")
    candidate_id = register(db, candidate, "Verified reproduction")
    runs = history(db)
    dashboard = Path(dashboard)
    if dashboard.resolve() == Path("dashboard/index.html").resolve():
        raise ValueError("Use a generated dashboard path; do not overwrite the committed reference")
    dashboard.parent.mkdir(parents=True, exist_ok=True)
    dashboard.write_text(build(Path("dashboard/template.html").read_text(encoding="utf-8"), runs), encoding="utf-8")
    print(f"Verified {len(candidate['core']['trials']) + len(candidate['validation']['trials'])} studies; "
          f"{len(changes)} metric comparisons; {len(runs)} unique stored runs")
    print(f"Reference: {ref_id}\nCandidate: {candidate_id}\nDashboard: {dashboard}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("generated"))
    parser.add_argument("--db", type=Path, default=Path(".lab/runs.sqlite3"))
    parser.add_argument("--dashboard", type=Path, default=Path("generated-dashboard/index.html"))
    args = parser.parse_args()
    execute(args.output, args.db, args.dashboard)
