# Copyright © 2012-2023 jrnl contributors
# License: https://www.gnu.org/licenses/gpl-3.0.html

import logging
import os
from textwrap import TextWrapper
from typing import TYPE_CHECKING

from jrnl.color import colorize
from jrnl.color import get_color
from jrnl.color import highlight_tags_with_background_color
from jrnl.exception import JrnlException
from jrnl.messages import Message
from jrnl.messages import MsgStyle
from jrnl.messages import MsgText
from jrnl.plugins.text_exporter import TextExporter

if TYPE_CHECKING:
    from jrnl.journals import Entry
    from jrnl.journals import Journal


class FancyExporter(TextExporter):
    """This Exporter converts entries and journals into text with unicode boxes."""

    names = ["fancy", "boxed"]
    extension = "txt"

    # Top border of the card
    border_a = "┎"
    border_b = "─"
    border_c = "╮"
    border_d = "╘"
    border_e = "═"
    border_f = "╕"

    border_g = "┃"
    border_h = "│"
    border_i = "┠"
    border_j = "╌"
    border_k = "┤"
    border_l = "┖"
    border_m = "┘"

    @classmethod
    def export_entry(cls, entry: "Entry") -> str:
        """Returns a fancy unicode representation of a single entry."""
        config = entry.journal.config
        date_str = entry.date.strftime(config["timeformat"])
        date_color = get_color(config, "date")
        title_color = get_color(config, "title")
        body_color = get_color(config, "body")
        indent = cls.border_g + " "

        if config["linewrap"]:
            linewrap = config["linewrap"]

            if linewrap == "auto":
                try:
                    linewrap = os.get_terminal_size().columns
                except OSError:
                    logging.debug(
                        "Can't determine terminal size automatically 'linewrap': '%s'",
                        entry.journal.config["linewrap"],
                    )
                    linewrap = 79
        else:
            linewrap = 79

        def colorized_line(line: str, color: str, is_title: bool = False) -> str:
            prefix = indent if line.startswith(indent) else ""
            content = line[len(prefix) :]
            if config["highlight"]:
                content = highlight_tags_with_background_color(
                    entry, content, color, is_title=is_title
                )
            else:
                content = colorize(content, color, bold=is_title)
            return prefix + content

        initial_linewrap = max((1, linewrap - len(date_str) - 2))
        body_linewrap = linewrap - 2
        card = [
            cls.border_a + cls.border_b * (initial_linewrap) + cls.border_c + date_str
        ]
        check_provided_linewrap_viability(linewrap, card, entry.journal.name)
        colored_card = [
            cls.border_a
            + cls.border_b * (initial_linewrap)
            + cls.border_c
            + colorize(date_str, date_color, bold=True)
        ]

        w = TextWrapper(
            width=initial_linewrap,
            initial_indent=indent,
            subsequent_indent=indent,
        )

        title_lines = w.wrap(entry.title) or [""]
        card.append(
            title_lines[0].ljust(initial_linewrap + 1)
            + cls.border_d
            + cls.border_e * (len(date_str) - 1)
            + cls.border_f
        )
        colored_card.append(
            colorized_line(title_lines[0], title_color, is_title=True)
            + " " * (initial_linewrap + 1 - len(title_lines[0]))
            + cls.border_d
            + cls.border_e * (len(date_str) - 1)
            + cls.border_f
        )
        w.width = body_linewrap
        if len(title_lines) > 1:
            for line in w.wrap(
                " ".join(
                    [
                        title_line[len(w.subsequent_indent) :]
                        for title_line in title_lines[1:]
                    ]
                )
            ):
                card.append(line.ljust(body_linewrap + 1) + cls.border_h)
                colored_card.append(
                    colorized_line(line, title_color, is_title=True)
                    + " " * (body_linewrap + 1 - len(line))
                    + cls.border_h
                )
        if entry.body:
            card.append(cls.border_i + cls.border_j * body_linewrap + cls.border_k)
            colored_card.append(card[-1])
            for line in entry.body.splitlines():
                body_lines = w.wrap(line) or [cls.border_g]
                for body_line in body_lines:
                    card.append(body_line.ljust(body_linewrap + 1) + cls.border_h)
                    colored_card.append(
                        colorized_line(body_line, body_color)
                        + " " * (body_linewrap + 1 - len(body_line))
                        + cls.border_h
                    )
        card.append(cls.border_l + cls.border_b * body_linewrap + cls.border_m)
        colored_card.append(card[-1])
        return "\n".join(colored_card)

    @classmethod
    def export_journal(cls, journal) -> str:
        """Returns a unicode representation of an entire journal."""
        return "\n".join(cls.export_entry(entry) for entry in journal)


def check_provided_linewrap_viability(
    linewrap: int, card: list[str], journal: "Journal"
):
    if len(card[0]) > linewrap:
        width_violation = len(card[0]) - linewrap
        raise JrnlException(
            Message(
                MsgText.LineWrapTooSmallForDateFormat,
                MsgStyle.NORMAL,
                {
                    "config_linewrap": linewrap,
                    "columns": width_violation,
                    "journal": journal,
                },
            )
        )
