import json
from pathlib import Path
import re


STUDY = Path(__file__).resolve().parents[1] / "studies" / "fleet-service"
NUMBER = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)?")


def test_report_numbers_and_results_match_both_languages():
    data = json.loads((STUDY / "connector_relaxation.json").read_bytes())
    zh, en = (STUDY / "connector_relaxation.md").read_text(encoding="utf-8").split("\n---\n")
    assert NUMBER.findall(zh) == NUMBER.findall(en)
    for text, terms in ((zh, ("探索性", "已全部开封", "不是预登记检验")),
                        (en, ("exploratory", "already been opened", "not a preregistered test"))):
        opening = text.strip().split("\n\n")[1]
        assert all(term in opening for term in terms)

    def amount(interval, precision, suffix=""):
        lo, hi = [f"{v:,.{precision}f}{suffix}" for v in interval]
        return lo if lo == hi else f"{lo}–{hi}"

    unmatched = set(NUMBER.findall(zh))
    for key in ("carrier", "menu_size", "release_minutes", "selection_start", "selection_weeks",
                "evaluation_weeks", "registration_kw", "price_year", "annual_weeks", "excluded_vehicle_ranks"):
        unmatched.difference_update(NUMBER.findall(str(data[key])))
    unmatched.discard(f"{data['tolerance_eur']:.8f}")
    for ranks, result in data["cohorts"].items():
        designs = result["designs"]
        assert len(designs) == data["menu_size"]
        assert result["added"] == []
        assert all(d["exact"] == d["relaxed"] for d in designs)
        assert result["same"] and result["relaxed_choices"] == result["exact_choices"]
        choice, = result["exact_choices"]
        service, = result["exact_service_of_selections"]
        assert service == dict(**choice, selection="feasible", evaluation="未守住")
        n = sum(d["exact"] == "feasible" for d in designs)
        assert n == result["exact_feasible"] == result["relaxed_feasible"]
        ranks = ranks.replace("-", "–")
        service_row = f"| {ranks} | {n} | {n} | 无 | {choice['port_kw']}/{choice['warehouse_kw']} | 可行 / 未守住 |"
        assert service_row in zh
        assert service_row.replace("无", "None").replace("可行 / 未守住", "Feasible / missed service") in en
        cost_row = " | ".join([ranks, amount(result["exact_annual_eur"], 2), amount(result["relaxed_annual_eur"], 2),
                               amount(result["exact_minus_relaxed_eur"], 2), amount(result["exact_minus_relaxed_pct"], 5, "%")])
        assert f"| {cost_row} |" in zh and f"| {cost_row} |" in en
        unmatched.difference_update(NUMBER.findall(service_row + "\n" + cost_row))
    assert not unmatched
