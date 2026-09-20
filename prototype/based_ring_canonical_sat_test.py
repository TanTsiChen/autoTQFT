"""Complete finite controls for the shared based-ring canonical SAT encoding.

Proof-format assurance belongs to the independent LRAT consumer. These tests
retain all canonical payloads, relabelings, minimizers and Aut(N) comparisons.
"""

from autotqft.identity import spine as SPINE
import itertools
import json
import os
import subprocess

from pysat.solvers import Solver

import based_ring_canonical_sat as SAT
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
    result = SAT.solve_lexmin_compact_with_pysat(problem)
    assert list(result["candidate"]) == exhaustive["canonical_cell_vector"]
    assert problem.cell_vector(result["target_to_source"]) == tuple(
        exhaustive["canonical_cell_vector"])
    challenge = SAT.CompactStrictlySmallerChallenge(problem, result["candidate"])
    assert SAT.solve_challenge_with_pysat(challenge) is None
    mappings = SAT.enumerate_minimizers_compact_with_pysat(problem, result["candidate"])
    assert len(mappings) == exhaustive["automorphism_order"]
    assert result["target_to_source"] in mappings
    assert SAT.canonical_payload_from_solution(
        problem, result["candidate"], result["target_to_source"], mappings) == exhaustive
    completeness = SAT.CompactMinimizerCompletenessChallenge(
        problem, result["candidate"], mappings)
    with Solver(name="cadical195", bootstrap_with=completeness.clauses()) as solver:
        assert not solver.solve()  # Encoding control, not proof evidence.
    _audit_primary_and_automorphisms(
        problem, result["candidate"], mappings, exhaustive, check_automorphisms=True)


def main():
    # Empty non-unit tensor: retain the unique rank-one
    # presentation and certify the empty lexicographic search domain.
    _check_against_exhaustive(
        ["vacuum"], "vacuum", [
            ["vacuum", "vacuum", "vacuum", 1],
        ])

    # Genuine dual-pair orientation and automorphism control.
    _check_against_exhaustive(
        ["1", "a", "b"], "1", _z3_tensor())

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
            result = SAT.solve_lexmin_compact_with_pysat(problem)
            assert list(result["candidate"]) == ring[
                "canonical_cellvec"]
            mappings = SAT.enumerate_minimizers_compact_with_pysat(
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
            audit = _audit_primary_and_automorphisms(
                problem,
                result["candidate"],
                mappings,
                payload,
                check_automorphisms=True,
            )
            canonical_primary_choices += len(mappings)
            sat_primary_mismatches += int(
                result["target_to_source"] !=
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

    # The two distinct false claims are satisfiable. Check their explicit
    # counter-witnesses, not a bare solver Boolean or a proof-format parser.
    labels, unit, rows = _a1_input(4)
    problem = SAT.prepare_problem(labels, unit, rows)
    vectors = sorted((problem.cell_vector(mapping), mapping)
                     for mapping in _legacy_loop_mappings(problem))
    minimal = vectors[0][0]
    nonminimal = next(vector for vector, _ in reversed(vectors) if vector != minimal)
    challenge = SAT.CompactStrictlySmallerChallenge(problem, nonminimal)
    witness = SAT.solve_challenge_with_pysat(challenge)
    assert witness is not None and problem.cell_vector(witness) < nonminimal
    mappings = SAT.enumerate_minimizers_compact_with_pysat(problem, minimal)
    assert len(mappings) > 1
    incomplete = SAT.CompactMinimizerCompletenessChallenge(problem, minimal, mappings[1:])
    with Solver(name="cadical195", bootstrap_with=incomplete.clauses()) as solver:
        assert solver.solve()
        positive = set(literal for literal in solver.get_model() if literal > 0)
        missing = tuple(next(source for source in range(problem.rank)
                             if problem.permutation_variable(target, source) in positive)
                        for target in range(problem.rank))
    assert missing not in mappings[1:] and problem.cell_vector(missing) == minimal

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

    print("based-ring canonical SAT proposal tests: PASS")


if __name__ == "__main__":
    main()
