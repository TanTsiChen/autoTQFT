#!/usr/bin/env python3
"""Focused proved-parent, exact-C7, and root-last Z5 pair controls."""

import copy
import os
from pathlib import Path
import tempfile

import canonical_identity as CI
import cyclic_near_group_seed_survivor_equivalence as EQUIVALENCE
import cyclic_near_group_seed_survivor_verification as VERIFY
import cyclic_near_group_seed_survivor_verification_test as VERIFY_TEST
import solver_verifier_object_executor as OBJECT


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
    document, raws = VERIFY._build_verification_bundle(source, execution)
    root = VERIFY._fresh_output_root(parent / name)
    VERIFY._persist_bundle(root, document, raws)
    return root, document


def main():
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
        result_root = parent / "pair"
        result = EQUIVALENCE._execute_with_commit(
            left_root, right_root, result_root, "d" * 40,
            environment=dict(os.environ))
        assert result["body"]["pair_receipt_outcome"] == "PROVED"
        assert result["body"]["matrix_pair_outcome"] == "EQUIVALENT"
        assert result["body"]["matrix_pair_proof_kind"] == (
            "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH")
        assert result["body"]["terminal_pair_decision"] is True
        assert {
            row["verification"]["artifact_id"]
            for row in result["body"]["source_verifications"]
        } == {
            left_document["verification_id"],
            right_document["verification_id"],
        }
        assert EQUIVALENCE.reopen_equivalence(result_root) == result

        first = result_root.joinpath(*result["body"]["artifact_index"][0][
            "file"].split("/"))
        original = first.read_bytes()
        first.write_bytes(original + b"x")
        _must_fail(lambda: EQUIVALENCE.reopen_equivalence(result_root))
        first.write_bytes(original)
        assert EQUIVALENCE.reopen_equivalence(result_root) == result

        extra = result_root / EQUIVALENCE.ARTIFACT_DIRECTORY / "extra.bin"
        extra.write_bytes(b"extra")
        _must_fail(lambda: EQUIVALENCE.reopen_equivalence(result_root))
        extra.unlink()

        interrupted = VERIFY._fresh_output_root(parent / "interrupted")
        _must_fail(lambda: EQUIVALENCE.reopen_equivalence(interrupted))
        _must_fail(lambda: VERIFY._fresh_output_root(result_root))
        _must_fail(lambda: EQUIVALENCE._execute_with_commit(
            left_root, left_root, parent / "duplicate", "d" * 40,
            environment=dict(os.environ)))

    print(
        "cyclic_near_group_seed_survivor_equivalence_test: two proved "
        "parents, existing exact matrix C7, complete reachable closure, "
        "artifacts-first/root-last reopen, mutation, extra-file, interrupted-"
        "root, duplicate-pair, and fresh-root controls passed")


if __name__ == "__main__":
    main()
