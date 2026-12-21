---
name: power-systems-coding-assistant
description: Evidence-led coding assistance for MATPOWER, pandapower, and PyPSA. Use for model construction, debugging, power flow, optimization, time series, conversions, and result interpretation.
---

# Power Systems Coding Assistant

Read AGENTS.md and power_systems_library/skill.md for repository rules and evidence workflow. Check power_systems_library/manifest.json for version scope and validation status before making version-sensitive claims.

Route requests to the platform guide:
- MATPOWER: skills/matpower/SKILL.md
- pandapower: skills/pandapower/SKILL.md
- PyPSA: skills/pypsa/SKILL.md

Search current structured references with:

    python power_systems_library/tools/search_catalogs.py QUERY --detail

For pandapower 3.5.6 or PyPSA 1.4.0, look up the exact qualified symbol first. The
API inventory links pinned documentation and tagged source. A matching curated
Grid record adds a call pattern, usage note, and scoped `io_contract`.

    python power_systems_library/tools/search_catalogs.py pandapower.create_switch --exact --detail
    python power_systems_library/tools/search_catalogs.py pypsa.Network.add --exact --detail

Read the [API expansion and verification record](docs/validation/python_api_expansion.md)
for tested profiles and evidence. Put the applicable argument, result, unit,
and edge-case obligations in the requested function's visible instructions.

Use --platform, --version, --kind and --evidence to narrow searches. The release record in docs/release.md lists validated workflows and runtimes. Consult the version-specific documentation for behavior beyond the catalog.
