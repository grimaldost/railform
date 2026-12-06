Spec-hash: f2fc7f62a6d0098878abc5f2bfb99c39a4601ae2b0732afd5b0e3affb7b04605

Pre-mortem, round 1, run blind (DESIGN plus SERIES pass). Spec `docs/specs/2026-12-06-backlog-railform.md`, sha256 e13f474c…609d as pinned in series.toml. Base origin/main 0e5e7f9. Directive file read: keel 0.25.0 `templates/pre-mortem-prompt.md`. Profile `code`, so no profile sheet applies. No vocabulary was pasted, so this pass raises no findings about nouns.

Anchor note: `<series>` stands for the out-of-tree series folder `backlog-2026-12-railform`. I leave out its absolute path because this file may be saved inside the public repository.

```yaml
- id: FM-1
  severity: MAJOR
  evidence: "<series>/oracles/test_pr01_arm_worktree.py:46 asserts the literal 'main checkout'; <series>/prompts/PR01.md:15 and docs/specs/2026-12-06-backlog-railform.md:167-168 only say the warning 'names ... the main checkout', and the same sentence calls it the 'main worktree'"
  smallest_fix: "In §1 and PR01.md, require the literal words: the finding starts with `warning:` and contains `main checkout` and the hooks.dir value (for example `.githooks`). Printing the checkout's path or the words 'main worktree' instead does not satisfy it."
  disconfirming_test: "Build PR01 with a message that says 'main worktree at <path>': oracle-pr01 test 1 goes red even though the behaviour is correct."
  consumed_input: "oracle-pr01 reads `out + err` and does a substring match for 'main checkout' (line 46)"
  target_section: "§1; prompts/PR01.md"
- id: FM-2
  severity: MAJOR
  evidence: "docs/specs/2026-12-06-backlog-railform.md:147 says 'A release's commit changes only release metadata' is enforced by release-check on the tag push. src/railform/release_check.py:24-27 judges `<tag>^1..<tag>` only after the tag exists. <series>/oracles/test_pr03_release.py checks neither the commit count, nor the subjects, nor the file list of the `release:` commit."
  smallest_fix: "Add to §3's acceptance criterion and to oracle-pr03, before the merge: `git rev-list --count origin/main..HEAD` is 3; the subjects are `ci: …`, `release: <v>`, `docs: …` in that order; and `git diff --name-only <release commit>^!` is a subset of {CHANGELOG.md, pyproject.toml, uv.lock}."
  disconfirming_test: "Put the workflow date change into the `release:` commit: today's oracle-pr03 stays green, and only the tag-watch run after the push fails `release-commit`. By then the tag is public, and moving it is itself a failure (release_check.py:12-13)."
  consumed_input: "release_check reads `git rev-list <tag>^1..<tag>`, subjects matching RELEASE_SUBJECT, and paths checked against metadata_paths (default_frame.toml:201: pyproject.toml, uv.lock) plus the changelog records and version.sites paths"
  target_section: "§3; Enforcement status; oracles/test_pr03_release.py"
- id: FM-3
  severity: MAJOR
  evidence: "series.toml:20 sets base to the local spec branch. <series>/prompts/PR03.md:7-8 says 'PR01 and PR02 are merged into the base this branch starts from', which means convoy's integration branch, not origin/main. docs/specs/2026-12-06-backlog-railform.md:160-161,243 never orders the GitHub steps (open/merge PR01, then PR02, then cut PR03)."
  smallest_fix: "Add one paragraph to §3: open PR03 only after PR01 and PR02 have merged on GitHub; rebase it onto freshly fetched origin/main; confirm that origin/main..HEAD holds only the three release commits; re-run the gate and oracle-pr03; the release day is the day of that rebase."
  disconfirming_test: "Open PR03 straight from the integration branch: its diff carries the PR01 and PR02 code and the spec commit, so a release PR merges unreviewed code, while the oracle stays green because it diffs only uv.lock against merge-base(HEAD, origin/main)."
  target_section: "§3; Numbered sections preamble; prompts/PR03.md"
- id: FM-4
  severity: MAJOR
  evidence: "series.toml:20 bases the series on `docs/backlog-2026-12-railform` (origin/main plus spec commit 664dfe4). Railform main has no docs/specs/ directory; the earlier railform spec lives in stack-radar at docs/specs/2026-10-25-railform-0-3-0-repairs.md. Output artifact(s), docs/specs/2026-12-06-backlog-railform.md:11-13, lists only three PRs and a tag."
  smallest_fix: "Name the outcome under Output artifact(s): either 'the spec lands in railform through PR01' (and decide whether its premortem files land too), or 'PR branches are cut from origin/main; the spec stays out of the PR diffs'."
  blast_radius: "Any premortem or certification file saved beside the spec follows it into the public repository."
  disconfirming_test: "`git diff --name-only origin/main...fix/arm-worktree-warning` after convoy's PR01 run: does it list docs/specs/2026-12-06-backlog-railform.md?"
  target_section: "header Output artifact(s); Gate commands"
- id: FM-5
  severity: MAJOR
  evidence: "src/railform/version_sites.py:304-313: a line's expected value is the vote of its readable, non-excused sites. A line with one voting site (pyproject only, or the authored heading excused by the dev ceiling at :299-302) always agrees with itself. §2 (docs/specs/2026-12-06-backlog-railform.md:186-190) fails only the no-sites and Unreleased-only cases."
  smallest_fix: "In §2, decide the class, not two instances. Either (a) `nothing-judged` also fires when a release line has fewer than two voting sites, or (b) add a Non-goal plus a README sentence: 'a line with one voting site counts as judged; --require-sites does not catch a mutation there'. Then a caller does not cite the flag as mutation evidence."
  disconfirming_test: "Frame with only the pyproject site, version 0.1.0. Change it to 9.9.9 and run `version-sites --require-sites`. Under the spec as written it passes, so the T11a symptom (a mutated site left green) survives."
  target_section: "§2; Non-goals"
- id: FM-6
  severity: MAJOR
  evidence: "docs/specs/2026-12-06-backlog-railform.md:84-89 leaves T8a out because 'the name of a public interface stays a design choice with no recorded recommendation'. §2 (:186-188) creates the public flag `--require-sites` and the verdict code `nothing-judged`, and §3 tags them into 0.5.0, so 'open to veto' (:62-63) has nothing left to act on after the tag. The 2026-11-17 triage text was not reachable from this run, so it is unverified whether it records these names."
  smallest_fix: "In Context item 2, quote the triage line that records the flag and code names. If no such line exists, either apply T8a's rule (leave §2 out), or state that the session chose the names and that a veto after 0.5.0 means a deprecation."
  disconfirming_test: "grep the 2026-11-17 triage, 'Owner decisions' item 4, for `require-sites` or `nothing-judged`."
  target_section: "Context, Rows that entered item 2; Non-goals"
- id: FM-7
  severity: MINOR
  evidence: "src/railform/arm.py:29-38 writes the config inside a try that turns GitError into `fail usage` (exit 2). src/railform/verdict.py:65 shows an uncaught error becoming `internal-error` (exit 2). §1 does not say what happens when the new probe fails (`worktree list` fails, the porcelain is unparsable, or main's HEAD is unborn) after the config is already written."
  smallest_fix: "§1: 'a probe that cannot answer adds no warning and never changes the verdict; the configuration is already written'."
  disconfirming_test: "Main checkout on an orphan, unborn branch with a linked worktree, then run arm in the worktree: the exit code is not 0."
  target_section: "§1"
- id: FM-8
  severity: MINOR
  evidence: "git resolves a relative core.hooksPath against the main checkout's working tree on disk. §1 (docs/specs/2026-12-06-backlog-railform.md:167) tests the tree at the main worktree's HEAD instead. The oracle cannot tell the two apart."
  smallest_fix: "§1: one clause giving why HEAD rather than `<main path>/<hooks.dir>` on disk, or switch the predicate to on-disk."
  disconfirming_test: "Main checkout with an untracked .githooks/ directory: the spec as written warns, and git does run the hooks."
  target_section: "§1"
- id: FM-9
  severity: MINOR
  evidence: "series.toml:8 gives PR02 depends_on ['PR01'], but the manifest (docs/specs/2026-12-06-backlog-railform.md:243-244) says only PR03 depends, and 'if either is dropped, PR03 ships what merged'. series.toml:10 hard-codes the branch `release/0.5.0`, while §3's rule can give 0.4.1."
  smallest_fix: "Either note in the manifest that PR02 follows PR01 only for CHANGELOG ordering, or drop the dependency. Also say that if PR02 drops, the PR03 branch is renamed `release/0.4.1`."
  target_section: "PR ↔ section manifest; series.toml"
- id: FM-10
  severity: MINOR
  evidence: "docs/specs/2026-12-06-backlog-railform.md:259-261: the MCP `convoy_gate` was killed at the client's 1800 s idle timeout. series.toml:31 sets timeout 3600 and runs 3 phases plus up to 2 fixes. The build phase gets no instruction."
  smallest_fix: "Gate commands: 'the build phase runs the gate as `convoy gate --json` (CLI), not the MCP tool'."
  target_section: "Gate commands; Series gate on the base"
- id: FM-11
  severity: MINOR
  evidence: "series.toml:17 pins spec_sha256 e13f474c… and the base is commit 664dfe4. Folding this pass and recording certification changes the spec bytes."
  smallest_fix: "Fold step: re-commit the spec on the base branch, re-pin spec_sha256, and re-run the convoy dry run before execution."
  target_section: "Series gate on the base"
- id: FM-12
  severity: MINOR
  evidence: "docs/specs/2026-12-06-backlog-railform.md:223 merges with `gh pr merge --merge`. It does not say to wait for CI, gives no rule for branch protection, and the release day may cross UTC midnight before the tag."
  smallest_fix: "§3: merge only when every check is green (`gh pr checks --watch`); never use `--admin`; if protection blocks, stop and hand to the owner; if the merge day differs from the heading day, re-date the heading."
  target_section: "§3"
- id: FM-13
  severity: MINOR
  evidence: "<series>/oracles/test_pr03_release.py:7 says 'Every test below is red there', but the spec (:276) records 3 of 6 red. The oracle's version rule (:41-42) is self-referential: if §2's entry is filed under `### Changed`, 0.4.1 passes."
  smallest_fix: "Fix the docstring. Make the oracle require 0.5.0 whenever README.md or src/ names `--require-sites`."
  target_section: "oracles/test_pr03_release.py"
- id: FM-14
  severity: MINOR
  evidence: "README.md:10-11 contains a prose `v0.4.0` ('the tag `v0.4.0` points at'). The oracle (test_pr03_release.py:100-101) bans only the `refs/tags/v0.4.0^{}` form. PR03.md:26-27 says to keep 'mentions that describe history'."
  smallest_fix: "PR03.md item 3: 'both lines of README.md's release sentence (10-11), the version and the tag'."
  target_section: "§3 item 3; prompts/PR03.md"
- id: FM-15
  severity: MINOR
  evidence: "The status of record is the triage tables in another store (docs/specs/2026-12-06-backlog-railform.md:19-22). The Definition of Done (:246-254) does not mark T10a, T10b or T11a closed. Non-goals (:126) excludes any change in another repository."
  smallest_fix: "Add one line to the Definition of Done: the supervising session records the closed rows in the next triage. Not part of this series."
  target_section: "Definition of Done"
```

cleared:
- src/railform/arm.py:32 and :38 match the quoted text. Observed.
- src/railform/hooks_check.py:62 `is_linked_worktree` exists on the base, so the reuse seam is built. Observed.
- src/railform/version_sites.py:59 CODE_ORDER, :319 note, :497 note, and `min(…, key=CODE_ORDER.index)` at :502: appending the new code keeps mismatch and unreadable ahead of it. Observed.
- CHANGELOG.md:6, :21; docs/adopting.md:52, :235, :316; src/railform/adopt.py:1087; pyproject.toml:3; .github/workflows/python-ci.yml:27 and tag-watch.yml:24; tests/test_hooks_check.py:526 all match the spec. That test arms a `--detach` worktree whose main has `.githooks` at HEAD, so it gets no warning and still passes. Observed.
- uv.lock:204-205 puts `name = "railform"` and `version = "0.4.0"` on adjacent lines, which matches the oracle's replace. Observed.
- The release metadata for python-package (default_frame.toml:201) covers pyproject.toml and uv.lock. CHANGELOG.md is a version site (railform.toml:24-27). Branch `release/0.5.0` meets pr_branch_prefix (default_frame.toml:174) and the branch pattern (:113). `ci` and `release` are commit types (:53-66). Observed.
- tests/test_resolution_date.py:9-10 and test_python_ci_workflow.py name no date value, so moving the date breaks no suite test. Observed.
- Red on base, read from the oracle code and not executed: oracle-pr01 has 1 red test of 3; oracle-pr02 has 4 of 5 (an unknown argument exits 2); oracle-pr03 has 3 of 6 (the date, lock and package-version checks keyed to the 0.4.0 heading are green). This agrees with the spec's table. There is no parametrize, so items equal functions.
- Other repositories: nothing in the series edits another repository. Adopters' pins are explicitly a non-goal.
- Owner-only acts: the merges and the public tag push are covered by the relayed user request (paraphrased in English when this file was saved; in summary: specify, develop, implement, cut the release, open the pull request and merge it). The open owner question is FM-6, about public names, not those acts.

Prose. I read the whole spec, the series.toml, the three prompts, the three oracles and `_scratch.py`, and the cited code: arm.py, hooks_check.py:1-120, version_sites.py end to end, verdict.py, release_check.py header and rules, railform.toml, default_frame.toml (the relevant sections), the workflows, tests/test_hooks_check.py:400-572, the date tests and test_adopting_guide.py (command-parse rows). I could not find the triage sources (2026-11-17 and 2026-11-28) anywhere reachable, so FM-6 and the D8 claims are inferred. The design is sound: the cited seams exist on the base, and all three oracles fail on the base, so each one reproduces its defect.

Failure is most likely at three points:
- **Wording drift between prompt and oracle (FM-1).** It is the cheapest failure and the most probable.
- **The release.** Its shape is proven only after the tag is irreversible (FM-2), and the GitHub sequence that keeps non-release commits out of the release PR is never written down (FM-3).
- **Scope.** The spec commit quietly enters the public repository through the series base (FM-4). §2 also fixes two instances of the vacuous-pass class but leaves the single-voter line open (FM-5), and it mints public names under the same rule it used to exclude T8a (FM-6).

The MINOR findings are one-line folds.

Unverified-offline: 3 (red counts on the base inferred by reading rather than executed; `uv lock --check` accepting the hand-edited lock under uv 0.12.19 inferred from the 0.4.0 precedent; pytest rootdir/ini discovery for the out-of-tree oracles on the executing machine).
PREMORTEM-VERDICT: NEEDS-REVISION pre-mortem-review@0.25.0
