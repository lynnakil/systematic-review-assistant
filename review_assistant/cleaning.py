
import re
import pandas as pd


def clean_title(title):
    if pd.isna(title):
        return ""

    title = str(title).lower()
    title = re.sub(r"[^\w\s]", "", title)

    return " ".join(title.split())



def clean_doi(doi):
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


def clean_identifier(value):
    if pd.isna(value):
        return ""

    value = str(value).strip()

    if value.lower() in ["nan", "none", "null"]:
        return ""

    return value
