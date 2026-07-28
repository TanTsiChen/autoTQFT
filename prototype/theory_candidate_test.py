"""Adversarial regressions for the generic untrusted theory-candidate envelope."""

import copy
import json
import os
import tempfile

import jsonschema

import theory_candidate as CANDIDATE


HERE = os.path.dirname(os.path.abspath(__file__))


def _must_fail(action, error_types=(ValueError, jsonschema.ValidationError)):
    try:
        action()
    except error_types:
        return
    raise AssertionError("off-contract theory candidate was accepted")


def _write_json(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)


def _write_text(path, text):
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def _build(
        root, filename, kind, media_type, payload_schema,
        presentation="scalar@v1", profile="fusion_category",
        claims=("object_existence",), optional=(),
        coordinate="category_coordinate", producer="exact_solver"):
    return CANDIDATE.build_envelope(
        root,
        filename,
        kind,
        media_type,
        payload_schema,
        coordinate,
        producer,
        "candidate-envelope-test@v1",
        presentation,
        profile,
        claims,
        optional)


def _matrix_partial_spec():
    return {
        "schema": "spec@v3",
        "indexing": "multiplicity@v2",
        "ring": "MATRIX_PARTIAL",
        "cat": "",
        "labels": ["1", "x"],
        "unit": "1",
        "N": [
            ["1", "1", "1", 1],
            ["1", "x", "x", 1],
            ["x", "1", "x", 1],
            ["x", "x", "1", 1],
            ["x", "x", "x", 2]
        ],
        "F": {
            "x|x|x|x|1|x|1|1|2|2": {"rat": [1, 2]}
        },
        "R": {
            "x|x|x|1|2": {"rat": [1, 1]}
        },
        "unrecognised": [],
        "multiplicity_free": False
    }


def main():
    exact_fixture = os.path.join(
        HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-theory-candidate-") as root:
        exact_name = "payloads/exact.json"
        os.makedirs(os.path.join(root, "payloads"))
        with open(exact_fixture, "rb") as source:
            exact_raw = source.read()
        with open(os.path.join(root, exact_name), "wb") as target:
            target.write(exact_raw)

        exact = _build(
            root,
            exact_name,
            "claimed_exact_presentation",
            "application/json",
            "spec@v3",
            profile="braided_fusion_category",
            claims=("reference_scoped_novelty",),
            coordinate="symmetry_coordinate",
            producer="deterministic_constructor")
        CANDIDATE.validate_envelope(exact, root=root)
        assert exact["schema"] == "theory-candidate@v1"
        assert exact["candidate_record_id"].startswith(
            "theory-candidate-sha256:")
        assert exact["body"]["authority"] == (
            "untrusted_proposal_only_no_verdict_no_writer")
        assert exact["body"]["requested_claim"]["blocking_claims"] == [
            "object_existence", "reference_scoped_novelty"]
        assert exact["body"]["payload"][
            "object_coordinate_closure_assertion"] == (
                "claimed_for_blocking_profile_unverified")
        assert "verdict" not in exact and "admission" not in exact

        # Origin never changes the evidence request.  It changes the proposal
        # record identity because provenance is part of that record.
        human = _build(
            root,
            exact_name,
            "claimed_exact_presentation",
            "application/json",
            "spec@v3",
            profile="braided_fusion_category",
            claims=("reference_scoped_novelty",),
            coordinate="outside_declared_coordinates",
            producer="human_proposal")
        assert human["candidate_record_id"] != exact["candidate_record_id"]
        assert human["body"]["requested_claim"] == (
            exact["body"]["requested_claim"])
        assert human["body"]["payload"]["sha256"] == (
            exact["body"]["payload"]["sha256"])

        matrix_name = "payloads/matrix-partial.json"
        _write_json(os.path.join(root, matrix_name), _matrix_partial_spec())
        matrix = _build(
            root,
            matrix_name,
            "partial_exact_constraints",
            "application/json",
            "spec@v3",
            presentation="multiplicity@v2",
            profile="braided_fusion_category")
        CANDIDATE.validate_envelope(matrix, root=root)
        assert matrix["body"]["payload"][
            "object_coordinate_closure_assertion"] == "not_claimed"

        ansatz_name = "payloads/ansatz.json"
        _write_json(
            os.path.join(root, ansatz_name),
            {
                "schema": "structured-topology-ansatz@test",
                "family": "test-only",
                "constraints": ["exact-symbolic"]
            })
        ansatz = _build(
            root,
            ansatz_name,
            "structured_ansatz",
            "application/json",
            "structured-topology-ansatz@test")
        CANDIDATE.validate_envelope(ansatz, root=root)

        program_name = "payloads/generator.txt"
        _write_text(os.path.join(root, program_name), "return exact_candidate\n")
        program = _build(
            root,
            program_name,
            "generator_program",
            "text/plain",
            "restricted-generator-program@test",
            producer="untrusted_worker")
        CANDIDATE.validate_envelope(program, root=root)

        heuristic_name = "payloads/heuristic.json"
        _write_text(
            os.path.join(root, heuristic_name),
            '{"schema":"heuristic-topology@test","score":0.125}\n')
        heuristic = _build(
            root,
            heuristic_name,
            "heuristic_candidate",
            "application/json",
            "heuristic-topology@test",
            producer="main_agent")
        CANDIDATE.validate_envelope(heuristic, root=root)

        # Optional stronger work is preserved as a request, not promoted to
        # the blocking profile by the candidate envelope.
        optional = _build(
            root,
            exact_name,
            "partial_exact_constraints",
            "application/json",
            "spec@v3",
            profile="fusion_category",
            optional=("braided_fusion_category",))
        assert optional["body"]["requested_claim"]["blocking_profile"] == (
            "fusion_category")
        assert optional["body"]["requested_claim"][
            "optional_enrichment_profiles"] == ["braided_fusion_category"]

        # An exact spec@v3 payload cannot assert closure for a refinement
        # profile that the spec does not encode.
        _must_fail(lambda: _build(
            root,
            exact_name,
            "claimed_exact_presentation",
            "application/json",
            "spec@v3",
            profile="ribbon_fusion_category"))

        mutations = []
        stale_id = copy.deepcopy(exact)
        stale_id["candidate_record_id"] = (
            "theory-candidate-sha256:" + "0" * 64)
        mutations.append(stale_id)
        writer = copy.deepcopy(exact)
        writer["body"]["authority"] = "product_writer"
        mutations.append(writer)
        silent_downgrade = copy.deepcopy(exact)
        silent_downgrade["body"]["requested_claim"]["blocking_profile"] = (
            "fusion_category")
        mutations.append(silent_downgrade)
        false_closure = copy.deepcopy(matrix)
        false_closure["body"]["payload"][
            "object_coordinate_closure_assertion"] = (
                "claimed_for_blocking_profile_unverified")
        mutations.append(false_closure)
        for mutation in mutations:
            _must_fail(lambda mutation=mutation: (
                CANDIDATE.validate_envelope(mutation, root=root)))

        original = open(os.path.join(root, exact_name), "rb").read()
        with open(os.path.join(root, exact_name), "ab") as handle:
            handle.write(b"\n")
        _must_fail(lambda: CANDIDATE.validate_envelope(exact, root=root))
        with open(os.path.join(root, exact_name), "wb") as handle:
            handle.write(original)

        duplicate_name = "payloads/duplicate.json"
        _write_text(
            os.path.join(root, duplicate_name),
            '{"schema":"spec@v3","schema":"spec@v3"}')
        _must_fail(lambda: _build(
            root,
            duplicate_name,
            "partial_exact_constraints",
            "application/json",
            "spec@v3"))

        _must_fail(lambda: _build(
            root,
            "../outside.json",
            "heuristic_candidate",
            "application/json",
            "heuristic@test"))
        link_name = os.path.join(root, "payloads", "link.json")
        os.symlink(os.path.join(root, exact_name), link_name)
        _must_fail(lambda: _build(
            root,
            "payloads/link.json",
            "partial_exact_constraints",
            "application/json",
            "spec@v3"))

    print(
        "theory_candidate_test: full/partial/ansatz/program/heuristic "
        "proposal kinds, origin-neutral evidence, full-byte identity, exact "
        "v3 intake, path safety, and no-verdict/no-writer authority pass")


if __name__ == "__main__":
    main()
