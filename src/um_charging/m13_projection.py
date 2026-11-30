"""Carrier-local logical indices and stage-scoped reconstruction of M11 duties."""
from collections import Counter, defaultdict
from dataclasses import replace
from datetime import date, timedelta
import hashlib
import csv
import io
import re

from .m11_external_inputs import preparation
from .m11_external_seal import digest
from .m13_gate import authorize, group_rosters


DEFAULT_START = date(2021, 9, 27)
WEEK = timedelta(weeks=1)


class SourceFieldError(ValueError):
    def __init__(self, field):
        self.field = field
        super().__init__(field)


_FIELD = re.compile(rb'("(?:[^"]|"")*"|[^,\r\n]*)(?:,|\r?\n|\Z)')


def _routed(path, carrier, *, offsets_only=False):
    """Inspect only the carrier key before decoding an admitted record."""
    with path.open("rb") as stream:
        names = next(csv.reader([stream.readline().decode("utf-8")],strict=True))
        if len(set(names))!=len(names) or "freight_forwarder" not in names:
            raise SourceFieldError("freight_forwarder")
        column = names.index("freight_forwarder")
        target = str(carrier).encode("ascii")
        index = 0
        while True:
            offset = stream.tell()
            raw = stream.readline()
            if not raw:
                return
            # Count CSV quote delimiters only to find the end of a record.
            while raw.count(b'"') % 2:
                more = stream.readline()
                if not more:
                    raise SourceFieldError("record")
                raw += more
            pos = 0
            for _ in range(column+1):
                match = _FIELD.match(raw,pos)
                if match is None:
                    raise SourceFieldError("freight_forwarder")
                pos = match.end()
            key = match[1].strip(b'"')
            if carrier is None:
                if key != b"1":
                    if not key.isdigit():
                        raise SourceFieldError("freight_forwarder")
                    yield int(key)
                continue
            if key != target:
                continue
            if offsets_only:
                yield index,names,offset,len(raw)
                index += 1
                continue
            try:
                fields, = csv.reader(io.StringIO(raw.decode("utf-8")),strict=True)
            except (ValueError,UnicodeError,csv.Error):
                raise SourceFieldError("record") from None
            yield index,names,fields,(raw,),offset,len(raw)
            index += 1


def discover(path, registration, authorization):
    authorize(None, registration, authorization)
    with path.open("rb") as stream:
        if hashlib.file_digest(stream,"sha256").hexdigest() != preparation().SHA256:
            raise ValueError("Trip export differs from the frozen source")
    return sorted(set(_routed(path,None)))


def calendar_start(weekly):
    return DEFAULT_START if any(weekly.get(DEFAULT_START+i*WEEK,0) for i in range(19)) else None


def _metadata(prep,row):
    for field in ("vehicle_id","track_id"):
        if not row[field].isascii() or not row[field].isdecimal():
            raise SourceFieldError(field)
    for field,parse in (("start_time",prep.timestamp),("stop_time",prep.timestamp),
                        ("home_base",prep.flag),("industrial_area",prep.flag)):
        try:
            parse(row[field])
        except (TypeError,ValueError,OverflowError):
            raise SourceFieldError(field) from None
    return prep.metadata(row)


def _bounds(start):
    cut = start + 12*WEEK
    return {"selection": (start, cut), "evaluation": (cut, cut + 7*WEEK)}


def _witnesses(records, start):
    prep = preparation()
    fields = {}
    for vehicle, trips in records.items():
        earlier = [t for t in trips if t.start.date() < start]
        if earlier:
            fields.setdefault("before_selection", {}).update(prep.latest_selection({vehicle: earlier}))
        for name, (_, right) in _bounds(start).items():
            t = next((t for t in trips if t.start.date() >= right), None)
            if t:
                fields.setdefault("after_" + name, {})[vehicle] = dict(track_id=t.track_id, departure=t.start.isoformat())
    return fields


def _project(path, carrier, locator=None):
    """Measure only rows that pass the ingress filter. Indices count authorized rows only."""
    prep = preparation()
    records = defaultdict(list)
    references = defaultdict(list)
    for index, names, fields, chunks, offset, length in _routed(path, carrier):
        if locator is not None:
            locator[index] = (names,offset,length)
        if len(names)!=len(fields):
            raise SourceFieldError("record")
        row = dict(zip(names,fields,strict=True))
        for field in ("vehicle_id","track_id","start_time","stop_time","home_base","industrial_area",prep.ENERGY):
            if field not in row:
                raise SourceFieldError(field)
        v = row["vehicle_id"]
        trip = _metadata(prep,row)
        records[v].append(trip)
        references[v].append((index, digest(b"".join(chunks)), trip))
    weekly = Counter()
    for trips in records.values():
        trips.sort(key=lambda t: (t.start, int(t.track_id)))
        good, _ = prep.classify(trips)
        weekly.update(d - timedelta(days=d.weekday()) for d in good
                      if DEFAULT_START <= d < DEFAULT_START+19*WEEK)
    active = calendar_start(weekly) is not None
    start = DEFAULT_START
    groups = {}
    for ranks, vehicles in group_rosters(records).items():
        local = {v: records[v] for v in vehicles}
        counts, sections, bounds, sites = [], {}, {}, set()
        if start:
            end = start + 19*WEEK
            bounds = _witnesses(local, start)
            days = prep.calendar(local, start, end)
            for i in range(0, len(days), 7):
                week = days[i:i+7]
                trucks = [v for d in week for v in d["vehicles"]]
                excluded = Counter(r for d in week for r in d["other_observed_vehicle_days_excluded"].values())
                sites.update(s["site"] for v in trucks for s in v["stops"])
                counts.append(dict(week=week[0]["date"], complete=len(trucks), excluded=dict(sorted(excluded.items())),
                                   mapped=sum(len(v["stops"]) for v in trucks),
                                   unmapped=sum(len(v["unmapped_gaps"]) for v in trucks)))
            for phase, (left, right) in _bounds(start).items():
                rows, crossing = [], defaultdict(list)
                for v in vehicles:
                    for idx, checksum, t in references[v]:
                        if left <= t.start.date() < right:
                            rows.append([idx, checksum])
                        elif t.start.date() < left <= t.end.date():
                            day = left
                            while day <= t.end.date() and day < right:
                                crossing[str(day)].append((idx,v))
                                day += timedelta(days=1)
                sections[phase] = dict(records=sorted(rows), crossing={d:[v for _,v in sorted(items)] for d,items in crossing.items()})
        train = sum(x["complete"] for x in counts[:12])
        test = sum(x["complete"] for x in counts[12:])
        groups[ranks] = dict(roster=vehicles, weeks=counts, selection=train, evaluation=test,
                             passed=train >= 68 and test >= 28 and sites == {"PORT", "WAREHOUSE"},
                             sites=sorted(sites), boundary=bounds, indices=sections)
    return dict(carrier=carrier, vehicle_count=len(records), start=str(start) if start else None,
                different_calendar=not active,
                complete_by_week={str(start+i*WEEK):weekly[start+i*WEEK] for i in range(19)}, groups=groups)


def project(path, carrier, registration, authorization, *, locator=None):
    authorize(carrier, registration, authorization)
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != preparation().SHA256:
            raise ValueError("Trip export differs from its frozen source digest")
    return _project(path, carrier, locator)


def _days(records, start, phase, section, bounds, preceding, truncate):
    prep = preparation()
    left, right = _bounds(start)[phase]
    before = bounds.get("before_selection", {}) if phase == "selection" else preceding
    after = bounds.get("after_" + phase, {})
    pads = {}
    for v in records:
        a = b = None
        if v in before:
            t = before[v]
            moment = prep.timestamp(t["arrival"])
            a = prep.Trip(t["track_id"], moment, moment, None, t["home_base"], t["industrial_area"])
        if v in after:
            t = after[v]
            moment = prep.day_bounds(right)[0] if truncate else prep.timestamp(t["departure"])
            b = prep.Trip(t["track_id"], moment, moment, None, False, False)
        pads[v] = a, b
    days = prep.calendar(records, left, right, pads=pads, crossing=section["crossing"])
    for day in days:
        day["split"] = "holdout" if phase == "selection" else "second_holdout"
    return days


def _locator(path, carrier):
    # Rebuild routing only on an interrupted run. No identity, timestamp,
    # stop flag or energy field is interpreted when constructing this table.
    return {idx:(names,offset,length) for idx,names,offset,length in _routed(path,carrier,offsets_only=True)}


def _phase(path, carrier, group, start, phase, preceding, locator=None):
    prep = preparation()
    records = {v: [] for v in group["roster"]}
    section = group["indices"][phase]
    needed = dict(section["records"])
    left, right = _bounds(start)[phase]
    locator = _locator(path,carrier) if locator is None else locator
    with path.open("rb") as stream:
        for idx, checksum in needed.items():
            names,offset,length = locator[idx]
            stream.seek(offset)
            raw = stream.read(length)
            if digest(raw) != checksum:
                raise ValueError("Indexed source changed")
            fields, = csv.reader(io.StringIO(raw.decode("utf-8")),strict=True)
            row = dict(zip(names,fields,strict=True))
            if row["freight_forwarder"] != str(carrier) or row["vehicle_id"] not in records:
                raise ValueError("Indexed row outside the authorized group")
            t = prep.metadata(row)
            if not left <= t.start.date() < right:
                raise ValueError("Out-of-period record")
            records[row["vehicle_id"]].append(replace(t, energy=float(row[prep.ENERGY]) if t.energy is not None else None))
    for trips in records.values():
        trips.sort(key=lambda t: (t.start, int(t.track_id)))
    args = records, start, phase, section, group["boundary"], preceding
    days = _days(*args, truncate=False)
    if prep.effective_windows(days) != prep.effective_windows(_days(*args, truncate=True)):
        raise ValueError("STOP: boundary departure substitution changed effective windows")
    totals = {w["week"]: w["complete"] for w in group["weeks"]}
    for i in range(0, len(days), 7):
        if sum(len(d["vehicles"]) for d in days[i:i+7]) != totals[days[i]["date"]]:
            raise ValueError("Week differs from sealed counts")
    return days, prep.latest_selection(records) if phase == "selection" else {}


def phase(path, carrier, registration, authorization, group, start, name, preceding, *, locator=None):
    authorize(carrier, registration, authorization)
    return _phase(path, carrier, group, start, name, preceding, locator)

