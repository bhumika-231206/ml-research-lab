# Independent real-data validation

These two classic, small classification datasets were not used in the original 11 studies.
No raw datasets are committed or downloaded: the pinned scikit-learn release bundles them.

| Dataset | Rows | Features | Source / attribution |
|---|---:|---:|---|
| Wine | 178 | 13 | Aeberhard, S. & Forina, M. (1992), [Wine](https://doi.org/10.24432/C5PC7J), UCI ML Repository, CC BY 4.0 |
| Iris | 150 | 4 | Fisher, R. (1936), [Iris](https://doi.org/10.24432/C56C76), UCI ML Repository, CC BY 4.0 |

The actual bytes loaded are the scikit-learn 1.8.0 variants, documented by
[load_wine](https://scikit-learn.org/1.8/modules/generated/sklearn.datasets.load_wine.html)
and [load_iris](https://scikit-learn.org/1.8/modules/generated/sklearn.datasets.load_iris.html).
Iris has the scikit-learn corrections to two original UCI data points. The receipt hashes
little-endian float64 feature bytes followed by little-endian int64 target bytes and records
dimensions and class counts. No data redistribution is included.

## Design
Ten fixed seeds, each making a stratified 70/30 fit/test split. Three prespecified classifiers:
training prior dummy, standardized logistic regression and 100-tree random forest with
min_samples_leaf=2. Median imputation is fitted on the training partition only, as is
standardization. No tuning or test-based model selection.

Evaluate identical test observations in three conditions:
- clean original measurements;
- independent 20% per-cell random missingness, seeded per split, imputed using fit medians;
- a +1 training-standard-deviation shift on the first two features, with all other
  features and labels unchanged.

Macro F1, balanced accuracy, multiclass log loss. Mean and sample SD across seeds, not
independent confidence intervals. The perturbations are controlled simulations, not measured
laboratory drift. These small classic benchmarks do not establish external operational
generalization. No individual-level medical, financial, or production claims.

## Evidence and reproduction
`python -m research_lab.validation --output generated/validation` generates raw trials,
dataset receipts, and aggregate report. The full pipeline verifies dataset fingerprints and
metrics before registering evidence in the local experiment store.
