import os
from pathlib import Path

import pytest

from um_charging import m12_recourse as recourse


def test_zero_public_charge_matches_frozen_service(monkeypatch):
    archive = os.environ.get("UM_SPEC_SEALED_ARCHIVE")
    if not archive:
        pytest.skip("Requires the offline sealed archive")
    def unexpected(*args, **kwargs):
        pytest.fail("Zero-event replay invoked the optimizer")
    monkeypatch.setattr(recourse.evidence, "_configured_milp", unexpected)
    rows = recourse.zero_regression(Path(archive))
    assert len(rows) == 21
    assert sum(r["status"] == "infeasible" for r in rows) == 4


def test_weekly_integer_certificate():
    assert recourse.integer_optimum({"lower": 1.2, "upper": 2.0}) == 2
    assert recourse.integer_optimum({"lower": 1.0, "upper": 2.0}) is None
    assert recourse.integer_optimum({"lower": 0., "upper": None}) is None
