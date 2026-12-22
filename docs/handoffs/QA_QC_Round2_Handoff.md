# QA/QC Handoff — Round 2: examples.json extraction

- **Reviewer (name/handle):** [fill in]
- **Model (loaded) — REQUIRED:** [exact loaded model name/ID — copy the `Applied: model <id>`
  session-header line, or check `/help` / `/model`. Do NOT write only the CLI/host name
  (e.g. "Mistral Vibe"); the host and the loaded model are different.]
- **Date:** 2026-12-22
- **Repo:** Power_Systems_Coding_Assist
- **Branch under review:** main
- **Base:** `3c95517` (Rec 4 schema governance — equals `origin/main`, already pushed)
- **Commit under review:** `c1b3b5c` — "Extract examples into a dedicated examples.json catalog (Rec 7 remainder)"
- **Prepared by:** Mistral Vibe (coding agent)

---

## 1. Purpose

Independent QA/QC of commit `c1b3b5c`, which extracts the 11 `example` records from five
platform catalogs into a dedicated `references/examples.json` catalog with its own schema.
This closes the "Rec 7 remainder" item from the structural defect report.

## 2. Scope

**In scope (verify these):**
- The `examples.json` extraction: 11 records moved **verbatim**, new `examples.schema.json`,
  manifest registration, and removal of the records from the source catalogs.
- Removal of the now-dead `example` kind + allOf rule from the 5 source catalog schemas.

**Deferred — do NOT report these as defects of this round:**
- Rec 2 (review-gate process docs), Rec 3 (`--check` mode), E1 (p4 filename collision),
  E2 (skill-instruction overlap), QA3 (schema duplication via copy not `$ref`), QA4 (plan checkbox).
- The Rec 4 governance commit `3c95517` is the **base** (already pushed) — it is not under review here.

## 3. Changes to verify (commit `c1b3b5c` vs base `3c95517`)

- **NEW** `power_systems_library/references/examples.json` — 11 example records moved verbatim from
  `core_p4` (6), `matpower_distribution` (1), `matpower_p1` (1), `pandapower_p2` (1), `pypsa_p3` (2).
- **NEW** `power_systems_library/schemas/catalogs/examples.schema.json`.
- `core_p4.json`, `matpower_distribution.json`, `matpower_p1.json`, `pandapower_p2.json`,
  `pypsa_p3.json` — the example records removed (all other records untouched).
- The 5 source catalog schemas (`matpower_p1`, `pandapower_p2`, `pypsa_p3`, `core_p4`,
  `matpower_distribution`) — dead `example` kind + allOf rule removed.
- `manifest.json` — `examples` added to `catalogs` and `schemas`.
- `CHANGELOG.md` — bullet.

## 4. Verification commands (run from repo root on the commit under review)

```bash
# (a) Package integrity — expect "PASS: catalog paths resolve, record IDs are unique, and source IDs resolve.", exit 0
python power_systems_library/tools/validate_catalogs.py

# (b) Examples now resolve to the new catalog — expect "Catalog: references/examples.json"
python power_systems_library/tools/search_catalogs.py mp.case9.acpf --exact

# (c) Pre-existing retrieval unchanged — expect 3 hits, all references/troubleshooting.json
python power_systems_library/tools/search_catalogs.py issue --kind issue

# (d) Test suite — expect 3 passed
python -m pytest tests -q
```

Additional checks to perform by inspection:

1. **Verbatim move.** Each `examples.json` record must be byte-identical (all fields) to the same
   record in the base commit's source catalog, e.g.
   `git show 3c95517:power_systems_library/references/matpower_p1.json`. No field may be added,
   dropped, or altered.
2. **Clean, minimal diff.** `git diff 3c95517..c1b3b5c --stat` should show SMALL per-file changes
   (`pandapower_p2.json` ~25 deletions, `pypsa_p3.json` ~52 deletions). A mass reformat of those two
   files would be a regression (see caveat below).
3. **Fixture cross-references intact.** The 6 fixtures in `fixtures/baselines.json` still match their
   examples on `file`, `version` (= `version_scope`), and `platform` (case-insensitive) — this is
   enforced by `validate_catalogs.py`.
4. **example_id resolution intact.** `api`/`workflow`/`issue` records that reference `example_ids`
   still resolve (enforced by `validate_catalogs.py`).
5. **audit_inventory.** `run_audit.audit_inventory(manifest)` still finds 11 examples + 6 fixtures and
   the one-record-per-example-file check passes.
6. **Negative tests (on throwaway copies).** Confirm rejection of: a cross-catalog duplicate example,
   a mis-cased `platform` (e.g. lowercase `pypsa`), an example re-buried in a source catalog, and an
   example missing its `file` field.

## 5. Expected results

- `validate_catalogs.py` prints `PASS`, exit 0; `pytest` reports 3 passed.
- Example records resolve to `references/examples.json`; issue records still to `references/troubleshooting.json`.
- The move is verbatim; fixture cross-references and example_id resolution pass.
- The diff is minimal and reviewable (no mass reformat).

## 6. Notes and caveats for the reviewer

- **Compact inline `io_contract` objects are INTENTIONAL.** `pandapower_p2.json` and `pypsa_p3.json`
  keep small nested objects (e.g. `"missing": {"policy": "accept", ...}`) on a single line. This is the
  original formatting — do **not** reformat them. Their diffs in this commit should be SMALL (only the
  removed example blocks). A mass reformat of these two files would be a regression. (Note: these two
  files do not round-trip through `json.dump(indent=2)`; the extraction used a format-preserving edit.)
- **The move must be verbatim** — no field added, dropped, or altered.
- `validate_catalogs.py` uses a **simplified stdlib custom validator** (a subset of JSON Schema:
  `required`, `const`, `enum`, `type` string/array, `minItems`, `allOf` if/then on `kind`), not full
  `jsonschema`. Do not assume full Draft 2020-12 semantics.
- **Do not run `run_audit.py` end-to-end** — it needs the MATPOWER/Octave and pandapower/PyPSA target
  runtimes, which are not installed here. Its `audit_inventory` logic was verified separately.
- **Judge line endings by repo blobs** (`git cat-file blob HEAD:<path>`), not working-tree bytes
  (`core.autocrlf=true` on this machine).

## 7. Report template — reviewer fills this in

Return findings as `docs/handoffs/QA_QC_Round2_Report.md` (or reply inline):

```
Reviewer (name/handle):
Model (loaded) — REQUIRED: exact loaded model name/ID, not just the CLI/host.
Date:
Commit reviewed: c1b3b5c
Checks run and results (pass/fail per check in section 4):
Defects found (id, severity, file:line, description):
Verdict: PASS / PASS WITH FINDINGS / FAIL
Required corrections (if any):
```

A "PASS" requires every check in section 4 to succeed and no new defect introduced by the commit.
Record any discrepancy as a finding rather than editing files directly; the owner dispositions
findings before merge. Commit the report verbatim as the reviewer's artifact.
