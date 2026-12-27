import copy
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

import numpy as np

from research_lab.dashboard import build
from research_lab.tracking import compare, digest, history, load_bundle, register, validate
from research_lab.validation import DATASETS, dataset_receipt, evidence, render, test_conditions
from research_lab.verify import verify


class DashboardTrackingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = load_bundle("results/evidence.json", "results/validation/evidence.json",
                                 "results/environment.json")

    def test_dataset_receipts(self):
        for name, loader in DATASETS.items():
            self.assertEqual(dataset_receipt(*loader(return_X_y=True)),
                             self.bundle["validation"]["datasets"][name])

    def test_real_validation_smoke(self):
        e = evidence((11, 23))
        self.assertEqual(set(e["trials"]), {"wine", "iris"})
        self.assertTrue(validate(e))
        for metrics in e["summary"].values():
            self.assertGreater(metrics["logistic_clean"]["macro_f1"]["mean"],
                               metrics["prior_clean"]["macro_f1"]["mean"])

    def test_perturbation_is_test_only_and_deterministic(self):
        training = np.arange(120, dtype=float).reshape(30, 4)
        test = np.arange(40, dtype=float).reshape(10, 4)
        before_train, before_test = training.copy(), test.copy()
        a, b = test_conditions(training, test, 11), test_conditions(training, test, 11)
        np.testing.assert_array_equal(training, before_train)
        np.testing.assert_array_equal(test, before_test)
        for key in a:
            np.testing.assert_array_equal(a[key], b[key])
        np.testing.assert_allclose(a["shift2"][:, :2]-test[:, :2],
                                   np.tile(np.std(training[:, :2], axis=0), (len(test), 1)))

    def test_validation_report(self):
        self.assertEqual(render(self.bundle["validation"]), Path("results/validation/README.md").read_text())

    def test_registry_deduplicates_and_keeps_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/"runs.sqlite"
            k = register(path, self.bundle, "first")
            self.assertEqual(k, register(path, self.bundle, "duplicate"))
            rows = history(path)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["bundle"], self.bundle)
            self.assertEqual(rows[0]["label"], "first")
            self.assertEqual(rows[0]["id"], digest(self.bundle))

    def test_registry_detects_tampering(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/"runs.sqlite"
            register(path, self.bundle, "first")
            with sqlite3.connect(path) as db:
                db.execute("UPDATE runs SET evidence = '{}'")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                history(path)

    def test_summary_validation_rejects_mutation(self):
        e = copy.deepcopy(self.bundle["core"])
        e["summary"]["calibration"]["raw"]["brier"]["mean"] = 1
        with self.assertRaisesRegex(ValueError, "Summary"):
            validate(e)

    def test_compare_rejects_changed_seed_and_marks_timing(self):
        rows = compare(self.bundle, self.bundle)
        self.assertTrue(all(r["delta"] == 0 for r in rows))
        self.assertTrue(any(not r["portable"] for r in rows))
        changed = copy.deepcopy(self.bundle)
        changed["core"]["seeds"][0] = -1
        with self.assertRaises(ValueError):
            compare(self.bundle, changed)

    def test_generated_dashboard_matches_verified_evidence(self):
        reference = {"id": digest(self.bundle), "label": "Committed reference",
                     "recorded_at": None, "bundle": self.bundle}
        template = Path("dashboard/template.html").read_text()
        self.assertEqual(build(template, [reference]), Path("dashboard/index.html").read_text())
        evil = dict(reference, label="</script><script>alert(1)</script>")
        output = build(template, [evil])
        self.assertNotIn("</script><script>alert(1)", output)
        self.assertIn("\\u003c/script", output)

    def test_verification_of_real_data_snapshot(self):
        self.assertTrue(verify(self.bundle["validation"], self.bundle["validation"]))


if __name__ == "__main__":
    unittest.main()
