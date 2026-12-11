"""Clean the raw Himalayan data and split it into training and test sets.

Reads the raw members, expeditions and peaks tables, removes every variable
recorded during or after the climb, joins each member to their expedition's
team size, hired staff and oxygen use and to the height of the peak, and keeps
expeditions from 1990 onward. It then splits the data by expedition (70%
training, 30% test) so that no expedition appears in both sets, and writes a
small summary table of the data and the split for the report.

The data is validated along the way with the checks in validate_data.py: the
raw files before they are read, the raw column names right after they are
read, the cleaned data before the split, and the training set (only) after
the split. Every check stops the script with an error when it fails, so the
training and test files are only written from data that passed every check.

Example (from the root of the repository):

    python scripts/clean_split_data.py \
        --raw-dir data/raw \
        --write-to data/processed \
        --results-to results \
        --seed 522
"""

import os
import sys

import click
import pandas as pd
from validate_data import (
    validate_clean_data,
    validate_raw_columns,
    validate_train_data,
)

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.check_csv_file import check_csv_file
from src.split_by_group import split_by_group

# Member columns recorded during or after the climb. These reveal the outcome.
LEAKY_MEMBER_COLS = [
    "highpoint_metres",
    "died",
    "death_cause",
    "death_height_metres",
    "injured",
    "injury_type",
    "injury_height_metres",
    "oxygen_used",  # whether this member actually used oxygen
]

# The columns this script needs from each raw table. They are checked as soon
# as the tables are read, before any column is selected or dropped.
RAW_COLUMNS = {
    "members": [
        "expedition_id",
        "member_id",
        "peak_id",
        "peak_name",
        "year",
        "season",
        "sex",
        "age",
        "citizenship",
        "expedition_role",
        "hired",
        "solo",
        "success",
    ]
    + LEAKY_MEMBER_COLS,
    "expeditions": ["expedition_id", "year", "members", "hired_staff", "oxygen_used"],
    "peaks": ["peak_id", "height_metres"],
}

FEATURES = [
    "year",
    "season",
    "sex",
    "age",
    "citizenship",
    "expedition_role",
    "hired",
    "solo",
    "team_size",
    "hired_staff",
    "expedition_oxygen",
    "peak_height_m",
]
TARGET = "success"


@click.command()
@click.option(
    "--raw-dir",
    type=str,
    required=True,
    help="Folder with the raw members.csv, expeditions.csv and peaks.csv files.",
)
@click.option(
    "--write-to",
    type=str,
    required=True,
    help="Folder to save himalaya_train.csv and himalaya_test.csv in.",
)
@click.option(
    "--results-to",
    type=str,
    required=True,
    help="Folder to save the data_split_summary.csv table in, for example results.",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed for the train/test split, so the split is reproducible.",
)
def main(raw_dir, write_to, results_to, seed):
    """Clean the raw data, split it by expedition and save the results."""
    # Stop early if a raw file is missing, empty or not a comma-separated CSV.
    for name in ["members", "expeditions", "peaks"]:
        check_csv_file(os.path.join(raw_dir, f"{name}.csv"))

    members = pd.read_csv(os.path.join(raw_dir, "members.csv"))
    expeditions = pd.read_csv(os.path.join(raw_dir, "expeditions.csv"))
    peaks = pd.read_csv(os.path.join(raw_dir, "peaks.csv"))

    # Stop if a raw table is missing a column we need. This has to happen
    # before the columns are selected below, otherwise it could never fail.
    for name, table in [
        ("members", members),
        ("expeditions", expeditions),
        ("peaks", peaks),
    ]:
        validate_raw_columns(table, RAW_COLUMNS[name], name)

    expedition_info = expeditions[
        ["expedition_id", "year", "members", "hired_staff", "oxygen_used"]
    ].rename(columns={"members": "team_size", "oxygen_used": "expedition_oxygen"})
    peak_info = peaks[["peak_id", "height_metres"]].rename(
        columns={"height_metres": "peak_height_m"}
    )

    himalaya = (
        members.drop(columns=LEAKY_MEMBER_COLS)
        .drop_duplicates(subset=["expedition_id", "member_id"])
        .merge(
            expedition_info,
            on=["expedition_id", "year"],
            how="left",
            validate="many_to_one",
        )
        .merge(peak_info, on="peak_id", how="left", validate="many_to_one")
        .query("year >= 1990 and season != 'Unknown'")
    )
    himalaya = himalaya[["expedition_id", "peak_name"] + FEATURES + [TARGET]]
    # Some roles differ only in capitalisation or spacing (for example
    # "Climber" and "climber"), so put every role in lowercase to merge them.
    himalaya["expedition_role"] = himalaya["expedition_role"].str.strip().str.lower()

    # Validate the cleaned data before the split: column order, types,
    # missing values, duplicates, empty rows, value ranges and category
    # levels, for every column used. Nothing is written to disk before every
    # check has passed.
    validate_clean_data(himalaya)

    # Split by expedition, so that members of one expedition are never in
    # both sets (they share a team, a route and the weather).
    train_df, test_df = split_by_group(himalaya, "expedition_id", 0.3, seed=seed)

    if not set(train_df["expedition_id"]).isdisjoint(test_df["expedition_id"]):
        raise ValueError("An expedition appears in both the training and test sets.")

    # Validate the target distribution and check for unusual correlations,
    # on the training set only, so that the test set stays unseen.
    validate_train_data(train_df)

    os.makedirs(write_to, exist_ok=True)
    train_df.to_csv(os.path.join(write_to, "himalaya_train.csv"), index=False)
    test_df.to_csv(os.path.join(write_to, "himalaya_test.csv"), index=False)

    # Size of the full data set and of each split, and the share of rows that
    # are exact duplicates of another row, for the report's Methods section.
    splits = {"all": himalaya, "train": train_df, "test": test_df}
    summary = pd.DataFrame(
        {
            "split": list(splits),
            "members": [len(df) for df in splits.values()],
            "expeditions": [df["expedition_id"].nunique() for df in splits.values()],
            "peaks": [df["peak_name"].nunique() for df in splits.values()],
            "duplicate_share": [df.duplicated().mean() for df in splits.values()],
        }
    )
    os.makedirs(results_to, exist_ok=True)
    summary.to_csv(os.path.join(results_to, "data_split_summary.csv"), index=False)

    click.echo(f"Saved the training and test sets in {write_to}")
    click.echo(summary.to_string(index=False))


if __name__ == "__main__":
    main()
