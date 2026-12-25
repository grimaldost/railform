"""The verb `railform ci-local --base REF`: run here the checks CI will run on the pull request.

`STEPS` follows the reusable workflow `.github/workflows/python-ci.yml`, in its order: every
`railform` call it makes, with the words of the run here or why there is none, and the four
things it runs that are no `railform` command. `tests/test_ci_local.py` compares the calls with
the workflow's, so the table cannot fall behind it.

Each check runs in this process, through its verb's own arguments and `run`, and every one runs
whatever the earlier ones found. Its findings are printed after its `ran:` line, each under the
words of its call. Only this verb's verdict line is printed and reaches `$RAILFORM_LEDGER`. A
pass says that the commands run here passed, not that CI will: each thing not run has its line.
"""

from __future__ import annotations

import subprocess
import traceback
from dataclasses import dataclass
from typing import TYPE_CHECKING

from railform import cli, frame
from railform.verdict import Verdict

if TYPE_CHECKING:
    import argparse
    from pathlib import Path

VERB = 'ci-local'
CHECK_FAILED = 'check-failed'
# The workflow's base branch, `origin/${BASE_REF}`, is the value of `--base` here.
CI_BASE = 'origin/${BASE_REF}'


@dataclass(frozen=True)
class Step:
    """One thing the workflow runs.

    `ci` holds the words after `railform` as CI makes the call, empty for what is no `railform`
    command. `local` holds the words of the run here, `{base}` standing for `--base`, empty when
    it is not run; `note` then says why, and otherwise what the run here leaves out.
    """

    ci: tuple[str, ...] = ()
    local: tuple[str, ...] = ()
    note: str = ''
    name: str = ''


STEPS = (
    Step(
        name='the check that railform-sha is a full commit',
        note="it judges the input of the workflow's caller",
    ),
    Step(('frame', '--check'), ('frame', '--check')),
    Step(('frame', '--github-output'), note='it only writes the outputs of the job'),
    Step(('private-refs',), ('private-refs',)),
    Step(('version-sites',), ('version-sites',)),
    Step(name="the type's pipeline", note='the commands of the frame, such as lint and tests'),
    Step(('commit-range', f'{CI_BASE}...HEAD'), ('commit-range', '{base}...HEAD')),
    Step(('pr-text',), note="it reads the pull request's title and body"),
    Step(('branch-name', '--', '$HEAD_REF'), ('branch-name',)),
    Step(
        ('private-refs', '--diff', f'{CI_BASE}...HEAD', '--event', '$GITHUB_EVENT_PATH'),
        ('private-refs', '--diff', '{base}...HEAD'),
        note="the pull request's title and body are not read",
    ),
    Step(('changelog-gate', f'{CI_BASE}...HEAD'), ('changelog-gate', '{base}...HEAD')),
    Step(('version-sites', '--base', CI_BASE), ('version-sites', '--base', '{base}')),
    Step(('hooks-check',), ('hooks-check',)),
    Step(('adopt', '--check'), ('adopt', '--check')),
    Step(
        name='the hygiene hooks over the changed files',
        note='CI replays them with pre-commit',
    ),
    Step(name='zizmor', note='CI audits the workflows with it'),
)


def add_arguments(parser: argparse.ArgumentParser) -> None:
    parser.description = (
        'Run the railform commands of the reusable CI workflow over this clone, each whatever '
        'the earlier ones found, and say what is not run here.'
    )
    parser.add_argument(
        '--base',
        metavar='REF',
        required=True,
        help='the commit the pull request will merge into, for example origin/main (fetch first)',
    )


def _is_commit(root: Path, revision: str) -> bool:
    """Whether `revision` names a commit of this clone. One that starts with `-` is refused
    here, so that it reaches no git command as an option."""
    if revision.startswith('-'):
        return False
    spec = f'{revision}^{{commit}}'
    done = subprocess.run(
        ['git', 'rev-parse', '--verify', '--quiet', '--end-of-options', spec],
        cwd=root,
        capture_output=True,
        check=False,
    )
    return done.returncode == 0


def _check(words: tuple[str, ...]) -> Verdict:
    """The verdict of one `railform` call; a check that raises is an `internal-error`."""
    verb, *args = words
    try:
        # What `railform <words>` runs, short of printing its verdict and of the ledger.
        verdict = cli._run_verb(verb, args)
        if verdict is None:
            raise RuntimeError(f'railform {verb} returned no verdict')
    except (Exception, SystemExit):
        traceback.print_exc()
        return Verdict.internal_error(verb)
    return verdict


def run(args: argparse.Namespace) -> Verdict:
    base = args.base
    try:
        root = frame.repository_root()
        known = _is_commit(root, base)
    except (frame.FrameError, OSError) as exc:
        return Verdict.usage(VERB, f'{VERB}: {exc}')
    if not known:
        return Verdict.usage(
            VERB,
            f'{VERB}: --base {base!r} is not a commit in this clone; the ref may have to be '
            'fetched (git fetch)',
        )
    lines: list[str] = []
    passed = True
    for step in STEPS:
        if not step.local:
            what = step.name or f'railform {" ".join(step.ci)}'
            lines.append(f'not run: {what}: {step.note}')
            continue
        words = tuple(word.replace('{base}', base) for word in step.local)
        label = ' '.join(words)
        verdict = _check(words)
        passed = passed and verdict.status == 'pass'
        note = f' ({step.note})' if step.note else ''
        lines.append(f'ran: railform {label}: {verdict.status} {verdict.code}{note}')
        found = [*verdict.diagnostic.splitlines(), *verdict.findings]
        lines += [f'  {label}: {finding}' for finding in found]
    if passed:
        return Verdict.ok(VERB, tuple(lines))
    return Verdict.fail(VERB, CHECK_FAILED, tuple(lines))
