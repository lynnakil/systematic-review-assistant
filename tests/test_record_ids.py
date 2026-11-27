import pandas as pd
from review_assistant.record_ids import assign_unique_ids


def test_assign_unique_ids():
    papers = pd.DataFrame({
        "record_id": ["P0001", "P0001", "S0001"],
        "source": ["PubMed", "PubMed", "Scopus"]
    })

    result = assign_unique_ids(papers)

    assert result["record_id"].is_unique
    assert len(result) == 3
    assert result["record_id"].tolist() == [
        "R000001", "R000002", "R000003"
    ]
    assert result["source"].tolist() == [
        "PubMed", "PubMed", "Scopus"
    ]
