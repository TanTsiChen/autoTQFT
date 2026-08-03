"""Adversarial controls for the proposal-only ADR 0036 successor."""

import copy
import os
import subprocess
import tempfile

import atlas_n_primary_artifact as N
import based_ring_canonical_lrat as LRAT
import based_ring_canonical_sat as SAT
import based_ring_canonicalization_integration as I
import canonical_identity as CI
import kb_identity_v2 as K2


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError):
        return
    raise AssertionError("invalid ADR 0036 behavior accepted: " + label)


def _remint(identity, payload):
    return CI.mint_identity(identity["domain"], identity["namespace"], payload)


def _raw(document):
    return CI.canonical_bytes(document)


def _dense_document(labels, unit, dual, rows):
    positions = {label: index for index, label in enumerate(labels)}
    coefficients = [0] * (len(labels) ** 3)
    for left, right, target, value in rows:
        a, b, c = (
            positions[left], positions[right], positions[target])
        coefficients[(a * len(labels) + b) * len(labels) + c] = value
    return {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": list(labels),
        "unit_label": unit,
        "dual_labels": list(dual),
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": coefficients,
    }


def _fibonacci_rows():
    return [
        ["1", "1", "1", 1],
        ["1", "x", "x", 1],
        ["x", "1", "x", 1],
        ["x", "x", "1", 1],
        ["x", "x", "x", 1],
    ]


def _dense_fibonacci():
    return _dense_document(
        ["1", "x"], "1", ["1", "x"], _fibonacci_rows())


def _sparse_fibonacci(*, reverse_rows=False):
    rows = [
        {"a": left, "b": right, "c": target, "n": value}
        for left, right, target, value in _fibonacci_rows()
    ]
    if reverse_rows:
        rows.reverse()
    return {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.SPARSE_ENCODING,
        "basis_labels": ["1", "x"],
        "unit_label": "1",
        "dual_labels": ["1", "x"],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "omitted_coordinate_semantics": N.SPARSE_OMISSION_SEMANTICS,
        "fusion_coefficients": rows,
    }


def _relabelled_fibonacci():
    rows = [
        ["u", "u", "u", 1],
        ["u", "f", "f", 1],
        ["f", "u", "f", 1],
        ["f", "f", "u", 1],
        ["f", "f", "f", 1],
    ]
    return _dense_document(
        ["f", "u"], "u", ["f", "u"], rows)


def _z3_document():
    rows = [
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
    return _dense_document(
        ["1", "a", "b"], "1", ["1", "b", "a"], rows)


def _complete_but_invalid_document():
    # Unit and simple dual pairing are exact, so canonicalization is defined.
    # Associativity fails: (a*a)*b=b while a*(a*b)=1.
    rows = [
        ["1", "1", "1", 1],
        ["1", "a", "a", 1],
        ["1", "b", "b", 1],
        ["a", "1", "a", 1],
        ["b", "1", "b", 1],
        ["a", "a", "1", 1],
        ["b", "b", "1", 1],
        ["a", "b", "a", 1],
        ["b", "a", "b", 1],
    ]
    return _dense_document(
        ["1", "a", "b"], "1", ["1", "a", "b"], rows)


def _logical(document):
    return N.decode_n_blob(_raw(document))["logical_presentation"]


def _admit_exhaustive(logical):
    route = I.build_exhaustive_route_result(logical)
    I.replay_route_result(route)
    admission = I.build_canonical_identity_admission(route)
    return route, admission


def main():
    dense = _logical(_dense_fibonacci())
    sparse = _logical(_sparse_fibonacci())
    reordered_sparse = _logical(_sparse_fibonacci(reverse_rows=True))
    assert CI.compare_identity_for_write(dense, sparse)
    assert CI.compare_identity_for_write(dense, reordered_sparse)

    validity = I.build_n_validity_admission(dense)
    I.replay_n_validity_admission(validity)
    assert validity["payload"]["outcome"] == "PROVED_VALID"
    assert validity["payload"]["semantic_subject"] is None
    assert validity["payload"]["canonicalization_premise"] is None

    exhaustive, canonical = _admit_exhaustive(dense)
    assert canonical["payload"][
        "equivalence_context_required_for_n_subject"] is False
    resolution = I.resolve_based_ring_subject(validity, canonical)
    I.validate_subject_resolution_envelope(resolution)
    assert resolution["payload"]["equivalence_context_consumed"] is False
    expected_subject = K2.mint_based_ring_identity(
        ["1", "x"], "1", _fibonacci_rows())
    assert CI.compare_identity_for_write(
        resolution["payload"]["based_ring_subject"], expected_subject)

    # The stronger context can be derived later and is not a premise of the
    # already resolved N subject.
    context = I.build_equivalence_context(exhaustive, canonical)
    I.validate_equivalence_context_envelope(context)
    assert context["payload"]["required_for_n_subject"] is False
    assert context["payload"][
        "required_for_complete_f_or_fr_quotient"] is True
    assert context["payload"]["canonical_label_image_permutations"] == [
        ["1", "2"]]

    # Dense/sparse physical representations reach identical lower admissions
    # and context because they decode to one complete logical N.
    sparse_validity = I.build_n_validity_admission(sparse)
    sparse_route, sparse_canonical = _admit_exhaustive(sparse)
    sparse_context = I.build_equivalence_context(
        sparse_route, sparse_canonical)
    assert CI.compare_identity_for_write(validity, sparse_validity)
    assert CI.compare_identity_for_write(canonical, sparse_canonical)
    assert CI.compare_identity_for_write(context, sparse_context)

    # A changed ordered label presentation is a different logical N, but exact
    # canonical identity still resolves the same based-ring subject.
    relabelled = _logical(_relabelled_fibonacci())
    assert relabelled["id"] != dense["id"]
    relabelled_validity = I.build_n_validity_admission(relabelled)
    relabelled_route, relabelled_canonical = _admit_exhaustive(relabelled)
    relabelled_resolution = I.resolve_based_ring_subject(
        relabelled_validity, relabelled_canonical)
    assert CI.compare_identity_for_write(
        resolution["payload"]["based_ring_subject"],
        relabelled_resolution["payload"]["based_ring_subject"])
    rejects(
        lambda: I.resolve_based_ring_subject(
            validity, relabelled_canonical),
        "validity and canonical admissions for different logical N joined")

    # Canonicalization may be exact for a nonassociative tensor, but it cannot
    # turn that tensor into a based ring.  Failure of the optional Aut context
    # would likewise not alter the already separate validity outcome.
    invalid_logical = _logical(_complete_but_invalid_document())
    invalid_validity = I.build_n_validity_admission(invalid_logical)
    assert invalid_validity["payload"]["outcome"] == "PROVED_INVALID"
    invalid_route, invalid_canonical = _admit_exhaustive(invalid_logical)
    assert invalid_canonical["payload"]["canonical_payload"] is not None
    rejects(
        lambda: I.resolve_based_ring_subject(
            invalid_validity, invalid_canonical),
        "proved-invalid N acquired a subject")

    # A genuine dual-pair ring exercises the legacy selector and the complete
    # order-two fusion-rule automorphism context.
    z3 = _logical(_z3_document())
    z3_validity = I.build_n_validity_admission(z3)
    z3_route, z3_canonical = _admit_exhaustive(z3)
    z3_context = I.build_equivalence_context(z3_route, z3_canonical)
    assert z3_canonical["payload"]["canonical_payload"][
        "automorphism_order"] == 2
    assert len(z3_context["payload"][
        "canonical_label_image_permutations"]) == 2
    assert I.resolve_based_ring_subject(
        z3_validity, z3_canonical)["payload"][
            "equivalence_context_consumed"] is False

    # Required route failure cannot silently pass through exhaustive work.
    required_lrat = I.build_route_request(
        I.REQUIRED_ROUTE_MODE, [I.LRAT_DEVELOPMENT_ROUTE],
        require_equivalence_context=False)
    required_result = I.execute_route_request(dense, required_lrat)
    assert required_result["status"] == "UNRESOLVED"
    assert required_result["selected_route"] is None
    assert [attempt["route"] for attempt in required_result["attempts"]] == [
        I.LRAT_DEVELOPMENT_ROUTE]

    # Only the explicitly typed completed evidence-validator path may reject
    # evidence.  A malformed certificate reaches that path, while an
    # unclassified implementation ValueError remains operationally unresolved.
    with tempfile.TemporaryDirectory() as directory:
        rejected_result = I.execute_route_request(
            dense, required_lrat, {
                I.LRAT_DEVELOPMENT_ROUTE: {
                    "certificate": {},
                    "artifact_directory": directory,
                },
            })
    assert rejected_result["status"] == "UNRESOLVED"
    assert rejected_result["attempts"][0]["outcome"] == "EVIDENCE_REJECTED"
    assert rejected_result["attempts"][0]["failure_class"] == (
        "completed_evidence_validator_rejection")

    implementation_request = I.build_route_request(
        I.REQUIRED_ROUTE_MODE, [I.EXHAUSTIVE_ROUTE],
        require_equivalence_context=False)
    original_run_route = I._run_route

    def implementation_value_error(*_args, **_kwargs):
        raise ValueError("simulated unclassified implementation failure")

    try:
        I._run_route = implementation_value_error
        implementation_result = I.execute_route_request(
            dense, implementation_request)
    finally:
        I._run_route = original_run_route
    assert implementation_result["status"] == "UNRESOLVED"
    assert implementation_result["attempts"][0]["outcome"] == "UNRESOLVED"
    assert implementation_result["attempts"][0]["failure_class"] == (
        "route_implementation_or_unclassified_failure")

    # A route-agnostic request records the failed first attempt and the actual
    # exact fallback.  The earlier failure remains a non-verdict.
    any_request = I.build_route_request(
        I.ANY_EXACT_ROUTE_MODE,
        [I.LRAT_DEVELOPMENT_ROUTE, I.EXHAUSTIVE_ROUTE],
        require_equivalence_context=True)
    any_result = I.execute_route_request(dense, any_request)
    assert any_result["status"] == "PROVED"
    assert any_result["selected_route"] == I.EXHAUSTIVE_ROUTE
    assert [attempt["outcome"] for attempt in any_result["attempts"]] == [
        "UNRESOLVED", "PROVED"]
    assert any_result["resource_outcome_is_scientific_verdict"] is False

    rejects(
        lambda: I.build_route_request(
            I.REQUIRED_ROUTE_MODE,
            [I.LRAT_DEVELOPMENT_ROUTE, I.EXHAUSTIVE_ROUTE],
            require_equivalence_context=False),
        "required-route request named a fallback")
    request_with_threshold = copy.deepcopy(any_request)
    request_with_threshold["rank_threshold"] = 7
    rejects(
        lambda: I.validate_route_request(request_with_threshold),
        "route request acquired a scientific-looking threshold")
    untrusted_sat = SAT.solve_lexmin_compact_with_pysat(
        SAT.prepare_problem(["1", "x"], "1", _fibonacci_rows()))
    rejects(
        lambda: I.build_canonical_identity_admission(untrusted_sat),
        "untrusted SAT proposal was treated as an exact admission")

    # Equal-address validation is not a substitute for method replay.  A
    # self-consistently reminted provenance mutation fails fresh route replay.
    changed_route_payload = copy.deepcopy(exhaustive["payload"])
    changed_route_payload["evidence_binding"]["relabeling_count"] += 1
    changed_route = _remint(exhaustive, changed_route_payload)
    I.validate_route_result_envelope(changed_route)
    rejects(
        lambda: I.replay_route_result(changed_route),
        "self-consistent route-result remint bypassed exact replay")

    changed_context_payload = copy.deepcopy(z3_context["payload"])
    changed_context_payload["canonical_label_image_permutations"] = [
        changed_context_payload["canonical_label_image_permutations"][0],
        changed_context_payload["canonical_label_image_permutations"][0],
    ]
    changed_context = _remint(z3_context, changed_context_payload)
    rejects(
        lambda: I.validate_equivalence_context_envelope(changed_context),
        "duplicate automorphism survived context validation")

    # Where native proposal tools are configured, run the actual LRAT adapter
    # and require full normalized identity/context agreement.  Tool absence is
    # an operationally tested UNRESOLVED branch, not a scientific pass.
    cadical = os.environ.get(
        "AUTOTQFT_CADICAL_LRAT_PRODUCER_BIN", "").strip()
    native_differential = "UNAVAILABLE"
    if cadical and os.path.isfile(cadical) and os.access(cadical, os.X_OK):
        with tempfile.TemporaryDirectory() as directory:
            certificate, _generation = LRAT.build_certificate_bundle(
                ["1", "x"], "1", _fibonacci_rows(), directory,
                cadical_bin=cadical)
            lrat_route = I.build_lrat_development_route_result(
                dense, certificate, directory)
            I.replay_route_result(
                lrat_route, certificate=certificate,
                artifact_directory=directory)
            lrat_admission = I.build_canonical_identity_admission(lrat_route)
            lrat_context = I.build_equivalence_context(
                lrat_route, lrat_admission)
            assert CI.canonical_bytes(
                canonical["payload"]["canonical_payload"]) == (
                    CI.canonical_bytes(
                        lrat_admission["payload"]["canonical_payload"]))
            assert CI.compare_identity_for_write(context, lrat_context)

            differential = I.build_route_request(
                I.DIFFERENTIAL_ROUTE_MODE,
                [I.EXHAUSTIVE_ROUTE, I.LRAT_DEVELOPMENT_ROUTE],
                require_equivalence_context=True)
            differential_result = I.execute_route_request(
                dense, differential, {
                    I.LRAT_DEVELOPMENT_ROUTE: {
                        "certificate": certificate,
                        "artifact_directory": directory,
                    },
                })
            assert differential_result["status"] == "PROVED"
            assert len(differential_result["attempts"]) == 2
            native_differential = "PASS"

    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "independent Julia canonical-integration test is unavailable")
    completed = subprocess.run(
        [
            julia,
            "--project=" + project,
            os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "jl", "based_ring_canonical_integration_test.jl"),
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        raise AssertionError(
            "independent Julia canonical integration failed:\n" +
            completed.stdout + completed.stderr)

    print(
        "based_ring_canonicalization_integration_test: separated N validity, "
        "canonical identity, optional complete Aut(N) context, exact subject "
        "join, route-specific/transparent-fallback semantics, adversarial "
        "replay controls, independent Julia normalization, and native "
        "differential %s" % native_differential)


if __name__ == "__main__":
    main()
