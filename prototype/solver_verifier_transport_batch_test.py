"""Adversarial controls for the no-producer transport-batch boundary."""

import copy
from pathlib import Path

import canonical_identity as CI
import solver_verifier_contract as CONTRACT
import solver_verifier_transport_batch as TRANSPORT


def _rejects(operation, label):
    try:
        operation()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError(label + " was not rejected")


def _reference(artifact_id, profile, raw):
    return CONTRACT.artifact_reference(artifact_id, profile, raw)


def main():
    evidence = (
        Path(__file__).resolve().parents[1] / "symmetry" /
        "a1_s1_category_crosspath_level_1_release_v1" / "evidence" /
        "category")
    n_document = CI.loads_exact_json(
        (evidence / "R2_001.json").read_text(encoding="utf-8"))
    n_raw = CI.canonical_bytes(n_document)
    n_reference = _reference(
        "transport-test-n", "complete-exact-n-presentation@v1", n_raw)

    transported = CI.loads_exact_json(
        (evidence / "R2_001" / "atlas_R2_001_2.json").read_text(
            encoding="utf-8"))
    transported["cat"] = n_document["cat"]
    transported_raw = CI.canonical_bytes(transported)
    transported_reference = TRANSPORT.transported_presentation_reference(
        transported_raw, TRANSPORT.PROPOSAL.FUSION_PRESENTATION_PROFILE)
    source = copy.deepcopy(transported)
    source["cat"] = "source-category"
    source_raw = CI.canonical_bytes(source)
    source_reference = _reference(
        "transport-test-source", "json-document-source@v1", source_raw)
    batch = TRANSPORT.build_transport_batch(
        "fusion", n_reference, n_raw, [{
            "source_artifact": source_reference,
            "source_raw": source_raw,
            "transport_artifact": transported_reference,
            "transport_raw": transported_raw,
            "source_coordinate": {"f_k": 1},
        }])
    document = batch.batch
    assert document["body"]["producer_invocation_claimed"] is False
    assert document["body"]["producer_normal_return_claimed"] is False
    assert document["body"][
        "raw_engine_candidate_accounting_claimed"] is False
    assert "execution_outcome" not in document["body"]
    assert "raw_engine_candidates_seen" not in document["body"]
    lineage_reference = document["body"]["presentations"][0]["lineages"][0]
    lineage = CI.loads_exact_json(batch.artifact_bytes(
        lineage_reference["artifact_id"]).decode("utf-8"))
    assert TRANSPORT.loads_transport_lineage(
        batch.artifact_bytes(lineage_reference["artifact_id"])) == lineage
    assert lineage["body"]["producer_invocation_claimed"] is False
    assert lineage["body"]["producer_normal_return_claimed"] is False
    assert lineage["body"]["source_artifact"] == source_reference
    assert lineage["body"]["transported_presentation"] == (
        transported_reference)

    reopened = TRANSPORT.reopen_transport_batch(
        CI.canonical_bytes(document), batch.assignments)
    assert reopened.presentation_ids == (transported_reference["artifact_id"],)
    assert reopened.presentation(transported_reference["artifact_id"]) == (
        transported_reference, transported_raw)

    second_source = copy.deepcopy(transported)
    second_source["cat"] = "second-source-category"
    second_source_raw = CI.canonical_bytes(second_source)
    second_source_reference = _reference(
        "transport-test-second-source", "json-document-source@v1",
        second_source_raw)
    coalesced = TRANSPORT.build_transport_batch(
        "fusion", n_reference, n_raw, [{
            "source_artifact": source_reference,
            "source_raw": source_raw,
            "transport_artifact": transported_reference,
            "transport_raw": transported_raw,
            "source_coordinate": {"f_k": 1},
        }, {
            "source_artifact": second_source_reference,
            "source_raw": second_source_raw,
            "transport_artifact": transported_reference,
            "transport_raw": transported_raw,
            "source_coordinate": {"f_k": 2},
        }])
    assert coalesced.batch["body"]["source_count"] == 2
    assert coalesced.batch["body"]["distinct_presentation_count"] == 1
    assert len(coalesced.batch["body"]["presentations"][0]["lineages"]) == 2

    duplicate = batch.assignments + (batch.assignments[0],)
    _rejects(
        lambda: TRANSPORT.reopen_transport_batch(
            CI.canonical_bytes(document), duplicate),
        "identical duplicate assignment")

    producer_address = CONTRACT.artifact_reference(
        "solver-proposal-sha256-" + "0" * 64,
        TRANSPORT.PROPOSAL.FUSION_PRESENTATION_PROFILE, transported_raw)
    _rejects(
        lambda: TRANSPORT.build_transport_batch(
            "fusion", n_reference, n_raw, [{
                "source_artifact": source_reference,
                "source_raw": source_raw,
                "transport_artifact": producer_address,
                "transport_raw": transported_raw,
                "source_coordinate": {"f_k": 1},
            }]),
        "producer-shaped transported presentation address")

    changed_source = copy.deepcopy(source)
    changed_source["N"][3][3] = 2
    changed_source_raw = CI.canonical_bytes(changed_source)
    changed_source_reference = _reference(
        "transport-test-changed-source", "json-document-source@v1",
        changed_source_raw)
    _rejects(
        lambda: TRANSPORT.build_transport_batch(
            "fusion", n_reference, n_raw, [{
                "source_artifact": changed_source_reference,
                "source_raw": changed_source_raw,
                "transport_artifact": transported_reference,
                "transport_raw": transported_raw,
                "source_coordinate": {"f_k": 1},
            }]),
        "source-to-transport mathematical-coordinate change")

    changed_transport = copy.deepcopy(transported)
    changed_transport["N"][3][3] = 2
    changed_transport_raw = CI.canonical_bytes(changed_transport)
    changed_transport_reference = TRANSPORT.transported_presentation_reference(
        changed_transport_raw,
        TRANSPORT.PROPOSAL.FUSION_PRESENTATION_PROFILE)
    matching_changed_source = copy.deepcopy(changed_transport)
    matching_changed_source["cat"] = "source-category"
    matching_changed_source_raw = CI.canonical_bytes(matching_changed_source)
    matching_changed_source_reference = _reference(
        "transport-test-parent-mismatch-source", "json-document-source@v1",
        matching_changed_source_raw)
    _rejects(
        lambda: TRANSPORT.build_transport_batch(
            "fusion", n_reference, n_raw, [{
                "source_artifact": matching_changed_source_reference,
                "source_raw": matching_changed_source_raw,
                "transport_artifact": changed_transport_reference,
                "transport_raw": changed_transport_raw,
                "source_coordinate": {"f_k": 1},
            }]),
        "self-consistent source and presentation with a false N parent")

    changed_document = copy.deepcopy(document)
    changed_document["body"]["producer_normal_return_claimed"] = True
    changed_document["batch_id"] = TRANSPORT._BATCH_PREFIX + TRANSPORT._sha256(
        CI.canonical_bytes([
            TRANSPORT._BATCH_TAG, changed_document["body"]]))
    _rejects(
        lambda: TRANSPORT.loads_transport_batch(
            CI.canonical_bytes(changed_document)),
        "self-consistent producer normal-return claim")

    changed_lineage = copy.deepcopy(lineage)
    changed_lineage["body"]["producer_invocation_claimed"] = True
    changed_lineage["lineage_id"] = (
        TRANSPORT._LINEAGE_PREFIX + TRANSPORT._sha256(CI.canonical_bytes([
            TRANSPORT._LINEAGE_TAG, changed_lineage["body"]])))
    _rejects(
        lambda: TRANSPORT.loads_transport_lineage(
            CI.canonical_bytes(changed_lineage)),
        "self-consistent lineage producer invocation claim")

    print(
        "solver_verifier_transport_batch_test: source-to-transport lineage "
        "roundtrips exactly, producer/normal-return/raw-engine semantics are "
        "absent and fail closed, lossless many-source coalescing works, "
        "duplicate assignments and mathematical or parent-coordinate changes "
        "reject, and every authority remains false")


if __name__ == "__main__":
    main()
