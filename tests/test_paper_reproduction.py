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


def committed(path):
    return subprocess.check_output(["git", "cat-file", "blob", "HEAD:" + path.relative_to(ROOT).as_posix()], cwd=ROOT)


def test_plot_series_and_dimensions(tmp_path):
    pytest.importorskip("matplotlib")
    result = run(tmp_path)
    assert b"Verified 12 table files and 6 figures." in result.stdout
    for ext in (".pdf", ".png"):
        generated = {p.name for p in tmp_path.glob("*" + ext)}
        assert generated == {p.name for p in PAPER.glob("figure*" + ext)} and len(generated) == 6
    data = sorted((tmp_path / "figure_data").iterdir())
    assert [p.name for p in data] == sorted(p.name for p in (PAPER / "figure_data").iterdir()) and len(data) == 12
    for path in data:
        assert path.read_bytes() == committed(PAPER / "figure_data" / path.name)


def test_figures_follow_the_published_results(tmp_path, monkeypatch):
    """A figure drawn from altered data must fail the comparison with the published JSON."""
    plt = pytest.importorskip("matplotlib.pyplot")
    monkeypatch.syspath_prepend(str(PAPER))
    import figure_data
    import make_figures
    from figure_checks import verify_figure

    data = figure_data.write(tmp_path / "figure_data")
    changes = {"figure1_design_timeline": ("figure1_events", "utc", "2026-11-25 09:44:08"),
               "figure2_cost_service": ("figure2_builds", "sizing_bill_mid_keur", "1.0"),
               "figure3_reachable_energy": ("figure3_envelopes", "upper_kwh", "1.0"),
               "figure4_segment_ratings": ("figure4_cells", "segments", "99"),
               "figure5_reliability_audit": ("figure5_rows", "frequency", "0.5"),
               "figure6_recourse_cost": ("figure6_lines", "intercept_eur", "1.0")}
    assert set(changes) == set(make_figures.FIGURES)
    for name, (table, column, value) in changes.items():
        with plt.rc_context():
            plt.rcdefaults()
            verify_figure(name, make_figures.DRAW[name](data, name))
            altered = {**data, table: [{**data[table][0], column: value}, *data[table][1:]]}
            with pytest.raises((ValueError, AssertionError)):
                verify_figure(name, make_figures.DRAW[name](altered, name))
            plt.close("all")


def test_summary_figures(tmp_path):
    pytest.importorskip("matplotlib")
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
