# Changelog

All notable changes to this project are recorded here, in the
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) form.

## [Unreleased]

## [0.5.0] - 2026-12-25

Moving to this release asks nothing of an adopter beyond the pin: no key, wrapper or workflow input
changes.

### Added

- `railform ci-local --base <ref>` runs, in one command, the `railform` checks that the reusable CI
  workflow runs on a pull request, each even when an earlier one failed, and prints what it does
  not run: the check of the input `railform-sha`, the job outputs, `pr-text`, the pull request's
  title and body, the type's pipeline, the hygiene hooks and zizmor. A test holds its list of calls
  to the workflow's.

### Changed

- The package builds with uv 0.13: the build backend's range is `uv_build>=0.12.19,<0.14`. A uv
  above the old range built it with a warning.

### Fixed

- `railform arm` in a linked worktree no longer ends in an internal error when the main checkout's
  hooks directory may not be read. `core.hooksPath` was already written by then, so the verb
  reported a failure after arming. On Python 3.14 it warned instead that the directory was missing,
  which it could not know. Now it arms and adds no warning, as for any probe that cannot answer.

## [0.4.1] - 2026-12-07

### Fixed

- `railform arm` run in a linked git worktree now warns when the main checkout has no hooks
  directory on disk. `core.hooksPath` is shared by every worktree of a clone, so arming from a
  worktree whose adoption is not merged yet pointed the main checkout at a missing directory, where
  git runs no hook and says nothing, and a commit there could go unsigned. The verb still arms and
  exits 0 (`arm pass ok`); the extra finding starts with `warning:` and names the main checkout and
  the hooks directory. The check is on disk, not at the checkout's `HEAD`, because git resolves a
  relative `core.hooksPath` against the working tree; a probe that cannot answer adds no warning.
  Row T10b of the 2026-12-06 backlog round.
- `railform adopt` run in a linked git worktree no longer tells you to arm that clone from there.
  `core.hooksPath` is shared by every worktree of a clone, so arming from the adoption's worktree
  pointed the main checkout, which has no `.githooks` until the adoption merges, at a missing
  directory. The last finding now says to run `railform arm` from the main checkout after the merge.
- The message of the stub that `railform adopt` writes in a former hooks directory, and the
  `not-armed` finding of `railform hooks-check --armed`, no longer tell a linked worktree to arm the
  clone from there. The stub says to arm only once the main checkout has the hooks directory, and
  then from the main checkout. The last finding of adopt and the `not-armed` finding come from one
  function, so those two give the same advice in the same place.
  `docs/adopting.md` now says in step 2 that adopt can run in a linked worktree.

## [0.4.0] - 2026-11-01

Moving to this release asks four things of an adopter. Delete `private_refs.names_file_env` and
`private_refs.names_enabled` from `railform.toml`, each key the repository sets together with its
`exceptions` row: both keys are removed, and `railform frame --check` reports each as `removed-key`
until then. After this no project gate checks names: that check takes an environment's egress hook,
which railform does not ship. Stop passing `--require-names`: the flag is removed and is now an
unknown argument, and the verdict `names-file-missing` is removed with it. Run `railform adopt` at
the new pin: it regenerates the hook wrappers, whose old text `railform hooks-check` and
`railform adopt --check` report until then, and rewrites the `gate` job's `runs-on` line. In pull
request bodies, close every fence and leave no carriage return without a line feed:
`railform pr-text` has two new findings, `unclosed-fence` and `carriage-return`, so a body that
passed before can fail.

### Added

- The egress extension point in the `pre-push` and `pre-commit` hook wrappers. When the
  environment names an egress hook, in the variable `RAILFORM_EGRESS_HOOK` (set and not empty) or
  else in the git configuration key `railform.egressHook`, the `pre-push` wrapper saves git's
  input to a temporary file and runs `uv run --no-project python <hook> pre-push <remote name>
  <remote URL>` with it before pre-commit's stage, which then reads the same input; a hook that
  exits non-zero refuses the push with its own status, and a hook path that is not a file refuses
  it with exit 2. The `pre-commit` wrapper runs `uv run --no-project python <hook> pre-commit`
  and ignores its exit status, so a commit is never refused by it; a hook path that is not a file
  is reported in one line and the commit goes on. With neither the variable nor the key set, the
  wrappers behave as before, and the `commit-msg` wrapper is unchanged. railform ships no egress
  hook. An adopter picks up the new wrapper text by running `railform adopt` at the new pin;
  `railform hooks-check` and `railform adopt --check` report the old text until then.
- The egress mode of `railform private-refs`: with `--names-file PATH`, the verb looks only for
  the terms of that file, only in the input given with `--commits FILE` (the commits listed, one
  id per line: the lines each adds, a merge's own resolution included, the paths it adds or
  renames, an empty file included, its author, committer and message), `--staged` (the lines the
  index adds against `HEAD`, labelled `path:line`) or `--text FILE`, which combine. It reads no
  frame, so a `railform.toml` that does not load changes nothing, no other tracked file and no
  names variable, and makes no home-path finding. A file of the input that is binary or not UTF-8
  is reported `unscannable`, which fails the run when no term is found; a missing or empty names
  file and an unknown commit exit 2. It is the check an environment's egress hook runs on what
  leaves the machine. Without `--names-file` the verb judges home-directory paths only.
- `hooks.large_file_kb` (default 500) in the frame: the limit of `check-added-large-files`, in
  KB. At 500, the hook's own limit, adopt writes the hygiene entry as before, with no `args`, so
  no owned region changes; any other value is written as `args: [--maxkb=<value>]` on that hook.
  A value above the preset's loosens the check (the new `LOOSENING` word `raised`), so
  `railform frame --check` fails it as `unlisted-departure` unless an `exceptions` row names
  `hooks.large_file_kb`; a lower value needs no row. The limit binds at commit time, on files
  staged as added in an armed clone; CI's replay of the hygiene hooks adds nothing to the index,
  so the hook cannot fail there. The adopting guide's paragraph on edits outside the marker lines
  now says what a top-level `exclude:` costs (the hygiene hooks lose the excluded paths at commit
  time and in CI's replay, the paths half of `railform private-refs` at commit time only), names
  the key as the way to raise the limit, and gives a hand-typed `--maxkb` with the frame at the
  default as its `drift` example.
- `railform pr-text` judges the form of a pull request body with two more findings, after
  `subject` and `attribution` in the rule order: `unclosed-fence` (the body ends inside a fenced
  code block that no block quote or list item holds, its block structure read as the CommonMark
  reference implementation reads it, so a fence line inside an HTML block or an indented code
  block does not count; the README lists the bodies markdown-it reads differently; the finding
  names the opening line) and `carriage-return` (the body holds a carriage return that no line
  feed follows, which splits a table row on GitHub). Each names its line, counted in line feeds.
  A CRLF line end passes, since GitHub's web editor submits bodies that way, and the title, which
  is one line, gets neither.
  `railform.commit_lane.verdict` takes the two sequences as the keyword arguments `fences` and
  `carriage_returns`; `commit-msg` and `commit-range` pass none. A body that passed before can now
  fail, so close every fence and write line feeds only.

### Changed

- Names are checked at egress, by an environment's egress hook calling the egress mode
  (`--names-file`), and no project gate checks them any more. Outside the egress mode
  `railform private-refs` judges home-directory paths only: it reads no names variable, its verdict
  `names-file-missing` is gone, and `--require-names` is an unknown argument (exit 2). The
  `railform-private-refs` hook and both CI steps keep their commands and so run the paths half only.
  `private_refs.names_file_env` and `private_refs.names_enabled` leave the frame: every verb that
  reads a frame accepts and ignores them and any `exceptions` row on them, in the working tree and
  at a merge base, and `railform frame --check` on the working tree reports each as `removed-key`.
  At re-pin an adopter deletes each of the two keys it sets and its `exceptions` row; the pull
  request that does so passes while its merge base still holds them.
- The adopter fixtures of `tests/fixtures/adopter_frames/` are true copies: a header of three
  lines (the repository, the full commit and the blob id of `<commit>:railform.toml`), then the
  adopter's `railform.toml` byte for byte, refreshed from each adopter's `origin/main`. The fathom
  fixture no longer carries a row the adopter's file lacked; fathom's own file holds it. A hermetic
  check hashes the bytes below the header against the header's blob id, and a network check,
  marked `slow`, fetches the commit from the adopter's repository and compares its blob; it fails
  offline and never skips, so `pytest -m "not slow"` stays the offline suite.
- What railform is expected to say about each fixture is recorded in
  `tests/fixtures/adopter_verdicts.toml`: `pass`, or the exact set of verdict codes, for
  `frame --check` and for the merge-base reading. A fixture that needs a change at a new release is
  recorded as an expected failure, never edited to pass, and a second breakage in the same step
  changes the set and fails the test.
- The repository variable `LINUX_RUNS_ON` routes an adopter's Linux jobs. Every Linux job of the
  reusable workflows `python-ci.yml` and `tag-watch.yml`, and the `gate` job adopt writes, runs
  on `${{ github.actor != 'dependabot[bot]' && github.event.pull_request.user.login !=
  'dependabot[bot]' && fromJSON(vars.LINUX_RUNS_ON || '"ubuntu-latest"') || 'ubuntu-latest' }}`;
  the `checks` matrix takes the same expression behind `startsWith(matrix.os, 'ubuntu')`, so its
  Windows legs run on their `matrix.os`. The variable is unset by default, and then every job
  runs on `ubuntu-latest` or its matrix value, as before. Set to a JSON array of runner labels,
  such as `["self-hosted","linux","example"]`, it sends the Linux jobs to a runner with those
  labels, except a run whose actor is Dependabot or a run on a pull request Dependabot opened,
  which stays on GitHub's runners. A job that reads the variable holds no `write` permission, no
  `id-token` and no `secrets.` reference. An adopter moving to this release runs `railform adopt`
  at the new pin, which rewrites the `gate` job's `runs-on` line in the owned region of its
  `ci.yml`; `railform adopt --check` reports that line as drift until then.
- Every `setup-uv` step of the reusable workflows sets `enable-cache: false`, the `checks` job's
  included, so no run restores a uv cache another run saved. An adopter's `checks` job no longer
  restores or saves a uv cache.
- The reusable workflows pin `astral-sh/setup-uv` at v10.3.3
  (`68559e99cc807c1eb7e9238fd43a15bba460eec2`), up from v10.3.0.

## [0.3.0] - 2026-10-25

### Added

- `tests/test_adopter_frames.py` and `tests/fixtures/adopter_frames/`: the `railform.toml` of the
  five public adopters (keel, convoy, fathom, mantis-research, craft-collection), each copied at
  its `origin/main` with a header naming the repository and commit. The test requires that
  `frame --check` passes each one and that each one read as a merge-base frame (`changelog-gate`,
  `version-sites --base`) is accepted by the schema, so renaming or retyping a frame key fails
  here before it stops an adopter's pull requests. No private adopter's frame is copied.
- `private_refs.names_enabled` (default `true`) in the frame. `false` turns the names half of
  `railform private-refs` off for a private repository whose tracked files carry the listed names
  by design, on machines where the variable is set: the names file is not read, `--require-names`
  is no failure, and the run prints a line saying the half is off. The home-path half stays on.
  The switch loosens a check, so `railform frame --check` fails it as `unlisted-departure` unless
  an `exceptions` row names `private_refs.names_enabled` with a reason.
- `NEUTRAL` in `railform.frame` names the keys whose departure loosens nothing, each with its
  reason (`ci.setup.fetch_depth`, `changelog.consumer_affecting`, `hooks.dir`, `python.newest`,
  `meta.parameter_keys`), and a test fails on any key of the default frame, a preset or the schema
  that is in none of `LOOSENING`, `NEUTRAL`, `meta.parameter_keys` or the guard lists, or in more
  than one. Before, nine keys were in none, four of them keys that loosen a check.
  A key that is in none anyway reads as loosening, so its departure needs a row.
- `railform private-refs --history` checks every commit message reachable from `HEAD` and every
  line any of those commits added, so a private name or home path that one commit added and a
  later one removed, or that only a commit message carries, now fails. A finding names the commit
  by its first 12 characters and the line, never the term. It adds to the scope the other
  arguments choose (`PATH`, `--diff`, else the tracked files) and does not replace it, since the
  patches of the history show no line for a `-diff` or binary file, a merge commit's conflict
  resolution or an uncommitted change.

### Changed

- `railform private-refs --diff` reads the `private_refs` settings (the switch, the variable name
  and the placeholders) from the `railform.toml` committed at the merge base of the range, and the
  working tree's when that commit has none. A pull request that adds the switch, or a placeholder
  for the user segment of a path it also adds, used to be judged by its own frame and pass; it is
  now judged by the frame it started from.
- **Breaking for a repository that adds `private_refs.placeholders`.** An element a repository
  adds to that guard list is a user name the private-reference scan lets through in a home path,
  so it now loosens a check: `frame --check` fails with `unlisted-departure` unless an
  `exceptions` row names `private_refs.placeholders` with a reason. The row may give `value`, the
  elements it adds, which must then be exactly those (`bad-exception` otherwise); a row that has a
  `drop` and no `value` does not cover an addition, and one that drops and adds gives both.
  Before, the addition passed with no row. Of the five public adopters, fathom's
  `railform.toml` is the only one affected (it adds four names); its next re-pin adds the row.
  Adding to `session_loaded` still needs no row, and an element the default already has is not an
  addition.
- `ci.ruff_version`, `hooks.pre_commit_version`, `python.sync_args` and `ci.setup.extra_installs`
  now loosen a check, so a departure of one needs an `exceptions` row: the first two when the
  preset sets a value (only `plugin-marketplace` does) and the repository changes it, the other
  two when the repository adds an element. Before, `frame --check` passed all four with no row.
  craft-collection's `ci.ruff_version` row already covers its departure.
- `railform private-refs` now checks files outside a git repository: with `PATH` files, `--text
  FILE` or `--event`, it runs under the default frame, so
  `RAILFORM_PRIVATE_NAMES=names.txt railform private-refs --require-names --text report.md` works
  on a report in a plain directory. Before, it exited 2 with `not inside a git repository`; that
  still holds for the tracked files, `--diff`, `--history` and a directory given as a `PATH`.
  Only "there is no repository" takes this path: a repository that git refuses to read (dubious
  ownership, the inside of `.git`) exits 2 with git's own message, in every verb that finds the
  repository, instead of `not inside a git repository`.
- `docs/adopting.md` closes the gaps the first adoptions and the 0.2.0 release met. Step 4 lists
  every check the jobs of `python-ci.yml` run (`frame --github-output` only writes the job
  outputs), so `changelog-gate`, `version-sites` and `version-sites --base` are no longer missing
  from the checks run before opening a pull request, and shows `pr-text --event` and `private-refs --event` with a stand-in
  payload. The guide now says that `railform session-paths` is run by hand (CI does not run it),
  that a `Changelog: none (<reason>)` trailer declares its own commit only and that a plugin's
  README is charged to that plugin's changelog, that edits outside the marker lines (a hygiene
  `exclude:` for a file over the size limit) are the repository's while an edit inside them is
  `drift`, what the HTTP 403 of the rulesets and branch protection reads looks like on a free-plan
  private repository, that a release tag goes on the merge commit of the release pull request,
  that a body edit starts a new run so the old red check-run can be ignored, and that jobs failing
  in under three seconds with no log call for a look at the Actions billing first.
- `tests/test_adopting_guide.py` fails on more: `~~~` fences, spans that start with a verb and no
  `railform` (`adopt --check`), `railform <verb> --flag` in plain prose, and flag combinations the
  command rejects (`adopt --pin <sha> --check`, `frame --check --json`, `version-sites --base`
  with `--bump`), the run-level ones from a table that a test runs through the command. It also
  fails when step 4 leaves out a `railform` command that the workflow runs.

### Fixed

- `railform private-refs` fails with `names-file-missing` when the names variable is set to a path
  that is not a file, without `--require-names`; before, a stale path turned the names half off
  and the run passed. A variable that is unset or empty is still silent, and a names file that
  exists but cannot be read is a usage error (exit 2). A test pins that the
  `railform-private-refs` hook passes no `--require-names`, and that a names file with CRLF line
  ends finds a term in lower, mixed and upper case.
- `python.type_check` is the paths `ty check` runs over: an array of strings, or a string of
  shell words that is split into one argument per word. At 0.2.0 `["acme_tool", "tool.py"]`
  was `wrong-type`, and `"acme_tool tool.py"` became one quoted argument, so the
  pipeline ran `ty check 'acme_tool tool.py'` on a path that does not exist. A string and
  an array that name the same paths are one value (`["src"]` is not a departure from `"src"`).
- `railform frame --check` fails a `python.type_check` entry, or a `python.package`, that
  `railform.toml` sets and that is neither `.` nor a path in the tree, as the new verdict code
  `missing-path` (after `wrong-type`, before `bad-exception`): it was a failed `ty` step late in
  CI. The preset's own `src` is not looked for.
- A `python-package` repository with `project.layout = "flat"` and a `python.package` and no
  `python.type_check` type-checks its package (`ty check acme_tool`); it was `ty check src`,
  and changing it needed an `exceptions` row for a path no row could justify. A `type_check` of
  its own still departs and needs the row. A flat-layout repository whose `python.type_check` row
  only restated its package must drop both the `type_check` and the row, or `frame --check` fails
  `bad-exception`; a row is still needed when `type_check` adds a path, such as a script.
- The default stamp arm of `commit.attribution_patterns` is anchored at the start of the line.
  Before, `Generated with` matched anywhere, so prose that described the rule next to a product
  name (a pull request body saying the check rejects a line that says Generated with Claude Code)
  failed `pr-text`. Now the line must open with the stamp, after only non-word characters (an
  emoji, `>`, `-`, `*`, bold markers), a list number or a word and a colon such as a
  `type(scope): ` prefix. A stamp pasted mid-sentence or inside an HTML tag passes; the Claude Code stamp line, `Generated with Claude` and every
  trailer case still fail.
- `railform adopt` replaces every hook file of the previous hooks directory with a stub. A file
  tracked as `100644` there (an old hook that lost its mode, as in mantis-research and fathom) was
  reported and left, so a clone armed to that directory ran the old hook and never saw the stub;
  it is now replaced, tracked as `100755`, and the finding line names the mode it replaced. A
  file with unstaged changes, another tracked mode or no tracking is still reported and left.
- The stub's message gives the one-shot form, `git -c core.hooksPath=<hooks.dir> <command>`, which
  runs a single git command with the hooks without arming the clone.
- `railform adopt` writes a marked region in `.gitattributes`, `<hooks.dir>/** text eol=lf` and
  the stub directory when it writes stubs, after every other line. With `core.autocrlf=true` and
  `* text=auto` (fathom, craft-collection) the wrappers and stubs were checked out as CRLF, and a
  new worktree showed them as modified though the index held LF. `railform adopt --check` fails
  with `drift` when the file or the region is missing or its first line is not the `hooks.dir`
  line. A repository that adopted earlier runs `railform adopt` and commits `.gitattributes`.
- `docs/adopting.md` says that adopt overwrites a file already in `hooks.dir` under a wrapper's
  name, lists `.gitattributes` among the files adopt writes, and gives the one-shot form in step 7.
- `changelog-gate` counts `(consumer-affecting)` only on an added entry (an added `- ` line, or an
  indented line continuing an entry) under `## [Unreleased]` or the newest `## [X.Y.Z]` heading of a
  record file. Before, the text anywhere in a record's added lines silenced the rule, so a sentence
  of prose, a heading or a note in an older release's section passed a range that changed a
  contract surface under `changelog.consumer_affecting = "error"`. The advisory mode prints the
  same finding as a `::warning::` line. A range whose entry carries the marker in the usual place
  passes as before.
- `railform release-check` now names the fix when a `release.tag_prefix` row without its own `since`
  inherits a `release.since` that is not a tag of that row: it says to set `since` on the row (the
  floor `railform adopt` seeds is a tag of the root row, the one with an empty prefix and `v` by
  default, so a per-plugin row added after adoption hit this); for the root row it says to correct
  `release.since` itself, and for a row's own wrong `since` to set it to a tag of the row. The exit
  code (2) and the rule are unchanged.
- The test suite no longer depends on the runner's global git configuration. git reads a global
  ignore file at `$XDG_CONFIG_HOME/git/ignore` (`~/.config/git/ignore` when that is unset), which
  `GIT_CONFIG_GLOBAL` does not replace, so a runner that ignored `/.mcp.json` there failed
  `test_every_default_glob_guards_its_path`. `tests/conftest.py` now runs every test with `HOME`,
  `USERPROFILE`, `XDG_CONFIG_HOME`, `PRE_COMMIT_HOME` and the uv tool directories in temporary
  directories, and `tests/test_suite_isolation.py` runs that test in a pytest subprocess whose
  outer environment carries the ignore file. The tests that read the clone's tracked files through
  git skip with a reason in a copy of the tree without `.git`.
- `CONTRIBUTING.md` states the 4 GB memory floor of the test command.

## [0.2.0] - 2026-10-24

### Added

- `docs/adopting.md`, an ordered guide to adopting a repository: the inventory, `railform adopt
  --pin`, departures as `exceptions` rows, the frame and adoption checks, pull request workflows
  beside `ci.yml`, `railform arm`, the `gate` ruleset, type detection, a python-package example
  and the move to a newer pin. `tests/test_adopting_guide.py` fails when the guide names a verb or
  a flag the command does not have.
- `railform private-refs --event PATH` adds the title and body of the pull request in a GitHub
  event payload to the scan, reported as `pull request title` and `pull request body`. The
  `commit-lane` job of the reusable workflow runs
  `private-refs --diff "origin/${BASE_REF}...HEAD" --event "$GITHUB_EVENT_PATH"`, so a home path
  (or, with a names file, a private name) in a commit message or in the pull request's text now
  fails CI; before, the `checks` job scanned the tracked files only and `pr-text` checked
  attribution only. A Dependabot pull request whose body quotes upstream release notes can fail
  with `home-path` for a path it did not write: edit the body to drop the path, or add that user
  segment to `private_refs.placeholders`.
- `railform version-sites --base REF` reads `version.sites` and `release.tag_prefix` from the
  `railform.toml` committed at the merge base of REF and HEAD (the working tree's when that commit
  has none) and names the frame it read; it does not combine with `--bump`. The `changelog` job
  of the reusable workflow runs `version-sites --base "origin/${BASE_REF}"` on pull requests, so
  a pull request can no longer drop the version site that disagrees from its own frame.
- `changelog.unwatched`, a list of path prefixes that no changelog record is charged for, by
  default `["uv.lock", ".github/"]` in every type. The `python-scripts` and `plugin-marketplace`
  presets watch every path, so a Dependabot pull request that moved only `uv.lock` or a workflow
  failed `changelog-gate` as unrecorded, and it cannot add a trailer. A records row whose prefix
  is at least as long as an entry watches the path again; the list is not a parameter key, so
  a list with an entry the preset lacks needs an `exceptions` row. A repository whose only
  tracked paths are the record files, the lock and the workflows fails `watches-nothing`.
- An `exceptions` row may leave a default element out of a guard list: a row for
  `session_loaded` or `private_refs.placeholders` names the elements in `drop`, with a reason,
  and gives no `value`. A row whose `drop` is empty or names an element the default lacks, and a
  second row for the same list, is `bad-exception` and drops nothing. A repository can now
  tighten the placeholder floor (`user`, `default`, `public`, `shared` and the rest).
  `railform session-paths` fails the pull request that adds a `session_loaded` drop with
  `guard-narrowed`, so the change is seen; once the drop is in the frame at `--frame-from`, the
  glob no longer guards. Before, a guard list could not shrink at all.
- `release.pr_branch_prefix` (default `release/`) and `release.pr_title_pattern` (default
  `^release(\([^)]*\))?!?: `, matched at the start of the title) set the release pull request
  convention that `railform release-check` looks for; they were fixed in the code. An empty one
  identifies nothing by its side, and the `no-release-pr` finding names the convention it used.
  Changing either needs an `exceptions` row: a broader convention weakens `no-release-pr` and
  `tag-placement`.
- The README opens with the five steps of an adoption, each linked to its section of
  `docs/adopting.md`.

### Changed

- `exceptions` rows match their departure by key, and only a departure that loosens a check
  needs one. A row is a `key` and a `reason`; `value` is optional and, when given, must equal the
  departed value, so every row written before still passes and a long `python.test_command` is
  written once. The departures that need a row (`LOOSENING` in `src/railform/frame.py`, a table
  in the README's section on the frame): a changed `python.test_command`, `python.type_check`,
  `branch.pattern`, `hooks.wrapper`, `changelog.trailer` (a template of `<reason>` alone
  declares every commit), `release.pr_branch_prefix`, `release.pr_title_pattern` or
  `private_refs.names_file_env`; `changelog.enabled` or `release.enabled` off;
  `ci.self_hosted` on; an element added to `ci.extra_workflows`, `changelog.unwatched`,
  `branch.allow`, `release.metadata_paths` or `commit.types`; an element left out of `ci.os`,
  `commit.attribution_patterns`, `hooks.names` or `python.lint_paths`. Every other departure,
  such as `ci.setup.fetch_depth`, a longer `ci.os`, an empty `changelog.unwatched` or
  `changelog.consumer_affecting = "error"`, needs none, and a row may still name it. A row for a
  key that does not depart, and a row with no key, stay `bad-exception`.
- The README documents a limit of `railform release-check`: one pull request identifies one
  version per line, the first of its branch or title, so a pull request that releases two lines
  fails `no-release-pr` for the second line's tag.
- `railform changelog-gate` reads its frame from the `railform.toml` committed at the merge base
  of the range, and from the working tree only when the merge base has none (the adoption pull
  request). A pull request that edits `changelog.records`, `version.sites`,
  `release.tag_prefix`, `changelog.enabled` or another key is judged by the frame it replaces, and
  its frame holds from the next pull request on; an edit the old frame would fail, such as
  moving a version site to another file, lands in three pull requests (README, "The changelog
  gate", and `docs/adopting.md`, "Changing the frame after adoption"). The gate now resolves the range before it reads `changelog.enabled`, and a
  finding line names the frame read. A `railform.toml` at the merge base that breaks the schema
  exits 2.
- A `changelog.records` watch that covers no tracked path at HEAD fails the changelog gate with
  `watches-nothing`, instead of printing `::warning::changelog.records: watches no tracked path`
  and passing. The watch judged is the frame at HEAD, so the pull request that mends an empty
  watch passes.
- The reusable workflows pin `astral-sh/setup-uv` at v10.3.0 (`1c37ad07a6a961277cf70c0d37d6f313000f5884`), up from v10.2.0.
- `railform adopt` writes the tag-watch caller only while `release.enabled` is true: with the
  release check off it writes none, and `--check` does not ask for one (a missing caller is
  `drift` again once the check is on). A caller that exists is kept at the pin and judged either
  way. On the first run it also seeds `release.since` in the new `railform.toml` with the tag
  just past the newest `v` tag of the repository (`v0.4.3` when the newest is `v0.4.2`), since
  the release check judges its floor tag itself; before, an adopter with older tags got a red
  daily run of the tag watch until it set `since` by hand. A repository with no `v` tag gets no
  `release` table.
- `railform version-sites` accepts two states between releases. An authored site (the newest
  changelog heading) that reads `X.Y.Z` or a lower release passes beside a writable site that
  reads `X.Y.Z.devN`, and takes no part in the count; an authored site whose file holds only
  `## [Unreleased]` is skipped with a finding instead of failing `unreadable`. Writable sites
  still have to agree, dev versions included.
- The default `commit.attribution_patterns` name each product as a whole word and cover more of
  them: the stamp arm now catches "Generated with ChatGPT" and "Generated with GitHub Copilot",
  and neither arm refuses an ordinary line that names `CLAUDE.md` (or an address such as
  `bob@gptools.example`).

## [0.1.0] - 2026-10-11

The first release of railform: the shared CI workflow, the commit hooks and the repository checks
of the development-rails spec, referenced at a pinned commit. It has thirteen verbs: `frame`,
`private-refs`, `commit-msg`, `commit-range`, `pr-text`, `hooks-check`, `arm`, `session-paths`,
`adopt`, `branch-name`, `changelog-gate`, `version-sites` and `release-check`.

keel and craft-collection move to this pin with `railform adopt --pin <release SHA>`; convoy and
mantis-research adopt railform for the first time at it.

### Added

- `railform version-sites [--bump X.Y.Z [--prefix PREFIX]]` (development-rails spec, §15), the
  version-site registry ported from keel's `VERSION_SITES` and `scripts/bump_version.py`. The
  sites are `version.sites` rows of `{ path, pattern, authored }`, grouped into release lines by
  `release.tag_prefix`; within a line the sites must agree on the version most of them read, and
  every disagreeing or unreadable site is named in one run (`mismatch`, `unreadable`). `--bump`
  writes the version to the non-authored sites of one line, byte for byte except the span of the
  pattern's first group, and then runs the check; an authored site (the newest changelog heading) is checked and never
  rewritten. The reusable workflow runs it in the `checks` job on every leg. The module also holds
  the reading of release lines and version sites that the changelog gate and the release check
  share.
- railform declares its own `version.sites` in `railform.toml`: the version in `pyproject.toml`
  and the newest `## [X.Y.Z]` heading of this changelog (authored), so `railform version-sites`
  judges its releases.
- The verb table of the command names `changelog-gate`, `version-sites` and `release-check`; a
  name without a module exits 2 with `not-implemented`.
- The `changelog-gate` verb (development-rails spec, §14), ported from the stack-radar engine's
  changelog gate with its tests: `railform changelog-gate BASE...HEAD` fails a commit that
  changes a path a `changelog.records` row watches when the range records nothing in that row's
  file and the commit carries no `changelog.trailer` declaration (`unrecorded`); a merge is
  charged with its resolution only. An added `## [X.Y.Z]` heading must match the version of
  record, read through `version.sites`, and move it forward (`release-heading`). A contract
  surface changed without `(consumer-affecting)` in a record is a `::warning::` by default and
  fails with `changelog.consumer_affecting = "error"` (`consumer-affecting`). An edited released
  heading (a new date, a trailing space, a CRLF conversion) is not a cut, versions read ASCII
  digits only, and a records watch that covers no tracked path prints a `::warning::`. The gate
  reads release lines and version sites through `railform.version_sites`, so the version-site
  check's configuration errors (a duplicated prefix, a site path that is empty, absolute, holds
  `..` or a backslash, a pattern with no group, a site no tag row covers) exit 2 here too.
- `railform release-check` (development-rails spec, §16): every release tag from its row's floor
  on is annotated (`lightweight-tag`, ported from keel's release-flow test), sits on the merge
  commit of the pull request that released it, found by a `release/` head branch or a `release`
  title carrying the version and the line's name (`no-release-pr`, `tag-placement`), and its
  `release:` commits change only release metadata (`release-commit`). The pull requests come from
  the GitHub API, or from the file `$RAILFORM_PULLS_FILE` names, with no network. An API that
  cannot be read exits 2 with the new code `api-error`. It reads release lines and version sites
  through `version-sites`' reading, so it exits 2 with `usage` on the same site configuration
  errors, and on a floor that is not a tag of its row.
- The reusable `.github/workflows/tag-watch.yml`, which runs `release-check` from the commit its
  required input `railform-sha` names, and its caller `railform-tag-watch.yml`, which
  `railform adopt` writes in every adopter: on every tag push, daily and on demand. railform
  runs its own caller by local path.
- An optional `since` on `release.tag_prefix` rows: the row's own floor, a tag name of that row,
  in place of `release.since`. The effective frame fills in `""` on a row that omits it.
- The pilots' folds (development-rails spec, §13). Each of the three pilots, one per project
  type, needed a railform change; each change listed here, under Changed and under Fixed has a
  test that fails without it.
- `railform frame --github-output` writes `hooks_python`, the newest of `python.versions`, and
  the `hooks` job of the reusable workflow runs the hygiene replay's pre-commit on it, so an
  adopter's `default_language_version` naming that Python resolves.
- `**/output-styles/**` in the default `session_loaded` globs: a plugin's output styles are
  loaded by a session.
- `railform adopt` and `adopt --check` report a `paths`, `paths-ignore`, `branches` or
  `branches-ignore` filter on the `pull_request` trigger in a finding line: a pull request the
  filter leaves out reports no `gate`.
- Tests: the pipeline lines share one bash shell (an export on one line holds on the next); every
  hook adopt writes runs at a declared stage; every `uv run` railform ships is frozen; the model
  evaluates a `uses:` step's `with:`; armed fixture clones accept a commit message quoting a
  conflict marker and a `git commit --fixup`, and commit through an interpreter-launch wrapper.
- Repository and package skeleton: `pyproject.toml` (built with `uv_build`, Python 3.11 or
  newer, PyYAML as the only runtime dependency), the committed `uv.lock`, and the `railform`
  package with its console script and `python -m railform`.
- The command-line entry point: `railform --version`, verb lookup by module name, the verdict
  line `railform-verdict: <verb> <pass|fail> <code>` on every exit path, the exit codes 0, 1 and
  2, and the `$RAILFORM_LEDGER` append. The ten verbs of the first wave exit 2 with
  `not-implemented` until their modules land; an unknown verb exits 2 with `usage`; an exception a
  verb does not handle is caught by the entry point, which prints the traceback on standard error,
  the verdict line `fail internal-error` and exits 2.
- Tests: the version, the verdict line of every verb, the ledger, no model SDK or model API key
  variable under `src/`, no install of railform by name, and the shape of the CI workflow.
- CI on Ubuntu and Windows with Python 3.11 and 3.14 (lock check, sync, format, lint, `ty`,
  pytest), a zizmor audit job, and Dependabot for GitHub Actions.
- `README.md`, `CONTRIBUTING.md` and this changelog.
- `.gitattributes` with `* text=auto eol=lf`, so wrappers and the files `railform adopt` owns keep
  LF line endings on every system.
- The frame: `src/railform/default_frame.toml` with every key of the development-rails spec,
  §2, plus `ci.extra_workflows`, `python.newest`, `hooks.pre_commit_version` and
  `meta.parameter_keys`, and the three presets `python-package`, `python-scripts` and
  `plugin-marketplace`. `commit.attribution_patterns` is keel's no-ai-attribution set at
  `c3313fd`, with keel's test cases ported over the frame value. `branch.pattern` is provisional
  until the branch rail measures it.
- The `frame` verb: `railform frame` prints the effective frame as TOML, `--json` as JSON,
  `--check` validates `railform.toml` (`unknown-key`, `wrong-type`, `bad-exception`,
  `unlisted-departure`), and `--github-output` appends the frame values to `$GITHUB_OUTPUT`.
- Frame shapes that later checks read: `changelog.records` and `release.tag_prefix` are arrays of
  `{prefix, file}` and `{prefix, tag}` rows (the longest prefix wins, and a repository's array
  replaces the default whole); `version.sites` rows are `{path, pattern, authored}`, `authored`
  defaulting to false; `release.metadata_paths` holds globs, to which the release check adds the
  record files and version-site paths. `hooks.pre_commit_version` is set only in the
  `plugin-marketplace` preset, whose test command pins the pytest railform locks. Two exceptions
  rows that cover the same departure fail `bad-exception`.
- The `hooks-check` and `arm` verbs and the wrapper template they share (`railform.wrapper`).
  `hooks-check` fails a hook wrapper that is missing (`missing`), not tracked as `100755`
  (`mode`) or not the rendered wrapper once CRLF is read as LF (`content`); `--armed` also fails
  unless `core.hooksPath` equals `hooks.dir` (`not-armed`). `arm` sets `core.hooksPath` in the
  local configuration. The hook directory, hook names and wrapper command come from the frame.
  A wrapper that pins a requirement to no version, such as `pre-commit== hook-impl`, is refused
  as a configuration error (exit 2). Ported from the commit-lane tests of the stack-radar engine;
  the stage, dev-group and frozen-`uv run` rules of that source are not ported yet.
  `hooks.dir` is read as a normalised path (`./.githooks`, `.githooks/` and a backslash path name
  the same directory), and `railform.wrapper` is the one module a caller needs: it renders the
  wrapper and validates `hooks.dir`.
- The commit lane: `railform commit-msg FILE`, `railform commit-range BASE...HEAD` and
  `railform pr-text [--event PATH]`, ported from keel's no-attribution hook and from
  mantis-research's commit-message script, with their tests. The subject follows
  `type(scope)!: description` with the frame's `commit.types`, and a commit with more than one
  parent is exempt; every message, merges and a pull request's title and body included, is
  checked against `commit.attribution_patterns`. Git comment lines and the scissors line are
  ignored by `commit-msg`; a `null` or absent pull request body is empty text.
- A `commit-lane` job in railform's own CI that runs `commit-range` and `pr-text` on pull
  requests, which now also trigger on `edited`.
- `commit-msg` reads git's comment character from `core.commentChar` (falling back to `#`, and
  reading `auto` as `#`); `commit-range` asks `git log` for no signatures, so `log.showSignature`
  cannot put gpg text in the hash field; an empty `commit.types` is a configuration error (exit 2).
- On an `edited` pull request event only the `commit-lane` job runs; `checks` and `audit` skip.
- The `session-paths` verb (the D1 guard): `railform session-paths --diff BASE...HEAD
  --frame-from REF [--glob PATTERN ...]` fails with `session-loaded` when the change, read with
  `git diff --no-renames`, touches a path matching a `session_loaded` glob of the frame at
  `REF` (the default frame if `REF` has no `railform.toml`), so a rename out of a loaded path
  still counts and the change cannot narrow its own guard. `--glob` adds a pattern, such as a
  series brief's, and never removes one. It also fails with `guard-narrowed` when the
  `railform.toml` at HEAD removes or excepts a glob that the frame at `REF` had.
  Names compare case-insensitively, and a malformed glob (an empty segment, a `.` or `..`
  segment, a leading or trailing `/`, or a backslash) is a configuration error, exit 2.
- The `private-refs` verb (`src/railform/private_refs.py`): a paths half that fails a
  home-directory path of any of six shapes (`X:\Users\<name>\`, `X:/Users/<name>/`, the
  JSON-escaped form, `X--Users-<name>-`, `/Users/<name>/`, `/home/<name>/`) unless the user segment
  is in `private_refs.placeholders` or plainly a placeholder, and a names half that reads a private
  list only from the file `private_refs.names_file_env` names, matches whole tokens, and is silent
  without the file (`--require-names` fails it with `names-file-missing`). Scope: the given paths,
  else `--diff` (changed files at the tip and the range's commit messages), else every tracked
  file; `--text` adds files. Findings never print a matched name or the user segment of a home path.
- A `private-refs` step in the `checks` job of CI, right after the sync so a failing test never
  hides a leak.
- `private-refs` details settled on review: a segment ends at a separator, whitespace, a quote or
  the end of the line (`cd C:\Users\<name>` and `HOME=/home/<name>` are caught); `/home/` is read
  only where it is not preceded by a word character, `.` or `-`; `--text` takes one file per flag
  and repeats; a usage error redacts a given path like a finding does.
- `private-refs`: a segment also ends at a backtick and at any of `<>(){}[],;:|`, and a trailing
  full stop is dropped before the placeholder comparison, so `C:\Users\<name>>`, `/home/<name><br>`
  and `<code>/home/<name></code>` are caught while `/home/me,` and `(e.g. /home/user)` pass.
- The default `private_refs.placeholders` gains the system folders `public`, `default`, `shared`
  and `runneradmin`, which are not people. This extends the spec's six names.
- The `adopt` verb and its templates in `src/railform/templates/`. `railform adopt [--type T]
  [--pin SHA]` writes, between marker lines, the `railform` and `gate` jobs of `ci.yml` (the call
  to the reusable workflow at the pin with the pin as the input `railform-sha`, and the required
  status that needs every other job), the `pull_request` trigger types, the railform and hygiene
  entries of `.pre-commit-config.yaml` (pre-commit-hooks v5.0.0 at its commit), and the Dependabot
  ignore entry for railform; it writes the hook wrappers as `100755` in the git index, a stub in
  the previous hooks directory, the tag-watch caller once the package carries its template, and
  the first `railform.toml`. Everything outside the owned parts is kept byte for byte, and a
  second run changes nothing. `--pin` moves every reference at once. `--check` fails with
  `drift`, `pin-mismatch` or `extra-pr-workflow`, and skips the pin comparisons in a
  self-hosted repository (`ci.self_hosted`).
- Migration fixtures for the three project types, built at test time, and tests that adopt keeps
  their extras and that each type's pipeline steps pass in the adopted fixture. The pipeline
  tests carry the new `slow` marker (they need the network or a warm uv cache) and run by
  default.
- The frame key `ci.self_hosted`, a preset-governed boolean, false by default. Only with it true
  does adopt write the `railform` job as a call by local path; without it such a call is
  `drift`.
- From PR07's review, `railform adopt` now:
  - confirms that the `ci.yml` region holds the jobs `railform` and `gate` themselves;
  - reports a missing pin site as `drift`;
  - counts `pull_request_target` and unparseable workflow files as extra;
  - picks the previous hooks directory only from `100755` entries outside `hooks.dir` and the
    `session_loaded` globs, and never overwrites a tracked file there that is not `100755`;
  - refuses a target behind a symlink or junction, and a `hooks.dir` inside `.git`, before any
    write;
  - stages the wrappers as their exact bytes;
  - gives the `gate` step `shell: bash` and an `always() &&` condition.
- The test harness removes git's repository-locating variables and isolates the global and
  system configuration for every test, so a `GIT_DIR` inherited from a hook can no longer make
  `git init` mark another repository bare.
- From the second review of PR07, `railform adopt` now:
  - confirms the pre-commit region holds exactly the railform and hygiene items of `repos:`, and
    the Dependabot entry is an element of the github-actions `ignore:` list;
  - reports a job outside the region whose id or `name:` casefolds to `railform` or `gate`;
  - judges wrappers by their index entry, so a wrapper committed with CRLF is `drift`;
  - compares hooks directories case-insensitively, and never overwrites an untracked file in the
    previous hooks directory;
  - refuses to rewrite an `on:` block that holds comments;
  - reads `.git.` and `.git ` as `.git`.
- The test harness takes its variable list from `git rev-parse --local-env-vars` (so
  `GIT_CONFIG`, `GIT_CONFIG_PARAMETERS` and `GIT_CONFIG_COUNT` are included), and also removes
  `GIT_CONFIG_KEY_*` and `GIT_CONFIG_VALUE_*`. The test that shows the bare-repository hazard
  skips where the git in use does not reproduce it.
- From the third review of PR07, `railform adopt` now:
  - refuses a repeated key at the top level of an owned file, in `jobs:` and in a Dependabot
    update (`drift` under `--check`), since YAML keeps the last one;
  - places and confirms the Dependabot entry in the github-actions update whose `directory` is
    `/` (or whose `directories` holds `/`);
  - compares directories as Windows reads them, and lets the filesystem decide when both exist;
  - takes a `core.hooksPath` under `hooks.dir` as the previous hooks directory;
  - reports every candidate it passes over.
- From the fourth review of PR07, `railform adopt` refuses a top-level `files:` or `exclude:` in
  `.pre-commit-config.yaml` that drops `.git/COMMIT_EDITMSG` or a hook wrapper (`drift` under
  `--check`), since pre-commit applies it to every hook, the railform ones included.
- The pre-commit hook manifest, `.pre-commit-hooks.yaml`: `railform-commit-msg` (`commit-msg`),
  `railform-branch-name` (`pre-push`, `always_run: true`, `pass_filenames: false`),
  `railform-hooks-check` (`pre-commit`, `always_run: true`, `pass_filenames: false`, so a
  commit that only deletes a wrapper is still checked) and `railform-private-refs`
  (`pre-commit`, on the staged files), each `language: python` with `entry: railform <verb>`.
  The `repo: local` entry `railform adopt` writes in a self-hosted repository runs
  `railform-hooks-check` with `always_run: true` too. `pre-commit` joins the dev dependency
  group.
- The `branch-name` verb (the branch rail): `railform branch-name [-- NAME]` judges the given
  name, else `$PRE_COMMIT_REMOTE_BRANCH` without `refs/heads/` (the name on the remote), else the
  current branch, and fails with `branch` unless the name matches a `branch.allow` glob or the
  whole of `branch.pattern`. An empty name fails; a detached HEAD and a pushed ref that is not a
  branch pass and say so.
- Tests that run the manifest's hooks through real `git commit` and `git push` in armed clones
  of the three migration fixtures, with the hooks installed by pre-commit from the code under
  test. They need the network in every session and take about five and a half minutes on
  Windows; offline, run `pytest -m "not slow"`.
- The reusable CI workflow, `.github/workflows/python-ci.yml` (development-rails spec, §9): it
  runs on `workflow_call` with the required input `railform-sha`, installs every railform
  command from that commit with `uvx --from git+https://github.com/grimaldost/railform@<sha>`
  (the commit passed through `env:` and checked to be 40-hex first), and runs the jobs `frame`
  (`frame --check`, then `frame --github-output`), `checks` (`private-refs`, then the type's
  pipeline on every leg of `ci.os` by `python.versions`), `commit-lane` (`commit-range`,
  `pr-text` and `branch-name` on the head branch, through `HEAD_REF` in `env:`, on pull requests
  only), `changelog` (a placeholder, skipped until the changelog gate), `hooks`
  (`hooks-check`, `adopt --check`, and the hygiene hooks over a pull request's changed files)
  and `audit` (zizmor 1.30.0). Every action is pinned by SHA, every setup-uv step pins uv
  0.12.19, the token is read-only, and the jobs that read history check out all of it.
- `railform frame --github-output` also writes `pipeline`: the type's pipeline, one bash command
  per line, built from the frame's typed parameters (`railform.frame.pipeline`), which the
  `checks` job runs in order. A step that cannot be written (ruff at no version, or extra
  installs in a `plugin-marketplace` repository) exits 2.
- railform adopts itself: `railform.toml` (`python-package`, with `ci.self_hosted = true` and
  its exceptions row), a `.pre-commit-config.yaml` whose railform entry is `repo: local`, the
  hook wrappers in `.githooks/`, and the Dependabot ignore entry, all written by
  `railform adopt`.
- Tests: the stack-radar engine's workflow test, ported to `python-ci.yml` (SHA pins, one uv
  pin, no write permission) with the frame-driven pipeline, the required input and the
  `branch-name` step added; a local model of a GitHub Actions run (`tests/workflow_model.py`)
  that runs the caller and the reusable workflow through their own text with railform as the
  code under test; and the red proofs through a fixture caller: a failing test step, a
  `python.test_command` of `true` with no exceptions row and a pull request from `foo` each turn
  `gate` red, and a push run with `commit-lane` and `changelog` skipped turns it green.

### Changed

- Every `uvx` step of `python-ci.yml` and `tag-watch.yml` (the railform verbs, zizmor and the
  pre-commit replay) resolves its dependencies as of one date: the workflow-level
  `RAILFORM_EXCLUDE_NEWER`, first value `2026-10-11T00:00:00Z`, is mapped into each of those steps
  as uv's `UV_EXCLUDE_NEWER`, so a dependency published later cannot reach a run of a given
  railform commit. The environments pre-commit builds for the hygiene hooks are installed by pip,
  which does not read the date, so they stay pinned only by the hook repository's frozen rev. The
  `checks` job's pipeline step never sees the date, and no `run:` text changes. Each release moves
  the date in a commit of its pull request that is not the `release:` commit, and a change between
  releases that pins a tool or raises a dependency floor to a newer release moves it too.
- The `changelog` job of the reusable workflow runs `railform changelog-gate` on pull requests
  instead of being skipped on every event.
- The `python-package` preset's `changelog.records` watches `src/` only, so a change that moves
  only the lock or a workflow, such as a Dependabot pull request, is not charged.
- `railform adopt` writes the tag-watch caller from its template, also in a self-hosted
  repository. When it exists, adopt writes both of its pin sites (the whole `uses:` value and the
  `railform-sha` value) with the current mode's values and keeps the rest, so a switch between
  pinned and self-hosted needs only another adopt. `railform adopt --check` compares the whole file with the template rendered at
  its own `uses:` commit: any other difference is `drift`, a pin site that differs
  `pin-mismatch`.
- The guard lists `session_loaded` and `private_refs.placeholders` are joined to the default
  (default first, each element once) instead of replacing it: a repository lists only what it
  adds, never drops a default element, and its list no longer goes stale when a pin adds one.
  They never depart, so an `exceptions` row for them matches nothing, and a `railform.toml` that
  leaves out a default glob no longer narrows the D1 guard. An existing `exceptions` row for
  either list now fails `railform frame --check` with `bad-exception`; delete the row, and the
  default element it dropped is back in the list.
- `railform adopt` writes `stages: [pre-commit]` on every hook of the hygiene entry, so
  `check-merge-conflict --assume-in-merge` no longer judges the commit message and the hygiene
  set no longer runs again at `pre-push`; `adopt --check` holds the stages.
- The `plugin-marketplace` wrapper launches an interpreter,
  `uvx --from pre-commit==<version> python -m pre_commit hook-impl`, instead of pre-commit's
  console-script shim, which an application-control policy may refuse.
- `railform commit-msg` accepts an autosquash subject (`fixup! `, `squash! ` or `amend! ` before
  a valid subject), so `git commit --fixup` works locally; `commit-range` still refuses it.
- The default `commit.attribution_patterns` stamp arm names GPT and Anthropic as well as Claude,
  anywhere later on the line (`Generated with the help of Claude`).
- `private-refs` reads a user segment made only of full stops and ellipsis characters
  (`/home/.../`, `C:\Users\…\`) as a placeholder.
- Every job of the reusable workflow has a time limit, and only `checks` keeps setup-uv's cache.
- `railform adopt`'s arm hint follows `hooks-check --armed`, so a `core.hooksPath` that differs
  from `hooks.dir` only by case or trailing dots now gets the hint the check asks for.
- README: the pipeline lines run in one bash shell; `gate` protects nothing without a ruleset
  that requires it; an edit of a pull request's title or body re-runs the whole workflow.
- railform's own `ci.yml` is a caller of the reusable workflow by local path: the `railform` and
  `gate` jobs that `railform adopt` writes, with the commit under test as `railform-sha`. Its
  former `checks`, `audit` and `commit-lane` jobs are the reusable workflow's.
- An `edited` pull request event runs every job again, not only the commit lane: a run that
  skipped the checks would post a green `gate` over a red one on the same commit.
- The scan for installs by name accepts `@$RAILFORM_SHA` in the reusable workflow (and in the
  test model that stands in for its install line), and nowhere else.
- The pipeline tests of the migration fixtures run `railform.frame.pipeline` in bash, the steps
  the workflow runs, instead of their own copy of the steps.

- The default `branch.pattern` is measured: `^[a-z][a-z0-9-]*/[a-z0-9][a-z0-9._/-]*$` (a
  lowercase category, a slash and a lowercase slug) accepted all 454 head branches counted, where
  the provisional pattern, the commit types as categories, accepted 93%. The default
  `branch.allow` stays `dependabot/**`; a repository that takes changes from GitHub's web editor
  (`<user>-patch-<N>`) declares its own glob with an `exceptions` row.
- `--help` and `-h`, at the top level or after a verb, print the help text, exit 0, print no
  verdict line and never write to `$RAILFORM_LEDGER`, like `--version`.
- `SystemExit` raised inside a verb (at import, in `add_arguments` or in `run`) is reported as
  `internal-error` with exit 2; `KeyboardInterrupt` still propagates.
- Standard output and standard error write characters they cannot encode as backslash escapes, so
  a finding outside the console encoding no longer hides the verdict line.
- Dependabot subjects for GitHub Actions start with `ci:`, so they pass the Conventional Commits
  rule.
- The tests run in a throwaway git repository, never in the developer's clone, and the scanner for
  installs by name also flags a flag with a value before the name (`uvx --python 3.12 ...`).
- Each test gets its own scratch git repository instead of one shared by the whole session, so a
  verb that writes files never leaks state into the next test.
- The help tests no longer skip once `frame` exists: the case for a verb not written yet uses a
  stand-in name, and the top-level and found-verb cases keep running.

### Removed

- The unused `pytest-cov` test dependency.

### Fixed

- `railform adopt` no longer stops with exit 2 on a second run where `core.hooksPath` differs
  from `hooks.dir` only by case and the filesystem holds both directories: such a path is
  reported and never takes a stub.
- `railform adopt` refuses, before any write, an index entry that Windows reads as a wrapper's
  file but spelled differently (a tracked `.GitHooks/pre-commit`), and names the `git mv`;
  before, it staged a second entry no Windows checkout can hold.
- A `core.hooksPath` that git expands (`~`, `%(prefix)`) is outside the repository: adopt no
  longer writes stubs under a literal `~` directory.
- A `hooks.dir` that starts with `~` or `%(` is a configuration error (exit 2), as a forbidden
  character is; before, `railform arm` could leave a clone that `hooks-check --armed` reports as
  armed while git runs hooks from the expanded path.
- A `hooks.dir` or `core.hooksPath` holding a character Windows forbids in a name (`<>:"|?*`) is
  judged in every segment, before any write; before, a `:` past the first segment made the stub
  write fail on Windows after the other writes.
- The author name in `pyproject.toml` now matches `LICENSE`.
