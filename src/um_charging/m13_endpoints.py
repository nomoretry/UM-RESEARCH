"""Selection-only sizing and stage-four physical and economic endpoints."""
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from time import perf_counter
import warnings

from scipy.optimize import Bounds, LinearConstraint

from . import m10_evidence as evidence, m11_external_study as study
from . import m11_rules as rules, m12_recourse as topup, m13_rules as sizing, site_sizing as ss
from . import m13_solver
from .m11_external_seal import put
from .m11_rule_evidence import period_digest


PRICES = (.40, .60, .72)
EVENT_FEES = (50, 150, 300)


def minimum_energy(truck, site, kw, spec):
    """Verify the single-site energy optimum by a backwards feasible interval and a forward least-cost dispatch."""
    events = sorted([(a,b,s,None) for a,b,s in truck["windows"]]
                    + [(a,b,None,e) for a,b,e,_ in truck["trips"]], key=lambda e:e[:2])
    limits = []
    for a,b,s,e in events:
        limits.append((-e,-e) if s is None else (0., (kw if s == site else spec.truck_kw)*spec.efficiency*(b-a)/60))
    lo = hi = spec.boundary_kwh
    future = []
    for lower, upper in reversed(limits):
        future.append((lo, hi))
        lo, hi = max(spec.reserve_kwh, lo-upper), min(spec.capacity_kwh, hi-lower)
        if lo > hi+1e-7:
            raise ValueError("No feasible suffix at the registered rating")
    soc, charged = spec.boundary_kwh, 0.
    for (_,_,s,_), (lower,upper), (left,right) in zip(events, limits, reversed(future), strict=True):
        # A free-window increment can displace a paid increment later. Buy at
        # the study site only when the suffix cannot otherwise remain feasible.
        low, high = max(soc+lower, left), min(soc+upper, right)
        if low > high+1e-7:
            raise ValueError("Infeasible forward energy interval")
        updated = low if s == site else high
        if s == site:
            charged += max(0., updated-soc)
        soc = updated
    if abs(soc-spec.boundary_kwh)>1e-7:
        raise ValueError("Unclosed battery boundary")
    return charged


def sizing_bills(selection):
    return {k: [v["new"]["lower"], v["new"]["upper"]] for k,v in selection["bills"].items()
             if v["new"]["upper"] is not None and study.service(selection["service"][k].values()) == "feasible"}


def cheapest_only(selection):
    bills = sizing_bills(selection)
    name = min(bills,key=lambda k:(bills[k][1],rules.order(study.GRID[k]),k),default=None)
    return dict(requirements={},design=name,sizing_bill=bills.get(name),no_solution=name is None,
                premium=None if name is None else [0.,0.])


def select_methods(periods, selection, sealed_weeks=None):
    """Only accepts selection-period inputs. A sealed LP value is independently certified on replay."""
    spec = ss.eb.DEFAULT_SPEC
    weeks = {}
    for p in periods:
        week = rules.week(p)
        rows = []
        fixed = set(map(tuple, selection["reference"][week]))
        for index, (segment, truck) in enumerate(rules.trucks(p, fixed)):
            scaled = dict(truck, trips=[(a,b,e*1.1,t) for a,b,e,t in truck["trips"]])
            sites = {}
            for s in ss.SITES:
                value = sizing.requirements(truck, s, spec)
                kw = value["kw"]
                if kw is None or sizing.priced_rating(truck, s, spec) != sizing.round_to_menu(kw):
                    raise ValueError("Solo rating regression failed")
                value["priced_kw"] = sizing.round_to_menu(kw)
                value["hours"] = math.fsum((b-a)/60 for a,b,k in truck["windows"] if k==s)
                q = (sealed_weeks[week][index]["sites"][s]["minimum_battery_kwh"] if sealed_weeks is not None
                     else sizing.minimum_site_energy(truck, s, kw, spec))
                if not math.isfinite(q) or abs(q-minimum_energy(truck, s, kw, spec)) > 1e-6:
                    raise ValueError("Minimum site energy differs from the independent interval calculation")
                value.update(minimum_battery_kwh=q, scaled=sizing.requirements(scaled, s, spec))
                sites[s] = value
            rows.append(dict(segment=index+1, dates=[d for d,_ in segment], sites=sites))
        weeks[week] = rows
    if sealed_weeks is not None and weeks != sealed_weeks:
        raise ValueError("Selection-period E ingredients differ on replay")
    return dict(weeks=weeks, choices=sizing.select(weeks, sizing_bills(selection), study.GRID, spec.efficiency))


def layer(directory, period, fixed, row, count, *, deadline=None, replay=False):
    label = topup.key(row, count)
    cert = directory/(label+".json.gz")
    marker = directory/"starts"/(label+".json")
    if not cert.is_file():
        if marker.is_file():
            start = json.loads(marker.read_bytes())
            if (start["row"],start["count"]) != (row,count):
                raise ValueError("Interrupted top-up marker differs")
            return None
        if replay:
            raise ValueError("Expected top-up certificate is missing")
        if deadline is None or (deadline-datetime.now(timezone.utc)).total_seconds() < 301:
            directory.mkdir(parents=True,exist_ok=True)
            put(directory,"unstarted-"+label+".json",dict(row=row,count=count))
            raise ss.fc.StudyLimit("Full top-up request no longer fits")
        marker.parent.mkdir(parents=True, exist_ok=True)
        put(marker.parent, marker.name, dict(row=row, count=count, started=datetime.now(timezone.utc).isoformat()))
    begin = perf_counter()
    model, events = topup.build(period, study.GRID[row["design"]], fixed, limit=150., count=count)
    binding = evidence._hash([period_digest(period), fixed, row, count])
    if cert.is_file():
        if not marker.is_file():
            raise ValueError("Certificate without start")
        start = json.loads(marker.read_bytes())
        if (start["row"],start["count"]) != (row,count):
            raise ValueError("Top-up start record differs")
        body = topup.read_proof(directory, row, count)
    else:
        m13_solver.initialize()
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="Unrecognized options detected.*", category=RuntimeWarning)
            result = evidence._configured_milp(model.cost, integrality=model.integer,
                bounds=Bounds(model.lower,model.upper), constraints=LinearConstraint(topup.matrix(model),model.lb,model.ub),
                options=dict(time_limit=max(.001,300-(perf_counter()-begin)), mip_rel_gap=0., mip_abs_gap=0.,
                             mip_feasibility_tolerance=1e-9, primal_feasibility_tolerance=1e-9))
        upper = float(result.fun) if result.x is not None else None
        dual = getattr(result,"mip_dual_bound",None)
        lower = upper if result.status == 0 else max(0.,float(dual)) if dual is not None and math.isfinite(dual) else 0.
        body = dict(row=row,count=count,binding=binding,status=int(result.status),lower=lower,upper=upper,
                    solution=None if result.x is None else result.x.tolist(),elapsed=perf_counter()-begin,
                    peak_bytes=topup.peak_bytes())
        topup.audit(model,events,body,binding)
        evidence._publish(cert,gzip.compress(evidence._encoded(dict(sha256=evidence._hash(body), body=body)),mtime=0))
    topup.audit(model, events, body, binding)
    return {k: body[k] for k in ("status","lower","upper")}


def recourse(periods, endpoint, statuses, design, directory, group, *, replay=False, deadline=None, historical=None):
    weeks, used = [], {}
    for period in periods:
        w = rules.week(period)
        state = study.service([statuses[w]])
        if state == "feasible":
            weeks.append(dict(week=w, service=state, events=[0,0], battery_kwh=[0.,0.]))
            continue
        row = (historical[(group,design,w)] if historical is not None else
               dict(group=group, stage="stage3", design=design, week=w, fixed_status=state))
        if row["fixed_status"] != state:
            raise ValueError("Recourse service input differs")
        fixed = endpoint["reference"][w]
        def run(count):
            value = layer(directory, period, fixed, row, count, deadline=deadline, replay=replay)
            key = topup.key(row, count)
            artifact = directory/(key+".json.gz") if value is not None else directory/"starts"/(key+".json")
            used[key] = hashlib.sha256(artifact.read_bytes()).hexdigest()
            return value
        first = run(None)
        if first is not None and first["status"]==2:
            weeks.append(dict(week=w,service=state,status="补电不可行",events=None,battery_kwh=None))
            continue
        n = topup.integer_optimum(first)
        second = run(n) if n is not None else None
        events = [n,n] if n is not None else [0,None] if first is None else [math.ceil(first["lower"]-1e-6),first["upper"]]
        kwh = [0.,None] if second is None else [second["lower"],second["upper"]]
        weeks.append(dict(week=w, service=state, events=events, battery_kwh=kwh))
    def total(field):
        if any(w[field] is None for w in weeks):
            return None
        return [math.fsum(w[field][i] for w in weeks) if all(w[field][i] is not None for w in weeks) else None
                for i in (0,1)]
    return dict(status="补电不可行" if any(w["events"] is None for w in weeks) else "bounded",
                weeks=weeks, events=total("events"), battery_kwh=total("battery_kwh"), proofs=used,
                outcome=study.verdict([design], {design:statuses}))


def costs(choice, result):
    if choice["design"] is None or not result or result.get("events") is None or result.get("battery_kwh") is None:
        return None
    n, u = result["events"], result["battery_kwh"]
    return [dict(price=p, event_fee=f, annual=[
        choice["sizing_bill"][i]+52/7*(f*n[i]+p*u[i]) if None not in (n[i],u[i]) else None
        for i in (0,1)]) for p in PRICES for f in EVENT_FEES]


def differences(basis, alt, *, identical):
    if basis is None or alt is None:
        return None
    out = []
    for base, row in zip(basis, alt, strict=True):
        a,b = base["annual"], row["annual"]
        out.append(dict(price=row["price"], event_fee=row["event_fee"], annual=[0.,0.] if identical else [
            b[0]-a[1] if None not in (b[0],a[1]) else None, b[1]-a[0] if None not in (b[1],a[0]) else None]))
    return out

