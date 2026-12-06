# Spec — railform backlog round of 2026-12-06: arm in a linked worktree, version-sites that judged nothing, and the release

- **Date:** 2026-12-06
- **Status:** draft
- **Kit:** 0.25.1
- **Kind:** series
- **Profile:** code
- **Audience:** the owner, the build phase that implements and releases each section, and its
  reviewers
- **Requirements:** none
- **Output artifact(s):** three pull requests in railform (`grimaldost/railform`): PR01 and PR02
  change the code, PR03 is the release pull request that ships them with the two fixes already in
  `[Unreleased]`, followed by the annotated release tag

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
   decisions", item 3).
2. **T11a** (C, 2 reports across arcs). `railform version-sites` passes when it judged nothing: a
   repository with no `version.sites` gets a note and a pass
   (`src/railform/version_sites.py:497` `findings.append('no version sites are declared in version.sites; nothing to check')`),
   and an authored changelog site holding only `## [Unreleased]` is skipped with a note
   (`src/railform/version_sites.py:319` `notes.append(f'{site.path}: holds no release heading yet, only ## [Unreleased]')`).
   The report behind the row (`2026-10-31-t52b-version-sites-vacuous`) records a spec clause and a
   gate check named `version-sites` satisfied by that note, with a verifier's mutation of a
   version site left green. Owner decision 4 of 2026-11-17 (flag or third status) has a recorded
   recommendation, the opt-in flag, default unchanged: adopted by the supervising session under
   the owner's yes of 2026-12-06, open to veto (source: `2026-11-17-triage-railform-delta.md`,
   "Owner decisions", item 4).
3. **T10a and its siblings** (Rel). The two Fixed entries of railform#58 and #59 sit under
   `CHANGELOG.md:6` `## [Unreleased]`; the newest release is `CHANGELOG.md:21` `## [0.4.0] - 2026-11-01`,
   and the pin lines name it (`docs/adopting.md:52` `git ls-remote https://github.com/grimaldost/railform 'refs/tags/v0.4.0^{}'`).
   An adopter pinned to the newest release keeps the wrong arm advice until a release is cut; T10a
   closes then.

**Rows considered and left out**, with the reason:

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
does not have; a caller can ask `railform version-sites` to fail when it judged nothing; and a
release carries both, with the merged `[Unreleased]` fixes, to adopters.

## Gate commands

- **In the railform repository** (CONTRIBUTING.md, "Gate commands"): `uv lock --check`;
  `uv run --frozen ruff format --check .`; `uv run --frozen ruff check .`;
  `uv run --frozen ty check src`; `uv run --frozen python -m pytest -q`;
  `uvx zizmor==1.30.0 --min-severity high .github/workflows`; and
  `uv run --frozen railform private-refs`, which CI also runs.
- **In the series gate:** `convoy_gate` over the series file of the out-of-tree series folder
  `backlog-2026-12-railform`, which runs the commands above plus one held-out acceptance oracle
  per section (`test_pr01_arm_worktree.py`, `test_pr02_require_sites.py`, `test_pr03_release.py`),
  each run with `uv run --frozen python -m pytest -q -p no:cacheprovider <oracle>` from the
  workspace root. The implementer does not author or edit the oracles.
- **For this spec:** `keel check-ready docs/specs/2026-12-06-backlog-railform.md --structure-only`.

## Non-goals

- A refusal in `arm`: the adopted recommendation is a warning, exit 0.
- The bare-clone case of the arm advice (T10e, watch) and the stub's fixed text (T10d, left out
  above).
- A third verdict status, or a non-zero default in `version-sites`: the reusable workflow runs
  the verb for every adopter, many with no sites, and a verdict is `pass` or `fail` only.
- Passing `--require-sites` from the reusable workflow `python-ci.yml`, or a workflow input for
  it: the flag serves callers that name the check as evidence (a convoy gate, a spec clause).
- Every row listed as left out in Context.
- Any change in another repository: adopters re-pin in their own rounds.

## Invariants touched

- **The verdict contract** (development-rails spec, design decision 9, held in
  `src/railform/verdict.py`): one `railform-verdict: <verb> <pass|fail> <code>` line, exit 1 for a
  finding and 2 for a usage error. §1 keeps `arm`'s verdict; §2 adds one fail code.
- **ADR-0010 of the rails** (every rail ships with a red proof through its caller): each section's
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
| `version-sites --require-sites` fails with `nothing-judged` when it judged nothing | planned | §2's test and the oracle `test_pr02_require_sites.py` |
| A release's commit changes only release metadata | enforced | `release-check` on the tag push (`railform-tag-watch.yml`) |
| The pin lines name the newest release | planned | the oracle `test_pr03_release.py` |

## Concept → module map

| Concept introduced/changed | Module / file it lives in |
|---|---|
| the main checkout's hooks-directory warning of `arm` | `src/railform/arm.py` |
| the opt-in failure of a version-sites run that judged nothing | `src/railform/version_sites.py` |
| the release of the merged fixes | `CHANGELOG.md` |

## Numbered sections

All three sections edit `CHANGELOG.md`, and §3 edits what §1 and §2 add to it. Each pull request
is rebased onto `main` before it merges.

### §1 `arm` warns in a linked worktree whose main checkout lacks the hooks directory

Row T10b. In `src/railform/arm.py`, after `core.hooksPath` is set: when the repository root is a
linked worktree (the rule of `is_linked_worktree`, `src/railform/hooks_check.py:62` `def is_linked_worktree(root: Path) -> bool:`)
and `hooks.dir` is absent from the tree at the main worktree's `HEAD`, add a finding that starts
with `warning:`, names the directory and the main checkout, and says that git runs no hook there
until the adoption merges. The verdict stays `pass ok` and the exit 0; the configuration is still
written. In the main checkout, and in a linked worktree whose main checkout has the directory,
nothing changes. The main worktree is the first entry of `git worktree list --porcelain`; a bare
clone (no main checkout) gets no warning and is T10e's case. `README.md` gains one sentence in the
`railform arm` bullet; `CHANGELOG.md` gains a Fixed entry under `[Unreleased]`.

**Acceptance criterion:** the held-out oracle `test_pr01_arm_worktree.py` passes: in a clone whose
`main` has no `.githooks` and a linked worktree on a branch that commits it, `railform arm` run in
the worktree exits 0 with `railform-verdict: arm pass ok`, prints a line holding `warning`,
`.githooks` and `main checkout`, and leaves `core.hooksPath` set to `.githooks`; with `.githooks`
at `main`, and in the main checkout, it prints no warning. On `origin/main` 0e5e7f9 the first case
is red (only `core.hooksPath is now .githooks` is printed). An in-repository test in
`tests/test_hooks_check.py` holds the same two cases, and the existing
`tests/test_hooks_check.py:526` `def test_arm_in_a_git_worktree_arms_the_main_clone(` still passes.

### §2 `version-sites --require-sites` fails when the check judged nothing

Row T11a. `src/railform/version_sites.py` gains an opt-in flag `--require-sites`. With it, two
states that today pass with a note fail with the new code `nothing-judged` (exit 1): no site is
declared, and an authored site whose file holds only `## [Unreleased]`. The code is appended last
to `CODE_ORDER` (`src/railform/version_sites.py:59` `CODE_ORDER = (UNREADABLE, MISMATCH)`), so a
run that also has a mismatch or an unreadable site keeps that code. Without the flag the output
and the verdict are unchanged. The flag combines with `--base` and `--bump`. `README.md`'s
version-site section names the flag in the synopsis and in one sentence; `CHANGELOG.md` gains an
Added entry under `[Unreleased]`.

**Acceptance criterion:** the held-out oracle `test_pr02_require_sites.py` passes: with no sites,
`railform version-sites --require-sites` exits 1 with
`railform-verdict: version-sites fail nothing-judged` and the bare verb still passes with
`nothing to check`; an authored changelog holding only `## [Unreleased]` passes without the flag
and fails with it, naming `CHANGELOG.md`; agreeing sites pass with the flag; a mismatch keeps the
code `mismatch` with it. On `origin/main` 0e5e7f9 every case that passes the flag is red (exit 2,
an unrecognized argument). An in-repository test in `tests/test_version_sites.py` holds the
no-sites and Unreleased-only cases through `main`.

### §3 The release that ships the merged fixes

Rows T10a and its siblings (railform#58, #59), plus §1 and §2. The version is 0.5.0 when the
release section has an `### Added` entry (it does once §2 merges), and 0.4.1 otherwise. The
pull request's head branch is `release/<version>` and it carries three commits, as the 0.4.0
release did:

1. `ci: move the uvx resolution date to the <version> release day`: `RAILFORM_EXCLUDE_NEWER` in
   `.github/workflows/python-ci.yml` and `.github/workflows/tag-watch.yml` set to the release day
   at `T00:00:00Z` (`.github/workflows/python-ci.yml:27` `RAILFORM_EXCLUDE_NEWER: '2026-11-01T00:00:00Z'`).
2. `release: <version>`: `## [<version>] - <release day>` under an empty `## [Unreleased]` in
   `CHANGELOG.md`, `pyproject.toml`'s version (`pyproject.toml:3` `version = '0.4.0'`), and the
   `railform` version line of `uv.lock`, edited by hand so the lock's `revision` and every other
   line stay as they are. A "Moving to this release asks" paragraph is written only if an entry in
   the section asks something of an adopter; none of the four entries does.
3. `docs: point the adoption pin at the v<version> tag`: the release sentence and the
   `refs/tags/...^{}` line of `README.md`, and the `refs/tags/...^{}` line and the example payload
   of `docs/adopting.md`.

After the pull request merges with `gh pr merge <n> -R grimaldost/railform --merge`, the tag is
laid on the merge commit, annotated (`git tag -a v<version> <merge commit> -m "railform <version>"`),
and pushed; the push runs `railform-tag-watch.yml`.

**Acceptance criterion:** before the merge, the held-out oracle `test_pr03_release.py` passes: the
newest heading's version follows the rule above and its section holds the #58 and #59 entries,
`[Unreleased]` is empty, `pyproject.toml` and `uv.lock` read the version and `uv.lock` differs from
the merge base only in that line, both workflows carry the release day, and the pin lines name the
new tag and no longer `v0.4.0`. On `origin/main` 0e5e7f9 it is red. After the tag push,
`git ls-remote https://github.com/grimaldost/railform 'refs/tags/v<version>^{}'` prints the merge
commit, and the tag-watch run of that push ends with `railform-verdict: release-check pass ok`.

## PR ↔ section manifest

| PR | Implements section | One concern? |
|---|---|---|
| PR01 | §1 | yes |
| PR02 | §2 | yes |
| PR03 | §3 | yes |

PR03 depends on PR01 and PR02. If either is dropped, PR03 ships what merged, with the version the
rule in §3 gives.

## Definition of Done (this spec)

- Generated / mirrored / snapshot artifacts downstream of touched surfaces: `uv.lock` (§3 only,
  its `railform` version line; freshness gate `uv lock --check`). Nothing else.
- Every section's acceptance criterion holds, and the gate commands pass on each pull request and
  in CI on Ubuntu and Windows.
- The release tag is annotated, on the release pull request's merge commit, and its tag-watch run
  passes.
- No machine path, user name or private repository name in any file, commit or pull-request text.

## Series gate on the base

Run once on 2026-12-06 with convoy 0.18.2's gate over the series file, workspace this branch at
the spec commit (base `origin/main` 0e5e7f9 plus this file only). The MCP tool `convoy_gate` was
aborted by the client's 1800 s idle timeout while the laptop suite ran, so the run of record is
the same gate through convoy's CLI (`convoy gate --json`), which returns the same envelope:
outcome `blocked`, exit 1, 10 checks selected, 7 passed, 3 failed. As a cross-check, the suite
alone ran on the lab runner: 2166 passed, 15 skipped, exit 0.

| Check | Result on the base | Expected |
|---|---|---|
| lock | green (exit 0) | green |
| format | green (exit 0) | green |
| lint | green (exit 0) | green |
| types | green (exit 0) | green |
| tests | green (exit 0) | green |
| zizmor | green (exit 0) | green |
| private-refs | green (exit 0) | green |
| oracle-pr01 | red (exit 1): 1 failed, 2 passed; `arm` in the worktree printed no warning | red, new behavior |
| oracle-pr02 | red (exit 1): 4 failed, 1 passed; `--require-sites` is an unrecognized argument (exit 2) | red, new behavior |
| oracle-pr03 | red (exit 1): 3 failed, 3 passed; the heading is 0.4.0, `[Unreleased]` holds the fixes, the pins name v0.4.0 | red, new behavior |

The green cases inside the red oracles are the ones that hold today's behavior and must stay
green: no warning where the main checkout has the directory or in the main checkout, the bare
`version-sites` still passing with no sites, and the version, lock and date checks that read the
current 0.4.0 values consistently.

## Pre-mortem certification

- **Reviewer:**
- **Verdict:** not yet certified
- **Verdict source:**
- **Certification artifact:**
- **Date:**
- **Reviewed against:**
- **Post-fold coherence:**
- **Failure modes considered & folded in:**

### Series review

- **Series reviewer:**
- **Series verdict:** not yet reviewed
- **Series artifact:**
