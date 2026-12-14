# Repository instructions

Use this repository as a versioned, evidence-led coding assistant library for MATPOWER, pandapower, and PyPSA.

1. Read power_systems_library/skill.md and power_systems_library/manifest.json before giving platform-specific coding guidance.
2. Search power_systems_library/references/ before using an API name, signature, field, default, solver behavior, or version claim. Run: python power_systems_library/tools/search_catalogs.py QUERY --detail
3. Resolve source IDs to sources.json; cite source title, URL, applicable version, and access date. Catalog presence does not imply runtime validation.
4. Keep MATLAB/Octave MATPOWER, Python pandapower, and Python PyPSA namespaces and data models distinct.
5. Record uncertainty as a gap. Never promote inferred or example-only behavior to observed-working.
6. When adding reference data, preserve provenance, exact version scope, and evidence level. Prefer official docs, release notes, schemas, source code, and reproducible examples.
7. Distinguish static review, catalog validation, code execution, and target-application validation in every report.
8. Keep scope and phase status current in docs/implementation_plan.md and power_systems_library/manifest.json.
