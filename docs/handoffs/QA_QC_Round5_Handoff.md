# QA/QC Handoff — Round 5: re-verify R4-1 fix + review R4-2 guard (+ R3-1 docs)

- **Reviewer (name/handle):** [fill in]
- **Model (loaded) — REQUIRED:** [exact loaded model name/ID — copy the `Applied: model <id>`
  session-header line, or check `/help` / `/model`. Do NOT write only the CLI/host name.]
- **Date:** 2026-12-22
- **Repo:** Power_Systems_Coding_Assist
- **Branch under review:** main
- **Base:** `ce83311` (round-4 report; code state here equals the round-4-reviewed code at
  `6f92724` — `6b8e6df`/`ce83311` are docs only)
- **Commits under review:**
  - `054e2c4` — "Fix round-4 finding R4-1: restore api_surface kind invariant (decision D17)"
  - `1c6698f` — "Record owner-confirmed reviewer model; close finding R3-1 (decision D18)" (docs-only)
  - `5e065a2` — "Implement round-4 finding R4-2: report unconstrained kind (decision D19)"
- **Prepared by:** Mistral Vibe (coding agent)

---

## 1. Purpose

A focused re-verification round with three parts:

1. **Re-verify the R4-1 fix** (`054e2c4`): the round-4 reviewer asked that, after the fix,
   the mutation differential be re-run to confirm the `api_surface` `kind` hole is closed and
   no other constraint was lost. This is the primary ask.
2. **Review the R4-2 guard** (`5e065a2`): a new validator guard (added after round 4) that
   reports a record whose `kind` is unconstrained by any mechanism. Verify it has zero false
   positives and fires only for the intended danger class.
3. **Note the R3-1 docs commit** (`1c6698f`): a docs-only owner note recording the
   owner-confirmed reviewer model on the Round-1 report. Low-risk; confirm it is clearly
   marked as an owner addendum and does not alter the reviewer's original text.

## 2. Scope

**In scope (verify these):**
- R4-1 fix closes the `api_surface` `kind` hole with no other constraint lost (differential).
- R4-2 guard is wired, dormant on the clean tree (zero false positives), and fires only for
  the intended danger class.
- R3-1 owner note is clearly marked and non-destructive.

**Deferred — do NOT report these as defects of this round:**
- E1 (p4 filename collision), E2 (skill overlap), QA4 (plan checkbox), Rec 9, Rec 10 optional
  items, QA3 (`$ref` — still unsupported by the stdlib validator).
- Commits at or before `ce83311` are the **base** (already reviewed) — not under review here.

## 3. Changes to verify

**`054e2c4` (R4-1 fix):** 4 files, +29/−3. In both `pandapower_api_surface.schema.json` and
`pypsa_api_surface.schema.json`, `items.required` is now `["platform","kind"]` and
`items.properties` gains `"kind": {"const": "api_surface"}` (kind at line 20/26). A pure
addition — restores the `kind` invariant the Rec 8 slim had dropped. Plus D17 + CHANGELOG.

**`1c6698f` (R3-1, docs-only):** 3 files, +20. Appends a clearly-marked owner note to
`QA_QC_Round1_Report.md` recording the owner-confirmed model; appends decision D18; CHANGELOG.

**`5e065a2` (R4-2):** 3 files, +31/−2. `validate_catalogs.py` gains a guard (lines 178–188)
that reports a record whose `kind` is unconstrained by any mechanism. Plus D19 + CHANGELOG.

## 4. Verification commands (run from repo root on the commit under review)

```bash
# (a) Clean-tree integrity — expect "PASS: ...", exit 0. This ALSO proves the R4-2 guard is
#     dormant on all current catalogs (zero false positives).
python power_systems_library/tools/validate_catalogs.py

# (b) R4-1 fix present — expect required ["platform","kind"] and kind const api_surface in both
python -c "import json; [print(n, json.load(open(f'power_systems_library/schemas/catalogs/{n}.schema.json',encoding='utf-8-sig'))['properties']['records']['items']['required'], json.load(open(f'power_systems_library/schemas/catalogs/{n}.schema.json',encoding='utf-8-sig'))['properties']['records']['items']['properties'].get('kind')) for n in ['pandapower_api_surface','pypsa_api_surface']]"

# (c) R4-2 guard wired — expect the guard block at lines 178-188
grep -n "R4-2\|catalog_constrains_kind\|no record schema and is not constrained" power_systems_library/tools/validate_catalogs.py

# (d) Regression battery — expect 3 passed; --check exit 0; runpf exit 0; issue 3 hits
python -m pytest tests -q
python power_systems_library/tools/search_catalogs.py --check
python power_systems_library/tools/search_catalogs.py runpf --exact
python power_systems_library/tools/search_catalogs.py issue --kind issue

# (e) Changed files pure LF in repo blobs — expect 0 each
for f in power_systems_library/tools/validate_catalogs.py power_systems_library/schemas/catalogs/pandapower_api_surface.schema.json; do
  echo -n "$f CR="; git cat-file blob HEAD:"$f" | tr -cd '\r' | wc -c
done
```

Additional checks by inspection:

1. **R4-1 fix is a pure addition.** `git show 054e2c4 -- <the two api_surface schemas>` shows
   only `"kind"` added to `required` and a `"kind": {"const": "api_surface"}` property added —
   nothing removed. (A pure addition cannot remove any existing constraint.)
2. **R4-2 guard is correctly conditioned.** Lines 178–188 fire only when no kind layer was
   dispatched AND the catalog base has no `const`/`enum` on `kind` (or `kind` missing and not
   required). Confirm it does not flag catalogs that DO constrain `kind`.
3. **R3-1 owner note is non-destructive.** The Round-1 report note is clearly marked as an
   owner addendum and the reviewer's original lines are unchanged (`git show 1c6698f`).

Negative tests (on a throwaway copy of `power_systems_library/`, or in-memory):

4. **R4-1 probes (must now FAIL).** In `references/pandapower_api_surface.json`: remove `kind`
   from a record → expect FAIL `missing required fields kind`; set `kind` to `"WRONG"` → expect
   FAIL `kind must equal api_surface`; set `kind` `"WRONG"` and remove `symbol_type` → expect FAIL.
5. **R4-2 guard fires (danger class).** Simulate the pre-fix slim: in
   `schemas/catalogs/pandapower_api_surface.schema.json`, revert `items` to
   `required:["platform"]` + `properties:{platform:{const:...}}` (drop the `kind` constraint),
   and set a record's `kind` to `"WRONG"` → expect the guard to fire:
   `kind 'WRONG' has no record schema and is not constrained by the catalog schema`.
6. **R4-2 guard dormant (no double-report).** With the CURRENT (fixed) catalog, set a record's
   `kind` to `"WRONG"` → the catalog `const` catches it (`kind must equal api_surface`) and the
   guard does NOT additionally fire.
7. **Differential re-run (primary ask).** Re-run your round-4 mutation differential comparing the
   pre-Rec-8 baseline `54c3525` against current `HEAD` (same records, same `validate_record`,
   different schemas). Confirm the ~3,252 previously-lost `kind` verdicts on `api_surface`
   records are now RECOVERED (R4-1 fix) and that ZERO constraints are lost overall versus the
   baseline (newly-gained rejections, e.g. `workflow_path` type checks, are acceptable
   improvements). R4-2 is additive/dormant, so it should introduce no losses.

## 5. Expected results

- Clean tree PASSes (R4-2 guard dormant — zero false positives); pytest 3 passed; retrieval intact.
- R4-1 probes (4) all FAIL as predicted; the fix diff is a pure addition.
- R4-2 guard fires for the danger class (5) and stays dormant when the catalog constrains `kind` (6).
- Differential (7): the `api_surface` `kind` hole is closed and zero constraints are lost vs the
  pre-Rec-8 baseline.
- R3-1 owner note is clearly marked and non-destructive.

## 6. Notes and caveats for the reviewer

- **This is a targeted re-verification round**, not a full re-review of Rec 8 (round 4 covered
  that). Focus on the R4-1 fix, the R4-2 guard, and the differential re-run.
- **The R4-2 guard is intentionally dormant on current data.** Its value is catching a FUTURE
  catalog that leaves `kind` unconstrained with no record schema (the R4-1 danger class). A
  finding that "the guard never fires on the current clean tree" is expected behavior, not a defect.
- **The stdlib validator is a simplified subset** (no `$ref`, no type-list/object/integer
  enforcement). Do not assume full Draft 2020-12 semantics.
- **Do not run `run_audit.py` end-to-end** — target runtimes are not installed here.
- **Judge line endings by repo blobs** (`git cat-file blob HEAD:<path>`), not working-tree bytes
  (`core.autocrlf=true`).
- The R3-1 owner note records the model as owner-confirmed (display name); the exact slug remains
  owner-asserted (decision D18) — this is intentional and accurate.

## 7. Report template — reviewer fills this in

Return findings as `docs/handoffs/QA_QC_Round5_Report.md` (or reply inline):

```
Reviewer (name/handle):
Model (loaded) — REQUIRED: exact loaded model name/ID, not just the CLI/host.
Date:
Commits reviewed: 054e2c4, 1c6698f, 5e065a2
Checks run and results (pass/fail per check in section 4):
Differential re-run result (lost/gained constraints vs baseline 54c3525):
Defects found (id, severity, file:line, description):
Verdict: PASS / PASS WITH FINDINGS / FAIL
Required corrections (if any):
```

A "PASS" requires every check in section 4 to succeed, the differential to show zero lost
constraints, and no new defect introduced. Record discrepancies as findings rather than editing
files directly; the owner dispositions findings before merge. Commit the report verbatim as the
reviewer's artifact.
