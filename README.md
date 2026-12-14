# Power Systems Coding Assistant

This project is an evidence-led coding assistant library for MATPOWER, pandapower, and PyPSA. It follows the [Coding Assistant Skill Framework](https://github.com/KupipiKuki/coding_assistant_framework_skill) and the catalog, retrieval, workflow, and validation patterns in the [OpenDSS/AltDSS](https://github.com/KupipiKuki/OpenDSS_AltDSS_Coding_Assist) and [WindMil Lua](https://github.com/KupipiKuki/milsoft_windmil_lua_coding_assist) reference projects.

## Project map

- [AGENTS.md](AGENTS.md) — instructions for assistants working in this repository
- [Implementation plan](docs/implementation_plan.md) — scope, phases, gates, and current gaps
- [Library package](power_systems_library/README.md) — package contents and retrieval
- [Skill instructions](power_systems_library/skill.md) — evidence-first workflow
- [Manifest](power_systems_library/manifest.json) — documentation targets, source check date, catalog inventory, and validation state
- [Source inventory](power_systems_library/references/sources.json) — official documentation and framework references
- [Platform catalog](power_systems_library/references/platforms.json) — platform scope and source links
- [Search tool](power_systems_library/tools/search_catalogs.py) — retrieve catalog entries with sources
- [MATPOWER guide](skills/matpower/SKILL.md)
- [pandapower guide](skills/pandapower/SKILL.md)
- [PyPSA guide](skills/pypsa/SKILL.md)

## Current status

This is a foundation release: platform guides and source inventory are present, but API catalogs, runnable example collections, target-runtime validation, and version compatibility testing are not complete. The manifest records these limits. The starter examples are not proof that generated models have run in MATLAB/Octave, pandapower, or PyPSA.
