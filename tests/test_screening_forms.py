import pandas as pd
import pytest
from openpyxl import Workbook

from review_assistant.screening_forms import (
    combine_reviewers,
    interpret_kappa,
    read_reviewer_decisions,
)


def make_team_form(path, decisions):
    """A one-person form like the team's: instructions on top, table below."""
    wb = Workbook()
    ws = wb.active
    ws.append(["Independent paper screening form"])
    ws.append(["Fill in your own copy."])
    ws.append([])
    ws.append(["Record ID", "Title", "Abstract", "Your decision", "Reason / notes (optional)"])
    for number, decision in enumerate(decisions, start=1):
        ws.append([f"P{number:04d}", f"Paper {number}", "abstract", decision, ""])
    wb.save(path)
    return path


def test_reads_team_form_and_ignores_capitals(tmp_path):
    path = make_team_form(tmp_path / "lynn.xlsx", ["Include", " exclude ", "INCLUDE"])
    table = read_reviewer_decisions(path)
    assert list(table["decision"]) == ["include", "exclude", "include"]
    assert list(table["record_id"]) == ["P0001", "P0002", "P0003"]


def test_reads_the_right_reviewer_tab(tmp_path):
    path = tmp_path / "two_tabs.xlsx"
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        pd.DataFrame({"record_id": ["R1"], "title": ["A"],
                      "decision (include/exclude)": ["include"]}).to_excel(writer, sheet_name="Reviewer 1", index=False)
        pd.DataFrame({"record_id": ["R1"], "title": ["A"],
                      "decision (include/exclude)": ["exclude"]}).to_excel(writer, sheet_name="Reviewer 2", index=False)
    assert read_reviewer_decisions(path, reviewer=2)["decision"].tolist() == ["exclude"]


def test_file_without_table_is_rejected(tmp_path):
    wb = Workbook()
    wb.active.append(["just some text"])
    wb.save(tmp_path / "bad.xlsx")
    with pytest.raises(ValueError, match="Record ID"):
        read_reviewer_decisions(tmp_path / "bad.xlsx")


def test_combine_matches_papers():
    first = pd.DataFrame({"record_id": ["A", "B"], "title": ["a", "b"], "decision": ["include", "exclude"]})
    second = pd.DataFrame({"record_id": ["B", "A"], "title": ["b", "a"], "decision": ["exclude", "exclude"]})
    combined = combine_reviewers(first, second)
    assert combined.set_index("record_id").loc["A", "reviewer_2"] == "exclude"


def test_combine_reports_missing_decision():
    first = pd.DataFrame({"record_id": ["A"], "title": ["a"], "decision": [""]})
    second = pd.DataFrame({"record_id": ["A"], "title": ["a"], "decision": ["include"]})
    with pytest.raises(ValueError, match="no decision for: A"):
        combine_reviewers(first, second)


def test_combine_reports_different_papers():
    first = pd.DataFrame({"record_id": ["A"], "title": ["a"], "decision": ["include"]})
    second = pd.DataFrame({"record_id": ["B"], "title": ["b"], "decision": ["include"]})
    with pytest.raises(ValueError, match="same papers"):
        combine_reviewers(first, second)


@pytest.mark.parametrize("kappa, label", [
    (-0.1, "poor agreement"), (0.15, "slight agreement"), (0.35, "fair agreement"),
    (0.5, "moderate agreement"), (0.615, "substantial agreement"), (0.9, "almost perfect agreement"),
])
def test_interpret_kappa(kappa, label):
    assert interpret_kappa(kappa) == label