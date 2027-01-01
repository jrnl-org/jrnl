# Copyright © 2012-2023 jrnl contributors
# License: https://www.gnu.org/licenses/gpl-3.0.html

import pytest

from jrnl.upgrade import is_old_version


@pytest.mark.parametrize(
    ("contents", "legacy"),
    [
        ('{"version": "v4.1"}', False),
        ('{"version": "v2.0"}', False),
        ('{"version": "v10.0"}', False),
        ('{"version": 2.0}', False),
        ('{"version": "v1.9.5"}', True),
        ("version: v1.9.5\n", True),
        ("version: v4.1\n", False),
        ('{"journals": {}}', True),
        ("journals: {}\n", False),
    ],
)
def test_is_old_version(tmp_path, contents, legacy):
    config_path = tmp_path / "jrnl.yaml"
    config_path.write_text(contents, encoding="utf-8")

    assert is_old_version(str(config_path)) is legacy
