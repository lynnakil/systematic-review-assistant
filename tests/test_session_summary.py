import pandas as pd

from review_assistant.session_summary import summarize_session


def test_counts_are_correct():
    papers = pd.DataFrame({"record_id": list("ABCDEF")})
    clean = pd.DataFrame({"record_id": list("ACE")})
    decisions = [
        {"paper1": "A", "paper2": "B", "decision": "same"},
        {"paper1": "C", "paper2": "E", "decision": "different"},
    ]
    counts = summarize_session(papers, clean, duplicates_removed=2, review_decisions=decisions)
    assert counts == {
        "imported": 6,
        "removed_automatically": 2,
        "pairs_decided_by_user": 2,
        "removed_by_user": 1,
        "papers_left": 3,
    }


def test_no_decisions():
    papers = pd.DataFrame({"record_id": list("AB")})
    counts = summarize_session(papers, papers, duplicates_removed=0, review_decisions=[])
    assert counts["removed_by_user"] == 0
    assert counts["papers_left"] == 2