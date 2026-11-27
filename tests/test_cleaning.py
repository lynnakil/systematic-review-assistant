
from review_assistant.cleaning import clean_title, clean_doi


def test_clean_title():
    assert clean_title(
        "Artificial Intelligence in Healthcare!"
    ) == "artificial intelligence in healthcare"


def test_clean_doi():
    assert clean_doi(
        "https://doi.org/10.1234/ABC"
    ) == "10.1234/abc"


def test_missing_title():
    assert clean_title(None) == ""


def test_missing_doi():
    assert clean_doi(None) == ""


def test_missing_doi_strings():
    assert clean_doi("nan") == ""
    assert clean_doi("null") == ""
    assert clean_doi("none") == ""
    assert clean_doi("  ") == ""
