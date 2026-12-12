"""Derive the data table behind each paper figure from the published JSON results.

Every function reads only published results of this study and stops if a number stated in a figure or its
caption differs from them. ``write`` saves one CSV per table; the figures are drawn from those CSV files.
"""
from collections import Counter
import csv
from datetime import datetime, timezone
import re

from make_tables import HERE, feasible, load


COHORTS = ("1-5", "6-10", "11-15")
TABLES = ("figure1_calendar", "figure1_cohorts", "figure1_events", "figure2_builds", "figure2_cohorts",
          "figure3_envelopes", "figure3_windows", "figure3_segments", "figure4_cells", "figure5_rows",
          "figure6_lines", "figure6_breakeven")


def build_ratings(name):
    return tuple(map(int, re.fullmatch(r"p(\d+)-(\d+)-w(\d+)", name).groups()))


def design_timeline():
    """Shared calendar, cohort roles and complete-day counts, and the freeze-and-open events."""
    report = load("external_test.json")
    model = report["model"]
    assert model["calendar_weeks"] == [12, 7]
    calendar = [dict(period="sizing", start=model["selection_dates"][0], end=model["selection_dates"][1], weeks=12),
                dict(period="test", start=model["evaluation_dates"][0], end=model["evaluation_dates"][1], weeks=7)]
    assert [calendar[0]["start"], calendar[0]["end"], calendar[1]["start"], calendar[1]["end"]] == [
        "2021-09-27", "2021-12-19", "2021-12-20", "2022-02-06"]
    with (HERE / "table1_cohorts.csv").open(encoding="utf-8", newline="") as stream:
        table1 = {row["Ranks"]: row for row in csv.DictReader(stream)}
    cohorts = []
    for label in ("1-5", "6-10", "11-15", "16-18"):
        row = table1[label]
        sizing_days, test_days = (int(x) for x in row["Complete days"].split(" / "))
        if label in report["cohorts"]:
            assert report["cohorts"][label]["complete_days"] == [sizing_days, test_days], label
        cohorts.append(dict(cohort=label, role=row["Role"], complete_days_sizing=sizing_days,
                            complete_days_test=test_days, test_day_minimum=model["complete_day_thresholds"][1],
                            outcome=row["Outcome"]))
    assert [c["role"] for c in cohorts] == ["Post hoc reference", "Primary", "Primary", "Secondary"]
    assert cohorts[3]["complete_days_test"] == 21 and cohorts[3]["test_day_minimum"] == 28
    timeline = report["report_details"]["timeline"]
    events = []
    for name, key in (("Manifest created", "manifest_created_utc"), ("Block confirmed", "block_utc"),
                      ("Opening authorised", "authorization")):
        moment = datetime.fromisoformat(timeline[key]).astimezone(timezone.utc)
        events.append(dict(event=name, utc=moment.strftime("%Y-%m-%d %H:%M:%S")))
    assert [e["utc"][11:] for e in events] == ["09:43:08", "09:54:39", "10:34:39"], events
    return {"figure1_calendar": calendar, "figure1_cohorts": cohorts, "figure1_events": events}


def cost_service():
    """Sizing bill and test outcome of every sizing-feasible rated build."""
    designs = load("external_designs.json")["cohorts"]
    posthoc = load("external_test.json")["report_details"]["posthoc"]
    builds, cohorts = [], []
    for label in COHORTS:
        cohort = designs[label]
        best = posthoc[label]["design"]
        rows = []
        for name, d in cohort["designs"].items():
            if not d["selection_bill"]:          # infeasible in the sizing weeks: no sizing bill
                assert not feasible(d, "selection")
                continue
            low, high = d["selection_bill"]["new"]
            plugs, port, warehouse = build_ratings(name)
            role = "selected" if name == cohort["selected"] else "cheapest_both" if name == best else "other"
            rows.append(dict(cohort=label, build=name, plugs=plugs, port_kw=port, warehouse_kw=warehouse,
                             sizing_bill_low_eur=round(low, 2), sizing_bill_high_eur=round(high, 2),
                             sizing_bill_mid_keur=round((low + high) / 2 / 1000, 4),
                             held=int(feasible(d, "evaluation")), role=role))
        rows.sort(key=lambda r: r["sizing_bill_mid_keur"])
        for rank, r in enumerate(rows, 1):
            r["rank"] = rank
        n_sizing = sum(feasible(d, "selection") for d in cohort["designs"].values())
        n_test = sum(feasible(d, "evaluation") for d in cohort["designs"].values())
        # Every test-feasible build is also sizing-feasible, so the held row carries n_test.
        assert n_test == sum(r["held"] for r in rows) and n_sizing == len(rows), label
        selected = next(r for r in rows if r["role"] == "selected")
        both = next(r for r in rows if r["role"] == "cheapest_both")
        assert selected["rank"] == 1 and not selected["held"] and both["held"], label
        assert both["rank"] == posthoc[label]["rank"], label
        assert all(not r["held"] for r in rows if r["rank"] < both["rank"]), label
        percent = posthoc[label]["premium_percent"]
        cohorts.append(dict(cohort=label, n_menu=len(cohort["designs"]), n_sizing_feasible=n_sizing,
                            n_test_feasible=n_test, selected=selected["build"], cheapest_both=both["build"],
                            cheapest_both_rank=both["rank"], premium_percent_low=round(percent[0], 3),
                            premium_percent_high=round(percent[1], 3)))
        builds += rows
    expected = {"1-5": (24, 8, 7, 6.8), "6-10": (22, 9, 9, 30.8), "11-15": (20, 7, 9, 12.6)}
    for c in cohorts:
        n_sizing, n_test, rank, percent = expected[c["cohort"]]
        assert (c["n_sizing_feasible"], c["n_test_feasible"], c["cheapest_both_rank"]) == (n_sizing, n_test, rank), c
        assert round(c["premium_percent_low"], 1) == percent == round(c["premium_percent_high"], 1), c
        assert c["n_menu"] == 35
    return {"figure2_builds": builds, "figure2_cohorts": cohorts}


def envelope(segment, family, payload):
    """Debit trip energy at arrival. Stop the selected trace at the first event without a finite bound."""
    xs, ys = [0.0], [payload["initial_kwh"]]
    port, warehouse = segment[family].split("-")[1:]
    rating = {"PORT": int(port), "WAREHOUSE": int(warehouse[1:])}
    for event in segment["events"]:
        value = event[family + "_upper_kwh"]
        if value is None:
            break
        a, b = event["start_h"], event["end_h"]
        last = ys[-1]
        xs.append(a)
        ys.append(last)
        if event["kind"] == "trip":
            xs.append(b)
            ys.append(last)
        elif value == payload["capacity_kwh"]:
            slope = rating[event["site"]] * payload["efficiency"]
            if slope:
                xs.append(min(b, a + (value - last) / slope))
                ys.append(value)
        xs.append(b)
        ys.append(value)
    return xs, ys


def reachable_energy():
    """Single-truck exclusive-access reachable energy on the four failed test segments."""
    payload = load("external_segments.json")
    assert (payload["initial_kwh"], payload["reserve_kwh"], payload["capacity_kwh"]) == (150.0, 30.0, 300.0)
    envelopes, windows, segments = [], [], []
    for i, s in enumerate(payload["segments"], 1):
        sid = f"S{i}"
        for family in ("selected", "baseline"):
            for x, y in zip(*envelope(s, family, payload)):
                envelopes.append(dict(segment=sid, family=family, hours=round(x, 5), upper_kwh=round(y, 4)))
        for e in s["events"]:
            if e["kind"] == "window":
                windows.append(dict(segment=sid, site=e["site"].lower(), start_h=round(e["start_h"], 5),
                                    end_h=round(e["end_h"], 5)))
        end_h = max(e["end_h"] for e in s["events"])
        binding = {"single_truck_terminal_energy": "terminal", "single_truck_leg_boundary": "reserve"}[s["constraint"]]
        target = payload["initial_kwh"] if binding == "terminal" else payload["reserve_kwh"]
        assert abs(target - s["upper_kwh"] - s["deficit_kwh"]) < 1e-6, sid
        segments.append(dict(segment=sid, cohort=s["cohort"], dates=" to ".join(s["dates"]), selected=s["selected"],
                             baseline=s["baseline"], binding=binding, upper_kwh=round(s["upper_kwh"], 2),
                             deficit_kwh=round(s["deficit_kwh"], 2), end_h=round(end_h, 3)))
    assert [(r["cohort"], r["deficit_kwh"]) for r in segments] == [
        ("1-5", 46.24), ("6-10", 23.68), ("6-10", 0.70), ("11-15", 25.95)], segments
    return {"figure3_envelopes": envelopes, "figure3_windows": windows, "figure3_segments": segments}


def segment_ratings():
    """Minimum port and warehouse ratings needed by each registered segment, counted per cell.

    Each rating is the minimum at one site with the other site at its maximum rated power. A cell exceeds
    the selected build when either rating is above the selected build's rating at that site.
    """
    designs = load("external_designs.json")["cohorts"]
    rows = []
    for label in COHORTS:
        c = designs[label]
        _, selected_port, selected_warehouse = build_ratings(c["selected"])
        for period in ("selection", "evaluation"):
            counts = Counter((r["PORT"], r["WAREHOUSE"]) for r in c["required_ratings_kw"][period])
            assert all(None not in k for k in counts)
            for (port, warehouse), n in sorted(counts.items()):
                rows.append(dict(cohort=label, period="sizing" if period == "selection" else "test", port_kw=port,
                                 warehouse_kw=warehouse, segments=n, selected_port_kw=selected_port,
                                 selected_warehouse_kw=selected_warehouse,
                                 exceeds_selected=int(port > selected_port or warehouse > selected_warehouse)))
    total = Counter((r["cohort"], r["period"]) for r in rows for _ in range(r["segments"]))
    assert [total[(c, p)] for p in ("sizing", "test") for c in COHORTS] == [56, 43, 46, 31, 21, 20], total
    assert all(r["port_kw"] <= 20 and r["warehouse_kw"] <= 20 for r in rows if r["period"] == "sizing")
    over = {c: sum(r["segments"] for r in rows if r["cohort"] == c and r["exceeds_selected"]) for c in COHORTS}
    assert over == {"1-5": 1, "6-10": 2, "11-15": 1}, over       # the failed segments of the test weeks
    return {"figure4_cells": rows}


def reliability_audit():
    """Observed subsequent build-week failure frequency against two 95% zero-failure bounds."""
    report = load("reliability_check.json")
    assert report["confidence"] == 0.95 and report["menu_size"] == 35
    rows = []
    for x in report["rows"]:
        k = x["k"]
        assert abs(x["fixed_bound"] - (1 - 0.05 ** (1 / k))) < 1e-12
        assert abs(x["menu_bound"] - (1 - (0.05 / 35) ** (1 / k))) < 1e-12
        assert abs(x["frequency"] - x["failed_build_weeks"] / x["build_weeks"]) < 1e-12
        rows.append(dict(cohort=x["cohort"], k=k, eligible_builds=x["eligible"],
                         failed_build_weeks=x["failed_build_weeks"], build_weeks=x["build_weeks"],
                         frequency=round(x["frequency"], 10), fixed_bound=round(x["fixed_bound"], 10),
                         menu_bound=round(x["menu_bound"], 10)))
    assert len(rows) == 21
    over_fixed = [(x["cohort"], x["k"]) for x in rows if x["frequency"] > x["fixed_bound"]]
    assert over_fixed == [("1-5", 16)] and not [x for x in rows if x["frequency"] > x["menu_bound"]], over_fixed
    hit = next(x for x in rows if (x["cohort"], x["k"]) == ("1-5", 16))
    assert (round(hit["frequency"] * 100, 2), round(hit["fixed_bound"] * 100, 2)) == (27.78, 17.07)
    return {"figure5_rows": rows}


def recourse_cost():
    """Annual cost of each build plus public top-ups as a function of the per-event charge.

    Per cohort: the selected build, the cheapest build serving both periods and every other sizing-feasible
    build cheaper in sizing than the latter. Cost line: bill + p * E + f * N at p = 0.60 EUR/kWh.
    """
    report = load("recourse_requirement.json")
    price = report["plotted_price_eur_kwh"]
    assert price == 0.6
    lines, breakeven = [], []
    for label in COHORTS:
        c = report["cohorts"][label]
        designs = c["test_designs"]
        mid = {k: sum(v["new_sizing_eur_year"]) / 2 for k, v in designs.items()}
        both = c["cheapest_serving_both"]
        for k, v in designs.items():
            if k != both and mid[k] >= mid[both]:
                continue
            role = "selected" if k == c["selected"] else "cheapest_both" if k == both else "other"
            events = sum(v["annual_events"]) / 2
            energy = sum(v["annual_battery_kwh"]) / 2
            if k == both:
                assert events == 0 and energy == 0
            lines.append(dict(cohort=label, build=k, role=role, sizing_bill_mid_eur=round(mid[k], 2),
                              annual_events=round(events, 6), annual_battery_kwh=round(energy, 4),
                              intercept_eur=round(mid[k] + price * energy, 2), slope_eur_per_eur=round(events, 6)))
        threshold = next(t for t in c["threshold"] if t["p"] == price)["eur_per_event"]
        selected = next(x for x in lines if x["cohort"] == label and x["role"] == "selected")
        cheapest = next(x for x in lines if x["cohort"] == label and x["role"] == "cheapest_both")
        f_mid = (cheapest["intercept_eur"] - selected["intercept_eur"]) / selected["slope_eur_per_eur"]
        assert threshold[0] - 0.05 <= f_mid <= threshold[1] + 0.05, (label, f_mid, threshold)
        breakeven.append(dict(cohort=label, p_eur_kwh=price, f_star_low=round(threshold[0], 2),
                              f_star_high=round(threshold[1], 2), f_star_mid=round(f_mid, 2),
                              cost_at_f_star_keur=round(cheapest["intercept_eur"] / 1000, 4)))
    counts = {c: sum(1 for x in lines if x["cohort"] == c and x["role"] == "other") for c in COHORTS}
    assert counts == {"1-5": 5, "6-10": 7, "11-15": 7}, counts      # ranks 7, 9, 9 minus selected and itself
    assert [round(b["f_star_low"]) for b in breakeven] == [135, 239, 422], breakeven
    return {"figure6_lines": lines, "figure6_breakeven": breakeven}


def build():
    tables = {}
    for derive in (design_timeline, cost_service, reachable_energy, segment_ratings, reliability_audit,
                   recourse_cost):
        tables.update(derive())
    assert tuple(tables) == TABLES
    return tables


def write(output, replace=False):
    """Save every table as CSV with LF line endings and return the rows as read back from those files."""
    output.mkdir(parents=True, exist_ok=True)
    rows = {}
    for name, table in build().items():
        path = output / (name + ".csv")
        with path.open("w" if replace else "x", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(table[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(table)
        with path.open(encoding="utf-8", newline="") as stream:
            rows[name] = list(csv.DictReader(stream))
    return rows
