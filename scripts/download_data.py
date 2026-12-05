"""Download the raw Himalayan expedition data.

Downloads the members, expeditions and peaks tables from the TidyTuesday
repository (2020-09-22) and saves unmodified copies as CSV files, so that
every later step starts from the same raw data.

Example (from the root of the repository):

    python scripts/download_data.py \
        --url https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2020/2020-09-22/ \
        --write-to data/raw
"""

import os
import urllib.request

import click

# The three tables used in the analysis: one row per expedition member,
# one per expedition and one per peak.
TABLES = ["members", "expeditions", "peaks"]


@click.command()
@click.option(
    "--url",
    type=str,
    required=True,
    help="Base URL of the folder that holds members.csv, expeditions.csv and peaks.csv.",
)
@click.option(
    "--write-to",
    type=str,
    required=True,
    help="Folder to save the raw CSV files in, for example data/raw.",
)
def main(url, write_to):
    """Download the three raw data tables and save them unmodified."""
    os.makedirs(write_to, exist_ok=True)
    base_url = url if url.endswith("/") else url + "/"

    for name in TABLES:
        destination = os.path.join(write_to, f"{name}.csv")
        urllib.request.urlretrieve(f"{base_url}{name}.csv", destination)
        click.echo(f"Saved {destination}")


if __name__ == "__main__":
    main()
