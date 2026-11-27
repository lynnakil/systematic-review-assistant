import pandas as pd

from review_assistant.review_queue import pairs_needing_review

MATCHES = pd.DataFrame({
    "paper1": ["A", "A", "C", "D"],
    "paper2": ["B", "E", "D", "F"],
    "similarity": [100, 85, 90, 97],
    "status": ["Confirmed duplicate", "Uncertain", "Identifier conflict - review", "Likely duplicate"],
})
PAPERS = pd.DataFrame({"record_id": ["A", "C", "D", "E", "F"]})  


def test_confirmed_pairs_are_not_reviewed():
    result = pairs_needing_review(MATCHES, PAPERS)
    assert "Confirmed duplicate" not in set(result["status"])


def test_review_statuses_are_returned():
    result = pairs_needing_review(MATCHES, PAPERS)
    assert len(result) == 3


def test_pairs_with_removed_paper_are_skipped():
    papers = PAPERS[PAPERS["record_id"] != "D"]
    result = pairs_needing_review(MATCHES, papers)
    assert list(zip(result["paper1"], result["paper2"])) == [("A", "E")]


def test_decided_pairs_are_skipped():
    result = pairs_needing_review(MATCHES, PAPERS, decided={("A", "E")})
    assert ("A", "E") not in set(zip(result["paper1"], result["paper2"]))


def test_no_matches_gives_empty_result():
    empty = MATCHES.iloc[0:0]
    assert pairs_needing_review(empty, PAPERS).empty
    assert pairs_needing_review(None, PAPERS).empty