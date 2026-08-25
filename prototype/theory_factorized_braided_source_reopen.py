#!/usr/bin/env python3
"""Read-only exact source adapter for one factorized braided survivor.

The factorized local-verification, independent-C6, and independent-C7
successors all consume the same already-published braided discovery.  This
module owns that one physical reopen so those claim-specific successors do not
repeat path, archive, and selected-presentation joins.  It runs no solver,
verifier, SP2, C6, or C7 operation and grants no authority.
"""

from __future__ import annotations

import os
from pathlib import Path

import canonical_identity as CI
import causal_discovery_braided_identity as IDENTITY
import solver_verifier_causal_survivor_identity as SURVIVOR
import solver_verifier_contract as CONTRACT
import theory_factorized_braided_discovery as DISCOVERY


class FactorizedBraidedSourceRejected(ValueError):
    """The discovery root, selected presentation, or SP2 join changed."""


def _reject(message):
    raise FactorizedBraidedSourceRejected(message)


def _read_regular(path, label):
    try:
        if path.is_symlink() or not path.is_file():
            _reject(label + " is not a regular file")
        return path.read_bytes()
    except OSError as exc:
        raise FactorizedBraidedSourceRejected(
            label + " could not be read") from exc


def _parse_exact(raw, label):
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise FactorizedBraidedSourceRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document


def _reference_matches(reference, raw, expected_schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], expected_schema, raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise FactorizedBraidedSourceRejected(
            label + " reference is malformed") from exc
    if reference != expected:
        _reject(label + " differs from its selected archive reference")


def _contains(parent, child):
    try:
        return os.path.commonpath((str(parent), str(child))) == str(parent)
    except ValueError:
        return False


def require_fresh_output(output_directory, discovery_directory, environment,
                         *, repo=DISCOVERY.REPO):
    """Resolve one fresh output disjoint from the source and runtime inputs."""
    output = Path(output_directory).absolute()
    if (
            not output.is_absolute() or output.exists() or output.is_symlink() or
            not output.parent.is_dir() or output.parent.is_symlink()):
        _reject("factorized successor output must be one fresh directory")
    try:
        target = Path(os.path.realpath(output.parent)) / output.name
        discovery = Path(os.path.realpath(Path(discovery_directory).absolute()))
        protected = [Path(os.path.realpath(repo)), discovery]
        configured = dict(environment)
        project = configured.get("JULIA_VERIFY_PROJECT", "").strip()
        if project:
            protected.append(Path(os.path.realpath(project)))
        for depot in configured.get("JULIA_DEPOT_PATH", "").split(os.pathsep):
            if depot.strip():
                protected.append(Path(os.path.realpath(depot.strip())))
    except (OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedSourceRejected(
            "factorized successor output isolation failed") from exc
    if any(_contains(path, target) or _contains(target, path)
           for path in protected):
        _reject("factorized successor output overlaps a protected input")
    return target


def reopen(discovery_directory, source_root, *, repo=DISCOVERY.REPO):
    """Deep-reopen one positive source and return its exact immutable bytes."""
    discovery = Path(discovery_directory).absolute()
    if discovery.is_symlink() or not discovery.is_dir():
        _reject("factorized braided discovery root is not a real directory")
    result_root = discovery / DISCOVERY._BRAIDED_DIRECTORY
    campaign_path = discovery / DISCOVERY.BASE._CAMPAIGN_FILE
    identity_path = result_root / IDENTITY.RESULT_FILE
    subject_path = result_root / IDENTITY.BRAIDED.OUTPUT_SPEC_FILE
    identity_raw_before = _read_regular(
        identity_path, "factorized braided identity")
    subject_raw_before = _read_regular(
        subject_path, "factorized braided exact presentation")
    identity = _parse_exact(
        identity_raw_before, "factorized braided identity")
    try:
        IDENTITY.validate_result(
            identity, str(campaign_path), root=source_root,
            result_root=str(result_root), repo=repo)
    except (
            IDENTITY.CausalDiscoveryBraidedIdentityRejected,
            IDENTITY.CausalDiscoveryBraidedIdentityUnavailable,
            IDENTITY.CausalDiscoveryBraidedIdentityDisagreement,
            OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedSourceRejected(
            "factorized braided identity did not deeply reopen") from exc
    identity_raw_after = _read_regular(
        identity_path, "factorized braided identity")
    subject_raw_after = _read_regular(
        subject_path, "factorized braided exact presentation")
    if (
            identity_raw_after != identity_raw_before or
            subject_raw_after != subject_raw_before):
        _reject("factorized braided source changed during durable reopen")
    if (
            identity["body"]["outcome"] != "EXACT_IDENTITY_ESTABLISHED" or
            identity["body"]["survivor_identity_result"] is None):
        _reject("factorized braided discovery has no proved survivor")
    try:
        survivor = identity["body"]["survivor_identity_result"]
        SURVIVOR._validate_document(survivor)
        body = survivor["body"]
        subject_reference = body[
            "braided_archive_binding"]["presentation"]
        _reference_matches(
            subject_reference, subject_raw_after,
            "complete-exact-nfr-presentation@v1",
            "factorized braided exact presentation")
        kernel = body["kernel"]
        kernel_raw = CI.canonical_bytes(kernel)
    except FactorizedBraidedSourceRejected:
        raise
    except (
            SURVIVOR.CausalSurvivorIdentityRejected,
            SURVIVOR.CausalSurvivorIdentityUnavailable,
            SURVIVOR.CausalSurvivorIdentityDisagreement,
            KeyError, TypeError, ValueError) as exc:
        raise FactorizedBraidedSourceRejected(
            "factorized braided survivor is incomplete") from exc
    return {
        "identity": identity,
        "identity_raw": identity_raw_after,
        "survivor": survivor,
        "subject": subject_reference,
        "subject_raw": subject_raw_after,
        "kernel": kernel,
        "kernel_raw": kernel_raw,
    }
