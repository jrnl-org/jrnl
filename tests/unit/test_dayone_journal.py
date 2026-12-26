import plistlib
from datetime import datetime

import pytest

from jrnl.journals.DayOneJournal import DayOne


@pytest.mark.parametrize(
    ("utc_time", "local_time", "fold"),
    [
        ("2022-03-13T07:59", "2022-03-12T23:59", 0),
        ("2022-03-13T10:00", "2022-03-13T03:00", 0),
        ("2022-11-06T08:30", "2022-11-06T01:30", 0),
        ("2022-11-06T09:30", "2022-11-06T01:30", 1),
    ],
)
def test_dayone_reads_creation_date_across_dst(tmp_path, utc_time, local_time, fold):
    entry = {
        "Time Zone": "America/Los_Angeles",
        "Creation Date": datetime.fromisoformat(utc_time),
        "Entry Text": "A journal entry",
        "Starred": False,
        "UUID": "77B3769AA6F4412DB63EA8FF53797320",
    }
    (tmp_path / "entry.doentry").write_bytes(plistlib.dumps(entry))

    journal = DayOne(journal=str(tmp_path)).open()

    assert journal.entries[0].date == datetime.fromisoformat(local_time)
    assert journal.entries[0].date.fold == fold
