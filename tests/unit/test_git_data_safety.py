# Copyright © 2012-2023 jrnl contributors
# License: https://www.gnu.org/licenses/gpl-3.0.html

from pathlib import Path

import git
import pytest

from jrnl.exception import JrnlException
from jrnl.git import git_auto_commit
from jrnl.git import git_pull


@pytest.fixture()
def git_identity(monkeypatch):
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@test.com")


@pytest.fixture()
def synced_repos(tmp_path: Path, git_identity):
    remote = git.Repo.init(tmp_path / "remote.git", bare=True, initial_branch="main")
    local = git.Repo.init(tmp_path / "local", initial_branch="main")
    journal = Path(local.working_tree_dir) / "journal.txt"
    journal.write_text("original\n")
    local.git.add("--", str(journal))
    local.index.commit("initial")
    local.create_remote("origin", remote.git_dir).push("main:main")
    # BDD cleanup can leave a worker in a removed directory. Clone through
    # the existing Repo so GitPython uses its known working directory.
    peer = remote.clone(tmp_path / "peer")
    yield local, peer, journal
    peer.close()
    local.close()
    remote.close()


def _advance_remote(peer, name="remote.txt", content="remote\n"):
    path = Path(peer.working_tree_dir) / name
    path.write_text(content)
    peer.git.add("--", str(path))
    peer.index.commit("remote change")
    peer.remotes.origin.push("main:main")


def test_pull_preserves_dirty_journal(synced_repos):
    local, peer, journal = synced_repos
    _advance_remote(peer)
    journal.write_text("uncommitted local entry\n")
    git_pull(journal)
    assert journal.read_text() == "uncommitted local entry\n"
    assert local.head.commit == peer.head.commit


def test_pull_refuses_to_overwrite_overlapping_changes(synced_repos):
    local, peer, journal = synced_repos
    original_head = local.head.commit
    _advance_remote(peer, "journal.txt", "remote journal entry\n")
    journal.write_text("uncommitted local entry\n")
    with pytest.raises(JrnlException):
        git_pull(journal)
    assert journal.read_text() == "uncommitted local entry\n"
    assert local.head.commit == original_head


def test_pull_accepts_local_ahead_of_remote(synced_repos):
    local, _, journal = synced_repos
    journal.write_text("local commit\n")
    local.git.add("--", str(journal))
    local.index.commit("local change")
    expected_head = local.head.commit
    git_pull(journal)
    assert local.head.commit == expected_head


@pytest.mark.parametrize("existing_head", [False, True])
@pytest.mark.parametrize("journal_name", ["journal.txt", "journal[1].txt"])
def test_auto_commit_preserves_unrelated_staged_changes(
    tmp_path: Path, git_identity, existing_head, journal_name
):
    repo = git.Repo.init(tmp_path, initial_branch="main")
    journal = tmp_path / journal_name
    if existing_head:
        journal.write_text("original\n")
        git_auto_commit(journal)
    unrelated = tmp_path / "journal1.txt"
    unrelated.write_text("private draft\n")
    repo.git.add("--", str(unrelated))
    journal.write_bytes(b"journal update\n")
    git_auto_commit(journal)
    assert "journal1.txt" not in repo.head.commit.tree
    assert repo.git.diff("--cached", "--name-only") == "journal1.txt"
    assert (repo.head.commit.tree / journal_name).data_stream.read() == (
        b"journal update\n"
    )
    repo.close()


def test_auto_commit_does_not_commit_only_unrelated_changes(
    tmp_path: Path, git_identity
):
    journal = tmp_path / "journal.txt"
    journal.write_text("unchanged\n")
    git_auto_commit(journal)
    repo = git.Repo(tmp_path)
    expected_head = repo.head.commit
    unrelated = tmp_path / "unrelated.txt"
    unrelated.write_text("private draft\n")
    repo.git.add("--", str(unrelated))
    git_auto_commit(journal)
    assert repo.head.commit == expected_head
    assert repo.git.diff("--cached", "--name-only") == "unrelated.txt"
    repo.close()
