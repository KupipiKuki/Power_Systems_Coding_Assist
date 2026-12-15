# Implementation handoff for Luna

**Ready to start:** P1, the MATPOWER AC power flow pilot. The [implementation plan](implementation_plan.md) defines scope and release gates. Read [AGENTS.md](../AGENTS.md), the [skill](../power_systems_library/skill.md), and the [manifest](../power_systems_library/manifest.json) first.

## First work package

1. Use the existing platform search to find MATPOWER sources. Start with the 8.1 documentation target recorded in the plan. Confirm the exact upstream release or commit and locate official reference entries for case loading, AC power flow, case format, and result status. Record source IDs, section links, applicable version, access date, and evidence level. Separately record which local MATLAB or Octave runtimes are available.
2. Build a narrow catalog covering case loading, the AC solver call, the case fields used by the example, and solver success and bus voltage readback. Reuse the existing `records` envelope. Add record schemas for the kinds introduced by this slice and register the catalog and schema paths in the manifest. Keep the existing platform lookup working.
3. Add one example and workflow using the upstream bundled `case9` by name, with native MATPOWER setup instructions. Show how to check solver success before reading voltage magnitude, and how to identify buses by ID. Link the workflow, example, catalog records, and sources. Document dependencies, expected outcomes, and the example's execution status. A convergence and finite-voltage check demonstrates a smoke run. Store numerical goldens only after recording an exact environment and a reproducible baseline with tolerances.
4. Implement the catalog checks needed for this slice. Run the checks listed below. If no target runtime is available, finish the source review and package checks, mark runtime execution `not-run` with the reason, and record the command and environment needed to close the gap.
5. Update the manifest and plan with the outcome. Report changed paths, source IDs, commands and results, any unresolved discrepancies, and whether the shared schema is ready to reuse for pandapower and PyPSA.

## Review criteria

- A reviewer can search for `runpf` with `--exact --detail` and find the documented signature, applicable version, result behavior, source section, and an example pointer. A concept lookup for AC power flow finds the pilot records. The existing `MATPOWER --exact --detail` lookup still finds the platform record.
- The catalog checker passes for the committed records and rejects duplicate IDs, a missing required record field, and an unresolved source or example reference in scratch data. Preserve the current JSON search output contract.
- The workflow and example use an official release or commit pin, identify prerequisites, and describe success and failure. Record the actual runtime and solver for any executed run. An unavailable runtime leaves release validation pending and does not block review of the catalog design.

Run these from the repository root after implementing the slice.

```text
python power_systems_library/tools/validate_catalogs.py
python power_systems_library/tools/search_catalogs.py MATPOWER --exact --detail
python power_systems_library/tools/search_catalogs.py runpf --exact --detail
python power_systems_library/tools/search_catalogs.py "AC power flow" --json
```
