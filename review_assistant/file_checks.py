"""Checks that an imported file really contains usable records."""
import pandas as pd


class InvalidFileError(ValueError):
    """Raised when a file does not look like a real database export."""


def check_records(records: pd.DataFrame, source: str) -> pd.DataFrame:
    """Return only records that have a title; raise InvalidFileError if none do.

    An empty or wrong file makes the importers return rows with no title,
    so a file where no record has a title is rejected.
    """
    if records.empty:
        raise InvalidFileError(f"No records were found. Is this really a {source} export?")

    titles = records["title"].fillna("").astype(str).str.strip()
    usable = records[titles != ""]

    if usable.empty:
        raise InvalidFileError(
            f"None of the records in this file have a title. Is this really a {source} export?")

    return usable.reset_index(drop=True)