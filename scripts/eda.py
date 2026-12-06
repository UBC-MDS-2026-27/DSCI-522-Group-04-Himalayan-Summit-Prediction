"""Make the exploratory figures and tables for the summit success report.

Reads the training set written by ``clean_split_data.py`` (the test set is
never used here) and saves:

1. the number of members who did and did not reach the summit;
2. the success rate for each level of season, hired status, expedition
   oxygen use and sex;
3. the distributions of the numeric features for each outcome;
4. the number of members and the success rate on the ten most climbed peaks.

Every figure is saved as a PNG in ``<results-to>/figures/`` and every table
as a CSV in ``<results-to>/tables/``.

Example (from the root of the repository, in the container):

    uv run python scripts/eda.py \\
        --train-data data/processed/himalaya_train.csv \\
        --results-to results
"""

from pathlib import Path

import altair as alt
import click
import numpy as np
import pandas as pd

TARGET = "success"
OUTCOME_LABELS = {True: "Summited", False: "Did not summit"}
OUTCOME_SCALE = alt.Scale(
    domain=["Summited", "Did not summit"], range=["#1b9e77", "#d95f02"]
)
BAR_COLOUR = "#7570b3"

# Categorical features shown in the success rate figure, with their titles
# and plain-English labels for their levels.
YES_NO = {True: "Yes", False: "No"}
CATEGORICAL = {
    "season": ("Season", None),
    "hired": ("Hired staff", YES_NO),
    "expedition_oxygen": ("Expedition used oxygen", YES_NO),
    "sex": ("Sex", {"M": "Male", "F": "Female"}),
}

NUMERIC_TITLES = {
    "age": "Age (years)",
    "year": "Year",
    "peak_height_m": "Peak height (m)",
    "team_size": "Team size",
    "hired_staff": "Number of hired staff",
}
# For these features, the largest 1% of values are left out of the figure so
# that the rest of the distribution is visible.
CLIP_TOP = ["team_size", "hired_staff"]
N_TOP_PEAKS = 10


def overall_rule(overall_rate, channel):
    """Dashed line at the overall success rate, along the given axis."""
    return (
        alt.Chart(pd.DataFrame({"rate": [overall_rate]}))
        .mark_rule(strokeDash=[4, 4], color="black")
        .encode(**{channel: "rate:Q"})
    )


@click.command()
@click.option(
    "--train-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the training set CSV, e.g. data/processed/himalaya_train.csv.",
)
@click.option(
    "--results-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save results in; figures/ and tables/ are created inside it.",
)
def main(train_data, results_to):
    """Make the exploratory figures and tables from the training set."""
    train_df = pd.read_csv(train_data)
    figures = Path(results_to) / "figures"
    tables = Path(results_to) / "tables"
    for folder in (figures, tables):
        folder.mkdir(parents=True, exist_ok=True)

    overall_rate = train_df[TARGET].mean()

    # 1. Class balance -------------------------------------------------------
    balance = (
        train_df[TARGET]
        .map(OUTCOME_LABELS)
        .value_counts()
        .rename_axis("outcome")
        .reset_index(name="members")
    )
    balance["proportion"] = balance["members"] / balance["members"].sum()
    balance.to_csv(tables / "eda_class_balance.csv", index=False)

    alt.Chart(balance).mark_bar().encode(
        x=alt.X("members:Q", title="Number of members"),
        y=alt.Y("outcome:N", title=None, sort="-x"),
        color=alt.Color("outcome:N", scale=OUTCOME_SCALE, legend=None),
    ).properties(width=450, height=80).save(
        figures / "eda_class_balance.png", scale_factor=2
    )

    # 2. Success rate by categorical feature ---------------------------------
    rate_tables = []
    rate_charts = []
    for column, (title, labels) in CATEGORICAL.items():
        rates = (
            train_df.groupby(column)[TARGET]
            .agg(success_rate="mean", members="size")
            .reset_index()
            .rename(columns={column: "level"})
        )
        if labels is not None:
            rates["level"] = rates["level"].map(labels)
        rates.insert(0, "feature", title)
        rate_tables.append(rates)

        bars = (
            alt.Chart(rates)
            .mark_bar(color=BAR_COLOUR)
            .encode(
                x=alt.X("level:N", title=title, sort="-y", axis=alt.Axis(labelAngle=0)),
                y=alt.Y(
                    "success_rate:Q",
                    title="Success rate",
                    scale=alt.Scale(domain=[0, 1]),
                    axis=alt.Axis(format="%"),
                ),
            )
        )
        rate_charts.append(
            (bars + overall_rule(overall_rate, "y")).properties(width=180, height=180)
        )

    pd.concat(rate_tables).to_csv(tables / "eda_success_rates.csv", index=False)
    alt.concat(*rate_charts, columns=2).save(
        figures / "eda_success_rates.png", scale_factor=2
    )

    # 3. Numeric feature distributions by outcome ----------------------------
    numeric_charts = []
    for column, title in NUMERIC_TITLES.items():
        values = train_df[column].dropna()
        upper = values.quantile(0.99) if column in CLIP_TOP else values.max()
        edges = np.histogram_bin_edges(values, bins=25, range=(values.min(), upper))
        frames = []
        for outcome, group in train_df.groupby(TARGET):
            density, _ = np.histogram(group[column].dropna(), bins=edges, density=True)
            frames.append(
                pd.DataFrame(
                    {
                        "value": (edges[:-1] + edges[1:]) / 2,
                        "density": density,
                        "outcome": OUTCOME_LABELS[outcome],
                    }
                )
            )
        numeric_charts.append(
            alt.Chart(pd.concat(frames))
            .mark_area(opacity=0.5, interpolate="monotone")
            .encode(
                x=alt.X(
                    "value:Q",
                    title=title,
                    scale=alt.Scale(zero=False),
                    axis=alt.Axis(format="d") if column == "year" else alt.Axis(),
                ),
                y=alt.Y("density:Q", title="Density", stack=None),
                color=alt.Color("outcome:N", scale=OUTCOME_SCALE, title="Outcome"),
            )
            .properties(width=200, height=150)
        )

    alt.concat(*numeric_charts, columns=3).configure_legend(orient="top").save(
        figures / "eda_numeric_distributions.png", scale_factor=2
    )

    # 4. The most climbed peaks ----------------------------------------------
    top_peaks = train_df["peak_name"].value_counts().head(N_TOP_PEAKS).index
    peak_summary = (
        train_df[train_df["peak_name"].isin(top_peaks)]
        .groupby("peak_name")[TARGET]
        .agg(members="size", success_rate="mean")
        .reset_index()
        .sort_values("members", ascending=False)
    )
    peak_summary.to_csv(tables / "eda_top_peaks.csv", index=False)

    peak_order = alt.EncodingSortField(field="members", order="descending")
    peak_counts = (
        alt.Chart(peak_summary)
        .mark_bar(color=BAR_COLOUR)
        .encode(
            x=alt.X("members:Q", title="Number of members"),
            y=alt.Y("peak_name:N", title=None, sort=peak_order),
        )
    )
    peak_rates = (
        alt.Chart(peak_summary)
        .mark_bar(color=BAR_COLOUR)
        .encode(
            x=alt.X(
                "success_rate:Q",
                title="Success rate",
                scale=alt.Scale(domain=[0, 1]),
                axis=alt.Axis(format="%"),
            ),
            y=alt.Y("peak_name:N", title=None, sort=peak_order, axis=None),
        )
    )
    (
        peak_counts.properties(width=250, height=250)
        | (peak_rates + overall_rule(overall_rate, "x")).properties(
            width=200, height=250
        )
    ).save(figures / "eda_top_peaks.png", scale_factor=2)

    click.echo(f"Saved the EDA figures in {figures} and tables in {tables}")


if __name__ == "__main__":
    main()
