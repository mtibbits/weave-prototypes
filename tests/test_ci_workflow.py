"""Every folder with its own pytest.ini is a suite that .github/workflows/tests.yml runs on each pull request."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "tests.yml"


def workflow_suites(text):
    """The names in the workflow's one `suite: [...]` matrix line."""
    lines = re.findall(r"^\s+suite: \[(.+)\]\s*$", text, re.M)
    assert len(lines) == 1, f"expected one `suite: [...]` line in the workflow, found {len(lines)}"
    return [name.strip() for name in lines[0].split(",")]


def suite_folders(root):
    return {ini.parent.name for ini in root.glob("*/pytest.ini")}


def missing_suites(text, folders):
    return folders - set(workflow_suites(text))


def test_every_suite_folder_is_in_the_workflow():
    text = WORKFLOW.read_text(encoding="utf-8")
    folders = suite_folders(ROOT)

    assert {"blazeahead", "coalesce", "weave"} <= folders
    assert missing_suites(text, folders) == set()
    assert "root" in workflow_suites(text)


@pytest.mark.parametrize("folder", ["blazeahead", "coalesce", "weave"])
def test_a_suite_missing_from_the_workflow_is_reported(folder):
    text = WORKFLOW.read_text(encoding="utf-8")
    edited = text.replace(f", {folder}", "", 1)

    assert edited != text
    assert missing_suites(edited, suite_folders(ROOT)) == {folder}
