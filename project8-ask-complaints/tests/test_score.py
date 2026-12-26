import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "evals"))
from score import matches  # noqa: E402


def table(*rows):
    return pd.DataFrame(list(rows))


def test_same_answer_in_another_shape():
    assert matches(table(("x", "Chase", 5)), table(("Chase", 5)))
    assert matches(table((5, "Chase")), table(("Chase", 5)))
    assert matches(table(("B", 1), ("A", 2)), table(("A", 2), ("B", 1)))
    assert matches(table(("May", 3), ("June", 4)), table((5, 3), (6, 4)))
    assert matches(table((pd.Timestamp("2026-05-01"), 3)), table((5, 3)))


def test_longer_list_passes_only_with_the_right_first_row():
    assert matches(table(("A", 9), ("B", 5)), table(("A", 9)))
    assert not matches(table(("B", 5), ("A", 9)), table(("A", 9)))


def test_wrong_answers():
    assert not matches(table((28.7,)), table((28.5,)))
    assert not matches(table((0.285,)), table((28.5,)))
    assert not matches(table((100,)), table((101,)))
    assert not matches(table(("A", 1), ("B", 2)), table(("A", 1), ("B", 2), ("C", 3)))
    assert not matches(None, table((1,)))
