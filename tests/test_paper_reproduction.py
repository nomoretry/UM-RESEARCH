"""Verify the publication entry point against committed bytes and public series."""
import csv
from pathlib import Path
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "studies" / "fleet-service" / "paper"


def run(output, *options):
    return subprocess.run([sys.executable, "-B", str(PAPER / "reproduce.py"), "--output",
                           str(output), *options], cwd=output.parent, check=True, capture_output=True)


def test_table_bytes(tmp_path):
    result = run(tmp_path, "--tables-only")
    assert b"Verified 12 table files and 0 figures." in result.stdout
    files = sorted(tmp_path.iterdir())
    assert len(files) == 12
    for path in files:
        name = (PAPER / path.name).relative_to(ROOT).as_posix()
        assert path.read_bytes() == subprocess.check_output(["git", "cat-file", "blob", "HEAD:" + name], cwd=ROOT)


def need_figure_font():
    """The figure layouts are fitted to Arial; skip the figure tests where no such face is installed."""
    pytest.importorskip("matplotlib")
    sys.path.insert(0, str(PAPER))
    import figure_style

    if figure_style.metric_font() is None:
        pytest.skip("no Arial-width font installed")


def committed(path):
    return subprocess.check_output(["git", "cat-file", "blob", "HEAD:" + path.relative_to(ROOT).as_posix()], cwd=ROOT)


def test_plot_series_and_dimensions(tmp_path):
    need_figure_font()
    result = run(tmp_path)
    assert b"Verified 12 table files and 6 figures." in result.stdout
    for ext in (".pdf", ".png"):
        generated = {p.name for p in tmp_path.glob("*" + ext)}
        assert generated == {p.name for p in PAPER.glob("figure*" + ext)} and len(generated) == 6
    data = sorted((tmp_path / "figure_data").iterdir())
    assert [p.name for p in data] == sorted(p.name for p in (PAPER / "figure_data").iterdir()) and len(data) == 14
    for path in data:
        assert path.read_bytes() == committed(PAPER / "figure_data" / path.name)


def test_figures_follow_the_published_results(tmp_path, monkeypatch):
    """A figure drawn from altered data must fail its own checks or the comparison with the published JSON."""
    need_figure_font()
    import matplotlib.pyplot as plt
    monkeypatch.syspath_prepend(str(PAPER))
    import figure_data
    import make_figures
    from figure_checks import verify_figure

    data = tmp_path / "figure_data"
    figure_data.write(data)
    # figure, table, row, column, wrong value; the last four change a label that also appears in another panel
    changes = [("figure1_design_timeline", "figure1_events", 0, "minutes_after_axis_start", "3.5"),
               ("figure2_cost_service", "figure2_builds", 0, "bill_above_selected_percent", "1.0"),
               ("figure3_reachable_energy", "figure3_envelopes", 0, "upper_kwh", "1.0"),
               ("figure4_segment_ratings", "figure4_cells", 0, "segments", "99"),
               ("figure5_reliability_audit", "figure5_rows", 0, "build_weeks", "100"),
               ("figure6_recourse_cost", "figure6_lines", 0, "diff_at_600_keur", "1.0"),
               ("figure2_cost_service", "figure2_builds", 0, "port_kw", "43"),
               ("figure2_cost_service", "figure2_builds", 0, "warehouse_kw", "23"),
               ("figure6_recourse_cost", "figure6_cohorts", 0, "seven_week_events", "4"),
               ("figure6_recourse_cost", "figure6_cohorts", 2, "seven_week_events", "4")]
    assert {name for name, *_ in changes} == set(make_figures.FIGURES)
    for name in make_figures.FIGURES:
        with plt.rc_context():
            plt.rcdefaults()
            verify_figure(name, make_figures.draw(name, data))
            plt.close("all")
    for case, (name, table, row, column, value) in enumerate(changes):
        altered = tmp_path / f"case{case}"
        altered.mkdir()
        for path in data.iterdir():
            (altered / path.name).write_bytes(path.read_bytes())
        with (altered / (table + ".csv")).open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        assert rows[row][column] != value
        rows[row][column] = value
        with (altered / (table + ".csv")).open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        with plt.rc_context():
            plt.rcdefaults()
            with pytest.raises((ValueError, AssertionError, SystemExit)):
                verify_figure(name, make_figures.draw(name, altered))
            plt.close("all")


def test_summary_figures(tmp_path):
    need_figure_font()
    from matplotlib import font_manager

    installed = {f.name for f in font_manager.fontManager.ttflist}
    if not installed & {"SimSun", "Noto Serif CJK SC", "Noto Sans CJK SC", "Source Han Serif SC", "Microsoft YaHei"}:
        pytest.skip("no Chinese font installed")
    result = run(tmp_path, "--summary")
    assert b"Also drew 2 summary figures." in result.stdout
    assert {p.name for p in tmp_path.glob("summary_figure2_*")} == {p.name for p in PAPER.glob("summary_figure2_*")}


def test_source_register():
    result = subprocess.run([sys.executable, "-B", str(PAPER / "check_sources.py")],
                            cwd=ROOT, capture_output=True, check=True)
    assert b"source entries." in result.stdout


@pytest.mark.parametrize("suffix", [".json", ".md"])
def test_source_mismatch_identifies_row(tmp_path, monkeypatch, suffix):
    monkeypatch.syspath_prepend(str(PAPER))
    from check_sources import verify_sources

    with (PAPER / "sources.csv").open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        fields = reader.fieldnames
        row = next(r for r in reader if r["source"].endswith(suffix))
    row["value"] = "987654321"
    register = tmp_path / "sources.csv"
    with register.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fields)
        writer.writeheader()
        writer.writerow(row)
    with pytest.raises(ValueError, match=r"sources\.csv row 2"):
        verify_sources(register)
