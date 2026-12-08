
"""Normalise titles and identifiers so records can be compared."""

import re

import pandas as pd


def clean_title(title: object) -> str:
    """Lower-case a title and remove punctuation and extra spaces."""
    if pd.isna(title):
        return ""

    title = str(title).lower()
    title = re.sub(r"[^\w\s]", "", title)

    return " ".join(title.split())



def clean_doi(doi: object) -> str:
    """Lower-case a DOI and strip URL or 'doi:' prefixes."""
    if pd.isna(doi):
        return ""

    doi = str(doi).strip().lower()

    if doi in ["", "nan", "none", "null"]:
        return ""

    doi = re.sub(
        r"^(https?://(dx\.)?doi\.org/|doi:\s*)",
        "",
        doi
    )

    return doi.strip()


def clean_identifier(value: object) -> str:
    """Return an identifier such as a PMID as text, or '' if it is missing."""
    if pd.isna(value):
        return ""

    value = str(value).strip()

    if value.lower() in ["nan", "none", "null"]:
        return ""

    return value
