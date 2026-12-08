# Changelog

## 1.0.0 - 2026-12-08

- Desktop app with five tabs: Import, Duplicates, Agreement, PRISMA and Export.
- Duplicate search runs in the background; uncertain pairs are reviewed side by side.
- Screening sheets for two reviewers, form reader, Cohen's kappa and disagreement list.
- PRISMA 2020 diagram drawn inside the app and saved as PNG or PDF.
- Session report (JSON) with settings, seed, package versions, agreement and PRISMA counts.
- Session export as a Python script that replays every step.
- Saved settings and global random seed.
- File checks that reject empty or wrong exports.
- `systematic-review-assistant` command to start the app; standalone builds for Windows and macOS.
- README, user guide and case studies.

## 0.2.0 - 2026-12-02

- Add independent reviewer sheet generation and two-reviewer Cohen's kappa.
- Add reproducible settings and run provenance helpers.
- Add validated PRISMA flow counts and optional diagram rendering.
- Add release metadata, citation metadata, CI workflow, and Member 2 study materials.

## 0.1.0

- Initial package for publication import, duplicate detection, and exports.
