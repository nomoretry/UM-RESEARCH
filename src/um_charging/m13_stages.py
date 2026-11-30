"""Shared M13 stage calculations for archived rehearsals and frozen execution."""
from datetime import date, timedelta
from functools import lru_cache
import math

from . import m11_external_inputs as inputs, m11_external_secondary as secondary, m11_external_study as study
from . import m13_endpoints as methods
from .m10_inputs import _prices


@lru_cache(maxsize=4)
def _delivery_dates(path):
    return {r["start_berlin"][:10] for r in inputs.eb.csv_rows(path)}


def _price_file(day, sources):
    matches = [p for p in sources if day in _delivery_dates(p)]
    return matches[0] if matches else None


def price_sources():
    return inputs.eb.NATIVE,inputs.hi.PRICES,inputs.hi.PRICES.with_name("native_2022_second_holdout_prices.csv")


def covered(start, sources):
    if not start:
        return False
    left = date.fromisoformat(start)
    by_source = {}
    for i in range(133):
        d = left+timedelta(days=i)
        path = _price_file(str(d),sources)
        if path is None:
            return False
        a,b = inputs.preparation().day_bounds(d)
        by_source.setdefault(path,[]).append(dict(date=str(d),start=a.isoformat(),end=b.isoformat(),vehicles=[]))
    try:
        for path, days in by_source.items():
            _prices(days,path)
    except (ValueError, KeyError):
        return False
    return True


def periods(days, sources):
    result = []
    for i in range(0,len(days),7):
        week = days[i:i+7]
        by_source = {}
        for d in week:
            source = _price_file(d["date"], sources)
            if source is None:
                raise ValueError("Price missing after the calendar gate")
            by_source.setdefault(source, []).append(d)
        curves = {k:v for src,subset in by_source.items() for k,v in _prices(subset,src).items()}
        result.append(inputs.eb.Period(week,curves))
    return result


def selection(train, ledger, full, sealed_weeks=None, *, strict=False):
    result = study.annotate(study.select(train,ledger,primary=full)) if train else dict(registration_gate="not_evaluable")
    lock = None
    if result["registration_gate"]=="passed":
        try:
            lock = methods.select_methods(train,result,sealed_weeks)
        except (TimeoutError,study.ss.fc.StudyLimit,PermissionError):
            raise
        except Exception as exc:
            if strict:
                raise
            lock = dict(error=dict(type=type(exc).__name__,stage="2",message="规则不可算"),
                        choices={"cheapest":methods.cheapest_only(result)})

    return result, lock


def primary(test, selection, ledger, full):
    if test:
        result = study.evaluate(test,selection,ledger,primary=full)
        # An unresolved registration has no service matrix or minimum members.
        return study.annotate(result)
    state = selection["registration_gate"]
    return study.annotate(dict(verdict="未定" if state=="unresolved" else "不可评",reason=state))


def fourth(stage, group, train_days, test_days, bounds, selection, endpoint, locked, ledger,
           directory, sources, *, earlier=None, replay=False, deadline=None, historical=None):
    if endpoint.get("registration_gate") != "passed":
        return dict(verdict=endpoint["verdict"],reason="previous_gate")
    test = periods(test_days, sources)
    if stage == "4c":
        train = periods(train_days,sources)
        from . import m13_secondary
        result = m13_secondary.execute(train,test,lambda:periods(secondary.strict_days(train_days,bounds),sources),
                                       selection,endpoint,ledger,fail_fast=historical is not None)
        if len(result["evaluation_service"])!=len(study.GRID):
            return dict(secondary=result,rank_among_sizing_designs=None,rank_status="未完成（程序错误）")
        survivor = [(selection["bills"][k]["new"], k) for k in result["all_feasible"]]
        complete = [(b,k) for b,k in survivor if b["upper"] is not None]
        # Possible minima and ranks with crossed endpoints and missing upper bounds.
        best_upper = min((b["upper"] for b,k in complete), default=math.inf)
        pool = {k:b["new"] for k,b in selection["bills"].items()}
        ranks = {}
        for b,k in survivor:
            if b["lower"] <= best_upper+1e-8:
                ranks[k] = [1+sum(v["upper"] is not None and v["upper"] < b["lower"]-1e-8 for j,v in pool.items() if j!=k),
                            1+sum(b["upper"] is None or v["lower"] <= b["upper"]+1e-8 for j,v in pool.items() if j!=k)]
        return dict(secondary=result, rank_among_sizing_designs=ranks)
    choices = locked["choices"]
    requested = ["cheapest"] if stage=="4a" else ["E1","E2","E3"]
    if stage=="4b" and "error" in locked:
        return dict(by_method={m:dict(status="规则不可算") for m in requested},by_design={})
    selected = sorted({choices[m]["design"] for m in requested} - {None})
    available = dict((earlier or {}).get("by_design",{}))
    missing = [d for d in selected if d not in available]
    for label in missing:
        try:
            service = study.matrix(test,endpoint["reference"],[label],ledger,"fixed_service",existing=endpoint["service"])
            available[label] = methods.recourse(test,endpoint,service[label],label,directory,group,
                                                replay=replay,deadline=deadline,historical=historical)
        except (TimeoutError,study.ss.fc.StudyLimit,PermissionError):
            raise
        except Exception as exc:
            if replay:
                raise
            available[label] = dict(status="未完成（程序错误）",error=dict(type=type(exc).__name__,stage=stage,
                                      message="程序错误"),outcome=None,events=None,battery_kwh=None)
    by_method = {}
    for m in requested:
        choice = choices[m]
        label = choice["design"]
        result = available.get(label)
        bill = methods.costs(choice,result)
        row = dict(choice=choice, outcome=result["outcome"] if result else None, costs=bill)
        if stage=="4b":
            hardware = study.GRID[label].hardware() if label else {}
            covers = bool(label) and all(hardware[s][key]>=v for s,limits in study.ss.BASELINE.hardware().items()
                                         for key,v in limits.items())
            row["constructed"] = covers
            if covers and row["outcome"]=="守住":
                row["annotation"] = "按构造，无信息"
            base = earlier.get("by_method",{}).get("cheapest",{"choice":choices["cheapest"],"costs":None})
            row["difference"] = methods.differences(base["costs"],bill,identical=label==base["choice"]["design"])
            for price_row in row["difference"] or ():
                low,high = price_row["annual"]
                price_row["category"] = ("相同" if label==base["choice"]["design"] else
                    "未定" if None in (low,high) else "低于" if high<0 else "高于" if low>0 else "未定")
        by_method[m] = row
    return dict(by_method=by_method,by_design={k:available[k] for k in selected})


def cohort_row(full, selection, endpoint):
    decision = "按构造守住" if endpoint.get("标注")=="按构造，无信息" else endpoint["verdict"]
    return dict(full=full, gate_pass=(selection.get("registration_gate")=="passed"
                                     and endpoint.get("registration_gate")=="passed"),verdict=decision)

