"""Reviewer agreement, reproducibility settings, and PRISMA flow helpers.

Core functions use pandas; PRISMA rendering imports matplotlib lazily.
"""

from __future__ import annotations

import json
import platform
import random
from datetime import datetime, timezone
from pathlib import Path
from importlib import metadata

import pandas as pd

VALID_DECISIONS = {"include", "exclude"}


def make_reviewer_sheets(records: pd.DataFrame, output: str | Path) -> Path:
    """Write one independent Excel worksheet per reviewer.

    ``records`` must contain stable ``record_id`` values. The workbook keeps
    the same paper identifiers on both sheets and separate decision cells.
    """
    required = {"record_id", "title"}
    missing = required - set(records.columns)
    if missing:
        raise ValueError(f"Missing required record columns: {sorted(missing)}")
    if records["record_id"].isna().any() or records["record_id"].duplicated().any():
        raise ValueError("record_id values must be present and unique")
    columns = [c for c in ["record_id", "title", "authors", "year", "abstract"] if c in records]
    sheet = records[columns].copy()
    sheet["decision (include/exclude)"] = ""
    sheet["notes"] = ""
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        sheet.to_excel(writer, sheet_name="Reviewer 1", index=False)
        sheet.to_excel(writer, sheet_name="Reviewer 2", index=False)
    return path


def calculate_agreement(decisions: pd.DataFrame) -> dict:
    """Calculate Cohen's kappa and percent agreement for two reviewers.

    Every record must have exactly one binary include/exclude decision from
    both reviewers. Missing or non-binary decisions are rejected.
    """
    required = {"record_id", "reviewer_1", "reviewer_2"}
    missing = required - set(decisions.columns)
    if missing:
        raise ValueError(f"Missing reviewer columns: {sorted(missing)}")
    if decisions.empty:
        raise ValueError("At least one reviewed record is required")
    if decisions["record_id"].isna().any() or decisions["record_id"].duplicated().any():
        raise ValueError("Each record_id must occur exactly once")
    clean = decisions[["reviewer_1", "reviewer_2"]].apply(
        lambda col: col.astype("string").str.strip().str.lower()
    )
    if clean.isna().any().any() or (clean == "").any().any():
        raise ValueError("Every record needs two completed reviewer decisions")
    invalid = set(clean.stack().tolist()) - VALID_DECISIONS
    if invalid:
        raise ValueError(f"Decisions must be include or exclude; found: {sorted(invalid)}")

    a, b = clean["reviewer_1"], clean["reviewer_2"]
    n = len(clean)
    observed = float((a == b).mean())
    labels = ("include", "exclude")
    expected = sum(float((a == label).mean()) * float((b == label).mean()) for label in labels)
    if expected == 1.0:
        kappa = 1.0 if observed == 1.0 else float("nan")
    else:
        kappa = (observed - expected) / (1.0 - expected)
    disagreements = decisions.loc[a.ne(b), "record_id"].astype(str).tolist()
    return {
        "records": n,
        "observed_agreement": observed,
        "percent_agreement": observed * 100.0,
        "expected_agreement": expected,
        "cohens_kappa": kappa,
        "disagreement_record_ids": disagreements,
    }


def save_settings(settings: dict, filepath: str | Path) -> Path:
    """Save run settings as stable, human-readable JSON."""
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(settings, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def load_settings(filepath: str | Path) -> dict:
    """Load JSON settings and apply a saved random seed when provided."""
    settings = json.loads(Path(filepath).read_text(encoding="utf-8"))
    seed = settings.get("random_seed")
    if seed is not None:
        random.seed(int(seed))
    return settings


def run_metadata(package_version: str, settings: dict, input_files: list[str]) -> dict:
    """Return provenance to include in the exported session report."""
    dependencies = {}
    for name in ("pandas", "rapidfuzz", "openpyxl", "matplotlib"):
        try:
            dependencies[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            dependencies[name] = None
    return {
        "package_version": package_version,
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "dependency_versions": dependencies,
        "random_seed": settings.get("random_seed"),
        "settings": settings,
        "input_files": list(input_files),
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
    }


def validate_prisma_counts(counts: dict) -> dict:
    """Validate key PRISMA 2020 stage arithmetic and return normalized counts.

    Required fields: identified, duplicates_removed, screened,
    records_excluded, reports_sought, reports_not_retrieved,
    reports_assessed, full_text_excluded, studies_included.
    """
    required = (
        "identified", "duplicates_removed", "screened", "records_excluded",
        "reports_sought", "reports_not_retrieved", "reports_assessed",
        "full_text_excluded", "studies_included",
    )
    missing = set(required) - set(counts)
    if missing:
        raise ValueError(f"Missing PRISMA counts: {sorted(missing)}")
    result = {key: int(counts[key]) for key in required}
    if any(value < 0 for value in result.values()):
        raise ValueError("PRISMA counts cannot be negative")
    expected_screened = result["identified"] - result["duplicates_removed"]
    if result["screened"] != expected_screened:
        raise ValueError("screened must equal identified minus duplicates_removed")
    if result["records_excluded"] > result["screened"]:
        raise ValueError("records_excluded cannot exceed screened")
    if result["reports_sought"] != result["screened"] - result["records_excluded"]:
        raise ValueError("reports_sought must equal screened minus records_excluded")
    if result["reports_assessed"] != result["reports_sought"] - result["reports_not_retrieved"]:
        raise ValueError("reports_assessed must equal reports_sought minus reports_not_retrieved")
    if result["studies_included"] != result["reports_assessed"] - result["full_text_excluded"]:
        raise ValueError("studies_included must equal reports_assessed minus full_text_excluded")
    return result


def make_prisma_figure(counts: dict, figsize: tuple[float, float] = (8, 7)):
    """Build the PRISMA-style flow diagram and return it as a matplotlib Figure.

    The GUI shows this figure inside the app (FigureCanvasTkAgg); it does not
    open a separate window.
    """
    values = validate_prisma_counts(counts)
    try:
        from matplotlib.figure import Figure
        from matplotlib.patches import FancyBboxPatch
    except ImportError as exc:
        raise ImportError("Install matplotlib to render the PRISMA figure") from exc

    labels = [
        ("Identification", f"Records identified: {values['identified']}"),
        ("Deduplication", f"Duplicates removed: {values['duplicates_removed']}\nRecords screened: {values['screened']}"),
        ("Screening", f"Records excluded: {values['records_excluded']}\nReports sought: {values['reports_sought']}"),
        ("Eligibility", f"Reports not retrieved: {values['reports_not_retrieved']}\nReports assessed: {values['reports_assessed']}\nFull-text reports excluded: {values['full_text_excluded']}"),
        ("Included", f"Studies included in review: {values['studies_included']}"),
    ]
    fig = Figure(figsize=figsize)
    ax = fig.add_subplot()
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ys = [8.7, 6.8, 4.9, 2.8, 0.9]
    for index, ((heading, body), y) in enumerate(zip(labels, ys)):
        box = FancyBboxPatch((1.7, y - 0.65), 6.6, 1.25,
                             boxstyle="round,pad=0.12", linewidth=1.2,
                             edgecolor="#435589", facecolor="#eef3fb")
        ax.add_patch(box)
        ax.text(5, y + 0.27, heading, ha="center", va="center", weight="bold", color="#344675")
        ax.text(5, y - 0.13, body, ha="center", va="center", fontsize=9)
        if index < len(ys) - 1:
            ax.annotate("", xy=(5, ys[index + 1] + 0.68), xytext=(5, y - 0.68),
                        arrowprops={"arrowstyle": "->", "color": "#667085", "lw": 1.4})
    fig.suptitle("PRISMA 2020 flow of records", fontsize=15, weight="bold")
    fig.tight_layout()
    return fig


def draw_prisma_diagram(counts: dict, filepath: str | Path) -> Path:
    """Render a PRISMA-style flow diagram to PNG or PDF using matplotlib."""
    fig = make_prisma_figure(counts, figsize=(10, 8))
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=200, bbox_inches="tight")
    return path