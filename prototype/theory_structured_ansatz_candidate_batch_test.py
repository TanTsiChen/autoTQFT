#!/usr/bin/env python3
"""Cheap controls for finite untrusted structured-ansatz input batches."""

import contextlib
import io
import os
from pathlib import Path
import tempfile

import canonical_identity as CI
import theory_candidate as CANDIDATE
import theory_based_ring_ansatz_exactifier_test as FIXTURE
import theory_structured_ansatz_candidate_batch as BATCH


def _candidate(root, ordinal, *, blocking_profile="braided_fusion_category",
               producer_kind="untrusted_worker"):
    payload_directory = os.path.join(root, "payloads")
    os.makedirs(payload_directory, exist_ok=True)
    payload_relative = "payloads/ansatz-%02d.json" % ordinal
    ansatz = FIXTURE._z3_ansatz()
    ansatz["ansatz_key"] = "z3-batch-control-%02d" % ordinal
    with open(os.path.join(root, payload_relative), "wb") as handle:
        handle.write(CI.canonical_bytes(ansatz))
    envelope = CANDIDATE.build_envelope(
        root, payload_relative, "structured_ansatz", "application/json",
        BATCH.EXACTIFIER.ANSATZ_SCHEMA, "category_coordinate", producer_kind,
        "structured-ansatz-batch-control@v1", "scalar@v1",
        blocking_profile, ["object_existence"])
    envelope_relative = "candidate-%02d.json" % ordinal
    with open(os.path.join(root, envelope_relative), "wb") as handle:
        handle.write(CI.canonical_bytes(envelope))
    return envelope_relative


def _reject(callback, label):
    try:
        callback()
    except BATCH.StructuredAnsatzCandidateBatchRejected:
        return
    raise AssertionError("candidate batch accepted " + label)


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert BATCH.main([]) == 0
    assert stream.getvalue() == (
        "structured-ansatz candidate batch: UNRUN "
        "(explicit build or validate required)\n")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-structured-ansatz-batch-") as root:
        first = _candidate(root, 1)
        second = _candidate(root, 2, producer_kind="human_proposal")
        document = BATCH.build(
            root, [first, second],
            blocking_profile="braided_fusion_category")
        raw = CI.canonical_bytes(document)
        assert BATCH.loads(raw, root=root) == document
        assert document["body"]["candidate_count"] == 2
        assert [row["candidate_ordinal"] for row in document[
            "body"]["candidates"]] == [1, 2]
        assert [row["producer_kind"] for row in document[
            "body"]["candidates"]] == ["untrusted_worker", "human_proposal"]
        assert all(
            document["body"][field] is False
            for field in BATCH._FALSE_AUTHORITIES)
        assert document["body"]["execution_started"] is False
        assert document["body"]["exactification_started"] is False
        assert document["body"]["solver_invoked"] is False
        assert document["body"]["verifier_invoked"] is False

        reversed_document = BATCH.build(
            root, [second, first],
            blocking_profile="braided_fusion_category")
        assert reversed_document["batch_id"] != document["batch_id"]
        assert [row["candidate_record_id"] for row in reversed_document[
            "body"]["candidates"]] == list(reversed([
                row["candidate_record_id"]
                for row in document["body"]["candidates"]]))

        _reject(lambda: BATCH.build(
            root, [], blocking_profile="braided_fusion_category"),
            "an empty plan")
        _reject(lambda: BATCH.build(
            root, first, blocking_profile="braided_fusion_category"),
            "a string in place of an ordered sequence")
        _reject(lambda: BATCH.build(
            root, [first, first],
            blocking_profile="braided_fusion_category"),
            "a duplicate candidate")
        duplicate_payload = CANDIDATE.build_envelope(
            root, document["body"]["candidates"][0]["payload_file"],
            "structured_ansatz", "application/json",
            BATCH.EXACTIFIER.ANSATZ_SCHEMA, "category_coordinate",
            "main_agent", "duplicate-payload-control@v1", "scalar@v1",
            "braided_fusion_category", ["object_existence"])
        duplicate_file = "candidate-duplicate-payload.json"
        with open(os.path.join(root, duplicate_file), "wb") as handle:
            handle.write(CI.canonical_bytes(duplicate_payload))
        _reject(lambda: BATCH.build(
            root, [first, duplicate_file],
            blocking_profile="braided_fusion_category"),
            "duplicate payload bytes under a second provenance")
        _reject(lambda: BATCH.build(
            root, [first], blocking_profile="unsupported"),
            "an unsupported route")

        fusion_only = _candidate(root, 3, blocking_profile="fusion_category")
        _reject(lambda: BATCH.build(
            root, [fusion_only],
            blocking_profile="braided_fusion_category"),
            "a candidate from another blocking profile")

        forged = CI.loads_exact_json(CI.canonical_json(document))
        forged["body"]["candidate_count"] = True
        forged["batch_id"] = BATCH._batch_id(forged["body"])
        _reject(lambda: BATCH.validate(forged, root=root),
                "bool-as-integer accounting")
        forged = CI.loads_exact_json(CI.canonical_json(document))
        forged["body"]["scientific_authority"] = True
        forged["batch_id"] = BATCH._batch_id(forged["body"])
        _reject(lambda: BATCH.validate(forged, root=root),
                "scientific authority")

        first_payload = document["body"]["candidates"][0]["payload_file"]
        with open(os.path.join(root, first_payload), "ab") as handle:
            handle.write(b"\n")
        _reject(lambda: BATCH.loads(raw, root=root), "changed payload bytes")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-structured-ansatz-batch-symlink-") as root:
        source = _candidate(root, 1)
        os.symlink(source, os.path.join(root, "alias.json"))
        _reject(lambda: BATCH.build(
            root, ["alias.json"],
            blocking_profile="braided_fusion_category"),
            "a symlinked envelope")

    source = Path(BATCH.__file__).read_text(encoding="utf-8")
    for forbidden in (
            "exactify_to_n_only_candidate(", "exactify_with_observation(",
            ".run(", "verify_many(", "subprocess", "COMPLETE.json"):
        assert forbidden not in source
    print(
        "theory_structured_ansatz_candidate_batch_test=PASS candidates=2 "
        "order_bound=true payloads_untrusted=true execution=false "
        "authority=false")


if __name__ == "__main__":
    main()
