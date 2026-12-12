"""Single-thread HiGHS entry for M13 coordinators and weekly workers."""
from scipy.optimize._highspy._core import _Highs

from . import m11_external_evidence as native


def initialize():
    # SciPy's pinned HiGHS binding retains the scheduler across LP and MILP calls.
    # All study calls in this process are synchronous. No optimization is run here.
    _Highs.resetGlobalScheduler(True)


def weekly_work(folder, period, spec, deadline):
    initialize()
    return native.work(folder, period, spec, deadline)
