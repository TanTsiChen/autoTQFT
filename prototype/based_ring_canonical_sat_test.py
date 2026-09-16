"""Differential controls for proposal-only SAT based-ring canonicalization."""

from autotqft.identity import spine as SPINE
import copy
import hashlib
import itertools
import io
from unittest.mock import patch
import json
import os
import subprocess
import tempfile

import based_ring_canonical_sat as SAT
from autotqft.evidence import exact_json as CI
import jsonschema
from autotqft.completion import quantum_group as A1
from autotqft.identity.spine_canonical_layout_test import exhaustive_layout


HERE = os.path.dirname(os.path.abspath(__file__))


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


def _a1_input(level):
    labels = [str(index) for index in range(level + 1)]
    rows = [
        [str(left), str(right), str(target), value]
        for left, right, target, value in A1.fusion_rows(level)
    ]
    return labels, "0", rows


def _legacy_loop_mappings(problem):
    """Reproduce the existing exhaustive loop order for audit only."""
    nonunit = [
        source for source in range(problem.rank)
        if source != problem.unit_index
    ]
    self_dual = [
        source for source in nonunit
        if problem.dual[source] == source
    ]
    dual_pairs = [
        (source, problem.dual[source])
        for source in nonunit
        if source < problem.dual[source]
    ]
    assert len(self_dual) + 2 * len(dual_pairs) == len(nonunit)
    target_self_dual = tuple(range(1, 1 + len(self_dual)))
    first_pair = 1 + len(self_dual)
    target_pairs = tuple(
        (first_pair + 2 * index, first_pair + 2 * index + 1)
        for index in range(len(dual_pairs))
    )
    for self_targets in itertools.permutations(target_self_dual):
        for pair_order in itertools.permutations(range(len(target_pairs))):
            for orientation in range(1 << len(dual_pairs)):
                source_to_target = {problem.unit_index: 0}
                source_to_target.update(zip(self_dual, self_targets))
                for index, (left, right) in enumerate(dual_pairs):
                    target_left, target_right = target_pairs[
                        pair_order[index]]
                    if (orientation >> index) & 1:
                        target_left, target_right = target_right, target_left
                    source_to_target[left] = target_left
                    source_to_target[right] = target_right
                mapping = [None] * problem.rank
                for source, target in source_to_target.items():
                    mapping[target] = source
                assert all(source is not None for source in mapping)
                yield tuple(mapping)


def _inverse_permutation(mapping):
    inverse = [None] * len(mapping)
    for target, source in enumerate(mapping):
        inverse[source] = target
    assert all(target is not None for target in inverse)
    return tuple(inverse)


def _compose_permutations(left, right):
    return tuple(left[right[index]] for index in range(len(left)))


def _audit_primary_and_automorphisms(
        problem, candidate, minimizers, payload, *, check_automorphisms):
    """Replay primary normalization and complete Aut(N) consequences.

    This is test-only pre-decision evidence.  It does not release the proposed
    successor selector or give a certificate product authority.
    """
    ordered = tuple(_legacy_loop_mappings(problem))
    vectors = tuple((problem.cell_vector(mapping), mapping)
                    for mapping in ordered)
    best = min(vector for vector, _mapping in vectors)
    assert best == tuple(candidate)
    legacy_primary = next(
        mapping for vector, mapping in vectors if vector == best)
    exhaustive_minimizers = tuple(sorted(
        mapping for vector, mapping in vectors if vector == best))
    assert exhaustive_minimizers == tuple(minimizers)

    # The based-ring payload must be independent of every possible primary,
    # even though the operational pullback map is not.
    for primary in minimizers:
        assert SAT.canonical_payload_from_solution(
            problem, candidate, primary, minimizers) == payload

    if check_automorphisms:
        canonical_problem = SAT.prepare_problem(
            payload["labels"], payload["unit"], payload["N"])
        independent = {
            mapping for mapping in _legacy_loop_mappings(canonical_problem)
            if canonical_problem.cell_vector(mapping) == tuple(candidate)
        }
        identity = tuple(range(problem.rank))
        for primary in minimizers:
            primary_inverse = _inverse_permutation(primary)
            derived = {
                tuple(primary_inverse[source] for source in mapping)
                for mapping in minimizers
            }
            assert derived == independent
            assert identity in derived
            assert all(
                _compose_permutations(left, right) in derived
                for left in derived for right in derived
            )
            assert all(_inverse_permutation(mapping) in derived
                       for mapping in derived)

    return {
        "legacy_primary": legacy_primary,
        "lexicographic_primary": min(minimizers),
    }


def _check_against_exhaustive(labels, unit, rows):
    problem = SAT.prepare_problem(labels, unit, rows)
    exhaustive = exhaustive_layout(labels, unit, rows)
    assert SPINE.canonical_based_ring(labels, unit, rows) == exhaustive

    # The original direct encoding remains the finite-domain oracle.  The
    # shared-circuit encoding must reproduce its complete scientific output;
    # a smaller CNF is not evidence of correctness by itself.
    result = SAT.solve_lexmin_with_pysat(problem)
    assert list(result["candidate"]) == exhaustive[
        "canonical_cell_vector"]
    assert problem.cell_vector(result["target_to_source"]) == tuple(
        exhaustive["canonical_cell_vector"])
    challenge = SAT.StrictlySmallerChallenge(
        problem, result["candidate"])
    assert SAT.solve_challenge_with_pysat(challenge) is None
    proof = SAT.prove_challenge_with_pysat(challenge)
    assert SAT.check_drup_naive(challenge, proof)
    assert SAT.check_drup(challenge, proof)
    mappings = SAT.enumerate_minimizers_with_pysat(
        problem, result["candidate"])
    assert len(mappings) == exhaustive["automorphism_order"]
    assert result["target_to_source"] in mappings
    assert SAT.canonical_payload_from_solution(
        problem,
        result["candidate"],
        result["target_to_source"],
        mappings,
    ) == exhaustive
    completeness = SAT.MinimizerCompletenessChallenge(
        problem, result["candidate"], mappings)
    proof = SAT.prove_minimizer_completeness_with_pysat(
        completeness)
    assert SAT.check_drup_naive(completeness, proof)
    assert SAT.check_drup(completeness, proof)

    compact_result = SAT.solve_lexmin_compact_with_pysat(problem)
    assert compact_result["candidate"] == result["candidate"]
    assert problem.cell_vector(
        compact_result["target_to_source"]) == result["candidate"]
    compact_challenge = SAT.CompactStrictlySmallerChallenge(
        problem, compact_result["candidate"])
    assert SAT.solve_challenge_with_pysat(compact_challenge) is None
    compact_proof = SAT.prove_challenge_with_pysat(compact_challenge)
    assert SAT.check_drup_naive(compact_challenge, compact_proof)
    assert SAT.check_drup(compact_challenge, compact_proof)
    compact_mappings = SAT.enumerate_minimizers_compact_with_pysat(
        problem, compact_result["candidate"])
    assert compact_mappings == mappings
    assert compact_result["target_to_source"] in compact_mappings
    assert SAT.canonical_payload_from_solution(
        problem,
        compact_result["candidate"],
        compact_result["target_to_source"],
        compact_mappings,
    ) == exhaustive
    _audit_primary_and_automorphisms(
        problem,
        compact_result["candidate"],
        compact_mappings,
        exhaustive,
        check_automorphisms=True,
    )
    compact_completeness = SAT.CompactMinimizerCompletenessChallenge(
        problem, compact_result["candidate"], compact_mappings)
    compact_proof = SAT.prove_minimizer_completeness_with_pysat(
        compact_completeness)
    assert SAT.check_drup_naive(compact_completeness, compact_proof)
    assert SAT.check_drup(compact_completeness, compact_proof)

    # Reuse this complete input for the public certificate boundary. A
    # call-count assertion observes real proof work, not function-object locks.
    certificate, blobs = SAT.propose_certificate_bundle_untrusted(labels, unit, rows)
    frozen = CI.canonical_bytes(certificate), dict(blobs)
    with patch.object(SAT, "check_drup", wraps=SAT.check_drup) as checked:
        actual = SAT.validate_certificate_bundle(certificate, blobs)
        assert checked.call_count == 2
        assert tuple(type(call.args[0]).__name__ for call in checked.call_args_list) == (
            "CompactStrictlySmallerChallenge", "CompactMinimizerCompletenessChallenge")
    assert CI.canonical_bytes(actual) == frozen[0] and blobs == frozen[1]
    assert actual["canonical_payload"] == exhaustive
    assert actual["authority"] == SAT.CERTIFICATE_AUTHORITY
    assert actual["claim_boundaries"] == {
        "identity_semantics_changed": False, "sat_solver_return_is_authority": False,
        "product_authority": False, "resource_exhaustion_is_refutation": False}
    return certificate, blobs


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
    watched = _validator_outcome(SAT.validate_certificate_bundle, certificate, blobs)
    with patch.object(SAT, "check_drup", SAT.check_drup_naive):
        naive = _validator_outcome(SAT.validate_certificate_bundle, certificate, blobs)
    assert watched == naive and watched[0] == "REJECTED"


def _exercise_watched_drup(certificate, blobs):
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



def main():
    # Empty non-unit tensor: both encodings must retain the unique rank-one
    # presentation and certify the empty lexicographic search domain.
    _check_against_exhaustive(
        ["vacuum"], "vacuum", [
            ["vacuum", "vacuum", "vacuum", 1],
        ])

    # Genuine dual-pair orientation and automorphism control.
    certificate, blobs = _check_against_exhaustive(
        ["1", "a", "b"], "1", _z3_tensor())
    _exercise_watched_drup(certificate, blobs)

    # The source unit need not occupy input index zero.  This catches any
    # accidental identification of source coordinates with canonical slots.
    _check_against_exhaustive(
        ["a", "1", "b"], "1", _z3_tensor())

    # Canonicalization is a based-ring operation, not a hidden commutative
    # fusion-ring specialization.  Vec(S3) exercises a genuine
    # noncommutative multiplication table with mixed duality layout.
    with open(
            os.path.join(HERE, "fixtures", "vec_s3.json"),
            encoding="utf-8") as handle:
        vec_s3 = json.load(handle)
    _check_against_exhaustive(
        vec_s3["basis_labels"],
        vec_s3["unit_label"],
        [
            [row["a"], row["b"], row["c"], row["n"]]
            for row in vec_s3["fusion_coefficients"]
        ],
    )

    # Arbitrary exact nonnegative coefficients, far above native Int widths.
    large = 2 ** 100
    _check_against_exhaustive(
        ["1", "x"], "1", [
            ["1", "1", "1", 1],
            ["1", "x", "x", 1],
            ["x", "1", "x", 1],
            ["x", "x", "1", 1],
            ["x", "x", "x", large],
        ])

    # Released A1 ranks: all objects are self-dual, which is the factorial
    # scaling case that motivates the lossless SAT route.
    for level in range(1, 5):
        _check_against_exhaustive(*_a1_input(level))

    # The complete released multiplicity-free rank-1--7 window supplies 115
    # independently replayed exact rings, including all dual-layout patterns
    # present in that finite domain.  SAT identity and minimizer counts must
    # reproduce every released canonical leaf; the window is a regression
    # corpus, never a rank or multiplicity boundary for the algorithm.
    released_count = 0
    canonical_primary_choices = 0
    sat_primary_mismatches = 0
    reordered_sat_primary_mismatches = 0
    canonical_lex_primary_mismatches = 0
    reordered_lex_primary_mismatches = 0
    for rank in range(1, 8):
        with open(
                os.path.join(
                    HERE, "..", "rings", "rings_rank%d.json" % rank),
                encoding="utf-8") as handle:
            released = json.load(handle)
        assert released["rank"] == rank
        assert released["count"] == len(released["replay"]["rings"])
        for ring in released["replay"]["rings"]:
            labels = [str(index) for index in range(1, rank + 1)]
            problem = SAT.prepare_problem(labels, "1", ring["N"])
            result = SAT.solve_lexmin_with_pysat(problem)
            assert list(result["candidate"]) == ring[
                "canonical_cellvec"]
            mappings = SAT.enumerate_minimizers_with_pysat(
                problem, result["candidate"])
            assert len(mappings) == ring["aut_order"]
            payload = SAT.canonical_payload_from_solution(
                problem,
                result["candidate"],
                result["target_to_source"],
                mappings,
            )
            assert payload == {
                "schema": SAT.BASED_RING_KEY_SCHEMA,
                "canonicalization": SAT.RULESET,
                "rank": rank,
                "labels": labels,
                "unit": "1",
                "dual_pair_count": ring["pair_count"],
                "dual": [str(index) for index in ring["dual"]],
                "canonical_cell_vector": ring["canonical_cellvec"],
                "automorphism_order": ring["aut_order"],
                "N": ring["N"],
            }
            compact_result = SAT.solve_lexmin_compact_with_pysat(problem)
            assert compact_result["candidate"] == result["candidate"]
            compact_mappings = SAT.enumerate_minimizers_compact_with_pysat(
                problem, compact_result["candidate"])
            assert compact_mappings == mappings
            compact_payload = SAT.canonical_payload_from_solution(
                problem,
                compact_result["candidate"],
                compact_result["target_to_source"],
                compact_mappings,
            )
            assert compact_payload == payload
            audit = _audit_primary_and_automorphisms(
                problem,
                compact_result["candidate"],
                compact_mappings,
                payload,
                check_automorphisms=True,
            )
            canonical_primary_choices += len(compact_mappings)
            sat_primary_mismatches += int(
                compact_result["target_to_source"] !=
                audit["legacy_primary"])
            canonical_lex_primary_mismatches += int(
                audit["lexicographic_primary"] != audit["legacy_primary"])

            # Reversing the source-label array moves the unit to the last
            # input slot and changes every source integer coordinate while
            # leaving the presented ring itself unchanged.  The compact
            # circuit must still return the identical canonical payload and
            # complete automorphism count.
            reordered_problem = SAT.prepare_problem(
                list(reversed(labels)), "1", ring["N"])
            reordered_result = SAT.solve_lexmin_compact_with_pysat(
                reordered_problem)
            assert reordered_result["candidate"] == result["candidate"]
            reordered_mappings = (
                SAT.enumerate_minimizers_compact_with_pysat(
                    reordered_problem, reordered_result["candidate"])
            )
            assert len(reordered_mappings) == len(mappings)
            assert SAT.canonical_payload_from_solution(
                reordered_problem,
                reordered_result["candidate"],
                reordered_result["target_to_source"],
                reordered_mappings,
            ) == payload
            reordered_audit = _audit_primary_and_automorphisms(
                reordered_problem,
                reordered_result["candidate"],
                reordered_mappings,
                payload,
                check_automorphisms=False,
            )
            reordered_sat_primary_mismatches += int(
                reordered_result["target_to_source"] !=
                reordered_audit["legacy_primary"])
            reordered_lex_primary_mismatches += int(
                reordered_audit["lexicographic_primary"] !=
                reordered_audit["legacy_primary"])
            released_count += 1
    assert released_count == 115
    assert canonical_primary_choices == 375
    assert canonical_lex_primary_mismatches == 0
    assert reordered_lex_primary_mismatches == 4
    # SAT-model mismatch counts are producer diagnostics, not scientific
    # invariants: another valid replaceable proposer may choose different
    # witnesses, including the legacy primary, without changing the result.
    print(
        "primary/Aut(N) audit: 115 rings, %d canonical primary choices, "
        "SAT/legacy mismatches %d canonical and %d reordered, "
        "lex/legacy mismatches %d canonical and %d reordered"
        % (
            canonical_primary_choices,
            sat_primary_mismatches,
            reordered_sat_primary_mismatches,
            canonical_lex_primary_mismatches,
            reordered_lex_primary_mismatches,
        )
    )

    # A deliberately nonminimal presentation must yield a checked smaller
    # witness, while asking for an UNSAT proof must fail closed.
    labels, unit, rows = _a1_input(4)
    problem = SAT.prepare_problem(labels, unit, rows)
    vectors = []
    for permutation in itertools.permutations(range(1, problem.rank)):
        mapping = (problem.unit_index, *permutation)
        if problem.is_admissible(mapping):
            vectors.append((problem.cell_vector(mapping), mapping))
    vectors.sort()
    nonminimal, _ = next(
        item for item in reversed(vectors)
        if item[0] != vectors[0][0]
    )
    challenge = SAT.StrictlySmallerChallenge(problem, nonminimal)
    witness = SAT.solve_challenge_with_pysat(challenge)
    assert witness is not None
    assert problem.cell_vector(witness) < nonminimal
    try:
        SAT.prove_challenge_with_pysat(challenge)
    except ValueError as exc:
        assert "not minimal" in str(exc)
    else:
        raise AssertionError("nonminimal candidate received an UNSAT proof")
    compact_challenge = SAT.CompactStrictlySmallerChallenge(
        problem, nonminimal)
    compact_witness = SAT.solve_challenge_with_pysat(compact_challenge)
    assert compact_witness is not None
    assert problem.cell_vector(compact_witness) < nonminimal
    try:
        SAT.prove_challenge_with_pysat(compact_challenge)
    except ValueError as exc:
        assert "not minimal" in str(exc)
    else:
        raise AssertionError(
            "compact nonminimal candidate received an UNSAT proof")

    # A corrupted proof cannot inherit the valid trace's authority.
    minimal = vectors[0][0]
    challenge = SAT.StrictlySmallerChallenge(problem, minimal)
    proof = SAT.prove_challenge_with_pysat(challenge)
    corrupted = list(proof)
    corrupted[-1] = "1 0"
    try:
        SAT.check_drup_naive(challenge, corrupted)
    except ValueError:
        pass
    else:
        raise AssertionError("corrupted DRUP proof was accepted")
    try:
        SAT.check_drup(challenge, corrupted)
    except ValueError:
        pass
    else:
        raise AssertionError("watched checker accepted corrupted DRUP proof")
    for malformed in (
            [],
            ["1 1 0", "0"],
            ["1 -1 0", "0"],
            ["999999 0", "0"],
            ["0", "d 1 0"]):
        for checker in (SAT.check_drup_naive, SAT.check_drup):
            try:
                checker(challenge, malformed)
            except ValueError:
                pass
            else:
                raise AssertionError(
                    "malformed or out-of-scope DRUP trace was accepted")

    # Removing one exact minimizer makes the count challenge satisfiable and
    # therefore unable to produce a false completeness certificate.
    mappings = SAT.enumerate_minimizers_with_pysat(problem, minimal)
    assert mappings
    incomplete = SAT.MinimizerCompletenessChallenge(
        problem, minimal, mappings[1:])
    try:
        SAT.prove_minimizer_completeness_with_pysat(incomplete)
    except ValueError as exc:
        assert "incomplete" in str(exc)
    else:
        raise AssertionError("incomplete minimizer list was certified")
    compact_incomplete = SAT.CompactMinimizerCompletenessChallenge(
        problem, minimal, mappings[1:])
    try:
        SAT.prove_minimizer_completeness_with_pysat(compact_incomplete)
    except ValueError as exc:
        assert "incomplete" in str(exc)
    else:
        raise AssertionError(
            "compact incomplete minimizer list was certified")

    # The portable envelope binds source, exact payload, every relabeling
    # witness, both independently reconstructible CNFs, and both DRUP traces.
    # Each mutation below must fail closed even when a stale inner hash is
    # deliberately recomputed by the adversary.
    labels, unit, rows = _a1_input(4)
    certificate, blobs = SAT.build_certificate_bundle(labels, unit, rows)
    validated = SAT.validate_certificate_bundle(certificate, blobs)
    assert validated == certificate
    assert validated is not certificate
    assert validated["source_presentation"] is not certificate[
        "source_presentation"]
    assert certificate["canonical_payload"] == SPINE.canonical_based_ring(
        labels, unit, rows)
    with open(
            os.path.join(
                HERE,
                "schemas",
                "based_ring_canonicalization_certificate_v1_proposal.schema.json",
            ),
            encoding="utf-8") as handle:
        certificate_schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(certificate_schema)
    jsonschema.validate(certificate, certificate_schema)

    rank_one_certificate, rank_one_blobs = SAT.build_certificate_bundle(
        ["vacuum"], "vacuum", [["vacuum", "vacuum", "vacuum", 1]])
    jsonschema.validate(rank_one_certificate, certificate_schema)
    assert SAT.validate_certificate_bundle(
        rank_one_certificate, rank_one_blobs) == rank_one_certificate
    assert rank_one_certificate["canonical_payload"] == {
        "schema": SAT.BASED_RING_KEY_SCHEMA,
        "canonicalization": SAT.RULESET,
        "rank": 1,
        "labels": ["1"],
        "unit": "1",
        "dual_pair_count": 0,
        "dual": ["1"],
        "canonical_cell_vector": [],
        "automorphism_order": 1,
        "N": [["1", "1", "1", 1]],
    }

    def assert_certificate_rejected(mutated_certificate, mutated_blobs):
        try:
            SAT.validate_certificate_bundle(
                mutated_certificate, mutated_blobs)
        except ValueError:
            return
        raise AssertionError("mutated canonicalization certificate was accepted")

    mutated = copy.deepcopy(certificate)
    mutated["source_presentation_sha256"] = "0" * 64
    assert_certificate_rejected(mutated, blobs)

    mutated = copy.deepcopy(certificate)
    for row in mutated["source_presentation"]["N"]:
        if all(label != unit for label in row[:3]):
            row[3] += 1
            break
    else:
        raise AssertionError("A1 control lacks a non-unit fusion row")
    mutated["source_presentation_sha256"] = hashlib.sha256(
        CI.canonical_bytes(mutated["source_presentation"])).hexdigest()
    assert_certificate_rejected(mutated, blobs)

    mutated = copy.deepcopy(certificate)
    mutated["canonical_payload"]["canonical_cell_vector"][-1] += 1
    mutated["canonical_payload_sha256"] = hashlib.sha256(
        CI.canonical_bytes(mutated["canonical_payload"])).hexdigest()
    assert_certificate_rejected(mutated, blobs)

    mutated = copy.deepcopy(certificate)
    mutated["primary_target_to_source_labels"][1] = unit
    assert_certificate_rejected(mutated, blobs)

    mutated = copy.deepcopy(certificate)
    minimizers = mutated[
        "complete_minimizer_target_to_source_labels"]
    assert len(minimizers) > 1
    primary = mutated["primary_target_to_source_labels"]
    minimizers.remove(next(
        mapping for mapping in minimizers if mapping != primary))
    mutated["canonical_payload"]["automorphism_order"] = len(minimizers)
    mutated["canonical_payload_sha256"] = hashlib.sha256(
        CI.canonical_bytes(mutated["canonical_payload"])).hexdigest()
    assert_certificate_rejected(mutated, blobs)

    mutated_blobs = dict(blobs)
    mutated_blobs["lex-minimality.cnf"] += b"1 0\n"
    assert_certificate_rejected(certificate, mutated_blobs)

    mutated_blobs = dict(blobs)
    proof_lines = SAT._proof_lines_from_blob(
        mutated_blobs["lex-minimality.drup"])
    mutated_blobs["lex-minimality.drup"] = SAT._drup_bytes(
        (*proof_lines[:-1], "1 0"))
    assert_certificate_rejected(certificate, mutated_blobs)

    mutated = copy.deepcopy(certificate)
    mutated["statements"][
        "strictly_smaller_relabeling_does_not_exist"]["cnf"][
            "byte_count"] += 1
    assert_certificate_rejected(mutated, blobs)

    mutated = copy.deepcopy(certificate)
    mutated["claim_boundaries"]["product_authority"] = True
    assert_certificate_rejected(mutated, blobs)

    mutated = copy.deepcopy(certificate)
    mutated["challenge_encoding"] = "direct-triple-table@proposal-v1"
    assert_certificate_rejected(mutated, blobs)

    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise AssertionError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for the "
            "independent canonical-SAT replay")
    completed = subprocess.run(
        [
            julia,
            "--project=" + project,
            os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "jl", "based_ring_canonical_sat_test.jl"),
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        raise AssertionError(
            "independent Julia canonical-SAT replay failed:\n" +
            completed.stdout + completed.stderr)
    assert "differential tests: PASS" in completed.stdout

    # A fresh Python/Glucose certificate crosses the structured-language and
    # file boundary.  Julia independently binds the canonical envelope,
    # derives both CNF byte streams from N, checks every relabeling witness,
    # and replays both DRUP traces with two propagation implementations.
    with tempfile.TemporaryDirectory() as temporary:
        certificate_path = os.path.join(temporary, "certificate.json")

        def write_certificate(document):
            with open(certificate_path, "wb") as handle:
                handle.write(CI.canonical_bytes(document))

        def replay_with_julia():
            return subprocess.run(
                [
                    julia,
                    "--project=" + project,
                    os.path.join(
                        os.path.dirname(os.path.abspath(__file__)),
                        "jl", "based_ring_canonical_sat_replay.jl"),
                    certificate_path,
                    temporary,
                ],
                text=True,
                capture_output=True,
                check=False,
            )

        write_certificate(certificate)
        for name, raw in blobs.items():
            with open(os.path.join(temporary, name), "wb") as handle:
                handle.write(raw)
        completed = replay_with_julia()
        if completed.returncode != 0:
            raise AssertionError(
                "independent Julia certificate replay failed:\n" +
                completed.stdout + completed.stderr)
        replay = json.loads(completed.stdout)
        assert replay == {
            "schema": (
                "based-ring-canonicalization-certificate-replay@proposal-v1"),
            "certificate_replayed": True,
            "canonical_payload_sha256":
                certificate["canonical_payload_sha256"],
            "lex_minimality_drup_replayed": True,
            "minimizer_completeness_drup_replayed": True,
            "automorphism_order": certificate[
                "canonical_payload"]["automorphism_order"],
        }

        # Cross the language boundary with the source unit in the last input
        # slot and a coefficient far beyond native machine integer width.
        # This checks source-slot indexing, exact bit width and order, shared
        # circuit numbering, and DIMACS bytes rather than agreement only on
        # the multiplicity-free canonical presentations.
        large_certificate, large_blobs = SAT.build_certificate_bundle(
            ["x", "1"], "1", [
                ["1", "1", "1", 1],
                ["1", "x", "x", 1],
                ["x", "1", "x", 1],
                ["x", "x", "1", 1],
                ["x", "x", "x", large],
            ])
        write_certificate(large_certificate)
        for name, raw in large_blobs.items():
            with open(os.path.join(temporary, name), "wb") as handle:
                handle.write(raw)
        completed = replay_with_julia()
        if completed.returncode != 0:
            raise AssertionError(
                "independent Julia large-integer replay failed:\n" +
                completed.stdout + completed.stderr)
        large_replay = json.loads(completed.stdout)
        assert large_replay["certificate_replayed"] is True
        assert large_replay["canonical_payload_sha256"] == (
            large_certificate["canonical_payload_sha256"])

        # Restore the original A1 bundle for the mutation controls below.
        write_certificate(certificate)
        for name, raw in blobs.items():
            with open(os.path.join(temporary, name), "wb") as handle:
                handle.write(raw)

        mutated = copy.deepcopy(certificate)
        mutated["claim_boundaries"]["product_authority"] = True
        write_certificate(mutated)
        assert replay_with_julia().returncode != 0

        write_certificate(certificate)
        with open(
                os.path.join(temporary, "lex-minimality.drup"),
                "wb") as handle:
            handle.write(SAT._drup_bytes((*proof_lines[:-1], "1 0")))
        assert replay_with_julia().returncode != 0

    print("based-ring canonical SAT proposal tests: PASS")


if __name__ == "__main__":
    main()
