import math

from um_charging import m13_rules as study


def test_continuous_ratings_recover_the_published_pairs_and_failures():
    groups = study.read(study.CASE/"sizing_rules_dev.json")["cohorts"]
    source = study.read(study.CASE/"external_designs.json")["cohorts"]
    for group, data in groups.items():
        for phase in ("selection","evaluation"):
            weeks = data[phase]
            for rows in weeks.values():
                for row in rows:
                    for value in row["sites"].values():
                        assert study.round_to_menu(value["kw"]) == value["priced_kw"]
                        if value["kw"] is not None:
                            assert abs(value["kw"]*10-round(value["kw"]*10)) < 1e-7
            paired = [{site: r["sites"][site]["priced_kw"] for site in study.ss.SITES}
                      for rows in weeks.values() for r in rows]
            assert paired == source[group]["required_ratings_kw"][phase]
    segments = study.read(study.CASE/"external_segments.json")["segments"]
    grid = {d.label:d for d in study.rules.GRID}
    study.check_published_segments(segments,groups,grid,study.ss.eb.DEFAULT_SPEC)


def test_choices_use_only_sizing_duties_and_new_connection_bills():
    groups = study.read(study.CASE/"sizing_rules_dev.json")["cohorts"]
    source = study.read(study.CASE/"external_designs.json")["cohorts"]
    grid = {d.label:d for d in study.rules.GRID}
    for group, data in groups.items():
        pub = source[group]
        bills = {k:v["selection_bill"]["new"] for k,v in pub["designs"].items()
                 if set(v["selection"].values())=={"feasible"}}
        expected = study.select(data["selection"],bills,grid,study.ss.eb.DEFAULT_SPEC.efficiency)
        assert expected["cheapest"]["design"] == pub["selected"]
        for method, record in expected.items():
            assert record == {k:v for k,v in data["choices"][method].items() if k!="evaluation"}
        for rows in data["selection"].values():
            for row in rows:
                for value in row["sites"].values():
                    assert value["minimum_battery_kwh"] <= .9*value["hours"]*value["kw"]+1e-6
                    assert value["minimum_battery_kwh"] >= 0


def test_single_station_duration_energy_and_ceiling():
    spec=study.ss.eb.DEFAULT_SPEC
    truck={"trips":[(0,60,20.01,1)],"windows":[(60,120,study.ss.PORT)]}
    r=study.requirements(truck,study.ss.PORT,spec)
    assert r["kw"]==22.3
    assert math.isclose(study.minimum_site_energy(truck,study.ss.PORT,r["kw"],spec),20.01)
    assert study.requirements(truck,study.ss.WAREHOUSE,spec)["kw"]==0
