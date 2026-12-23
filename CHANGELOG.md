# Changelog

## Unreleased

- Decoupled shared catalog schemas: `matpower_distribution`, `pandapower_api_surface`, and `pypsa_api_surface` now each have a dedicated schema (the api_surface schemas enforce their own `platform` as a constant); removed the shared `python_api_surface.schema.json`.
- Extracted the three `issue` records from `core_p4.json` into a dedicated `references/troubleshooting.json` catalog with its own `troubleshooting.schema.json`, registered in `manifest.json`.
- Added `.gitattributes` (`* text=auto`) and normalized all text files to LF line endings in the repository, matching the OpenDSS/AltDSS reference convention.
- Applied QA/QC round-1 hardening (findings QA1, QA2): constrained `troubleshooting.schema.json` `platform` to the `MATPOWER`/`pandapower`/`PyPSA` enum, and removed the dead `issue` kind from `core_p4.schema.json` now that issue records live in `troubleshooting.json`.
- Clarified `sources.json`: kept the intentional pandapower `/latest/` `4.0.0` label (moving channel vs pinned-tested 3.5.6) but reworded it to state that distinction explicitly, and removed the redundant embedded access date from `version_scope` in 9 entries (the date remains in the separate `accessed` field), fixing a doubled-`accessed` search-print wart.
- Added schema governance (Rec 4): new `sources.schema.json` and `fixtures.schema.json`, declared in `manifest.json` via `sources`/`sources_schema`/`fixtures_schema` and enforced in `validate_catalogs.py`; `manifest.schema.json` is now enforced through the shared stdlib validator. Negative tests confirm malformed source, manifest, and fixture data is rejected. (The `examples.json` extraction is split into its own follow-up round.)
- Extracted the 11 `example` records from the five platform catalogs into a dedicated `references/examples.json` catalog with its own `examples.schema.json` (registered in `manifest.json`); removed the now-dead `example` kind/allOf from the source catalog schemas. Move verified verbatim (all fields byte-identical); fixture cross-references, example_id resolution, and the one-record-per-example-file audit check all pass; negative tests confirm duplicate, mis-cased-platform, re-buried, and incomplete example records are rejected.
- Applied QA/QC round-2 hardening (findings QA6, QA7): removed the four now-dead example-only properties (`file`, `dependencies`, `expected_observables`, `execution_status`) from the items schemas of the five source catalogs (example data lives in `examples.schema.json`), and documented the dedicated `references/examples.json` and `references/troubleshooting.json` catalogs in the package README Contents list.
- Added `search_catalogs.py --check` (Rec 3): an integrity mode that delegates to `validate_catalogs.py` (single source of truth) and exits non-zero naming stale records; it rejects query filters. Unlike the OpenDSS reference, this repository has no denormalized derived index for a check to re-derive, so the existing validator remains the authority.
- Established the review-gate process artifacts (Rec 2): new `docs/audits/README.md` (audit artifact naming convention), `docs/decisions.md` (numbered owner decision log, seeded D1–D14), and `docs/review_gate.md` (roles, flow, and evidence levels), linked from the root README project map.
- Applied QA/QC round-3 findings (verdict PASS; decision D15): R3-3 — `search_catalogs.py --check` now rejects an explicit `--limit` (previously tolerated silently); R3-2 — clarified the `docs/audits/README.md` vs `docs/review_gate.md` report-location wording. R3-1 (Round-1 report model note + slug confirmation) deferred pending owner `/model` check.
- Added record-level kind schemas (Rec 8; decision D16): new platform-agnostic, composable `schemas/records/{api,result,schema,workflow,api_surface}.schema.json`; a manifest `record_schemas` mapping; and kind-dispatch in `validate_catalogs.py` that applies a record's kind-schema on top of its catalog base. The duplicated inline `allOf` kind-blocks were removed from the five platform catalogs and the two `api_surface` catalogs were slimmed to their `platform` const, centralizing each kind's definition in one reusable schema. Verified behavior-preserving (full regression + negative tests; the only diff is the intended transformation).
- Fixed round-4 finding R4-1 (decision D17): the `api_surface` slim had dropped the `kind` invariant, letting a record with a missing/misspelled `kind` bypass the api_surface contract with a green validator. Restored `kind` as required+const in both `api_surface` catalog bases (a pure addition). R4-3 doc wording applied; R4-2 (unmapped-kind guard) deferred to a focused follow-up.
- Closed round-3 finding R3-1 (decision D18): owner confirmed the reviewer model (DeepSeek V4.1 Flash, Mistral Hosted; provider `mistral`) and appended a clearly-marked owner note to the Round-1 report, which previously named no model. The exact model slug remains owner-asserted (display name only in the session footer).
- Implemented round-4 finding R4-2 (decision D19): `validate_catalogs.py` now reports a record whose `kind` is not constrained by any mechanism (no kind-layer dispatch AND no catalog `const`/`enum` on `kind`), so a missing/misspelled `kind` can no longer silently bypass validation. The guard is dormant on all current catalogs (zero false positives) and fires only for the R4-1 danger class.
- Fixed round-5 finding R5-1 (decision D20): hash-guarded the kind-dispatch lookup so a non-string `kind` (list/dict) reports a clean problem instead of crashing with a `TypeError`, and widened the R4-2 guard to report mistyped kinds. Verified zero false positives on the clean tree.
- Resolved E1 / Rec 9 (decision D21): renamed `docs/validation/p4_core_workflows.md` to `docs/validation/p4_core_workflows_report.md` to remove the basename collision with the distinct workflow guide, and updated all references to it.
- Process tweak (decision D22): added a "Reviewer hand-off discipline" clause to `docs/handoffs/QA_QC_Template.md` clarifying that reviewers return reports to the owner and do not commit or self-revise them; the owner commits reports verbatim.

## 0.1.1

- Added source-linked troubleshooting for MATPOWER convergence, pandapower supply islands, and PyPSA dispatch termination.
- Validate baseline capture names, measurement tolerances and unique example ownership before running the audit.

- Added a replayable pandapower two-bus voltage and islanding baseline for NCM preparation.

## 0.1.0

- Added source-linked examples across MATPOWER 8.1, pandapower 3.5.6, and PyPSA 1.4.0.
- Added MATPOWER's case33bw balanced radial distribution workflow and a cross-tool quantity mapping.
- Added combined search filters for kind, platform, version scope, and evidence label.
- Added replayable numerical baselines and a package check for catalog and fixture references.
- Added exact Windows x64 validation dependency locks and a single audit command covering all examples.
- Documented the validated runtimes and release scope in the [release record](docs/release.md).
