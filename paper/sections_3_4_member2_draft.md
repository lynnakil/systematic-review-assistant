# Draft for paper sections 3 and 4 (Member 2 contribution)

## 3. Installation and reproducibility

Systematic Review Assistant is a Python package requiring Python 3.10 or later. It can be installed from a source checkout with `python -m pip install .`; development dependencies and the optional PRISMA figure renderer can be installed with `python -m pip install ".[dev]"`. A GitHub Actions workflow is configured to install the package and run its test suite on Windows and Linux with Python 3.10 and 3.12.

The package provides functions to save and reload analysis settings, apply a saved random seed to Python's random number generator, and record package/Python/dependency versions and input filenames in session metadata. Researchers should retain database exports, reviewer decisions, and session reports. A random seed cannot reproduce changing database results or human screening judgments.

The repository metadata is prepared for version 0.2.0 under the MIT License. A maintainer must publish a GitHub release and enable Zenodo archiving before a permanent DOI exists. No DOI is assigned or claimed in this draft.

## 4. Two-reviewer pilot screening

### Method

We used the 10 unique records supplied with Member 1's controlled duplicate-detection example. The source example started with 10 PubMed records and 5 simulated Scopus-like records derived from PubMed metadata; five known duplicates were removed, leaving 10 unique records. This is a software-pilot dataset, not a systematic search retrieved independently from two databases.

The screening question was: among these records, which are original clinical-health studies using or evaluating AI, machine learning, deep learning, or NLP for detection, diagnosis, prediction, or monitoring? Original empirical studies with human/clinical-health data and an explicit relevant method were included. Review articles, records without such a method, and work outside clinical health were excluded. If title/abstract information was unclear, the record was carried to full-text assessment. Two reviewers independently screened titles and abstracts using separate forms.

### Title/abstract results

Ten records were screened. Reviewer 1 included eight and excluded two; Reviewer 2 included nine and excluded one. The reviewers agreed on 9 of 10 decisions (90%). Expected agreement from their category proportions was 0.74, yielding Cohen's kappa of 0.615. Both reviewers excluded P0006 because it was a review article. They disagreed on P0010. Reviewer 1 excluded it because machine learning identified attributes rather than directly detecting or predicting cancer; Reviewer 2 retained it for full-text assessment.

### Partial full-text assessment

Full texts were retrieved and assessed for P0001, P0002, P0003, P0007, P0008, and P0010. Five records (P0001, P0002, P0003, P0007, and P0008) provisionally met the pilot rule. P0010 was provisionally excluded after full-text assessment: it uses machine learning to identify cancer-associated molecular features and study correlations, but does not evaluate a clinical detection, diagnosis, prediction, or monitoring model. This adjudicates the disagreement for the pilot while preserving the original independent decisions.

Full text could not be retrieved for P0004, P0005, or P0009. Their abstracts suggest potentially relevant clinical prediction/detection studies, but they remain pending and are not counted as confirmed inclusions. Thus, nine reports were sought, three were not retrieved, six full texts were assessed, one was excluded at full text, and five are provisionally eligible. The final included-study count remains pending retrieval and screening of the three missing reports.

### Limitations

The sample was assembled for software testing and includes simulated duplicate-source records. The screening rule is a pilot rule rather than a protocol prespecified from a finalized research question. Only six full texts were available; three potentially relevant reports remain unassessed. These results describe agreement on this small pilot sample; they do not establish general reviewer reliability, usability, or software effectiveness. The flow diagram is interim and not a final PRISMA 2020 diagram.

## Software availability row

| Software | Version prepared | License | Repository | DOI |
|---|---:|---|---|---|
| Systematic Review Assistant | 0.2.0 (release pending) | MIT | https://github.com/lynnakil/systematic-review-assistant | Not yet assigned |

## CRediT contribution statement template

Confirm with all authors before submission: **[Author names]**: Conceptualization; Software; Validation; Data curation; Writing - original draft; Writing - review & editing. Assign only contributions each author actually performed. Add competing interests and funding from author declarations.
