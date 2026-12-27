# Contributing

Start with the experiment proposal issue template. Keep data provenance and the intended
generalization task explicit. Implement the experiment as a deterministic function accepting
a seed, add regression tests for split integrity and metric direction, and update the protocol.

Run `python -m unittest discover -s tests -v` and reproduce to a separate directory before
submitting. Include failures and negative results, not just the best-performing settings.
Do not commit credentials, private datasets, or model files. Dependency updates are review-only;
do not merge unless the full reproduction check succeeds.
