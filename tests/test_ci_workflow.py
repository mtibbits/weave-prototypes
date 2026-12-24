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


def ci_filters(text):
    """{suite: marks} for the workflow's `include` entries; their `-m` replaces the pytest.ini one."""
    return dict(re.findall(r"^\s+- suite: (\S+)\s*\n\s+marks: (.+?)\s*$", text, re.M))


def filter_problems(text):
    """What is wrong with each CI filter: it must be the suite's own filter plus `not needs_gpu`."""
    problems = []
    if len(re.findall(r"\bmarks: ", text)) != len(ci_filters(text)):
        problems.append("an `include` entry is not written as `- suite:` with `marks:` on the next line")
    for suite, marks in ci_filters(text).items():
        ini = (ROOT / suite / "pytest.ini").read_text(encoding="utf-8")
        own = re.search(r'^addopts = -m "(.+)"\s*$', ini, re.M)
        expected = " and ".join(([own[1]] if own else []) + ["not needs_gpu"])
        if marks != expected:
            problems.append(f"{suite}: {marks!r}, expected {expected!r}")
        if not re.search(r"^    needs_gpu: ", ini, re.M):
            problems.append(f"{suite}: needs_gpu is not registered in its pytest.ini")
    return problems


def test_ci_filters_keep_each_suites_own():
    text = WORKFLOW.read_text(encoding="utf-8")
    assert ci_filters(text)
    assert filter_problems(text) == []

    # The same entry on blazeAhead would drop its own filter and run the Blender and stills tests.
    moved = text.replace("- suite: weave", "- suite: blazeahead")
    assert moved != text
    assert filter_problems(moved) == [
        "blazeahead: 'not needs_gpu', expected 'not slow and not stills and not needs_gpu'",
        "blazeahead: needs_gpu is not registered in its pytest.ini"]

    # An entry that ci_filters cannot read is a problem too, not one it passes over.
    reordered = text.rstrip() + "\n          - marks: not needs_gpu\n            suite: blazeahead\n"
    assert filter_problems(reordered) == [
        "an `include` entry is not written as `- suite:` with `marks:` on the next line"]
