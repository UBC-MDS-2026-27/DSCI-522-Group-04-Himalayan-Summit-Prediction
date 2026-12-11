# Changelog

All notable changes to this project are listed here.

## Fixes from earlier feedback (Milestone 4)

### Feedback from TAs

- **TA, Milestone 1 (repository name):** the repository name did not
  describe the project. Renamed the repository from `DSCI-522-Group4` to
  `DSCI-522-Group-04-Himalayan-Summit-Prediction` and updated the links in
  the README, CONTRIBUTING.md and this CHANGELOG, including the new GitHub
  Pages address. Old repository links redirect automatically.
  ([#119](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/issues/119),
  [#125](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/pull/125))

- **TA, Milestone 2 (GitHub flow and issues):** some issues (#18–22) and a
  pull request (#23) were created with an AI tool. As a team, we made the AI
  rule in CONTRIBUTING.md more specific: AI tools have no access to GitHub,
  and only people open, comment on, review and merge issues and pull requests.
  ([#100](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/issues/100))

- **TA, Milestone 3 (data validation, warnings):** some validation checks
  only printed a warning, so the training and test files were still written
  when validation failed. Every check now stops the script when it fails, and
  the report's Data validation paragraph, the README and the docstring of
  `validate_data.py` were updated to say so.
  ([#108](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/issues/108),
  [#111](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/pull/111))

- **TA, Milestone 3 (data validation, column names):** the column name check
  could never fail because it ran after the columns were selected. The raw
  column names are now checked right after the files are read, before any
  column is selected, and new tests cover the check.
  ([#108](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/issues/108),
  [#111](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/pull/111))

### Feedback from peer review

- **Peer review (reviewer: @nidhidanda28):** Python code was visible in the
  rendered report, and `import pandas as pd` appeared twice. Hid all code
  with `execute: echo: false` and added a table of contents.
  ([#81](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/pull/81))

- **Peer review (reviewer: @nidhidanda28):** the report's author list had no
  affiliations. Added "Master of Data Science, University of British
  Columbia" for each author in the report header.
  ([#99](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/pull/99))

- **Peer review (reviewer: @nidhidanda28):** the final model is gradient
  boosting, but the report interpreted features only through the logistic
  regression coefficients. Added a limitation to the Discussion saying that
  the feature interpretation comes from logistic regression and the
  exploratory analysis, that we did not measure which features gradient
  boosting relies on, and that permutation importance is a next step.
  ([#131](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/issues/131),
  [#132](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/pull/132))

- **Peer review (reviewer: @dimayac3):** the report did not explain why
  members who do not plan to summit, such as base camp managers, are kept in
  the analysis. Added a paragraph to Methods: Data explaining that we keep
  every expedition member because their role is known before the expedition,
  and that the data do not record which members intended to summit.
  ([review](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/7#issuecomment-7557276430),
  [#104](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/issues/104),
  [#105](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/pull/105))

- **Peer review (reviewer: @dimayac3):** the report said that each level's
  coefficient in Table 1 is best read relative to the other levels, but the
  one-hot encoder does not drop a reference level, so a single coefficient
  has no fixed baseline. Rather than removing the sentence, we reworded it
  and the table caption to say that only the difference between two levels
  of the same feature is meaningful, which is how the Results already
  compare levels. Following a teammate review, we also dropped the "Effect on
  chance of summiting" column, which still labelled categorical levels Higher
  or Lower.
  ([review](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/7#issuecomment-7557276430),
  [#126](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/issues/126),
  [#129](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/pull/129),
  [#137](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/issues/137),
  [#138](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/pull/138))

- **Peer review (reviewer: @dimayac3):** suggested that grouping category
  levels seen fewer than 100 times (`min_frequency=100`) is too low a
  threshold, and proposed `min_frequency=0.1`. We kept 100 and added a
  justification to Modelling: 100 members is about 0.2% of the training set
  and keeps the common countries and roles, while 0.1 (10% of the training
  set) would keep only one citizenship and three roles. The numbers are
  computed in the report.
  ([review](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/7#issuecomment-7557276430),
  [#117](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/issues/117),
  [#129](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/pull/129))

- **Peer review (reviewer: @sarika020):** expedition roles that differ
  only in capitalisation (such as "Climber" and "climber") were treated
  as separate levels, which also caused a data validation warning. The
  cleaning script now puts every role in lowercase, so they merge into
  one level (255 role levels became 248), and the README note and
  report text about the warning were removed or updated.
  ([#102](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/issues/102),
  [#103](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/pull/103))

- **Peer review (reviewer: @sarika020):** the report used pandas, pandera and
  Quarto without citing them. All three are now in `references.bib` and cited
  in the Methods section, so they appear in the reference list.
  ([#112](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/issues/112),
  [#113](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/pull/113))

- **Peer review (reviewer: @sarika020):** the report gave Everest's share of
  the training members as "about 31%" in the exploratory analysis but "about a
  third" in the Discussion. Both now come from the same inline value, and the
  other numbers in the top-peaks paragraph and in the Summary, Modelling,
  Results and Discussion are read from `results/` instead of being typed.
  ([#123](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-04-Himalayan-Summit-Prediction/pull/123))
