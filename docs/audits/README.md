# Audits

This directory holds package-level independent review artifacts produced under the
[review gate](../review_gate.md): self-audits, independent QA/QC reports, and
architect re-derivations, filed per the naming convention below.

> **Relationship to `docs/handoffs/`.** `docs/handoffs/` holds the *instructions
> sent to* a reviewer (handoffs) and the round-based `QA_QC_Round<N>_Report.md`
> files (Rounds 1–3), which predate this directory and remain there alongside
> their handoffs. This directory is for package-level `..._audit.md` /
> `..._qaqc.md` / `..._architect_audit.md` reports; new package reviews file their
> reports here.

## Artifact types

Three kinds of report are recorded here, mirroring the OpenDSS/AltDSS reference
project:

- `..._audit.md` — the coder's own self-audit of a package (source accuracy,
  package integrity, retrieval checks).
- `..._qaqc.md` — an independent QA/QC reviewer's report. The reviewer must be a
  separate party from the coder and must record the exact loaded model name/ID
  (see `docs/handoffs/QA_QC_Template.md`).
- `..._architect_audit.md` — an architect's re-derivation, independently
  recomputing counts, references, and claims from the catalogs rather than
  trusting the coder's summary.

Some packages also produce machine-readable evidence next to the report, such as
a `..._readback.json` property-readback matrix or a `..._report.json` comparison
result.

## Naming convention

```
<phase>_<subject>_<type>.md
```

- `phase` — the work package or phase identifier (e.g. `phase5`, `p2`).
- `subject` — the package or topic under review (e.g. `release`, `pandapower_two_bus`).
- `type` — one of `audit`, `qaqc`, `architect_audit`.

Example: `phase5_release_qaqc.md`, `p2_pandapower_two_bus_architect_audit.md`.

## Rule

A report is committed verbatim as the reviewer's artifact. The owner dispositions
any findings and applies accepted fixes in a separate commit; reviewers do not
edit source files directly. Every accepted decision is recorded in
[docs/decisions.md](../decisions.md).
