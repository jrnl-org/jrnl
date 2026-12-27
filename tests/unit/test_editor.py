# Copyright © 2012-2023 jrnl contributors
# License: https://www.gnu.org/licenses/gpl-3.0.html

import io
import os
from unittest.mock import Mock
from unittest.mock import mock_open
from unittest.mock import patch

import pytest

from jrnl.editor import get_template_path
from jrnl.editor import get_text_from_editor
from jrnl.editor import read_stdin_text
from jrnl.editor import read_template_file
from jrnl.exception import JrnlException


@pytest.mark.parametrize("suffixes", [[""], ["", ".cmd"], ["", ".cmd", ".bat"]])
def test_windows_editor_command_preserves_arguments(suffixes):
    results = [FileNotFoundError()] * (len(suffixes) - 1) + [0]
    with (
        patch("jrnl.editor.on_windows", return_value=True),
        patch("jrnl.editor.subprocess.call", side_effect=results) as run,
    ):
        config = {"editor": "code-insiders --wait", "template": ""}
        assert get_text_from_editor(config, "entry") == "entry"

    tmpfile = run.call_args_list[0].args[0][-1]
    assert [call.args[0] for call in run.call_args_list] == [
        ["code-insiders" + suffix, "--wait", tmpfile] for suffix in suffixes
    ]


@pytest.mark.parametrize(
    "windows, editor, attempts",
    [
        (True, "code", 3),
        (False, "code", 1),
        (True, r"C:\bin\code", 1),
        (True, "./code", 1),
        (True, "code.exe", 1),
    ],
)
def test_missing_editor_only_retries_bare_windows_commands(windows, editor, attempts):
    with (
        patch("jrnl.editor.on_windows", return_value=windows),
        patch("jrnl.editor.subprocess.call", side_effect=FileNotFoundError) as run,
        pytest.raises(JrnlException),
    ):
        get_text_from_editor({"editor": editor, "template": ""})

    assert run.call_count == attempts


@patch(
    "os.getcwd", side_effect="/"
)  # prevent failures in CI if current directory has been deleted
@patch("builtins.open", side_effect=FileNotFoundError())
def test_read_template_file_with_no_file_raises_exception(mock_open, mock_getcwd):
    with pytest.raises(JrnlException) as ex:
        read_template_file("invalid_file.txt")
        assert isinstance(ex.value, JrnlException)


@patch(
    "os.getcwd", side_effect="/"
)  # prevent failures in CI if current directory has been deleted
@patch("builtins.open", new_callable=mock_open, read_data="template text")
def test_read_template_file_with_valid_file_returns_text(mock_file, mock_getcwd):
    assert read_template_file("valid_file.txt") == "template text"


def test_get_template_path_when_exists_returns_correct_path():
    with patch("os.path.exists", return_value=True):
        output = get_template_path("template", "templatepath")

    assert output == os.path.join("templatepath", "template")


@patch("jrnl.editor.absolute_path")
def test_get_template_path_when_doesnt_exist_returns_correct_path(mock_absolute_paths):
    with patch("os.path.exists", return_value=False):
        output = get_template_path("template", "templatepath")

    assert output == mock_absolute_paths.return_value


def test_read_stdin_text_with_invalid_utf8_does_not_raise():
    # Regression test for https://github.com/jrnl-org/jrnl/issues/2082
    # A backspace over a multi-byte character (e.g. ß) in a canonical-mode
    # terminal only erases one byte, leaving stray invalid UTF-8 like this.
    raw_bytes = b"I saw Elvis. " + bytes([0xC3]) + b"ss"
    stdin = io.TextIOWrapper(io.BytesIO(raw_bytes), encoding="utf-8")

    with patch("sys.stdin", stdin):
        read_stdin_text()  # should not raise UnicodeDecodeError


def test_read_stdin_text_replaces_invalid_utf8_with_replacement_character():
    raw_bytes = b"I saw Elvis. " + bytes([0xC3]) + b"ss"
    stdin = io.TextIOWrapper(io.BytesIO(raw_bytes), encoding="utf-8")

    with patch("sys.stdin", stdin):
        result = read_stdin_text()

    assert result == "I saw Elvis. \ufffdss"


def test_read_stdin_text_when_stdin_does_not_support_reconfigure():
    # Some stdin replacements (e.g. pytest-xdist's captured stdin) don't
    # support reconfigure(); reading should still work in that case.
    stdin = Mock(spec=["read"])
    stdin.read.return_value = "I saw Elvis."

    with patch("sys.stdin", stdin):
        result = read_stdin_text()

    assert result == "I saw Elvis."
