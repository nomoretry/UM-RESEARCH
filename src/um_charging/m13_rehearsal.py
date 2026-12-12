"""References and read-only regression checks for the authorized carrier-one rehearsal."""
import math

from . import m11_external_inputs as inputs, m11_external_study as study, m12_recourse as topup
from .m11_external_seal import check, committed
from .m13_gate import authorize, group_rosters


HISTORY = {"1-5":"rehearsal/1-5", "6-10":"formal/6-10", "11-15":"formal/11-15", "16-18":"formal/16+"}
read = inputs.read


def require(match, what):
    if not match:
        raise ValueError("STOP: carrier-one rehearsal differs: " + what)


class Rehearsal:
    def __init__(self, runs, carrier):
        authorize(carrier, rehearsal=True)
        self.base = runs/"20261125_m11_external_open"
        self.topup = runs/"20261128_r039_model_recourse"/"main"
        self.e_file = runs/"20261130_r041_method_e"/"selection_locked.json"
        self.source = "本次没有从共享源文件重建计数"

    def root(self, group):
        return self.base/HISTORY[group]

    def historical(self):
        return {(r["group"],r["design"],r["week"]):r for r in topup.plan() if r["stage"] == "stage3"}

    def check_stage(self, group, stage):
        root = self.root(group)
        digest = check(root/f"stage{stage}", root.name, stage)
        previous = read(root/f"stage{stage}"/"manifest.json")["previous"]
        require(previous==(check(root/f"stage{stage-1}",root.name,stage-1) if stage>1 else None), "archived ancestry")
        return digest

    def first(self):
        groups, weekly = {}, {}
        public = read(inputs.STUDY/"external_test.json")["report_details"]["weekly_complete_days"]
        for group in HISTORY:
            sha = self.check_stage(group,1)
            folder = self.root(group)/"stage1"
            counts = read(folder/"counts.json")
            roster = read(folder/"roster.json")
            indices = {p: read(folder/(p+"_index.json")) for p in ("selection","evaluation")}
            require({w["week"]:w["complete"] for w in counts["weeks"]}==public[group], "weekly counts")
            for w in counts["weeks"]:
                weekly[w["week"]] = weekly.get(w["week"],0)+w["complete"]
            groups[group] = dict(**counts, roster=roster, indices=indices, boundary=read(folder/"boundary.json"),
                                 source_manifest=sha)
        flat = [v for g in groups.values() for v in g["roster"]]
        require(len(set(flat))==18 and group_rosters(flat)=={k:g["roster"] for k,g in groups.items()}, "numeric ranks")
        return dict(carrier=1, vehicle_count=18, start="2021-09-27", different_calendar=False,
                    complete_by_week=weekly, groups=groups, provenance=self.source)

    def real_first(self, path, carrier):
        """Rebuild carrier one's stage one, then compare each indexed physical record."""
        authorize(carrier,rehearsal=True)
        if carrier!=1:
            raise PermissionError("Only the development carrier may rehearse")
        from . import m13_projection as projection
        import hashlib
        with path.open("rb") as stream:
            require(hashlib.file_digest(stream,"sha256").hexdigest()==inputs.preparation().SHA256,"source digest")
        locator = {}
        rebuilt = projection._project(path,carrier,locator)
        stored = self.first()
        require(rebuilt["vehicle_count"]==stored["vehicle_count"] and rebuilt["complete_by_week"]==stored["complete_by_week"]
                and set(rebuilt["groups"])==set(stored["groups"]), "carrier counts or rank intervals")
        summary = {}
        for group,item in rebuilt["groups"].items():
            prior = stored["groups"][group]
            for key in ("roster","weeks","selection","evaluation","boundary","passed"):
                require(item[key]==prior[key],"stage-one "+key)
            sizes = {}
            for phase,section in item["indices"].items():
                expected = prior["indices"][phase]
                physical = [[locator[i][1],locator[i][2],sha] for i,sha in section["records"]]
                require(physical==expected["records"] and section["crossing"]==expected["crossing"],
                        "phase-scoped source record identity")
                require(all(locator[i][0]==expected["header"] for i,_ in section["records"]),"source header")
                sizes[phase] = len(physical)
            summary[group] = dict(weeks=len(item["weeks"]),complete=[item["selection"],item["evaluation"]],
                                  indexed_rows=sizes,sites=item["sites"],source_manifest=prior["source_manifest"])
        return dict(carrier=carrier,vehicles=rebuilt["vehicle_count"],groups=summary,matched=True)

    def tasks(self, group, stage):
        self.check_stage(group, stage)
        folder = self.root(group)/f"stage{stage}"
        return (read(folder/"tasks.json") if (folder/"tasks.json").is_file() else None,
                read(folder/"last_selection_arrivals.json") if (folder/"last_selection_arrivals.json").is_file() else {})

    def ingredients(self, group):
        committed(self.e_file)
        return read(self.e_file).get(group,{}).get("selection")

    def compare(self, group, stage, data):
        root = self.root(group)
        if stage=="2":
            old = read(root/"stage2"/"selection.json")
            require(old == data["selection"], "selection certificates and bills")
            if data["lock"] is not None:
                require(data["lock"]["choices"] == read(self.e_file)[group]["choices"], "selection-only lock")
            return
        if stage=="3":
            old = read(root/"stage3"/"primary.json")
            actual = data["primary"]
            require(old==actual, "primary and failure bounds")
            if group=="16-18":
                require(actual["verdict"]=="不可评", "partial group gate")
                return
            public = read(inputs.STUDY/"external_designs.json")["cohorts"][group]
            result = read(root/"stage2"/"selection.json")
            counts = read(root/"stage1"/"counts.json")
            require([counts["selection"],counts["evaluation"]] == public["complete_days"], "complete days")
            n = [sum(len(w) for w in v["reference"].values()) for v in (result,actual)]
            require(n == public["registered_days"] and actual["verdict"]=="未守住", "registered days and verdict")
            require(actual["choices"]==[public["selected"]], "primary minimum")
            chosen = public["selected"]
            for basis in study.BASES:
                b = result["bills"][chosen][basis]
                require([b["lower"],b["upper"]]==public["designs"][chosen]["selection_bill"][basis], "bill interval")
            got = [(seg["days"],seg["detail"]["cause"],seg["detail"]["high_kwh"],seg["deficit_kwh"])
                   for row in actual["diagnostics"] for seg in row["failed_segments"]]
            expected = [s for s in read(inputs.STUDY/"external_segments.json")["segments"] if s["cohort"]==group]
            require(len(got)==len(expected),"number of failed segments")
            for (days,cause,hi,gap),s in zip(sorted(got),sorted(expected,key=lambda x:x["dates"]),strict=True):
                require([d for d,_ in days]==s["dates"] and cause==s["constraint"]
                        and abs(hi-s["upper_kwh"])<1e-6 and abs(gap-s["deficit_kwh"])<1e-6,"failed segment")
            return
        if stage=="4c":
            self.check_stage(group,4)
            stored = read(root/"stage4"/"secondary.json")
            if group=="1-5":
                stored = {k:v for k,v in stored.items() if k not in ("f40_check","f40_diagnosis")}
            require(stored==data.get("secondary", data), "M11 secondary")
            return
        if "by_method" not in data:
            require(group=="16-18" and data["verdict"]=="不可评", "skipped secondary")
            return
        original = read(inputs.STUDY/"sizing_rules_dev.json")["cohorts"][group]["choices"]
        rec = read(inputs.STUDY/"recourse_requirement.json")["cohorts"][group]["test_designs"]
        for method,row in data["by_method"].items():
            label = row["choice"]["design"]
            old = original[method]
            require(label==old["design"], "rehearsal design")
            observed = data["by_design"][label]
            for field, key in (("events","seven_week_events"),("battery_kwh","seven_week_battery_kwh")):
                require(all(math.isclose(a,b,abs_tol=1e-7,rel_tol=0) for a,b in
                            zip(observed[field],rec[label][key],strict=True)), "recourse bounds")
            require({"守住":"held","未守住":"failed","未定":"undetermined"}[observed["outcome"]]==old["evaluation"]["outcome"],
                    "rehearsal service")
            require([c["annual"] for c in row["costs"] if c["price"]==.4]==old["evaluation"]["total_costs"],
                    "rehearsal annual costs")

