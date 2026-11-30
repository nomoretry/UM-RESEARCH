"""Authorization and counting conventions for the cross-carrier study."""
from collections import Counter
import json
import hashlib
from pathlib import Path
import re

from .m11_external_seal import committed, digest, git
from .m11_external_inputs import STUDY


FROZEN_SHA256 = "5f42a1d3cb96128b726500b5785cec657c8b6844d088e866c6a438d40e2e2fec"


def _opening_evidence(root, authorization, head):
    """Bind the explicit release to reviewed documents and the rehearsal on F."""
    body = authorization.read_text(encoding="utf-8")
    def receipt(label):
        lines = re.findall("^"+label+r" = ([^\n]+)$", body, re.M)
        if len(lines)!=1:
            raise PermissionError("Missing opening evidence: " + label)
        relative = Path(lines[0])
        path = (root/relative).resolve()
        if relative.is_absolute() or not path.is_relative_to(root) or committed(path)!=root:
            raise PermissionError("Opening evidence outside the offline archive")
        return path, json.loads(path.read_bytes())

    for label in ("冷读通过记录","区块证明核验记录"):
        path, row = receipt(label)
        if row["registration_sha256"]!=FROZEN_SHA256 or row["passed"] is not True:
            raise PermissionError("Unverified review or timestamp")
        attestation = (path.parent/row["artifact"]).resolve()
        if not attestation.is_relative_to(root) or committed(attestation)!=root or digest(attestation.read_bytes())!=row["sha256"]:
            raise PermissionError("Review or block-proof artifact differs")
    path, row = receipt("最终彩排记录")
    if row["execution_commit"]!=head or row["synthetic_isolation_passed"] is not True or row["fresh_replay_passed"] is not True:
        raise PermissionError("Final-commit rehearsal, replay and isolation test required")
    rehearsal = (path.parent/row["rehearsal_directory"]).resolve()
    if not rehearsal.is_relative_to(root):
        raise PermissionError("Rehearsal must be in the offline archive")
    folders = [(rehearsal/"carrier-1"/"1","1","1")]
    for ranks in ("1-5","6-10","11-15","16-18"):
        folders.extend((rehearsal/"carrier-1"/ranks/s,"1/"+ranks,s) for s in ("2","3","4a","4b","4c"))
    if set(row["manifests"])!={f.relative_to(rehearsal).as_posix() for f,_,_ in folders}:
        raise PermissionError("Incomplete final rehearsal inventory")
    entries = git(root,"ls-tree","-rz","HEAD","--",rehearsal.relative_to(root).as_posix())
    tracked = {}
    for entry in entries.split(b"\0"):
        if entry:
            meta,name = entry.split(b"\t",1)
            mode,kind,oid = meta.split()
            if kind!=b"blob" or mode not in (b"100644",b"100755"):
                raise PermissionError("Unexpected rehearsal entry type")
            tracked[name.decode("utf-8")] = oid.decode()
    actual = {f.relative_to(root).as_posix() for f in rehearsal.rglob("*") if f.is_file()}
    if set(tracked)!=actual:
        raise PermissionError("Rehearsal directory is not completely committed")
    hashed = {}
    for name,oid in tracked.items():
        path = root/name
        if not path.resolve().is_relative_to(rehearsal):
            raise PermissionError("Rehearsal artifact escapes its directory")
        raw = path.read_bytes()
        algorithm = "sha1" if len(oid)==40 else "sha256"
        if hashlib.new(algorithm,b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=oid:
            raise PermissionError("Working copy differs from committed rehearsal")
        hashed[name] = digest(raw)
    for folder,group,stage in folders:
        manifest = json.loads((folder/"manifest.json").read_bytes())
        checksum = hashed[(folder/"manifest.json").relative_to(root).as_posix()]
        if (manifest["cohort"]!=group or manifest["stage"]!=stage
                or row["manifests"].get(folder.relative_to(rehearsal).as_posix())!=checksum
                or json.loads((folder/"execution.json").read_bytes())["source_commit"]!=head):
            raise PermissionError("Final-commit rehearsal manifest differs")
        for name,expected in manifest["files"].items():
            if Path(name).name!=name or hashed.get((folder/name).relative_to(root).as_posix())!=expected:
                raise PermissionError("Rehearsal file digest differs")


def authorize(carrier, registration=None, authorization=None, *, rehearsal=False):
    # None admits only the formal all-external carrier-ID routing pass.
    if carrier is not None and (type(carrier) is not int or carrier < 1):
        raise ValueError("Positive numeric carrier ID required")
    if rehearsal and carrier == 1 and registration is None and authorization is None:
        return
    if rehearsal or not FROZEN_SHA256:
        raise PermissionError("External data remain sealed")
    if registration is None or registration.name != "PREREG_M13.md":
        raise PermissionError("Frozen registration required")
    if digest(registration.read_bytes()) != FROZEN_SHA256:
        raise PermissionError("Registration digest differs")
    root = committed(registration)
    if authorization is None or authorization.name != "OPENING_AUTHORIZATION.md":
        raise PermissionError("Committed authorization required")
    if committed(authorization) != root or FROZEN_SHA256 not in authorization.read_text(encoding="utf-8").split():
        raise PermissionError("Authorization does not bind the frozen registration")
    consent = authorization.read_text(encoding="utf-8")
    words = re.findall(r"^同意原话 = (\S[^\n]*)$",consent,re.M)
    when = re.findall(r"^同意时间 = (\S+)$",consent,re.M)
    from datetime import datetime
    if len(words)!=1 or len(when)!=1 or datetime.fromisoformat(when[0]).tzinfo is None:
        raise PermissionError("Dated explicit consent required")
    scopes = re.findall(r"^授权承运人 = (.+)$", authorization.read_text(encoding="utf-8"), re.M)
    if scopes != ["承运人1以外全部承运人"] or carrier == 1:
        raise PermissionError("Carrier outside the authorized list")
    body = registration.read_text(encoding="utf-8")
    for filename in ("EXECUTION_PLAN_M13.md","APPENDIX_RULES_M13.md"):
        path = registration.parent/filename
        values = re.findall("^"+re.escape(filename)+r" SHA-256 = ([a-f0-9]{64})$",body,re.M)
        if committed(path)!=root or values!=[digest(path.read_bytes())]:
            raise PermissionError("Frozen companion digest differs")
    parents = git(STUDY, "rev-list", "--parents", "-n", "1", "HEAD").decode().split()
    if len(parents) != 2 or re.findall(r"^执行代码 P = ([a-f0-9]{40})$", body, re.M) != parents[1:]:
        raise PermissionError("Execution must be the registered direct child")
    path = "src/um_charging/m13_gate.py"
    old = git(STUDY, "show", parents[1] + ":" + path)
    marker = b'FROZEN_SHA256' + b' = ""'
    if (git(STUDY, "status", "--porcelain").strip()
            or git(STUDY, "diff", "--name-only", *reversed(parents)).decode().splitlines() != [path]
            or old.count(marker) != 1
            or old.replace(marker, marker[:-1] + FROZEN_SHA256.encode() + b'"') != git(STUDY, "show", "HEAD:" + path)):
        raise PermissionError("Only the frozen digest may differ from P")
    _opening_evidence(root,authorization,parents[0])
    return root


def group_rosters(vehicles):
    ids = sorted(set(vehicles), key=int)
    if len({int(v) for v in ids}) != len(ids):
        raise ValueError("Vehicle IDs are not numerically unique")
    return {f"{i+1}-{min(i+5, len(ids))}": ids[i:i+5] for i in range(0, len(ids), 5)}


def exposure(counts, public_count):
    known = [v for v in counts.values() if v is not None]
    if any(type(x) is not int or x < 0 for x in known):
        raise ValueError("Invalid vehicle count")
    total = sum(known) if len(known)==len(counts) else None
    if public_count is not None and (type(public_count) is not int or public_count < 1):
        raise ValueError("A documented fleet size or null is required")
    matches = sorted(k for k, v in counts.items() if v is not None and v == public_count)
    return dict(public_total=150,sum_of_counts=total,agrees=(total==150 if total is not None else None),
                external_carriers=len(counts)-int(1 in counts),expected_external_carriers=5,
                missing_counts=sorted(k for k,v in counts.items() if v is None),matches=matches, exposed=[] if matches == [1] else matches,
                subtitle="" if matches else "既有接触未能定位到具体承运人")


def summarize(by_carrier, exposure_decision):
    rows = {}
    for carrier, groups in sorted(by_carrier.items()):
        if carrier == 1:
            continue
        full = [g for g in groups if g["full"]]
        tally = Counter(g["verdict"] for g in full)
        if set(tally) - {"守住", "未守住", "按构造守住", "不可评", "未定"}:
            raise ValueError("Unknown endpoint")
        n = tally["守住"] + tally["未守住"]
        rows[carrier] = dict(gate_pass=sum(g["gate_pass"] for g in full), undetermined=tally["未定"],
                             constructed=tally["按构造守住"], unevaluable=tally["不可评"],
                             informative=n, failed=tally["未守住"],
                             reproduced=(2*tally["未守住"] >= n) if n else None,
                             partial_groups=[g for g in groups if not g["full"]],
                             exposed=carrier in exposure_decision["exposed"])

    def counts(omit=None):
        selected = [r for c, r in rows.items() if c != omit and not r["exposed"] and r["informative"]]
        return dict(groups=sum(r["informative"] for r in selected), failed=sum(r["failed"] for r in selected),
                    carriers=len(selected), reproduced=sum(r["reproduced"] for r in selected))

    return dict(by_carrier=rows, primary=counts(), subtitle=exposure_decision["subtitle"],
                leave_one_out={c: counts(c) for c in rows} if not exposure_decision["matches"] else {})

