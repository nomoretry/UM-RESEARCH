"""Figure 5 data: observed subsequent build-week failure frequency against two 95% zero-failure bounds.

Reads only the published result reliability_check.json of the fleet-service study and writes figure_data/figure5_rows.csv
(cohort, k, eligible builds, failed build-weeks, build-weeks, frequency, both bounds). Stops if any number
differs from the paper (Table 13 and Section 6.9) or if an existing data file would change.
"""
import csv
import io
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "figure_data"
# Table 13, "Failed / total build-wks", in the table's order (trucks 1-5, 6-10, 11-15; k = 4, 6, ..., 16)
TABLE13 = [(34, 420), (34, 360), (34, 300), (20, 192), (20, 144), (20, 120), (20, 72),
           (17, 308), (17, 264), (17, 220), (17, 176), (17, 132), (17, 110), (3, 36),
           (26, 308), (19, 252), (15, 200), (15, 160), (15, 120), (15, 100), (0, 21)]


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
    r = json.loads((study / "reliability_check.json").read_text(encoding="utf-8"))
    assert r["confidence"] == 0.95 and r["menu_size"] == 35
    rows = []
    for x in r["rows"]:
        k = x["k"]
        assert abs(x["fixed_bound"] - (1 - 0.05 ** (1 / k))) < 1e-12
        assert abs(x["menu_bound"] - (1 - (0.05 / 35) ** (1 / k))) < 1e-12
        assert abs(x["frequency"] - x["failed_build_weeks"] / x["build_weeks"]) < 1e-12
        rows.append(dict(cohort=x["cohort"], k=k, eligible_builds=x["eligible"],
                         failed_build_weeks=x["failed_build_weeks"], build_weeks=x["build_weeks"],
                         frequency=round(x["frequency"], 10), fixed_bound=round(x["fixed_bound"], 10),
                         menu_bound=round(x["menu_bound"], 10)))
    # numbers as published
    assert [(x["cohort"], x["k"]) for x in rows] == [(c, k) for c in ("1-5", "6-10", "11-15") for k in range(4, 17, 2)]
    assert [(x["failed_build_weeks"], x["build_weeks"]) for x in rows] == TABLE13
    over_fixed = [(x["cohort"], x["k"]) for x in rows if x["frequency"] > x["fixed_bound"]]
    over_menu = [x for x in rows if x["frequency"] > x["menu_bound"]]
    assert over_fixed == [("1-5", 16)] and not over_menu, over_fixed
    hit = next(x for x in rows if (x["cohort"], x["k"]) == ("1-5", 16))
    assert (hit["failed_build_weeks"], hit["build_weeks"]) == (20, 72)
    assert (round(hit["frequency"] * 100, 2), round(hit["fixed_bound"] * 100, 2)) == (27.78, 17.07)
    assert min(x["build_weeks"] for x in rows) == 21 and max(x["build_weeks"] for x in rows) == 420
    OUT.mkdir(exist_ok=True)
    write("figure5_rows.csv", rows)

