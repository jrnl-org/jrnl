# Copyright © 2012-2023 jrnl contributors
# License: https://www.gnu.org/licenses/gpl-3.0.html

import os
from unittest.mock import patch

import pytest

from jrnl import __version__
from jrnl.config import load_config
from jrnl.config import save_config
from jrnl.exception import JrnlException
from jrnl.install import find_alt_config


def test_find_alt_config(request):
    work_config_path = os.path.join(
        request.fspath.dirname, "..", "data", "configs", "basic_onefile.yaml"
    )
    found_alt_config = find_alt_config(work_config_path)
    assert found_alt_config == work_config_path


def test_find_alt_config_not_exist(request):
    bad_config_path = os.path.join(
        request.fspath.dirname, "..", "data", "configs", "does-not-exist.yaml"
    )
    with pytest.raises(JrnlException) as ex:
        found_alt_config = find_alt_config(bad_config_path)
        assert found_alt_config is not None
    assert isinstance(ex.value, JrnlException)


@pytest.mark.parametrize("failure", ["jrnl.config.YAML.dump", "os.replace"])
def test_save_config_preserves_existing_file_on_error(tmp_path, failure):
    config_path = tmp_path / "jrnl.yaml"
    original = b"version: '4.0'\njournals:\n  default: journal.txt\n"
    config_path.write_bytes(original)

    with patch(failure, side_effect=OSError("disk full")):
        with pytest.raises(OSError, match="disk full"):
            save_config({"editor": "vim"}, str(config_path))

    assert config_path.read_bytes() == original
    assert list(tmp_path.iterdir()) == [config_path]


def test_save_config_respects_read_only_file(tmp_path):
    config_path = tmp_path / "jrnl.yaml"
    config_path.write_bytes(b"editor: vi\n")
    config_path.chmod(0o444)
    try:
        if os.access(config_path, os.W_OK):
            pytest.skip("Current user can write read-only files")
        with pytest.raises(PermissionError):
            save_config({"editor": "vim"}, str(config_path))
        assert config_path.read_bytes() == b"editor: vi\n"
    finally:
        config_path.chmod(0o600)


@pytest.mark.on_posix
def test_save_config_follows_symlink(tmp_path):
    target = tmp_path / "settings.yaml"
    target.write_text("editor: vi\n", encoding="utf-8")
    link = tmp_path / "jrnl.yaml"
    link.symlink_to(target.name)

    save_config({"editor": "vim"}, str(link))

    assert link.is_symlink()
    assert load_config(str(target)) == {"editor": "vim", "version": __version__}
