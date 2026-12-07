import json

import pandas as pd
import pytest

from review_assistant.reviewer_tools import (
    calculate_agreement,
    load_settings,
    make_reviewer_sheets,
    save_settings,
    validate_prisma_counts,
)


def test_agreement_known_example():
    decisions = pd.DataFrame({
        "record_id": list("abcdefgh"),
        "reviewer_1": ["include"] * 4 + ["exclude"] * 4,
        "reviewer_2": ["include", "include", "exclude", "include", "exclude", "exclude", "include", "exclude"],
    })
    result = calculate_agreement(decisions)
    assert result["records"] == 8
    assert result["percent_agreement"] == 75.0
    assert result["cohens_kappa"] == pytest.approx(0.5)
    assert result["disagreement_record_ids"] == ["c", "g"]


def test_agreement_rejects_unfinished_decisions():
    decisions = pd.DataFrame({"record_id": ["a"], "reviewer_1": ["include"], "reviewer_2": [""]})
    with pytest.raises(ValueError, match="completed"):
        calculate_agreement(decisions)


def test_make_reviewer_sheet(tmp_path):
    path = make_reviewer_sheets(pd.DataFrame({"record_id": ["R1"], "title": ["A study"]}), tmp_path / "review.xlsx")
    first = pd.read_excel(path, sheet_name="Reviewer 1")
    second = pd.read_excel(path, sheet_name="Reviewer 2")
    assert list(first.columns) == ["record_id", "title", "decision (include/exclude)", "notes"]
    assert pd.isna(first.loc[0, "decision (include/exclude)"])
    assert first.equals(second)


def test_settings_round_trip(tmp_path):
    path = save_settings({"random_seed": 31, "threshold": 80}, tmp_path / "settings.json")
    assert load_settings(path) == json.loads(path.read_text())


def test_prisma_counts_validate_and_reject_inconsistent_numbers():
    counts = {"identified": 10, "duplicates_removed": 2, "screened": 8,
              "records_excluded": 3, "reports_sought": 5,
              "reports_not_retrieved": 1, "reports_assessed": 4,
              "full_text_excluded": 2, "studies_included": 2}
    assert validate_prisma_counts(counts)["studies_included"] == 2
    counts["screened"] = 7
    with pytest.raises(ValueError, match="screened"):
        validate_prisma_counts(counts)
