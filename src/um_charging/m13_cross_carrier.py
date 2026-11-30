"""Run the sealed cross-carrier stages, or rehearse using only released carrier-one archives."""
import argparse
import ctypes
from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
import re
from time import perf_counter
from contextlib import nullcontext
from unittest.mock import patch
import os

from . import m10_evidence as evidence, m11_external_inputs as inputs, m13_gate as gate, site_sizing as ss
from . import m13_projection as projection, m13_stages as stages, m13_reporting, m13_solver
from .m11_external_evidence import Ledger
from .m11_external_seal import check, digest, git, put, seal
from .m11_external_run import proof_inventory
from .m12_recourse import peak_bytes
from .m13_rehearsal import Rehearsal


ORDER = ("1","2","3","4a","4b","4c")
read = inputs.read


def _commit(folder, message, paths):
    if git(folder,"diff","--cached","--name-only").strip():
        raise ValueError("Offline index contains unrelated staged files")
    git(folder,"add","--",*paths)
    git(folder,"commit","-qm",message,"--",*paths)


def _workers(peak):
    # Start from observed resident memory rather than an absolute RAM gate.
    if os.name=="nt":
        stats = (ctypes.c_ulonglong*8)()
        ctypes.cast(stats,ctypes.POINTER(ctypes.c_ulong))[0] = ctypes.sizeof(stats)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stats)):
            raise OSError("Cannot measure free memory")
        available = stats[2]
    else:
        available = os.sysconf("SC_AVPHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
    return available,min(8,max(1,available//(2*peak)))


class StageLedger(Ledger):
    def __init__(self,folder,deadline,verify=False):
        super().__init__(folder,deadline,verify,worker=m13_solver.weekly_work)

    def batch(self,pairs):
        try:
            return super().batch(pairs)
        except ss.fc.StudyLimit:
            pending = {evidence._hash(spec):spec for _,spec in pairs
                       if not (self.folder/"starts"/(evidence._hash(spec)+".json")).is_file()}
            name = "unstarted-"+evidence._hash(pending)+".json"
            put(self.folder,name,pending)
            raise


class Run:
    def __init__(self, output, carriers, deadline, *, history=None, registration=None, authorization=None,
                 source=None, verify=False):
        if deadline.tzinfo is None:
            raise ValueError("A timezone-aware deadline is required")
        self.output, self.carriers, self.deadline = output, tuple(carriers), deadline
        self.history, self.registration, self.authorization = history, registration, authorization
        self.source = source
        self.verify = verify
        self.timing = {}
        self.locations = {}
        self.formal_authorized = False
        self.planned_stages = []
        self.sources = stages.price_sources()
        self.head = git(gate.STUDY,"rev-parse","HEAD").decode().strip()

    def guard(self, carrier):
        if datetime.now(timezone.utc) >= self.deadline:
            raise TimeoutError("Original deadline reached")
        root = gate.authorize(carrier,self.registration,self.authorization,rehearsal=self.history is not None)
        if self.history is None:
            if self.output.resolve().is_relative_to(root) is False:
                raise PermissionError("Use the frozen registration's offline repository")
            self.formal_authorized = True

    def folder(self, c, stage, group=None):
        base = self.output/f"carrier-{c}"
        return (base/group if group else base)/stage

    def group_data(self, c):
        folder = self.folder(c,"1")
        check(folder,str(c),"1")
        if read(folder/"execution.json")["source_commit"]!=self.head:
            raise ValueError("Stage-one execution commit differs")
        return read(folder/"counts.json")

    def publish(self, folder, name, stage, data, previous, elapsed, evidence_dir=None):
        self.timing.setdefault(stage,[]).append(elapsed)
        def content(filename,value):
            return (value.encode("utf-8") if filename.endswith(".md") else evidence._encoded(value)) + b"\n"
        if self.verify or (folder/"manifest.json").is_file():
            check(folder,name,stage)
            if read(folder/"manifest.json")["previous"] != previous:
                raise ValueError("Stage ancestry differs")
            for filename,value in data.items():
                if content(filename,value) != (folder/filename).read_bytes():
                    raise ValueError("Decision or certificate inventory differs on replay")
            if set(read(folder/"manifest.json")["files"]) != set(data)|{"execution.json"}:
                raise ValueError("Unexpected sealed files")
            return
        folder.mkdir(parents=True,exist_ok=True)
        for filename,value in data.items():
            if filename.endswith(".md"):
                raw = content(filename,value)
                if (folder/filename).is_file():
                    if (folder/filename).read_bytes()!=raw:
                        raise ValueError("Conflicting partial report")
                else:
                    evidence._publish(folder/filename,raw)
            else:
                put(folder,filename,value)
        put(folder,"execution.json",dict(source_commit=self.head, seconds=elapsed, peak_bytes=peak_bytes()))
        seal(folder,name,stage,[*data,"execution.json"],previous)
        # Certificates and interrupted markers are private to this cohort.
        target = folder.parent if evidence_dir else folder
        paths = [folder.name] if evidence_dir else [*data,"execution.json","manifest.json"]
        if evidence_dir:
            paths.extend(p for p in ("evidence","topup") if any(f.is_file() for f in (target/p).rglob("*")))
        _commit(target,"Seal " + name + " stage " + stage,paths)

    def first(self,c):
        self.guard(c)
        start = perf_counter()
        if self.history is None and (self.folder(c,"1")/"manifest.json").is_file():
            self.group_data(c)
            return
        if self.history is None and self.verify:
            raise ValueError("No sealed counts to verify")
        self.locations[c] = {}
        try:
            snapshot = (self.history.first() if self.history else
                        projection.project(self.source,c,self.registration,self.authorization,locator=self.locations[c]))
        except (ss.fc.StudyLimit,TimeoutError,PermissionError):
            raise
        except Exception as exc:
            if self.history:
                raise
            error = dict(type=type(exc).__name__,stage="1",message="源记录格式不符",
                         field=exc.field if isinstance(exc,projection.SourceFieldError) else None)
            snapshot = dict(carrier=c,vehicle_count=None,groups={},start=None,different_calendar=False,
                            status="不可评（源记录格式不符）",error=error)
        snapshot["prices_available"] = (not snapshot["different_calendar"]
                                        and stages.covered(snapshot["start"],self.sources))
        files = {}
        for group,g in snapshot["groups"].items():
            for field in ("roster","boundary","indices"):
                value = g.pop(field)
                if not snapshot["different_calendar"]:
                    files[group+"_"+field+".json"] = value
        files["counts.json"] = snapshot
        self.publish(self.folder(c,"1"),str(c),"1",files,None,perf_counter()-start)

    def exposure(self):
        if self.history:
            return None
        self.guard(None)
        folder = self.output/"exposure"
        previous = {c:check(self.folder(c,"1"),str(c),"1") for c in self.carriers}
        if (folder/"manifest.json").exists():
            check(folder,"exposure","exposure")
            if read(folder/"manifest.json")["previous"]!={str(c):s for c,s in previous.items()}:
                raise ValueError("Exposure decision does not bind these stage-one seals")
            return read(folder/"decision.json")
        counts = {c:self.group_data(c)["vehicle_count"] for c in self.carriers}
        matches = re.findall(r"^公开车队 3 车辆数 = ([1-9][0-9]*)$",self.registration.read_text(encoding="utf-8"),re.M)
        if len(matches)!=1:
            raise ValueError("Exactly one frozen public count required")
        public_count = int(matches[0])
        result = gate.exposure({1:18,**counts},public_count)
        self.publish(folder,"exposure","exposure",{"decision.json":result,"source.json":{"public_vehicle_count":public_count}},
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
        if not historical and (not full or stage.startswith("4")):
            # All complete groups across all carriers must have committed primary
            # endpoints before secondary evidence, including the smaller groups.
            previous["all_primary"] = check(self.output/"primary_seals","primary_seals","3")
        replay = self.verify or historical or (group_root/stage/"manifest.json").is_file()
        if not historical and (group_root/stage/"manifest.json").is_file():
            folder = group_root/stage
            frozen = read(folder/"result.json") if stage.startswith("4") else {}
            partial = frozen.get("secondary",{}).get("errors") or any(
                "error" in row for row in frozen.get("by_design",{}).values())
            if partial or (folder/"error.json").is_file():
                check(folder,name,stage)
                if read(folder/"manifest.json")["previous"]!=previous:
                    raise ValueError("Error outcome ancestry differs")
                for key,value in read(folder/"proofs.json").items():
                    if isinstance(value,dict):
                        path = group_root/"evidence"/"starts"/(key+".json")
                        expected = value["interrupted"]
                    else:
                        path = group_root/"evidence"/"certificates"/(key+".json.gz")
                        expected = value
                    if digest(path.read_bytes())!=expected:
                        raise ValueError("Partial stage certificate changed")
                for row in frozen.get("by_design",{}).values():
                    for key,value in row.get("proofs",{}).items():
                        cert = group_root/"topup"/(key+".json.gz")
                        path = cert if cert.is_file() else group_root/"topup"/"starts"/(key+".json")
                        if digest(path.read_bytes())!=value:
                            raise ValueError("Partial top-up certificate changed")
                return
        ledger = StageLedger((self.history.root(group) if historical else group_root)/"evidence",self.deadline,verify=replay)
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
                        stored = lock.get("weeks") if lock else None
                    if replay and not historical and valid and lock and "error" in lock:
                        result = stages.study.annotate(stages.study.select(periods,ledger,primary=full))
                    else:
                        result, lock = stages.selection(periods,ledger,full,stored,strict=historical or self.verify)
                    files.update({"selection.json":result,"lock.json":lock,"last_selection_arrivals.json":last})
                    compare = dict(selection=result,lock=lock)
                else:
                    result = stages.primary(periods,select,ledger,full)
                    if select["registration_gate"]=="program_error":
                        result = dict(verdict="未定",reason="程序错误",registration_gate="program_error")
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
                    historical=self.history.historical() if historical and passed and stage in ("4a","4b") else {} if historical else None)
                files["result.json"] = result
                compare = result
        except (ss.fc.StudyLimit,TimeoutError,PermissionError):
            raise
        except Exception as exc:
            if replay:
                raise
            error = dict(type=type(exc).__name__,stage=stage,message="程序错误")
            files = {k:v for k,v in files.items() if k=="tasks.json"}
            files["error.json"] = error
            if stage=="2":
                files.update({"selection.json":dict(registration_gate="program_error",reason="程序错误"),
                              "lock.json":None,"last_selection_arrivals.json":{}})
            elif stage=="3":
                result = dict(verdict="未定",registration_gate="program_error",reason="程序错误")
                files.update({"primary.json":result,"counts_for_report.json":stages.cohort_row(full,select,result)})
            else:
                files["result.json"] = dict(status="未完成（程序错误）",error=error)
        finally:
            ledger.close()
        if not replay:
            unstarted = sorted(label for label in ledger.used if not
                               (ledger.folder/"starts"/(label+".json")).is_file() and not
                               (ledger.folder/"certificates"/(label+".json.gz")).is_file())
            if unstarted:
                files["unstarted.json"] = unstarted
                ledger.used.difference_update(unstarted)
        files["proofs.json"] = proof_inventory(ledger)
        if historical:
            self.history.compare(group,stage,json.loads(evidence._encoded(compare)))
        self.publish(group_root/stage,name,stage,files,previous,perf_counter()-start,evidence_dir=True)

    def all(self, *, counts_only=False):
        if self.history:
            if self.carriers != (1,):
                raise PermissionError("Rehearsal is restricted to carrier one")
        else:
            self.guard(None)
            config = self.output/"resources"
            if (config/"manifest.json").is_file():
                check(config,"resources","resources")
                self.workers = read(config/"workers.json")["workers"]
            else:
                if self.verify:
                    raise ValueError("Missing launch resource seal")
                peak, = re.findall(r"^求解子进程峰值字节 = ([1-9][0-9]*)$",(self.registration.parent/"APPENDIX_RULES_M13.md").read_text(encoding="utf-8"),re.M)
                available,self.workers = _workers(int(peak))
                self.publish(config,"resources","resources",{"workers.json":dict(workers=self.workers,
                             available_bytes=available,child_peak_bytes=int(peak),first_deadline=self.deadline.isoformat())},None,0.)
            if not self.verify:
                launch = dict(source_commit=self.head,deadline=self.deadline.isoformat(),workers=self.workers,
                              started=(self.deadline-timedelta(hours=12)).isoformat())
                directory = self.output/"launches"
                directory.mkdir(parents=True,exist_ok=True)
                name = evidence._hash(launch)+".json"
                if not (directory/name).exists():
                    put(directory,name,launch)
                    _commit(directory,"Record execution window",[name])
            directory = self.output/"carrier_order"
            if (directory/"manifest.json").is_file():
                check(directory,"carrier_order","order")
                actual = read(directory/"order.json")
            else:
                if self.verify:
                    raise ValueError("No sealed carrier order to verify")
                actual = projection.discover(self.source,self.registration,self.authorization)
                self.publish(directory,"carrier_order","order",{"order.json":actual},None,0.)
            if self.carriers and self.carriers!=tuple(actual):
                raise ValueError("Carrier ordering differs from the authorized frozen population")
            self.carriers = tuple(actual)
        for c in self.carriers:
            self.first(c)
        if counts_only:
            return dict(counts_sealed=len(self.carriers))
        decision = self.exposure()
        rosters = [(c,g,len(read(self.folder(c,"1")/(g+"_roster.json"))))
                   for c in self.carriers if not self.group_data(c)["different_calendar"] for g in sorted(self.group_data(c)["groups"],key=lambda x:int(x.split("-")[0]))]
        self.planned_stages = [self.folder(c,s,g) for c,g,_ in rosters for s in ORDER[1:]]
        for full in (True,False):
            groups = [(c,g) for c,g,n in rosters if (n==5)==full]
            for stage in ORDER[1:]:
                for c,g in groups:
                    scope = nullcontext() if self.history or self.verify else patch.object(evidence,"WORKERS",self.workers)
                    with scope:
                        self.cohort(c,g,stage)
                if full and stage=="3" and self.history is None:
                    seals = {f"{c}/{g}":check(self.folder(c,"3",g),f"{c}/{g}","3") for c,g in groups}
                    primary = self.tally(groups,decision)
                    self.publish(self.output/"primary_seals","primary_seals","3",
                                 {"primary.json":seals,"counts.json":primary,"REPORT_zh.md":m13_reporting.report(primary)},seals,0.)
        if not self.history:
            parents = {f"{c}/{g}":check(self.folder(c,"4c",g),f"{c}/{g}","4c") for c,g,n in rosters}
            summary = self.tally([(c,g) for c,g,_ in rosters],decision)
            method_results = [(c,g,n,read(self.folder(c,"3",g)/"counts_for_report.json"),
                               read(self.folder(c,"4b",g)/"result.json")) for c,g,n in rosters]
            summary["methods"] = m13_reporting.method_counts(method_results,decision)
            summary["method_details"] = m13_reporting.method_details(method_results)
            self.publish(self.output/"summary","summary","summary",
                         {"result.json":summary,"REPORT_zh.md":m13_reporting.report(summary)},parents,0.)
        return dict(seconds={s:sum(v) for s,v in self.timing.items()},peak_bytes=peak_bytes())

    def tally(self, groups, decision):
        rows = {c:[read(self.folder(c,"3",g)/"counts_for_report.json") for k,g in groups if k==c] for c in self.carriers}
        for c in self.carriers:
            counts = self.group_data(c)
            if counts["different_calendar"]:
                for group in counts["groups"]:
                    low,high = map(int,group.split("-"))
                    rows[c].append(dict(full=high-low==4,gate_pass=False,verdict="不可评",
                                        reason="日历不同，无冻结电价"))
        summary = gate.summarize(rows,decision)
        summary["calendar_excluded"] = [c for c in self.carriers if self.group_data(c)["different_calendar"]]
        summary["source_errors"] = [c for c in self.carriers if "error" in self.group_data(c)]
        summary["exposure"] = decision
        return summary


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    limit = p.add_mutually_exclusive_group(required=True)
    limit.add_argument("--deadline",type=datetime.fromisoformat)
    limit.add_argument("--hours",choices=(12,),type=int)
    p.add_argument("--carrier",type=int,action="append",default=[])
    p.add_argument("--counts-only",action="store_true")
    p.add_argument("--rehearse-from",type=Path)
    p.add_argument("--rehearse-source",action="store_true")
    p.add_argument("--registration",type=Path)
    p.add_argument("--authorization",type=Path)
    p.add_argument("--source",type=Path)
    p.add_argument("--verify",action="store_true")
    args = p.parse_args()
    m13_solver.initialize()
    if not args.rehearse_from and not args.verify and args.hours!=12:
        p.error("Formal execution requires a twelve-hour launch window")
    if args.hours:
        args.deadline = datetime.now(timezone.utc)+timedelta(hours=args.hours)
    if args.rehearse_from:
        if args.carrier!=[1] or any((args.registration,args.authorization)) or bool(args.source)!=args.rehearse_source:
            p.error("Rehearsal takes only released carrier-one archives")
        history = Rehearsal(args.rehearse_from,1)
        if args.rehearse_source:
            if datetime.now(timezone.utc)>=args.deadline or git(inputs.STUDY,"status","--porcelain").strip():
                raise ValueError("Use the clean preparation commit before the deadline")
            result = history.real_first(args.source,1)
            result["source_commit"] = git(inputs.STUDY,"rev-parse","HEAD").decode().strip()
            args.output.mkdir(parents=True,exist_ok=True)
            put(args.output,"source_rehearsal.json",result)
            print(json.dumps(result,sort_keys=True))
            return
    else:
        if args.rehearse_source:
            p.error("Source rehearsal requires carrier one and its sealed archive")
        history = None
    run = Run(args.output,args.carrier,args.deadline,history=history,source=args.source,
              registration=args.registration,authorization=args.authorization,verify=args.verify)
    try:
        print(json.dumps(run.all(counts_only=args.counts_only),sort_keys=True))
    except (ss.fc.StudyLimit,TimeoutError) as exc:
        if not args.verify and run.formal_authorized and args.output.is_dir():
            markers = [p.relative_to(args.output).as_posix() for p in args.output.rglob("starts/*.json")]
            inventories = [p.relative_to(args.output).as_posix() for p in args.output.rglob("unstarted-*.json")]
            payload = dict(deadline=args.deadline.isoformat(),reason=str(exc),started=sorted(markers),
                           pending_requests=sorted(inventories),unsealed_stages=[
                               p.relative_to(args.output).as_posix() for p in run.planned_stages
                               if not (p/"manifest.json").is_file()],
                           sealed=sorted(p.relative_to(args.output).as_posix() for p in args.output.rglob("manifest.json")))
            put(args.output,"checkpoint-"+evidence._hash(payload)+".json",payload)
        raise


if __name__ == "__main__":
    main()

