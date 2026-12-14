# Implementation Plan

## Contract

Goal: provide a searchable, maintainable assistant reference library for developing power-system models in MATPOWER, pandapower, and PyPSA.

Users: engineers, analysts, and developers writing or reviewing models.

In scope: model construction, power flow, optimization, time series, diagnostics, troubleshooting, example generation, and cross-tool comparison/conversion.

Out of scope for the foundation: claiming universal compatibility, replacing official documentation, modifying production studies, or certifying engineering results.

## Framework pattern

The project adapts the linked Coding Assistant Skill Framework: exact platform/version scope, evidence labels, primary-source inventory, structured catalogs, retrieval with provenance, concise agent instructions, layered validation, and maintenance gates. It uses the OpenDSS/AltDSS and WindMil projects as examples of application-specific skills connected to catalogs, examples, workflows, and tools.

## Phases and gates

### Phase 0 — Define the contract

- [x] State tools, languages, user tasks, and initial scope.
- [x] Identify source repositories and official documentation endpoints.
- [ ] Record tested package/runtime versions and distribution constraints.
- Gate: distinguish documentation coverage from tested compatibility.

### Phase 1 — Source inventory and package foundation

- [x] Create project instructions, package README, skill instructions, and initial manifest.
- [x] Inventory official docs and reference projects with access dates.
- [x] Add initial platform records and source-linked search.
- [ ] Confirm version-specific support scope using release notes and installed package metadata.
- Gate: every technical claim in catalogs resolves to a source and has an evidence label.

### Phase 2 — Normalize knowledge

- [ ] Define schemas for API, field/component, workflow, example, issue, and source records.
- [ ] Build focused catalogs for each tool, preserving exact namespaces and version boundaries.
- [ ] Add example records with source paths, dependencies, expected outcomes, and execution status.
- [ ] Add cross-reference and troubleshooting records.
- Gate: retrieve an exact API/field with signature, version, provenance, caveats, and relevant example.

### Phase 3 — Retrieval and skill behavior

- [x] Provide initial search over the platform catalog.
- [ ] Add filters for version, evidence level, artifact kind, and platform.
- [ ] Add detail lookup and schema-backed alias handling if needed.
- [ ] Review representative coding prompts against the skill instructions.
- Gate: symbol, field, example, format, and known-issue lookups return relevant records and citations.

### Phase 4 — Validation corpus

- [ ] Select small, reusable test cases and record provenance.
- [ ] Establish expected results and tolerances from authoritative sources or reproducible baselines.
- [ ] Run examples in supported MATLAB/Octave, pandapower, and PyPSA environments where available.
- [ ] Add regression cases for known version-sensitive behavior.
- Gate: report each runtime and solver tested, validation layer completed, and remaining gap.

### Phase 5 — Release and maintenance

- [ ] Add release record and changelog with version scope, source check date, validation state, and limitations.
- [ ] Package and load the library in its intended assistant host.
- [ ] Establish manual or scheduled review of release notes; do not imply monitoring without an active process.
- Gate: end-to-end retrieval and a representative task per platform pass at the highest available validation level.

## Current limits

- API catalogs and troubleshooting records are not populated.
- The minimal platform catalog is source-linked but does not establish comprehensive API behavior.
- No MATPOWER, pandapower, or PyPSA package/runtime versions have been tested in this workspace.
- No solvers have been installed or validated.
- Starter snippets in skills/ are guidance examples only; they have not been executed here.
