"""Differential controls for proposal-only SAT based-ring canonicalization."""

import copy
import hashlib
import itertools
import json
import os
import subprocess
import tempfile

import based_ring_canonical_sat as SAT
from autotqft.evidence import exact_json as CI
import jsonschema
import kb_identity_v2 as K2
import symmetry_a1_s1 as A1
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
    assert K2.canonical_based_ring(labels, unit, rows) == exhaustive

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


def main():
    # Empty non-unit tensor: both encodings must retain the unique rank-one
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
    assert certificate["canonical_payload"] == K2.canonical_based_ring(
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
