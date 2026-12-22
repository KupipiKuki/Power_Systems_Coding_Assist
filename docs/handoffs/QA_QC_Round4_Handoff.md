# QA/QC Handoff — Round 4: R3-2/R3-3 fixes + Rec 8 (record-level kind schemas)

- **Reviewer (name/handle):** [fill in]
- **Model (loaded) — REQUIRED:** [exact loaded model name/ID — copy the `Applied: model <id>`
  session-header line, or check `/help` / `/model`. Do NOT write only the CLI/host name
  (e.g. "Mistral Vibe"); the host and the loaded model are different.]
- **Date:** 2026-12-22
- **Repo:** Power_Systems_Coding_Assist
- **Branch under review:** main
- **Base:** `54c3525` (round-3 report revision; the code state here equals the round-3-reviewed
  code at `68a44e7` — the intervening commits `038df22`/`2e70cf9`/`54c3525` are docs only)
- **Commits under review:**
  - `848d982` — "Apply QA/QC round-3 findings R3-2 and R3-3 (decision D15)"
  - `8f6a1b4` — "Add record-level kind schemas and kind-dispatch (Rec 8, phase 1)"
  - `6f92724` — "Centralize kind constraints into record schemas (Rec 8, phase 2 dedup)"
- **Prepared by:** Mistral Vibe (coding agent)

---

## 1. Purpose

Independent QA/QC of three commits since the round-3 report.

- `848d982` applies the round-3 reviewer's findings **R3-2** (clarify the
  `docs/audits/README.md` vs `docs/review_gate.md` report-location wording) and **R3-3**
  (`search_catalogs.py --check` now rejects an explicit `--limit`). The round-3 reviewer is
  asked to confirm their findings were addressed correctly — note R3-3 touches
  `search_catalogs.py`, which round 3 reviewed in its pre-R3-3 form.
- `8f6a1b4` + `6f92724` implement **Rec 8** (defect B5): standalone, reusable record-level
  kind schemas in `schemas/records/` with validator kind-dispatch, centralizing the kind
  definitions that were previously duplicated inline across the catalog schemas.

## 2. Scope

**In scope (verify these):**
- `848d982`: R3-3 `--limit` rejection is correct and preserves normal-search behavior; R3-2
  doc wording is consistent.
- `8f6a1b4`/`6f92724` Rec 8: record schemas exist and are faithful; kind-dispatch applies
  them; the dedup is behavior-preserving (no validation constraint lost); the design
  decisions (platform-agnostic, composable) are sound.

**Deferred — do NOT report these as defects of this round:**
- E1 (p4 filename collision), E2 (skill-instruction overlap), QA4 (plan checkbox), R3-1
  (Round-1 report model note + slug confirmation), Rec 9, and the Rec 10 optional items.
- QA3 (`$ref` vs duplication): Rec 8 reduces duplication via centralization, but the stdlib
  validator still has no `$ref` support — that remains a known, deferred limitation, not a
  defect of this round.
- Commits at or before `54c3525` are the **base** (already reviewed) — not under review here.

## 3. Changes to verify

**Commit `848d982` (vs base `54c3525`):** 5 files, +34/−10.
- `search_catalogs.py` — R3-3: `--limit` default changed to `None` (line 68) so an explicit
  value is detectable; `--check` rejects explicit `--limit` (lines 88–89); normal mode
  resolves effective default 10 (line 104) and slices with it (line 141).
- `docs/audits/README.md`, `docs/review_gate.md` — R3-2 wording alignment.
- `docs/decisions.md` (D15), `CHANGELOG.md`.

**Commit `8f6a1b4` (Rec 8 phase 1, additive):** 7 files, +93.
- **NEW** `schemas/records/{api,result,schema,workflow,api_surface}.schema.json`.
- `manifest.json` — new top-level `record_schemas` mapping (kind → schema path).
- `validate_catalogs.py` — load `record_schemas` (lines 136–141) and apply a record's
  kind-schema additively after the catalog base (lines 172–174). Catalog schemas unchanged.

**Commit `6f92724` (Rec 8 phase 2, dedup):** 10 files, +26/−501.
- 5 mixed platform catalogs (`core_p4`, `matpower_distribution`, `matpower_p1`,
  `pandapower_p2`, `pypsa_p3`) — inline `allOf` kind-blocks removed (now in record schemas).
- 2 `api_surface` catalogs — items slimmed to `platform` required+const only.
- `power_systems_library/README.md`, `CHANGELOG.md`, `docs/decisions.md` (D16).

## 4. Verification commands (run from repo root on the commit under review)

```bash
# (a) Package integrity — expect "PASS: ... source IDs resolve.", exit 0
python power_systems_library/tools/validate_catalogs.py

# (b) R3-3: --check rejects explicit --limit — expect stderr "--check does not accept query
#     filters: --limit", exit 2
python power_systems_library/tools/search_catalogs.py --check --limit 5

# (c) R3-3: --check still passes with no limit — expect "PASS: ...", exit 0
python power_systems_library/tools/search_catalogs.py --check

# (d) R3-3: normal search unchanged — default limit 10; explicit --limit 3 returns 3;
#     --limit 0 rejected (exit 2)
python power_systems_library/tools/search_catalogs.py power --json | python -c "import sys,json;print('default',len(json.load(sys.stdin)))"
python power_systems_library/tools/search_catalogs.py power --limit 3 --json | python -c "import sys,json;print('limit3',len(json.load(sys.stdin)))"
python power_systems_library/tools/search_catalogs.py power --limit 0

# (e) Rec 8: record schemas present — expect api, api_surface, platform, result, schema, workflow
ls power_systems_library/schemas/records/

# (f) Rec 8: manifest record_schemas mapping — expect 5 kinds -> schemas/records/*.schema.json
python -c "import json;print(json.load(open('power_systems_library/manifest.json',encoding='utf-8-sig'))['record_schemas'])"

# (g) Rec 8: kind-dispatch wired — expect record_schema_cache load (~136-141) and apply (~172-174)
grep -n "record_schema_cache\|kind_schema" power_systems_library/tools/validate_catalogs.py

# (h) Regression: test suite 3 passed; --check exit 0; runpf exit 0; issue -> 3 hits
python -m pytest tests -q
python power_systems_library/tools/search_catalogs.py runpf --exact
python power_systems_library/tools/search_catalogs.py issue --kind issue

# (i) Rec 8 diff magnitude — expect ~500 deletions (allOf removal / slim) PLUS insertions for
#     the 5 new record-schema files; existing catalog files show only the intended change (no reformat)
git diff 54c3525..HEAD --stat -- power_systems_library/schemas

# (j) New/changed files pure LF in repo blobs — expect 0 each
for f in power_systems_library/schemas/records/api.schema.json power_systems_library/schemas/records/api_surface.schema.json; do
  echo -n "$f CR="; git cat-file blob HEAD:"$f" | tr -cd '\r' | wc -c
done
```

Additional checks to perform by inspection:

1. **Record schemas are platform-agnostic + composable.** Each `schemas/records/*.schema.json`
   (except `platform`) has NO `platform` const and has `additionalProperties: true`. Confirm the
   `platform` const lives in the catalog schemas, not the shared record schemas.
2. **Catalogs retain platform enforcement.** Mixed catalogs keep `platform` const + `kind` enum;
   slimmed `api_surface` catalogs keep `platform` as required **and** const (not const-if-present).
3. **Kind-dispatch is additive.** `validate_catalogs.py` lines 172–174 apply the kind-schema
   *after* the catalog base schema (both run); it does not replace catalog validation.
4. **R3-2 wording consistent.** `docs/audits/README.md` and `docs/review_gate.md` now agree that
   round-based `QA_QC_Round<N>_Report.md` files live in `docs/handoffs/` and package-level
   reports live in `docs/audits/`.
5. **Dedup is behavior-preserving (diff audit).** For each of the 7 changed catalog schemas, the
   only difference vs the base is the intended transformation (allOf removal / api_surface slim)
   — no reformatting. (The schema files round-trip cleanly through `json.dump(indent=2)`.)

Negative tests (on a throwaway copy of `power_systems_library/`, or in-memory):

6. **Rec 8 kind-enforcement (mixed catalog).** Remove the `signature` field from an `api` record
   in `references/matpower_p1.json`, then run `validate_catalogs.py` — expect FAIL, exit 1,
   `missing required fields signature`. (Proves `api.schema.json` enforces kind-required fields
   now that the inline `allOf` is gone.)
7. **Rec 8 api_surface platform.** In `references/pandapower_api_surface.json`: (i) remove
   `platform` from a record → expect FAIL `missing required fields platform`; (ii) set
   `platform` to `"wrong"` → expect FAIL `platform must equal pandapower`.
8. **Rec 8 api_surface record fields.** In the same file: remove `symbol_type` → expect FAIL
   `missing required fields symbol_type`; set `evidence_level` to `"Wrong"` → expect FAIL
   `evidence_level must equal Official-versioned`; set `source_match` to `"bogus"` → expect FAIL
   `invalid source_match`.
9. **Rec 8 centralization.** Confirm a single `schemas/records/api.schema.json` governs api
   records across ALL catalogs (inspect that no catalog schema retains an api `allOf` block).

## 5. Expected results

- `validate_catalogs.py` and `search_catalogs.py --check` print `PASS`, exit 0; `pytest` 3 passed.
- `--check --limit 5` exits 2 (`--check does not accept query filters: --limit`); default search
  limit is 10, explicit `--limit 3` returns 3, `--limit 0` exits 2.
- Record schemas exist and are platform-agnostic + composable; manifest `record_schemas` maps 5
  kinds; kind-dispatch is wired and additive.
- All negative tests (6–8) fail validation as predicted; the dedup diff is only the intended
  transformation (no reformatting); new/changed files are pure LF.

## 6. Notes and caveats for the reviewer

- **Design decisions to evaluate (decision D16).** Record schemas are deliberately
  *platform-agnostic* (no `platform` const — a shared kind schema spans platforms) and
  *composable* (`additionalProperties: true` — catalogs are heterogeneous). A strict
  `platform.schema.json` clone (`additionalProperties: false`) was infeasible for the mixed,
  heterogeneous catalogs. Please assess whether this design is sound.
- **Rec 8 was done in two commits** (additive checkpoint `8f6a1b4`, then dedup `6f92724`).
  Review them together as one logical change; the intermediate commit intentionally leaves the
  inline `allOf` in place (transitional duplication) before the dedup removes it.
- **The stdlib validator is a simplified subset** (`required`, `const`, `enum`, `type`
  string/array, `minLength`, `pattern`, `minItems`, `allOf` if/then on `kind`; no `$ref`, no
  type-list/object/integer enforcement). E.g. `api_surface`'s `implementation` uses
  `type: ["object","null"]`, which the validator does not enforce (documentation only). Do not
  assume full Draft 2020-12 semantics.
- **`platform` must stay required in the slimmed `api_surface` catalogs** (not merely
  const-if-present) — this was a caught regression risk; verify it holds.
- **Do not run `run_audit.py` end-to-end** — it needs the MATPOWER/Octave and pandapower/PyPSA
  target runtimes, which are not installed here.
- **Judge line endings by repo blobs** (`git cat-file blob HEAD:<path>`), not working-tree bytes
  (`core.autocrlf=true` on this machine).

## 7. Report template — reviewer fills this in

Return findings as `docs/handoffs/QA_QC_Round4_Report.md` (or reply inline):

```
Reviewer (name/handle):
Model (loaded) — REQUIRED: exact loaded model name/ID, not just the CLI/host.
Date:
Commits reviewed: 848d982, 8f6a1b4, 6f92724
Checks run and results (pass/fail per check in section 4):
Defects found (id, severity, file:line, description):
Verdict: PASS / PASS WITH FINDINGS / FAIL
Required corrections (if any):
```

A "PASS" requires every check in section 4 to succeed and no new defect introduced by the
commits. Record any discrepancy as a finding rather than editing files directly; the owner
dispositions findings before merge. Commit the report verbatim as the reviewer's artifact.
