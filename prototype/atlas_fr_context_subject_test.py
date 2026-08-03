"""Native A1 level-1 and adversarial context-bound F/R controls."""

import copy
import os
import tempfile

import atlas_f_primary_artifact as F
import atlas_f_primary_artifact_test as F_FIXTURES
import atlas_f_scalar_subject as F_EXHAUSTIVE
import atlas_fr_context_subject as SUBJECT
import atlas_n_primary_artifact as N
import atlas_r_primary_artifact as R
import atlas_r_primary_artifact_test as R_FIXTURES
import atlas_r_scalar_subject as R_EXHAUSTIVE
import atlas_runtime_contract_v1 as RUNTIME
import atlas_successor_admission_v1 as ADMISSION
import atlas_support_record_v1 as SUPPORT
import atlas_validator_component_registry_v12 as EVIDENCE_COMPONENTS
import atlas_validator_component_registry_v13 as CONTEXT_COMPONENTS
import based_ring_canonical_evidence_package as PACKAGE
import based_ring_canonical_lrat as LRAT
import based_ring_canonical_release_candidate as BASED_RING
import canonical_identity as CI


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError):
        return
    raise AssertionError("invalid context-bound F/R behavior: " + label)


def unresolved(action, label):
    try:
        action()
    except BASED_RING.ReleaseCandidateUnresolved:
        return
    raise AssertionError("operational failure was not a typed non-verdict: " + label)


def _same(left, right):
    return (
        left["id"] == right["id"] and
        CI.compare_identity_for_write(left, right))


def _z2_rows():
    return [
        ["g0", "g0", "g0", 1],
        ["g0", "g1", "g1", 1],
        ["g1", "g0", "g1", 1],
        ["g1", "g1", "g0", 1],
    ]


def _logical_n():
    document = {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": ["g0", "g1"],
        "unit_label": "g0",
        "dual_labels": ["g0", "g1"],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": [1, 0, 0, 1, 0, 1, 1, 0],
    }
    return N.decode_n_blob(
        CI.canonical_bytes(document))["logical_presentation"]


def _component(runtime_document, role, scope):
    matches = [
        row["component"]
        for row in runtime_document["required_component_scopes"]
        if row["role"] == role and row["scope"] == scope]
    if len(matches) != 1:
        raise AssertionError("runtime component scope is not unique")
    return matches[0]


def _remint_document(document, address_field, change):
    old = document["canonical_identity"]
    payload = copy.deepcopy(old["payload"])
    change(payload)
    identity = CI.mint_identity(old["domain"], old["namespace"], payload)
    return {
        "schema": document["schema"],
        address_field: identity["id"],
        "canonical_identity": identity,
    }


def _remint_identity(identity, change):
    payload = copy.deepcopy(identity["payload"])
    change(payload)
    return CI.mint_identity(identity["domain"], identity["namespace"], payload)


def main():
    cadical = os.environ.get(
        "AUTOTQFT_CADICAL_LRAT_PRODUCER_BIN", "").strip()
    reference = os.environ.get(
        "AUTOTQFT_LRAT_REFERENCE_CHECKER_BIN", "").strip()
    julia = os.environ.get("JULIA_BIN", "").strip()
    julia_project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not all((cadical, reference, julia, julia_project)):
        print(
            "atlas_fr_context_subject_test: schemas and no-authority "
            "boundary available; native A1 level-1 E3 runtime UNAVAILABLE "
            "(no scientific verdict)")
        return

    runtime_document, _raw = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SEMANTIC_SHA256)
    runtime_identity = RUNTIME.runtime_contract_identity(runtime_document)
    evidence_registry, _raw = EVIDENCE_COMPONENTS.load_registry(
        expected_semantic_sha256=EVIDENCE_COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    locator = EVIDENCE_COMPONENTS.resolve_component(
        "artifact_locator", scope="based_ring_canonical_evidence_package",
        registry=evidence_registry)
    parser = EVIDENCE_COMPONENTS.resolve_component(
        "artifact_parser", scope="based_ring_canonical_evidence_package",
        registry=evidence_registry)
    replayer = EVIDENCE_COMPONENTS.resolve_component(
        "evidence_replayer", scope="based_ring_canonicalization_e3",
        registry=evidence_registry)
    e3_binding = _component(
        runtime_document, "evidence_replayer",
        "based_ring_canonicalization_e3")

    context_registry, _raw = CONTEXT_COMPONENTS.load_registry(
        expected_semantic_sha256=CONTEXT_COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    resolver = CONTEXT_COMPONENTS.resolve_component(
        "subject_and_parent_validator", scope=SUBJECT.F_SCOPE,
        registry=context_registry)
    assert resolver is SUBJECT.resolve_subject
    f_component = CONTEXT_COMPONENTS.component_binding(
        "subject_and_parent_validator", scope=SUBJECT.F_SCOPE,
        registry=context_registry)
    r_component = CONTEXT_COMPONENTS.component_binding(
        "subject_and_parent_validator", scope=SUBJECT.R_SCOPE,
        registry=context_registry)

    logical = _logical_n()
    old_n_validity = N.build_validity_proposition(logical)
    assert old_n_validity["payload"]["outcome"] == "PROVED_VALID"
    f_blob = F_FIXTURES._compact_blob(
        logical,
        F_FIXTURES._pointed_entries(
            2, lambda _a, _b, _c: F_FIXTURES._rat(-1)))
    f_logical = F.decode_f_blob(
        CI.canonical_bytes(f_blob))["logical_presentation"]
    f_proposition = F.build_validity_proposition(
        f_logical, old_n_validity)
    assert f_proposition["payload"]["outcome"] == "PROVED_VALID"
    positive_i = {
        "coeffs": [1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2,
    }
    r_blob = R_FIXTURES._compact_blob(
        f_logical,
        R_FIXTURES._pointed_r_entries(
            2, lambda _a, _b: positive_i))
    r_logical = R.decode_r_blob(
        CI.canonical_bytes(r_blob))["logical_presentation"]
    r_proposition = R.build_validity_proposition(
        r_logical, f_proposition)
    assert r_proposition["payload"]["outcome"] == "PROVED_VALID"

    with tempfile.TemporaryDirectory() as directory:
        certificate, _generation = LRAT.build_certificate_bundle(
            ["g0", "g1"], "g0", _z2_rows(), directory,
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
        n_validity = BASED_RING.build_n_validity_proposition(logical)
        canonical = BASED_RING.build_canonical_proposition(
            logical, parsed, e3, package_manifest,
            evidence_replayer_component_binding=e3_binding)
        n_resolution = BASED_RING.resolve_based_ring_subject(
            n_validity, canonical, parsed=parsed, e3_result=e3,
            manifest=package_manifest,
            evidence_replayer_component_binding=e3_binding)
        context = BASED_RING.build_equivalence_context(
            canonical, parsed, e3, package_manifest,
            evidence_replayer_component_binding=e3_binding)
        subject_record = SUPPORT.build_subject_resolution_record(
            runtime_identity, logical, n_validity, canonical, n_resolution,
            parsed=parsed, e3_result=e3, manifest=package_manifest)
        relation_record = SUPPORT.build_artifact_relation_record(
            runtime_identity, subject_record, context,
            logical_identity=logical, n_validity=n_validity,
            canonical_proposition=canonical,
            subject_resolution=n_resolution, parsed=parsed,
            e3_result=e3, manifest=package_manifest)
        package_identity = package_manifest["package_identity"]
        execution = ADMISSION.AdmissionExecutionContext(
            {package_identity["id"]: directory}, julia, julia_project,
            reference)
        _subject_assurance, subject_receipt = (
            ADMISSION.mint_assured_admission(
                subject_record, execution=execution))
        _relation_assurance, relation_receipt = (
            ADMISSION.mint_assured_admission(
                relation_record, execution=execution))
        admission_manifest = ADMISSION.mint_admission_manifest(
            [relation_receipt, subject_receipt], execution=execution)
        ADMISSION.validate_admission_manifest(
            admission_manifest, execution=execution)

        common = {
            "context_relation_record": relation_record,
            "subject_record": subject_record,
            "equivalence_context": context,
            "context_relation_admission_receipt": relation_receipt,
            "context_admission_manifest": admission_manifest,
            "logical_identity": logical,
        }
        f_result = resolver(
            f_proposition, scope=SUBJECT.F_SCOPE,
            component_binding=f_component, **common)
        r_result = resolver(
            r_proposition, scope=SUBJECT.R_SCOPE,
            component_binding=r_component,
            fusion_context_result=f_result,
            fusion_component_binding=f_component,
            **common)
        f_subject = f_result["payload"]["semantic_subject"][
            "canonical_identity"]
        r_subject = r_result["payload"]["semantic_subject"][
            "canonical_identity"]
        assert f_result["payload"]["context_consumed"] is True
        assert r_result["payload"][
            "complete_automorphism_action_consumed"] is True
        assert f_result["payload"][
            "solution_family_exhaustion_computed"] is False
        assert r_result["payload"][
            "global_braiding_enumeration_computed"] is False

        exhaustive_f = F_EXHAUSTIVE.resolve_scalar_subject(
            f_proposition)["semantic_subject"]
        exhaustive_r = R_EXHAUSTIVE.resolve_scalar_subject(
            r_proposition)["semantic_subject"]
        assert _same(f_subject, exhaustive_f)
        assert _same(r_subject, exhaustive_r)

        rejects(
            lambda: resolver(
                f_proposition, scope=SUBJECT.F_SCOPE,
                component_binding=f_component,
                context_relation_admission_receipt=subject_receipt,
                **{key: value for key, value in common.items()
                   if key != "context_relation_admission_receipt"}),
            "subject receipt substituted for context receipt")
        rejects(
            lambda: resolver(
                f_proposition, scope=SUBJECT.F_SCOPE,
                component_binding=f_component,
                context_admission_manifest=_remint_document(
                    admission_manifest, "manifest_id",
                    lambda body: body["admission_receipts"].pop()),
                **{key: value for key, value in common.items()
                   if key != "context_admission_manifest"}),
            "incomplete admission closure")
        changed_context = _remint_identity(
            context,
            lambda body: body[
                "canonical_label_image_permutations"].pop())
        rejects(
            lambda: resolver(
                f_proposition, scope=SUBJECT.F_SCOPE,
                component_binding=f_component,
                equivalence_context=changed_context,
                **{key: value for key, value in common.items()
                   if key != "equivalence_context"}),
            "context relation replaced by an incomplete Aut(N) context")
        changed_f_result = _remint_identity(
            f_result,
            lambda body: body.__setitem__(
                "solution_family_exhaustion_computed", True))
        rejects(
            lambda: resolver(
                r_proposition, scope=SUBJECT.R_SCOPE,
                component_binding=r_component,
                fusion_context_result=changed_f_result,
                fusion_component_binding=f_component,
                **common),
            "F result widened to global exhaustion")
        rejects(
            lambda: resolver(
                f_proposition, scope=SUBJECT.F_SCOPE,
                component_binding=r_component, **common),
            "R component substituted into F scope")

        old_julia = os.environ.get("JULIA_BIN")
        try:
            os.environ["JULIA_BIN"] = ""
            unresolved(
                lambda: SUBJECT._run_kernel("F", f_logical, context),
                "missing Julia runtime")
        finally:
            if old_julia is None:
                os.environ.pop("JULIA_BIN", None)
            else:
                os.environ["JULIA_BIN"] = old_julia

        path = os.fsencode(directory)
        for identity in (f_result, r_result):
            assert path not in CI.canonical_bytes(identity)

    print(
        "atlas_fr_context_subject_test: native A1 level-1 admitted-context "
        "F/R identities equal the unchanged exhaustive oracle, exact receipt/"
        "manifest/context/component joins, no-global boundary, typed "
        "operational non-verdict, and no path leak passed")


if __name__ == "__main__":
    main()
