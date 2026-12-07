# Systematic Review Assistant

Python package and desktop workflow for importing publications, finding duplicate records, recording independent screening decisions, calculating two-reviewer agreement, and producing reproducible session reports.

## Install

Python 3.10 or later is required. Install from a local checkout:

```bash
python -m pip install .
```

For development and PRISMA figure rendering:

```bash
python -m pip install ".[dev]"
```

## Member 2 reviewer workflow

```python
from review_assistant.reviewer_tools import (
    make_reviewer_sheets, calculate_agreement, save_settings,
    load_settings, run_metadata, draw_prisma_diagram,
)
import pandas as pd

make_reviewer_sheets(papers, "reviewer_sheets.xlsx")
# After both reviewers have independently filled their workbook sheets,
# combine the decisions into a table with record_id, reviewer_1, reviewer_2.
decisions = pd.read_csv("combined_reviewer_decisions.csv")
agreement = calculate_agreement(decisions)
print(agreement)

settings = {"fuzzy_threshold": 80, "random_seed": 2026}
save_settings(settings, "session_settings.json")
settings = load_settings("session_settings.json")
metadata = run_metadata("0.2.0", settings, ["pubmed.nbib", "scopus.csv"])

counts = {
    "identified": 100, "duplicates_removed": 20, "screened": 80,
    "records_excluded": 50, "reports_sought": 30,
    "reports_not_retrieved": 2, "reports_assessed": 28,
    "full_text_excluded": 18, "studies_included": 10,
}
draw_prisma_diagram(counts, "prisma_flow.png")
```

The Excel workbook contains separate `Reviewer 1` and `Reviewer 2` worksheets, each with a blank decision column and notes field. Each reviewer should screen independently. Decisions must be `include` or `exclude`; combine the two columns by `record_id` to calculate agreement, resolve disagreements afterward, and preserve the original decisions in the session export.

## Reproducible run

Save the exact settings and seed with `save_settings`; reload them with `load_settings`; add `run_metadata(...)` to the JSON session report. Keep copies of the source exports and record the package version. A seed supports deterministic randomized steps, but does not make changing database results or human decisions reproducible.

## Tests

```bash
python -m pytest
```

## Project status

The repository is public and the local package metadata is prepared for version `0.2.0`. A release and DOI require an authorized project maintainer to publish the GitHub release and connect the repository to Zenodo. No release or DOI is claimed by this package.

## License

MIT. See [LICENSE](LICENSE).
