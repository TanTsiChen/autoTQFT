#!/usr/bin/env python3
"""Explicit real smoke from one factorized source to the common member.

This route constructs one exact braided discovery, archives genuine primary,
independent, and composite C6 receipts for both F and R, archives the
independent joint C7 result, and finally compiles the process-local
lane-neutral member.  It grants no admission, release, novelty, writer, or
product authority and is default-unrun.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import tempfile

import canonical_identity as CI
import solver_verifier_lane_neutral_verified_category as COMMON
import theory_factorized_braided_discovery as DISCOVERY
import theory_factorized_braided_independent_c7_archive as C7
import theory_factorized_braided_two_path_c6_archive as C6
import theory_factorized_braided_verified_category_adapter as ADAPTER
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
        source_file = FIXTURE._source(
            str(root), blocking_profile="braided_fusion_category")
        discovery_output = root / "discovery"
        discovery = DISCOVERY.run(
            source_file, root=str(root), output_dir=str(discovery_output),
            repo=REPO, environment=os.environ.copy())
        if discovery["stage"] != "EXACT_BRAIDED_IDENTITY_RETURNED":
            raise AssertionError(
                "factorized source did not reach exact braided identity")

        c6_output = root / "two-path-c6"
        c6 = C6.run_real(
            discovery_output, root, c6_output, repo=REPO,
            environment=os.environ.copy())
        c7_output = root / "independent-c7"
        c7 = C7.run_real(
            discovery_output, str(root), c7_output, repo=REPO,
            environment=os.environ.copy())
        compiled = ADAPTER.compile_factorized_verified_member(
            discovery_output, root, c6_output, c6["manifest_id"],
            c7_output, c7["manifest_id"], repo=REPO)
        member = compiled["verified_category_member"]
        COMMON.validate_member_with_artifacts(
            member, compiled["artifact_bytes_by_id"])
        identity_id = discovery["identity_result"]["artifact_id"]
        if not (
                c6["source_identity_result_id"] == identity_id ==
                    c7["source_identity_result_id"] and
                c6["public_durable_reopen_passed"] is True and
                c7["public_durable_reopen_passed"] is True and
                c6["all_six_receipts_proved"] is True and
                member["body"]["category_algebra_not_recomputed"] is True):
            raise AssertionError(
                "factorized common-member evidence joins changed")
        if any(compiled[field] is not False for field in (
                "standalone_durable_authority", "scientific_authority",
                "category_admission_authority", "release_authority",
                "writer_authority", "product_authority")):
            raise AssertionError(
                "factorized common-member adapter acquired authority")
        return {
            "source_identity_result_id": identity_id,
            "two_path_c6_assurance_id": c6["assurance_id"],
            "two_path_c6_manifest_id": c6["manifest_id"],
            "independent_c7_assurance_id": c7["assurance_id"],
            "independent_c7_manifest_id": c7["manifest_id"],
            "lane_neutral_member_id": member["member_id"],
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
