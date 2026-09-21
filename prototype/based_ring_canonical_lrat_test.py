"""Adversarial and cross-language tests for proposal-v2 LRAT evidence."""

from autotqft.identity import spine as SPINE
import copy
import hashlib
import itertools
import json
import os
import subprocess
import tempfile
from unittest.mock import patch

import jsonschema

import based_ring_canonical_lrat as LRAT
import based_ring_canonical_sat as SAT
from autotqft.evidence import exact_json as CI
from autotqft.completion import quantum_group as A1


HERE = os.path.dirname(os.path.abspath(__file__))


# Independent Python oracle for the native complete-minimizer context.
# The obsolete route/admission envelopes are not needed for this mathematics.
LEGACY_PRIMARY_SELECTOR = "legacy-exhaustive-primary@v1"
AUTOMORPHISM_REPRESENTATION = "complete-canonical-label-image-permutations@v1"


def _mapping_labels(problem, mapping):
    return [problem.labels[index] for index in mapping]

def _legacy_mapping_key(problem, mapping):
    """Return the nested-loop key without repeating the factorial sweep."""
    mapping = tuple(mapping)
    if not problem.is_admissible(mapping):
        raise ValueError("legacy primary candidate is inadmissible")
    source_to_target = [None] * problem.rank
    for target, source in enumerate(mapping):
        source_to_target[source] = target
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
    first_pair = 1 + len(self_dual)
    target_pairs = tuple(
        (first_pair + 2 * index, first_pair + 2 * index + 1)
        for index in range(len(dual_pairs))
    )
    target_pair_position = {
        frozenset(pair): index for index, pair in enumerate(target_pairs)
    }
    pair_order = []
    orientation = 0
    for index, (left, right) in enumerate(dual_pairs):
        images = (
            source_to_target[left], source_to_target[right])
        pair_index = target_pair_position.get(frozenset(images))
        if pair_index is None:
            raise ValueError("mapping does not preserve the target dual layout")
        pair_order.append(pair_index)
        if images[0] == target_pairs[pair_index][1]:
            orientation |= 1 << index
    return (
        tuple(source_to_target[source] for source in self_dual),
        tuple(pair_order),
        orientation,
    )

def _inverse_permutation(mapping):
    inverse = [None] * len(mapping)
    for source, target in enumerate(mapping):
        if not isinstance(target, int) or not 0 <= target < len(mapping):
            raise ValueError("invalid permutation")
        if inverse[target] is not None:
            raise ValueError("permutation is not injective")
        inverse[target] = source
    if any(value is None for value in inverse):
        raise ValueError("permutation is not surjective")
    return tuple(inverse)

def _compose_permutations(left, right):
    return tuple(left[right[index]] for index in range(len(left)))

def _normalized_equivalence_context_fields(
        problem, canonical_payload, minimizers):
    """Derive the route-independent pullback and complete Aut(N) action."""
    candidate = tuple(canonical_payload["canonical_cell_vector"])
    minimizers = tuple(tuple(mapping) for mapping in minimizers)
    if (
            not minimizers or
            minimizers != tuple(sorted(set(minimizers))) or
            any(problem.cell_vector(mapping) != candidate
                for mapping in minimizers)):
        raise ValueError("invalid complete minimizer set for equivalence context")
    legacy_primary = min(
        minimizers, key=lambda mapping: _legacy_mapping_key(problem, mapping))
    primary_inverse = [None] * problem.rank
    for target, source in enumerate(legacy_primary):
        primary_inverse[source] = target
    if any(target is None for target in primary_inverse):
        raise AssertionError("legacy primary has no inverse")
    automorphisms = tuple(sorted(set(
        tuple(primary_inverse[source] for source in mapping)
        for mapping in minimizers
    )))
    if len(automorphisms) != canonical_payload["automorphism_order"]:
        raise ValueError("derived automorphism set has the wrong order")
    canonical_problem = SAT.prepare_problem(
        canonical_payload["labels"], canonical_payload["unit"],
        canonical_payload["N"])
    identity = tuple(range(problem.rank))
    if identity not in automorphisms:
        raise ValueError("derived automorphism set omits the identity")
    if any(
            not canonical_problem.is_admissible(mapping) or
            canonical_problem.cell_vector(mapping) != candidate
            for mapping in automorphisms):
        raise ValueError("derived permutation does not preserve canonical N")
    automorphism_set = set(automorphisms)
    if any(
            _compose_permutations(left, right) not in automorphism_set
            for left in automorphisms for right in automorphisms):
        raise ValueError("derived automorphism set is not closed")
    if any(
            _inverse_permutation(mapping) not in automorphism_set
            for mapping in automorphisms):
        raise ValueError("derived automorphism set omits an inverse")
    canonical_labels = canonical_payload["labels"]
    return {
        "selector": LEGACY_PRIMARY_SELECTOR,
        "canonical_to_source_labels": _mapping_labels(
            problem, legacy_primary),
        "automorphism_representation": AUTOMORPHISM_REPRESENTATION,
        "canonical_label_image_permutations": [
            [canonical_labels[index] for index in mapping]
            for mapping in automorphisms
        ],
    }


class _ContradictoryUnitChallenge:
    num_vars = 1

    @staticmethod
    def clauses():
        yield (1,)
        yield (-1,)


def _expect_rejected(proof):
    try:
        LRAT.check_lrat_rup(_ContradictoryUnitChallenge(), proof)
    except (TypeError, ValueError):
        return
    raise AssertionError("malformed LRAT proof was accepted")


def _a1_input(level):
    labels = [str(index) for index in range(level + 1)]
    rows = [
        [str(left), str(right), str(target), value]
        for left, right, target, value in A1.fusion_rows(level)
    ]
    return labels, "0", rows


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


def _invoke_julia(arguments):
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise AssertionError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for independent "
            "proposal-v2 replay")
    return subprocess.run(
        [julia, "--project=" + project, *arguments],
        text=True,
        capture_output=True,
        check=False,
    )


def _run_julia(arguments):
    completed = _invoke_julia(arguments)
    if completed.returncode != 0:
        raise AssertionError(
            "independent Julia LRAT replay failed:\n" +
            completed.stdout + completed.stderr)
    return completed


def _write_certificate(path, document):
    with open(path, "wb") as handle:
        handle.write(CI.canonical_bytes(document))


def _build_and_replay_bundle(
        labels, unit, rows, directory, *, cadical, reference, schema):
    with patch.object(LRAT, "check_lrat_rup", wraps=LRAT.check_lrat_rup) as checked:
        certificate, generation = LRAT.build_certificate_bundle(
            labels, unit, rows, directory, cadical_bin=cadical)
        assert checked.call_count == 2, "each construction proof is checked once"
    assert all(
        not report["solver_return_is_authority"]
        for report in generation.values())
    with patch.object(LRAT, "check_lrat_rup", wraps=LRAT.check_lrat_rup) as checked:
        assert LRAT.validate_certificate_bundle(certificate, directory) == certificate
        assert checked.call_count == 2, "external reads must replay both complete proofs"
    assert certificate["canonical_payload"] == SPINE.canonical_based_ring(
        labels, unit, rows)
    jsonschema.validate(certificate, schema)

    certificate_path = os.path.join(directory, "certificate.json")
    _write_certificate(certificate_path, certificate)
    julia_replay = _run_julia([
        os.path.join(HERE, "jl", "based_ring_canonical_lrat_replay.jl"),
        certificate_path,
        directory,
    ])
    report = json.loads(julia_replay.stdout)
    source = certificate["source_presentation"]
    problem = SAT.prepare_problem(
        source["labels"], source["unit"], source["N"])
    positions = {
        label: index for index, label in enumerate(problem.labels)}
    minimizers = tuple(
        tuple(positions[label] for label in mapping)
        for mapping in certificate[
            "complete_minimizer_target_to_source_labels"])
    normalized_context = (
        _normalized_equivalence_context_fields(
            problem, certificate["canonical_payload"], minimizers))
    assert report == {
        "schema": "based-ring-canonicalization-certificate-replay@proposal-v2",
        "certificate_replayed": True,
        "canonical_payload_sha256": certificate[
            "canonical_payload_sha256"],
        "lex_minimality_lrat_replayed": True,
        "minimizer_completeness_lrat_replayed": True,
        "automorphism_order": certificate[
            "canonical_payload"]["automorphism_order"],
        "legacy_primary_selector": normalized_context["selector"],
        "legacy_primary_target_to_source_labels": normalized_context[
            "canonical_to_source_labels"],
        "automorphism_representation": normalized_context[
            "automorphism_representation"],
        "canonical_label_image_permutations": normalized_context[
            "canonical_label_image_permutations"],
        "assurance_level_3_route_still_requires_reference_replay": True,
    }

    for stem in ("lex-minimality", "minimizer-completeness"):
        checked = subprocess.run(
            [reference, stem + ".cnf", stem + ".lrat"],
            cwd=directory,
            text=True,
            capture_output=True,
            check=False,
        )
        if checked.returncode not in (0, 20) or "VERIFIED" not in (
                checked.stdout + checked.stderr):
            raise AssertionError(
                "source-pinned LRAT reference replay failed:\n" +
                checked.stdout + checked.stderr)
    return certificate, certificate_path, generation


def main():
    _run_julia([os.path.join(HERE, "jl", "based_ring_canonical_integration_test.jl")])
    valid = b"3 0 1 2 0\n"
    replay = LRAT.check_lrat_rup(_ContradictoryUnitChallenge(), valid)
    assert replay.sha256 == (
        "2e9bf73f333fd3624376d1eb676ce8d6240ba39924936c22bc1a522bfb01b8cc")
    assert replay.line_count == replay.addition_count == 1
    assert replay.final_clause_id == 3
    for malformed in (
            b"",
            b"3 0 1 2 0",
            b"3 0 1 2 0\r\n",
            b"3 0 1 2 \xff 0\n",
            b"3 0 -1 0\n",
            b"2 0 1 2 0\n",
            b"3 1 -1 0 1 2 0\n",
            b"3 1 1 0 1 2 0\n",
            b"3 0 1 0\n",
            b"3 0 1 2 0\n3 d 1 0\n",
            b"2 d 9 0\n3 0 1 2 0\n",
            b"2 d 1 1 0\n3 0 2 0\n",
            b"2 d 1 0\n3 0 1 2 0\n",
            b"3 0 1 2 0\n4 0 3 0\n",
            b"3 0 1 1 2 0\n",
            b"03 0 1 2 0\n"):
        _expect_rejected(malformed)

    # Duplicate input literals do not change the original clause ID universe.
    class DuplicateInput:
        num_vars = 1

        @staticmethod
        def clauses():
            yield (1, 1)
            yield (-1,)

    assert LRAT.check_lrat_rup(DuplicateInput(), valid).final_clause_id == 3

    class TautologicalInput:
        num_vars = 1

        @staticmethod
        def clauses():
            yield (1, -1)
            yield (1,)
            yield (-1,)

    try:
        LRAT.check_lrat_rup(
            TautologicalInput(), b"4 0 1 2 3 0\n")
    except ValueError:
        pass
    else:
        raise AssertionError("tautological original antecedent was accepted")

    completed = _run_julia([
        os.path.join(HERE, "jl", "based_ring_canonical_lrat_test.jl")
    ])
    assert "independent Julia tests: PASS" in completed.stdout

    with open(
            os.path.join(
                HERE, "schemas",
                "based_ring_canonicalization_certificate_v2_proposal.schema.json"),
            encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)

    with open(
            os.path.join(
                HERE, "toolchains", "sat_evidence_toolchain_v1.json"),
            encoding="utf-8") as handle:
        toolchain = json.load(handle)
    tools = {tool["id"]: tool for tool in toolchain["tools"]}
    assert tools["cadical-lrat-producer"]["source_commit"] == (
        "146207318796f094dcded87349a64f0c6927309e")
    assert tools["lrat-trim-reference-checker"]["source_commit"] == (
        "80f22c57fb2d74cb72210f5b334a1ffe2160a628")
    assert all(not value for value in toolchain["claim_boundaries"].values())

    cadical = os.environ.get(
        "AUTOTQFT_CADICAL_LRAT_PRODUCER_BIN", "").strip()
    reference = os.environ.get(
        "AUTOTQFT_LRAT_REFERENCE_CHECKER_BIN", "").strip()
    if not cadical or not reference:
        print(
            "based-ring LRAT native integration: UNAVAILABLE "
            "(proposal tools are not configured; no scientific verdict)")
        print("based-ring canonical LRAT proposal tests: PASS")
        return

    # Two minimizers allow a genuinely incomplete, nonempty list rather than
    # a malformed empty-list control which never reaches proof reconstruction.
    labels, unit, rows = _a1_input(4)
    with tempfile.TemporaryDirectory() as temporary:
        certificate, certificate_path, _generation = _build_and_replay_bundle(
            labels, unit, rows, temporary,
            cadical=cadical, reference=reference, schema=schema)

        # A producer's success status is not proof. Reuse the original small
        # proofs to attack both the just-written and an earlier artifact after
        # the second call; all checking must occur after producers have exited.
        for changed_file in ("lex-minimality.cnf", "minimizer-completeness.cnf",
                             "lex-minimality.lrat", "minimizer-completeness.lrat", None):
            mutable_labels, mutable_rows = copy.deepcopy((labels, rows))
            calls = []
            with tempfile.TemporaryDirectory() as altered:
                def producer(_binary, cnf_path, proof_path, **_kwargs):
                    calls.append(cnf_path)
                    with open(os.path.join(temporary, os.path.basename(proof_path)), "rb") as source, \
                            open(proof_path, "xb") as target:
                        target.write(source.read())
                    if len(calls) == 2:
                        mutable_labels[0] = "caller-changed"
                        mutable_rows[0][3] += 1
                        if changed_file:
                            with open(os.path.join(altered, changed_file), "ab") as target:
                                target.write(b"1 0\n")
                    return {"solver_return_is_authority": False}

                with patch.object(LRAT, "run_cadical_lrat", side_effect=producer):
                    try:
                        result, _ = LRAT.build_certificate_bundle(
                            mutable_labels, unit, mutable_rows, altered, cadical_bin=cadical)
                    except LRAT.LratEvidenceRejected:
                        assert changed_file is not None
                    else:
                        assert changed_file is None, "mutated producer output was accepted"
                        assert CI.canonical_bytes(result) == CI.canonical_bytes(certificate)
                        assert LRAT.validate_certificate_bundle(result, altered) == certificate
                assert len(calls) == 2

        def expect_bundle_rejected(document, directory=temporary):
            try:
                LRAT.validate_certificate_bundle(document, directory)
            except ValueError:
                pass
            else:
                raise AssertionError("mutated proposal-v2 bundle was accepted")
            path = os.path.join(directory, "rejected-certificate.json")
            _write_certificate(path, document)
            rejected = _invoke_julia([
                os.path.join(HERE, "jl", "based_ring_canonical_lrat_replay.jl"),
                path, directory])
            assert rejected.returncode != 0, "independent replay accepted a mutated bundle"

        mutated = copy.deepcopy(certificate)
        mutated["claim_boundaries"]["product_authority"] = True
        expect_bundle_rejected(mutated)

        mutated = copy.deepcopy(certificate)
        mutated["admission_requirement"]["minimum_assurance_level"] = 2
        expect_bundle_rejected(mutated)

        mutated = copy.deepcopy(certificate)
        mutated["canonical_payload"]["automorphism_order"] += 1
        mutated["canonical_payload_sha256"] = hashlib.sha256(
            CI.canonical_bytes(mutated["canonical_payload"])).hexdigest()
        expect_bundle_rejected(mutated)

        mutated = copy.deepcopy(certificate)
        mutated["source_presentation_sha256"] = "0" * 64
        expect_bundle_rejected(mutated)

        mutated = copy.deepcopy(certificate)
        for row in mutated["source_presentation"]["N"]:
            if row[:3] == ["1", "1", "2"]:
                row[3] += 1
                break
        else:
            raise AssertionError("A1 mutation target is absent")
        mutated["source_presentation_sha256"] = hashlib.sha256(
            CI.canonical_bytes(mutated["source_presentation"])).hexdigest()
        expect_bundle_rejected(mutated)

        mutated = copy.deepcopy(certificate)
        mutated["primary_target_to_source_labels"] = list(reversed(
            mutated["primary_target_to_source_labels"]))
        expect_bundle_rejected(mutated)

        mutated = copy.deepcopy(certificate)
        listed = mutated["complete_minimizer_target_to_source_labels"]
        assert len(listed) > 1
        listed.remove(next(mapping for mapping in listed
                           if mapping != mutated["primary_target_to_source_labels"]))
        mutated["canonical_payload"]["automorphism_order"] = len(listed)
        mutated["canonical_payload_sha256"] = hashlib.sha256(
            CI.canonical_bytes(mutated["canonical_payload"])).hexdigest()
        expect_bundle_rejected(mutated)

        # Rebind the changed complete-minimizer CNF too. A stale digest must
        # not be the only reason both checkers reject this false proposition.
        problem = SAT.prepare_problem(labels, unit, rows)
        positions = {label: index for index, label in enumerate(problem.labels)}
        listed_indices = tuple(tuple(positions[label] for label in mapping) for mapping in listed)
        incomplete = SAT.CompactMinimizerCompletenessChallenge(
            problem, certificate["canonical_payload"]["canonical_cell_vector"], listed_indices)
        with tempfile.TemporaryDirectory() as altered:
            for name in ("lex-minimality.cnf", "lex-minimality.lrat", "minimizer-completeness.lrat"):
                with open(os.path.join(temporary, name), "rb") as source, \
                        open(os.path.join(altered, name), "wb") as target:
                    target.write(source.read())
            mutated["statements"]["unlisted_minimizer_does_not_exist"]["cnf"] = LRAT.write_dimacs_file(
                incomplete, os.path.join(altered, "minimizer-completeness.cnf"))
            expect_bundle_rejected(mutated, altered)

        # The native producer cannot turn either satisfiable challenge into
        # an UNSAT proof. Its refusal is operational, never a category verdict.
        nonminimal = max(problem.cell_vector((problem.unit_index, *order))
                         for order in itertools.permutations(range(1, problem.rank)))
        assert nonminimal > tuple(certificate["canonical_payload"]["canonical_cell_vector"])
        for challenge in (SAT.CompactStrictlySmallerChallenge(problem, nonminimal), incomplete):
            with tempfile.TemporaryDirectory() as rejected:
                cnf = os.path.join(rejected, "claim.cnf")
                proof = os.path.join(rejected, "claim.lrat")
                binding = LRAT.write_dimacs_file(challenge, cnf)
                try:
                    LRAT.run_cadical_lrat(cadical, cnf, proof, original_clause_count=binding["item_count"])
                except LRAT.EvidenceUnresolved as exc:
                    assert "status 10" in str(exc)
                else:
                    raise AssertionError("satisfiable challenge received an UNSAT proof")
                assert not os.path.exists(proof)

        mutated = copy.deepcopy(certificate)
        mutated["statements"][
            "strictly_smaller_relabeling_does_not_exist"]["proof"][
                "sha256"] = "0" * 64
        expect_bundle_rejected(mutated)

        mutated = copy.deepcopy(certificate)
        mutated["canonical_payload"]["canonical_cell_vector"][-1] += 1
        mutated["canonical_payload_sha256"] = hashlib.sha256(
            CI.canonical_bytes(mutated["canonical_payload"])).hexdigest()
        expect_bundle_rejected(mutated)

        mutated = copy.deepcopy(certificate)
        mutated["challenge_encoding"] = "direct-triple-table@proposal-v1"
        expect_bundle_rejected(mutated)

        mutated = copy.deepcopy(certificate)
        mutated["statements"]["strictly_smaller_relabeling_does_not_exist"]["cnf"]["byte_count"] += 1
        expect_bundle_rejected(mutated)

        cnf_path = os.path.join(temporary, "lex-minimality.cnf")
        with open(cnf_path, "rb") as handle:
            original_cnf = handle.read()
        with open(cnf_path, "wb") as handle:
            handle.write(original_cnf + b"1 0\n")
        expect_bundle_rejected(certificate)
        with open(cnf_path, "wb") as handle:
            handle.write(original_cnf)

        proof_path = os.path.join(temporary, "lex-minimality.lrat")
        with open(proof_path, "rb") as handle:
            original_proof = handle.read()
        with open(proof_path, "wb") as handle:
            handle.write(original_proof + b"1 d 1 0\n")
        expect_bundle_rejected(certificate)
        with open(proof_path, "wb") as handle:
            handle.write(original_proof)

        # A well-formed, rebound final-line mutation must fail its logical
        # antecedent chain even when all physical byte/count bindings agree.
        lines = original_proof.splitlines(keepends=True)
        final = lines[-1].split()
        assert final[1] == b"0"
        lines[-1] = b" ".join((*final[:3], *final[2:])) + b"\n"
        corrupted = b"".join(lines)
        mutated = copy.deepcopy(certificate)
        binding = mutated["statements"]["strictly_smaller_relabeling_does_not_exist"]["proof"]
        binding.update(sha256=hashlib.sha256(corrupted).hexdigest(), byte_count=len(corrupted))
        with open(proof_path, "wb") as handle:
            handle.write(corrupted)
        expect_bundle_rejected(mutated)
        with open(proof_path, "wb") as handle:
            handle.write(original_proof)

        # The same v2 bundle must still validate after the negative controls;
        # the producer and reference tool identities never enter its logic.
        assert LRAT.validate_certificate_bundle(
            certificate, temporary) == certificate

    # Exercise the maintained proof consumer on the
    # generality boundaries that can otherwise be hidden by A1: rank one,
    # a genuine dual pair with the source unit reordered, noncommutative
    # multiplication, and coefficients beyond native integer widths.
    with open(
            os.path.join(HERE, "fixtures", "vec_s3.json"),
            encoding="utf-8") as handle:
        vec_s3 = json.load(handle)
    controls = [
        ("fibonacci", ["1", "x"], "1", [
            ["1", "1", "1", 1], ["1", "x", "x", 1],
            ["x", "1", "x", 1], ["x", "x", "1", 1],
            ["x", "x", "x", 1],
        ]),
        ("rank-one", ["vacuum"], "vacuum", [
            ["vacuum", "vacuum", "vacuum", 1],
        ]),
        ("dual-pair-reordered-unit", ["a", "1", "b"], "1", _z3_tensor()),
        ("noncommutative", vec_s3["basis_labels"], vec_s3["unit_label"], [
            [row["a"], row["b"], row["c"], row["n"]]
            for row in vec_s3["fusion_coefficients"]
        ]),
        ("arbitrary-large-coefficient", ["x", "1"], "1", [
            ["1", "1", "1", 1],
            ["1", "x", "x", 1],
            ["x", "1", "x", 1],
            ["x", "x", "1", 1],
            ["x", "x", "x", 2 ** 100],
        ]),
    ]
    for _name, control_labels, control_unit, control_rows in controls:
        with tempfile.TemporaryDirectory() as temporary:
            _certificate, _certificate_path, generation = (
                _build_and_replay_bundle(
                    control_labels, control_unit, control_rows, temporary,
                    cadical=cadical, reference=reference, schema=schema))
            if _name == "rank-one":
                assert any(
                    report["original_empty_clause_completion"]
                    for report in generation.values())

    print("based-ring canonical LRAT proposal tests: PASS")


if __name__ == "__main__":
    main()
