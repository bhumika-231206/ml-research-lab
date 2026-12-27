import json
import unittest
from pathlib import Path

import numpy as np
from sklearn.datasets import load_digits

from research_lab.experiments import (
    SEEDS, calibration_splits, calibration_trial, drift_trial, group_data,
    group_splits, leakage_trial, metrics,
)
from research_lab.report import figure, markdown, summarize
from research_lab.verify import verify


class EvaluationTests(unittest.TestCase):
    def test_perfect_predictions(self):
        r = metrics([0, 1, 0, 1], [0, 1, 0, 1])
        self.assertEqual(r["auroc"], 1)
        self.assertEqual(r["brier"], 0)

    def test_group_generator_reproducibility(self):
        for a, b in zip(group_data(11), group_data(11)):
            np.testing.assert_array_equal(a, b)

    def test_group_disjointness(self):
        x, y, groups = group_data(11)
        self.assertEqual(x.shape, (1920, 2))
        for kind, (train, test) in group_splits(y, groups, 11).items():
            self.assertEqual(len(train) + len(test), len(y))
            self.assertFalse(set(train) & set(test))
            overlap = set(groups[train]) & set(groups[test])
            self.assertEqual(bool(overlap), kind == "row")

    def test_calibration_disjointness(self):
        _, digits = load_digits(return_X_y=True)
        train, cal, test = calibration_splits(digits >= 5, 23)
        self.assertFalse(set(train) & set(cal))
        self.assertFalse(set(train) & set(test))
        self.assertFalse(set(cal) & set(test))
        self.assertEqual(len(set(train) | set(cal) | set(test)), 1797)

    def test_leakage_control(self):
        r = leakage_trial(11)
        self.assertEqual(r["group_overlap"], 0)
        self.assertGreater(r["row_overlap"], 0)
        self.assertGreater(r["row_identifier"]["auroc"], r["group_identifier"]["auroc"])

    def test_calibration_bounds(self):
        for result in calibration_trial(11).values():
            self.assertTrue(0 <= result["brier"] <= 1)
            self.assertTrue(0 <= result["auroc"] <= 1)
            self.assertGreaterEqual(result["log_loss"], 0)

    def test_drift_negative_control(self):
        r = drift_trial(11)
        self.assertEqual(r["covariate"]["feature_alarm"], 1)
        self.assertLess(r["concept"]["auroc"], r["reference"]["auroc"])
        self.assertGreater(r["reference"]["auroc"], 0.7)

    def test_report_matches_saved_trials(self):
        evidence = json.loads(Path("results/evidence.json").read_text())
        self.assertEqual(evidence["seeds"], list(SEEDS))
        for rows in evidence["trials"].values():
            self.assertEqual([row["seed"] for row in rows], list(SEEDS))
        expected = summarize(evidence["trials"])
        self.assertEqual(expected, evidence["summary"])
        self.assertEqual(markdown(expected, len(SEEDS)), Path("results/README.md").read_text())
        self.assertEqual(figure(expected), Path("results/summary.svg").read_text())

    def test_verifier_rejects_changed_results(self):
        reference = json.loads(Path("results/evidence.json").read_text())
        candidate = json.loads(json.dumps(reference))
        self.assertTrue(verify(reference, candidate))
        candidate["summary"]["drift"]["concept"]["auroc"]["mean"] = 0.99
        with self.assertRaises(AssertionError):
            verify(reference, candidate)

    def test_paired_direction_in_full_snapshot(self):
        data = json.loads(Path("results/evidence.json").read_text())["summary"]
        self.assertGreater(data["group_leakage"]["row_identifier"]["auroc"]["mean"],
                           data["group_leakage"]["group_identifier"]["auroc"]["mean"])
        self.assertLess(data["calibration"]["sigmoid"]["brier"]["mean"],
                        data["calibration"]["raw"]["brier"]["mean"])
        self.assertGreater(data["drift"]["covariate"]["feature_alarm"]["mean"],
                           data["drift"]["concept"]["feature_alarm"]["mean"])


if __name__ == "__main__":
    unittest.main()
