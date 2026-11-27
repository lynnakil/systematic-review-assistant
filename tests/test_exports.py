import json
import pandas as pd

from review_assistant.exports import (
    export_clean_csv,
    export_session_json
)


def test_export_clean_csv(tmp_path):
    papers = pd.DataFrame([
        {"record_id": "P0001", "title": "Test Paper"}
    ])

    filepath = tmp_path / "clean.csv"
    export_clean_csv(papers, filepath)

    loaded = pd.read_csv(filepath)

    assert len(loaded) == 1
    assert loaded.iloc[0]["title"] == "Test Paper"


def test_export_session_json(tmp_path):
    filepath = tmp_path / "session.json"

    matches = pd.DataFrame([
        {
            "paper1": "P0001",
            "paper2": "S0001",
            "status": "Confirmed duplicate"
        }
    ])

    export_session_json(
        filepath=filepath,
        files_loaded=["pubmed.nbib"],
        settings={"fuzzy_threshold": 80},
        counts={"imported": 2, "removed": 1},
        duplicate_matches=matches,
        pending_review=[],
        review_decisions=[]
    )

    with open(filepath, encoding="utf-8") as f:
        report = json.load(f)

    assert report["counts"]["removed"] == 1
    assert len(report["duplicate_matches"]) == 1
    assert report["files_loaded"] == ["pubmed.nbib"]
