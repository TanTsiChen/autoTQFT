#!/usr/bin/env python3
"""Explicit real smoke for one factorized local/C6/C7 evidence stack.

The three claim-specific successors consume the same deeply reopened discovery
but remain separate archives.  This test checks their exact joins and public
durable reopen; it does not combine their receipts into a lane-neutral member
or grant category, identity, novelty, admission, release, or product authority.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import tempfile

import canonical_identity as CI
import theory_factorized_braided_discovery as DISCOVERY
import theory_factorized_braided_independent_c6_archive as C6
import theory_factorized_braided_independent_c7_archive as C7
import theory_factorized_braided_local_verification_archive as LOCAL
import theory_factorized_fusion_discovery_test as FIXTURE


REPO = FIXTURE.REPO


def run_real():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        raise RuntimeError(
            "real factorized assurance stack requires exact Julia runtime")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-assurance-stack-real-") as temporary:
        root = Path(temporary)
        source_file = FIXTURE._source(
            str(root), blocking_profile="braided_fusion_category")
        discovery_output = root / "discovery"
        discovery = DISCOVERY.run(
            source_file, root=str(root), output_dir=str(discovery_output),
            repo=REPO, environment=os.environ.copy())
        if discovery["stage"] != "EXACT_BRAIDED_IDENTITY_RETURNED":
            raise AssertionError(
                "factorized assurance source did not reach exact identity")

        local_output = root / "local-verification"
        local = LOCAL.run_real(
            discovery_output, str(root), local_output, repo=REPO,
            environment=os.environ.copy())
        if LOCAL.reopen(
                discovery_output, str(root), local_output,
                local["manifest_id"], repo=REPO) != local:
            raise AssertionError(
                "factorized local verification changed under public reopen")

        c6_output = root / "independent-c6"
        c6 = C6.run_real(
            discovery_output, str(root), local_output, local["manifest_id"],
            c6_output, repo=REPO, environment=os.environ.copy())
        if C6.reopen(
                discovery_output, str(root), local_output,
                local["manifest_id"], c6_output, c6["manifest_id"],
                repo=REPO) != c6:
            raise AssertionError(
                "factorized independent C6 changed under public reopen")

        c7_output = root / "independent-c7"
        c7 = C7.run_real(
            discovery_output, str(root), c7_output, repo=REPO,
            environment=os.environ.copy())
        if C7.reopen(
                discovery_output, str(root), c7_output, c7["manifest_id"],
                repo=REPO) != c7:
            raise AssertionError(
                "factorized independent C7 changed under public reopen")

        identity_id = discovery["identity_result"]["artifact_id"]
        if not (
                local["source_identity_result_id"] == identity_id ==
                    c7["source_identity_result_id"] and
                c6["source_identity_result_id"] == identity_id and
                c6["source_verification_id"] == local["verification_id"] and
                local["member_count"] == c6["member_count"] == 1 and
                c7["joint_replay_count"] == 1 and
                local["public_durable_reopen_passed"] is True and
                c6["public_durable_reopen_passed"] is True and
                c7["public_durable_reopen_passed"] is True):
            raise AssertionError(
                "factorized assurance stack changed its one-member joins")
        for summary, fields in (
                (local, LOCAL._FALSE_AUTHORITIES),
                (c6, C6._FALSE_AUTHORITIES),
                (c7, C7._FALSE_AUTHORITIES)):
            if any(summary[field] is not False for field in fields):
                raise AssertionError(
                    "factorized assurance stack acquired authority")
        return {
            "source_identity_result_id": identity_id,
            "local_verification_id": local["verification_id"],
            "local_manifest_id": local["manifest_id"],
            "independent_c6_assurance_id": c6["assurance_id"],
            "independent_c6_manifest_id": c6["manifest_id"],
            "independent_c7_assurance_id": c7["assurance_id"],
            "independent_c7_manifest_id": c7["manifest_id"],
            "member_count": 1,
            "local_c4_c5_replay_count": 1,
            "independent_c6_fusion_replay_count": 1,
            "independent_c6_braided_replay_count": 1,
            "independent_c7_joint_replay_count": 1,
            "all_public_durable_reopens_passed": True,
            "lane_neutral_handoff_compiled": False,
            "scientific_authority": False,
            "category_validity_authority": False,
            "category_identity_authority": False,
            "equivalence_authority": False,
            "novelty_authority": False,
            "admission_authority": False,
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
            "theory factorized assurance stack: UNRUN "
            "(explicit --run-real required)")
        return 0
    print(CI.canonical_json(run_real()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
