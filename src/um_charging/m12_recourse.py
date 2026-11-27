"""Lexicographic public top-ups on a fixed, rated service schedule."""
from concurrent.futures import ProcessPoolExecutor
from copy import copy
from datetime import datetime, timezone
from functools import lru_cache
import argparse
import gzip
import json
import math
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter
from unittest.mock import patch
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint
from scipy.sparse import coo_matrix

from . import m10_evidence as evidence, m11_external_evidence as native
from . import m11_external_inputs as inputs, m11_external_study as study, site_sizing as ss
from .m11_external_seal import put
from .m11_rule_evidence import period_digest

GROUPS = {"1-5": "rehearsal/1-5", "6-10": "formal/6-10", "11-15": "formal/11-15"}
CASE = Path(__file__).resolve().parents[2] / "studies/fleet-service"
TOL = 1e-6


@lru_cache(maxsize=12)
def source(archive, group, stage):
    root = archive / GROUPS[group] / stage
    periods = inputs.periods(inputs.read(root / "tasks.json"))
    result = inputs.read(root / ("primary.json" if stage == "stage3" else "selection.json"))
    return {p.days[0]["week_start"]: p for p in periods}, result


def matrix(model):
    return coo_matrix((model.data, (model.row, model.col)),
                      shape=(len(model.lb), len(model.cost))).tocsr()


def build(period, design, fixed, *, limit, count=None, original=False):
    """Augment only the pre-trip balance rows of the existing grouped model."""
    shaped = copy(period)
    shaped.prices = {day: [0.] * len(prices) for day, prices in period.prices.items()}
    args = (shaped, design.hardware(), ss.eb.DEFAULT_SPEC, dict(zip(ss.SITES, design.caps)),
            set(map(tuple, fixed)), set())
    if original:
        return ss._grouped_zero_delay_matrix(*args)[0]
    base_balance = ss._balance
    departures = []

    def track(model, case, day, levels, charged, spec):
        index = len(model.lb)
        base_balance(model, case, day, levels, charged, spec)
        for truck, duty in case["trucks"].items():
            for trip_index, trip in enumerate(duty["trips"]):
                if (model.lb[index], model.ub[index]) != (0., 0.) or (
                        model.lb[index+1], model.ub[index+1]) != (spec.reserve_kwh, spec.capacity_kwh):
                    raise ValueError("Departure and arrival constraints differ from the service model")
                departures.append((day, truck, trip_index, trip[0], index))
                index += 2
            index += 1
        if index != len(model.lb):
            raise ValueError("Unexpected battery balance rows")

    with patch.object(ss, "_balance", track):
        model = ss._grouped_zero_delay_matrix(*args)[0]
    events = []
    for day, truck, trip_index, minute, row in departures:
        z = model.var(0, int(limit > 0), int(count is None), integer=True)
        u = model.var(0, limit, int(count is not None))
        model.row.append(row)
        model.col.append(u)
        model.data.append(1.)
        model.add([(u, 1.), (z, -limit)], high=0.)
        events.append((day, truck, trip_index, minute, z, u))
    if count is not None:
        model.add([(z, 1.) for *_, z, u in events], count, count)
    return model, events


def zero_regression(archive):
    public = inputs.read(CASE / "external_designs.json")["cohorts"]
    checks = []
    for group, directory in GROUPS.items():
        periods, sealed = source(archive, group, "stage3")
        label = public[group]["selected"]
        for week, period in periods.items():
            fixed = sealed["reference"][week]
            row = sealed["service"][label][week]
            base = build(period, study.GRID[label], fixed, limit=0, original=True)
            extended, events = build(period, study.GRID[label], fixed, limit=0)
            n, m = len(base.cost), len(base.lb)
            a = matrix(extended)
            # Fixing all additional columns to zero projects the new system
            # exactly onto the frozen system, including infeasible weeks.
            assert (a[:m, :n] != matrix(base)).nnz == 0 and a[m:, :n].nnz == 0
            for key in ("lower", "upper", "cost", "integer", "lb", "ub"):
                expected = getattr(base, key)
                assert expected == getattr(extended, key)[:len(expected)]
            assert all(extended.lower[i] == extended.upper[i] == 0 for *_, z, u in events for i in (z,u))
            assert all(lo <= 0 <= hi for lo, hi in zip(extended.lb[m:], extended.ub[m:]))
            if row["id"]:
                body = native.proof(archive / directory / "evidence", row["id"])
                req = native.unpack(body["job"])
                assert req.design.label == label and req.phase == "fixed_service" and set(req.fixed)==set(map(tuple,fixed))
                actual = native.replay(period, body["job"], body["result"])
                assert (actual["physical"], actual["status"]) == (row["physical"], row["status"])
            else:
                assert not fixed and row["physical"]
            state = "feasible" if row["physical"] else row["status"]
            assert state == public[group]["designs"][label]["evaluation"][week]
            checks.append(dict(group=group, design=label, week=week, status=state, certificate=row["id"]))
    return checks


def plan():
    published = inputs.read(CASE / "external_designs.json")["cohorts"]
    comparison = inputs.read(CASE / "external_test.json")["report_details"]["posthoc"]
    rows = []
    for group, info in published.items():
        best = comparison[group]
        selected = info["selected"]
        cheaper = 0
        for label, design in info["designs"].items():
            if set(design["selection"].values()) != {"feasible"}:
                continue
            bill = design["selection_bill"]["new"]
            below = bill[1] < best["bill"][0]
            cheaper += below
            priority = 1 if label == selected else 2 if below else 3
            for stage, statuses in [("stage3", design["evaluation"]), ("stage2", design["selection"])]:
                if stage == "stage2" and label != selected:
                    continue
                for week, status in statuses.items():
                    rows.append(dict(group=group, design=label, stage=stage, week=week, fixed_status=status,
                                     priority=priority if stage == "stage3" else 4))
        assert cheaper == best["cheaper_failed"]
    return sorted(rows, key=lambda r: (r["priority"], list(GROUPS).index(r["group"]), r["design"], r["week"]))


def prepare(archive, row, count):
    periods, sealed = source(archive, row["group"], row["stage"])
    period = periods[row["week"]]
    fixed = sealed["reference"][row["week"]]
    model, events = build(period, study.GRID[row["design"]], fixed, limit=150., count=count)
    binding = evidence._hash([period_digest(period), fixed, row, count])
    return model, events, binding


def key(row, count):
    return evidence._hash([row,count])


def read_proof(directory, row, count):
    path = directory / (key(row,count) + ".json.gz")
    envelope = json.loads(gzip.decompress(path.read_bytes()))
    body = envelope["body"]
    if envelope["sha256"] != evidence._hash(body) or (body["row"], body["count"]) != (row, count):
        raise ValueError("Weekly top-up certificate checksum or request mismatch")
    return body


def audit(model, events, body, binding):
    if binding != body["binding"]:
        raise ValueError("Top-up inputs differ")
    lo, hi = body["lower"], body["upper"]
    if lo < -TOL or hi is not None and lo > hi+TOL:
        raise ValueError("Inconsistent native bounds")
    if body["status"] == 0 and (hi is None or abs(lo-hi) > TOL):
        raise ValueError("Unclosed optimum")
    if body["solution"] is None:
        if hi is not None:
            raise ValueError("Primal bound without solution")
        return
    x = np.asarray(body["solution"])
    y = matrix(model) @ x
    integers = np.asarray(model.integer, dtype=bool)
    if (not np.all(np.isfinite(x)) or np.any(x < np.asarray(model.lower)-TOL)
            or np.any(x > np.asarray(model.upper)+TOL) or np.any(y < np.asarray(model.lb)-TOL)
            or np.any(y > np.asarray(model.ub)+TOL) or np.any(abs(x[integers]-np.rint(x[integers])) > TOL)
            or abs(np.dot(x, model.cost)-hi) > TOL):
        raise ValueError("Top-up schedule violates the reconstructed model or bound")
    if any(x[u] > 150*x[z]+TOL for *_,z,u in events):
        raise ValueError("Public charge without a corresponding event")


def peak_bytes():
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        class Counters(ctypes.Structure):
            _fields_ = [("cb",wintypes.DWORD),("faults",wintypes.DWORD)] + [
                (k,ctypes.c_size_t) for k in ("peak","working","quota_peak","quota","pool_peak","pool","pagefile","page_peak")]
        c = Counters()
        c.cb = ctypes.sizeof(c)
        handle = ctypes.windll.kernel32.GetCurrentProcess
        handle.restype = wintypes.HANDLE
        get_info = ctypes.windll.psapi.GetProcessMemoryInfo
        get_info.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
        ok = get_info(handle(), ctypes.byref(c), c.cb)
        if not ok:
            raise OSError("Cannot measure peak working set")
        return c.peak
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


def solve_layer(archive, directory, row, count, seconds, deadline):
    if datetime.now(timezone.utc).timestamp()+seconds+1 >= deadline:
        return None
    started = datetime.now(timezone.utc)
    t = perf_counter()
    label = key(row,count)
    put(directory / "starts", label + ".json", dict(row=row,count=count,started=started.isoformat()))
    model, events, binding = prepare(archive,row,count)
    a = matrix(model)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Unrecognized options detected.*", category=RuntimeWarning)
        result = evidence._configured_milp(model.cost, integrality=model.integer,
            bounds=Bounds(model.lower,model.upper), constraints=LinearConstraint(a,model.lb,model.ub),
            options={"time_limit":max(.001,seconds-(perf_counter()-t)), "mip_rel_gap":0., "mip_abs_gap":0.,
                     "mip_feasibility_tolerance":1e-9, "primal_feasibility_tolerance":1e-9})
    hi = float(result.fun) if result.x is not None else None
    dual = getattr(result,"mip_dual_bound",None)
    lo = hi if result.status == 0 else max(0.,float(dual)) if dual is not None and math.isfinite(dual) else 0.
    body = dict(row=row,count=count,binding=binding,status=int(result.status),lower=lo,upper=hi,
                solution=None if result.x is None else result.x.tolist(),elapsed=perf_counter()-t,peak_bytes=peak_bytes())
    audit(model,events,body,binding)
    evidence._publish(directory / (label+".json.gz"),gzip.compress(evidence._encoded(
        dict(sha256=evidence._hash(body),body=body)),mtime=0))
    return {k:body[k] for k in ("status","lower","upper","peak_bytes")}


def integer_optimum(first):
    if first and first["upper"] is not None:
        n = round(first["upper"])
        if abs(n-first["upper"]) <= TOL and math.ceil(first["lower"]-TOL)==n:
            return n
    return None


def solve_week(archive, directory, row, seconds, deadline):
    first = solve_layer(archive,directory,row,None,seconds,deadline)
    n = integer_optimum(first)
    second = None if n is None else solve_layer(archive,directory,row,n,seconds,deadline)
    return dict(row=row,events=first,kwh=second)


def compare(archive, directory, sample, seconds, deadline):
    rows = []
    for start in range(0,len(sample),8):
        with ProcessPoolExecutor(max_workers=8,max_tasks_per_child=1) as pool:
            chunk = sample[start:start+8]
            jobs = [pool.submit(solve_layer,archive,directory/"repeats",row,n,seconds,deadline) for row,n in chunk]
            for (row,n),job in zip(chunk,jobs,strict=True):
                old = read_proof(directory/"main",row,n)
                new = job.result()
                match = new is not None and old["status"]==new["status"] and all(
                    old[k]==new[k] or old[k] is not None and new[k] is not None and abs(old[k]-new[k])<=TOL
                    for k in ("lower","upper"))
                rows.append(dict(row=row,count=n,original=[old[k] for k in ("status","lower","upper")],
                                 repeated=new,match=match))
    return rows


def verify(archive, directory):
    tally = {}
    for sub in ("main","repeats"):
        n = 0
        for p in (directory/sub).glob("*.json.gz"):
            entry = json.loads(gzip.decompress(p.read_bytes()))["body"]
            row, count = entry["row"], entry["count"]
            assert p.stem.split(".")[0] == key(row,count)
            body = read_proof(directory/sub,row,count)
            marker = inputs.read(directory/sub/"starts"/(key(row,count)+".json"))
            assert (marker["row"],marker["count"])==(row,count)
            model, events, binding = prepare(archive,row,count)
            audit(model,events,body,binding)
            n += 1
        tally[sub] = dict(replayed=n,interrupted=len(list((directory/sub/"starts").glob("*.json")))-n)
    put(directory,"replay.json",tally)


def run(archive,directory,seconds,deadline):
    os.environ.update(evidence.WORKER_ENV)
    batches = plan()
    put(directory,"plan.json",batches)
    for sub in ("main","repeats"):
        (directory/sub/"starts").mkdir(parents=True,exist_ok=False)
    rows = []
    sample = []
    workers = 1
    cutoff = deadline-15*60
    for priority in (1,2,3,4):
        wanted = [row for row in batches if row["priority"]==priority and row["fixed_status"]!="feasible"]
        cursor = 0
        while cursor<len(wanted) and datetime.now(timezone.utc).timestamp()+2*seconds+5<cutoff:
            chunk = wanted[cursor:cursor+workers]
            with ProcessPoolExecutor(max_workers=workers) as pool:
                jobs = [pool.submit(solve_week,archive,directory/"main",r,seconds,cutoff) for r in chunk]
                for row,job in zip(chunk,jobs,strict=True):
                    res = job.result()
                    rows.append(res)
                    if res["events"]:
                        sample.append((row,None))
                    if res["kwh"]:
                        sample.append((row,integer_optimum(res["events"])))
            cursor += len(chunk)
            if workers == 1 and rows[-1]["events"]:
                # Use measured peak, admitting a modest batch without a fixed minimum-memory wait.
                if os.name == "nt":
                    import ctypes
                    stats = (ctypes.c_ulonglong*8)()
                    ctypes.cast(stats,ctypes.POINTER(ctypes.c_ulong))[0] = 64
                    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stats)):
                        raise OSError("Cannot measure available memory")
                    free = stats[2]
                else:
                    free = os.sysconf("SC_AVPHYS_PAGES")*os.sysconf("SC_PAGE_SIZE")
                peak = max(r["peak_bytes"] for r in (rows[-1]["events"],rows[-1]["kwh"]) if r)
                workers = min(8,max(1,int(free//(1.5*peak))))
            put(directory,"batch_"+str(len(rows))+".json",dict(workers=workers,completed=len(rows)))
    put(directory,"work.json",rows)
    chosen = random.Random(20261128).sample(sample,min(20,len(sample)))
    put(directory,"sample.json",chosen)
    put(directory,"comparison.json",compare(archive,directory,chosen,seconds,deadline))
    subprocess.run([sys.executable,"-B","-m",__spec__.name,"--verify","--archive",str(archive),
                    "--output",str(directory)],check=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--deadline",type=datetime.fromisoformat)
    parser.add_argument("--verify",action="store_true")
    parser.add_argument("--regression",action="store_true")
    args=parser.parse_args()
    if args.regression:
        put(args.output,"zero_regression.json",zero_regression(args.archive))
    elif args.verify:
        verify(args.archive,args.output)
    elif args.deadline and args.deadline.tzinfo:
        run(args.archive,args.output,300,args.deadline.timestamp())
    else:
        parser.error("Supply an absolute timezone-aware deadline")
