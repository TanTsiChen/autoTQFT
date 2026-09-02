"""Adversarial controls for ADR-0042 assurance qualification."""

import copy

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import kb_identity_v2 as K2
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_candidate_test as FIXTURE
import solver_verifier_category_v2_release_qualification_candidate as QUAL


_RELEASE_SCHEMAS = (
    RELEASE.ROUTE_SCHEMA,
    RELEASE.ASSURANCE_SCHEMA,
    RELEASE.MEMBERSHIP_SCHEMA,
    RELEASE.PAIR_SCHEMA,
    RELEASE.SCOPE_SCHEMA,
    RELEASE.PARTITION_SCHEMA,
)


def _occurrence(role, occurrence, reference):
    return CLOSURE.DependencyOccurrence(
        role=role, occurrence=occurrence, reference=reference)


def _manifest_occurrences(document):
    body = document["body"]
    return (
        _occurrence(
            "embedded_profile_registry", "profile-registry",
            body["profile_registry"]),
        *tuple(
            _occurrence(
                "embedded_closure_artifact", "artifact-%08d" % index,
                reference)
            for index, reference in enumerate(body["artifact_index"])),
    )


def _dependent_profile(
        schema, rules, validator, extractor, identity_profile):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=identity_profile,
        dependency_extraction_profile=(
            "qualification-test-fixed-occurrences@v1" if rules else
            "no-dependencies@v1"),
        dependency_rules=rules,
        validator=validator,
        dependency_extractor=extractor)


def _release_profiles(base_schemas):
    """Profiles used by this fixture, independent of retired registries."""
    all_schemas = tuple(sorted(set(base_schemas) | {
        CLOSURE.PROFILE_REGISTRY_SCHEMA,
        CLOSURE.MANIFEST_SCHEMA,
        "spec@v3",
        *_RELEASE_SCHEMAS,
    }))
    presentation_schemas = (
        "atlas-f-logical-coordinate-presentation@v1",
        "atlas-r-logical-coordinate-presentation@v1",
    )
    profiles = (
        _dependent_profile(
            CLOSURE.PROFILE_REGISTRY_SCHEMA, (),
            CLOSURE.loads_exact_profile_registry, lambda _document: (),
            "qualification-test-profile-registry-content-address@v1"),
        _dependent_profile(
            CLOSURE.MANIFEST_SCHEMA, (
                ("embedded_closure_artifact", all_schemas),
                ("embedded_profile_registry", (
                    CLOSURE.PROFILE_REGISTRY_SCHEMA,)),
            ), CLOSURE.loads_exact_closure_manifest, _manifest_occurrences,
            "qualification-test-manifest-content-address@v1"),
        _dependent_profile(
            "spec@v3", (), RELEASE._parse_canonical_spec_v3,
            lambda _document: (),
            "qualification-test-production-spec-content-address@v1"),
        _dependent_profile(
            RELEASE.ROUTE_SCHEMA, (
                ("additional_release_artifact", all_schemas),
                ("route_role_artifact", all_schemas),
                ("source_closure_artifact", all_schemas),
                ("source_closure_manifest", (CLOSURE.MANIFEST_SCHEMA,)),
                ("source_profile_registry", (
                    CLOSURE.PROFILE_REGISTRY_SCHEMA,)),
            ), RELEASE.loads_route_manifest, RELEASE.artifact_occurrences,
            "qualification-test-release-route-content-address@v1"),
        _dependent_profile(
            RELEASE.ASSURANCE_SCHEMA, (
                ("assured_presentation", presentation_schemas),
                ("candidate_membership_receipt", (
                    "scientific-cr1-category-membership-receipt@v1-candidate",)),
                ("fusion_parent_assurance", (RELEASE.ASSURANCE_SCHEMA,)),
                ("independent_c7_replay", (
                    "scientific-cr1-independent-c7-replay@v1-candidate",)),
                ("membership_claim", (RELEASE.MEMBERSHIP_SCHEMA,)),
                ("production_spec_v3", ("spec@v3",)),
                ("release_route_manifest", (RELEASE.ROUTE_SCHEMA,)),
            ), RELEASE.loads_assurance, RELEASE.artifact_occurrences,
            "qualification-test-release-assurance-content-address@v1"),
        _dependent_profile(
            RELEASE.MEMBERSHIP_SCHEMA, (
                ("fusion_parent_membership", (RELEASE.MEMBERSHIP_SCHEMA,)),
                ("membership_presentation", presentation_schemas),
            ), RELEASE.loads_membership, RELEASE.artifact_occurrences,
            "qualification-test-release-membership-content-address@v2"),
        _dependent_profile(
            RELEASE.PAIR_SCHEMA, (
                ("pair_subject_membership", (RELEASE.MEMBERSHIP_SCHEMA,)),
                ("pair_subject_presentation", presentation_schemas),
            ), RELEASE.loads_pair_disposition, RELEASE.artifact_occurrences,
            "qualification-test-release-pair-content-address@v2"),
        _dependent_profile(
            RELEASE.SCOPE_SCHEMA, (
                ("scope_member_membership", (RELEASE.MEMBERSHIP_SCHEMA,)),
                ("scope_member_presentation", presentation_schemas),
            ), RELEASE.loads_selected_scope, RELEASE.artifact_occurrences,
            "qualification-test-release-scope-content-address@v2"),
        _dependent_profile(
            RELEASE.PARTITION_SCHEMA, (
                ("pair_disposition", (RELEASE.PAIR_SCHEMA,)),
                ("selected_scope", (RELEASE.SCOPE_SCHEMA,)),
            ), RELEASE.loads_partition, RELEASE.artifact_occurrences,
            "qualification-test-release-partition-content-address@v2"),
    )
    return tuple(
        profile for profile in profiles
        if profile.artifact_schema not in set(base_schemas))


def _qualification_profiles(base_schemas):
    profiles = (
        _dependent_profile(
            QUAL.PAIR_QUALIFICATION_SCHEMA, (
                ("qualified_pair_claim", (RELEASE.PAIR_SCHEMA,)),
                ("qualification_runtime_root", (
                    QUAL.QUALIFICATION_RUNTIME_SCHEMA,)),
                ("qualified_membership", (RELEASE.MEMBERSHIP_SCHEMA,)),
                ("matching_release_assurance", (RELEASE.ASSURANCE_SCHEMA,)),
            ), QUAL.loads_pair_qualification, QUAL.artifact_occurrences,
            "qualification-test-pair-support-content-address@v1"),
        _dependent_profile(
            QUAL.PARTITION_QUALIFICATION_SCHEMA, (
                ("qualified_partition_claim", (RELEASE.PARTITION_SCHEMA,)),
                ("qualified_selected_scope", (RELEASE.SCOPE_SCHEMA,)),
                ("qualification_runtime_root", (
                    QUAL.QUALIFICATION_RUNTIME_SCHEMA,)),
                ("qualified_membership", (RELEASE.MEMBERSHIP_SCHEMA,)),
                ("matching_release_assurance", (RELEASE.ASSURANCE_SCHEMA,)),
                ("qualified_pair_disposition", (RELEASE.PAIR_SCHEMA,)),
                ("pair_assurance_qualification", (
                    QUAL.PAIR_QUALIFICATION_SCHEMA,)),
            ), QUAL.loads_partition_qualification,
            QUAL.artifact_occurrences,
            "qualification-test-partition-support-content-address@v1"),
    )
    return tuple(
        profile for profile in profiles
        if profile.artifact_schema not in set(base_schemas))


def rejects(action, label):
    try:
        action()
    except (CI.IdentityCollisionError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError(
        "invalid assurance-qualified pair/partition accepted: " + label)


def _merge_assignments(*groups):
    rows = {}
    for group in groups:
        for reference, raw in group:
            prior = rows.get(reference["artifact_id"])
            if prior is not None:
                if prior != (reference, raw):
                    raise CI.IdentityCollisionError(
                        "qualification test assignment address collided")
                continue
            rows[reference["artifact_id"]] = (reference, raw)
    return tuple(rows[key] for key in sorted(rows))


def _document_assignment(document, reference_builder):
    return reference_builder(document), CI.canonical_bytes(document)


def _fixture_release_registry():
    role_schemas = set(RELEASE._ROLE_SCHEMAS_COMMON.values())
    schemas = {schema for values in role_schemas for schema in values}
    schemas.add(FIXTURE.R.LOGICAL_SCHEMA)
    source_schemas = (schemas - {
        CLOSURE.MANIFEST_SCHEMA,
        "spec@v3",
    }) | {
        "exact-runtime-attestation@v3",
        "json-document-source@v1",
        QUAL.QUALIFICATION_RUNTIME_SCHEMA,
    }
    source_profiles = tuple(
        FIXTURE._profile(schema) for schema in sorted(source_schemas))
    overlay = _release_profiles(tuple(sorted(source_schemas)))
    return CLOSURE.compile_candidate_profile_registry(
        (*source_profiles, *overlay))


def _fixture_qualification_registry(base):
    base_profiles = tuple(
        base._profiles[schema] for schema in sorted(base._profiles))
    overlay = _qualification_profiles(tuple(sorted(base._profiles)))
    return CLOSURE.compile_candidate_profile_registry((
        *base_profiles, *overlay))


def _reachable_base_assignments(resolved, assignments, root_references):
    body = resolved.manifest["body"]
    outgoing = {}
    for edge in body["dependency_occurrences"]:
        outgoing.setdefault(edge["dependent_artifact_id"], []).append(
            edge["dependency_artifact_id"])
    reachable = set()
    stack = [reference["artifact_id"] for reference in root_references]
    while stack:
        artifact_id = stack.pop()
        if artifact_id in reachable:
            continue
        reachable.add(artifact_id)
        stack.extend(outgoing.get(artifact_id, ()))
    by_id = {
        reference["artifact_id"]: (reference, raw)
        for reference, raw in assignments}
    if not reachable.issubset(by_id):
        raise AssertionError("qualification fixture reachability is unresolved")
    return tuple(by_id[key] for key in sorted(reachable))


def _fixture():
    n_a = FIXTURE._n_logical("g0")
    f_a = FIXTURE._f_logical(n_a)
    n_b = FIXTURE._n_logical("one")
    f_b = FIXTURE._f_logical(n_b)
    source, source_assignments, common = FIXTURE._build_source((
        ("n_a", n_a, FIXTURE.N.LOGICAL_SCHEMA),
        ("f_a", f_a, FIXTURE.F.LOGICAL_SCHEMA),
        ("n_b", n_b, FIXTURE.N.LOGICAL_SCHEMA),
        ("f_b", f_b, FIXTURE.F.LOGICAL_SCHEMA),
    ))
    common["candidate_closure_manifest"] = CLOSURE.manifest_reference(
        source.manifest)
    spec_a = RELEASE.canonical_spec_v3_from_logical(f_a, level="F")
    spec_b = RELEASE.canonical_spec_v3_from_logical(f_b, level="F")
    additions, extras = FIXTURE._additional_assignments(
        source, (spec_a, spec_b))

    sp2 = K2.mint_spine_identity(
        "F", ["g0"], "g0", [["g0", "g0", "g0", 1]],
        canonical_f_orbit_signature="[]")
    math_a = RELEASE.remint_mathematical_identity(sp2, f_a, spec_a)
    math_b = RELEASE.remint_mathematical_identity(sp2, f_b, spec_b)
    assert math_a == math_b
    n_a_ref = FIXTURE._logical_reference(
        n_a, FIXTURE.N.LOGICAL_SCHEMA)[0]
    f_a_ref = FIXTURE._logical_reference(
        f_a, FIXTURE.F.LOGICAL_SCHEMA)[0]
    n_b_ref = FIXTURE._logical_reference(
        n_b, FIXTURE.N.LOGICAL_SCHEMA)[0]
    f_b_ref = FIXTURE._logical_reference(
        f_b, FIXTURE.F.LOGICAL_SCHEMA)[0]

    route_a = RELEASE.build_route_manifest(
        source, route=RELEASE.SCALAR_ROUTE, category_level="F",
        role_artifacts=FIXTURE._route_roles(
            common, extras, n_reference=n_a_ref, f_reference=f_a_ref,
            spec_reference=RELEASE.production_spec_reference(spec_a)),
        additional_assignments=additions)
    route_b = RELEASE.build_route_manifest(
        source, route=RELEASE.A1_ROUTE, category_level="F",
        role_artifacts=FIXTURE._route_roles(
            common, extras, n_reference=n_b_ref, f_reference=f_b_ref,
            spec_reference=RELEASE.production_spec_reference(spec_b)),
        additional_assignments=additions)
    membership_a = RELEASE.build_membership_candidate(math_a, f_a_ref)
    membership_b = RELEASE.build_membership_candidate(math_b, f_b_ref)
    assurance_a = RELEASE.build_assurance_candidate(
        route_a, math_a, membership_a, resolved=source,
        additional_assignments=additions, logical_presentation=f_a,
        spec_v3_raw=spec_a, source_sp2_identity=sp2)
    assurance_b = RELEASE.build_assurance_candidate(
        route_b, math_b, membership_b, resolved=source,
        additional_assignments=additions, logical_presentation=f_b,
        spec_v3_raw=spec_b, source_sp2_identity=sp2)

    route_a1_same = RELEASE.build_route_manifest(
        source, route=RELEASE.A1_ROUTE, category_level="F",
        role_artifacts=FIXTURE._route_roles(
            common, extras, n_reference=n_a_ref, f_reference=f_a_ref,
            spec_reference=RELEASE.production_spec_reference(spec_a)),
        additional_assignments=additions)
    assurance_a1_same = RELEASE.build_assurance_candidate(
        route_a1_same, math_a, membership_a, resolved=source,
        additional_assignments=additions, logical_presentation=f_a,
        spec_v3_raw=spec_a, source_sp2_identity=sp2)

    changed_component, changed_component_raw = FIXTURE._generic_artifact(
        "qualification_changed_component", "json-document-source@v1")
    changed_additions = additions + ((
        changed_component, changed_component_raw),)
    changed_route = RELEASE.build_route_manifest(
        source, route=RELEASE.SCALAR_ROUTE, category_level="F",
        role_artifacts=FIXTURE._route_roles(
            common, extras, n_reference=n_a_ref, f_reference=f_a_ref,
            spec_reference=RELEASE.production_spec_reference(spec_a),
            component_override=changed_component),
        additional_assignments=changed_additions)
    changed_assurance = RELEASE.build_assurance_candidate(
        changed_route, math_a, membership_a, resolved=source,
        additional_assignments=changed_additions, logical_presentation=f_a,
        spec_v3_raw=spec_a, source_sp2_identity=sp2)

    distinct_sp2 = K2.mint_spine_identity(
        "F", ["g0"], "g0", [["g0", "g0", "g0", 1]],
        canonical_f_orbit_signature="[1]")
    distinct_math = RELEASE.remint_mathematical_identity(
        distinct_sp2, f_a, spec_a)
    distinct_membership = RELEASE.build_membership_candidate(
        distinct_math, f_a_ref)
    distinct_assurance = RELEASE.build_assurance_candidate(
        route_a, distinct_math, distinct_membership, resolved=source,
        additional_assignments=additions, logical_presentation=f_a,
        spec_v3_raw=spec_a, source_sp2_identity=distinct_sp2)

    scope = RELEASE.build_selected_scope((membership_a, membership_b))
    result = RELEASE.build_partition_candidate(scope)
    partition = result["partition"]
    pair = result["pair_dispositions"][0]
    singleton_scope = RELEASE.build_selected_scope((membership_a,))
    singleton_result = RELEASE.build_partition_candidate(singleton_scope)
    singleton_partition = singleton_result["partition"]
    distinct_pair = RELEASE.compare_memberships(
        membership_a, distinct_membership)

    runtime_root, runtime_raw = FIXTURE._generic_artifact(
        "qualification_runtime", QUAL.QUALIFICATION_RUNTIME_SCHEMA)
    documents = (
        (route_a, RELEASE.route_manifest_reference),
        (route_b, RELEASE.route_manifest_reference),
        (route_a1_same, RELEASE.route_manifest_reference),
        (changed_route, RELEASE.route_manifest_reference),
        (membership_a, RELEASE.membership_reference),
        (membership_b, RELEASE.membership_reference),
        (distinct_membership, RELEASE.membership_reference),
        (assurance_a, RELEASE.assurance_reference),
        (assurance_b, RELEASE.assurance_reference),
        (assurance_a1_same, RELEASE.assurance_reference),
        (changed_assurance, RELEASE.assurance_reference),
        (distinct_assurance, RELEASE.assurance_reference),
        (pair, RELEASE.pair_disposition_reference),
        (distinct_pair, RELEASE.pair_disposition_reference),
        (scope, RELEASE.selected_scope_reference),
        (partition, RELEASE.partition_reference),
        (singleton_scope, RELEASE.selected_scope_reference),
        (singleton_partition, RELEASE.partition_reference),
    )
    document_assignments = tuple(
        _document_assignment(document, reference_builder)
        for document, reference_builder in documents)
    assignments = _merge_assignments(
        source_assignments, additions, changed_additions,
        document_assignments, ((runtime_root, runtime_raw),))
    registry = _fixture_release_registry()
    roots = (
        RELEASE.partition_reference(partition),
        RELEASE.partition_reference(singleton_partition),
        RELEASE.pair_disposition_reference(distinct_pair),
        RELEASE.assurance_reference(assurance_a),
        RELEASE.assurance_reference(assurance_b),
        RELEASE.assurance_reference(assurance_a1_same),
        RELEASE.assurance_reference(changed_assurance),
        RELEASE.assurance_reference(distinct_assurance),
        runtime_root,
    )
    resolved, canonical_assignments = CLOSURE.build_and_resolve_closure(
        roots, assignments, registry)
    return {
        "resolved": resolved,
        "assignments": canonical_assignments,
        "registry": registry,
        "runtime_root": runtime_root,
        "membership_a": membership_a,
        "membership_b": membership_b,
        "assurances": (
            assurance_a, assurance_b, assurance_a1_same,
            changed_assurance),
        "assurance_a": assurance_a,
        "assurance_b": assurance_b,
        "distinct_assurance": distinct_assurance,
        "pair": pair,
        "distinct_pair": distinct_pair,
        "scope": scope,
        "partition": partition,
        "singleton_scope": singleton_scope,
        "singleton_partition": singleton_partition,
    }


def _remint(schema, body):
    return QUAL._document(schema, QUAL._mint(schema, body))


def main():
    data = _fixture()
    resolved = data["resolved"]
    runtime_root = data["runtime_root"]
    pair_before = CI.canonical_bytes(data["pair"])
    partition_before = CI.canonical_bytes(data["partition"])
    membership_before = (
        CI.canonical_bytes(data["membership_a"]),
        CI.canonical_bytes(data["membership_b"]))

    pair_qualification = QUAL.build_pair_qualification_candidate(
        data["pair"], data["assurances"], resolved=resolved,
        runtime_contract_root=runtime_root)
    pair_body = pair_qualification["canonical_identity"]["payload"]
    assert pair_body["membership_count"] == 2
    assert pair_body["assurance_count"] == 4
    assert pair_body[
        "every_pair_membership_assurance_covered_candidate"] is True
    assert pair_body["fresh_release_assurance_consumed"] is False
    assert pair_body["released_pair_qualification_established"] is False
    assert all(pair_body[field] is False
               for field in QUAL._NO_AUTHORITY_FIELDS)

    partition_qualification = (
        QUAL.build_partition_qualification_candidate(
            data["partition"], data["scope"], data["assurances"],
            (pair_qualification,), resolved=resolved,
            runtime_contract_root=runtime_root))
    partition_body = partition_qualification[
        "canonical_identity"]["payload"]
    assert partition_body["scope_member_count"] == 2
    assert partition_body["assurance_count"] == 4
    assert partition_body["pair_proof_count"] == 1
    assert partition_body[
        "every_partition_pair_proof_qualified_candidate"] is True
    assert partition_body["current_scope_established"] is False
    assert partition_body["domain_cover_established"] is False
    assert partition_body["census_established"] is False
    assert all(partition_body[field] is False
               for field in QUAL._NO_AUTHORITY_FIELDS)

    singleton_qualification = (
        QUAL.build_partition_qualification_candidate(
            data["singleton_partition"], data["singleton_scope"],
            tuple(assurance for assurance in data["assurances"]
                  if assurance["canonical_identity"]["payload"][
                      "membership_claim"] ==
                  RELEASE.membership_reference(data["membership_a"])),
            (), resolved=resolved, runtime_contract_root=runtime_root))
    singleton_body = singleton_qualification[
        "canonical_identity"]["payload"]
    assert singleton_body["scope_member_count"] == 1
    assert singleton_body["assurance_count"] == 3
    assert singleton_body["pair_proof_count"] == 0
    assert singleton_body["pair_qualification_supports"] == []

    assert CI.canonical_bytes(data["pair"]) == pair_before
    assert CI.canonical_bytes(data["partition"]) == partition_before
    assert (
        CI.canonical_bytes(data["membership_a"]),
        CI.canonical_bytes(data["membership_b"])) == membership_before

    rejects(
        lambda: QUAL.build_pair_qualification_candidate(
            data["pair"], (data["assurance_a"],), resolved=resolved,
            runtime_contract_root=runtime_root),
        "missing membership assurance")
    rejects(
        lambda: QUAL.build_pair_qualification_candidate(
            data["pair"], (
                data["assurance_a"], data["assurance_b"],
                data["assurance_a"]), resolved=resolved,
            runtime_contract_root=runtime_root),
        "duplicate assurance")
    rejects(
        lambda: QUAL.build_pair_qualification_candidate(
            data["pair"], (
                data["assurance_a"], data["assurance_b"],
                data["distinct_assurance"]), resolved=resolved,
            runtime_contract_root=runtime_root),
        "unrelated assurance")

    crossed_body = copy.deepcopy(pair_body)
    supports = crossed_body["membership_assurance_supports"]
    first = next(index for index, row in enumerate(supports)
                 if row["membership"] ==
                 RELEASE.membership_reference(data["membership_a"]))
    second = next(index for index, row in enumerate(supports)
                  if row["membership"] ==
                  RELEASE.membership_reference(data["membership_b"]))
    supports[first]["assurance"], supports[second]["assurance"] = (
        supports[second]["assurance"], supports[first]["assurance"])
    supports.sort(key=lambda row: (
        row["subject_key"], row["assurance"]["artifact_id"]))
    crossed_body["support_accounting_sha256"] = QUAL._sha256(
        CI.canonical_bytes(supports))
    crossed = _remint(QUAL.PAIR_QUALIFICATION_SCHEMA, crossed_body)
    rejects(
        lambda: QUAL.validate_pair_qualification_with_dependencies(
            crossed, data["pair"], data["assurances"], resolved,
            runtime_root),
        "crossed assurance support")

    other_runtime, _other_runtime_raw = FIXTURE._generic_artifact(
        "other_qualification_runtime", QUAL.QUALIFICATION_RUNTIME_SCHEMA)
    changed_runtime_body = copy.deepcopy(pair_body)
    changed_runtime_body["runtime_contract_root"] = other_runtime
    changed_runtime = _remint(
        QUAL.PAIR_QUALIFICATION_SCHEMA, changed_runtime_body)
    rejects(
        lambda: QUAL.validate_pair_qualification_with_dependencies(
            changed_runtime, data["pair"], data["assurances"], resolved,
            runtime_root),
        "caller-substituted Runtime root")

    rejects(
        lambda: QUAL.build_partition_qualification_candidate(
            data["partition"], data["scope"], data["assurances"], (),
            resolved=resolved, runtime_contract_root=runtime_root),
        "missing pair qualification")
    rejects(
        lambda: QUAL.build_partition_qualification_candidate(
            data["partition"], data["scope"], data["assurances"],
            (pair_qualification, pair_qualification), resolved=resolved,
            runtime_contract_root=runtime_root),
        "duplicate pair qualification")
    distinct_pair_qualification = QUAL.build_pair_qualification_candidate(
        data["distinct_pair"], (
            data["assurance_a"], data["distinct_assurance"]),
        resolved=resolved, runtime_contract_root=runtime_root)
    rejects(
        lambda: QUAL.build_partition_qualification_candidate(
            data["partition"], data["scope"], data["assurances"],
            (distinct_pair_qualification,), resolved=resolved,
            runtime_contract_root=runtime_root),
        "unrelated pair qualification")

    qualification_assignments = tuple(
        _document_assignment(document, reference_builder)
        for document, reference_builder in (
            (pair_qualification, QUAL.pair_qualification_reference),
            (partition_qualification,
             QUAL.partition_qualification_reference),
            (singleton_qualification,
             QUAL.partition_qualification_reference),
        ))
    base_roots = (
        RELEASE.partition_reference(data["partition"]),
        RELEASE.partition_reference(data["singleton_partition"]),
        *(RELEASE.assurance_reference(assurance)
          for assurance in data["assurances"]),
        runtime_root,
    )
    base_assignments = _reachable_base_assignments(
        resolved, data["assignments"], base_roots)
    final_assignments = _merge_assignments(
        base_assignments, qualification_assignments)
    registry = _fixture_qualification_registry(data["registry"])
    roots = (
        QUAL.partition_qualification_reference(partition_qualification),
        QUAL.partition_qualification_reference(singleton_qualification),
    )
    final, canonical_assignments = CLOSURE.build_and_resolve_closure(
        roots, final_assignments, registry)
    fresh = CLOSURE.resolve_closure(
        CI.canonical_bytes(final.manifest), canonical_assignments, registry)
    for qualification in (
            partition_qualification, singleton_qualification):
        QUAL.validate_qualification_closure(
            qualification, final, runtime_root)
        QUAL.validate_qualification_closure(
            qualification, fresh, runtime_root)
    assert set(fresh.root_ids) == {
        reference["artifact_id"] for reference in roots}
    assert fresh.artifact_ids == final.artifact_ids
    assert fresh.scientific_authority is False
    assert fresh.independent_evidence is False

    for document, loader in (
            (pair_qualification, QUAL.loads_pair_qualification),
            (partition_qualification, QUAL.loads_partition_qualification),
            (singleton_qualification,
             QUAL.loads_partition_qualification)):
        assert loader(CI.canonical_bytes(document)) == document
        rejects(
            lambda document=document, loader=loader:
                loader(CI.canonical_bytes(document) + b"\n"),
            "noncanonical qualification bytes")

    print(
        "solver_verifier_category_v2_release_qualification_candidate_test: "
        "multi-assurance exact membership coverage, pair-proof support, "
        "singleton zero-pair qualification, missing/duplicate/crossed/"
        "unrelated rejection, fresh typed qualification replay, unchanged "
        "pure claim "
        "identities, and no release/current/writer/product authority passed")


if __name__ == "__main__":
    main()
