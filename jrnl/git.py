# Copyright © 2012-2023 jrnl contributors
# License: https://www.gnu.org/licenses/gpl-3.0.html

import logging
from pathlib import Path

import git

from jrnl.exception import JrnlException
from jrnl.messages import Message
from jrnl.messages import MsgStyle
from jrnl.messages import MsgText
from jrnl.output import print_msg


def git_pull(path: Path) -> None:
    """Fetch from the remote and fast-forward if possible.

    Uses fetch + fast-forward instead of pull for better performance:
    fetch only updates remote refs without touching the working tree,
    so the common "already up to date" case is very cheap. We only
    touch the working tree when there are actual new commits to
    fast-forward to.

    Raises JrnlException if the histories have diverged (not
    fast-forwardable) so the user can resolve manually.
    """
    path = path.resolve()
    repo_dir = path.parent if path.is_file() else path

    try:
        repo = git.Repo(repo_dir)
    except (git.exc.InvalidGitRepositoryError, git.exc.NoSuchPathError):
        return

    if not repo.remotes:
        logging.debug("git: no remotes configured, skipping pull")
        return

    if not repo.head.is_valid():
        logging.debug("git: repo has no commits yet, skipping pull")
        return

    try:
        remote = repo.remotes[0]
        branch = repo.active_branch.name
        remote.fetch()

        remote_ref = f"{remote.name}/{branch}"
        if remote_ref not in [ref.name for ref in remote.refs]:
            logging.debug("git: remote branch %s not found, skipping pull", remote_ref)
            return

        local_commit = repo.head.commit
        remote_commit = repo.commit(remote_ref)

        if local_commit == remote_commit:
            logging.debug("git: already up to date with %s", remote.name)
            print_msg(
                Message(MsgText.GitUpToDate, MsgStyle.NORMAL, {"url": remote.url})
            )
            return

        # Check if remote is a descendant of local (i.e. fast-forwardable)
        if repo.is_ancestor(local_commit, remote_commit):
            # A hard reset would discard uncommitted journal entries and
            # unrelated working-tree changes. Git's fast-forward merge keeps
            # local edits and refuses updates that would overwrite them.
            repo.git.merge("--ff-only", remote_commit.hexsha)
            logging.debug("git: fast-forwarded to %s", remote.name)
            print_msg(Message(MsgText.GitPulled, MsgStyle.NORMAL, {"url": remote.url}))
        elif repo.is_ancestor(remote_commit, local_commit):
            logging.debug("git: local branch is ahead of %s", remote.name)
            return
        else:
            logging.warning("git: local and remote have diverged")
            raise JrnlException(
                Message(
                    MsgText.GitPullDiverged,
                    MsgStyle.ERROR,
                    {"path": repo_dir},
                )
            )

    except git.exc.GitCommandNotFound:
        logging.warning("git not found; skipping pull")
    except git.exc.GitCommandError as e:
        logging.warning("git fetch failed: %s", e)
        raise JrnlException(
            Message(
                MsgText.GitPullFailed,
                MsgStyle.ERROR,
                {"path": repo_dir},
            )
        )


def git_auto_commit(
    path: Path, message: str = "jrnl CLI: auto-commit", push: bool = False
) -> None:
    """Initialize a git repo if needed, then stage and commit journal changes."""
    path = path.resolve()
    repo_dir = path.parent if path.is_file() else path

    try:
        try:
            repo = git.Repo(repo_dir)
        except git.exc.InvalidGitRepositoryError:
            repo = git.Repo.init(repo_dir)

        # Always add only the journal path — never stage unrelated files that
        # may exist in the same repo. -A ensures deletions are staged too;
        # plain `git add <dir>` stages additions and modifications but skips
        # removals (relevant for folder journals, which delete empty day files).
        # For single files, -A is equivalent to plain git add.
        pathspec = f":(literal){path}"
        repo.git.add("-A", "--", pathspec)

        # Check and commit only this journal. The user's index may already
        # contain unrelated staged changes, which must remain staged rather
        # than being included in an automatic commit or push.
        has_staged = bool(repo.git.diff("--cached", "--name-only", "--", pathspec))

        if has_staged:
            repo.git.commit("--only", "-m", message, "--", pathspec)
            logging.debug("git: committed changes in %s", repo_dir)
            print_msg(
                Message(MsgText.GitCommitted, MsgStyle.NORMAL, {"path": repo_dir})
            )
            if push:
                _push_to_remote(repo)
        else:
            logging.debug("git: no changes to commit in %s", repo_dir)

    except git.exc.GitCommandNotFound:
        logging.warning("git not found; skipping auto-commit")
    except git.exc.GitCommandError as e:
        logging.warning("git auto-commit failed: %s", e)


def _push_to_remote(repo: git.Repo) -> None:
    """Push to the first configured remote. Logs a warning on failure."""
    if not repo.remotes:
        logging.debug("git: no remotes configured, skipping push")
        return
    try:
        remote = repo.remotes[0]
        branch = repo.active_branch.name
        remote.push(refspec=f"{branch}:{branch}")
        logging.debug("git: pushed to %s", remote.name)
        print_msg(Message(MsgText.GitPushed, MsgStyle.NORMAL, {"url": remote.url}))
    except git.exc.GitCommandError as e:
        logging.warning("git push failed: %s", e)
