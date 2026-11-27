import pandas as pd
import pytest

from review_assistant.file_checks import InvalidFileError, check_records


def make_records(titles):
    return pd.DataFrame({"record_id": [f"P{i}" for i in range(len(titles))], "title": titles})


def test_empty_file_is_rejected():
    with pytest.raises(InvalidFileError):
        check_records(make_records([]), "PubMed")


def test_file_without_titles_is_rejected():
    with pytest.raises(InvalidFileError):
        check_records(make_records(["", "   ", None]), "Scopus")


def test_records_without_title_are_dropped():
    result = check_records(make_records(["Paper A", "", "Paper B"]), "PubMed")
    assert list(result["title"]) == ["Paper A", "Paper B"]


def test_good_file_is_kept_whole():
    result = check_records(make_records(["Paper A", "Paper B"]), "Web of Science")
    assert len(result) == 2