"""`railform ci-local --base REF`: the `railform` commands of the reusable workflow, run here.

The table of `railform.ci_local` is compared with the calls of `python-ci.yml`, all their words
and their order, so a change of the workflow that the table does not follow fails here. The verb
itself runs end to end over a repository that `railform adopt` wrote.
"""

from __future__ import annotations

import shlex
import subprocess
from typing import TYPE_CHECKING, Any

import pytest
import yaml

from migration_fixtures import PIN, build, git
from railform import ci_local, hooks_check
from railform.cli import main
from workflow_model import WORKFLOWS

if TYPE_CHECKING:
    import argparse
    from pathlib import Path

WORKFLOW_TEXT = (WORKFLOWS / 'python-ci.yml').read_text(encoding='utf-8')

RAN = (
    'frame --check',
    'private-refs',
    'version-sites',
    'commit-range base...HEAD',
    'branch-name',
    'private-refs --diff base...HEAD',
    'changelog-gate base...HEAD',
    'version-sites --base base',
    'hooks-check',
    'adopt --check',
)


# --- the table and the workflow ----------------------------------------------------------------


def _calls(text: str) -> list[tuple[str, ...]]:
    """The words after `railform` of every call in the `run:` steps of the workflow `text`, in
    the order of its jobs and steps."""
    found: list[tuple[str, ...]] = []
    for job in yaml.safe_load(text)['jobs'].values():
        for step in job['steps']:
            for line in step.get('run', '').replace('\\\n', ' ').splitlines():
                words = shlex.split(line, comments=True)
                if 'railform' in words:
                    found.append(tuple(words[words.index('railform') + 1 :]))
    return found


def _table() -> list[tuple[str, ...]]:
    return [step.ci for step in ci_local.STEPS if step.ci]


def test_the_table_holds_every_railform_call_of_the_workflow_in_order() -> None:
    assert _table() == _calls(WORKFLOW_TEXT)


# The end of a `run:` line, so that a step's `name:` with the same words is not edited.
_PRIVATE_REFS = '" railform private-refs\n'
_VERSION_SITES = '" railform version-sites\n'
_HOOKS_CHECK = '" railform hooks-check\n'


@pytest.mark.parametrize(
    'edits',
    [
        pytest.param(
            [
                (_PRIVATE_REFS, '" railform @\n'),
                (_VERSION_SITES, _PRIVATE_REFS),
                ('" railform @\n', _VERSION_SITES),
            ],
            id='order',
        ),
        pytest.param(
            [(_HOOKS_CHECK, _HOOKS_CHECK.rstrip() + ' && uvx x railform arm\n')], id='added'
        ),
        pytest.param([(_HOOKS_CHECK, '"\n')], id='removed'),
        pytest.param([(_HOOKS_CHECK, '" railform hooks-check --armed\n')], id='flag-added'),
        pytest.param([('" railform frame --check', '" railform frame --json')], id='flag-changed'),
    ],
)
def test_red_proof_a_changed_workflow_no_longer_equals_the_table(
    edits: list[tuple[str, str]],
) -> None:
    text = WORKFLOW_TEXT
    for old, new in edits:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    assert _calls(text) != _table()


# --- runs --------------------------------------------------------------------------------------


def _commit(root: Path, message: str, path: str) -> None:
    (root / path).write_text(f'{message}\n', encoding='utf-8')
    git(root, 'add', '--', path)
    git(root, 'commit', '-q', '-m', message)


@pytest.fixture
def repo(scratch_repo: Path, capsys: pytest.CaptureFixture[str]) -> Path:
    """An adopted repository on the branch `feat/change`, one commit past the branch `base`."""
    git(scratch_repo, 'symbolic-ref', 'HEAD', 'refs/heads/main')
    for key, value in (
        ('user.name', 'someone'),
        ('user.email', 'someone@example.com'),
        ('commit.gpgsign', 'false'),
    ):
        git(scratch_repo, 'config', key, value)
    build(scratch_repo, 'python-package')
    assert main(['adopt', '--pin', PIN]) == 0
    git(scratch_repo, 'add', '-A')
    git(scratch_repo, 'commit', '-q', '-m', 'chore: adopt')
    git(scratch_repo, 'branch', 'base')
    git(scratch_repo, 'checkout', '-q', '-b', 'feat/change')
    _commit(scratch_repo, 'docs: a note\n\nChangelog: none (a note)', 'note.md')
    capsys.readouterr()
    return scratch_repo


def _run(capsys: pytest.CaptureFixture[str], *args: str) -> tuple[int, list[str], str]:
    """The exit code, the lines of standard output and standard error of `ci-local`."""
    code = main(['ci-local', *args])
    captured = capsys.readouterr()
    lines = captured.out.splitlines()
    assert [line for line in lines if line.startswith('railform-verdict:')] == lines[-1:]
    return code, lines, captured.err


def _ran(lines: list[str]) -> list[str]:
    return [line for line in lines if line.startswith('ran: ')]


def test_a_clean_repository_passes_with_every_call_in_order(
    repo: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    ledger = tmp_path / 'ledger.txt'
    monkeypatch.setenv('RAILFORM_LEDGER', str(ledger))
    programs: set[str] = set()
    real = subprocess.Popen.__init__

    def spy(self: Any, args: Any, *rest: Any, **named: Any) -> None:
        programs.add(args[0])
        real(self, args, *rest, **named)

    monkeypatch.setattr(subprocess.Popen, '__init__', spy)
    code, lines, err = _run(capsys, '--base', 'base')
    assert (code, lines[-1]) == (0, 'railform-verdict: ci-local pass ok'), (lines, err)
    ran = _ran(lines)
    assert [line.removeprefix('ran: railform ').split(': ')[0] for line in ran] == list(RAN)
    assert all(line.split(': ')[2].startswith('pass ok') for line in ran), ran
    # No subprocess of railform, and only the verb's own line reaches the ledger.
    assert programs == {'git'}
    assert ledger.read_text(encoding='utf-8') == 'railform-verdict: ci-local pass ok\n'
    # What is not run has its own line, in the workflow's place.
    marks = [line.split(': ')[1] for line in lines if line.startswith(('ran: ', 'not run: '))]
    assert [mark for mark in marks if not mark.startswith('railform ')] == [
        'the check that railform-sha is a full commit',
        "the type's pipeline",
        'the hygiene hooks over the changed files',
        'zizmor',
    ]
    not_run = '\n'.join(line for line in lines if line.startswith('not run: '))
    assert 'railform frame --github-output' in not_run
    assert 'railform pr-text' in not_run
    [diff] = [line for line in ran if '--diff' in line]
    assert 'title and body are not read' in diff
    # A check's own findings follow its line and say whose they are.
    assert any(line.startswith('  branch-name: branch feat/change') for line in lines), lines


def test_a_bad_subject_fails_and_the_later_checks_still_run(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _commit(repo, 'a bad subject\n\nChangelog: none (a note)', 'other.md')
    code, lines, err = _run(capsys, '--base', 'base')
    assert (code, lines[-1]) == (1, 'railform-verdict: ci-local fail check-failed'), (lines, err)
    failed = [line for line in _ran(lines) if ': fail ' in line]
    assert [line.split(': ')[1] for line in failed] == ['railform commit-range base...HEAD']
    assert len(_ran(lines)) == len(RAN)
    assert any(line.startswith('  commit-range base...HEAD: ') for line in lines), lines


def test_a_check_that_raises_fails_and_the_rest_still_run(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def boom(args: argparse.Namespace) -> None:
        raise RuntimeError('boom')

    monkeypatch.setattr(hooks_check, 'run', boom)
    code, lines, err = _run(capsys, '--base', 'base')
    assert (code, lines[-1]) == (1, 'railform-verdict: ci-local fail check-failed'), (lines, err)
    assert 'ran: railform hooks-check: fail internal-error' in lines
    assert 'ran: railform adopt --check: pass ok' in lines
    assert 'Traceback (most recent call last)' in err
    assert 'boom' in err


def test_the_diagnostic_of_a_check_reaches_the_user(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (repo / 'railform.toml').write_text('not toml [', encoding='utf-8')
    code, lines, _ = _run(capsys, '--base', 'base')
    assert code == 1
    assert any(line.startswith('  hooks-check: hooks-check: ') for line in lines), lines


@pytest.mark.parametrize('base', ['origin/nowhere', '--output=written', '-x'])
def test_a_base_that_is_no_commit_is_one_usage_error_before_any_check(
    base: str,
    scratch_repo: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    calls: list[list[str]] = []
    real = subprocess.run

    def spy(args: list[str], *rest: Any, **named: Any) -> Any:
        calls.append(list(args))
        return real(args, *rest, **named)

    monkeypatch.setattr(subprocess, 'run', spy)
    code, lines, err = _run(capsys, f'--base={base}')
    assert (code, lines) == (2, ['railform-verdict: ci-local fail usage'])
    assert err.count('may have to be fetched') == 1, err
    if base.startswith('-'):
        assert not [call for call in calls if any(base in word for word in call)]


def test_base_is_required(capsys: pytest.CaptureFixture[str]) -> None:
    code, lines, err = _run(capsys)
    assert (code, lines) == (2, ['railform-verdict: ci-local fail usage'])
    assert '--base' in err
