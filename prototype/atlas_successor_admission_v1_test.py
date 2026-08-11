"""Scientific vertical and adversarial controls for ADR 0038 admission.

The native Fibonacci fixture exercises the complete package -> E3 -> typed
support -> assurance -> receipt -> closed manifest route.  Resource or tool
failure remains a typed non-verdict.  None of these candidate objects has
released admission, writer, or product authority.
"""

import copy
import os
import tempfile

import jsonschema

import atlas_n_primary_artifact as N
import atlas_runtime_contract_v1 as RUNTIME
import atlas_successor_admission_v1 as ADMISSION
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
    raise AssertionError("invalid successor admission accepted: " + label)


def unresolved(action, label):
    try:
        action()
    except CANDIDATE.ReleaseCandidateUnresolved:
        return
    except CANDIDATE.ReleaseCandidateEvidenceRejected as exc:
        raise AssertionError(
            "operational failure became scientific rejection: " + label
        ) from exc
    raise AssertionError("operational failure produced no non-verdict: " + label)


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


def _reference(identity):
    return {
        "schema": "canonical-identity-reference@v1",
        "id": identity["id"],
        "canonical_identity": copy.deepcopy(identity),
    }


def _remint(document, address_field, change):
    identity = document["canonical_identity"]
    payload = copy.deepcopy(identity["payload"])
    change(payload)
    changed = CI.mint_identity(
        identity["domain"], identity["namespace"], payload)
    return {
        "schema": document["schema"],
        address_field: changed["id"],
        "canonical_identity": changed,
    }


def _counted_manifest(action):
    """Count real E3 component calls without replacing scientific replay."""
    original = ADMISSION.COMPONENTS.resolve_component
    calls = {"e3": 0}

    def resolve(role, *args, **kwargs):
        component = original(role, *args, **kwargs)
        if (
                role == "evidence_replayer" and
                kwargs.get("scope") == "based_ring_canonicalization_e3"):
            def counted(*component_args, **component_kwargs):
                calls["e3"] += 1
                return component(*component_args, **component_kwargs)
            return counted
        return component

    ADMISSION.COMPONENTS.resolve_component = resolve
    try:
        result = action()
    finally:
        ADMISSION.COMPONENTS.resolve_component = original
    if calls["e3"] != 1:
        raise AssertionError(
            "one exact two-record admission transaction did not reuse its "
            "single native E3 replay")
    return result


def main():
    runtime_document, raw = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(runtime_document)
    runtime_identity = RUNTIME.runtime_contract_identity(runtime_document)

    cadical = os.environ.get(
        "AUTOTQFT_CADICAL_LRAT_PRODUCER_BIN", "").strip()
    reference = os.environ.get(
        "AUTOTQFT_LRAT_REFERENCE_CHECKER_BIN", "").strip()
    julia = os.environ.get("JULIA_BIN", "").strip()
    julia_project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not all((cadical, reference, julia, julia_project)):
        print(
            "atlas_successor_admission_v1_test: candidate-2 runtime and "
            "no-authority boundary passed; scientific E3 fixture "
            "UNAVAILABLE (no scientific verdict)")
        return

    component_registry, _raw = COMPONENTS.load_registry(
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

        package_manifest = PACKAGE.build_manifest(directory)
        location = locator(package_manifest, directory)
        parsed = parser(location, package_manifest, directory)
        e3 = replayer(
            parsed, package_manifest, directory,
            evidence_replayer_component_binding=e3_binding,
            julia_bin=julia, julia_project=julia_project,
            reference_checker=reference)
        n_validity = CANDIDATE.build_n_validity_proposition(logical)
        canonical = CANDIDATE.build_canonical_proposition(
            logical, parsed, e3, package_manifest,
            evidence_replayer_component_binding=e3_binding)
        resolution = CANDIDATE.resolve_based_ring_subject(
            n_validity, canonical, parsed=parsed, e3_result=e3,
            manifest=package_manifest,
            evidence_replayer_component_binding=e3_binding)
        context = CANDIDATE.build_equivalence_context(
            canonical, parsed, e3, package_manifest,
            evidence_replayer_component_binding=e3_binding)

        subject = SUPPORT.build_subject_resolution_record(
            runtime_identity, logical, n_validity, canonical, resolution,
            parsed=parsed, e3_result=e3, manifest=package_manifest)
        relation = SUPPORT.build_artifact_relation_record(
            runtime_identity, subject, context,
            logical_identity=logical, n_validity=n_validity,
            canonical_proposition=canonical,
            subject_resolution=resolution, parsed=parsed,
            e3_result=e3, manifest=package_manifest)
        package_identity = package_manifest["package_identity"]
        execution = ADMISSION.AdmissionExecutionContext(
            {package_identity["id"]: directory}, julia, julia_project,
            reference)

        subject_assurance, subject_receipt = (
            ADMISSION.mint_assured_admission(subject, execution=execution))
        relation_assurance, relation_receipt = (
            ADMISSION.mint_assured_admission(relation, execution=execution))

        # A schema-valid but deterministically false receipt must be rejected
        # before its assurance triggers another scientific E3 replay.
        changed_relation_receipt = _remint(
            relation_receipt, "receipt_id",
            lambda body: body.__setitem__(
                "support_dependencies",
                [_reference(relation["canonical_identity"])]))
        original_assurance_validator = ADMISSION._validate_assurance_bundle
        changed_receipt_replays = {"count": 0}

        def forbidden_changed_receipt_replay(*_args, **_kwargs):
            changed_receipt_replays["count"] += 1
            raise RuntimeError("changed receipt reached assurance replay")

        ADMISSION._validate_assurance_bundle = (
            forbidden_changed_receipt_replay)
        try:
            rejects(
                lambda: ADMISSION.validate_admission_receipt(
                    changed_relation_receipt, execution=execution),
                "changed deterministic receipt reached assurance replay")
        finally:
            ADMISSION._validate_assurance_bundle = (
                original_assurance_validator)
        assert changed_receipt_replays["count"] == 0

        ADMISSION.validate_assurance_bundle(
            subject_assurance, subject, execution=execution)
        ADMISSION.validate_admission_receipt(
            relation_receipt, execution=execution)

        manifest = _counted_manifest(lambda: ADMISSION.mint_admission_manifest(
            [relation_receipt, subject_receipt], execution=execution))
        _counted_manifest(lambda: ADMISSION.validate_admission_manifest(
            manifest, execution=execution))

        manifest_body = manifest["canonical_identity"]["payload"]
        assert manifest_body["record_count"] == 2
        assert manifest_body["record_kind_counts"] == [
            {"record_kind": "scientific_artifact_relation_record", "count": 1},
            {"record_kind": "scientific_subject_resolution_record", "count": 1},
        ]
        assert len(manifest_body["dependency_edge_index"]) == 1
        edge = manifest_body["dependency_edge_index"][0]
        assert edge["dependency_record"]["id"] == (
            subject["canonical_identity"]["id"])
        assert edge["dependent_record"]["id"] == (
            relation["canonical_identity"]["id"])
        assert manifest_body["extends"] == []
        assert manifest_body["released_admission_established"] is False
        assert manifest_body["product_authority"] is False

        for assurance in (subject_assurance, relation_assurance):
            body = assurance["canonical_identity"]["payload"]
            roles = {row["role"] for row in body["support_item_index"]}
            assert {
                "checker_python", "checker_julia", "checker_reference_00",
                "checker_reference_01", "composite_e3_result",
                "evidence_package", "runtime_contract", "target_record",
            } <= roles
            assert body["complete_support_accounting"] is True
            assert body["released_authority"] is False
            assert body["product_authority"] is False
        for receipt in (subject_receipt, relation_receipt):
            body = receipt["canonical_identity"]["payload"]
            assert body["decision"] == "CANDIDATE_VALIDATED_NOT_RELEASED"
            assert body["record_is_product_row"] is False
            assert body["released_authority"] is False
            assert body["product_authority"] is False

        rejects(
            lambda: ADMISSION.validate_assurance_bundle(
                _remint(
                    subject_assurance, "assurance_bundle_id",
                    lambda body: body["checker_results"].pop(
                        "julia_full_reconstruction_and_replay")),
                subject, execution=execution),
            "checker result removed")
        rejects(
            lambda: ADMISSION.validate_assurance_bundle(
                _remint(
                    subject_assurance, "assurance_bundle_id",
                    lambda body: body["component_bindings"].pop()),
                subject, execution=execution),
            "component support removed")
        rejects(
            lambda: ADMISSION.validate_assurance_bundle(
                _remint(
                    subject_assurance, "assurance_bundle_id",
                    lambda body: body.__setitem__("released_authority", True)),
                subject, execution=execution),
            "assurance acquired release authority")
        rejects(
            lambda: ADMISSION.mint_assurance_bundle(
                _remint(
                    subject, "support_record_id",
                    lambda body: body["evidence_replay_results"].clear()),
                execution=execution),
            "target E3 support removed")
        rejects(
            lambda: ADMISSION.mint_assurance_bundle(
                _remint(
                    subject, "support_record_id",
                    lambda body: body.__setitem__(
                        "runtime_contract", _reference(
                            subject["canonical_identity"]))),
                execution=execution),
            "target runtime substituted")
        rejects(
            lambda: ADMISSION.mint_assurance_bundle(
                _remint(
                    relation, "support_record_id",
                    lambda body: body["allowed_consumer_scopes"].__setitem__(
                        0, "unregistered_consumer")),
                execution=execution),
            "artifact relation escaped its registered scope")
        rejects(
            lambda: ADMISSION.validate_admission_receipt(
                _remint(
                    relation_receipt, "receipt_id",
                    lambda body: body["support_dependencies"].clear()),
                execution=execution),
            "receipt dependency removed")
        rejects(
            lambda: ADMISSION.mint_admission_manifest(
                [relation_receipt], execution=execution),
            "relation receipt admitted without subject closure")

        def reverse_edge(body):
            dependency = body["dependency_edge_index"][0]
            dependency["dependency_record"], dependency["dependent_record"] = (
                dependency["dependent_record"], dependency["dependency_record"])

        rejects(
            lambda: ADMISSION.validate_admission_manifest(
                _remint(manifest, "manifest_id", reverse_edge),
                execution=execution),
            "dependency direction reversed")

        def add_cycle(body):
            reverse = copy.deepcopy(body["dependency_edge_index"][0])
            reverse["dependency_record"], reverse["dependent_record"] = (
                reverse["dependent_record"], reverse["dependency_record"])
            body["dependency_edge_index"].append(reverse)

        rejects(
            lambda: ADMISSION.validate_admission_manifest(
                _remint(manifest, "manifest_id", add_cycle),
                execution=execution),
            "cyclic dependency claim")
        rejects(
            lambda: ADMISSION.mint_assurance_bundle(
                {"schema": "legacy-atlas-claim@v1"}, execution=execution),
            "legacy claim reinterpreted as a successor record")

        unresolved(
            lambda: ADMISSION.mint_assurance_bundle(
                subject,
                execution=ADMISSION.AdmissionExecutionContext(
                    {package_identity["id"]: directory}, "", julia_project,
                    reference)),
            "missing checker")
        unresolved(
            lambda: ADMISSION.mint_assurance_bundle(
                subject,
                execution=ADMISSION.AdmissionExecutionContext(
                    {}, julia, julia_project, reference)),
            "missing package location")

        path = os.fsencode(directory)
        for document in (
                subject, relation, subject_assurance, relation_assurance,
                subject_receipt, relation_receipt, manifest):
            assert path not in CI.canonical_bytes(
                document["canonical_identity"])

    print(
        "atlas_successor_admission_v1_test: native Fibonacci support -> "
        "assurance -> receipt -> closed manifest, one-transaction exact E3 "
        "reuse, adversarial closure/binding controls, typed operational "
        "non-verdicts, and no-authority/path-leak controls passed")


if __name__ == "__main__":
    main()
