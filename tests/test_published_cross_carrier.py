"""Check the bilingual publication against the registered wording and sealed results."""

import hashlib
import json
import os
from pathlib import Path
import re

import pytest

from um_charging.m13_reporting import DISCLOSURE


CASE = Path(__file__).resolve().parents[1] / "studies" / "fleet-service"
NUMBERS = re.compile(r"[0-9]+(?:[.,][0-9]+)*")


def read(path):
    return json.loads(path.read_bytes())


@pytest.fixture(scope="module")
def data():
    return read(CASE / "cross_carrier_test.json")


@pytest.fixture(scope="module")
def sections():
    return (CASE / "cross_carrier_test.md").read_text(encoding="utf-8").split("\n---\n")


@pytest.fixture(scope="module")
def archive():
    location = os.environ.get("UM_CROSS_CARRIER_SEALED_ARCHIVE")
    if not location or not Path(location).exists():
        pytest.skip("Requires the offline cross-carrier archive")
    return Path(location)


def number_tokens(value):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from NUMBERS.findall(key)
            yield from number_tokens(child)
    elif isinstance(value, list):
        for item in value:
            yield from number_tokens(item)
    elif isinstance(value, str):
        yield from NUMBERS.findall(value)
    elif type(value) in (float, int):
        for representation in (str(value), f"{value:.2f}", f"{value:.3f}"):
            yield from NUMBERS.findall(representation)


def test_bilingual_numbers_and_disclosure(data, sections):
    zh, en = sections
    tokens = NUMBERS.findall(zh)
    assert tokens == NUMBERS.findall(en)
    assert set(tokens) <= set(number_tokens(data))
    assert data["disclosure"] == list(DISCLOSURE)
    for line in (*DISCLOSURE, *data["primary_statements"]):
        assert line in zh.splitlines()


def test_report_tables_by_carrier_and_group(data, sections):
    for english, section in enumerate(sections):
        rows = [line[2:-2].split(" | ") for line in section.splitlines()
                if line.startswith("| ") and line.endswith(" |")]
        yes, no = ("yes", "no") if english else ("是", "否")
        for carrier, summary in data["carriers"].items():
            counts = summary["counts"]
            carrier_rows = [r for r in rows if len(r) == 12 and r[0] == carrier]
            row, = carrier_rows
            assert row[1:4] == [str(summary["vehicles"]), str(summary["full_groups"]),
                                ", ".join(summary["partial"]) or "—"]
            fields = ("gate_pass", "undetermined", "constructed", "unevaluable", "informative", "failed")
            assert row[4:10] == [str(counts[k]) for k in fields]
            assert row[10] == (yes if counts["exposed"] else no)
            verdicts = {"守住": "maintained service", "不可评": "unevaluable"}
            exclusions = {None: ("—", "—"),
                          "carrier_calendar": ("全家默认日历无完整车日", "No complete day on carrier calendar"),
                          "selection_complete": ("选型期完整车日", "Complete selection days")}
            for group, item in data["groups"][carrier].items():
                verdict = item["verdict"]
                assert [carrier, group, str(item["selection"]), str(item["evaluation"]),
                        yes if set(item["sites"]) == {"PORT", "WAREHOUSE"} else no,
                        exclusions[item["first_exclusion"]][english],
                        verdicts[verdict] if english else verdict] in rows


def test_sealed_counts_and_wording(data, sections, archive):
    joint = read(archive / "primary_seals/counts.json")
    final = read(archive / "summary/result.json")
    assert data["primary"] == joint["primary"] == final["primary"]
    assert data["exposure"] == joint["exposure"] == final["exposure"] == read(archive / "exposure/decision.json")
    assert data["method_counts"] == final["methods"]
    assert list(data["carriers"]) == [str(c) for c in read(archive / "carrier_order/order.json")]
    assert data["external_vehicle_total"] == sum(c["vehicles"] for c in data["carriers"].values())
    assert data["public_fleet_source"]["vehicles"] == read(archive / "exposure/source.json")["public_vehicle_count"]
    registered = (archive / "primary_seals/REPORT_zh.md").read_text(encoding="utf-8").splitlines()
    assert data["primary_statements"] == [s for s in registered if s.startswith(
        ("有信息且明确", "有信息可判", "承运人 ", "已接触承运人的结果")) and s != DISCLOSURE[-1]]
    summary = (archive / "summary/REPORT_zh.md").read_text(encoding="utf-8").splitlines()
    expected = [s for s in summary if "，p=0.40，" in s or "中，E2 有" in s]
    assert [s for s in sections[0].splitlines() if "，p=0.40，" in s or "中，E2 有" in s] == expected


def test_sealed_group_gates(data, archive):
    parents = read(archive / "primary_seals/primary.json")
    joint = read(archive / "primary_seals/counts.json")["by_carrier"]
    final = read(archive / "summary/result.json")["by_carrier"]
    for carrier, summary in data["carriers"].items():
        root = archive / f"carrier-{carrier}"
        initial = read(root / "1/counts.json")
        assert summary["counts"] == final[carrier]
        # Partial groups with the default calendar were sealed after the joint primary endpoint.
        for key in joint[carrier].keys() - {"partial_groups"}:
            assert summary["counts"][key] == joint[carrier][key]
        assert summary["vehicles"] == initial["vehicle_count"]
        full, remainder = divmod(initial["vehicle_count"], data["protocol"]["group_size"])
        assert summary["full_groups"] == full
        assert summary["partial"] == ([f"{full * 5 + 1}-{initial['vehicle_count']}"] if remainder else [])
        groups = data["groups"][carrier]
        assert groups.keys() == initial["groups"].keys()
        for name, item in groups.items():
            origin = initial["groups"][name]
            assert all(item[key] == origin[key] for key in ("selection", "evaluation", "passed", "sites"))
            assert item["full"] == (name not in summary["partial"])
            if initial["different_calendar"]:
                assert not any(initial["complete_by_week"].values())
                assert not initial["prices_available"]
                assert (item["first_exclusion"], item["verdict"]) == ("carrier_calendar", "不可评")
                continue
            group = root / name
            decision = read(group / "3/primary.json")
            counts = read(group / "3/counts_for_report.json")
            assert item["verdict"] == decision["verdict"] == counts["verdict"]
            assert item["full"] == counts["full"]
            if counts["full"]:
                digest = hashlib.sha256((group / "3/manifest.json").read_bytes()).hexdigest()
                assert digest == parents[f"{carrier}/{name}"]
            selection = read(group / "2/selection.json")
            ordered_gates = [(origin["selection"] >= 68, "selection_complete"),
                             (origin["evaluation"] >= 28, "evaluation_complete"),
                             (set(origin["sites"]) == {"PORT", "WAREHOUSE"}, "sites"),
                             (selection["registration_gate"] == "passed", "selection_registration"),
                             (decision.get("registration_gate") == "passed", "evaluation_registration")]
            assert item["first_exclusion"] == next((reason for passed, reason in ordered_gates if not passed), None)


def test_exposed_group_detail(data, archive):
    assert set(data["exposed_full_groups"]) == {str(c) for c in data["exposure"]["exposed"]}
    for carrier, groups in data["exposed_full_groups"].items():
        assert groups.keys() == {name for name, row in data["groups"][carrier].items()
                                 if row["full"] and row["first_exclusion"] is None}
        for group, detail in groups.items():
            root = archive / f"carrier-{carrier}" / group
            selection = read(root / "2/selection.json")
            primary = read(root / "3/primary.json")
            secondary = read(root / "4c/result.json")
            for key, origin in (("selection_registered", selection), ("evaluation_registered", primary)):
                assert detail[key] == sum(map(len, origin["reference"].values()))
            assert detail["minimum_new"] == {d: selection["bills"][d]["new"] for d in selection["choices"]["new"]}
            assert detail["verdict"] == primary["verdict"]
            assert detail["rank"] == secondary["rank_among_sizing_designs"]
            assert detail["secondary"] == secondary["secondary"]
            assert detail["selection_feasible"] == len(secondary["secondary"]["selection_feasible"])
            expected = {}
            for stage in ("4a", "4b"):
                result = read(root / stage / "result.json")
                for method, row in result["by_method"].items():
                    physical = result["by_design"][row["choice"]["design"]]
                    expected[method] = dict(row, events=physical["events"], battery_kwh=physical["battery_kwh"])
            assert detail["methods"] == expected


def test_run_inventory(data, archive):
    assert data["resource_record"] == read(archive / "resources/workers.json")
    launches = list((archive / "launches").glob("*.json"))
    assert data["timeline"]["started"] == read(launches[0])["started"]
    starts = {p.parents[1] / p.stem for p in archive.glob("carrier-*/*/evidence/starts/*.json")}
    certificates = {p.parents[1] / p.name.removesuffix(".json.gz")
                    for p in archive.glob("carrier-*/*/evidence/certificates/*.json.gz")}
    assert certificates <= starts
    assert data["run"] == dict(requests=len(starts), certificates=len(certificates),
                               interrupted=len(starts - certificates), program_errors=len(list(archive.rglob("error.json"))),
                               launches=len(launches))
