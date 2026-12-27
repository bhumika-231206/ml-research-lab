"""Create machine-readable trial evidence and an accessible summary from identical inputs."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean, stdev
from html import escape
import platform
import csv
import io

from research_lab.experiments import SEEDS, run_studies
from research_lab.advanced_report import advanced_figure, contrasts

PANELS = [
    ("group_leakage", "Group leakage · AUROC", "auroc",
     ["row_signal", "row_identifier", "group_signal", "group_identifier"]),
    ("calibration", "Digit calibration · Brier loss (lower is better)", "brier",
     ["raw", "sigmoid", "isotonic"]),
    ("drift", "Monitoring under shift · AUROC", "auroc",
     ["reference", "covariate", "concept"]),
]


def summarize(studies):
    summary = {}
    for study, rows in studies.items():
        first = rows[0]["measurements"]
        summary[study] = {}
        for name, values in first.items():
            if not isinstance(values, dict):
                continue
            summary[study][name] = {}
            for metric in values:
                samples = [r["measurements"][name][metric] for r in rows]
                summary[study][name][metric] = {
                    "mean": round(mean(samples), 6),
                    "sd": round(stdev(samples), 6) if len(samples) > 1 else 0,
                }
    return summary


def markdown(summary, n):
    out = ["# Experiment results", "", f"Repeated split/generation trials: **{n}** per study.",
           "Numbers are mean ± sample SD across seeds (descriptive, not confidence intervals).",
           "Repeated splits of the digit data overlap in observations; SD is not an independent-sample confidence interval. CPU timings are local observations, not portable performance promises.", ""]
    for study, methods in sorted(summary.items()):
        out.extend([f"## {study.replace('_', ' ').title()}", "",
                    "| Condition | Metric | Mean | SD |", "|---|---|---:|---:|"])
        for method, values in sorted(methods.items()):
            for metric, v in sorted(values.items()):
                out.append(f"| {method} | {metric} | {v['mean']:.4f} | {v['sd']:.4f} |")
        out.append("")
    return "\n".join(out) + "\n"


def figure(summary):
    # No external images/fonts/CDN. Each horizontal bar shares its panel's explicit scale.
    width, height = 960, 650
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
           '<title id="title">ML Research Lab experiment summary</title>',
           '<desc id="desc">Mean across repeated trials for group leakage, calibration and distribution shift. Full numerical values are in the results table.</desc>',
           '<rect width="960" height="650" rx="20" fill="#101c2b"/>',
           '<g font-family="Arial, sans-serif" fill="#eaf2f8">',
           '<text x="40" y="43" font-size="24" font-weight="bold">ML RESEARCH LAB / EVIDENCE</text>',
           '<text x="40" y="66" font-size="13" fill="#9cb4c8">Means across repeated trials · bar scales begin at zero · see results for variability</text>']
    for i, (study, title, metric, methods) in enumerate(PANELS):
        y = 105 + i * 178
        scale = 1 if metric == "auroc" else 0.25
        scale = max(scale, max(summary[study][m][metric]["mean"] for m in methods))
        out.append(f'<text x="40" y="{y}" font-size="19" font-weight="bold">{escape(title)}</text>')
        out.append(f'<text x="880" y="{y}" font-size="12" text-anchor="end" fill="#9cb4c8">0–{scale:.2f}</text>')
        for j, method in enumerate(methods):
            v = summary[study][method][metric]["mean"]
            yy = y + 23 + j * 30
            out.extend([f'<text x="40" y="{yy+16}" font-size="14">{escape(method.replace("_", " "))}</text>',
                        f'<rect x="250" y="{yy}" width="570" height="20" rx="4" fill="#293c50"/>',
                        f'<rect x="250" y="{yy}" width="{570*v/scale:.2f}" height="20" rx="4" fill="#55c6bd"/>',
                        f'<text x="840" y="{yy+16}" font-size="14">{v:.3f}</text>'])
    return "\n".join(out + ["</g></svg>"]) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results"))
    parser.add_argument("--quick", action="store_true", help="Two seeds for smoke tests only")
    args = parser.parse_args()
    seeds = SEEDS[:2] if args.quick else SEEDS
    studies = run_studies(seeds)
    summary = summarize(studies)
    args.output.mkdir(parents=True, exist_ok=True)
    evidence = {"schema_version": 2, "seeds": list(seeds), "trials": studies, "summary": summary}
    (args.output / "evidence.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (args.output / "README.md").write_text(markdown(summary, len(seeds)), encoding="utf-8")
    (args.output / "summary.svg").write_text(figure(summary), encoding="utf-8")
    (args.output / "advanced.svg").write_text(advanced_figure(summary), encoding="utf-8")
    (args.output / "CONTRASTS.md").write_text(contrasts(studies), encoding="utf-8")
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["study", "seed", "condition", "metric", "value"])
    for study, rows in sorted(studies.items()):
        for row in rows:
            for condition, values in sorted(row["measurements"].items()):
                if isinstance(values, dict):
                    for metric, value in sorted(values.items()):
                        writer.writerow([study, row["seed"], condition, metric, value])
                else:
                    writer.writerow([study, row["seed"], "split_diagnostic", condition, values])
    (args.output / "trials.csv").write_text(stream.getvalue(), encoding="utf-8")
    metadata = {"python": platform.python_version(), "system": platform.system(),
                "machine": platform.machine(), "processor": platform.processor(),
                "timing": "Warm in-process predict_proba; wall-clock microseconds; CPU dependent"}
    (args.output / "environment.json").write_text(json.dumps(metadata, indent=2)+"\n", encoding="utf-8")
    print(f"Generated {len(studies)} studies × {len(seeds)} seeds in {args.output}")


if __name__ == "__main__":
    main()
