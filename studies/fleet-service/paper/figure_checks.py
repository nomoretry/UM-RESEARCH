"""Read the displayed series from each figure and compare them with the published results.

The expected values are computed here from the published JSON files, not taken from the figure code.
Two kinds of expected value are derived rather than read: the corner points where a truck reaches full
charge in Figure 3 follow from the published power rating and efficiency, and the axis ranges follow from
the plotted data. The block height shown in Figure 1 is read from the published external-test report.
"""
from collections import Counter
from datetime import date, datetime, timezone
import math
import re

from make_tables import CASE, load


COHORTS = ("1-5", "6-10", "11-15")
LEVELS = [0, 20, 30, 40, 50]
FMAX = 600.0


def trucks(label):
    return "Trucks " + label.replace("-", "–")


def kw(build):
    port, warehouse = re.fullmatch(r"p1-(\d+)-w(\d+)", build).groups()
    return int(port), int(warehouse)


def ratings(build):
    return "{}/{} kW".format(*kw(build))


def day(text):
    d = date.fromisoformat(text)
    return f"{d.day} {d.strftime('%b')} {d.year}"


def all_feasible(states):
    return set(states.values()) == {"feasible"}


def same(a, b):
    """Equal structures; numbers may differ by floating-point rounding only."""
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or isinstance(b, str):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def texts(fig):
    shown = [*fig.texts, *(t for ax in fig.axes for t in ax.texts),
             *(t for legend in fig.legends for t in legend.get_texts())]
    return {t.get_text() for t in shown if t.get_text()}


def limits(ax):
    return [list(map(float, ax.get_xlim())), list(map(float, ax.get_ylim()))]


def block_height():
    """Block height as printed in the published external-test report."""
    line, = [row for row in (CASE / "external_test.md").read_text(encoding="utf-8").splitlines()
             if row.startswith("| Block height |")]
    return line.split("|")[2].strip()


def points(line):
    return [(float(x), float(y)) for x, y in zip(line.get_xdata(), line.get_ydata(), strict=True)]


def by_gid(ax):
    return {line.get_gid(): line for line in ax.lines if line.get_gid()}


# Figure 1 --------------------------------------------------------------------------------------------

def timeline_plotted(fig):
    calendar, events = fig.axes
    return dict(weeks=[p.get_width() for p in calendar.patches],
                dates=[t.get_text() for t in calendar.get_xticklabels()],
                minutes=sorted(float(line.get_xdata()[0]) for line in events.lines if line.get_marker() == "o"),
                limits=limits(calendar)[0], text=texts(fig))


def timeline_expected():
    report = load("external_test.json")
    model = report["model"]
    labels = [report["original_posthoc_reference"]["cohort"], *report["cohorts"]]
    # The figure shows whole seconds.
    moments = [datetime.fromisoformat(report["report_details"]["timeline"][key]).astimezone(timezone.utc)
               .replace(microsecond=0) for key in ("manifest_created_utc", "block_utc", "authorization")]
    base = moments[0].replace(minute=30, second=0)
    required = {trucks(label) for label in labels} | {m.strftime("%H:%M:%S") for m in moments}
    required |= {f"Sizing weeks ({model['calendar_weeks'][0]})", f"Test weeks ({model['calendar_weeks'][1]})"}
    opened = moments[0].date().isoformat()
    required |= {f"External test (trucks 6–18) · {day(opened)}, UTC", f"Bitcoin block {block_height()} confirmed"}
    for cohort in report["cohorts"].values():
        if cohort["complete_days"][1] < model["complete_day_thresholds"][1]:
            required.add(f"{cohort['complete_days'][1]} of {model['complete_day_thresholds'][1]} complete days")
    return dict(weeks=model["calendar_weeks"] * len(labels),
                dates=[day(model["selection_dates"][0]), day(model["evaluation_dates"][0]),
                       day(model["evaluation_dates"][1])],
                minutes=[(m - base).total_seconds() / 60 for m in moments],
                limits=[0, sum(model["calendar_weeks"])], text=required)


# Figure 2 and its two summary variants ---------------------------------------------------------------

def cost_plotted(fig):
    return dict(panels=[{gid: (float(line.get_xdata()[0]), bool(line.get_ydata()[0] > .5), line.get_marker())
                         for gid, line in by_gid(ax).items()} for ax in fig.axes],
                limits=[limits(ax) for ax in fig.axes], text=texts(fig))


def cost_expected(wording):
    designs = load("external_designs.json")["cohorts"]
    posthoc = load("external_test.json")["report_details"]["posthoc"]
    panels, ranges, required = [], [], set()
    for label in COHORTS:
        cohort = designs[label]
        best = posthoc[label]["design"]
        builds = {name: d for name, d in cohort["designs"].items() if d["selection_bill"]}
        panels.append({name: (round(sum(d["selection_bill"]["new"]) / 2000, 4), all_feasible(d["evaluation"]),
                              "s" if name == cohort["selected"] else "*" if name == best else "o")
                       for name, d in builds.items()})
        required.add(wording.format(h=sum(all_feasible(d["evaluation"]) for d in cohort["designs"].values()),
                                    n=sum(all_feasible(d["selection"]) for d in cohort["designs"].values())))
        required |= {"{}/{}".format(*kw(cohort["selected"])), "{}/{}".format(*kw(best))}
        bills = [bill for bill, _, _ in panels[-1].values()]
        low, span = min(bills), max(bills) - min(bills)
        ranges.append([[low - span * 0.08 - span * 0.22, max(bills) + span * 0.08], [-0.55, 1.55]])
    return dict(panels=panels, limits=ranges, text=required)


# Figure 3 --------------------------------------------------------------------------------------------

def trace(segment, family, payload):
    """Translate published event endpoints into the figure's piecewise path."""
    path = [(0., payload["initial_kwh"])]
    _, port, warehouse = segment[family].split("-")
    power = {"PORT": int(port), "WAREHOUSE": int(warehouse[1:])}
    for event in segment["events"]:
        value = event[family + "_upper_kwh"]
        if value is None:
            break
        a, b = event["start_h"], event["end_h"]
        previous = path[-1][1]
        path.append((a, previous))
        if event["kind"] == "trip":
            path.append((b, previous))
        elif value == payload["capacity_kwh"] and power[event["site"]]:
            fill = (value - previous) / (power[event["site"]] * payload["efficiency"])
            path.append((min(b, a + fill), value))
        path.append((b, value))
    return [(round(x, 5), round(y, 4)) for x, y in path]


def energy_plotted(fig):
    panels = []
    for ax in fig.axes:
        lines = by_gid(ax)
        panels.append(dict(windows=sorted((p.get_x(), p.get_x() + p.get_width()) for p in ax.patches),
                           baseline=points(lines["baseline"]), selected=points(lines["selected"]),
                           shortfall=points(lines["shortfall"])[0],
                           levels=sorted(float(line.get_ydata()[0]) for line in ax.lines
                                         if not line.get_gid() and len(set(line.get_ydata())) == 1),
                           limits=limits(ax)))
    return dict(panels=panels, text=texts(fig))


def energy_expected():
    payload = load("external_segments.json")
    panels, required = [], set()
    for s in payload["segments"]:
        selected = trace(s, "selected", payload)
        panels.append(dict(
            windows=sorted((round(e["start_h"], 5), round(e["end_h"], 5)) for e in s["events"] if e["kind"] == "window"),
            baseline=trace(s, "baseline", payload), selected=selected, shortfall=selected[-1],
            levels=[payload["reserve_kwh"], payload["initial_kwh"]]))
        baseline = panels[-1]["baseline"]
        end = max(round(max(e["end_h"] for e in s["events"]), 3), *(x for x, _ in selected + baseline))
        panels[-1]["limits"] = [[0, end * 1.04], [-50, 320]]
        first, *rest = s["dates"]
        dates = f"{first} to {rest[-1][5:]}" if rest else first
        required |= {f"{trucks(s['cohort'])} · {dates} · selected {ratings(s['selected'])}",
                     f"−{s['deficit_kwh']:.2f} kWh"}
    return dict(panels=panels, text=required)


# Figure 4 --------------------------------------------------------------------------------------------

def ratings_plotted(fig):
    panels = []
    for ax in fig.axes:
        cells = {(LEVELS[round(t.get_position()[0])], LEVELS[round(t.get_position()[1])]): int(t.get_text())
                 for t in ax.texts}
        hatched = sorted((LEVELS[round(p.get_x() + .45)], LEVELS[round(p.get_y() + .45)])
                         for p in ax.patches if p.get_hatch())
        outline = [(LEVELS[round(p.get_width() - 1)], LEVELS[round(p.get_height() - 1)])
                   for p in ax.patches if not p.get_fill()]
        panels.append(dict(cells=cells, above=hatched, outline=outline, limits=limits(ax)))
    return dict(panels=panels, text=texts(fig))


def ratings_expected():
    designs = load("external_designs.json")["cohorts"]
    panels, required = [], set()
    for phase, period in (("selection", "Sizing weeks"), ("evaluation", "Test weeks")):
        for label in COHORTS:
            cohort = designs[label]
            port, warehouse = kw(cohort["selected"])
            rows = cohort["required_ratings_kw"][phase]
            cells = dict(Counter((r["PORT"], r["WAREHOUSE"]) for r in rows))
            panels.append(dict(cells=cells, above=sorted(k for k in cells if k[0] > port or k[1] > warehouse),
                               outline=[(port, warehouse)],
                               limits=[[-0.5, len(LEVELS) - 0.5], [-0.5, len(LEVELS) - 0.5]]))
            required |= {f"{period}, {len(rows)} segments", trucks(label)}
    return dict(panels=panels, text=required)


# Figure 5 --------------------------------------------------------------------------------------------

def reliability_plotted(fig):
    return dict(panels=[{gid: points(line) for gid, line in by_gid(ax).items()} for ax in fig.axes],
                limits=[limits(ax) for ax in fig.axes], text=texts(fig))


def reliability_expected():
    report = load("reliability_check.json")
    panels, required = [], set()
    for label in COHORTS:
        rows = sorted((r for r in report["rows"] if r["cohort"] == label), key=lambda r: r["k"])
        panels.append({gid: [(r["k"], 100 * round(r[key], 10)) for r in rows]
                       for gid, key in (("menu", "menu_bound"), ("fixed", "fixed_bound"), ("observed", "frequency"))})
        required.add(trucks(label))
        for r in rows:
            if r["frequency"] > r["fixed_bound"]:
                required.add(f"{r['failed_build_weeks']}/{r['build_weeks']} = {100 * r['frequency']:.2f}%\n"
                             f"fixed-build bound {100 * r['fixed_bound']:.2f}%")
    required |= {f"Fixed-build {report['confidence']:.0%} bound",
                 f"{report['menu_size']}-build {report['confidence']:.0%} bound"}
    # The windows run from 4 to 16 weeks and every bound lies below 85%.
    weeks = [r["k"] for r in report["rows"]]
    assert (min(weeks), max(weeks)) == (4, 16) and max(r["menu_bound"] for r in report["rows"]) < 0.85
    return dict(panels=panels, limits=[[[3, 17], [-2, 85]]] * len(COHORTS), text=required)


# Figure 6 --------------------------------------------------------------------------------------------

def recourse_plotted(fig):
    panels = []
    for ax in fig.axes:
        lines = by_gid(ax)
        marker = points(lines.pop("breakeven"))[0]
        panels.append(dict(lines={gid: points(line) for gid, line in lines.items()}, breakeven=marker,
                           limits=limits(ax)))
    return dict(panels=panels, text=texts(fig))


def recourse_expected():
    report = load("recourse_requirement.json")
    price = report["plotted_price_eur_kwh"]
    panels, required = [], set()
    for label in COHORTS:
        cohort = report["cohorts"][label]
        designs = cohort["test_designs"]
        bill = {k: sum(v["new_sizing_eur_year"]) / 2 for k, v in designs.items()}
        both, selected = cohort["cheapest_serving_both"], cohort["selected"]
        lines, intercept, slope = {}, {}, {}
        for k, v in designs.items():
            if k == both or bill[k] < bill[both]:
                intercept[k] = round(bill[k] + price * sum(v["annual_battery_kwh"]) / 2, 2)
                slope[k] = round(sum(v["annual_events"]) / 2, 6)
                lines[k] = [(0, intercept[k] / 1000), (FMAX, intercept[k] / 1000 + slope[k] / 1000 * FMAX)]
        low = next(t for t in cohort["threshold"] if t["p"] == price)["eur_per_event"][0]
        ends = [y for line in lines.values() for _, y in line]
        bottom, span = min(ends), max(ends) - min(ends)
        panels.append(dict(lines=lines, breakeven=(
            round((intercept[both] - intercept[selected]) / slope[selected], 2), round(intercept[both] / 1000, 4)),
            limits=[[0, FMAX], [bottom - span * 0.22, max(ends) + span * 0.06]]))
        required |= {f"f* ≈ €{round(round(low, 2))} per event",
                     f"{trucks(label)} · {ratings(selected)} vs {ratings(both)}"}
    return dict(panels=panels, text=required)


CHECKS = {
    "figure1_design_timeline": (timeline_plotted, timeline_expected),
    "figure2_cost_service": (cost_plotted, lambda: cost_expected("Held {h} of {n}")),
    "summary_figure2_en": (cost_plotted, lambda: cost_expected("Completed: {h} of {n}")),
    "summary_figure2_zh": (cost_plotted, lambda: cost_expected("全部完成 {h} / {n} 套")),
    "figure3_reachable_energy": (energy_plotted, energy_expected),
    "figure4_segment_ratings": (ratings_plotted, ratings_expected),
    "figure5_reliability_audit": (reliability_plotted, reliability_expected),
    "figure6_recourse_cost": (recourse_plotted, recourse_expected),
}


def verify_figure(name, fig):
    plotted, expected = (part() if i else part(fig) for i, part in enumerate(CHECKS[name]))
    missing = expected.pop("text") - plotted.pop("text")
    if missing:
        raise ValueError(f"{name}: text missing from the figure: {sorted(missing)}")
    if not same(plotted, expected):
        differing = [key for key in expected if not same(plotted.get(key), expected[key])]
        raise ValueError(f"{name}: plotted series differ from the published JSON in {differing}")
