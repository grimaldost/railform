Spec-hash: 8ee6a8fd5ca949f635cd22013f580d4979e7793fbbf9cc3cfc57aba572944b39

Saved as the reviewer returned it. The pass names no machine path, so nothing was replaced by
`~/`, and it quotes no owner words. The Spec-hash above is `keel spec-hash` of the spec the pass
read (b59e050, file sha256 35752470…), stamped before the round-3 fold.

docs/specs/2026-12-06-backlog-railform.premortem-r3.md
After the last fold this pass read, stamp `keel spec-hash <spec>` into this file's header before editing the spec.

Pre-mortem, round 3 (re-gate), run blind: DESIGN pass plus SERIES pass. Spec `docs/specs/2026-12-06-backlog-railform.md` at the spec branch's tip b59e050 (origin/main 0e5e7f9 plus three `docs(specs)` commits). I read the round-2 fold ledger and the round-1 and round-2 files saved beside the spec. Directive file read: keel 0.25.1 `templates/pre-mortem-prompt.md`. The profile is `code`, so no profile sheet applies. No vocabulary was pasted, so this pass raises no findings about nouns. `<series>` stands for the out-of-tree series folder `backlog-2026-12-railform`, `<plan>` for the out-of-tree build plan `plan-railform.json`, and `convoy:` for the convoy source checkout. I left out absolute paths and the owner's words because this file lands in a public repository.

```yaml
- id: FM-23
  severity: MAJOR
  evidence: "<series>/series.toml:4-11 puts PR01 and PR02 in one `prs` list, and its comment at :8-9 says to 'run convoy for PR01, then gate this branch'. `convoy run` has no option to pick PRs. Its only options are --quiet, --no-config-isolation, --fresh, --resume, --workspace, --json and --run-id (convoy: src/convoy/interface/cli.py:636-692). The run loop walks every PR in dependency order and branches each one off the integration branch (convoy: src/convoy/interface/drivers/headless.py:377-397). So once PR01 integrates locally, convoy spawns PR02 on the strong tier, on a local `release/0.4.1` cut from the integration branch, before PR01 is pushed or merged. The spec says this must never happen (spec:220-222; PR02.md:9-12). PR02 cannot simply be dropped from the file either: a check's `phases` entry must match a declared PR (convoy: src/convoy/core/preflight.py:120-146), and oracle-pr01 and oracle-pr02 declare `pr02` (series.toml:93, :101). The spec never names a way to run PR01 alone (grep of `convoy run` in the spec: only spec:291)."
  smallest_fix: "Split the series file. The `convoy run` file holds PR01 only, with phases trimmed to `pr01`. A gate-only file `<series>/series-release.toml` holds PR02 (depends_on = []), oracle-pr01 and oracle-pr02 under phase `pr02`, and the same spec_sha256. Name both files in spec 'Gate commands' and in the manifest note: `convoy run` reads the first, and `convoy gate --phase pr02 --workspace <release worktree>` reads the second."
  blast_radius: "series.toml and its pin, the new gate-only file (re-run `convoy validate` on both), the series.toml comment, spec Gate commands and the manifest note. No railform file changes."
  disconfirming_test: "`convoy run --help` lists no PR selector. A dry run over a scratch two-PR series whose second prompt makes no commit shows the second PR spawned right after the first integrates."
  consumed_input: "convoy's run loop reads `series.prs` through `order(series.prs)` (headless.py:377). Its preflight reads `{pr.phase for pr in series.prs}` against every `[[checks]].phases` (preflight.py:129-132)."
  target_section: "Gate commands; PR ↔ section manifest; <series>/series.toml"
- id: FM-24
  severity: MINOR
  evidence: "The owner hand-off (spec:226-227, :265-266; PR02.md:47-48) does not say how the owner merges, and the spec sets no PR02 title. If the release PR is squash-merged under a `release: ...` title, the tag's commit has one parent and a release subject. release-check then charges it with every path the PR changed, workflows, README.md and docs/adopting.md included (src/railform/release_check.py:68, :521-544). The repository's python-package metadata is only pyproject.toml, uv.lock and CHANGELOG.md (src/railform/default_frame.toml:188, :201). The result is a permanent `release-commit` red on the daily tag watch (release_check.py:13-14). For PR01, the hand-off also names no one who resumes and cuts PR02 after an owner merge. FM-19 fixed the same gap for the tag only."
  smallest_fix: "§2 and the manifest note: the hand-off asks the owner for a merge commit (`gh pr merge <n> --merge`), not squash or rebase. The release PR is titled `release: 0.4.1`. After an owner merge of PR01, the supervising session resumes, and the release day is the day it cuts the branch."
  disconfirming_test: "`gh api repos/grimaldost/railform --jq '.allow_squash_merge,.allow_rebase_merge'`: if both are false, this mode is dead."
  target_section: "§2 'Order on GitHub'; PR ↔ section manifest; prompts/PR02.md Rules"
- id: FM-25
  severity: MINOR
  evidence: "<plan> has fallen behind the folded spec. It says oracle-pr02 has '8 tests' and is red '5 failed, 3 passed' on the base. The spec says 9 tests and 6 failed, 3 passed (spec:239-247, :304; <series>/oracles/test_pr02_release.py:54-162 has 9 functions and no parametrize). The plan says the fold is '7f1c8c8, re-pinned db3e4c33…'. The reflog shows that 7f1c8c8 was amended into 67728da and that the tip is b59e050, and series.toml:17 pins 35752470…. PR01's file list in the plan omits premortem-r2.md, and later rounds' files are missing too, although spec:14-16 says they land through PR01. FM-21's own sweep left that list to the supervising session."
  smallest_fix: "Advisory, outside the spec: refresh <plan> PR01 files, PR02 acceptance counts and the pinned SHA and hash after this fold, or have the plan point to the spec and series.toml instead of copying their values."
  disconfirming_test: "Compare <plan> prs[1].acceptance with spec §2 acceptance: the counts differ."
  target_section: "<plan> (supervising session); none in the spec"
- id: FM-26
  severity: MINOR
  evidence: "docs/specs/2026-12-06-backlog-railform.premortem.md:106 introduces its English rendering of the owner's request with 'the reviewer quoted it word for word:'. That phrase tells a public reader the list is a close translation of a verbatim private quote. spec:17-19 describes it as a paraphrase. The stated privacy rule, which covers machine paths, user names and private repository names (spec:144-145; CONTRIBUTING.md:47-49), is met."
  smallest_fix: "Advisory: in the unpushed range, change 'the reviewer quoted it word for word:' to 'in summary:', or record that the owner accepts a translated paraphrase in public."
  disconfirming_test: "Read premortem.md:106 against the private notes: if the English list is a word-for-word translation, the mode is live."
  target_section: "header Output artifact(s); premortem.md:106"
```

cleared:
- Round-2 resolution audit, checked against the current text:
  - FM-16 RESOLVED (spec:228-232; PR02.md:49-51: rewrite the three commits in place, force-push, re-gate, never a fourth commit).
  - FM-17 RESOLVED (premortem.md:106 is now a paraphrase. The reflog of the spec worktree shows 7f1c8c8 amended into 67728da before any push, and the clone has no `origin/docs/backlog-*` ref. A grep of docs/specs for accented Portuguese finds nothing. See FM-26 for the remaining advisory).
  - FM-18 RESOLVED (spec:164-166, :261-266; PR01.md:44-46).
  - FM-19 RESOLVED for PR02 (spec:233-237; PR02.md:52-53). The PR01 sibling is in FM-24.
  - FM-20 RESOLVED (spec:180-182, :194-196; PR01.md:22-23, :28-29).
  - FM-21 RESOLVED in the spec (spec:14-16, :290-292). The plan's file list is still stale (FM-25).
  - FM-22 RESOLVED (oracle test_pr02_release.py:74-88; spec:241).
  - Round-1 FM-4 and FM-12, PARTIALLY-RESOLVED in round 2, are now RESOLVED through FM-16 to FM-18.
- oracle-pr02 on the base, derived by reading (not executed): 6 red (the heading test, the every-entry test, the empty-Unreleased test, the pins test, the subjects test and the release-commit test) and 3 green (the package-version, lock and date tests). The three-commit test's length check passes by chance, because origin/main..HEAD holds exactly the three spec commits, but the subject check fails. This matches spec:304.
- §1's on-disk predicate is well posed: `hooks_dir` rejects absolute paths and paths that leave the repository (src/railform/wrapper.py:124-139), so joining it to the main checkout's path stays inside that checkout. src/railform/arm.py:32 and :38 and src/railform/hooks_check.py:62-66 are present on the base.
- The changelog gate charges only `src/` to CHANGELOG.md under the python-package preset (src/railform/default_frame.toml:188). PR01's `docs(specs)` commits and PR02's README and docs commit need no record. uv.lock is release metadata (:201), so the `release:` commit passes release-check.
- The branch names `fix/arm-worktree-warning` and `release/0.4.1` match `branch.pattern` (src/railform/default_frame.toml:113). The release PR is identified by its `release/` prefix and the version token (src/railform/release_check.py:195-236).
- The precedent commits 6753419, 210defa and 52b33aa exist in the clone's object store, and `origin/release/0.4.0` is 52b33aa. This partly closes round 2's unverified item.
- tests/test_resolution_date.py:9-10 names no date value, so moving RAILFORM_EXCLUDE_NEWER trips no in-repo test. Both workflows carry the exact form the oracle matches (python-ci.yml:27; tag-watch.yml:24).
- docs/specs holds no home-path shape, no CR and no trailing whitespace (grep). convoy, keel and fathom are already named publicly in railform (tests/fixtures/adopter_frames/*.toml). No other repository is touched.
- docs/adopting.md:182 ('railform 0.4.0 keeps') stays true after 0.4.1, and the oracle does not ban it.

Prose. I read the whole spec, both earlier pass files, series.toml, PR01.md, PR02.md, both oracles, `_scratch.py` and <plan>. In railform I read arm.py, hooks_check.py:1-130, the hooks_dir part of wrapper.py, the docstrings of changelog_gate.py, commit_range.py, branch_name.py and private_refs.py, release_check.py (1-60, 185-240 and 394-583), default_frame.toml (the branch, release and preset rows), railform.toml, ci.yml, python-ci.yml, CONTRIBUTING.md, CHANGELOG.md:1-40, the README and adopting.md release lines, tests/test_hooks_check.py:505-554 and tests/test_resolution_date.py:1-80. I also read the worktree's reflog and COMMIT_EDITMSG. In convoy I read cli.py (run and its options), headless.py:1-40 and 360-450, and preflight.py:95-184. The convoy source read is the working checkout at main 7544909. That the installed convoy 0.18.2 matches it is inferred, not checked.

Resolution audit: all 7 round-2 findings are resolved in the spec, and the two round-1 partials are closed. The folds introduced no new defect. The one new MAJOR, FM-23, was in the series from round 1 and was missed by both earlier SERIES passes. Round 2 called the topology sound without checking how convoy executes it. As written, `convoy run` cannot stop after PR01, so the spec's own order is broken on the first command. This is the "unreviewed code rides in the release" path that FM-3 meant to close: the gate would most likely go red and block, after spending the strong-tier budget and leaving a local `release/0.4.1` that collides with the real one. A fix spawn could, less likely, fold the arm change into the `ci:` or `docs:` commit on an origin/main base, and every oracle would then be green. The fix changes only the series files and two spec sentences.

Answers to the caller's four questions:
- **Do the acceptance tests reproduce the problems?** Yes. oracle-pr01's test 1 builds the reported worktree shape and is red on the base. oracle-pr02 is red on the base for each missing release property.
- **Do any steps need an act only the owner can take?** Only the merges, when branch protection blocks, and the spec hands them off. FM-24 adds the merge method and who resumes afterwards.
- **Does the series touch another repository?** No.
- **Would public text carry machine paths or the owner's words?** No machine paths. One advisory wording issue in the round-1 file (FM-26).

This file itself contains no machine paths, no owner quotes and no model names.

Unverified-offline: 4 (series.toml:17's pin 35752470… against the current spec bytes, which cannot be hashed offline; oracle-pr02's 6/3 base count, derived by reading; `uv lock --check` accepting the hand-edited uv.lock, inherited; convoy 0.18.2's run loop being the one read at 7544909)
PREMORTEM-VERDICT: NEEDS-REVISION pre-mortem-review@0.25.1
