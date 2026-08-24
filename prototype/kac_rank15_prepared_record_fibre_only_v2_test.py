#!/usr/bin/env python3
"""Cheap synthetic qualification for the Kac prepared→fibre v2 scaffold.

No external source, SAT proposer, real rank-15 subject, Julia process, or
long-running cohort is entered.  Repeated rank-one subjects exercise the
existing exact two-route fibre while retaining eleven distinct occurrences.
"""

from __future__ import annotations

import copy
import hashlib
import io
import inspect
import os
from pathlib import Path
import pickle
import sys
import tempfile
import time

import canonical_identity as CI
import jsonschema
import kac_rank15_prepared_record_bundle_v2 as RECORD
import kac_rank15_prepared_record_fibre_only_v2 as SUCCESSOR


def _sha(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _rank_one_subject():
    return {
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "zero_coefficients_implicit": True,
    }


def _synthetic_records():
    subject = _rank_one_subject()
    subject_sha = hashlib.sha256(CI.canonical_bytes(subject)).hexdigest()
    return [{
        "record_id": "KAC:SYNTHETIC-%02d" % ordinal,
        "source_record_sha256": _sha("source-%02d" % ordinal),
        "source_fusion_field_sha256": _sha("fusion-%02d" % ordinal),
        "exact_subject_sha256": subject_sha,
        "subject": subject,
        "n_validity": {
            "n_validity_outcome": "PROVED_VALID",
            "logical_n_id": "synthetic-logical-n-%02d" % ordinal,
        },
        "canonical_summary": {
            "canonicalization_route": RECORD.FEEDBACK.CANONICAL_ROUTE,
            "canonical_payload_sha256": _sha("payload-%02d" % ordinal),
            "canonical_automorphism_order": 1,
            "canonicalization_proposal_only": True,
            "category_equivalence_authority": False,
        },
    } for ordinal in range(1, RECORD.RECORD_COUNT + 1)]


def _capability():
    return RECORD._nonproduction_seal_prepared(
        _synthetic_records(), _token=RECORD._NONPRODUCTION_TEST_TOKEN)


def _rejects(call, exception, label: str) -> None:
    try:
        call()
    except exception:
        return
    raise AssertionError("accepted " + label)


def _forbidden_counter(counter, label):
    def forbidden(*_args, **_kwargs):
        counter.append(label)
        raise AssertionError("entered forbidden " + label)
    return forbidden


def _assert_prepared_boundary(capability) -> None:
    _rejects(
        lambda: RECORD.require_prepared_cohort(capability),
        RECORD.KacRank15PreparedRecordRejected,
        "synthetic capability at production prepared boundary")
    prepared = RECORD._require_synthetic_prepared_cohort(
        capability, _token=RECORD._NONPRODUCTION_TEST_TOKEN)
    assert len(prepared["records"]) == 11
    assert capability.exact_prepared_cohort_local_authority is False
    _rejects(
        lambda: RECORD.PreparedRecordCohort(prepared),
        RECORD.KacRank15PreparedRecordRejected,
        "caller-minted prepared capability")
    _rejects(
        lambda: RECORD._seal("caller-production", prepared["records"]),
        RECORD.KacRank15PreparedRecordRejected,
        "caller-minted production seal")
    _rejects(
        lambda: RECORD._seal_synthetic(
            "caller-synthetic", prepared["records"]),
        RECORD.KacRank15PreparedRecordRejected,
        "synthetic seal without private token")
    _rejects(
        lambda: pickle.dumps(capability), TypeError,
        "serialized prepared capability")
    _rejects(
        lambda: copy.copy(capability), TypeError,
        "copied prepared capability")
    _rejects(
        lambda: copy.deepcopy(capability), TypeError,
        "deep-copied prepared capability")
    _rejects(
        lambda: setattr(capability, "_prepared_sha256", "0" * 64),
        TypeError, "mutated prepared capability")
    detached = RECORD._require_synthetic_prepared_cohort(
        capability, _token=RECORD._NONPRODUCTION_TEST_TOKEN)
    detached["records"][0]["record_id"] = "KAC:CALLER-MUTATION"
    assert RECORD._require_synthetic_prepared_cohort(
        capability, _token=RECORD._NONPRODUCTION_TEST_TOKEN)["records"][0][
            "record_id"] != "KAC:CALLER-MUTATION"
    _rejects(
        lambda: RECORD._require_synthetic_prepared_cohort(capability),
        RECORD.KacRank15PreparedRecordRejected,
        "synthetic capability without private token")
    reopen_source = inspect.getsource(
        RECORD._reopen_prepared_record_bundle_core)
    build_source = inspect.getsource(
        RECORD._build_prepared_record_bundle_core)
    assert "propose=False" in reopen_source
    assert "_PRODUCTION_CANONICAL_PROPOSE" not in reopen_source
    assert "_PRODUCTION_SEAL" in build_source
    assert "_PRODUCTION_SEAL" in reopen_source
    assert "_token=_PRODUCTION_MINT_TOKEN" in build_source
    assert "_token=_PRODUCTION_MINT_TOKEN" in reopen_source
    assert RECORD._PRODUCTION_CANONICAL_PROPOSE is (
        RECORD.CANONICAL.propose_certificate_bundle_untrusted)
    RECORD._PRODUCTION_GUARD()
    prepared_schema = CI.loads_exact_json(
        RECORD.SCHEMA_PATH.read_text(encoding="utf-8"))
    fibre_schema = CI.loads_exact_json(
        SUCCESSOR.SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(prepared_schema)
    jsonschema.Draft202012Validator.check_schema(fibre_schema)
    execution = prepared_schema["$defs"]["body"]["properties"][
        "execution_scope"]["properties"]
    assert execution[
        "cross_process_reopen_replays_source_n_and_canonical_validator"
        ]["const"] is True
    assert execution[
        "cross_process_reopen_calls_canonical_proposer"]["const"] is False
    assert execution["prepared_subject_cache_profile"]["const"] == (
        "UNACTIVATED_INTERFACE_ONLY")


def _assert_prepared_helper_closure(parent: str) -> None:
    helpers = (
        ("_copy_exact", "_PRODUCTION_COPY_EXACT"),
        ("_canonical_bytes", "_PRODUCTION_CANONICAL_BYTES"),
        ("_sha256", "_PRODUCTION_SHA256"),
        ("_domain_id", "_PRODUCTION_DOMAIN_ID"),
        ("_bundle_id", "_PRODUCTION_BUNDLE_ID"),
        ("_independent_replay", "_PRODUCTION_VALIDATE_INDEPENDENT_REPLAY"),
        ("_canonical_summary", "_PRODUCTION_CANONICAL_SUMMARY"),
    )
    source_codes = {
        RECORD.SOURCE_PRIMARY.KacNativeClaimSession.build.__code__,
        RECORD.SOURCE_INDEPENDENT.KacNativeClaimReplaySession.replay.__code__,
        RECORD._record_evidence.__code__,
    }
    public = RECORD.build_prepared_record_bundle
    for helper_index, (definition_name, alias_name) in enumerate(helpers):
        original_definition = getattr(RECORD, definition_name)
        original_alias = getattr(RECORD, alias_name)
        for mode_index, mode in enumerate(("direct", "alias", "dual")):
            entered = []
            source_entries = []
            forged = _forbidden_counter(
                entered, "%s-%s" % (definition_name, mode))
            output = os.path.join(
                parent, "prepared-guard-%02d-%d" % (
                    helper_index, mode_index))

            def profiler(frame, event, _arg):
                if event == "call" and frame.f_code in source_codes:
                    source_entries.append(frame.f_code.co_name)
                return profiler

            prior = sys.getprofile()
            try:
                if mode in {"direct", "dual"}:
                    setattr(RECORD, definition_name, forged)
                if mode in {"alias", "dual"}:
                    setattr(RECORD, alias_name, forged)
                sys.setprofile(profiler)
                _rejects(
                    lambda: public(
                        primary_session=None, independent_session=None,
                        output_root=output),
                    RECORD.KacRank15PreparedRecordRejected,
                    "%s %s substitution" % (definition_name, mode))
            finally:
                sys.setprofile(prior)
                setattr(RECORD, definition_name, original_definition)
                setattr(RECORD, alias_name, original_alias)
            assert entered == []
            assert source_entries == []
            assert not os.path.exists(output)


def _run_with_record_stage_poison(capability, output: str):
    names = (
        "_PRODUCTION_PRIMARY_BUILD",
        "_PRODUCTION_INDEPENDENT_REPLAY",
        "_PRODUCTION_SOURCE_SUBJECT",
        "_PRODUCTION_N_VALIDITY",
        "_PRODUCTION_LOGICAL_N",
        "_PRODUCTION_CANONICAL_PROPOSE",
        "_PRODUCTION_CANONICAL_VALIDATE",
    )
    entered = []
    original = {name: getattr(RECORD, name) for name in names}
    definitions = (
        (RECORD.SOURCE_PRIMARY.KacNativeClaimSession, "build"),
        (RECORD.SOURCE_INDEPENDENT.KacNativeClaimReplaySession, "replay"),
        (RECORD.NATIVE, "validate_artifact_closure"),
        (RECORD.FEEDBACK, "_source_subject"),
        (RECORD.FEEDBACK, "_run_n_validity"),
        (RECORD.FEEDBACK, "_logical_n"),
        (RECORD.CANONICAL, "propose_certificate_bundle_untrusted"),
        (RECORD.CANONICAL, "validate_certificate_bundle"),
    )
    feedback_aliases = (
        (RECORD.FEEDBACK, "_PRODUCTION_N_DECODE"),
        (RECORD.FEEDBACK, "_PRODUCTION_N_BUILD_ADMISSION"),
        (RECORD.FEEDBACK, "_PRODUCTION_N_REPLAY_ADMISSION"),
        (RECORD.FEEDBACK, "_PRODUCTION_LOGICAL_N"),
    )
    original_definitions = {
        (id(owner), attribute): (owner, getattr(owner, attribute))
        for owner, attribute in definitions + feedback_aliases}
    try:
        for name in names:
            setattr(RECORD, name, _forbidden_counter(entered, name))
        for owner, attribute in definitions + feedback_aliases:
            setattr(owner, attribute, _forbidden_counter(
                entered, "%s.%s" % (owner.__name__, attribute)))
        result = SUCCESSOR._run_fibre_only_for_test(
            capability=capability, output_root=output,
            worker=SUCCESSOR._PRODUCTION_ENUMERATE_FIBRE,
            _token=SUCCESSOR._TEST_TOKEN)
    finally:
        for (_owner_id, attribute), (owner, value) in (
                original_definitions.items()):
            setattr(owner, attribute, value)
        for name, value in original.items():
            setattr(RECORD, name, value)
    assert entered == []
    return result


def _assert_synthetic_cannot_cross_public(capability, parent: str) -> None:
    output = os.path.join(parent, "public-synthetic")
    fibre_entries = []

    def profiler(frame, event, _arg):
        if (
                event == "call" and frame.f_code is
                SUCCESSOR.FIBRE.enumerate_complete_fibre.__code__):
            fibre_entries.append("enumerate_complete_fibre")
        return profiler

    prior = sys.getprofile()
    try:
        sys.setprofile(profiler)
        _rejects(
            lambda: SUCCESSOR.run_fibre_only(
                capability=capability, output_root=output),
            RECORD.KacRank15PreparedRecordRejected,
            "synthetic capability at public fibre run")
    finally:
        sys.setprofile(prior)
    assert fibre_entries == []
    assert not os.path.exists(output)
    _rejects(
        lambda: SUCCESSOR.validate_run_result(
            {}, output_root=os.path.join(parent, "absent"),
            capability=capability),
        RECORD.KacRank15PreparedRecordRejected,
        "synthetic capability at public persisted validator")


def _assert_fibre_helper_closure(capability, parent: str) -> None:
    helpers = (
        ("_copy_exact", "_PRODUCTION_COPY_EXACT"),
        ("_canonical_bytes", "_PRODUCTION_CANONICAL_BYTES"),
        ("_sha256", "_PRODUCTION_SHA256"),
        ("_emit_operational_progress", "_PRODUCTION_EMIT_PROGRESS"),
        ("_pair_progress_observer", "_PRODUCTION_PAIR_PROGRESS_OBSERVER"),
        ("_domain_id", "_PRODUCTION_DOMAIN_ID"),
        ("_pair_id", "_PRODUCTION_PAIR_ID"),
        ("_run_id", "_PRODUCTION_RUN_ID"),
        ("_within", "_PRODUCTION_WITHIN"),
        ("_safe_file", "_PRODUCTION_SAFE_FILE"),
        ("_expected_pairs", "_PRODUCTION_EXPECTED_PAIRS"),
    )
    public = SUCCESSOR.run_fibre_only
    worker_code = SUCCESSOR.FIBRE.enumerate_complete_fibre.__code__
    for helper_index, (definition_name, alias_name) in enumerate(helpers):
        original_definition = getattr(SUCCESSOR, definition_name)
        original_alias = getattr(SUCCESSOR, alias_name)
        for mode_index, mode in enumerate(("direct", "alias", "dual")):
            entered = []
            worker_entries = []
            path_entries = []
            forged = _forbidden_counter(
                entered, "%s-%s" % (definition_name, mode))
            output = os.path.join(
                parent, "fibre-guard-%02d-%d" % (
                    helper_index, mode_index))
            original_realpath = SUCCESSOR.os.path.realpath
            original_read_bytes = SUCCESSOR.Path.read_bytes

            def profiler(frame, event, _arg):
                if event == "call" and frame.f_code is worker_code:
                    worker_entries.append("enumerate_complete_fibre")
                return profiler

            def forbidden_realpath(*_args, **_kwargs):
                path_entries.append("realpath")
                raise AssertionError("entered path I/O before helper guard")

            def forbidden_read_bytes(*_args, **_kwargs):
                path_entries.append("read_bytes")
                raise AssertionError("entered path I/O before helper guard")

            prior = sys.getprofile()
            try:
                if mode in {"direct", "dual"}:
                    setattr(SUCCESSOR, definition_name, forged)
                if mode in {"alias", "dual"}:
                    setattr(SUCCESSOR, alias_name, forged)
                SUCCESSOR.os.path.realpath = forbidden_realpath
                SUCCESSOR.Path.read_bytes = forbidden_read_bytes
                sys.setprofile(profiler)
                _rejects(
                    lambda: public(
                        capability=capability, output_root=output),
                    SUCCESSOR.KacRank15FibreOnlyRejected,
                    "%s %s substitution" % (definition_name, mode))
            finally:
                sys.setprofile(prior)
                SUCCESSOR.os.path.realpath = original_realpath
                SUCCESSOR.Path.read_bytes = original_read_bytes
                setattr(SUCCESSOR, definition_name, original_definition)
                setattr(SUCCESSOR, alias_name, original_alias)
            assert entered == []
            assert worker_entries == []
            assert path_entries == []
            assert not os.path.exists(output)


def _assert_complete_result(result, output, capability) -> None:
    body = result["body"]
    assert result["schema"] == SUCCESSOR.RUN_SCHEMA
    assert body["record_count"] == 11
    assert body["ordered_pair_count"] == 121
    assert len(body["pair_bindings"]) == 121
    assert [row["pair_ordinal"] for row in body["pair_bindings"]] == list(
        range(1, 122))
    assert len(list(Path(output).joinpath("pairs").glob("pair_*.json"))) == 121
    assert Path(output, SUCCESSOR.RUN_FILE).is_file()
    assert body["counters"] == {
        "complete_fibre_call_count": 121,
        "pair_diagnostic_publish_count": 121,
        "record_stage_call_count": 0,
        "source_profile_build_count": 0,
        "n_validity_replay_count": 0,
        "canonical_proposal_count": 0,
        "canonical_validator_count": 0,
    }
    assert body["execution_scope"] == {
        "all_121_ordered_pairs_including_diagonal": True,
        "source_order_and_occurrence_multiplicity_retained": True,
        "subset_or_pair_cap_present": False,
        "prepared_cache_profile": "UNACTIVATED_INTERFACE_ONLY",
        "final_requires_all_pair_diagnostics": True,
    }
    assert not any(body["authority_boundaries"].values())
    fibre_entries = []

    def profiler(frame, event, _arg):
        if (
                event == "call" and frame.f_code is
                SUCCESSOR.FIBRE.enumerate_complete_fibre.__code__):
            fibre_entries.append("enumerate_complete_fibre")
        return profiler

    prior_profiler = sys.getprofile()
    try:
        sys.setprofile(profiler)
        reopened = SUCCESSOR._validate_run_result_for_test(
            result, output_root=output, capability=capability,
            _token=SUCCESSOR._TEST_TOKEN)
    finally:
        sys.setprofile(prior_profiler)
    assert fibre_entries == []
    assert CI.canonical_bytes(reopened) == CI.canonical_bytes(result)
    for binding in body["pair_bindings"]:
        pair = CI.loads_exact_json(
            Path(output, binding["relative_path"]).read_text(
                encoding="utf-8"))
        assert pair["body"]["fibre_result"]["mapping_count"] == 1
        assert not any(pair["body"]["authority_boundaries"].values())


def _progress_events(raw: str):
    events = []
    for line in raw.splitlines():
        assert line.startswith(SUCCESSOR._PROGRESS_PREFIX)
        events.append(CI.loads_exact_json(
            line[len(SUCCESSOR._PROGRESS_PREFIX):]))
    return events


def _assert_inner_progress_cadence() -> None:
    times = iter((0.0, 1.0, 1199.0, 1200.0, 2999.0, 3000.0,
                  8000.0, 8001.0))
    emitted = []
    original = SUCCESSOR._PRODUCTION_EMIT_PROGRESS
    try:
        SUCCESSOR._PRODUCTION_EMIT_PROGRESS = lambda **row: emitted.append(row)
        observer = SUCCESSOR._pair_progress_observer(
            ordinal=7, source_record_id="KAC:S", target_record_id="KAC:T",
            clock=lambda: next(times))
        base = {
            "phase": "PRIMARY_CONSTRAINT_BACKTRACK",
            "colour_preserving_candidate_bijection_count": 10000,
            "search_nodes_visited": 0,
        }
        observer(dict(
            base, state="STARTED", complete_candidates_checked=0))
        for completed, nodes in ((100, 1000), (200, 2000), (300, 3000),
                                 (400, 4000), (500, 5000)):
            observer(dict(
                base, state="OBSERVED",
                complete_candidates_checked=completed,
                search_nodes_visited=nodes))
        observer(dict(
            base, state="RETURNED", complete_candidates_checked=600,
            search_nodes_visited=6000))
    finally:
        SUCCESSOR._PRODUCTION_EMIT_PROGRESS = original
    assert [row["state"] for row in emitted] == [
        "STARTED", "OBSERVED", "OBSERVED", "OBSERVED", "RETURNED"]
    assert all(row["ordinal"] == 7 for row in emitted)
    assert all(row["phase"] == "PRIMARY_CONSTRAINT_BACKTRACK"
               for row in emitted)
    assert "search_nodes_visited=6000" in emitted[-1]["message"]


def _assert_observed_production_loop(
        capability, parent: str, expected_result) -> None:
    output = os.path.join(parent, "observed-production-loop")
    prepared = SUCCESSOR._synthetic_prepared(
        capability, _token=SUCCESSOR._TEST_TOKEN)
    capture = io.StringIO()
    original_stderr = sys.stderr
    try:
        sys.stderr = capture
        SUCCESSOR._PRODUCTION_GUARD()
        observed = SUCCESSOR._PRODUCTION_RUN_PREPARED_CORE(
            prepared=prepared, output_root=output, repo=SUCCESSOR.REPO,
            worker=SUCCESSOR.FIBRE.enumerate_complete_fibre,
            observe_inner_fibre=True)
    finally:
        sys.stderr = original_stderr
    assert CI.canonical_bytes(observed) == CI.canonical_bytes(expected_result)
    events = _progress_events(capture.getvalue())
    expected = [
        ("COMPLETE_N_FIBRE", "STARTED"),
        ("PRIMARY_CONSTRAINT_BACKTRACK", "STARTED"),
        ("PRIMARY_CONSTRAINT_BACKTRACK", "RETURNED"),
        ("INDEPENDENT_FIXED_ORDER_CONSTRAINT_BACKTRACK", "STARTED"),
        ("INDEPENDENT_FIXED_ORDER_CONSTRAINT_BACKTRACK", "RETURNED"),
        ("COMPLETE_N_FIBRE", "RETURNED"),
    ]
    assert len(events) == 121 * len(expected)
    for ordinal in range(1, 122):
        rows = events[(ordinal - 1) * len(expected):ordinal * len(expected)]
        assert [(row["phase"], row["state"]) for row in rows] == expected
        assert all(row["unit_ordinal"] == ordinal for row in rows)


class _BrokenStderr:
    def write(self, _value):
        raise OSError("synthetic stderr failure")

    def flush(self):
        raise OSError("synthetic stderr failure")


def _assert_atomic_failure(capability, parent: str) -> None:
    output = os.path.join(parent, "partial")
    entered = []

    def worker(source, target):
        entered.append(len(entered) + 1)
        if len(entered) == 5:
            raise RuntimeError("synthetic fifth-pair interruption")
        return SUCCESSOR.FIBRE.enumerate_complete_fibre(source, target)

    capture = io.StringIO()
    original_stderr = sys.stderr
    try:
        sys.stderr = capture
        _rejects(
            lambda: SUCCESSOR._run_fibre_only_for_test(
                capability=capability, output_root=output, worker=worker,
                _token=SUCCESSOR._TEST_TOKEN),
            RuntimeError, "operational pair failure")
    finally:
        sys.stderr = original_stderr
    assert entered == [1, 2, 3, 4, 5]
    events = _progress_events(capture.getvalue())
    assert [(row["unit_ordinal"], row["state"]) for row in events] == [
        pair
        for ordinal in range(1, 5)
        for pair in ((ordinal, "STARTED"), (ordinal, "RETURNED"))
    ] + [(5, "STARTED")]
    assert len(list(Path(output, "pairs").glob("pair_*.json"))) == 4
    assert not Path(output, SUCCESSOR.RUN_FILE).exists()


def _assert_progress_is_verdict_inert(
        capability, parent: str, expected_result) -> None:
    output = os.path.join(parent, "broken-progress")
    original_stderr = sys.stderr
    try:
        sys.stderr = _BrokenStderr()
        observed = _run_with_record_stage_poison(capability, output)
    finally:
        sys.stderr = original_stderr
    assert CI.canonical_bytes(observed) == CI.canonical_bytes(expected_result)


def _assert_tamper_and_callpoint_rejection(
        result, output, capability, parent: str) -> None:
    reordered = copy.deepcopy(result)
    reordered["body"]["pair_bindings"][0], reordered["body"][
        "pair_bindings"][1] = (
            reordered["body"]["pair_bindings"][1],
            reordered["body"]["pair_bindings"][0])
    reordered["run_id"] = SUCCESSOR._run_id(reordered["body"])
    _rejects(
        lambda: SUCCESSOR._validate_run_result_for_test(
            reordered, output_root=output, capability=capability,
            _token=SUCCESSOR._TEST_TOKEN),
        SUCCESSOR.KacRank15FibreOnlyRejected,
        "reordered occurrence bindings")

    original_definition = SUCCESSOR.FIBRE.enumerate_complete_fibre
    original_alias = SUCCESSOR._PRODUCTION_ENUMERATE_FIBRE
    original_public = SUCCESSOR.run_fibre_only
    entered = []
    forged = _forbidden_counter(entered, "forged fibre")
    try:
        SUCCESSOR.FIBRE.enumerate_complete_fibre = forged
        SUCCESSOR._PRODUCTION_ENUMERATE_FIBRE = forged
        _rejects(
            lambda: original_public(
                capability=capability,
                output_root=os.path.join(parent, "forged")),
            SUCCESSOR.KacRank15FibreOnlyRejected,
            "definition-plus-alias fibre substitution")
    finally:
        SUCCESSOR.FIBRE.enumerate_complete_fibre = original_definition
        SUCCESSOR._PRODUCTION_ENUMERATE_FIBRE = original_alias
    assert entered == []


def main() -> None:
    started = time.perf_counter()
    capability = _capability()
    _assert_inner_progress_cadence()
    _assert_prepared_boundary(capability)
    signature = inspect.signature(SUCCESSOR.run_fibre_only)
    assert "subset" not in signature.parameters
    assert "cap" not in signature.parameters
    assert "pair_limit" not in signature.parameters
    with tempfile.TemporaryDirectory(
            prefix="autotqft-kac-prepared-fibre-v2-test-") as parent:
        parent = os.path.realpath(parent)
        _assert_prepared_helper_closure(parent)
        _assert_fibre_helper_closure(capability, parent)
        _assert_synthetic_cannot_cross_public(capability, parent)
        output = os.path.join(parent, "complete")
        capture = io.StringIO()
        original_stderr = sys.stderr
        try:
            sys.stderr = capture
            result = _run_with_record_stage_poison(capability, output)
        finally:
            sys.stderr = original_stderr
        events = _progress_events(capture.getvalue())
        assert len(events) == 242
        assert [
            (row["unit_ordinal"], row["unit_count"], row["state"])
            for row in events
        ] == [
            pair
            for ordinal in range(1, 122)
            for pair in (
                (ordinal, 121, "STARTED"),
                (ordinal, 121, "RETURNED"),
            )
        ]
        assert all(not any(
            row[field] for field in (
                "scientific_authority", "execution_authority",
                "resume_authority", "standalone_authority"))
            for row in events)
        _assert_complete_result(result, output, capability)
        _assert_observed_production_loop(
            capability, parent, expected_result=result)
        _assert_progress_is_verdict_inert(capability, parent, result)
        _assert_atomic_failure(capability, parent)
        _assert_tamper_and_callpoint_rejection(
            result, output, capability, parent)
    elapsed = time.perf_counter() - started
    assert elapsed < 5.0
    print(
        "kac_rank15_prepared_record_fibre_only_v2_test: PASS "
        "synthetic_records=11 ordered_pair_occurrences=121 "
        "record_source_n_canonical_post_handoff_calls=0 "
        "partial_pair_files=4 final_on_failure=false "
        "all_serialized_authority=false real_rank15_run=false "
        "elapsed_seconds=%.3f" % elapsed)


if __name__ == "__main__":
    main()
