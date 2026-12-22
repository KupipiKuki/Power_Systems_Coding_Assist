# QA/QC Report — Round 2: examples.json extraction

- **Reviewer (name/handle):** Mistral Vibe (coding agent, acting as independent QA/QC)
- **Model (loaded) — REQUIRED:** `deepseek-v4-1-flash-1017` *(filled by the owner from
  the reviewer session header `Applied: model deepseek-v4-1-flash-1017`; host/CLI: Mistral Vibe CLI).*
- **Date:** 2026-12-22
- **Commit reviewed:** `c1b3b5c` — "Extract examples into a dedicated examples.json
  catalog (Rec 7 remainder)", base `3c95517` (both confirmed present; `HEAD` is
  `6d074d7`, the handoff commit only).
- **Method:** static review, catalog validation, and isolated script execution.
  No target-runtime execution (MATPOWER/Octave, pandapower and PyPSA are not
  installed); `run_audit.py` was not run end-to-end, only its `audit_inventory`
  logic. Line endings judged from repo blobs, never working-tree bytes.
- **Scope discipline:** Rec 2, Rec 3, E1, E2, QA3, QA4 and the Rec 4 governance
  commit `3c95517` are deferred/base and are not counted here.

## 1. Checks run and results

| # | Check | Command / method | Expected | Result |
| --- | --- | --- | --- | --- |
| 4a | Package integrity | `validate_catalogs.py` | `PASS`, exit 0 | **PASS** — `PASS: catalog paths resolve, record IDs are unique, and source IDs resolve.`, exit 0 |
| 4b | Examples resolve to the new catalog | `search_catalogs.py mp.case9.acpf --exact` | `Catalog: references/examples.json` | **PASS** — resolved from `references/examples.json` |
| 4c | Pre-existing retrieval unchanged | `search_catalogs.py issue --kind issue` | 3 hits, all troubleshooting.json | **PASS** — exactly 3, all `references/troubleshooting.json` |
| 4d | Test suite | `python -m pytest tests -q` | 3 passed | **PASS** — 3 passed |
| 1 | Verbatim move | Raw record-block extraction + comparison against `3c95517` | all 11 byte-identical | **PASS** — see §2 |
| 2 | Clean, minimal diff | `git diff 3c95517..c1b3b5c --stat` | small per-file deltas | **PASS** — `pandapower_p2.json` −25, `pypsa_p3.json` −52, `core_p4` −143, `matpower_p1` −25, `matpower_distribution` −25, `examples.json` +275, schemas 24 each, manifest 6, CHANGELOG 1. No mass reformat (see §3) |
| 3 | Fixture cross-references | Independent check of all 6 baselines against indexed examples | match on `file`, `version`, `platform` | **PASS** — 6/6 match; also enforced by `validate_catalogs.py` |
| 4 | `example_id` resolution | Every `example_ids` entry across all catalogs | all resolve | **PASS** — 48 references, 0 unresolved |
| 5 | `audit_inventory` | Called directly with the manifest | 11 examples + 6 fixtures, one record per file | **PASS** — 11 examples (4 MATPOWER / 3 pandapower / 4 PyPSA), 6 fixtures, no exception |
| 6 | Negative tests (throwaway copies) | Six mutations, then `validate_catalogs.py` | all rejected | **PASS** — 6/6, see §4 |

Additional integrity checks (not requested, cheap): 10 manifest `catalogs` keys =
10 `schemas` keys with no unmatched key and no missing file; `examples.json` is the
only catalog containing `kind: "example"`; all 82 tracked blobs contain zero CR;
`search_catalogs.py --kind example --json --limit 20` returns 11 records, all from
`references/examples.json`, and `--platform matpower` returns 4.

## 2. Verbatim-move evidence

Compared each record's **raw JSON text block** (brace-matched, not re-serialised)
plus parsed value and key order, base `3c95517` → commit `c1b3b5c`:

| Source catalog | Records moved | Value | Key order | Raw text |
| --- | --- | --- | --- | --- |
| core_p4 | 6 | identical | identical | identical |
| matpower_distribution | 1 | identical | identical | identical |
| matpower_p1 | 1 | identical | identical | identical |
| pandapower_p2 | 1 | identical | identical | identical |
| pypsa_p3 | 2 | identical | identical | identical |

- 11/11 records round-trip exactly; no field added, dropped, reordered or altered.
- Record order in `examples.json` follows the source catalogs' order; no extra records.
- Source catalogs at `c1b3b5c` hold **only** the non-example records, in their
  original order, with byte-identical text (core_p4 18, matpower_distribution 3,
  matpower_p1 5, pandapower_p2 10, pypsa_p3 9). Totals reconcile with the base
  (24−6, 4−1, 6−1, 11−1, 11−2).

## 3. On the intentional compact formatting (explicitly not flagged)

The `pandapower_p2.json` and `pypsa_p3.json` diffs are pure deletions of the two
example blocks and one example block respectively — no surrounding lines are
rewritten. Measured at both revisions: line counts fall by exactly 25 and 52, while
the count of single-line nested objects (`{"policy"…`) is **unchanged** at 208 and
128. So the format-preserving edit held and the amended commit is clean; nothing
here needs "fixing". `examples.json` itself is plain two-space-indented JSON with no
inline nested objects — expected, since it carries no `io_contract` blocks.

## 4. Negative tests (throwaway copies only)

| Mutation | Observed rejection |
| --- | --- |
| Example id duplicated into another catalog | `duplicate record ID across catalogs: mp.p4.example.dc_power_flow` |
| `platform: "matpower"` (mis-cased) in `examples.json` | `invalid platform 'matpower'` |
| Example record re-buried in `core_p4.json` | `invalid kind 'example'` |
| Example record missing `file` | `missing required fields file` (+ fixture mismatch cascades) |
| Undeclared field `workflow_path` on an example | `unexpected field workflow_path` |
| Example record deleted from `examples.json` | `unknown example_id mp.case9.acpf`, and `audit_inventory` raises `Each shipped .py or .m example must have exactly one catalog record.` |

The repository was not modified; `git status` is clean after the review.

## 5. Defects found

No defect introduced by `c1b3b5c`. Informational items only:

| ID | Severity | Location | Description |
| --- | --- | --- | --- |
| QA6 | Info | `schemas/catalogs/{core_p4,matpower_p1,pandapower_p2,pypsa_p3,matpower_distribution}.schema.json` | The dead `example` kind and its `allOf` rule were removed as scoped, but the four example-only record properties (`file`, `dependencies`, `expected_observables`, `execution_status`) are still declared in all five source schemas while no record in those catalogs uses them (verified: 0 uses in each). This is the same class of dead vocabulary as round-1 QA2, which the owner chose to remove; because those schemas keep `additionalProperties: true`, a stray `execution_status` on an `api`/`workflow` record would validate silently. Optional cleanup, not required by this round's stated scope. |
| QA7 | Info | `power_systems_library/README.md`, `docs/release.md` | The new catalog is documented only in `CHANGELOG.md`; the README "Contents" list still reads `schemas/: initial JSON Schemas for platform records and manifest` and neither doc names `references/examples.json`. Retrieval is catalog-agnostic so nothing is broken — a one-line mention in a later doc pass would keep the package README accurate. |

Positive note on schema quality: `examples.schema.json` is stricter than the
per-catalog rules it replaces — `kind` is `const`, `platform` uses the three-value
enum (the round-1 QA1 pattern applied proactively), `title`/`file`/`dependencies`/
`expected_observables`/`execution_status` are required with `minLength` on the
string fields, and `additionalProperties: false` is enforced at record level.

## 6. Verdict

**PASS** — every check in section 4 of the handoff succeeds, the move is provably
verbatim, the diff is minimal with the intentional compact formatting preserved,
fixture and `example_id` cross-references and the audit inventory all hold, and no
new defect was introduced. QA6 and QA7 are informational and can ride along in a
future cleanup round.

## 7. Required corrections

None. Optional follow-ups (owner disposition, deferrable): drop the four dead
example-only properties from the five source schemas (QA6); mention
`references/examples.json` in the package README (QA7); fill the model ID field at
the top of this report before filing it as a model-attributed artifact.
