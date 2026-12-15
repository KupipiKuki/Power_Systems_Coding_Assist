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

Use --platform, --version, --kind and --evidence to narrow searches. The release record in docs/release.md lists validated workflows and runtimes. Consult the version-specific documentation for behavior beyond the catalog.
