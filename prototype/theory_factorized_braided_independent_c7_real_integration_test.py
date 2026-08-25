#!/usr/bin/env python3
"""Explicit real smoke for structured ansatz through independent F/R C7."""

import argparse
import os
import tempfile

import canonical_identity as CI
import theory_factorized_braided_independent_c7 as PIPELINE
import theory_factorized_fusion_discovery_test as FIXTURE


REPO = FIXTURE.REPO


def run_real():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        raise RuntimeError(
            "real factorized braided C7 integration requires exact Julia")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-braided-c7-real-") as root:
        source_file = FIXTURE._source(
            root, blocking_profile="braided_fusion_category")
        summary = PIPELINE.run(
            source_file, root=root, output_dir=os.path.join(root, "output"),
            repo=REPO, environment=os.environ.copy())
        if (
                summary["stage"] != "INDEPENDENT_BRAIDED_C7_RETURNED" or
                [row["level"] for row in summary[
                    "independent_c7_replays"]] != ["F", "R"] or
                not all(row["complete_sp2_envelope_agreement"] is True
                        for row in summary["independent_c7_replays"]) or
                summary["execution_accounting"][
                    "independent_c7_invocation_count"] != 2):
            raise AssertionError(
                "real factorized braided route did not reach independent C7")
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
                "factorized braided C7 summary crossed its authority ceiling")
        return summary


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print(
            "theory factorized braided C7 real integration: UNRUN "
            "(explicit --run-real required)")
        return 0
    print(CI.canonical_json(run_real()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
