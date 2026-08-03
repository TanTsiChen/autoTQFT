"""Focused ADR 0037 release-candidate vertical-slice controls."""

import copy
import os
import tempfile

import atlas_n_primary_artifact as N
import atlas_validator_component_registry_v12 as COMPONENTS
import based_ring_canonical_evidence_package as PACKAGE
import based_ring_canonical_lrat as LRAT
import based_ring_canonical_release_candidate as CANDIDATE
import canonical_identity as CI
import identity_domain_registry_artifact_v8 as IDENTITIES
import kb_identity_v2 as K2


def rejects(action, label, exceptions=(ValueError, RuntimeError)):
    try:
        action()
    except exceptions:
        return
    raise AssertionError("invalid release-candidate behavior accepted: " + label)


def _fibonacci_rows():
    return [
        ["1", "1", "1", 1],
        ["1", "x", "x", 1],
        ["x", "1", "x", 1],
        ["x", "x", "1", 1],
        ["x", "x", "x", 1],
    ]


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
    return N.decode_n_blob(CI.canonical_bytes(document))["logical_presentation"]


def _remint(identity, payload):
    return CI.mint_identity(identity["domain"], identity["namespace"], payload)


def main():
    cadical = os.environ.get(
        "AUTOTQFT_CADICAL_LRAT_PRODUCER_BIN", "").strip()
    reference = os.environ.get(
        "AUTOTQFT_LRAT_REFERENCE_CHECKER_BIN", "").strip()
    julia = os.environ.get("JULIA_BIN", "").strip()
    julia_project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    native_available = all((cadical, reference, julia, julia_project))

    identity_registry, _raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert identity_registry["activation"] == "release-candidate"
    rejects(
        lambda: IDENTITIES.load_registry(require_released=True),
        "candidate identity registry acquired released authority")

    component_registry, _raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert component_registry["product_authority"] is False
    assert "assurance_bundle_validator" in component_registry[
        "release_blockers"]
    assert "claim_admission_validator" in component_registry[
        "release_blockers"]
    assert "claim_record_validator" in component_registry[
        "release_blockers"]
    rejects(
        lambda: COMPONENTS.load_registry(require_released=True),
        "candidate component registry acquired released authority")
    rejects(
        lambda: COMPONENTS.resolve_component(
            "evidence_replayer", scope="unregistered_scope",
            registry=component_registry),
        "component accepted an unsupported scope")

    bindings = {}
    for role, scope in (
            ("artifact_locator", "based_ring_canonical_evidence_package"),
            ("artifact_parser", "based_ring_canonical_evidence_package"),
            ("evidence_replayer", "based_ring_canonicalization_e3"),
            ("proposition_validator", "n_based_ring_validity_v2"),
            ("proposition_validator", "based_ring_canonical_identity"),
            ("subject_and_parent_validator",
             "based_ring_subject_from_validity_and_canonical"),
            ("additional_artifact_relation_validator",
             "based_ring_equivalence_context_for_f_or_fr")):
        binding = COMPONENTS.component_binding(
            role, scope=scope, registry=component_registry)
        COMPONENTS.validate_component_binding(
            binding, role, scope=scope, registry=component_registry)
        bindings[(role, scope)] = binding

    locator = COMPONENTS.resolve_component(
        "artifact_locator", scope="based_ring_canonical_evidence_package",
        registry=component_registry)
    parser = COMPONENTS.resolve_component(
        "artifact_parser", scope="based_ring_canonical_evidence_package",
        registry=component_registry)
    replayer = COMPONENTS.resolve_component(
        "evidence_replayer", scope="based_ring_canonicalization_e3",
        registry=component_registry)
    proposition_validator = COMPONENTS.resolve_component(
        "proposition_validator", scope="n_based_ring_validity_v2",
        registry=component_registry)
    subject_validator = COMPONENTS.resolve_component(
        "subject_and_parent_validator",
        scope="based_ring_subject_from_validity_and_canonical",
        registry=component_registry)
    relation_validator = COMPONENTS.resolve_component(
        "additional_artifact_relation_validator",
        scope="based_ring_equivalence_context_for_f_or_fr",
        registry=component_registry)

    if not native_available:
        print(
            "based_ring_canonical_release_candidate_test: v8 identities, "
            "v12 scoped component closure, bindings, and unsupported-scope "
            "controls passed; composite E3 runtime UNAVAILABLE (no "
            "scientific verdict)")
        return

    logical = _logical_n()
    rows = _fibonacci_rows()
    with tempfile.TemporaryDirectory() as directory:
        certificate, _generation = LRAT.build_certificate_bundle(
            ["1", "x"], "1", rows, directory, cadical_bin=cadical)
        with open(os.path.join(directory, "certificate.json"), "xb") as handle:
            handle.write(CI.canonical_bytes(certificate))

        manifest = PACKAGE.build_manifest(directory)
        location = locator(manifest, directory)
        parsed = parser(location, manifest, directory)
        e3_binding = bindings[
            ("evidence_replayer", "based_ring_canonicalization_e3")]
        e3 = replayer(
            parsed, manifest, directory,
            evidence_replayer_component_binding=e3_binding,
            julia_bin=julia,
            julia_project=julia_project,
            reference_checker=reference,
        )
        CANDIDATE.validate_e3_result(
            e3, parsed, manifest,
            evidence_replayer_component_binding=e3_binding)

        n_validity = CANDIDATE.build_n_validity_proposition(logical)
        proposition_validator(
            n_validity, scope="n_based_ring_validity_v2")
        assert "semantic_subject" not in n_validity["payload"]
        assert n_validity["payload"]["semantic_subject_present"] is False
        assert n_validity["payload"][
            "canonicalization_premise_present"] is False

        canonical = CANDIDATE.build_canonical_proposition(
            logical, parsed, e3, manifest,
            evidence_replayer_component_binding=e3_binding)
        proposition_validator(
            canonical,
            scope="based_ring_canonical_identity",
            parsed=parsed,
            e3_result=e3,
            manifest=manifest,
            evidence_replayer_component_binding=e3_binding,
        )
        context = CANDIDATE.build_equivalence_context(
            canonical, parsed, e3, manifest,
            evidence_replayer_component_binding=e3_binding)
        relation_validator(
            context,
            scope="based_ring_equivalence_context_for_f_or_fr",
            canonical_proposition=canonical,
            parsed=parsed,
            e3_result=e3,
            manifest=manifest,
            evidence_replayer_component_binding=e3_binding,
        )
        assert context["payload"]["required_for_n_subject"] is False
        assert context["payload"][
            "required_for_complete_f_or_fr_quotient"] is True

        resolution = CANDIDATE.resolve_based_ring_subject(
            n_validity,
            canonical,
            parsed=parsed,
            e3_result=e3,
            manifest=manifest,
            evidence_replayer_component_binding=e3_binding,
        )
        subject_validator(
            resolution,
            scope="based_ring_subject_from_validity_and_canonical",
            parsed=parsed,
            e3_result=e3,
            manifest=manifest,
            evidence_replayer_component_binding=e3_binding,
        )
        expected_subject = K2.mint_based_ring_identity(
            ["1", "x"], "1", rows)
        assert CI.compare_identity_for_write(
            resolution["based_ring_subject"], expected_subject)
        assert resolution["equivalence_context_consumed"] is False

        # The exact E3 component is part of the replay identity. A different
        # scoped component cannot be substituted, even when all mathematics is
        # otherwise unchanged.
        wrong_component = bindings[
            ("artifact_locator", "based_ring_canonical_evidence_package")]
        rejects(
            lambda: CANDIDATE.validate_e3_result(
                e3, parsed, manifest,
                evidence_replayer_component_binding=wrong_component),
            "E3 result accepted another component binding")

        changed_payload = copy.deepcopy(context["payload"])
        changed_payload["required_for_n_subject"] = True
        changed_context = _remint(context, changed_payload)
        rejects(
            lambda: relation_validator(
                changed_context,
                scope="based_ring_equivalence_context_for_f_or_fr",
                canonical_proposition=canonical,
                parsed=parsed,
                e3_result=e3,
                manifest=manifest,
                evidence_replayer_component_binding=e3_binding),
            "equivalence context became an N-subject premise")

        changed_payload = copy.deepcopy(canonical["payload"])
        changed_payload["equivalence_context_required_for_n_subject"] = True
        changed_canonical = _remint(canonical, changed_payload)
        rejects(
            lambda: proposition_validator(
                changed_canonical,
                scope="based_ring_canonical_identity",
                parsed=parsed,
                e3_result=e3,
                manifest=manifest,
                evidence_replayer_component_binding=e3_binding),
            "canonical proposition pulled the stronger context into N")

        assert os.fsencode(directory) not in CI.canonical_bytes(manifest)
        assert os.fsencode(directory) not in CI.canonical_bytes(e3)
        assert os.fsencode(directory) not in CI.canonical_bytes(canonical)
        assert os.fsencode(directory) not in CI.canonical_bytes(context)

    print(
        "based_ring_canonical_release_candidate_test: v8 identities, v12 "
        "scoped components, closed package, composite E3, separated N and "
        "canonical propositions, complete context, unchanged subject join, "
        "unsupported scopes, mutation controls, and no authority/path leak "
        "passed")


if __name__ == "__main__":
    main()
