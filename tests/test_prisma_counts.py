import pandas as pd
import pytest

from review_assistant.prisma_counts import complete_prisma_counts, prefill_from_session
from review_assistant.reviewer_tools import make_prisma_figure, validate_prisma_counts


def test_complete_counts_follow_prisma_arithmetic():
    counts = complete_prisma_counts(identified=15, duplicates_removed=5, records_excluded=1,
                                    reports_not_retrieved=3, full_text_excluded=1)
    assert counts["screened"] == 10
    assert counts["reports_sought"] == 9
    assert counts["reports_assessed"] == 6
    assert counts["studies_included"] == 5
    assert validate_prisma_counts(counts) == counts  


def test_impossible_numbers_are_rejected():
    counts = complete_prisma_counts(identified=5, duplicates_removed=1, records_excluded=10,
                                    reports_not_retrieved=0, full_text_excluded=0)
    with pytest.raises(ValueError):
        validate_prisma_counts(counts)


def test_prefill_uses_session_numbers():
    papers = pd.DataFrame({"record_id": list("ABCDEF")})
    clean = pd.DataFrame({"record_id": list("ABCD")})
    decisions = pd.DataFrame({"record_id": list("ABCD"),
                              "reviewer_1": ["include", "exclude", "exclude", "include"],
                              "reviewer_2": ["include", "exclude", "include", "include"]})
    values = prefill_from_session(papers, clean, decisions)
    assert values["identified"] == 6
    assert values["duplicates_removed"] == 2
    assert values["records_excluded"] == 1  


def test_prefill_with_nothing_loaded():
    assert prefill_from_session(None, None, None)["identified"] == 0


def test_figure_is_returned_not_saved():
    counts = complete_prisma_counts(10, 2, 3, 1, 2)
    figure = make_prisma_figure(counts)
    assert figure.axes  