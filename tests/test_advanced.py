import json
from pathlib import Path
import unittest

import numpy as np
from sklearn.datasets import make_classification

from research_lab.advanced import (
    ADVANCED_STUDIES, partitions, smote_train, best_threshold, temporal_data,
    conformal_quantile, subgroup_metrics,
)
from research_lab.advanced_report import advanced_figure, contrasts
from research_lab.experiments import SEEDS


class AdvancedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = json.loads(Path("results/evidence.json").read_text())

    def test_partitions(self):
        _, y = make_classification(n_samples=500, weights=[.95, .05], random_state=11)
        tr, va, te = partitions(y, 11)
        self.assertEqual(len(set(tr) | set(va) | set(te)), len(y))
        self.assertFalse(set(tr)&set(va) or set(tr)&set(te) or set(va)&set(te))
        self.assertTrue(all(len(np.unique(y[i])) == 2 for i in (tr, va, te)))

    def test_smote_balances_and_preserves_training_rows(self):
        x, y = make_classification(n_samples=200, weights=[.9, .1], random_state=11)
        xx, yy = smote_train(x, y, 23)
        np.testing.assert_array_equal(xx[:len(x)], x)
        np.testing.assert_array_equal(yy[:len(y)], y)
        self.assertEqual(np.sum(yy == 0), np.sum(yy == 1))
        xx2, yy2 = smote_train(x, y, 23)
        np.testing.assert_array_equal(xx, xx2)
        np.testing.assert_array_equal(yy, yy2)

    def test_threshold_uses_passed_probabilities(self):
        y = np.array([0, 0, 1, 1])
        p = np.array([.02, .1, .2, .3])
        t = best_threshold(y, p)
        np.testing.assert_array_equal(p >= t, y)

    def test_temporal_lags_are_causal(self):
        x, y, index = temporal_data(11)
        self.assertTrue(np.all(np.diff(index) == 1))
        np.testing.assert_allclose(x[1:, 3], y[:-1])
        np.testing.assert_allclose(x[24:, 4], y[:-24])

    def test_conformal_order_statistic(self):
        self.assertEqual(conformal_quantile(np.arange(1, 20), .1), 18)
        with self.assertRaises(ValueError):
            conformal_quantile([1, 2], .1)

    def test_group_metrics(self):
        r = subgroup_metrics(np.array([0, 1, 0, 1]), np.array([0, 1, 0, 0]),
                             np.array([0, 0, 1, 1]))
        self.assertEqual(r["tpr_gap"], 1)
        self.assertEqual(r["fpr_gap"], 0)

    def test_all_eight_studies_have_ten_seeds(self):
        for name in ADVANCED_STUDIES:
            rows = self.evidence["trials"][name]
            self.assertEqual([r["seed"] for r in rows], list(SEEDS))
            for row in rows:
                for values in row["measurements"].values():
                    self.assertTrue(all(np.isfinite(v) for v in values.values()))

    def test_calculated_charts_and_contrasts(self):
        self.assertEqual(advanced_figure(self.evidence["summary"]),
                         Path("results/advanced.svg").read_text())
        self.assertEqual(contrasts(self.evidence["trials"]),
                         Path("results/CONTRASTS.md").read_text())

    def test_benchmark_outputs_are_positive(self):
        for row in self.evidence["trials"]["cpu_inference"]:
            for values in row["measurements"].values():
                for metric, value in values.items():
                    if "_us_batch" in metric or metric == "serialized_bytes":
                        self.assertGreater(value, 0)

    def test_no_future_rows_in_rolling_validation(self):
        from sklearn.model_selection import TimeSeriesSplit
        x, _, _ = temporal_data(11)
        for tr, va in TimeSeriesSplit(n_splits=4, gap=1).split(x[:int(.75*len(x))]):
            self.assertLess(tr.max()+1, va.min())

    def test_each_study_smoke(self):
        for name, fn in ADVANCED_STUDIES.items():
            with self.subTest(study=name):
                result = fn(11)
                self.assertEqual(result.keys(), self.evidence["trials"][name][0]["measurements"].keys())
                for metrics in result.values():
                    self.assertTrue(all(np.isfinite(v) for v in metrics.values()))


if __name__ == "__main__":
    unittest.main()
