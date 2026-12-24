"""Temporary: shows that a failing test turns its check red. Reverted in the next commit."""


def test_deliberate_failure():
    assert False, "deliberate failure for issue 44"
