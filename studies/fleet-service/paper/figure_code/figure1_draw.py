"""Figure 1: study calendar and the freeze-and-open sequence of the external test (design schematic,
drawn to scale).

Core claim: all four sub-fleets share one calendar, 12 sizing weeks followed by 7 test
weeks with no overlap, and the external test's manifest was timestamped in Bitcoin block 977496 forty minutes
before opening was authorized.

  a  shared calendar on an axis of weeks from Monday 27 September 2021; one row per sub-fleet
  b  the day of opening on a clock axis (UTC); the bracket spans block time to opening authorization

Reads the CSV tables in figure_data/ only.
"""
import csv
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
import figure_style as us  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

DATA = HERE.parent / "figure_data"
H = 76.0                                   # figure height, mm
LEFT, RIGHT = 24.0, 168.0                  # both time axes span the same 144 mm
HATCH_EDGE = "#555555"
ROLE = {"Post hoc reference": "earlier holdout · post hoc reference", "Primary": "primary sub-fleet",
        "Secondary": "secondary group"}
# panel a, mm from the top
A_TITLE, A_HDR1, A_HDR2 = 4.4, 9.4, 12.9
A_TOP, PITCH, BAR = 14.6, 5.9, 4.2
# panel b, mm from the top
B_TITLE = 51.8
B_TOP, B_SPINE = 53.2, 66.8                # names sit between B_TOP and the axis line
NAME_GAP, LINE = 3.3, 3.55                 # bottom of the clock line above the axis; line pitch (mm)
BRACKET_Y = 1.9                            # height of the 40 min bracket above the axis (mm)


def rows(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fmt(d, year=True):
    return f"{d.day} {d.strftime('%b')}" + (f" {d.year}" if year else "")


def mm_to_fig(fig, x, y):
    return x / us.W, 1 - y / H


def text_boxes(fig, artists):
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    return [a.get_window_extent(r) for a in artists]


def assert_apart(fig, artists, what):
    boxes = text_boxes(fig, artists)
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            assert not boxes[i].overlaps(boxes[j]), f"{what}: '{artists[i].get_text()}' overlaps '{artists[j].get_text()}'"


def draw():
    cal, coh, ev = rows("figure1_calendar.csv"), rows("figure1_cohorts.csv"), rows("figure1_events.csv")
    facts = {r["key"]: r["value"] for r in rows("figure1_facts.csv")}
    n_weeks, split = int(facts["weeks_total"]), int(facts["split_week"])
    assert [int(c["last_week"]) for c in cal] == [split, n_weeks] and int(cal[1]["first_week"]) == split
    assert [c["cohort"] for c in coh] == ["1-5", "6-10", "11-15", "16-18"]

    p, fig = us.start(H)
    us.plt.rcParams["svg.hashsalt"] = "figure-1"   # fixed object ids: the SVG is reproduced byte for byte
    W = us.W

    # ------------------------------------------------------------------ a: shared calendar
    ax = us.axes_mm(fig, H, LEFT, A_TOP, RIGHT - LEFT, PITCH * len(coh))
    ax.set_xlim(0, n_weeks)
    ax.set_ylim(len(coh), 0)
    h = BAR / PITCH
    for i, c in enumerate(coh):
        y = i + (1 - h) / 2
        ax.add_patch(Rectangle((0, y), split, h, facecolor=us.LIGHT, edgecolor="none", zorder=1))
        if c["outcome"] == "Not evaluable":
            ax.add_patch(Rectangle((split, y), n_weeks - split, h, facecolor="white", edgecolor=HATCH_EDGE,
                                   lw=0.7, ls=(0, (3, 1.6)), zorder=1))
            done, need = int(c["complete_days_test"]), int(c["test_day_minimum"])
            assert done < need
            ax.text((split + n_weeks) / 2, i + 0.5, f"{done} of {need} complete days", ha="center",
                    va="center_baseline", fontsize=p.tick, color=us.INK, zorder=3)
            ax.text(n_weeks, i + 0.5, "  not evaluable", ha="left", va="center_baseline", fontsize=p.tick,
                    color=us.INK, clip_on=False)
        else:
            ax.add_patch(Rectangle((split, y), n_weeks - split, h, facecolor="white", edgecolor=HATCH_EDGE,
                                   hatch="////", lw=0.6, zorder=1))
        ax.text(0.28, i + 0.5, ROLE[c["role"]], ha="left", va="center_baseline", fontsize=p.tick, color=us.INK,
                zorder=3)
        ax.text(-0.25, i + 0.5, us.trucks(c["cohort"]), ha="right", va="center_baseline", fontsize=p.tick,
                clip_on=False)
    # split between sizing and test weeks, from the headers down to the axis
    x_split = LEFT + split / n_weeks * (RIGHT - LEFT)
    split_line = fig.add_artist(us.plt.Line2D([x_split / W] * 2,
                                              [1 - (A_HDR1 - 3.4) / H, 1 - (A_TOP + PITCH * len(coh)) / H],
                                              color=us.INK, lw=0.6, zorder=2))
    split_line.set_gid("split_sizing_test")
    ax.spines["bottom"].set_gid("week_axis_line")
    # period headers: what and how long on the first line, the dates on the second
    s0, s1 = date.fromisoformat(cal[0]["start"]), date.fromisoformat(cal[0]["end"])
    t0, t1 = date.fromisoformat(cal[1]["start"]), date.fromisoformat(cal[1]["end"])
    heads = []
    for (w0, w1), top, dates in (((0, split), "Sizing weeks (12)", f"{fmt(s0, False)}–{fmt(s1)}"),
                                 ((split, n_weeks), "Test weeks (7)", f"{fmt(t0)}–{fmt(t1)}")):
        xc = LEFT + (w0 + w1) / 2 / n_weeks * (RIGHT - LEFT)
        heads.append(fig.text(*mm_to_fig(fig, xc, A_HDR1), top, ha="center", va="baseline", fontsize=p.tick))
        heads.append(fig.text(*mm_to_fig(fig, xc, A_HDR2), dates, ha="center", va="baseline", fontsize=p.tick,
                              color=us.MUTED))
    assert (int(cal[0]["weeks"]), int(cal[1]["weeks"])) == (12, 7)
    # week axis
    ax.set_xticks(range(0, n_weeks + 1), minor=True)
    ax.set_xticks([0, 4, 8, 12, 16, 19])
    ax.tick_params(axis="x", which="minor", length=1.4, width=0.5)
    ax.set_xlabel("Weeks from Monday 27 September 2021", labelpad=2.0)
    ax.yaxis.set_visible(False)
    for s in ("left", "right", "top"):
        ax.spines[s].set_visible(False)
    fig.text(*mm_to_fig(fig, 2.0, A_TITLE), "a", fontsize=p.letter, fontweight="bold", va="baseline", ha="left")
    fig.text(*mm_to_fig(fig, 6.2, A_TITLE), "Shared calendar of the carrier 1 sub-fleets", fontsize=p.tick,
             va="baseline", ha="left")

    # ------------------------------------------------------------------ b: opening day, clock axis
    bx = us.axes_mm(fig, H, LEFT, B_TOP, RIGHT - LEFT, B_SPINE - B_TOP)
    a0, a1 = facts["axis_start_utc"], facts["axis_end_utc"]
    span = (int(a1[:2]) * 60 + int(a1[3:])) - (int(a0[:2]) * 60 + int(a0[3:]))
    bx.set_xlim(0, span)
    bx.set_ylim(0, B_SPINE - B_TOP)                   # y in mm above the axis line
    ticks = list(range(0, span + 1, 10))
    bx.set_xticks(ticks)
    bx.set_xticklabels([f"{(int(a0[:2]) * 60 + int(a0[3:]) + t) // 60:02d}:{(int(a0[3:]) + t) % 60:02d}"
                        for t in ticks])
    bx.set_xticks(range(0, span + 1, 5), minor=True)
    bx.tick_params(axis="x", which="minor", length=1.4, width=0.5)
    bx.set_xlabel("Time on 25 November 2026 (UTC)", labelpad=2.0)
    bx.spines["bottom"].set_gid("clock_axis_line")
    bx.yaxis.set_visible(False)
    for s in ("left", "right", "top"):
        bx.spines[s].set_visible(False)
    xs = [float(e["minutes_after_axis_start"]) for e in ev]
    assert all(0 < x < span for x in xs) and xs == sorted(xs)
    names = {"Manifest created": "Manifest created",
             "Timestamped in Bitcoin block": f"Timestamped in\nBitcoin block {facts['block_height']}",
             "Opening authorized": "Opening authorized"}
    labels = []
    for k, (e, x) in enumerate(zip(ev, xs), start=1):
        pt, = bx.plot([x], [0], "o", ms=4.0, color=us.INK, zorder=4, clip_on=False)
        pt.set_gid(f"event_point_{k}")             # neutral ids so a checker can find them in the SVG
        labels.append(bx.text(x, NAME_GAP, e["clock"], ha="center", va="bottom", fontsize=p.tick, color=us.MUTED,
                              linespacing=1.15))
        labels.append(bx.text(x, NAME_GAP + LINE, names[e["event"]], ha="center", va="bottom", fontsize=p.tick,
                              color=us.INK, linespacing=1.15))
    # bracket from block time to opening authorization, ends standing on the two event points
    x0, x1 = xs[1], xs[2]
    minutes = int(facts["bracket_minutes"])
    assert abs((x1 - x0) - minutes) < 1e-6, (x0, x1)
    bracket, = bx.plot([x0, x0, x1, x1], [0, BRACKET_Y, BRACKET_Y, 0], color=us.MUTED, lw=0.6, zorder=3,
                       solid_joinstyle="miter")
    bracket.set_gid("bracket_40_min")
    gap_label = bx.text((x0 + x1) / 2, BRACKET_Y + 0.45, f"{minutes} min", ha="center", va="bottom",
                        fontsize=p.tick, color=us.INK)
    bxd = bracket.get_xdata()
    assert bxd[0] == bxd[1] == xs[1] and bxd[2] == bxd[3] == xs[2], "bracket ends must sit on the two points"
    fig.text(*mm_to_fig(fig, 2.0, B_TITLE), "b", fontsize=p.letter, fontweight="bold", va="baseline", ha="left")
    fig.text(*mm_to_fig(fig, 6.2, B_TITLE), "External test (trucks 6–18)", fontsize=p.tick, va="baseline",
             ha="left")

    # ------------------------------------------------------------------ layout checks before export
    assert_apart(fig, labels[0::2] + labels[1::2] + [gap_label], "panel b labels")
    assert_apart(fig, heads, "panel a headers")
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    page = fig.bbox
    every = fig.texts + [t for a in fig.axes for t in a.texts]
    every += [a.xaxis.label for a in fig.axes] + [t for a in fig.axes for t in a.get_xticklabels()]
    for t in every:
        bb = t.get_window_extent(r)
        assert page.x0 + 1 <= bb.x0 and bb.x1 <= page.x1 - 1 and page.y0 + 1 <= bb.y0 and bb.y1 <= page.y1 - 1, \
            f"text outside the page or touching its edge: {t.get_text()!r}"
    top_names = max(b.y1 for b in text_boxes(fig, labels))
    assert top_names <= bx.get_window_extent(r).y1 + 0.5, "panel b names run above the panel"
    return fig

