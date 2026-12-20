# Copyright © 2012-2023 jrnl contributors
# License: https://www.gnu.org/licenses/gpl-3.0.html

from argparse import Namespace
from unittest.mock import Mock

import pytest

from jrnl import controller


@pytest.mark.parametrize("enabled", [False, True, None])
def test_git_flags_apply_before_postconfig_commands(monkeypatch, enabled):
    keys = (
        "git",
        "backup_all_jrnls_with_git",
        "auto_pull_from_git_remote_before_edit",
        "auto_push_to_git_remote_after_edit",
    )
    config = dict.fromkeys(keys, enabled is not True)
    original_config = config.copy()
    command = Mock(return_value=17)
    args = Namespace(
        preconfig_cmd=None,
        postconfig_cmd=command,
        config_file_path="unused-test-config.yaml",
        journal_name="default",
        git_enabled=enabled,
    )
    monkeypatch.setattr(controller.install, "load_or_install_jrnl", lambda _: config)
    monkeypatch.setattr(controller, "apply_overrides", lambda *_: config)
    monkeypatch.setattr(controller, "get_journal_name", lambda *_: args)
    monkeypatch.setattr(controller, "scope_config", lambda *_: config.copy())

    assert controller.run(args) == 17
    expected = original_config if enabled is None else dict.fromkeys(keys, enabled)
    command.assert_called_once_with(
        args=args, config=expected, original_config=original_config
    )
