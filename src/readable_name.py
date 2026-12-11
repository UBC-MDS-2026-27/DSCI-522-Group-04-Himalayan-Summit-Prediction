"""Turn a feature name made by a scikit-learn preprocessor into plain English."""


def readable_name(feature_name, feature_titles, level_labels=None):
    """Turn a preprocessor feature name into a short, readable label.

    A scikit-learn column transformer names each output column
    ``<step>__<column>`` for a numeric or binary feature, or
    ``<step>__<column>_<level>`` for one level of a one-hot encoded feature,
    for example ``'pipeline-2__season_Summer'``. This function drops the step
    name, replaces the column with its title from ``feature_titles``, and,
    for a one-hot level, adds the level after a colon, so the example becomes
    ``'Season: Summer'``. A level found in ``level_labels`` is replaced by
    its label. A column not found in ``feature_titles`` is returned without
    the step name.

    Parameters
    ----------
    feature_name : str
        A feature name from ``get_feature_names_out()``, such as
        ``'pipeline-2__season_Summer'``.
    feature_titles : dict
        Maps each original column name to its plain-English title, for
        example ``{"season": "Season"}``. Columns are checked in the order of
        this dictionary, so list a column before any shorter column name that
        it starts with.
    level_labels : dict, optional
        Maps a level to a clearer label, for example
        ``{"F": "female"}``. Default ``None``, which keeps every level as it is.

    Returns
    -------
    str
        The readable label, for example ``'Season: Summer'``.

    Raises
    ------
    TypeError
        If ``feature_name`` is not a string or ``feature_titles`` is not a
        dictionary.
    ValueError
        If ``feature_name`` has no ``'__'`` separating the step name from the
        column name.

    Examples
    --------
    >>> readable_name("pipeline-2__season_Summer", {"season": "Season"})
    'Season: Summer'
    >>> readable_name("onehotencoder__solo_True", {"solo": "Solo climb"})
    'Solo climb'
    """
    if not isinstance(feature_name, str):
        raise TypeError("feature_name must be a string.")
    if not isinstance(feature_titles, dict):
        raise TypeError("feature_titles must be a dictionary.")
    if "__" not in feature_name:
        raise ValueError(
            f"'{feature_name}' has no '__', so it is not a feature name from a "
            "column transformer, such as 'pipeline-2__season_Summer'."
        )
    if level_labels is None:
        level_labels = {}

    column_part = feature_name.split("__", 1)[1]
    for column, title in feature_titles.items():
        if column_part in (column, f"{column}_True"):
            return title
        if column_part.startswith(f"{column}_"):
            level = column_part[len(column) + 1 :]
            return f"{title}: {level_labels.get(level, level)}"
    return column_part
