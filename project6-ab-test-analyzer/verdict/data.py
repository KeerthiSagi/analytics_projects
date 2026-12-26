"""Load and validate the Cookie Cats experiment data."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "cookie_cats.csv"

CONTROL = "gate_30"
TREATMENT = "gate_40"
COLUMNS = ["userid", "version", "sum_gamerounds", "retention_1", "retention_7"]

# One player is recorded with 49,854 rounds in 14 days, about 2.5 rounds every
# minute without a break. The next highest player has 2,961.
OUTLIER_ROUNDS = 10_000


class DataValidationError(ValueError):
    """The file does not look like the experiment this app analyses."""


def validate(df: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        raise DataValidationError(f"Missing columns: {', '.join(missing)}")
    if df[COLUMNS].isna().any().any():
        raise DataValidationError("The data contains missing values.")
    if df["userid"].duplicated().any():
        raise DataValidationError("Some players appear more than once.")
    if set(df["version"].unique()) != {CONTROL, TREATMENT}:
        raise DataValidationError(f"Expected exactly two groups: {CONTROL} and {TREATMENT}.")
    if (df["sum_gamerounds"] < 0).any():
        raise DataValidationError("Game rounds cannot be negative.")
    for column in ("retention_1", "retention_7"):
        if not pd.api.types.is_bool_dtype(df[column]):
            raise DataValidationError(f"{column} must contain only True and False.")
    return df[COLUMNS]


def load_data(path: Path | str = DATA_PATH) -> pd.DataFrame:
    return validate(pd.read_csv(path))
