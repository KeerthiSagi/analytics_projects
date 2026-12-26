"""Compares the app's answer with the correct one."""

from __future__ import annotations

import math
from itertools import permutations

import pandas as pd

MONTHS = {"may": 5, "june": 6, "july": 7, "2026-05": 5, "2026-06": 6, "2026-07": 7}


def _value(v):
    if v is None or (not isinstance(v, (list, dict)) and pd.isna(v)):
        return None
    if isinstance(v, bool):
        return v
    try:
        return float(v)
    except (TypeError, ValueError):
        pass
    text = str(v).strip()
    if text.endswith(" 00:00:00"):
        text = text[:10]
    return MONTHS.get(text.lower(), text)


def _same(got, want) -> bool:
    if got == want:
        return True
    if isinstance(got, float) and isinstance(want, (int, float)):
        return math.isclose(got, want, abs_tol=0.051 if want != int(want) else 0)
    # The first day of a month stands for the month.
    return isinstance(got, str) and isinstance(want, (int, float)) and got.startswith("2026-") \
        and got.endswith("-01") and float(got[5:7]) == want


def matches(got: pd.DataFrame, want: pd.DataFrame) -> bool:
    """True if the correct columns are all in the answer, with the same rows in any order.

    Extra columns are fine. When one row is asked for, a longer list passes only if that row is first.
    """
    if got is None or got.empty or len(got.columns) < len(want.columns) or len(got.columns) > 8:
        return False
    g = [[_value(v) for v in row] for row in got.itertuples(index=False)]
    w = [[_value(v) for v in row] for row in want.itertuples(index=False)]
    if len(w) == 1 and len(want.columns) > 1:
        g = g[:1]
    if len(g) != len(w):
        return False
    for columns in permutations(range(len(got.columns)), len(want.columns)):
        left = [[row[c] for c in columns] for row in g]
        rest = list(w)
        for row in left:
            hit = next((r for r in rest if all(_same(a, b) for a, b in zip(row, r))), None)
            if hit is None:
                break
            rest.remove(hit)
        if not rest:
            return True
    return False
