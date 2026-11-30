import csv
from datetime import date
from unittest.mock import patch

import pytest

from um_charging import m10_evidence, m13_endpoints, m13_gate, m13_projection as projection
from um_charging import m13_stages
from um_charging.m13_rehearsal import Rehearsal
from um_charging import m13_reporting


HEADER = ("vehicle_id","track_id","freight_forwarder","start_time","stop_time","home_base",
          "industrial_area","energy_consumption_kwh")


def test_seal_denies_before_path_access(tmp_path,monkeypatch):
    def forbidden(*args,**kwargs):
        pytest.fail("File access preceded the external gate")
    path = tmp_path/"absent"
    monkeypatch.setattr(m13_gate,"FROZEN_SHA256","")
    with patch("pathlib.Path.open", forbidden):
        for carrier in (2,90):
            with pytest.raises(PermissionError):
                projection.project(path,carrier,path,path)
            with pytest.raises(PermissionError):
                projection.phase(path,carrier,path,path,{},None,"selection",{})
            with pytest.raises(PermissionError):
                Rehearsal(path,carrier)
        with pytest.raises(PermissionError):
            projection.project(path,1,None,None)
        m13_gate.authorize(1,rehearsal=True)


def synthetic(path,variant):
    all_rows = []
    for v in ("101","12","44","92","2","300"):
        for track, day in enumerate(("2021-10-04","2022-01-03","2022-04-30","2022-05-03","2022-07-01"),1):
            all_rows.append([v,str(int(v)*10+track),"1",day+"T10:00:00+01:00",day+"T11:00:00+01:00",
                             "True" if track%2 else "False","True","20"])
    forbidden = [[f"PRIVATE-{i}", "bad-track", carrier,"BAD TIME","BAD DATE","NA","NA","private \nvalue"]
                 for carrier in ("8913","9743") for i in range(1+variant)]
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f)
        w.writerow(HEADER)
        w.writerows(forbidden[:1])
        w.writerows(all_rows[:4])
        w.writerows(forbidden if variant else forbidden[::-1])
        w.writerows(all_rows[4:])


def test_ingress_is_byte_invariant_for_all_outputs(tmp_path,capsys):
    outputs = []
    for variant in (0,3):
        path = tmp_path/f"synthetic{variant}.csv"
        synthetic(path,variant)
        result = projection._project(path,1)
        assert not result["different_calendar"] and result["start"]=="2021-09-27"
        assert list(result["groups"])==["1-5","6-6"]
        assert result["groups"]["1-5"]["roster"]==["2","12","44","92","101"]
        out = {"first":result}
        for ranks, g in result["groups"].items():
            train,last = projection._phase(path,1,g,date.fromisoformat(result["start"]),"selection",{})
            test,_ = projection._phase(path,1,g,date.fromisoformat(result["start"]),"evaluation",last)
            out[ranks] = [train,last,test]
        outputs.append(m10_evidence._encoded(out))
    assert outputs[0]==outputs[1]
    assert not any(x in outputs[0] for x in (b"8913",b"9743",b"PRIVATE",b"BAD TIME",b"bad-track"))
    assert capsys.readouterr()==("","")


def test_calendar_and_exposure():
    assert projection.calendar_start({}) is None
    assert projection.calendar_start({date(2020,1,6):2,date(2022,1,31):1})==projection.DEFAULT_START
    assert not m13_stages.covered("1900-01-01",m13_stages.price_sources())
    counts = {1:18,7:22,11:22,17:31,21:26,41:31}
    for count,matches,excluded in [(None,[],[]),(11,[],[]),(18,[1],[]),(26,[21],[21]),(22,[7,11],[7,11])]:
        r=m13_gate.exposure(counts,count)
        assert (r["matches"],r["exposed"])==(matches,excluded)
        assert bool(r["subtitle"])==(not matches)


def test_two_denominators_and_leave_one_out():
    def g(verdict,full=True,gate=True):
        return dict(full=full,gate_pass=gate,verdict=verdict)
    rows = {7:[g("守住"),g("未守住"),g("守住",False)],11:[g("未定"),g("按构造守住")],
            17:[g("不可评",gate=False)],21:[g("守住")],41:[g("未守住")]}
    decision=dict(matches=[],exposed=[],subtitle="既有接触未能定位到具体承运人")
    result=m13_gate.summarize(rows,decision)
    assert result["primary"]==dict(groups=4,failed=2,carriers=3,reproduced=2)
    assert result["by_carrier"][11]["reproduced"] is None
    assert result["by_carrier"][7]["gate_pass"]==2
    assert len(result["leave_one_out"])==5
    assert m13_reporting.report(result).splitlines()[2]==decision["subtitle"]
    result=m13_gate.summarize(rows,dict(matches=[7],exposed=[7],subtitle=""))
    assert result["primary"]==dict(groups=2,failed=1,carriers=2,reproduced=1)
    assert not result["leave_one_out"]


def test_shared_calendar_and_missing_hour(monkeypatch):
    sources=m13_stages.price_sources()
    assert m13_stages.covered("2021-09-27",sources)
    def missing(*args):
        raise ValueError("Missing one hourly delivery")
    monkeypatch.setattr(m13_stages,"_prices",missing)
    assert not m13_stages.covered("2021-09-27",sources)


def test_multiple_matches_can_include_development_carrier():
    counts={1:18,2:18,3:21,4:31,5:30,6:32}
    assert m13_gate.exposure(counts,18)["exposed"]==[1,2]


def test_incomplete_interval_and_absent_facility():
    choice={"design":"x","sizing_bill":[100,102]}
    totals=m13_endpoints.costs(choice,dict(events=[1,1],battery_kwh=[2,None]))
    assert len(totals)==9 and totals[0]["annual"]==[100+52/7*(50+.40*2),None]
    assert m13_endpoints.costs({"design":None},None) is None
    assert m13_endpoints.differences(totals,totals,identical=True)[0]["annual"]==[0.,0.]

