# Power Systems Coding Assistant Skill

## Supported scope

This skill covers coding and development tasks for MATPOWER in MATLAB or GNU Octave, pandapower in Python, and PyPSA in Python. The initial source scope is the official documentation endpoints and repository references in manifest.json. Documentation pages may evolve independently of installed package versions. Establish the user's exact version when an API or result is version-sensitive. The release record at docs/release.md lists the examples and environments validated for this release.

## Route the task

- MATPOWER case data, runpf, rundcpf, runopf, options, MOST, or MP-Opt-Model: use skills/matpower/SKILL.md.
- pandapower networks, element tables, runpp, OPF, time series, diagnostics, state estimation, or short circuit: use skills/pandapower/SKILL.md.
- PyPSA networks, snapshots, component tables, power flow, optimization, storage, sector coupling, or planning: use skills/pypsa/SKILL.md.
- For conversion or comparison, use both platform guides and state mapping, units, sign conventions, indexing changes, and unsupported equivalents.

## Required evidence workflow

1. Identify platform, task, installed version, language/runtime, and relevant solver when needed.
2. Search this package for exact API names, fields, concepts, examples, and known issues:
   
       python power_systems_library/tools/search_catalogs.py QUERY --detail --platform PLATFORM --version VERSION

3. Resolve each relevant source_id in references/sources.json. Open primary documentation at the section applicable to the user's version.
4. If a needed signature or behavior is not catalogued, consult official versioned docs or source. Do not infer it from a similarly named API.
5. State evidence level and unresolved gaps. Until an example has a recorded target run, label it example-only or unverified rather than observed-working.

## Modeling and code rules

- Preserve the requested tool's native syntax and data model.
- Check units, bases, sign conventions, bus identifiers/indices, reference/slack setup, element status, connectivity, limits, and solver requirements as appropriate.
- Distinguish AC power flow, DC or linearized power flow, OPF, and capacity expansion.
- For multi-period analysis, make time resolution, snapshot weighting, chronology, and boundary conditions explicit.
- Inspect solver termination, convergence, constraint violations, and result plausibility before interpreting outputs.
- For cross-tool conversions, state assumptions and unsupported mappings.
- Prefer a minimal reproducible example. State dependencies, solver requirements, and validation steps.

## Reporting and maintenance

Report changed files, sources consulted, assumptions, and validation level. Static review, catalog validation, isolated execution, and target-application execution are distinct claims.

When extending the library, update source records, catalogs, schemas, retrieval behavior, examples, and manifest together. Record versions and access dates. Use docs/implementation_plan.md for phase and release gates.
