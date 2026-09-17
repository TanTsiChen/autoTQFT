"""Complete classified/unclassified pair, scope and partition controls."""

from autotqft.identity import spine as SPINE
import copy
import hashlib
import argparse
import os
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
import solver_verifier_category_v2_candidate as V2
from autotqft.evidence import reference as REFERENCE
from autotqft.verification.receipt import ReceiptEvidence
import solver_verifier_equivalence_executor as PAIR
from autotqft.verification import closed_object as OBJECT
from autotqft.verification import receipt as RECEIPT
import solver_verifier_solution_domain as DOMAIN
from autotqft.evidence import cyclic_near_group as CYCLIC, files as FILES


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
    reference = REFERENCE.build(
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
    return SPINE.mint_spine_identity(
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
        return V2.assemble_pair_disposition_candidate(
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
    # A non-anchor predecessor still spans the class; with several eligible
    # edges the canonical first endpoint wins regardless of input order.
    chain = [pair(i, i + 1, "EQUIVALENT") for i in range(3)]
    chain.append(pair(0, 3, "EQUIVALENT"))
    plan = V2.plan_selected_partition(subjects[:4], reversed(chain))
    assert plan["status"] == "COMPLETE" and len(plan["classes"]) == 1
    assert plan["required_pair_dispositions"] == tuple(chain[i] for i in (0, 1, 3))
    assert V2.plan_selected_partition(reversed(subjects[:4]), chain) == plan
    # An equivalence path through a later subject already proves the missing
    # early pair. Never launch another C7 call merely because of subject order.
    bridge = [pair(0, 2, "EQUIVALENT"), pair(1, 2, "EQUIVALENT")]
    plan = V2.plan_selected_partition(subjects[:3], bridge)
    assert plan["status"] == "COMPLETE" and plan["next_pair"] is None
    assert plan["classes"] == (tuple(s["subject_key"] for s in subjects[:3]),)
    assert plan["required_pair_dispositions"] == tuple(bridge)
    assert V2.validate_partition_with_dependencies(
        plan["partition"], plan["selected_scope"], bridge) == plan["partition"]
    assert V2.plan_selected_partition(reversed(subjects[:3]), reversed(bridge)) == plan
    rejects(lambda: V2.plan_selected_partition(subjects[:3],
        [*bridge, pair(0, 1, "DISTINCT")]), "distinct pair contradicts later-vertex path")
    pending = V2.plan_selected_partition(subjects[:5],
        [pair(0, 4, "EQUIVALENT"), pair(2, 4, "EQUIVALENT")])
    assert pending["next_pair"] == (subjects[0], subjects[1])
    assert pending["processed_member_count"] == 3  # Whole component, not prefix.
    assert pending["partition"] is None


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
    equivalent = V2.assemble_pair_disposition_candidate(
        subject_b, subject_a, disposition="EQUIVALENT",
        decision_basis="complete_candidate_identity_invariant",
        assurance_profile="complete-sp2-identity-invariant@candidate-v1",
        terminal_evidence=(refs["terminal-witness"],))
    assert equivalent == V2.assemble_pair_disposition_candidate(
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
            lambda: V2.assemble_pair_disposition_candidate(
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
    distinct = V2.assemble_pair_disposition_candidate(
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
        lambda: V2.assemble_pair_disposition_candidate(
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
        colliding_pair = V2.assemble_pair_disposition_candidate(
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
        row.reference.get("schema") == REFERENCE.SCHEMA
        for row in pair_occurrences)

    print(
        "solver_verifier_category_v2_candidate_test: classified and unclassified pair subjects, "
        "collision quarantine, three-valued disposition, finite scope, "
        "spanning partition proofs, deterministic sparse pair planning, "
        "and no release/census/current/writer/product authority passed")


HERE = Path(__file__).resolve().parent


def qualify_theorem_partition(source_parents, output_root, *, expected_classes):
    """Actual complete parents, fresh premises, typed pairs and retained partition.

    Caller ordinals identify this selected input only, not a family census.
    No native result is mocked for the positive partition. Adverse archive
    controls deliberately remint hash-consistent but semantically false pairs.
    """
    source_parents = tuple(source_parents)
    output = Path(output_root)
    output.mkdir(exist_ok=False)
    members = [V2.unclassified_comparison_subject(
        category_level="F", categorical_profile="fusion_category",
        mathematical_ruleset=V2.CYCLIC_THEOREM_RULESET,
        presentation=execution.receipt["body"]["subject"],
        local_validity_evidence=RECEIPT.document_reference(execution.receipt, primary_only=False))
        for _, execution in source_parents]
    scope = V2.build_selected_scope(members)
    assert len(members) >= 2
    archive = output / "archive"
    with patch.object(V2.SOURCE_PARENT, "replay_source_parent",
            side_effect=AssertionError("incomplete scope reached native mathematics")):
        for invalid in (source_parents[:-1], source_parents + source_parents[:1],
                [(raw, {}) for raw, _ in source_parents]):
            _must_fail(lambda: V2.archive_cyclic_theorem_partition(scope, invalid, archive))
        wrong = copy.deepcopy(members)
        for subject in wrong:
            subject["mathematical_ruleset"] = "equivalence@v2"
            keyless = {k: v for k, v in subject.items() if k != "subject_key"}
            subject["subject_key"] = V2._subject_key(keyless)
        wrong_scope = V2.build_selected_scope(wrong)
        _must_fail(lambda: V2.archive_cyclic_theorem_partition(wrong_scope, source_parents, archive))
        repeated = V2.unclassified_comparison_subject(
            category_level="F", categorical_profile="fusion_category",
            mathematical_ruleset=V2.CYCLIC_THEOREM_RULESET,
            presentation=members[0]["presentation"],
            local_validity_evidence=members[1]["local_validity_evidence"])
        _must_fail(lambda: V2.build_selected_scope([*members, repeated]))
    checks = []
    original = V2.SOURCE_PARENT.replay_source_parent

    def observed(raw, execution, **kwargs):
        print("THEOREM_PARENT_STARTED ordinal=%d total=%d" % (len(checks) + 1, len(members)), flush=True)
        report = original(raw, execution, **kwargs)
        checks.append(report)
        print("THEOREM_PARENT_RETURNED ordinal=%d total=%d" % (len(checks), len(members)), flush=True)
        return report

    with patch.object(V2.SOURCE_PARENT, "replay_source_parent", side_effect=observed), \
            patch.object(PAIR, "execute_exact_matrix_presentation_pair", side_effect=AssertionError("C7 solve")), \
            patch.object(V2.PAIR, "replay_proved_pair", side_effect=AssertionError("C7 replay")), \
            patch.object(OBJECT, "execute_closed_presentation", side_effect=AssertionError("parent reverify")):
        result = V2.archive_cyclic_theorem_partition(scope, source_parents, archive)
    assert len(checks) == len(members)
    assert len({row["subject"]["artifact_id"] for row in checks}) == len(members)
    partition = result["partition"]
    body = partition["canonical_identity"]["payload"]
    ordinals = {member["subject_key"]: i for i, member in enumerate(members, 1)}
    classes = sorted(sorted(ordinals[key] for key in group["member_subject_keys"])
                     for group in body["classes"])
    assert classes == sorted(sorted(group) for group in expected_classes)
    nclasses = len(classes)
    assert body["pair_proof_count"] == len(members) - nclasses + nclasses * (nclasses - 1) // 2
    assert body["scope_member_count"] == len(members)
    assert body["indeterminate_residual_count"] == 0
    assert not body["domain_cover_established"] and not body["census_established"]
    pairs = result["pair_dispositions"]
    assert {pair["canonical_identity"]["payload"]["assurance_profile"] for pair in pairs} == {
        V2.CYCLIC_THEOREM_ASSURANCE}
    assert sum(p["canonical_identity"]["payload"]["disposition"] == "EQUIVALENT" for p in pairs) == len(members) - nclasses
    profiles = tuple(sorted({m["presentation"]["artifact_schema"] for m in members}))
    manifest_id = result["archive_result"]["manifest_id"]
    options = dict(subject_schemas=profiles, theorem_pairs=True)
    with patch.object(subprocess, "run", side_effect=AssertionError("recorded read invoked process")), \
            patch.object(V2.SOURCE_PARENT, "replay_source_parent", side_effect=AssertionError("premise reexecute")), \
            patch.object(OBJECT, "_implementation_snapshot", side_effect=AssertionError("current-source lock")):
        reopened = V2.reopen_terminal_partition_archive(archive, manifest_id, **options)
        assert reopened["partition"] == partition and reopened["selected_scope"] == scope
        assert reopened["pair_dispositions"] == pairs
        _must_fail(lambda: V2.reopen_terminal_partition_archive(archive, manifest_id, subject_schemas=profiles))
        resolved = result["resolved_closure"]
        assignments = tuple((resolved.artifact_reference(key), resolved.artifact_bytes(key))
            for key in resolved.artifact_ids if resolved.artifact_reference(key)["artifact_schema"] not in {
                V2.PARTITION_SCHEMA, V2.SCOPE_SCHEMA, V2.PAIR_SCHEMA,
                V2.CLOSURE.PROFILE_REGISTRY_SCHEMA})
        adapted = [dict(pair_disposition=p, source_artifact_assignments=assignments,
            theorem_premise_assignments=()) for p in pairs]
        keys = [group["member_subject_keys"] for group in body["classes"]]
        assert V2.build_terminal_partition_closure(adapted, keys,
            selected_scope=scope, **options)["partition"] == partition
        _must_fail(lambda: V2.build_terminal_partition_closure(adapted[:-1], keys,
            selected_scope=scope, **options))
        for mode in ("opposite-conclusion", "missing-premise", "matrix-assurance"):
            changed = copy.deepcopy(adapted)
            pair_body = changed[0]["pair_disposition"]["canonical_identity"]["payload"]
            if mode == "opposite-conclusion":
                pair_body["disposition"] = "DISTINCT" if pair_body["disposition"] == "EQUIVALENT" else "EQUIVALENT"
                pair_body["decision_basis"] = "exact_equivalence_witness" if pair_body["disposition"] == "EQUIVALENT" else "exact_distinctness_obstruction"
            elif mode == "missing-premise":
                pair_body["terminal_evidence"] = pair_body["terminal_evidence"][:1]
            else:
                pair_body["assurance_profile"] = "matrix-pair-proved-parent-persisted-replay@v1"
            replacement = V2.assemble_pair_disposition_candidate(*pair_body["subjects"],
                **{key: pair_body[key] for key in ("disposition", "decision_basis", "assurance_profile", "terminal_evidence")})
            changed[0]["pair_disposition"] = replacement
            _must_fail(lambda: V2.build_terminal_partition_closure(changed, keys,
                selected_scope=scope, **options))
        if nclasses > 1:
            # A fully consistent one-class graph still cannot make source-distinct
            # categories equivalent. The failure must be in the theorem consumer.
            refs = {report["subject"]["artifact_id"]: REFERENCE.build(
                "cyclic-source-parent-sha256-" + V2.hashlib.sha256(CI.canonical_bytes(report)).hexdigest(),
                V2.SOURCE_PARENT.PROFILE, CI.canonical_bytes(report)) for report in checks}
            false_pairs = [V2.assemble_pair_disposition_candidate(members[0], member,
                disposition="EQUIVALENT", decision_basis="exact_equivalence_witness",
                assurance_profile=V2.CYCLIC_THEOREM_ASSURANCE,
                terminal_evidence=(refs[members[0]["presentation"]["artifact_id"]],
                    refs[member["presentation"]["artifact_id"]])) for member in members[1:]]
            one_class = [[m["subject_key"] for m in members]]
            V2.build_partition(scope, one_class, false_pairs)
            false_adapted = [dict(pair_disposition=p, source_artifact_assignments=assignments,
                theorem_premise_assignments=()) for p in false_pairs]
            try:
                V2.build_terminal_partition_closure(false_adapted, one_class,
                    selected_scope=scope, **options)
            except V2.CategoryV2CandidateRejected as exc:
                assert "theorem pair contradicts" in str(exc)
            else:
                raise AssertionError("hash-consistent false theorem partition was accepted")
        for report in checks:
            execution = next(e for _, e in source_parents if e.receipt["body"]["subject"] == report["subject"])
            raw = next(raw for raw, e in source_parents if e is execution)
            changed = copy.deepcopy(report)
            changed["check"]["metric_blocks_checked"] = True
            _must_fail(lambda: V2.SOURCE_PARENT.validate_recorded_source_parent(raw, execution, changed))
        first = next((archive / "objects").iterdir())
        original_bytes = first.read_bytes()
        first.write_bytes(original_bytes + b"x")
        _must_fail(lambda: V2.reopen_terminal_partition_archive(archive, manifest_id, **options))
        first.write_bytes(original_bytes)
        assert V2.reopen_terminal_partition_archive(archive, manifest_id, **options)["partition"] == partition
    print("COMPLETE_THEOREM_PARTITION_PASS parents=%d classes=%d pair_proofs=%d premise_entry_calls=%d" %
        (len(members), nclasses, body["pair_proof_count"], len(checks)), flush=True)
    return result


def _must_fail(callback):
    try:
        callback()
    except (OSError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("expected survivor pair boundary rejection")


def _verified_root(parent, name, presentation):
    raw = CI.canonical_bytes(presentation)
    reference = REFERENCE.build(
        "cyclic-near-group-complete-nf-sha256-" + hashlib.sha256(raw).hexdigest(),
        V2.COMPLETE_NF_SUBJECT_SCHEMA, raw)
    execution = OBJECT.execute_closed_presentation(
        reference, raw, "fusion_category")
    assert execution.receipt["body"]["outcome"] == "PROVED"
    root = parent / name
    OBJECT.persist_closed_execution(execution, root)
    return root, execution.receipt


def _pair_inputs(left_root, right_root):
    parents = [OBJECT.reopen_closed_execution(root) for root in (left_root, right_root)]
    members = [dict(subject_reference=e.receipt["body"]["subject"],
        subject_bytes=e.artifact_bytes(e.receipt["body"]["subject"]["artifact_id"]),
        receipt=e.receipt) for e in parents]
    family = DOMAIN.build_frozen_parent_family("fusion-category-validity@v1", members)
    resolved = DOMAIN.resolve_frozen_parent_family(family,
        subject_bytes_by_id={m["subject_reference"]["artifact_id"]: m["subject_bytes"] for m in members},
        receipt_bytes_by_id={m["receipt"]["receipt_id"]: CI.canonical_bytes(m["receipt"]) for m in members})
    execution = PAIR.execute_exact_matrix_presentation_pair(resolved, *resolved.member_ids, "fusion_category")
    raws = {}
    for parent in parents:
        for key in parent.artifact_ids:
            raw = parent.artifact_bytes(key)
            assert raws.setdefault(key, raw) == raw
    for key in execution.artifact_ids:
        raw = execution.artifact_bytes(key)
        assert raws.setdefault(key, raw) == raw
    pair_ref = execution.receipt["body"]["subject"]
    pair = PAIR.loads_exact_presentation_pair(raws[pair_ref["artifact_id"]])
    refs = RECEIPT.artifact_references(execution.receipt)
    kernel_ref = next(ref for ref in refs.values() if ref["artifact_schema"] == PAIR.MATRIX_KERNEL_SCHEMA)
    return dict(execution=execution, raws=raws, pair=pair,
        kernel=CI.loads_exact_json(raws[kernel_ref["artifact_id"]].decode()))


def _pair_materials(parent, result):
    endpoints = []
    for member in result["pair"]["body"]["members"]:
        endpoints.append(dict(presentation_raw=result["raws"][member["subject"]["artifact_id"]], presentation_reference=member["subject"],
            parent_receipt_raw=result["raws"][member["parent_receipt"]["artifact_id"]]))
    return dict(pair=result["pair"], candidate=endpoints[0], reference=endpoints[1])


def _exercise_pair_family_join(result):
    """A valid pair cannot claim membership in a reminted singleton family."""
    member = result["pair"]["body"]["members"][0]
    family = DOMAIN.build_frozen_parent_family(
        result["pair"]["body"]["member_proposition_profile"], [dict(
            subject_reference=member["subject"],
            subject_bytes=result["raws"][member["subject"]["artifact_id"]],
            receipt=RECEIPT.loads_exact_document(
                result["raws"][member["parent_receipt"]["artifact_id"]], primary_only=False))])
    family_raw = CI.canonical_bytes(family)
    family_ref = REFERENCE.build(family["manifest_id"], DOMAIN.FAMILY_SCHEMA, family_raw)
    pair = copy.deepcopy(result["pair"])
    old_family_ref = pair["body"]["frozen_parent_family"]
    pair["body"]["frozen_parent_family"] = family_ref
    pair["pair_id"] = PAIR._pair_id(pair["body"])
    pair_raw = CI.canonical_bytes(pair)
    PAIR.loads_exact_presentation_pair(pair_raw)
    pair_ref = REFERENCE.build(pair["pair_id"], PAIR.PAIR_SCHEMA, pair_raw)
    kernel = copy.deepcopy(result["kernel"])
    kernel["evidence"].update(PAIR.matrix_parent_evidence(pair))
    kernel_ref, kernel_raw = PAIR._matrix_kernel_reference(kernel)
    body = copy.deepcopy(result["execution"].receipt["body"])
    replacements = {old_family_ref["artifact_id"]: family_ref,
        body["subject"]["artifact_id"]: pair_ref,
        PAIR._matrix_kernel_reference(result["kernel"])[0]["artifact_id"]: kernel_ref}
    for row in body["execution_trace"]:
        row["evidence_artifacts"] = [replacements.get(ref["artifact_id"], ref)
                                     for ref in row["evidence_artifacts"]]
    body["subject"] = pair_ref
    receipt = RECEIPT.build_equivalence_certificate_receipt(**{
        key: body[key] for key in (
            "verification_scope", "subject", "proposition_profile",
            "verification_route_profile", "runtime_contract", "implementation",
            "component_closure", "parent_receipt_ids", "predicate_plan",
            "execution_trace", "outcome", "fresh_process")})
    raws = dict(result["raws"])
    for ref, raw in ((family_ref, family_raw), (pair_ref, pair_raw), (kernel_ref, kernel_raw)):
        raws[ref["artifact_id"]] = raw
    forged = ReceiptEvidence(receipt, raws.items())
    options = dict(julia_bin="unused", julia_project="unused")
    parent = RECEIPT.loads_exact_document(raws[member["parent_receipt"]["artifact_id"]], primary_only=False)
    unrelated = ReceiptEvidence(parent, raws.items())
    with patch.object(PAIR, "replay_proved_pair",
                      side_effect=AssertionError("non-pair reached exact replay")):
        _must_fail(lambda: V2.adapt_matrix_pair_execution(unrelated, raws, **options))
    with patch.object(PAIR, "replay_proved_pair", side_effect=RuntimeError("reached replay")):
        try:
            V2.adapt_matrix_pair_execution(result["execution"], result["raws"], **options)
        except RuntimeError as exc:
            assert str(exc) == "reached replay"
        else:
            raise AssertionError("valid pair did not reach the fresh exact replay")
    with patch.object(PAIR, "replay_proved_pair",
                      side_effect=AssertionError("wrong family reached exact replay")):
        try:
            V2.adapt_matrix_pair_execution(forged, raws, **options)
        except V2.CategoryV2CandidateRejected as exc:
            assert "frozen family membership" in str(exc)
        else:
            raise AssertionError("self-consistent wrong family was accepted")


def qualify_public_z5(public_root, historical_root, output_root):
    """Real complete Z5 public/recorded parents through C7 and selected partition.

    This qualification uses the general owners directly. It does not generate
    a legacy verification envelope or close the ten-member Z5 inventory.
    """
    public_root, output = Path(public_root), Path(output_root)
    identity = CYCLIC.reopen(public_root)
    current = OBJECT.reopen_closed_execution(public_root / "verification")
    historical = OBJECT.reopen_closed_execution(historical_root)
    historical_ref = historical.receipt["body"]["subject"]
    members = [dict(subject_reference=historical_ref,
        subject_bytes=historical.artifact_bytes(historical_ref["artifact_id"]),
        receipt=historical.receipt), dict(
        subject_reference=identity["subject"],
        subject_bytes=(public_root / "spec.json").read_bytes(),
        receipt=current.receipt)]
    specs = [CI.loads_exact_json(m["subject_bytes"].decode()) for m in members]
    assert all((len(s["N"]), len(s["F"]), len(s["R"])) == (41, 1497, 0)
               for s in specs)
    assert {k: v for k, v in specs[0].items() if k not in ("cat", "ring")} == {
        k: v for k, v in specs[1].items() if k not in ("cat", "ring")}
    family = DOMAIN.build_frozen_parent_family(
        "fusion-category-validity@v1", members)
    resolved = DOMAIN.resolve_frozen_parent_family(
        family,
        subject_bytes_by_id={m["subject_reference"]["artifact_id"]:
                             m["subject_bytes"] for m in members},
        receipt_bytes_by_id={m["receipt"]["receipt_id"]:
                            CI.canonical_bytes(m["receipt"]) for m in members})
    execution = PAIR.execute_exact_matrix_presentation_pair(
        resolved, *resolved.member_ids, "fusion_category")
    assert execution.receipt["body"]["outcome"] == "PROVED"
    raws = {key:historical.artifact_bytes(key) for key in historical.artifact_ids}
    for key in current.artifact_ids:
        raw = current.artifact_bytes(key)
        assert raws.setdefault(key, raw) == raw
    adapted = V2.adapt_matrix_pair_execution(execution, raws,
        julia_bin=os.environ["JULIA_BIN"], julia_project=os.environ["JULIA_VERIFY_PROJECT"])
    output.mkdir()
    disposition = adapted["pair_disposition"]
    subjects = disposition["canonical_identity"]["payload"]["subjects"]
    assert disposition["canonical_identity"]["payload"]["disposition"] == "EQUIVALENT"
    scope = V2.build_selected_scope(subjects)
    partition = V2.build_partition(
        scope, [[s["subject_key"] for s in subjects]], [disposition])
    V2.validate_partition_with_dependencies(partition, scope, [disposition])
    assert partition["canonical_identity"]["payload"]["class_count"] == 1
    planned = V2.plan_selected_partition(subjects, [disposition])
    assert planned["next_pair"] is None
    _must_fail(lambda: V2.build_partition(
        scope, [[s["subject_key"]] for s in subjects], [disposition]))
    for name, document in (("disposition", disposition), ("scope", scope),
                           ("partition", partition)):
        FILES.write_bytes_new(output / (name + ".json"), CI.canonical_bytes(document))
    profiles = tuple(sorted({s["presentation"]["artifact_schema"] for s in subjects}))
    archive = output / "archive"
    archived = V2.archive_terminal_partition_closure(
        [adapted], [[s["subject_key"] for s in subjects]], archive, subject_schemas=profiles)
    assert archived["partition"] == partition
    manifest = archived["archive_result"]["manifest_id"]
    with patch.object(OBJECT, "_run_kernel", side_effect=AssertionError("archive reran algebra")), \
            patch.object(OBJECT, "_implementation_snapshot", side_effect=AssertionError("archive read current code")):
        assert V2.reopen_terminal_partition_archive(
            archive, manifest, subject_schemas=profiles)["partition"] == partition
    for wrong_profiles in ((V2.COMPLETE_NF_SUBJECT_SCHEMA,), ("spec@v3",)):
        _must_fail(lambda: V2.reopen_terminal_partition_archive(
            archive, manifest, subject_schemas=wrong_profiles))
    _exercise_partition_parent_join(output, execution=current)
    print("Z5_PUBLIC_C7_PARTITION_ARCHIVE_PASS parents=2 selected_classes=1 "
          "inventory_partition_closed=false", flush=True)


def _contradictory_execution(execution):
    """Keep the complete hash-consistent positive-receipt/negative-kernel control."""
    receipt = execution.receipt
    old_kernel = next(r for r in RECEIPT.artifact_references(receipt).values()
                      if r["artifact_schema"] == OBJECT.KERNEL_SCHEMA)
    kernel = CI.loads_exact_json(execution.artifact_bytes(old_kernel["artifact_id"]).decode())
    kernel["outcome"] = kernel["fusion"]["outcome"] = "DISPROVED"
    kernel_reference, kernel_raw = OBJECT.kernel_reference(kernel)
    for row in receipt["body"]["execution_trace"]:
        row["evidence_artifacts"] = [kernel_reference if r == old_kernel else r
                                     for r in row["evidence_artifacts"]]
    forged = RECEIPT.build_primary(**{key: receipt["body"][key] for key in (
        "subject", "proposition_profile", "verification_route_profile",
        "runtime_contract", "implementation", "component_closure",
        "predicate_plan", "execution_trace", "outcome")})
    raw = {key:execution.artifact_bytes(key) for key in execution.artifact_ids
           if key not in (receipt["receipt_id"],old_kernel["artifact_id"])}
    forged_raw = CI.canonical_bytes(forged)
    raw[forged["receipt_id"]],raw[kernel_reference["artifact_id"]] = forged_raw,kernel_raw
    return OBJECT.ClosedObjectExecution(forged_raw,raw)


def _exercise_partition_parent_join(parent, verification_root=None, *, execution=None):
    if execution is None:
        execution = OBJECT.reopen_closed_execution(verification_root)
    profiles = (execution.receipt["body"]["subject"]["artifact_schema"],)
    for name, value in (("genuine", execution),
                        ("contradictory", _contradictory_execution(execution))):
        receipt = value.receipt
        reference = RECEIPT.document_reference(receipt, primary_only=False)
        subject = V2.unclassified_comparison_subject(
            category_level="F", categorical_profile="fusion_category",
            mathematical_ruleset="equivalence@v2",
            presentation=receipt["body"]["subject"],
            local_validity_evidence=reference)
        scope = V2.build_selected_scope((subject,))
        partition = V2.build_partition(
            scope, ((subject["subject_key"],),), ())
        references = RECEIPT.artifact_references(receipt)
        references[reference["artifact_id"]] = reference
        assignments = [(ref, value.artifact_bytes(key))
                       for key, ref in references.items()]
        assignments.extend((
            V2._document_assignment(scope),
            V2._document_assignment(partition)))
        registry = V2._category_v2_profile_registry(subject_schemas=profiles)
        output = parent / ("parent-join-" + name)
        result, closure = V2.CLOSURE.publish_archive(
            (V2.partition_reference(partition),), assignments, registry, str(output))
        # Even the contradictory record stays inspectable without new algebra.
        inspected = V2.CLOSURE.load_archive(str(output), result["manifest_id"], registry)
        assert inspected.manifest_id == closure.manifest_id
        if name == "genuine":
            reopened = V2.reopen_terminal_partition_archive(
                output, result["manifest_id"], subject_schemas=profiles)
            assert reopened["partition"] == partition
        else:
            _must_fail(lambda: V2._reopen_partition_closure(inspected, subject_schemas=profiles))
            _must_fail(lambda: V2.reopen_terminal_partition_archive(
                output, result["manifest_id"], subject_schemas=profiles))


def _exercise_partition_pair_join(opened, output):
    """Contradict whole recorded proofs, not merely their outer byte hashes."""
    resolved = opened["resolved_closure"]
    original = {key: (resolved.artifact_reference(key), resolved.artifact_bytes(key))
                for key in resolved.artifact_ids}
    edges = resolved.manifest["body"]["dependency_occurrences"]
    profiles = tuple(sorted({s["presentation"]["artifact_schema"]
        for s in opened["selected_scope"]["canonical_identity"]["payload"]["members"]}))
    registry = V2._category_v2_profile_registry(subject_schemas=profiles)
    cases = ("genuine", "opposite-conclusion", "wrong-assurance", "wrong-ruleset", "missing-result",
             "replay-candidate", "replay-reference", "replay-serialized_result", "replay-proved_parent_pair",
             "result-candidate", "result-reference")
    checked = 0
    with patch.object(subprocess, "run", side_effect=AssertionError("recorded join ran algebra")), \
            patch.object(OBJECT, "_implementation_snapshot", side_effect=AssertionError("current-source lock")):
        for ordinal, source_pair in enumerate(opened["pair_dispositions"]):
            for mode in cases:
                body = copy.deepcopy(source_pair["canonical_identity"]["payload"])
                values = dict(original)
                if mode == "opposite-conclusion":
                    body["disposition"] = "DISTINCT" if body["disposition"] == "EQUIVALENT" else "EQUIVALENT"
                    body["decision_basis"] = ("exact_equivalence_witness" if body["disposition"] == "EQUIVALENT"
                                              else "exact_distinctness_obstruction")
                elif mode == "wrong-assurance":
                    body["assurance_profile"] = "unqualified-pair-route@v1"
                elif mode == "wrong-ruleset":
                    body["subjects"] = [V2.unclassified_comparison_subject(
                        category_level="F", categorical_profile="fusion_category", mathematical_ruleset="unrelated@v1",
                        presentation=s["presentation"], local_validity_evidence=s["local_validity_evidence"])
                        for s in body["subjects"]]
                elif mode == "missing-result":
                    body["terminal_evidence"] = [r for r in body["terminal_evidence"]
                        if r["artifact_schema"] != PAIR.MATRIX_KERNEL_SCHEMA]
                elif mode != "genuine":
                    kind, key = mode.split("-", 1)
                    schema = PAIR.PROVED_PARENT_REPLAY_SCHEMA if kind == "replay" else PAIR.MATRIX_KERNEL_SCHEMA
                    old = next(r for r in body["terminal_evidence"] if r["artifact_schema"] == schema)
                    document = CI.loads_exact_json(values[old["artifact_id"]][1].decode())
                    document["bindings" if kind == "replay" else "subjects"][key]["sha256"] = "0" * 64
                    raw = CI.canonical_bytes(document)
                    ref = REFERENCE.build("partition-join-test-" + _sha256(raw), schema, raw)
                    values[ref["artifact_id"]] = (ref, raw)
                    body["terminal_evidence"] = [ref if r == old else r for r in body["terminal_evidence"]]
                pair = V2.assemble_pair_disposition_candidate(*body["subjects"],
                    **{k: body[k] for k in ("disposition", "decision_basis", "assurance_profile", "terminal_evidence")})
                subjects = pair["canonical_identity"]["payload"]["subjects"]
                scope = V2.build_selected_scope(subjects)
                keys = [s["subject_key"] for s in subjects]
                classes = [keys] if body["disposition"] == "EQUIVALENT" else [[key] for key in keys]
                partition = V2.build_partition(scope, classes, [pair])
                reachable = {row.reference["artifact_id"] for row in V2.artifact_occurrences(pair)}
                while True:
                    more = {e["dependency_artifact_id"] for e in edges if e["dependent_artifact_id"] in reachable}
                    if more <= reachable:
                        break
                    reachable.update(more)
                source_assignments = tuple(values[key] for key in sorted(reachable))
                assignments = (*source_assignments, *(V2._document_assignment(d) for d in (pair, scope, partition)))
                directory = output / ("pair-join-%d-%s" % (ordinal, mode))
                # Every case has a well-formed graph and exact self-consistent
                # bytes. Only the semantic receiving join may reject it.
                result, inspected = V2.CLOSURE.publish_archive(
                    (V2.partition_reference(partition),), assignments, registry, str(directory))
                assert V2.CLOSURE.load_archive(str(directory), result["manifest_id"], registry).manifest_id == inspected.manifest_id
                read = lambda: V2.reopen_terminal_partition_archive(
                    directory, result["manifest_id"], subject_schemas=profiles)
                if mode == "genuine":
                    assert read()["partition"] == partition
                else:
                    _must_fail(read)
                    _must_fail(lambda: V2._reopen_partition_closure(inspected, subject_schemas=profiles))
                if mode != "missing-result":
                    terminal = {r["artifact_schema"]: values[r["artifact_id"]] for r in body["terminal_evidence"]}
                    adapted = dict(pair_disposition=pair, source_artifact_assignments=source_assignments,
                        replay_receipt_assignment=terminal[PAIR.PROVED_PARENT_REPLAY_SCHEMA],
                        matrix_result_projection_assignment=terminal[PAIR.MATRIX_KERNEL_SCHEMA])
                    build = lambda: V2.build_terminal_partition_closure([adapted], classes,
                        subject_schemas=profiles, selected_scope=scope)
                    if mode == "genuine":
                        assert build()["partition"] == partition
                    else:
                        _must_fail(build)
                        refused = output / ("refused-%d-%s" % (ordinal, mode))
                        _must_fail(lambda: V2.archive_terminal_partition_closure([adapted], classes,
                            refused, subject_schemas=profiles, selected_scope=scope))
                        assert not refused.exists()
                checked += 1
    print("RECORDED_MATRIX_PARTITION_JOIN_PASS pairs=%d cases=%d native_calls=0" %
          (len(opened["pair_dispositions"]), checked), flush=True)


def native_partition_controls():
    registry = V2._category_v2_profile_registry()
    assert registry.document["registry_id"] == V2.Z5_CATEGORY_V2_PROFILE_REGISTRY_ID
    for profiles in ((), ("unsupported@v1",), ("spec@v3", "spec@v3")):
        _must_fail(lambda: V2._category_v2_profile_registry(subject_schemas=profiles))
    modern = V2._category_v2_profile_registry(subject_schemas=("spec@v3",))
    assert modern.document["registry_id"] != registry.document["registry_id"]
    assert {row["artifact_schema"] for row in modern.document["body"]["profiles"]} == (
        {row["artifact_schema"] for row in registry.document["body"]["profiles"]} -
        {V2.COMPLETE_NF_SUBJECT_SCHEMA}) | {"spec@v3"}
    if not (os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        raise RuntimeError("native partition controls require a configured exact runtime")
    certificate = CI.loads_exact_json((
        HERE / "fixtures" /
        "a4_neargroup_classification_certificate.json").read_text())
    base = certificate["classes"][0]["representative_spec"]
    left = copy.deepcopy(base)
    right = copy.deepcopy(base)
    left["cat"] = "a4-z5-survivor-pair-control-left"
    right["cat"] = "a4-z5-survivor-pair-control-right"

    with tempfile.TemporaryDirectory() as temporary:
        parent = Path(temporary)
        left_root, left_document = _verified_root(parent, "left", left)
        right_root, right_document = _verified_root(parent, "right", right)
        _exercise_partition_parent_join(parent, left_root)
        result = _pair_inputs(left_root, right_root)
        assert result["execution"].receipt["body"]["outcome"] == "PROVED"
        assert result["kernel"]["outcome"] == "EQUIVALENT"
        assert result["kernel"]["proof_kind"] == "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH"
        _exercise_pair_family_join(result)

        comparison_subjects = {
            member["subject"]["artifact_id"]: V2.unclassified_comparison_subject(
                category_level="F", categorical_profile="fusion_category",
                mathematical_ruleset="equivalence@v2", presentation=member["subject"],
                local_validity_evidence=member["parent_receipt"])
            for member in result["pair"]["body"]["members"]
        }
        original_run = V2.PAIR.subprocess.run
        replay_launches = []
        replay_progress = []

        def observed_run(argv, **kwargs):
            assert kwargs["stderr"] is None
            captured = dict(kwargs)
            captured["stderr"] = subprocess.PIPE
            completed = original_run(argv, **captured)
            replay_launches.append(tuple(argv))
            replay_progress.append(completed.stderr)
            return completed

        V2.PAIR.subprocess.run = observed_run
        try:
            adapted = V2.adapt_matrix_pair_execution(
                result["execution"], result["raws"],
                julia_bin=os.environ["JULIA_BIN"],
                julia_project=os.environ["JULIA_VERIFY_PROJECT"],
            )
        finally:
            V2.PAIR.subprocess.run = original_run
        assert len(replay_launches) == 1
        assert len(replay_launches[0]) == 11
        assert "PERSISTED_PROVED_PARENT_PAIR_REPLAY" in replay_progress[0]
        assert "PERSISTED_BASED_RING_ISOMORPHISM_SEARCH" in replay_progress[0]
        assert "PERSISTED_GAUGE_WITNESS_REPLAY" in replay_progress[0]
        assert '"phase":"MATRIX_PENTAGON"' not in replay_progress[0]
        assert '"phase":"MATRIX_HEXAGON"' not in replay_progress[0]
        pair_body = adapted["pair_disposition"]["canonical_identity"][
            "payload"]
        assert pair_body["disposition"] == "EQUIVALENT"
        assert {
            subject["presentation"]["artifact_id"]: subject
            for subject in pair_body["subjects"]
        } == comparison_subjects
        expected_validity = {
            row["subject"]["artifact_id"]: row["parent_receipt"]
            for row in result["pair"]["body"]["members"]
        }
        assert {
            row["presentation"]["artifact_id"]:
                row["local_validity_evidence"]
            for row in pair_body["subjects"]
        } == expected_validity
        replay_reference, replay_raw = adapted[
            "replay_receipt_assignment"]
        replay = CI.loads_exact_json(replay_raw.decode("utf-8"))
        assert replay_reference["artifact_schema"] == (
            V2.PAIR.PROVED_PARENT_REPLAY_SCHEMA)
        assert replay["schema"] == (
            V2.PAIR.PROVED_PARENT_REPLAY_SCHEMA)
        assert replay["proof_replay"]["proved_parent_receipt_mode"] is True
        assert replay["proof_replay"][
            "repeated_object_verification_skipped"] is True
        assert replay["proof_replay"][
            "proved_parent_pair_validation_independent"] is False
        assert replay["proof_replay"][
            "closed_object_proposition_consumed_from_parent_receipts"] == (
                "fusion-category-validity@v1")
        assert all(
            row["local_validity_evidence"] != replay_reference
            for row in pair_body["subjects"])
        projection_reference, projection_raw = adapted[
            "matrix_result_projection_assignment"]
        assert projection_reference in pair_body["terminal_evidence"]
        proved_parent_pair_reference = result["execution"].receipt["body"]["subject"]
        assert proved_parent_pair_reference in pair_body["terminal_evidence"]
        assert len(pair_body["terminal_evidence"]) == 3
        assert adapted["source_matrix_pair_kernel"] not in pair_body[
            "terminal_evidence"]
        assert adapted["projection_grants_additional_authority"] is False
        projection = CI.loads_exact_json(projection_raw.decode("utf-8"))
        assert projection["outcome"] == "EQUIVALENT"
        assert "proved_parent_receipt_mode" not in projection["evidence"]
        assert "scientific_process_runtime_attested" not in projection[
            "evidence"]
        assert {
            reference["artifact_id"]
            for reference, _raw in adapted[
                "positive_parent_receipt_assignments"]
        } == {
            reference["artifact_id"]
            for reference in expected_validity.values()
        }
        assert proved_parent_pair_reference["artifact_id"] in {
            reference["artifact_id"]
            for reference, _raw in adapted["source_artifact_assignments"]
        }

        materials = _pair_materials(parent, result)
        forged_pair = copy.deepcopy(materials["pair"])
        forged_member = forged_pair["body"]["members"][0]
        forged_parent = copy.deepcopy(forged_member["parent_receipt"])
        forged_parent_id = "verification-receipt-sha256-" + "f" * 64
        forged_parent["artifact_id"] = forged_parent_id
        forged_parent["sha256"] = "f" * 64
        forged_parent["byte_count"] += 1
        forged_member["parent_receipt"] = forged_parent
        forged_member["parent_receipt_id"] = forged_parent_id
        forged_pair["pair_id"] = PAIR._pair_id(forged_pair["body"])
        forged_pair_raw = CI.canonical_bytes(forged_pair)
        PAIR.loads_exact_presentation_pair(forged_pair_raw)
        with patch.object(PAIR.subprocess, "run", side_effect=AssertionError("bad parent must fail before C7")):
            _must_fail(lambda: PAIR.replay_proved_pair(
                forged_pair_raw,
                tuple(materials[key]["presentation_raw"] for key in ("candidate", "reference")),
                projection_raw,
                tuple(materials[key]["parent_receipt_raw"] for key in ("candidate", "reference")),
                julia_bin=os.environ["JULIA_BIN"], julia_project=os.environ["JULIA_VERIFY_PROJECT"]))

        # Retained bytes prove only their selected certificate contract. Reject
        # false terminal, parent, map-count and independence metadata, including
        # booleans masquerading as exact integers, without another native run.
        assert PAIR.loads_proved_parent_replay_receipt_artifact(replay_raw) == replay
        for path, value in (
                (("proposal_terminal_replay_valid",), False),
                (("replayed_pair_outcome",), "DISTINCT"),
                (("proof_replay", "unit_fixing_based_ring_isomorphism_count_recomputed"), True),
                (("proof_replay", "unit_fixing_based_ring_isomorphism_count_recomputed"), 0),
                (("proof_replay", "implementation_independent"), True),
                (("proof_replay", "repeated_object_verification_skipped"), 1),
                (("proof_replay", "closed_object_proposition_consumed_from_parent_receipts"), "not-proved"),
                (("bindings", "candidate", "byte_count"), True),
                (("bindings", "expected_pair_schema"), "unrelated@v1"),
                (("authority", "category_identity"), True)):
            changed = copy.deepcopy(replay)
            target = changed
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
            _must_fail(lambda: PAIR.loads_proved_parent_replay_receipt_artifact(CI.canonical_bytes(changed)))

        rank_distinct = {
            "schema": "spec@v3",
            "indexing": "multiplicity@v2",
            "ring": "Z2_MATRIX_RANK_DISTINCT_CONTROL",
            "cat": "z2-matrix-rank-distinct-control",
            "labels": ["1", "s"],
            "unit": "1",
            "N": [
                ["1", "1", "1", 1],
                ["1", "s", "s", 1],
                ["s", "1", "s", 1],
                ["s", "s", "1", 1],
            ],
            "F": {
                "s|s|s|s|1|1|1|1|1|1": {"rat": [1, 1]},
            },
            "R": {},
            "unrecognised": [],
            "multiplicity_free": True,
        }
        rank_distinct_root, _rank_distinct_document = _verified_root(
            parent, "rank-distinct", rank_distinct)
        equivalent_anchor_id = pair_body["subjects"][0]["presentation"][
            "artifact_id"]
        verified_roots = {
            left_document["body"]["subject"]["artifact_id"]: left_root,
            right_document["body"]["subject"]["artifact_id"]: right_root,
        }
        equivalent_anchor_root = verified_roots[equivalent_anchor_id]
        distinct = _pair_inputs(equivalent_anchor_root, rank_distinct_root)
        assert distinct["kernel"]["outcome"] == "DISTINCT"
        assert distinct["kernel"]["proof_kind"] == "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION"
        distinct_adapted = V2.adapt_matrix_pair_execution(
            distinct["execution"], distinct["raws"],
            julia_bin=os.environ["JULIA_BIN"],
            julia_project=os.environ["JULIA_VERIFY_PROJECT"])
        distinct_body = distinct_adapted[
            "pair_disposition"]["canonical_identity"]["payload"]
        assert distinct_body["disposition"] == "DISTINCT"
        distinct_projection, _distinct_projection_raw = distinct_adapted[
            "matrix_result_projection_assignment"]
        assert distinct_projection in distinct_body["terminal_evidence"]
        equivalent_keys = {
            row["presentation"]["artifact_id"]: row["subject_key"]
            for row in pair_body["subjects"]
        }
        distinct_keys = {
            row["presentation"]["artifact_id"]: row["subject_key"]
            for row in distinct_body["subjects"]
        }
        assert equivalent_keys[equivalent_anchor_id] == distinct_keys[
            equivalent_anchor_id]

        subjects_by_key = {}
        for body in (pair_body, distinct_body):
            for subject in body["subjects"]:
                key = subject["subject_key"]
                prior = subjects_by_key.setdefault(key, subject)
                assert prior == subject
        selected_scope = V2.build_selected_scope(
            tuple(subjects_by_key.values()))
        equivalent_class = [
            subject["subject_key"] for subject in pair_body["subjects"]]
        distinct_only_key = next(
            subject["subject_key"] for subject in distinct_body["subjects"]
            if subject["presentation"]["artifact_id"] !=
                equivalent_anchor_id)
        classes = (equivalent_class, (distinct_only_key,))
        partition = V2.build_partition(
            selected_scope, classes,
            (adapted["pair_disposition"],
             distinct_adapted["pair_disposition"]))
        V2.validate_partition_with_dependencies(
            partition, selected_scope,
            (adapted["pair_disposition"],
             distinct_adapted["pair_disposition"]))
        scope_body = selected_scope["canonical_identity"]["payload"]
        partition_body = partition["canonical_identity"]["payload"]
        assert scope_body["member_count"] == 3
        assert partition_body["class_count"] == 2
        assert partition_body["pair_proof_count"] == 2
        assert partition_body["indeterminate_residual_count"] == 0
        assert partition_body["domain_cover_established"] is False
        assert partition_body["census_established"] is False

        closed = V2.build_terminal_partition_closure(
            (adapted, distinct_adapted), classes)
        assert closed["selected_scope"] == selected_scope
        assert closed["partition"] == partition
        assert closed["resolved_closure"].root_ids == (
            V2.partition_reference(partition)["artifact_id"],)
        assert all(closed[field] is False for field in (
            "scientific_authority", "category_identity_authority",
            "census_authority", "writer_authority", "product_authority"))

        archive_root = parent / "category-v2-partition"
        with patch.object(V2, "_reopen_partition_closure", wraps=V2._reopen_partition_closure) as semantic_join:
            archived = V2.archive_terminal_partition_closure(
                (adapted, distinct_adapted), classes, archive_root)
            assert semantic_join.call_count == 1
        assert archived["selected_scope"] == selected_scope
        assert archived["partition"] == partition
        assert archived["archive_result"]["root_publication"] == "PUBLISHED"
        assert archived["archive_result"][
            "physical_closure_replayed"] is True
        reopened_partition = V2.reopen_terminal_partition_archive(
            archive_root, archived["archive_result"]["manifest_id"])
        assert reopened_partition["selected_scope"] == selected_scope
        assert reopened_partition["partition"] == partition
        _exercise_partition_pair_join(reopened_partition, parent)

        incomplete_distinct = copy.deepcopy(distinct_adapted)
        distinct_presentation_id = next(
            row["presentation"]["artifact_id"]
            for row in distinct_body["subjects"]
            if row["subject_key"] == distinct_only_key)
        incomplete_distinct["source_artifact_assignments"] = tuple(
            assignment for assignment in
            incomplete_distinct["source_artifact_assignments"]
            if assignment[0]["artifact_id"] != distinct_presentation_id)
        _must_fail(lambda: V2.build_terminal_partition_closure(
            (adapted, incomplete_distinct), classes))
        _must_fail(lambda: V2.archive_terminal_partition_closure(
            (adapted, distinct_adapted), classes, archive_root))

        first = next((archive_root / "objects").iterdir())
        original = first.read_bytes()
        first.write_bytes(original + b"x")
        _must_fail(lambda: V2.reopen_terminal_partition_archive(
            archive_root, archived["archive_result"]["manifest_id"]))
        first.write_bytes(original)
        assert V2.reopen_terminal_partition_archive(
            archive_root, archived["archive_result"]["manifest_id"])["partition"] == partition
        _must_fail(lambda: _pair_inputs(left_root, left_root))
        incomplete = dict(result["raws"])
        parent_receipt = result["pair"]["body"]["members"][0]["parent_receipt"]
        recorded = RECEIPT.loads_exact_document(incomplete[parent_receipt["artifact_id"]], primary_only=False)
        object_kernel = next(ref for ref in RECEIPT.artifact_references(recorded).values()
                             if ref["artifact_schema"] == OBJECT.KERNEL_SCHEMA)
        incomplete.pop(object_kernel["artifact_id"])
        _must_fail(lambda: V2.adapt_matrix_pair_execution(result["execution"], incomplete,
            julia_bin=os.environ["JULIA_BIN"], julia_project=os.environ["JULIA_VERIFY_PROJECT"]))
        _must_fail(lambda: V2.adapt_matrix_pair_execution(object(), result["raws"],
            julia_bin=os.environ["JULIA_BIN"], julia_project=os.environ["JULIA_VERIFY_PROJECT"]))

    print(
        "native_partition_controls: two proved "
        "parents, existing exact matrix C7, complete reachable closure, "
        "equivalent/distinct endpoint-stable projected category-v2 handoff, "
        "three-member two-class finite selected-scope partition and public "
        "partition archive, "
        "direct pair-to-archive handoff, root-last reopening, corruption, "
        "missing-proof, duplicate-pair and fresh-root controls passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", action="store_true",
                        help="also exercise complete native pairs and archived partitions")
    args = parser.parse_args()
    main()
    if args.native:
        native_partition_controls()
