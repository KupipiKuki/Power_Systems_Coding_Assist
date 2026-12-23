# QA/QC Report — Remediation Round 1

- **Reviewer:** Mistral Vibe (independent QA/QC pass, performed in place of the
  DeepSeek 4.1 Flash reviewer named in the handoff)
- **Date:** 2026-12-22
- **Commits reviewed:** `3fade05` (EOL normalization), `11c4472` (schema
  decoupling + troubleshooting catalog). Handoff commit `1fdee6b` reviewed for
  accuracy only.
- **Branch:** `remediation/qaqc-round-1`, base `main` @ `b9aa92c` (tag `v0.1.1`)
  — both confirmed.
- **Scope discipline:** Rec 2, Rec 3, Rec 4, the Rec 7 `examples.json` remainder,
  E1 and E2 were treated as deferred and are **not** counted against this round.

> **Owner note (added 2026-12-22, post-review; does not alter the reviewer's text
> above).** The loaded reviewer model is owner-confirmed as **DeepSeek V4.1 Flash
> (Mistral Hosted)**, provider `mistral` (API base `https://api.mistral.ai/v1`),
> run inside the Mistral Vibe CLI — i.e. the review was performed *using* that
> model, which resolves the "in place of" wording in the Reviewer line above. The
> exact slug `deepseek-v4-1-flash-1017` (asserted in decision D14 and the round-2
> report) is not printed by the session footer (display name only), so slug-level
> precision remains owner-asserted rather than footer-confirmed. This completes
> the model-identification documentation for round-3 finding R3-1.

## 1. Checks run and results

Method: static review, catalog validation, and isolated script execution. No
target-runtime execution (no MATPOWER/Octave, pandapower or PyPSA installed);
`run_audit.py` was not run end-to-end, per the handoff.

| # | Check | Command / method | Expected | Result |
| --- | --- | --- | --- | --- |
| 4a | Package integrity | `python power_systems_library/tools/validate_catalogs.py` | `PASS…`, exit 0 | **PASS** — `PASS: catalog paths resolve, record IDs are unique, and source IDs resolve.`, exit 0 |
| 4b | Issue records resolve to new catalog | `search_catalogs.py issue --kind issue` | 3 hits, each `references/troubleshooting.json` | **PASS** — exactly 3 hits, all from `references/troubleshooting.json` |
| 4c | Pre-existing retrieval intact | `search_catalogs.py runpf --exact` | the `runpf` api record | **PASS** — `[api] runpf` from `references/matpower_p1.json` |
| 4d | Commit 1 is mechanical | `git show 3fade05 --ignore-cr-at-eol --stat` | only `.gitattributes` | **PASS** — `1 file changed, 6 insertions(+)`; full stat shows 49 files / +4593/−4587, i.e. net +6 lines = the new `.gitattributes` only |
| 4e | Committed blobs are LF | `git cat-file blob HEAD:…/manifest.json \| grep -c $'\r'` | `0` | **PASS** — `0` |
| 1 | Decoupling is real (negative) | Mutated copies of the package, then `validate_catalogs.py` | non-matching platform rejected | **PASS** — `platform must equal pandapower` / `platform must equal pypsa`; `kind: "result"` in `matpower_distribution` rejected with `invalid kind 'result'`; non-`issue` kind and missing `title` in `troubleshooting` rejected |
| 2 | Manifest consistency | Programmatic set compare + file existence | catalog↔schema keys match, files exist | **PASS** — 9 catalog keys = 9 schema keys, no unmatched key, every referenced file exists |
| 3 | Issue move is verbatim | Diff of `main:core_p4.json` against working catalogs | 3 records unchanged, no other record touched | **PASS** — 27 → 24 records; the 3 `issue` records are byte-equal on `id`, `kind`, `platform`, `version_scope`, `title`, `summary`, `source_ids`, `example_ids`, `evidence_level`; the 24 surviving records are *identical and in the same order*; `core_p4.json` has zero `issue` records |
| 4 | No dangling schema reference | `grep -rn …` repo-wide, incl. tools, receipts, docs | nothing points at the removed schema | **PASS** — only narrative mentions in `CHANGELOG.md` and the handoff itself; no code, manifest, receipt or doc path reference remains |
| — | Tool suites unaffected | `python -m pytest tests -q` | pass | **PASS** — 3 passed |
| — | Audit inventory logic | `run_audit.audit_inventory(manifest)` called directly | 11 examples, 6 fixtures | **PASS** — 11 examples (4 MATPOWER / 3 pandapower / 4 PyPSA), 6 fixtures, all example files present, all fixture `example_id`s registered |
| — | Tool path coupling | `grep` for hardcoded `references/`/`schemas/` paths in `tools/*.py` | manifest-driven | **PASS** — every tool resolves catalogs through `manifest["catalogs"]`; the new catalog is picked up with no code change |
| — | EOL end state, repo-wide | all 75 tracked blobs scanned | 0 CRLF | **PASS** — 75 tracked, 0 blobs contain CRLF or any CR; base `b9aa92c` had 69 tracked files / 48 with CRLF, so the "48 normalized" claim is exact |
| — | `.gitattributes` effective | `git check-attr text eol` | `text: auto` everywhere | **PASS** — applies to all paths; no binary/`.bat`/`.ps1` files are tracked, so no corruption risk |
| — | No validation weakening from the move | Compared old `core_p4` issue branch with new `troubleshooting` schema | not looser | **PASS** — the old catalog had **no** `allOf` branch for `issue`; the new schema adds required `title` and `example_ids`, so the move *tightens* validation |

Additional retrieval regression sweep (documented commands from
`power_systems_library/README.md` and `docs/release.md`) all pass: `island
--kind issue --platform pandapower --json`, `dispatch --kind issue --platform
PyPSA`, `power flow --kind platform`, `--kind example --platform PyPSA
--evidence Observed-working --json` (4 records), `PQSUM --exact --detail
--platform MATPOWER --version 8.1`, and an exact-title lookup of a moved issue
record.

## 2. Defects found

No defect in the two commits blocks the round. Nothing found that contradicts a
claim in the handoff. Findings below are consistency/robustness items, ordered
by value.

| ID | Severity | Location | Description |
| --- | --- | --- | --- |
| QA1 | Low | `power_systems_library/schemas/catalogs/troubleshooting.schema.json:36` | `platform` is declared as `{"type": "string"}`, so any spelling validates. The sibling multi-platform catalog constrains the same field: `core_p4.schema.json:34` uses `{"enum": ["MATPOWER", "pandapower", "PyPSA"]}`. Consequence: a typo or case drift (`"pypsa"`, `"Pypsaa"`) would pass validation but silently drop out of the documented `--platform` filters. Proven with mutated temp copies: current schema → `validator rc=0 ACCEPTED`; same data against `{"enum": [...]}` → `FAIL - troubleshooting/…: invalid platform 'Pypsaa'`, so the suggested fix is enforced by the existing custom validator. Existing 3 records are correct, so this is hardening, not a data error. |
| QA2 | Low | `power_systems_library/schemas/catalogs/core_p4.schema.json:36` | The `kind` enum still lists `"issue"` after the records moved out, and there is no `allOf` branch for it. The catalog no longer contains (or should contain) issue records, so the entry is dead vocabulary that permits re-burying an issue record in `core_p4` without any schema objection. Consider removing `"issue"` from that enum as part of closing Rec 7. |
| QA3 | Info | `schemas/catalogs/matpower_p1.schema.json` vs `matpower_distribution.schema.json`; `pandapower_api_surface.schema.json` vs `pypsa_api_surface.schema.json` | Decoupling is implemented by duplication, not by shared `$ref` definitions. Measured: the two MATPOWER schemas differ only in `title` (line 3), the `"result"` enum member (line 35) and its `allOf` branch; the two api_surface schemas differ only in `title` (line 3) and the `platform` const (line 53). This is exactly what the recommendation asked for and matches the reference project, but a future field addition must be applied twice or the pair will drift. Worth a note in the maintenance guidance if duplication grows. |
| QA4 | Info | `docs/implementation_plan.md:69` | `- [ ] Define schemas for API, field/component, workflow, example, issue, and source records.` is still unticked although the `issue` schema now exists. The item bundles the `source` record schema, which is deferred (Rec 4), so leaving it unticked is defensible — but the deliverable should be reflected when Rec 4 lands so phase status stays current per repo rules. Owner disposition, not a code change. |
| QA5 | Info | working tree | `git ls-files --eol` reports `75 × i/lf` with `47 w/crlf` and `28 w/mixed`: the on-disk files predate the normalization and `core.autocrlf=true` produces CRLF on checkout. Index/blobs are pure LF and `git status` is clean, so this is the expected local artifact described in the handoff caveat, not a defect. A fresh clone will be consistent. |

Pre-existing conditions noticed but **not** introduced by these commits and not
counted here:

- `schemas/catalogs/manifest.schema.json` is the only schema file not registered
  in `manifest.json → schemas`, and nothing validates `manifest.json` against it,
  so the new `troubleshooting` registration is itself unvalidated (it is generic,
  free-form, so nothing is broken).
- `references/platforms.json` embeds `… ; accessed 2026-12-14` inside
  `version_scope`, so `search_catalogs.py power flow --kind platform` prints
  `accessed 2026-12-15…; accessed 2026-12-14` twice on that line. Cosmetic data
  wart, untouched by this round.

## 3. Verdict

**PASS WITH FINDINGS** — all five section-4 checks succeed, all four inspection
checks succeed, and neither commit introduces a functional or data defect. The
two commits do what the handoff says: catalogs are genuinely decoupled and
platform-fenced, the repository now stores pure LF with `.gitattributes` in
place, and the three `issue` records moved verbatim into a dedicated catalog that
is stricter than the schema that previously covered them. QA1 and QA2 are
low-severity consistency items that the owner may fold into the next round
(`search_catalogs.py --check` / Rec 7 remainder) rather than block merge.

## 4. Required corrections

None blocking merge.

Suggested, low priority (any of these may be deferred by owner decision):

1. QA1 — constrain `troubleshooting.schema.json` `platform` to
   `{"enum": ["MATPOWER", "pandapower", "PyPSA"]}`.
2. QA2 — drop `"issue"` from `core_p4.schema.json`'s `kind` enum.
3. QA4 — revisit the `docs/implementation_plan.md:69` checkbox when the source
   record schema (Rec 4) lands.

## 5. Reproduction notes

- Negative tests ran against temporary copies of `power_systems_library`
  (mutate → run `validate_catalogs.py` → discard). The repository was not
  modified; `git status` is clean after the review.
- Line endings were judged from `git cat-file blob HEAD:<path>` and
  `git ls-files --eol`, never from working-tree bytes.
- `validate_catalogs.py` was treated as the documented JSON-Schema subset
  (`required`, `const`, `enum`, `type`, `minItems`, `allOf` if/then on `kind`);
  no full Draft 2020-12 semantics were assumed, and record-level
  `additionalProperties`, `implementation` object/null typing and top-level
  catalog constraints are known to be unchecked.
