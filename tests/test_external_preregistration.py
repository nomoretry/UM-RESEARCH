"""Verify the publication copies as byte streams, independent of line endings."""
import hashlib
import json
from pathlib import Path
import re


CASE = Path(__file__).resolve().parents[1] / "studies" / "fleet-service"
PACKAGE = CASE / "preregistration"


def test_registration_digests_and_manifest():
    registration = json.loads((CASE / "external_test.json").read_bytes())["registration"]
    manifest = (PACKAGE / "prereg_manifest_v4.txt").read_bytes()
    assert hashlib.sha256(manifest).hexdigest() == registration["manifest_sha256"]
    local_entries = {}
    lines = manifest.decode("utf-8").splitlines()
    for line in lines:
        entry = re.fullmatch(r"([0-9a-f]{64})  (\S+)", line)
        if entry is None:
            continue
        digest, path = entry.groups()
        relative = path.removeprefix("runs/20261125_m11_external_open/")
        local = PACKAGE / relative
        if local.is_file():
            assert hashlib.sha256(local.read_bytes()).hexdigest() == digest
            local_entries[relative] = digest
    expected = registration["hashes"]
    assert set(local_entries) == set(expected) | {"REFREEZE_NOTE.md"}
    assert {name: local_entries[name] for name in expected} == expected
    gate = (PACKAGE / "GATE_OUTPUT.txt").read_text(encoding="utf-8")
    assert f"block {registration['block_height']}:" in gate
    assert registration["block_time_utc"] in gate and gate.rstrip().endswith("GATE: PASS")
    assert bytes.fromhex(registration["manifest_sha256"]) in (PACKAGE / "prereg_manifest_v4.txt.ots").read_bytes()


def test_cross_carrier_preregistration_bytes():
    from um_charging.m13_gate import FROZEN_SHA256

    package = PACKAGE / "cross_carrier"
    manifest = (package / "prereg_manifest_m13.txt").read_bytes()
    entries = dict((path, digest) for digest, path in re.findall(
        r"^([0-9a-f]{64})  (\S+)$", manifest.decode("utf-8"), flags=re.M))
    for name in ("PREREG_M13.md", "EXECUTION_PLAN_M13.md", "APPENDIX_RULES_M13.md"):
        expected = entries[f"runs/20261130_m13_freeze/{name}"]
        assert hashlib.sha256((package / name).read_bytes()).hexdigest() == expected
    assert entries["runs/20261130_m13_freeze/PREREG_M13.md"] == FROZEN_SHA256

    readme = (package / "README.md").read_text(encoding="utf-8")
    listed = dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$", readme, flags=re.M))
    assert set(listed) == {p.name for p in package.iterdir()} - {"README.md"}
    for name, digest in listed.items():
        assert hashlib.sha256((package / name).read_bytes()).hexdigest() == digest
    manifest_digest = hashlib.sha256(manifest).digest()
    assert manifest_digest in (package / "prereg_manifest_m13.txt.ots").read_bytes()
    check = (package / "block_proof_check.txt").read_text(encoding="utf-8")
    assert manifest_digest.hex() in check
    blocks = json.loads((CASE / "cross_carrier_test.json").read_bytes())["timeline"]["blocks"]
    for block in blocks:
        time = block["time"].replace("+00:00", "Z")
        assert f"高度 {block['height']}，默克尔根 {block['merkle_root']}，区块时间 {time}" in check
