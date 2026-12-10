import os
import sys

import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.check_csv_file import check_csv_file


def write_file(folder, name, text):
    """Write ``text`` to a file called ``name`` in ``folder`` and return its path."""
    path = folder / name
    path.write_text(text, encoding="utf-8")
    return path


# Normal cases
def test_valid_csv_file_passes(tmp_path):
    path = write_file(tmp_path, "members.csv", "expedition_id,age\nEVER01,30\n")
    assert check_csv_file(str(path)) is None


def test_path_object_is_accepted(tmp_path):
    path = write_file(tmp_path, "peaks.csv", "peak_id,height_metres\nEVER,8849\n")
    assert check_csv_file(path) is None


# Edge cases
def test_header_only_file_passes(tmp_path):
    path = write_file(tmp_path, "members.csv", "expedition_id,age\n")
    assert check_csv_file(path) is None


def test_capital_letters_in_extension_pass(tmp_path):
    path = write_file(tmp_path, "MEMBERS.CSV", "expedition_id,age\nEVER01,30\n")
    assert check_csv_file(path) is None


# Error cases
def test_error_if_file_does_not_exist(tmp_path):
    with pytest.raises(FileNotFoundError, match="does not exist"):
        check_csv_file(tmp_path / "nope.csv")


def test_error_if_path_is_a_folder(tmp_path):
    with pytest.raises(FileNotFoundError):
        check_csv_file(tmp_path)


def test_error_if_not_a_csv_file(tmp_path):
    path = write_file(tmp_path, "members.txt", "expedition_id,age\nEVER01,30\n")
    with pytest.raises(ValueError, match="not a .csv file"):
        check_csv_file(path)


def test_error_if_file_is_empty(tmp_path):
    path = write_file(tmp_path, "members.csv", "")
    with pytest.raises(ValueError, match="is empty"):
        check_csv_file(path)


@pytest.mark.parametrize("header", ["expedition_id;age", "expedition_id\tage", "id"])
def test_error_if_header_is_not_comma_separated(tmp_path, header):
    path = write_file(tmp_path, "members.csv", f"{header}\nEVER01;30\n")
    with pytest.raises(ValueError, match="not separated by commas"):
        check_csv_file(path)


@pytest.mark.parametrize("path", [None, 42, ["members.csv"]])
def test_error_if_path_is_not_a_string_or_path(path):
    with pytest.raises(TypeError):
        check_csv_file(path)
