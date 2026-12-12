"""Figure 4 data: minimum port and warehouse ratings needed by each registered segment, counted per cell.

Reads only the published result external_designs.json of the fleet-service study. Writes figure_data/figure4_cells.csv
(one row per non-empty cell) and figure_data/figure4_panels.csv (segments per panel and the selected build's ratings).
Stops if any number differs from the paper or if an existing data file would change.

Each rating is the minimum at one site with the other site at its maximum rated power, as in the study. A cell
needs more than the selected build when either rating is above the selected build's rating at that site.
"""
import csv
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "figure_data"
COHORTS = ("1-5", "6-10", "11-15")
LEVELS = (0, 20, 30, 40, 50)                      # rating levels on both axes, kW


def write(name, rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    path = OUT / name
    if path.exists() and path.read_text(encoding="utf-8") != buf.getvalue():
        raise SystemExit(f"{name} exists with different content; make a new version instead of overwriting")
    path.write_bytes(buf.getvalue().encode("utf-8"))


def main(study):
    designs = json.loads((study / "external_designs.json").read_text(encoding="utf-8"))["cohorts"]
    cells, panels = [], []
    for label in COHORTS:
        c = designs[label]
        _, sp, sw = map(int, re.match(r"p(\d+)-(\d+)-w(\d+)$", c["selected"]).groups())
        for period, name in (("selection", "sizing"), ("evaluation", "test")):
            req = c["required_ratings_kw"][period]
            counts = Counter((r["PORT"], r["WAREHOUSE"]) for r in req)
            assert all(None not in k for k in counts) and all(p in LEVELS and w in LEVELS for p, w in counts)
            over = 0
            for (p, w), n in sorted(counts.items()):
                exceeds = int(p > sp or w > sw)
                over += n * exceeds
                cells.append(dict(cohort=label, period=name, port_kw=p, warehouse_kw=w, segments=n,
                                  exceeds_selected=exceeds))
            panels.append(dict(cohort=label, period=name, segments=sum(counts.values()), selected_port_kw=sp,
                               selected_warehouse_kw=sw, segments_above_selected=over,
                               max_port_kw=max(p for p, _ in counts), max_warehouse_kw=max(w for _, w in counts)))
    # against the paper (section 6.5, line 121; caption of Figure 4)
    assert [p["segments"] for p in panels if p["period"] == "sizing"] == [56, 43, 46]
    assert [p["segments"] for p in panels if p["period"] == "test"] == [31, 21, 20]
    assert all(p["max_port_kw"] <= 20 and p["max_warehouse_kw"] <= 20 for p in panels if p["period"] == "sizing")
    assert [p["segments_above_selected"] for p in panels if p["period"] == "sizing"] == [0, 0, 0]
    assert [p["segments_above_selected"] for p in panels if p["period"] == "test"] == [1, 2, 1]
    above = sorted((c["cohort"], c["port_kw"], c["warehouse_kw"]) for c in cells if c["exceeds_selected"])
    assert above == [("1-5", 0, 40), ("11-15", 40, 40), ("6-10", 30, 30), ("6-10", 50, 0)], above
    assert [(p["selected_port_kw"], p["selected_warehouse_kw"]) for p in panels[::2]] == [(40, 20), (30, 20), (40, 20)]
    # check only, not a claim on the figure: these counts equal the failed test segments (1, 2, 1)
    OUT.mkdir(exist_ok=True)
    write("figure4_cells.csv", cells)
    write("figure4_panels.csv", panels)

