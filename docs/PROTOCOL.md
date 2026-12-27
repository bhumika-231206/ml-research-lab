# Evaluation protocol

This repository is an AI-assisted educational reproduction lab, not peer-reviewed research.
The experiments were developed as controlled demonstrations; the frozen ten-seed list is
used for reproducibility, not claimed to be a preregistration.

## 01 — Split leakage
**Question:** does group identity inflate apparent discrimination when observations of the
same entity appear on both sides of a random split?

- Generate 160 entities, each with 12 observations (1,920 rows/seed). Each entity has a latent
  normal random effect (SD 2.5); the observable signal has log-odds coefficient 0.55.
- Compare 75/25 stratified row split and 75/25 group holdout. For each, train logistic regression
  with signal only or signal plus one-hot identity, fitted strictly on training rows.
- The two splits estimate different generalization tasks. Compare the feature ablations within
  a split, then interpret the split difference as a change in estimand, not a paired per-row effect.
- Primary metric: AUROC. Secondary: accuracy, Brier score, log loss. Group overlap is recorded.
- Synthetic latent effects are intentionally strong; the magnitude is not a real-world estimate.

## 02 — Calibration
**Question:** can independently fitted probability calibrators improve probability quality
without materially changing classification accuracy?

- scikit-learn's bundled UCI optical digits dataset: 1,797 8×8 images; binary target 0–4 vs 5–9.
  See dataset source: https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits
  and https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html.
  The dataset is loaded through scikit-learn; no dataset redistribution is included.
- Stratified 60/20/20 fit/calibration/test partition. Train one 100-tree random forest on fit
  only; fit logistic calibration on clipped log-odds and isotonic regression on calibration only.
- Evaluate raw, sigmoid, isotonic on the identical held-out test rows. Brier primary; accuracy,
  AUROC and log loss secondary. Probabilities are clipped to [1e-12, 1−1e-12] for log loss.
- No method selection on test. These splits reuse observations across seeds; SD is descriptive,
  not an independent-sample confidence interval. Isotonic can output extreme probabilities.

## 03 — Drift monitoring
**Question:** can feature-only tests detect changes in predictive performance?

- Fit logistic regression on 3,000 synthetic rows with two independent standard normal features.
  The first controls labels via logistic(2*x); the second is nuisance.
- Draw 1,500 independent reference feature rows and three 1,500-row test batches per seed:
  no shift; nuisance feature shifted by +2; unchanged feature marginals with reversed label
  mechanism. Label draws use the specified conditional probabilities.
- Two marginal two-sample KS tests, Bonferroni threshold 0.025 each; any significant result
  triggers an alarm. Report alarm frequency, AUROC and Brier. This is a deliberately severe
  concept shift; a feature-only marginal test cannot establish label stability.
- Monitoring results are demonstrations, not a production alert threshold recommendation.

## Common controls
Ten fixed seeds: 11, 23, 37, 41, 53, 67, 79, 83, 97, 101. No external network calls at runtime.
No GPU, API key, cloud database, private dataset, or paid services required.
Report mean and sample SD across seeds; SD is not a confidence interval. Per-trial raw results
are retained in JSON. Very small p-values in rounded aggregate tables can display as zero.
The full snapshot was generated on Python 3.12.16 with versions in requirements.txt.
Dependencies are version-pinned, not hash-locked. Cross-platform reproduction compares
aggregate numerical differences: 0.01 by default, 0.05 for log loss, 0.01 for KS p-value,
and 1e-6 for alarm rate. These tolerances are engineering checks, not statistical equivalence tests.

## Phase 2 — advanced experiments
See [advanced study protocols](ADVANCED_PROTOCOL.md) for studies 04–11, including the
hardware-dependent inference benchmark and its special reproducibility treatment.
