"""Independent secondary analyses after the common primary seal."""
from collections import Counter

from . import m11_external_secondary as old, m11_external_mechanism as mechanism
from . import m11_rules as rules, m10_weekly_union, site_sizing as ss
from .m11_external_study import BASES, GRID, bill, diagnostic, matrix, rank, select, service, verdict


def execute(train,test,strict_days,selection,endpoint,ledger, *, fail_fast=False):
    errors = {}
    def item(name, fn, fallback):
        try:
            return fn()
        except (ss.fc.StudyLimit,TimeoutError,PermissionError):
            raise
        except Exception as exc:
            if fail_fast:
                raise
            errors[name] = dict(status="未完成（程序错误）",stage="4c",type=type(exc).__name__)
            return fallback

    ref = {**selection["reference"],**endpoint["reference"]}
    ps = train+test
    weeks = [rules.week(p) for p in ps]
    train_ref = old.subset_ref(ref,train)
    test_rows = {}
    for label in GRID:
        row = item("fixed_service/"+label,lambda:matrix(test,ref,[label],ledger,"fixed_service",
                   existing=endpoint["service"])[label],None)
        if row is not None:
            test_rows[label] = row
    services = {l:{**selection["service"][l],**r} for l,r in test_rows.items()}
    energy = {}
    for label,rows in services.items():
        cells = {(label,w) for w,r in rows.items() if r["physical"]}
        energy[label] = item("energy/"+label,lambda:matrix(ps,ref,[label],ledger,"energy",cells=cells,
                             existing=selection["energy"])[label],{})
    recovered = [l for l in GRID if l in test_rows and service(test_rows[l].values())=="feasible"]
    train_ok = [l for l in GRID if service(selection["service"][l].values())=="feasible"]
    full_ok = [l for l in services if service(services[l].values())=="feasible"]
    result = dict(evaluation_service=test_rows,weekly_energy=energy,selection_feasible=train_ok,
                  evaluation_feasible=recovered,all_feasible=full_ok,
                  minimum_test_kw={s:min((getattr(GRID[l],key) for l in recovered),default=None)
                                   for s,key in (("PORT","port_kw"),("WAREHOUSE","warehouse_kw"))})
    result["evaluation_bills"] = {l:item("test_bill/"+l,lambda:bill(test,GRID[l],energy[l]),None) for l in recovered}
    result["existing_endpoint"] = item("existing",lambda:verdict(selection["choices"]["existing"],test_rows),"未完成")
    def strict():
        periods = strict_days()
        s = select(periods,ledger,primary=False)
        v = {"not_evaluable":"不可评","unresolved":"未定"}.get(s["registration_gate"])
        if v is None:
            v = verdict(s["choices"]["new"],test_rows)
        keys = old.subset_ref(s["reference"],periods) if all(r is not None for r in s["reference"].values()) else None
        return dict(selection=s,verdict=v,added=sorted(keys-train_ref) if keys is not None else None,
                    removed=sorted(train_ref-keys) if keys is not None else None,
                    selected_changed=s.get("choices",{}).get("new")!=selection["choices"]["new"],
                    verdict_changed=v!=endpoint["verdict"])
    result["strict"] = item("strict",strict,None)
    one,thresholds = item("rule1",lambda:rules.single_rules(train,train_ref),(None,None))
    two = item("rule2",lambda:old.first_design(selection["service"]),None)
    three = item("rule3",lambda:ss.Design(two.port_plugs,two.port_kw,max([two.warehouse_kw]+[
            t["warehouse_kw"] for t in thresholds if t["warehouse_kw"] is not None])) if two else None,None)
    four,margin = item("rule4",lambda:old.margin_rule(train,ref,ledger),(None,{"status":"未完成（程序错误）"}))
    def ranked(periods):
        if len(services)!=len(GRID):
            raise ValueError("Incomplete service matrix")
        return rank(periods,services,energy)[0]
    by_week = {rules.week(p):item("week_rank/"+rules.week(p),lambda:ranked([p]),None) for p in train}
    comparisons = []
    for basis in BASES:
        def union():
            members = {l for r in by_week.values() for l in r[basis]}
            return m10_weekly_union._union([GRID[l] for l in members]) if members else None
        builds = (("rule1",one),("rule2",two),("rule3",three),("rule4",four),
                  ("weekly_union",item("weekly_union/"+basis,union,None)),("dual_site_baseline",ss.BASELINE))
        for name,d in builds:
            def comparison():
                label = d.label if d else None
                b = bill(train,d,energy[label],baseline=name=="dual_site_baseline")[basis] if label in train_ok else None
                best = [selection["bills"][l][basis] for l in selection["choices"][basis]]
                hi = [r["upper"] for r in best if r["upper"] is not None]
                premium = ([b["lower"]-min(hi),b["upper"]-min(r["lower"] for r in best)]
                           if b and b["upper"] is not None and hi else None)
                state = verdict([label],test_rows) if label in test_rows else margin.get("status","未定") if name=="rule4" else "未定"
                return dict(method=name,basis=basis,design=label,bill=b,premium=premium,test=state)
            comparisons.append(item(name+"/"+basis,comparison,dict(method=name,basis=basis,status="未完成（程序错误）")))
    tiers = item("segment_tiers",lambda:old.segment_tiers(ps,ref),None)
    nested = []
    for k in (4,6,8,10,12,14,16):
        for end in ([12,19] if k==6 else [19]):
            def window():
                choices = ranked(ps[:k])["new"]
                tail = {l:{w:services[l][w] for w in weeks[k:end]} for l in choices}
                return dict(k=k,end=end,choices=choices,verdict=verdict(choices,tail),
                            novelty=old.novelty(tiers,weeks[:k],weeks[k:end]))
            row = item(f"nested/{k}/{end}",window,None)
            if row is not None:
                nested.append(row)
    census = {}
    for name,periods in (("selection",train),("evaluation",test)):
        census[name] = item("site_classes/"+name,lambda:dict(Counter(r["site_class"] for r in
                            old.m11_mechanism.census(periods,old.subset_ref(ref,periods)))),None)
    failure = item("diagnostic",lambda:diagnostic(test,ref,{l:test_rows[l] for l in selection["choices"]["new"]}),[])
    for row in failure:
        row["prediction_one"] = bool(row["failed_segments"])
    result.update(strict=result["strict"],comparisons=comparisons,margin=margin,warehouse_thresholds=thresholds,
                  transfer={l:item("transfer/"+l,lambda:service(services[l].values()),"未完成")
                            for l in ("p1-40-w20","p1-40-w40")},predictions=failure,site_classes=census,
                  nested=nested,weekly_choices=by_week)
    detail = item("mechanism",lambda:mechanism.evaluate(train,test,selection,endpoint,result,revised=True),None)
    if detail:
        for row in failure:
            row["prediction_two"] = [v for v in detail["predictions"] if (v["design"],v["week"])==(row["design"],row["week"])]
        for row,new in zip(nested,detail["nested"],strict=True):
            row["new_demand"] = new["new_demand"]
    if errors:
        result["errors"] = errors
    return result
