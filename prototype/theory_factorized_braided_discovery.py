#!/usr/bin/env python3
"""Thin structured-ansatz to braided F/R and SP2 composition.

The shared structured-ansatz preparation is owned by
``theory_factorized_fusion_discovery``.  This successor only selects the
existing braided discovery-plus-identity owner.  It introduces no new
producer, verifier, SP2 kernel, durable aggregate, or scientific authority.
"""

import argparse
import os

import canonical_identity as CI
import causal_discovery_braided_identity as IDENTITY
import theory_factorized_fusion_discovery as BASE


PROFILE = "structured-ansatz-to-braided-sp2-identity@v1-candidate"
_BLOCKING_PROFILE = "braided_fusion_category"
_BRAIDED_DIRECTORY = "braided"

REPO = BASE.REPO


class FactorizedBraidedDiscoveryRejected(ValueError):
    """The prepared campaign or braided result crossed this composition."""


def _load_exact(path, label):
    if os.path.islink(path) or not os.path.isfile(path):
        raise FactorizedBraidedDiscoveryRejected(label + " is unavailable")
    try:
        raw = open(path, "rb").read()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, UnicodeError, TypeError, ValueError) as exc:
        raise FactorizedBraidedDiscoveryRejected(
            label + " could not be read exactly") from exc
    if CI.canonical_bytes(document) != raw:
        raise FactorizedBraidedDiscoveryRejected(
            label + " is not canonical exact JSON")
    return document


def _load_parent(result_root):
    path = os.path.join(result_root, IDENTITY.BRAIDED.RESULT_FILE)
    try:
        raw = open(path, "rb").read()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, UnicodeError, TypeError, ValueError) as exc:
        raise FactorizedBraidedDiscoveryRejected(
            "braided parent result could not be reopened") from exc
    if CI.canonical_bytes(document) != raw:
        raise FactorizedBraidedDiscoveryRejected(
            "braided parent result is not canonical exact JSON")
    return document


def _summary(prepared, parent, identity):
    positive = identity["body"]["outcome"] == "EXACT_IDENTITY_ESTABLISHED"
    parent_positive = parent["body"]["outcome"] == "VERIFIED_BRAIDED_POSITIVE"
    if positive != parent_positive:
        raise FactorizedBraidedDiscoveryRejected(
            "braided identity outcome differs from its parent discovery")
    fusion = parent["body"].get("fusion_attempt")
    braiding = parent["body"].get("braiding_attempts", [])
    completed_children = [
        row for row in braiding if row["status"] == "COMPLETED"
    ]
    return {
        "profile": PROFILE,
        "stage": (
            "EXACT_BRAIDED_IDENTITY_RETURNED"
            if positive else "CAUSAL_BRAIDED_UNRESOLVED"),
        "source_candidate": BASE._reference(
            prepared["source"], "candidate_record_id"),
        "exactification_observation": BASE._reference(
            prepared["exactification"], "observation_id"),
        "exactified_candidate": BASE._reference(
            prepared["successor"], "candidate_record_id"),
        "discovery_campaign": BASE._reference(
            prepared["campaign"], "campaign_id"),
        "braided_result": {
            **BASE._reference(parent, "result_id"),
            "outcome": parent["body"]["outcome"],
        },
        "identity_result": {
            **BASE._reference(identity, "result_id"),
            "outcome": identity["body"]["outcome"],
        },
        "execution_accounting": {
            "ansatz_exactifier_invocation_count": 1,
            "campaign_builder_invocation_count": 1,
            "braided_discovery_invocation_count": 1,
            "fusion_completed_attempt_count": 1 if fusion is not None else 0,
            "braiding_completed_attempt_count": len(completed_children),
            "sp2_identity_invocation_count": 1 if positive else 0,
            "independent_c7_invocation_count": 0,
        },
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_evidence_authority": False,
        "category_validity_authority": False,
        "category_existence_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "novelty_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def run(source_candidate_file, *, root, output_dir, repo=REPO,
        environment=None):
    """Run existing exactification, F/R verification, and one SP2 identity."""
    prepared = BASE._prepare(
        source_candidate_file, root=root, output_dir=output_dir, repo=repo,
        blocking_profile=_BLOCKING_PROFILE)
    result_root = os.path.join(prepared["output_dir"], _BRAIDED_DIRECTORY)
    identity = IDENTITY.run(
        prepared["campaign_path"], root=root, output_dir=result_root,
        repo=repo, environment=environment)
    IDENTITY.validate_immediate_run_output(
        identity, prepared["campaign_path"], root=root,
        result_root=result_root, repo=repo)
    parent = _load_parent(result_root)
    BASE._fsync_directory(prepared["output_dir"])
    return _summary(prepared, parent, identity)


def reopen(source_candidate_file, *, root, output_dir, repo=REPO):
    """Deep-reopen one normal-return discovery without rerunning C4/C5/SP2."""
    output = os.path.abspath(output_dir)
    if os.path.islink(output) or not os.path.isdir(output):
        raise FactorizedBraidedDiscoveryRejected(
            "factorized braided output root is unavailable")
    source = BASE._safe_source(
        root, source_candidate_file, _BLOCKING_PROFILE)
    successor = _load_exact(
        os.path.join(output, BASE._CANDIDATE_FILE),
        "factorized exactified candidate")
    exactification = _load_exact(
        os.path.join(output, BASE._EXACTIFICATION_FILE),
        "factorized exactification observation")
    campaign_path = os.path.join(output, BASE._CAMPAIGN_FILE)
    campaign = _load_exact(campaign_path, "factorized discovery campaign")
    identity_root = os.path.join(output, _BRAIDED_DIRECTORY)
    identity = _load_exact(
        os.path.join(identity_root, IDENTITY.RESULT_FILE),
        "factorized braided identity result")
    try:
        BASE.CANDIDATE.validate_envelope(successor, root=root)
        BASE.EXACTIFICATION.validate_observation(
            exactification, source, successor, root=root)
        BASE.CAMPAIGN.validate_campaign(campaign, root=root, repo=repo)
        IDENTITY.validate_result(
            identity, campaign_path, root=root,
            result_root=identity_root, repo=repo)
        parent = _load_parent(identity_root)
    except FactorizedBraidedDiscoveryRejected:
        raise
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedDiscoveryRejected(
            "factorized braided discovery did not deeply reopen") from exc
    prepared = {
        "source": source,
        "exactification": exactification,
        "successor": successor,
        "campaign": campaign,
    }
    return _summary(prepared, parent, identity)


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
            "factorized braided discovery: UNRUN "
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
