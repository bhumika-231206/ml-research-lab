# Independent research maintenance

## Reproduce on your laptop

From the repository root, create a Python 3.12 virtual environment and activate
it (`.venv\Scripts\Activate.ps1` in Windows PowerShell; `source .venv/bin/activate`
on macOS/Linux). Then execute:

```sh
python -m pip install --only-binary=:all: -r requirements.txt
python -m pip check
python -m unittest discover -s tests -v
python -m research_lab.pipeline --output generated --db .lab/runs.sqlite3 --dashboard generated-dashboard/index.html
```

Open the generated dashboard locally. The pipeline verifies the frozen reference
over all 13 studies and 130 trials before importing the candidate into the local
registry. The reference and candidate may have different full SHA-256 identifiers
because runtime metadata and nonportable timings differ; compare using the
verifier rather than expecting matching hashes.

For a clean, disposable registry with exactly two unique runs (reference and
candidate), use a new database path and then run the interactive smoke test:

```sh
python -m research_lab.pipeline --output generated --db .lab/smoke-fresh.sqlite3 --dashboard generated-dashboard/smoke.html
python tests/browser_smoke.py generated-dashboard/smoke.html --chrome google-chrome
```

On systems with Chromium instead, specify `--chrome chromium`; on Windows use
the path to your Chrome executable. A working headless browser is required for the
interactive test, not for numeric evidence verification.

## Maintaining the free workflow

- Open Actions → Research reproducibility → Run workflow to check main manually.
  Scheduled runs also verify the research. The job runs on a public CPU runner
  with a 12-minute timeout and is skipped if the repository is private.
- Inspect the first failed step. If dependency installation fails, check the
  pinned version and wheel availability on Python 3.12. Review Dependabot PRs
  rather than automatically merging them.
- If numerical verification fails, investigate seeds, dependency versions,
  dataset fingerprints, split boundaries, and metric calculations. Do not
  lower tolerances or overwrite the reference simply to get a green result.
- If the dashboard fails, distinguish JavaScript syntax from interactive browser
  failures. Both the committed and generated scripts are syntax-checked, and the
  generated dashboard must pass a real browser smoke test in CI.
- Keep new experiments on separate branches. Declare protocol, data provenance,
  and comparison metrics before running; document caveats and preserve past results.
- Never upload local registry databases, private data or secrets. Generated folders
  are ignored and no paid service is required.

See [dashboard guide](DASHBOARD.md), [protocol](PROTOCOL.md), and
[validation protocol](VALIDATION_PROTOCOL.md) for details.
