# Release and DOI checklist for an authorized maintainer

1. Review and merge the Member 2 changes into the public repository; confirm ownership and author/license metadata.
2. On the project computer, install `.[dev]`, run `python -m pytest`, and resolve any failures. Confirm the CI workflow is green on Windows and Linux.
3. Create a GitHub release/tag `v0.2.0` and publish the release notes in `CHANGELOG.md`.
4. Connect the repository to Zenodo, enable archival, then publish the GitHub release. Zenodo will mint the DOI; copy its version DOI into the paper and add the concept DOI to `CITATION.cff` if appropriate.
5. Publish to PyPI only if the team has verified the package name, maintainers, credentials, and release artifacts. No credentials or external publishing action are included here.

The repository inspected for this task is public but has no published release. Do not put a guessed DOI into the paper.
