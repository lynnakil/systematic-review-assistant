"""Turn the numbers a user knows into the full set of PRISMA counts."""
import pandas as pd


def complete_prisma_counts(
    identified: int,
    duplicates_removed: int,
    records_excluded: int,
    reports_not_retrieved: int,
    full_text_excluded: int,
) -> dict[str, int]:
    """Work out the remaining PRISMA counts from the five the user enters.

    screened = identified - duplicates removed
    reports sought = screened - records excluded
    reports assessed = reports sought - reports not retrieved
    studies included = reports assessed - full-text reports excluded
    """
    screened = identified - duplicates_removed
    reports_sought = screened - records_excluded
    reports_assessed = reports_sought - reports_not_retrieved
    return {
        "identified": identified,
        "duplicates_removed": duplicates_removed,
        "screened": screened,
        "records_excluded": records_excluded,
        "reports_sought": reports_sought,
        "reports_not_retrieved": reports_not_retrieved,
        "reports_assessed": reports_assessed,
        "full_text_excluded": full_text_excluded,
        "studies_included": reports_assessed - full_text_excluded,
    }


def prefill_from_session(
    papers: pd.DataFrame | None,
    clean_papers: pd.DataFrame | None,
    screening_decisions: pd.DataFrame | None,
) -> dict[str, int]:
    """Suggest starting values from what the app already knows.

    Records excluded is suggested as the papers both reviewers excluded;
    the user should adjust it after discussing disagreements.
    """
    identified = 0 if papers is None else len(papers)
    remaining = identified if clean_papers is None else len(clean_papers)
    excluded = 0
    if screening_decisions is not None:
        both_exclude = (screening_decisions["reviewer_1"] == "exclude") & \
                       (screening_decisions["reviewer_2"] == "exclude")
        excluded = int(both_exclude.sum())
    return {
        "identified": identified,
        "duplicates_removed": identified - remaining,
        "records_excluded": excluded,
        "reports_not_retrieved": 0,
        "full_text_excluded": 0,
    }