#!/usr/bin/env python3
"""Regression guard: operational resources never become scientific boundaries."""

import copy
import json
import os

import coverage_audit as CA
import kac_backend
import nocat_recert as NR
import ring_pipeline
import verify_parallel


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def main():
    # Every retained outer scientific watchdog has an explicit off state.
    for helper in (
            ring_pipeline._timeout_seconds,
            kac_backend._watchdog_seconds):
        assert helper(0) is None
        assert helper(17) == 17
    assert verify_parallel._watchdog_seconds(0, "test") is None
    assert verify_parallel._watchdog_seconds(None, "test") is None
    # The retained governed manifest states the non-semantic policy, accepts
    # disabled outer watchdogs, and requires zero resource exits for closure.
    nocat = json.load(open(os.path.join(
        HERE, "campaigns", "c4_nocat_v2.json")))
    assert nocat["execution"]["resource_policy"] == NR.RESOURCE_POLICY
    nocat_execution = copy.deepcopy(nocat["execution"])
    nocat_execution["algorithm"]["presolve_budget_seconds"] = 0
    nocat_execution["algorithm"]["presolve_max_pops"] = 0
    nocat_execution["algorithm"]["presolve_fallback_max_pops"] = 0
    nocat_execution["algorithm"]["c4_bounded_stage_budget_seconds"] = 0
    NR._validate_algorithm(nocat_execution)

    # NO-LEAK accounting cannot be promoted into scientific completion while
    # even one named obligation remains.
    accounting = CA._summary([{"unaccounted": 0, "deferred": 1}])
    assert accounting["accounting_green"]
    assert not accounting["audited_scope_complete"]
    closed = CA._summary([{"unaccounted": 0, "deferred": 0}])
    assert closed["audited_scope_complete"]

    # Guard user-facing regressions that previously made an operational pass
    # sound terminal or installed an implicit 6 GiB kill threshold.
    verify_source = open(os.path.join(HERE, "verify_parallel.py")).read()
    dashboard_source = open(os.path.join(
        ROOT, "scripts", "dashboard.py")).read()
    assert "parallel classify COMPLETE" not in verify_source
    assert "scientific_complete" not in dashboard_source

    print(
        "resource_semantics_test: watchdog-off, manifest policy, "
        "and closure/accounting separation pass")


if __name__ == "__main__":
    main()
