# Copyright © 2012-2023 jrnl contributors
# License: https://www.gnu.org/licenses/gpl-3.0.html

import pytest

from jrnl.color import colorize
from jrnl.color import get_color
from jrnl.color import is_valid_color


@pytest.fixture()
def data_fixture():
    string = "Zwei peanuts walked into a bar"
    yield string


def test_colorize_bold(data_fixture):
    string = data_fixture
    colorized_string = colorize(string, "BLUE", True)

    assert colorized_string == "\x1b[1;34m" + string + "\x1b[0m"


def test_colorize_not_bold(data_fixture):
    string = data_fixture
    colorized_string = colorize(string, "BLUE")

    assert colorized_string == "\x1b[34m" + string + "\x1b[0m"


@pytest.mark.parametrize(
    ("color", "expected_prefix"),
    [
        ("RED", "\x1b[31m"),
        ("bright_red", "\x1b[91m"),
        ("color(123)", "\x1b[38;5;123m"),
        ("#ff0000", "\x1b[38;2;255;0;0m"),
        ("rgb(255, 0, 0)", "\x1b[38;2;255;0;0m"),
    ],
)
def test_colorize_accepts_rich_colors(data_fixture, color, expected_prefix):
    string = data_fixture
    colorized_string = colorize(string, color)

    assert colorized_string == expected_prefix + string + "\x1b[0m"


def test_colorize_leaves_text_unchanged_for_none_or_invalid_color(data_fixture):
    assert colorize(data_fixture, "NONE") == data_fixture
    assert colorize(data_fixture, "not-a-color") == data_fixture


@pytest.mark.parametrize(
    "color",
    ["black", "RED", "bright_blue", "color(123)", "#ff0000", "rgb(0, 128, 255)"],
)
def test_is_valid_color_accepts_rich_colors(color):
    assert is_valid_color(color)


@pytest.mark.parametrize(
    "color",
    ["NONE", "not-a-color", "", None, 42, ["red"], {"color": "red"}],
)
def test_is_valid_color_rejects_invalid_values(color):
    assert not is_valid_color(color)


def test_get_color_returns_valid_rich_color():
    config = {"colors": {"body": "#ff0000"}}

    assert get_color(config, "body") == "#ff0000"


def test_get_color_falls_back_to_none_for_missing_or_invalid_values():
    assert get_color({"colors": {"body": "not-a-color"}}, "body") == "NONE"
    assert get_color({"colors": {}}, "body") == "NONE"
    assert get_color({}, "body") == "NONE"
