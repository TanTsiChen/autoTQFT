#!/usr/bin/env python3
"""Historical Z5-format reader controls; fixtures are not Z5 source claims."""

import copy
import os
from pathlib import Path
import tempfile
from unittest.mock import patch

import canonical_identity as CI
import cyclic_near_group_seed_survivor_verification as VERIFY
import solver_verifier_category_v2_candidate as CATEGORY_V2
import solver_verifier_contract as CONTRACT
import solver_verifier_frozen_family as FAMILY
from autotqft.verification import closed_object as OBJECT
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import files as FILES


HERE = Path(__file__).resolve().parent


def _must_fail(callback):
    try:
        callback()
    except (OSError, TypeError, ValueError):
        return
    raise AssertionError("expected exact verification closure rejection")


def _source(raw, presentation):
    # Deliberately tiny reader fixtures, never a replacement Z5 producer.
    assert len(presentation["labels"]) in (2, 4)
    digest = VERIFY._sha256(raw)
    inventory_id = (
        "cyclic-near-group-seed-survivor-inventory-sha256-" + "a" * 64)
    compilation_id = (
        "cyclic-near-group-seed-survivor-compilation-sha256-" + "b" * 64)
    coordinate_key = (
        "cyclic-near-group-exact-invariant-coordinates-sha256-" + "c" * 64)
    inventory = {
        "schema": VERIFY.INVENTORY_SCHEMA,
        "inventory_id": inventory_id,
        "body": {"survivors": [{"survivor_ordinal": 1,
                                "exact_invariant_coordinate_key": coordinate_key}],
                 "distinct_exact_invariant_coordinate_key_count": 1},
    }
    compilation = {
        "schema": VERIFY.COMPILATION_SCHEMA,
        "compilation_id": compilation_id,
    }
    replay = {
        "schema": VERIFY.REPLAY_SCHEMA,
        "compilation_id": compilation_id,
        "inventory_id": inventory_id,
        "survivor_ordinal": 1,
        "exact_invariant_coordinate_key": coordinate_key,
        "spec_byte_count": len(raw),
        "spec_sha256": digest,
        "fusion_nonzero_row_count": len(presentation["N"]),
        "F_coordinate_count": len(presentation["F"]),
        "R_coordinate_count": len(presentation["R"]),
    }
    inventory_raw = CI.canonical_bytes(inventory)
    compilation_raw = CI.canonical_bytes(compilation)
    replay_raw = CI.canonical_bytes(replay)
    return {
        "repository_commit": "d" * 40,
        "survivor_ordinal": 1,
        "exact_invariant_coordinate_key": coordinate_key,
        "inventory": CONTRACT.artifact_reference(
            inventory_id, VERIFY.INVENTORY_SCHEMA, inventory_raw),
        "inventory_raw": inventory_raw,
        "compilation": CONTRACT.artifact_reference(
            compilation_id, VERIFY.COMPILATION_SCHEMA, compilation_raw),
        "compilation_raw": compilation_raw,
        "compilation_replay": CONTRACT.artifact_reference(
            VERIFY._REPLAY_ID_PREFIX + VERIFY._sha256(replay_raw),
            VERIFY.REPLAY_SCHEMA, replay_raw),
        "compilation_replay_raw": replay_raw,
        "subject": CONTRACT.artifact_reference(
            VERIFY._SUBJECT_ID_PREFIX + digest, VERIFY.SUBJECT_SCHEMA, raw),
        "subject_raw": raw,
        "spec_byte_count": len(raw),
        "spec_sha256": digest,
        "fusion_nonzero_row_count": len(presentation["N"]),
        "F_coordinate_count": len(presentation["F"]),
        "R_coordinate_count": len(presentation["R"]),
        "maximum_fusion_multiplicity": max(
            row[3] for row in presentation["N"]),
    }


def _legacy_fixture(source, execution):
    """Write the historical envelope shape only for the small reader controls."""
    receipt = execution.receipt
    references = VERIFY._artifact_references(receipt)
    reference = CONTRACT.document_reference(receipt)
    references[reference["artifact_id"]] = reference
    raws = {key: execution.artifact_bytes(key) for key in execution.artifact_ids}
    for field in ("inventory", "compilation", "compilation_replay"):
        references[source[field]["artifact_id"]] = source[field]
        raws[source[field]["artifact_id"]] = source[field + "_raw"]
    body = {key: value for key, value in source.items()
            if not key.endswith("_raw")}
    body.update(
        authority=VERIFY._AUTHORITY, clean_repository_observed=True,
        verification_receipt=reference, receipt=receipt,
        verification_outcome=receipt["body"]["outcome"],
        fusion_coherence_outcome=VERIFY._predicate_outcome(receipt, "fusion_coherence"),
        general_matrix_verifier_executed=True,
        general_matrix_pentagon_predicate_executed=True,
        unknown_coordinates_selected=False, general_solver_invoked=False,
        complete_receipt_artifact_closure_retained=True,
        artifact_index=[dict(reference=references[key],
            file="artifacts/artifact-%06d.bin" % ordinal)
            for ordinal, key in enumerate(sorted(references), 1)],
        interruption_recovery=dict(
            scope="none_fresh_output_root_per_verification",
            completed_compilation_consumed_as_immutable_pipeline_input=True,
            partial_verifier_state_persisted=False,
            partial_verifier_state_used_as_resume_input=False,
            interrupted_root_action="retain_incomplete_and_rerun_at_fresh_root",
            verification_root_written_last=True),
        terminal_result_semantics="typed_receipt_outcome_only_no_negative_existence_or_search_completeness_inference",
        authorities=VERIFY._false_authorities())
    document = dict(schema=VERIFY.SCHEMA,
        verification_id=VERIFY._verification_id(body), body=body)
    VERIFY._validate_bundle_document(document)
    return document, raws


def _write_fixture(root, document, raws):
    root.mkdir()
    (root / VERIFY.ARTIFACT_DIRECTORY).mkdir()
    for row in document["body"]["artifact_index"]:
        FILES.write_bytes_new(root / row["file"], raws[row["reference"]["artifact_id"]])
    FILES.write_bytes_new(root / VERIFY.ROOT_FILE, CI.canonical_bytes(document))
    return VERIFY.reopen_verification(root)


def _contradictory_execution(execution):
    """Remint consistent hashes around a positive receipt/negative kernel lie."""
    receipt = execution.receipt
    old_kernel = next(r for r in VERIFY._artifact_references(receipt).values()
                      if r["artifact_schema"] == OBJECT.KERNEL_SCHEMA)
    kernel = CI.loads_exact_json(execution.artifact_bytes(
        old_kernel["artifact_id"]).decode())
    kernel["outcome"] = kernel["fusion"]["outcome"] = "DISPROVED"
    kernel_reference, kernel_raw = OBJECT.kernel_reference(kernel)
    for row in receipt["body"]["execution_trace"]:
        row["evidence_artifacts"] = [kernel_reference if r == old_kernel else r
                                     for r in row["evidence_artifacts"]]
    forged = RECEIPT.build_primary(**{key: receipt["body"][key] for key in (
        "subject", "proposition_profile", "verification_route_profile",
        "runtime_contract", "implementation", "component_closure",
        "predicate_plan", "execution_trace", "outcome")})
    raw = {key: execution.artifact_bytes(key) for key in execution.artifact_ids
           if key not in (receipt["receipt_id"], old_kernel["artifact_id"])}
    forged_raw = CI.canonical_bytes(forged)
    raw[forged["receipt_id"]], raw[kernel_reference["artifact_id"]] = forged_raw, kernel_raw
    return OBJECT.ClosedObjectExecution(forged_raw, raw)


def _exercise_inventory_boundary():
    # Mock only the per-root proof boundary; real positive/contradictory roots
    # exercise that join below. These three rows are not Z5 scientific data.
    rows = [{"survivor_ordinal": i, "exact_invariant_coordinate_key": "c%d" % i}
            for i in (1, 2, 3)]

    def fixture(declared=rows, count=3):
        inventory_raw = CI.canonical_bytes({"body": {"survivors": declared,
            "distinct_exact_invariant_coordinate_key_count": count}})
        inventory_ref = CONTRACT.artifact_reference(
            "test-inventory-sha256-" + VERIFY._sha256(inventory_raw),
            VERIFY.INVENTORY_SCHEMA, inventory_raw)
        documents = []
        for row in rows:
            raw = CI.canonical_bytes(row)
            subject = CONTRACT.artifact_reference(
                "test-subject-sha256-" + VERIFY._sha256(raw), "spec@v3", raw)
            receipt = CONTRACT.artifact_reference(
                "test-receipt-sha256-" + VERIFY._sha256(raw), CONTRACT.RECEIPT_SCHEMA, raw)
            documents.append(({"verification_id": "v%d" % row["survivor_ordinal"],
                "body": dict(row, inventory=inventory_ref, subject=subject,
                             verification_receipt=receipt)},
                {inventory_ref["artifact_id"]: inventory_raw}))
        return documents

    documents = fixture()
    with patch.object(VERIFY, "_reopen_verification_bytes", side_effect=lambda i: documents[i]), \
            patch.object(VERIFY, "_proved_parent_member") as proved:
        selected = VERIFY.reopen_complete_inventory((2, 1, 0))
        assert proved.call_count == 3
        assert selected == VERIFY.reopen_complete_inventory((0, 1, 2))
        assert selected["inventory"] == documents[0][0]["body"]["inventory"]
        assert tuple(row["verification_id"] for row in selected["records"]) == ("v1", "v2", "v3")
        assert tuple(row["survivor_ordinal"] for row in selected["records"]) == (1, 2, 3)
        assert selected["subjects"] == tuple(row["subject"] for row in selected["records"])
        assert CATEGORY_V2.plan_selected_partition(selected["subjects"], ())["selected_member_count"] == 3
        for roots in ((), None, (0, 1), (0, 0, 2)):
            _must_fail(lambda: VERIFY.reopen_complete_inventory(roots))
        for declared, count in ((rows, 2), (rows, True), ([], 0), (None, 3),
                (rows[:2] + [dict(rows[2], survivor_ordinal=4)], 3),
                ([rows[0], rows[0], rows[2]], 3),
                (rows[:2] + [dict(rows[2], exact_invariant_coordinate_key="c1")], 3),
                (rows[:2] + [dict(rows[2], survivor_ordinal=True)], 3),
                (rows[:2] + [dict(rows[2], exact_invariant_coordinate_key="")], 3)):
            documents = fixture(declared, count)
            _must_fail(lambda: VERIFY.reopen_complete_inventory((0, 1, 2)))
        for field, value in (("survivor_ordinal", True), ("survivor_ordinal", 0),
                             ("exact_invariant_coordinate_key", "rebound"),
                             ("exact_invariant_coordinate_key", "")):
            documents = fixture()
            documents[2][0]["body"][field] = value
            _must_fail(lambda: VERIFY.reopen_complete_inventory((0, 1, 2)))
        documents = fixture()
        for field in ("subject", "verification_receipt"):
            documents[2][0]["body"][field] = copy.deepcopy(documents[0][0]["body"][field])
        _must_fail(lambda: VERIFY.reopen_complete_inventory((0, 1, 2)))
        documents = fixture()
        documents[2] = fixture(rows, 4)[2]
        _must_fail(lambda: VERIFY.reopen_complete_inventory((0, 1, 2)))
        documents = fixture()
        with patch.object(VERIFY, "_proved_parent_member", side_effect=ValueError("not proved")):
            _must_fail(lambda: VERIFY.reopen_complete_inventory((0, 1, 2)))


def main():
    _exercise_inventory_boundary()
    if not (os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "cyclic_near_group_seed_survivor_verification_test: "
            "runtime unavailable; no scientific verdict")
        return
    certificate = CI.loads_exact_json((
        HERE / "fixtures" /
        "a4_neargroup_classification_certificate.json").read_text())
    presentation = certificate["classes"][0]["representative_spec"]
    raw = CI.canonical_bytes(presentation)
    source = _source(raw, presentation)
    execution = OBJECT.execute_closed_presentation(
        source["subject"], raw, "fusion_category")
    assert execution.receipt["body"]["outcome"] == "PROVED"
    document, raws = _legacy_fixture(source, execution)
    assert document["body"]["verification_outcome"] == "PROVED"
    assert document["body"][
        "general_matrix_pentagon_predicate_executed"] is True
    assert len(raws) == len(execution.artifact_ids) + 3

    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary) / "complete"
        reopened = _write_fixture(root, document, raws)
        assert reopened == document
        assert (root / VERIFY.ROOT_FILE).is_file()

        member = VERIFY.reopen_proved_parent_member(root)
        assert member["subject_reference"] == source["subject"]
        assert member["subject_bytes"] == raw
        assert member["receipt"] == execution.receipt
        selected = VERIFY.reopen_complete_inventory((root,))
        assert selected["inventory"] == source["inventory"]
        assert selected["subjects"][0]["presentation"] == member["subject_reference"]
        assert selected["subjects"][0]["local_validity_evidence"] == CONTRACT.document_reference(execution.receipt)
        family = FAMILY.build_frozen_parent_family(
            "fusion-category-validity@v1", [member])
        resolved = FAMILY.resolve_frozen_parent_family(
            family,
            subject_bytes_by_id={
                member["subject_reference"]["artifact_id"]:
                    member["subject_bytes"],
            },
            receipt_bytes_by_id={
                member["receipt"]["receipt_id"]:
                    CI.canonical_bytes(member["receipt"]),
            })
        assert resolved.member_ids == (
            member["subject_reference"]["artifact_id"],)

        forged_document, forged_raws = _legacy_fixture(
            source, _contradictory_execution(execution))
        forged_root = Path(temporary) / "contradictory-proof"
        # Recorded bytes remain inspectable; the forged positive cannot enter C7.
        _write_fixture(forged_root, forged_document, forged_raws)
        _must_fail(lambda: VERIFY.reopen_proved_parent_member(forged_root))
        _must_fail(lambda: VERIFY.reopen_complete_inventory((forged_root,)))

        first = root.joinpath(*document["body"]["artifact_index"][0][
            "file"].split("/"))
        original = first.read_bytes()
        first.write_bytes(original + b"x")
        _must_fail(lambda: VERIFY.reopen_verification(root))
        first.write_bytes(original)
        assert VERIFY.reopen_verification(root) == document

        extra = root / VERIFY.ARTIFACT_DIRECTORY / "extra.bin"
        extra.write_bytes(b"extra")
        _must_fail(lambda: VERIFY.reopen_verification(root))
        extra.unlink()

        incomplete = Path(temporary) / "interrupted"
        incomplete.mkdir()
        _must_fail(lambda: VERIFY.reopen_verification(incomplete))
        _must_fail(lambda: _write_fixture(root, document, raws))

    print(
        "cyclic_near_group_seed_survivor_verification_test: exact matrix "
        "receipt closure, proved-parent export, complete inventory denominator, artifacts-first/root-last "
        "reopen, mutation, extra-file, interrupted-root, and fresh-root "
        "controls passed")


if __name__ == "__main__":
    main()
