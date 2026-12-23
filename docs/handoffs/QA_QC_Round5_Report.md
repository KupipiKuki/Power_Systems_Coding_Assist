# QA/QC Report — Round 5: R4-1 fix re-verification + R4-2 guard + R3-1 docs

- **Reviewer (name/handle):** Mistral Vibe (coding agent, acting as independent QA/QC)
- **Model (loaded) — REQUIRED:** **DeepSeek V4.1 Flash (Mistral Hosted)** — observed in
  the session statistics footer of this review session (`Provider: mistral`,
  `API base: https://api.mistral.ai/v1`); host/CLI: Mistral Vibe CLI. Display name only,
  as recorded in D18; the `deepseek-v4-1-flash-1017` slug stays owner-asserted.
- **Date:** 2026-12-22
- **Commits reviewed:** `054e2c4`, `1c6698f`, `5e065a2` (base `ce83311`; `HEAD` is
  `1d9aed0`, the handoff commit only — all four confirmed present)
- **Method:** static review, catalog validation, isolated script execution on throwaway
  copies, and a re-run of the round-4 mutation differential (48,765 mutations) against
  the pre-Rec-8 baseline. No target-runtime execution (`run_audit.py` not run
  end-to-end). Line endings judged from repo blobs.

## 1. Checks run and results

| # | Check | Expected | Result |
| --- | --- | --- | --- |
| 4a | `validate_catalogs.py` on the clean tree | `PASS`, exit 0 | **PASS** — also the empirical proof that the R4-2 guard is dormant (zero false positives) on all 10 catalogs |
| 4b | R4-1 fix present in both `api_surface` schemas | `required ["platform","kind"]`, `kind` const `api_surface` | **PASS** — both files: `['platform', 'kind']` and `{'const': 'api_surface'}` |
| 4c | R4-2 guard wired | guard block at lines 178-188 | **PASS** — comment at 178, `catalog_constrains_kind` at 183, both messages at 187-188 |
| 4d | Regression battery | 3 passed; `--check` exit 0; runpf; 3 issue hits | **PASS** — 3 passed, `--check` exit 0, `[api] runpf` from `matpower_p1.json`, 3 issue hits |
| 4e | Changed files pure LF | 0 CR | **PASS** — `validate_catalogs.py` 0, `pandapower_api_surface.schema.json` 0 (repo-wide 0 across all tracked blobs) |
| 1 | R4-1 fix is a pure addition | nothing removed | **PASS** — per file the diff is one line gaining a trailing comma plus two added lines (`"kind"` in `required`, `"kind": {"const": "api_surface"}`); the only `-` line is the same `"platform"` line without the comma, so no constraint is removed. D17 + CHANGELOG included |
| 2 | R4-2 guard correctly conditioned | fires only for an unconstrained `kind` with no kind layer | **PASS** — `cat_kind = items_schema.properties.kind`; fires only when `("const"|"enum") ∉ cat_kind` **and** no kind layer was dispatched, plus a separate branch for a missing `kind` that the catalog does not require. See §2 for the empirical dormant/fire evidence |
| 3 | R3-1 owner note non-destructive | clearly marked addendum, original text unchanged | **PASS** — a blockquote "Owner note (added 2026-12-22, post-review; does not alter the reviewer's text above)" inserted after the scope paragraph; the diff is additions only, and the original Reviewer line is untouched |
| 4 | R4-1 probes now FAIL | 3 rejections | **PASS** — `missing required fields kind`; `kind must equal api_surface`; `kind must equal api_surface` (with `symbol_type` also missing) |
| 5 | R4-2 guard fires for the danger class | guard message on a simulated pre-fix slim | **PASS** — `kind 'WRONG' has no record schema and is not constrained by the catalog schema`; and for a **missing** kind: `kind is missing and not required by the catalog schema` |
| 6 | R4-2 guard dormant when the catalog constrains `kind` | no double report | **PASS** — only `kind must equal api_surface`, no guard message |
| 7 | **Differential re-run** (primary ask) | `api_surface` `kind` hole closed, zero lost constraints | **PASS** — see §2: **0 lost**, 3,252/3,252 recovered, 9 gained |

Extra probes beyond the handoff (throwaway copies):

| Probe | Result |
| --- | --- |
| Pre-fix slim + **correct** `kind` + `symbol_type` removed | rejected `missing required fields symbol_type` — dispatch still works when the kind is right, so the guard does not mask the contract |
| Pre-fix slim + `kind` deleted | rejected by the new guard (`kind is missing and not required…`) |
| Non-string `kind` (`["api_surface"]`, `{…}`) on the **current** fixed schemas | **unhandled `TypeError: cannot use 'list' as a dict key`** at `validate_catalogs.py:175`, exit 1 with a traceback — see R5-1 |
| Same probe against base `ce83311` | identical crash at line 172 (`record_schema_cache.get(row.get("kind"))`) — **pre-existing**, not introduced by these commits |

## 2. Differential re-run result (primary ask)

Same method as round 4: the repository's own `validate_record` (unchanged in behavior
by these commits), base `54c3525` schemas read via `git show`, HEAD schemas + the
`record_schemas` kind layer, identical catalog data, 48,765 mutations (delete each
field, set each field to `"WRONG"` and `["WRONG"]`, add an unexpected field) across all
10 catalogs.

```
baseline 54c3525 vs HEAD; mutations tested: 48765
unmutated-record mismatches: 0
LOST (baseline rejects, HEAD accepts): 0
GAINED (baseline accepts, HEAD rejects): 9   all on field workflow_path
```

Targeted re-check of the exact class round 4 lost — the three `kind` mutations on the
1,084 `api_surface` records in both catalogs:

```
api_surface kind mutations tested: 3252
rejected by BOTH baseline and HEAD (recovered): 3252
rejected by HEAD only: 0
still lost (baseline rejects, HEAD accepts): 0
```

So the round-4 hole is closed exactly as intended: HEAD now agrees with the pre-Rec-8
baseline on all 3,252 of those verdicts, loses nothing anywhere else, and the only
divergence from baseline remains the 9 `workflow_path` type rejections — strictly
tighter, and correct. The R4-2 guard adds no losses (it is additive and dormant on
current data).

## 3. Defects found

No defect is introduced by `054e2c4`, `1c6698f` or `5e065a2`. Two informational items:

| ID | Severity | Location | Description |
| --- | --- | --- | --- |
| R5-1 | Info (**pre-existing**, surfaced while testing the guard's danger class) | `power_systems_library/tools/validate_catalogs.py:175` | A non-string `kind` (e.g. `["api_surface"]` or `{…}`) is never constrained, never dispatched, and never reported: `record_schema_cache.get(kind)` raises `TypeError: cannot use 'list' as a dict key`, so the validator dies with a traceback instead of printing a problem. Reproduced on the current fixed schemas in an `api_surface` catalog, a mixed catalog and `troubleshooting.json`. **Attribution:** the failure predates this round — the base commit `ce83311` crashes identically at its line 172 — and round 5 neither introduced nor worsened it; it exits non-zero, so it is loud rather than silently green. It matters here only because the R4-2 guard exists to make an unconstrained `kind` loud, and its `isinstance(kind, str)` test leaves exactly this adjacent input outside the guard. **Suggestion (optional):** replace the `isinstance(kind, str)` condition with `kind is not None` (the message already formats with `{kind!r}`) and hash-guard the dispatch lookup, so a non-string kind yields `kind ['api_surface'] has no record schema …` instead of a traceback. |
| R5-2 | Info (docs) | `docs/decisions.md` D19 (`validate_catalogs.py:178-188`) | D19 describes the guard's conditioning and dormancy accurately and records the D17→D19 supersession correctly, but does not mention the string-only limitation in R5-1. If R5-1 is accepted, the D19 note should gain one clause; if it is deferred, recording it as a known gap would keep the decision log aligned with the code. |

## 4. Verdict

**PASS** — all five section-4 commands succeed, all three inspection points hold, the
six negative-test scenarios behave exactly as predicted, and the differential re-run
returns **zero lost constraints** against the pre-Rec-8 baseline with the 3,252
previously-lost `api_surface` `kind` verdicts fully recovered. The R4-1 fix is a pure
addition that restores the invariant without touching anything else; the R4-2 guard is
correctly conditioned, dormant on every current catalog (17 records carry kinds with no
record schema — `platform` 3, `issue` 3, `example` 11 — and none is flagged, because
their catalogs constrain `kind`, while `sources`/`fixtures` never reach the guard as
they are not in `manifest.catalogs`), and fires precisely for the round-4 danger class
without double-reporting; the R3-1 owner note is clearly marked and non-destructive.
R5-1 and R5-2 are informational, R5-1 is pre-existing, and neither affects the verdict.

## 5. Required corrections

**None.** The round-4 Medium finding (R4-1) is closed and independently confirmed by
the differential. Optional follow-ups for owner disposition: R5-1 (hash-guard the kind
dispatch so a non-string `kind` reports instead of crashing) and R5-2 (one clause in
D19 if R5-1 is accepted or deferred).

## 6. Reproduction notes

- The differential used the repository's own `validate_record` with base schemas read
  from `git show 54c3525:<path>` and HEAD schemas plus the manifest `record_schemas`
  layer; catalog data is unchanged between those revisions, so the comparison isolates
  schema structure and the kind layer. The harness guards `kind` lookups with
  `isinstance(kind, str)`, so a non-string mutation is reported as a data problem rather
  than crashing the harness (that crash is R5-1, which the CLI-level probes exercise).
- Guard scenarios simulated the pre-fix slim by rewriting a throwaway copy's
  `items.required` to `["platform"]` and dropping the `kind` property, mirroring the
  round-4 `6f92724` slim.
- All probes ran against temporary copies of `power_systems_library`; `git status` is
  clean and no repository file was modified while producing this report.
- Line endings were judged from `git cat-file blob HEAD:<path>` and
  `git ls-files --eol`, never from working-tree bytes (`core.autocrlf=true` here).
- `validate_catalogs.py` was treated as the documented stdlib JSON-Schema subset (no
  `$ref`, no type-list/object/integer enforcement) — a known, deferred limitation (QA3),
  not a finding of this round.
