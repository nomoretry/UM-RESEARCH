# Changelog

## 1.0.2

- The figure tests gain four cases that alter a label on a figure and must be caught by the checks.
- `studies/fleet-service/paper/README.md` explains the zero-line reference row (`cheapest_both`) in the
  Figure 6 data table.
- The same file now names the six reproduction tables by their repository files (`table1_cohorts` to
  `table6_connector_relaxation`) and states where their values appear in the paper: Table 5, Tables 5
  and 8, Table 10, Table 11, Table 12 and Table C.2. The "six tables" in the entry for 1.0.0 are these
  repository files; their numbers are not the paper's table numbers.

## 1.0.1

- Redrawn paper figures with their data and drawing modules in `studies/fleet-service/paper/figure_code/`;
  the figure checks now also cover data-carrying marker sizes and the charging-window bands, and compare
  the text on the figures panel by panel.
- The figure style settings are written for this project; the third-party style notice is removed.

## 1.0.0

First public release.

- Model code for port and warehouse charging of a fixed truck duty set (`src/um_charging/`).
- Three studies with their inputs, results and bilingual reports (`studies/`, `results/`).
- Preregistration files and timestamp proofs of the external and cross-carrier tests, byte for byte.
- One command that rebuilds the paper's six tables and six figures from the published results and
  checks them (`run_paper.bat`, `run_paper.sh`).
- Tests for the model, the published reports and the reproduction entry point.
