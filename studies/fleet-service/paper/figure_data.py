"""Derive the data tables behind the paper figures from the published results.

Each figure has a data module in figure_code/. It reads only published files of this study, stops if a number
stated in the figure or in the paper differs from them, and writes its tables as CSV with LF line endings. An
existing table is only rewritten with identical content.
"""
import csv
import importlib
from pathlib import Path
import sys

from make_tables import CASE, HERE

sys.path.insert(0, str(HERE / "figure_code"))

TABLES = ("figure1_calendar", "figure1_cohorts", "figure1_events", "figure1_facts", "figure2_builds",
          "figure2_cohorts", "figure3_envelopes", "figure3_windows", "figure3_segments", "figure4_cells",
          "figure4_panels", "figure5_rows", "figure6_lines", "figure6_cohorts")


def write(output):
    """Write all tables to the directory output."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    for number in range(1, 7):
        module = importlib.import_module(f"figure{number}_data")
        module.OUT = output
        module.main(CASE)
    missing = [name for name in TABLES if not (output / (name + ".csv")).is_file()]
    if missing:
        raise ValueError(f"Missing figure data tables: {missing}")


def read(folder):
    """Return the rows of every table in folder, as read from the CSV files."""
    rows = {}
    for name in TABLES:
        with (Path(folder) / (name + ".csv")).open(encoding="utf-8", newline="") as stream:
            rows[name] = list(csv.DictReader(stream))
    return rows
