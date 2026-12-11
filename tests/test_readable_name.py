import os
import sys

import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.readable_name import readable_name


@pytest.fixture
def titles():
    """A small feature_titles dictionary, like the one in the model script."""
    return {"season": "Season", "sex": "Sex", "solo": "Solo climb"}


# Normal cases
def test_one_hot_level_gets_title_and_level(titles):
    assert readable_name("pipeline-2__season_Summer", titles) == "Season: Summer"


def test_binary_column_gets_title_only(titles):
    assert readable_name("onehotencoder__solo_True", titles) == "Solo climb"


# Edge case
def test_level_label_replaces_level(titles):
    result = readable_name("pipeline-2__sex_F", titles, level_labels={"F": "female"})
    assert result == "Sex: female"


# Error case
def test_name_without_double_underscore_raises(titles):
    with pytest.raises(ValueError):
        readable_name("season_Summer", titles)
