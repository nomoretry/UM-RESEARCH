"""Figure 6: post-opening scenario conversion. Annual cost of each build plus annualised public top-ups,
relative to the cheapest build serving both periods (the zero line), against the charge per top-up event f, at
0.60 EUR per battery-side kWh, for the three five-truck sub-fleets on one shared vertical axis.

Core claim: the selected build plus top-ups has the lower combined annual cost as long as the
charge per event stays below about 135, 239 and 422 EUR. The figure states no "cheaper" or "preferable": the
direction is carried by the zero line only (paper, section 6.10).

Reads the CSV tables in figure_data/ only.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
import figure_style as us  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

DATA = HERE.parent / "figure_data"
H = 70.0
LEFT, RIGHT, GAP = 19.0, 3.0, 7.0
TOP, BOTTOM = 21.0, 57.0                  # panel top and bottom, mm from the top of the figure
F_MAX, Y0, Y1 = 600.0, -4.0, 9.5           # shared axes: EUR per event; thousand EUR per year
GREY_LW, MAIN_LW = 0.5, 1.2


def rows(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def draw():
    lines, cohorts = rows("figure6_lines.csv"), {c["cohort"]: c for c in rows("figure6_cohorts.csv")}
    p, fig = us.start(H)
    us.plt.rcParams["svg.hashsalt"] = "figure-6"
    us.plt.rcParams["axes.unicode_minus"] = True   # negative ticks get a true minus sign (U+2212)
    W = us.W
    pw = (W - LEFT - RIGHT - 2 * GAP) / 3
    axes, labels, titles = [], [], []
    for j, c in enumerate(us.COHORTS):
        info = cohorts[c]
        ax = us.axes_mm(fig, H, LEFT + j * (pw + GAP), TOP, pw, BOTTOM - TOP)
        axes.append(ax)
        ax.set_xlim(0, F_MAX)
        ax.set_ylim(Y0, Y1)
        ax.set_xticks([0, 200, 400, 600])
        ax.set_yticks([-4, -2, 0, 2, 4, 6, 8])
        if j:
            ax.set_yticklabels([])
        ax.grid(axis="y", color="#EBEBEB", lw=0.5, zorder=0)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_gid(f"xaxis_line_{c}")
        zero, = ax.plot([0, F_MAX], [0, 0], color=us.CHEAPEST, lw=1.0, ls=us.LONG_DASH, zorder=2)
        zero.set_gid(f"zero_{c}")
        drawn = []
        for b in sorted((b for b in lines if b["cohort"] == c and b["role"] != "cheapest_both"),
                        key=lambda b: b["role"] == "selected"):
            d0, d1 = float(b["diff_at_0_keur"]), float(b["diff_at_600_keur"])
            sel = b["role"] == "selected"
            ln, = ax.plot([0, F_MAX], [d0, d1], color=us.SELECTED if sel else us.OTHER, lw=MAIN_LW if sel else GREY_LW,
                          zorder=4 if sel else 1, solid_capstyle="butt")
            ln.set_gid(f"line_{c}_{b['build']}")
            drawn.append(ln)
        f_star = float(info["f_star_mid"])
        drop, = ax.plot([f_star, f_star], [Y0, 0], color=us.MUTED, lw=0.5, ls=(0, (2.0, 1.6)), zorder=3)
        drop.set_gid(f"fstar_drop_{c}")
        pt, = ax.plot([f_star], [0], "o", ms=4.0, color=us.INK, zorder=6)
        pt.set_gid(f"fstar_{c}")
        # label beside the point: first candidate position that touches no line and stays inside the panel
        fig.canvas.draw()
        r = fig.canvas.get_renderer()
        px, py = ax.transData.transform((f_star, 0))
        mm = fig.dpi / 25.4
        text = f"f* ≈ €{int(info['f_star_label'])}"
        placed = None
        for dx, dy, ha, va in ((1.6, -1.4, "left", "top"), (-1.6, -1.4, "right", "top"), (1.6, 1.4, "left", "bottom"),
                               (-1.6, 1.4, "right", "bottom"), (1.6, -4.5, "left", "top"), (-1.6, -4.5, "right", "top")):
            t = ax.annotate(text, (f_star, 0), xytext=(dx * 72 / 25.4, dy * 72 / 25.4), textcoords="offset points",
                            ha=ha, va=va, fontsize=p.tick, color=us.INK, zorder=7)
            fig.canvas.draw()
            bb = t.get_window_extent(r).expanded(1.0, 1.0)
            inside = ax.get_window_extent(r)
            clash = not (inside.x0 <= bb.x0 and bb.x1 <= inside.x1 and inside.y0 <= bb.y0 and bb.y1 <= inside.y1)
            for ln in drawn + [zero, drop]:
                xs, ys = ln.get_data()
                for k in range(101):
                    s = k / 100
                    qx, qy = ax.transData.transform((xs[0] + (xs[-1] - xs[0]) * s, ys[0] + (ys[-1] - ys[0]) * s))
                    if bb.x0 - 0.4 * mm < qx < bb.x1 + 0.4 * mm and bb.y0 - 0.4 * mm < qy < bb.y1 + 0.4 * mm:
                        clash = True
                        break
                if clash:
                    break
            if not clash:
                placed = t
                break
            t.remove()
        assert placed is not None, f"no free place for the f* label of {c}"
        labels.append(placed)
        # two-line panel title: scenario, then the selected build's top-ups in the seven test weeks
        x_mm = LEFT + j * (pw + GAP)
        n = int(info["seven_week_events"])
        fig.text(x_mm / W, 1 - (TOP - 5.6) / H, "abc"[j], fontsize=p.letter, fontweight="bold", va="baseline")
        t1 = fig.text((x_mm + 4.2) / W, 1 - (TOP - 5.6) / H,
                      f"{us.trucks(c)} · {info['selected_kw']} vs {info['star_kw']} kW", fontsize=p.tick, va="baseline")
        t2 = fig.text((x_mm + 4.2) / W, 1 - (TOP - 2.0) / H,
                      f"{n} top-up event{'s' if n > 1 else ''} in 7 weeks", fontsize=p.tick, color=us.MUTED,
                      va="baseline")
        titles.append((t1, t2, ax))
    axes[0].set_ylabel("Annual cost difference\n(thousand € per year)", labelpad=3.0, linespacing=1.15)
    fig.text((LEFT + 1.5 * pw + GAP) / W, 1 - (H - 3.2) / H, "Charge per top-up event, f (€)", ha="center",
             va="baseline", fontsize=p.tick)
    hs = [Line2D([], [], color=us.SELECTED, lw=MAIN_LW, label="Selected build + public top-ups"),
          Line2D([], [], color=us.CHEAPEST, lw=1.0, ls=us.LONG_DASH,
                 label="Cheapest build serving both periods (0, no top-ups)"),
          Line2D([], [], color=us.OTHER, lw=GREY_LW, label="Other builds with a lower sizing bill"),
          Line2D([], [], ls="", marker="o", ms=4.0, color=us.INK, label="Break-even charge f*")]
    fig.legend(handles=hs, loc="upper center", bbox_to_anchor=(0.5, 1.0 - 0.4 / H), ncol=2, frameon=False,
               fontsize=p.tick, handlelength=2.2, columnspacing=2.5, handletextpad=0.6, labelspacing=0.35)

    # ------------------------------------------------------------------ layout checks before export
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    for t1, t2, ax in titles:                         # titles stay within their panel's width
        a = ax.get_window_extent(r)
        for t in (t1, t2):
            bb = t.get_window_extent(r)
            assert bb.x1 <= a.x1 + 0.5, f"title runs past its panel: {t.get_text()!r}"
    every = list(fig.texts) + labels + [ax.xaxis.label for ax in axes] + [axes[0].yaxis.label]
    every += [t for ax in axes for t in ax.get_xticklabels() + ax.get_yticklabels() if t.get_text()]
    every += list(fig.legends[0].get_texts())
    boxes = [t.get_window_extent(r) for t in every if t.get_text()]
    texts = [t for t in every if t.get_text()]
    for i in range(len(boxes)):
        for k in range(i + 1, len(boxes)):
            assert not boxes[i].overlaps(boxes[k]), f"'{texts[i].get_text()}' overlaps '{texts[k].get_text()}'"
    page = fig.bbox
    for t, bb in zip(texts, boxes):
        assert page.x0 + 1 <= bb.x0 and bb.x1 <= page.x1 - 1 and page.y0 + 1 <= bb.y0 and bb.y1 <= page.y1 - 1, \
            f"text outside the page: {t.get_text()!r}"
    return fig

