"""Decides which duplicate pairs still need a human decision."""
import pandas as pd

REVIEW_STATUSES = ("Likely duplicate", "Uncertain", "Identifier conflict - review")


def pairs_needing_review(
    matches: pd.DataFrame,
    papers: pd.DataFrame,
    decided: set[tuple[str, str]] | None = None,
) -> pd.DataFrame:
    """Return the pairs the user still has to decide on.

    A pair is skipped if it was already decided, or if one of its papers
    is no longer in ``papers`` (removed as a duplicate earlier).
    """
    decided = decided or set()
    if matches is None or matches.empty:
        return pd.DataFrame(columns=["paper1", "paper2", "similarity", "status"])

    ids = set(papers["record_id"])
    keep = (
        matches["status"].isin(REVIEW_STATUSES)
        & matches["paper1"].isin(ids)
        & matches["paper2"].isin(ids)
        & ~matches.apply(lambda row: (row["paper1"], row["paper2"]) in decided, axis=1)
    )
    return matches[keep].reset_index(drop=True)