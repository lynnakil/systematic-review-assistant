"""Give every imported record its own internal ID."""

import pandas as pd


def assign_unique_ids(df: pd.DataFrame) -> pd.DataFrame:
    """Assign unique record IDs while preserving source information."""
    result = df.copy()

    result["record_id"] = [
        f"R{i:06d}"
        for i in range(1, len(result) + 1)
    ]

    return result
