import os
import sys

import pandas as pd
import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.success_rate_by_group import success_rate_by_group


@pytest.fixture
def members():
    """Six members: four in spring (three summited) and two in autumn (none)."""
    return pd.DataFrame(
        {
            "season": ["Spring", "Spring", "Spring", "Spring", "Autumn", "Autumn"],
            "success": [True, True, True, False, False, False],
        }
    )


# Normal cases
def test_counts_and_rates_are_correct(members):
    result = success_rate_by_group(members, "season")
    expected = pd.DataFrame(
        {
            "season": ["Spring", "Autumn"],
            "members": [4, 2],
            "success_rate": [0.75, 0.0],
        }
    )
    pd.testing.assert_frame_equal(result, expected)


def test_largest_group_comes_first():
    df = pd.DataFrame(
        {
            "peak_name": ["Ama Dablam", "Everest", "Everest", "Everest"],
            "success": [True, False, True, True],
        }
    )
    result = success_rate_by_group(df, "peak_name")
    assert list(result["peak_name"]) == ["Everest", "Ama Dablam"]


def test_other_target_column_can_be_used(members):
    df = members.rename(columns={"success": "summited"})
    result = success_rate_by_group(df, "season", target="summited")
    assert list(result["success_rate"]) == [0.75, 0.0]


# Edge cases
def test_one_group_gives_one_row():
    df = pd.DataFrame({"sex": ["F", "F", "F"], "success": [True, False, False]})
    result = success_rate_by_group(df, "sex")
    assert len(result) == 1
    assert result.loc[0, "success_rate"] == pytest.approx(1 / 3)


def test_rows_with_missing_group_are_left_out():
    df = pd.DataFrame(
        {"citizenship": ["Nepal", None, "Nepal"], "success": [True, True, False]}
    )
    result = success_rate_by_group(df, "citizenship")
    assert list(result["citizenship"]) == ["Nepal"]
    assert result.loc[0, "members"] == 2


# Error cases
def test_error_if_not_a_data_frame():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        success_rate_by_group([["Spring", True]], "season")


@pytest.mark.parametrize("group_col, target", [("peak", "success"), ("season", "won")])
def test_error_if_column_missing(members, group_col, target):
    with pytest.raises(ValueError, match="not in the data frame"):
        success_rate_by_group(members, group_col, target=target)


def test_error_if_data_frame_is_empty(members):
    with pytest.raises(ValueError, match="no rows"):
        success_rate_by_group(members.iloc[0:0], "season")


def test_error_if_target_is_not_true_or_false(members):
    members["success"] = ["yes", "yes", "yes", "no", "no", "no"]
    with pytest.raises(TypeError, match="only True and False"):
        success_rate_by_group(members, "season")
