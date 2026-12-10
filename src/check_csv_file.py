"""Check that a raw data file is a usable comma-separated .csv file."""

import os


def check_csv_file(path):
    """Stop if a file is not a non-empty, comma-separated .csv file.

    This is the first data validation check: it runs on each raw file before
    the file is read, so that a wrong file format is caught with a clear
    message instead of a confusing error later. It checks the format of the
    file only, not its contents. A file with a header and no rows passes.

    Parameters
    ----------
    path : str or os.PathLike
        Path to the file to check.

    Returns
    -------
    None
        Nothing is returned when the file passes every check.

    Raises
    ------
    TypeError
        If ``path`` is not a string or a path object.
    FileNotFoundError
        If ``path`` is not an existing file.
    ValueError
        If the file name does not end in ``.csv`` (in any capitalisation),
        if the file is empty, or if the first line is not separated by commas.

    Examples
    --------
    >>> check_csv_file("data/raw/members.csv")
    """
    if not isinstance(path, (str, os.PathLike)):
        raise TypeError("path must be a string or a path.")
    path = os.fspath(path)

    if not os.path.isfile(path):
        raise FileNotFoundError(f"{path} does not exist.")
    if not path.lower().endswith(".csv"):
        raise ValueError(f"{path} is not a .csv file.")
    if os.path.getsize(path) == 0:
        raise ValueError(f"{path} is empty.")
    with open(path, encoding="utf-8") as file:
        header = file.readline()
    if "," not in header:
        raise ValueError(f"The header of {path} is not separated by commas.")
