# Copyright © 2012-2023 jrnl contributors
# License: https://www.gnu.org/licenses/gpl-3.0.html

from textwrap import dedent
from unittest import mock

import pytest

from jrnl.exception import JrnlException
from jrnl.journals import Entry
from jrnl.plugins.fancy_exporter import check_provided_linewrap_viability
from jrnl.plugins.markdown_exporter import MarkdownExporter
from jrnl.plugins.yaml_exporter import YAMLExporter


@pytest.fixture()
def datestr():
    yield "2020-10-20 16:59"


def build_card_header(datestr):
    top_left_corner = "┎─╮"
    content = top_left_corner + datestr
    return content


class TestFancy:
    def test_too_small_linewrap(self, datestr):
        journal = "test_journal"
        content = build_card_header(datestr)

        total_linewrap = 12

        with pytest.raises(JrnlException):
            check_provided_linewrap_viability(total_linewrap, [content], journal)


@pytest.mark.parametrize(
    "exporter, multifile, heading",
    [
        (MarkdownExporter, False, "####"),
        (MarkdownExporter, True, "##"),
        (YAMLExporter, True, "##"),
    ],
)
@pytest.mark.parametrize(
    "code",
    [
        "```sh\n# comment\necho hello\n---\n@literal\n```",
        "~~~~\n~~~\n```\n# still code\n~~~~~",
        "```sh\n```\xa0\n# still code\n@literal\n``` \t",
        "~~~text\noutput\u2028~~~\n# still code\n@literal\n~~~",
    ],
    ids=["backticks", "tildes", "nonbreaking-space", "line-separator"],
)
def test_preserve_fenced_code(exporter, multifile, heading, code):
    journal = mock.Mock(config={"timeformat": "%Y-%m-%d", "tagsymbols": "@"})
    entry = Entry(journal, text=f"Example\n# Before\n{code}\n---\n# After")

    result = exporter.export_entry(entry, to_multifile=multifile)

    if exporter is YAMLExporter:
        result = dedent(result.split("body: |", 1)[1].removesuffix("..."))
    assert f"{heading} Before\n{code}\n---\n{heading} After" in result


def test_yaml_fence_indentation_after_removing_tags():
    journal = mock.Mock(config={"timeformat": "%Y-%m-%d", "tagsymbols": "@"})
    # Removing @one makes the first marker look like a fence in the output.
    entry = Entry(journal, text="Example\n@one\u2028~~~\na\u2028b\n~~~\na\u2028b\n~~~")

    body = YAMLExporter.export_entry(entry).split("body: |", 1)[1]

    assert "~~~\n\ta\u2028\tb\n\t~~~\n\ta\u2028b\n\t~~~" in body


class TestYaml:
    @mock.patch("builtins.open")
    def test_export_to_nonexisting_folder(self, mock_open):
        with pytest.raises(JrnlException):
            YAMLExporter.write_file("journal", "non-existing-path")
        mock_open.assert_not_called()
