"""Read what each figure shows and compare it with the published results.

The expected values are computed here from the published JSON files, independently of the data and drawing
modules in figure_code/. Checked per figure: the plotted series and their positions, the axis ranges, marker
sizes where a size carries data, the charging-window bands, and the numbers written as text. Text is compared
block by block (a panel, a calendar row, an event), so a number that is wrong in one panel is not hidden by the
same number being right in another.

Derived rather than read: the corner points where a truck reaches full charge in Figure 3 follow from the
published power rating and efficiency; axis ranges and the clock axis of Figure 1 follow from the plotted
data; the block height in Figure 1 is read from the published external-test report.
"""
from collections import Counter
from datetime import date, datetime, timezone
import math
import re

from make_tables import CASE, load


COHORTS = ("1-5", "6-10", "11-15")
LEVELS = (0, 20, 30, 40, 50)
PT_PER_MM = 72 / 25.4


def trucks(label):
    return "Trucks " + label.replace("-", "–")


def kw(build):
    port, warehouse = re.fullmatch(r"p1-(\d+)-w(\d+)", build).groups()
    return int(port), int(warehouse)


def all_feasible(states):
    return set(states.values()) == {"feasible"}


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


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
    shown = [*fig.texts, *(t for legend in fig.legends for t in legend.get_texts())]
    for ax in fig.axes:
        shown += [*ax.texts, ax.xaxis.label, ax.yaxis.label, *ax.get_xticklabels(), *ax.get_yticklabels()]
    return {t.get_text() for t in shown if t.get_text()}


def axis_texts(*axes):
    """Everything written inside the given axes: annotations, tick labels and axis labels."""
    shown = []
    for ax in axes:
        shown += [*ax.texts, ax.xaxis.label, ax.yaxis.label, *ax.get_xticklabels(), *ax.get_yticklabels()]
    return {t.get_text() for t in shown if t.get_text()}


def panel_blocks(fig, groups, titles):
    """One set of strings per panel: the panel's axes plus its `titles` consecutive figure-level strings."""
    heads = [t.get_text() for t in fig.texts]
    return [axis_texts(*axes) | set(heads[i * titles:(i + 1) * titles]) for i, axes in enumerate(groups)]


def limits(ax):
    return [list(map(float, ax.get_xlim())), list(map(float, ax.get_ylim()))]


def points(line):
    return [(float(x), float(y)) for x, y in zip(line.get_xdata(), line.get_ydata(), strict=True)]


def by_gid(ax):
    return {line.get_gid(): line for line in ax.lines if line.get_gid()}


def block_height():
    """Block height as printed in the published external-test report."""
    line, = [row for row in (CASE / "external_test.md").read_text(encoding="utf-8").splitlines()
             if row.startswith("| Block height |")]
    return line.split("|")[2].strip()


def day(d, year=True):
    return f"{d.day} {d.strftime('%b')}" + (f" {d.year}" if year else "")


# Figure 1 --------------------------------------------------------------------------------------------

def timeline_plotted(fig):
    calendar, clock = fig.axes
    events = by_gid(clock)
    return dict(
        bars=[(p.get_x(), p.get_width(), bool(p.get_hatch())) for p in calendar.patches],
        weeks=limits(calendar)[0], week_ticks=[float(t) for t in calendar.get_xticks()],
        minutes=[float(events[f"event_point_{k}"].get_xdata()[0]) for k in (1, 2, 3)],
        bracket=sorted({float(x) for x in events["bracket_40_min"].get_xdata()}),
        clock=limits(clock)[0], clock_labels=[t.get_text() for t in clock.get_xticklabels()], text=texts(fig),
        blocks=[{t.get_text() for t in calendar.texts if math.floor(t.get_position()[1]) == row}
                for row in range(len(calendar.patches) // 2)]
        + [{t.get_text() for t in clock.texts if abs(t.get_position()[0] - x) < 1e-6}
           for x in (float(events[f"event_point_{k}"].get_xdata()[0]) for k in (1, 2, 3))])


def timeline_expected():
    report = load("external_test.json")
    model = report["model"]
    sizing, test = model["calendar_weeks"]
    labels = [report["original_posthoc_reference"]["cohort"], *report["cohorts"]]
    evaluable = [True] + [c["complete_days"][1] >= model["complete_day_thresholds"][1]
                          for c in report["cohorts"].values()]
    bars = [bar for ok in evaluable for bar in ((0, sizing, False), (sizing, test, ok))]
    timeline = report["report_details"]["timeline"]
    moments = [datetime.fromisoformat(timeline[key]).astimezone(timezone.utc)
               for key in ("manifest_created_utc", "block_utc", "authorization")]
    # the clock axis runs over the ten-minute marks around the three events
    start = moments[0].replace(minute=moments[0].minute // 10 * 10, second=0, microsecond=0)
    minutes = [(m - start).total_seconds() / 60 for m in moments]
    span = math.ceil(minutes[-1] / 10) * 10
    s0, s1 = (date.fromisoformat(d) for d in model["selection_dates"])
    t0, t1 = (date.fromisoformat(d) for d in model["evaluation_dates"])
    opened = moments[0].date()
    required = {trucks(label) for label in labels} | {m.strftime("%H:%M:%S") for m in moments}
    required |= {f"Sizing weeks ({sizing})", f"Test weeks ({test})", f"{day(s0, False)}–{day(s1)}",
                 f"{day(t0)}–{day(t1)}", f"Weeks from Monday {s0.day} {s0.strftime('%B')} {s0.year}",
                 f"Time on {opened.day} {opened.strftime('%B')} {opened.year} (UTC)",
                 f"Timestamped in\nBitcoin block {block_height()}",
                 f"{round((moments[2] - moments[1]).total_seconds() / 60)} min"}
    assert s0.weekday() == 0
    role = {"primary": "primary sub-fleet", "secondary": "secondary group"}
    rows = [{trucks(labels[0]), "earlier holdout · post hoc reference"}]
    for label, cohort in report["cohorts"].items():
        rows.append({trucks(label), role[cohort["role"]]})
        if cohort["complete_days"][1] < model["complete_day_thresholds"][1]:
            rows[-1] |= {f"{cohort['complete_days'][1]} of {model['complete_day_thresholds'][1]} complete days",
                         "  not evaluable"}
    names = ("Manifest created", f"Timestamped in\nBitcoin block {block_height()}", "Opening authorized")
    blocks = rows + [{m.strftime("%H:%M:%S"), name} for m, name in zip(moments, names)]
    required |= set().union(*blocks)
    return dict(
        bars=bars, weeks=[0, sizing + test], week_ticks=[0, 4, 8, sizing, 16, sizing + test],
        minutes=[round(m, 6) for m in minutes], bracket=[round(minutes[1], 6), round(minutes[2], 6)],
        clock=[0, span],
        clock_labels=[f"{(start.hour * 60 + start.minute + t) // 60:02d}:{(start.minute + t) % 60:02d}"
                      for t in range(0, span + 1, 10)], text=required, blocks=blocks)


# Figure 2 --------------------------------------------------------------------------------------------

MARKERS = {"selected": ("s", 5.2), "cheapest_both": ("*", 8.5), "other": ("o", 3.6)}
ROW_SPLIT = -(4.2 + 6.0)          # mm below the top of a block: Held row above, Failed row below


def cost_plotted(fig):
    panels, stars = [], []
    for ax in fig.axes:
        lines = by_gid(ax)
        panels.append({gid[3:]: (float(line.get_xdata()[0]), bool(line.get_ydata()[0] > ROW_SPLIT),
                                 line.get_marker(), float(line.get_markersize()))
                       for gid, line in lines.items() if gid.startswith("pt_")})
        stars.append(float(next(line for gid, line in lines.items() if gid.startswith("star_line_")).get_xdata()[0]))
    return dict(panels=panels, star_lines=stars, limits=[limits(ax)[0] for ax in fig.axes], text=texts(fig),
                blocks=panel_blocks(fig, [(ax,) for ax in fig.axes], 2))


def cost_expected():
    designs = load("external_designs.json")["cohorts"]
    posthoc = load("external_test.json")["report_details"]["posthoc"]
    panels, stars, blocks = [], [], []
    for label in COHORTS:
        cohort = designs[label]
        best, selected = posthoc[label]["design"], cohort["selected"]
        mid = {name: sum(d["selection_bill"]["new"]) / 2 for name, d in cohort["designs"].items()
               if d["selection_bill"]}
        above = {name: round((bill / mid[selected] - 1) * 100, 4) for name, bill in mid.items()}
        panel = {}
        for name in mid:
            held = all_feasible(cohort["designs"][name]["evaluation"])
            role = "selected" if name == selected else "cheapest_both" if name == best else "other"
            panel[f"{label}_{name}_{'held' if held else 'failed'}"] = (above[name], held, *MARKERS[role])
        panels.append(panel)
        stars.append(above[best])
        n_held = sum(all_feasible(cohort["designs"][name]["evaluation"]) for name in mid)
        cheaper = [name for name in mid if mid[name] < mid[best]]
        rank = sorted(mid.values()).index(mid[best]) + 1
        blocks.append({f"Held ({n_held})", f"Failed ({len(mid) - n_held})", f"+{above[best]:.1f}%",
                       f"·  {ordinal(rank)} cheapest  ·  all {len(cheaper)} cheaper builds failed",
                       "{}/{}".format(*kw(selected)), "{}/{}".format(*kw(best)), trucks(label)})
        assert not any(all_feasible(cohort["designs"][name]["evaluation"]) for name in cheaper)
    # one shared axis for the three sub-fleets; every build lies inside it
    assert max(max(x for x, *_ in panel.values()) for panel in panels) < 110
    return dict(panels=panels, star_lines=stars, limits=[[-8, 110]] * len(COHORTS), text=set().union(*blocks),
                blocks=blocks)


# Summary variants of Figure 2 ------------------------------------------------------------------------

def summary_plotted(fig):
    return dict(panels=[{gid: (float(line.get_xdata()[0]), bool(line.get_ydata()[0] > .5), line.get_marker())
                         for gid, line in by_gid(ax).items()} for ax in fig.axes],
                limits=[limits(ax) for ax in fig.axes], text=texts(fig),
                blocks=panel_blocks(fig, [(ax,) for ax in fig.axes], 3))


def summary_expected(wording):
    designs = load("external_designs.json")["cohorts"]
    posthoc = load("external_test.json")["report_details"]["posthoc"]
    panels, ranges, blocks = [], [], []
    for label in COHORTS:
        cohort = designs[label]
        best = posthoc[label]["design"]
        builds = {name: d for name, d in cohort["designs"].items() if d["selection_bill"]}
        panels.append({name: (round(sum(d["selection_bill"]["new"]) / 2000, 4), all_feasible(d["evaluation"]),
                              "s" if name == cohort["selected"] else "*" if name == best else "o")
                       for name, d in builds.items()})
        blocks.append({wording.format(h=sum(all_feasible(d["evaluation"]) for d in cohort["designs"].values()),
                                      n=sum(all_feasible(d["selection"]) for d in cohort["designs"].values())),
                       "{}/{}".format(*kw(cohort["selected"])), "{}/{}".format(*kw(best))})
        bills = [bill for bill, _, _ in panels[-1].values()]
        low, span = min(bills), max(bills) - min(bills)
        ranges.append([[low - span * 0.08 - span * 0.22, max(bills) + span * 0.08], [-0.55, 1.55]])
    return dict(panels=panels, limits=ranges, text=set().union(*blocks), blocks=blocks)


# Figure 3 --------------------------------------------------------------------------------------------

BAND_ROW = {"port": 1.55, "warehouse": 0.55}      # row centres of the window band
NARROW_MM = 1.5                                   # narrower windows carry a triangle
TRACE_WIDTH_MM = (190.0 - 21.0 - 18.0 - 2.0) / 2  # width of one panel on the page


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
    for ax, band in zip(fig.axes[0::2], fig.axes[1::2]):
        lines = by_gid(ax)
        find = lambda prefix: next(line for gid, line in lines.items() if gid.startswith(prefix))  # noqa: E731
        gap = points(find("gap_"))
        windows = sorted((round(p.get_x(), 5), round(p.get_x() + p.get_width(), 5),
                          round(p.get_y() + p.get_height() / 2, 6)) for p in band.patches)
        panels.append(dict(
            selected=points(next(line for gid, line in lines.items() if gid.endswith("_selected"))),
            baseline=points(next(line for gid, line in lines.items() if gid.endswith("_baseline"))),
            cross=points(find("cross_"))[0], gap=(min(y for _, y in gap), max(y for _, y in gap)),
            levels=sorted(float(find(name).get_ydata()[0]) for name in ("ref30_", "ref150_")),
            windows=windows,
            marked=sorted(round(float(line.get_xdata()[0]), 5) for gid, line in by_gid(band).items()
                          if gid.startswith("mark_")),
            limits=limits(ax), band=limits(band)[0]))
    return dict(panels=panels, text=texts(fig),
                blocks=panel_blocks(fig, list(zip(fig.axes[0::2], fig.axes[1::2])), 2))


def energy_expected():
    payload = load("external_segments.json")
    reserve, initial = payload["reserve_kwh"], payload["initial_kwh"]
    panels, blocks = [], []
    for s in payload["segments"]:
        selected = trace(s, "selected", payload)
        end = round(max(e["end_h"] for e in s["events"]), 5)
        xmax = 1.04 * end
        missed_reserve = min(e["selected_upper_kwh"] for e in s["events"]
                             if e["selected_upper_kwh"] is not None) < reserve
        target = reserve if missed_reserve else initial
        upper = round(s["upper_kwh"], 2)
        windows = [(round(e["start_h"], 5), round(e["end_h"], 5), BAND_ROW[e["site"].lower()])
                   for e in s["events"] if e["kind"] == "window"]
        panels.append(dict(
            selected=selected, baseline=trace(s, "baseline", payload), cross=(selected[-1][0], upper),
            gap=(upper, target), levels=[reserve, initial], windows=sorted(windows),
            marked=sorted(round((a + b) / 2, 5) for a, b, _ in windows
                          if (b - a) / xmax * TRACE_WIDTH_MM < NARROW_MM),
            limits=[[0, xmax], [0, 320]], band=[0, xmax]))
        first, *rest = s["dates"]
        dates = f"{first} to {rest[-1][5:]}" if rest else first
        blocks.append({f"{trucks(s['cohort'])} · {dates} · selected {'/'.join(map(str, kw(s['selected'])))} kW",
                       f"−{s['deficit_kwh']:.2f} kWh"})
        if missed_reserve:
            blocks[-1].add(f"at the {reserve:.0f} kWh reserve")
        assert abs(target - s["upper_kwh"] - s["deficit_kwh"]) < 1e-6
    required = set().union(*blocks) | {f"{initial:.0f} kWh end target", f"{reserve:.0f} kWh reserve"}
    return dict(panels=panels, text=required, blocks=blocks)


# Figure 4 --------------------------------------------------------------------------------------------

CELL_MM = 6.6


def ratings_plotted(fig):
    ax, = fig.axes
    cells, outlines = {}, {}
    for patch in ax.patches:
        gid = patch.get_gid() or ""
        if gid.startswith("cell_"):
            _, cohort, period, port, warehouse, state = gid.split("_")
            cells[(cohort, period, int(port), int(warehouse))] = (state, bool(patch.get_hatch()))
        elif gid.startswith("outline_"):
            _, cohort, period = gid.split("_")
            outlines[(cohort, period)] = (patch.get_width(), patch.get_height())
    counts = {tuple(t.get_gid().split("_")[1:]): int(t.get_text()) for t in ax.texts
              if (t.get_gid() or "").startswith("count_")}
    # the six panels sit on one canvas in millimetres: three columns 56 mm apart, the test row below 60 mm
    blocks = [set() for _ in range(6)]
    for t in ax.texts:
        x, y = t.get_position()
        if x >= 18 and not (t.get_gid() or "").startswith("count_"):
            blocks[(3 if y > 60 else 0) + min(int((x - 18) // 56), 2)].add(t.get_text())
    return dict(cells=cells, outlines=outlines, text=texts(fig), blocks=blocks,
                counts={(c, p, int(port), int(wh)): n for (c, p, port, wh), n in counts.items()})


def ratings_expected():
    designs = load("external_designs.json")["cohorts"]
    cells, outlines, counts = {}, {}, {}
    blocks = [set() for _ in range(6)]
    for column, label in enumerate(COHORTS):
        cohort = designs[label]
        port, warehouse = kw(cohort["selected"])
        blocks[column].add(trucks(label))
        for phase, period in (("selection", "sizing"), ("evaluation", "test")):
            rows = cohort["required_ratings_kw"][phase]
            found = Counter((r["PORT"], r["WAREHOUSE"]) for r in rows)
            for p in LEVELS:
                for w in LEVELS:
                    state = "empty" if (p, w) not in found else "above" if p > port or w > warehouse else "within"
                    cells[(label, period, p, w)] = (state, state == "above")
                    if (p, w) in found:
                        counts[(label, period, p, w)] = found[(p, w)]
            outlines[(label, period)] = ((LEVELS.index(port) + 1) * CELL_MM, (LEVELS.index(warehouse) + 1) * CELL_MM)
            blocks[(3 if period == "test" else 0) + column] |= {f"{len(rows)} segments", f"{port}/{warehouse} kW",
                                                                    "selected"}
    return dict(cells=cells, outlines=outlines, counts=counts, text=set().union(*blocks), blocks=blocks)


# Figure 5 --------------------------------------------------------------------------------------------

def dot_points(build_weeks):
    """Dot diameter in points: 1.0 mm at 21 build-weeks, area proportional to the build-weeks."""
    return 1.0 * math.sqrt(build_weeks / 21) * PT_PER_MM


def reliability_plotted(fig):
    panels = []
    for ax in fig.axes:
        lines = by_gid(ax)
        panels.append(dict(
            series={gid.split("_")[0]: points(line) for gid, line in lines.items()
                    if gid.split("_")[0] in ("menu", "fixed", "obs")},
            dots={int(gid.split("_")[2]): (float(line.get_ydata()[0]), float(line.get_markersize()))
                  for gid, line in lines.items() if gid.startswith("dot_")},
            rings=sorted(int(gid.split("_")[2]) for gid in lines if gid.startswith("ring_")),
            limits=limits(ax)))
    return dict(panels=panels, text=texts(fig), blocks=panel_blocks(fig, [(ax,) for ax in fig.axes], 2))


def reliability_expected():
    report = load("reliability_check.json")
    panels, blocks = [], []
    for label in COHORTS:
        rows = sorted((r for r in report["rows"] if r["cohort"] == label), key=lambda r: r["k"])
        panels.append(dict(
            series={name: [(r["k"], 100 * round(r[key], 10)) for r in rows]
                    for name, key in (("menu", "menu_bound"), ("fixed", "fixed_bound"), ("obs", "frequency"))},
            dots={r["k"]: (100 * round(r["frequency"], 10), dot_points(r["build_weeks"])) for r in rows},
            rings=sorted(r["k"] for r in rows if r["frequency"] > r["fixed_bound"]),
            limits=[[3, 17], [-4, 85]]))
        blocks.append({trucks(label)})
        for r in rows:
            if r["frequency"] > r["fixed_bound"]:
                blocks[-1].add(f"{r['failed_build_weeks']}/{r['build_weeks']} = {100 * r['frequency']:.2f}%\n"
                               f"fixed-build bound {100 * r['fixed_bound']:.2f}%")
    # the windows run from 4 to 16 weeks and every bound lies below 85%
    weeks = [r["k"] for r in report["rows"]]
    assert (min(weeks), max(weeks)) == (4, 16) and max(r["menu_bound"] for r in report["rows"]) < 0.85
    required = set().union(*blocks) | {f"{report['menu_size']}-build bound", "Fixed-build bound"}
    return dict(panels=panels, text=required, blocks=blocks)


# Figure 6 --------------------------------------------------------------------------------------------

F_MAX = 600.0


def recourse_plotted(fig):
    panels = []
    for ax in fig.axes:
        lines = by_gid(ax)
        find = lambda prefix: next(line for gid, line in lines.items() if gid.startswith(prefix))  # noqa: E731
        panels.append(dict(
            lines={gid.split("_", 2)[2]: points(line) for gid, line in lines.items() if gid.startswith("line_")},
            zero=points(find("zero_")),
            breakeven=next(points(line)[0] for gid, line in lines.items() if re.fullmatch(r"fstar_[\d-]+", gid)),
            drop=sorted({float(x) for x in find("fstar_drop_").get_xdata()}), limits=limits(ax)))
    return dict(panels=panels, text=texts(fig), blocks=panel_blocks(fig, [(ax,) for ax in fig.axes], 3))


def recourse_expected():
    report = load("recourse_requirement.json")
    price = report["plotted_price_eur_kwh"]
    panels, blocks = [], []
    for label in COHORTS:
        cohort = report["cohorts"][label]
        designs = cohort["test_designs"]
        bill = {k: sum(v["new_sizing_eur_year"]) / 2 for k, v in designs.items()}
        both, selected = cohort["cheapest_serving_both"], cohort["selected"]
        lines, at_zero, slope = {}, {}, {}
        for k, v in designs.items():
            if k != both and bill[k] < bill[both]:
                events = sum(v["annual_events"]) / 2
                difference = bill[k] + price * sum(v["annual_battery_kwh"]) / 2 - bill[both]
                at_zero[k], slope[k] = round(difference / 1000, 6), round(events / 1000, 9)
                lines[k] = [(0, at_zero[k]), (F_MAX, round((difference + F_MAX * events) / 1000, 6))]
        f_star = round(-at_zero[selected] / slope[selected], 3)
        low, high = next(t for t in cohort["threshold"] if t["p"] == price)["eur_per_event"]
        assert low - 0.05 <= f_star <= high + 0.05
        top_ups = round(sum(designs[selected]["seven_week_events"]) / 2)
        panels.append(dict(lines=lines, zero=[(0, 0), (F_MAX, 0)], breakeven=(f_star, 0), drop=[f_star],
                           limits=[[0, F_MAX], [-4, 9.5]]))
        blocks.append({f"f* ≈ €{round(f_star)}",
                       f"{trucks(label)} · {'/'.join(map(str, kw(selected)))} vs {'/'.join(map(str, kw(both)))} kW",
                       f"{top_ups} top-up event{'s' if top_ups > 1 else ''} in 7 weeks"})
        # every line stays inside the shared vertical axis
        assert all(-4 < y < 9.5 for line in lines.values() for _, y in line)
    return dict(panels=panels, text=set().union(*blocks), blocks=blocks)


CHECKS = {
    "figure1_design_timeline": (timeline_plotted, timeline_expected),
    "figure2_cost_service": (cost_plotted, cost_expected),
    "summary_figure2_en": (summary_plotted, lambda: summary_expected("Completed: {h} of {n}")),
    "summary_figure2_zh": (summary_plotted, lambda: summary_expected("全部完成 {h} / {n} 套")),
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
    shown, wanted = plotted.pop("blocks"), expected.pop("blocks")
    if len(shown) != len(wanted):
        raise ValueError(f"{name}: {len(shown)} text blocks drawn, {len(wanted)} expected")
    for number, (have, want) in enumerate(zip(shown, wanted), 1):
        if want - have:
            raise ValueError(f"{name}: text missing from block {number}: {sorted(want - have)}")
    if not same(plotted, expected):
        differing = [key for key in expected if not same(plotted.get(key), expected[key])]
        raise ValueError(f"{name}: plotted series differ from the published results in {differing}")
