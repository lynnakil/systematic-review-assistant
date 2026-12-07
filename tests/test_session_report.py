import json

import pandas as pd

from review_assistant.app_settings import DEFAULT_SETTINGS, load_app_settings
from review_assistant.exports import export_session_json
from review_assistant.session_summary import report_extras


def test_settings_file_is_created_with_defaults(tmp_path):
    path = tmp_path / "settings.json"
    settings = load_app_settings(path)
    assert path.exists()
    assert settings == DEFAULT_SETTINGS


def test_saved_settings_are_kept(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"random_seed": 7}))
    settings = load_app_settings(path)
    assert settings["random_seed"] == 7
    assert settings["title_similarity_review"] == 80  


def test_report_extras_include_agreement_and_prisma():
    agreement = {"records": 2, "cohens_kappa": float("nan"), "disagreement_record_ids": []}
    decisions = pd.DataFrame({"record_id": ["A", "B"], "title": ["a", "b"],
                              "reviewer_1": ["include", "include"], "reviewer_2": ["include", "include"]})
    extras = report_extras(agreement, decisions, {"identified": 2}, {"python_version": "3.12"})
    assert extras["reviewer_agreement"]["cohens_kappa"] is None   
    assert extras["screening_decisions"][0] == {"record_id": "A", "reviewer_1": "include", "reviewer_2": "include"}
    assert extras["prisma_counts"] == {"identified": 2}


def test_report_extras_without_optional_parts():
    extras = report_extras(None, None, None, {"python_version": "3.12"})
    assert set(extras) == {"run_information"}


def test_extra_sections_are_written_to_json(tmp_path):
    path = tmp_path / "report.json"
    export_session_json(path, ["a.nbib"], {}, {}, [], [], [], extra={"prisma_counts": {"identified": 3}})
    report = json.loads(path.read_text())
    assert report["prisma_counts"] == {"identified": 3}
    assert report["files_loaded"] == ["a.nbib"]