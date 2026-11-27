
import pandas as pd

from review_assistant.duplicates import detect_duplicates


def make_papers(title1, title2, doi1="", doi2=""):
    return pd.DataFrame([
        {
            "record_id": "A001",
            "title": title1,
            "authors": "Smith",
            "year": 2024,
            "doi": doi1,
            "pmid": None
        },
        {
            "record_id": "A002",
            "title": title2,
            "authors": "Brown",
            "year": 2023,
            "doi": doi2,
            "pmid": None
        }
    ])


def test_missing_identifiers():
    df = make_papers(
        "Artificial Intelligence in Healthcare",
        "Climate Change and Agriculture"
    )

    matches = detect_duplicates(df)

    assert len(matches) == 0


def test_matching_doi_and_title():
    df = make_papers(
        "Artificial Intelligence in Healthcare",
        "Artificial Intelligence in Healthcare",
        "10.1234/abc",
        "10.1234/abc"
    )

    matches = detect_duplicates(df)

    assert len(matches) == 1
    assert matches.iloc[0]["status"] == "Confirmed duplicate"


def test_conflicting_titles():
    df = make_papers(
        "Artificial Intelligence in Healthcare",
        "Climate Change and Agriculture",
        "10.1234/abc",
        "10.1234/abc"
    )

    matches = detect_duplicates(df)

    assert len(matches) == 1
    assert matches.iloc[0]["status"] == "Identifier conflict - review"


from review_assistant.duplicates import remove_confirmed_duplicates


def test_remove_confirmed_duplicates():
    df = pd.DataFrame([
        {"record_id": "A001"},
        {"record_id": "A002"},
        {"record_id": "A003"}
    ])

    matches = pd.DataFrame([
        {
            "paper1": "A001",
            "paper2": "A002",
            "status": "Confirmed duplicate"
        }
    ])

    cleaned, removed = remove_confirmed_duplicates(df, matches)

    assert removed == 1
    assert len(cleaned) == 2
    assert cleaned["record_id"].tolist() == ["A001", "A003"]


def test_no_confirmed_duplicates():
    df = pd.DataFrame([
        {"record_id": "A001"},
        {"record_id": "A002"}
    ])

    matches = pd.DataFrame([
        {
            "paper1": "A001",
            "paper2": "A002",
            "status": "Uncertain"
        }
    ])

    cleaned, removed = remove_confirmed_duplicates(df, matches)

    assert removed == 0
    assert len(cleaned) == 2


from review_assistant.duplicates import apply_review_decision


def test_review_same():
    df = pd.DataFrame({
        "record_id": ["A001", "A002"]
    })

    result = apply_review_decision(
        df, "A001", "A002", "same"
    )

    assert len(result) == 1
    assert result.iloc[0]["record_id"] == "A001"


def test_review_different():
    df = pd.DataFrame({
        "record_id": ["A001", "A002"]
    })

    result = apply_review_decision(
        df, "A001", "A002", "different"
    )

    assert len(result) == 2


def test_review_invalid_decision():
    df = pd.DataFrame({
        "record_id": ["A001", "A002"]
    })

    import pytest

    with pytest.raises(ValueError):
        apply_review_decision(
            df, "A001", "A002", "maybe"
        )


def test_different_dois_require_review():
    import pandas as pd
    from review_assistant.duplicates import detect_duplicates

    papers = pd.DataFrame([
        {
            "record_id": "A",
            "title": "Artificial Intelligence in Healthcare",
            "authors": "Smith J",
            "year": "2024",
            "doi": "10.1234/abc",
            "pmid": ""
        },
        {
            "record_id": "B",
            "title": "Artificial Intelligence in Healthcare",
            "authors": "Smith J",
            "year": "2024",
            "doi": "10.9999/different",
            "pmid": ""
        }
    ])

    matches = detect_duplicates(papers)

    assert len(matches) == 1
    assert matches.iloc[0]["status"] == "Identifier conflict - review"
