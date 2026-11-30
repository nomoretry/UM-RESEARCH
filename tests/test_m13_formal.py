"""Synthetic rehearsals of the complete release and stage orchestration."""
import csv
from datetime import date, datetime, timedelta, timezone
import json
import sys

import pytest

from um_charging import m13_cross_carrier as run
from um_charging import m13_gate as gate, m13_projection as projection, m13_stages as stages
from um_charging.m11_external_seal import digest, git, put, seal


def repository(path):
    path.mkdir()
    git(path, "init", "-q")
    for name, value in (("user.name", "Fixture"), ("user.email", "test@invalid.test"),
                        ("core.autocrlf", "false"), ("commit.gpgsign", "false")):
        git(path, "config", name, value)
    return path


def commit(path, message):
    git(path, "add", ".")
    git(path, "commit", "-qm", message)
    return git(path, "rev-parse", "HEAD").decode().strip()


def temporary_release(tmp_path, monkeypatch):
    code = repository(tmp_path/"software")
    offline = repository(tmp_path/"offline")
    source = code/"src/um_charging/m13_gate.py"
    source.parent.mkdir(parents=True)
    source.write_bytes(b'FROZEN_SHA256 = ""\n')
    prepared = commit(code, "Prepare fixture")
    registration = offline/"PREREG_M13.md"
    lines = ["执行代码 P = "+prepared, "公开车队 3 车辆数 = 12"]
    for name in ("EXECUTION_PLAN_M13.md", "APPENDIX_RULES_M13.md"):
        file = offline/name
        contents = "求解子进程峰值字节 = 1000000000\n" if name=="APPENDIX_RULES_M13.md" else name
        file.write_bytes(contents.encode())
        lines.append(name+" SHA-256 = "+digest(file.read_bytes()))
    registration.write_bytes(("\n".join(lines)+"\n").encode())
    frozen = digest(registration.read_bytes())
    source.write_bytes(source.read_bytes().replace(b'""', ('"'+frozen+'"').encode()))
    head = commit(code, "Bind fixture")
    authorization = offline/"OPENING_AUTHORIZATION.md"
    lines = [frozen, "授权承运人 = 承运人1以外全部承运人", "同意原话 = 运行合成例", "同意时间 = 2026-01-01T00:00:00+00:00"]
    for name, label in (("review", "冷读通过记录"), ("proof", "区块证明核验记录")):
        artifact = offline/(name+".txt")
        artifact.write_bytes(name.encode())
        put(offline,name+".json",dict(registration_sha256=frozen,passed=True,artifact=artifact.name,sha256=digest(artifact.read_bytes())))
        lines.append(label+" = "+name+".json")
    rehearsal = offline/"regression"
    manifests = {}
    for ranks, stage in [(None,"1")]+[(g,s) for g in ("1-5","6-10","11-15","16-18") for s in run.ORDER[1:]]:
        folder = rehearsal/"carrier-1"
        if ranks:
            folder = folder/ranks
        folder = folder/stage
        folder.mkdir(parents=True)
        put(folder,"execution.json",dict(source_commit=head))
        manifests[folder.relative_to(rehearsal).as_posix()] = seal(
            folder, "1/"+ranks if ranks else "1",stage,["execution.json"],None)
    put(offline,"replay.json",dict(execution_commit=head,synthetic_isolation_passed=True,
        fresh_replay_passed=True,rehearsal_directory=rehearsal.name,manifests=manifests))
    lines.append("最终彩排记录 = replay.json")
    authorization.write_bytes(("\n".join(lines)+"\n").encode())
    commit(offline,"Record fixtures")
    monkeypatch.setattr(gate,"STUDY",code)
    monkeypatch.setattr(gate,"FROZEN_SHA256",frozen)
    return offline, registration, authorization


HEADER = ("vehicle_id","track_id","freight_forwarder","start_time","stop_time","home_base","industrial_area","energy_consumption_kwh")


def make_source(path, sizes, *, active=False):
    with path.open("w",encoding="utf-8",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(HEADER)
        track = 0
        for carrier, size in sizes.items():
            for v in range(size):
                days = [date(2023,4,3)]
                if active and carrier in (17,41):
                    days = [date(2021,9,27)+timedelta(days=i) for i in range(14)]
                    days += [date(2021,12,20)+timedelta(days=i) for i in range(6)]
                if carrier==71:
                    days = [date(2021,10,4)]
                for day in days:
                    for hour in (9,15):
                        track += 1
                        start = f"{day}T{hour:02}:00:00+01:00" if carrier!=83 else "invalid private timestamp"
                        writer.writerow([v+1,track,carrier,start,f"{day}T{hour+1:02}:00:00+01:00",
                                         str(hour==9),str(hour==15),0])


@pytest.mark.parametrize("sizes,matches", [({17:5,41:5,71:1,83:1,95:1,97:1},[]),
                                          ({17:12,41:1},[17]),({17:12,41:12},[17,41])])
def test_formal_opening_stages_and_resume(tmp_path,monkeypatch,sizes,matches):
    offline,registration,authorization = temporary_release(tmp_path,monkeypatch)
    path = tmp_path/"synthetic.csv"
    active = not matches
    make_source(path,sizes,active=active)
    monkeypatch.setattr(projection.preparation(),"SHA256",digest(path.read_bytes()))
    output = offline/"results"
    argv = ["m13", "--source", str(path), "--registration",str(registration),
            "--authorization",str(authorization),"--output",str(output),"--hours","12"]
    monkeypatch.setattr(sys,"argv",argv)
    original = stages.selection
    if active:
        from um_charging import m11_external_secondary
        def failing_margin(*args):
            raise ArithmeticError("private row contents")
        monkeypatch.setattr(m11_external_secondary,"margin_rule",failing_margin)
        interrupted = []
        def faults(periods, ledger, *args, **kwargs):
            if "carrier-17" in ledger.folder.parts:
                if not interrupted:
                    interrupted.append(True)
                    raise run.ss.fc.StudyLimit("Synthetic deadline")
                raise ArithmeticError("private row contents")
            return original(periods,ledger,*args,**kwargs)
        monkeypatch.setattr(stages,"selection",faults)
        with pytest.raises(run.ss.fc.StudyLimit):
            run.main()
        checkpoint, = output.glob("checkpoint-*.json")
        assert "carrier-17/1-5/2" in json.loads(checkpoint.read_bytes())["unsealed_stages"]
        resource_before = (output/"resources/manifest.json").read_bytes()
    run.main()
    read = lambda name: json.loads((output/name).read_bytes())
    assert read("carrier_order/order.json")==sorted(sizes)
    decision = read("exposure/decision.json")
    assert decision["matches"]==matches and decision["external_carriers"]==len(sizes)
    assert decision["sum_of_counts"]==(None if active else 18+sum(sizes.values()))
    assert decision["agrees"] is (None if active else False)
    summary = read("summary/result.json")
    assert str(17) in summary["by_carrier"] and len(summary["leave_one_out"])==(len(sizes) if active else 0)
    assert (output/"primary_seals/REPORT_zh.md").is_file()
    if active:
        assert (output/"resources/manifest.json").read_bytes()==resource_before
        assert read("carrier-83/1/counts.json")["error"]["field"]=="start_time"
        assert read("carrier-17/1-5/3/primary.json")["verdict"]=="未定"
        assert read("carrier-71/1-1/3/primary.json")["verdict"]=="不可评"
        assert read("carrier-41/1-5/2/selection.json")["registration_gate"]=="passed"
        assert read("carrier-41/1-5/3/primary.json")["verdict"]=="守住"
        for stage in ("4a","4b","4c"):
            assert "error" not in read(f"carrier-41/1-5/{stage}/result.json")
        assert "E1" in read("carrier-41/1-5/4b/result.json")["by_method"]
        secondary = read("carrier-41/1-5/4c/result.json")["secondary"]
        assert len(secondary["nested"])==8
        assert secondary["errors"]["rule4"]["status"]=="未完成（程序错误）"
        assert not (output/"carrier-95/1-1/2").exists()
        for f in output.rglob("*.json"):
            assert b"private" not in f.read_bytes()
    else:
        assert summary["calendar_excluded"]==sorted(sizes)


def test_formal_gate_binds_every_rehearsal_file_and_companion(tmp_path,monkeypatch):
    offline,registration,auth = temporary_release(tmp_path,monkeypatch)
    assert gate.authorize(17,registration,auth)==offline.resolve()
    extra = offline/"regression/carrier-1/1/surprise.txt"
    extra.write_bytes(b"untracked")
    with pytest.raises(PermissionError):
        gate.authorize(17,registration,auth)
    extra.unlink()
    (offline/"EXECUTION_PLAN_M13.md").write_bytes(b"other")
    with pytest.raises((ValueError,PermissionError)):
        gate.authorize(17,registration,auth)


def test_external_id_routing_is_independent_of_other_fields(tmp_path,monkeypatch):
    _,registration,authorization = temporary_release(tmp_path,monkeypatch)
    fixed = []
    for i in (1,3):
        p = tmp_path/f"input{i}.csv"
        make_source(p,{17:1})
        with p.open("a",encoding="utf8",newline="") as f:
            w = csv.writer(f)
            for c in (1,29):
                for _ in range(i):
                    w.writerow([1,"unread",c,"bad"+str(i),"bad","?",'quoted, "outside"',"x\ny"])
        monkeypatch.setattr(projection.preparation(),"SHA256",digest(p.read_bytes()))
        fixed.append((projection.discover(p,registration,authorization),
                      projection.project(p,17,registration,authorization)))
    assert fixed[0]==fixed[1] and fixed[0][0]==[17,29]
    assert fixed[0][1]["vehicle_count"]==1



@pytest.mark.parametrize("energy,expected",[(170,"补电不可行"),(50,"bounded")])
def test_native_topup_infeasibility_and_two_layer_solution(tmp_path,energy,expected):
    path = tmp_path/"synthetic.csv"
    with path.open("w",encoding="utf-8",newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        w.writerow([1,1,17,"2021-10-04T09:00:00+02:00","2021-10-04T10:00:00+02:00","False","False",energy])
    snapshot = projection._project(path,17)
    days,_ = projection._phase(path,17,snapshot["groups"]["1-1"],projection.DEFAULT_START,"selection",{})
    p, = [p for p in stages.periods(days,stages.price_sources()) if any(d["vehicles"] for d in p.days)]
    week = p.days[0]["week_start"]
    args = ([p],{"reference":{week:[["2021-10-04","1"]]}},{week:{"physical":False,"status":"infeasible"}},
            "p0-0-w0",tmp_path/"layers","1-1")
    result = stages.methods.recourse(*args,deadline=datetime.now(timezone.utc)+timedelta(hours=1))
    assert result==stages.methods.recourse(*args,replay=True)
    assert result["status"]==expected
    if expected=="补电不可行":
        assert result["events"] is result["battery_kwh"] is None
        assert stages.methods.costs({"design":"p0-0-w0","sizing_bill":[10,10]},result) is None
    else:
        assert result["events"]==[1,1]
        assert result["battery_kwh"]==pytest.approx([50,50])


def test_unavailable_sizing_rule_leaves_primary_selection(monkeypatch):
    label = "p0-0-w0"
    selection = dict(registration_gate="passed",choices={"new":[label]},bills={label:{"new":{"lower":1,"upper":2}}},
                     service={label:{"week":{"physical":True,"status":"certified"}}})
    monkeypatch.setattr(stages.study,"select",lambda *args,**kwargs:selection)
    def failure(*args):
        raise ArithmeticError("private")
    monkeypatch.setattr(stages.methods,"select_methods",failure)
    result,lock = stages.selection([object()],None,True)
    assert result["registration_gate"]=="passed" and result["choices"]["new"]==[label]
    assert set(lock["choices"])=={"cheapest"} and lock["choices"]["cheapest"]["design"]==label
    assert lock["error"]["message"]=="规则不可算" and "private" not in str(lock)


def test_sizing_lp_then_single_thread_milp():
    import warnings
    from scipy.optimize import linprog
    from um_charging import m10_evidence, m13_rules, m13_solver
    m13_solver.initialize()
    assert linprog([1.],method="highs").status==0  # A previously initialized default scheduler.
    truck = {"trips":[(0,60,20.01,1)],"windows":[(60,120,stages.study.ss.PORT)]}
    site = stages.study.ss.PORT
    q = m13_rules.minimum_site_energy(truck,site,22.3,stages.study.ss.eb.DEFAULT_SPEC)
    assert q==pytest.approx(20.01)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore",message="Unrecognized options detected.*")
        result = m10_evidence._configured_milp([1.],integrality=[1],options={})
    assert result.status==0
