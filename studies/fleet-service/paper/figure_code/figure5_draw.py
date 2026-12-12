"""Figure 5: observed subsequent build-week failure frequency against two 95% zero-failure bounds, by
initial-window length k, one panel per five-truck sub-fleet; dot area is proportional to the build-weeks behind
each frequency (Table 13).

Core claim: of the 21 sub-fleet x window combinations, the observed frequency exceeds the
fixed-build bound in one (trucks 1-5 at k = 16: 20/72 = 27.78% versus 17.07%) and the 35-build bound in none;
both bounds assume independent, identically distributed weeks, which does not hold here.

Reads the CSV tables in figure_data/ only.
"""
import csv
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
import figure_style as us  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

DATA = HERE.parent / "figure_data"
H = 63.0
FIXED_LS, MENU_LS = (0, (5, 1.6, 1, 1.6)), (0, (1, 1.4))
LEFT, GAP, RIGHT, TOP, PH = 17.0, 8.0, 3.0, 15.0, 34.0        # mm
XLIM, YLIM = (3, 17), (-4, 85)                                # y starts below 0 so that 0% dots stay visible
D_MIN_MM, N_MIN = 1.0, 21                                     # the smallest dot: 21 build-weeks, 1.0 mm across
RING_MM = 3.5                                                 # ring around the one point above the fixed bound
PT = 72 / 25.4


def diameter_pt(n):
    """Dot diameter in points; dot area is proportional to the build-weeks n."""
    return D_MIN_MM * math.sqrt(n / N_MIN) * PT


def draw():
    with open(DATA / "figure5_rows.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    p, fig = us.start(H)
    us.plt.rcParams["svg.hashsalt"] = "figure-5"
    us.plt.rcParams["axes.unicode_minus"] = True
    pw = (us.W - LEFT - RIGHT - 2 * GAP) / 3
    texts, over = [], []
    for j, c in enumerate(us.COHORTS):
        r = sorted((x for x in rows if x["cohort"] == c), key=lambda x: int(x["k"]))
        assert len(r) == 7
        k = [int(x["k"]) for x in r]
        freq = [100 * float(x["frequency"]) for x in r]
        fixed = [100 * float(x["fixed_bound"]) for x in r]
        menu = [100 * float(x["menu_bound"]) for x in r]
        ax = us.axes_mm(fig, H, LEFT + j * (pw + GAP), TOP, pw, PH)
        ax.plot(k, menu, color=us.BASELINE, lw=1.0, ls=MENU_LS, zorder=2)[0].set_gid(f"menu_{c}")
        ax.plot(k, fixed, color=us.BASELINE, lw=1.0, ls=FIXED_LS, zorder=2)[0].set_gid(f"fixed_{c}")
        ax.plot(k, freq, color=us.INK, lw=0.7, zorder=3)[0].set_gid(f"obs_{c}")
        for x, kk, fr, fb, mb in zip(r, k, freq, fixed, menu):
            n = int(x["build_weeks"])
            dot, = ax.plot(kk, fr, "o", ms=diameter_pt(n), mfc=us.INK, mec="white", mew=0.4, zorder=4,
                           clip_on=False)
            dot.set_gid(f"dot_{c}_{kk}")
            assert fr <= mb
            if fr > fb:
                over.append((c, kk))
                ring, = ax.plot(kk, fr, "o", ms=RING_MM * PT, mfc="none", mec=us.INK, mew=0.8, zorder=5,
                                clip_on=False)
                ring.set_gid(f"ring_{c}_{kk}")
                assert RING_MM * PT > diameter_pt(n) + 2, "ring larger than its dot"
                t = ax.annotate(f"{x['failed_build_weeks']}/{n} = {fr:.2f}%\nfixed-build bound {fb:.2f}%", (kk, fr),
                                xytext=(16.6, 60), textcoords="data", ha="right", va="bottom", fontsize=p.tick,
                                arrowprops=dict(arrowstyle="-", lw=0.5, color=us.INK, shrinkA=1,
                                                shrinkB=RING_MM * PT / 2 + 0.5))
                t.set_gid(f"note_{c}_{kk}")
                texts.append(t)
        if j == 1:                                     # name the two bounds once, on the lines, in panel b
            for kk, y, s in ((9.0, 52.0, "35-build bound"), (7.5, 34.0, "Fixed-build bound")):
                t = ax.text(kk, y, s, ha="center", va="center", fontsize=p.tick, color=us.BASELINE, zorder=6,
                            bbox=dict(boxstyle="square,pad=0.12", facecolor="white", edgecolor="none"))
                texts.append(t)
        ax.set_xlim(*XLIM)
        ax.set_xticks(range(4, 17, 2))
        ax.set_ylim(*YLIM)
        ax.set_yticks([0, 20, 40, 60, 80])
        if j == 0:
            ax.set_ylabel("Subsequent build-weeks\nfailed (%)", linespacing=1.1)
        ax.set_xlabel("Initial-window length k (weeks)")
        us.clean_axes(ax, grid_axis="y")
        ax.spines["left"].set_bounds(0, 80)
        ax.spines["left"].set_gid(f"yaxis_{c}")
        ax.spines["bottom"].set_gid(f"xaxis_{c}")
        us.letter(fig, ax, H, "abc"[j], us.trucks(c), p, dx=-12.0 if j == 0 else -6.5)
    assert over == [("1-5", 16)], over

    # legend: the observed line and three reference dot sizes
    handles = [Line2D([], [], color=us.INK, lw=0.7, marker="o", ms=diameter_pt(72), mfc=us.INK, mec="white",
                      mew=0.4)]
    labels = ["Observed share of failed build-weeks"]
    for n, lab in ((50, "50"), (200, "200"), (400, "400 build-weeks (dot area)")):
        handles.append(Line2D([], [], lw=0, marker="o", ms=diameter_pt(n), mfc=us.INK, mec="white", mew=0.4))
        labels.append(lab)
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 1 - 0.6 / H), ncol=4, frameon=False,
               fontsize=p.tick, handlelength=2.2, handletextpad=0.5, columnspacing=1.6)

    # ------------------------------------------------------------------ layout checks before export
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    every = texts + list(fig.texts) + list(fig.legends[0].get_texts())
    for a in fig.axes:
        every += [t for t in a.get_yticklabels() + a.get_xticklabels() if t.get_visible() and t.get_text()]
        every += [lab for lab in (a.xaxis.label, a.yaxis.label) if lab.get_text()]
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
    # the largest dots (k = 4) must not touch their neighbours (k = 6) or the left axis
    for a in fig.axes:
        mm_to_k = lambda d: d / (a.get_position().width * us.W) * (XLIM[1] - XLIM[0])   # noqa: E731 (mm -> k units)
        assert mm_to_k(diameter_pt(420) / PT / 2 + diameter_pt(360) / PT / 2) < 2.0 and mm_to_k(diameter_pt(420) / PT / 2) < 1.0
    return fig

