#!/usr/bin/env python3
"""Explicit real smoke for one durable structured-ansatz C7 assurance."""

import argparse
import os
import tempfile

import canonical_identity as CI
import theory_factorized_braided_discovery as DISCOVERY
import theory_factorized_braided_independent_c7_archive as ARCHIVE_C7
import theory_factorized_fusion_discovery_test as FIXTURE


REPO = FIXTURE.REPO


def run_real():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        raise RuntimeError(
            "real factorized C7 archive integration requires exact Julia")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-braided-c7-archive-real-") as root:
        source_file = FIXTURE._source(
            root, blocking_profile="braided_fusion_category")
        discovery_output = os.path.join(root, "discovery")
        discovery = DISCOVERY.run(
            source_file, root=root, output_dir=discovery_output, repo=REPO,
            environment=os.environ.copy())
        if discovery["stage"] != "EXACT_BRAIDED_IDENTITY_RETURNED":
            raise AssertionError(
                "real factorized route did not produce a braided identity")
        assurance_output = os.path.join(root, "independent-c7")
        summary = ARCHIVE_C7.run_real(
            discovery_output, root, assurance_output, repo=REPO,
            environment=os.environ.copy())
        reopened = ARCHIVE_C7.reopen(
            discovery_output, root, assurance_output,
            summary["manifest_id"], repo=REPO)
        if summary != reopened:
            raise AssertionError(
                "real factorized C7 archive changed under public reopen")
        if (
                summary["joint_replay_count"] != 1 or
                summary["independent_sp2_envelope_agreed"] is not True or
                summary["public_durable_reopen_passed"] is not True):
            raise AssertionError(
                "real factorized C7 archive did not close one joint replay")
        if any(summary[field] is not False
               for field in ARCHIVE_C7._FALSE_AUTHORITIES):
            raise AssertionError(
                "real factorized C7 archive crossed its authority ceiling")
        return summary


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print(
            "theory factorized braided C7 archive real integration: UNRUN "
            "(explicit --run-real required)")
        return 0
    print(CI.canonical_json(run_real()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
