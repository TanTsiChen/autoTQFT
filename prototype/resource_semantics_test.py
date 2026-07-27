#!/usr/bin/env python3
"""Regression guard: operational resources never become scientific boundaries."""

import copy
import inspect
import json
import os
import sys

import coverage_audit as CA
import discover
import kac_backend
import nocat_recert as NR
import positive_strata as PS
import ring_pipeline
import s2_campaign
import singular_backend
import verify_parallel


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "harness", "system"))
import agent_system  # noqa: E402


def main():
    # Every outer scientific/agent watchdog has an explicit off state.
    for helper in (
            ring_pipeline._timeout_seconds,
            s2_campaign._timeout_seconds,
            singular_backend._timeout_seconds,
            kac_backend._watchdog_seconds,
            agent_system._timeout_seconds):
        assert helper(0) is None
        assert helper(17) == 17
    assert verify_parallel._watchdog_seconds(0, "test") is None
    assert verify_parallel._watchdog_seconds(None, "test") is None
    assert inspect.signature(discover.discover).parameters[
        "time_budget"].default == 0
    assert inspect.signature(singular_backend.lex_groebner).parameters[
        "timeout"].default == 0
    assert inspect.signature(singular_backend.zero_dimensional_count).parameters[
        "timeout"].default == 0

    # Frozen manifests state the non-semantic policy, accept disabled outer
    # watchdogs, and require zero resource exits for closure.
    positive = json.load(open(os.path.join(
        HERE, "campaigns", "positive_strata_v1.json")))
    assert positive["execution"]["resource_policy"] == PS.RESOURCE_POLICY
    positive_execution = copy.deepcopy(positive["execution"])
    positive_execution["budget_seconds"] = 0
    positive_execution["mem_envelope_gb"] = 0
    PS._validate_execution(positive_execution)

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
    ops_source = open(os.path.join(HERE, "ops.py")).read()
    dashboard_source = open(os.path.join(
        ROOT, "scripts", "dashboard.py")).read()
    assert "parallel classify COMPLETE" not in verify_source
    assert "default=6" not in ops_source
    assert "scientific_complete" not in dashboard_source

    print(
        "resource_semantics_test: watchdog-off, manifest policy, "
        "and closure/accounting separation pass")


if __name__ == "__main__":
    main()
