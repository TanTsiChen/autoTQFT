#!/usr/bin/env python3
"""Thin structured-ansatz to independently replayed fusion composition.

This module deliberately owns no solver, verifier, replay kernel, or durable
scientific envelope.  It only sequences the existing exact based-ring
exactifier, discovery campaign builder, causal F-positive action, and fresh
independent replay.  Every persisted stage remains in its owning module's
format; the returned dictionary is an in-memory operational summary with no
standalone authority.
"""

import argparse
import copy
import hashlib
import os

import canonical_identity as CI
import causal_discovery_positive as POSITIVE
import causal_discovery_positive_replay as REPLAY
import discovery_campaign as CAMPAIGN
import theory_candidate as CANDIDATE
import theory_structured_ansatz_exactification_observation as EXACTIFICATION


PROFILE = "structured-ansatz-to-independent-fusion-replay@v1-candidate"
_SOURCE_CANDIDATE_KIND = "structured_ansatz"
_SUPPORTED_BLOCKING_PROFILE = "fusion_category"
_N_ONLY_FILE = "exactified-n-only-spec.json"
_EXACTIFICATION_FILE = "exactification-observation.json"
_CANDIDATE_FILE = "exactified-candidate.json"
_CAMPAIGN_FILE = "discovery-campaign.json"
_CAUSAL_DIRECTORY = "causal"
_REPLAY_FILE = "independent-replay.json"

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class FactorizedFusionDiscoveryRejected(ValueError):
    """The input or output topology crossed this narrow composition."""


class FactorizedFusionDiscoveryUnavailable(RuntimeError):
    """One existing scientific stage could not publish normally."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _reference(document, identity_field):
    raw = CI.canonical_bytes(document)
    return {
        "schema": document["schema"],
        "artifact_id": document[identity_field],
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }


def _write_new(path, document):
    raw = CI.canonical_bytes(document)
    try:
        with open(path, "xb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
    except OSError as exc:
        raise FactorizedFusionDiscoveryUnavailable(
            "factorized stage document could not be published") from exc
    return raw


def _fsync_directory(path):
    descriptor = os.open(path, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _safe_source(root, source_candidate_file, blocking_profile):
    try:
        path = CANDIDATE._payload_path(root, source_candidate_file)
        raw = open(path, "rb").read()
        source = CI.loads_exact_json(raw.decode("utf-8"))
        if CI.canonical_bytes(source) != raw:
            raise FactorizedFusionDiscoveryRejected(
                "structured source candidate is not canonical exact JSON")
        CANDIDATE.validate_envelope(copy.deepcopy(source), root=root)
        body = source["body"]
        if (
                body["payload"]["kind"] != _SOURCE_CANDIDATE_KIND or
                body["requested_claim"]["presentation_profile"] !=
                    "scalar@v1" or
                body["requested_claim"]["blocking_profile"] !=
                    blocking_profile):
            raise FactorizedFusionDiscoveryRejected(
                "source candidate does not match the requested scalar "
                "structured-ansatz profile")
    except FactorizedFusionDiscoveryRejected:
        raise
    except (KeyError, OSError, UnicodeError, TypeError, ValueError) as exc:
        raise FactorizedFusionDiscoveryRejected(
            "structured source candidate could not be reopened") from exc
    return source


def _prepare_output(root, output_dir, repo):
    root_direct = os.path.abspath(root)
    root_real = os.path.realpath(root_direct)
    output_direct = os.path.abspath(output_dir)
    output_real = os.path.realpath(output_direct)
    repo_real = os.path.realpath(repo)
    if (
            os.path.islink(root_direct) or not os.path.isdir(root_real)):
        raise FactorizedFusionDiscoveryRejected(
            "candidate root is absent or traverses a symlink")
    if (
            os.path.dirname(output_real) != root_real or
            os.path.lexists(output_direct) or os.path.lexists(output_real) or
            os.path.commonpath([repo_real, output_real]) == repo_real):
        raise FactorizedFusionDiscoveryRejected(
            "factorized output must be one fresh external root child")
    try:
        os.mkdir(output_real)
        _fsync_directory(root_real)
    except OSError as exc:
        raise FactorizedFusionDiscoveryUnavailable(
            "factorized output root could not be created") from exc
    return output_real, os.path.basename(output_real)


def _relative(output_name, leaf):
    return output_name + "/" + leaf


def _prepare(source_candidate_file, *, root, output_dir, repo,
             blocking_profile):
    source = _safe_source(root, source_candidate_file, blocking_profile)
    snapshot = CAMPAIGN.current_code_snapshot(repo, require_clean=True)
    output_dir, output_name = _prepare_output(root, output_dir, repo)

    successor, exactification = (
        EXACTIFICATION.exactify_with_observation(
            source, root=root,
            output_file=_relative(output_name, _N_ONLY_FILE),
            observation_file=_relative(output_name, _EXACTIFICATION_FILE)))
    successor_path = os.path.join(output_dir, _CANDIDATE_FILE)
    _write_new(successor_path, successor)

    candidate_relative = _relative(output_name, _CANDIDATE_FILE)
    campaign = CAMPAIGN.build_campaign(
        root, candidate_relative, snapshot, repo=repo)
    campaign_path = os.path.join(output_dir, _CAMPAIGN_FILE)
    _write_new(campaign_path, campaign)
    return {
        "source": source,
        "exactification": exactification,
        "successor": successor,
        "campaign": campaign,
        "campaign_path": campaign_path,
        "output_dir": output_dir,
    }


def _summary(source, exactification, successor, campaign, causal, replay):
    outcome = causal["body"]["outcome"]
    replay_reference = None
    if replay is not None:
        replay_reference = _reference(replay, "replay_id")
    attempt = causal["body"].get("attempt")
    return {
        "profile": PROFILE,
        "stage": (
            "INDEPENDENT_FUSION_REPLAY_RETURNED"
            if replay is not None else "CAUSAL_FUSION_UNRESOLVED"),
        "source_candidate": _reference(source, "candidate_record_id"),
        "exactification_observation": _reference(
            exactification, "observation_id"),
        "exactified_candidate": _reference(
            successor, "candidate_record_id"),
        "discovery_campaign": _reference(campaign, "campaign_id"),
        "causal_result": {
            **_reference(causal, "result_id"),
            "outcome": outcome,
        },
        "independent_replay": replay_reference,
        "execution_accounting": {
            "ansatz_exactifier_invocation_count": 1,
            "campaign_builder_invocation_count": 1,
            "causal_discovery_invocation_count": 1,
            "causal_completed_attempt_count": 1 if attempt is not None else 0,
            "causal_batch_verifier_process_count": (
                attempt["batch_verifier_process_count"]
                if attempt is not None else 0),
            "independent_replay_invocation_count": 1 if replay is not None else 0,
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
    """Execute the existing factorized fusion stages once, in order.

    The output directory is not resumable and has no aggregate COMPLETE or
    result document.  A partial directory is therefore only a collection of
    stage-owned operational artifacts.  Durable consumers must reopen the
    individual causal result and independent replay with their owning public
    validators.
    """
    prepared = _prepare(
        source_candidate_file, root=root, output_dir=output_dir, repo=repo,
        blocking_profile=_SUPPORTED_BLOCKING_PROFILE)
    source = prepared["source"]
    exactification = prepared["exactification"]
    successor = prepared["successor"]
    campaign = prepared["campaign"]
    campaign_path = prepared["campaign_path"]
    output_dir = prepared["output_dir"]

    causal_root = os.path.join(output_dir, _CAUSAL_DIRECTORY)
    causal = POSITIVE.run(
        campaign_path, root=root, output_dir=causal_root, repo=repo,
        environment=environment)
    POSITIVE.validate_immediate_run_output(
        causal, campaign_path, root=root, result_root=causal_root, repo=repo)

    replay = None
    if causal["body"]["outcome"] == "VERIFIED_POSITIVE":
        causal_path = os.path.join(causal_root, POSITIVE.RESULT_FILE)
        replay_path = os.path.join(output_dir, _REPLAY_FILE)
        replay = REPLAY.replay(
            causal_path, campaign_path, root=root, output_path=replay_path,
            repo=repo, environment=environment)
        REPLAY.validate_immediate_builder_output(
            replay, causal_path, campaign_path, root=root, repo=repo)
        if replay["body"]["math_result"]["outcome"] != "PROVED":
            raise FactorizedFusionDiscoveryUnavailable(
                "independent fusion replay did not prove the selected result")

    _fsync_directory(output_dir)
    return _summary(
        source, exactification, successor, campaign, causal, replay)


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
            "factorized fusion discovery: UNRUN "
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
