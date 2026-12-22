# Review Gate

This repository is evidence-led: a claim is only as strong as the review behind
it. The review gate defines when independent review is required, who performs it,
and which artifacts it produces. It mirrors the OpenDSS/AltDSS reference project
(decision D12) and closes the gap that this repository previously relied only on
self-authored `docs/validation/` reports (defect A3).

## When the gate applies

A review gate is required before a work package or remediation round is treated
as accepted, and before any release is tagged. Small, purely mechanical changes
(e.g. a line-ending normalization) may be verified with a mechanical diff check
instead of a full round, but the check and its result are still recorded.

## Roles

- **Coder / owner** — implements the change and writes the self-audit. Cannot
  mark their own work accepted.
- **Independent QA/QC reviewer** — a separate party (and, where cross-model
  independence matters, a different model) from the coder. Records the exact
  loaded model name/ID, not just the CLI/host.
- **Architect** — independently re-derives counts, references, and claims from
  the catalogs rather than trusting the coder's summary.
- **Owner** — dispositions findings and makes acceptance/version/tag decisions.

## Flow

```
code + self-audit  →  handoff  →  independent QA/QC report  →  architect re-derivation
        ↑                                          │
        └──────────── owner dispositions findings ──┘
                              │
                        owner acceptance → tag
```

1. **Code + self-audit.** The coder implements the change and records a self-audit
   (`<phase>_<subject>_audit.md` in `docs/audits/`).
2. **Handoff.** The coder writes a bounded handoff in `docs/handoffs/` stating the
   change list, copy-paste verification commands, expected results, an explicit
   deferred-items list, and caveats. `docs/handoffs/QA_QC_Template.md` is the
   standing template for QA rounds.
3. **Independent QA/QC.** The reviewer runs the commands, adds their own negative
   tests, and returns a report with a verdict: PASS / PASS WITH FINDINGS / FAIL.
   Round-based QA/QC reports (`QA_QC_Round<N>_Report.md`) are filed in
   `docs/handoffs/`; package-level reports (`..._qaqc.md`) are filed in
   `docs/audits/` per its naming convention. The reviewer records findings, not
   edits — reviewers do not modify source files.
4. **Architect re-derivation.** For release-significant packages, an architect
   independently recomputes the claims (`..._architect_audit.md`).
5. **Disposition + acceptance.** The owner dispositions each finding (accept /
   defer / reject), applies accepted fixes in a separate commit, and records the
   decision in `docs/decisions.md`. Only the owner tags a release.

## Artifacts

| Artifact | Location | Purpose |
| --- | --- | --- |
| Handoff (instructions to reviewer) | `docs/handoffs/` | Bounded scope, commands, expected results, deferrals |
| QA/QC template | `docs/handoffs/QA_QC_Template.md` | Standing reusable round template |
| Self-audit / QA/QC / architect report | `docs/audits/` | Reviewer artifacts (see `docs/audits/README.md`) |
| Owner decision log | `docs/decisions.md` | Numbered, citable decisions |
| Validation reports | `docs/validation/` | Runtime/example evidence per platform |

## Evidence levels

Every report must distinguish the validation level actually performed, per the
repository instructions: static review, catalog validation (e.g.
`validate_catalogs.py`, `search_catalogs.py --check`), code execution, and
target-application validation (running on MATPOWER/pandapower/PyPSA runtimes).
Catalog presence does not imply runtime validation, and inferred or example-only
behavior must not be promoted to observed-working.
