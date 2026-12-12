"""Verify every displayed value in the paper's public source register."""
import csv
from collections import defaultdict
from datetime import datetime, timezone
from functools import lru_cache
import json
from pathlib import Path
import re

from make_tables import CONSTRAINTS, HERE, METHODS, OUTCOMES
from reproduce import FIGURES, ROOT, TABLES


REPORTS = {"site_sizing", "holdout_test", "second_holdout", "external_test",
           "recourse_requirement", "reliability_check", "sizing_rules_dev",
           "cross_carrier_test", "connector_relaxation"}
TABLE_UNITS = {
    "Ranks": "vehicle ranks", "Trucks": "vehicle ranks", "Role": "category",
    "Complete days": "vehicle-days", "Registered days": "vehicle-days", "Duty-days": "vehicle-days",
    "Feasible builds": "builds", "Feasible": "builds", "Outcome": "category", "Test": "category",
    "Selected build": "design ID", "Build": "design ID", "Least-cost build": "design ID",
    "Bill (EUR/yr)": "EUR 2025/year", "New bill (EUR/yr)": "EUR 2025/year",
    "Premium (EUR/yr)": "EUR 2025/year", "Of which surplus (EUR/yr)": "EUR 2025/year",
    "Failed segment": "date", "Constraint": "category", "Gap (kWh)": "kWh",
    "Connection": "category", "Rule": "rule ID", "Spec": "specification ID",
    "Policy": "category", "Caps (kW)": "kW",
    "Exact feasible (of 35)": "builds", "Relaxed feasible (of 35)": "builds",
    "Exact port/warehouse (kW)": "kW", "Relaxed port/warehouse (kW)": "kW",
    "Same minimum": "category", "Exact bill (EUR/yr)": "EUR 2025/year",
    "Relaxed bill (EUR/yr)": "EUR 2025/year", "Understatement (EUR/yr)": "EUR 2025/year",
    "Understatement (percent of exact bill)": "%",
}


@lru_cache(maxsize=None)
def read_json(path):
    return json.loads(path.read_bytes())


@lru_cache(maxsize=None)
def read_lines(path):
    return path.read_text(encoding="utf-8-sig").splitlines()


def at_pointer(data, pointer):
    if not pointer.startswith("/"):
        raise ValueError(f"Expected a JSON pointer: {pointer}")
    for part in pointer[1:].split("/"):
        key = part.replace("~1", "/").replace("~0", "~")
        data = data[int(key)] if isinstance(data, list) else data[key]
    return data


def format_value(value, pointer, rule):
    key = pointer.rsplit("/", 1)[-1]
    if rule == "key":
        return key
    if rule == "ranks":
        return value.replace("-", "–")
    if rule == "rank key":
        return key.replace("-", "–")
    if rule == "year in cost unit":
        return re.fullmatch(r"EUR_(\d{4})/year", value).group(1)
    if rule == "length in words":
        return {1: "one", 2: "two", 4: "four"}[len(value)]
    if rule == "TeX ranks":
        return value.replace("-", "--")
    if rule == "key title":
        return key.replace("_", " ").title()
    if rule == "exact":
        if isinstance(value, (list, dict)) or value is None:
            raise ValueError("Expected a scalar")
        return str(value)
    if rule in {"fixed 1", "fixed 2", "fixed 3", "grouped 2"}:
        return format(value, {"fixed 1": ".1f", "fixed 2": ".2f", "fixed 3": ".3f", "grouped 2": ",.2f"}[rule])
    if rule == "fixed 5":
        return format(value, ".5f")
    if rule == "yes/no" and isinstance(value, bool):
        return "Yes" if value else "No"
    if rule == "title":
        return value.title()
    if rule == "role":
        return {"post_hoc": "Post hoc reference", "primary": "Primary", "secondary": "Secondary"}[value]
    if rule == "outcome":
        return OUTCOMES[value]
    if rule == "constraint":
        return CONSTRAINTS[value]
    if rule == "method":
        return METHODS[value]
    if rule == "secondary blank" and value == "secondary":
        return ""
    if rule == "undisclosed surplus" and "terminal_surplus_eur_2025_per_year" not in value:
        return ""
    if rule.startswith("feasible "):
        phase = rule.split()[1]
        return str(sum(set(d[phase].values()) == {"feasible"} for d in value.values()))
    if rule == "length":
        return str(len(value))
    if rule.startswith("count pair "):
        port, warehouse = map(int, rule.split()[2:])
        return str(sum((r["PORT"], r["WAREHOUSE"]) == (port, warehouse) for r in value))
    if rule == "midpoint in thousands":
        return str(sum(value) / 2000)
    if rule == "UTC seconds":
        return datetime.fromisoformat(value).astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    if rule == "UTC time":
        return datetime.fromisoformat(value).astimezone(timezone.utc).strftime("%H:%M:%S")
    if rule in {"day month", "day month year", "UTC day month year", "UTC day long month year"}:
        day = datetime.fromisoformat(value)
        if rule.startswith("UTC"):
            day = day.astimezone(timezone.utc)
        month = day.strftime("%B" if "long" in rule else "%b")
        return f"{day.day} {month}" + (f" {day.year}" if "year" in rule else "")
    if rule in {"percent 0", "percent 2"}:
        return format(100 * value, {"percent 0": ".0f", "percent 2": ".2f"}[rule])
    if rule == "fixed 0":
        return format(value, ".0f")
    if rule in {"port kW", "warehouse kW", "key port kW", "key warehouse kW"}:
        design = key if rule.startswith("key ") else value
        match = re.fullmatch(r"p\d+-(\d+)-w(\d+)", design)
        if match:
            return match.group(1 if "port" in rule.split() else 2)
    if rule == "label number":
        number, = re.findall(r"\d+(?:\.\d+)?", value)
        return number
    raise ValueError(f"Invalid presentation rule {rule!r} at {pointer}")


def check_markdown(path, locator, value, rule):
    anchor, before, after = json.loads(locator)
    quotation = before + value + after
    matches = [line for line in read_lines(path) if anchor in line]
    if len(matches) != 1 or matches[0].count(quotation) != 1:
        raise ValueError(f"Expected one line with anchor {anchor!r} containing {quotation!r}")
    if rule != "as printed" or not value:
        raise ValueError("Expected an as-printed quantity")
    # Numeric boundaries prevent 1 from matching 11 or the fraction of 0.1.
    pattern = re.escape(value)
    if value[0].isdigit():
        pattern = r"(?<!\d)(?<!\d[.,])" + pattern
    if value[-1].isdigit():
        pattern += r"(?!\d|[.,]\d)"
    if not re.search(re.escape(before) + pattern + re.escape(after), matches[0]):
        raise ValueError(f"{value!r} missing from {quotation!r}")


def verify_sources(register=HERE / "sources.csv"):
    tables = defaultdict(str)
    cell_rows = defaultdict(list)
    figures, reports = set(), set()
    count = 0
    with register.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["use", "value", "unit", "source", "locator", "rule", "join"]:
            raise ValueError(f"{register.name}: incorrect column headers")
        for index, row in enumerate(reader, 2):
            try:
                value, use = row["value"], row["use"]
                if not row["unit"] or not use or None in row:
                    raise ValueError("Missing unit, location or unexpected column")
                path = (ROOT / row["source"]).resolve()
                if not path.is_relative_to(HERE.parent) or path.parent != HERE.parent:
                    raise ValueError("Expected a published fleet-service source")
                locator, rule = row["locator"], row["rule"]
                if path.suffix == ".md":
                    check_markdown(path, locator, value, rule)
                elif path.suffix == ".json":
                    result = format_value(at_pointer(read_json(path), locator), locator, rule)
                    if result != value:
                        raise ValueError(f"expected {value!r}, found {result!r}")
                else:
                    raise ValueError("Expected a JSON or Markdown source")
                if use.startswith("table"):
                    column = use.split("/", 2)[2]
                    unit = TABLE_UNITS[column] if value else "blank"
                    if row["unit"] != unit:
                        raise ValueError(f"{column}: expected unit {unit!r}")
                    tables[use] += row["join"] + value
                    cell_rows[use].append(index)
                elif use.startswith("figure"):
                    figures.add(use.split("/")[0])
                elif use == "report/" + path.stem:
                    reports.add(path.stem)
                elif use.startswith("note/") and use.split("/")[1] in TABLES:
                    pass
                else:
                    raise ValueError(f"Unknown publication location {use}")
                count += 1
            except (ValueError, KeyError, TypeError, IndexError, OSError) as exc:
                raise ValueError(f"{register.name} row {index} ({row.get('use')}): {exc}") from exc
    for name in TABLES:
        with (HERE / (name + ".csv")).open(encoding="utf-8", newline="") as stream:
            for number, row in enumerate(csv.DictReader(stream), 1):
                for column, cell in row.items():
                    use = f"{name}/{number}/{column}"
                    if use not in tables or tables.pop(use) != cell:
                        raise ValueError(f"{register.name} rows {cell_rows[use]}: missing or different table cell {use}")
    if tables:
        raise ValueError(f"Unexpected table cell {next(iter(tables))}")
    if figures != set(FIGURES) or reports != REPORTS:
        raise ValueError(f"Figure or report coverage differs: {set(FIGURES) ^ figures}, {REPORTS ^ reports}")
    return count


if __name__ == "__main__":
    print(f"Verified {verify_sources()} source entries.")
