"""Check a newly reproduced run against the committed aggregate evidence.

Tolerance is intentionally numerical, not an exact cross-platform byte match.
A deliberate scientific change requires reviewing and regenerating the snapshot.
"""
import argparse
import json
from pathlib import Path


def verify(reference, candidate):
    assert reference["schema_version"] == candidate["schema_version"], "schema changed"
    assert reference["seeds"] == candidate["seeds"], "seed list changed"
    assert reference["summary"].keys() == candidate["summary"].keys(), "studies changed"
    for study, methods in reference["summary"].items():
        assert methods.keys() == candidate["summary"][study].keys(), "conditions changed"
        for method, metrics in methods.items():
            actual = candidate["summary"][study][method]
            assert metrics.keys() == actual.keys(), "metrics changed"
            for metric, expected in metrics.items():
                # KS p-values can vary numerically near the threshold; alarm rate is decisive.
                tolerance = {"log_loss": 0.05, "feature_alarm": 0.000001,
                             "min_ks_p": 0.01}.get(metric, 0.01)
                for measure in ("mean", "sd"):
                    difference = abs(expected[measure] - actual[metric][measure])
                    if not difference <= tolerance:
                        raise AssertionError(f"{study}/{method}/{metric}/{measure}: "
                                             f"delta {difference:.6g} > {tolerance}")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--reference", type=Path, default=Path("results/evidence.json"))
    args = parser.parse_args()
    verify(json.loads(args.reference.read_text()), json.loads(args.candidate.read_text()))
    print("All aggregate metrics reproduced within documented tolerances.")
