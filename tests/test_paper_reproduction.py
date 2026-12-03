"""Verify the publication entry point against committed bytes and public series."""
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
    assert b"Verified 10 table files and 0 figures." in result.stdout
    files = sorted(tmp_path.iterdir())
    assert len(files) == 10
    for path in files:
        name = (PAPER / path.name).relative_to(ROOT).as_posix()
        assert path.read_bytes() == subprocess.check_output(["git", "cat-file", "blob", "HEAD:" + name], cwd=ROOT)


def test_plot_series_and_dimensions(tmp_path):
    pytest.importorskip("matplotlib")
    result = run(tmp_path)
    assert b"Verified 10 table files and 6 figures." in result.stdout
    for ext in (".pdf", ".png"):
        generated = {p.name for p in tmp_path.glob("*" + ext)}
        assert generated == {p.name for p in PAPER.glob("figure*" + ext)} and len(generated) == 6
