# Changelog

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
