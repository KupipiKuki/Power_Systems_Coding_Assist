# QA/QC Report — Round 3: QA6/QA7 fixes + Rec 2 (review gate) + Rec 3 (`--check`)

- **Reviewer (name/handle):** Mistral Vibe (coding agent, acting as independent QA/QC)
- **Model (loaded) — REQUIRED:** ⚠️ **to be filled by the owner from the reviewer
  session header.** The loaded model ID is not exposed inside the agent session, so
  it cannot be quoted here without copying the example string in
  `docs/handoffs/QA_QC_Template.md:26` (which is exactly the provenance problem
  raised in finding R3-1 below). Host/CLI: Mistral Vibe CLI. This report should not
  be treated as model-attributed until this line holds an observed ID.
- **Date:** 2026-12-22
- **Commits reviewed:** `f0e7926`, `68a44e7` (base `e36774d`; `HEAD` is `038df22`,
  the handoff commit only — all three confirmed present)
- **Method:** static review, catalog validation, and isolated script execution. No
  target-runtime execution (MATPOWER/Octave, pandapower and PyPSA are not
  installed); `run_audit.py` was not run end-to-end. Line endings judged from repo
  blobs, never working-tree bytes.
- **Scope discipline:** E1, E2, QA3, QA4, Rec 8, the Rec 10 optional items, and
  every commit at or before `e36774d` are deferred/base and are not counted here.

## 1. Checks run and results

| # | Check | Command / method | Expected | Result |
| --- | --- | --- | --- | --- |
| 4a | Package integrity | `validate_catalogs.py` | `PASS`, exit 0 | **PASS** — `PASS: catalog paths resolve, record IDs are unique, and source IDs resolve.`, exit 0 |
| 4b | QA6 properties gone | 4 × `grep -l` over `schemas/catalogs/*.schema.json` | `examples.schema.json` only (+ `fixtures.schema.json` for `file`) | **PASS** — exactly that for all four properties |
| 4c | QA6 diff clean/minimal | `git show f0e7926 --stat` | 22 deletions per source schema, 3 insertions, no reformat | **PASS** — 5 × 22 deletions, +3 (README 2, CHANGELOG 1), no other line touched; sampled `core_p4` diff is a pure 4-property block deletion |
| 4d | `--check` on clean tree | `search_catalogs.py --check` | `PASS`, exit 0 | **PASS** — exit 0 |
| 4e | `--check` delegates | `diff` of `--check` vs `validate_catalogs.py` output | identical | **PASS** — empty diff, exit 0 (stderr included) |
| 4f | `--check` rejects filters | `--check --kind api` | stderr `--check does not accept query filters: --kind`, exit 2 | **PASS** — exact message, exit 2 |
| 4g | Normal search unchanged | `runpf --exact` | runpf record, exit 0 | **PASS** |
| 4h | Test suite | `python -m pytest tests -q` | 3 passed | **PASS** — 3 passed |
| 4i | Pre-existing retrieval | `issue --kind issue` | 3 hits, all `troubleshooting.json` | **PASS** |
| 4j | New docs are pure LF | `git cat-file blob HEAD:<path> \| tr -cd '\r' \| wc -c` | 0 each | **PASS** — `review_gate.md` 0, `decisions.md` 0, `audits/README.md` 0 |
| 1 | QA6 did not weaken example validation | `examples.schema.json` `required` array | four properties still required | **PASS** — `required` still lists `title`, `file`, `dependencies`, `expected_observables`, `execution_status`; only the five *source* schemas changed |
| 2 | Delegation is real | `grep -n` in `search_catalogs.py` | line 97 `return validate_catalogs.main()`, no duplicated drift logic | **PASS** — line 97 is `return validate_catalogs.main()`; import at line 93; the added block is argument rejection + delegation only, no re-implemented checks |
| 3 | Rec 2 cross-references resolve | existence check of every path referenced by the three docs | all present | **PASS** — `docs/handoffs/QA_QC_Template.md`, `docs/decisions.md`, `docs/audits/README.md`, `docs/review_gate.md`, `docs/validation/`, `docs/implementation_plan.md`, `validate_catalogs.py` all present; root `README.md:26-28` links all three new docs |
| 4 | Decision log provenance | structural parse of `docs/decisions.md` | D1–D14, each dated + referenced, append rule stated | **PASS** — 14 entries, all carry `· <date>` and `References:`; all 10 cited commits (`b9aa92c`, `3fade05`, `11c4472`, `8a53d41`, `3c95517`, `c1b3b5c`, `b4bde35`, `1fd2e4a`, `6058e73`, `f0e7926`) exist; the cited branch `codex/power-systems-0.1.1` exists and its tip is `b9aa92c`; append/never-renumber rule stated. Content accuracy caveat: see R3-1 |
| 5 | QA6 negative | example record with `file` removed, throwaway copy | FAIL, exit 1, `missing required fields file` | **PASS** — `examples/mp.p4.example.dc_power_flow: missing required fields file` |
| 6 | Rec 3 negative | rename referenced source `matpower-caseformat-81`, throwaway copy, `--check` | exit 1 naming the dangling `source_id` per record | **PASS** — exit 1, naming all four referencing records: `matpower_p1/mp.caseformat`, `matpower_p1/mp.result.bus.vm`, `matpower_distribution/mp.p5.case33bw`, `examples/mp.case9.acpf` |

Extra checks performed (not requested): D5's reference to `platforms.json` `known_gaps`
resolves — `platforms.json:14,26,38` carry record-level `known_gaps`, and the
pandapower record's entry matches D5's stated 4.0.0-vs-3.5.6 distinction; no
document claims the source catalogs carry `execution_status`, so the QA6 removal
leaves the documentation consistent; `--check` also rejects `--json` and a positional
query (exit 2); the repository is clean after the review.

## 2. Defects found

| ID | Severity | Location | Description |
| --- | --- | --- | --- |
| R3-1 | Medium (documentation/provenance) | `docs/decisions.md:96-100` (D14) | D14 states "rounds 1–2 used `deepseek-v4-1-flash-1017`". That conflicts with the round-1 artifact, which records no model ID and names a different reviewer: `docs/handoffs/QA_QC_Round1_Report.md:3-4` reads "**Reviewer:** Mistral Vibe (independent QA/QC pass, performed **in place of** the DeepSeek 4.1 Flash reviewer named in the handoff)". Round 2 does carry the ID, but on an owner-filled line whose provenance cannot be checked from the repository (`QA_QC_Round2_Report.md:4`), and the same string appears in `docs/handoffs/QA_QC_Template.md:26` as a *formatting example*, so its appearance there is not self-evidencing. In a repository whose review gate exists to make review provenance checkable (`docs/review_gate.md:20-22`), a decision entry that attributes both rounds to one model, while one of the two reports says otherwise and neither carries an observed session-header value for round 1, is an unverifiable claim of exactly the kind the repo rules forbid promoting. Content of the working agreement itself (bounded rounds, cross-model reviewer, agent commits locally / owner pushes) is sound. **Recommendation:** either record the observed `Applied: model <id>` value in the round-1 report (as an owner-appended note, not a rewrite) and cite it, or reword D14 to "rounds 1–2 named DeepSeek 4.1 Flash as the intended reviewer; per-round model IDs are recorded in each report (round 1: not recorded)". |
| R3-2 | Info (internal consistency) | `docs/audits/README.md:4-5,15,29,36` vs `docs/review_gate.md:44` | The two new docs disagree about where a QA/QC report lands: `audits/README.md` says `docs/handoffs/` "holds the *instructions sent to* a reviewer" while `docs/audits/` "holds the *reports a reviewer returns*", and it declares the naming convention `<phase>_<subject>_<type>.md`; `review_gate.md:44` allows a report "in `docs/audits/` **or** `docs/handoffs/`". Reality: `docs/audits/` contains only `README.md`, there is no `*_qaqc.md` or `*_audit.md` anywhere in the repo, and all three round reports plus the standing template live in `docs/handoffs/`. Nothing is broken, but the convention is currently aspirational and the two docs describe it differently. **Suggestion:** one line in `audits/README.md` stating that the round-based `QA_QC_Round<N>_Report.md` files predate the convention and remain in `docs/handoffs/`, or align `review_gate.md:44` to a single location. |
| R3-3 | Info (cosmetic) | `power_systems_library/tools/search_catalogs.py:74-88` | `--check` rejects `--kind`, `--platform`, `--version`, `--evidence`, `--exact`, `--detail`, `--json` and a positional query, but silently tolerates `--limit`: `search_catalogs.py --check --limit 5` runs the full check and exits 0. Harmless (the flag is meaningless in integrity mode), but a `--check --limit 5` invocation reads as a narrowed check. **Suggestion:** add `--limit` to the rejected list if the intent is "no filters at all", or document that `--limit` is ignored. |

Not defects, confirmed as the handoff states: `--check` does not itself re-derive
declared counts (D11 delegation is the intended design and `validate_catalogs.py`
already enforces reference integrity); `fixtures.schema.json` legitimately contains
`file`; `examples.schema.json` deliberately keeps `file`/`dependencies`/
`expected_observables`/`execution_status` as required.

## 3. Verdict

**PASS WITH FINDINGS** — every executable check in section 4 of the handoff passes
(a–j), all four inspection checks pass, and both negative tests behave as predicted,
so QA6/QA7, Rec 3 and Rec 2 are implemented as described: the four dead properties
are gone from the five source schemas without weakening example validation, `--check`
delegates and is byte-identical to the validator, rejects filters with exit 2, and
names stale records with exit 1 on drift. The verdict is not PASS only because
`68a44e7` introduces one Medium documentation defect (R3-1: an unverifiable
model-attribution claim in D14 that contradicts the round-1 artifact) plus two
informational consistency items. None of the three affects runtime behavior, and none
requires a code change.

## 4. Required corrections

None blocking merge; owner dispositions R3-1 before this report is filed as a
model-attributed artifact.

1. **R3-1 (recommended before acceptance):** reconcile D14 with
   `QA_QC_Round1_Report.md:3-4` — record an observed model ID per round, or reword
   D14 to describe the intended reviewer rather than asserting the model used.
2. R3-2 (optional): clarify in `docs/audits/README.md` why the round reports remain
   in `docs/handoffs/` and how they relate to the `<phase>_<subject>_<type>.md`
   convention.
3. R3-3 (optional): reject `--limit` in `--check` mode, or state that it is ignored.

## 5. Reproduction notes

- Both negative tests ran against a temporary copy of `power_systems_library` in the
  system temp directory (mutate → run the tool → discard), so the repository was not
  modified at any point; `git status` is clean after the review.
- Line endings were judged from `git cat-file blob HEAD:<path>` and
  `git ls-files --eol`, never from working-tree bytes (`core.autocrlf=true` here).
- `validate_catalogs.py` was treated as the documented stdlib JSON-Schema subset
  (`required`, `const`, `enum`, `type`, `minItems`, `allOf` if/then on `kind`); no
  full Draft 2020-12 semantics were assumed.
