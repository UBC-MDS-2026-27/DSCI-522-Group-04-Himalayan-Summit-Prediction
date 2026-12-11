"""Data validation checks for the cleaned Himalayan expedition data.

This module holds the checks that ``clean_split_data.py`` runs on the data
before it is used for analysis. There are three groups of checks:

1. ``check_csv_file`` (in ``src/check_csv_file.py``) runs on each raw file
   before it is read.
2. ``validate_raw_columns`` runs on each raw table right after it is read,
   before any column is selected, so a missing or renamed column is caught.
3. ``validate_clean_data`` runs on the cleaned data before the split.
4. ``validate_train_data`` runs on the training set only, after the split,
   so that no information from the test set is used.

Every check stops the pipeline (raises an error) when it fails, so the
training and test files are never written from data that failed a check.
Nothing only warns.

| Checklist item                         | Check                                   | Action |
|----------------------------------------|-----------------------------------------|--------|
| 1. Correct data file format            | raw files are non-empty comma-separated | stop   |
|                                        | .csv files                              |        |
| 2. Correct column names                | every column the script uses is in the  | stop   |
|                                        | raw tables; the cleaned data has the    |        |
|                                        | exact column names, in order            |        |
| 3. No empty observations               | no row where every value is missing     | stop   |
| 4. Missingness within threshold        | no missing values in most columns       | stop   |
|                                        | at most 5% missing in age, citizenship  | stop   |
|                                        | and expedition_role                     |        |
| 5. Correct data types                  | each column has the expected type       | stop   |
| 6. No duplicate observations           | at most 10% of rows are exact copies    | stop   |
| 7. No outliers or anomalous values     | numeric columns within plausible ranges | stop   |
| 8. Correct category levels             | season and sex only take known levels;  | stop   |
|                                        | no blank or single-valued categories    |        |
|                                        | no levels that differ only by case or   | stop   |
|                                        | spaces                                  |        |
| 9. Target follows expected             | success has both classes                | stop   |
|    distribution                        | success rate between 30% and 60%        | stop   |
| 10. No anomalous target-feature        | no feature with absolute correlation    | stop   |
|     correlations (train only)          | above 0.9 with success                  |        |
| 11. No anomalous feature-feature       | no pair of features with absolute       | stop   |
|     correlations (train only)          | correlation above 0.9                   |        |

Exact duplicate rows are allowed up to a limit because the cleaned data has
no member identifier, so two members of the same expedition with the same
age, sex, citizenship and role look identical. About 6% of rows are like this.
A much larger share would mean that a join went wrong and repeated rows.
"""

import numpy as np
import pandas as pd
import pandera.pandas as pa

TARGET = "success"

SEASONS = ["Spring", "Summer", "Autumn", "Winter"]
SEXES = ["M", "F"]

# Numeric and true/false features used in the correlation checks.
CORRELATION_FEATURES = [
    "year",
    "age",
    "team_size",
    "hired_staff",
    "peak_height_m",
    "hired",
    "solo",
    "expedition_oxygen",
]

MAX_MISSING = 0.05  # largest share of missing values allowed in a column
MAX_DUPLICATES = 0.10  # largest share of exact duplicate rows allowed
SUCCESS_RATE_RANGE = (0.30, 0.60)  # expected share of successful members
MAX_CORRELATION = 0.9  # largest absolute correlation allowed
AGE_RANGE = (0, 100)  # plausible ages, in years
PEAK_HEIGHT_RANGE = (5000, 8850)  # plausible peak heights, in metres


def _missing_share_check(max_share=MAX_MISSING):
    """Return a check that a column has at most ``max_share`` missing values."""
    return pa.Check(
        lambda s: s.isna().mean() <= max_share,
        ignore_na=False,
        name="missing_share",
        error=f"more than {max_share:.0%} of values are missing",
    )


def _no_blank_strings_check():
    """Return a check that no value in a text column is blank."""
    return pa.Check(
        lambda s: s.str.strip() != "",
        name="no_blank_text",
        error="contains blank text values",
    )


def _more_than_one_level_check():
    """Return a check that a category column has more than one level."""
    return pa.Check(
        lambda s: s.nunique() > 1,
        name="more_than_one_level",
        error="has only one category level",
    )


def _no_case_mismatch_check():
    """Return a check that no two levels differ only by case or spaces."""
    return pa.Check(
        lambda s: s.dropna().str.strip().str.lower().nunique() == s.dropna().nunique(),
        name="case_mismatch",
        error="has category levels that differ only by case or spaces",
    )


def _correlations(df):
    """Return the correlation matrix of the target and the numeric features."""
    return df[CORRELATION_FEATURES + [TARGET]].astype(float).corr()


def _max_target_correlation(df):
    """Return the largest absolute correlation between success and a feature.

    A constant column has no defined correlation (NaN), which is counted as 0
    so that it is caught by the more specific checks instead.
    """
    return _correlations(df)[TARGET].drop(TARGET).abs().fillna(0).max()


def _max_feature_correlation(df):
    """Return the largest absolute correlation between two different features.

    Undefined correlations (NaN) from constant columns are counted as 0.
    """
    corr = _correlations(df).loc[CORRELATION_FEATURES, CORRELATION_FEATURES].abs()
    off_diagonal = corr.where(~np.eye(len(corr), dtype=bool))
    return off_diagonal.fillna(0).max().max()


# Checklist items 2 to 8: run on the cleaned data, before the split.
clean_schema = pa.DataFrameSchema(
    {
        "expedition_id": pa.Column(
            str,
            pa.Check.str_matches(r"^[A-Z0-9]{4}\d{5}$"),
            nullable=False,
        ),
        "peak_name": pa.Column(str, _no_blank_strings_check(), nullable=False),
        "year": pa.Column(int, pa.Check.between(1990, 2020), nullable=False),
        "season": pa.Column(str, pa.Check.isin(SEASONS), nullable=False),
        "sex": pa.Column(str, pa.Check.isin(SEXES), nullable=False),
        "age": pa.Column(
            float,
            [pa.Check.between(*AGE_RANGE), _missing_share_check()],
            nullable=True,
        ),
        "citizenship": pa.Column(
            str,
            [
                _no_blank_strings_check(),
                _more_than_one_level_check(),
                _no_case_mismatch_check(),
                _missing_share_check(),
            ],
            nullable=True,
        ),
        "expedition_role": pa.Column(
            str,
            [
                _no_blank_strings_check(),
                _more_than_one_level_check(),
                _no_case_mismatch_check(),
                _missing_share_check(),
            ],
            nullable=True,
        ),
        "hired": pa.Column(bool, nullable=False),
        "solo": pa.Column(bool, nullable=False),
        "team_size": pa.Column(int, pa.Check.between(0, 100), nullable=False),
        "hired_staff": pa.Column(int, pa.Check.between(0, 100), nullable=False),
        "expedition_oxygen": pa.Column(bool, nullable=False),
        "peak_height_m": pa.Column(
            float, pa.Check.between(*PEAK_HEIGHT_RANGE), nullable=False
        ),
        TARGET: pa.Column(bool, nullable=False),
    },
    checks=[
        pa.Check(
            lambda df: ~df.isna().all(axis=1),
            ignore_na=False,
            name="no_empty_rows",
            error="contains a row where every value is missing",
        ),
        pa.Check(
            lambda df: df.duplicated().mean() <= MAX_DUPLICATES,
            name="duplicate_share",
            error=f"more than {MAX_DUPLICATES:.0%} of rows are exact duplicates",
        ),
    ],
    strict=True,
    ordered=True,
)

# Checklist items 9 to 11: run on the training set only, after the split.
train_schema = pa.DataFrameSchema(
    {
        TARGET: pa.Column(
            bool,
            [
                pa.Check(
                    lambda s: s.nunique() == 2,
                    name="both_classes",
                    error="success does not have both classes",
                ),
                pa.Check(
                    lambda s: SUCCESS_RATE_RANGE[0]
                    <= s.mean()
                    <= SUCCESS_RATE_RANGE[1],
                    name="success_rate",
                    error=(
                        f"success rate is outside {SUCCESS_RATE_RANGE[0]:.0%}"
                        f" to {SUCCESS_RATE_RANGE[1]:.0%}"
                    ),
                ),
            ],
            nullable=False,
        ),
    },
    checks=[
        pa.Check(
            lambda df: _max_target_correlation(df) <= MAX_CORRELATION,
            name="target_feature_correlation",
            error=(
                f"a feature has absolute correlation above {MAX_CORRELATION}"
                " with success, which suggests the target has leaked"
            ),
        ),
        pa.Check(
            lambda df: _max_feature_correlation(df) <= MAX_CORRELATION,
            name="feature_feature_correlation",
            error=(f"two features have absolute correlation above {MAX_CORRELATION}"),
        ),
    ],
)


def validate_raw_columns(df, required_columns, table_name):
    """Check that a raw table has every column the cleaning script uses.

    This must run on the table as it was read from the file, before any
    columns are selected. Once the script has picked its columns, the names
    can no longer be wrong, so a check made then could never fail.

    Parameters
    ----------
    df : pandas.DataFrame
        A raw table, exactly as read from its CSV file.
    required_columns : list of str
        The names of the columns the script needs from this table. Other
        columns are allowed.
    table_name : str
        The name of the table (for example "members"), used in the error.

    Returns
    -------
    pandas.DataFrame
        The same table, if it has every required column.

    Raises
    ------
    ValueError
        If any required column is missing. Every missing column is listed.
    """
    missing = [column for column in required_columns if column not in df.columns]
    if missing:
        raise ValueError(
            f"The raw {table_name} table is missing the columns: {missing}."
        )
    return df


def validate_clean_data(df):
    """Validate the cleaned data before it is split.

    Runs checklist items 2 to 8 (column names, empty rows, missing values,
    types, duplicates, value ranges and category levels).

    Parameters
    ----------
    df : pandas.DataFrame
        The cleaned data, with one row per expedition member.

    Returns
    -------
    pandas.DataFrame
        The same data, if every stopping check passes.

    Raises
    ------
    pandera.errors.SchemaErrors
        If any stopping check fails. Every failure is listed together.
    """
    return clean_schema.validate(df, lazy=True)


def validate_train_data(train_df):
    """Validate the training set after the split.

    Runs checklist items 9 to 11 (target distribution and the two correlation
    checks). Only the training set is passed in, so the test set stays
    unseen.

    Parameters
    ----------
    train_df : pandas.DataFrame
        The training set.

    Returns
    -------
    pandas.DataFrame
        The same data, if every stopping check passes.

    Raises
    ------
    pandera.errors.SchemaErrors
        If any stopping check fails. Every failure is listed together.
    """
    return train_schema.validate(train_df, lazy=True)
