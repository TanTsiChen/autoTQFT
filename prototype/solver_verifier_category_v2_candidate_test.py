"""Adversarial controls for the layered ADR 0041 candidate interface."""

import copy
import hashlib

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import kb_identity_v2 as K2
import solver_verifier_category_v2_candidate as V2
import solver_verifier_category_v2_sp2_pair_adapter as SP2_PAIR
import solver_verifier_contract as CONTRACT


TEST_SCHEMA = "category-v2-test-artifact@v1"


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError, TypeError):
        return
    raise AssertionError("invalid category-v2 candidate accepted: " + label)


def raises_identity_collision(action, label):
    try:
        action()
    except CI.IdentityCollisionError:
        return
    except Exception as exc:
        raise AssertionError(
            "category-v2 collision control raised the wrong exception: " +
            label) from exc
    raise AssertionError(
        "category-v2 identity collision was not quarantined: " + label)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _artifact(name):
    body = {"name": name}
    artifact_id = "category-v2-test-sha256-" + _sha256(
        CI.canonical_bytes(["autotqft-category-v2-test@v1", body]))
    document = {
        "schema": TEST_SCHEMA,
        "artifact_id": artifact_id,
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        artifact_id, TEST_SCHEMA, raw)
    return reference, raw


def _profile():
    def validator(raw):
        document = CLOSURE.parse_canonical_exact_json(raw)
        if (
                not isinstance(document, dict) or
                set(document) != {"schema", "artifact_id", "body"} or
                document.get("schema") != TEST_SCHEMA or
                not isinstance(document["body"], dict) or
                set(document["body"]) != {"name"} or
                not isinstance(document["body"]["name"], str)):
            raise ValueError("invalid category-v2 test artifact")
        expected = "category-v2-test-sha256-" + _sha256(
            CI.canonical_bytes([
                "autotqft-category-v2-test@v1", document["body"]]))
        if document["artifact_id"] != expected:
            raise ValueError("category-v2 test artifact identity changed")
        return document

    return CLOSURE.ArtifactProfile(
        artifact_schema=TEST_SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile="category-v2-test-content-address@v1",
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(),
        validator=validator,
        dependency_extractor=lambda _document: ())


def _fixture():
    names = (
        "presentation-a", "presentation-b", "presentation-c",
        "presentation-r", "matrix-a", "matrix-b", "membership-evidence",
        "independent-replay", "terminal-witness", "distinct-obstruction",
        "nonterminal-support", "local-validity-a", "local-validity-b",
    )
    artifacts = {name: _artifact(name) for name in names}
    registry = CLOSURE.compile_candidate_profile_registry((_profile(),))
    assignments = [artifacts[name] for name in names]
    roots = [reference for reference, _raw in assignments]
    resolved, _canonical = CLOSURE.build_and_resolve_closure(
        roots, assignments, registry)
    return resolved, {name: artifacts[name][0] for name in names}


def _remint(document, change):
    schema = document["schema"]
    body = copy.deepcopy(document["canonical_identity"]["payload"])
    change(body)
    return V2._document(schema, V2._mint(schema, body))


def _changed_reference(reference):
    changed = copy.deepcopy(reference)
    changed["sha256"] = "0" * 64
    return changed


def _vec_identity(level="F", f_signature="[]", r_signature="[]"):
    kwargs = {"canonical_f_orbit_signature": f_signature}
    if level == "R":
        kwargs["canonical_joint_fr_orbit_signature"] = r_signature
    return K2.mint_spine_identity(
        level, ["1"], "1", [["1", "1", "1", 1]], **kwargs)


def _z2_identity():
    return K2.mint_spine_identity(
        "F", ["1", "x"], "1",
        [["1", "1", "1", 1], ["1", "x", "x", 1],
         ["x", "1", "x", 1], ["x", "x", "1", 1]],
        canonical_f_orbit_signature="[]")


def _exercise_partition_planner():
    # Synthetic typed pairs test planning, not mathematical equivalence.
    subjects = sorted((V2.unclassified_comparison_subject(
        category_level="F", categorical_profile="fusion_category",
        mathematical_ruleset="equivalence@v2",
        presentation=_artifact("plan-member-%d" % i)[0],
        local_validity_evidence=_artifact("plan-validity-%d" % i)[0])
        for i in range(6)), key=lambda row: row["subject_key"])

    def pair(i, j, disposition):
        return V2._assemble_pair_disposition_candidate(
            subjects[i], subjects[j], disposition=disposition,
            decision_basis=("exact_equivalence_witness" if disposition == "EQUIVALENT"
                            else "exact_distinctness_obstruction"),
            assurance_profile="partition-plan-test@v1",
            terminal_evidence=(_artifact("plan-evidence")[0],))

    selected, pairs = subjects[:5], []
    steps = ((0, 1, "DISTINCT"), (0, 2, "EQUIVALENT"),
             (0, 3, "DISTINCT"), (1, 3, "EQUIVALENT"),
             (0, 4, "DISTINCT"), (1, 4, "DISTINCT"))
    for i, j, disposition in steps:
        plan = V2.plan_selected_partition(selected, pairs)
        assert plan["status"] == "PAIR_REQUIRED"
        assert plan["next_pair"] == (subjects[i], subjects[j])
        assert plan["processed_member_count"] == j
        assert plan["partition"] is None
        assert all(value is False for key, value in plan.items() if key.endswith("_authority"))
        if (i, j) == (1, 4):
            # A partially compared member contributes no tentative anchor edge.
            assert tuple(s["subject_key"] for s in (subjects[0], subjects[4])) not in plan["required_pair_keys"]
        pairs.append(pair(i, j, disposition))
    plan = V2.plan_selected_partition(selected, pairs)
    assert plan["status"] == "COMPLETE" and plan["next_pair"] is None
    assert plan["selected_member_count"] == plan["processed_member_count"] == 5
    assert plan["terminal_input_pair_count"] == 6
    assert tuple(map(len, plan["classes"])) == (2, 2, 1)
    assert plan["required_pair_dispositions"] == tuple(pairs[i] for i in (0, 1, 3, 4, 5))
    body = plan["partition"]["canonical_identity"]["payload"]
    assert (body["scope_member_count"], body["class_count"], body["pair_proof_count"],
            body["indeterminate_residual_count"]) == (5, 3, 5, 0)
    assert all(value is False for key, value in plan.items() if key.endswith("_authority"))
    assert V2.plan_selected_partition(reversed(selected), reversed(pairs)) == plan
    singleton = V2.plan_selected_partition(selected[:1], ())
    assert singleton["status"] == "COMPLETE" and singleton["required_pair_keys"] == ()
    for invalid in ((pairs[0], pairs[0]), (pair(0, 5, "DISTINCT"),),
                    (*pairs[:2], pair(1, 2, "EQUIVALENT")),
                    (pair(2, 3, "EQUIVALENT"), pair(3, 4, "EQUIVALENT"),
                     pair(2, 4, "DISTINCT"))):
        rejects(lambda: V2.plan_selected_partition(selected, invalid),
                "duplicate/out-of-scope/direct-or-future-transitive contradiction")
    rejects(lambda: V2.plan_selected_partition((), ()), "empty planned scope")


def main():
    _exercise_partition_planner()
    resolved, refs = _fixture()
    evidence_a = V2.build_candidate_evidence_manifest(
        resolved,
        presentation=refs["presentation-a"],
        candidate_membership=refs["membership-evidence"],
        independent_identity_replay=refs["independent-replay"])
    evidence_b = V2.build_candidate_evidence_manifest(
        resolved,
        presentation=refs["presentation-b"],
        candidate_membership=refs["membership-evidence"],
        independent_identity_replay=refs["independent-replay"])
    V2.validate_evidence_against_resolved(evidence_a, resolved)
    assert V2.loads_evidence_manifest(
        CI.canonical_bytes(evidence_a)) == evidence_a
    rejects(
        lambda: V2.loads_evidence_manifest(
            CI.canonical_bytes(evidence_a) + b"\n"),
        "noncanonical evidence bytes")

    changed_closure = _remint(
        evidence_a,
        lambda body: body.__setitem__(
            "source_closure_manifest",
            _changed_reference(body["source_closure_manifest"])))
    V2.validate_evidence_manifest(changed_closure)
    rejects(
        lambda: V2.validate_evidence_against_resolved(
            changed_closure, resolved),
        "evidence against different closure bytes")
    released_evidence = _remint(
        evidence_a,
        lambda body: body.__setitem__("released_authority", True))
    rejects(
        lambda: V2.validate_evidence_manifest(released_evidence),
        "evidence release authority")

    f_identity = _vec_identity()
    membership_a = V2._assemble_membership_candidate(
        category_level="F",
        categorical_profile="fusion-category@v1",
        mathematical_ruleset="equivalence@v1",
        presentation=refs["presentation-a"],
        category_identity=f_identity,
        evidence_manifest=evidence_a,
        candidate_membership_evidence=refs["membership-evidence"],
        independent_identity_replay=refs["independent-replay"])
    membership_b = V2._assemble_membership_candidate(
        category_level="F",
        categorical_profile="fusion-category@v1",
        mathematical_ruleset="equivalence@v1",
        presentation=refs["presentation-b"],
        category_identity=f_identity,
        evidence_manifest=evidence_b,
        candidate_membership_evidence=refs["membership-evidence"],
        independent_identity_replay=refs["independent-replay"])
    assert membership_a["membership_id"] != membership_b["membership_id"]
    assert (
        membership_a["canonical_identity"]["payload"]["category_identity"] ==
        membership_b["canonical_identity"]["payload"]["category_identity"])
    assert membership_a["canonical_identity"]["payload"][
        "mathematical_ruleset"] == "equivalence@v1"
    assert V2.loads_membership(
        CI.canonical_bytes(membership_a)) == membership_a

    swapped_roles = _remint(
        evidence_a,
        lambda body: (
            body["role_bindings"][0].__setitem__(
                "artifact", refs["presentation-a"]),
            body["role_bindings"][1].__setitem__(
                "artifact", refs["membership-evidence"]),
            body.__setitem__(
                "role_binding_accounting_sha256",
                _sha256(CI.canonical_bytes(body["role_bindings"])))))
    V2.validate_evidence_manifest(swapped_roles)
    rejects(
        lambda: V2.validate_membership_with_dependencies(
            membership_a, swapped_roles),
        "membership evidence role substitution")

    evidence_r = V2.build_candidate_evidence_manifest(
        resolved,
        presentation=refs["presentation-r"],
        candidate_membership=refs["membership-evidence"],
        independent_identity_replay=refs["independent-replay"])
    r_membership = V2._assemble_membership_candidate(
        category_level="R",
        categorical_profile="braided-fusion-category@v1",
        mathematical_ruleset="equivalence@v1-joint-fr-gauge@2",
        presentation=refs["presentation-r"],
        category_identity=_vec_identity("R"),
        evidence_manifest=evidence_r,
        candidate_membership_evidence=refs["membership-evidence"],
        independent_identity_replay=refs["independent-replay"],
        fusion_parent=membership_a)
    V2.validate_membership_with_dependencies(
        r_membership, evidence_r, fusion_parent=membership_a)
    wrong_parent = V2._assemble_membership_candidate(
        category_level="F",
        categorical_profile="fusion-category@v1",
        mathematical_ruleset="equivalence@v1",
        presentation=refs["presentation-a"],
        category_identity=_vec_identity(f_signature="[1]"),
        evidence_manifest=evidence_a,
        candidate_membership_evidence=refs["membership-evidence"],
        independent_identity_replay=refs["independent-replay"])
    rejects(
        lambda: V2._assemble_membership_candidate(
            category_level="R",
            categorical_profile="braided-fusion-category@v1",
            mathematical_ruleset="equivalence@v1-joint-fr-gauge@2",
            presentation=refs["presentation-r"],
            category_identity=_vec_identity("R"),
            evidence_manifest=evidence_r,
            candidate_membership_evidence=refs["membership-evidence"],
            independent_identity_replay=refs["independent-replay"],
            fusion_parent=wrong_parent),
        "R membership wrong F projection")

    subject_a = V2.comparison_subject_from_membership(membership_a)
    subject_b = V2.comparison_subject_from_membership(membership_b)
    equivalent = V2._assemble_pair_disposition_candidate(
        subject_b, subject_a,
        disposition="EQUIVALENT",
        decision_basis="complete_candidate_identity_invariant",
        assurance_profile="complete-sp2-identity-invariant@candidate-v1",
        terminal_evidence=(refs["terminal-witness"],))
    assert equivalent == V2._assemble_pair_disposition_candidate(
        subject_a, subject_b,
        disposition="EQUIVALENT",
        decision_basis="complete_candidate_identity_invariant",
        assurance_profile="complete-sp2-identity-invariant@candidate-v1",
        terminal_evidence=(refs["terminal-witness"],))
    public_equivalent = SP2_PAIR.compare_complete_memberships(
        membership_a, evidence_a, membership_b, evidence_b)
    assert public_equivalent["canonical_identity"]["payload"][
        "disposition"] == "EQUIVALENT"
    original_same_identity = V2.RECORD_ENGINE.same_identity
    pair_outputs = []

    def force_equal_address_collision(left, right, label, *, streaming=False):
        if left["id"] == right["id"]:
            raise CI.IdentityCollisionError(
                "adversarial equal-address/different-envelope control")
        return original_same_identity(
            left, right, label, streaming=streaming)

    try:
        V2.RECORD_ENGINE.same_identity = force_equal_address_collision
        raises_identity_collision(
            lambda: V2.validate_membership_with_dependencies(
                r_membership, evidence_r, fusion_parent=membership_a),
            "R membership to F-parent projection")
        raises_identity_collision(
            lambda: pair_outputs.append(
                SP2_PAIR.compare_complete_memberships(
                    membership_a, evidence_a, membership_b, evidence_b)),
            "SP2 pair assembly")
    finally:
        V2.RECORD_ENGINE.same_identity = original_same_identity
    assert pair_outputs == []
    other_membership = V2._assemble_membership_candidate(
        category_level="F",
        categorical_profile="fusion-category@v1",
        mathematical_ruleset="equivalence@v1",
        presentation=refs["presentation-b"],
        category_identity=_vec_identity(f_signature="[1]"),
        evidence_manifest=evidence_b,
        candidate_membership_evidence=refs["membership-evidence"],
        independent_identity_replay=refs["independent-replay"])
    public_distinct = SP2_PAIR.compare_complete_memberships(
        membership_a, evidence_a, other_membership, evidence_b)
    assert public_distinct["canonical_identity"]["payload"][
        "disposition"] == "DISTINCT"

    evidence_c = V2.build_candidate_evidence_manifest(
        resolved,
        presentation=refs["presentation-c"],
        candidate_membership=refs["membership-evidence"],
        independent_identity_replay=refs["independent-replay"])
    rank_two_membership = V2._assemble_membership_candidate(
        category_level="F",
        categorical_profile="fusion-category@v1",
        mathematical_ruleset="equivalence@v1",
        presentation=refs["presentation-c"],
        category_identity=_z2_identity(),
        evidence_manifest=evidence_c,
        candidate_membership_evidence=refs["membership-evidence"],
        independent_identity_replay=refs["independent-replay"])
    # Local exact obstruction: an equivalence of finite semisimple categories
    # bijects simple isomorphism classes, whereas these complete identities
    # have ranks one and two.  This does not infer mathematics from hash
    # inequality; it is an elementary consequence replayed from the payloads.
    rank_distinct = SP2_PAIR.compare_complete_memberships(
        membership_a, evidence_a, rank_two_membership, evidence_c)
    rank_distinct_body = rank_distinct["canonical_identity"]["payload"]
    assert rank_distinct_body["disposition"] == "DISTINCT"
    assert rank_distinct_body["decision_basis"] == (
        "exact_distinctness_obstruction")
    rank_scope = V2.build_selected_scope(
        rank_distinct_body["subjects"])
    rank_classes = tuple(
        (subject["subject_key"],)
        for subject in rank_distinct_body["subjects"])
    rank_partition = V2.build_partition(
        rank_scope, rank_classes, (rank_distinct,))
    assert rank_partition["canonical_identity"]["payload"][
        "class_count"] == 2
    assert V2.plan_selected_partition(
        rank_distinct_body["subjects"], (rank_distinct,))["partition"] == rank_partition

    subject_c = V2.unclassified_comparison_subject(
        category_level="F",
        categorical_profile="fusion-category@v1",
        mathematical_ruleset="equivalence@v1",
        presentation=refs["presentation-c"],
        local_validity_evidence=refs["local-validity-a"])
    anchor = min((subject_a, subject_b), key=lambda row: row["subject_key"])
    distinct = V2._assemble_pair_disposition_candidate(
        anchor, subject_c,
        disposition="DISTINCT",
        decision_basis="exact_distinctness_obstruction",
        assurance_profile="exact-pair-obstruction@candidate-v1",
        terminal_evidence=(refs["distinct-obstruction"],))
    indeterminate = V2.assemble_indeterminate_pair_candidate(
        subject_b, subject_c,
        assurance_profile="incomplete-pair-search@candidate-v1",
        nonterminal_support=(refs["nonterminal-support"],),
        nonterminal_reason="search did not establish either terminal proposition")
    assert indeterminate["canonical_identity"]["payload"][
        "indeterminate_blocks_required_terminal_use"] is True
    rejects(
        lambda: V2._assemble_pair_disposition_candidate(
            subject_a, subject_b,
            disposition="DISTINCT",
            decision_basis="exact_distinctness_obstruction",
            assurance_profile="exact-pair-obstruction@candidate-v1",
            terminal_evidence=(refs["distinct-obstruction"],)),
        "distinctness against equal stable identity")
    rejects(
        lambda: V2.assemble_indeterminate_pair_candidate(
            subject_a, subject_c,
            assurance_profile="incomplete-pair-search@candidate-v1"),
        "indeterminate pair without nonterminal support")

    colliding_subject = copy.deepcopy(anchor)
    colliding_subject["presentation"] = (
        refs["presentation-b"]
        if anchor["presentation"] != refs["presentation-b"]
        else refs["presentation-a"])
    colliding_keyless = copy.deepcopy(colliding_subject)
    colliding_keyless.pop("subject_key")
    original_subject_key = V2._subject_key

    def force_subject_address_collision(keyless):
        if keyless == colliding_keyless:
            return anchor["subject_key"]
        return original_subject_key(keyless)

    collision_scope = V2.build_selected_scope((anchor, subject_c))
    collision_classes = (
        (anchor["subject_key"],), (subject_c["subject_key"],))
    try:
        V2._subject_key = force_subject_address_collision
        colliding_pair = V2._assemble_pair_disposition_candidate(
            colliding_subject, subject_c,
            disposition="DISTINCT",
            decision_basis="exact_distinctness_obstruction",
            assurance_profile="exact-pair-obstruction@candidate-v1",
            terminal_evidence=(refs["distinct-obstruction"],))
        raises_identity_collision(
            lambda: V2.build_partition(
                collision_scope, collision_classes, (colliding_pair,)),
            "pair subject versus selected-scope subject")
        raises_identity_collision(
            lambda: V2.plan_selected_partition((anchor, subject_c), (colliding_pair,)),
            "planner pair subject versus selected-scope subject")
    finally:
        V2._subject_key = original_subject_key

    matrix_a = V2.unclassified_comparison_subject(
        category_level="F",
        categorical_profile="fusion-category-genuine-multiplicity@v1",
        mathematical_ruleset="equivalence@v2",
        presentation=refs["matrix-a"],
        local_validity_evidence=refs["local-validity-a"])
    matrix_b = V2.unclassified_comparison_subject(
        category_level="F",
        categorical_profile="fusion-category-genuine-multiplicity@v1",
        mathematical_ruleset="equivalence@v2",
        presentation=refs["matrix-b"],
        local_validity_evidence=refs["local-validity-b"])
    matrix_miss = V2.assemble_indeterminate_pair_candidate(
        matrix_a, matrix_b,
        assurance_profile="matrix-equivalence-v2-incomplete-search@candidate-v1",
        nonterminal_support=(refs["nonterminal-support"],),
        nonterminal_reason="no complete equivalence witness or obstruction")
    for subject in matrix_miss["canonical_identity"]["payload"]["subjects"]:
        assert subject["category_identity"] is None
        assert subject["subject_address_has_category_identity_authority"] is False

    scope = V2.build_selected_scope((subject_c, subject_b, subject_a))
    assert scope == V2.build_selected_scope((subject_a, subject_c, subject_b))
    class_ab = sorted((subject_a["subject_key"], subject_b["subject_key"]))
    class_c = [subject_c["subject_key"]]

    def force_partition_collision(left, right, label, *, streaming=False):
        if label == "partition stable category identity":
            raise CI.IdentityCollisionError(
                "adversarial partition-address collision control")
        return original_same_identity(
            left, right, label, streaming=streaming)

    try:
        V2.RECORD_ENGINE.same_identity = force_partition_collision
        raises_identity_collision(
            lambda: V2.build_partition(
                scope, (class_c, class_ab), (distinct, equivalent)),
            "selected-scope partition")
    finally:
        V2.RECORD_ENGINE.same_identity = original_same_identity
    partition = V2.build_partition(
        scope, (class_c, class_ab), (distinct, equivalent))
    assert partition == V2.build_partition(
        scope, (class_ab, class_c), (equivalent, distinct))
    V2.validate_partition_with_dependencies(
        partition, scope, (equivalent, distinct))
    partition_body = partition["canonical_identity"]["payload"]
    assert partition_body["domain_cover_established"] is False
    assert partition_body["census_established"] is False
    assert all(
        partition_body[field] is False
        for field in V2._FALSE_AUTHORITY_FIELDS)
    assert V2.loads_partition(CI.canonical_bytes(partition)) == partition

    rejects(
        lambda: V2.build_partition(
            scope, (class_ab,), (equivalent,)),
        "partition omitted a selected-scope member")
    rejects(
        lambda: V2.build_partition(
            scope, (class_ab, [subject_b["subject_key"],
                               subject_c["subject_key"]]),
            (equivalent, distinct)),
        "partition repeated a selected-scope member")
    rejects(
        lambda: V2.build_partition(
            scope, ([subject_a["subject_key"]],
                    [subject_b["subject_key"]], class_c),
            (distinct,)),
        "partition lacks equivalence or complete anchor distinctness")
    rejects(
        lambda: V2.build_partition(
            scope, (class_ab, class_c),
            (equivalent, distinct, indeterminate)),
        "partition retained an indeterminate pair")
    rejects(lambda: V2.plan_selected_partition(
        (subject_a, subject_b, subject_c), (indeterminate,)),
        "planner cannot turn a nonterminal miss into distinctness")

    pair_occurrences = V2.artifact_occurrences(matrix_miss)
    assert any(row.role == "pair_nonterminal_support"
               for row in pair_occurrences)
    assert all(
        isinstance(row.reference, dict) and
        row.reference.get("schema") == CONTRACT.ARTIFACT_REFERENCE_SCHEMA
        for row in pair_occurrences)

    print(
        "solver_verifier_category_v2_candidate_test: exact source closure, "
        "F/R membership, classified and unclassified pair subjects, "
        "collision quarantine, three-valued disposition, finite scope, "
        "spanning partition proofs, deterministic sparse pair planning, "
        "and no release/census/current/writer/product authority passed")


if __name__ == "__main__":
    main()
