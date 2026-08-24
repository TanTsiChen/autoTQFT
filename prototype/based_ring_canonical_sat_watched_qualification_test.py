#!/usr/bin/env python3
"""Fast qualification and production-switch checks for watched DRUP replay.

The switch changes only the proof-checker topology.  It grants no identity,
equivalence, reproduction, admission, release, or product authority.
"""

from __future__ import annotations

import copy
import hashlib
import io
import inspect
import json
from pathlib import Path

import based_ring_canonical_sat as SAT
import canonical_identity as CI
import kac_rank15_external_feedback as KAC
import symmetry_a1_s0 as A1


HERE = Path(__file__).resolve().parent


def _z3_tensor():
    return [
        ["1", "1", "1", 1],
        ["1", "a", "a", 1],
        ["1", "b", "b", 1],
        ["a", "1", "a", 1],
        ["b", "1", "b", 1],
        ["a", "a", "b", 1],
        ["a", "b", "1", 1],
        ["b", "a", "1", 1],
        ["b", "b", "a", 1],
    ]


def _a1_subject(level):
    labels = [str(index) for index in range(level + 1)]
    return {
        "labels": labels,
        "unit": "0",
        "N": [
            [str(left), str(right), str(target), value]
            for left, right, target, value in A1._fusion_rows(level)
        ],
    }


def _fast_subjects():
    with (HERE / "fixtures" / "vec_s3.json").open(
            encoding="utf-8") as handle:
        vec_s3 = json.load(handle)
    subjects = [
        (
            "rank_one_vacuum",
            {
                "labels": ["vacuum"],
                "unit": "vacuum",
                "N": [["vacuum", "vacuum", "vacuum", 1]],
            },
        ),
        (
            "z3_dual_pair",
            {"labels": ["1", "a", "b"], "unit": "1", "N": _z3_tensor()},
        ),
        (
            "z3_reordered_unit",
            {"labels": ["a", "1", "b"], "unit": "1", "N": _z3_tensor()},
        ),
        (
            "vec_s3_noncommutative",
            {
                "labels": vec_s3["basis_labels"],
                "unit": vec_s3["unit_label"],
                "N": [
                    [row["a"], row["b"], row["c"], row["n"]]
                    for row in vec_s3["fusion_coefficients"]
                ],
            },
        ),
        (
            "huge_exact_coefficient",
            {
                "labels": ["x", "1"],
                "unit": "1",
                "N": [
                    ["1", "1", "1", 1],
                    ["1", "x", "x", 1],
                    ["x", "1", "x", 1],
                    ["x", "x", "1", 1],
                    ["x", "x", "x", 2 ** 100],
                ],
            },
        ),
    ]
    subjects.extend(
        ("a1_level_%d" % level, _a1_subject(level))
        for level in range(1, 5)
    )
    return tuple(subjects)


def _kac_projection(certificate):
    payload = certificate["canonical_payload"]
    return {
        "canonicalization_route": KAC.CANONICAL_ROUTE,
        "canonical_payload_sha256": hashlib.sha256(
            CI.canonical_bytes(payload)).hexdigest(),
        "canonical_automorphism_order": payload["automorphism_order"],
        "canonicalization_proposal_only": True,
        "category_equivalence_authority": False,
    }


def _checker_outcome(checker, challenge, proof_lines):
    try:
        result = checker(challenge, proof_lines)
    except ValueError as exc:
        return ("REJECTED", type(exc).__name__, str(exc))
    return ("ACCEPTED", result)


def _progress_events(raw):
    events = []
    for line in raw.splitlines():
        assert line.startswith(SAT._PROGRESS_PREFIX)
        payload = line[len(SAT._PROGRESS_PREFIX):]
        event = json.loads(payload)
        assert CI.canonical_json(event) == payload
        events.append(event)
    return tuple(events)


def _validator_outcome(validator, certificate, blobs):
    try:
        result = validator(copy.deepcopy(certificate), dict(blobs))
    except (RuntimeError, TypeError, ValueError) as exc:
        return ("REJECTED", type(exc).__name__, str(exc))
    return ("ACCEPTED", CI.canonical_bytes(result))


def _proof_cases(certificate, blobs):
    source = certificate["source_presentation"]
    problem = SAT.prepare_problem(source["labels"], source["unit"], source["N"])
    source_index = {
        label: index for index, label in enumerate(problem.labels)
    }
    minimizers = tuple(
        tuple(source_index[label] for label in mapping)
        for mapping in certificate[
            "complete_minimizer_target_to_source_labels"]
    )
    candidate = tuple(
        certificate["canonical_payload"]["canonical_cell_vector"])
    return (
        (
            "lex_minimality",
            "lex-minimality.drup",
            "strictly_smaller_relabeling_does_not_exist",
            SAT.CompactStrictlySmallerChallenge(problem, candidate),
            SAT._proof_lines_from_blob(blobs["lex-minimality.drup"]),
        ),
        (
            "minimizer_completeness",
            "minimizer-completeness.drup",
            "unlisted_minimizer_does_not_exist",
            SAT.CompactMinimizerCompletenessChallenge(
                problem, candidate, minimizers),
            SAT._proof_lines_from_blob(
                blobs["minimizer-completeness.drup"]),
        ),
    )


def _find_non_rup_insertion(challenge, prefix):
    literals = tuple(
        literal
        for variable in range(1, challenge.num_vars + 1)
        for literal in (variable, -variable)
    )
    candidate_lines = ["%d 0" % literal for literal in literals]
    for left_index, left in enumerate(literals[:16]):
        for right in literals[left_index + 1:16]:
            if left != -right:
                candidate_lines.append("%d %d 0" % (left, right))
    for line in candidate_lines:
        trial = tuple(prefix) + (line, "0")
        naive = _checker_outcome(SAT.check_drup_naive, challenge, trial)
        watched = _checker_outcome(SAT.check_drup, challenge, trial)
        insertion_failure = "not RUP at line %d" % (len(prefix) + 1)
        if (
                naive == watched and naive[0] == "REJECTED" and
                insertion_failure in naive[2]):
            return line
    raise AssertionError("failed to construct a shared non-RUP control")


def _remint_proof(certificate, blobs, blob_name, statement_name, proof_lines):
    mutated_certificate = copy.deepcopy(certificate)
    mutated_blobs = dict(blobs)
    raw = SAT._drup_bytes(proof_lines)
    mutated_blobs[blob_name] = raw
    binding = mutated_certificate["statements"][statement_name]["proof"]
    binding["sha256"] = hashlib.sha256(raw).hexdigest()
    binding["byte_count"] = len(raw)
    binding["item_count"] = len(proof_lines)
    return mutated_certificate, mutated_blobs


def _assert_same_rejection(certificate, blobs):
    compatibility = _validator_outcome(
        SAT.validate_certificate_bundle_compatibility, certificate, blobs)
    production = _validator_outcome(
        SAT.validate_certificate_bundle, certificate, blobs)
    watched_only = _validator_outcome(
        SAT.validate_certificate_bundle_watched_only_candidate,
        certificate,
        blobs,
    )
    assert compatibility == production == watched_only
    assert compatibility[0] == "REJECTED"


def _assert_binding_swaps_rejected(
        validator, expected_message, swaps, certificate, blobs,
        precheck=None):
    originals = tuple(
        (attribute, getattr(SAT, attribute))
        for attribute, _replacement in swaps)
    try:
        for attribute, replacement in swaps:
            setattr(SAT, attribute, replacement)
        if precheck is not None:
            precheck()
        outcome = _validator_outcome(
            validator, certificate, blobs)
    finally:
        for attribute, original in reversed(originals):
            setattr(SAT, attribute, original)
    assert outcome == (
        "REJECTED",
        "RuntimeError",
        expected_message,
    )


def main():
    signature = inspect.signature(
        SAT.validate_certificate_bundle_watched_only_candidate)
    assert tuple(signature.parameters) == ("certificate", "blobs")

    compatibility_signature = inspect.signature(
        SAT.validate_certificate_bundle_compatibility)
    production_signature = inspect.signature(SAT.validate_certificate_bundle)
    assert tuple(compatibility_signature.parameters) == ("certificate", "blobs")
    assert tuple(production_signature.parameters) == ("certificate", "blobs")

    # The public Kac route is now the evidence-bound watched-only production
    # wrapper.  The four-check route remains separately callable only for
    # compatibility differentials.
    assert KAC._PRODUCTION_CANONICAL_VALIDATE is SAT.validate_certificate_bundle
    assert KAC._PRODUCTION_CANONICAL_VALIDATE is not \
        SAT.validate_certificate_bundle_compatibility
    assert SAT.WATCHED_ONLY_PRODUCTION_SWITCH_EVIDENCE == (
        ("campaign_commit", "756b8fc31c5dd0782e4d106c786cf7b18a249c82"),
        ("released_ring_count", 115),
        ("compatibility_proof_check_count", 460),
        ("watched_proof_check_count", 230),
        ("independent_julia_replay_count", 115),
        ("result_id",
         "based-ring-watched-julia-g2-result-sha256-"
         "5b61837aa6b2a8e3481cd3685f93450a66c94b6566bcc1a04f1e1673696dcf57"),
        ("complete_id",
         "based-ring-watched-julia-g2-complete-sha256-"
         "151cf5cc94a2666c1595aabeab76025e69b9525e3b4463a08edb83a910edbab1"),
    )

    frozen = {}
    for name, subject in _fast_subjects():
        certificate, blobs = SAT.propose_certificate_bundle_untrusted(
            subject["labels"], subject["unit"], subject["N"])
        certificate_bytes = CI.canonical_bytes(certificate)
        blob_snapshot = dict(blobs)
        compatibility = SAT.validate_certificate_bundle_compatibility(
            copy.deepcopy(certificate), dict(blobs))
        production = SAT.validate_certificate_bundle(
            copy.deepcopy(certificate), dict(blobs))
        watched_only = (
            SAT.validate_certificate_bundle_watched_only_candidate(
                copy.deepcopy(certificate), dict(blobs)))
        compatibility_traced, compatibility_trace = (
            SAT._COMPATIBILITY_VALIDATION_KERNEL(
                copy.deepcopy(certificate),
                dict(blobs),
                SAT._COMPATIBILITY_PROOF_CHECKER_PLAN,
            ))
        watched_traced, watched_trace = SAT._WATCHED_ONLY_VALIDATION_KERNEL(
            copy.deepcopy(certificate),
            dict(blobs),
            SAT._WATCHED_ONLY_PROOF_CHECKER_PLAN,
        )
        assert compatibility_trace == (
            ("naive", "lex_minimality"),
            ("watched", "lex_minimality"),
            ("naive", "minimizer_completeness"),
            ("watched", "minimizer_completeness"),
        )
        assert watched_trace == (
            ("watched", "lex_minimality"),
            ("watched", "minimizer_completeness"),
        )
        assert CI.canonical_bytes(compatibility) == certificate_bytes
        assert CI.canonical_bytes(production) == certificate_bytes
        assert CI.canonical_bytes(watched_only) == certificate_bytes
        assert CI.canonical_bytes(compatibility_traced) == certificate_bytes
        assert CI.canonical_bytes(watched_traced) == certificate_bytes
        assert blobs == blob_snapshot
        assert set(blobs) == {
            "lex-minimality.cnf",
            "lex-minimality.drup",
            "minimizer-completeness.cnf",
            "minimizer-completeness.drup",
        }
        assert _kac_projection(compatibility) == _kac_projection(watched_only)
        assert certificate["authority"] == (
            "proposal_only_no_identity_or_product_authority")
        assert certificate["claim_boundaries"] == {
            "identity_semantics_changed": False,
            "sat_solver_return_is_authority": False,
            "product_authority": False,
            "resource_exhaustion_is_refutation": False,
        }
        frozen[name] = (certificate, blobs)

    certificate, blobs = frozen["z3_dual_pair"]
    proof_cases = _proof_cases(certificate, blobs)
    for _role, _blob_name, _statement_name, challenge, proof_lines in proof_cases:
        assert _checker_outcome(
            SAT.check_drup_naive, challenge, proof_lines) == (
                "ACCEPTED", True)
        assert _checker_outcome(
            SAT.check_drup, challenge, proof_lines) == (
                "ACCEPTED", True)
        malformed_corpus = (
            (),
            (None, "0"),
            ("", "0"),
            ("not-an-integer 0", "0"),
            ("1 0 0", "0"),
            ("1 1 0", "0"),
            ("1 -1 0", "0"),
            ("%d 0" % (challenge.num_vars + 1), "0"),
            ("0", "d 1 0"),
        )
        for malformed in malformed_corpus:
            naive = _checker_outcome(
                SAT.check_drup_naive, challenge, malformed)
            watched = _checker_outcome(
                SAT.check_drup, challenge, malformed)
            assert naive == watched
            assert naive[0] == "REJECTED"

    # Operational watched-RUP events expose the finite proof denominator and
    # the exact propagation counters without changing the public checker
    # signature or its accepted result.  A broken observer remains fail-open.
    _role, _blob_name, _statement_name, challenge, proof_lines = proof_cases[0]
    progress_output = io.StringIO()
    original_stderr = SAT.sys.stderr
    try:
        SAT.sys.stderr = progress_output
        progress_outcome = _checker_outcome(
            SAT.check_drup, challenge, proof_lines)
    finally:
        SAT.sys.stderr = original_stderr
    assert progress_outcome == ("ACCEPTED", True)
    events = _progress_events(progress_output.getvalue())
    assert tuple(event["state"] for event in events) == (
        "STARTED", "OBSERVED", "RETURNED")
    assert all(event["unit_count"] == len(proof_lines) for event in events)
    assert events[0]["unit_ordinal"] == 1
    assert events[-1]["unit_ordinal"] == len(proof_lines)
    assert events[-1]["message"].startswith(
        "proof_lines_completed=%d;" % len(proof_lines))
    for event in events:
        assert event["schema"] == SAT._PROGRESS_SCHEMA
        assert event["lane"] == SAT._PROGRESS_LANE
        assert event["context"] == "DRUP_REPLAY"
        assert event["phase"] == "WATCHED_RUP"
        assert event["unit_kind"] == "DRUP_PROOF_LINE"
        assert event["unit_id"] == type(challenge).__name__
        assert event["scientific_authority"] is False
        assert event["execution_authority"] is False
        assert event["resume_authority"] is False
        assert event["standalone_authority"] is False

    timed_output = io.StringIO()
    monotonic_values = iter((0.0, 599.0, 600.0))
    original_monotonic = SAT._PROGRESS_MONOTONIC
    try:
        SAT.sys.stderr = timed_output
        SAT._PROGRESS_MONOTONIC = lambda: next(monotonic_values)
        timed_progress = SAT._WatchedDRUPProgress("SyntheticChallenge", 7)
        timed_progress.observe(
            line_number=3, proof_lines_completed=2, database_clauses=19,
            queue_pops=11, watch_visits=101, queue_remaining=5)
        timed_progress.observe(
            line_number=3, proof_lines_completed=2, database_clauses=19,
            queue_pops=13, watch_visits=137, queue_remaining=8)
    finally:
        SAT._PROGRESS_MONOTONIC = original_monotonic
        SAT.sys.stderr = original_stderr
    timed_events = _progress_events(timed_output.getvalue())
    assert len(timed_events) == 1
    assert timed_events[0]["state"] == "OBSERVED"
    assert timed_events[0]["unit_ordinal"] == 3
    assert timed_events[0]["unit_count"] == 7
    assert timed_events[0]["message"] == (
        "proof_lines_completed=2;database_clauses=19;queue_pops=13;"
        "watch_visits=137;queue_remaining=8;elapsed_seconds=600")

    class BrokenStderr:
        def write(self, _value):
            raise OSError("synthetic progress sink failure")

        def flush(self):
            raise OSError("synthetic progress sink failure")

    original_monotonic = SAT._PROGRESS_MONOTONIC
    try:
        SAT.sys.stderr = BrokenStderr()
        SAT._PROGRESS_MONOTONIC = lambda: (_ for _ in ()).throw(
            RuntimeError("synthetic monotonic failure"))
        broken_progress_outcome = _checker_outcome(
            SAT.check_drup, challenge, proof_lines)
    finally:
        SAT._PROGRESS_MONOTONIC = original_monotonic
        SAT.sys.stderr = original_stderr
    assert broken_progress_outcome == progress_outcome

    # The observer reaches the formerly black-box watched propagation loop.
    # Its exact counters move monotonically, while an observer exception is
    # unable to alter the RUP result.
    counter_formula = ((1, 2),)
    counters = []
    original_chunk = SAT._PROGRESS_OPERATION_CHUNK
    try:
        SAT._PROGRESS_OPERATION_CHUNK = 1
        observed_rup = SAT._WatchedRUPDatabase(
            counter_formula, 2).is_rup(
                (1,), _progress=lambda **row: counters.append(dict(row)))
        broken_rup = SAT._WatchedRUPDatabase(
            counter_formula, 2).is_rup(
                (1,), _progress=lambda **_row: (_ for _ in ()).throw(
                    RuntimeError("synthetic observer failure")))
    finally:
        SAT._PROGRESS_OPERATION_CHUNK = original_chunk
    assert observed_rup is broken_rup is False
    assert counters
    counter_tuples = tuple(
        (row["queue_pops"], row["watch_visits"])
        for row in counters)
    assert counter_tuples == tuple(sorted(counter_tuples))
    assert counter_tuples[-1][0] >= 1
    assert counter_tuples[-1][1] >= 1
    assert SAT._watched_progress_interval(0) == 600
    assert SAT._watched_progress_interval(3599) == 600
    assert SAT._watched_progress_interval(3600) == 1800
    assert SAT._watched_progress_interval(21599) == 1800
    assert SAT._watched_progress_interval(21600) == 3600

    # Both proof roles reject exact valid-grammar non-RUP insertions at early
    # and middle positions, plus a corrupted final clause.  Rebinding the
    # physical blob metadata cannot turn any mutation into authority.
    for (_role, blob_name, statement_name,
         challenge, proof_lines) in proof_cases:
        assert len(proof_lines) >= 3
        positions = (0, max(1, (len(proof_lines) - 1) // 2))
        for position in positions:
            invalid_line = _find_non_rup_insertion(
                challenge, proof_lines[:position])
            mutated_lines = (
                proof_lines[:position] +
                (invalid_line,) +
                proof_lines[position:]
            )
            naive = _checker_outcome(
                SAT.check_drup_naive, challenge, mutated_lines)
            watched = _checker_outcome(
                SAT.check_drup, challenge, mutated_lines)
            assert naive == watched
            assert naive[0] == "REJECTED" and "not RUP" in naive[2]
            mutated_certificate, mutated_blobs = _remint_proof(
                certificate,
                blobs,
                blob_name,
                statement_name,
                mutated_lines,
            )
            _assert_same_rejection(mutated_certificate, mutated_blobs)

        corrupted_final = proof_lines[:-1] + ("1 0",)
        naive = _checker_outcome(
            SAT.check_drup_naive, challenge, corrupted_final)
        watched = _checker_outcome(
            SAT.check_drup, challenge, corrupted_final)
        assert naive == watched
        assert naive == (
            "REJECTED",
            "ValueError",
            "DRUP trace does not end with the empty clause",
        )
        mutated_certificate, mutated_blobs = _remint_proof(
            certificate,
            blobs,
            blob_name,
            statement_name,
            corrupted_final,
        )
        _assert_same_rejection(mutated_certificate, mutated_blobs)

    entered = []

    def forged_kernel(*args, **kwargs):
        entered.append((args, kwargs))
        return copy.deepcopy(certificate), ()

    def forged_checker(*args, **kwargs):
        entered.append((args, kwargs))
        return True

    _assert_binding_swaps_rejected(
        KAC._PRODUCTION_CANONICAL_VALIDATE,
        "watched-only canonicalization validation binding changed",
        (("_validate_certificate_bundle_kernel", forged_kernel),),
        certificate,
        blobs,
        precheck=KAC._validate_production_route_bindings,
    )
    _assert_binding_swaps_rejected(
        SAT.validate_certificate_bundle_compatibility,
        "compatibility canonicalization validation binding changed",
        (("_validate_certificate_bundle_kernel", forged_kernel),),
        certificate,
        blobs,
    )
    original_switch_evidence = SAT.WATCHED_ONLY_PRODUCTION_SWITCH_EVIDENCE
    try:
        SAT.WATCHED_ONLY_PRODUCTION_SWITCH_EVIDENCE = ()
        outcome = _validator_outcome(
            KAC._PRODUCTION_CANONICAL_VALIDATE, certificate, blobs)
    finally:
        SAT.WATCHED_ONLY_PRODUCTION_SWITCH_EVIDENCE = original_switch_evidence
    assert outcome == (
        "REJECTED",
        "RuntimeError",
        "watched-only production qualification binding changed",
    )
    assert entered == []

    _assert_binding_swaps_rejected(
        SAT.validate_certificate_bundle_watched_only_candidate,
        "watched-only canonicalization validation binding changed",
        (
            ("_validate_certificate_bundle_kernel", forged_kernel),
            ("_WATCHED_ONLY_VALIDATION_KERNEL", forged_kernel),
        ),
        certificate,
        blobs,
    )
    _assert_binding_swaps_rejected(
        SAT.validate_certificate_bundle_watched_only_candidate,
        "watched-only canonicalization validation binding changed",
        (("check_drup", forged_checker),),
        certificate,
        blobs,
    )
    _assert_binding_swaps_rejected(
        SAT.validate_certificate_bundle_watched_only_candidate,
        "watched-only canonicalization validation binding changed",
        (("_WATCHED_ONLY_CHECKER", forged_checker),),
        certificate,
        blobs,
    )
    _assert_binding_swaps_rejected(
        SAT.validate_certificate_bundle_watched_only_candidate,
        "watched-only canonicalization validation binding changed",
        (("_WATCHED_ONLY_PROOF_CHECKER_PLAN",
          (("watched", forged_checker),)),),
        certificate,
        blobs,
    )
    assert entered == []

    # Restored bindings still accept the frozen proposal after every one-fault
    # control, and Kac remains on the activated watched-only public route.
    assert SAT.validate_certificate_bundle_watched_only_candidate(
        copy.deepcopy(certificate), dict(blobs)) == certificate
    assert KAC._PRODUCTION_CANONICAL_VALIDATE is SAT.validate_certificate_bundle

    print(
        "watched-only canonical DRUP production switch: PASS "
        "(%d fast subjects; compatibility route retained)" % len(frozen))


if __name__ == "__main__":
    main()
