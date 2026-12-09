import os
import sys

import pandas as pd
import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.split_by_group import split_by_group


@pytest.fixture
def members():
    """Twenty members in ten expeditions of two members each."""
    return pd.DataFrame(
        {
            "expedition_id": [f"EXP{i}" for i in range(10) for _ in range(2)],
            "age": range(20),
        }
    )


# Normal cases
def test_no_group_in_both_sets(members):
    train_df, test_df = split_by_group(members, "expedition_id", 0.3, seed=1)
    assert set(train_df["expedition_id"]).isdisjoint(test_df["expedition_id"])


def test_every_row_kept_once(members):
    train_df, test_df = split_by_group(members, "expedition_id", 0.3, seed=1)
    assert len(train_df) + len(test_df) == len(members)
    assert sorted(pd.concat([train_df, test_df])["age"]) == list(range(20))


def test_test_size_is_share_of_groups(members):
    _, test_df = split_by_group(members, "expedition_id", 0.3, seed=1)
    assert test_df["expedition_id"].nunique() == 3


def test_same_seed_gives_same_split(members):
    first, _ = split_by_group(members, "expedition_id", 0.3, seed=522)
    second, _ = split_by_group(members, "expedition_id", 0.3, seed=522)
    pd.testing.assert_frame_equal(first, second)


# Edge case
def test_two_groups_gives_one_group_in_each_set():
    df = pd.DataFrame({"expedition_id": ["A", "A", "B"], "age": [30, 40, 50]})
    train_df, test_df = split_by_group(df, "expedition_id", 0.5, seed=1)
    assert train_df["expedition_id"].nunique() == 1
    assert test_df["expedition_id"].nunique() == 1


# Error cases
def test_error_if_not_a_data_frame():
    with pytest.raises(TypeError):
        split_by_group([1, 2, 3], "expedition_id")


def test_error_if_group_column_missing(members):
    with pytest.raises(ValueError, match="not in the data frame"):
        split_by_group(members, "team_id")


@pytest.mark.parametrize("test_size", [0, 1, 1.5, -0.2])
def test_error_if_test_size_out_of_range(members, test_size):
    with pytest.raises(ValueError, match="test_size"):
        split_by_group(members, "expedition_id", test_size)


def test_error_if_only_one_group():
    df = pd.DataFrame({"expedition_id": ["A", "A"], "age": [30, 40]})
    with pytest.raises(ValueError, match="at least two groups"):
        split_by_group(df, "expedition_id")
