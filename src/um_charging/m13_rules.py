"""Development-period sizing rules using solo-truck charging requirements."""
import argparse
from collections import Counter
from fractions import Fraction
import json
import math
import warnings
from pathlib import Path

import numpy as np
from scipy.optimize import OptimizeWarning, linprog

from . import m13_solver, m10_evidence

from . import m11_rules as rules, service_gap
from . import site_sizing as ss
from .m11_external_seal import put
from .m12_recourse import GROUPS, peak_bytes


RATINGS = (0, 20, 30, 40, 50)
CASE = Path(__file__).resolve().parents[2] / "studies/fleet-service"


def read(path):
    return json.loads(path.read_bytes())


def deficit(detail, spec):
    low, high = detail["low_kwh"], detail["high_kwh"]
    if detail["cause"] == "single_truck_leg_boundary":
        return low - high
    return max(low - spec.boundary_kwh, spec.boundary_kwh - high, 0.)


def requirements(truck, site, spec):
    other = ss.WAREHOUSE if site == ss.PORT else ss.PORT
    def reachable(power):
        return service_gap.reachable(truck, spec, site_power_kw={site: power, other: spec.truck_kw})

    ok, detail = reachable(spec.truck_kw)
    if not ok:
        return dict(kw=None, exceeds_50=True, cause=detail["cause"], deficit_kwh=deficit(detail,spec))
    low, high = -1, round(10*spec.truck_kw)
    while high-low > 1:
        mid = (low+high)//2
        if reachable(mid/10)[0]:
            high = mid
        else:
            low = mid
    return dict(kw=high/10, exceeds_50=False)


def minimum_site_energy(truck, site, kw, spec):
    """Minimise battery-side site energy with the solo minimum feasible rating."""
    if kw == 0:
        return 0.
    events = sorted([(a,b,s,None) for a,b,s in truck["windows"]]
                    + [(a,b,None,e) for a,b,e,_ in truck["trips"]], key=lambda e:e[:2])
    n = len(events)
    # Post-event battery states. Each window's energy equals its state increase.
    delta = np.eye(n) - np.eye(n,k=-1)
    offset = np.zeros(n)
    offset[0] = spec.boundary_kwh
    lo, hi = offset.copy(), offset.copy()
    cost = np.zeros(n)
    const = 0.
    for i,(a,b,s,draw) in enumerate(events):
        if s is None:
            lo[i] -= draw
            hi[i] -= draw
        else:
            power = kw if s == site else spec.truck_kw
            hi[i] += power*spec.efficiency*(b-a)/60
            if s == site:
                cost += delta[i]
                const -= offset[i]
    bounds = [(spec.reserve_kwh,spec.capacity_kwh)]*n
    bounds[-1] = (spec.boundary_kwh,spec.boundary_kwh)
    m13_solver.initialize()
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore",message="Unrecognized options detected.*",category=OptimizeWarning)
        result = linprog(cost,A_ub=np.vstack([delta,-delta]),b_ub=np.r_[hi,-lo],
                         bounds=bounds,method="highs",options={"threads":m10_evidence.SOLVER_OPTIONS["threads"]})
    if not result.success:
        raise ValueError(f"Minimum-energy calculation has no optimum: {result.message}")
    changes = delta @ result.x
    if np.any(changes<lo-1e-7) or np.any(changes>hi+1e-7):
        raise ValueError("Window or trip balance differs from the optimal solution")
    q = float(result.fun)+const
    site_energy = sum(changes[i]-offset[i] for i,e in enumerate(events) if e[2]==site)
    if abs(q-site_energy)>1e-7 or q < -1e-7:
        raise ValueError("Battery-side energy differs from the reconstructed charge")
    return float(max(0.,q))


def priced_rating(truck, site, spec):
    caps = {s: spec.truck_kw for s in ss.SITES}
    return next((k for k in RATINGS if service_gap.reachable(
        truck,spec,site_power_kw={**caps,site:k})[0]),None)


def round_to_menu(value):
    return next((k for k in RATINGS if value is not None and value <= k),None)


def phase_rows(root, stage, spec, trip_factor):
    days = read(root/stage/"tasks.json")
    sealed = read(root/stage/("selection.json" if stage=="stage2" else "primary.json"))
    weeks = {}
    for i in range(0,len(days),7):
        period = ss.eb.Period(days[i:i+7],{})
        week = rules.week(period)
        fixed = set(map(tuple,sealed["reference"][week]))
        rows = []
        for j,(segment,truck) in enumerate(rules.trucks(period,fixed),1):
            values = {}
            for site in ss.SITES:
                base = requirements(truck,site,spec)
                priced = priced_rating(truck,site,spec)
                if round_to_menu(base["kw"]) != priced:
                    raise ValueError("STOP: continuous rating does not reproduce direct priced rating")
                base["priced_kw"] = priced
                if stage=="stage2":
                    if base["kw"] is None:
                        raise ValueError("Registered segment fails with both stations at maximum")
                    base["hours"] = math.fsum((b-a)/60 for a,b,s in truck["windows"] if s==site)
                    base["minimum_battery_kwh"] = minimum_site_energy(truck,site,base["kw"],spec)
                    scaled = dict(truck,trips=[(a,b,e*trip_factor,track) for a,b,e,track in truck["trips"]])
                    base["scaled"] = requirements(scaled,site,spec)
                values[site] = base
            rows.append(dict(segment=j, dates=[date for date,_ in segment], sites=values))
        weeks[week] = rows
    if set(weeks)!=set(sealed["reference"]):
        raise ValueError("Missing calendar week")
    return weeks


def check_ratings(weeks, published):
    observed = Counter(tuple(r["sites"][s]["priced_kw"] for s in ss.SITES)
                       for week in weeks.values() for r in week)
    expected = Counter(tuple(v[s] for s in ss.SITES) for v in published)
    if observed!=expected:
        raise ValueError("STOP: segment rating pairs differ from the published figure")


def check_published_segments(segments, groups, grid, spec):
    for row in segments:
        truck = {"trips":[], "windows":[]}
        for i,e in enumerate(row["events"]):
            times = (e["start_h"]*60,e["end_h"]*60)
            if e["kind"]=="window":
                truck["windows"].append((*times,e["site"]))
            else:
                truck["trips"].append((*times,e["trip_kwh"],i))
        d = grid[row["selected"]]
        ok, reason = service_gap.reachable(truck,spec,site_power_kw=dict(zip(ss.SITES,d.caps)))
        if ok or reason["cause"]!=row["constraint"] or abs(deficit(reason,spec)-row["deficit_kwh"])>1e-6:
            raise ValueError("STOP: published failed segment does not replay")
        pair = [requirements(truck,s,spec)["kw"] for s in ss.SITES]
        phases = groups[row["cohort"]]["evaluation"]
        matching = [r for week in phases.values() for r in week if r["dates"]==row["dates"]]
        if not any([r["sites"][s]["kw"] for s in ss.SITES]==pair for r in matching):
            raise ValueError("STOP: failed segment rating differs from released events")


def station_rules(weeks, site, efficiency):
    maxima = [max((r["sites"][site]["kw"] for r in week),default=0.) for week in weeks.values()]
    top,second = sorted((Fraction(str(x)) for x in maxima),reverse=True)[:2]
    rho = top/second if second else Fraction(1)
    values = [r["sites"][site] for week in weeks.values() for r in week]
    q = max(v["minimum_battery_kwh"] for v in values)
    t = min((v["hours"] for v in values if v["hours"]>0),default=None)
    if t is None and q!=0:
        raise ValueError("Positive energy without a site window")
    scaled = [v["scaled"]["kw"] for v in values]
    r3 = None if None in scaled else max(scaled)
    out = {}
    for label,raw in [("E1",float(top*rho)),("E2",q/(efficiency*t) if t else 0.),("E3",r3)]:
        outside = raw is None or raw>50
        out[label] = dict(raw_kw=raw,required_kw=50. if outside else raw,exceeds_menu=outside)
    out["E1"].update(weekly_max_kw=maxima,rho=float(rho),second_is_zero=not second)
    out["E2"].update(max_battery_kwh=q,min_positive_hours=t)
    return out


def select(weeks, sizing, grid, efficiency):
    by_site = {s:station_rules(weeks,s,efficiency) for s in ss.SITES}
    choices = {}
    for method in ("cheapest","E1","E2","E3"):
        req = {} if method=="cheapest" else {s:by_site[s][method] for s in ss.SITES}
        allowed = [k for k in sizing if all(cap>=req[s]["required_kw"]
                   for s,cap in zip(ss.SITES,grid[k].caps) if s in req)]
        name = min(allowed,key=lambda k:(sizing[k][1],rules.order(grid[k]),k),default=None)
        choices[method] = dict(requirements=req,design=name,sizing_bill=sizing.get(name),no_solution=name is None)
    best = choices["cheapest"]
    for v in choices.values():
        bill = v["sizing_bill"]
        if bill is None:
            v["premium"] = None
        elif v["design"]==best["design"]:
            v["premium"] = [0.,0.]
        else:
            lo,hi = best["sizing_bill"]
            v["premium"] = [bill[0]-hi,bill[1]-lo]
    return choices


def compare(choices, designs, recourse, price, fees):
    for v in choices.values():
        name = v["design"]
        if name is None:
            v["evaluation"] = None
            continue
        states = set(designs[name]["evaluation"].values())
        outcome = "failed" if "infeasible" in states else "held" if states=={"feasible"} else "undetermined"
        d = recourse["test_designs"][name]
        n,u = d["seven_week_events"],d["seven_week_battery_kwh"]
        totals = [[v["sizing_bill"][j]+52/7*(f*n[j]+price*u[j]) for j in (0,1)] for f in fees]
        v["evaluation"] = dict(outcome=outcome,events=n,battery_kwh=u,total_costs=totals)


def run(archive, output, directory, *, spec=ss.eb.DEFAULT_SPEC, trip_factor=1.1, price=.40, fees=(50,150,300)):
    public = read(directory/"external_designs.json")["cohorts"]
    grid = {d.label:d for d in rules.GRID}
    result = {}
    for group,sub in GROUPS.items():
        info = public[group]
        weeks = phase_rows(archive/sub,"stage2",spec,trip_factor)
        check_ratings(weeks,info["required_ratings_kw"]["selection"])
        bills = {k:b["selection_bill"]["new"] for k,b in info["designs"].items()
                 if set(b["selection"].values())=={"feasible"} and b["selection_bill"]
                 and None not in b["selection_bill"]["new"]}
        choices = select(weeks,bills,grid,spec.efficiency)
        if choices["cheapest"]["design"]!=info["selected"]:
            raise ValueError("STOP: cheapest build differs from published sizing")
        result[group] = dict(selection=weeks,choices=choices)
    put(output,"selection_locked.json",result)
    public_recourse = read(directory/"recourse_requirement.json")["cohorts"]
    for group,sub in GROUPS.items():
        weeks = phase_rows(archive/sub,"stage3",spec,trip_factor)
        check_ratings(weeks,public[group]["required_ratings_kw"]["evaluation"])
        result[group]["evaluation"] = weeks
        maxima = {}
        for site in ss.SITES:
            values = [r["sites"][site]["kw"] for week in weeks.values() for r in week]
            maxima[site] = None if None in values else max(values)
        result[group]["test_max_kw"] = maxima
        compare(result[group]["choices"],public[group]["designs"],public_recourse[group],price,fees)
    check_published_segments(read(directory/"external_segments.json")["segments"],result,grid,spec)
    put(output,"resources.json",dict(peak_working_set_bytes=peak_bytes(),processes=1))
    payload=dict(classification="post hoc development evaluation",energy_price=price,event_costs=fees,
                 sites=list(ss.SITES),cohorts=result)
    put(output,"sizing_rules_dev.json",payload)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path)
    parser.add_argument("--published",type=Path,default=CASE)
    opts=parser.parse_args()
    run(opts.archive,opts.output,opts.published)
