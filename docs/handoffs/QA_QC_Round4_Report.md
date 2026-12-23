# QA/QC Report — Round 4: R3-2/R3-3 fixes + Rec 8 (record-level kind schemas)

- **Reviewer (name/handle):** Mistral Vibe (coding agent, acting as independent QA/QC)
- **Model (loaded) — REQUIRED:** **DeepSeek V4.1 Flash (Mistral Hosted)** — observed in
  the session statistics footer of this review session (`Provider: mistral`,
  `API base: https://api.mistral.ai/v1`); host/CLI: Mistral Vibe CLI. The exact slug
  remains unconfirmed from inside the session, which is why D15 still lists the
  `/model` check as pending owner action.
- **Date:** 2026-12-22
- **Commits reviewed:** `848d982`, `8f6a1b4`, `6f92724` (base `54c3525`; `HEAD` is
  `6b8e6df`, the handoff commit only — all four confirmed present)
- **Method:** static review, catalog validation, isolated script execution, an
  in-process **schema-vs-schema differential** over 48,765 mutations of every
  catalogued record, and a verified candidate fix. No target-runtime execution
  (`run_audit.py` not run end-to-end). Line endings judged from repo blobs.
- **Scope discipline:** E1, E2, QA4, R3-1, Rec 9, the Rec 10 optional items, QA3
  (`$ref` vs duplication, deferred as a known limitation) and every commit at or
  before `54c3525` are deferred/base and are not counted here.

## 1. Checks run and results

| # | Check | Command / method | Expected | Result |
| --- | --- | --- | --- | --- |
| 4a | Package integrity | `validate_catalogs.py` | `PASS`, exit 0 | **PASS** |
| 4b | R3-3 `--check` rejects explicit limit | `--check --limit 5` | stderr `…: --limit`, exit 2 | **PASS** — exact message (`search_catalogs.py:88-89`), exit 2 |
| 4c | R3-3 `--check` still passes | `--check` | `PASS`, exit 0 | **PASS** |
| 4d | R3-3 normal search | default / `--limit 3` / `--limit 0` | 10 / 3 / exit 2 | **PASS** — `default 10`, `limit3 3`, `--limit must be positive` exit 2 (`default=None` at :68, effective 10 at :104, slice at :141) |
| 4e | Record schemas present | `ls schemas/records/` | api, api_surface, platform, result, schema, workflow | **PASS** — exactly those six |
| 4f | Manifest mapping | `manifest['record_schemas']` | 5 kinds → `schemas/records/*.schema.json` | **PASS** — api, result, schema, workflow, api_surface |
| 4g | Kind-dispatch wired | `grep -n` in `validate_catalogs.py` | load ~136-141, apply ~172-174 | **PASS** — load at 136-140, apply at 172-174 |
| 4h | Regressions | `pytest`, `runpf --exact`, `issue --kind issue` | 3 passed, runpf, 3 hits | **PASS** |
| 4i | Dedup diff magnitude | `git diff 54c3525..HEAD --stat -- schemas` | ~500 deletions + new record schemas | **PASS** — −500 / +83; 7 catalog schemas each +1/−58…−76 (the single added line is the re-attached `"additionalProperties": true`), 5 new record schemas +13…+22 |
| 4j | New files pure LF | `git cat-file blob` CR count | 0 | **PASS** — repo-wide 0 CR across all 94 tracked blobs |
| 1 | Record schemas platform-agnostic + composable | read all six | no `platform` const, `additionalProperties: true` (except `platform`) | **PASS** — only `platform.schema.json` mentions `platform`; every kind layer is `additionalProperties: true` and carries no platform const |
| 2 | Catalogs retain platform enforcement | inspect the 7 changed catalog schemas | mixed keep `platform` const + `kind` enum; slimmed keep `platform` required **and** const | **PASS for `platform`, FAIL for `kind`** — `platform` is required+const in both slimmed items (`pandapower_api_surface.schema.json:18-25`, `pypsa_api_surface.schema.json:18-25`) and mixed catalogs keep `kind` enum + `platform` const; but the slim rewrote `required` to `["platform"]` only and deleted `"kind": {"const": "api_surface"}`, which is what R4-1 exploits |
| 3 | Dispatch is additive | read `validate_catalogs.py:165-174` | kind layer applied after the catalog base, both run | **PASS** — base `validate_record` at :169-171, kind layer at :172-174, no `else`/replace path |
| 4 | R3-2 wording consistent | read both docs | both agree round reports → `docs/handoffs/`, package reports → `docs/audits/` | **PASS** — `audits/README.md` now has an explicit "Relationship to `docs/handoffs/`" note covering Rounds 1–3; `review_gate.md:43-47` states the same split |
| 5 | Dedup is behavior-preserving | **differential**: base `54c3525` schemas vs HEAD schemas, identical `validate_record` (unchanged between the commits), identical data (no `references`/`fixtures` diff), 48,765 mutations (delete each field, set each field to `"WRONG"` and `["WRONG"]`, add an unexpected field) | no constraint lost | **FAIL (one class)** — 0 lost constraints in the 5 mixed catalogs and in every non-`kind` mutation; **3,252 lost verdicts**, all of them `kind` mutations on `api_surface` records (3 × 1,084 = 3,252); 9 verdicts newly *gained* (all `workflow_path` type enforcement, an improvement). See R4-1 |
| 6 | Rec 8 kind enforcement (mixed) | drop `signature` from an `api` record | exit 1, `missing required fields signature` | **PASS** — `matpower_p1/mp.loadcase: missing required fields signature` |
| 7 | Rec 8 api_surface platform | remove `platform`; set `platform: "wrong"` | exit 1 each | **PASS** — `missing required fields platform`; `platform must equal pandapower` |
| 8 | Rec 8 api_surface fields | drop `symbol_type`; `evidence_level: "Wrong"`; `source_match: "bogus"` | exit 1 each | **PASS** — `missing required fields symbol_type`; `evidence_level must equal Official-versioned`; `invalid source_match 'bogus'` |
| 9 | Centralization | `grep -rn allOf schemas/` | no catalog schema keeps an api `allOf` | **PASS** — zero `allOf` anywhere in `schemas/`; one `api.schema.json` governs api records in all catalogs |

Extra probes run beyond the handoff, on throwaway copies:

| Probe | Result at HEAD |
| --- | --- |
| `api_surface` record with `kind` deleted | **validator PASSES (rc=0)** — should fail |
| `api_surface` record with `kind: "WRONG"` | **validator PASSES (rc=0)** — should fail |
| `api_surface` record with `kind: "WRONG"` *and* `symbol_type` removed | **validator PASSES (rc=0)** — the whole contract is skipped |
| Control: `matpower_p1` record with `kind` deleted | fails correctly (rc=1, `missing required fields kind`) |
| Candidate fix applied to two throwaway copies: `kind` added to `required` + `"kind": {"const": "api_surface"}` | all three probes now fail correctly (`missing required fields kind` / `kind must equal api_surface`); clean tree still `PASS` rc=0 |

## 2. Defects found

| ID | Severity | Location | Description |
| --- | --- | --- | --- |
| R4-1 | **Medium (validation regression, required before acceptance)** | `power_systems_library/schemas/catalogs/pandapower_api_surface.schema.json:18-25` and `power_systems_library/schemas/catalogs/pypsa_api_surface.schema.json:18-25`; interaction with `power_systems_library/tools/validate_catalogs.py:172-174` | The dedup rewrote each slimmed `items.required` to `["platform"]` and deleted `"kind": {"const": "api_surface"}`, keeping only the platform invariant. Because kind-dispatch is selected **by the record's own `kind`** (`record_schema_cache.get(row.get("kind"))`), a record whose `kind` is absent or misspelled selects *no* kind layer, and the slim base then requires only `platform` — so the entire `api_surface` contract (`symbol_type`, `source_match`, `evidence_level`, `behavior_verification`, `implementation`, `documentation`, the 12 required fields) is skipped **and the validator reports PASS**. Demonstrated three ways: (i) the 48,765-mutation differential shows exactly these 3,252 verdicts lost and nothing else; (ii) the CLI accepts `kind` deleted, `kind: "WRONG"`, and `kind: "WRONG"` + `symbol_type` removed with rc=0; (iii) the mixed-catalog control still rejects a missing `kind`, so the hole is confined to the two slimmed catalogs — the largest ones, 1,084 of the repository's ~1,146 records. Handoff inspection 2 asked specifically whether the slimmed catalogs keep their invariants, and its expected-result line requires "no validation constraint lost"; the `platform` half holds, the `kind` half does not. **Verified fix (no validator change needed):** in both files, add `"kind"` to `items.required` and `"kind": {"const": "api_surface"}` to `items.properties`. Applied to throwaway copies, this rejects all three probes with `missing required fields kind` / `kind must equal api_surface` while the clean tree still passes. |
| R4-2 | Info (hardening) | `power_systems_library/tools/validate_catalogs.py:172-174` | Dispatch is silent when a record's kind has no `record_schemas` entry, which is how R4-1 stayed invisible: the validator had nothing to say about a record with `kind: None` rather than reporting "no kind schema". Two kinds (`issue` in `troubleshooting.json`, `example` in `examples.json`) remain inline-only in their catalog schemas, so kind enforcement now lives in two mechanisms; that split is within Rec 8 phase-1/2 scope, but it makes an unmapped-kind guard worth having. **Suggestion:** add a `problems.append(...)` when `row.get("kind")` is missing, is not a string, or has no record schema but the catalog's `kind` enum lists it. |
| R4-3 | Info (docs, follows from R4-1) | `docs/decisions.md` D16 | D16 states the two `api_surface` catalogs "were slimmed to their `platform` const" — an accurate description of what was done, and exactly the sentence to amend to "`platform` const **and** `kind` const" when R4-1 is fixed, so the decision log keeps matching the schemas. The rest of D16 (platform-agnostic, composable, `record_schemas` dispatch, two-commit sequencing) is accurate. |

## 3. Assessment of the design decisions (as the handoff requests)

The design is sound and I would keep it. Platform-agnostic record schemas are the
right call: a kind contract genuinely spans platforms, and pushing the platform const
down into the catalog keeps the platform boundary exactly where the catalog lives.
`additionalProperties: true` is correct for heterogeneous catalogs — a strict
`platform.schema.json` clone would have rejected legitimate `io_contract` /
`installed_signature` fields, and the differential confirms no over-tightening
appeared (the only new rejections are `workflow_path` type checks, which are an
improvement). One structural caveat worth recording rather than fixing: the dedup
removed the `allOf` blocks, but per-field type declarations still exist in both the
catalog base and the kind layer (e.g. `symbol`, `signature`, `title`, `example_ids`),
so the remaining duplication moved rather than vanished — acceptable given `$ref`
stays deferred (QA3), but it is why inspection 5 could not be answered by reading
diffs alone and needed the behavioral differential.

## 4. Verdict

**PASS WITH FINDINGS** — all ten handoff commands (a–j) succeed, inspections 1, 3, 4
and 9 hold, the R3-2 and R3-3 fixes are correct and complete, and negative tests 6–8
behave exactly as predicted: the kind layer does enforce api/result/schema/workflow
requirements now that the inline `allOf` is gone, and the api_surface field contract
bites for records that carry a correct `kind`. The round is not a clean PASS because
`6f92724` introduces one real validation regression (R4-1): in the two largest
catalogs a record with a missing or wrong `kind` now bypasses the entire api_surface
contract with a green validator, which is the opposite of what Rec 8 exists to
guarantee. The fix is four lines across two JSON files, verified here, and needs no
change to the validator.

## 5. Required corrections

1. **R4-1 (required before acceptance):** in
   `schemas/catalogs/pandapower_api_surface.schema.json` and
   `schemas/catalogs/pypsa_api_surface.schema.json`, restore the `kind` invariant —
   `"kind"` in `items.required` and `"kind": {"const": "api_surface"}` in
   `items.properties`. Verified on throwaway copies: the three probes then fail and
   the clean tree still passes. After the fix, re-run the differential (any
   remaining loss would be a second-class defect) and update D16's wording (R4-3).
2. R4-2 (optional, recommended with the fix): make dispatch report an unmapped or
   non-string `kind` instead of skipping silently.
3. R4-3 (optional): amend D16's "slimmed to their `platform` const" phrase to name
   the `kind` const as well.

## 6. Reproduction notes

- The differential used the repository's own `validate_record` (byte-identical
  between base and `HEAD` — the only validator change is the dispatch block) and
  read base schemas via `git show 54c3525:<path>`, so the comparison isolates schema
  structure: same records (no `references`/`fixtures` diff), same function, different
  schemas. It covered delete-each-field, wrong-type-each-field (`"WRONG"` and
  `["WRONG"]`) and add-unexpected-field mutations over all 10 catalogs.
- The three extra probes and the fix verification ran against temporary copies of
  `power_systems_library`; `git status` is clean and the repository was never
  modified. No source file was edited in producing this report.
- Line endings were judged from `git cat-file blob HEAD:<path>` and
  `git ls-files --eol`, never from working-tree bytes (`core.autocrlf=true` here).
- `validate_catalogs.py` was treated as the documented stdlib JSON-Schema subset
  (`required`, `const`, `enum`, `type` string/array, `minLength`, `pattern`,
  `minItems`, `allOf` if/then; no `$ref`, no type-list/object enforcement). One
  consequence is visible in probes 7–8: `implementation`'s `["object","null"]` type
  is documentation only, so `implementation: "WRONG"` is not rejected — a known,
  pre-existing limitation, not a finding of this round.
