"""Figure 6 data: annual cost of each build plus annualised public top-ups, relative to the cheapest build serving
both periods, as a function of the per-event charge f (post-opening scenario at 0.60 EUR per battery-side kWh).

Reads only the published result recourse_requirement.json of the fleet-service study. Writes figure_data/figure6_lines.csv
(one row per plotted build: the selected build, the cheapest build serving both periods and every other build with a
lower sizing bill than the latter) and figure_data/figure6_cohorts.csv (break-even charge and the facts in the panel titles).
Stops if any number differs from the paper or if an existing data file would change.
"""
import csv
import io
import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "figure_data"
COHORTS = ("1-5", "6-10", "11-15")
F_MAX = 600.0
# the paper, section 6.10 and table tab:recourse
PAPER = {"1-5": (1, 46.237, 135, "40/20", "40/40"), "6-10": (2, 24.378, 239, "30/20", "50/30"),
         "11-15": (1, 25.952, 422, "40/20", "50/40")}


def kw(name):
    plugs, port, warehouse = map(int, re.match(r"p(\d+)-(\d+)-w(\d+)$", name).groups())
    assert plugs == 1, name
    return f"{port}/{warehouse}"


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
    r = json.loads((study / "recourse_requirement.json").read_text(encoding="utf-8"))
    p = r["plotted_price_eur_kwh"]
    assert p == 0.6
    lines, cohorts = [], []
    for label in COHORTS:
        c = r["cohorts"][label]
        designs = c["test_designs"]
        mid = {k: sum(v["new_sizing_eur_year"]) / 2 for k, v in designs.items()}
        star = c["cheapest_serving_both"]
        base = mid[star]
        rows = []
        for k, v in designs.items():
            if k != star and mid[k] >= base:
                continue                                   # only builds with a lower sizing bill than the star
            role = "selected" if k == c["selected"] else "cheapest_both" if k == star else "other"
            n_ann, e_ann = sum(v["annual_events"]) / 2, sum(v["annual_battery_kwh"]) / 2
            n7 = sum(v["seven_week_events"]) / 2
            assert abs(n_ann - n7 * 52 / 7) < 1e-9, k        # annualised by 52/7
            if k == star:
                assert n_ann == 0 and e_ann == 0
            d0 = mid[k] + p * e_ann - base                   # difference at f = 0, EUR per year
            rows.append(dict(cohort=label, build=k, role=role, ratings_kw=kw(k), sizing_bill_mid_eur=round(mid[k], 2),
                             seven_week_events=int(n7), annual_events=round(n_ann, 6),
                             annual_battery_kwh=round(e_ann, 4), diff_at_0_keur=round(d0 / 1000, 6),
                             diff_at_600_keur=round((d0 + F_MAX * n_ann) / 1000, 6),
                             slope_keur_per_eur=round(n_ann / 1000, 9)))
        sel = next(x for x in rows if x["role"] == "selected")
        n7_sel = sel["seven_week_events"]
        e7_sel = sum(designs[sel["build"]]["seven_week_battery_kwh"]) / 2
        thr = next(t for t in c["threshold"] if t["p"] == p)["eur_per_event"]
        f_star = -sel["diff_at_0_keur"] / sel["slope_keur_per_eur"]
        assert thr[0] - 0.05 <= f_star <= thr[1] + 0.05, (label, f_star, thr)
        n_other = sum(x["role"] == "other" for x in rows)
        # against the paper
        events, kwh, f_round, sel_kw, star_kw = PAPER[label]
        assert (n7_sel, round(e7_sel, 3), round(f_star), sel["ratings_kw"], kw(star)) == \
            (events, kwh, f_round, sel_kw, star_kw), label
        assert all(x["seven_week_events"] >= 1 for x in rows if x["role"] == "other"), "others also need top-ups"
        cohorts.append(dict(cohort=label, selected=sel["build"], selected_kw=sel["ratings_kw"], star=star,
                            star_kw=kw(star), seven_week_events=n7_sel, seven_week_kwh=round(e7_sel, 3),
                            f_star_low=round(thr[0], 3), f_star_high=round(thr[1], 3), f_star_mid=round(f_star, 3),
                            f_star_label=round(f_star), others=n_other))
        lines += rows
    assert [c["others"] for c in cohorts] == [5, 7, 7]           # ranks 7, 9, 9 minus the selected build and the star
    lo = min(min(x["diff_at_0_keur"], x["diff_at_600_keur"]) for x in lines)
    hi = max(max(x["diff_at_0_keur"], x["diff_at_600_keur"]) for x in lines)
    assert -4.0 < lo and hi < 9.5, (lo, hi)                       # inside the shared vertical axis
    OUT.mkdir(exist_ok=True)
    write("figure6_lines.csv", lines)
    write("figure6_cohorts.csv", cohorts)

