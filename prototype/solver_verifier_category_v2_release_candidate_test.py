"""Focused adversarial controls for the ADR-0042 release-basis core."""

import copy
import hashlib

import jsonschema

import atlas_f_primary_artifact as F
import atlas_n_primary_artifact as N
import atlas_r_primary_artifact as R
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import kb_identity_v2 as K2
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_contract as CONTRACT


def rejects(action, label):
    try:
        action()
    except (
            CI.IdentityCollisionError, ValueError, RuntimeError, TypeError,
            jsonschema.ValidationError):
        return
    raise AssertionError("invalid scalar/A1 release basis accepted: " + label)


def raises_identity_collision(action, label):
    try:
        action()
    except CI.IdentityCollisionError:
        return
    except Exception as exc:
        raise AssertionError(
            "release-basis collision raised the wrong exception: " + label) \
            from exc
    raise AssertionError(
        "release-basis equal-address collision was not quarantined: " + label)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _n_logical(label, coefficient=1):
    document = {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": [label],
        "unit_label": label,
        "dual_labels": [label],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": [coefficient],
    }
    return N.decode_n_blob(
        CI.canonical_bytes(document))["logical_presentation"]


def _f_logical(n_logical):
    document = {
        "schema": F.BLOB_SCHEMA,
        "encoding_profile": F.STRICT_UNIT_ENCODING,
        "n_logical_presentation": copy.deepcopy(n_logical),
        "indexing_profile": F.INDEXING_PROFILE,
        "fusion_space_basis_profile": F.FUSION_SPACE_BASIS,
        "source_path_order": F.SOURCE_PATH_ORDER,
        "target_path_order": F.TARGET_PATH_ORDER,
        "associator_direction": F.ASSOCIATOR_DIRECTION,
        "unit_reconstruction": F.UNIT_RECONSTRUCTION,
        "duality_rigidity_convention": F.DUALITY_RIGIDITY,
        "gauge_action": F.GAUGE_ACTION,
        "value_language": F.VALUE_LANGUAGE,
        "coordinate_order": F.COORDINATE_ORDER,
        "omitted_coordinate_semantics": F.STRICT_UNIT_OMISSION,
        "entries": [],
    }
    return F.decode_f_blob(
        CI.canonical_bytes(document))["logical_presentation"]


def _r_logical(f_logical):
    document = {
        "schema": R.BLOB_SCHEMA,
        "encoding_profile": R.STRICT_UNIT_ENCODING,
        "f_logical_presentation": copy.deepcopy(f_logical),
        "indexing_profile": R.INDEXING_PROFILE,
        "fusion_space_basis_profile": R.FUSION_SPACE_BASIS,
        "source_basis_profile": R.SOURCE_BASIS,
        "target_basis_profile": R.TARGET_BASIS,
        "braiding_direction": R.BRAIDING_DIRECTION,
        "unit_reconstruction": R.UNIT_RECONSTRUCTION,
        "gauge_action": R.GAUGE_ACTION,
        "value_language": R.VALUE_LANGUAGE,
        "coordinate_order": R.COORDINATE_ORDER,
        "omitted_coordinate_semantics": R.STRICT_UNIT_OMISSION,
        "entries": [],
    }
    return R.decode_r_blob(
        CI.canonical_bytes(document))["logical_presentation"]


def _logical_reference(identity, schema):
    raw = CI.canonical_bytes(identity)
    return CONTRACT.artifact_reference(identity["id"], schema, raw), raw


def _generic_artifact(name, schema):
    raw = CI.canonical_bytes({"name": name})
    reference = CONTRACT.artifact_reference(
        "release-basis-test-sha256-" + _sha256(
            CI.canonical_bytes([schema, name])),
        schema, raw)
    return reference, raw


def _profile(schema):
    def validator(raw):
        document = CLOSURE.parse_canonical_exact_json(raw)
        if not isinstance(document, dict):
            raise ValueError("release-basis test artifact is not an object")
        return document

    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "release-basis-test-content-address@v1"),
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(),
        validator=validator,
        dependency_extractor=lambda _document: ())


def _build_source(logical_rows):
    role_schemas = set(RELEASE._ROLE_SCHEMAS_COMMON.values())
    schemas = {schema for values in role_schemas for schema in values}
    schemas.add(R.LOGICAL_SCHEMA)
    source_schemas = schemas - {
        CLOSURE.MANIFEST_SCHEMA,
        "exact-runtime-attestation@v3",
        "json-document-source@v1",
        "spec@v3",
    }
    artifacts = {}
    assignments = []
    for key, identity, schema in logical_rows:
        reference, raw = _logical_reference(identity, schema)
        artifacts[key] = reference
        assignments.append((reference, raw))
    for role, values in RELEASE._ROLE_SCHEMAS_COMMON.items():
        schema = values[0]
        if role in {
                "candidate_closure_manifest", "component_registry_root",
                "identity_registry_root", "logical_f_presentation",
                "logical_n_presentation", "portable_environment_attestation",
                "production_spec_v3", "runtime_contract_root"}:
            continue
        reference, raw = _generic_artifact(role, schema)
        artifacts[role] = reference
        assignments.append((reference, raw))
    registry = CLOSURE.compile_candidate_profile_registry(
        tuple(_profile(schema) for schema in sorted(source_schemas)))
    roots = [reference for reference, _raw in assignments]
    resolved, canonical_assignments = CLOSURE.build_and_resolve_closure(
        roots, assignments, registry)
    return resolved, canonical_assignments, artifacts


def _additional_assignments(resolved, specs):
    rows = []
    manifest_raw = CI.canonical_bytes(resolved.manifest)
    rows.append((CLOSURE.manifest_reference(resolved.manifest), manifest_raw))
    for raw in specs:
        rows.append((RELEASE.production_spec_reference(raw), raw))
    extras = {}
    for role, schema in (
            ("identity_registry_root", "json-document-source@v1"),
            ("component_registry_root", "json-document-source@v1"),
            ("runtime_contract_root", "json-document-source@v1"),
            ("portable_environment_attestation",
             "exact-runtime-attestation@v3")):
        reference, raw = _generic_artifact(role, schema)
        extras[role] = reference
        rows.append((reference, raw))
    return tuple(rows), extras


def _route_roles(
        common, extras, *, n_reference, f_reference, spec_reference,
        r_reference=None, component_override=None):
    rows = {
        "candidate_admission_receipt":
            common["candidate_admission_receipt"],
        "candidate_closure_manifest": common["candidate_closure_manifest"],
        "candidate_membership_receipt":
            common["candidate_membership_receipt"],
        "component_registry_root": (
            extras["component_registry_root"] if component_override is None
            else component_override),
        "identity_registry_root": extras["identity_registry_root"],
        "independent_c6_assurance": common["independent_c6_assurance"],
        "independent_c7_replay": common["independent_c7_replay"],
        "logical_f_presentation": f_reference,
        "logical_n_presentation": n_reference,
        "native_equivalence_context": common["native_equivalence_context"],
        "native_n_support": common["native_n_support"],
        "portable_environment_attestation":
            extras["portable_environment_attestation"],
        "primary_local_validity": common["primary_local_validity"],
        "production_spec_v3": spec_reference,
        "runtime_contract_root": extras["runtime_contract_root"],
    }
    if r_reference is not None:
        rows["logical_r_presentation"] = r_reference
    return rows


def main():
    n_a = _n_logical("g0")
    f_a = _f_logical(n_a)
    r_a = _r_logical(f_a)
    n_b = _n_logical("one")
    f_b = _f_logical(n_b)

    resolved, _source_assignments, common = _build_source((
        ("n_a", n_a, N.LOGICAL_SCHEMA),
        ("f_a", f_a, F.LOGICAL_SCHEMA),
        ("r_a", r_a, R.LOGICAL_SCHEMA),
        ("n_b", n_b, N.LOGICAL_SCHEMA),
        ("f_b", f_b, F.LOGICAL_SCHEMA),
    ))
    common["candidate_closure_manifest"] = CLOSURE.manifest_reference(
        resolved.manifest)

    f_spec_a = RELEASE.canonical_spec_v3_from_logical(f_a, level="F")
    r_spec_a = RELEASE.canonical_spec_v3_from_logical(r_a, level="R")
    f_spec_b = RELEASE.canonical_spec_v3_from_logical(f_b, level="F")
    additions, extras = _additional_assignments(
        resolved, (f_spec_a, r_spec_a, f_spec_b))

    f_sp2 = K2.mint_spine_identity(
        "F", ["g0"], "g0", [["g0", "g0", "g0", 1]],
        canonical_f_orbit_signature="[]")
    r_sp2 = K2.mint_spine_identity(
        "R", ["g0"], "g0", [["g0", "g0", "g0", 1]],
        canonical_f_orbit_signature="[]",
        canonical_joint_fr_orbit_signature="[]")

    f_math_a = RELEASE.remint_mathematical_identity(
        f_sp2, f_a, f_spec_a)
    f_math_b = RELEASE.remint_mathematical_identity(
        f_sp2, f_b, f_spec_b)
    assert f_math_a == f_math_b
    assert set(f_math_a["payload"]) == {
        "schema", "category_level", "categorical_profile",
        "mathematical_ruleset", "complete_scalar_sp2_payload",
    }
    assert not any(
        token in CI.canonical_json(f_math_a["payload"])
        for token in ("route", "origin", "runtime", "environment", "evidence"))

    n_a_ref = _logical_reference(n_a, N.LOGICAL_SCHEMA)[0]
    f_a_ref = _logical_reference(f_a, F.LOGICAL_SCHEMA)[0]
    r_a_ref = _logical_reference(r_a, R.LOGICAL_SCHEMA)[0]
    n_b_ref = _logical_reference(n_b, N.LOGICAL_SCHEMA)[0]
    f_b_ref = _logical_reference(f_b, F.LOGICAL_SCHEMA)[0]
    route_a = RELEASE.build_route_manifest(
        resolved, route=RELEASE.SCALAR_ROUTE, category_level="F",
        role_artifacts=_route_roles(
            common, extras, n_reference=n_a_ref, f_reference=f_a_ref,
            spec_reference=RELEASE.production_spec_reference(f_spec_a)),
        additional_assignments=additions)
    route_b = RELEASE.build_route_manifest(
        resolved, route=RELEASE.A1_ROUTE, category_level="F",
        role_artifacts=_route_roles(
            common, extras, n_reference=n_b_ref, f_reference=f_b_ref,
            spec_reference=RELEASE.production_spec_reference(f_spec_b)),
        additional_assignments=additions)
    assert RELEASE.route_manifest_reference(route_a) != (
        RELEASE.route_manifest_reference(route_b))
    assert route_a["canonical_identity"]["payload"][
        "route_role_inventory_complete"] is True

    membership_a = RELEASE.build_membership_candidate(
        f_math_a, f_a_ref)
    membership_b = RELEASE.build_membership_candidate(
        f_math_b, f_b_ref)
    assurance_a = RELEASE.build_assurance_candidate(
        route_a, f_math_a, membership_a, resolved=resolved,
        additional_assignments=additions, logical_presentation=f_a,
        spec_v3_raw=f_spec_a, source_sp2_identity=f_sp2)
    assurance_b = RELEASE.build_assurance_candidate(
        route_b, f_math_b, membership_b, resolved=resolved,
        additional_assignments=additions, logical_presentation=f_b,
        spec_v3_raw=f_spec_b, source_sp2_identity=f_sp2)
    assert membership_a["membership_id"] != membership_b["membership_id"]
    assert RELEASE.build_membership_candidate(f_math_a, f_a_ref) == membership_a
    assert set(membership_a["canonical_identity"]["payload"]) == {
        "schema", "category_level", "categorical_profile",
        "mathematical_ruleset", "presentation",
        "mathematical_category_identity", "fusion_parent_membership",
    }
    assert not any(
        token in CI.canonical_json(
            membership_a["canonical_identity"]["payload"])
        for token in (
            "assurance", "route", "origin", "runtime", "environment",
            "evidence", "authority", "activation"))
    assert RELEASE._same_identity(
        membership_a["canonical_identity"]["payload"]
            ["mathematical_category_identity"],
        membership_b["canonical_identity"]["payload"]
            ["mathematical_category_identity"],
        "distinct equivalent presentation control")
    equivalent_pair = RELEASE.compare_memberships(
        membership_a, membership_b)
    assert equivalent_pair["canonical_identity"]["payload"][
        "disposition"] == "EQUIVALENT"
    assert equivalent_pair["canonical_identity"]["payload"][
        "membership_or_evidence_inequality_used_as_obstruction"] is False

    changed_component, changed_component_raw = _generic_artifact(
        "component_registry_root_second", "json-document-source@v1")
    changed_additions = additions + ((
        changed_component, changed_component_raw),)
    route_changed_evidence = RELEASE.build_route_manifest(
        resolved, route=RELEASE.SCALAR_ROUTE, category_level="F",
        role_artifacts=_route_roles(
            common, extras, n_reference=n_a_ref, f_reference=f_a_ref,
            spec_reference=RELEASE.production_spec_reference(f_spec_a),
            component_override=changed_component),
        additional_assignments=changed_additions)
    membership_changed_evidence = RELEASE.build_membership_candidate(
        f_math_a, f_a_ref)
    assurance_changed_evidence = RELEASE.build_assurance_candidate(
        route_changed_evidence, f_math_a, membership_changed_evidence,
        resolved=resolved,
        additional_assignments=changed_additions,
        logical_presentation=f_a, spec_v3_raw=f_spec_a,
        source_sp2_identity=f_sp2)
    assert assurance_changed_evidence["assurance_id"] != (
        assurance_a["assurance_id"])
    assert membership_changed_evidence == membership_a
    assert assurance_changed_evidence["canonical_identity"]["payload"][
        "membership_claim"] == RELEASE.membership_reference(membership_a)

    route_a1_same_presentation = RELEASE.build_route_manifest(
        resolved, route=RELEASE.A1_ROUTE, category_level="F",
        role_artifacts=_route_roles(
            common, extras, n_reference=n_a_ref, f_reference=f_a_ref,
            spec_reference=RELEASE.production_spec_reference(f_spec_a)),
        additional_assignments=additions)
    assurance_a1_same_presentation = RELEASE.build_assurance_candidate(
        route_a1_same_presentation, f_math_a, membership_a,
        resolved=resolved, additional_assignments=additions,
        logical_presentation=f_a, spec_v3_raw=f_spec_a,
        source_sp2_identity=f_sp2)
    assert RELEASE.assurance_reference(assurance_a1_same_presentation) != (
        RELEASE.assurance_reference(assurance_a))
    assert assurance_a1_same_presentation["canonical_identity"]["payload"][
        "membership_claim"] == RELEASE.membership_reference(membership_a)

    distinct_sp2 = K2.mint_spine_identity(
        "F", ["g0"], "g0", [["g0", "g0", "g0", 1]],
        canonical_f_orbit_signature="[1]")
    distinct_math = RELEASE.remint_mathematical_identity(
        distinct_sp2, f_a, f_spec_a)
    distinct_membership = RELEASE.build_membership_candidate(
        distinct_math, f_a_ref)
    distinct_assurance = RELEASE.build_assurance_candidate(
        route_a, distinct_math, distinct_membership, resolved=resolved,
        additional_assignments=additions, logical_presentation=f_a,
        spec_v3_raw=f_spec_a, source_sp2_identity=distinct_sp2)
    distinct_pair = RELEASE.compare_memberships(
        membership_a, distinct_membership)
    assert distinct_pair["canonical_identity"]["payload"][
        "disposition"] == "DISTINCT"
    assert distinct_pair["canonical_identity"]["payload"][
        "decision_basis"] == (
            "unequal_complete_scalar_mathematical_category_identity")

    original_same_identity = RELEASE.RECORD_ENGINE.same_identity

    def force_equal_address_collision(left, right, label, *, streaming=False):
        if left["id"] == right["id"]:
            raise CI.IdentityCollisionError(
                "adversarial equal-address/different-envelope control")
        return original_same_identity(
            left, right, label, streaming=streaming)

    try:
        RELEASE.RECORD_ENGINE.same_identity = force_equal_address_collision
        raises_identity_collision(
            lambda: RELEASE.compare_memberships(
                membership_a, membership_b),
            "mathematical identity pair join")
    finally:
        RELEASE.RECORD_ENGINE.same_identity = original_same_identity

    selected_scope = RELEASE.build_selected_scope((
        membership_b, membership_a))
    partition_result = RELEASE.build_partition_candidate(selected_scope)
    partition = partition_result["partition"]
    partition_body = partition["canonical_identity"]["payload"]
    assert partition_body["selected_scope"] == (
        RELEASE.selected_scope_reference(selected_scope))
    assert partition_body["scope_member_count"] == 2
    assert partition_body["class_count"] == 1
    assert partition_body["proof_count"] == 1
    assert partition_body["domain_cover_established"] is False
    assert partition_body["current_scope_established"] is False
    assert partition_body["census_established"] is False

    singleton_scope = RELEASE.build_selected_scope((membership_a,))
    singleton_result = RELEASE.build_partition_candidate(singleton_scope)
    singleton_body = singleton_result["partition"]["canonical_identity"][
        "payload"]
    assert singleton_body["scope_member_count"] == 1
    assert singleton_body["class_count"] == 1
    assert singleton_body["proof_count"] == 0
    assert singleton_result["pair_dispositions"] == ()

    route_r = RELEASE.build_route_manifest(
        resolved, route=RELEASE.SCALAR_ROUTE, category_level="R",
        role_artifacts=_route_roles(
            common, extras, n_reference=n_a_ref, f_reference=f_a_ref,
            r_reference=r_a_ref,
            spec_reference=RELEASE.production_spec_reference(r_spec_a)),
        additional_assignments=additions)
    r_math = RELEASE.remint_mathematical_identity(
        r_sp2, r_a, r_spec_a, fusion_parent=f_math_a)
    r_membership = RELEASE.build_membership_candidate(
        r_math, r_a_ref, fusion_parent=membership_a)
    r_assurance = RELEASE.build_assurance_candidate(
        route_r, r_math, r_membership, resolved=resolved,
        additional_assignments=additions, logical_presentation=r_a,
        spec_v3_raw=r_spec_a, source_sp2_identity=r_sp2,
        fusion_parent=assurance_a)
    RELEASE.validate_membership_with_dependencies(
        r_membership, fusion_parent=membership_a)
    RELEASE.validate_assurance_with_dependencies(
        r_assurance, route_r, r_membership, fusion_parent=assurance_a)

    duplicate_spec = f_spec_a.replace(
        b'{"F":{}', b'{"F":{},"F":{}', 1)
    rejects(
        lambda: RELEASE.remint_mathematical_identity(
            f_sp2, f_a, duplicate_spec),
        "duplicate-key spec@v3")
    noncanonical_spec = f_spec_a + b"\n"
    rejects(
        lambda: RELEASE.remint_mathematical_identity(
            f_sp2, f_a, noncanonical_spec),
        "noncanonical spec@v3 bytes")

    multiplicity_n_document = {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": ["1", "x"],
        "unit_label": "1",
        "dual_labels": ["1", "x"],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": [1, 0, 0, 1, 0, 1, 1, 2],
    }
    multiplicity_n = N.decode_n_blob(
        CI.canonical_bytes(multiplicity_n_document))["logical_presentation"]
    rejects(
        lambda: RELEASE._based_ring_from_complete_n(multiplicity_n),
        "genuine multiplicity complete N tensor")

    changed_route = copy.deepcopy(route_a)
    changed_route["canonical_identity"]["payload"][
        "route_role_inventory_complete"] = False
    rejects(
        lambda: RELEASE.validate_route_manifest(changed_route),
        "incomplete role inventory")
    changed_membership = copy.deepcopy(membership_a)
    changed_membership["canonical_identity"]["payload"][
        "writer_authority"] = True
    rejects(
        lambda: RELEASE.validate_membership(changed_membership),
        "writer authority")

    for document, loader in (
            (route_a, RELEASE.loads_route_manifest),
            (assurance_a, RELEASE.loads_assurance),
            (membership_a, RELEASE.loads_membership),
            (equivalent_pair, RELEASE.loads_pair_disposition),
            (selected_scope, RELEASE.loads_selected_scope),
            (partition, RELEASE.loads_partition)):
        assert loader(CI.canonical_bytes(document)) == document
        rejects(
            lambda document=document, loader=loader:
                loader(CI.canonical_bytes(document) + b"\n"),
            "noncanonical record bytes")

    print(
        "solver_verifier_category_v2_release_candidate_test: canonical "
        "duplicate-rejecting spec@v3 remint, complete-N multiplicity-free "
        "eligibility, route-independent F and parent-bound R identities, "
        "exact role cardinality, evidence-independent presentation "
        "memberships with route-specific assurance support, "
        "collision-safe joins, and no released/current/writer/product "
        "authority passed")


if __name__ == "__main__":
    main()
