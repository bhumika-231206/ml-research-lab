# Offline dashboard and experiment registry

The dashboard is a local research tool, not a portfolio or hosted site. It reads the
embedded, verified evidence payload only and has no external scripts, telemetry or API calls.

## Quick start

1. Clone the repository and install `requirements.txt` in Python 3.12.
2. Open `dashboard/index.html` locally to explore the committed reference without running anything.
3. Run `python -m research_lab.pipeline` to execute all 130 trials with one-thread CPU settings,
   verify summary agreement and dataset fingerprints, store the reference and candidate in
   SQLite, and produce `generated-dashboard/index.html`.
4. Open that generated file to compare runs, select a study and metric, inspect seed results,
   and export the filtered raw data as CSV.

The frozen snapshot is not overwritten. Candidate results live under ignored `generated/`.
The ignored `.lab/runs.sqlite3` database is local; GitHub CI uses an ephemeral registry and
does not persist new commits or artifacts. To persist your own history, keep this file locally.

## Registry commands

```sh
python -m research_lab.tracking import --label "Committed reference"
python -m research_lab.tracking import --core generated/evidence.json --validation generated/validation/evidence.json --environment generated/environment.json --label "Local reproduction"
python -m research_lab.tracking list
python -m research_lab.tracking compare REFERENCE_FULL_SHA CANDIDATE_FULL_SHA
python -m research_lab.dashboard --db .lab/runs.sqlite3 --output generated-dashboard/index.html
```

Import validates schemas, finite measurements, seed order and summaries. Canonical JSON
including environment metadata is content-addressed by SHA-256; identical imports are
idempotent and the first label is retained. History verifies hashes when loaded. This is
an integrity check, not a cryptographic signature or authenticated audit trail. Different
seed sets or dataset fingerprints cannot be compared by the CLI. Dashboard comparison
blocks differing seeds or dataset receipts. Timing and serialized size are marked
nonportable because they depend on the runtime. SQLite is a lightweight substitute for MLflow;
no hosted database or service is needed.
