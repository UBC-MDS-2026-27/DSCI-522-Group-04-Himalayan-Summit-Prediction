"""Tests for the checks in scripts/validate_data.py.

The tests build a small, valid copy of the cleaned data, break one thing at a
time, and check that the right check stops the pipeline. They cover the raw
column check (which has to run before the columns are selected) and the
checks that used to only print a warning, which must now stop as well.
"""

import os
import sys

import numpy as np
import pandas as pd
import pytest
from pandera.errors import SchemaErrors

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "scripts"))
from validate_data import (
    validate_clean_data,
    validate_raw_columns,
    validate_train_data,
)


def make_clean_data(n=300, seed=1):
    """Return a small cleaned data set that passes every check."""
    rng = np.random.default_rng(seed)
    return pd.DataFrame(
        {
            "expedition_id": [f"EXP{chr(65 + i % 26)}{10000 + i}" for i in range(n)],
            "peak_name": rng.choice(["Everest", "Lhotse", "Makalu"], n),
            "year": rng.integers(1990, 2020, n),
            "season": rng.choice(["Spring", "Autumn", "Winter", "Summer"], n),
            "sex": rng.choice(["M", "F"], n),
            "age": rng.uniform(18, 60, n).round(1),
            "citizenship": rng.choice(["Nepal", "USA", "Japan", "France"], n),
            "expedition_role": rng.choice(["climber", "leader", "h-a worker"], n),
            "hired": rng.random(n) < 0.3,
            "solo": rng.random(n) < 0.05,
            "team_size": rng.integers(1, 40, n),
            "hired_staff": rng.integers(0, 30, n),
            "expedition_oxygen": rng.random(n) < 0.5,
            "peak_height_m": rng.uniform(6000, 8800, n).round(0),
            "success": rng.random(n) < 0.45,
        }
    )


def assert_check_failed(error, message):
    """Check that a failed check's error message contains the given text."""
    messages = list(error.value.failure_cases["check"])
    assert any(message in str(m) for m in messages), messages


# Raw column check.


def test_raw_table_with_all_required_columns_passes():
    table = pd.DataFrame({"peak_id": ["EVER"], "height_metres": [8850]})
    result = validate_raw_columns(table, ["peak_id", "height_metres"], "peaks")
    assert result.equals(table)


def test_raw_table_with_extra_columns_in_any_order_passes():
    table = pd.DataFrame(
        {"climbing_status": ["Climbed"], "height_metres": [8850], "peak_id": ["EVER"]}
    )
    validate_raw_columns(table, ["peak_id", "height_metres"], "peaks")


def test_raw_check_with_no_required_columns_passes():
    validate_raw_columns(pd.DataFrame({"a": [1]}), [], "peaks")


def test_error_if_a_raw_column_is_missing():
    table = pd.DataFrame({"peak_id": ["EVER"]})
    with pytest.raises(ValueError, match=r"peaks table is missing.*height_metres"):
        validate_raw_columns(table, ["peak_id", "height_metres"], "peaks")


def test_error_lists_every_missing_raw_column():
    table = pd.DataFrame({"year": [2000]})
    with pytest.raises(ValueError, match=r"members table is missing.*age.*sex"):
        validate_raw_columns(table, ["year", "age", "sex"], "members")


def test_error_if_a_raw_column_was_renamed():
    table = pd.DataFrame({"peak_id": ["EVER"], "height_m": [8850]})
    with pytest.raises(ValueError, match="height_metres"):
        validate_raw_columns(table, ["peak_id", "height_metres"], "peaks")


# Cleaned and training data checks.


def test_valid_data_passes_the_cleaned_data_checks():
    df = make_clean_data()
    assert validate_clean_data(df).equals(df)


def test_valid_data_passes_the_training_data_checks():
    df = make_clean_data()
    assert validate_train_data(df).equals(df)


def test_age_with_a_few_missing_values_still_passes():
    df = make_clean_data()
    df.loc[:5, "age"] = np.nan
    validate_clean_data(df)


@pytest.mark.parametrize("column", ["age", "citizenship", "expedition_role"])
def test_error_if_too_many_values_are_missing(column):
    """Used to only warn. It must stop now."""
    df = make_clean_data()
    df.loc[: len(df) // 5, column] = np.nan
    with pytest.raises(SchemaErrors) as error:
        validate_clean_data(df)
    assert_check_failed(error, "values are missing")


def test_error_if_levels_differ_only_by_case():
    """Used to only warn. It must stop now."""
    df = make_clean_data()
    df.loc[:20, "citizenship"] = "NEPAL"
    with pytest.raises(SchemaErrors) as error:
        validate_clean_data(df)
    assert_check_failed(error, "differ only by case")


def test_error_if_the_success_rate_is_unusual():
    """Used to only warn. It must stop now."""
    df = make_clean_data()
    df["success"] = np.arange(len(df)) < 0.9 * len(df)
    with pytest.raises(SchemaErrors) as error:
        validate_train_data(df)
    assert_check_failed(error, "success rate is outside")


def test_error_if_two_features_are_almost_the_same():
    """Used to only warn. It must stop now."""
    df = make_clean_data()
    df["hired_staff"] = df["team_size"]
    with pytest.raises(SchemaErrors) as error:
        validate_train_data(df)
    assert_check_failed(error, "two features have absolute correlation")


def test_error_if_a_feature_leaks_the_target():
    df = make_clean_data()
    df["hired"] = df["success"]
    with pytest.raises(SchemaErrors) as error:
        validate_train_data(df)
    assert_check_failed(error, "has leaked")


def test_error_if_the_target_has_only_one_class():
    df = make_clean_data()
    df["success"] = True
    with pytest.raises(SchemaErrors) as error:
        validate_train_data(df)
    assert_check_failed(error, "does not have both classes")
