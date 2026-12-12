"""Figure 2: sizing bill, relative to the selected build, and seven-week test outcome of every
sizing-feasible rated build, for the three five-truck sub-fleets stacked on one shared axis.

Core claim: in all three sub-fleets the least-cost sizing build failed the test, whereas the
cheapest build serving both periods ranked 7th, 9th and 9th by sizing bill and cost 6.8%, 30.8% and 12.6% more
per year; every build cheaper than it failed (6, 8 and 8 builds).

Each block: a note line (premium, rank, cheaper builds), a Held row and a Failed row; the row names carry the
number of builds. A dotted line marks the bill of the starred build and is drawn under the points.

Reads the CSV tables in figure_data/ only.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
import figure_style as us  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

DATA = HERE.parent / "figure_data"
X0, X1 = -8.0, 110.0                     # shared axis, % above the selected build's bill
LEFT, RIGHT = 27.0, 186.0                # axis edges, mm
TOP, NOTE, HELD, FAILED, GAP = 1.5, 4.2, 6.0, 8.6, 3.0
BLOCK = NOTE + HELD + FAILED
BOTTOM = 9.0 + 10.0                      # axis ticks and label, then a two-line legend
H = TOP + 3 * BLOCK + 2 * GAP + BOTTOM
STEP = 1.45                              # vertical step between stacked points, mm
MARK = {"other": dict(marker="o", ms=3.6, mfc="white", mec=us.OTHER, mew=0.7, zorder=3),
        "selected": dict(marker="s", ms=5.2, mfc=us.SELECTED, mec=us.INK, mew=0.5, zorder=5),
        "cheapest_both": dict(marker="*", ms=8.5, mfc=us.CHEAPEST, mec=us.INK, mew=0.4, zorder=5)}
RADIUS = {"other": 0.70, "selected": 1.00, "cheapest_both": 1.50}     # drawn half-size, mm
ORDER = (0, 1, -1, 2, -2)


def rows(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def stack(builds, mm_per_pct):
    """Vertical offsets (mm) so that no two points of a row overlap; offsets encode nothing."""
    out, placed = {}, {}
    for b in sorted(builds, key=lambda b: float(b["bill_above_selected_percent"])):
        x, r = float(b["bill_above_selected_percent"]), RADIUS[b["role"]]
        lanes = placed.setdefault(b["held"], {})
        for k in ORDER:
            if all(abs(x - x2) * mm_per_pct >= r + r2 + 0.25 for x2, r2 in lanes.get(k, [])):
                lanes.setdefault(k, []).append((x, r))
                out[b["build"]] = k * STEP
                break
        else:
            raise SystemExit("more than five stacked points; widen the rows")
    return out


def draw():
    builds, cohorts = rows("figure2_builds.csv"), {c["cohort"]: c for c in rows("figure2_cohorts.csv")}
    p, fig = us.start(H)
    us.plt.rcParams["svg.hashsalt"] = "figure-2"    # fixed object ids: the SVG is reproduced byte for byte
    W = us.W
    mm_per_pct = (RIGHT - LEFT) / (X1 - X0)
    texts, marks, notes, held_marks = [], [], [], []
    for j, c in enumerate(us.COHORTS):
        info = cohorts[c]
        bs = [b for b in builds if b["cohort"] == c]
        star = next(b for b in bs if b["role"] == "cheapest_both")
        sel = next(b for b in bs if b["role"] == "selected")
        x_star = float(star["bill_above_selected_percent"])
        cheaper = [b for b in bs if float(b["bill_above_selected_percent"]) < x_star]
        n_held = sum(b["held"] == "1" for b in bs)
        assert len(bs) == int(info["n_sizing_feasible"]) and n_held == int(info["n_held"])
        assert len(cheaper) == int(info["cheaper_failed"]) and all(b["held"] == "0" for b in cheaper)
        assert int(star["rank"]) == int(info["cheapest_both_rank"]) and float(sel["bill_above_selected_percent"]) == 0
        top = TOP + j * (BLOCK + GAP)
        ax = us.axes_mm(fig, H, LEFT, top, RIGHT - LEFT, BLOCK)
        ax.set_xlim(X0, X1)
        ax.set_ylim(-BLOCK, 0)                        # y in mm from the top of the block
        y_row = {"1": -(NOTE + HELD / 2), "0": -(NOTE + HELD + FAILED / 2)}
        for g in range(0, 101, 20):
            grid, = ax.plot([g, g], [-BLOCK, -NOTE + 0.6], color="#EBEBEB", lw=0.5, zorder=0)
            if g == 0:
                grid.set_gid(f"grid_0_{c}")
        line, = ax.plot([x_star] * 2, [-BLOCK + 0.4, -0.8], color=us.CHEAPEST, lw=0.8, ls=(0, (1.2, 1.4)), zorder=1)
        line.set_gid(f"star_line_{c}")
        off = stack(bs, mm_per_pct)
        for b in sorted(bs, key=lambda b: {"other": 0, "cheapest_both": 1, "selected": 2}[b["role"]]):
            x = float(b["bill_above_selected_percent"])
            y = y_row[b["held"]] + off[b["build"]]
            pt, = ax.plot([x], [y], ls="", **MARK[b["role"]])
            pt.set_gid(f"pt_{c}_{b['build']}_{'held' if b['held'] == '1' else 'failed'}")
            marks.append((pt, RADIUS[b["role"]]))
            if b["held"] == "1":
                held_marks.append((pt, RADIUS[b["role"]], j))
            if b["role"] != "other":
                colour = us.SELECTED if b["role"] == "selected" else us.CHEAPEST
                texts.append(ax.annotate(f"{b['port_kw']}/{b['warehouse_kw']}", (x, y),
                                         xytext=(-4.0 if b["role"] == "selected" else -5.0, 0),
                                         textcoords="offset points", ha="right", va="center", fontsize=p.tick,
                                         color=colour, fontweight="bold"))
        # note line: premium in the star's colour, then rank and the cheaper builds that all failed
        prem = float(info["premium_percent"])
        t1 = ax.text(x_star + 1.0, -NOTE / 2 - 0.2, f"+{prem:.1f}%", ha="left", va="center", fontsize=p.tick,
                     color=us.CHEAPEST, fontweight="bold")
        fig.canvas.draw()
        w_mm = t1.get_window_extent().width / fig.dpi * 25.4
        t2 = ax.text(x_star + 1.0 + (w_mm + 1.2) / mm_per_pct, -NOTE / 2 - 0.2,
                     f"·  {ordinal(int(star['rank']))} cheapest  ·  all {len(cheaper)} cheaper builds failed",
                     ha="left", va="center", fontsize=p.tick, color=us.INK)
        texts += [t1, t2]
        notes.append((t1, t2, j))
        ax.set_yticks([y_row["1"], y_row["0"]])
        ax.set_yticklabels([f"Held ({n_held})", f"Failed ({len(bs) - n_held})"])
        ax.tick_params(axis="y", length=0, pad=3)
        for s in ("left", "right", "top"):
            ax.spines[s].set_visible(False)
        if j < 2:
            ax.spines["bottom"].set_visible(False)
            ax.set_xticks([])
        else:
            ax.set_xticks(range(0, 101, 20))
            ax.set_xlabel("Annual sizing bill above the selected build (%)", labelpad=2.0)
            ax.spines["bottom"].set_gid("bill_axis_line")
        y_note = 1 - (top + NOTE / 2 + 0.2) / H
        fig.text(2.0 / W, y_note, "abc"[j], fontsize=p.letter, fontweight="bold", va="center", ha="left")
        fig.text(6.2 / W, y_note, us.trucks(c), fontsize=p.tick, va="center", ha="left")
    hs = [Line2D([], [], ls="", label="Selected: least-cost in sizing", **{k: v for k, v in MARK["selected"].items()
                                                                         if k != "zorder"}),
          Line2D([], [], ls="", label="Cheapest build serving both periods",
                 **{k: v for k, v in MARK["cheapest_both"].items() if k != "zorder"}),
          Line2D([], [], ls="", label="Other sizing-feasible build",
                 **{k: v for k, v in MARK["other"].items() if k != "zorder"})]
    fig.legend(handles=hs, loc="lower center", bbox_to_anchor=(0.5, 3.9 / H), ncol=3, frameon=False, fontsize=p.tick,
               handlelength=1.2, handletextpad=0.5, columnspacing=2.0)
    fig.text(0.5, 1.0 / H, "Labels: port/warehouse rating (kW)", ha="center", va="bottom", fontsize=p.tick,
             color=us.MUTED)

    # ------------------------------------------------------------------ layout checks before export
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    px_per_mm = fig.dpi / 25.4

    def mark_box(pt, rad):
        x, y = pt.get_transform().transform((pt.get_xdata()[0], pt.get_ydata()[0]))
        return x - rad * px_per_mm, y - rad * px_per_mm, x + rad * px_per_mm, y + rad * px_per_mm
    centres = [mark_box(pt, 0)[:2] for pt, _ in marks]
    for i in range(len(centres)):
        for k in range(i + 1, len(centres)):
            dx, dy = abs(centres[i][0] - centres[k][0]), abs(centres[i][1] - centres[k][1])
            assert not (dx < px_per_mm and dy < px_per_mm), "two points coincide (within 1 mm in x and y)"
    boxes = [t.get_window_extent(r) for t in texts]
    for i in range(len(boxes)):
        for k in range(i + 1, len(boxes)):
            assert not boxes[i].overlaps(boxes[k]), f"'{texts[i].get_text()}' overlaps '{texts[k].get_text()}'"
        for pt, rad in marks:
            x0, y0, x1, y1 = mark_box(pt, rad)
            bb = boxes[i]
            assert bb.x1 <= x0 or bb.x0 >= x1 or bb.y1 <= y0 or bb.y0 >= y1, f"'{texts[i].get_text()}' covers a point"
    gap_mm = []
    for t1, t2, j in notes:                      # the note line stays clear of the highest point of the Held row
        low = min(t1.get_window_extent(r).y0, t2.get_window_extent(r).y0)
        tops = [mark_box(pt, rad)[3] for pt, rad, jj in held_marks if jj == j]
        gap_mm.append((low - max(tops)) / px_per_mm)
    assert min(gap_mm) >= 0.5, gap_mm
    page = fig.bbox
    every = fig.texts + [t for a in fig.axes for t in a.texts] + [a.xaxis.label for a in fig.axes]
    every += [t for a in fig.axes for t in a.get_xticklabels() + a.get_yticklabels()]
    every += [t for t in fig.legends[0].get_texts()]
    for t in every:
        bb = t.get_window_extent(r)
        if t.get_text():
            assert page.x0 + 1 <= bb.x0 and bb.x1 <= page.x1 - 1 and page.y0 + 1 <= bb.y0 and bb.y1 <= page.y1 - 1, \
                f"text outside the page or touching its edge: {t.get_text()!r}"
    return fig

