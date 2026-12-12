"""Shared page size, type sizes, line weights and colour code of the paper figures.

Every figure is drawn at its placed width of 190 mm with axes positioned in millimetres, so the point sizes
set here are the sizes on the page. One colour code is used throughout: the selected least-cost build, the
cheapest build serving both periods, other sizing-feasible builds and the 50/50 kW baseline that defines the
registered duties.
"""
from types import SimpleNamespace

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.text import Text  # noqa: E402

MM = 1 / 25.4
W = 190.0                          # placed width of every figure, mm
SIZES = SimpleNamespace(body=9.0, tick=8.5, letter=10.5)   # points: annotations; ticks, labels, legend; panel letters
TYPE_RANGE = (5.0, 12.0)           # every text object must fall inside this range, in points

SELECTED = "#D55E00"               # selected least-cost build (square / solid line)
CHEAPEST = "#08519C"               # cheapest build serving both periods (star / dashed line)
OTHER = "#A8A8A8"                  # other sizing-feasible builds (open circle / thin line)
BASELINE = "#4D4D4D"               # 50/50 kW baseline that defines registered duties (long dash)
INK = "#1A1A1A"
MUTED = "#6E6E6E"
LIGHT = "#D9D9D9"                  # sizing period / neutral cells
LONG_DASH = (0, (6, 2.2))
COHORTS = ("1-5", "6-10", "11-15")
LATIN = ["Arial", "Liberation Sans", "Arimo", "Helvetica", "DejaVu Sans"]
METRIC = LATIN[:4]                 # Arial and faces with the same widths; the layouts are fitted to them
CJK = ["SimSun", "Noto Serif CJK SC", "Noto Sans CJK SC", "Source Han Serif SC", "Microsoft YaHei"]

FONTS = {
    "font.family": "sans-serif", "font.sans-serif": LATIN, "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": SIZES.body, "axes.labelsize": SIZES.tick, "axes.titlesize": SIZES.tick,
    "xtick.labelsize": SIZES.tick, "ytick.labelsize": SIZES.tick, "legend.fontsize": SIZES.tick,
    "figure.titlesize": SIZES.letter,
    "mathtext.fontset": "custom", "mathtext.rm": "Arial", "mathtext.it": "Arial:italic",
    "mathtext.bf": "Arial:bold", "mathtext.default": "regular", "axes.unicode_minus": False,
}
LINES = {
    "axes.linewidth": 0.6, "lines.linewidth": 1.0, "lines.markersize": 3.0, "patch.linewidth": 0.4,
    "hatch.linewidth": 0.5,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.minor.width": 0.4, "ytick.minor.width": 0.4,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.minor.size": 1.5, "ytick.minor.size": 1.5,
    "xtick.direction": "out", "ytick.direction": "out",
    "axes.grid": False, "grid.linestyle": "--", "grid.linewidth": 0.4, "grid.alpha": 0.3,
    "legend.frameon": False, "legend.handlelength": 1.6, "legend.handletextpad": 0.6,
    "legend.columnspacing": 2.0,
    "axes.prop_cycle": matplotlib.cycler(color=["#E64B35", "#4DBBD5", "#00A087", "#3C5488", "#F39B7F", "#8491B4"]),
}
OUTPUT = {
    "figure.dpi": 300, "savefig.dpi": 300, "savefig.bbox": "standard", "savefig.pad_inches": 0.02,
    "savefig.transparent": False, "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
}


def trucks(label):
    return "Trucks " + label.replace("-", "\u2013")


def use_chinese():
    """Add a Chinese face after the Latin one; stop with a clear message when none is installed."""
    installed = {f.name for f in font_manager.fontManager.ttflist}
    face = next((name for name in CJK if name in installed), None)
    if face is None:
        raise SystemExit("The Chinese summary figure needs one of these fonts: " + ", ".join(CJK))
    plt.rcParams["font.family"] = [metric_font(), face]


def metric_font():
    """Name of the first installed face with Arial's widths, or None."""
    installed = {f.name for f in font_manager.fontManager.ttflist}
    return next((name for name in METRIC if name in installed), None)


def start(height_mm, chinese=False):
    """Apply the settings and return the type sizes and a 190 mm wide figure of the given height."""
    if metric_font() is None:
        raise SystemExit("The paper figures are laid out for Arial. Install Arial or a face with the same widths ("
                         + ", ".join(METRIC[1:]) + "), or check the tables alone with --tables-only.")
    for group in (FONTS, LINES, OUTPUT):
        plt.rcParams.update(group)
    if chinese:
        use_chinese()
    return SIZES, plt.figure(figsize=(W * 1.0 * MM, height_mm * 1.0 * MM))


def axes_mm(fig, height_mm, left, top, width, height):
    return fig.add_axes([left / W, 1 - (top + height) / height_mm, width / W, height / height_mm])


def letter(fig, ax, height_mm, char, text, p=SIZES, dx=-9.0, dy=2.0):
    """Bold lowercase letter at the axes' top-left, with the panel title beside it."""
    x0 = ax.get_position().x0
    y1 = ax.get_position().y1
    fig.text(x0 + dx / W, y1 + dy / height_mm, char, fontsize=p.letter, fontweight="bold", va="bottom", ha="left")
    if text:
        fig.text(x0 + (dx + 4.0) / W, y1 + dy / height_mm, text, fontsize=p.tick, va="bottom", ha="left")


def clean_axes(ax, grid_axis="y"):
    """Hide the top and right spines; draw a light grid along one axis if asked."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    if grid_axis:
        ax.grid(axis=grid_axis, linestyle="--", linewidth=0.4, alpha=0.3, zorder=0)
        if grid_axis == "y":
            ax.xaxis.grid(False)
        elif grid_axis == "x":
            ax.yaxis.grid(False)
    ax.set_axisbelow(True)
    return ax


def check_type(fig):
    sizes = {round(t.get_fontsize(), 2) for t in fig.findobj(Text) if t.get_text().strip()}
    outside = sorted(s for s in sizes if not TYPE_RANGE[0] <= s <= TYPE_RANGE[1])
    if outside:
        raise ValueError(f"Type sizes outside {TYPE_RANGE} pt: {outside}")


def save(fig, stem):
    """Write PDF and 300 dpi PNG without creation times or software names."""
    check_type(fig)
    for i, ax in enumerate(fig.axes):
        ax.xaxis.set_gid(f"x_axis_{i}")
        ax.yaxis.set_gid(f"y_axis_{i}")
    fig.savefig(stem.with_suffix(".pdf"), dpi=300,
                metadata={"Creator": None, "Producer": None, "CreationDate": None})
    fig.savefig(stem.with_suffix(".png"), dpi=300, metadata={"Software": None})
