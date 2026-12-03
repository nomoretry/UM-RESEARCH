"""Read the displayed series and compare them with the publication data."""
from collections import Counter
from datetime import datetime, timezone

from make_figures import ratings, trucks


def plotted_series(name, fig):
    """Extract data from the same artists that are saved as PNG and PDF."""
    if name == "figure1_timeline":
        return [t.get_text().replace("\n", " ") for t in fig.axes[0].texts if t.get_text()]
    if name == "figure2_cost_service":
        return [(ax.get_title(loc="left"), {line.get_gid(): (
            float(line.get_xdata()[0]), bool(line.get_ydata()[0] > .5), line.get_marker()
        ) for line in ax.lines}) for ax in fig.axes]
    if name == "figure3_feasible":
        ax = fig.axes[0]
        return ([[bar.get_height() for bar in group] for group in ax.containers],
                [int(t.get_text()) for t in ax.texts])
    if name == "figure4_energy":
        series = []
        for ax in fig.axes:
            series.append((
                ax.get_title(loc="left"), [float(line.get_ydata()[0]) for line in ax.lines[:2]],
                [(w.get_x(), w.get_x() + w.get_width()) for w in ax.patches],
                {line.get_gid(): list(zip(line.get_xdata(), line.get_ydata(), strict=True))
                 for line in ax.lines if line.get_gid()},
                (ax.lines[-1].get_xdata()[0], ax.lines[-1].get_ydata()[0]),
            ))
        return series
    if name == "figure5_ratings":
        # Read the shared visible tick labels even for panels with hidden ticks.
        levels = [float(t.get_text()) for t in fig.axes[-1].get_xticklabels()]
        return [(ax.get_title(), {
            (levels[t.get_position()[0]], levels[t.get_position()[1]]): int(t.get_text())
            for t in ax.texts
        }) for ax in fig.axes]
    if name == "figure6_specifications":
        ax = fig.axes[0]
        return ([t.get_text() for t in ax.get_xticklabels()],
                [t.get_text() for t in ax.get_yticklabels()],
                {t.get_position(): t.get_text() for t in ax.texts})
    raise ValueError(f"Unknown figure {name}")


def timeline_text(report):
    model = report["model"]
    text = ["Study design and evidence timeline"]
    for i, (label, period) in enumerate((("Choose facilities", "selection"), ("Test service", "evaluation"))):
        text += [f"{label} · {model['calendar_weeks'][i]} weeks", " to ".join(model[period + "_dates"])]
    text += [trucks(report["original_posthoc_reference"]["cohort"]), "Earlier test", "Second holdout"]
    for label, c in report["cohorts"].items():
        text.append(trucks(label))
        if c["role"] == "primary":
            text += ["External test", "Subsequent duties tested"]
        else:
            text += ["Additional group",
                     f"{c['complete_days'][1]} complete test days; {model['complete_day_thresholds'][1]} needed"]
    text.append("Registration and external opening · UTC")
    for label, key in (("Manifest", "manifest_created_utc"), ("Bitcoin block", "block_utc"),
                       ("Opening authorised", "authorization")):
        dt = datetime.fromisoformat(report["report_details"]["timeline"][key])
        text += [label, dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")]
    return text


def trace(segment, family, payload):
    """Translate published event endpoints into the figure's piecewise path."""
    points = [(0., payload["initial_kwh"])]
    _, port, warehouse = segment[family].split("-")
    power = {"PORT": int(port), "WAREHOUSE": int(warehouse[1:])}
    for event in segment["events"]:
        value = event[family + "_upper_kwh"]
        if value is None:
            break
        a, b = event["start_h"], event["end_h"]
        previous = points[-1][1]
        points.append((a, previous))
        if event["kind"] == "trip":
            points.append((b, previous))
        elif value == payload["capacity_kwh"] and power[event["site"]]:
            fill = (value - previous) / (power[event["site"]] * payload["efficiency"])
            points.append((min(b, a + fill), value))
        points.append((b, value))
    return points


def expected_series(name, *inputs):
    if name == "figure1_timeline":
        return timeline_text(inputs[0])
    if name == "figure2_cost_service":
        cohorts, report = inputs
        panels = []
        for label, c in cohorts.items():
            selected = c["selected"]
            best = report["report_details"]["posthoc"][label]["design"]
            title = (f"{trucks(label)}: selected {ratings(selected)}\n"
                     f"Cheapest build that completed both periods: {ratings(best)}")
            points = {}
            for design, d in c["designs"].items():
                if d["selection_bill"]:
                    points[design] = (sum(d["selection_bill"]["new"]) / 2000,
                                      set(d["evaluation"].values()) == {"feasible"},
                                      "s" if design == selected else "*" if design == best else "o")
            panels.append((title, points))
        return panels
    if name == "figure3_feasible":
        cohorts, _ = inputs
        bars = [[sum(set(d[phase].values()) == {"feasible"} for d in c["designs"].values())
                 for c in cohorts.values()] for phase in ("selection", "evaluation")]
        return bars, bars[0] + bars[1]
    if name == "figure4_energy":
        payload, = inputs
        panels = []
        for s in payload["segments"]:
            title = (f"{trucks(s['cohort'])}: selected {ratings(s['selected'])}\n"
                     + " to ".join(s["dates"]) + f"\nGap {s['deficit_kwh']:.2f} kWh")
            windows = [(e["start_h"], e["end_h"]) for e in s["events"] if e["kind"] == "window"]
            lines = {k: trace(s, k, payload) for k in ("baseline", "selected")}
            panels.append((title, [payload["reserve_kwh"], payload["initial_kwh"]],
                           windows, lines, lines["selected"][-1]))
        return panels
    if name == "figure5_ratings":
        cohorts, = inputs
        panels = []
        for phase, period in (("selection", "Sizing"), ("evaluation", "Test")):
            for label, c in cohorts.items():
                rows = c["required_ratings_kw"][phase]
                panels.append((f"{trucks(label)}\n{period}: {len(rows)} segments",
                               Counter((r["PORT"], r["WAREHOUSE"]) for r in rows)))
        return panels
    if name == "figure6_specifications":
        report, = inputs
        cohorts, specs = report["cohort_order"], list(report["specifications"])
        outcomes = {"守住": "Held", "未守住": "Failed", "未定": "Undetermined",
                    "没做": "Not run", "不可评": "Not evaluable"}
        cells = {}
        for row in report["rows"]:
            pos = cohorts.index(row["cohort"]), specs.index(row["spec"])
            cells[pos] = "\n".join([outcomes[row["verdict"]], *(
                ratings(n) for n in row.get("choices", {}).get("new", {}))])
        return ([trucks(c) for c in cohorts], [report["specifications"][s]["en"] for s in specs], cells)
    raise ValueError(f"Unknown figure {name}")


def verify_figure(name, fig, *inputs):
    if plotted_series(name, fig) != expected_series(name, *inputs):
        raise ValueError(f"{name}: plotted series differ from the published JSON")
