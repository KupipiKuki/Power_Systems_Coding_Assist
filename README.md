# Power Systems Coding Assistant

This project is an evidence-led coding assistant library for MATPOWER, pandapower, and PyPSA. It follows the [Coding Assistant Skill Framework](https://github.com/KupipiKuki/coding_assistant_framework_skill) and the catalog, retrieval, workflow, and validation patterns in the [OpenDSS/AltDSS](https://github.com/KupipiKuki/OpenDSS_AltDSS_Coding_Assist) and [WindMil Lua](https://github.com/KupipiKuki/milsoft_windmil_lua_coding_assist) reference projects.

## Project map

- [AGENTS.md](AGENTS.md) — instructions for assistants working in this repository
- [Implementation plan](docs/implementation_plan.md) — scope, phases, gates, and current gaps
- [Luna's implementation handoff](docs/luna_handoff.md) — first work package and review criteria
- [Pandapower two-bus pilot](docs/workflows/pandapower_two_bus_acpf.md) — balanced AC power flow and island diagnosis
- [PyPSA pilot](docs/workflows/pypsa_power_flow_dispatch.md) — nonlinear AC power flow and weighted economic dispatch
- [Core workflows](docs/workflows/p4_core_workflows.md) — DC power flow, AC OPF, time series, storage, capacity expansion, and quantity mapping
- [Library package](power_systems_library/README.md) — package contents and retrieval
- [Skill instructions](power_systems_library/skill.md) — evidence-first workflow
- [Manifest](power_systems_library/manifest.json) — documentation targets, source check date, catalog inventory, and validation state
- [Source inventory](power_systems_library/references/sources.json) — official documentation and framework references
- [Platform catalog](power_systems_library/references/platforms.json) — platform scope and source links
- [Search tool](power_systems_library/tools/search_catalogs.py) — retrieve catalog entries with sources
- [MATPOWER guide](skills/matpower/SKILL.md)
- [pandapower guide](skills/pandapower/SKILL.md)
- [PyPSA guide](skills/pypsa/SKILL.md)

- [MATPOWER radial distribution example](docs/workflows/matpower_distribution.md)
- [Release 0.1.1](docs/release.md) and [changelog](CHANGELOG.md)
- [Independent audit setup](docs/audit_reproduction.md) — locked dependencies and the command to run all 11 examples
- [Review gate](docs/review_gate.md) — independent review process, roles, and evidence levels
- [Owner decision log](docs/decisions.md) — numbered, citable owner decisions
- [Audits](docs/audits/README.md) — independent QA/QC and architect review artifacts

## Python API and Grid I/O documentation

The Python catalogs index 403 pandapower 3.5.6 symbols and 681 PyPSA 1.4.0
symbols. The 17 scoped Grid contracts carry usage notes and their Windows
CPU and WSL Bubblewrap receipts. Use the qualified symbol or record ID
with `search_catalogs.py --exact --detail`.
[Inventory and I/O verification](docs/validation/python_api_expansion.md)

## Current status

Version 0.1.1 includes runtime-checked workflows for MATPOWER, pandapower and PyPSA. The release record lists the tested environments and scope. The [P5 validation report](docs/validation/p5_release_checks.md) describes numerical baseline replay and the Codex smoke check.
