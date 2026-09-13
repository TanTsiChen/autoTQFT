"""Pair/partition controls and read-only pre-cut membership qualification."""

import argparse
import copy
import hashlib
from pathlib import Path
import subprocess
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
import kb_identity_v2 as K2
import solver_verifier_category_v2_candidate as V2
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


def _remint(document, change):
    schema = document["schema"]
    body = copy.deepcopy(document["canonical_identity"]["payload"])
    change(body)
    return V2._document(schema, V2._mint(schema, body))


def _vec_identity(level="F", f_signature="[]", r_signature="[]"):
    kwargs = {"canonical_f_orbit_signature": f_signature}
    if level == "R":
        kwargs["canonical_joint_fr_orbit_signature"] = r_signature
    return K2.mint_spine_identity(
        level, ["1"], "1", [["1", "1", "1", 1]], **kwargs)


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
    refs = {name: _artifact(name)[0] for name in (
        "presentation-a", "presentation-b", "presentation-c", "matrix-a", "matrix-b",
        "terminal-witness", "distinct-obstruction", "nonterminal-support",
        "local-validity-a", "local-validity-b")}
    # Typed stable-subject stubs exercise collision and partition semantics.
    # They are not fresh membership records or mathematical proof.
    subjects = []
    for name in ("presentation-a", "presentation-b"):
        keyless = dict(schema=V2.COMPARISON_SUBJECT_SCHEMA,
            subject_kind="stable_category_membership_candidate", category_level="F",
            categorical_profile="fusion-category@v1", mathematical_ruleset="equivalence@v1",
            presentation=refs[name],
            membership={**_artifact("membership-" + name)[0], "artifact_schema": V2.MEMBERSHIP_SCHEMA},
            category_identity=_vec_identity(), local_validity_evidence=None,
            stable_category_identity_available_candidate=True,
            subject_address_has_category_identity_authority=False)
        subjects.append({**keyless, "subject_key": V2._subject_key(keyless)})
    subject_a, subject_b = subjects
    equivalent = V2._assemble_pair_disposition_candidate(
        subject_b, subject_a, disposition="EQUIVALENT",
        decision_basis="complete_candidate_identity_invariant",
        assurance_profile="complete-sp2-identity-invariant@candidate-v1",
        terminal_evidence=(refs["terminal-witness"],))
    assert equivalent == V2._assemble_pair_disposition_candidate(
        subject_a, subject_b, disposition="EQUIVALENT",
        decision_basis="complete_candidate_identity_invariant",
        assurance_profile="complete-sp2-identity-invariant@candidate-v1",
        terminal_evidence=(refs["terminal-witness"],))
    original_compare_identity = CI.compare_identity_for_write

    def force_equal_address_collision(left, right, *, streaming=False):
        if left["id"] == right["id"]:
            raise CI.IdentityCollisionError("adversarial equal-address collision")
        return original_compare_identity(left, right, streaming=streaming)

    with patch.object(CI, "compare_identity_for_write", force_equal_address_collision):
        raises_identity_collision(
            lambda: V2._assemble_pair_disposition_candidate(
                subject_a, subject_b, disposition="EQUIVALENT",
                decision_basis="complete_candidate_identity_invariant",
                assurance_profile="complete-sp2-identity-invariant@candidate-v1",
                terminal_evidence=(refs["terminal-witness"],)),
            "stable identity envelope comparison")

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

    original_same_identity = V2._collision_checked_identity_equal

    def force_partition_collision(left, right, label):
        if label == "partition stable category identity":
            raise CI.IdentityCollisionError(
                "adversarial partition-address collision control")
        return original_same_identity(left, right, label)

    try:
        V2._collision_checked_identity_equal = force_partition_collision
        raises_identity_collision(
            lambda: V2.build_partition(
                scope, (class_c, class_ab), (distinct, equivalent)),
            "selected-scope partition")
    finally:
        V2._collision_checked_identity_equal = original_same_identity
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
        "solver_verifier_category_v2_candidate_test: classified and unclassified pair subjects, "
        "collision quarantine, three-valued disposition, finite scope, "
        "spanning partition proofs, deterministic sparse pair planning, "
        "and no release/census/current/writer/product authority passed")


def qualify_recorded_memberships(path):
    """Read pre-cut records and adverse joins without a producer or process."""
    raw = Path(path).read_bytes()
    documents = CI.loads_exact_json(raw.decode("utf-8"))
    evidence = {d["evidence_manifest_id"]: d for d in documents if d["schema"] == V2.EVIDENCE_SCHEMA}
    members = {d["membership_id"]: d for d in documents if d["schema"] == V2.MEMBERSHIP_SCHEMA}
    assert evidence and members
    with patch.object(subprocess, "run", side_effect=AssertionError("reader launched algebra")), \
            patch.object(subprocess, "Popen", side_effect=AssertionError("reader launched a process")):
        for document in evidence.values():
            assert V2.loads_evidence_manifest(CI.canonical_bytes(document)) == document
            rejects(lambda: V2.loads_evidence_manifest(CI.canonical_bytes(document) + b"\n"),
                    "noncanonical historical evidence")
            changed = _remint(document, lambda body: body.__setitem__("released_authority", True))
            rejects(lambda: V2.validate_evidence_manifest(changed), "historical evidence gained authority")
        saw_r = False
        for document in members.values():
            assert V2.loads_membership(CI.canonical_bytes(document)) == document
            body = document["canonical_identity"]["payload"]
            manifest = evidence[body["candidate_evidence_manifest"]["artifact_id"]]
            parent = (members[body["fusion_parent_membership"]["artifact_id"]]
                      if body["category_level"] == "R" else None)
            V2.validate_membership_with_dependencies(document, manifest, fusion_parent=parent)
            V2._validate_comparison_subject(V2.comparison_subject_from_membership(document))
            substituted = _remint(document, lambda body: body.__setitem__(
                "candidate_membership_evidence", body["presentation"]))
            rejects(lambda: V2.validate_membership_with_dependencies(substituted, manifest, parent),
                    "historical membership role substitution")
            if parent is not None:
                saw_r = True
                rejects(lambda: V2.validate_membership_with_dependencies(document, manifest),
                        "historical R membership lost F parent")
                wrong = _remint(parent, lambda body: body.__setitem__(
                    "category_identity", _vec_identity(f_signature="[1]")))
                rejects(lambda: V2.validate_membership_with_dependencies(document, manifest, wrong),
                        "historical R membership changed F parent")
        assert saw_r and Path(path).read_bytes() == raw
    print("CATEGORY_V2_RECORDED_READ_PASS manifests=%d memberships=%d no_process=true" %
          (len(evidence), len(members)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recorded-memberships")
    args = parser.parse_args()
    main()
    if args.recorded_memberships:
        qualify_recorded_memberships(args.recorded_memberships)
