#!/usr/bin/env python3
"""Real-source exact joins for the independent whole-record S+h receipt."""

from __future__ import annotations

import ast
import copy
import inspect
import os
from pathlib import Path
import tempfile

import anyonwiki_sl2_exact_source_parse_contract as CONTRACT
import anyonwiki_sl2_exact_source_parse_independent_profile as INDEPENDENT
import anyonwiki_sl2_exact_source_parse_primary as PRIMARY_EXPRESSION
import anyonwiki_sl2_exact_source_parse_primary_profile as PRIMARY
import canonical_identity as CI
import source_universe_anyonwiki as UNIVERSE


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent


def _must_reject(action) -> None:
    try:
        action()
    except (INDEPENDENT.AnyonWikiSL2IndependentProfileRejected,
            CONTRACT.AnyonWikiSL2ExactParseRejected):
        return
    raise AssertionError("malformed independent whole receipt was accepted")


def _must_disagree(action) -> None:
    try:
        action()
    except CONTRACT.AnyonWikiSL2ExactParseDisagreement:
        return
    raise AssertionError("changed independent mathematics agreed with primary")


def main() -> None:
    tree = ast.parse(inspect.getsource(INDEPENDENT))
    imports = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
    }
    assert "anyonwiki_sl2_exact_source_parse_primary" not in imports
    assert "anyonwiki_sl2_exact_source_parse_primary_profile" not in imports

    root = os.environ.get("ANYONWIKI_DIR")
    if not root:
        raise RuntimeError("ANYONWIKI_DIR is required")
    registry = CI.loads_exact_json(
        (REPOSITORY_ROOT / "sources" / "manifest.json").read_text())
    selected = (
        "anyonwiki:based-ring:FR_1_1_0_1",
        "anyonwiki:based-ring:FR_3_1_0_3",
        "anyonwiki:based-ring:FR_5_1_0_10",
        "anyonwiki:based-ring:FR_6_1_0_6",
        "anyonwiki:based-ring:FR_6_1_4_5",
        "anyonwiki:based-ring:FR_7_1_6_1",
    )
    with tempfile.TemporaryDirectory() as artifact_root:
        universe = UNIVERSE.generate(root, artifact_root, registry)
        primary = PRIMARY.AnyonWikiSL2PrimaryParseSession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry)
        independent = INDEPENDENT.AnyonWikiSL2IndependentParseSession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry)
        assert primary.supported_record_ids() == independent.supported_record_ids()
        joins = []
        candidates = []
        primary_candidates = []
        live_workers = []
        original_worker_init = INDEPENDENT._LiveJuliaWorker.__init__

        def counted_worker_init(worker):
            original_worker_init(worker)
            live_workers.append(worker)

        INDEPENDENT._LiveJuliaWorker.__init__ = counted_worker_init
        try:
            with independent.live_record_stream():
                for record_id in selected:
                    primary_candidate = primary.build(record_id)
                    independent_candidate = independent.build(record_id)
                    join = CONTRACT.validate_primary_independent_pair(
                        primary_candidate.receipt, independent_candidate.receipt)
                    assert join[
                        "primary_independent_exact_projection_agreement"] is True
                    assert all(value is False for key, value in join.items()
                               if key.endswith("_authority"))
                    joins.append(join)
                    candidates.append(independent_candidate)
                    primary_candidates.append(primary_candidate)
        finally:
            INDEPENDENT._LiveJuliaWorker.__init__ = original_worker_init
        assert len(live_workers) == 1
        assert live_workers[0].request_count == 2 * len(selected)
        assert live_workers[0]._closed is True

        runtime_reference = candidates[0].receipt["body"]["bindings"][
            "runtime_manifest"]
        runtime = CI.loads_exact_json(candidates[0].artifact_closure()[
            runtime_reference["artifact_id"]].decode("utf-8"))
        assert runtime["runtime_closure_scope"] == (
            "SELECTED_DIRECT_COMPONENTS_PROJECT_MANIFEST_AND_REPORTED_"
            "JULIA_NEMO_VERSION")
        assert runtime[
            "complete_transitive_runtime_closure_claimed"] is False

        original = PRIMARY_EXPRESSION.parse_source_expression_evaluated
        try:
            PRIMARY_EXPRESSION.parse_source_expression_evaluated = lambda *_a, **_k: (
                (_ for _ in ()).throw(
                    AssertionError("primary expression parser was called")))
            replayed = independent.build(selected[0])
            assert replayed.receipt_raw == candidates[0].receipt_raw
            assert replayed.artifact_closure() == candidates[0].artifact_closure()
            assert CONTRACT.validate_primary_independent_pair(
                primary_candidates[0].receipt,
                replayed.receipt)[
                    "primary_independent_exact_projection_agreement"] is True
        finally:
            PRIMARY_EXPRESSION.parse_source_expression_evaluated = original

        changed = copy.deepcopy(candidates[0].receipt["body"])
        changed["blocks"][0]["s_coordinates"][0]["s_exact_value"] = {
            "rat": [2, 1]}
        changed_receipt = CONTRACT.mint_receipt(changed)
        _must_disagree(lambda: CONTRACT.validate_primary_independent_pair(
            primary_candidates[0].receipt, changed_receipt))
        incomplete = candidates[0].artifact_closure()
        incomplete.pop(candidates[0].receipt["body"]["bindings"][
            "runtime_manifest"]["artifact_id"])
        try:
            INDEPENDENT._recursive_closure(candidates[0].receipt, incomplete)
        except INDEPENDENT.AnyonWikiSL2IndependentProfileOperationalUnavailable:
            pass
        else:
            raise AssertionError("missing independent closure became a verdict")

        worker_events = []

        class FailingWorker:
            def __init__(self):
                worker_events.append("started")

            def execute(self, _request):
                worker_events.append("failed")
                raise INDEPENDENT.AnyonWikiSL2IndependentProfileOperationalUnavailable(
                    "injected live-worker failure")

            def close(self):
                worker_events.append("closed")

            def abort(self):
                worker_events.append("aborted")

        original_worker = INDEPENDENT._LiveJuliaWorker
        INDEPENDENT._LiveJuliaWorker = FailingWorker
        try:
            try:
                with independent.live_record_stream():
                    independent.build(selected[0])
            except INDEPENDENT.AnyonWikiSL2IndependentProfileOperationalUnavailable:
                pass
            else:
                raise AssertionError(
                    "mid-stream operational failure became a source result")
        finally:
            INDEPENDENT._LiveJuliaWorker = original_worker
        assert worker_events == ["started", "failed", "aborted"]
        assert independent._live_worker is None

    print(
        "anyonwiki_sl2_exact_source_parse_independent_profile_test=PASS "
        "six_real_record_primary_independent_exact_projection_joins "
        "one_live_worker_twelve_complete_requests_midstream_abort "
        "physical_spans_aliases_residuals_runtime_closure_no_authority")


if __name__ == "__main__":
    main()
