# Experiment results

Repeated split/generation trials: **10** per study.
Numbers are mean ± sample SD across seeds (descriptive, not confidence intervals).
The digit trials overlap in observations, so they are not independent replications.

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

