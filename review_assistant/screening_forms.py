"""Read filled reviewer screening forms and prepare them for Cohen's kappa."""
from pathlib import Path

import pandas as pd

ID_HEADERS = {"record id", "record_id"}


def _clean(text) -> str:
    """Lower-case text with no extra spaces; empty string for blanks."""
    if text is None or (isinstance(text, float) and pd.isna(text)):
        return ""
    return " ".join(str(text).split()).lower()


def _find_header_row(raw: pd.DataFrame) -> int | None:
    """Return the row number holding the 'Record ID' header, or None."""
    for row_number in range(min(len(raw), 30)):
        if any(_clean(cell) in ID_HEADERS for cell in raw.iloc[row_number]):
            return row_number
    return None


def read_reviewer_decisions(path: str | Path, reviewer: int | None = None) -> pd.DataFrame:
    """Read one filled screening form.

    Works with the team's one-person form ('Record ID' ... 'Your decision')
    and with workbooks made by make_reviewer_sheets ('Reviewer 1' and
    'Reviewer 2' tabs). If ``reviewer`` is given and a matching tab exists,
    that tab is read.

    Returns a table with columns record_id, title and decision.
    """
    workbook = pd.ExcelFile(path)
    sheet_names = list(workbook.sheet_names)
    if reviewer is not None and f"Reviewer {reviewer}" in sheet_names:
        sheet_names = [f"Reviewer {reviewer}"]

    for sheet in sheet_names:
        raw = pd.read_excel(workbook, sheet_name=sheet, header=None, dtype=object)
        header_row = _find_header_row(raw)
        if header_row is None:
            continue
        headers = [_clean(cell) for cell in raw.iloc[header_row]]
        id_col = next(i for i, h in enumerate(headers) if h in ID_HEADERS)
        decision_col = next((i for i, h in enumerate(headers) if "decision" in h), None)
        if decision_col is None:
            continue
        title_col = next((i for i, h in enumerate(headers) if h == "title"), None)

        body = raw.iloc[header_row + 1:]
        titles = body.iloc[:, title_col] if title_col is not None else [""] * len(body)
        table = pd.DataFrame({
            "record_id": [str(v).strip() if _clean(v) else "" for v in body.iloc[:, id_col]],
            "title": [str(v).strip() if _clean(v) else "" for v in titles],
            "decision": [_clean(v) for v in body.iloc[:, decision_col]],
        })
        table = table[table["record_id"] != ""].reset_index(drop=True)
        if not table.empty:
            return table

    raise ValueError("No screening table was found. The file needs a 'Record ID' column "
                     "and a decision column.")


def combine_reviewers(first: pd.DataFrame, second: pd.DataFrame) -> pd.DataFrame:
    """Join two reviewers' decisions by record_id for calculate_agreement.

    Raises ValueError with a clear message if the forms cover different
    papers or if a decision is missing or not include/exclude.
    """
    for label, table in (("Reviewer 1", first), ("Reviewer 2", second)):
        missing = table.loc[table["decision"] == "", "record_id"].tolist()
        if missing:
            raise ValueError(f"{label} has no decision for: {', '.join(missing)}")
        invalid = sorted(set(table["decision"]) - {"include", "exclude"})
        if invalid:
            raise ValueError(f"{label} has decisions other than include/exclude: {', '.join(invalid)}")

    only_first = sorted(set(first["record_id"]) - set(second["record_id"]))
    only_second = sorted(set(second["record_id"]) - set(first["record_id"]))
    if only_first or only_second:
        raise ValueError("The two forms do not list the same papers. "
                         f"Only in Reviewer 1: {only_first or 'none'}. "
                         f"Only in Reviewer 2: {only_second or 'none'}.")

    combined = first[["record_id", "title", "decision"]].merge(
        second[["record_id", "decision"]], on="record_id", suffixes=("_1", "_2"))
    return combined.rename(columns={"decision_1": "reviewer_1", "decision_2": "reviewer_2"})


def interpret_kappa(kappa: float) -> str:
    """Describe a kappa value using the Landis and Koch (1977) labels."""
    if pd.isna(kappa):
        return "cannot be calculated"
    if kappa < 0:
        return "poor agreement"
    for limit, label in ((0.20, "slight"), (0.40, "fair"), (0.60, "moderate"),
                         (0.80, "substantial")):
        if kappa <= limit:
            return f"{label} agreement"
    return "almost perfect agreement"