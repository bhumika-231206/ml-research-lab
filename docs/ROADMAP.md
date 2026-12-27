# Research roadmap

## Completed: 11 studies, 110 repeated trials
1. Grouped evaluation leakage
2. Held-out probability calibration
3. Feature/concept drift
4. Imbalanced classification and threshold selection
5. Temporal one-step forecasting and split integrity
6. Nested hyperparameter evaluation
7. Synthetic subgroup error disparities
8. Correlated-feature permutation importance
9. Split-conformal prediction intervals
10. CPU inference performance and serialized model size
11. Supervised feature selection and stability

## Proposed extensions (not completed)
- Independent real-world dataset validation with provenance and explicit licenses.
- Calibrated uncertainty under distribution shift and interval-weighted scoring.
- Nested model-family selection and larger sensitivity analysis.
- Dedicated local experiment dashboard, compute-controlled regression benchmarking.
- External methodological review and independent reproduction.

All future studies must state the estimand, baselines, split boundary, metrics, limits,
dependency requirements and reviewer-visible evidence. Negative results remain in the report.

## Completed: research infrastructure and real-data validation
- Offline interactive evidence dashboard, local SQLite tracking and one-command reproduction.
- Wine and Iris benchmark validation, ten stratified split seeds each, dataset fingerprints.
- Total: 13 study/benchmark protocols and 130 trials per full reproduction.
