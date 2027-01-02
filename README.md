# ML Research Lab

**Controlled experiments in machine learning reliability.**  
An AI-assisted, reproducible research-learning repository maintained by Bhumika Gupta.

[![Research reproducibility](https://github.com/bhumika-231206/ml-research-lab/actions/workflows/research.yml/badge.svg)](https://github.com/bhumika-231206/ml-research-lab/actions/workflows/research.yml)

This lab investigates *when* common ML evaluation practices become misleading, using
controlled experiments with held-out data, explicit baselines, fixed seeds, and documented limitations.
It is a learning and reproducibility project, not a published paper or production benchmark.

**11 controlled studies + 2 real-data benchmarks · 130 repeated trials · CPU-only**

![Three foundational experiment panels](results/summary.svg)

## Evidence at a glance

| Study | Result (mean of 10 trials) | Takeaway |
|---|---|---|
| 01 · Group leakage | ID-aware AUROC 0.870 on row split vs 0.593 on held groups | Match split to intended generalization |
| 02 · Probability calibration | Brier 0.0460 raw vs 0.0229 sigmoid on digit classification | Accuracy alone misses probability quality |
| 03 · Distribution shift | Feature alarm 10/10 under nuisance shift, 1/10 under concept shift; concept AUROC 0.137 | Feature monitoring cannot certify label stability |

## Advanced experiments

| Study | Mean result across 10 trials | Interpretation |
|---|---|---|
| 04 · Imbalance | Unweighted F1 0.370 fixed vs 0.445 validation-tuned; tuned SMOTE 0.394 | Resampling is not automatically better |
| 05 · Temporal forecasting | Chronological MAE 2.950 vs persistence 0.970; mixed-time MAE 0.813 | Interpolation is not future forecast evidence |
| 06 · Nested tuning | Outer AUROC 0.779 tuned vs 0.778 default | Tuning adds little in this setting |
| 07 · Subgroup fairness | TPR gap 0.144 → 0.063; FPR gap 0.068 → 0.283 | Improving one fairness criterion can worsen another |
| 08 · Explainability | Joint correlated-feature permutation AUROC drop 0.352 vs individual 0.132 and 0.091 | Feature-level attributions can conceal shared information |
| 09 · Conformal uncertainty | High-noise coverage 80.2% → 90.5%; mean interval width 4.142 → 3.021 | Conditional calibration changes coverage and efficiency |
| 10 · CPU inference | Logistic AUROC 0.955 vs forest 0.996; batch-128 median latency means 167 vs 4,890 µs locally | Speed/accuracy tradeoff; timings depend on hardware |
| 11 · Feature selection | Test AUROC 0.767 all features vs 0.874 validation-selected; oracle 0.892 | Selection can help with high-dimensional noise |

![Eight advanced experiment panels](results/advanced.svg)

[Full results and variability](results/README.md) · [Raw trial evidence](results/evidence.json) · [Long-format CSV](results/trials.csv) · [Within-seed contrasts](results/CONTRASTS.md) · [Advanced protocols](docs/ADVANCED_PROTOCOL.md) ·
[Evaluation protocol](docs/PROTOCOL.md) · [Research roadmap](docs/ROADMAP.md)

The calibration and CPU inference studies use scikit-learn's bundled optical digits data. All other studies use synthetic data by design. No medical, financial or production performance claims are made.
Repeated split results are descriptive and not independent confidence intervals.

## Real-data validation

Two additional independent benchmark datasets (not used in the original 11 studies):
Wine (178 observations, 13 features), Iris (150 observations, 4 features). The original clean measurements are real; missingness and feature shifts are simulated. Ten repeated stratified holdouts, three fixed classifiers, and three conditions per split.

| Benchmark / logistic regression | Clean macro F1 | 20% random missingness | +1 fit SD on first two features |
|---|---:|---:|---:|
| Wine | 0.984 | 0.946 | 0.942 |
| Iris | 0.949 | 0.832 | 0.951 |

[Validation results](results/validation/README.md) · [Dataset provenance and protocol](docs/VALIDATION_PROTOCOL.md)

## Interactive research dashboard

A standalone offline HTML evidence explorer — no account, server, deployment, browser extensions, or paid service required. Download [dashboard/index.html](dashboard/index.html) (use GitHub's raw download) and open the local file in a browser. Filter 13 studies, choose metrics, examine seed-level variation, and export CSV.

A local SQLite registry deduplicates immutable evidence by SHA-256 and supports run comparison. The one-command pipeline below verifies frozen evidence before registering a new run and generating a separate multi-run dashboard.

## Reproduce

Python 3.12, CPU only. No service credentials, paid services or dataset downloads are needed.
From the repository root (Windows: activate the venv with `.venv\Scripts\Activate.ps1`;
macOS/Linux: `source .venv/bin/activate`):

```sh
python -m venv .venv
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m research_lab.pipeline
```

The commands after venv creation assume it is activated. The pipeline creates `generated/`, `.lab/runs.sqlite3`, and `generated-dashboard/index.html`; open the latter locally. See [tracking and dashboard guide](docs/DASHBOARD.md) for importing and comparing evidence. For a fast exploratory run,
use `python -m research_lab.report --quick --output generated` (two seeds; not comparable
to the frozen ten-seed snapshot).

## Structure

- `research_lab/experiments.py` — dataset generators, split protocols, model fitting and metrics
- `research_lab/advanced.py` — eight advanced ML evaluation studies
- `research_lab/report.py` — results tables, CSV, raw evidence and accessible SVG charts
- `research_lab/verify.py` — numerical cross-platform reproduction checks
- `research_lab/validation.py` — independent real-data benchmark validation
- `research_lab/tracking.py` — local content-addressed experiment registry
- `research_lab/pipeline.py` — one-command reproduce, verify, register, render
- `dashboard/` — standalone offline evidence explorer
- `tests/` — leakage, metric, calibration and report regression checks
- `results/` — frozen evidence generated from actual executions
- `docs/` — evaluation protocol, caveats and roadmap

## Automation

GitHub Actions reproduces the entire suite on pushes to main, pull requests, weekly,
and on manual dispatch. The workflow uses standard public GitHub-hosted CPU runners,
read-only permissions and a 12-minute cap. It publishes metrics and preselected contrasts in the run summary,
not automated commits. Timing and serialized sizes are remeasured, not forced into cross-host equality. Dependency update PRs are limited and require review.
No hosting subscription, GPU service, cloud database, or paid API is used.
See the [maintenance guide](docs/MAINTENANCE.md) for independent reproduction and CI troubleshooting.

See [CONTRIBUTING.md](CONTRIBUTING.md) for experiment proposal and review standards.
