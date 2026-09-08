#!/usr/bin/env python3
"""Focused closure and root-last controls for the Z5 verifier adapter."""

import os
from pathlib import Path
import tempfile

import canonical_identity as CI
import cyclic_near_group_seed_survivor_verification as VERIFY
import solver_verifier_contract as CONTRACT
import solver_verifier_frozen_family as FAMILY
from autotqft.verification import closed_object as OBJECT


HERE = Path(__file__).resolve().parent


def _must_fail(callback):
    try:
        callback()
    except (OSError, ValueError):
        return
    raise AssertionError("expected exact verification closure rejection")


def _source(raw, presentation):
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


def main():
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
    document, raws = VERIFY._build_verification_bundle(source, execution)
    assert document["body"]["verification_outcome"] == "PROVED"
    assert document["body"][
        "general_matrix_pentagon_predicate_executed"] is True
    assert len(raws) == len(execution.artifact_ids) + 3

    with tempfile.TemporaryDirectory() as temporary:
        root = VERIFY._fresh_output_root(Path(temporary) / "complete")
        reopened = VERIFY._persist_bundle(root, document, raws)
        assert reopened == document
        assert (root / VERIFY.ROOT_FILE).is_file()

        member = VERIFY.reopen_proved_parent_member(root)
        assert member["subject_reference"] == source["subject"]
        assert member["subject_bytes"] == raw
        assert member["receipt"] == execution.receipt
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

        incomplete = VERIFY._fresh_output_root(
            Path(temporary) / "interrupted")
        _must_fail(lambda: VERIFY.reopen_verification(incomplete))
        _must_fail(lambda: VERIFY._fresh_output_root(root))

    print(
        "cyclic_near_group_seed_survivor_verification_test: exact matrix "
        "receipt closure, proved-parent export, artifacts-first/root-last "
        "reopen, mutation, extra-file, interrupted-root, and fresh-root "
        "controls passed")


if __name__ == "__main__":
    main()
