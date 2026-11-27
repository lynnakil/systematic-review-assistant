"""Counts that describe what happened in a session (used by the Export tab and PRISMA)."""
import pandas as pd


def summarize_session(
    papers: pd.DataFrame,
    clean_papers: pd.DataFrame,
    duplicates_removed: int,
    review_decisions: list[dict],
) -> dict[str, int]:
    """Return the main counts of the session.

    papers: all imported records
    clean_papers: records left after removing duplicates
    duplicates_removed: sure duplicates removed automatically
    review_decisions: the user's same/different choices
    """
    removed_by_user = sum(1 for d in review_decisions if d["decision"] == "same")
    return {
        "imported": len(papers),
        "removed_automatically": duplicates_removed,
        "pairs_decided_by_user": len(review_decisions),
        "removed_by_user": removed_by_user,
        "papers_left": len(clean_papers),
    }