# Advanced study protocols

All eight studies use the same ten seeds as Phase 1. Unless otherwise noted the samples
are synthetic, the reported SD is descriptive, and no real-world efficacy or independent-sample
confidence interval is claimed. The fixed protocol is reproducible, not a formal preregistration.
No model fitting, threshold selection, transformation fitting or feature selection uses test labels.
All code uses the existing pinned NumPy/SciPy/scikit-learn stack.

| Study | Research question | Primary evidence | Data |
|---|---|---|---|
| 04 | Does threshold selection or resampling change minority detection? | F1, AP, precision/recall | 2,400 synthetic rows, ~5% positives |
| 05 | Does mixed-time evaluation reflect future forecasts? | MAE | 900 synthetic time steps |
| 06 | Does tuned logistic regression improve over defaults? | Outer-fold AUROC | 420 synthetic rows |
| 07 | What is the tradeoff of subgroup threshold adjustment? | TPR/FPR gap, accuracy | 3,000 synthetic rows |
| 08 | How does correlated input affect permutation attribution? | AUROC drop, ranking stability | 1,600 synthetic rows |
| 09 | Does global conformal coverage hide subgroup miscoverage? | Coverage and interval width | 1,800 synthetic rows |
| 10 | How do models trade predictive discrimination and measured CPU latency? | AUROC, warmed median/p90 latency, serialization size | Bundled optical digits |
| 11 | Can supervised selection improve high-dimensional learning? | AUROC, recovery, Jaccard | 420 synthetic rows, 120 features |

## 04 · Imbalanced classification
Fit a scaler on the 60% fit partition, compare ordinary logistic regression,
balanced class weights, and a local SMOTE-style implementation (minority nearest-neighbor
interpolation in standardized feature space, five neighbors or fewer). Resampling is strictly
fit-only; validation and test retain their original prevalence. Select thresholds from a
fixed 0.01–0.99 grid by validation F1, breaking ties by proximity to 0.5. Evaluate fixed
and tuned thresholds on the same held-out test rows. Average precision is the step-wise
PR summary (not trapezoidal PR AUC). Scores from rebalanced learning are not assumed calibrated.

## 05 · Temporal forecasting
Synthetic seasonal trend accelerates after time 450. Predict one step ahead using known time,
seasonal terms and observations at lags 1 and 24. Compare retrospective mixed-time holdout
(fixed Ridge alpha 10) against strict chronological final-quarter evaluation; the latter tunes
alpha from {0.1,1,10,100} via four expanding-window splits with one-row gap before the final
cutoff. Last-observation persistence is evaluated on the same chronological test set.
The mixed split estimates interpolation and can train on later observations, including lagged
test values; it is explicitly **not** an operational forecast estimate. Chronological testing
assumes past actual observations are available at each one-step prediction; no recursive
multi-step claims. Different hyperparameters and test sets limit direct causal comparison.

## 06 · Nested tuning
Use four stratified outer folds and three inner folds. Search 13 log-spaced regularization
values with standardization inside the pipeline; the outer fold never participates in selection.
Compare selected inner CV, untouched outer scores and default C=1 on identical outer folds.
The inner score is descriptive and cannot estimate independent generalization after selection.
Grid search replaces Optuna here to avoid adding dependencies; no Bayesian optimization claim.

## 07 · Synthetic subgroup fairness
Simulated group 1 has noisier observed signal and a shifted label mechanism. Group ID is
excluded from model predictors. Select a pooled F1 threshold on validation, then derive
group-specific thresholds targeting the pooled validation true-positive rate. Report held-out
TPR and FPR gaps, both group TPRs and population accuracy. This models a mathematical
tradeoff, not human demographic fairness or recommended decision policy. Group-aware thresholds
may be infeasible or inappropriate in real deployments.

## 08 · Explainability under correlation
Two noisy copies of a latent predictive signal plus four independent noise features.
Fit an 80-tree forest on fit rows; evaluate on held-out rows. Average eight independent
permutations per feature and eight joint permutations of the two correlated features (same
row permutation within the pair). Compare AUROC drops, relative rank and top-two recovery.
Permutation importance measures predictive reliance, not causal influence. Joint perturbation
can break relationships with other features; rankings are unstable under correlated predictors.
This experiment uses permutation importance, not SHAP; no approximate SHAP values are claimed.

## 09 · Split-conformal uncertainty
Generate a sine response with low versus high noise determined by a prespecified observable
split at x=0. Train forest on fit data only, calculate absolute residuals on independent
calibration data, and use the ceil((n+1)*0.9)-th order statistic (no interpolation).
Compare global and separate group-conditional intervals on identical test rows.
Report marginal and subgroup coverage and mean width. The finite-sample marginal coverage
property depends on exchangeability; observed coverage fluctuates and is not a guarantee
under shift. Groupwise calibration requires sufficient calibration observations.

## 10 · CPU inference benchmark
Train logistic regression and an 80-tree depth-8 forest on a stratified 75% fit split of
scikit-learn optical digits (0–4 versus 5–9). Use 25% holdout for AUROC; perform five
warm-up calls then 21 timed predict_proba calls at batch sizes 1 and 128. Report per-seed
median and p90 wall-clock microseconds; means/SD across seeds describe this execution only.
Python pickle protocol 5 serialization byte length is a model-size proxy, **not** RAM usage.
Pickles are not stored or loaded; no untrusted deserialization. Timings and serialization
sizes are hardware/runtime dependent, so CI verifies positivity/schema rather than numerical
agreement. Environment metadata is recorded; no production throughput claim.

## 11 · Feature selection and ablation
Generate 120 independent features, exactly six with known nonzero coefficients. Compare
full logistic regression, fit-only univariate F-test selection from k={4,6,12,24,60}
(chosen using validation AUROC) and an oracle using the six true inputs. The oracle
is a simulation-only reference, never an available real-world baseline. Evaluate the
test AUROC, selected count, signal recall and support Jaccard after resampling fit rows
with replacement while keeping k fixed. Feature stability is not causal validity.

## Reporting and verification
The machine-readable 110 trial snapshot, long-format CSV, full results, preselected
within-seed contrasts, and SVG panels are generated by one command. Numerical tolerance
is 0.02 by default for advanced studies (0.01 for original studies); exceptions are documented directly in verify.py (including 0.05 log loss,
strict alarm rates, and count/rank stability tolerance). These are engineering tolerances,
not statistical equivalence tests. Hardware-dependent measurements are explicitly excluded
from cross-host numeric equality while still reproduced and checked for valid values.
