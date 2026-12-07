Spec-hash: f5b33032fcc4ece9f12de0d6323bde4e2093ede2dd04c204a256dc61fb6544c5

Saved as the reviewer returned it. The pass names no machine path, so nothing was replaced by
`~/`, and it quotes no owner words. The Spec-hash above is `keel spec-hash` of the spec the pass
read (7194181, file sha256 d16762c5…), stamped before the round-4 fold.

docs/specs/2026-12-06-backlog-railform.premortem-r4.md
After the last fold this pass read, stamp `keel spec-hash <spec>` into this file's header before editing the spec.

Pre-mortem, round 4 (re-gate), run blind. This is a DESIGN pass and a SERIES pass. The spec is `docs/specs/2026-12-06-backlog-railform.md` at the spec branch tip 7194181, which is origin/main 0e5e7f9 plus the `docs(specs)` commits; the last of them is the round-3 fold. Directive file read: keel 0.25.1 `templates/pre-mortem-prompt.md`. The profile is `code`, so no profile sheet applies. No vocabulary was pasted, so this pass raises no findings about nouns. Placeholders used here: `<series>` is the out-of-tree series folder `backlog-2026-12-railform`, `<plan>` is the out-of-tree build plan `plan-railform.json`, and `convoy:` is the convoy source checkout. This file lands in a public repository, so it contains no absolute paths, no user names, no owner words and no model names.

```yaml
- id: FM-27
  severity: MINOR
  evidence: "<series>/series-release.toml:6-7 says 'Its checks carry no phases, so `--phase pr02` selects the same set'. The fold ledger row FM-23 (docs/specs/2026-12-06-backlog-railform.md:390) says the gate 'runs all of them with or without `--phase pr02`'. Both claims are false. convoy: src/convoy/interface/gate_service.py:742-750 collects the declared phases of the checks and raises UnknownPhaseError for any requested tag that no check declares. convoy: src/convoy/interface/cli.py:390-391 says the same ('A tag no check declares is refused (usage)'). So `convoy gate --phase pr02 ... series-release.toml` exits 3 before it runs any check. The spec's own command (spec:127) has no `--phase` and is correct. The false claim enters through the file's comment and the ledger, and <plan> repeats it (FM-28). It fails closed, never to a false green."
  smallest_fix: "series-release.toml:7 and the FM-23 ledger row: replace the `--phase pr02` sentence with 'Pass no `--phase`: its checks declare none, and convoy refuses a tag no check declares (usage, exit 3).'"
  disconfirming_test: "Run `convoy gate --json --phase pr02 --workspace <any clean railform checkout> <series>/series-release.toml`. Exit 3 with error kind usage confirms the mode. Exit 0 or 1 refutes it."
  consumed_input: "convoy gate reads `--phase` into run_gate(spec, target, phases) (cli.py:562-564), and run_gate compares it with `{phase for check in spec.checks for phase in check.phases}` (gate_service.py:742)."
  target_section: "Fold ledger FM-23; <series>/series-release.toml header comment"
- id: FM-28
  severity: MINOR
  evidence: "FM-25 (round 3) is still open outside the spec. <plan> still carries values from round 1. It says the fold is '7f1c8c8 on top of 664dfe4' with pin 'db3e4c33…', but the branch tip is 7194181 and both series files pin d16762c5… It says oracle-pr02 has '8 tests' and is red '5 failed, 3 passed', but the spec says 9 tests and 6 failed, 3 passed (spec:326). PR01's file list has only the round-1 pre-mortem file, but spec:13-17 lands every round's file through PR01. The plan also gives PR02's gate as `convoy gate --phase pr02` (acceptance) and `convoy gate --json --phase pr02` (release.how), and names no series file. Since the round-3 split, that command exits 3 against either file: series.toml has no check with phase pr02, and series-release.toml has no phases at all (FM-27 mechanism). spec:360-362 says the supervising session refreshes the plan after each fold, and that refresh has not been done."
  smallest_fix: "Outside the spec. Before dispatch, refresh <plan> from the spec and the series files: PR02 gate `convoy gate --json --workspace <release worktree> <series>/series-release.toml` with no `--phase`; 9 tests, 6 failed and 3 passed; PR01 files add premortem-r2.md, premortem-r3.md and premortem-r4.md; the tip SHA and the pin after this round's certification edit."
  disconfirming_test: "Diff <plan> prs[1].acceptance and release.how against spec §2 and Gate commands. If no `--phase pr02` and no '8 tests' remain, the mode is closed."
  consumed_input: "The build workflow takes repository, branch, spec path and the PR02 gate command from <plan>, as the plan file itself says."
  target_section: "<plan> (supervising session); none in the spec"
- id: FM-29
  severity: MINOR
  evidence: "The manifest note (spec:271-272) says 'If PR01 is dropped, PR02 still ships the two merged fixes as 0.4.1'. But <series>/series-release.toml:54-59 makes oracle-pr01 a blocking check with no phase, so it runs on every release gate. Its first test is red on any tree without §1's warning (oracle test_pr01_arm_worktree.py:35-52; red on the base per spec:325). On the PR01-dropped path, which is also the veto path for an adoption that is 'open to veto' (spec:60-63), the release gate is therefore blocked, and the spec gives no step to clear it. This gap is older than the round-3 fold: the pre-split series.toml put oracle-pr01 on phase pr02 too. The split carried it into a file that has no PR scoping."
  smallest_fix: "Manifest note, after 'If PR01 is dropped': 'remove the oracle-pr01 check from series-release.toml and re-run `convoy validate` on it before gating PR02.'"
  disconfirming_test: "Run `convoy gate --json --workspace <fresh origin/main checkout> <series>/series-release.toml` with PR01 unmerged: the oracle-pr01 row reports RED and the outcome is blocked."
  consumed_input: "convoy gate selects every check when no phase is given (gate_service.py:751, checks_for_phases with an empty tuple), so oracle-pr01 is selected."
  target_section: "PR ↔ section manifest"
- id: FM-30
  severity: MINOR
  evidence: "If a spawn leaves uncommitted changes, convoy's post-spawn sweep commits them under the subject `PR01: <prompt's first line>` or `PR01-fix-N: ...` (convoy: src/convoy/interface/drivers/headless.py:125-151, :455, :522). prompts/PR01.md:1 opens with '# PR01 — ...', so the subject would be 'PR01: PR01 — `railform arm` warns ...', which is not a Conventional Commit. PR01's pull request runs `railform commit-range origin/main...HEAD` (.github/workflows/python-ci.yml:120-124), and that applies the subject rule to every single-parent commit (src/railform/commit_range.py:38-41). The spec's merge rule (spec:274-277) then blocks PR01, which is correct, but nothing says who rewrites the subject or how, and a rewrite after the series gate changes the commits that the gate judged. The local commit-msg hook may reject the sweep first, which also stops the run. Either way it fails loud."
  smallest_fix: "Manifest note: 'Before pushing PR01, the supervising session runs `uv run --frozen railform commit-range origin/main...HEAD` on its branch and rewords any `PR01:` or `PR01-fix-N:` sweep commit (subjects only), then re-runs `convoy gate --phase pr01`.' PR01.md Rules: 'leave the tree clean; commit every change yourself.'"
  disconfirming_test: "After `convoy run`, run `git log --format=%s origin/main..fix/arm-worktree-warning`. If no subject starts with `PR01`, the mode did not fire."
  consumed_input: "commit_lane.check_message, called with subject_exempt=commit.parents > 1 (src/railform/commit_range.py:39-41), reads each commit message in the PR range."
  target_section: "PR ↔ section manifest; <series>/prompts/PR01.md Rules"
- id: FM-31
  severity: MINOR
  evidence: "After the round-3 split, PR02 is built outside `convoy run` (spec:124-127). The spec does not say who runs `convoy gate ... series-release.toml`. prompts/PR02.md:44-47 tells the implementer which file judges its branch, which invites the implementer to run it. That gate prints each failing oracle test and its absolute path. The oracle then is no longer held out: the implementer can read it, and nothing stops an edit, because convoy's isolation only checks that the asset is out of tree and exists (convoy: src/convoy/interface/fs_probe.py:44-62). Under `convoy run`, convoy itself runs the gate (headless.py:457-523). Outside it, no one is named."
  smallest_fix: "Gate commands: 'The supervising session runs series-release.toml after the PR02 agent stops; the agent runs only the repository gate list in PR02.md.' PR02.md:45-47: drop the series-release.toml sentence, or change it to 'the supervising session judges your branch afterwards'."
  disconfirming_test: "Read the PR02 build transcript for a `convoy gate` call or a read of `oracles/`. If there is none, the oracle stayed held out."
  target_section: "Gate commands; <series>/prompts/PR02.md Rules"
```

cleared:
- Resolution audit of round 3, checked against the current text:
  - FM-23 RESOLVED. <series>/series.toml:9-12 declares PR01 alone, and its only phase-scoped check is oracle-pr01 on `pr01` (:89-94). <series>/series-release.toml has no `prs`, `[branches]`, `[paths]` or `[review]`, so convoy reads it as a gate-only file (convoy: src/convoy/interface/cli.py:157-171). load_gate_spec reads only `[series] id`, `[[checks]]` and `[governance] timeout_seconds` (convoy: src/convoy/core/spec.py:687-732), so its extra `spec_path` and `spec_sha256` are ignored and do no harm. The one false side-claim is FM-27.
  - FM-24 RESOLVED. The release title is at spec:233. The merge-commit hand-off and its reason are at spec:236-240 and :278-280. The resume actor after an owner merge of PR01 is at spec:280-282. The prompts say the same at PR01.md:44-48 and PR02.md:48-51.
  - FM-25 is RESOLVED in the spec (spec:360-362) and UNRESOLVED in <plan> (FM-28).
  - FM-26 RESOLVED. docs/specs/2026-12-06-backlog-railform.premortem.md:106 now reads 'in summary:'. A grep of docs/specs finds the old phrase only in the round-3 file's own description of the earlier state (premortem-r3.md:35-36). That text names no owner words.
- Grounding of the spec's cites on the current tree: src/railform/arm.py:32 and :38, src/railform/hooks_check.py:62-66, tests/test_hooks_check.py:526, CHANGELOG.md:6 and :21, README.md:10-11 and :21, docs/adopting.md:52 and :235, and .github/workflows/python-ci.yml:27 all match the quoted text.
- railform.toml:20-27 declares only two version sites, pyproject.toml and CHANGELOG.md. So a `release:` commit that touches CHANGELOG.md, pyproject.toml and uv.lock satisfies version-sites. The README and guide pins are not version sites.
- .github/workflows/railform-tag-watch.yml:5-6 triggers on every tag push, so the tag push in spec:248-249 runs release-check as the spec says.
- A stale `spec_sha256` fails loud. convoy compares the pin before a run (convoy: src/convoy/interface/preflight_probe.py:302-310), so a missed re-pin after this round's certification edit stops `convoy run` and cannot run against a different spec.
- Base-branch reality: the clone's `origin/main` ref is 0e5e7f9, the spec's base, as of the last fetch. The spec branch tip 7194181 has the round-3 fold commit. That commit's subject is a Conventional Commit and names no private data.
- oracle-pr01 still reproduces the reported shape (test_pr01_arm_worktree.py:20-52: the adoption is committed only on the linked worktree's branch, and main has no `.githooks`). The other three tests guard the no-warning cases, including the on-disk predicate (FM-8).
- Cross-prompt contract: PR01 adds a Fixed entry under `[Unreleased]` (PR01.md:26-27), and PR02 moves every `[Unreleased]` entry at the merge base (PR02.md:23-24; oracle test_pr02_release.py:74-88). They match.
- Neither PR touches another repository. A grep of docs/specs for drive-letter, home-directory and user-directory path shapes finds none.

Prose. I read the whole spec, the round-3 file, the round-1 line that FM-26 targeted, both series files, both prompts, both oracles, `_scratch.py` and <plan>. In railform I read arm.py, hooks_check.py:55-79, commit_range.py, python-ci.yml (whole file), railform-tag-watch.yml, railform.toml, CHANGELOG.md:1-25, the README and adopting.md pin lines, tests/test_hooks_check.py:526-556, and the clone's remote ref and spec-worktree HEAD. In convoy I read cli.py:120-592 (validate, the gate-only guard and gate), gate_service.py:700-770, spec.py:687-732, fs_probe.py, and headless.py:100-151 with the sweep-commit call sites. The convoy source checkout's pyproject says 0.18.1 with an `[Unreleased]` section. The unknown-phase refusal is old in its CHANGELOG (line 938), so I infer, but did not check, that the installed 0.18.2 behaves the same.

Resolution audit: FM-23, FM-24 and FM-26 are resolved. FM-25 is resolved in the spec but not in <plan>. I looked for defects introduced by the round-3 fold, under the rising bar, and found one false claim: FM-27, that `--phase pr02` is harmless on the gate-only file. With the stale plan it becomes a concrete wrong command (FM-28). FM-29, FM-30 and FM-31 are smaller gaps in the series that came from, or were exposed by, the split that moved PR02 out of `convoy run`. Each of the five fails loud (a usage exit, a blocked gate or a red PR check). None of them can produce a false green release or an unreviewed merge, so none is a BLOCKER or MAJOR. This round surfaces no new BLOCKER or MAJOR, so the pass stops here.

SERIES pass. The topology is sound: PR01 runs through `convoy run` on the spec branch, merges on GitHub, and then release/0.4.1 is cut from a fresh origin/main. In the per-PR gate interactions, oracle-pr01 is unscoped in the release gate, which is right when PR01 merged and wrong when it was dropped (FM-29). I found no contract drift between the prompts. Every headline property has a named actor: the code (PR01), the release commits (PR02), the merges and the tag (the supervising session), and the triage close-out (the supervising session, outside the series).

Answers to the caller's four questions:
- **Do the acceptance tests reproduce the problems?** Yes. oracle-pr01 test 1 builds the reported worktree shape and is red on the base. oracle-pr02 is red on the base for each missing release property.
- **Does any step need an act only the owner can take?** Only a merge that branch protection blocks. The spec hands it off with the merge method and names who resumes afterwards.
- **Does the series touch another repository?** No.
- **Would public text publish machine paths or the owner's words?** No machine paths and no owner quotes in docs/specs. The round-1 paraphrase is now introduced as a summary.

conditions:
- C1 (FM-27): in series-release.toml:7 and the FM-23 ledger row, replace the `--phase pr02` sentence with 'pass no `--phase`; a tag no check declares is refused (exit 3)'.
- C2 (FM-28): refresh <plan> before dispatch. Remove `--phase pr02` and name series-release.toml; use 9 tests, 6 failed and 3 passed; add the r2, r3 and r4 pre-mortem files to PR01's files; update the tip and pin.
- C3 (FM-29): in the manifest note, add 'if PR01 is dropped, remove oracle-pr01 from series-release.toml and re-validate before gating PR02'.
- Advisories, not conditions: FM-30 (a commit-range pre-push check and a clean-tree rule for PR01) and FM-31 (the supervising session runs the release gate, not the PR02 agent).

Unverified-offline: 5 (both series files' pin d16762c5… against the current spec bytes, which cannot be hashed offline; the exit 3 of `convoy gate --phase pr02` on series-release.toml, derived from the source and not executed; installed convoy 0.18.2 matching the 0.18.1+Unreleased source read; oracle-pr02's 6/3 base count, inherited; `uv lock --check` accepting the hand-edited uv.lock, inherited)
PREMORTEM-VERDICT: CONDITIONAL-CERTIFY pre-mortem-review@0.25.1
