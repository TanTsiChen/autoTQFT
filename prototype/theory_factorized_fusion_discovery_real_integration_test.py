#!/usr/bin/env python3
"""Explicit real smoke for the factorized fusion composition.

The test is default-unrun.  Its explicit route starts from a structured Z3
ansatz, executes the ordinary causal producer/local verifier, then executes
and freshly validates the independent replay.  It grants no identity,
novelty, admission, release, or product authority.
"""

import argparse
import os
import tempfile

import canonical_identity as CI
import causal_discovery_positive as POSITIVE
import causal_discovery_positive_replay as REPLAY
import theory_factorized_fusion_discovery as PIPELINE
import theory_factorized_fusion_discovery_test as FIXTURE


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def run_real():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        raise RuntimeError(
            "real factorized fusion integration requires exact Julia runtime")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-fusion-real-") as root:
        source_file = FIXTURE._source(root)
        output = os.path.join(root, "output")
        summary = PIPELINE.run(
            source_file, root=root, output_dir=output, repo=REPO,
            environment=os.environ.copy())
        if (
                summary["stage"] !=
                    "INDEPENDENT_FUSION_REPLAY_RETURNED" or
                summary["causal_result"]["outcome"] !=
                    "VERIFIED_POSITIVE" or
                summary["independent_replay"] is None):
            raise AssertionError(
                "real factorized fusion route did not reach fresh replay")

        campaign_path = os.path.join(output, "discovery-campaign.json")
        causal_root = os.path.join(output, "causal")
        causal_path = os.path.join(causal_root, POSITIVE.RESULT_FILE)
        replay_path = os.path.join(output, "independent-replay.json")
        causal = CI.loads_exact_json(open(
            causal_path, encoding="utf-8").read())
        replay = CI.loads_exact_json(open(
            replay_path, encoding="utf-8").read())
        POSITIVE.validate_result(
            causal, campaign_path, root=root,
            result_root=causal_root, repo=REPO)
        REPLAY.validate_replay(
            replay, causal_path, campaign_path, root=root, repo=REPO,
            environment=os.environ.copy())
        if replay["body"]["math_result"]["outcome"] != "PROVED":
            raise AssertionError("persisted independent fusion replay failed")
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
                "factorized fusion summary crossed its authority ceiling")
        return summary


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print(
            "theory factorized fusion real integration: UNRUN "
            "(explicit --run-real required)")
        return 0
    summary = run_real()
    print(CI.canonical_json(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
