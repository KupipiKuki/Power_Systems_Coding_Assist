# QA/QC Handoff & Report Template

Reusable template for independent QA/QC review rounds. To start a round, copy this
file to `docs/handoffs/QA_QC_Round<N>_Handoff.md`, replace every `[bracketed]`
placeholder, and hand it to the reviewer. The reviewer returns a report built from
the report template in section 8.

---

## 1. Review header — fill in

- **Reviewer (name/handle):** [who performs the review]
- **Model (loaded) — REQUIRED:** [exact loaded model name/ID, not just the CLI/host]
- **Date:** [YYYY-MM-DD]
- **Repo:** [repository name]
- **Branch under review:** [branch name]
- **Base:** [base ref / commit SHA]
- **Commits under review:** [list of commit SHAs + one-line subjects]

> **Model identification (required).** On the `Model (loaded)` line, state the exact
> loaded model name/ID — do **not** write only the CLI/host name (e.g. "Mistral
> Vibe"). The host CLI and the loaded model are different things, and writing only
> the host makes it impossible to tell which model actually performed the review.
> In Mistral Vibe the loaded model is shown in the session-header line
> `Applied: model <id>` (also via `/help` or `/model`); copy that identifier
> verbatim (e.g. `deepseek-v4-1-flash-1017`). Recording it makes cross-model
> independence verifiable and prevents a host name being mistaken for the model.

## 2. Purpose

[Why this review is requested — what change or defect set it covers, and the
reference/benchmark it is measured against.]

## 3. Scope

**In scope (verify these):**
- [item + the defect it closes]

**Deferred — do NOT report these as defects of this round:**
- [item + reason it is out of scope this round]

## 4. Changes to verify

[For each commit: SHA, subject, what changed, and why. Keep the functional diff
small and self-contained so the review stays bounded.]

## 5. Verification commands

[Copy-paste commands the reviewer runs from the repo root. Include the package
integrity check, retrieval spot-checks, a negative test that proves any new
constraint actually enforces, and a check that mechanical commits changed no
content (e.g. `git show <sha> --ignore-cr-at-eol --stat`).]

## 6. Expected results

[What success looks like for each check in section 5.]

## 7. Notes and caveats for the reviewer

- **Judge line endings by repo blobs, not working-tree bytes** when a repo uses
  `core.autocrlf`. Inspect committed content with `git cat-file blob HEAD:<path>`.
- Note whether the project validator is a **full JSON-Schema engine or a simplified
  subset**, so the reviewer does not assume semantics that are not enforced.
- **Do not run target-runtime suites end-to-end** if the required runtimes are not
  installed; say what was verified separately instead.
- [Any round-specific caveats.]

## 8. Report template — reviewer fills this in

Return findings as `docs/handoffs/QA_QC_Round<N>_Report.md` (or reply inline):

```
Reviewer (name/handle):
Model (loaded) — REQUIRED: exact loaded model name/ID, not just the CLI/host.
Date:
Commits reviewed:
Checks run and results (pass/fail per check in section 5):
Defects found (id, severity, file:line, description):
Verdict: PASS / PASS WITH FINDINGS / FAIL
Required corrections (if any):
```

A "PASS" requires every check in section 5 to succeed and no new defect introduced
by the commits under review. Record any discrepancy as a finding rather than
editing files directly; the owner dispositions findings before merge. Commit the
reviewer's report verbatim as their artifact; the owner applies accepted fixes in a
separate commit.

**Reviewer hand-off discipline.** The reviewer RETURNS the report (inline or as a
file) and does NOT commit it, edit source files, or revise their own report after
submission. The OWNER commits the reviewer's report verbatim as the reviewer's
artifact and applies accepted fixes in separate commits. If a reviewer needs to
correct their report, they return a revised version to the owner, who commits it —
preserving a clear, auditable chain of who wrote and who committed each artifact.
