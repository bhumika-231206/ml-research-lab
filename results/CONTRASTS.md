# Preselected within-seed contrasts

Difference = first condition minus reference; mean and sample SD of the differences.
Temporal interpolation and chronological forecasts have different estimands; their difference is descriptive, not a paired observation-level estimate.
Repeated splits are not independent replications.

| Study | First condition | Reference | Metric | Mean difference | SD |
|---|---|---|---|---:|---:|
| imbalance | unweighted_tuned | unweighted_fixed | f1 | +0.0743 | 0.0865 |
| imbalance | smote_tuned | unweighted_tuned | f1 | -0.0510 | 0.0560 |
| temporal | chronological | random_interpolation | mae | +2.1372 | 0.2512 |
| temporal | chronological | last_observation | mae | +1.9801 | 0.2598 |
| nested_tuning | nested_outer | default_outer | auroc | +0.0009 | 0.0070 |
| subgroup_fairness | group_thresholds | global_threshold | tpr_gap | -0.0805 | 0.0946 |
| subgroup_fairness | group_thresholds | global_threshold | accuracy | -0.0040 | 0.0206 |
| explainability | joint_signal | feature_a | auc_drop | +0.2205 | 0.0341 |
| conformal_uncertainty | group_conditional | global | high_noise_coverage | +0.1034 | 0.0325 |
| conformal_uncertainty | group_conditional | global | mean_width | -1.1215 | 0.2135 |
| feature_selection | validation_selected | all_features | auroc | +0.1071 | 0.0339 |
