"""The verb `railform arm`: point a clone's git at the tracked hook wrappers.

Development-rails spec, §5; interface contract, section 7. It sets `core.hooksPath` to
`hooks.dir` in the clone's local configuration, for a person to run once in each clone;
worktrees share the clone's configuration, so a worktree whose adoption is not merged yet points
the main checkout at a hooks directory it may not have; `arm` says so in a warning.
`railform hooks-check --armed` reads the same value.
"""

from __future__ import annotations

import stat
from pathlib import Path
from typing import TYPE_CHECKING

from railform import frame as frame_module
from railform.hooks_check import CONFIG_ERRORS, GitError, git, is_linked_worktree
from railform.verdict import Verdict
from railform.wrapper import hooks_dir

if TYPE_CHECKING:
    import argparse

VERB = 'arm'


def add_arguments(parser: argparse.ArgumentParser) -> None:
    parser.description = "Set core.hooksPath to hooks.dir in this clone's local git configuration."


def main_checkout(root: Path) -> Path | None:
    """The main checkout of the clone `root` belongs to: the first entry of `git worktree list`.
    None when git cannot say, the entry is bare or its path is quoted: the caller adds nothing."""
    done = git(root, 'worktree', 'list', '--porcelain')
    if done.returncode != 0:
        return None
    first = done.stdout.decode('utf-8', 'replace').split('\n\n', 1)[0].splitlines()
    if not first or not first[0].startswith('worktree ') or 'bare' in first:
        return None
    path = first[0].removeprefix('worktree ')
    return None if path.startswith('"') else Path(path)


def missing_hooks_warning(root: Path, directory: str) -> str | None:
    """The warning for a linked worktree whose main checkout has no `directory` on disk, or None.

    The test is on disk, not at the checkout's HEAD: git resolves a relative `core.hooksPath`
    against the checkout's working tree, so an untracked directory there runs its hooks."""
    if not is_linked_worktree(root):
        return None
    main = main_checkout(root)
    if main is None:
        return None
    # `stat`, because from Python 3.14 `Path.is_dir` answers False for a folder this user may not
    # read. Only a missing one is missing; any other error is the caller's.
    try:
        if stat.S_ISDIR((main / directory).stat().st_mode):
            return None
    except (FileNotFoundError, NotADirectoryError):
        pass
    return (
        f'warning: the main checkout has no {directory} directory, so git runs no hook there'
        ' until the adoption is merged'
    )


def run(args: argparse.Namespace) -> Verdict:
    del args
    try:
        root = frame_module.repository_root()
        directory = hooks_dir(frame_module.load(root))
        done = git(root, 'config', '--local', 'core.hooksPath', directory)
        if done.returncode != 0:
            detail = done.stderr.decode('utf-8', 'replace').strip()
            raise GitError(f'git config failed: {detail}')
    except (*CONFIG_ERRORS, GitError) as exc:
        return Verdict.usage(VERB, f'{VERB}: {exc}')
    findings = (f'core.hooksPath is now {directory}',)
    try:
        warning = missing_hooks_warning(root, directory)
    # The configuration is written: a probe that cannot answer adds nothing. OSError is a folder
    # this user may not read.
    except (GitError, OSError):
        warning = None
    return Verdict.ok(VERB, (*findings, warning) if warning else findings)
