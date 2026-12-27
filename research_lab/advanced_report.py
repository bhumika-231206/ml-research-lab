"""Eight-panel evidence chart and preselected paired contrasts."""
from html import escape
from statistics import mean, stdev

PANELS = [
    ("imbalance", "04 · Rare-event classification / F1", "f1",
     ["unweighted_fixed", "unweighted_tuned", "class_weight_tuned", "smote_tuned"], 1),
    ("temporal", "05 · Forecast evaluation / MAE", "mae",
     ["random_interpolation", "chronological", "last_observation"], None),
    ("nested_tuning", "06 · Hyperparameter evaluation / AUROC", "auroc",
     ["inner_selected", "nested_outer", "default_outer"], 1),
    ("subgroup_fairness", "07 · Subgroup TPR gap", "tpr_gap",
     ["global_threshold", "group_thresholds"], 1),
    ("explainability", "08 · Permutation importance / AUROC drop", "auc_drop",
     ["feature_a", "feature_b", "joint_signal"], None),
    ("conformal_uncertainty", "09 · High-noise subgroup coverage", "high_noise_coverage",
     ["global", "group_conditional"], 1),
    ("cpu_inference", "10 · Batch-128 median latency (µs)", "latency_us_batch128",
     ["logistic", "random_forest"], None),
    ("feature_selection", "11 · Feature selection / AUROC", "auroc",
     ["all_features", "validation_selected", "oracle_signal"], 1),
]
CONTRASTS = [
    ("imbalance", "unweighted_tuned", "unweighted_fixed", "f1"),
    ("imbalance", "smote_tuned", "unweighted_tuned", "f1"),
    ("temporal", "chronological", "random_interpolation", "mae"),
    ("temporal", "chronological", "last_observation", "mae"),
    ("nested_tuning", "nested_outer", "default_outer", "auroc"),
    ("subgroup_fairness", "group_thresholds", "global_threshold", "tpr_gap"),
    ("subgroup_fairness", "group_thresholds", "global_threshold", "accuracy"),
    ("explainability", "joint_signal", "feature_a", "auc_drop"),
    ("conformal_uncertainty", "group_conditional", "global", "high_noise_coverage"),
    ("conformal_uncertainty", "group_conditional", "global", "mean_width"),
    ("feature_selection", "validation_selected", "all_features", "auroc"),
]


def contrasts(studies):
    lines = ["# Preselected within-seed contrasts", "",
             "Difference = first condition minus reference; mean and sample SD of the differences.",
             "Temporal interpolation and chronological forecasts have different estimands; their difference is descriptive, not a paired observation-level estimate.",
             "Repeated splits are not independent replications.", "",
             "| Study | First condition | Reference | Metric | Mean difference | SD |",
             "|---|---|---|---|---:|---:|"]
    for study, a, b, metric in CONTRASTS:
        d = [row["measurements"][a][metric]-row["measurements"][b][metric] for row in studies[study]]
        lines.append(f"| {study} | {a} | {b} | {metric} | {mean(d):+.4f} | {stdev(d) if len(d)>1 else 0:.4f} |")
    return "\n".join(lines)+"\n"


def advanced_figure(summary):
    width, height = 1000, 1550
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="title desc">',
             '<title id="title">ML Research Lab — advanced evidence</title>',
             '<desc id="desc">Eight panels show measured mean outcomes. See the results table for sample standard deviations. The timing panel is hardware dependent.</desc>',
             '<rect width="1000" height="1550" rx="24" fill="#101c2b"/>',
             '<g font-family="Arial,sans-serif" fill="#eaf2f8">',
             '<text x="38" y="48" font-size="28" font-weight="bold">ADVANCED RESEARCH / 8 STUDIES</text>',
             '<text x="38" y="76" font-size="15" fill="#9cb4c8">Measured means across seeds · each panel has its own scale</text>']
    for i, (study, title, metric, methods, scale) in enumerate(PANELS):
        y = 105 + 176*i
        vals = [summary[study][m][metric]["mean"] for m in methods]
        high = scale if scale is not None else max(max(vals)*1.12, 1e-6)
        low = min(0, min(vals)*1.12)
        axis = high-low
        x0 = 280+580*(-low)/axis
        lines.extend([f'<rect x="25" y="{y-8}" width="950" height="166" rx="12" fill="#182b3d"/>',
                      f'<text x="45" y="{y+20}" font-size="20" font-weight="bold">{escape(title)}</text>',
                      f'<text x="950" y="{y+20}" font-size="12" text-anchor="end" fill="#9cb4c8">{low:.3g}–{high:.3g}</text>'])
        for j, (m, v) in enumerate(zip(methods, vals)):
            yy = y+34+29*j
            end = 280+580*(v-low)/axis
            lines.extend([f'<text x="45" y="{yy+16}" font-size="14">{escape(m.replace("_", " "))}</text>',
                          f'<rect x="280" y="{yy}" width="580" height="20" rx="3" fill="#293c50"/>',
                          f'<rect x="{min(x0,end):.2f}" y="{yy}" width="{abs(end-x0):.2f}" height="20" rx="3" fill="#55c6bd"/>',
                          f'<text x="950" y="{yy+16}" font-size="14" text-anchor="end">{v:.3f}</text>'])
    return "\n".join(lines+["</g></svg>"])+"\n"
