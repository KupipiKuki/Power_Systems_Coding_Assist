# Changelog

## 0.1.1

- Added source-linked troubleshooting for MATPOWER convergence, pandapower supply islands, and PyPSA dispatch termination.
- Validate baseline capture names, measurement tolerances and unique example ownership before running the audit.

- Added a replayable pandapower two-bus voltage and islanding baseline for NCM preparation.

## 0.1.0

- Added source-linked examples across MATPOWER 8.1, pandapower 3.5.6, and PyPSA 1.4.0.
- Added MATPOWER's case33bw balanced radial distribution workflow and a cross-tool quantity mapping.
- Added combined search filters for kind, platform, version scope, and evidence label.
- Added replayable numerical baselines and a package check for catalog and fixture references.
- Added exact Windows x64 validation dependency locks and a single audit command covering all examples.
- Documented the validated runtimes and release scope in the [release record](docs/release.md).
