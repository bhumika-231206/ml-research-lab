# ML Research Lab

**Controlled experiments in machine learning reliability.**  
An AI-assisted, reproducible research-learning repository maintained by Bhumika Gupta.

[![Research reproducibility](https://github.com/bhumika-231206/ml-research-lab/actions/workflows/research.yml/badge.svg)](https://github.com/bhumika-231206/ml-research-lab/actions/workflows/research.yml)

This lab investigates *when* common ML evaluation practices become misleading, using
controlled experiments with held-out data, explicit baselines, fixed seeds, and documented limitations.
It is a learning and reproducibility project, not a published paper or production benchmark.

![Three experiment panels with mean AUROC and Brier loss](results/summary.svg)

## Evidence at a glance

| Study | Result (mean of 10 trials) | Takeaway |
|---|---|---|
| 01 · Group leakage | ID-aware AUROC 0.870 on row split vs 0.593 on held groups | Match split to intended generalization |
| 02 · Probability calibration | Brier 0.0460 raw vs 0.0229 sigmoid on digit classification | Accuracy alone misses probability quality |
| 03 · Distribution shift | Feature alarm 10/10 under nuisance shift, 1/10 under concept shift; concept AUROC 0.137 | Feature monitoring cannot certify label stability |

[Full results and variability](results/README.md) · [Raw trial evidence](results/evidence.json) ·
[Evaluation protocol](docs/PROTOCOL.md) · [Research roadmap](docs/ROADMAP.md)

The first and third studies use synthetic data by design. The second uses scikit-learn's
bundled optical digits data. No medical, financial or production performance claims are made.
Repeated split results are descriptive and not independent confidence intervals.

## Reproduce

Python 3.12, CPU only. No service credentials, paid services or dataset downloads are needed.
From the repository root (Windows: activate the venv with `.venv\Scripts\Activate.ps1`;
macOS/Linux: `source .venv/bin/activate`):

```sh
python -m venv .venv
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m research_lab.report --output generated
python -m research_lab.verify generated/evidence.json
```

The commands after venv creation assume it is activated. For a fast exploratory run,
use `python -m research_lab.report --quick --output generated` (two seeds; not comparable
to the frozen ten-seed snapshot).

## Structure

- `research_lab/experiments.py` — dataset generators, split protocols, model fitting and metrics
- `research_lab/report.py` — results tables, raw evidence and accessible SVG chart
- `research_lab/verify.py` — numerical cross-platform reproduction checks
- `tests/` — leakage, metric, calibration and report regression checks
- `results/` — frozen evidence generated from actual executions
- `docs/` — evaluation protocol, caveats and roadmap

## Automation

GitHub Actions reproduces the entire suite on pushes to main, pull requests, weekly,
and on manual dispatch. The workflow uses standard public GitHub-hosted CPU runners,
read-only permissions and a 12-minute cap. It publishes metrics in the run summary,
not automated commits. Dependency update PRs are limited and require review.
No hosting subscription, GPU service, cloud database, or paid API is used.

See [CONTRIBUTING.md](CONTRIBUTING.md) for experiment proposal and review standards.
