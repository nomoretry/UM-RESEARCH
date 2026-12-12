# Third-party material

The MIT licence in `LICENSE` covers the code and documentation written for this project. The items below keep their own licences and attributions.

## Truck duties derived from DT-CARGO

- Where: the duty files in `studies/fleet-service/` described in `studies/fleet-service/DATA.md`, and results that reproduce individual trips or stops from them.
- Source: the published TUMFTM export at commit `2763d5aa04365958b54ec014c8b4cf47ea1a75fd` (Anna Paper, Georg Balke, Philip Rosborough, Marcel Brödel, Niclas Klein, Tom Winkler and Markus Lienkamp; Copyright © 2025–2026 Anna Paper and contributors), which cites the DT-CARGO v2 release by Georg Balke, Lennart Adenaw and Anna Paper (https://doi.org/10.5281/zenodo.16411298).
- Licence: the modified database excerpt, including the derived stops and split, is made available under the Open Database License (ODbL) 1.0; individual contents under the Database Contents License (DbCL) 1.0. ODbL is a share-alike licence.
- The upstream repository also declares Apache License 2.0. Its text is reproduced in `studies/fleet-service/LICENSE-TUM.txt`. This repository uses the upstream export as data; a search for upstream copyright lines and names found no upstream source file.

## Day-ahead electricity prices

- Where: the price CSV files in `studies/day-ahead/`, with one source record (`*_source.json`) per file.
- Source and attribution: Bundesnetzagentur | SMARD.de, bidding zone DE-LU, series 4169.
- Licence: the SMARD data-use page (https://www.smard.de/en/datennutzung, checked on 13 December 2026) states that market data is licensed under Creative Commons Attribution 4.0 International and that the licensing of wholesale prices is under examination in the HEDWIG determination proceedings. The source records in this repository carry the same note.

## Network and connection charges

- The reports quote individual prices from the published Netze BW medium-voltage price sheets for 2024 and 2026 and cite them. The price sheets themselves are not redistributed.

## Figure style settings

- Where: `studies/fleet-service/paper/figure_style.py`.
- The rcParams block and the type-size check follow the `nature_style` module, Copyright (c) 2026 Churui Huang, MIT licence. The full licence text is in `studies/fleet-service/paper/LICENSE-nature_style.txt`.

## Replicated delivery case

- `studies/fresia-2025/` holds a reduced replication of a published delivery case; its inputs and their source are described in `studies/fresia-2025/README.md`.
