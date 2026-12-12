"""Rebuild the paper figures (and, with --all, the tables): python make_figures.py --all

Each figure is drawn from the CSV tables that figure_data.py derives from the published JSON results.
"""
import argparse
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

import figure_style as fs
import figure_data
from make_tables import HERE, generate as generate_tables

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import MaxNLocator


FIGURES = ("figure1_design_timeline", "figure2_cost_service", "figure3_reachable_energy",
           "figure4_segment_ratings", "figure5_reliability_audit", "figure6_recourse_cost")
SUMMARY_FIGURES = ("summary_figure2_en", "summary_figure2_zh")
HEIGHT = {"figure1_design_timeline": 76.0, "figure2_cost_service": 57.0, "figure3_reachable_energy": 116.0,
          "figure4_segment_ratings": 133.0, "figure5_reliability_audit": 60.0, "figure6_recourse_cost": 64.0,
          "summary_figure2_en": 57.0, "summary_figure2_zh": 57.0}
ROLE = {"Post hoc reference": "earlier holdout · post hoc reference", "Primary": "primary sub-fleet",
        "Secondary": "secondary group"}
BLOCK = "Bitcoin block 977496 confirmed"
RESERVE, TARGET = 30.0, 150.0
REFERENCE = "#8C8C8C"
LEVELS = [0, 20, 30, 40, 50]
FIXED_LS, MENU_LS = (0, (5, 1.6, 1, 1.6)), (0, (1, 1.4))
FMAX = 600.0
DASH = (0, (4, 1.8))
COST_TEXT = {
    "figure2_cost_service": dict(
        rows=("Failed", "Held"), held="Held {h} of {n}",
        x="Annual sizing bill (thousand €, 2025 prices, interval midpoint)",
        leg=("Selected (least-cost in sizing)", "Cheapest build serving both periods", "Other sizing-feasible build"),
        title=fs.trucks),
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


def day(d):
    return f"{d.day} {d.strftime('%b')} {d.year}"


def design_timeline(data, name="figure1_design_timeline"):
    """Study calendar and the freeze-and-open sequence of the external test, both to scale."""
    cal, coh, ev = data["figure1_calendar"], data["figure1_cohorts"], data["figure1_events"]
    H = HEIGHT[name]
    s0 = date.fromisoformat(cal[0]["start"])
    t0 = date.fromisoformat(cal[1]["start"])
    t1 = date.fromisoformat(cal[1]["end"])
    w_s, w_t = int(cal[0]["weeks"]), int(cal[1]["weeks"])
    assert (t0 - s0).days == 7 * w_s and (t1 - t0).days + 1 == 7 * w_t
    fig = fs.start(H)
    left, width = 24.0, 150.0
    # a: calendar, one row per sub-fleet, drawn to scale in weeks
    ax = fs.axes_mm(fig, H, left, 17.0, width, 26.0)
    n = len(coh)
    for i, c in enumerate(coh):
        y = n - 1 - i
        ax.add_patch(Rectangle((0, y - 0.32), w_s, 0.64, facecolor=fs.LIGHT, edgecolor="none"))
        evaluable = int(c["complete_days_test"]) >= int(c["test_day_minimum"])
        ax.add_patch(Rectangle((w_s, y - 0.32), w_t, 0.64, facecolor="white", hatch="////" if evaluable else None,
                               edgecolor="#555555", lw=0.6, ls="-" if evaluable else (0, (3, 1.5))))
        ax.text(0.3, y, ROLE[c["role"]], ha="left", va="center", fontsize=fs.TICK, color=fs.INK)
        if not evaluable:
            ax.text(w_s + w_t / 2, y, f"{c['complete_days_test']} of {c['test_day_minimum']} complete days",
                    ha="center", va="center", fontsize=fs.TICK, color=fs.INK)
        ax.text(-0.4, y, fs.trucks(c["cohort"]), ha="right", va="center", fontsize=fs.TICK)
    assert [c["role"] for c in coh] == ["Post hoc reference", "Primary", "Primary", "Secondary"]
    ax.axvline(w_s, color=fs.INK, lw=0.6, zorder=3)
    ax.set_xlim(0, w_s + w_t)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_xticks([0, w_s, w_s + w_t])
    ax.set_xticklabels([day(s0), day(t0), day(t1)])
    ax.set_xticks(range(w_s + w_t + 1), minor=True)
    ax.tick_params(axis="x", which="minor", length=1.5)
    ax.set_yticks([])
    for side in ("left", "right", "top"):
        ax.spines[side].set_visible(False)
    for x, txt in ((w_s / 2, f"Sizing weeks ({w_s})"), (w_s + w_t / 2, f"Test weeks ({w_t})")):
        ax.text(x, n - 0.35, txt, ha="center", va="bottom", fontsize=fs.TICK, color=fs.INK)
    fs.letter(fig, ax, H, "a", "Shared calendar (weeks, to scale)", dx=-22.0, dy=6.0)
    # b: external test, freeze and open (minutes, to scale)
    bx = fs.axes_mm(fig, H, left, 63.0, width, 6.0)
    t = [datetime.strptime(e["utc"], "%Y-%m-%d %H:%M:%S") for e in ev]
    assert len({x.date() for x in t}) == 1
    base = t[0].replace(minute=30, second=0)
    mins = [(x - base).total_seconds() / 60 for x in t]
    bx.plot([0, 70], [0, 0], color=fs.INK, lw=0.6)
    names = ["Manifest created", BLOCK, "Opening authorised"]
    align = ["right", "left", "right"]
    shift = [1.0, -1.0, 1.0]
    for m, label, a, sh, x in zip(mins, names, align, shift, t):
        bx.plot(m, 0, "o", ms=4.0, color=fs.INK, zorder=3)
        bx.text(m + sh, 0.55, label, ha=a, va="bottom", fontsize=fs.TICK)
        bx.text(m, -0.55, x.strftime("%H:%M:%S"), ha="center", va="top", fontsize=fs.TICK, color=fs.MUTED)
    bx.set_xlim(0, 70)
    bx.set_ylim(-1, 1)
    bx.axis("off")
    fs.letter(fig, bx, H, "b", f"External test (trucks 6–18) · {day(t[0].date())}, UTC", dx=-22.0, dy=6.5)
    handles = [Patch(facecolor=fs.LIGHT, edgecolor="none", label="Sizing weeks"),
               Patch(facecolor="white", edgecolor="#555555", hatch="////", lw=0.6, label="Test weeks"),
               Patch(facecolor="white", edgecolor="#555555", ls=(0, (3, 1.5)), lw=0.6,
                     label="Test weeks, not evaluable (too few complete days)")]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False,
               fontsize=fs.TICK, handlelength=1.8, handletextpad=0.5, columnspacing=1.6)
    return fig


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


def cost_service(data, name="figure2_cost_service"):
    """Sizing-period annual bill and seven-week test outcome of every sizing-feasible rated build.

    The two summary variants use the wording of the two-page summaries; the data are the same.
    """
    builds = data["figure2_builds"]
    cohorts = {r["cohort"]: r for r in data["figure2_cohorts"]}
    text = COST_TEXT[name]
    H = HEIGHT[name]
    fig = fs.start(H, chinese=name.endswith("_zh"))
    left = 17.0 if name == "figure2_cost_service" else 20.0
    gap, top, ph = 7.0, 8.0, 30.0
    pw = (fs.W - left - 3.0 - 2 * gap) / 3
    for j, c in enumerate(fs.COHORTS):
        rows = [dict(build=r["build"], bill=float(r["sizing_bill_mid_keur"]), held=int(r["held"]), role=r["role"],
                     label=fs.ratings(r["build"]) if r["role"] != "other" else "") for r in builds if r["cohort"] == c]
        info = cohorts[c]
        assert len(rows) == int(info["n_sizing_feasible"]) and sum(r["held"] for r in rows) == int(info["n_test_feasible"])
        off = lanes(rows)
        ax = fs.axes_mm(fig, H, left + j * (pw + gap), top, pw, ph)
        for r in sorted(rows, key=lambda r: {"other": 0, "cheapest_both": 1, "selected": 2}[r["role"]]):
            y = r["held"] + off[r["build"]]
            if r["role"] == "other":
                point, = ax.plot(r["bill"], y, "o", ms=3.6, mfc="white", mec=fs.OTHER, mew=0.7, zorder=2)
            elif r["role"] == "selected":
                point, = ax.plot(r["bill"], y, "s", ms=5.2, mfc=fs.SELECTED, mec=fs.INK, mew=0.5, zorder=4)
                ax.annotate(r["label"].replace(" kW", ""), (r["bill"], y), xytext=(-4, 0), textcoords="offset points",
                            ha="right", va="center", fontsize=fs.TICK, color=fs.SELECTED, fontweight="bold")
            else:
                point, = ax.plot(r["bill"], y, "*", ms=8.5, mfc=fs.CHEAPEST, mec=fs.INK, mew=0.4, zorder=4)
                ax.annotate(r["label"].replace(" kW", ""), (r["bill"], y), xytext=(-5, 0), textcoords="offset points",
                            ha="right", va="center", fontsize=fs.TICK, color=fs.CHEAPEST, fontweight="bold")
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
        fs.letter(fig, ax, H, "abc"[j], text["title"](c), dx=-2.0 if j else -15.0)
        fig.text(ax.get_position().x1, ax.get_position().y1 + 2.0 / H,
                 text["held"].format(h=info["n_test_feasible"], n=info["n_sizing_feasible"]),
                 fontsize=fs.TICK, color=fs.MUTED, ha="right", va="bottom")
    fig.text(0.5 + (left - 3.0) / 2 / fs.W, 1 - (top + ph + 7.5) / H, text["x"], ha="center", va="top",
             fontsize=fs.TICK)
    handles = [Line2D([], [], marker="s", lw=0, ms=5.2, mfc=fs.SELECTED, mec=fs.INK, mew=0.5, label=text["leg"][0]),
               Line2D([], [], marker="*", lw=0, ms=8.5, mfc=fs.CHEAPEST, mec=fs.INK, mew=0.4, label=text["leg"][1]),
               Line2D([], [], marker="o", lw=0, ms=3.6, mfc="white", mec=fs.OTHER, mew=0.7, label=text["leg"][2])]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5 + (left - 3.0) / 2 / fs.W, -0.01), ncol=3,
               frameon=False, fontsize=fs.TICK, handletextpad=0.4, columnspacing=1.8)
    return fig


def reachable_energy(data, name="figure3_reachable_energy"):
    """Single-truck exclusive-access upper bound on reachable energy over the four failed test segments."""
    env, win, seg = data["figure3_envelopes"], data["figure3_windows"], data["figure3_segments"]
    H = HEIGHT[name]
    fig = fs.start(H)
    left, gap, top, ph, vgap = 19.0, 11.0, 17.0, 36.0, 17.0
    pw = (fs.W - left - 3.0 - gap) / 2
    for k, s in enumerate(seg):
        i, j = divmod(k, 2)
        ax = fs.axes_mm(fig, H, left + j * (pw + gap), top + i * (ph + vgap), pw, ph)
        sid = s["segment"]
        for w in (w for w in win if w["segment"] == sid):
            a, b = float(w["start_h"]), float(w["end_h"])
            if w["site"] == "port":
                ax.add_patch(Rectangle((a, -47), b - a, 15, facecolor=fs.LIGHT, edgecolor="#555555", lw=0.5))
            else:
                ax.add_patch(Rectangle((a, -28), b - a, 15, facecolor="white", edgecolor="#555555", hatch="//////",
                                       lw=0.5))
        for y in (RESERVE, TARGET):
            ax.axhline(y, color=REFERENCE, lw=0.6, ls=(0, (1, 1.6)), zorder=1)
        for family, kw in (("baseline", dict(color=fs.BASELINE, lw=1.1, ls=fs.LONG_DASH, zorder=2)),
                           ("selected", dict(color=fs.SELECTED, lw=1.3, ls="-", zorder=3))):
            pts = [(float(e["hours"]), float(e["upper_kwh"])) for e in env
                   if e["segment"] == sid and e["family"] == family]
            line, = ax.plot([x for x, _ in pts], [y for _, y in pts], **kw)
            line.set_gid(family)
            if family == "selected":
                x, y = pts[-1]
                target = TARGET if s["binding"] == "terminal" else RESERVE
                assert abs(target - y - float(s["deficit_kwh"])) < 0.01, sid
                cross, = ax.plot(x, y, "x", color=fs.SELECTED, ms=5.5, mew=1.3, zorder=4)
                cross.set_gid("shortfall")
                below = s["binding"] == "terminal"
                ax.annotate(f"−{float(s['deficit_kwh']):.2f} kWh", (x, y), xytext=(4, -8) if below else (-6, -2),
                            textcoords="offset points", ha="right", va="top", fontsize=fs.TICK, color=fs.SELECTED,
                            fontweight="bold")
        end = max(float(s["end_h"]), max(float(e["hours"]) for e in env if e["segment"] == sid))
        ax.set_xlim(0, end * 1.04)
        ax.set_ylim(-50, 320)
        ax.set_yticks([0, 100, 200, 300])
        if j:
            ax.set_yticklabels([])
        fs.clean_axes(ax, grid_axis=None)
        ax.spines["left"].set_bounds(0, 320)
        ax.xaxis.set_major_locator(MaxNLocator(nbins=5, integer=True, steps=[1, 2, 5, 10]))
        if i == 1:
            ax.set_xlabel("Hours since midnight of the first service day")
        d0, _, d1 = s["dates"].partition(" to ")
        dates = f"{d0} to {d1[5:]}" if d1 else d0
        fs.letter(fig, ax, H, "abcd"[k],
                  f"{fs.trucks(s['cohort'])} · {dates} · selected {fs.ratings(s['selected'])}",
                  dx=-11.0 if j == 0 else -8.0)
    fig.text(0.5 / fs.W, 1 - (top + ph + vgap / 2) / H, "Reachable energy, upper bound (kWh)", rotation=90,
             ha="left", va="center", fontsize=fs.TICK)
    handles = [Line2D([], [], color=fs.SELECTED, lw=1.3, label="Selected build"),
               Line2D([], [], marker="x", lw=0, color=fs.SELECTED, ms=5.5, mew=1.3,
                      label="Shortfall at the binding target"),
               Line2D([], [], color=fs.BASELINE, lw=1.1, ls=fs.LONG_DASH, label="50/50 kW baseline"),
               Line2D([], [], color=REFERENCE, lw=0.6, ls=(0, (1, 1.6)), label="30 kWh reserve, 150 kWh end target"),
               Patch(facecolor=fs.LIGHT, edgecolor="#555555", lw=0.5, label="Port window"),
               Patch(facecolor="white", edgecolor="#555555", hatch="//////", lw=0.5, label="Warehouse window")]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False,
               fontsize=fs.TICK, handlelength=1.8, handletextpad=0.4, columnspacing=1.1)
    return fig


def segment_ratings(data, name="figure4_segment_ratings"):
    """Minimum port and warehouse ratings required by each registered segment, sizing against test weeks."""
    by = defaultdict(list)
    for c in data["figure4_cells"]:
        by[(c["cohort"], c["period"])].append(c)
    H = HEIGHT[name]
    fig = fs.start(H)
    left, gap, size = 24.0, 13.0, 44.0
    tops = (21.0, 21.0 + size + 15.0)
    for j, c in enumerate(fs.COHORTS):
        fig.text((left + j * (size + gap) + size / 2) / fs.W, 1 - 13.0 / H, fs.trucks(c), ha="center", va="bottom",
                 fontsize=fs.BODY, fontweight="bold")
    for i, period in enumerate(("sizing", "test")):
        for j, c in enumerate(fs.COHORTS):
            rows = by[(c, period)]
            n = sum(int(r["segments"]) for r in rows)
            ax = fs.axes_mm(fig, H, left + j * (size + gap), tops[i], size, size)
            sp, sw = int(rows[0]["selected_port_kw"]), int(rows[0]["selected_warehouse_kw"])
            for r in rows:
                x, y = LEVELS.index(int(r["port_kw"])), LEVELS.index(int(r["warehouse_kw"]))
                over = r["exceeds_selected"] == "1"
                assert over == (int(r["port_kw"]) > sp or int(r["warehouse_kw"]) > sw)
                ax.add_patch(Rectangle((x - 0.45, y - 0.45), 0.9, 0.9, facecolor=fs.SELECTED if over else fs.LIGHT,
                                       hatch="////" if over else None, edgecolor="white" if over else "none",
                                       lw=0, zorder=2))
                ax.text(x, y, r["segments"], ha="center", va="center", fontsize=fs.TICK, fontweight="bold",
                        color="white" if over else fs.INK, zorder=4,
                        bbox=dict(boxstyle="square,pad=0.12", fc=fs.SELECTED, ec="none") if over else None)
            xs, ys = LEVELS.index(sp), LEVELS.index(sw)
            ax.add_patch(Rectangle((-0.5, -0.5), xs + 1.0, ys + 1.0, fill=False, edgecolor=fs.SELECTED, lw=1.0,
                                   ls=(0, (3, 1.6)), zorder=3))
            ax.set_xlim(-0.5, len(LEVELS) - 0.5)
            ax.set_ylim(-0.5, len(LEVELS) - 0.5)
            ax.set_xticks(range(len(LEVELS)))
            ax.set_yticks(range(len(LEVELS)))
            ax.set_xticklabels(LEVELS)
            ax.set_yticklabels(LEVELS if j == 0 else [])
            ax.set_aspect("equal")
            fs.clean_axes(ax, grid_axis=None)
            if i == 1:
                ax.set_xlabel("Port rating needed (kW levels)")
            if j == 0:
                ax.set_ylabel("Warehouse rating\nneeded (kW levels)")
            label = "Sizing weeks" if period == "sizing" else "Test weeks"
            fs.letter(fig, ax, H, "abcdef"[3 * i + j], f"{label}, {n} segments", dx=-6.0)
    handles = [Patch(facecolor=fs.LIGHT, edgecolor="none", label="Within the selected build's ratings"),
               Patch(facecolor=fs.SELECTED, edgecolor="white", hatch="////",
                     label="Above the selected build at one site"),
               Line2D([], [], color=fs.SELECTED, lw=1.0, ls=(0, (3, 1.6)), label="Selected build's ratings (outline)")]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False,
               fontsize=fs.TICK, handlelength=1.6, handletextpad=0.5, columnspacing=1.6)
    return fig


def reliability_audit(data, name="figure5_reliability_audit"):
    """Observed subsequent build-week failure frequency against two 95% zero-failure bounds."""
    rows = data["figure5_rows"]
    H = HEIGHT[name]
    fig = fs.start(H)
    left, gap, top, ph = 17.0, 8.0, 12.0, 34.0
    pw = (fs.W - left - 3.0 - 2 * gap) / 3
    over = []
    for j, c in enumerate(fs.COHORTS):
        r = sorted((x for x in rows if x["cohort"] == c), key=lambda x: int(x["k"]))
        assert len(r) == 7
        k = [int(x["k"]) for x in r]
        freq = [100 * float(x["frequency"]) for x in r]
        fixed = [100 * float(x["fixed_bound"]) for x in r]
        menu = [100 * float(x["menu_bound"]) for x in r]
        ax = fs.axes_mm(fig, H, left + j * (pw + gap), top, pw, ph)
        for series, kw in ((menu, dict(color=fs.BASELINE, lw=1.0, ls=MENU_LS, zorder=2, gid="menu")),
                           (fixed, dict(color=fs.BASELINE, lw=1.0, ls=FIXED_LS, zorder=2, gid="fixed")),
                           (freq, dict(color=fs.INK, lw=0.8, marker="o", ms=3.4, zorder=3, clip_on=False,
                                       gid="observed"))):
            gid = kw.pop("gid")
            line, = ax.plot(k, series, **kw)
            line.set_gid(gid)
        for x, fr, fb, menu_b in zip(r, freq, fixed, menu):
            assert fr <= menu_b
            if fr > fb:
                over.append((c, int(x["k"])))
                ax.plot(int(x["k"]), fr, "o", ms=8.5, mfc="none", mec=fs.INK, mew=0.8, zorder=4)
                ax.annotate(f"{x['failed_build_weeks']}/{x['build_weeks']} = {fr:.2f}%\nfixed-build bound {fb:.2f}%",
                            (int(x["k"]), fr), xytext=(16.6, 60), textcoords="data", ha="right", va="bottom",
                            fontsize=fs.TICK,
                            arrowprops=dict(arrowstyle="-", lw=0.5, color=fs.INK, shrinkA=1, shrinkB=4))
        ax.set_xlim(3, 17)
        ax.set_xticks([4, 8, 12, 16])
        ax.set_ylim(-2, 85)
        ax.spines["left"].set_bounds(0, 85)
        ax.set_yticks([0, 20, 40, 60, 80])
        if j:
            ax.set_yticklabels([])
        else:
            ax.set_ylabel("Failed build-weeks (%)")
        ax.set_xlabel("Initial window k (weeks)")
        fs.clean_axes(ax, grid_axis="y")
        fs.letter(fig, ax, H, "abc"[j], fs.trucks(c), dx=-12.0 if j == 0 else -5.0)
    assert over == [("1-5", 16)], over
    handles = [Line2D([], [], color=fs.INK, lw=0.8, marker="o", ms=3.4, label="Observed frequency"),
               Line2D([], [], color=fs.BASELINE, lw=1.0, ls=FIXED_LS, label="Fixed-build 95% bound"),
               Line2D([], [], color=fs.BASELINE, lw=1.0, ls=MENU_LS, label="35-build 95% bound")]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False,
               fontsize=fs.TICK, handlelength=2.4, handletextpad=0.5, columnspacing=2.0)
    return fig


def recourse_cost(data, name="figure6_recourse_cost"):
    """Annual cost of each build plus annualised public top-ups against the per-event charge, p = 0.60."""
    lines = data["figure6_lines"]
    be = {r["cohort"]: r for r in data["figure6_breakeven"]}
    H = HEIGHT[name]
    fig = fs.start(H)
    left, gap, top, ph = 17.0, 9.0, 16.0, 34.0
    pw = (fs.W - left - 3.0 - 2 * gap) / 3
    for j, c in enumerate(fs.COHORTS):
        ls = [x for x in lines if x["cohort"] == c]
        ax = fs.axes_mm(fig, H, left + j * (pw + gap), top, pw, ph)
        ys = []
        for x in sorted(ls, key=lambda x: {"other": 0, "cheapest_both": 1, "selected": 2}[x["role"]]):
            a, b = float(x["intercept_eur"]) / 1000, float(x["slope_eur_per_eur"]) / 1000
            y0, y1 = a, a + b * FMAX
            ys += [y0, y1]
            if x["role"] == "other":
                line, = ax.plot([0, FMAX], [y0, y1], color=fs.OTHER, lw=0.6, zorder=2)
            elif x["role"] == "selected":
                line, = ax.plot([0, FMAX], [y0, y1], color=fs.SELECTED, lw=1.5, zorder=4)
                sel = x
            else:
                assert b == 0
                line, = ax.plot([0, FMAX], [y0, y1], color=fs.CHEAPEST, lw=1.5, ls=DASH, zorder=3)
                both = x
            line.set_gid(x["build"])
        fstar = float(be[c]["f_star_mid"])
        ystar = float(be[c]["cost_at_f_star_keur"])
        assert float(be[c]["f_star_low"]) - 0.05 <= fstar <= float(be[c]["f_star_high"]) + 0.05
        point, = ax.plot(fstar, ystar, "o", color=fs.INK, ms=4.0, zorder=5)
        point.set_gid("breakeven")
        lo, hi = min(ys), max(ys)
        pad = (hi - lo) * 0.06
        ax.annotate(f"f* ≈ €{round(float(be[c]['f_star_low']))} per event", (fstar, ystar),
                    xytext=(FMAX * 0.98, lo - (hi - lo) * 0.19), textcoords="data", ha="right", va="bottom",
                    fontsize=fs.TICK, arrowprops=dict(arrowstyle="-", lw=0.5, color=fs.INK, shrinkA=1, shrinkB=3))
        ax.set_ylim(lo - (hi - lo) * 0.22, hi + pad)
        ax.set_xlim(0, FMAX)
        ax.set_xticks([0, 200, 400, 600])
        ax.set_xlabel("Per-event charge (€)")
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
        fs.clean_axes(ax, grid_axis="y")
        fs.letter(fig, ax, H, "abc"[j],
                  f"{fs.trucks(c)} · {fs.ratings(sel['build'])} vs {fs.ratings(both['build'])}",
                  dx=-10.0 if j == 0 else -7.0)
    fig.text(2.0 / fs.W, 1 - (top + ph / 2) / H, "Annual cost (thousand €, 2025 prices)", rotation=90,
             ha="left", va="center", fontsize=fs.TICK)
    handles = [Line2D([], [], color=fs.SELECTED, lw=1.5, label="Selected build + public top-ups"),
               Line2D([], [], color=fs.CHEAPEST, lw=1.5, ls=DASH, label="Cheapest build serving both periods"),
               Line2D([], [], color=fs.OTHER, lw=0.6, label="Other builds cheaper in sizing"),
               Line2D([], [], marker="o", lw=0, color=fs.INK, ms=4.0, label="Break-even charge f*")]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False,
               fontsize=fs.TICK, handlelength=2.0, handletextpad=0.5, columnspacing=1.4)
    return fig


DRAW = {"figure1_design_timeline": design_timeline, "figure2_cost_service": cost_service,
        "figure3_reachable_energy": reachable_energy, "figure4_segment_ratings": segment_ratings,
        "figure5_reliability_audit": reliability_audit, "figure6_recourse_cost": recourse_cost,
        "summary_figure2_en": cost_service, "summary_figure2_zh": cost_service}


def generate(output, verify=None, summary=False):
    """Write the data tables to output/figure_data and the figures to output."""
    output.mkdir(parents=True, exist_ok=True)
    data = figure_data.write(output / "figure_data", replace=output.resolve() == HERE)
    for name in FIGURES + (SUMMARY_FIGURES if summary else ()):
        with plt.rc_context():
            plt.rcdefaults()
            fig = DRAW[name](data, name)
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
