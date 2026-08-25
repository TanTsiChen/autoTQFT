#!/usr/bin/env python3
"""Explicit real smoke from one factorized source to the common member.

This route exercises the claim-specific single-candidate campaign over one
fixed Z3 control.  That owner composes discovery, C6, C7, and the registered
lane-neutral archive in a sibling staging directory and publishes only the
final durable closure.  It grants no admission, release, novelty, writer, or
product authority and is default-unrun.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import tempfile

import canonical_identity as CI
import theory_factorized_braided_single_candidate_campaign as CAMPAIGN
import theory_factorized_fusion_discovery_test as FIXTURE


REPO = FIXTURE.REPO


def run_real():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        raise RuntimeError(
            "factorized lane-neutral smoke requires exact Julia runtime")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-lane-neutral-real-") as temporary:
        root = Path(temporary)
        source_root = root / "input"
        source_root.mkdir()
        source_file = FIXTURE._source(
            str(source_root), blocking_profile="braided_fusion_category")
        lane_archive_output = root / "lane-neutral-archive"
        result = CAMPAIGN.run_real(
            str(source_root), source_file, lane_archive_output, repo=REPO,
            environment=os.environ.copy())
        reopened = CAMPAIGN.reopen(
            lane_archive_output,
            result["lane_neutral_archive_manifest_id"])
        if not (
                result["candidate_count"] == 1 and
                result["completed_candidate_count"] == 1 and
                result["incomplete_candidate_count"] == 0 and
                result["public_durable_reopen_passed"] is True and
                reopened["verified_category_member"] ==
                    result["verified_category_member"] and
                reopened["root_count"] == 1 and
                reopened["source_primary_receipt_internal_artifacts_rehydrated"]
                    is False and
                reopened["c6_receipt_dependencies_resolved"] is True and
                reopened["category_algebra_recomputed"] is False and
                reopened["public_durable_reopen_passed"] is True):
            raise AssertionError(
                "factorized common-member evidence joins changed")
        if (any(result[field] is not False for field in (
                "standalone_authority", "scientific_authority",
                "admission_authority", "release_authority",
                "writer_authority", "product_authority")) or
                any(reopened[field] is not False for field in (
                    "standalone_authority", "scientific_authority",
                    "admission_authority", "release_authority",
                    "writer_authority", "product_authority"))):
            raise AssertionError(
                "factorized common-member closure acquired authority")
        return {
            "candidate_batch_id": result["candidate_batch_id"],
            "candidate_record_id": result["candidate_record_id"],
            "lane_neutral_member_id": result[
                "verified_category_member"]["artifact_id"],
            "lane_neutral_archive_manifest_id": result[
                "lane_neutral_archive_manifest_id"],
            "lane_neutral_archive_artifact_count": result["artifact_count"],
            "fusion_receipt_count": 3,
            "braided_receipt_count": 3,
            "all_public_durable_reopens_passed": True,
            "category_algebra_recomputed": False,
            "standalone_durable_authority": False,
            "scientific_authority": False,
            "category_admission_authority": False,
            "release_authority": False,
            "writer_authority": False,
            "product_authority": False,
        }


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print(
            "theory factorized braided lane-neutral integration: UNRUN "
            "(explicit --run-real required)")
        return 0
    print(CI.canonical_json(run_real()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
