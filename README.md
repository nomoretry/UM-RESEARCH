# Do least-cost charging plans for electric trucks hold up in later operations?

Port and warehouse charging infrastructure sizing for a fixed truck duty set, with preregistered out-of-sample tests.

When private two-site charging for heavy-duty electric trucks is sized to minimize annual cost over historical weeks, does it still complete all duties later? This repository holds the model code, the preregistration files and the published results of a study that tests this on published trajectories and simulated trip energies of one German carrier: 12 sizing weeks (27 September to 19 December 2021) followed by 7 test weeks (20 December 2021 to 6 February 2022). A mixed-integer linear model with Netze BW 2024 medium-voltage tariffs, independent 15-minute metering and hourly DE-LU day-ahead prices compares 35 priced rated builds against duties registered by a 50/50 kW baseline. In both sealed primary sub-fleets (2 of 2) and earlier in trucks 1–5 (3 of 3 overall), the least-cost new-connection build failed to complete every registered duty in the test weeks. Group 16–18 had 21 complete test vehicle-days (preregistered minimum 28) and was not evaluable. A separate preregistered, block-timestamped test on the dataset's remaining five carriers yielded no evaluable full sub-fleet among previously unexposed carriers (empty primary denominator), leaving cross-carrier evidence limited and generalization untested. This is an existence result, not a failure rate, for one carrier, one 19-week calendar (all failures in January 2022), 35 priced rated builds, and the registered scenario rules (150 kWh end-of-segment return, 30 kWh reserve, 45-minute warehouse release delay).

![Study workflow: the external test's protocol was frozen and timestamped in Bitcoin block 977496 before opening; after opening, the least-cost of 35 priced rated builds was selected on 12 sizing weeks and tested on 7 later weeks, where it failed in both sealed primary sub-fleets; one command rebuilds the paper's tables and figures from the published results.](images/study_workflow.png)

**Study workflow.** For the external test on trucks 6–18, the sub-fleets, evaluability gates, endpoints, code, wording and two diagnostic predictions were frozen and timestamped in Bitcoin block 977496 before any per-truck, per-week or per-day statistics of these trucks were examined or used (two pooled counts computed earlier are disclosed in the protocol; separation was by protocol, not technical, on one shared file). Opening was authorized 40 minutes after the block time. The staged run then selected the least-cost of 35 priced rated builds on the 12 sizing weeks, with the 12-week selection run without reading test-period records, and tested it on the 7 test weeks: it failed in both sealed primary sub-fleets (2 of 2), as it had earlier in trucks 1–5. A separate preregistered test on the dataset's other carriers found no evaluable full sub-fleet among previously unexposed carriers, so evidence across carriers remains limited. The trips come from an upstream public dataset (see [DATA.md](studies/fleet-service/DATA.md)); the derived duties of trucks 1–5 are in this repository, the vehicle-level duties of the external sub-fleets are not. The reproduction command rebuilds the paper's 6 tables and 6 figures from the published results; it does not re-solve the model.

## Created by

[nomoretry](https://github.com/nomoretry)

## Repository structure

```
UM-RESEARCH/
├── README.md, LICENSE, THIRD_PARTY.md, PROVENANCE.md, CITATION.cff, CHANGELOG.md
├── requirements-milp.txt        pinned Python packages (NumPy, SciPy with the HiGHS solver, pytest)
├── run_paper.bat, run_paper.sh  one command for the paper's tables and figures
├── images/                      figure used in this README
├── src/um_charging/             model, scheduling, sizing, verification and report code
├── configs/                     small worked instances
├── scripts/                     plotting and checking helpers
├── docs/model/                  model formulation and input notes (mainly in Chinese)
├── studies/
│   ├── fleet-service/           the two-site sizing study
│   │   ├── *.json, *.md         published results and bilingual reports
│   │   ├── preregistration/     frozen preregistration files and timestamp proofs
│   │   └── paper/               table and figure scripts (figure_code/), figure data, source register
│   ├── day-ahead/               price and tariff inputs, second-connector study
│   ├── fresia-2025/             reduced replication of a published delivery case
│   └── truck-energy/            trip-energy transfer check
├── results/                     results of the earlier connector and time-grid experiments
└── tests/                       tests of the model, the published reports and the reproduction
```

## Installation

Use a git clone, not a downloaded archive: the reproduction compares generated files with git objects.

```
git clone https://github.com/nomoretry/UM-RESEARCH.git
cd UM-RESEARCH
python -m venv .venv
.venv\Scripts\activate          (Windows)   or   . .venv/bin/activate   (Linux, macOS)
python -m pip install -r requirements-milp.txt
```

Python 3.12 is required. The solver is HiGHS as shipped with SciPy; no commercial solver is needed. Plotting additionally needs `studies/fleet-service/paper/requirements.txt` (matplotlib) and the Arial font or one with the same widths (Liberation Sans, Arimo or Helvetica); the substitute fonts have not been tested.

## Reproduce the paper tables and figures

From the repository root, inside the virtual environment:

```
.\run_paper.bat      (Windows)
sh run_paper.sh      (Linux, macOS)
```

The script installs the pinned packages, rebuilds the six tables (CSV and TeX), the fourteen figure data tables and the six figures in a new temporary directory, compares tables and figure data byte for byte with the committed files, checks every drawn series against the published JSON results, and verifies the source register. Expected lines:

```
Verified 12 table files and 6 figures.
Verified 2108 source entries.
9 passed
```

This takes about a minute after the packages are installed. It does not re-solve the optimization model: tables and figures are generated from the published result files. Details are in [studies/fleet-service/paper/README.md](studies/fleet-service/paper/README.md). The scripts have been run on Windows; `run_paper.sh` has not been tested on Linux or macOS.

## Run the tests

```
python -m pytest -q tests studies
```

On Windows this gives 621 passed and 16 skipped in about nine minutes. The skipped tests need the private archive or the pinned source export (see below).

## Studies and evidence

| Step | Report | Results | Preregistration |
|---|---|---|---|
| Sizing on trucks 1–5 | [site_sizing.md](studies/fleet-service/site_sizing.md) | `site_sizing.json` | — |
| First six-week holdout | [holdout_test.md](studies/fleet-service/holdout_test.md) | `holdout_test.json` | digests in the report |
| Second seven-week holdout | [second_holdout.md](studies/fleet-service/second_holdout.md) | `second_holdout.json` | digests and block heights in the report |
| External test, trucks 6–18 | [external_test.md](studies/fleet-service/external_test.md) | `external_test.json`, `external_designs.json`, `external_segments.json` | [preregistration/](studies/fleet-service/preregistration/) |
| Specification checks (post hoc) | [external_test.md](studies/fleet-service/external_test.md) | `spec_check.json` | — |
| Zero-failure bound audit (post hoc) | [reliability_check.md](studies/fleet-service/reliability_check.md) | `reliability_check.json` | — |
| En-route top-up requirement (post hoc) | [recourse_requirement.md](studies/fleet-service/recourse_requirement.md) | `recourse_requirement.json` | — |
| Connector relaxation (post hoc) | [connector_relaxation.md](studies/fleet-service/connector_relaxation.md) | `connector_relaxation.json` | — |
| Cross-carrier test | [cross_carrier_test.md](studies/fleet-service/cross_carrier_test.md) | `cross_carrier_test.json` | [preregistration/cross_carrier/](studies/fleet-service/preregistration/cross_carrier/) |

The mathematical model is specified in [MODEL.md](studies/fleet-service/MODEL.md). Module and test names starting with `m10_`, `m11_`, `m12_` and `m13_` are stage labels of the study: the second holdout, the external test with its robustness checks, the top-up analysis and the cross-carrier test. The reports and preregistration files use the same labels as M8 to M13; M8 and M9 are the sizing on trucks 1–5 and the first six-week holdout.

## Earlier studies

Two earlier questions use the same model code. When is an additional connector necessary to complete a fixed duty set ([energy_boundary.md](studies/fleet-service/energy_boundary.md), [changeover.md](studies/fleet-service/changeover.md), `results/`)? And what is a second port connector worth under day-ahead prices ([second_port.md](studies/day-ahead/second_port.md), [service_gap.md](studies/fleet-service/service_gap.md))? Their reports and the notes under `docs/model/` and `results/` are mainly in Chinese.

## What this repository can and cannot verify

- It can verify the published tables and figures, the source register of the displayed numbers, and the consistency of the reports with the result files.
- It contains the 15 preregistration files byte for byte, including the two manifests and their OpenTimestamps proofs. The two manifests list 43 files with SHA-256 digests; 7 of them are in this repository and match, the other 36 are in the private archive.
- Independent replay of native solver certificates and stage-by-stage replay of the sealed tests need the private archive.
- Commit identifiers quoted in the reports and preregistration files belong to the original development repository, which is archived and not public. See [PROVENANCE.md](PROVENANCE.md).

To request a check against the private archive, open an issue in this repository.

## Data sources

- Truck trips: published TUMFTM export of DT-CARGO v2; source, pinned version and attribution are in [DATA.md](studies/fleet-service/DATA.md).
- Day-ahead prices: Bundesnetzagentur | SMARD.de, DE-LU, series 4169; source records are next to the price files in `studies/day-ahead/`.
- Network and connection charges: published Netze BW medium-voltage price sheets for 2024 and 2026, cited in the reports.

## Citation

Please cite the software using [CITATION.cff](CITATION.cff). The accompanying paper is a manuscript in preparation.

## License

| Part | Licence |
|---|---|
| Code and documentation written for this project | MIT, see [LICENSE](LICENSE) |
| Duty files derived from DT-CARGO in `studies/fleet-service/` | ODbL 1.0 (share-alike), individual contents DbCL 1.0, see [DATA.md](studies/fleet-service/DATA.md) |
| Day-ahead price files in `studies/day-ahead/` | data of Bundesnetzagentur \| SMARD.de, see [THIRD_PARTY.md](THIRD_PARTY.md) |
| Third-party licence texts and code-derived style settings | see [THIRD_PARTY.md](THIRD_PARTY.md) |

The MIT licence does not extend to the third-party data.
