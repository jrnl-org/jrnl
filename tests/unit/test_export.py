# Copyright © 2012-2023 jrnl contributors
# License: https://www.gnu.org/licenses/gpl-3.0.html

import datetime
import re
from unittest import mock

import pytest
from colorama import Fore

from jrnl.exception import JrnlException
from jrnl.journals import Entry
from jrnl.journals import Journal
from jrnl.plugins.fancy_exporter import FancyExporter
from jrnl.plugins.fancy_exporter import check_provided_linewrap_viability
from jrnl.plugins.yaml_exporter import YAMLExporter


@pytest.fixture()
def datestr():
    yield "2020-10-20 16:59"


def build_card_header(datestr):
    top_left_corner = "┎─╮"
    content = top_left_corner + datestr
    return content


class TestFancy:
    def test_colors_are_applied(self):
        journal = Journal(
            "test",
            timeformat="%Y-%m-%d %H:%M",
            linewrap=40,
            colors={
                "date": "BLUE",
                "title": "GREEN",
                "body": "WHITE",
                "tags": "YELLOW",
            },
        )
        entry = Entry(
            journal,
            date=datetime.datetime(2020, 10, 20, 16, 59),
            text="A title @tag\n\nBody line @tag",
        )

        output = FancyExporter.export_entry(entry)

        assert Fore.BLUE in output
        assert Fore.GREEN in output
        assert Fore.WHITE in output
        assert Fore.YELLOW in output

    def test_colors_do_not_change_layout(self):
        date = datetime.datetime(2020, 10, 20, 16, 59)
        text = "A title @tag\n\nBody line @tag"
        plain_journal = Journal("test", timeformat="%Y-%m-%d %H:%M", linewrap=40)
        colored_journal = Journal(
            "test",
            timeformat="%Y-%m-%d %H:%M",
            linewrap=40,
            colors={
                "date": "BLUE",
                "title": "GREEN",
                "body": "WHITE",
                "tags": "YELLOW",
            },
        )

        plain = FancyExporter.export_entry(Entry(plain_journal, date=date, text=text))
        colored = FancyExporter.export_entry(
            Entry(colored_journal, date=date, text=text)
        )

        assert re.sub(r"\x1b\[[0-9;]*m", "", colored) == plain

    def test_too_small_linewrap(self, datestr):
        journal = "test_journal"
        content = build_card_header(datestr)

        total_linewrap = 12

        with pytest.raises(JrnlException):
            check_provided_linewrap_viability(total_linewrap, [content], journal)


class TestYaml:
    @mock.patch("builtins.open")
    def test_export_to_nonexisting_folder(self, mock_open):
        with pytest.raises(JrnlException):
            YAMLExporter.write_file("journal", "non-existing-path")
        mock_open.assert_not_called()
