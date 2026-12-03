"""Reproduce the published tables and figures in a separate directory."""
import argparse
from pathlib import Path
import re
import struct
import subprocess
import tempfile

import make_tables


PAPER = Path(__file__).resolve().parent
ROOT = PAPER.parents[2]
TABLES = ("table1_cohorts", "table2_failures", "table3_rules", "table4_specifications", "table5_operations")
FIGURES = ("figure1_timeline", "figure2_cost_service", "figure3_feasible", "figure4_energy",
           "figure5_ratings", "figure6_specifications")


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


def reproduce(output, tables_only=False):
    output = output.resolve()
    if output == PAPER:
        raise ValueError("Choose an output directory separate from the published tables and figures")
    tables = [name + ext for name in TABLES for ext in (".csv", ".tex")]
    figures = [] if tables_only else [name + ext for name in FIGURES for ext in (".pdf", ".png")]
    # Refuse existing outputs, including links to files elsewhere.
    for name in tables + figures:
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

        make_figures.generate(output, verify=verify_figure)
        for name in figures:
            path = output / name
            if page_size(path.read_bytes(), path.suffix) != page_size(committed(name), path.suffix):
                raise ValueError(f"{name}: dimensions differ from the committed figure")
    return f"Verified {len(tables)} table files and {len(figures) // 2} figures."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="directory for new files (default: new temporary directory)")
    parser.add_argument("--tables-only", action="store_true", help="verify CSV and TeX without plotting dependencies")
    args = parser.parse_args()
    output = args.output if args.output is not None else Path(tempfile.mkdtemp(prefix="paper-"))
    print(reproduce(output, args.tables_only))
    print(output.resolve())


if __name__ == "__main__":
    main()
