#!/usr/bin/env python3
"""Focused exact and adversarial controls for the independent S+h checker."""

from __future__ import annotations

import ast
import copy
import inspect
import os
from pathlib import Path
import subprocess
import tempfile

import anyonwiki_sl2_source_datum_validity_independent as INDEPENDENT
import anyonwiki_sl2_source_datum_validity_join as JOIN
import anyonwiki_sl2_source_datum_validity_primary as PRIMARY
import canonical_identity as CI
import source_universe_anyonwiki as UNIVERSE


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
DIFFERENTIAL = (
    REPOSITORY_ROOT / "prototype" / "jl" /
    "anyonwiki_sl2_source_datum_validity_cyclotomic_differential_test.jl")


def _must_reject(action, label: str) -> None:
    try:
        action()
    except INDEPENDENT.AnyonWikiSL2IndependentValidityRejected:
        return
    raise AssertionError(label + " did not fail closed")


def _must_disagree(action, label: str) -> None:
    try:
        action()
    except JOIN.AnyonWikiSL2SourceDatumValidityDisagreement:
        return
    raise AssertionError(label + " did not report exact disagreement")


def _must_be_operational(action, label: str) -> None:
    try:
        action()
    except INDEPENDENT.AnyonWikiSL2IndependentValidityOperationalUnavailable:
        return
    raise AssertionError(label + " collapsed operational absence")


def _must_primary_reject(action, label: str) -> None:
    try:
        action()
    except PRIMARY.AnyonWikiSL2SourceDatumValidityRejected:
        return
    raise AssertionError(label + " did not fail closed")


def main() -> None:
    imports = {
        alias.name
        for node in ast.walk(ast.parse(inspect.getsource(INDEPENDENT)))
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
    }
    assert "anyonwiki_sl2_source_datum_validity_primary" not in imports

    root = os.environ.get("ANYONWIKI_DIR")
    if not root:
        raise RuntimeError("ANYONWIKI_DIR is required")
    registry = CI.loads_exact_json(
        (REPOSITORY_ROOT / "sources" / "manifest.json").read_text())
    record_id = "anyonwiki:based-ring:FR_3_1_2_1"
    with tempfile.TemporaryDirectory() as artifact_root:
        universe = UNIVERSE.generate(root, artifact_root, registry)
        primary = PRIMARY.AnyonWikiSL2SourceDatumValiditySession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry)
        independent = INDEPENDENT.AnyonWikiSL2IndependentValiditySession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry)
        assert primary.supported_record_ids() == independent.supported_record_ids()

        calls = 0
        closure_validations = 0
        original_run = INDEPENDENT._run
        original_recursive_closure = INDEPENDENT._recursive_closure

        def counted_run(request):
            nonlocal calls
            calls += 1
            return original_run(request)

        def counted_recursive_closure(*args, **kwargs):
            nonlocal closure_validations
            closure_validations += 1
            return original_recursive_closure(*args, **kwargs)

        INDEPENDENT._run = counted_run
        INDEPENDENT._recursive_closure = counted_recursive_closure
        try:
            independent_candidates = list(independent.iter_record(record_id))
        finally:
            INDEPENDENT._run = original_run
            INDEPENDENT._recursive_closure = original_recursive_closure
        assert calls == 1
        assert closure_validations == 1
        assert len(independent_candidates) == 2
        assert all(candidate.receipt["body"]["summary"]["state"] ==
                   "PROVED_SOURCE_DATUM_SELF_CONSISTENCY_CANDIDATE"
                   for candidate in independent_candidates)

        # Live campaign scheduling may amortize one Julia runtime across
        # records, but it must execute one complete request per record and
        # must not create state-dependent evidence.  A/B/A gives identical A
        # receipts and closures; persisted replay below still uses fresh _run.
        with independent.live_record_stream():
            streamed_a = list(independent.iter_record(record_id))
            streamed_b = list(independent.iter_record(
                "anyonwiki:based-ring:FR_2_1_0_2"))
            streamed_a_again = list(independent.iter_record(record_id))
            assert independent._live_worker is not None
            assert independent._live_worker.request_count == 3
            try:
                with independent.live_record_stream():
                    pass
            except INDEPENDENT.AnyonWikiSL2IndependentValidityRejected:
                pass
            else:
                raise AssertionError("a nested live Julia stream was accepted")
        assert independent._live_worker is None
        assert [row.receipt_raw for row in streamed_a] == [
            row.receipt_raw for row in independent_candidates]
        assert [row.artifact_closure() for row in streamed_a] == [
            row.artifact_closure() for row in independent_candidates]
        assert [row.receipt_raw for row in streamed_a_again] == [
            row.receipt_raw for row in streamed_a]
        assert [row.artifact_closure() for row in streamed_a_again] == [
            row.artifact_closure() for row in streamed_a]
        assert streamed_b

        # A mid-stream operational failure must abort the ephemeral worker;
        # it must not close normally or leave a reusable session capability.
        worker_events = []

        class FailingLiveWorker:
            def __init__(self):
                self.request_count = 0
                worker_events.append("started")

            def execute(self, _request):
                self.request_count += 1
                worker_events.append("failed")
                raise INDEPENDENT.AnyonWikiSL2IndependentValidityOperationalUnavailable(
                    "injected live-worker failure")

            def close(self):
                worker_events.append("closed")

            def abort(self):
                worker_events.append("aborted")

        original_live_worker = INDEPENDENT._LiveJuliaWorker
        INDEPENDENT._LiveJuliaWorker = FailingLiveWorker
        try:
            try:
                with independent.live_record_stream():
                    list(independent.iter_record(record_id))
            except INDEPENDENT.AnyonWikiSL2IndependentValidityOperationalUnavailable:
                pass
            else:
                raise AssertionError("a failed live Julia stream was accepted")
        finally:
            INDEPENDENT._LiveJuliaWorker = original_live_worker
        assert worker_events == ["started", "failed", "aborted"]
        assert independent._live_worker is None

        static_s_calls = 0
        field_context_calls = 0
        primary_closure_validations = 0
        original_static_s = PRIMARY._evaluate_exact_s_conditions
        original_field_context = PRIMARY._construct_exact_field_context
        original_primary_recursive_closure = PRIMARY._recursive_closure

        def counted_static_s(*args, **kwargs):
            nonlocal static_s_calls
            static_s_calls += 1
            return original_static_s(*args, **kwargs)

        def counted_field_context(*args, **kwargs):
            nonlocal field_context_calls
            field_context_calls += 1
            return original_field_context(*args, **kwargs)

        def counted_primary_recursive_closure(*args, **kwargs):
            nonlocal primary_closure_validations
            primary_closure_validations += 1
            return original_primary_recursive_closure(*args, **kwargs)

        PRIMARY._evaluate_exact_s_conditions = counted_static_s
        PRIMARY._construct_exact_field_context = counted_field_context
        PRIMARY._recursive_closure = counted_primary_recursive_closure
        try:
            primary_candidates = list(primary.iter_record(record_id))
        finally:
            PRIMARY._evaluate_exact_s_conditions = original_static_s
            PRIMARY._construct_exact_field_context = original_field_context
            PRIMARY._recursive_closure = original_primary_recursive_closure
        assert len(primary_candidates) == len(independent_candidates)
        assert primary_closure_validations == 1
        assert static_s_calls == len({
            candidate.receipt["body"]["pair_identity"]["source_block_id"]
            for candidate in primary_candidates})
        assert field_context_calls == len({
            (
                candidate.receipt["body"]["pair_identity"]["source_block_id"],
                candidate.receipt["body"]["summary"]["derived"][
                    "common_theta_order"],
            )
            for candidate in primary_candidates})
        cache_candidate = primary_candidates[0]
        cache_receipt = cache_candidate.receipt
        cache_artifacts = cache_candidate.artifact_closure()
        parse_reference = cache_receipt["body"]["bindings"][
            "primary_parse_receipt"]
        primary_parse = CI.loads_exact_json(cache_artifacts[
            parse_reference["artifact_id"]].decode("utf-8"))
        fp_reference = cache_receipt["body"]["bindings"][
            "exact_based_ring_fp_derivation"]
        fp_document = CI.loads_exact_json(cache_artifacts[
            fp_reference["artifact_id"]].decode("utf-8"))
        pair_identity = cache_receipt["body"]["pair_identity"]
        block = primary_parse["body"]["blocks"][
            pair_identity["block_ordinal"] - 1]
        h_vector = block["h_vectors"][
            pair_identity["pair_ordinal_within_block"] - 1]
        fresh_equations, fresh_summary = PRIMARY._evaluate_pair(
            fp_document, block, h_vector)
        assert fresh_equations == cache_receipt["body"]["equation_results"]
        assert fresh_summary == cache_receipt["body"]["summary"]
        assert "_block_cache" not in inspect.signature(
            PRIMARY.build_from_primary_parse).parameters
        _must_primary_reject(
            lambda: PRIMARY._BlockEvaluationCache(
                fp_document, block, _factory_token=object()),
            "caller-minted block cache")
        parse_candidate = primary._parse.build(record_id)
        legitimate_cache = PRIMARY._new_block_evaluation_cache(
            fp_document, block)
        _must_primary_reject(
            lambda: PRIMARY._build_from_primary_parse(
                parse_candidate,
                block_ordinal=pair_identity["block_ordinal"],
                pair_ordinal_within_block=pair_identity[
                    "pair_ordinal_within_block"],
                _block_cache=legitimate_cache,
                _factory_token=object()),
            "block cache crossing the public factory boundary")
        for primary_candidate, independent_candidate in zip(
                primary_candidates, independent_candidates):
            result = JOIN.validate_primary_independent_pair(
                primary_candidate.receipt,
                primary_candidate.artifact_closure(),
                independent_candidate.receipt,
                independent_candidate.artifact_closure())
            assert result["primary_independent_exact_projection_agreement"] is True
            assert result["all_fourteen_equations_retained"] is True
            assert all(value is False for key, value in result.items()
                       if key.endswith("_authority"))

        original_evaluate_pair = PRIMARY._evaluate_pair
        original_primary_validate_receipt = PRIMARY.validate_receipt
        original_primary_recursive_closure = PRIMARY._recursive_closure
        original_independent_validate = INDEPENDENT.validate_with_artifacts
        original_kernel_validate = INDEPENDENT._validate_kernel_result
        original_parse_join = (
            JOIN.PARSE_CONTRACT.validate_primary_independent_pair)
        parse_join_calls = 0

        def counted_parse_join(*args, **kwargs):
            nonlocal parse_join_calls
            parse_join_calls += 1
            return original_parse_join(*args, **kwargs)

        JOIN.PARSE_CONTRACT.validate_primary_independent_pair = (
            counted_parse_join)
        record_join = JOIN.AnyonWikiSL2LiveRecordJoinContext(
            primary_candidates[0], independent_candidates[0])
        assert parse_join_calls == 1
        try:
            PRIMARY._evaluate_pair = lambda *_args, **_kwargs: (
                (_ for _ in ()).throw(AssertionError(
                    "live join recomputed primary mathematics")))
            PRIMARY.validate_receipt = lambda *_args, **_kwargs: (
                (_ for _ in ()).throw(AssertionError(
                    "live join revalidated a primary factory receipt")))
            PRIMARY._recursive_closure = lambda *_args, **_kwargs: (
                (_ for _ in ()).throw(AssertionError(
                    "live join retraversed primary record evidence")))
            INDEPENDENT.validate_with_artifacts = lambda *_args, **_kwargs: (
                (_ for _ in ()).throw(AssertionError(
                    "live join revalidated a record execution per pair")))
            INDEPENDENT._validate_kernel_result = lambda *_args, **_kwargs: (
                (_ for _ in ()).throw(AssertionError(
                    "live join revalidated the independent kernel result")))
            JOIN.PARSE_CONTRACT.validate_primary_independent_pair = (
                lambda *_args, **_kwargs: (_ for _ in ()).throw(
                    AssertionError("live record join repeated its parse join")))
            live = record_join.join(
                primary_candidates[0], independent_candidates[0])
            second_live = record_join.join(
                primary_candidates[1], independent_candidates[1])
        finally:
            PRIMARY._evaluate_pair = original_evaluate_pair
            PRIMARY.validate_receipt = original_primary_validate_receipt
            PRIMARY._recursive_closure = original_primary_recursive_closure
            INDEPENDENT.validate_with_artifacts = original_independent_validate
            INDEPENDENT._validate_kernel_result = original_kernel_validate
            JOIN.PARSE_CONTRACT.validate_primary_independent_pair = (
                original_parse_join)
        assert live["primary_factory_evaluation_bound"] is True
        assert live["primary_mathematics_freshly_replayed_by_join"] is False
        assert live["primary_independent_exact_projection_agreement"] is True
        assert second_live["primary_independent_exact_projection_agreement"] is True
        distinct_primary = primary.build_pair(
            record_id, block_ordinal=1, pair_ordinal_within_block=1)
        _must_reject(
            lambda: record_join.join(
                distinct_primary, independent_candidates[0]),
            "another primary record evidence closure")
        science_projection = JOIN.science_result_projection(live)
        implementation_projection = JOIN.implementation_result_projection(live)
        changed_receipts = copy.deepcopy(live)
        changed_receipts["primary_receipt_id"] = "changed-primary-receipt"
        changed_receipts["independent_receipt_id"] = "changed-independent-receipt"
        assert JOIN.science_result_projection(
            changed_receipts) == science_projection
        assert JOIN.implementation_result_projection(
            changed_receipts) != implementation_projection
        changed_science = copy.deepcopy(live)
        changed_science["summary"]["failure_count"] += 1
        assert JOIN.science_result_projection(
            changed_science) != science_projection

        candidate = independent_candidates[0]
        INDEPENDENT.replay_with_artifacts(
            candidate.receipt, candidate.artifact_closure())
        parse_reference = candidate.receipt["body"]["bindings"][
            "independent_parse_receipt"]
        parse_receipt = CI.loads_exact_json(candidate.artifact_closure()[
            parse_reference["artifact_id"]].decode("utf-8"))
        request, _fp = INDEPENDENT._kernel_request(
            parse_receipt, candidate.artifact_closure())
        differential_parse = independent._parse.build(
            "anyonwiki:based-ring:FR_2_1_0_2")
        differential_request, _differential_fp = INDEPENDENT._kernel_request(
            differential_parse.receipt,
            differential_parse.artifact_closure())
        completed = subprocess.run(
            [os.environ["JULIA_BIN"], "--startup-file=no", "--history-file=no",
             "--project=" + os.environ["JULIA_VERIFY_PROJECT"],
             str(DIFFERENTIAL)],
            input=CI.canonical_json(differential_request), text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            cwd=REPOSITORY_ROOT, check=False)
        if completed.returncode != 0:
            raise AssertionError(
                "cyclotomic/QQBar exact differential failed: " +
                completed.stderr)
        differential = CI.loads_exact_json(completed.stdout)
        assert differential == {
            "schema": (
                "anyonwiki-sl2-cyclotomic-differential-test@v1-candidate"),
            "status": "PASS",
            "block_count": 1,
            "exact_cyclotomic_block_count": 1,
            "exact_cyclotomic_gauss_only_block_count": 1,
            "complete_qqbar_differential_block_count": 1,
            "complete_science_projection_equal": True,
            "numerical_tolerance_used": False,
            "equation_omission_used": False,
            "rank_or_record_cap_used": False,
        }
        execution_reference = candidate.receipt["body"]["bindings"][
            "independent_execution"]
        execution = CI.loads_exact_json(candidate.artifact_closure()[
            execution_reference["artifact_id"]].decode("utf-8"))
        baseline_observations = execution["implementation_observations"]

        changed_s = copy.deepcopy(request)
        changed_s["blocks"][0]["s_coordinates"][0]["s_exact_value"] = {
            "rat": [0, 1]}
        changed_s_result = original_run(changed_s)
        assert changed_s_result["results"][0]["summary"][
            "failure_count"] > 0
        noncyclotomic_s = copy.deepcopy(request)
        noncyclotomic_s["blocks"][0]["s_coordinates"][0][
            "s_exact_value"] = {
                "coeffs": [-1, -1, 0, 1],
                "root_order": "real_imag_lex_exact@v1",
                "root_index": 1,
            }
        noncyclotomic_result = original_run(noncyclotomic_s)
        noncyclotomic_observations = noncyclotomic_result[
            "implementation_observations"]
        assert noncyclotomic_observations["block_count"] == (
            baseline_observations["block_count"])
        assert noncyclotomic_observations[
            "exact_cyclotomic_block_count"] == baseline_observations[
                "exact_cyclotomic_block_count"] - 1
        assert noncyclotomic_observations[
            "exact_cyclotomic_gauss_only_block_count"] == (
                baseline_observations[
                    "exact_cyclotomic_gauss_only_block_count"] + 1)
        assert noncyclotomic_observations[
            "complete_qqbar_fallback_block_count"] == baseline_observations[
                "complete_qqbar_fallback_block_count"]
        assert noncyclotomic_observations[
            "cyclotomic_projection_enabled"] is True
        assert all(noncyclotomic_observations[key] is False for key in (
            "numerical_tolerance_used", "equation_omission_used",
            "rank_or_record_cap_used"))
        assert noncyclotomic_result["results"][0]["summary"][
            "failure_count"] > 0
        changed_h = copy.deepcopy(request)
        changed_h["blocks"][0]["h_vectors"][0]["coordinates"][0][
            "exact_value"] = {
                "numerator": 1, "denominator": 2,
                "normalization": "unique_representative_in_[0,1)@v1"}
        changed_h_result = original_run(changed_h)
        assert changed_h_result["results"][0]["summary"][
            "failure_count"] > 0

        escalated = copy.deepcopy(execution)
        escalated["source_truth_authority"] = True
        _must_reject(
            lambda: INDEPENDENT._validate_kernel_result(escalated, request),
            "kernel authority escalation")
        omitted = copy.deepcopy(execution)
        omitted["results"][0]["equation_results"].pop()
        _must_reject(
            lambda: INDEPENDENT._validate_kernel_result(omitted, request),
            "equation omission")
        reordered = copy.deepcopy(execution)
        reordered["results"].reverse()
        _must_reject(
            lambda: INDEPENDENT._validate_kernel_result(reordered, request),
            "pair reordering")
        boolean_count = copy.deepcopy(execution)
        boolean_count["results"][0]["equation_results"][0][
            "quantifier_total"] = True
        _must_reject(
            lambda: INDEPENDENT._validate_kernel_result(boolean_count, request),
            "Boolean count")
        forged_route = copy.deepcopy(execution)
        forged_route["implementation_observations"][
            "exact_cyclotomic_block_count"] = True
        _must_reject(
            lambda: INDEPENDENT._validate_kernel_result(forged_route, request),
            "forged exact-arithmetic route census")

        incomplete = candidate.artifact_closure()
        incomplete.pop(execution_reference["artifact_id"])
        _must_be_operational(
            lambda: INDEPENDENT.validate_with_artifacts(
                candidate.receipt, incomplete),
            "missing record execution")
        _must_disagree(
            lambda: JOIN.validate_primary_independent_pair(
                primary_candidates[0].receipt,
                primary_candidates[0].artifact_closure(),
                independent_candidates[1].receipt,
                independent_candidates[1].artifact_closure()),
            "cross-pair substitution")

    print(
        "anyonwiki_sl2_source_datum_validity_independent_test=PASS "
        "one_julia_process_per_record one_primary_S_evaluation_per_block "
        "all_fourteen_equations exact_primary_independent_join science_"
        "implementation_digest_split S_h_one_faults no_first_error_stop "
        "exact_cyclotomic_complete_QQBar_differential_fallback "
        "no_per_pair_record_execution_revalidation "
        "one_recursive_primary_and_independent_record_evidence_closure "
        "one_live_parse_join_per_record "
        "one_live_julia_worker_A_B_A_exact_replay "
        "midstream_live_worker_failure_aborts_without_close "
        "authority_false")


if __name__ == "__main__":
    main()
