# Power Systems Coding Assistant Library

## Purpose and status

A searchable, source-linked reference package for coding and development with MATPOWER, pandapower, and PyPSA. Release 0.1.1 provides task routing, source catalogs and runnable examples for the workflows listed in the [release record](../docs/release.md).

## Contents

- manifest.json: documentation targets, source date, inventory, validation levels, gaps, and next actions
- skill.md: evidence-first instructions for assistants
- references/sources.json: source records with publisher, URL, version scope, and access date
- references/platforms.json: platform descriptions, primary source IDs, and coverage status
- references/examples.json: runnable example records (dependencies, expected observables, execution status)
- references/troubleshooting.json: known-issue records linked to sources and tested examples
- schemas/records/: reusable record-kind schemas (platform, api, result, schema, workflow, api_surface)
- schemas/catalogs/: per-catalog schemas (platform catalogs, examples, troubleshooting, sources, fixtures, manifest)
- tools/search_catalogs.py: local, citation-preserving search over declared catalogs; `--check` runs the integrity checks (delegates to validate_catalogs.py)
- tools/validate_catalogs.py: package integrity checks for catalog paths, IDs, and source links
- tools/run_audit.py: run every catalogued example with verified runtime pins and the registered numerical baselines
- validation/: exact Python dependency versions for the two audited Windows x64 environments

## Search

From the repository root:

    python power_systems_library/tools/search_catalogs.py MATPOWER --detail
    python power_systems_library/tools/search_catalogs.py power flow --kind platform
    python power_systems_library/tools/search_catalogs.py PyPSA --json
    python power_systems_library/tools/search_catalogs.py PQSUM --exact --detail --platform MATPOWER --version 8.1
    python power_systems_library/tools/search_catalogs.py --kind example --platform PyPSA --evidence Observed-working --json

For troubleshooting, use the issue catalog with the platform filter.

    python power_systems_library/tools/search_catalogs.py island --kind issue --platform pandapower --json

Filters combine with AND. Matching for platform, evidence, kind and the exact version-scope field is case-insensitive. Use a query without --exact for concept search. A broad platform record may lack a record-level version field and will then be excluded by --version.

Search results include source IDs and URLs. A source link is a research pointer, not evidence that every related behavior has been verified.

## Python API and Grid contract records

Use `--exact --detail` with a qualified symbol to see the pinned
documentation and tagged implementation. Use `--kind api_surface` for the
generated inventory or search the curated API and result records to see
the usage notes and scoped contracts. A `passed` contract links to its
executable checks. The [API expansion report](../docs/validation/python_api_expansion.md)
records the inventory scope and how to reproduce the checks.

## Evidence and validation

The library uses framework evidence labels: Official-current, Official-versioned, Observed-working, Example-only, Inferred, and Unverified.

Use the [audit setup guide](../docs/audit_reproduction.md) to reproduce all examples and baseline checks from a clean checkout. Use [run_fixtures.py](tools/run_fixtures.py) to replay only the numerical [baselines](fixtures/baselines.json).
