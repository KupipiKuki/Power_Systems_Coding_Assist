# Owner Decision Log

Numbered record of owner decisions for this repository, mirroring the
OpenDSS/AltDSS reference convention (e.g. "decision 17"). Decisions are cited by
number across audits, handoffs, and reports. New decisions are appended at the
bottom; entries are not renumbered or rewritten after the fact — a reversed
decision gets a new number that supersedes the old one.

Format: `D<n>` · date · decision · rationale · references.

---

- **D1** · 2026-12-21 · Tag release `v0.1.1` at the acceptance commit (`b9aa92c`)
  and merge the feature branch `codex/power-systems-0.1.1` into `main`.
  Rationale: a release must be immutable and recoverable; the reference project
  tags at owner acceptance. References: defect report A1/A2, Rec 1.

- **D2** · 2026-12-21 · Add `.gitattributes` (`* text=auto`) and normalize all
  tracked text files to pure LF. Rationale: mixed CRLF/LF caused noisy diffs and
  merge conflicts; the reference project's blobs are pure LF. References:
  defect report D1, Rec 6; commit `3fade05`.

- **D3** · 2026-12-21 · Decouple shared schemas: each catalog gets its own
  schema; the two `api_surface` schemas enforce their own `platform` as a
  constant; remove the shared `python_api_surface.schema.json`. Rationale: a
  schema change for one catalog must not silently revalidate another.
  References: defect report B6, Rec 5; commit `11c4472`.

- **D4** · 2026-12-21 · Extract the three `issue` records from `core_p4.json`
  into a dedicated `references/troubleshooting.json` with its own
  `troubleshooting.schema.json`. Rationale: `release.md` referred to "the issue
  catalog" as if distinct when it was not. References: defect report B4, Rec 7;
  commit `11c4472`.

- **D5** · 2026-12-21 · Keep the intentional pandapower `/latest/` `4.0.0`
  source label (a moving documentation channel) distinct from the pinned-tested
  `3.5.6`; reword `version_scope` to state that distinction and strip the
  redundant embedded access date (the date stays in the separate `accessed`
  field). Rationale: provenance must not be falsified, but the moving-channel vs
  pinned-tested distinction should be explicit; fixes a doubled-`accessed`
  search-print wart. References: commit `8a53d41`; platforms.json known_gaps.

- **D6** · 2026-12-21 · Bring `sources.json` and `fixtures/baselines.json` under
  schema governance (Rec 4): add `sources.schema.json` and `fixtures.schema.json`,
  declared via additive top-level manifest keys (`sources`, `sources_schema`,
  `fixtures_schema`) and enforced in `validate_catalogs.py`. Deliberately do
  **not** add them to `manifest.catalogs`: fixtures lacks a `records` array, and
  sources would leak into search results. Rationale: governance without changing
  retrieval semantics. References: defect report B1/B2, Rec 4; commit `3c95517`.

- **D7** · 2026-12-21 · Extract the 11 `example` records from the five platform
  catalogs into a dedicated `references/examples.json` with its own
  `examples.schema.json`; remove the now-dead `example` kind/allOf from the
  source schemas. Move verified verbatim (byte-identical fields). References:
  defect report B3, Rec 7; commit `c1b3b5c`.

- **D8** · 2026-12-21 · Require a `Model (loaded)` field (exact loaded model
  name/ID, not just the CLI/host) in the QA/QC report template, and extract the
  standing `docs/handoffs/QA_QC_Template.md`. Rationale: cross-model independence
  must be verifiable; a host name is not a model. References: commits `b4bde35`,
  `1fd2e4a`.

- **D9** · 2026-12-21 · Apply QA/QC round-1 findings: QA1 (constrain
  `troubleshooting.schema.json` `platform` to the MATPOWER/pandapower/PyPSA enum)
  and QA2 (remove the dead `issue` kind from `core_p4.schema.json`). References:
  `docs/handoffs/QA_QC_Round1_Report.md`; commit `6058e73`.

- **D10** · 2026-12-22 · Apply QA/QC round-2 findings: QA6 (remove the four
  now-dead example-only properties `file`/`dependencies`/`expected_observables`/
  `execution_status` from the five source-catalog item schemas) and QA7 (document
  the dedicated `examples.json` and `troubleshooting.json` catalogs in the package
  README). References: `docs/handoffs/QA_QC_Round2_Report.md`; commit `f0e7926`.

- **D11** · 2026-12-22 · Rec 3: `search_catalogs.py --check` **delegates** to
  `validate_catalogs.py` (single source of truth for integrity) rather than
  re-implementing drift checks. Rationale: unlike OpenDSS, this repository has no
  denormalized derived index (declared counts / embedded id lists) for a `--check`
  to re-derive, and `validate_catalogs.py` already enforces reference integrity;
  duplicating that logic would drift. `--check` exits non-zero naming stale
  records and rejects query filters. References: defect report C1, Rec 3.

- **D12** · 2026-12-22 · Rec 2: establish the review-gate process artifacts —
  `docs/audits/` (naming convention), this decision log, and
  `docs/review_gate.md`. Rationale: the reference project gates every package
  with independent QA/QC and architect re-derivation; this repository had only
  self-authored validation reports. References: defect report A3, Rec 2.

- **D13** · 2026-12-22 · Defer as low-severity / out-of-scope for the bounded
  remediation rounds: E1 (duplicate `p4_core_workflows.md` filename across
  `docs/validation/` and `docs/workflows/`), E2 (root `SKILL.md` vs
  `power_systems_library/skill.md` overlap), QA3 (decoupled schemas duplicate
  structure rather than using `$ref`), QA4 (unticked Phase-2 checkbox in
  `docs/implementation_plan.md`). Rationale: kept visible as known gaps rather
  than expanded mid-round. References: QA_QC round-1/round-2 reports.

- **D14** · 2026-12-22 · Working agreement: use bounded QA/QC rounds with an
  independent cross-model reviewer whose exact loaded model ID is recorded
  (rounds 1–2 used `deepseek-v4-1-flash-1017`); the coding agent commits locally
  and the owner runs `git push` (the agent's push is gated). Rationale: keeps
  review independent and the diff reviewable. References: `docs/handoffs/`.

- **D15** · 2026-12-22 · Round-3 QA/QC (`docs/handoffs/QA_QC_Round3_Report.md`)
  returned **PASS** with three optional findings. Owner disposition: **applied**
  R3-2 (clarified the `docs/audits/README.md` vs `docs/review_gate.md`
  report-location wording) and R3-3 (reject `--limit` in `--check` mode);
  **deferred** R3-1 (owner model-note on the Round-1 base report, plus confirming
  the exact model slug via `/model` — pending owner action, as the agent cannot
  see its own loaded model). Rationale: R3-2/R3-3 are safe in-scope fixes; R3-1
  touches a base review artifact and needs an owner-side model check.
  References: `docs/handoffs/QA_QC_Round3_Report.md`.

- **D16** · 2026-12-22 · Rec 8 (record-level schemas) implemented as centralized,
  platform-agnostic, composable record schemas plus validator kind-dispatch.
  Record schemas live in `schemas/records/` and are **platform-agnostic** (no
  `platform` const — a shared kind schema spans platforms; the const stays in each
  catalog) and **composable** (`additionalProperties: true` — catalogs are
  heterogeneous, e.g. `io_contract`/`installed_signature`, so a strict
  `platform.schema.json` clone would reject valid fields). Mixed-kind catalogs
  got a thin kind layer (distinctive fields); single-kind `api_surface` got a
  self-contained schema. The validator applies a record's kind-schema on top of
  its catalog base via a manifest `record_schemas` mapping; the duplicated inline
  `allOf` blocks were removed from the five platform catalogs and the two
  `api_surface` catalogs were slimmed to their `platform` and `kind` consts
  (the `kind` invariant was restored per round-4 finding R4-1 after the initial
  slim dropped it). This also
  reduces the schema duplication noted in QA3 (without `$ref`, which the stdlib
  validator does not support). Done in two verified commits (additive checkpoint,
  then dedup). References: defect report B5, Rec 8; commits `8f6a1b4` + dedup.

- **D17** · 2026-12-22 · Round-4 QA/QC (`docs/handoffs/QA_QC_Round4_Report.md`)
  returned **PASS WITH FINDINGS**. Disposition: **R4-1** (Medium, required) —
  the `api_surface` slim had dropped the `kind` invariant, so a record with a
  missing/misspelled `kind` bypassed the whole api_surface contract with a green
  validator; **fixed** by restoring `kind` as required+const in both
  `api_surface` catalog bases (a pure addition, verified by negative tests and a
  clean-tree pass). **R4-3** (Info) — **applied** (D16 wording now names the
  `kind` const). **R4-2** (Info, recommended) — **deferred** to a focused
  follow-up: reporting unmapped/missing `kind` is a validator behavior change
  with false-positive risk (sources have no `kind`; platform/example/issue are
  validated by their catalog schemas) and needs dedicated verification. The
  reviewer assessed the Rec 8 design (platform-agnostic, composable record
  schemas; additive dispatch) as sound. References:
  `docs/handoffs/QA_QC_Round4_Report.md`.

- **D18** · 2026-12-22 · Owner confirmed the reviewer model as **DeepSeek V4.1
  Flash (Mistral Hosted)**, provider `mistral` (API base `https://api.mistral.ai/v1`),
  from the reviewer session statistics footer. This completes the model-identification
  documentation for round-3 finding **R3-1** (a clearly-marked owner note was appended
  to `docs/handoffs/QA_QC_Round1_Report.md`, which previously named no model). The
  exact slug `deepseek-v4-1-flash-1017` remains owner-asserted (D14) but is not
  footer-confirmed (the footer prints the display name only). References: owner-provided
  session statistics; `docs/handoffs/QA_QC_Round1_Report.md` owner note.

- **D19** · 2026-12-22 · **R4-2 implemented** (supersedes the deferral in D17 — owner
  elected to proceed with the follow-up items). `validate_catalogs.py` now reports a
  record whose `kind` is not constrained by any mechanism: it flags when no kind layer
  was dispatched (kind not in `record_schemas`) AND the catalog base does not itself
  constrain `kind` (no `const`/`enum` on `items.properties.kind`), and separately when
  `kind` is missing and the catalog does not require it. The guard is deliberately
  conditioned so it is **dormant on all current catalogs** (every catalog either
  dispatches a kind layer or constrains `kind` via const/enum) — verified zero false
  positives on the clean tree — and fires only for the R4-1 danger class (a catalog that
  leaves `kind` unconstrained with no record schema). Verified by in-memory negative
  tests (guard fires for unconstrained-catalog + wrong/missing kind; dormant when the
  catalog constrains `kind`, avoiding double-reporting). References: round-4 finding
  R4-2; `power_systems_library/tools/validate_catalogs.py`.

- **D20** · 2026-12-22 · **R5-1 fixed** (supplements D19; addresses round-5 findings
  R5-1/R5-2). The kind-dispatch lookup is now hash-guarded — only string kinds are looked
  up in `record_schemas`, so an unhashable `kind` (list/dict) reports a clean problem
  instead of crashing with `TypeError: cannot use 'list' as a dict key`. The R4-2 guard was
  widened to report any present `kind` that has no record schema and is not catalog-
  constrained (including non-string kinds), so mistyped kinds are loud rather than silently
  skipped. Verified: clean tree still passes (zero false positives); non-string kinds now
  report cleanly; the R4-2 danger class still fires. This keeps the decision log aligned
  with the code per R5-2 (appended rather than rewriting D19, per the log's rule).
  References: round-5 findings R5-1/R5-2; `power_systems_library/tools/validate_catalogs.py`.

- **D21** · 2026-12-22 · **E1 (Rec 9) resolved** (supersedes D13's deferral of E1). The two
  `p4_core_workflows.md` files are distinct documents (a validation report vs a workflow
  guide) that shared a basename. Renamed `docs/validation/p4_core_workflows.md` to
  `docs/validation/p4_core_workflows_report.md` to remove the basename collision, and
  updated all references to it (implementation_plan, manifest, examples.json ×6,
  p5_release_checks, and the workflow-guide cross-ref). The workflow guide
  (`docs/workflows/p4_core_workflows.md`) keeps its name. Verified: no active references to
  the old name remain (only a historical handoff snapshot), the new name resolves, and
  `validate_catalogs.py` passes. Tools/tests do not consume the `workflow_path`/
  `validation_report` reference fields, so the rename carries no tooling risk.
  References: defect report E1/Rec 9.

- **D22** · 2026-12-22 · **Process tweak — reviewer hand-off discipline.** Added a
  "Reviewer hand-off discipline" clause to `docs/handoffs/QA_QC_Template.md` clarifying
  that the reviewer RETURNS the report and does NOT commit it, edit source files, or
  revise their own report; the OWNER commits the report verbatim and applies fixes in
  separate commits. Motivation: in rounds 3–5 the reviewer committed and self-revised
  its own report, deviating from the intended owner-commits-verbatim flow. References:
  `docs/handoffs/QA_QC_Template.md`; round 3–5 reports.
