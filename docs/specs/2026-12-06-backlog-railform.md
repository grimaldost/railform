# Spec — railform backlog round of 2026-12-06: arm in a linked worktree, and the release

- **Date:** 2026-12-06
- **Status:** ready (DoR passed)
- **Kit:** 0.25.1
- **Kind:** series
- **Profile:** code
- **Audience:** the owner, the build phase that implements and releases each section, and its
  reviewers
- **Requirements:** none
- **Output artifact(s):** two pull requests in railform (`grimaldost/railform`): PR01 changes the
  code, PR02 is the release pull request that ships it with the two fixes already in
  `[Unreleased]`, followed by the annotated release tag. This spec and its pre-mortem files
  (`docs/specs/2026-12-06-backlog-railform.premortem.md` for round 1,
  `docs/specs/2026-12-06-backlog-railform.premortem-r2.md` for round 2,
  `docs/specs/2026-12-06-backlog-railform.premortem-r3.md` for round 3,
  `docs/specs/2026-12-06-backlog-railform.premortem-r4.md` for round 4, and any later round's file)
  land in railform through PR01: the series base is this branch, so PR01's diff carries them. They
  pass `railform private-refs`, which sees home-directory paths only, and were read by hand for
  quoted owner words and private names; the one owner quote in the round-1 file was replaced by an
  English paraphrase, introduced as a summary and not as a quote, in the unpushed commit that added
  it. They are railform's first files under
  `docs/specs/`.

## Context

The owner asked on 2026-12-06 for each tool's backlog to be reassessed, and for what should be
done now to be specified, built, released and merged under the usual rigor. This spec is the
railform part. Its sources are the railform triage of 2026-11-28
(`2026-11-28-triage-railform-delta.md`, the status of record, with its consolidated table) and the
triage of 2026-11-17 (`2026-11-17-triage-railform-delta.md`), whose "Owner decisions" section
carries the recommendations this spec adopts.

**The D8 hold.** Policy D8 (2026-10-08) held every row that was not a correction or a removal. On
2026-12-06 the owner answered decision 5 of the keel triage of 2026-11-28
(`2026-11-28-triage-keel-delta.md`, line 515) with option (a): a triage's consolidated table is the
ledger D8 waited on, and the hold is lifted for rows with three or more reports. The supervising
session applies the same rule to every tool, since D8 is one policy.

**Selection rule**, written before the rows were read. A row enters when its premise holds on
`origin/main` today (0e5e7f9) and it meets at least one of: C, it corrects a false statement or a
defect, or removes machinery (any number of reports); U, three or more reports; Rel, a release of
merged fixes that users do not receive; R, a security, money or data-loss risk with a confirmed
report. A row stays out when it waits on a decision only the owner takes, when it is a design
choice with no recommendation recorded in a triage document, when it is an additive watch
singleton, or when an ADR freezes its module. A pending owner decision that is a technical choice
with a recorded recommendation is adopted here as "adopted by the supervising session under the
owner's yes of 2026-12-06, open to veto", with the document and section it came from.

**Rows that entered:**

1. **T10b** (C, 2 reports). `railform arm` run in a linked worktree writes the clone-wide
   `core.hooksPath` (`src/railform/arm.py:32` `done = git(root, 'config', '--local', 'core.hooksPath', directory)`)
   and reports only the new value (`src/railform/arm.py:38` `return Verdict.ok(VERB, (f'core.hooksPath is now {directory}',))`).
   When the adoption lives only on that worktree's branch, the main checkout then points at a
   missing directory, and git runs no hook there and says nothing. The report behind the row
   (`2026-10-26-routed-from-fathom-triage-hookspath-missing-dir`) records the cost: no commit hook
   ran and a commit went unsigned. The `[Unreleased]` fixes of railform#58 and #59 stopped the
   messages from telling a worktree to arm; the verb itself still does it silently, and
   `src/railform/arm.py` is unchanged since 0.4.0. Owner decision 3 of 2026-11-17 (warn or
   refuse) has a recorded recommendation, warn: adopted by the supervising session under the
   owner's yes of 2026-12-06, open to veto (source: `2026-11-17-triage-railform-delta.md`, "Owner
   decisions", item 3). The warning is message text, not a new flag, verb or verdict code, so a
   veto changes no public interface.
2. **T10a and its siblings** (Rel). The two Fixed entries of railform#58 and #59 sit under
   `CHANGELOG.md:6` `## [Unreleased]`; the newest release is `CHANGELOG.md:21` `## [0.4.0] - 2026-11-01`,
   and the pin lines name it (`docs/adopting.md:52` `git ls-remote https://github.com/grimaldost/railform 'refs/tags/v0.4.0^{}'`).
   An adopter pinned to the newest release keeps the wrong arm advice until a release is cut; T10a
   closes then.

**Rows considered and left out**, with the reason:

- **T11a** (`version-sites` passes when it judged nothing; C, 2 reports across arcs). Planned in
  the first draft of this spec and taken out by its pre-mortem (findings FM-5 and FM-6). Owner
  decision 4 of 2026-11-17 recommends an opt-in flag over a third status, but neither triage
  records the flag's name or its fail code: the row says only "an opt-in flag (for example
  `--require-sites`)" (`2026-11-17-triage-railform-delta.md`, the T11a row), the same standing as
  T8a's verb below. A flag and a verdict code are public interface that a release tag freezes, so
  "open to veto" would mean a deprecation. Nor is the class decided: a release line with a single
  voting site always agrees with itself, since a line's expected value is the vote of its
  readable, non-excused sites (`src/railform/version_sites.py:304` `voting = [`), so a mutation there stays green under a flag that catches only the no-sites and Unreleased-only
  states. It returns once the owner records the names and whether single-voter lines count.
- **T6b** (`CHANGELOG.md merge=union` in `.gitattributes`): a watch singleton (1 report) and
  additive, which the rule excludes; the 2026-11-28 triage also leaves open whether a union merge
  masks the changelog gate.
- **T10d** (the stub computes its arm advice at run time): the premise does not hold as a removal.
  The defect its two reports named (the stub's text wrong in one of three places) was fixed by
  railform#59, which chose fixed text on purpose and says so in code
  (`src/railform/adopt.py:1087` `# Fixed text, read in the worktree of the adoption before the merge, in the main checkout after`)
  and in the guide (`docs/adopting.md:316` `The stub's text is fixed, so it reads the same everywhere: arm only once the main checkout has the`).
  The stub is a `/bin/sh` script that runs without railform, so computing the advice there adds a
  shell form of the worktree rule beside `arm_advice` rather than removing one; and no triage
  document records a recommendation on reversing #59's choice.
- **T8a** (one local command for CI's checks): it meets U (four reports in the 2026-11-28 triage)
  and owner decision 1 has a recorded recommendation, option (a), a new verb. But the
  recommendation fixes the shape and not the name of a new public verb ("for example
  `railform ci-local`"), so the name of a public interface stays a design choice with no recorded
  recommendation; and the row was outside the candidates the supervising session assigned to this
  round. It is the strongest candidate for the next round, once the verb's name is recorded.
- **T9a, T7a**: owner decisions 2 and 5 of 2026-11-17 have recommendations, but T9a states two
  reports and T7a is a watch row, and neither corrects a defect.
- **T2a, T3a, T4a**: additive, two or fewer reports; still held by D8.
- **Every watch row** (T1b, T6a, T6c to T6i, T8b, T8c, T9b, T10c, T10e, T12a to T12c, T13a):
  pending a second report.

## Goal

`railform arm` says so when it points a clone's main checkout at a hooks directory that checkout
does not have, and a release carries that fix, with the merged `[Unreleased]` fixes, to adopters.

## Gate commands

- **In the railform repository** (CONTRIBUTING.md, "Gate commands"): `uv lock --check`;
  `uv run --frozen ruff format --check .`; `uv run --frozen ruff check .`;
  `uv run --frozen ty check src`; `uv run --frozen python -m pytest -q`;
  `uvx zizmor==1.30.0 --min-severity high .github/workflows`; and
  `uv run --frozen railform private-refs`, which CI also runs.
- **In the series gate:** convoy's gate over the out-of-tree series folder
  `backlog-2026-12-railform`, which runs the commands above plus one held-out acceptance oracle
  per section (`test_pr01_arm_worktree.py`, `test_pr02_release.py`), each run with
  `uv run --frozen python -m pytest -q -p no:cacheprovider <oracle>` from the workspace root. The
  folder holds two files, because `convoy run` has no option to pick PRs and runs every PR its
  file declares. `series.toml` declares PR01 only, with `oracle-pr01`; `convoy run` reads it,
  and `convoy gate --phase pr01` judges PR01's branch with it. `series-release.toml` is a
  gate-only file (no PR, branch or path tables, so `convoy run` cannot drive it) with the same
  checks plus both oracles; PR02 is built outside `convoy run`, by a build-phase agent briefed
  with `prompts/PR02.md`, and judged by
  `convoy gate --json --workspace <release worktree> series-release.toml`, with no `--phase`:
  its checks declare none, and convoy refuses a phase tag that no check declares (usage, exit 3).
  The supervising session runs that gate after the PR02 agent stops; the agent runs only the
  repository gate list in `prompts/PR02.md` and never convoy's gate, so the oracles stay held out.
  The implementer does not author or edit the oracles. The build phase runs the gate through convoy's
  CLI (`convoy gate --json`), or the suite on the lab runner, and not through the MCP tool
  `convoy_gate`, whose client idle timeout (1800 s) killed the base run below.
- **For this spec:** `keel check-ready docs/specs/2026-12-06-backlog-railform.md`.

## Non-goals

- A refusal in `arm`: the adopted recommendation is a warning, exit 0.
- The bare-clone case of the arm advice (T10e, watch) and the stub's fixed text (T10d, left out
  above).
- T11a and any change to `version-sites` (left out above).
- Every row listed as left out in Context.
- Any change in another repository: adopters re-pin in their own rounds, and the triage tables
  are updated by the supervising session, not by this series.

## Invariants touched

- **The verdict contract** (development-rails spec, design decision 9, held in
  `src/railform/verdict.py`): one `railform-verdict: <verb> <pass|fail> <code>` line, exit 1 for a
  finding and 2 for a usage error. §1 keeps `arm`'s verdict and adds only a finding line.
- **ADR-0010 of the rails** (every rail ships with a red proof through its caller): §1's
  in-repository test fails without the change, and the held-out oracle runs the real command.
- **CONTRIBUTING.md, "Changelog"**: every pull request adds an entry under `## [Unreleased]`.
- **The release rules** (`docs/adopting.md`, "Release tags"): the tag is annotated and goes on the
  release pull request's merge commit; the `release:` commit changes only release metadata.
- **The owner's privacy rule**: no machine path, user name or private repository name in any file,
  commit message or pull-request text.

## Enforcement status

| Invariant | Status | Gate/mechanism |
|---|---|---|
| `arm` in a linked worktree warns when the main checkout lacks the hooks directory | planned | §1's test and the oracle `test_pr01_arm_worktree.py` |
| A release's commit changes only release metadata | planned before the tag, enforced after it | the oracle `test_pr02_release.py` before the merge (three commits, subjects, the `release:` commit's files); `release-check` on the tag push (`railform-tag-watch.yml`) |
| The pin lines name the newest release | planned | the oracle `test_pr02_release.py` |

## Concept → module map

| Concept introduced/changed | Module / file it lives in |
|---|---|
| the main checkout's hooks-directory warning of `arm` | `src/railform/arm.py` |
| the release of the merged fixes | `CHANGELOG.md` |

## Numbered sections

Both sections edit `CHANGELOG.md`, and §2 moves what §1 adds to it. PR01 merges on GitHub first;
the release branch of §2 is cut afterwards from a freshly fetched `origin/main`, as §2 says. The
supervising session opens and merges PR01 under the merge rules of the manifest note below.

### §1 `arm` warns in a linked worktree whose main checkout lacks the hooks directory

Row T10b. In `src/railform/arm.py`, after `core.hooksPath` is set: when the repository root is a
linked worktree (the rule of `is_linked_worktree`, `src/railform/hooks_check.py:62` `def is_linked_worktree(root: Path) -> bool:`)
and `hooks.dir` is not a directory on disk in the main checkout's working tree, add one finding
whose text starts with `warning:` and holds the literal words `main checkout` and the `hooks.dir`
value (for example `.githooks`) on that line, and says that git runs no hook there until the
adoption merges. Calling it the "main worktree" or printing only the checkout's path does not
meet this. The test is on disk because git resolves a relative `core.hooksPath` against the
checkout's working tree, so an untracked directory there does run its hooks. The verdict stays `pass ok` and the exit 0;
the configuration is still written. A probe that cannot answer (`git worktree list` fails, or its
output does not parse) adds no warning and never changes the verdict, since the configuration is
already written. An unborn branch in the main checkout is not such a case: the check is on disk,
so it answers there, and git does run hooks from an untracked directory on an unborn branch
(observed 2026-12-06 in a scratch clone). In the main checkout, and in a linked
worktree whose main checkout has the directory, nothing changes. The main checkout is the first
entry of `git worktree list --porcelain`; a bare clone (no main checkout) gets no warning and is
T10e's case. `README.md` gains one sentence in the `railform arm` bullet; `CHANGELOG.md` gains a
Fixed entry under `[Unreleased]`.

**Acceptance criterion:** the held-out oracle `test_pr01_arm_worktree.py` passes: in a clone whose
`main` has no `.githooks` and a linked worktree on a branch that commits it, `railform arm` run in
the worktree exits 0 with `railform-verdict: arm pass ok`, prints a line holding `warning`,
`.githooks` and `main checkout`, and leaves `core.hooksPath` set to `.githooks`; with `.githooks`
at `main`, with an untracked `.githooks` directory in the main checkout, and in the main checkout
itself, it prints no warning. On `origin/main` 0e5e7f9 the first case is red (only
`core.hooksPath is now .githooks` is printed). An in-repository test in `tests/test_hooks_check.py`
holds the warning case, the no-warning case and the unborn-main case (it asserts only exit 0 and
`railform-verdict: arm pass ok`), and the
existing `tests/test_hooks_check.py:526` `def test_arm_in_a_git_worktree_arms_the_main_clone(` still
passes.

### §2 The release that ships the merged fixes

Rows T10a and its siblings (railform#58, #59), plus §1. The version is 0.4.1: every entry in the
section is a Fixed entry. The pull request's head branch is `release/0.4.1` and it carries three
commits, as the 0.4.0 release did:

1. `ci: move the uvx resolution date to the 0.4.1 release day`: `RAILFORM_EXCLUDE_NEWER` in
   `.github/workflows/python-ci.yml` and `.github/workflows/tag-watch.yml` set to the release day
   at `T00:00:00Z` (`.github/workflows/python-ci.yml:27` `RAILFORM_EXCLUDE_NEWER: '2026-11-01T00:00:00Z'`).
2. `release: 0.4.1`: `## [0.4.1] - <release day>` under an empty `## [Unreleased]` in
   `CHANGELOG.md`, `pyproject.toml`'s version (`pyproject.toml:3` `version = '0.4.0'`), and the
   `railform` version line of `uv.lock`, edited by hand so the lock's `revision` and every other
   line stay as they are. This commit touches no other file. A "Moving to this release asks"
   paragraph is written only if an entry in the section asks something of an adopter; none of the
   three entries does.
3. `docs: point the adoption pin at the v0.4.1 tag`: both lines of `README.md`'s release sentence
   (the version and the tag `v0.4.1` the adopter pins) and its `refs/tags/...^{}` line, and the
   `refs/tags/...^{}` line and the example payload of `docs/adopting.md`. Mentions of 0.4.0 that
   describe history stay.

**Order on GitHub.** The release branch is cut only after PR01 has merged on GitHub, from a freshly
fetched `origin/main`, and never from convoy's integration branch: `origin/main..HEAD` must hold
exactly the three release commits, so no unreviewed code rides in the release pull request. The
release day is the day of that cut. The gate and the oracle run on that branch before the pull
request opens. The pull request is titled `release: 0.4.1`. It merges only when every check is
green (`gh pr checks <n> -R grimaldost/railform --watch`), with the bare
`gh pr merge <n> -R grimaldost/railform --merge`, never with `--admin`; if branch protection
blocks it, the build phase stops and hands it to the owner, and the hand-off asks for a merge
commit (`gh pr merge <n> --merge`), not a squash or a rebase: the repository allows all three, and
a squash under the `release:` title would leave the tag on a one-parent `release:` commit that
`release-check` charges with every path the pull request changed, workflows and docs included, a
`release-commit` failure on every later tag watch. If a build-phase merge falls on a
later day than the heading's date, the heading and the two workflow dates are re-dated by
rewriting the three commits in place (the same subjects, and the same files in each commit),
force-pushing `release/0.4.1`, re-running the gate and the oracle, and waiting for every check
again before the merge. A fourth commit is never added: it would break the oracle's three-commit
test, and a `release:` commit that also touched a workflow would fail `release-check` on the tag
for good. After the merge, whether the build phase or the owner merged, the supervising session
verifies the merge commit and lays the tag on it, annotated
(`git tag -a v0.4.1 <merge commit> -m "railform 0.4.1"`), and pushes it; the push runs
`railform-tag-watch.yml`. After an owner merge on a later day, the heading date stays: re-dating
applies only before a build-phase merge.

**Acceptance criterion:** before the merge, the held-out oracle `test_pr02_release.py` passes:
the newest heading is 0.4.1 with no `### Added` subsection and holds the #58 and #59 entries,
every entry that was under `[Unreleased]` at the merge base (§1's included) is in it,
`[Unreleased]` is empty, `pyproject.toml` and `uv.lock` read 0.4.1 and `uv.lock` differs from the
merge base only in that line, both workflows carry the release day, the pin lines and the README
release sentence name 0.4.1 and the tag `v0.4.1` and no longer `v0.4.0`, `origin/main..HEAD`
holds exactly three commits whose subjects start `ci: `, `release: 0.4.1` and `docs: ` in that
order, and the `release:` commit changes only `CHANGELOG.md`, `pyproject.toml` and `uv.lock`. On
`origin/main` 0e5e7f9 it is red. After the tag push,
`git ls-remote https://github.com/grimaldost/railform 'refs/tags/v0.4.1^{}'` prints the merge
commit, and the tag-watch run of that push ends with `railform-verdict: release-check pass ok`.

## PR ↔ section manifest

| PR | Implements section | One concern? |
|---|---|---|
| PR01 | §1 | yes |
| PR02 | §2 | yes |

PR02 depends on PR01 having merged on GitHub (§2, "Order on GitHub"). If PR01 is dropped, PR02
still ships the two merged fixes as 0.4.1: the supervising session then removes the `oracle-pr01`
check from `series-release.toml` and re-runs `convoy validate` on it before gating PR02, since
that check is red on any tree without §1's warning.

Before pushing PR01, the supervising session runs `uv run --frozen railform commit-range
origin/main...HEAD` on its branch. convoy commits anything a spawn left uncommitted under a
subject that starts with `PR01:` or `PR01-fix-N:`, which is not a Conventional Commit; the
supervising session rewords any such commit (subjects only) and then re-runs
`convoy gate --json --phase pr01` on the branch, so the commits that are pushed are the ones the
gate judged. `prompts/PR01.md` asks the implementer to leave the tree clean.

PR01 is opened and merged by the supervising session under the same merge rules as §2: every
check green, including the pull-request-only CI jobs that the local series gate does not run
(commit-range, pr-text, branch-name, `private-refs --diff --event`, changelog-gate and
`version-sites --base`, in `.github/workflows/python-ci.yml`); the bare
`gh pr merge <n> -R grimaldost/railform --merge`; never `--admin`; and a hand-off to the owner if
branch protection blocks, which asks for a merge commit (`gh pr merge <n> --merge`), not a squash
or a rebase. PR02 starts only after that merge. After an owner merge of PR01, the supervising
session resumes the series: it fetches `origin/main`, cuts `release/0.4.1` from it and dispatches
PR02, and the release day is the day of that cut.

The series folder holds two files for this order (Gate commands): `convoy run` reads
`series.toml`, which declares PR01 alone, so the run ends after PR01 integrates and never spawns
the release; PR02 is judged by the gate-only `series-release.toml` on the release worktree.

## Definition of Done (this spec)

- Generated / mirrored / snapshot artifacts downstream of touched surfaces: `uv.lock` (§2 only,
  its `railform` version line; freshness gate `uv lock --check`). Nothing else.
- Every section's acceptance criterion holds, and the gate commands pass on each pull request and
  in CI on Ubuntu and Windows.
- The release tag is annotated, on the release pull request's merge commit, and its tag-watch run
  passes.
- No machine path, user name or private repository name in any file, commit or pull-request text.
- Outside this series: the supervising session records T10a and T10b as closed in the next
  railform triage.

## Series gate on the base

Run once on 2026-12-06 with convoy 0.18.2's gate over the first draft's series file (three
sections), workspace this branch at the first spec commit (base `origin/main` 0e5e7f9 plus this
file only). The MCP tool `convoy_gate` was aborted by the client's 1800 s idle timeout while the
laptop suite ran, so the run of record is the same gate through convoy's CLI
(`convoy gate --json`), which returns the same envelope: outcome `blocked`, exit 1, 10 checks
selected, 7 passed, 3 failed. As a cross-check, the suite alone ran on the lab runner: 2166
passed, 15 skipped, exit 0. After the pre-mortem fold the series file was cut to two sections and
the two oracles were re-run alone on the base; their rows below are from that re-run, and the
oracle-pr02 row from the second re-run after the round-2 fold added its ninth test. After the
round-3 fold the series file was split in two (Gate commands); the checks and oracles did not
change, so the rows stand. The round-4 fold changed only comments and prompts, so they still
stand. Every later certification edit is committed on this branch before
`convoy run`, with `spec_sha256` re-pinned in both series files and `convoy validate` re-run on
both, so the spec PR01 carries is the certified one.

| Check | Result on the base | Expected |
|---|---|---|
| lock | green (exit 0) | green |
| format | green (exit 0) | green |
| lint | green (exit 0) | green |
| types | green (exit 0) | green |
| tests | green (exit 0) | green |
| zizmor | green (exit 0) | green |
| private-refs | green (exit 0) | green |
| oracle-pr01 | red (exit 1): 1 failed, 3 passed; `arm` in the worktree printed no `warning:` line | red, new behavior |
| oracle-pr02 | red (exit 1): 6 failed, 3 passed; the heading is 0.4.0, `[Unreleased]` holds the fixes, the pins name v0.4.0, `origin/main..HEAD` holds the spec commits and no release commit | red, new behavior |

The green cases inside the red oracles are the ones that hold today's behavior and must stay
green: no warning where the main checkout has the directory or in the main checkout, and the
lock and date checks that read the current 0.4.0 values consistently.

## Pre-mortem certification

- **Reviewer:** `pre-mortem-review` agent, blind, round 4 (re-gate; DESIGN plus SERIES pass)
- **Verdict:** CONDITIONAL-CERTIFY — C1 and C3 discharged, C2 with the supervising session; accepted by the Operator, 2026-12-07
- **Verdict source:** blind-round
- **Operator:** grimaldost
- **Base:** 0e5e7f96c3798c7c2a510ce26e9a748443de8b7b
- **Certification artifact:** docs/specs/2026-12-06-backlog-railform.premortem-r4.md
- **Date:** 2026-12-06
- **Reviewed against:** keel 0.25.1 pre-mortem directive; railform `origin/main` 0e5e7f9
- **Earlier rounds:** round 1, NEEDS-REVISION, docs/specs/2026-12-06-backlog-railform.premortem.md;
  round 2, NEEDS-REVISION, docs/specs/2026-12-06-backlog-railform.premortem-r2.md; round 3,
  NEEDS-REVISION, docs/specs/2026-12-06-backlog-railform.premortem-r3.md
- **Conditions:** round 4 set three conditions, C1 (FM-27), C2 (FM-28) and C3 (FM-29), and two
  advisories (FM-30, FM-31). C1 and C3 were discharged in the round-4 fold, each with its row,
  as the ledger shows, and C2 lies outside this repository with the supervising session. The
  Operator accepted the round-4 verdict with its conditions on 2026-12-07 (keel's operator close),
  so no confirm round is taken; the Spec-hash in the round-4 file stays the one that pass read.
- **Post-fold coherence:** re-read after the fold. Taking T11a out removed the old second section, so the old
  third section is now §2 and the old PR03 is PR02; the version is fixed at 0.4.1, the branch at
  `release/0.4.1`, and the entry count in §2 item 2 is three. Goal, Non-goals, Invariants,
  Enforcement status, the concept map, the manifest, the gate list and the base-gate table were
  re-derived for two sections; the series file, the prompts and the oracles were cut to match.
- **Failure modes considered & folded in:** round 1, 15 findings (6 MAJOR, 9 MINOR): FM-5 and
  FM-6 took T11a out of the series; FM-13's version rule became a fixed 0.4.1; the rest are folded
  as the ledger shows. Round 2, 7 findings (2 MAJOR, 5 MINOR), FM-16 to FM-22, all folded; no
  section left the series. Round 3, 4 findings (1 MAJOR, 3 MINOR), FM-23 to FM-26, all folded; no
  section left the series. Round 4, 5 findings (5 MINOR), FM-27 to FM-31, all folded (FM-28 by
  hand-back, outside the spec); no section left the series.
- **Round-2 fold coherence:** re-read after the fold. The re-date rule (§2, PR02.md), the PR01
  merge rule (manifest note, numbered-sections preamble, PR01.md), the tag actor (§2, PR02.md), the
  unborn-main case (§1, PR01.md) and the oracle-pr02 count (§2, base-gate table) now say the same
  thing everywhere they appear.
- **Round-3 fold coherence:** re-read after the fold. The two series files (Gate commands, the
  manifest note, the base-gate paragraph, both prompts), the merge-commit hand-off and the
  release title (§2, the manifest note, both prompts) now say the same thing everywhere they
  appear. The build plan outside this repository copies values from this spec and the series
  files (oracle counts, the pinned hash, PR01's file list); the supervising session refreshes it
  from them after each fold, and this spec and the series files win where they differ.
- **Round-4 fold coherence:** re-read after the fold. Who runs the release gate and with which
  flags (Gate commands, both series-file comments, PR02.md), the dropped-PR01 path (manifest note,
  `series-release.toml`), and the sweep-commit check and the clean-tree rule (manifest note,
  PR01.md) now say the same thing everywhere they appear; no `--phase pr02` is left in the spec's
  instructions, the series files or the prompts, only in the ledger's history of round 1.

### Fold ledger

| Finding | Target section | artifact:line | Confirmed | Sibling sweep |
|---|---|---|---|---|
| FM-1 | §1 | `docs/specs/2026-12-06-backlog-railform.md:186` `whose text starts with` | the literal words `warning:`, `main checkout` and the hooks.dir value on one line are now required in §1 and in PR01.md; oracle-pr01 test 1 now picks the `warning:` line and checks both words on it | `grep -n "main worktree"` over the spec, prompts and oracles: only the two sentences that forbid it |
| FM-2 | §2 | `docs/specs/2026-12-06-backlog-railform.md:262` `holds exactly three commits whose subjects start` | oracle-pr02 (was pr03) gains two tests, three commits on origin/main..HEAD with the subjects in order, and the `release:` commit touching only CHANGELOG.md, pyproject.toml, uv.lock; red on the base (5 failed, 3 passed); Enforcement status row rewritten | Enforcement status table and PR02.md item 2 read again; both now say the same |
| FM-3 | §2 | `docs/specs/2026-12-06-backlog-railform.md:233` `Order on GitHub.` | paragraph added: cut from fresh origin/main after PR01 merged, never from the integration branch; PR02.md opens with the same; series.toml comment said to gate this branch with `convoy gate --phase pr02` (superseded by the round-3 split and FM-27: the release gate is `series-release.toml` with no `--phase`) | Numbered sections preamble rewritten to the same order |
| FM-4 | Output artifact(s) | `docs/specs/2026-12-06-backlog-railform.md:13` `This spec and its pre-mortem file` | decided: the spec and its pre-mortem file land through PR01; the pre-mortem file uses a placeholder for the series folder and names no machine path | `uv run --frozen railform private-refs` on the worktree after the fold: pass |
| FM-5 | Context | `docs/specs/2026-12-06-backlog-railform.md:73` `2 reports across arcs). Planned in` | not folded as a fix: confirmed at src/railform/version_sites.py:304 (a single voting site agrees with itself); T11a leaves the series and the class question goes to the owner | grep -n over the spec, prompts, oracles and series.toml for 0.5.0, PR03, pr03, require-sites, nothing-judged and the version placeholder: only the left-out T11a bullet names the flag |
| FM-6 | Context | `docs/specs/2026-12-06-backlog-railform.md:77` `the same standing as` | confirmed by grep of the 2026-11-17 triage: the T11a row names the flag only as an example and Owner decisions item 4 names neither flag nor code; T8a's rule applied, T11a left out, old PR02 prompt and oracle moved to the series folder's excluded/ | grep -n over the spec, prompts, oracles and series.toml for 0.5.0, PR03, pr03, require-sites, nothing-judged and the version placeholder: only the left-out T11a bullet names the flag |
| FM-7 | §1 | `docs/specs/2026-12-06-backlog-railform.md:191` `A probe that cannot answer` | sentence added to §1 and PR01.md; the in-repository test now holds the unborn-main case | none |
| FM-8 | §1 | `docs/specs/2026-12-06-backlog-railform.md:189` `The test is on disk because git resolves` | predicate switched from the tree at HEAD to the directory on disk, with the reason; oracle-pr01 gains the untracked-directory case (green on the base, as the base never warns) | `grep -n "at its HEAD"` over the spec, prompts and oracles: none left (oracle docstring changed) |
| FM-9 | PR ↔ section manifest | `docs/specs/2026-12-06-backlog-railform.md:275` `PR02 depends on PR01 having merged on GitHub` | with T11a out the dependency is PR02 on PR01 alone; series.toml branch is release/0.4.1 | grep -n over the spec, prompts, oracles and series.toml for 0.5.0, PR03, pr03, require-sites, nothing-judged and the version placeholder: only the left-out T11a bullet names the flag |
| FM-10 | Gate commands | `docs/specs/2026-12-06-backlog-railform.md:132` `The build phase runs the gate through` | Gate commands and both prompts now name the CLI `convoy gate --json` or the lab runner | none |
| FM-11 | Series gate on the base | `docs/specs/2026-12-06-backlog-railform.md:321` `After the pre-mortem fold the series file was cut to two sections` | spec re-committed on the base branch, spec_sha256 re-pinned in series.toml, convoy dry run re-run (see the commit) | none |
| FM-12 | §2 | `docs/specs/2026-12-06-backlog-railform.md:245` `the heading and the two workflow dates are re-dated` | merge only with every check green, bare merge command, never the admin flag, stop and hand to the owner if protection blocks, re-date before the merge; the same in PR02.md | none |
| FM-13 | §2 | `docs/specs/2026-12-06-backlog-railform.md:215` `The version is 0.4.1: every entry in the` | version fixed at 0.4.1 (T11a out), oracle requires 0.4.1 and no Added subsection; oracle docstring now says the lock and date checks stay green on the base | grep -n over the spec, prompts, oracles and series.toml for 0.5.0, PR03, pr03, require-sites, nothing-judged and the version placeholder: only the left-out T11a bullet names the flag |
| FM-14 | §2 | `docs/specs/2026-12-06-backlog-railform.md:228` `both lines of` | item 3 names both lines of the release sentence; oracle-pr02 now requires the tag `v0.4.1` in that sentence and bans the prose `v0.4.0` form | `grep -n "v0.4.0"` over README.md and docs/adopting.md: lines 11, 21, 52, 105, 235; 105 is history and stays |
| FM-15 | Definition of Done | `docs/specs/2026-12-06-backlog-railform.md:310` `Outside this series: the supervising session records` | DoD line added; Non-goals say the triage tables are the supervising session's | none |
| FM-16 | §2 | `docs/specs/2026-12-06-backlog-railform.md:246` `rewriting the three commits in place` | re-date by rewriting the three commits in place, a fourth commit never added; the same in PR02.md | `grep -n "re-date"` over the spec and prompts: §2 and PR02.md only, both rewritten |
| FM-17 | Output artifact(s) | `docs/specs/2026-12-06-backlog-railform.md:20` `quoted owner words and private names` | the owner quote at premortem.md:106 replaced by an English paraphrase, annotated in place, by amending the unpushed round-1 fold commit (7f1c8c8 became 67728da); the header no longer rests on private-refs alone | `git log -p origin/main..HEAD` searched for the quoted words and accented Portuguese: none left; the round-2 file names no owner words |
| FM-18 | PR ↔ section manifest | `docs/specs/2026-12-06-backlog-railform.md:287` `PR01 is opened and merged by the supervising session` | manifest note with the merge rules and the PR-only CI jobs; preamble and PR01.md name the actor | none |
| FM-19 | §2 | `docs/specs/2026-12-06-backlog-railform.md:250` `whether the build phase or the owner merged, the supervising session` | the supervising session lays and pushes the tag after any merge; the heading date stays after an owner merge; the same in PR02.md | none |
| FM-20 | §1 | `docs/specs/2026-12-06-backlog-railform.md:193` `An unborn branch in the main checkout is not such a case` | unborn dropped from the cannot-answer list in §1 and PR01.md; the unborn-main in-repo test asserts exit 0 and the pass verdict only; hook resolution on an unborn branch observed in a scratch clone | `grep -n "unborn"` over the spec, prompts and oracles: §1 and PR01.md only |
| FM-21 | Series gate on the base | `docs/specs/2026-12-06-backlog-railform.md:326` `Every later` | round-2 file named in Output artifact(s) and committed with this fold on the base branch; spec_sha256 re-pinned and `convoy validate` re-run; the rule stated for every later certification edit | the plan's PR01 file list is the supervising session's to update (named in the hand-back) |
| FM-22 | §2 | `docs/specs/2026-12-06-backlog-railform.md:258` `every entry that was under` | oracle-pr02 gains a ninth test: every `[Unreleased]` entry at the merge base is in the 0.4.1 section; red on the base (6 failed, 3 passed); in a scratch release, green with the entries moved and red with one dropped while the emptiness test stays green | §2 acceptance and the base-gate row updated |
| FM-23 | Gate commands | `docs/specs/2026-12-06-backlog-railform.md:122` `folder holds two files, because` | confirmed: `convoy run --help` (0.18.2) lists no PR selector. The series file now declares PR01 alone with `oracle-pr01` on phase `pr01`; a new gate-only `series-release.toml` holds the seven suite checks and both oracles. Deviation from the smallest fix, listed for veto: the gate-only file carries no PR02 entry, because convoy reads a file with `prs`, `[branches]`, `[paths]` or `[review]` as an orchestration series (convoy `interface/cli.py`, `_SERIES_ONLY_TABLES`), which would make it runnable again; its checks carry no phases, so the gate runs all of them when no `--phase` is passed (corrected by FM-27: pass no `--phase`; a tag no check declares is refused, exit 3). PR02 is dispatched by the build phase outside `convoy run`. Both files pinned to this fold and validated | manifest note, base-gate paragraph, PR01.md and PR02.md name the two files; `grep -n "series.toml\|series file"` over the spec and prompts |
| FM-24 | §2 | `docs/specs/2026-12-06-backlog-railform.md:237` `The pull request is titled` | confirmed: `gh api repos/grimaldost/railform` reports squash, rebase and merge commits all allowed. Release PR titled `release: 0.4.1`; every owner hand-off asks for a merge commit, not a squash or a rebase, with the reason; after an owner merge of PR01 the supervising session resumes and cuts the release, whose day is the day of the cut | the manifest note (PR01) and PR01.md and PR02.md Rules carry the same hand-off |
| FM-25 | Pre-mortem certification | `docs/specs/2026-12-06-backlog-railform.md:382` `The build plan outside this repository copies` | advisory, outside the spec: the plan is the supervising session's; the spec now says the spec and series files win and the supervising session refreshes the plan after each fold; the current values (9 tests, 6 failed and 3 passed, the new pin, PR01's three pre-mortem files) are handed back | none |
| FM-26 | Output artifact(s) | `docs/specs/2026-12-06-backlog-railform.premortem.md:106` `in summary:` | the round-1 file now introduces the English list with "in summary:", folded into the unpushed round-1 commit by a fixup rebase (the round-1 and round-2 fold commits got new hashes, still unpushed); the header line says the paraphrase is introduced as a summary | `git log -p origin/main..HEAD` searched for the old phrase: only the round-2 pass's description of the earlier state |
| FM-27 | Gate commands | `docs/specs/2026-12-06-backlog-railform.md:129` `convoy refuses a phase tag that no check declares` | confirmed: `convoy gate --json --phase pr02 --workspace <spec worktree> <series>/series-release.toml`, run from the convoy source checkout, returned outcome `usage`, exit 3, "phase tag(s) 'pr02' appear on no check (declared: none)". Gate commands now says to pass no `--phase`; the series-release.toml comment and the FM-23 ledger row are corrected (C1) | `grep -rn -- "--phase"` over the spec, both series files and the prompts: `--phase pr01` (valid, oracle-pr01 declares it), the two "no `--phase`" comments, and the round-1 history in the FM-3 and FM-23 rows, both now marked superseded |
| FM-28 | Pre-mortem certification | `docs/specs/2026-12-06-backlog-railform.md:361` `C2 lies outside this repository` | confirmed by reading the plan: it still says `--phase pr02`, 8 tests, 5 failed and 3 passed, pin db3e4c33…, and lists only the round-1 pre-mortem file. Not edited here: the plan is the supervising session's (C2); the refreshed values are handed back with this fold | none in this repository |
| FM-29 | PR ↔ section manifest | `docs/specs/2026-12-06-backlog-railform.md:276` `the supervising session then removes the` | confirmed: oracle-pr01 in series-release.toml has no phase and is red on the base. The manifest note and the series-release.toml comment now say that, if PR01 is dropped, the supervising session removes oracle-pr01 from that file and re-validates it before gating PR02 (C3) | series.toml read again: oracle-pr01 there is scoped to `pr01` and needs no change |
| FM-30 | PR ↔ section manifest | `docs/specs/2026-12-06-backlog-railform.md:280` `Before pushing PR01, the supervising session runs` | confirmed in convoy's `_commit_subject` (headless driver): the sweep subject is `<PR id>: <prompt's first line>` or `<PR id>-fix-N: ...`. Advisory folded: the manifest note adds the commit-range check, a subject-only reword and a gate re-run before the push; PR01.md Rules ask for a clean tree | PR02 is built outside `convoy run`, so no sweep applies to it |
| FM-31 | Gate commands | `docs/specs/2026-12-06-backlog-railform.md:130` `The supervising session runs that gate after the PR02 agent stops` | advisory folded: Gate commands names the supervising session as the actor of the release gate; PR02.md drops the series-release.toml sentence and tells the agent to run only the repository gate list and not to read the series folder | PR01.md carried the same invitation to run convoy's gate; reworded the same way (convoy judges the branch when the agent stops); series.toml comment names the supervising session |

### Series review

- **Series reviewer:** `pre-mortem-review` agent, blind, round 4 (the same pass read both series files, the prompts and the oracles)
- **Series verdict:** CONDITIONAL-CERTIFY
- **Series artifact:** docs/specs/2026-12-06-backlog-railform.premortem-r4.md
