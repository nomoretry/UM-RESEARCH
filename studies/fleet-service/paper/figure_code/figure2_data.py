"""Figure 2 data: sizing bill, relative to the selected build, and seven-week test outcome of every
sizing-feasible rated build (one row per build), with the post hoc facts written on the figure.

Reads only the published results external_designs.json and external_test.json of the fleet-service study.
Writes figure_data/figure2_builds.csv and figure_data/figure2_cohorts.csv, and stops if any number differs from the paper
or if an existing data file would change.
"""
import csv
import io
import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "figure_data"
COHORTS = ("1-5", "6-10", "11-15")
# the paper, section 6.3: rank, premium (one decimal), cheaper builds that all failed, and the two ratings
PAPER = {"1-5": (7, 6.8, 6, "40/20", "40/40"), "6-10": (9, 30.8, 8, "30/20", "50/30"),
         "11-15": (9, 12.6, 8, "40/20", "50/40")}


def ratings(name):
    plugs, port, warehouse = map(int, re.match(r"p(\d+)-(\d+)-w(\d+)$", name).groups())
    return plugs, port, warehouse


def feasible(build, period):
    return all(state == "feasible" for state in build[period].values())


def write(name, rows):
    """Write a CSV; an existing file may only be rewritten with identical content."""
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
    posthoc = json.loads((study / "external_test.json").read_text(encoding="utf-8"))["report_details"]["posthoc"]
    builds, cohorts = [], []
    for label in COHORTS:
        cohort, ph = designs[label], posthoc[label]
        rows = []
        for name, d in cohort["designs"].items():
            if not d["selection_bill"]:            # infeasible in the sizing weeks: no sizing bill
                assert not feasible(d, "selection")
                continue
            low, high = d["selection_bill"]["new"]
            plugs, port, warehouse = ratings(name)
            role = "selected" if name == cohort["selected"] else "cheapest_both" if name == ph["design"] else "other"
            rows.append(dict(cohort=label, build=name, plugs=plugs, port_kw=port, warehouse_kw=warehouse,
                             sizing_bill_low_eur=round(low, 2), sizing_bill_high_eur=round(high, 2),
                             mid=(low + high) / 2, held=int(feasible(d, "evaluation")), role=role))
        rows.sort(key=lambda r: r["mid"])
        sel = next(r for r in rows if r["role"] == "selected")
        star = next(r for r in rows if r["role"] == "cheapest_both")
        for rank, r in enumerate(rows, 1):
            r["rank"] = rank
            r["bill_above_selected_percent"] = round((r["mid"] / sel["mid"] - 1) * 100, 4)
        # counts: every test-feasible build is also sizing-feasible
        n_sizing = sum(feasible(d, "selection") for d in cohort["designs"].values())
        n_held = sum(feasible(d, "evaluation") for d in cohort["designs"].values())
        assert n_sizing == len(rows) and n_held == sum(r["held"] for r in rows), label
        # the selected build is the cheapest and failed; the star is the cheapest build that held
        assert sel["rank"] == 1 and not sel["held"] and star["held"], label
        assert star["rank"] == ph["rank"] == min(r["rank"] for r in rows if r["held"]), label
        cheaper = [r for r in rows if r["rank"] < star["rank"]]
        assert len(cheaper) == ph["cheaper_failed"] and not any(r["held"] for r in cheaper), label
        # premium from the interval midpoints lies in the published interval
        prem = star["bill_above_selected_percent"]
        lo, hi = ph["premium_percent"]
        assert lo - 0.01 <= prem <= hi + 0.01, (label, prem, ph["premium_percent"])
        assert ph["bill"][0] <= star["mid"] <= ph["bill"][1] and ph["selected_bill"][0] <= sel["mid"] <= ph["selected_bill"][1]
        # against the paper's sentences in section 6.3
        rank, pct, n_cheaper, sel_kw, star_kw = PAPER[label]
        assert (star["rank"], round(prem, 1), len(cheaper)) == (rank, pct, n_cheaper), label
        assert f"{sel['port_kw']}/{sel['warehouse_kw']}" == sel_kw and f"{star['port_kw']}/{star['warehouse_kw']}" == star_kw
        assert sel["plugs"] == 1 and star["plugs"] == 1
        cohorts.append(dict(cohort=label, n_menu=len(cohort["designs"]), n_sizing_feasible=n_sizing, n_held=n_held,
                            n_failed=n_sizing - n_held, selected=sel["build"], cheapest_both=star["build"],
                            cheapest_both_rank=star["rank"], premium_percent=round(prem, 4),
                            premium_percent_low=round(lo, 4), premium_percent_high=round(hi, 4),
                            cheaper_failed=ph["cheaper_failed"],
                            max_bill_above_selected_percent=max(r["bill_above_selected_percent"] for r in rows)))
        for r in rows:
            r["sizing_bill_mid_keur"] = round(r.pop("mid") / 1000, 4)
        builds += rows
    assert [(c["n_sizing_feasible"], c["n_held"]) for c in cohorts] == [(24, 8), (22, 9), (20, 7)]
    assert all(c["n_menu"] == 35 for c in cohorts)
    assert max(c["max_bill_above_selected_percent"] for c in cohorts) < 110      # inside the axis (to 110 %)
    OUT.mkdir(exist_ok=True)
    write("figure2_builds.csv", builds)
    write("figure2_cohorts.csv", cohorts)

