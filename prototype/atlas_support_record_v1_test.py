"""Vertical and adversarial controls for ADR 0038 typed support records."""

import copy
import os
import tempfile

import jsonschema

import atlas_n_primary_artifact as N
import atlas_runtime_contract_v1 as RUNTIME
import atlas_support_record_v1 as SUPPORT
import atlas_validator_component_registry_v12 as COMPONENTS
import based_ring_canonical_evidence_package as PACKAGE
import based_ring_canonical_lrat as LRAT
import based_ring_canonical_release_candidate as CANDIDATE
import canonical_identity as CI


def rejects(
        action, label,
        exceptions=(ValueError, RuntimeError, jsonschema.ValidationError)):
    try:
        action()
    except exceptions:
        return
    raise AssertionError("invalid support-record behavior accepted: " + label)


def _logical_n():
    document = {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": ["1", "x"],
        "unit_label": "1",
        "dual_labels": ["1", "x"],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": [1, 0, 0, 1, 0, 1, 1, 1],
    }
    return N.decode_n_blob(
        CI.canonical_bytes(document))["logical_presentation"]


def _fibonacci_rows():
    return [
        ["1", "1", "1", 1],
        ["1", "x", "x", 1],
        ["x", "1", "x", 1],
        ["x", "x", "1", 1],
        ["x", "x", "x", 1],
    ]


def _component(runtime_document, role, scope):
    matches = [
        row["component"]
        for row in runtime_document["required_component_scopes"]
        if row["role"] == role and row["scope"] == scope]
    if len(matches) != 1:
        raise AssertionError("runtime component scope is not unique")
    return matches[0]


def _remint_document(document, change):
    identity = document["canonical_identity"]
    payload = copy.deepcopy(identity["payload"])
    change(payload)
    changed = CI.mint_identity(
        identity["domain"], identity["namespace"], payload)
    return {
        "schema": document["schema"],
        "support_record_id": changed["id"],
        "canonical_identity": changed,
    }


def main():
    runtime_document, _raw = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SEMANTIC_SHA256)
    runtime_identity = RUNTIME.runtime_contract_identity(runtime_document)
    assert RUNTIME.validate_runtime_contract_identity(runtime_identity) == (
        runtime_document)

    cadical = os.environ.get(
        "AUTOTQFT_CADICAL_LRAT_PRODUCER_BIN", "").strip()
    reference = os.environ.get(
        "AUTOTQFT_LRAT_REFERENCE_CHECKER_BIN", "").strip()
    julia = os.environ.get("JULIA_BIN", "").strip()
    julia_project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not all((cadical, reference, julia, julia_project)):
        print(
            "atlas_support_record_v1_test: exact RuntimeContract and "
            "no-authority boundary passed; scientific E3 fixture "
            "UNAVAILABLE (no scientific verdict)")
        return

    component_registry, _component_raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    locator = COMPONENTS.resolve_component(
        "artifact_locator", scope="based_ring_canonical_evidence_package",
        registry=component_registry)
    parser = COMPONENTS.resolve_component(
        "artifact_parser", scope="based_ring_canonical_evidence_package",
        registry=component_registry)
    replayer = COMPONENTS.resolve_component(
        "evidence_replayer", scope="based_ring_canonicalization_e3",
        registry=component_registry)
    e3_binding = _component(
        runtime_document, "evidence_replayer",
        "based_ring_canonicalization_e3")

    logical = _logical_n()
    with tempfile.TemporaryDirectory() as directory:
        certificate, _generation = LRAT.build_certificate_bundle(
            ["1", "x"], "1", _fibonacci_rows(), directory,
            cadical_bin=cadical)
        with open(os.path.join(directory, "certificate.json"), "xb") as handle:
            handle.write(CI.canonical_bytes(certificate))

        manifest = PACKAGE.build_manifest(directory)
        location = locator(manifest, directory)
        parsed = parser(location, manifest, directory)
        e3 = replayer(
            parsed, manifest, directory,
            evidence_replayer_component_binding=e3_binding,
            julia_bin=julia, julia_project=julia_project,
            reference_checker=reference)
        n_validity = CANDIDATE.build_n_validity_proposition(logical)
        canonical = CANDIDATE.build_canonical_proposition(
            logical, parsed, e3, manifest,
            evidence_replayer_component_binding=e3_binding)
        resolution = CANDIDATE.resolve_based_ring_subject(
            n_validity, canonical, parsed=parsed, e3_result=e3,
            manifest=manifest,
            evidence_replayer_component_binding=e3_binding)
        context = CANDIDATE.build_equivalence_context(
            canonical, parsed, e3, manifest,
            evidence_replayer_component_binding=e3_binding)

        subject_record = SUPPORT.build_subject_resolution_record(
            runtime_identity, logical, n_validity, canonical, resolution,
            parsed=parsed, e3_result=e3, manifest=manifest)
        SUPPORT.validate_subject_resolution_record(
            subject_record, logical_identity=logical,
            n_validity=n_validity, canonical_proposition=canonical,
            subject_resolution=resolution, parsed=parsed,
            e3_result=e3, manifest=manifest)
        subject_payload = subject_record["canonical_identity"]["payload"]
        assert subject_payload["equivalence_context_consumed"] is False
        assert subject_payload["support_dependencies"] == []
        assert len(subject_payload["component_bindings"]) == 6
        assert subject_payload["outcome"] == "PROVED_RESOLVED"
        assert subject_payload["released_authority"] is False
        assert subject_payload["product_authority"] is False

        relation_record = SUPPORT.build_artifact_relation_record(
            runtime_identity, subject_record, context,
            logical_identity=logical, n_validity=n_validity,
            canonical_proposition=canonical,
            subject_resolution=resolution, parsed=parsed,
            e3_result=e3, manifest=manifest)
        SUPPORT.validate_artifact_relation_record(
            relation_record, subject_record=subject_record,
            logical_identity=logical, n_validity=n_validity,
            canonical_proposition=canonical,
            subject_resolution=resolution, equivalence_context=context,
            parsed=parsed, e3_result=e3, manifest=manifest)
        relation_payload = relation_record["canonical_identity"]["payload"]
        assert relation_payload["required_for_n_subject"] is False
        assert relation_payload["context_is_category_identity"] is False
        assert relation_payload["allowed_consumer_scopes"] == [
            SUPPORT.RELATION_CONSUMER_SCOPE]
        assert relation_payload["support_dependencies"] == [
            {
                "schema": "canonical-identity-reference@v1",
                "id": subject_record["canonical_identity"]["id"],
                "canonical_identity": subject_record["canonical_identity"],
            }]
        assert len(relation_payload["component_bindings"]) == 5
        assert relation_payload["released_authority"] is False
        assert relation_payload["product_authority"] is False

        subject_inputs = dict(
            logical_identity=logical, n_validity=n_validity,
            canonical_proposition=canonical,
            subject_resolution=resolution, parsed=parsed,
            e3_result=e3, manifest=manifest)
        rejects(
            lambda: SUPPORT.validate_subject_resolution_record(
                _remint_document(
                    subject_record,
                    lambda payload: payload.__setitem__(
                        "equivalence_context_consumed", True)),
                **subject_inputs),
            "context became a based-ring subject premise")
        rejects(
            lambda: SUPPORT.validate_subject_resolution_record(
                _remint_document(
                    subject_record,
                    lambda payload: payload["evidence_replay_results"].clear()),
                **subject_inputs),
            "complete E3 support removed")
        rejects(
            lambda: SUPPORT.validate_subject_resolution_record(
                _remint_document(
                    subject_record,
                    lambda payload: payload["component_bindings"].pop()),
                **subject_inputs),
            "component support removed")

        relation_inputs = dict(
            subject_record=subject_record, logical_identity=logical,
            n_validity=n_validity, canonical_proposition=canonical,
            subject_resolution=resolution, equivalence_context=context,
            parsed=parsed, e3_result=e3, manifest=manifest)
        rejects(
            lambda: SUPPORT.validate_artifact_relation_record(
                _remint_document(
                    relation_record,
                    lambda payload: payload.__setitem__(
                        "required_for_n_subject", True)),
                **relation_inputs),
            "context relation became an N-subject requirement")
        rejects(
            lambda: SUPPORT.validate_artifact_relation_record(
                _remint_document(
                    relation_record,
                    lambda payload: payload["allowed_consumer_scopes"].__setitem__(
                        0, "unregistered_consumer")),
                **relation_inputs),
            "context relation escaped its F/F-R scope")
        rejects(
            lambda: SUPPORT.validate_artifact_relation_record(
                _remint_document(
                    relation_record,
                    lambda payload: payload["support_dependencies"].clear()),
                **relation_inputs),
            "subject-support dependency removed")
        rejects(
            lambda: SUPPORT.validate_support_record({"schema": "legacy"}),
            "legacy record reinterpreted as successor support")

        for value in (
                runtime_identity, subject_record["canonical_identity"],
                relation_record["canonical_identity"]):
            assert os.fsencode(directory) not in CI.canonical_bytes(value)

    print(
        "atlas_support_record_v1_test: complete N/validity/canonical/E3 "
        "subject support, separate scoped context relation, exact runtime "
        "and component closure, mutation controls, and no authority/path "
        "leak passed")


if __name__ == "__main__":
    main()
