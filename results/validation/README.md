# Independent real-data validation

Means ± sample SD across repeated stratified splits; overlapping test sets are not independent.
Clean observations are real; missingness and shifts are artificial stress tests.

| Dataset | Rows | Features | Class counts |
|---|---:|---:|---|
| iris | 150 | 4 | [50, 50, 50] |
| wine | 178 | 13 | [59, 71, 48] |

## Iris

| Model / condition | Macro F1 | Balanced accuracy | Log loss |
|---|---:|---:|---:|
| forest_clean | 0.953 ± 0.027 | 0.953 ± 0.027 | 0.124 ± 0.045 |
| forest_missing20 | 0.834 ± 0.047 | 0.831 ± 0.049 | 0.914 ± 0.627 |
| forest_shift2 | 0.953 ± 0.029 | 0.953 ± 0.029 | 0.134 ± 0.042 |
| logistic_clean | 0.949 ± 0.028 | 0.949 ± 0.028 | 0.163 ± 0.020 |
| logistic_missing20 | 0.832 ± 0.034 | 0.831 ± 0.035 | 0.362 ± 0.046 |
| logistic_shift2 | 0.951 ± 0.027 | 0.951 ± 0.027 | 0.166 ± 0.022 |
| prior_clean | 0.167 ± 0.000 | 0.333 ± 0.000 | 1.099 ± 0.000 |
| prior_missing20 | 0.167 ± 0.000 | 0.333 ± 0.000 | 1.099 ± 0.000 |
| prior_shift2 | 0.167 ± 0.000 | 0.333 ± 0.000 | 1.099 ± 0.000 |

## Wine

| Model / condition | Macro F1 | Balanced accuracy | Log loss |
|---|---:|---:|---:|
| forest_clean | 0.982 ± 0.015 | 0.983 ± 0.014 | 0.156 ± 0.020 |
| forest_missing20 | 0.961 ± 0.021 | 0.959 ± 0.023 | 0.273 ± 0.027 |
| forest_shift2 | 0.967 ± 0.014 | 0.971 ± 0.013 | 0.198 ± 0.027 |
| logistic_clean | 0.984 ± 0.016 | 0.984 ± 0.016 | 0.068 ± 0.018 |
| logistic_missing20 | 0.946 ± 0.036 | 0.944 ± 0.038 | 0.150 ± 0.047 |
| logistic_shift2 | 0.942 ± 0.032 | 0.949 ± 0.028 | 0.146 ± 0.055 |
| prior_clean | 0.187 ± 0.000 | 0.333 ± 0.000 | 1.090 ± 0.000 |
| prior_missing20 | 0.187 ± 0.000 | 0.333 ± 0.000 | 1.090 ± 0.000 |
| prior_shift2 | 0.187 ± 0.000 | 0.333 ± 0.000 | 1.090 ± 0.000 |
