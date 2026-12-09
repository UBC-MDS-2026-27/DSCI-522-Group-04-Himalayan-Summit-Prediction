"""Split a data frame into training and test sets by group."""

import pandas as pd
from sklearn.model_selection import GroupShuffleSplit


def split_by_group(df, group_col, test_size=0.3, seed=None):
    """Split a data frame into training and test sets, keeping each group whole.

    Every row with the same value in ``group_col`` goes to the same set, so no
    group appears in both the training and the test set. For example, all
    members of one expedition stay together.

    Parameters
    ----------
    df : pandas.DataFrame
        The data to split.
    group_col : str
        Name of the column that holds the group of each row.
    test_size : float, optional
        Proportion of the groups to put in the test set, strictly between 0
        and 1. Default 0.3.
    seed : int, optional
        Random seed, so that the split is the same every time. Default None.

    Returns
    -------
    tuple of pandas.DataFrame
        The training set and the test set, in that order.

    Raises
    ------
    TypeError
        If ``df`` is not a pandas DataFrame.
    ValueError
        If ``group_col`` is not a column of ``df``, if ``test_size`` is not
        strictly between 0 and 1, or if ``df`` has fewer than two groups.

    Examples
    --------
    >>> train_df, test_df = split_by_group(df, "expedition_id", 0.3, seed=522)
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df must be a pandas DataFrame.")
    if group_col not in df.columns:
        raise ValueError(f"Column '{group_col}' is not in the data frame.")
    if not 0 < test_size < 1:
        raise ValueError("test_size must be strictly between 0 and 1.")
    if df[group_col].nunique() < 2:
        raise ValueError("The data must have at least two groups to split.")

    splitter = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=seed)
    train_idx, test_idx = next(splitter.split(df, groups=df[group_col]))
    return df.iloc[train_idx], df.iloc[test_idx]
