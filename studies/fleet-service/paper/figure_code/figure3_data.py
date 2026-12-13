"""Figure 3 data: single-truck exclusive-access upper bound on battery energy over the four failed test segments.

Reads only the published result external_segments.json of the fleet-service study. Writes
figure_data/figure3_envelopes.csv (one row per vertex of each upper-bound trace), figure_data/figure3_windows.csv (charging
windows) and figure_data/figure3_segments.csv (one row per failed segment). Stops if any number differs from the paper
or if an existing data file would change.

The trace is built as in the study's published figure script: trip energy is debited at arrival, a charging
window raises the bound linearly (at the site's rating times the efficiency until the capacity is reached), and
the selected build's trace stops at the first event without a finite upper bound. Which target is missed is
derived from the numbers: a selected bound that falls below the trip reserve en route misses the reserve,
otherwise the segment-end target.
"""
import csv
import io
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "figure_data"


def write(name, rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    path = OUT / name
    if path.exists() and path.read_text(encoding="utf-8") != buf.getvalue():
        raise SystemExit(f"{name} exists with different content; make a new version instead of overwriting")
    path.write_bytes(buf.getvalue().encode("utf-8"))


def ratings(build):
    """'p1-40-w20' -> (40, 20): port and warehouse rating in kW."""
    _, port, warehouse = build.split("-")
    return int(port), int(warehouse[1:])


def envelope(segment, family, payload):
    xs, ys = [0.0], [payload["initial_kwh"]]
    port, warehouse = ratings(segment[family])
    rating = {"PORT": port, "WAREHOUSE": warehouse}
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


def main(study):
    payload = json.loads((study / "external_segments.json").read_text(encoding="utf-8"))
    initial, reserve, capacity = payload["initial_kwh"], payload["reserve_kwh"], payload["capacity_kwh"]
    assert (initial, reserve, capacity) == (150.0, 30.0, 300.0)
    env, win, seg = [], [], []
    for i, s in enumerate(payload["segments"], 1):
        sid = f"S{i}"
        traces = {family: envelope(s, family, payload) for family in ("selected", "baseline")}
        for family, (xs, ys) in traces.items():
            for x, y in zip(xs, ys):
                env.append(dict(segment=sid, family=family, hours=round(x, 5), upper_kwh=round(y, 4)))
        for e in s["events"]:
            if e["kind"] == "window":
                win.append(dict(segment=sid, site=e["site"].lower(), start_h=round(e["start_h"], 5),
                                end_h=round(e["end_h"], 5)))
        # which target is missed, from the numbers: below the reserve en route, else the segment-end target
        values = [e["selected_upper_kwh"] for e in s["events"] if e["selected_upper_kwh"] is not None]
        binding = "reserve" if min(values) < reserve else "terminal"
        target = reserve if binding == "reserve" else initial
        assert abs(values[-1] - s["upper_kwh"]) < 1e-9, sid                 # the trace stops at the reported bound
        assert abs(target - s["upper_kwh"] - s["deficit_kwh"]) < 1e-6, sid  # gap = target - bound
        constraint = {"single_truck_terminal_energy": "terminal", "single_truck_leg_boundary": "reserve"}
        assert constraint[s["constraint"]] == binding, sid                  # agrees with the study's own label
        xs_b, ys_b = traces["baseline"]
        assert min(ys_b) >= reserve and ys_b[-1] >= initial, sid            # the baseline's bound clears both lines
        xs_s, ys_s = traces["selected"]
        port, warehouse = ratings(s["selected"])
        seg.append(dict(segment=sid, cohort=s["cohort"], dates=" to ".join(s["dates"]),
                        selected_port_kw=port, selected_warehouse_kw=warehouse, baseline=s["baseline"],
                        binding=binding, target_kwh=target, stop_h=round(xs_s[-1], 5),
                        upper_kwh=round(s["upper_kwh"], 2), deficit_kwh=round(s["deficit_kwh"], 2),
                        end_h=round(max(e["end_h"] for e in s["events"]), 5)))
    # numbers as published (abstract, Table 8 and the Figure 3 caption)
    assert [(r["cohort"], r["dates"]) for r in seg] == [("1-5", "2022-01-19"), ("6-10", "2022-01-03 to 2022-01-04"),
                                                        ("6-10", "2022-01-31"), ("11-15", "2022-01-14")], seg
    assert [r["deficit_kwh"] for r in seg] == [46.24, 23.68, 0.70, 25.95], seg
    assert [r["binding"] for r in seg] == ["terminal", "terminal", "reserve", "terminal"], seg   # caption sentence
    assert [(r["selected_port_kw"], r["selected_warehouse_kw"]) for r in seg] == [(40, 20), (30, 20), (30, 20), (40, 20)]
    assert all(r["baseline"] == "p1-50-w50" for r in seg)
    assert len(win) == 14 and sum(w["site"] == "port" for w in win) == 8
    OUT.mkdir(exist_ok=True)
    write("figure3_envelopes.csv", env)
    write("figure3_windows.csv", win)
    write("figure3_segments.csv", seg)

