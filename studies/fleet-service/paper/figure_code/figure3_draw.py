"""Figure 3: single-truck exclusive-access upper bound on battery energy over the four failed test segments,
with the charging windows in a two-row band under each panel.

Core claim: even with single-truck exclusive access, the selected build's upper bound misses a
target in every failed segment (the 150 kWh segment-end target by 46.24, 23.68 and 25.95 kWh; the 30 kWh trip
reserve by 0.70 kWh), so the failures do not hinge on solver tolerances. The baseline's bound clears both lines.

Reads the CSV tables in figure_data/ only.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
import figure_style as us  # noqa: E402
from matplotlib.legend_handler import HandlerTuple  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402
from matplotlib.patches import Patch, Rectangle  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

DATA = HERE.parent / "figure_data"
H = 126.5
RESERVE, TARGET, YMAX = 30.0, 150.0, 320.0
XPAD = 1.04                                   # each panel's x axis runs from 0 to 1.04 x the segment's end
REF = "#8C8C8C"                               # the two reference lines
NARROW_MM = 1.5                               # windows narrower than this on the page get a triangle
DIM_MM, CAP_MM = 1.2, 0.6                     # gap line: offset right of the cross, half-width of its end caps
LEFT, GAP, RIGHT = 21.0, 18.0, 2.0            # mm
PH, BGAP, BH = 33.0, 1.2, 7.6                 # trace height, gap, window-band height (mm)
TOPS = (18.5, 73.5)                           # top of the trace axes in each row (mm)
ROW_Y = {"port": 1.55, "warehouse": 0.55}     # band rows, data units of the band axes (0 to 2.3)
HALF = 0.25                                   # half the bar height in band units


def rows(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def draw():
    env, win, seg = rows("figure3_envelopes.csv"), rows("figure3_windows.csv"), rows("figure3_segments.csv")
    p, fig = us.start(H)
    us.plt.rcParams["svg.hashsalt"] = "figure-3"
    us.plt.rcParams["axes.unicode_minus"] = True
    pw = (us.W - LEFT - GAP - RIGHT) / 2
    texts, narrow = [], []

    def text(ax, x, y, s, **kw):
        kw.setdefault("fontsize", p.tick)
        t = ax.text(x, y, s, **kw)
        texts.append(t)
        return t

    for k, s in enumerate(seg):
        i, j = divmod(k, 2)
        sid = s["segment"]
        x0, top = LEFT + j * (pw + GAP), TOPS[i]
        ax = us.axes_mm(fig, H, x0, top, pw, PH)
        bx = us.axes_mm(fig, H, x0, top + PH + BGAP, pw, BH)
        xmax = XPAD * float(s["end_h"])
        for a in (ax, bx):
            a.set_xlim(0, xmax)

        # ---------------------------------------------------------------- traces, targets and the gap
        for y, name in ((RESERVE, "ref30"), (TARGET, "ref150")):
            ax.axhline(y, color=REF, lw=0.6, ls=(0, (1, 1.6)), zorder=1).set_gid(f"{name}_{sid}")
        for fam, kw in (("selected", dict(color=us.SELECTED, lw=1.3, ls="-", zorder=2)),
                        ("baseline", dict(color=us.BASELINE, lw=1.1, ls=us.LONG_DASH, zorder=3))):
            pts = [(float(e["hours"]), float(e["upper_kwh"])) for e in env if e["segment"] == sid and e["family"] == fam]
            ln, = ax.plot([x for x, _ in pts], [y for _, y in pts], **kw)
            ln.set_gid(f"trace_{sid}_{fam}")
        stop, upper, target = float(s["stop_h"]), float(s["upper_kwh"]), float(s["target_kwh"])
        sel = [float(e["upper_kwh"]) for e in env if e["segment"] == sid and e["family"] == "selected"]
        assert abs(sel[-1] - upper) < 0.01 and abs(target - upper - float(s["deficit_kwh"])) < 0.011, sid
        # the gap as a dimension line just right of the cross (so it does not run along the trace's last drop)
        xd, cap = stop + DIM_MM * xmax / pw, CAP_MM * xmax / pw
        gap, = ax.plot([xd - cap, xd + cap, xd, xd, xd - cap, xd + cap], [upper, upper, upper, target, target, target],
                       color=us.SELECTED, lw=0.8, zorder=4, solid_capstyle="butt", clip_on=False)
        gap.set_gid(f"gap_{sid}")
        cross, = ax.plot(stop, upper, "x", color=us.SELECTED, ms=5.5, mew=1.3, zorder=5, clip_on=False)
        cross.set_gid(f"cross_{sid}")
        reserve = s["binding"] == "reserve"
        # reserve: left of the cross, just above the line; end target: under the cross, flush with the right edge
        lab = ax.annotate(f"−{float(s['deficit_kwh']):.2f} kWh", (stop, upper) if reserve else (xmax, upper),
                          xytext=(-6, 3) if reserve else (0, -10), textcoords="offset points", ha="right",
                          va="bottom" if reserve else "top", fontsize=p.tick, color=us.SELECTED, fontweight="bold")
        lab.set_gid(f"gaplabel_{sid}")
        texts.append(lab)
        if reserve:                                  # the one segment that misses the reserve, not the end target
            note = ax.annotate("at the 30 kWh reserve", (stop, upper), xytext=(-6, 3), textcoords="offset points",
                               ha="right", va="bottom", fontsize=p.tick, color=us.SELECTED)
            note.set_gid(f"gapnote_{sid}")
            lab.set_position((-6, 3 + 1.2 * p.tick))
            texts.append(note)
        if k == 1:                                   # name the two lines once, in panel b
            text(ax, 6.0, TARGET + 4, "150 kWh end target", color=us.MUTED, ha="left", va="bottom")
            text(ax, 6.0, RESERVE + 4, "30 kWh reserve", color=us.MUTED, ha="left", va="bottom")
        ax.set_ylim(0, YMAX)
        ax.set_yticks([0, 100, 200, 300])
        us.clean_axes(ax, grid_axis=None)
        ax.spines["bottom"].set_visible(False)
        ax.tick_params(axis="x", bottom=False, labelbottom=False)
        ax.spines["left"].set_bounds(0, YMAX)
        ax.spines["left"].set_gid(f"yaxis_{sid}")

        # ---------------------------------------------------------------- charging windows, two rows
        bx.set_ylim(0, 2.3)
        for site, y in ROW_Y.items():
            bx.axhline(y, color=us.LIGHT, lw=0.3, zorder=0)
        n = 0
        for w in win:
            if w["segment"] != sid:
                continue
            a, b, site = float(w["start_h"]), float(w["end_h"]), w["site"]
            y = ROW_Y[site]
            style = dict(facecolor=us.LIGHT, edgecolor="#555555") if site == "port" else \
                dict(facecolor="white", edgecolor="#555555", hatch="//////")
            bx.add_patch(Rectangle((a, y - HALF), b - a, 2 * HALF, lw=0.5, zorder=2, gid=f"win_{sid}_{n}_{site}",
                                   **style))
            if (b - a) / xmax * pw < NARROW_MM:      # true width kept; a triangle marks where it is
                m, = bx.plot((a + b) / 2, y + HALF + 0.22, marker="v", ms=3.4, color=us.BASELINE, lw=0, zorder=3,
                             clip_on=False)
                m.set_gid(f"mark_{sid}_{n}")
                narrow.append((sid, site, round(a, 2), round((b - a) / xmax * pw, 2)))
            n += 1
        bx.set_yticks([ROW_Y["warehouse"], ROW_Y["port"]], ["Warehouse", "Port"])
        us.clean_axes(bx, grid_axis=None)
        bx.spines["left"].set_visible(False)
        bx.tick_params(axis="y", length=0, pad=2.5)
        bx.spines["bottom"].set_gid(f"band_{sid}")
        ticks = MaxNLocator(nbins=5, integer=True, steps=[1, 2, 5, 10]).tick_values(0, xmax)
        bx.set_xticks([t for t in ticks if 0 <= t <= xmax])       # only ticks inside the panel
        if i == 1:
            bx.set_xlabel("Hours since midnight of the first service day")
        d0, _, d1 = s["dates"].partition(" to ")
        dates = f"{d0} to {d1[5:]}" if d1 else d0
        sp, sw = s["selected_port_kw"], s["selected_warehouse_kw"]
        us.letter(fig, ax, H, "abcd"[k], f"{us.trucks(s['cohort'])} · {dates} · selected {sp}/{sw} kW", p,
                  dx=-(LEFT - 8.0) if j == 0 else -(GAP - 2.0))
    fig.text(0.6 / us.W, 1 - (TOPS[0] + (TOPS[1] + PH + BGAP + BH - TOPS[0]) / 2) / H,
             "Upper bound on battery energy (kWh)", rotation=90, ha="left", va="center", fontsize=p.tick)
    beam = MPath([(-0.5, -1), (0.5, -1), (0, -1), (0, 1), (-0.5, 1), (0.5, 1)], [1, 2, 1, 2, 1, 2])  # gap line
    gap_key = (Line2D([], [], marker="x", lw=0, color=us.SELECTED, ms=5.5, mew=1.3),
               Line2D([], [], marker=beam, lw=0, color=us.SELECTED, ms=7.0, mew=0.8, mfc="none"))
    handles = [Line2D([], [], color=us.SELECTED, lw=1.3), Patch(facecolor=us.LIGHT, edgecolor="#555555", lw=0.5),
               Line2D([], [], color=us.BASELINE, lw=1.1, ls=us.LONG_DASH),
               Patch(facecolor="white", edgecolor="#555555", hatch="//////", lw=0.5),
               gap_key, Line2D([], [], marker="v", lw=0, color=us.BASELINE, ms=3.4)]
    labels = ["Selected build", "Port charging window", "50/50 kW baseline", "Warehouse charging window",
              "First missed target and the gap to it", "Marks a window too short to see"]
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 1 - 0.6 / H), ncol=3, frameon=False,
               fontsize=p.tick, handlelength=2.0, handletextpad=0.5, columnspacing=2.0,
               handler_map={tuple: HandlerTuple(ndivide=None, pad=0.6)})

    # ------------------------------------------------------------------ layout checks before export
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    every = texts + list(fig.texts) + list(fig.legends[0].get_texts())
    for a in fig.axes:
        every += [t for t in a.get_yticklabels() + a.get_xticklabels() if t.get_visible() and t.get_text()]
        if a.xaxis.label.get_text():
            every.append(a.xaxis.label)
    boxes = [t.get_window_extent(r) for t in every]
    for i in range(len(boxes)):
        for k in range(i + 1, len(boxes)):
            assert not boxes[i].overlaps(boxes[k]), f"'{every[i].get_text()}' overlaps '{every[k].get_text()}'"
    page = fig.bbox
    for t, bb in zip(every, boxes):
        assert page.x0 + 1 <= bb.x0 and bb.x1 <= page.x1 - 1 and page.y0 + 1 <= bb.y0 and bb.y1 <= page.y1 - 1, \
            f"text outside the page: {t.get_text()!r}"
    lg = fig.legends[0].get_window_extent(r)
    assert page.x0 + 1 <= lg.x0 and lg.x1 <= page.x1 - 1, "legend wider than the page"
    return fig

