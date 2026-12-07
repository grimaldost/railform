Spec-hash: 935398b55bbbdefc0c0bd23d2e49db963985c8547358ee82d54faa56f3470984

Saved as the reviewer returned it. The pass names no machine path, so nothing was replaced by
`~/`. The Spec-hash above is `keel spec-hash` of the spec the pass read (file sha256 db3e4c33…),
stamped before the round-2 fold.

Pre-mortem, round 2 (re-gate), run blind: DESIGN pass plus SERIES pass. Spec `docs/specs/2026-12-06-backlog-railform.md` as folded at 7f1c8c8 (sha256 db3e4c33…, the value pinned in series.toml). Base origin/main 0e5e7f9. Directive file read: keel 0.25.1 `templates/pre-mortem-prompt.md`. The profile is `code`, so no profile sheet applies. No vocabulary was pasted, so this pass raises no findings about nouns. `<series>` stands for the out-of-tree series folder `backlog-2026-12-railform`. `convoy:` stands for the convoy source checkout. I leave out absolute paths because this file lands in a public repository.

```yaml
- id: FM-16
  severity: MAJOR
  evidence: "docs/specs/2026-12-06-backlog-railform.md:219-221 (FM-12 fold) says a late merge is fixed by re-dating 'in a new commit of the same three kinds'. The oracle requires exactly three commits and exactly one `release: 0.4.1` commit (<series>/oracles/test_pr02_release.py:120-126, :129-133). The spec runs the gate and oracle only 'before the pull request opens' (:215). release-check fails any `release:` commit in <tag>^1..<tag> that touches a path outside the release metadata (src/railform/release_check.py:24-27, :531-543), and it runs again every day (:12-14), so the tag cannot be moved. PR02.md:48-50 repeats the rule. One re-date commit that changes CHANGELOG.md and both workflows breaks release-check for good after the tag push. Split into two commits, the branch breaks the oracle, which nobody re-runs."
  smallest_fix: "§2 and PR02.md: replace 're-dated in a new commit of the same three kinds' with 're-dated by rewriting the three commits in place (same subjects and files), force-pushing release/0.4.1, then re-running the gate and oracle-pr02 and waiting for every check before the merge'."
  disconfirming_test: "On a scratch copy of the release branch, add one `release: 0.4.1` commit that changes CHANGELOG.md and .github/workflows/python-ci.yml, then run oracle-pr02: the three-commit test goes red. Run release-check with RAILFORM_PULLS_FILE on a local annotated tag: it fails with `release-commit`."
  consumed_input: "release_check._release_commits reads `git rev-list <merge>^1..<merge>` and the changed paths of each `release:` commit; the oracle reads `git log origin/main..HEAD`."
  target_section: "§2 'Order on GitHub'; prompts/PR02.md Rules"
- id: FM-17
  severity: MAJOR
  evidence: "docs/specs/2026-12-06-backlog-railform.premortem.md:106 quotes the owner's request word for word, in Portuguese. That file lands in public railform through PR01 (spec:13-16). It is already committed in 7f1c8c8, which is local and not pushed (worktree reflog), so every PR01 commit carries it into the public PR history. The spec's evidence that this is safe is 'both pass railform private-refs' (spec:15). But the paths half of private-refs flags only home-directory paths (src/railform/private_refs.py:6-22). Names need the egress mode with --names-file (:45-48), and nobody runs it. The plan lists this as an accepted risk, not as a decision the owner can veto. Once published, a veto cannot undo it."
  smallest_fix: "Before PR01 is cut: amend 7f1c8c8 (unpushed, so no history is lost) so that premortem.md:106 gives a paraphrase or '[owner's request, kept in the private notes]' instead of the quote, and record the redaction in the Fold ledger. Change spec:15 to 'pass private-refs (home paths only) and were read by hand for owner quotes and private names'."
  blast_radius: "Every file that lands through PR01's range (the spec, premortem.md, this r2 file) and every commit message in that range."
  disconfirming_test: "`git log -p origin/main..docs/backlog-2026-12-railform -- docs/specs` read for non-English quoted text and private names. Any hit is published once PR01 is pushed."
  target_section: "header Output artifact(s); Fold ledger; premortem.md:106"
- id: FM-18
  severity: MINOR
  evidence: "FM-12's rules (merge only when green, the bare merge command, never --admin, hand to the owner if protection blocks) were folded for §2 only (spec:216-219). PR01.md:43 says 'Do not push and do not open a pull request', and no section says who opens PR01, how it merges, or when. The local series gate (series.toml:52-101) leaves out the PR-only CI jobs: commit-range, pr-text, branch-name, private-refs --diff --event, changelog-gate and version-sites --base (.github/workflows/python-ci.yml:106-174). Those jobs are the ones that judge PR01's spec commits and its PR text."
  smallest_fix: "Manifest note: 'PR01 is opened and merged by the supervising session under §2's merge rules (every check green, including the PR-only jobs; bare --merge; never --admin; owner hand-off if protection blocks); PR02 starts only after that merge'."
  disconfirming_test: "Read the plan and prompts for an actor and a merge rule for PR01: none is named."
  target_section: "PR ↔ section manifest; Numbered sections preamble"
- id: FM-19
  severity: MINOR
  evidence: "spec:218-223: if protection blocks, the build phase 'stops and hands it to the owner'. The next sentence, 'After the merge the tag is laid…', names no actor. PR02.md:46-50 gives the rest to 'the session that merges'. After an owner merge, the annotated tag (the step that delivers the Goal, spec:101-102) and the re-date duty have no owner, and an untagged release reaches no adopter."
  smallest_fix: "§2: 'after an owner-handled merge the supervising session resumes, verifies the merge commit and lays and pushes the annotated tag; if the owner merges on a later day, the heading date stays (re-dating applies only before a build-phase merge)'."
  disconfirming_test: "Ask the spec who runs `git tag -a v0.4.1` after the owner merges: no sentence answers."
  target_section: "§2 'Order on GitHub'"
- id: FM-20
  severity: MINOR
  evidence: "FM-7's list of probes that cannot answer includes 'the main checkout's branch is unborn' (spec:173-175, PR01.md:20-22), and the in-repo test requires 'unborn-main case (exit 0, no warning)' (spec:188). FM-8 then moved the predicate to 'hooks.dir is a directory on disk' (spec:167, :171-172). A check on disk answers fine when the branch is unborn, and an unborn main without the directory on disk runs no hooks, which is the defect itself. The two folds contradict each other, and the test forces code that hides a true warning."
  smallest_fix: "§1 and PR01.md: drop 'the main checkout's branch is unborn' from the cannot-answer list, and make the unborn-main in-repo test assert exit 0 and `arm pass ok` only."
  disconfirming_test: "Main checkout on an orphan branch with no .githooks on disk, a linked worktree, `railform arm` there, then commit in the main checkout: no hook runs."
  target_section: "§1; prompts/PR01.md"
- id: FM-21
  severity: MINOR
  evidence: "Recording this round's certification changes the spec's bytes. `convoy run` pre-flight blocks when the pin differs (convoy: src/convoy/interface/preflight_probe.py:269-314, called from run_service.py:220). The Output artifact(s) line names only the round-1 file (spec:13-14), yet the certification block will cite premortem-r2.md (spec:291). If that file stays out of PR01, the public spec cites a missing file. If the certification commit lands after convoy cuts PR01, the public spec says NEEDS-REVISION."
  smallest_fix: "Fold step: commit the certification and premortem-r2.md on the base branch before `convoy run`, re-pin spec_sha256, re-run `convoy validate`, and add premortem-r2.md to Output artifact(s) and PR01's file list."
  disconfirming_test: "`convoy validate` on the series after the certification edit without a re-pin: a spec_pin problem, exit 2."
  target_section: "header Output artifact(s); Series gate on the base"
- id: FM-22
  severity: MINOR
  evidence: "<series>/oracles/test_pr02_release.py:53-67 checks the #58/#59 entries and an empty [Unreleased], but never checks that §1's entry moved into 0.4.1. A release that drops it (deleting the entry also empties [Unreleased]) stays green. spec:194 says §2 ships §1."
  smallest_fix: "Advisory: add §1's CHANGELOG sentence (fixed once PR01 merges) as a third substring in the heading test, or state in §2 that the oracle does not check it."
  disconfirming_test: "Delete PR01's entry in the release commit: oracle-pr02 stays 8/8 green."
  target_section: "§2 acceptance; oracles/test_pr02_release.py"
```

cleared:
- The round-1 findings checked against the current text: FM-1 RESOLVED (spec:168-171; PR01.md:15-18; the oracle picks the `warning:` line at test_pr01_arm_worktree.py:44-47). FM-2 RESOLVED (oracle :120-133; Enforcement row spec:148). FM-3 RESOLVED (spec:212-215; PR02.md:9-12; series.toml:8-9). FM-4 PARTIALLY-RESOLVED (decided at spec:13-16, but the decision publishes premortem.md:106, see FM-17, and the r2 file is not named, see FM-21). FM-5 and FM-6 RESOLVED (T11a out, spec:66-75; no PR03 in series.toml:4-11; its prompt and oracle moved to excluded/). FM-7 RESOLVED, but see FM-20. FM-8 RESOLVED (spec:171-172; oracle :78-89). FM-9 RESOLVED (spec:243-244; series.toml:10). FM-10 RESOLVED (spec:115-117; PR01.md:41-42; PR02.md:44-45). FM-11 RESOLVED for that fold; the same need returns as FM-21. FM-12 PARTIALLY-RESOLVED (the re-date clause is defective, FM-16; the rules were not carried to PR01, FM-18). FM-13 RESOLVED (oracle :43, :56; docstring :7-9). FM-14 RESOLVED (oracle :105-106, :112; PR02.md:29-33; README.md:10-11 matches). FM-15 RESOLVED (spec:255-256).
- src/railform/arm.py:32 and :38, and src/railform/hooks_check.py:62 `is_linked_worktree`, are present on the base. Findings print to stdout before the verdict line (src/railform/verdict.py:30-31), so the oracle's `out + err` and `verdict_line` work. Observed.
- tests/test_hooks_check.py:526-541: `put_all` writes the hooks on disk in the main checkout, so the new warning stays silent and the test still passes under the on-disk predicate. No other test asserts the exact output of `arm` in a linked worktree (grep of tests/). Observed.
- The release PR is identified by its branch `release/0.4.1` (src/railform/release_check.py:214-236 and `_has_version` :195-202). Observed.
- The changelog gate's release-heading rule (src/railform/changelog_gate.py:26-32) passes when pyproject and the heading both read 0.4.1, and the added `## [0.4.1]` line is the range's record. Observed by reading, not executed.
- Oracle counts: oracle-pr01 has 4 functions and oracle-pr02 has 8, with no parametrize, so pytest items equal functions. Base red counts: pr01 is 1 failed, 3 passed, and pr02 is 5 failed, 3 passed (the version, lock and date tests are green on 0.4.0). This matches spec:278-279.
- The spec and premortem.md have no trailing whitespace and end with a newline, so the CI hygiene hooks pass over the changed files (python-ci.yml:201-215). The spec commits' subjects are Conventional (`docs(specs): …`, worktree reflog). Observed.
- `convoy gate` does not run the spec-pin pre-flight (convoy: src/convoy/interface/cli.py:337 is `validate` only; run_service.py:220 is `run`), so gating the release worktree with `--phase pr02` is not blocked by the pin. Observed.
- Other repositories: nothing in the series edits one (Non-goals spec:127-128; the triage update sits outside the series, spec:255-256). `fathom`, named in the report filename at spec:50, is a public repository that railform already names (CHANGELOG.md:98, :132).
- Acts only the owner can take: an owner merge happens only on the protection hand-off path (FM-19). The rest is covered by the request relayed in round 1, which this pass does not re-quote (FM-17).

Prose. I read the whole folded spec, the round-1 pass, series.toml, PR01.md and PR02.md, both oracles and `_scratch.py`. In railform I read arm.py, hooks_check.py:1-130, verdict.py, release_check.py (the header, 155-254 and 440-579), the docstrings of changelog_gate.py and private_refs.py, railform.toml, CHANGELOG.md:1-25, python-ci.yml:100-233, the README and adopting.md `0.4.0` lines, tests/test_hooks_check.py:520-572, and the worktree reflog and COMMIT_EDITMSG. In convoy I read the pin and pre-flight code (preflight_probe.py:260-353, cli.py:320-343). The sources I read are the spec branch at 7f1c8c8 (origin/main 0e5e7f9 plus the spec commits) and convoy's working checkout, whose SHA was not recorded.

The resolution audit: 11 of the 15 round-1 findings are RESOLVED, two (FM-4 and FM-12) are PARTIALLY-RESOLVED, and FM-7 and FM-11 are resolved with a follow-on (FM-20, FM-21). The folds themselves introduced two MAJOR defects:
- **FM-16.** FM-12's re-date clause works against FM-2's oracle and against release-check's permanent rule. The likeliest path to a late merge, the owner hand-off, is exactly the one that makes a re-date needed.
- **FM-17.** The FM-4 decision publishes a verbatim owner quote in the public repository. The only evidence the spec gives for safety, private-refs, cannot see names.

Both fixes are two-line spec or prompt edits, and FM-17's must happen by amending the unpushed commit, not by adding a follow-up commit. The SERIES pass found the topology sound: a single dependency, the release cut from a fresh origin/main, and an oracle whose commit-count test rejects an integration-branch build by design. It found two gaps: PR01 has no merge procedure (FM-18), and the tag step has no actor after an owner merge (FM-19). The acceptance oracles do reproduce their defects: pr01 test 1 builds the real worktree shape and fails on the base, and pr02 fails on the base for each missing release property. FM-22 is advisory only.

Unverified-offline: 3 (`uv lock --check` accepting the hand-edited `uv.lock` under uv 0.12.19, inferred from the 0.4.0 precedent; git resolving a relative core.hooksPath against the main checkout's working tree when its branch is unborn, which FM-20 relies on; whether the precedent commits 6753419, 210defa and 52b33aa cited at PR02.md:18 exist and have the three-commit shape).
PREMORTEM-VERDICT: NEEDS-REVISION pre-mortem-review@0.25.1
