# QA/QC Handoff — Round 3: QA6/QA7 fixes + Rec 2 (review gate) + Rec 3 (`--check`)

- **Reviewer (name/handle):** [fill in]
- **Model (loaded) — REQUIRED:** [exact loaded model name/ID — copy the `Applied: model <id>`
  session-header line, or check `/help` / `/model`. Do NOT write only the CLI/host name
  (e.g. "Mistral Vibe"); the host and the loaded model are different.]
- **Date:** 2026-12-22
- **Repo:** Power_Systems_Coding_Assist
- **Branch under review:** main
- **Base:** `e36774d` (QA/QC round-2 report — the last independently reviewed commit)
- **Commits under review:**
  - `f0e7926` — "Apply QA/QC round-2 findings QA6 and QA7"
  - `68a44e7` — "Add review-gate process artifacts (Rec 2) and search --check mode (Rec 3)"
- **Prepared by:** Mistral Vibe (coding agent)

---

## 1. Purpose

Independent QA/QC of the two commits made since the round-2 report (`e36774d`).

- `f0e7926` applies the round-2 reviewer's own findings **QA6** (remove four dead
  example-only properties from the five source-catalog schemas) and **QA7** (document the
  dedicated `examples.json` / `troubleshooting.json` catalogs in the package README). The
  round-2 reviewer is asked to confirm their findings were addressed correctly.
- `68a44e7` adds the **Rec 3** `search_catalogs.py --check` integrity mode and the **Rec 2**
  review-gate process artifacts (`docs/audits/`, `docs/decisions.md`, `docs/review_gate.md`).

## 2. Scope

**In scope (verify these):**
- `f0e7926`: QA6 property removal is clean and does **not** weaken example validation;
  QA7 README documentation.
- `68a44e7` Rec 3: `--check` delegates to `validate_catalogs.py`, exits non-zero on drift,
  rejects query filters, and leaves normal search unchanged.
- `68a44e7` Rec 2: the three new process docs exist, are well-formed, cross-reference real
  files, and are pure LF.

**Deferred — do NOT report these as defects of this round:**
- E1 (p4 filename collision), E2 (skill-instruction overlap), QA3 (schema duplication via
  copy not `$ref`), QA4 (plan checkbox), Rec 8 (record-level schemas), and the Rec 10
  optional items (alias registry, object index, readback harness, compare tool, CI).
- Commits at or before `e36774d` are the **base** (already reviewed) — not under review here.

## 3. Changes to verify

**Commit `f0e7926` (vs base `e36774d`):**
- 5 source schemas (`core_p4`, `matpower_distribution`, `matpower_p1`, `pandapower_p2`,
  `pypsa_p3` `.schema.json`) — the four properties `file`, `dependencies`,
  `expected_observables`, `execution_status` removed from `items.properties` (22 deletions
  each). `title` and `io_contract` correctly retained.
- `power_systems_library/README.md` — Contents list gains `references/examples.json` and
  `references/troubleshooting.json` lines (QA7).
- `CHANGELOG.md` — bullet.

**Commit `68a44e7` (vs `f0e7926`):**
- `power_systems_library/tools/search_catalogs.py` — new `--check` flag; delegates to
  `validate_catalogs.main()` (line 97); rejects query filters.
- **NEW** `docs/audits/README.md`, `docs/decisions.md` (decision log D1–D14), `docs/review_gate.md`.
- `README.md` (root) — project map gains links to the three new docs.
- `power_systems_library/README.md` — `search_catalogs.py` line mentions `--check`.
- `CHANGELOG.md` — two bullets.

## 4. Verification commands (run from repo root on the commit under review)

```bash
# (a) Package integrity — expect "PASS: ... source IDs resolve.", exit 0
python power_systems_library/tools/validate_catalogs.py

# (b) QA6: the 4 properties are GONE from source schemas, present only in examples/fixtures.
#     Expect ONLY examples.schema.json for these three:
grep -l '"execution_status"'    power_systems_library/schemas/catalogs/*.schema.json
grep -l '"expected_observables"' power_systems_library/schemas/catalogs/*.schema.json
grep -l '"dependencies"'        power_systems_library/schemas/catalogs/*.schema.json
#     Expect examples.schema.json AND fixtures.schema.json (file is legitimate in fixtures):
grep -l '"file"'                power_systems_library/schemas/catalogs/*.schema.json

# (c) QA6 diff is clean/minimal — expect 22 deletions per source schema, 3 insertions total, no reformat
git show f0e7926 --stat

# (d) Rec 3: --check passes on a clean tree — expect "PASS: ...", exit 0
python power_systems_library/tools/search_catalogs.py --check

# (e) Rec 3: --check output is BYTE-IDENTICAL to the validator (proves delegation, single source of truth)
#     Expect no output (empty diff):
diff <(python power_systems_library/tools/search_catalogs.py --check 2>&1) \
     <(python power_systems_library/tools/validate_catalogs.py 2>&1)

# (f) Rec 3: --check rejects query filters — expect stderr "--check does not accept query filters: --kind", exit 2
python power_systems_library/tools/search_catalogs.py --check --kind api

# (g) Rec 3: normal search unchanged — expect the runpf record, exit 0
python power_systems_library/tools/search_catalogs.py runpf --exact

# (h) Regression: test suite — expect 3 passed
python -m pytest tests -q

# (i) Regression: pre-existing retrieval — expect 3 hits, all references/troubleshooting.json
python power_systems_library/tools/search_catalogs.py issue --kind issue

# (j) Rec 2: new docs are pure LF in the repo blobs — expect 0 for each
for f in docs/review_gate.md docs/decisions.md docs/audits/README.md; do
  echo -n "$f CR="; git cat-file blob HEAD:"$f" | tr -cd '\r' | wc -c
done
```

Additional checks to perform by inspection:

1. **QA6 did not weaken example validation.** `examples.schema.json` still lists `file`,
   `dependencies`, `expected_observables`, `execution_status` in its `required` array. Confirm
   the four properties were removed only from the five *source* schemas, not from
   `examples.schema.json`.
2. **Rec 3 delegation is real.** `search_catalogs.py` line 97 reads `return validate_catalogs.main()`;
   there is no re-implemented drift logic duplicated in `search_catalogs.py`.
3. **Rec 2 cross-references resolve.** Every file referenced by `docs/review_gate.md`,
   `docs/audits/README.md`, and `docs/decisions.md` (e.g. `docs/handoffs/QA_QC_Template.md`,
   `docs/decisions.md`, `docs/audits/README.md`) exists; the root `README.md` project map links
   to all three new docs.
4. **decisions.md provenance.** Each entry D1–D14 carries a date and a commit/reference; the log
   states entries are appended, not renumbered.

Negative tests (on a throwaway copy of `power_systems_library/`, or in-memory):

5. **QA6 negative.** Remove the `file` field from one `example` record in `examples.json`, then run
   `validate_catalogs.py` — expect FAIL, exit 1, `missing required fields file`. (Confirms example
   validation is intact after QA6.)
6. **Rec 3 negative.** In `sources.json`, rename a source `id` that a catalog record references
   (e.g. `matpower-caseformat-81`), then run `search_catalogs.py --check` — expect exit 1 naming the
   dangling `source_id` in each referencing record. Restore the copy afterwards.

## 5. Expected results

- `validate_catalogs.py` and `search_catalogs.py --check` both print `PASS`, exit 0, with
  byte-identical output; `pytest` reports 3 passed.
- The four properties appear only in `examples.schema.json` (and `fixtures.schema.json` for `file`);
  example validation still rejects an example missing `file`.
- `--check` exits 2 on query filters and exit 1 (naming stale records) on drift; normal search and
  issue/runpf retrieval are unchanged.
- The `f0e7926` diff is minimal (22 deletions per source schema, no reformat); the three new docs are
  well-formed, cross-referenced, and pure LF.

## 6. Notes and caveats for the reviewer

- **`--check` deliberately delegates, not re-implements.** Unlike the OpenDSS reference, this repo has
  no denormalized derived index (declared counts / embedded id lists) for a check to re-derive, and
  `validate_catalogs.py` already enforces reference integrity. So `--check` calls
  `validate_catalogs.main()` rather than duplicating logic (owner decision D11). A finding that
  "`--check` does not itself re-derive counts" is expected behavior, not a defect.
- **`validate_catalogs.py` uses a simplified stdlib custom validator** (a subset of JSON Schema:
  `required`, `const`, `enum`, `type` string/array, `minItems`, `allOf` if/then on `kind`), not full
  `jsonschema`. Do not assume full Draft 2020-12 semantics.
- **`fixtures.schema.json` legitimately contains `file`** (fixtures reference an example file); its
  presence there is not a QA6 miss.
- **Do not run `run_audit.py` end-to-end** — it needs the MATPOWER/Octave and pandapower/PyPSA target
  runtimes, which are not installed here.
- **Judge line endings by repo blobs** (`git cat-file blob HEAD:<path>`), not working-tree bytes
  (`core.autocrlf=true` on this machine; working-tree CRLF is an expected checkout artifact).
- The Rec 2 docs are **process artifacts** (conventions, decision log, process description). Review
  them for accuracy, internal consistency, and working cross-references — not for runtime behavior.

## 7. Report template — reviewer fills this in

Return findings as `docs/handoffs/QA_QC_Round3_Report.md` (or reply inline):

```
Reviewer (name/handle):
Model (loaded) — REQUIRED: exact loaded model name/ID, not just the CLI/host.
Date:
Commits reviewed: f0e7926, 68a44e7
Checks run and results (pass/fail per check in section 4):
Defects found (id, severity, file:line, description):
Verdict: PASS / PASS WITH FINDINGS / FAIL
Required corrections (if any):
```

A "PASS" requires every check in section 4 to succeed and no new defect introduced by the commits.
Record any discrepancy as a finding rather than editing files directly; the owner dispositions
findings before merge. Commit the report verbatim as the reviewer's artifact.
