#!/usr/bin/env python3
"""Cheap physical-boundary controls for the factorized braided source."""

import os
from pathlib import Path
import tempfile

import canonical_identity as CI
import theory_factorized_braided_source_reopen as SOURCE


def _expect_rejected(action):
    try:
        action()
    except SOURCE.FactorizedBraidedSourceRejected:
        return
    raise AssertionError("factorized braided source accepted invalid bytes")


def _fixture(root):
    discovery = root / "discovery"
    braided = discovery / SOURCE.DISCOVERY._BRAIDED_DIRECTORY
    braided.mkdir(parents=True)
    campaign = discovery / SOURCE.DISCOVERY.BASE._CAMPAIGN_FILE
    campaign.write_bytes(b"fixture campaign\n")
    fusion_spec = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "QQ",
        "cat": "fixture",
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "F": {"fixture": True},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }
    braided_spec = dict(fusion_spec)
    braided_spec["R"] = {"fixture": True}
    fusion_raw = CI.canonical_bytes(fusion_spec)
    braided_raw = CI.canonical_bytes(braided_spec)
    fusion_subject = SOURCE.CONTRACT.artifact_reference(
        "complete-exact-nfr-presentation-sha256-" + "1" * 64,
        "complete-exact-nf-presentation@v1", fusion_raw)
    braided_subject = SOURCE.CONTRACT.artifact_reference(
        "complete-exact-nfr-presentation-sha256-" + "2" * 64,
        "complete-exact-nfr-presentation@v1", braided_raw)
    fusion_receipt = {
        "schema": SOURCE.CONTRACT.RECEIPT_SCHEMA,
        "receipt_id": "verification-receipt-sha256-" + "3" * 64,
        "body": {"parent_receipt_ids": []},
    }
    braided_receipt = {
        "schema": SOURCE.CONTRACT.RECEIPT_SCHEMA,
        "receipt_id": "verification-receipt-sha256-" + "4" * 64,
        "body": {"parent_receipt_ids": [fusion_receipt["receipt_id"]]},
    }
    def origin_state(name, proposal_reference, proposal_raw):
        producer_raw = CI.canonical_bytes({
            "schema": SOURCE.PROPOSAL.CATEGORY_OUTPUT_SCHEMA,
            "fixture": name,
        })
        producer_reference = SOURCE.CONTRACT.artifact_reference(
            "category-producer-output-" + name,
            SOURCE.PROPOSAL.CATEGORY_OUTPUT_SCHEMA, producer_raw)
        origin = SOURCE.PROPOSAL._origin_document(
            "category_coordinates", "focused-" + name + "-route",
            "source_blind_discovery", [proposal_reference],
            [producer_reference], "focused-raw-" + name, 1,
            proposal_reference)
        raw = CI.canonical_bytes(origin)
        reference = SOURCE.CONTRACT.artifact_reference(
            origin["origin_id"], origin["schema"], raw)
        return {
            "batch_state": {
                "origin_artifacts": [reference],
                "resolver": {
                    reference["artifact_id"]: raw,
                    proposal_reference["artifact_id"]: proposal_raw,
                    producer_reference["artifact_id"]: producer_raw,
                },
            },
        }, reference, raw, producer_reference, producer_raw

    (
        fusion_state, fusion_origin_reference, fusion_origin_raw,
        fusion_producer_reference, fusion_producer_raw,
    ) = origin_state("fusion", fusion_subject, fusion_raw)
    (
        braided_state, braided_origin_reference, braided_origin_raw,
        braided_producer_reference, braided_producer_raw,
    ) = origin_state("braided", braided_subject, braided_raw)

    def receipt_reference(receipt):
        return SOURCE.CONTRACT.artifact_reference(
            receipt["receipt_id"], receipt["schema"],
            CI.canonical_bytes(receipt))

    kernel = {"schema": SOURCE.SURVIVOR.KERNEL_SCHEMA, "fixture": True}
    survivor = {
        "body": {
            "fusion_archive_binding": {
                "presentation": fusion_subject,
                "receipt": receipt_reference(fusion_receipt),
            },
            "braided_archive_binding": {
                "presentation": braided_subject,
                "receipt": receipt_reference(braided_receipt),
            },
            "kernel": kernel,
            "logical_n": {"id": "logical-n"},
            "logical_f": {"id": "logical-f"},
            "logical_r": {"id": "logical-r"},
            "fusion_semantic_parent": {"id": "fusion-sp2"},
            "semantic_subject": {"id": "braided-sp2"},
        },
    }
    fusion_summary = {
        "verification_rows": [{
            "proposal_reference": fusion_subject,
            "receipt": fusion_receipt,
        }],
    }
    braided_summary = {
        "verification_rows": [{
            "proposal_reference": braided_subject,
            "receipt": braided_receipt,
        }],
    }
    parent = {
        "body": {
            "fusion_attempt": fusion_summary,
            "braiding_attempts": [{"attempt": braided_summary}],
            "selected": {
                "parent_verification_ordinal": 1,
                "parent_proposal_reference": fusion_subject,
                "parent_receipt_id": fusion_receipt["receipt_id"],
                "braiding_attempt_ordinal": 1,
                "child_verification_ordinal": 1,
                "child_proposal_reference": braided_subject,
                "child_receipt_id": braided_receipt["receipt_id"],
            },
        },
    }
    identity = {
        "schema": SOURCE.IDENTITY.SCHEMA,
        "body": {
            "outcome": "EXACT_IDENTITY_ESTABLISHED",
            "survivor_identity_result": survivor,
        },
    }
    identity_path = braided / SOURCE.IDENTITY.RESULT_FILE
    parent_path = braided / SOURCE.IDENTITY.BRAIDED.RESULT_FILE
    subject_path = braided / SOURCE.IDENTITY.BRAIDED.OUTPUT_SPEC_FILE
    parent_path.write_bytes(CI.canonical_bytes(parent))
    identity_path.write_bytes(CI.canonical_bytes(identity))
    subject_path.write_bytes(braided_raw)
    return {
        "discovery": discovery,
        "identity_path": identity_path,
        "subject_path": subject_path,
        "identity": identity,
        "survivor": survivor,
        "parent": parent,
        "fusion_summary": fusion_summary,
        "braided_summary": braided_summary,
        "fusion_subject": fusion_subject,
        "braided_subject": braided_subject,
        "fusion_raw": fusion_raw,
        "braided_raw": braided_raw,
        "fusion_receipt": fusion_receipt,
        "braided_receipt": braided_receipt,
        "fusion_state": fusion_state,
        "braided_state": braided_state,
        "fusion_origin_reference": fusion_origin_reference,
        "fusion_origin_raw": fusion_origin_raw,
        "braided_origin_reference": braided_origin_reference,
        "braided_origin_raw": braided_origin_raw,
        "fusion_producer_reference": fusion_producer_reference,
        "fusion_producer_raw": fusion_producer_raw,
        "braided_producer_reference": braided_producer_reference,
        "braided_producer_raw": braided_producer_raw,
    }


def main():
    original_identity = SOURCE.IDENTITY.validate_result
    original_survivor = SOURCE.SURVIVOR._validate_document
    original_spec = SOURCE.SURVIVOR._load_spec
    original_summary = SOURCE.IDENTITY.BRAIDED._reopen_attempt_summary
    original_receipt = SOURCE.CONTRACT.validate_verification_receipt
    original_document_reference = SOURCE.CONTRACT.document_reference
    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-source-reopen-") as temporary:
        root = Path(temporary)
        fixture = _fixture(root)
        discovery = fixture["discovery"]
        subject_path = fixture["subject_path"]
        identity = fixture["identity"]
        survivor = fixture["survivor"]
        spec_raw = fixture["braided_raw"]
        entered = []

        def validate_identity(document, campaign_path, *, root, result_root,
                              repo):
            entered.append((campaign_path, root, result_root, repo))
            assert document == identity
            return document

        def validate_survivor(document):
            assert document == survivor
            return document

        def load_spec(raw, _label):
            return CI.loads_exact_json(raw.decode("utf-8"))

        def reopen_summary(summary, _base, role):
            if role == "fusion":
                assert summary == fixture["fusion_summary"]
                reference = summary["verification_rows"][0][
                    "proposal_reference"]
                return fixture["fusion_state"], {
                    reference["artifact_id"]: fixture["fusion_raw"]}
            assert role == "braiding"
            assert summary == fixture["braided_summary"]
            reference = summary["verification_rows"][0][
                "proposal_reference"]
            return fixture["braided_state"], {
                reference["artifact_id"]: fixture["braided_raw"]}

        def validate_receipt(document):
            assert document in (
                fixture["fusion_receipt"], fixture["braided_receipt"])
            return document

        def document_reference(document):
            validate_receipt(document)
            return SOURCE.CONTRACT.artifact_reference(
                document["receipt_id"], document["schema"],
                CI.canonical_bytes(document))

        def install(identity_validator):
            SOURCE.IDENTITY.validate_result = identity_validator
            SOURCE.SURVIVOR._validate_document = validate_survivor
            SOURCE.SURVIVOR._load_spec = load_spec
            SOURCE.IDENTITY.BRAIDED._reopen_attempt_summary = reopen_summary
            SOURCE.CONTRACT.validate_verification_receipt = validate_receipt
            SOURCE.CONTRACT.document_reference = document_reference

        def restore():
            SOURCE.IDENTITY.validate_result = original_identity
            SOURCE.SURVIVOR._validate_document = original_survivor
            SOURCE.SURVIVOR._load_spec = original_spec
            SOURCE.IDENTITY.BRAIDED._reopen_attempt_summary = original_summary
            SOURCE.CONTRACT.validate_verification_receipt = original_receipt
            SOURCE.CONTRACT.document_reference = original_document_reference

        install(validate_identity)
        try:
            reopened = SOURCE.reopen(
                str(discovery), str(root), repo="/fixture/repository")
        finally:
            restore()
        assert len(entered) == 1
        assert reopened["identity"] == identity
        assert reopened["subject_raw"] == spec_raw
        assert reopened["subject"] == survivor["body"][
            "braided_archive_binding"]["presentation"]
        assert reopened["kernel"] == survivor["body"]["kernel"]
        assert reopened["kernel_raw"] == CI.canonical_bytes(
            survivor["body"]["kernel"])
        assert reopened["fusion_subject_raw"] == fixture["fusion_raw"]
        assert reopened["braided_subject_raw"] == fixture["braided_raw"]
        assert reopened["fusion_receipt"] == fixture["fusion_receipt"]
        assert reopened["braided_receipt"] == fixture["braided_receipt"]
        assert reopened["origin_assignments"] == tuple(sorted((
            (fixture["braided_origin_reference"],
             fixture["braided_origin_raw"]),
            (fixture["fusion_origin_reference"],
             fixture["fusion_origin_raw"]),
        ), key=lambda row: row[0]["artifact_id"]))
        assert reopened["origin_closure_assignments"] == tuple(sorted((
            (fixture["fusion_subject"], fixture["fusion_raw"]),
            (fixture["braided_subject"], fixture["braided_raw"]),
            (fixture["fusion_producer_reference"],
             fixture["fusion_producer_raw"]),
            (fixture["braided_producer_reference"],
             fixture["braided_producer_raw"]),
        ), key=lambda row: row[0]["artifact_id"]))
        assert reopened["logical_n"] == survivor["body"]["logical_n"]
        assert reopened["fusion_sp2_identity"] == survivor["body"][
            "fusion_semantic_parent"]
        assert reopened["braided_sp2_identity"] == survivor["body"][
            "semantic_subject"]

        def drift_identity(*_args, **_keywords):
            subject_path.write_bytes(spec_raw + b" ")

        install(drift_identity)
        try:
            _expect_rejected(lambda: SOURCE.reopen(
                str(discovery), str(root), repo="/fixture/repository"))
        finally:
            restore()
        subject_path.write_bytes(spec_raw)

        linked = root / "linked-discovery"
        os.symlink(discovery, linked)
        _expect_rejected(lambda: SOURCE.reopen(
            str(linked), str(root), repo="/fixture/repository"))

        repository = root / "repository"
        repository.mkdir()
        output = root / "output"
        assert SOURCE.require_fresh_output(
            output, discovery, {}, repo=repository) == output.resolve()
        existing = root / "existing-output"
        existing.mkdir()
        _expect_rejected(lambda: SOURCE.require_fresh_output(
            existing, discovery, {}, repo=repository))
        _expect_rejected(lambda: SOURCE.require_fresh_output(
            discovery / "nested-output", discovery, {}, repo=repository))
        _expect_rejected(lambda: SOURCE.require_fresh_output(
            repository / "nested-output", discovery, {}, repo=repository))
        depot = root / "depot"
        depot.mkdir()
        _expect_rejected(lambda: SOURCE.require_fresh_output(
            depot / "nested-output", discovery,
            {"JULIA_DEPOT_PATH": str(depot)}, repo=repository))

    print(
        "theory_factorized_braided_source_reopen_test=PASS "
        "identity_and_spec_stable=true selected_reference_bound=true "
        "symlink_rejected=true output_isolated=true authority=false")


if __name__ == "__main__":
    main()
