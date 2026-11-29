"""Authorization and counting conventions for the cross-carrier study."""
from collections import Counter
import re

from .m11_external_seal import committed, digest, git
from .m11_external_inputs import STUDY


FROZEN_SHA256 = ""


def authorize(carrier, registration=None, authorization=None, *, rehearsal=False):
    if type(carrier) is not int or carrier < 1:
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
    ids = re.findall(r"^授权承运人 = ([0-9]+(?:,[0-9]+){4})$", authorization.read_text(encoding="utf-8"), re.M)
    if len(ids)!=1 or carrier not in map(int,ids[0].split(",")):
        raise PermissionError("Carrier outside the authorized list")
    body = registration.read_text(encoding="utf-8")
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
    return root


def group_rosters(vehicles):
    ids = sorted(set(vehicles), key=int)
    if len({int(v) for v in ids}) != len(ids):
        raise ValueError("Vehicle IDs are not numerically unique")
    return {f"{i+1}-{min(i+5, len(ids))}": ids[i:i+5] for i in range(0, len(ids), 5)}


def exposure(counts, public_count):
    if len(counts) != 6 or 1 not in counts or counts[1] != 18 or sum(counts.values()) != 150:
        raise ValueError("All six sealed counts must agree with public aggregates")
    if any(type(x) is not int or x <= 0 for x in counts.values()):
        raise ValueError("Invalid carrier counts")
    if public_count is not None and (type(public_count) is not int or public_count < 1):
        raise ValueError("A documented fleet size or null is required")
    matches = sorted(k for k, v in counts.items() if v == public_count)
    return dict(matches=matches, exposed=[] if matches == [1] else matches,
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
                             exposed=carrier in exposure_decision["exposed"])
    if len(rows) != 5:
        raise ValueError("Five external carriers must be accounted for")

    def counts(omit=None):
        selected = [r for c, r in rows.items() if c != omit and not r["exposed"] and r["informative"]]
        return dict(groups=sum(r["informative"] for r in selected), failed=sum(r["failed"] for r in selected),
                    carriers=len(selected), reproduced=sum(r["reproduced"] for r in selected))

    return dict(by_carrier=rows, primary=counts(), subtitle=exposure_decision["subtitle"],
                leave_one_out={c: counts(c) for c in rows} if not exposure_decision["matches"] else {})

