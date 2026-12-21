# Implementation Plan

Planning is complete. Implementation starts with [Luna's P1 handoff](luna_handoff.md). The foundation already has platform guides, a source inventory, and a platform search command. The work packages below define the path to a first release.

P1 has delivered the MATPOWER 8.1 case9 catalog, workflow and example. Package and retrieval checks passed on WinPython 3.14.7. The case9 target smoke run passed with warnings on GNU Octave 11.3.0 and MATPOWER 8.1. See the [P1 validation report](validation/p1_matpower_case9.md).

P2 has delivered the pandapower 3.5.6 two-bus catalog and workflow. Package, retrieval, balanced AC power flow and island diagnosis checks passed. See the [P2 validation report](validation/p2_pandapower_two_bus.md).

P3 delivered the PyPSA 1.4.0 AC power flow and economic dispatch catalog and examples. Catalog and retrieval checks passed. Both AC snapshots converged and HiGHS returned the expected dispatch and weighted objective. See the [P3 validation report](validation/p3_pypsa_power_flow_dispatch.md).

P4 delivered six core workflows and the cross-tool quantity mapping. All six runtime checks passed. See the [P4 validation report](validation/p4_core_workflows.md).

P5 packaged release 0.1.0, added search filters and five replayable baselines, and verified repository skill routing in Codex. It also added the MATPOWER case33bw radial distribution workflow. See the [release record](release.md) and [P5 validation report](validation/p5_release_checks.md).

## First release scope and sequence

Distribute the library as a repository containing assistant instructions, local catalogs, workflows, examples, and a Python retrieval CLI. Use one pinned release per platform for the first validation pass. MATPOWER 8.1 is the initial documentation target. Use Octave as the first MATPOWER runtime if available and record MATLAB separately if it is exercised. P2 uses the published pandapower 3.5.6 release and its versioned documentation. P3 uses the published PyPSA 1.4.0 release and its versioned documentation. These are planning targets. Record actual package, interpreter, runtime, and solver versions in the manifest and validation reports.

| Package | Depends on | Deliverable and acceptance |
| --- | --- | --- |
| P1. MATPOWER pilot | Foundation | Deliver the catalog, workflow, and example for AC power flow on the bundled case9. Establish source and example references, catalog checks, and exact lookup. Use the handoff criteria for review. |
| P2. pandapower pilot | P1 catalog design | Deliver a minimal balanced two bus AC power flow covering construction, the reference supply, line and load units, convergence, and keyed result readback. Include one diagnostic workflow for a missing reference supply or an island. |
| P3. PyPSA pilot | P1 catalog design | Deliver a small network with separate nonlinear power flow and two snapshot dispatch examples. Document convergence per snapshot, solver termination, snapshot weighting, and the solver dependency. |
| P4. Core workflow expansion | P1–P3 | Add MATPOWER DC power flow and AC OPF, pandapower time series and OPF, and PyPSA storage dispatch and capacity expansion. Each workflow needs source-linked API and field records, an example, and an observable result check. Include a brief cross-tool mapping for common quantities, signs, and units. |
| P5. Retrieval, validation, and release | P4 | Complete kind, platform, version, and evidence filters, package checks, fixture baselines, and an assistant-host smoke task. Record package and solver versions, supported tasks, and validation results in the release record and changelog. |

MOST, advanced extensions, unbalanced and short circuit studies, state estimation, full network converters, and advanced PyPSA optimization remain candidates for later packages. Early platform guides may still route questions to upstream references for those topics.

## Data and review contract

- Retain stable platform-qualified IDs for new API and field records. Record kind, exact symbol, namespace or owning table, documented signature or field shape, units where applicable, version scope, evidence level, and links to relevant examples. Link each technical record to one or more source IDs and the relevant section, source path, or revision. Store source publisher, URL, version or revision, and access date in the source inventory.
- Keep example inputs small and redistributable. Record dependencies, run instructions, expected observables, and execution status. Use explicit units and tolerances for numerical assertions. A comparison across tools requires aligned formulation, inputs, conventions, and limits.
- Review each work package for source accuracy and package integrity. Track source review, schema and reference checks, retrieval checks, script execution, and target runtime execution separately. A first release claiming support for a workflow requires reproducible results for that workflow on its declared target. Keep an unavailable runtime or unresolved discrepancy visible in the release record and scope the support claim to the evidence.
- Keep paths relative to the relevant entry point. Catalog and schema paths in the manifest resolve from the package directory. Workflow and handoff paths in the project documentation resolve from the repository.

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
- [x] Record tested package/runtime versions and distribution constraints.
- Gate: distinguish documentation coverage from tested compatibility.

### Phase 1 — Source inventory and package foundation

- [x] Create project instructions, package README, skill instructions, and initial manifest.
- [x] Inventory official docs and reference projects with access dates.
- [x] Add initial platform records and source-linked search.
- [x] Confirm version-specific support scope using release notes and installed package metadata.
- Gate: every technical claim in catalogs resolves to a source and has an evidence label.

### Phase 2 — Normalize knowledge

- [ ] Define schemas for API, field/component, workflow, example, issue, and source records.
- [x] Build focused catalogs for each tool, preserving exact namespaces and version boundaries.
- [x] Add example records with source paths, dependencies, expected outcomes, and execution status.
- [x] Add cross-reference and troubleshooting records for the initial workflows.
- Gate: retrieve an exact API/field with signature, version, provenance, caveats, and relevant example.

### Phase 3 — Retrieval and skill behavior

- [x] Provide initial search over the platform catalog.
- [x] Add filters for version, evidence level, artifact kind, and platform.
- [ ] Add detail lookup and schema-backed alias handling if needed.
- [x] Review representative coding prompts against the skill instructions.
- Gate: symbol, field, example, format, and known-issue lookups return relevant records and citations.

### Phase 4 — Validation corpus

- [x] Select small, reusable test cases and record provenance.
- [x] Establish expected results and tolerances from authoritative sources or reproducible baselines.
- [x] Run examples in supported MATLAB/Octave, pandapower, and PyPSA environments where available.
- [ ] Add regression cases for known version-sensitive behavior.
- Gate: report each runtime and solver tested, validation layer completed, and remaining gap.

### Phase 5 — Release and maintenance

- [x] Add release record and changelog with version scope, source check date, validation state, and limitations.
- [x] Package and load the library in its intended assistant host.
- [x] Document manual release-note review in the release record.
- Gate: end-to-end retrieval and a representative task per platform pass at the highest available validation level.

## Release 0.1.1

Catalog troubleshooting records resolve to pinned sources and linked examples. Baseline validation rejects duplicate example ownership, repeated capture names and ambiguous output. The Python examples and four Python numerical baselines passed a fresh replay. The Octave lane carries forward the existing 8.1/11.3.0 evidence. See the [release record](release.md).

## NCM preparation

The pandapower two-bus example has a development regression baseline for source voltage, analytic receiving voltage, and the single isolated bus. Use the published example and baseline for reference and regression. Create independent case families for blind NCM evaluation.

## Current limits

- Coverage is limited to the named example workflows and the recorded runtime versions.
- MATLAB remains untested. MATPOWER runs may emit Octave cleanup diagnostics.
- The distribution example covers a balanced radial feeder. Three-phase and protection studies remain outside the release scope.

## Python API coverage extension

The [API expansion](validation/python_api_expansion.md) adds versioned source inventories and executable Grid contract coverage. Expand behavioral coverage only with targeted fixtures and keep source-only rows labeled in the inventory.
