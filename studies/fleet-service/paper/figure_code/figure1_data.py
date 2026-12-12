"""Figure 1 data: shared sizing and test calendar, sub-fleet roles and complete-day counts, and the
external test's freeze-and-open events.

Reads only published files of the fleet-service study: external_test.json, external_test.md and
paper/table1_cohorts.csv. Writes figure_data/figure1_calendar.csv, figure1_cohorts.csv, figure1_events.csv and figure1_facts.csv,
and stops if any number differs from the paper or if an existing data file would change.
"""
import csv
import io
import json
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "figure_data"
AXIS_START = "09:40"           # panel b clock axis, UTC
AXIS_END = "10:40"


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
    r = json.loads((study / "external_test.json").read_text(encoding="utf-8"))
    m = r["model"]

    # calendar: 12 sizing weeks then 7 test weeks, contiguous, starting on a Monday
    assert m["calendar_weeks"] == [12, 7]
    s0, s1 = (date.fromisoformat(d) for d in m["selection_dates"])
    t0, t1 = (date.fromisoformat(d) for d in m["evaluation_dates"])
    assert (s0, s1, t0, t1) == (date(2021, 9, 27), date(2021, 12, 19), date(2021, 12, 20), date(2022, 2, 6))
    assert s0.weekday() == 0, "first sizing day is a Monday"
    assert (s1 - s0).days + 1 == 12 * 7 and (t1 - t0).days + 1 == 7 * 7 and t0 - s1 == timedelta(days=1)
    cal = [dict(period="sizing", start=s0.isoformat(), end=s1.isoformat(), weeks=12, first_week=0, last_week=12),
           dict(period="test", start=t0.isoformat(), end=t1.isoformat(), weeks=7, first_week=12, last_week=19)]

    # sub-fleets: roles and complete days from the published Table 1
    with open(study / "paper" / "table1_cohorts.csv", encoding="utf-8") as f:
        table1 = {row["Ranks"]: row for row in csv.DictReader(f)}
    cohorts = []
    for label in ("1-5", "6-10", "11-15", "16-18"):
        t = table1[label]
        s_days, t_days = (int(x) for x in t["Complete days"].split(" / "))
        if label in r["cohorts"]:
            assert r["cohorts"][label]["complete_days"] == [s_days, t_days], label
        cohorts.append(dict(cohort=label, role=t["Role"], complete_days_sizing=s_days, complete_days_test=t_days,
                            test_day_minimum=m["complete_day_thresholds"][1], outcome=t["Outcome"]))
    assert [c["role"] for c in cohorts] == ["Post hoc reference", "Primary", "Primary", "Secondary"]
    assert cohorts[3]["complete_days_test"] == 21 and cohorts[3]["test_day_minimum"] == 28
    assert cohorts[3]["complete_days_test"] < cohorts[3]["test_day_minimum"]

    # freeze-and-open events of the external test (trucks 6-18), in UTC
    tl = r["report_details"]["timeline"]
    day = datetime(2026, 11, 25, tzinfo=timezone.utc)
    a0 = day.replace(hour=int(AXIS_START[:2]), minute=int(AXIS_START[3:]))
    a1 = day.replace(hour=int(AXIS_END[:2]), minute=int(AXIS_END[3:]))
    events = []
    for name, key in (("Manifest created", "manifest_created_utc"), ("Timestamped in Bitcoin block", "block_utc"),
                      ("Opening authorized", "authorization")):
        dt = datetime.fromisoformat(tl[key]).astimezone(timezone.utc)
        assert dt.date() == day.date() and a0 < dt < a1, (key, dt)
        events.append(dict(event=name, utc=dt.isoformat(), clock=dt.strftime("%H:%M:%S"),
                           minutes_after_axis_start=round((dt - a0).total_seconds() / 60, 6)))
    assert [e["clock"] for e in events] == ["09:43:08", "09:54:39", "10:34:39"], events
    assert r["registration"]["block_time_utc"] == tl["block_utc"]
    block = datetime.fromisoformat(tl["block_utc"])
    opening = datetime.fromisoformat(tl["authorization"])
    gap = (opening - block).total_seconds()
    assert gap == 2400, gap                                   # paper, appendix B: "40 minutes before opening"
    manifest_to_block = (block - datetime.fromisoformat(tl["manifest_created_utc"])).total_seconds()
    assert round(manifest_to_block) == 690, manifest_to_block  # not drawn as a number; checked only

    # block height: JSON value must equal the published report's "Block height" line
    height = r["registration"]["block_height"]
    md = (study / "external_test.md").read_text(encoding="utf-8")
    assert re.search(r"^\| Block height \| (\d+) \|$", md, re.M).group(1) == str(height) == "977496"

    facts = [dict(key="block_height", value=height), dict(key="bracket_minutes", value=int(gap // 60)),
             dict(key="axis_start_utc", value=AXIS_START), dict(key="axis_end_utc", value=AXIS_END),
             dict(key="weeks_total", value=19), dict(key="split_week", value=12)]
    OUT.mkdir(exist_ok=True)
    for name, rows in (("figure1_calendar.csv", cal), ("figure1_cohorts.csv", cohorts), ("figure1_events.csv", events),
                       ("figure1_facts.csv", facts)):
        write(name, rows)

