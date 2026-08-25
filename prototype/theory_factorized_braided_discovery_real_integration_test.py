#!/usr/bin/env python3
"""Explicit real smoke for structured ansatz to braided SP2 identity."""

import argparse
import os
import tempfile

import canonical_identity as CI
import causal_discovery_braided_identity as IDENTITY
import theory_factorized_braided_discovery as PIPELINE
import theory_factorized_fusion_discovery_test as FIXTURE


REPO = FIXTURE.REPO


def run_real():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        raise RuntimeError(
            "real factorized braided integration requires exact Julia runtime")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-braided-real-") as root:
        source_file = FIXTURE._source(
            root, blocking_profile="braided_fusion_category")
        output = os.path.join(root, "output")
        summary = PIPELINE.run(
            source_file, root=root, output_dir=output, repo=REPO,
            environment=os.environ.copy())
        if (
                summary["stage"] != "EXACT_BRAIDED_IDENTITY_RETURNED" or
                summary["braided_result"]["outcome"] !=
                    "VERIFIED_BRAIDED_POSITIVE" or
                summary["identity_result"]["outcome"] !=
                    "EXACT_IDENTITY_ESTABLISHED"):
            raise AssertionError(
                "real factorized braided route did not reach SP2 identity")
        if summary["execution_accounting"][
                "independent_c7_invocation_count"] != 0:
            raise AssertionError(
                "factorized braided smoke invented independent C7")

        result_root = os.path.join(output, "braided")
        identity_path = os.path.join(result_root, IDENTITY.RESULT_FILE)
        identity = CI.loads_exact_json(open(
            identity_path, encoding="utf-8").read())
        campaign_path = os.path.join(output, "discovery-campaign.json")
        IDENTITY.validate_result(
            identity, campaign_path, root=root,
            result_root=result_root, repo=REPO)
        if any(summary[field] is not False for field in (
                "scientific_authority", "execution_authority",
                "resume_authority", "standalone_evidence_authority",
                "category_validity_authority",
                "category_existence_authority",
                "category_identity_authority", "equivalence_authority",
                "novelty_authority", "admission_authority",
                "release_authority", "writer_authority",
                "product_authority")):
            raise AssertionError(
                "factorized braided summary crossed its authority ceiling")
        return summary


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print(
            "theory factorized braided real integration: UNRUN "
            "(explicit --run-real required)")
        return 0
    print(CI.canonical_json(run_real()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
