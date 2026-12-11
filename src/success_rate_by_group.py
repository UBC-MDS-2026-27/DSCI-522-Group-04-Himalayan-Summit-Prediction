"""Summarise the success rate for each group in a data frame."""

import pandas as pd


def success_rate_by_group(df, group_col, target="success"):
    """Count the members and compute the success rate for each group.

    The rows are grouped by the values in ``group_col``. For each group, the
    function counts the rows and takes the mean of the ``target`` column,
    which is the share of rows where the target is True. Rows with a missing
    value in ``group_col`` are left out. The result is sorted from the largest
    group to the smallest.

    Parameters
    ----------
    df : pandas.DataFrame
        The data, with one row per member.
    group_col : str
        Name of the column to group by, for example ``"season"``.
    target : str, optional
        Name of the column that records the outcome, holding only True and
        False. Default ``"success"``.

    Returns
    -------
    pandas.DataFrame
        One row per group, with three columns: ``group_col``, ``members``
        (the number of rows in the group) and ``success_rate`` (the share of
        those rows where ``target`` is True, between 0 and 1).

    Raises
    ------
    TypeError
        If ``df`` is not a pandas DataFrame, or if ``target`` holds values
        other than True and False.
    ValueError
        If ``group_col`` or ``target`` is not a column of ``df``, or if
        ``df`` has no rows.

    Examples
    --------
    >>> df = pd.DataFrame(
    ...     {"season": ["Spring", "Spring", "Autumn"], "success": [True, False, True]}
    ... )
    >>> success_rate_by_group(df, "season")
       season  members  success_rate
    0  Spring        2           0.5
    1  Autumn        1           1.0
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df must be a pandas DataFrame.")
    for column in (group_col, target):
        if column not in df.columns:
            raise ValueError(f"{column} is not in the data frame.")
    if df.empty:
        raise ValueError("df has no rows.")
    if not df[target].isin([True, False]).all():
        raise TypeError(f"{target} must hold only True and False.")

    return (
        df.groupby(group_col)[target]
        .agg(members="size", success_rate="mean")
        .reset_index()
        .sort_values("members", ascending=False, kind="stable")
        .reset_index(drop=True)
    )
