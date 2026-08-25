#!/usr/bin/env python3
"""Thin structured-ansatz braided discovery plus independent C7 replay.

The predecessor owns exactification, causal F/R production, local C4/C5, and
the primary SP2 identity.  This successor freshly validates that complete
archive and calls the existing independent C7 implementation once for the
selected F presentation and once for its selected R child.  It owns no
solver, verifier, SP2 kernel, family quotient, durable aggregate, or authority.
"""

import argparse
import hashlib
import os

import atlas_fr_independent_c7 as C7
import canonical_identity as CI
import causal_discovery_braided_identity as IDENTITY
import theory_factorized_braided_discovery as BRAIDED


PROFILE = "structured-ansatz-to-braided-independent-c7@v1-candidate"

REPO = BRAIDED.REPO


class FactorizedBraidedIndependentC7Rejected(ValueError):
    """The braided archive or independent replay crossed this composition."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _load_exact(path, label):
    try:
        raw = open(path, "rb").read()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, UnicodeError, TypeError, ValueError) as exc:
        raise FactorizedBraidedIndependentC7Rejected(
            label + " could not be reopened") from exc
    if CI.canonical_bytes(document) != raw:
        raise FactorizedBraidedIndependentC7Rejected(
            label + " is not canonical exact JSON")
    return document


def _replay_summary(document, level):
    try:
        body = document["body"]
        if (
                document["schema"] != C7.MATH_SCHEMA or
                body["level"] != level or
                body["complete_sp2_envelope_agreement"] is not True or
                body["category_algebra_recomputed"] is not False or
                body["solver_invoked"] is not False or
                body["admission_authority"] is not False or
                body["released_authority"] is not False or
                body["writer_authority"] is not False or
                body["product_authority"] is not False):
            raise FactorizedBraidedIndependentC7Rejected(
                "independent C7 returned outside its exact scope")
        raw = CI.canonical_bytes(document)
        return {
            "schema": document["schema"],
            "artifact_id": (
                "factorized-braided-independent-c7-%s-sha256-%s" %
                (level.lower(), _sha256(raw))),
            "byte_count": len(raw),
            "sha256": _sha256(raw),
            "level": level,
            "based_ring_automorphism_order":
                body["based_ring_automorphism_order"],
            "complete_sp2_envelope_agreement": True,
        }
    except (KeyError, TypeError) as exc:
        raise FactorizedBraidedIndependentC7Rejected(
            "independent C7 result is incomplete") from exc


def _summary(predecessor, fusion_replay, braided_replay):
    result = dict(predecessor)
    result["profile"] = PROFILE
    result["stage"] = "INDEPENDENT_BRAIDED_C7_RETURNED"
    result["independent_c7_replays"] = [
        _replay_summary(fusion_replay, "F"),
        _replay_summary(braided_replay, "R"),
    ]
    accounting = dict(predecessor["execution_accounting"])
    accounting["independent_c7_invocation_count"] = 2
    result["execution_accounting"] = accounting
    return result


def run(source_candidate_file, *, root, output_dir, repo=REPO,
        environment=None):
    """Run the existing braided route, then independently replay F and R C7."""
    if environment is not None and dict(environment) != dict(os.environ):
        raise FactorizedBraidedIndependentC7Rejected(
            "braided and independent C7 stages require one process runtime")
    predecessor = BRAIDED.run(
        source_candidate_file, root=root, output_dir=output_dir, repo=repo,
        environment=environment)
    if predecessor["stage"] != "EXACT_BRAIDED_IDENTITY_RETURNED":
        result = dict(predecessor)
        result["profile"] = PROFILE
        result["independent_c7_replays"] = []
        return result

    result_root = os.path.join(
        os.path.realpath(output_dir), BRAIDED._BRAIDED_DIRECTORY)
    identity_path = os.path.join(result_root, IDENTITY.RESULT_FILE)
    identity = _load_exact(identity_path, "braided identity result")
    IDENTITY.validate_result(
        identity, os.path.join(
            os.path.realpath(output_dir), BRAIDED.BASE._CAMPAIGN_FILE),
        root=root, result_root=result_root, repo=repo)
    survivor = identity["body"]["survivor_identity_result"]["body"]
    fusion_replay = C7.replay_category_identity(
        survivor["logical_f"], survivor["fusion_semantic_parent"],
        level="F")
    braided_replay = C7.replay_category_identity(
        survivor["logical_r"], survivor["semantic_subject"], level="R")
    return _summary(predecessor, fusion_replay, braided_replay)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("command", nargs="?", choices=("run",))
    parser.add_argument("--root")
    parser.add_argument("--source-candidate")
    parser.add_argument("--output-dir")
    parser.add_argument("--repo", default=REPO)
    arguments = parser.parse_args(argv)
    if arguments.command is None:
        print(
            "factorized braided independent C7: UNRUN "
            "(explicit run command required)")
        return 0
    if not all((arguments.root, arguments.source_candidate,
                arguments.output_dir)):
        parser.error(
            "run requires --root, --source-candidate, and --output-dir")
    result = run(
        arguments.source_candidate, root=arguments.root,
        output_dir=arguments.output_dir, repo=arguments.repo,
        environment=os.environ.copy())
    print(CI.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
