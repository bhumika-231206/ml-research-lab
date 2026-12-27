# Experiment results

Repeated split/generation trials: **10** per study.
Numbers are mean ± sample SD across seeds (descriptive, not confidence intervals).
Repeated splits of the digit data overlap in observations; SD is not an independent-sample confidence interval. CPU timings are local observations, not portable performance promises.

## Calibration

| Condition | Metric | Mean | SD |
|---|---|---:|---:|
| isotonic | accuracy | 0.9700 | 0.0086 |
| isotonic | auroc | 0.9914 | 0.0052 |
| isotonic | brier | 0.0248 | 0.0065 |
| isotonic | log_loss | 0.1927 | 0.1334 |
| raw | accuracy | 0.9714 | 0.0067 |
| raw | auroc | 0.9954 | 0.0027 |
| raw | brier | 0.0460 | 0.0039 |
| raw | log_loss | 0.2011 | 0.0096 |
| sigmoid | accuracy | 0.9706 | 0.0077 |
| sigmoid | auroc | 0.9954 | 0.0027 |
| sigmoid | brier | 0.0229 | 0.0056 |
| sigmoid | log_loss | 0.0845 | 0.0231 |

## Conformal Uncertainty

| Condition | Metric | Mean | SD |
|---|---|---:|---:|
| global | coverage | 0.9014 | 0.0145 |
| global | high_noise_coverage | 0.8020 | 0.0293 |
| global | low_noise_coverage | 1.0000 | 0.0000 |
| global | mean_width | 4.1423 | 0.2561 |
| group_conditional | coverage | 0.8986 | 0.0180 |
| group_conditional | high_noise_coverage | 0.9054 | 0.0192 |
| group_conditional | low_noise_coverage | 0.8925 | 0.0295 |
| group_conditional | mean_width | 3.0208 | 0.1174 |

## Cpu Inference

| Condition | Metric | Mean | SD |
|---|---|---:|---:|
| logistic | auroc | 0.9546 | 0.0065 |
| logistic | latency_us_batch1 | 150.0763 | 45.1508 |
| logistic | latency_us_batch128 | 166.6197 | 50.4922 |
| logistic | p90_us_batch1 | 330.2479 | 183.8717 |
| logistic | p90_us_batch128 | 615.4015 | 611.1493 |
| logistic | serialized_bytes | 3113.0000 | 0.0000 |
| random_forest | auroc | 0.9961 | 0.0016 |
| random_forest | latency_us_batch1 | 3753.3565 | 373.1245 |
| random_forest | latency_us_batch128 | 4889.5676 | 946.8561 |
| random_forest | p90_us_batch1 | 5090.2727 | 1004.9267 |
| random_forest | p90_us_batch128 | 6434.4110 | 1808.5542 |
| random_forest | serialized_bytes | 965980.8000 | 14489.9877 |

## Drift

| Condition | Metric | Mean | SD |
|---|---|---:|---:|
| concept | accuracy | 0.2195 | 0.0059 |
| concept | auroc | 0.1371 | 0.0053 |
| concept | brier | 0.5438 | 0.0128 |
| concept | feature_alarm | 0.1000 | 0.3162 |
| concept | log_loss | 1.6597 | 0.0676 |
| concept | min_ks_p | 0.3763 | 0.2408 |
| covariate | accuracy | 0.7791 | 0.0103 |
| covariate | auroc | 0.8638 | 0.0101 |
| covariate | brier | 0.1507 | 0.0057 |
| covariate | feature_alarm | 1.0000 | 0.0000 |
| covariate | log_loss | 0.4606 | 0.0156 |
| covariate | min_ks_p | 0.0000 | 0.0000 |
| reference | accuracy | 0.7857 | 0.0091 |
| reference | auroc | 0.8655 | 0.0090 |
| reference | brier | 0.1494 | 0.0049 |
| reference | feature_alarm | 0.0000 | 0.0000 |
| reference | log_loss | 0.4570 | 0.0130 |
| reference | min_ks_p | 0.3367 | 0.0889 |

## Explainability

| Condition | Metric | Mean | SD |
|---|---|---:|---:|
| feature_a | auc_drop | 0.1316 | 0.0423 |
| feature_b | auc_drop | 0.0913 | 0.0359 |
| individual_ranking | a_ranks_above_b | 0.7000 | 0.4830 |
| individual_ranking | signal_in_top_two | 1.0000 | 0.0000 |
| joint_signal | auc_drop | 0.3521 | 0.0214 |
| noise_mean | auc_drop | -0.0003 | 0.0014 |

## Feature Selection

| Condition | Metric | Mean | SD |
|---|---|---:|---:|
| all_features | auroc | 0.7666 | 0.0413 |
| oracle_signal | auroc | 0.8919 | 0.0371 |
| validation_selected | auroc | 0.8737 | 0.0299 |
| validation_selected | bootstrap_jaccard | 0.4559 | 0.1314 |
| validation_selected | selected_count | 10.2000 | 5.6921 |
| validation_selected | signal_recall | 0.8167 | 0.0946 |

## Group Leakage

| Condition | Metric | Mean | SD |
|---|---|---:|---:|
| group_identifier | accuracy | 0.5610 | 0.0314 |
| group_identifier | auroc | 0.5927 | 0.0396 |
| group_identifier | brier | 0.2482 | 0.0089 |
| group_identifier | log_loss | 0.6909 | 0.0193 |
| group_signal | accuracy | 0.5569 | 0.0345 |
| group_signal | auroc | 0.5927 | 0.0396 |
| group_signal | brier | 0.2450 | 0.0050 |
| group_signal | log_loss | 0.6830 | 0.0101 |
| row_identifier | accuracy | 0.7904 | 0.0200 |
| row_identifier | auroc | 0.8698 | 0.0165 |
| row_identifier | brier | 0.1466 | 0.0112 |
| row_identifier | log_loss | 0.4562 | 0.0297 |
| row_signal | accuracy | 0.5615 | 0.0243 |
| row_signal | auroc | 0.5827 | 0.0289 |
| row_signal | brier | 0.2444 | 0.0035 |
| row_signal | log_loss | 0.6817 | 0.0071 |

## Imbalance

| Condition | Metric | Mean | SD |
|---|---|---:|---:|
| class_weight_fixed | auroc | 0.7928 | 0.1525 |
| class_weight_fixed | average_precision | 0.4064 | 0.2875 |
| class_weight_fixed | f1 | 0.3177 | 0.2021 |
| class_weight_fixed | precision | 0.2206 | 0.1866 |
| class_weight_fixed | recall | 0.7270 | 0.1735 |
| class_weight_fixed | threshold | 0.5000 | 0.0000 |
| class_weight_tuned | auroc | 0.7928 | 0.1525 |
| class_weight_tuned | average_precision | 0.4064 | 0.2875 |
| class_weight_tuned | f1 | 0.3927 | 0.2528 |
| class_weight_tuned | precision | 0.3796 | 0.2740 |
| class_weight_tuned | recall | 0.5449 | 0.2566 |
| class_weight_tuned | threshold | 0.6810 | 0.1323 |
| smote_fixed | auroc | 0.7926 | 0.1457 |
| smote_fixed | average_precision | 0.4079 | 0.2845 |
| smote_fixed | f1 | 0.3343 | 0.2221 |
| smote_fixed | precision | 0.2416 | 0.2262 |
| smote_fixed | recall | 0.7262 | 0.1654 |
| smote_fixed | threshold | 0.5000 | 0.0000 |
| smote_tuned | auroc | 0.7926 | 0.1457 |
| smote_tuned | average_precision | 0.4079 | 0.2845 |
| smote_tuned | f1 | 0.3935 | 0.2647 |
| smote_tuned | precision | 0.3656 | 0.2832 |
| smote_tuned | recall | 0.5377 | 0.2524 |
| smote_tuned | threshold | 0.6910 | 0.1352 |
| unweighted_fixed | auroc | 0.7893 | 0.1762 |
| unweighted_fixed | average_precision | 0.4735 | 0.2664 |
| unweighted_fixed | f1 | 0.3703 | 0.3183 |
| unweighted_fixed | precision | 0.7016 | 0.3904 |
| unweighted_fixed | recall | 0.2839 | 0.3027 |
| unweighted_fixed | threshold | 0.5000 | 0.0000 |
| unweighted_tuned | auroc | 0.7893 | 0.1762 |
| unweighted_tuned | average_precision | 0.4735 | 0.2664 |
| unweighted_tuned | f1 | 0.4445 | 0.2485 |
| unweighted_tuned | precision | 0.5311 | 0.2921 |
| unweighted_tuned | recall | 0.4275 | 0.2742 |
| unweighted_tuned | threshold | 0.2220 | 0.1091 |

## Nested Tuning

| Condition | Metric | Mean | SD |
|---|---|---:|---:|
| default_outer | auroc | 0.7782 | 0.1334 |
| inner_selected | auroc | 0.7743 | 0.1331 |
| nested_outer | auroc | 0.7791 | 0.1336 |
| nested_outer | mean_log10_c | -1.2125 | 0.8145 |

## Subgroup Fairness

| Condition | Metric | Mean | SD |
|---|---|---:|---:|
| global_threshold | accuracy | 0.6620 | 0.0395 |
| global_threshold | fpr_gap | 0.0681 | 0.0535 |
| global_threshold | group0_tpr | 0.8626 | 0.0745 |
| global_threshold | group1_tpr | 0.7192 | 0.0342 |
| global_threshold | tpr_gap | 0.1435 | 0.0680 |
| group_thresholds | accuracy | 0.6580 | 0.0327 |
| group_thresholds | fpr_gap | 0.2828 | 0.1023 |
| group_thresholds | group0_tpr | 0.7951 | 0.0754 |
| group_thresholds | group1_tpr | 0.8295 | 0.0580 |
| group_thresholds | tpr_gap | 0.0630 | 0.0480 |

## Temporal

| Condition | Metric | Mean | SD |
|---|---|---:|---:|
| chronological | mae | 2.9501 | 0.2531 |
| chronological | rolling_validation_mae | 0.9666 | 0.0330 |
| last_observation | mae | 0.9700 | 0.0537 |
| random_interpolation | mae | 0.8129 | 0.0452 |

