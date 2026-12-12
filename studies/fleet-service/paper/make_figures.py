"""Rebuild the paper figures (and, with --all, the tables): python make_figures.py --all

Each figure has a data module and a drawing module in figure_code/. The data module derives CSV tables from
the published JSON results and checks them against the numbers stated in the paper; the drawing module reads
only those CSV tables.
"""
import argparse
import importlib
from pathlib import Path
import re
import sys

from make_tables import HERE, generate as generate_tables

sys.path.insert(0, str(HERE / "figure_code"))
import figure_style as fs  # noqa: E402
import figure_data  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402


FIGURES = ("figure1_design_timeline", "figure2_cost_service", "figure3_reachable_energy",
           "figure4_segment_ratings", "figure5_reliability_audit", "figure6_recourse_cost")
SUMMARY_FIGURES = ("summary_figure2_en", "summary_figure2_zh")
HEIGHT = {"summary_figure2_en": 57.0, "summary_figure2_zh": 57.0}
COST_TEXT = {
    "summary_figure2_en": dict(
        rows=("Not\ncompleted", "All duties\ncompleted"), held="Completed: {h} of {n}",
        x="Annual cost in the sizing period (thousand €, 2025 prices, interval midpoint)",
        leg=("Selected least-cost setup", "Cheapest setup completing both periods", "Other sizing-feasible setup"),
        title=fs.trucks),
    "summary_figure2_zh": dict(
        rows=("未全部完成", "全部完成"), held="全部完成 {h} / {n} 套",
        x="选型期年费（千欧元/年，2025 年价格，区间中点）",
        leg=("选定的最低年费方案", "两段时期都能完成的最便宜方案", "其他选型可行方案"),
        title=lambda c: c.replace("-", "–") + " 号车"),
}


def ratings(build):
    plugs, port, warehouse = map(int, re.fullmatch(r"p(\d+)-(\d+)-w(\d+)", build).groups())
    assert plugs == 1, build
    return f"{port}/{warehouse} kW"


def lanes(rows):
    """Stagger builds whose bills are close, so that every build stays visible (offsets encode nothing)."""
    out, used = {}, {0: [], 1: []}
    for r in sorted(rows, key=lambda r: r["bill"]):
        lane = used[r["held"]]
        i = next((i for i, last in enumerate(lane) if r["bill"] - last > 0.75), len(lane))
        if i == len(lane):
            lane.append(r["bill"])
        else:
            lane[i] = r["bill"]
        out[r["build"]] = (0, 0.17, -0.17, 0.32, -0.32)[i % 5]
    return out


def summary_cost_service(data, name):
    """Figure 2 as used in the two-page summaries: absolute sizing bills, one panel per sub-fleet, in the
    wording of the summaries. The data are those of Figure 2.
    """
    builds = data["figure2_builds"]
    cohorts = {r["cohort"]: r for r in data["figure2_cohorts"]}
    text = COST_TEXT[name]
    H = HEIGHT[name]
    p, fig = fs.start(H, chinese=name.endswith("_zh"))
    left = 20.0
    gap, top, ph = 7.0, 8.0, 30.0
    pw = (fs.W - left - 3.0 - 2 * gap) / 3
    for j, c in enumerate(fs.COHORTS):
        rows = [dict(build=r["build"], bill=float(r["sizing_bill_mid_keur"]), held=int(r["held"]), role=r["role"],
                     label=ratings(r["build"]) if r["role"] != "other" else "") for r in builds if r["cohort"] == c]
        info = cohorts[c]
        assert len(rows) == int(info["n_sizing_feasible"]) and sum(r["held"] for r in rows) == int(info["n_held"])
        off = lanes(rows)
        ax = fs.axes_mm(fig, H, left + j * (pw + gap), top, pw, ph)
        for r in sorted(rows, key=lambda r: {"other": 0, "cheapest_both": 1, "selected": 2}[r["role"]]):
            y = r["held"] + off[r["build"]]
            if r["role"] == "other":
                point, = ax.plot(r["bill"], y, "o", ms=3.6, mfc="white", mec=fs.OTHER, mew=0.7, zorder=2)
            elif r["role"] == "selected":
                point, = ax.plot(r["bill"], y, "s", ms=5.2, mfc=fs.SELECTED, mec=fs.INK, mew=0.5, zorder=4)
                ax.annotate(r["label"].replace(" kW", ""), (r["bill"], y), xytext=(-4, 0), textcoords="offset points",
                            ha="right", va="center", fontsize=p.tick, color=fs.SELECTED, fontweight="bold")
            else:
                point, = ax.plot(r["bill"], y, "*", ms=8.5, mfc=fs.CHEAPEST, mec=fs.INK, mew=0.4, zorder=4)
                ax.annotate(r["label"].replace(" kW", ""), (r["bill"], y), xytext=(-5, 0), textcoords="offset points",
                            ha="right", va="center", fontsize=p.tick, color=fs.CHEAPEST, fontweight="bold")
            point.set_gid(r["build"])
        bills = [r["bill"] for r in rows]
        lo, hi = min(bills), max(bills)
        pad = (hi - lo) * 0.08
        ax.set_xlim(lo - pad - (hi - lo) * 0.22, hi + pad)
        ax.set_ylim(-0.55, 1.55)
        ax.set_yticks([0, 1])
        ax.set_yticklabels(text["rows"] if j == 0 else ["", ""])
        ax.tick_params(axis="y", length=0)
        ax.axhspan(0.5, 1.55, color="#F2F2F2", zorder=0, lw=0)
        fs.clean_axes(ax, grid_axis="x")
        ax.spines["left"].set_visible(False)
        fs.letter(fig, ax, H, "abc"[j], text["title"](c), p, dx=-2.0 if j else -15.0)
        fig.text(ax.get_position().x1, ax.get_position().y1 + 2.0 / H,
                 text["held"].format(h=info["n_held"], n=info["n_sizing_feasible"]),
                 fontsize=p.tick, color=fs.MUTED, ha="right", va="bottom")
    fig.text(0.5 + (left - 3.0) / 2 / fs.W, 1 - (top + ph + 7.5) / H, text["x"], ha="center", va="top",
             fontsize=p.tick)
    handles = [Line2D([], [], marker="s", lw=0, ms=5.2, mfc=fs.SELECTED, mec=fs.INK, mew=0.5, label=text["leg"][0]),
               Line2D([], [], marker="*", lw=0, ms=8.5, mfc=fs.CHEAPEST, mec=fs.INK, mew=0.4, label=text["leg"][1]),
               Line2D([], [], marker="o", lw=0, ms=3.6, mfc="white", mec=fs.OTHER, mew=0.7, label=text["leg"][2])]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5 + (left - 3.0) / 2 / fs.W, -0.01), ncol=3,
               frameon=False, fontsize=p.tick, handletextpad=0.4, columnspacing=1.8)
    return fig




def draw(name, data_dir):
    """Draw one figure from the CSV tables in data_dir."""
    if name in SUMMARY_FIGURES:
        return summary_cost_service(figure_data.read(data_dir), name)
    module = importlib.import_module(f"figure{FIGURES.index(name) + 1}_draw")
    module.DATA = data_dir
    return module.draw()


def generate(output, verify=None, summary=False):
    """Write the data tables to output/figure_data and the figures to output."""
    output.mkdir(parents=True, exist_ok=True)
    data_dir = output / "figure_data"
    figure_data.write(data_dir)
    for name in FIGURES + (SUMMARY_FIGURES if summary else ()):
        with plt.rc_context():
            plt.rcdefaults()
            fig = draw(name, data_dir)
            try:
                if verify is not None:
                    verify(name, fig)
                fs.save(fig, output / name)
            finally:
                plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="also rebuild the tables")
    parser.add_argument("--summary", action="store_true",
                        help="also draw the two summary variants of Figure 2 (the Chinese one needs a Chinese font)")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    generate(args.output, summary=args.summary)
    if args.all:
        generate_tables(args.output)
