"""Focused ADR 0037 release-candidate vertical-slice controls."""

import copy
import os
import tempfile

import atlas_n_primary_artifact as N
import based_ring_canonical_evidence_package as PACKAGE
import based_ring_canonical_lrat as LRAT
import based_ring_canonical_release_candidate as CANDIDATE
import canonical_identity as CI
import identity_domain_registry_current_candidate as IDENTITIES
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

    identity_registry = IDENTITIES.open_default_current_identity_registry()
    assert identity_registry.document["activation"] == "proposal-only"
    assert identity_registry.entry_count == 125
    assert identity_registry.release_authority is False

    locator = CANDIDATE.locate_package
    parser = CANDIDATE.parse_package
    replayer = CANDIDATE.replay_e3_evidence
    proposition_validator = CANDIDATE.validate_proposition
    subject_validator = CANDIDATE.validate_subject_and_parent
    relation_validator = CANDIDATE.validate_additional_artifact_relation

    e3_binding = CANDIDATE.build_e3_component_binding()
    CANDIDATE.validate_e3_component_binding(e3_binding)
    assert e3_binding["payload"]["dependency_paths"] == list(
        CANDIDATE.E3_COMPONENT_SOURCE_PATHS)
    assert all(
        "identity_domain_registry_artifact_v" not in path and
        path != "prototype/atlas_subject_artifact_registry_v2.py"
        for path in CANDIDATE.E3_COMPONENT_SOURCE_PATHS)
    changed_component_payload = copy.deepcopy(e3_binding["payload"])
    changed_component_payload["scope"] = "unregistered_scope"
    changed_component = CI.mint_identity(
        e3_binding["domain"], e3_binding["namespace"],
        changed_component_payload)
    rejects(
        lambda: CANDIDATE.validate_e3_component_binding(changed_component),
        "E3 component accepted another scope")

    if not native_available:
        print(
            "based_ring_canonical_release_candidate_test: current identities, "
            "direct source-bound E3 component, and mutation controls passed; "
            "composite E3 runtime UNAVAILABLE (no "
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
        e3 = replayer(
            parsed, manifest, directory,
            julia_bin=julia,
            julia_project=julia_project,
            reference_checker=reference,
        )
        CANDIDATE.validate_e3_result(e3, parsed, manifest)
        assert CI.compare_identity_for_write(
            e3["payload"]["evidence_replayer_component"], e3_binding)

        n_validity = CANDIDATE.build_n_validity_proposition(logical)
        proposition_validator(
            n_validity, scope="n_based_ring_validity_v2")
        assert "semantic_subject" not in n_validity["payload"]
        assert n_validity["payload"]["semantic_subject_present"] is False
        assert n_validity["payload"][
            "canonicalization_premise_present"] is False

        canonical = CANDIDATE.build_canonical_proposition(
            logical, parsed, e3, manifest)
        proposition_validator(
            canonical,
            scope="based_ring_canonical_identity",
            parsed=parsed,
            e3_result=e3,
            manifest=manifest,
        )
        context = CANDIDATE.build_equivalence_context(
            canonical, parsed, e3, manifest)
        relation_validator(
            context,
            scope="based_ring_equivalence_context_for_f_or_fr",
            canonical_proposition=canonical,
            parsed=parsed,
            e3_result=e3,
            manifest=manifest,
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
        )
        subject_validator(
            resolution,
            scope="based_ring_subject_from_validity_and_canonical",
            parsed=parsed,
            e3_result=e3,
            manifest=manifest,
        )
        expected_subject = K2.mint_based_ring_identity(
            ["1", "x"], "1", rows)
        assert CI.compare_identity_for_write(
            resolution["based_ring_subject"], expected_subject)
        assert resolution["equivalence_context_consumed"] is False

        # The exact E3 component is part of the replay identity. A different
        # scoped component cannot be substituted, even when all mathematics is
        # otherwise unchanged.
        wrong_payload = copy.deepcopy(e3_binding["payload"])
        wrong_payload["component_profile"] = "wrong-component"
        wrong_component = CI.mint_identity(
            e3_binding["domain"], e3_binding["namespace"], wrong_payload)
        changed_e3_payload = copy.deepcopy(e3["payload"])
        changed_e3_payload["evidence_replayer_component"] = wrong_component
        changed_e3 = _remint(e3, changed_e3_payload)
        rejects(
            lambda: CANDIDATE.validate_e3_result(
                changed_e3, parsed, manifest),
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
            ),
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
            ),
            "canonical proposition pulled the stronger context into N")

        assert os.fsencode(directory) not in CI.canonical_bytes(manifest)
        assert os.fsencode(directory) not in CI.canonical_bytes(e3)
        assert os.fsencode(directory) not in CI.canonical_bytes(canonical)
        assert os.fsencode(directory) not in CI.canonical_bytes(context)

    print(
        "based_ring_canonical_release_candidate_test: current identities, "
        "direct source-bound E3 component, closed package, "
        "composite E3, separated N and canonical propositions, complete "
        "context, unchanged subject join, mutation "
        "controls, and no authority/path leak passed")


if __name__ == "__main__":
    main()
