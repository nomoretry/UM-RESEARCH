"""Figure 4: minimum port and warehouse ratings needed by each registered segment, sizing weeks (top row)
against test weeks (bottom row), one column per five-truck sub-fleet, on categorical cells.

Core claim: in the sizing weeks the largest minimum rating needed at either site (with the
other site at its maximum) is 20 kW; in the test weeks 1, 2 and 1 segments need more than the selected build at
one site, so the selected build cannot complete them.

Reads the CSV tables in figure_data/ only.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
import figure_style as us  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch, Rectangle  # noqa: E402

DATA = HERE.parent / "figure_data"
LEVELS = (0, 20, 30, 40, 50)
CS = 6.6                                   # cell size, mm
G = CS * len(LEVELS)                       # grid size, mm
X0, PITCH = 26.0, 56.0                     # left edge of the first grid and column pitch, mm
ROWS = {"sizing": 20.5, "test": 65.0}      # top of each row's grid, mm
H = 110.0
CELL_EDGE = "#C8C8C8"


def rows(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def draw():
    cells, panels = rows("figure4_cells.csv"), rows("figure4_panels.csv")
    p, fig = us.start(H)
    us.plt.rcParams["svg.hashsalt"] = "figure-4"
    us.plt.rcParams["axes.unicode_minus"] = True
    W = us.W
    ax = fig.add_axes([0, 0, 1, 1])                # one canvas in mm, origin top-left
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    ax.xaxis.set_gid("x_axis_0")
    ax.yaxis.set_gid("y_axis_0")
    texts = []

    def text(x, y, s, **kw):
        kw.setdefault("fontsize", p.tick)
        t = ax.text(x, y, s, **kw)
        texts.append(t)
        return t

    letters = iter("abcdef")
    for period, top in ROWS.items():
        for j, c in enumerate(us.COHORTS):
            x0 = X0 + j * PITCH
            info = next(q for q in panels if q["cohort"] == c and q["period"] == period)
            sp, sw = int(info["selected_port_kw"]), int(info["selected_warehouse_kw"])
            filled = {(int(r["port_kw"]), int(r["warehouse_kw"])): r for r in cells
                      if r["cohort"] == c and r["period"] == period}
            assert sum(int(r["segments"]) for r in filled.values()) == int(info["segments"])
            for i, port in enumerate(LEVELS):
                for k, wh in enumerate(LEVELS):
                    x, y = x0 + i * CS, top + G - (k + 1) * CS
                    r = filled.get((port, wh))
                    state = "empty" if r is None else "above" if r["exceeds_selected"] == "1" else "within"
                    assert state != "above" or (port > sp or wh > sw)
                    fc = {"empty": "white", "within": us.LIGHT, "above": us.SELECTED}[state]
                    ax.add_patch(Rectangle((x, y), CS, CS, facecolor=fc, edgecolor=CELL_EDGE, lw=0.4,
                                           hatch="////" if state == "above" else None, zorder=1,
                                           gid=f"cell_{c}_{period}_{port}_{wh}_{state}"))
                    if state == "above":                 # white hatching on the vermilion cell, cell edge on top
                        ax.add_patch(Rectangle((x, y), CS, CS, facecolor="none", edgecolor="white", lw=0,
                                               hatch="////", zorder=2))
                    if r is not None:
                        t = text(x + CS / 2, y + CS / 2, r["segments"], ha="center", va="center_baseline",
                                 color=us.INK, zorder=4, gid=f"count_{c}_{period}_{port}_{wh}",
                                 bbox=dict(boxstyle="square,pad=0.12", fc="white", ec="none")
                                 if state == "above" else None)
            # outline of the selected build's ratings: port <= sp and warehouse <= sw
            ow = (LEVELS.index(sp) + 1) * CS
            oh = (LEVELS.index(sw) + 1) * CS
            ax.add_patch(Rectangle((x0, top + G - oh), ow, oh, facecolor="none", edgecolor=us.SELECTED, lw=1.0,
                                   ls=(0, (3.0, 1.6)), zorder=5, gid=f"outline_{c}_{period}"))
            text(x0 + G + 1.2, top + G - oh - 0.2, "selected", color=us.SELECTED, ha="left", va="top")
            text(x0 + G + 1.2, top + G - oh + 3.3, f"{sp}/{sw} kW", color=us.SELECTED, ha="left", va="top")
            # level labels (categories), panel letter and segment count
            for i, lv in enumerate(LEVELS):
                text(x0 + i * CS + CS / 2, top + G + 1.2, str(lv), ha="center", va="top")
                text(x0 - 1.2, top + G - i * CS - CS / 2, str(lv), ha="right", va="center_baseline")
            text(x0, top - 1.6, next(letters), fontsize=p.letter, fontweight="bold", ha="left", va="baseline")
            text(x0 + 4.2, top - 1.6, f"{info['segments']} segments", ha="left", va="baseline")
            if period == "sizing":
                text(x0 + G / 2, 13.4, us.trucks(c), fontsize=p.body, fontweight="bold", ha="center", va="baseline")
            else:
                text(x0 + G / 2, top + G + 6.6, "Port rating needed (kW level)", ha="center", va="top")
        # row header and the warehouse axis title, both rotated, once per row
        text(3.2, top + G / 2, "Sizing weeks" if period == "sizing" else "Test weeks", fontweight="bold",
             rotation=90, ha="center", va="center")
        text(10.0, top + G / 2, "Warehouse rating\nneeded (kW level)", rotation=90, ha="center", va="center",
             linespacing=1.15)
    hs = [Patch(facecolor=us.LIGHT, edgecolor=CELL_EDGE, lw=0.4, label="Within the selected build's ratings"),
          Patch(facecolor=us.SELECTED, edgecolor="white", hatch="////", lw=0.4,
                label="Needs more than the selected build at one site"),
          Line2D([], [], color=us.SELECTED, lw=1.0, ls=(0, (3.0, 1.6)), label="Selected build's ratings (outline)")]
    fig.legend(handles=hs, loc="upper center", bbox_to_anchor=(0.5, 1 - 0.6 / H), ncol=3, frameon=False,
               fontsize=p.tick, handlelength=1.6, handletextpad=0.5, columnspacing=1.6)

    # ------------------------------------------------------------------ layout checks before export
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    every = texts + list(fig.legends[0].get_texts())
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

