"""Run the sealed cross-carrier stages, or rehearse using only released carrier-one archives."""
import argparse
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from time import perf_counter

from . import m10_evidence as evidence, m11_external_inputs as inputs, m13_gate as gate
from . import m13_projection as projection, m13_stages as stages
from .m11_external_evidence import Ledger
from .m11_external_seal import check, committed, git, put, seal
from .m11_external_run import proof_inventory
from .m12_recourse import peak_bytes
from .m13_rehearsal import Rehearsal


ORDER = ("1","2","3","4a","4b","4c")
read = inputs.read


def _commit(folder, message):
    if git(folder,"diff","--cached","--name-only").strip():
        raise ValueError("Offline index contains unrelated staged files")
    git(folder,"add","--",".")
    git(folder,"commit","-qm",message,"--",".")


class Run:
    def __init__(self, output, carriers, deadline, *, history=None, registration=None, authorization=None,
                 source=None, public_match=None, extra_prices=None, verify=False):
        if deadline.tzinfo is None:
            raise ValueError("A timezone-aware deadline is required")
        self.output, self.carriers, self.deadline = output, tuple(carriers), deadline
        self.history, self.registration, self.authorization = history, registration, authorization
        self.source, self.match, self.extra = source, public_match, extra_prices
        self.verify = verify
        self.timing = {}
        self.locations = {}
        self.sources = stages.price_sources(extra_prices)
        self.head = git(inputs.STUDY,"rev-parse","HEAD").decode().strip()

    def guard(self, carrier):
        if datetime.now(timezone.utc) >= self.deadline:
            raise TimeoutError("Original deadline reached")
        root = gate.authorize(carrier,self.registration,self.authorization,rehearsal=self.history is not None)
        if self.history is None:
            if self.output.resolve().is_relative_to(root) is False:
                raise PermissionError("Use the frozen registration's offline repository")
            lines = self.authorization.read_text(encoding="utf-8")
            authorized = re.findall(r"^授权承运人 = ([0-9]+(?:,[0-9]+){4})$",lines,re.M)
            if len(authorized)!=1 or tuple(map(int,authorized[0].split(",")))!=self.carriers:
                raise PermissionError("Explicit authorized carrier list differs")
            if self.extra is not None:
                match = re.findall(r"^补充日前价 SHA-256 = ([a-f0-9]{64})$",
                                   self.registration.read_text(encoding="utf-8"),re.M)
                if match!=[hashlib.sha256(self.extra.read_bytes()).hexdigest()]:
                    raise PermissionError("Additional price series is not frozen")

    def folder(self, c, stage, group=None):
        base = self.output/f"carrier-{c}"
        return (base/group if group else base)/stage

    def group_data(self, c):
        folder = self.folder(c,"1")
        check(folder,str(c),"1")
        return read(folder/"counts.json")

    def publish(self, folder, name, stage, data, previous, elapsed, evidence_dir=None):
        self.timing.setdefault(stage,[]).append(elapsed)
        if self.verify or (folder/"manifest.json").is_file():
            check(folder,name,stage)
            if read(folder/"manifest.json")["previous"] != previous:
                raise ValueError("Stage ancestry differs")
            for filename,value in data.items():
                if evidence._encoded(value)+b"\n" != (folder/filename).read_bytes():
                    raise ValueError("Decision or certificate inventory differs on replay")
            if set(read(folder/"manifest.json")["files"]) != set(data)|{"execution.json"}:
                raise ValueError("Unexpected sealed files")
            return
        folder.mkdir(parents=True,exist_ok=True)
        for filename,value in data.items():
            put(folder,filename,value)
        put(folder,"execution.json",dict(source_commit=self.head, seconds=elapsed, peak_bytes=peak_bytes()))
        seal(folder,name,stage,[*data,"execution.json"],previous)
        # Certificates and interrupted markers are private to this cohort.
        target = folder.parent if evidence_dir else folder
        _commit(target,"UM-R042/M13 seal " + name + " stage " + stage)

    def first(self,c):
        self.guard(c)
        start = perf_counter()
        if self.history is None and (self.folder(c,"1")/"manifest.json").is_file():
            self.group_data(c)
            return
        self.locations[c] = {}
        snapshot = (self.history.first() if self.history else
                    projection.project(self.source,c,self.registration,self.authorization,locator=self.locations[c]))
        snapshot["prices_available"] = stages.covered(snapshot["start"],self.sources)
        files = {}
        for group,g in snapshot["groups"].items():
            for field in ("roster","boundary","indices"):
                files[group+"_"+field+".json"] = g.pop(field)
        files["counts.json"] = snapshot
        self.publish(self.folder(c,"1"),str(c),"1",files,None,perf_counter()-start)

    def exposure(self):
        if self.history:
            return None
        self.guard(self.carriers[0])
        folder = self.output/"exposure"
        previous = {c:check(self.folder(c,"1"),str(c),"1") for c in self.carriers}
        if (folder/"manifest.json").exists():
            check(folder,"exposure","exposure")
            if read(folder/"manifest.json")["previous"]!={str(c):s for c,s in previous.items()}:
                raise ValueError("Exposure decision does not bind these stage-one seals")
            return read(folder/"decision.json")
        counts = {c:self.group_data(c)["vehicle_count"] for c in self.carriers}
        if self.match is None or committed(self.match)!=committed(self.registration):
            raise PermissionError("Documented public count or documented absence required after all counts seal")
        decision = read(self.match)
        if set(decision)!={"public_vehicle_count","upstream_source"} or not decision["upstream_source"]:
            raise ValueError("Upstream count provenance required")
        result = gate.exposure({1:18,**counts},decision["public_vehicle_count"])
        self.publish(folder,"exposure","exposure",{"decision.json":result,"source.json":decision},
                     {str(k):v for k,v in previous.items()},0.)
        return result

    def cohort(self,c,group,stage):
        self.guard(c)
        start = perf_counter()
        count = self.group_data(c)
        item = dict(count["groups"][group])
        group_root = self.folder(c,stage,group).parent
        first = self.folder(c,"1")
        for field in ("roster","boundary","indices"):
            item[field] = read(first/(group+"_"+field+".json"))
        name = f"{c}/{group}"
        previous = (check(first,str(c),"1") if stage=="2" else
                    check(group_root/ORDER[ORDER.index(stage)-1],name,ORDER[ORDER.index(stage)-1]))
        if self.history is None:
            previous = dict(previous=previous,exposure=check(self.output/"exposure","exposure","exposure"))
        for prior in ([first] if stage=="2" else [first, group_root/"2"]):
            if not self.history and read(prior/"execution.json")["source_commit"] != self.head:
                raise ValueError("Execution commit changed")
        full = len(item["roster"])==5
        historical = self.history is not None
        replay = self.verify or historical or (group_root/stage/"manifest.json").is_file()
        ledger = Ledger((self.history.root(group) if historical else group_root)/"evidence",self.deadline,verify=replay)
        files = {}
        try:
            if stage in ("2","3"):
                select = read(group_root/"2"/"selection.json") if stage=="3" else None
                valid = item["passed"] and count["prices_available"] and (stage=="2" or select["registration_gate"]=="passed")
                days, last = None, {}
                if valid:
                    if historical:
                        days,last = self.history.tasks(group,int(stage))
                    elif replay:
                        days = read(group_root/stage/"tasks.json")
                        last = read(group_root/stage/"last_selection_arrivals.json") if stage=="2" else {}
                    else:
                        prev = read(group_root/"2"/"last_selection_arrivals.json") if stage=="3" else {}
                        if c not in self.locations:
                            self.locations[c] = projection._locator(self.source,c)
                        days,last = projection.phase(self.source,c,self.registration,self.authorization,item,
                                                     date.fromisoformat(count["start"]),
                                                     "selection" if stage=="2" else "evaluation",prev,
                                                     locator=self.locations[c])
                    files["tasks.json"] = days
                periods = stages.periods(days,self.sources) if days else []
                if stage=="2":
                    stored = None
                    if historical:
                        stored = self.history.ingredients(group)
                    elif replay and valid:
                        lock = read(group_root/stage/"lock.json")
                        stored = lock["weeks"] if lock else None
                    result, lock = stages.selection(periods,ledger,full,stored)
                    files.update({"selection.json":result,"lock.json":lock,"last_selection_arrivals.json":last})
                    compare = dict(selection=result,lock=lock)
                else:
                    result = stages.primary(periods,select,ledger,full)
                    files.update({"primary.json":result,"counts_for_report.json":stages.cohort_row(full,select,result)})
                    compare = {"primary":result}
            else:
                select = read(group_root/"2"/"selection.json")
                endpoint = read(group_root/"3"/"primary.json")
                passed = endpoint.get("registration_gate")=="passed"
                result = stages.fourth(stage,group,
                    read(group_root/"2"/"tasks.json") if passed and stage=="4c" else None,
                    read(group_root/"3"/"tasks.json") if passed else None,item["boundary"],select,endpoint,
                    read(group_root/"2"/"lock.json"),ledger,
                    self.history.topup if historical else group_root/"topup",self.sources,
                    earlier=read(group_root/"4a"/"result.json") if stage=="4b" else None,
                    replay=replay,deadline=self.deadline,
                    historical=self.history.historical() if historical and passed and stage in ("4a","4b") else None)
                files["result.json"] = result
                compare = result
            files["proofs.json"] = proof_inventory(ledger)
        finally:
            ledger.close()
        if historical:
            self.history.compare(group,stage,json.loads(evidence._encoded(compare)))
        self.publish(group_root/stage,name,stage,files,previous,perf_counter()-start,evidence_dir=True)

    def all(self):
        if self.history:
            if self.carriers != (1,):
                raise PermissionError("Rehearsal is restricted to carrier one")
        elif len(self.carriers)!=5 or self.carriers!=tuple(sorted(set(self.carriers))) or 1 in self.carriers:
            raise ValueError("Five distinct external carriers in source-number order required")
        for c in self.carriers:
            self.first(c)
        decision = self.exposure()
        rosters = [(c,g,len(read(self.folder(c,"1")/(g+"_roster.json"))))
                   for c in self.carriers for g in sorted(self.group_data(c)["groups"],key=lambda x:int(x.split("-")[0]))]
        for full in (True,False):
            groups = [(c,g) for c,g,n in rosters if (n==5)==full]
            for stage in ORDER[1:]:
                for c,g in groups:
                    self.cohort(c,g,stage)
        if not self.history:
            rows = {c:[read(self.folder(c,"3",g)/"counts_for_report.json") for k,g,n in rosters if k==c]
                    for c in self.carriers}
            parents = {f"{c}/{g}":check(self.folder(c,"4c",g),f"{c}/{g}","4c") for c,g,n in rosters}
            self.publish(self.output/"summary","summary","summary",{"result.json":gate.summarize(rows,decision)},parents,0.)
        return dict(seconds={s:sum(v) for s,v in self.timing.items()},peak_bytes=peak_bytes())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--deadline",type=datetime.fromisoformat,required=True)
    p.add_argument("--carrier",type=int,action="append",required=True)
    p.add_argument("--rehearse-from",type=Path)
    p.add_argument("--registration",type=Path)
    p.add_argument("--authorization",type=Path)
    p.add_argument("--source",type=Path)
    p.add_argument("--public-match",type=Path)
    p.add_argument("--extra-prices",type=Path)
    p.add_argument("--verify",action="store_true")
    args = p.parse_args()
    if args.rehearse_from:
        if args.carrier!=[1] or any((args.source,args.registration,args.authorization,args.public_match,args.extra_prices)):
            p.error("Rehearsal takes only released carrier-one archives")
        history = Rehearsal(args.rehearse_from,1)
    else:
        history = None
    run = Run(args.output,args.carrier,args.deadline,history=history,source=args.source,
              registration=args.registration,authorization=args.authorization,public_match=args.public_match,
              extra_prices=args.extra_prices,verify=args.verify)
    print(json.dumps(run.all(),sort_keys=True))


if __name__ == "__main__":
    main()

