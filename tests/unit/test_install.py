# Copyright © 2012-2023 jrnl contributors
# License: https://www.gnu.org/licenses/gpl-3.0.html

import sys
from unittest import mock

import pytest

from jrnl import __version__
from jrnl.config import get_default_config
from jrnl.install import upgrade_config


@pytest.mark.filterwarnings(
    "ignore:.*imp module is deprecated.*"
)  # ansiwrap spits out an unrelated warning
def test_initialize_autocomplete_runs_without_readline():
    from jrnl import install

    with mock.patch.dict(sys.modules, {"readline": None}):
        install._initialize_autocomplete()  # should not throw exception


def test_upgrade_config_adds_missing_nested_keys():
    config = get_default_config()
    config["colors"] = {"body": "blue"}

    with (
        mock.patch("jrnl.install.save_config") as mock_save,
        mock.patch("jrnl.install.print_msg") as mock_print,
    ):
        upgrade_config(config, alt_config_path="/tmp/alt.yaml")

    assert config["colors"] == {
        "body": "blue",
        "date": "none",
        "tags": "none",
        "title": "none",
    }
    mock_save.assert_called_once_with(config, "/tmp/alt.yaml")
    mock_print.assert_called_once()


def test_upgrade_config_adds_deeply_nested_keys_and_preserves_custom_keys():
    fake_default = {
        "version": __version__,
        "journals": {"default": {"journal": "/default/journal.txt"}},
        "section_a": {
            "nested": {"k1": "v1", "k2": "v2"},
            "top_missing": True,
        },
        "section_b": {
            "sub": {"x": 1, "y": 2},
        },
    }
    config = {
        "version": __version__,
        "journals": {"default": {"journal": "/user/journal.txt"}},
        "section_a": {
            "nested": {"k1": "custom", "extra": "keep"},
        },
        "section_b": {
            "sub": {"x": 99},
        },
    }

    with (
        mock.patch("jrnl.install.get_default_config", return_value=fake_default),
        mock.patch("jrnl.install.save_config") as mock_save,
        mock.patch("jrnl.install.print_msg") as mock_print,
    ):
        upgrade_config(config)

    assert config["section_a"] == {
        "nested": {"k1": "custom", "k2": "v2", "extra": "keep"},
        "top_missing": True,
    }
    assert config["section_b"] == {
        "sub": {"x": 99, "y": 2},
    }
    mock_save.assert_called_once_with(config, None)
    mock_print.assert_called_once()


def test_upgrade_config_does_not_inject_default_journal_when_journals_present():
    config = get_default_config()
    config["journals"] = {"work": "/tmp/work.txt"}

    with (
        mock.patch("jrnl.install.save_config") as mock_save,
        mock.patch("jrnl.install.print_msg") as mock_print,
    ):
        upgrade_config(config)

    assert config["journals"] == {"work": "/tmp/work.txt"}
    mock_save.assert_not_called()
    mock_print.assert_not_called()


def test_upgrade_config_adds_journals_when_completely_missing():
    config = get_default_config()
    del config["journals"]

    with (
        mock.patch("jrnl.install.save_config") as mock_save,
        mock.patch("jrnl.install.print_msg") as mock_print,
    ):
        upgrade_config(config)

    assert "journals" in config
    assert "default" in config["journals"]
    mock_save.assert_called_once_with(config, None)
    mock_print.assert_called_once()


def test_upgrade_config_ignores_non_dict_nested_user_value():
    config = get_default_config()
    config["colors"] = None

    with (
        mock.patch("jrnl.install.save_config") as mock_save,
        mock.patch("jrnl.install.print_msg") as mock_print,
    ):
        upgrade_config(config)

    assert config["colors"] is None
    mock_save.assert_not_called()
    mock_print.assert_not_called()


def test_upgrade_config_noop_when_up_to_date():
    config = get_default_config()

    with (
        mock.patch("jrnl.install.save_config") as mock_save,
        mock.patch("jrnl.install.print_msg") as mock_print,
    ):
        upgrade_config(config)

    mock_save.assert_not_called()
    mock_print.assert_not_called()
