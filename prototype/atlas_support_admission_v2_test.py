"""Native A1 level-1 F/R support-v2 and mixed-admission vertical."""

import copy
import os
import tempfile

import jsonschema

import atlas_claim_bundle as BUNDLE
import atlas_fr_context_subject as CONTEXT
import atlas_fr_context_subject_test as FIX
import atlas_record_engine as RECORD_ENGINE
import atlas_runtime_contract_v1 as RUNTIME
import atlas_successor_admission_v1 as ADMISSION_V1
import atlas_successor_admission_v2 as ADMISSION_V2
import atlas_successor_admission_v3 as ADMISSION_V3
import atlas_successor_assembly_v1 as ASSEMBLY
import atlas_successor_claim_v1 as CLAIMS
import atlas_successor_state_v1 as STATE
import atlas_validation_session as VALIDATION_SESSION
import atlas_support_record_v1 as SUPPORT_V1
import atlas_support_record_v2 as SUPPORT_V2
import atlas_validator_component_effective_v13 as COMPONENTS
import canonical_identity as CI


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid support/admission-v2 behavior: " + label)


def _same(left, right):
    return (
        left["id"] == right["id"] and
        CI.compare_identity_for_write(left, right))


def _counted_mixed_manifest(action):
    """Count native E3 calls without replacing any scientific replay."""
    original = ADMISSION_V1.COMPONENTS.resolve_component
    calls = {"e3": 0}

    def resolve(role, *args, **kwargs):
        component = original(role, *args, **kwargs)
        if (
                role == "evidence_replayer" and
                kwargs.get("scope") ==
                    "based_ring_canonicalization_e3"):
            def counted(*component_args, **component_kwargs):
                calls["e3"] += 1
                return component(*component_args, **component_kwargs)
            return counted
        return component

    ADMISSION_V1.COMPONENTS.resolve_component = resolve
    try:
        result = action()
    finally:
        ADMISSION_V1.COMPONENTS.resolve_component = original
    if calls["e3"] != 1:
        raise AssertionError(
            "one exact mixed v1/v2 admission transaction did not reuse its "
            "single fully bound E3 replay")
    return result


def _contains_string_fragment(value, fragment):
    """Search each distinct exact-JSON string in an in-memory DAG once."""
    if not isinstance(fragment, str) or not fragment:
        raise ValueError("string-fragment search requires nonempty text")
    pending = [value]
    visited = set()
    while pending:
        item = pending.pop()
        if isinstance(item, str):
            if fragment in item:
                return True
            continue
        if not isinstance(item, (dict, list, tuple)):
            continue
        address = id(item)
        if address in visited:
            continue
        visited.add(address)
        if isinstance(item, dict):
            pending.extend(item.keys())
            pending.extend(item.values())
        else:
            pending.extend(item)
    return False


def _component(runtime_document, role, scope):
    matches = [
        row["component"]
        for row in runtime_document["required_component_scopes"]
        if row["role"] == role and row["scope"] == scope]
    if len(matches) != 1:
        raise AssertionError("runtime component scope is not unique")
    return matches[0]


def _remint_document(document, change):
    old = document["canonical_identity"]
    payload = copy.deepcopy(old["payload"])
    change(payload)
    identity = CI.mint_identity(old["domain"], old["namespace"], payload)
    return {
        "schema": document["schema"],
        "support_record_id": identity["id"],
        "canonical_identity": identity,
    }


def _remint_identity_document(document, address_field, change):
    old = document["canonical_identity"]
    payload = copy.deepcopy(old["payload"])
    change(payload)
    identity = RECORD_ENGINE.mint_identity_streaming(
        old["domain"], old["namespace"], payload)
    return {
        "schema": document["schema"],
        address_field: identity["id"],
        "canonical_identity": identity,
    }


def main():
    cadical = os.environ.get(
        "AUTOTQFT_CADICAL_LRAT_PRODUCER_BIN", "").strip()
    reference = os.environ.get(
        "AUTOTQFT_LRAT_REFERENCE_CHECKER_BIN", "").strip()
    julia = os.environ.get("JULIA_BIN", "").strip()
    julia_project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not all((cadical, reference, julia, julia_project)):
        print(
            "atlas_support_admission_v2_test: schemas and no-authority "
            "boundary available; native A1 level-1 runtime UNAVAILABLE "
            "(no scientific verdict)")
        return

    runtime_document, _raw = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SEMANTIC_SHA256)
    runtime_identity = RUNTIME.runtime_contract_identity(runtime_document)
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
    resolver = COMPONENTS.resolve_component(
        "subject_and_parent_validator", scope=CONTEXT.F_SCOPE,
        registry=component_registry)
    assert resolver is CONTEXT.resolve_subject
    e3_binding = _component(
        runtime_document, "evidence_replayer",
        "based_ring_canonicalization_e3")
    f_component = _component(
        runtime_document, "subject_and_parent_validator", CONTEXT.F_SCOPE)
    r_component = _component(
        runtime_document, "subject_and_parent_validator", CONTEXT.R_SCOPE)

    logical = FIX._logical_n()
    old_n_validity = FIX.N.build_validity_proposition(logical)
    f_blob = FIX.F_FIXTURES._compact_blob(
        logical,
        FIX.F_FIXTURES._pointed_entries(
            2, lambda _a, _b, _c: FIX.F_FIXTURES._rat(-1)))
    f_logical = FIX.F.decode_f_blob(
        CI.canonical_bytes(f_blob))["logical_presentation"]
    f_proposition = FIX.F.build_validity_proposition(
        f_logical, old_n_validity)
    positive_i = {
        "coeffs": [1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2,
    }
    r_blob = FIX.R_FIXTURES._compact_blob(
        f_logical,
        FIX.R_FIXTURES._pointed_r_entries(
            2, lambda _a, _b: positive_i))
    r_logical = FIX.R.decode_r_blob(
        CI.canonical_bytes(r_blob))["logical_presentation"]
    r_proposition = FIX.R.build_validity_proposition(
        r_logical, f_proposition)

    with tempfile.TemporaryDirectory() as directory:
        certificate, _generation = FIX.LRAT.build_certificate_bundle(
            ["g0", "g1"], "g0", FIX._z2_rows(), directory,
            cadical_bin=cadical)
        with open(os.path.join(directory, "certificate.json"), "xb") as handle:
            handle.write(CI.canonical_bytes(certificate))
        package_manifest = FIX.PACKAGE.build_manifest(directory)
        location = locator(package_manifest, directory)
        parsed = parser(location, package_manifest, directory)
        e3 = replayer(
            parsed, package_manifest, directory,
            evidence_replayer_component_binding=e3_binding,
            julia_bin=julia, julia_project=julia_project,
            reference_checker=reference)
        n_validity = FIX.BASED_RING.build_n_validity_proposition(logical)
        canonical = FIX.BASED_RING.build_canonical_proposition(
            logical, parsed, e3, package_manifest,
            evidence_replayer_component_binding=e3_binding)
        n_resolution = FIX.BASED_RING.resolve_based_ring_subject(
            n_validity, canonical, parsed=parsed, e3_result=e3,
            manifest=package_manifest,
            evidence_replayer_component_binding=e3_binding)
        context = FIX.BASED_RING.build_equivalence_context(
            canonical, parsed, e3, package_manifest,
            evidence_replayer_component_binding=e3_binding)
        subject_record = SUPPORT_V1.build_subject_resolution_record(
            runtime_identity, logical, n_validity, canonical, n_resolution,
            parsed=parsed, e3_result=e3, manifest=package_manifest)
        relation_record = SUPPORT_V1.build_artifact_relation_record(
            runtime_identity, subject_record, context,
            logical_identity=logical, n_validity=n_validity,
            canonical_proposition=canonical,
            subject_resolution=n_resolution, parsed=parsed,
            e3_result=e3, manifest=package_manifest)
        package_identity = package_manifest["package_identity"]
        execution = ADMISSION_V1.AdmissionExecutionContext(
            {package_identity["id"]: directory}, julia, julia_project,
            reference)
        _subject_assurance, subject_receipt = (
            ADMISSION_V1.mint_assured_admission(
                subject_record, execution=execution))
        _relation_assurance, relation_receipt = (
            ADMISSION_V1.mint_assured_admission(
                relation_record, execution=execution))
        context_manifest = ADMISSION_V1.mint_admission_manifest(
            [relation_receipt, subject_receipt], execution=execution)

        common = {
            "context_relation_record": relation_record,
            "subject_record": subject_record,
            "equivalence_context": context,
            "context_relation_admission_receipt": relation_receipt,
            "context_admission_manifest": context_manifest,
            "logical_identity": logical,
            "julia_bin": julia,
            "julia_project": julia_project,
        }
        f_result = resolver(
            f_proposition, scope=CONTEXT.F_SCOPE,
            component_binding=f_component, **common)
        r_result = resolver(
            r_proposition, scope=CONTEXT.R_SCOPE,
            component_binding=r_component,
            fusion_context_result=f_result,
            fusion_component_binding=f_component, **common)

        f_record = SUPPORT_V2.build_f_subject_resolution_record(
            runtime_identity, f_proposition, f_result,
            subject_record=subject_record,
            context_relation_record=relation_record,
            equivalence_context=context,
            context_relation_admission_receipt=relation_receipt,
            context_admission_manifest=context_manifest,
            logical_identity=logical,
            julia_bin=julia, julia_project=julia_project)
        r_record = SUPPORT_V2.build_r_subject_resolution_record(
            runtime_identity, r_proposition, r_result,
            fusion_subject_record=f_record,
            subject_record=subject_record,
            context_relation_record=relation_record,
            equivalence_context=context,
            context_relation_admission_receipt=relation_receipt,
            context_admission_manifest=context_manifest,
            logical_identity=logical,
            julia_bin=julia, julia_project=julia_project)

        f_body = f_record["canonical_identity"]["payload"]
        r_body = r_record["canonical_identity"]["payload"]
        assert _same(
            f_body["subject"]["canonical_identity"],
            f_result["payload"]["semantic_subject"]["canonical_identity"])
        assert _same(
            r_body["subject"]["canonical_identity"],
            r_result["payload"]["semantic_subject"]["canonical_identity"])
        assert {row["id"] for row in f_body["support_dependencies"]} == {
            subject_record["support_record_id"],
            relation_record["support_record_id"],
        }
        assert {row["id"] for row in r_body["support_dependencies"]} == {
            f_record["support_record_id"],
            relation_record["support_record_id"],
        }
        for body in (f_body, r_body):
            assert "evidence_package" not in body
            assert "evidence_replay_results" not in body
            assert body["solution_family_exhaustion_computed"] is False
            assert body["global_braiding_enumeration_computed"] is False

        rejects(
            lambda: jsonschema.validate(
                _remint_document(
                    f_record,
                    lambda body: body.__setitem__(
                        "solution_family_exhaustion_computed", True)),
                SUPPORT_V2._load_schema()),
            "F support widened to solution-family exhaustion")
        rejects(
            lambda: jsonschema.validate(
                _remint_document(
                    r_record,
                    lambda body: body["support_dependencies"].pop()),
                SUPPORT_V2._load_schema()),
            "R support lost a direct dependency")
        rejects(
            lambda: SUPPORT_V2.build_r_subject_resolution_record(
                runtime_identity, r_proposition, r_result,
                fusion_subject_record=subject_record,
                subject_record=subject_record,
                context_relation_record=relation_record,
                equivalence_context=context,
                context_relation_admission_receipt=relation_receipt,
                context_admission_manifest=context_manifest,
                logical_identity=logical,
                julia_bin=julia, julia_project=julia_project),
            "based-ring support substituted for F support")

        f_assurance, f_receipt = ADMISSION_V2.mint_assured_admission(
            f_record, execution=execution)
        r_assurance, r_receipt = ADMISSION_V2.mint_assured_admission(
            r_record, execution=execution)

        changed_f_receipt = _remint_identity_document(
            f_receipt, "receipt_id",
            lambda body: body["support_dependencies"].reverse())
        original_v2_assurance_validator = (
            ADMISSION_V2._validate_assurance_bundle)
        changed_v2_receipt_replays = {"count": 0}

        def forbidden_changed_v2_receipt_replay(*_args, **_kwargs):
            changed_v2_receipt_replays["count"] += 1
            raise RuntimeError("changed v2 receipt reached assurance replay")

        ADMISSION_V2._validate_assurance_bundle = (
            forbidden_changed_v2_receipt_replay)
        try:
            rejects(
                lambda: ADMISSION_V2.validate_admission_receipt(
                    changed_f_receipt, execution=execution),
                "changed deterministic v2 receipt reached assurance replay")
        finally:
            ADMISSION_V2._validate_assurance_bundle = (
                original_v2_assurance_validator)
        assert changed_v2_receipt_replays["count"] == 0

        for assurance in (f_assurance, r_assurance):
            body = assurance["canonical_identity"]["payload"]
            assert body["fresh_replay"][
                "context_admission_freshly_replayed"] is True
            assert body["fresh_replay"]["target_support_replayed"] is True
            assert "checker_results" not in body
            assert "evidence_package" not in body

        mixed_manifest = _counted_mixed_manifest(
            lambda: ADMISSION_V2.mint_admission_manifest(
                [
                    subject_receipt, relation_receipt,
                    f_receipt, r_receipt,
                ],
                execution=execution))
        _counted_mixed_manifest(
            lambda: ADMISSION_V2.validate_admission_manifest(
                mixed_manifest, execution=execution))
        manifest_body = mixed_manifest["canonical_identity"]["payload"]
        assert manifest_body["record_count"] == 4
        assert len(manifest_body["dependency_edge_index"]) == 5
        assert manifest_body["released_admission_established"] is False
        assert manifest_body["product_authority"] is False

        physical_bundle = BUNDLE.pack_documents([mixed_manifest])
        unpacked, physical_items = (
            BUNDLE.validated_physical_documents(physical_bundle))
        assert len(unpacked) == 1
        unpacked_identity = unpacked[0]["canonical_identity"]
        assert RECORD_ENGINE.compare_identity_for_write_streaming(
            unpacked_identity, mixed_manifest["canonical_identity"])
        indexed_schemas = {row["schema"] for row in physical_items}
        assert {
            SUPPORT_V1.SUBJECT_DOCUMENT_SCHEMA,
            SUPPORT_V1.RELATION_DOCUMENT_SCHEMA,
            SUPPORT_V2.DOCUMENT_SCHEMA,
            ADMISSION_V1.ASSURANCE_DOCUMENT_SCHEMA,
            ADMISSION_V2.ASSURANCE_DOCUMENT_SCHEMA,
            ADMISSION_V1.RECEIPT_DOCUMENT_SCHEMA,
            ADMISSION_V1.MANIFEST_DOCUMENT_SCHEMA,
        } <= indexed_schemas

        validation_session = VALIDATION_SESSION.ValidationSession(
            execution=execution)

        def build_claim_chain():
            n_claim = CLAIMS.build_n_claim(
                runtime_identity, subject_record)
            n_dependencies = validation_session.mint_admission_manifest(
                [subject_receipt])
            n_assurance, n_receipt = (
                validation_session.mint_claim_admission(
                    n_claim, n_dependencies))

            f_claim = CLAIMS.build_f_claim(
                runtime_identity, f_record, n_claim)
            f_dependencies = validation_session.mint_admission_manifest(
                [
                    subject_receipt, relation_receipt, f_receipt,
                    n_receipt,
                ])
            f_claim_assurance, f_claim_receipt = (
                validation_session.mint_claim_admission(
                    f_claim, f_dependencies))

            r_claim = CLAIMS.build_r_claim(
                runtime_identity, r_record, f_claim)
            r_dependencies = validation_session.mint_admission_manifest(
                [
                    subject_receipt, relation_receipt, f_receipt, r_receipt,
                    n_receipt, f_claim_receipt,
                ])
            r_claim_assurance, r_claim_receipt = (
                validation_session.mint_claim_admission(
                    r_claim, r_dependencies))

            full_manifest = validation_session.mint_admission_manifest(
                [
                    subject_receipt, relation_receipt, f_receipt, r_receipt,
                    n_receipt, f_claim_receipt, r_claim_receipt,
                ])
            validation_session.validate_admission_manifest(full_manifest)
            return {
                "claims": (n_claim, f_claim, r_claim),
                "assurances": (
                    n_assurance, f_claim_assurance, r_claim_assurance),
                "receipts": (
                    n_receipt, f_claim_receipt, r_claim_receipt),
                "dependency_manifests": (
                    n_dependencies, f_dependencies, r_dependencies),
                "full_manifest": full_manifest,
            }

        claim_chain = _counted_mixed_manifest(build_claim_chain)
        validation_session.validate_admission_manifest(
            claim_chain["full_manifest"])

        n_claim, f_claim, r_claim = claim_chain["claims"]

        changed_claim_receipt = _remint_identity_document(
            claim_chain["receipts"][1], "receipt_id",
            lambda body: body["record_dependencies"].reverse())
        original_v3_assurance_validator = ADMISSION_V3._validate_assurance
        changed_v3_receipt_replays = {"count": 0}

        def forbidden_changed_v3_receipt_replay(*_args, **_kwargs):
            changed_v3_receipt_replays["count"] += 1
            raise RuntimeError("changed v3 receipt reached assurance replay")

        ADMISSION_V3._validate_assurance = forbidden_changed_v3_receipt_replay
        try:
            rejects(
                lambda: ADMISSION_V3.validate_admission_receipt(
                    changed_claim_receipt, execution=execution),
                "changed deterministic v3 receipt reached assurance replay")
        finally:
            ADMISSION_V3._validate_assurance = original_v3_assurance_validator
        assert changed_v3_receipt_replays["count"] == 0

        assert [
            row["canonical_identity"]["payload"]["claim_level"]
            for row in claim_chain["claims"]] == ["N", "F", "R"]
        assert f_claim["canonical_identity"]["payload"]["assertion"][
            "required_claims"][0]["claim"]["id"] == n_claim["claim_id"]
        assert r_claim["canonical_identity"]["payload"]["assertion"][
            "required_claims"][0]["claim"]["id"] == f_claim["claim_id"]
        for claim in claim_chain["claims"]:
            scope = claim["canonical_identity"]["payload"]["assertion"][
                "claim_scope"]
            assert scope["solution_family_exhaustion_computed"] is False
            assert scope["global_braiding_enumeration_computed"] is False
            assert scope["category_census_completeness_computed"] is False
        for assurance in claim_chain["assurances"]:
            replay = assurance["canonical_identity"]["payload"][
                "fresh_replay"]
            assert replay["claim_projection_revalidated"] is True
            assert replay["dependency_manifest_freshly_validated"] is True
            assert replay["dependency_closure_exact"] is True
        for receipt in claim_chain["receipts"]:
            dependency_roles = {
                row["role"] for row in receipt["canonical_identity"][
                    "payload"]["record_dependencies"]}
            assert dependency_roles <= {
                "support_dependency", "required_claim"}
            assert "support_dependency" in dependency_roles

        claim_manifest_body = claim_chain["full_manifest"][
            "canonical_identity"]["payload"]
        assert claim_manifest_body["record_count"] == 7
        assert claim_manifest_body["record_kind_counts"] == [
            {"record_kind": "scientific_artifact_relation_record", "count": 1},
            {"record_kind": "scientific_claim_record", "count": 3},
            {"record_kind": "scientific_subject_resolution_record", "count": 3},
        ]
        assert len(claim_manifest_body["dependency_edge_index"]) == 15
        assert {row["role"] for row in claim_manifest_body[
            "dependency_edge_index"]} == {
                "support_dependency", "required_claim"}
        assert claim_manifest_body["released_admission_established"] is False
        assert claim_manifest_body["product_authority"] is False

        claim_physical_bundle = BUNDLE.pack_documents([
            claim_chain["full_manifest"]])
        claim_unpacked, claim_physical_items = (
            BUNDLE.validated_physical_documents(claim_physical_bundle))
        assert len(claim_unpacked) == 1
        assert RECORD_ENGINE.compare_identity_for_write_streaming(
            claim_unpacked[0]["canonical_identity"],
            claim_chain["full_manifest"]["canonical_identity"])
        claim_indexed_schemas = {
            row["schema"] for row in claim_physical_items}
        assert {
            CLAIMS.DOCUMENT_SCHEMA,
            ADMISSION_V3.ASSURANCE_DOCUMENT_SCHEMA,
            ADMISSION_V3.RECEIPT_DOCUMENT_SCHEMA,
            ADMISSION_V3.MANIFEST_DOCUMENT_SCHEMA,
        } <= claim_indexed_schemas

        def reject_unrelated_n_dependency():
            transaction = ADMISSION_V3._ReplayTransaction()
            extra_n_dependencies = ADMISSION_V3._mint_admission_manifest(
                [subject_receipt, relation_receipt], execution, transaction)
            rejects(
                lambda: ADMISSION_V3._mint_assured_admission(
                    n_claim, extra_n_dependencies, execution, transaction),
                "N claim assurance accepted an unrelated admitted dependency")

        _counted_mixed_manifest(reject_unrelated_n_dependency)

        state_fold = validation_session.mint_state_fold(
            claim_chain["full_manifest"])
        validation_session.validate_state_fold(
            state_fold, claim_chain["full_manifest"])
        state_body = state_fold["canonical_identity"]["payload"]
        assert state_body["record_count"] == 7
        assert state_body["record_kind_counts"] == (
            claim_manifest_body["record_kind_counts"])
        assert state_body["validity_events"] == []
        assert state_body["lifecycle_events"] == []
        assert state_body["event_semantics_complete"] is False
        assert state_body["current_view_authority"] is False
        assert state_body["writer_authority"] is False
        assert state_body["product_authority"] is False
        assert all(
            row["direct_validity"] == "VALID" and
            row["effective_validity"] == "VALID" and
            row["lifecycle"] == "ACTIVE" and
            row["record_is_product_row"] is False
            for row in state_body["state_rows"])
        rejects(
            lambda: validation_session.validate_state_fold(
                _remint_identity_document(
                    state_fold, "state_fold_id",
                    lambda body: body["validity_events"].append({
                        "unregistered": True})),
                claim_chain["full_manifest"]),
            "baseline state accepted an unregistered validity event")
        rejects(
            lambda: validation_session.validate_state_fold(
                state_fold, claim_chain["full_manifest"],
                require_released=True),
            "candidate state acquired released authority")

        assembly = validation_session.mint_assembly(
            state_fold, claim_chain["full_manifest"])
        validation_session.validate_assembly(
            assembly, state_fold, claim_chain["full_manifest"])
        assembly_body = assembly["canonical_identity"]["payload"]
        assert assembly_body["record_count"] == 7
        assert assembly_body["support_record_count"] == 4
        assert assembly_body["claim_record_count"] == 3
        assert assembly_body["conflict_count"] == 0
        assert assembly_body["conflict_status"] == "CONFLICT_FREE"
        assert assembly_body["complete_support_closure"] is True
        assert assembly_body["physical_manifest_roundtrip_complete"] is True
        assert assembly_body["event_semantics_complete"] is False
        assert assembly_body["current_view_authority"] is False
        assert assembly_body["single_guarded_writer_invoked"] is False
        assert assembly_body["writer_authority"] is False
        assert assembly_body["product_authority"] is False
        rejects(
            lambda: validation_session.validate_assembly(
                _remint_identity_document(
                    assembly, "assembly_id",
                    lambda body: body.__setitem__(
                        "writer_authority", True)),
                state_fold, claim_chain["full_manifest"],
            ),
            "baseline assembly self-granted writer authority")
        rejects(
            lambda: validation_session.validate_assembly(
                assembly, state_fold, claim_chain["full_manifest"],
                require_released=True),
            "candidate assembly acquired released authority")

        incomplete = [
            row for row in manifest_body["admission_receipts"]
            if row["canonical_identity"]["payload"]["record"]["id"] !=
                relation_record["support_record_id"]]
        rejects(
            lambda: ADMISSION_V2._manifest_document(incomplete),
            "mixed manifest omitted a transitive relation dependency")

        path = os.fspath(directory)
        # The two validated physical roots are lossless complete-envelope
        # closures: the mixed support bundle covers the standalone four-record
        # manifest, while the final assembly contains the seven-record claim
        # manifest, every nested assurance/receipt/dependency manifest, its
        # baseline state, and its own canonical physical bundle.  Scanning
        # these closures once avoids repeatedly expanding the same logical
        # envelope tree without weakening path-leak coverage.
        for document in (physical_bundle, assembly):
            assert not _contains_string_fragment(document, path)

    print(
        "atlas_support_admission_v2_test: native A1 level-1 F/R support, "
        "fresh direct assurance, exact mixed v1/v2 dependency closure, "
        "one-transaction fully bound E3 reuse, no-transitive-E3 duplication, "
        "successor N/F/R claim chain with typed exact dependency admission, "
        "baseline all-record state and conflict-preserving common assembly, "
        "canonical complete-envelope DAG roundtrip, no-global/no-authority "
        "controls, and complete-closure no-path-leak audit passed")


if __name__ == "__main__":
    main()
