#!/usr/bin/env python3
"""Cheap fail-open controls for independent-C7 Python stage progress."""

import io

import atlas_fr_independent_c7 as C7
import atlas_fr_independent_c7_test as FIXTURE
import atlas_r_primary_artifact_test as R_TEST
import canonical_gauge_lattice_incremental_candidate_test as KERNEL_TEST
import canonical_identity as CI
import kb_identity_v2 as K2


class BrokenStderr:
    def write(self, _value):
        raise OSError("synthetic stderr failure")

    def flush(self):
        raise OSError("synthetic stderr failure")


def _fake_evaluator(document, **_keywords):
    results = []
    for candidate in document["candidates"]:
        results.append({
            "candidate_id": candidate["candidate_id"],
            "invariant_vector": [
                R_TEST._rat(1)
                for _row in candidate["saturated_kernel_basis"]],
        })
    return ({
        "schema": C7.EVALUATOR_OUTPUT_SCHEMA,
        "input_sha256": C7._sha256(CI.canonical_bytes(document)),
        "candidate_count": len(results),
        "results": results,
        "exact_algebraic_arithmetic": True,
        "primary_c7_orbit_implementation_imported": False,
        "category_identity_minted": False,
        "category_verdict_issued": False,
        "released_authority": False,
        "product_authority": False,
    }, {"schema": "synthetic-runtime@testing-only"})


def _source_without_primary_c7():
    logical = FIXTURE._z3_relabeled()
    n_logical = logical["payload"]["f_logical_presentation"][
        "payload"]["n_logical_presentation"]
    labels, unit, tensor = C7._n_data(n_logical)
    canonical_payload, _minimizers = C7._canonical_ring_and_minimizers(
        labels, unit, tensor)
    return logical, {
        "payload": {
            "based_ring_identity": {"payload": canonical_payload},
        },
    }


def _run(stderr, *, emitter=None):
    logical, subject = _source_without_primary_c7()
    original_stderr = C7.sys.stderr
    original_evaluator = C7._run_evaluator
    original_same = C7._same_identity
    original_emitter = C7._emit_progress
    original_validate_spine = K2.validate_spine_identity
    original_validate_based_ring = K2.validate_based_ring_identity
    original_expected_f_parent = K2.expected_f_parent_identity
    C7.sys.stderr = stderr
    C7._run_evaluator = _fake_evaluator
    C7._same_identity = lambda _left, _right: True
    if emitter is not None:
        C7._emit_progress = emitter
    K2.validate_spine_identity = lambda *_args, **_keywords: None
    K2.validate_based_ring_identity = lambda *_args, **_keywords: None
    K2.expected_f_parent_identity = lambda _subject: {}
    try:
        return C7.replay_category_identity(logical, subject, level="R")
    finally:
        C7.sys.stderr = original_stderr
        C7._run_evaluator = original_evaluator
        C7._same_identity = original_same
        C7._emit_progress = original_emitter
        K2.validate_spine_identity = original_validate_spine
        K2.validate_based_ring_identity = original_validate_based_ring
        K2.expected_f_parent_identity = original_expected_f_parent


def main():
    stream = io.StringIO()
    observed = _run(stream)

    # The activated incremental kernel must preserve the complete scientific
    # replay document produced by the prior Smith-decomposition backend.
    original_kernel = C7.GAUGE_INCREMENTAL.canonical_saturated_left_kernel

    def prior_kernel(matrix, *, observer=None):
        del observer
        return KERNEL_TEST.prior_smith_kernel(matrix)

    C7.GAUGE_INCREMENTAL.canonical_saturated_left_kernel = prior_kernel
    try:
        prior = _run(io.StringIO())
    finally:
        C7.GAUGE_INCREMENTAL.canonical_saturated_left_kernel = original_kernel
    assert CI.canonical_bytes(observed) == CI.canonical_bytes(prior)

    events = []
    for line in stream.getvalue().splitlines():
        assert line.startswith(C7._PROGRESS_PREFIX)
        event = CI.loads_exact_json(line[len(C7._PROGRESS_PREFIX):])
        assert event["scientific_authority"] is False
        assert event["execution_authority"] is False
        assert event["resume_authority"] is False
        assert event["standalone_authority"] is False
        events.append(event)
    phases = [row["phase"] for row in events]
    for phase in (
            "CANONICAL_MINIMIZER_ATLAS", "COORDINATE_UNIVERSE",
            "SOURCE_PRESENTATION", "SIGNATURE_CANDIDATE",
            "GAUGE_KERNEL_DIAGONALIZATION", "GAUGE_KERNEL_PIVOT",
            "GAUGE_KERNEL_CANONICAL_HNF", "GAUGE_KERNEL_VALIDATION",
            "INVARIANT_EVALUATOR", "SIGNATURE_RECONSTRUCTION",
            "SP2_RECONSTRUCTION"):
        assert phase in phases
    candidate_events = [
        row for row in events if row["phase"] == "SIGNATURE_CANDIDATE"]
    assert [(row["unit_ordinal"], row["state"])
            for row in candidate_events] == [
        (1, "STARTED"), (1, "RETURNED"),
        (2, "STARTED"), (2, "RETURNED"),
        (3, "STARTED"), (3, "RETURNED"),
        (4, "STARTED"), (4, "RETURNED"),
    ]
    assert {row["unit_count"] for row in candidate_events} == {4}
    pivot_events = [
        row for row in events if row["phase"] == "GAUGE_KERNEL_PIVOT"]
    assert pivot_events
    assert all(
        1 <= row["unit_ordinal"] <= row["unit_count"]
        for row in pivot_events)
    assert {row["unit_kind"] for row in pivot_events} == {
        "GAUGE_KERNEL_PIVOT_UPPER_BOUND_SLOT"}
    assert all(
        {row["scientific_authority"], row["execution_authority"],
         row["resume_authority"], row["standalone_authority"]} == {False}
        for row in pivot_events)
    hnf_starts = [
        row for row in events
        if row["phase"] == "GAUGE_KERNEL_CANONICAL_HNF" and
        row["state"] == "STARTED"]
    assert len(hnf_starts) == 2
    assert [row["unit_id"].split("|", 1)[0] for row in hnf_starts] == [
        "F-00000000", "R-00000000"]

    broken = _run(BrokenStderr())
    assert CI.canonical_bytes(broken) == CI.canonical_bytes(observed)
    broken_emitter = _run(
        io.StringIO(), emitter=lambda *_args, **_keywords: (
            (_ for _ in ()).throw(RuntimeError("forged emitter failure"))))
    assert CI.canonical_bytes(broken_emitter) == CI.canonical_bytes(observed)

    logical, subject = _source_without_primary_c7()
    original_stderr = C7.sys.stderr
    original_coordinates = C7._coordinate_data
    original_validate_spine = K2.validate_spine_identity
    original_validate_based_ring = K2.validate_based_ring_identity
    interrupted = io.StringIO()
    C7.sys.stderr = interrupted
    K2.validate_spine_identity = lambda *_args, **_keywords: None
    K2.validate_based_ring_identity = lambda *_args, **_keywords: None
    C7._coordinate_data = lambda *_args: (
        (_ for _ in ()).throw(RuntimeError("synthetic interruption")))
    try:
        try:
            C7.replay_category_identity(logical, subject, level="R")
        except RuntimeError:
            pass
        else:
            raise AssertionError("synthetic C7 interruption returned")
    finally:
        C7.sys.stderr = original_stderr
        C7._coordinate_data = original_coordinates
        K2.validate_spine_identity = original_validate_spine
        K2.validate_based_ring_identity = original_validate_based_ring
    interrupted_events = [
        CI.loads_exact_json(line[len(C7._PROGRESS_PREFIX):])
        for line in interrupted.getvalue().splitlines()]
    coordinate_states = [
        row["state"] for row in interrupted_events
        if row["phase"] == "COORDINATE_UNIVERSE"]
    assert coordinate_states == ["STARTED"]

    print(
        "atlas_fr_independent_c7_progress_test=PASS phases=11 "
        "signature_candidates=4 sink_and_emitter_fail_open=true "
        "prior_backend_scientific_bytes_unchanged=true authority=false")


if __name__ == "__main__":
    main()
