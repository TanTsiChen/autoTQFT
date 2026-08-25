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
    spec = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "QQ",
        "cat": "fixture",
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "F": {"fixture": True},
        "R": {"fixture": True},
        "unrecognised": [],
        "multiplicity_free": True,
    }
    spec_raw = CI.canonical_bytes(spec)
    subject = SOURCE.CONTRACT.artifact_reference(
        "complete-exact-nfr-presentation-sha256-" + "1" * 64,
        "complete-exact-nfr-presentation@v1", spec_raw)
    kernel = {"schema": SOURCE.SURVIVOR.KERNEL_SCHEMA, "fixture": True}
    survivor = {
        "body": {
            "braided_archive_binding": {"presentation": subject},
            "kernel": kernel,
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
    subject_path = braided / SOURCE.IDENTITY.BRAIDED.OUTPUT_SPEC_FILE
    identity_path.write_bytes(CI.canonical_bytes(identity))
    subject_path.write_bytes(spec_raw)
    return discovery, identity_path, subject_path, identity, survivor, spec_raw


def main():
    original_identity = SOURCE.IDENTITY.validate_result
    original_survivor = SOURCE.SURVIVOR._validate_document
    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-source-reopen-") as temporary:
        root = Path(temporary)
        (discovery, _identity_path, subject_path, identity, survivor,
         spec_raw) = _fixture(root)
        entered = []

        def validate_identity(document, campaign_path, *, root, result_root,
                              repo):
            entered.append((campaign_path, root, result_root, repo))
            assert document == identity
            return document

        def validate_survivor(document):
            assert document == survivor
            return document

        SOURCE.IDENTITY.validate_result = validate_identity
        SOURCE.SURVIVOR._validate_document = validate_survivor
        try:
            reopened = SOURCE.reopen(
                str(discovery), str(root), repo="/fixture/repository")
        finally:
            SOURCE.IDENTITY.validate_result = original_identity
            SOURCE.SURVIVOR._validate_document = original_survivor
        assert len(entered) == 1
        assert reopened["identity"] == identity
        assert reopened["subject_raw"] == spec_raw
        assert reopened["subject"] == survivor["body"][
            "braided_archive_binding"]["presentation"]
        assert reopened["kernel"] == survivor["body"]["kernel"]
        assert reopened["kernel_raw"] == CI.canonical_bytes(
            survivor["body"]["kernel"])

        def drift_identity(*_args, **_keywords):
            subject_path.write_bytes(spec_raw + b" ")

        SOURCE.IDENTITY.validate_result = drift_identity
        SOURCE.SURVIVOR._validate_document = validate_survivor
        try:
            _expect_rejected(lambda: SOURCE.reopen(
                str(discovery), str(root), repo="/fixture/repository"))
        finally:
            SOURCE.IDENTITY.validate_result = original_identity
            SOURCE.SURVIVOR._validate_document = original_survivor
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
