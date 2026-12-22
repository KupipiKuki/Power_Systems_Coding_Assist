# QA/QC Handoff — Remediation Round 1

- **Reviewer:** DeepSeek 4.1 Flash (independent QA/QC)
- **Prepared by:** Mistral Vibe (coding agent)
- **Branch under review:** `remediation/qaqc-round-1`
- **Base:** `main` @ `b9aa92c` (tagged `v0.1.1`, merged and pushed)
- **Date:** 2026-12-22
- **Repo:** `Power_Systems_Coding_Assist`

---

## 1. Purpose

Request independent QA/QC verification of two remediation commits that close
specific defects found when this repository was compared against the completed
OpenDSS/AltDSS reference project (released `v1.0.0`, tagged). The reference
project's committed blobs are pure LF and each of its catalogs has a dedicated
schema; this repository deviated in both respects.

## 2. Scope of this round

**In scope (verify these):**

| Rec | Defect | Fix |
| --- | --- | --- |
| 5 | Shared schemas coupled distinct catalogs (B6) | Dedicated schema per catalog |
| 6 | Mixed CRLF/LF line endings across all 68 text files (D1) | `.gitattributes` + normalize repo to LF |
| 7 | 3 `issue` records buried in `core_p4.json`; no dedicated catalog/schema (B4) | New `troubleshooting.json` + schema; `release.md` wording fixed |

**Deferred — do NOT report these as defects of this round** (scheduled for later rounds):

- Rec 2: independent review-gate process docs (`docs/audits/`, owner decision log).
- Rec 3: `search_catalogs.py --check` integrity mode.
- Rec 4: `sources.json` and `fixtures/baselines.json` schema governance.
- Rec 7 remainder: `examples.json` extraction (11 example records across 5 catalogs + fixture coupling).
- E1: `docs/validation/p4_core_workflows.md` vs `docs/workflows/p4_core_workflows.md` share a filename (they are two *distinct* documents — a validation report and a workflow guide — cross-referenced in ~18 places including validated catalog data; a naming smell, not a broken link).
- E2: overlapping skill-instruction layers (root `SKILL.md` ↔ `power_systems_library/skill.md`).

## 3. Changes to verify

### Commit 1 — `3fade05` — "Normalize line endings to LF and add .gitattributes" (mechanical)

- Added `.gitattributes` containing `* text=auto`.
- Normalized 48 tracked text files from mixed CRLF/LF to pure LF **in the repository blobs**.
- **No content was changed.** Verified at prepare time with `git diff --cached --ignore-cr-at-eol --stat`, which showed only the new `.gitattributes`.

### Commit 2 — `11c4472` — "Decouple catalog schemas and add dedicated troubleshooting catalog" (functional)

- **New schemas** in `power_systems_library/schemas/catalogs/`:
  - `matpower_distribution.schema.json` (was sharing `matpower_p1.schema.json`; `result` kind removed — the distribution catalog has no `result` records).
  - `pandapower_api_surface.schema.json` (was sharing `python_api_surface.schema.json`; `platform` is now `const: "pandapower"`).
  - `pypsa_api_surface.schema.json` (same shared source; `platform` is now `const: "pypsa"`).
  - `troubleshooting.schema.json` (new; `kind` const `issue`).
- **Removed** the now-unreferenced shared `python_api_surface.schema.json`.
- **New catalog** `power_systems_library/references/troubleshooting.json` holding the 3 `issue` records moved verbatim out of `core_p4.json` (which drops from 27 to 24 records).
- **`manifest.json`**: repointed the 3 decoupled catalogs to their own schemas; registered `troubleshooting` in both `catalogs` and `schemas`.
- **`docs/release.md`**: "The issue catalog" → names `power_systems_library/references/troubleshooting.json` explicitly.
- **`CHANGELOG.md`**: added an `Unreleased` section.

## 4. Verification commands

Run from the repository root on branch `remediation/qaqc-round-1`.

```bash
# (a) Package integrity — expect "PASS: catalog paths resolve, record IDs are unique, and source IDs resolve." exit 0
python power_systems_library/tools/validate_catalogs.py

# (b) The 3 issue records now resolve to the new catalog — expect 3 hits, each "Catalog: references/troubleshooting.json"
python power_systems_library/tools/search_catalogs.py issue --kind issue

# (c) Pre-existing retrieval still works — expect the runpf api record
python power_systems_library/tools/search_catalogs.py runpf --exact

# (d) Commit 1 is purely mechanical — expect ONLY .gitattributes listed (zero content diff elsewhere)
git show 3fade05 --ignore-cr-at-eol --stat

# (e) Repo blobs are pure LF after commit 1 — expect CRLF count 0
git cat-file blob HEAD:power_systems_library/manifest.json | grep -c $'\r'
```

Additional checks to perform by inspection:

1. **Decoupling is real (negative test).** In `pandapower_api_surface.schema.json`,
   `properties.records.items.properties.platform` must be `{"const": "pandapower"}`;
   in `pypsa_api_surface.schema.json` it must be `{"const": "pypsa"}`. A record whose
   `platform` does not match must be rejected. (At prepare time this was verified:
   a `platform: "pypsa"` record against the pandapower schema yields
   `platform must equal pandapower`.)
2. **Manifest consistency.** Every key in `manifest.json → catalogs` has a matching
   entry in `manifest.json → schemas`, and every referenced schema and catalog file exists.
3. **Issue move is verbatim.** `core_p4.json` contains no `kind: "issue"` records;
   `troubleshooting.json` contains exactly the 3 moved records with unchanged
   `id`, `summary`, `source_ids`, `example_ids`, `evidence_level`.
4. **No dangling reference.** Nothing still points at `python_api_surface.schema.json`.

## 5. Expected results

- `validate_catalogs.py` prints `PASS` and exits 0.
- Search returns the 3 issue records from `references/troubleshooting.json`.
- Commit 1 shows no content change when ignoring EOL; repo blobs are pure LF.
- Decoupled schemas enforce their own `platform` constant.
- All manifest catalog↔schema pairs resolve to existing files.

## 6. Notes and caveats for the reviewer

- **Judge line endings by repo blobs, not working-tree bytes.** This machine has
  `core.autocrlf=true`, so working-tree files may show CRLF while the committed
  blobs are LF. Use `git cat-file blob HEAD:<path>` (or `git show`) to inspect what
  is actually committed.
- `validate_catalogs.py` uses a **simplified custom validator** (a subset of JSON
  Schema: `required`, `const`, `enum`, `type` string/array, `minItems`, `allOf` if/then
  on `kind`), not a full `jsonschema` engine. Do not expect full Draft 2020-12 semantics.
- **Do not run `run_audit.py` end-to-end** — it requires the MATPOWER/Octave and
  pandapower/PyPSA target runtimes, which are not installed here. Its example-discovery
  logic (`audit_inventory`, which reads `manifest.json → catalogs`) was verified
  separately at prepare time: it still finds all 11 examples and 6 fixtures.
- The functional diff is small and self-contained (9 files, +425/−57 ignoring EOL).

## 7. QA/QC report template

> Reusable blank version for future rounds: see [`QA_QC_Template.md`](QA_QC_Template.md).

Please return your findings as `docs/handoffs/QA_QC_Round1_Report.md` (or reply inline)
using this shape:

```
Reviewer (name/handle):
Model (loaded) — REQUIRED: exact loaded model name/ID, not just the CLI/host.
Date:
Commits reviewed: 3fade05, 11c4472
Checks run and results (pass/fail per check in section 4):
Defects found (id, severity, file:line, description):
Verdict: PASS / PASS WITH FINDINGS / FAIL
Required corrections (if any):
```

**Model identification (required):** on the `Model (loaded)` line, state the exact
loaded model name/ID — do **not** write only the CLI/host name (e.g. "Mistral Vibe").
The host CLI and the loaded model are different things, and writing only the host
makes it impossible to tell which model actually performed the review. In Mistral
Vibe the loaded model is shown in the session-header line `Applied: model <id>`
(also available via `/help` or `/model`); copy that identifier verbatim
(e.g. `deepseek-v4-1-flash-1017`). Recording it makes cross-model independence
verifiable and prevents a host name being mistaken for the model.

A "PASS" requires every check in section 4 to succeed and no new defect introduced
by these two commits. Record any discrepancy as a finding rather than editing files
directly; the owner dispositions findings before merge.
