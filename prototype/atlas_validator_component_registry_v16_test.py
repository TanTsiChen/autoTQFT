"""Adversarial controls for the compact successor profile component."""

import copy

import jsonschema

import atlas_validator_component_registry_v16 as REGISTRY
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_cr1_successor_compact as COMPACT


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid compact successor component: " + label)


def _semantic_subject_control(compiled):
    fusion_tensor = [["1", "1", "1", 1]]
    signature = "{}"
    based_ring = K2.mint_based_ring_identity(
        ["1"], "1", fusion_tensor)
    spine = K2.mint_spine_identity(
        "F", ["1"], "1", fusion_tensor,
        canonical_f_orbit_signature=signature)
    based_ring_raw = CI.canonical_bytes(based_ring)
    based_ring_reference = CONTRACT.artifact_reference(
        based_ring["id"], COMPACT.BASED_RING_IDENTITY_SCHEMA,
        based_ring_raw)
    body = {
        "activation": "release-candidate",
        "authority":
            "compact_exact_semantic_subject_no_claim_no_admission",
        "compatibility_scope": COMPACT.CONTEXT_COMPATIBILITY_SCOPE,
        "level": "F",
        "original_identity_id": spine["id"],
        "based_ring_identity": based_ring_reference,
        "canonical_f_orbit_signature": signature,
        "canonical_joint_fr_orbit_signature": None,
        "category_identity_authority": False,
        "scientific_authority": False,
        "admission_authority": False,
        "current_view_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": COMPACT.SEMANTIC_SUBJECT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "semantic_subject_id": COMPACT._document_id(
            COMPACT._SEMANTIC_PREFIX, COMPACT._SEMANTIC_TAG, body),
        "body": body,
    }
    document_raw = CI.canonical_bytes(document)
    document_reference = CONTRACT.artifact_reference(
        document["semantic_subject_id"], COMPACT.SEMANTIC_SUBJECT_SCHEMA,
        document_raw)
    resolved, _assignments = CLOSURE.build_and_resolve_closure(
        [document_reference],
        [(based_ring_reference, based_ring_raw),
         (document_reference, document_raw)],
        compiled)
    COMPACT.validate_semantic_subject(document)
    assert COMPACT.semantic_subject_document(spine) == document
    assert document["semantic_subject_id"] != spine["id"]
    assert COMPACT.validate_resolved_semantic_subject(
        document, resolved) == spine

    semantic_alias_reference = copy.deepcopy(document_reference)
    semantic_alias_reference["artifact_id"] = (
        "atlas-compact-semantic-subject-alias")
    semantic_alias_resolved, _assignments = (
        CLOSURE.build_and_resolve_closure(
            [semantic_alias_reference],
            [(based_ring_reference, based_ring_raw),
             (semantic_alias_reference, document_raw)],
            compiled))
    rejects(lambda: COMPACT.validate_resolved_semantic_subject(
        document, semantic_alias_resolved),
        "semantic subject stored under an outer alias")

    based_ring_alias_reference = CONTRACT.artifact_reference(
        "based-ring-semantic-alias", COMPACT.BASED_RING_IDENTITY_SCHEMA,
        based_ring_raw)
    aliased = copy.deepcopy(document)
    aliased["body"]["based_ring_identity"] = based_ring_alias_reference
    aliased["semantic_subject_id"] = COMPACT._document_id(
        COMPACT._SEMANTIC_PREFIX, COMPACT._SEMANTIC_TAG, aliased["body"])
    aliased_raw = CI.canonical_bytes(aliased)
    aliased_document_reference = CONTRACT.artifact_reference(
        aliased["semantic_subject_id"], COMPACT.SEMANTIC_SUBJECT_SCHEMA,
        aliased_raw)
    aliased_resolved, _assignments = CLOSURE.build_and_resolve_closure(
        [aliased_document_reference],
        [(based_ring_alias_reference, based_ring_raw),
         (aliased_document_reference, aliased_raw)],
        compiled)
    rejects(lambda: COMPACT.validate_resolved_semantic_subject(
        aliased, aliased_resolved), "aliased based-ring semantic identity")

    changed = copy.deepcopy(document)
    changed["body"]["canonical_f_orbit_signature"] = "[]"
    rejects(lambda: COMPACT.validate_semantic_subject(changed),
            "semantic artifact body not bound by its compact address")
    changed["semantic_subject_id"] = COMPACT._document_id(
        COMPACT._SEMANTIC_PREFIX, COMPACT._SEMANTIC_TAG, changed["body"])
    COMPACT.validate_semantic_subject(changed)
    rejects(lambda: COMPACT.validate_resolved_semantic_subject(
        changed, resolved), "semantic subject absent at its own address")
    changed_raw = CI.canonical_bytes(changed)
    changed_reference = CONTRACT.artifact_reference(
        changed["semantic_subject_id"], COMPACT.SEMANTIC_SUBJECT_SCHEMA,
        changed_raw)
    changed_resolved, _assignments = (
        CLOSURE.build_and_resolve_closure(
            [changed_reference],
            [(based_ring_reference, based_ring_raw),
             (changed_reference, changed_raw)],
            compiled))
    rejects(lambda: COMPACT.validate_resolved_semantic_subject(
        changed, changed_resolved), "forged original SP2 identity")


def main():
    document, raw = REGISTRY.load_registry(
        expected_semantic_sha256=REGISTRY.REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(document)
    assert document["product_authority"] is False
    row = document["supplemental_components"][0]
    assert row["role"] == REGISTRY.ROLE
    assert row["supported_scopes"] == [REGISTRY.SCOPE]
    assert (
        "prototype/schemas/"
        "cr1_successor_compact_artifacts_v1_candidate.schema.json" in
        row["dependency_paths"])
    assert "prototype/solver_verifier_cr1_successor_resolved.py" in (
        row["dependency_paths"])
    assert "prototype/solver_verifier_cr1_successor_records.py" in (
        row["dependency_paths"])
    assert (
        "prototype/solver_verifier_cr1_successor_claim_compat.py" in
        row["dependency_paths"])
    assert (
        "prototype/schemas/atlas_successor_claim_v1_candidate.schema.json" in
        row["dependency_paths"])
    assert (
        "prototype/schemas/atlas_support_records_v1_candidate.schema.json" in
        row["dependency_paths"])
    assert "prototype/atlas_successor_claim_v1.py" not in (
        row["dependency_paths"])
    assert {
        "combined_receipt_and_successor_runtime_contract",
        "receipt_backed_claim_v2_implementation",
        "receipt_backed_support_v3_implementation",
        "resolved_compact_f_to_r_closure_sp2_and_xr2_identity_joins",
        "resolved_compatibility_claim_key_and_n_parent_join",
    }.isdisjoint(document["release_blockers"])
    assert {
        "human_immutable_rule_release_review",
        "independent_receipt_backed_c6_mathematical_executor",
        "native_compact_atlas_n_context_profiles",
        "released_receipt_backed_claim_assurance_and_admission",
    }.issubset(document["release_blockers"])
    compiler = REGISTRY.resolve_component(
        REGISTRY.ROLE, scope=REGISTRY.SCOPE, registry=document)
    assert compiler is COMPACT.compile_successor_profile_registry_candidate
    compiled = compiler()
    assert compiled.document["registry_id"] == (
        COMPACT.COMBINED_PROFILE_REGISTRY_ID)
    schemas = tuple(
        row["artifact_schema"]
        for row in compiled.document["body"]["profiles"])
    assert len(schemas) == COMPACT.COMBINED_PROFILE_COUNT
    assert set(CR1.FIXED_SCALAR_A1_PROFILE_SCHEMAS).issubset(schemas)
    assert set(COMPACT.OVERLAY_PROFILE_SCHEMAS).issubset(schemas)
    _semantic_subject_control(compiled)

    binding = REGISTRY.component_binding(
        REGISTRY.ROLE, scope=REGISTRY.SCOPE, registry=document)
    REGISTRY.validate_component_binding(
        binding, REGISTRY.ROLE, scope=REGISTRY.SCOPE, registry=document)
    assert binding["payload"]["released_authority"] is False
    assert binding["payload"]["product_authority"] is False

    rejects(lambda: REGISTRY.load_registry(require_released=True),
            "released authority")
    changed = copy.deepcopy(document)
    changed["supplemental_components"][0]["supported_scopes"] = [
        "closed_artifact_matrix"]
    rejects(lambda: REGISTRY.validate_registry(changed), "changed scope")
    changed = copy.deepcopy(document)
    changed["release_blockers"].remove(
        "independent_receipt_backed_c6_mathematical_executor")
    rejects(lambda: REGISTRY.validate_registry(changed), "hidden C6 blocker")
    changed = copy.deepcopy(document)
    changed["release_blockers"].remove(
        "native_compact_atlas_n_context_profiles")
    rejects(lambda: REGISTRY.validate_registry(changed),
            "hidden native compact N/context blocker")

    print(
        "atlas_validator_component_registry_v16_test: immutable 30-profile "
        "CR1 base plus exact seven-profile compact successor overlay, fixed "
        "scope/source closure, completed resolved support/claim joins, "
        "explicit native-N/C6/admission blockers, and no released/writer/"
        "product authority passed")


if __name__ == "__main__":
    main()
