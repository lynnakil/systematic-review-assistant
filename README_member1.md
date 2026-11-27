# Systematic Review Assistant
## Member 1 — Import and Duplicate Detection

### Overview
This module imports research publications, identifies
potential duplicates, supports manual review, and
exports cleaned records and session information.

### Supported Sources
- PubMed (NBIB/MEDLINE)
- Scopus (CSV)
- Web of Science (tab-delimited TXT)

### Installation
Install the required libraries:

```bash
pip install pandas rapidfuzz
```

### 1. Import Publications

```python
from review_assistant.importers import (
    import_pubmed, import_scopus, import_wos
)
import pandas as pd

pubmed = import_pubmed("pubmed.nbib")
scopus = import_scopus("scopus.csv")
wos = import_wos("wos.txt")

papers = pd.concat(
    [pubmed, scopus, wos],
    ignore_index=True
)
```

All importers return a pandas DataFrame with:
record_id, title, authors, year, journal, doi,
pmid, abstract, source.

### 2. Assign Unique Record IDs

After combining imported files, assign unique IDs:

```python
from review_assistant.record_ids import assign_unique_ids

papers = assign_unique_ids(papers)
```

Do this before duplicate detection. Do not reassign IDs
after creating duplicate matches or review decisions.

### 3. Detect Duplicates

```python
from review_assistant.duplicates import detect_duplicates

matches = detect_duplicates(papers)
```

Returns a DataFrame containing:
paper1, paper2, similarity, status.

Possible statuses:
- Confirmed duplicate
- Likely duplicate
- Uncertain
- Identifier conflict - review

### 3. Remove Confirmed Duplicates

```python
from review_assistant.duplicates import remove_confirmed_duplicates

clean_papers, removed_count = remove_confirmed_duplicates(
    papers, matches
)
```

Only confirmed duplicates are automatically removed.

### 4. Manual Review

```python
from review_assistant.duplicates import apply_review_decision

updated_papers = apply_review_decision(
    clean_papers,
    "P0001",
    "S0001",
    "same"
)
```

Decisions:
- "same": remove the second record
- "different": keep both records

### 5. Export Results

```python
from review_assistant.exports import (
    export_clean_csv,
    export_session_json
)

export_clean_csv(updated_papers, "clean_papers.csv")

export_session_json(
    filepath="session.json",
    files_loaded=["pubmed.nbib", "scopus.csv"],
    settings={"fuzzy_threshold": 80},
    counts={"imported": len(papers)},
    duplicate_matches=matches,
    pending_review=[],
    review_decisions=[]
)
```

### 6. Run Tests

```bash
python -m pytest tests/ --cov=review_assistant
```

Latest local test results:
- 21 tests passed
- 96% statement coverage

### Integration Notes
- Import functions return pandas DataFrames.
- Duplicate detection returns candidate pairs.
- The GUI should display uncertain and conflicting pairs
  for manual review.
- Export functions save CSV and JSON files.
- Input record IDs must be unique across imported files.
- Current duplicate detection compares record pairs,
  so performance may slow down on large datasets.
