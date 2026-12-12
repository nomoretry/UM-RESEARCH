# Provenance of commit identifiers and internal labels

## Commit identifiers

The reports, result files and preregistration files in this repository quote git commit identifiers. They are of two kinds.

1. Commits of public upstream repositories, for example the TUMFTM export at `2763d5aa04365958b54ec014c8b4cf47ea1a75fd`. These can be looked up in the upstream repositories.
2. Commits of this project's original development repository, for example the frozen execution code of a test. The original repository is kept as an archive and is not public. This repository was created afresh from its final state, so these commits cannot be looked up here.

The quoted identifiers are left as they were. The preregistration files are kept byte for byte. In a few reports and notes (`studies/fleet-service/holdout_test.md`, `studies/fleet-service/second_holdout.md`, `studies/fleet-service/changeover.md`, `docs/model/FORMULATION.md`, `docs/model/IMPLEMENTATION_MAP.md`, `results/boundary_20261110/README.md` and `results/fixed_facility_20261104/README.md`), internal run labels, private archive paths and links to files not included here were removed; no number or conclusion was changed.

What can be verified from this repository alone:

- The two preregistration manifests and their OpenTimestamps proofs are included. A proof shows that the manifest existed before the stated Bitcoin block time.
- The two manifests list 43 files with SHA-256 digests. Seven of these files are in this repository (four of the eleven in `prereg_manifest_v4.txt`, three of the thirty-two in `prereg_manifest_m13.txt`) and match their digests. The other thirty-six are in the private archive.

What needs the private archive:

- Which version of the whole code tree was frozen at a quoted commit.
- The commit dates of the development history. The commit dates of this repository start at its publication and are not evidence that code preceded the opening of a test; that evidence rests on the timestamp proofs.

To request a check against the private archive, open an issue in this repository.

The table lists the original-repository commits quoted in this repository, with the commit date and the files that quote them. What each commit stands for is stated where it is quoted.

| Commit | Date | Files | Quoted in |
|---|---|---|---|
| `60c10fb0657f9164dd3c1a58e808e47f650e4d23` | 2026-11-04 | 1 | `results/fixed_facility_20261104/reproduction.json` |
| `4d3f3a045cc02ddde35acd69249ff08f78270861` | 2026-11-04 | 4 | `docs/model/IMPLEMENTATION_MAP.md`, `results/fixed_facility_20261104/README.md`, `results/fixed_facility_20261104/reproduction.json` and others |
| `d07d452961f5fb3e208350a82f320f8ad803a39f` | 2026-11-09 | 1 | `results/investment_20261110/README.md` |
| `43e34cac0d9ad4268dc54e9aa98fcea25e977320` | 2026-11-10 | 5 | `docs/model/IMPLEMENTATION_MAP.md`, `results/investment_20261110/README.md`, `results/investment_20261110/reproduction.json` and others |
| `318bf74a04af3e4e978ee53647aa02c17781c9b1` | 2026-11-10 | 1 | `results/timegrid_20261110/README.md` |
| `1c4df03c6a6943ce221e09e05a2bce538de304a7` | 2026-11-10 | 3 | `docs/model/IMPLEMENTATION_MAP.md`, `results/timegrid_20261110/README.md`, `results/timegrid_20261110/reproduction.json` |
| `3a618b6f905b17edc689d064f8bbb189a24f3b44` | 2026-11-10 | 2 | `results/boundary_20261110/README.md`, `results/boundary_20261110/reproduction.json` |
| `52653b8454051f66ca6f0e1e15294976080689ab` | 2026-11-10 | 1 | `results/boundary_20261110/reproduction.json` |
| `a520cac2ea26dd237d4c6cccd32c0518cb8247f7` | 2026-11-10 | 4 | `docs/model/IMPLEMENTATION_MAP.md`, `results/boundary_20261110/README.md`, `results/boundary_20261110/reproduction.json` and others |
| `b3728397e80830cd4a23f1a42e7d382eb8bed0e0` | 2026-11-11 | 2 | `results/eligibility_stress_20261111/reproduction.json`, `results/known_delay_investment_20261111/reproduction.json` |
| `703796366eceb03443827abd130561d373fc92cb` | 2026-11-11 | 1 | `results/known_delay_investment_20261111/reproduction.json` |
| `f9b8ab49d39a94eacb030f83d0d1ca33d2fdd73c` | 2026-11-11 | 1 | `results/known_delay_investment_20261111/reproduction.json` |
| `fc419b030a8b318fb5e71f1f6c1614b740f6ddeb` | 2026-11-11 | 1 | `studies/day-ahead/metrics.json` |
| `6e00777902f15d2976af9801b1ea1f7e2ea0c8f2` | 2026-11-11 | 1 | `studies/day-ahead/january_2025.md` |
| `ef7b33b559b453e0de5404c019278e634954308c` | 2026-11-12 | 1 | `results/changeover_20261112/metrics.json` |
| `4dc0201547a09851aa00d89864521b7933946ceb` | 2026-11-12 | 1 | `studies/fleet-service/selected.json` |
| `2064bea400758a931030128e90eb10de4985f999` | 2026-11-18 | 2 | `studies/fleet-service/service_gap.json`, `studies/fleet-service/service_gap.md` |
| `ccefd412f2e8278c1a77bed30f42171433f52b8f` | 2026-11-18 | 1 | `studies/fleet-service/energy_boundary.json` |
| `0a1b37007bbeaf954226578e260f87bf5d40c976` | 2026-11-19 | 1 | `studies/fleet-service/cabinet_demand.json` |
| `75125fb0c2b7d3dc4f4a5da369aeaeab9d430af0` | 2026-11-19 | 2 | `studies/fleet-service/changeover.json`, `studies/fleet-service/changeover.md` |
| `0b6f616bb8033e6f19c4d48e21d85a0c46699674` | 2026-11-20 | 2 | `studies/fleet-service/site_sizing.json`, `studies/fleet-service/site_sizing.md` |
| `956cdaa88083c55de76f0d854be5c41e93295dcb` | 2026-11-20 | 2 | `studies/fleet-service/site_sizing.json`, `studies/fleet-service/site_sizing.md` |
| `50137153df321018b3b68d354481d8ff2293496a` | 2026-11-20 | 1 | `studies/fleet-service/site_sizing.json` |
| `cb6351253e5a095438a9609266aafcb96764d204` | 2026-11-21 | 1 | `studies/fleet-service/site_sizing.json` |
| `bd75ba0cf9e421d53184fe4a1ad23468b14c5ea1` | 2026-11-21 | 2 | `studies/fleet-service/holdout_test.json`, `studies/fleet-service/holdout_test.md` |
| `d17195a455ece2f604297e8c18a7596eee0c4cd7` | 2026-11-21 | 2 | `studies/fleet-service/holdout_test.json`, `studies/fleet-service/holdout_test.md` |
| `f39d6d61f11e4e63da92556029ffdf78fb826c01` | 2026-11-21 | 1 | `studies/fleet-service/holdout_test.md` |
| `055a3ce6f340dc72060449235294cfcd31286aa3` | 2026-11-22 | 1 | `studies/fleet-service/second_holdout.md` |
| `091858e01852b212b70b420e7849c8ecffc0135e` | 2026-11-22 | 1 | `studies/fleet-service/second_holdout.md` |
| `fb2d4ef82be65843e404783075e90de3faf101cb` | 2026-11-25 | 1 | `studies/fleet-service/preregistration/REFREEZE_NOTE.md` |
| `51ccfe5a2528299e8a21b1e5d03348ef31fbf1f8` | 2026-11-25 | 5 | `studies/fleet-service/external_test.json`, `studies/fleet-service/external_test.md`, `studies/fleet-service/preregistration/PREREG_M11_EXTERNAL.md` and others |
| `2fb11e4403fca2c5305ef8f1b260e5ad098fe3c1` | 2026-11-25 | 4 | `studies/fleet-service/external_test.json`, `studies/fleet-service/external_test.md`, `studies/fleet-service/preregistration/prereg_manifest_v4.txt` and others |
| `077f1e3a51ce0725b3496ec3a377cb92fe274985` | 2026-11-27 | 1 | `studies/fleet-service/spec_check.json` |
| `0544817e73e49fc7aa68d7a611bce7a80176c91a` | 2026-11-30 | 3 | `studies/fleet-service/preregistration/cross_carrier/PREREG_M13.md`, `studies/fleet-service/preregistration/cross_carrier/README.md`, `studies/fleet-service/preregistration/cross_carrier/prereg_manifest_m13.txt` |
| `da33bbd8886c17da7e5aa77eab64255059bfe85d` | 2026-11-30 | 3 | `studies/fleet-service/preregistration/cross_carrier/README.md`, `studies/fleet-service/preregistration/cross_carrier/block_proof_check.txt`, `studies/fleet-service/preregistration/cross_carrier/prereg_manifest_m13.txt` |

## Internal labels

Some locked or published files carry labels of the project's internal record keeping. They are left as they are.

- `M8` to `M13` in reports and preregistration files, and the module prefixes `m10_` to `m13_`, are stage labels of the study.
- `studies/fleet-service/preregistration/PREREG_M11_EXTERNAL.md` quotes one internal run number (`UM-R005`), and three preregistration files address the reader in an internal working voice.
- `studies/fleet-service/second_holdout.md` uses round labels of the archived run ledger (`R015`, `R016`) in its verification commands, and `src/um_charging/m10_policy_evidence.py` writes the labels `R012` and `R014` into the `source_round` field of its evidence ledger, where they identify archived records.
- `studies/fleet-service/cross_carrier_test.md` and `cross_carrier_test.json` refer to a literature note (`docs/literature/20261118/DIAGNOSIS.md`) that is not part of this repository.
