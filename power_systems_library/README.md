# Power Systems Coding Assistant Library

## Purpose and status

A searchable, source-linked reference package for coding and development with MATPOWER, pandapower, and PyPSA. This package is at foundation status. It provides task routing and platform scope; it does not yet claim comprehensive API coverage or runtime-tested examples.

## Contents

- manifest.json: documentation targets, source date, inventory, validation levels, gaps, and next actions
- skill.md: evidence-first instructions for assistants
- references/sources.json: source records with publisher, URL, version scope, and access date
- references/platforms.json: platform descriptions, primary source IDs, and coverage status
- schemas/: initial JSON Schemas for platform records and manifest
- tools/search_catalogs.py: local, citation-preserving search over declared catalogs
- tools/validate_catalogs.py: package integrity checks for catalog paths, IDs, and source links

## Search

From the repository root:

    python power_systems_library/tools/search_catalogs.py MATPOWER --detail
    python power_systems_library/tools/search_catalogs.py power flow --kind platform
    python power_systems_library/tools/search_catalogs.py PyPSA --json

Search results include source IDs and URLs. A source link is a research pointer, not evidence that every related behavior has been verified.

## Evidence and validation

The library uses framework evidence labels: Official-current, Official-versioned, Observed-working, Example-only, Inferred, and Unverified.

The current package has no target-runtime execution results. See manifest.json and docs/implementation_plan.md for exact gaps and planned gates.
