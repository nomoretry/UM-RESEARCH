"""Reproduce the published tables, figure data and figures in a separate directory."""
import argparse
from pathlib import Path
import re
import struct
import subprocess
import tempfile

import make_tables


PAPER = Path(__file__).resolve().parent
ROOT = PAPER.parents[2]
TABLES = ("table1_cohorts", "table2_failures", "table3_rules", "table4_specifications",
          "table5_operations", "table6_connector_relaxation")
FIGURES = ("figure1_design_timeline", "figure2_cost_service", "figure3_reachable_energy",
           "figure4_segment_ratings", "figure5_reliability_audit", "figure6_recourse_cost")
SUMMARY_FIGURES = ("summary_figure2_en", "summary_figure2_zh")
FIGURE_DATA = ("figure1_calendar", "figure1_cohorts", "figure1_events", "figure1_facts", "figure2_builds",
               "figure2_cohorts", "figure3_envelopes", "figure3_windows", "figure3_segments", "figure4_cells",
               "figure4_panels", "figure5_rows", "figure6_lines", "figure6_cohorts")


def committed(filename):
    path = (PAPER / filename).relative_to(ROOT).as_posix()
    return subprocess.check_output(["git", "cat-file", "blob", "HEAD:" + path], cwd=ROOT)


def page_size(data, suffix):
    if suffix == ".png" and data.startswith(b"\x89PNG\r\n\x1a\n") and data[12:16] == b"IHDR":
        return struct.unpack_from(">II", data, 16)
    if suffix == ".pdf" and data.startswith(b"%PDF-"):
        boxes = re.findall(rb"/MediaBox\s*\[([-\d.\s]+)\]", data)
        if len(boxes) == 1:
            return tuple(map(float, boxes[0].split()))
    raise ValueError(f"Cannot read {suffix} dimensions")


def reproduce(output, tables_only=False, summary=False):
    output = output.resolve()
    if output == PAPER:
        raise ValueError("Choose an output directory separate from the published tables and figures")
    tables = [name + ext for name in TABLES for ext in (".csv", ".tex")]
    drawn = () if tables_only else FIGURES + (SUMMARY_FIGURES if summary else ())
    figures = [name + ext for name in drawn for ext in (".pdf", ".png")]
    data = [] if tables_only else [f"figure_data/{name}.csv" for name in FIGURE_DATA]
    # Refuse existing outputs, including links to files elsewhere.
    for name in tables + figures + data:
        path = output / name
        if path.exists() or path.is_symlink():
            raise FileExistsError(path)
    make_tables.generate(output)
    for name in tables:
        if (output / name).read_bytes() != committed(name):
            raise ValueError(f"{name}: bytes differ from the committed table")
    if figures:
        import make_figures
        from figure_checks import verify_figure

        make_figures.generate(output, verify=verify_figure, summary=summary)
        for name in data:
            if (output / name).read_bytes() != committed(name):
                raise ValueError(f"{name}: bytes differ from the committed figure data")
        for name in figures:
            path = output / name
            if page_size(path.read_bytes(), path.suffix) != page_size(committed(name), path.suffix):
                raise ValueError(f"{name}: dimensions differ from the committed figure")
    message = f"Verified {len(tables)} table files and {len(FIGURES) if figures else 0} figures."
    if summary and figures:
        message += f" Also drew {len(SUMMARY_FIGURES)} summary figures."
    return message


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="directory for new files (default: new temporary directory)")
    parser.add_argument("--tables-only", action="store_true", help="verify CSV and TeX without plotting dependencies")
    parser.add_argument("--summary", action="store_true",
                        help="also draw the two summary variants of Figure 2 (the Chinese one needs a Chinese font)")
    args = parser.parse_args()
    output = args.output if args.output is not None else Path(tempfile.mkdtemp(prefix="paper-"))
    print(reproduce(output, args.tables_only, args.summary))
    print(output.resolve())


if __name__ == "__main__":
    main()
