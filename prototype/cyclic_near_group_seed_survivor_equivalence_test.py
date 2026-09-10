#!/usr/bin/env python3
"""Focused proved-parent, exact-C7, and root-last Z5 pair controls."""

import copy
import os
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch

import canonical_identity as CI
import cyclic_near_group_seed_survivor_category_v2_handoff as HANDOFF
import cyclic_near_group_seed_survivor_verification as VERIFY
import cyclic_near_group_seed_survivor_verification_test as VERIFY_TEST
import solver_verifier_category_v2_candidate as CATEGORY_V2
import solver_verifier_contract as CONTRACT
import solver_verifier_equivalence_executor as PAIR
from autotqft.verification import closed_object as OBJECT
import solver_verifier_matrix_equivalence_executor as MATRIX
import solver_verifier_frozen_family as FAMILY
from autotqft.evidence import cyclic_near_group as CYCLIC, files as FILES


HERE = Path(__file__).resolve().parent


def _must_fail(callback):
    try:
        callback()
    except (OSError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("expected survivor pair boundary rejection")


def _verified_root(parent, name, presentation):
    raw = CI.canonical_bytes(presentation)
    source = VERIFY_TEST._source(raw, presentation)
    execution = OBJECT.execute_closed_presentation(
        source["subject"], raw, "fusion_category")
    assert execution.receipt["body"]["outcome"] == "PROVED"
    document, raws = VERIFY_TEST._legacy_fixture(source, execution)
    root = parent / name
    VERIFY_TEST._write_fixture(root, document, raws)
    return root, document


def _pair_inputs(left_root, right_root):
    members = [VERIFY.reopen_proved_parent_member(root) for root in (left_root, right_root)]
    family = FAMILY.build_frozen_parent_family("fusion-category-validity@v1", members)
    resolved = FAMILY.resolve_frozen_parent_family(family,
        subject_bytes_by_id={m["subject_reference"]["artifact_id"]: m["subject_bytes"] for m in members},
        receipt_bytes_by_id={m["receipt"]["receipt_id"]: CI.canonical_bytes(m["receipt"]) for m in members})
    execution = MATRIX.execute_exact_matrix_presentation_pair(resolved, *resolved.member_ids, "fusion_category")
    raws = {}
    for root in (left_root, right_root):
        _, artifacts = VERIFY._reopen_verification_bytes(root)
        for key, raw in artifacts.items():
            assert raws.setdefault(key, raw) == raw
    for key in execution.artifact_ids:
        raw = execution.artifact_bytes(key)
        assert raws.setdefault(key, raw) == raw
    pair_ref = execution.receipt["body"]["subject"]
    pair = PAIR.loads_exact_presentation_pair(raws[pair_ref["artifact_id"]])
    refs = VERIFY._artifact_references(execution.receipt)
    kernel_ref = next(ref for ref in refs.values() if ref["artifact_schema"] == MATRIX.KERNEL_SCHEMA)
    return dict(execution=execution, raws=raws, pair=pair,
        kernel=CI.loads_exact_json(raws[kernel_ref["artifact_id"]].decode()))


def _pair_materials(parent, result):
    endpoints = []
    for index, member in enumerate(result["pair"]["body"]["members"]):
        path = parent / ("input-%d.json" % index)
        FILES.write_bytes_new(path, result["raws"][member["subject"]["artifact_id"]])
        endpoints.append(dict(presentation_path=path, presentation_reference=member["subject"],
            parent_receipt_raw=result["raws"][member["parent_receipt"]["artifact_id"]]))
    return dict(pair=result["pair"], candidate=endpoints[0], reference=endpoints[1])


def _exercise_pair_family_join(result):
    """A valid pair cannot claim membership in a reminted singleton family."""
    member = result["pair"]["body"]["members"][0]
    family = FAMILY.build_frozen_parent_family(
        result["pair"]["body"]["member_proposition_profile"], [dict(
            subject_reference=member["subject"],
            subject_bytes=result["raws"][member["subject"]["artifact_id"]],
            receipt=CONTRACT.loads_exact_document(
                result["raws"][member["parent_receipt"]["artifact_id"]]))])
    family_raw = CI.canonical_bytes(family)
    family_ref = CONTRACT.artifact_reference(family["manifest_id"], FAMILY.SCHEMA, family_raw)
    pair = copy.deepcopy(result["pair"])
    old_family_ref = pair["body"]["frozen_parent_family"]
    pair["body"]["frozen_parent_family"] = family_ref
    pair["pair_id"] = PAIR._pair_id(pair["body"])
    pair_raw = CI.canonical_bytes(pair)
    PAIR.loads_exact_presentation_pair(pair_raw)
    pair_ref = CONTRACT.artifact_reference(pair["pair_id"], PAIR.PAIR_SCHEMA, pair_raw)
    kernel = copy.deepcopy(result["kernel"])
    kernel["evidence"].update(MATRIX._expected_parent_evidence(pair))
    kernel_ref, kernel_raw = MATRIX._kernel_reference(kernel)
    body = copy.deepcopy(result["execution"].receipt["body"])
    replacements = {old_family_ref["artifact_id"]: family_ref,
        body["subject"]["artifact_id"]: pair_ref,
        MATRIX._kernel_reference(result["kernel"])[0]["artifact_id"]: kernel_ref}
    for row in body["execution_trace"]:
        row["evidence_artifacts"] = [replacements.get(ref["artifact_id"], ref)
                                     for ref in row["evidence_artifacts"]]
    body["subject"] = pair_ref
    receipt = CONTRACT.build_equivalence_certificate_receipt(**{
        key: body[key] for key in (
            "verification_scope", "subject", "proposition_profile",
            "verification_route_profile", "runtime_contract", "implementation",
            "component_closure", "parent_receipt_ids", "predicate_plan",
            "execution_trace", "outcome", "fresh_process")})
    raws = dict(result["raws"])
    for ref, raw in ((family_ref, family_raw), (pair_ref, pair_raw), (kernel_ref, kernel_raw)):
        raws[ref["artifact_id"]] = raw
    forged = CONTRACT.ReceiptEvidence(receipt, raws.items())
    options = dict(julia_bin="unused", julia_project="unused")
    parent = CONTRACT.loads_exact_document(raws[member["parent_receipt"]["artifact_id"]])
    unrelated = CONTRACT.ReceiptEvidence(parent, raws.items())
    with patch.object(HANDOFF, "_adapt_terminal_materials",
                      side_effect=AssertionError("non-pair reached exact replay")):
        _must_fail(lambda: HANDOFF.adapt_matrix_pair_execution(unrelated, raws, **options))
    with patch.object(HANDOFF, "_adapt_terminal_materials", return_value="joined"):
        assert HANDOFF.adapt_matrix_pair_execution(
            result["execution"], result["raws"], **options) == "joined"
    with patch.object(HANDOFF, "_adapt_terminal_materials",
                      side_effect=AssertionError("wrong family reached exact replay")):
        try:
            HANDOFF.adapt_matrix_pair_execution(forged, raws, **options)
        except HANDOFF.SurvivorCategoryV2HandoffRejected as exc:
            assert "frozen family membership" in str(exc)
        else:
            raise AssertionError("self-consistent wrong family was accepted")


def qualify_public_z5(public_root, historical_root, output_root):
    """Real complete Z5 public/legacy parents through C7 and selected partition.

    This qualification uses the general owners directly. It does not generate
    a legacy verification envelope or close the ten-member Z5 inventory.
    """
    public_root, output = Path(public_root), Path(output_root)
    identity = CYCLIC.reopen(public_root)
    current = OBJECT.reopen_closed_execution(public_root / "verification")
    members = [VERIFY.reopen_proved_parent_member(historical_root), dict(
        subject_reference=identity["subject"],
        subject_bytes=(public_root / "spec.json").read_bytes(),
        receipt=current.receipt)]
    specs = [CI.loads_exact_json(m["subject_bytes"].decode()) for m in members]
    assert all((len(s["N"]), len(s["F"]), len(s["R"])) == (41, 1497, 0)
               for s in specs)
    assert {k: v for k, v in specs[0].items() if k not in ("cat", "ring")} == {
        k: v for k, v in specs[1].items() if k not in ("cat", "ring")}
    family = FAMILY.build_frozen_parent_family(
        "fusion-category-validity@v1", members)
    resolved = FAMILY.resolve_frozen_parent_family(
        family,
        subject_bytes_by_id={m["subject_reference"]["artifact_id"]:
                             m["subject_bytes"] for m in members},
        receipt_bytes_by_id={m["receipt"]["receipt_id"]:
                            CI.canonical_bytes(m["receipt"]) for m in members})
    execution = MATRIX.execute_exact_matrix_presentation_pair(
        resolved, *resolved.member_ids, "fusion_category")
    assert execution.receipt["body"]["outcome"] == "PROVED"
    _, raws = VERIFY._reopen_verification_bytes(historical_root)
    for key in current.artifact_ids:
        raw = current.artifact_bytes(key)
        assert raws.setdefault(key, raw) == raw
    adapted = HANDOFF.adapt_matrix_pair_execution(execution, raws,
        julia_bin=os.environ["JULIA_BIN"], julia_project=os.environ["JULIA_VERIFY_PROJECT"])
    output.mkdir()
    disposition = adapted["pair_disposition"]
    subjects = disposition["canonical_identity"]["payload"]["subjects"]
    assert disposition["canonical_identity"]["payload"]["disposition"] == "EQUIVALENT"
    scope = CATEGORY_V2.build_selected_scope(subjects)
    partition = CATEGORY_V2.build_partition(
        scope, [[s["subject_key"] for s in subjects]], [disposition])
    CATEGORY_V2.validate_partition_with_dependencies(partition, scope, [disposition])
    assert partition["canonical_identity"]["payload"]["class_count"] == 1
    planned = CATEGORY_V2.plan_selected_partition(subjects, [disposition])
    assert planned["next_pair"] is None
    _must_fail(lambda: CATEGORY_V2.build_partition(
        scope, [[s["subject_key"]] for s in subjects], [disposition]))
    for name, document in (("disposition", disposition), ("scope", scope),
                           ("partition", partition)):
        FILES.write_bytes_new(output / (name + ".json"), CI.canonical_bytes(document))
    profiles = tuple(sorted({s["presentation"]["artifact_schema"] for s in subjects}))
    archive = output / "archive"
    archived = HANDOFF.archive_terminal_partition_closure(
        [adapted], [[s["subject_key"] for s in subjects]], archive, subject_schemas=profiles)
    assert archived["partition"] == partition
    manifest = archived["archive_result"]["manifest_id"]
    with patch.object(OBJECT, "_run_kernel", side_effect=AssertionError("archive reran algebra")), \
            patch.object(OBJECT, "_implementation_snapshot", side_effect=AssertionError("archive read current code")):
        assert HANDOFF.reopen_terminal_partition_archive(
            archive, manifest, subject_schemas=profiles)["partition"] == partition
    for wrong_profiles in ((VERIFY.SUBJECT_SCHEMA,), ("spec@v3",)):
        _must_fail(lambda: HANDOFF.reopen_terminal_partition_archive(
            archive, manifest, subject_schemas=wrong_profiles))
    _exercise_partition_parent_join(output, execution=current)
    print("Z5_PUBLIC_C7_PARTITION_ARCHIVE_PASS parents=2 selected_classes=1 "
          "inventory_partition_closed=false", flush=True)


def _exercise_partition_parent_join(parent, verification_root=None, *, execution=None):
    if execution is None:
        document, raws = VERIFY._reopen_verification_bytes(verification_root)
        execution = OBJECT.ClosedObjectExecution(
            CI.canonical_bytes(document["body"]["receipt"]), raws)
    profiles = (execution.receipt["body"]["subject"]["artifact_schema"],)
    for name, value in (("genuine", execution),
                        ("contradictory", VERIFY_TEST._contradictory_execution(execution))):
        receipt = value.receipt
        reference = CONTRACT.document_reference(receipt)
        subject = CATEGORY_V2.unclassified_comparison_subject(
            category_level="F", categorical_profile="fusion_category",
            mathematical_ruleset="equivalence@v2",
            presentation=receipt["body"]["subject"],
            local_validity_evidence=reference)
        scope = CATEGORY_V2.build_selected_scope((subject,))
        partition = CATEGORY_V2.build_partition(
            scope, ((subject["subject_key"],),), ())
        references = VERIFY._artifact_references(receipt)
        references[reference["artifact_id"]] = reference
        assignments = [(ref, value.artifact_bytes(key))
                       for key, ref in references.items()]
        assignments.extend((
            HANDOFF._category_v2_assignment(scope, CATEGORY_V2.selected_scope_reference),
            HANDOFF._category_v2_assignment(partition, CATEGORY_V2.partition_reference)))
        registry = HANDOFF._category_v2_profile_registry(subject_schemas=profiles)
        closure, _ = HANDOFF.CLOSURE.build_and_resolve_closure(
            (CATEGORY_V2.partition_reference(partition),), assignments, registry)
        session = HANDOFF.ARCHIVE.open_archive_session(registry)
        output = parent / ("parent-join-" + name)
        result = session.archive(closure, str(output))
        # Even the contradictory record stays inspectable without new algebra.
        inspected = session.load(str(output), result["manifest_id"])
        assert inspected.manifest_id == closure.manifest_id
        if name == "genuine":
            reopened = HANDOFF.reopen_terminal_partition_archive(
                output, result["manifest_id"], subject_schemas=profiles)
            assert reopened["partition"] == partition
        else:
            _must_fail(lambda: HANDOFF._reopen_partition_closure(inspected, subject_schemas=profiles))
            _must_fail(lambda: HANDOFF.reopen_terminal_partition_archive(
                output, result["manifest_id"], subject_schemas=profiles))


def main():
    registry = HANDOFF._category_v2_profile_registry()
    assert registry.document["registry_id"] == HANDOFF.Z5_CATEGORY_V2_PROFILE_REGISTRY_ID
    for profiles in ((), ("unsupported@v1",), ("spec@v3", "spec@v3")):
        _must_fail(lambda: HANDOFF._category_v2_profile_registry(subject_schemas=profiles))
    modern = HANDOFF._category_v2_profile_registry(subject_schemas=("spec@v3",))
    assert modern.document["registry_id"] != registry.document["registry_id"]
    assert {row["artifact_schema"] for row in modern.document["body"]["profiles"]} == (
        {row["artifact_schema"] for row in registry.document["body"]["profiles"]} -
        {VERIFY.SUBJECT_SCHEMA}) | {"spec@v3"}
    if not (os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "cyclic_near_group_seed_survivor_equivalence_test: "
            "runtime unavailable; no scientific verdict")
        return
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
            member["subject"]["artifact_id"]: CATEGORY_V2.unclassified_comparison_subject(
                category_level="F", categorical_profile="fusion_category",
                mathematical_ruleset="equivalence@v2", presentation=member["subject"],
                local_validity_evidence=member["parent_receipt"])
            for member in result["pair"]["body"]["members"]
        }
        original_run = HANDOFF.MATRIX_PAIR.subprocess.run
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

        HANDOFF.MATRIX_PAIR.subprocess.run = observed_run
        try:
            adapted = HANDOFF.adapt_matrix_pair_execution(
                result["execution"], result["raws"],
                julia_bin=os.environ["JULIA_BIN"],
                julia_project=os.environ["JULIA_VERIFY_PROJECT"],
            )
        finally:
            HANDOFF.MATRIX_PAIR.subprocess.run = original_run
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
            HANDOFF.MATRIX_PAIR.PROVED_PARENT_REPLAY_SCHEMA)
        assert replay["schema"] == (
            HANDOFF.MATRIX_PAIR.PROVED_PARENT_REPLAY_SCHEMA)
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
        forged_pair_reference = CONTRACT.artifact_reference(
            forged_pair["pair_id"], PAIR.PAIR_SCHEMA, forged_pair_raw)
        with tempfile.TemporaryDirectory() as forged_temporary:
            forged_root = Path(forged_temporary)
            forged_pair_path = forged_root / "forged-pair.json"
            forged_pair_path.write_bytes(forged_pair_raw)
            forged_projection_path = forged_root / "matrix-result.json"
            forged_projection_path.write_bytes(projection_raw)
            observe_proved_parent = (
                HANDOFF.MATRIX_PAIR
                .observe_fresh_terminal_replay)
            forged_observation = observe_proved_parent(
                    candidate_path=str(
                        materials["candidate"]["presentation_path"]),
                    candidate_reference=materials["candidate"][
                        "presentation_reference"],
                    reference_path=str(
                        materials["reference"]["presentation_path"]),
                    reference_reference=materials["reference"][
                        "presentation_reference"],
                    profile="fusion_category",
                    result_path=str(forged_projection_path),
                    result_reference=projection_reference,
                    proved_parent_pair_path=str(forged_pair_path),
                    proved_parent_pair_reference=forged_pair_reference,
                    julia_bin=os.environ["JULIA_BIN"],
                    julia_project=os.environ["JULIA_VERIFY_PROJECT"])
            assert type(forged_observation) is (
                HANDOFF.MATRIX_PAIR.MatrixProvedParentPairReplayObservation)
            _must_fail(lambda: HANDOFF.MATRIX_PAIR.adapt_terminal_observation(
                forged_observation))
            adapt_proved_parent = (
                HANDOFF.MATRIX_PAIR
                .adapt_proved_parent_terminal_observation_with_positive_parents)
            _must_fail(
                lambda: adapt_proved_parent(
                    forged_observation,
                    candidate_parent_receipt_raw=materials["candidate"][
                        "parent_receipt_raw"],
                    reference_parent_receipt_raw=materials["reference"][
                        "parent_receipt_raw"]))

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
        distinct_adapted = HANDOFF.adapt_matrix_pair_execution(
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
        selected_scope = CATEGORY_V2.build_selected_scope(
            tuple(subjects_by_key.values()))
        equivalent_class = [
            subject["subject_key"] for subject in pair_body["subjects"]]
        distinct_only_key = next(
            subject["subject_key"] for subject in distinct_body["subjects"]
            if subject["presentation"]["artifact_id"] !=
                equivalent_anchor_id)
        classes = (equivalent_class, (distinct_only_key,))
        partition = CATEGORY_V2.build_partition(
            selected_scope, classes,
            (adapted["pair_disposition"],
             distinct_adapted["pair_disposition"]))
        CATEGORY_V2.validate_partition_with_dependencies(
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

        closed = HANDOFF.build_terminal_partition_closure(
            (adapted, distinct_adapted), classes)
        assert closed["selected_scope"] == selected_scope
        assert closed["partition"] == partition
        assert closed["resolved_closure"].root_ids == (
            CATEGORY_V2.partition_reference(partition)["artifact_id"],)
        assert all(closed[field] is False for field in (
            "scientific_authority", "category_identity_authority",
            "census_authority", "writer_authority", "product_authority"))

        archive_root = parent / "category-v2-partition"
        archived = HANDOFF.archive_terminal_partition_closure(
            (adapted, distinct_adapted), classes, archive_root)
        assert archived["selected_scope"] == selected_scope
        assert archived["partition"] == partition
        assert archived["archive_result"]["root_publication"] == "PUBLISHED"
        assert archived["archive_result"][
            "physical_closure_replayed"] is True
        reopened_partition = HANDOFF.reopen_terminal_partition_archive(
            archive_root, archived["archive_result"]["manifest_id"])
        assert reopened_partition["selected_scope"] == selected_scope
        assert reopened_partition["partition"] == partition

        incomplete_distinct = copy.deepcopy(distinct_adapted)
        distinct_presentation_id = next(
            row["presentation"]["artifact_id"]
            for row in distinct_body["subjects"]
            if row["subject_key"] == distinct_only_key)
        incomplete_distinct["source_artifact_assignments"] = tuple(
            assignment for assignment in
            incomplete_distinct["source_artifact_assignments"]
            if assignment[0]["artifact_id"] != distinct_presentation_id)
        _must_fail(lambda: HANDOFF.build_terminal_partition_closure(
            (adapted, incomplete_distinct), classes))
        _must_fail(lambda: HANDOFF.archive_terminal_partition_closure(
            (adapted, distinct_adapted), classes, archive_root))

        first = next((archive_root / "objects").iterdir())
        original = first.read_bytes()
        first.write_bytes(original + b"x")
        _must_fail(lambda: HANDOFF.reopen_terminal_partition_archive(
            archive_root, archived["archive_result"]["manifest_id"]))
        first.write_bytes(original)
        assert HANDOFF.reopen_terminal_partition_archive(
            archive_root, archived["archive_result"]["manifest_id"])["partition"] == partition
        _must_fail(lambda: _pair_inputs(left_root, left_root))
        incomplete = dict(result["raws"])
        parent_receipt = result["pair"]["body"]["members"][0]["parent_receipt"]
        recorded = CONTRACT.loads_exact_document(incomplete[parent_receipt["artifact_id"]])
        object_kernel = next(ref for ref in VERIFY._artifact_references(recorded).values()
                             if ref["artifact_schema"] == OBJECT.KERNEL_SCHEMA)
        incomplete.pop(object_kernel["artifact_id"])
        _must_fail(lambda: HANDOFF.adapt_matrix_pair_execution(result["execution"], incomplete,
            julia_bin=os.environ["JULIA_BIN"], julia_project=os.environ["JULIA_VERIFY_PROJECT"]))
        _must_fail(lambda: HANDOFF.adapt_matrix_pair_execution(object(), result["raws"],
            julia_bin=os.environ["JULIA_BIN"], julia_project=os.environ["JULIA_VERIFY_PROJECT"]))

    print(
        "cyclic_near_group_seed_survivor_equivalence_test: two proved "
        "parents, existing exact matrix C7, complete reachable closure, "
        "equivalent/distinct endpoint-stable projected category-v2 handoff, "
        "three-member two-class finite selected-scope partition and public "
        "partition archive, "
        "direct pair-to-archive handoff, root-last reopening, corruption, "
        "missing-proof, duplicate-pair and fresh-root controls passed")


if __name__ == "__main__":
    main()
