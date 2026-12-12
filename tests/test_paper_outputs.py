"""Verify publication tables. Run this file with the plotting interpreter to check the figure artists."""
import csv
import json
from pathlib import Path
import struct
import sys


CASE = Path(__file__).resolve().parents[1] / "studies" / "fleet-service"
PAPER = CASE / "paper"


def load(name):
    return json.loads((CASE / name).read_bytes())


def csv_rows(name):
    with (PAPER / (name + ".csv")).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def interval(row):
    return " to ".join(f"{n:,.2f}" for n in row)


def test_paper_tables_reference_the_published_values():
    results = load("external_test.json")
    cohorts = load("external_designs.json")["cohorts"]
    segments = load("external_segments.json")["segments"]
    overview = csv_rows("table1_cohorts")
    assert [r["Ranks"] for r in overview] == [*cohorts, "16-18"]
    for row in overview:
        label = row["Ranks"]
        record = cohorts[label] if label in cohorts else results["cohorts"][label]
        assert row["Complete days"] == " / ".join(map(str, record["complete_days"]))
        if label in cohorts:
            assert row["Registered days"] == " / ".join(map(str, record["registered_days"]))
            counts = [sum(set(d[p].values()) == {"feasible"} for d in record["designs"].values())
                      for p in ("selection", "evaluation")]
            assert row["Feasible builds"] == " / ".join(map(str, counts))
            assert row["Outcome"] == "Failed"
        else:
            assert row["Outcome"] == "Not evaluable" and row["Feasible builds"] == row["Registered days"] == ""

    failures = csv_rows("table2_failures")
    for row, seg in zip(failures, segments, strict=True):
        assert [row["Ranks"], row["Failed segment"], row["Selected build"], row["Gap (kWh)"]] == [
            seg["cohort"], " to ".join(seg["dates"]), seg["selected"], f"{seg['deficit_kwh']:.3f}"]
        assert row["Bill (EUR/yr)"] == interval(cohorts[seg["cohort"]]["designs"][seg["selected"]]["selection_bill"]["new"])
        assert row["Constraint"] == ("Post-trip reserve" if seg["constraint"] == "single_truck_leg_boundary" else "Terminal energy")

    names = {"rule1": "Rule I", "rule2": "Rule II", "rule3": "Rule III",
             "rule4": "Rule IV", "weekly_union": "Weekly union"}
    expected = {(label, r["basis"].title(), names[r["method"]], r["design"], interval(r["premium"]),
                 {"未守住": "Failed", "守住": "Held"}[r["test"]])
                for label, c in cohorts.items() for r in c["comparisons"] if r["method"] in names}
    rule_rows = csv_rows("table3_rules")
    assert {tuple(r.values()) for r in rule_rows} == expected and len(rule_rows) == len(expected)
    operations = csv_rows("table5_operations")
    policies = load("second_holdout.json")["operating_policies"]
    assert len(operations) == 6
    for row in operations:
        source = policies["official_" + row["Connection"].lower()][row["Policy"].lower().replace(" ", "_")]
        assert row["Bill (EUR/yr)"] == interval(source["annual_cost_eur_2025"])
        assert row["Build"] == source["design"]
        assert row["Caps (kW)"] == " / ".join(map(str, source["caps_kw"]))
        surplus = source.get("terminal_surplus_eur_2025_per_year")
        assert row["Of which surplus (EUR/yr)"] == ("" if surplus is None else f"{surplus:,.2f}")


def test_print_fragments_and_raster_resolution():
    for path in PAPER.glob("table*.csv"):
        with path.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.reader(stream))
        tex = path.with_suffix(".tex").read_text(encoding="utf-8")
        assert all(tag in tex for tag in (r"\toprule", r"\midrule", r"\bottomrule"))
        for row in rows:
            assert " & ".join(cell or "---" for cell in row) + r" \\" in tex
    figures = sorted(PAPER.glob("figure*.png"))
    assert len(figures) == 6
    for path in figures:
        raw = path.read_bytes()
        assert raw[:8] == b"\x89PNG\r\n\x1a\n"
        offset = 8
        while raw[offset + 4:offset + 8] != b"pHYs":
            size, = struct.unpack_from(">I", raw, offset)
            offset += size + 12
            assert offset < len(raw)
        x, y, unit = struct.unpack_from(">IIB", raw, offset + 8)
        assert unit == 1 and x == y and round(x * .0254) == 300
        assert path.with_suffix(".pdf").read_bytes().startswith(b"%PDF-")


def check_figure_artists():
    """Draw every figure from freshly derived data and compare what is drawn with the published JSON."""
    import tempfile

    sys.path.insert(0, str(PAPER))
    import make_figures as figures
    from figure_checks import verify_figure

    with tempfile.TemporaryDirectory() as folder:
        figures.generate(Path(folder), verify=verify_figure)
        assert {p.stem for p in Path(folder).glob("figure*.pdf")} == set(figures.FIGURES)
    figures.plt.close("all")


if __name__ == "__main__":
    test_paper_tables_reference_the_published_values()
    test_print_fragments_and_raster_resolution()
    check_figure_artists()
    print("Six plotted figures and six table pairs match the published JSON.")
