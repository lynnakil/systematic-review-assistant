import json
import pandas as pd


def export_clean_csv(df, filepath):
    """Export deduplicated records to CSV."""
    df.to_csv(filepath, index=False)


def export_session_json(
    filepath,
    files_loaded,
    settings,
    counts,
    duplicate_matches,
    pending_review,
    review_decisions,
    extra=None
):
    """Export session information to JSON.

    ``extra`` is an optional dict of more report sections (e.g. reviewer
    agreement, PRISMA counts, software versions) added to the report.
    """

    report = {
        "files_loaded": files_loaded,
        "settings": settings,
        "counts": counts,
        "duplicate_matches": (
            duplicate_matches.to_dict(orient="records")
            if isinstance(duplicate_matches, pd.DataFrame)
            else duplicate_matches
        ),
        "pending_review": pending_review,
        "review_decisions": review_decisions
    }
    report.update(extra or {})

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4, default=str)