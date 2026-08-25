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
import solver_verifier_proposal_adapters as PROPOSAL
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


def _selected_primary_pair(parent, result_root, survivor):
    """Reopen the selected F/R attempt bytes without rerunning verification."""
    try:
        body = parent["body"]
        selected = body["selected"]
        fusion_summary = body["fusion_attempt"]
        braided_summary = body["braiding_attempts"][
            selected["braiding_attempt_ordinal"] - 1]["attempt"]
        fusion_row = fusion_summary["verification_rows"][
            selected["parent_verification_ordinal"] - 1]
        braided_row = braided_summary["verification_rows"][
            selected["child_verification_ordinal"] - 1]
        attempt_root = result_root / IDENTITY.BRAIDED.ATTEMPT_DIRECTORY
        fusion_state, fusion_raw_by_id = (
            IDENTITY.BRAIDED._reopen_attempt_summary(
                fusion_summary, str(attempt_root), "fusion"))
        braided_state, braided_raw_by_id = (
            IDENTITY.BRAIDED._reopen_attempt_summary(
                braided_summary, str(attempt_root), "braiding"))
        fusion_reference = fusion_row["proposal_reference"]
        braided_reference = braided_row["proposal_reference"]
        if (
                fusion_reference["artifact_schema"] !=
                    "complete-exact-nf-presentation@v1" or
                braided_reference["artifact_schema"] !=
                    "complete-exact-nfr-presentation@v1"):
            _reject("factorized selected F/R presentation profiles changed")
        fusion_raw = fusion_raw_by_id[fusion_reference["artifact_id"]]
        braided_raw = braided_raw_by_id[braided_reference["artifact_id"]]
        fusion_receipt = fusion_row["receipt"]
        braided_receipt = braided_row["receipt"]
        CONTRACT.validate_verification_receipt(fusion_receipt)
        CONTRACT.validate_verification_receipt(braided_receipt)
        fusion_receipt_raw = CI.canonical_bytes(fusion_receipt)
        braided_receipt_raw = CI.canonical_bytes(braided_receipt)
        fusion_receipt_reference = CONTRACT.document_reference(fusion_receipt)
        braided_receipt_reference = CONTRACT.document_reference(
            braided_receipt)
        survivor_body = survivor["body"]
        if (
                selected["parent_proposal_reference"] != fusion_reference or
                selected["child_proposal_reference"] != braided_reference or
                selected["parent_receipt_id"] !=
                    fusion_receipt["receipt_id"] or
                selected["child_receipt_id"] !=
                    braided_receipt["receipt_id"] or
                survivor_body["fusion_archive_binding"]["presentation"] !=
                    fusion_reference or
                survivor_body["fusion_archive_binding"]["receipt"] !=
                    fusion_receipt_reference or
                survivor_body["braided_archive_binding"]["presentation"] !=
                    braided_reference or
                survivor_body["braided_archive_binding"]["receipt"] !=
                    braided_receipt_reference or
                braided_receipt["body"]["parent_receipt_ids"] != [
                    fusion_receipt["receipt_id"]]):
            _reject("factorized selected F/R attempt chain changed")
        fusion_spec = SURVIVOR._load_spec(
            fusion_raw, "factorized fusion presentation")
        braided_spec = SURVIVOR._load_spec(
            braided_raw, "factorized braided presentation")
        if fusion_spec["R"]:
            _reject("factorized fusion presentation acquired R coordinates")
        braided_f = CI.loads_exact_json(CI.canonical_json(braided_spec))
        braided_f["R"] = {}
        if any(fusion_spec[field] != braided_f[field] for field in (
                "schema", "indexing", "labels", "unit", "N", "F",
                "multiplicity_free", "unrecognised")):
            _reject("factorized braided presentation changed its exact F parent")
        origin_assignments = {}
        origin_closure_assignments = {}
        for state, label in (
                (fusion_state, "fusion"),
                (braided_state, "braided")):
            batch_state = state["batch_state"]
            for reference in batch_state["origin_artifacts"]:
                if reference["artifact_schema"] != PROPOSAL.ORIGIN_SCHEMA:
                    _reject("factorized " + label + " origin profile changed")
                raw = batch_state["resolver"][reference["artifact_id"]]
                _reference_matches(
                    reference, raw, PROPOSAL.ORIGIN_SCHEMA,
                    "factorized " + label + " proposal origin")
                origin = _parse_exact(
                    raw, "factorized " + label + " proposal origin")
                if (
                        origin.get("schema") != PROPOSAL.ORIGIN_SCHEMA or
                        origin.get("origin_id") != reference["artifact_id"]):
                    _reject(
                        "factorized " + label + " origin identity changed")
                prior = origin_assignments.get(reference["artifact_id"])
                if prior is not None and prior != (reference, raw):
                    _reject("factorized proposal origin address collided")
                origin_assignments[reference["artifact_id"]] = (
                    reference, raw)
                closure_references = [
                    *origin["body"]["input_artifacts"],
                    *origin["body"]["producer_artifacts"],
                    origin["body"]["proposal_artifact"],
                ]
                for dependency in closure_references:
                    dependency_raw = batch_state["resolver"][
                        dependency["artifact_id"]]
                    _reference_matches(
                        dependency, dependency_raw,
                        dependency["artifact_schema"],
                        "factorized " + label + " origin dependency")
                    prior_dependency = origin_closure_assignments.get(
                        dependency["artifact_id"])
                    if (
                            prior_dependency is not None and
                            prior_dependency != (dependency, dependency_raw)):
                        _reject(
                            "factorized proposal origin dependency collided")
                    origin_closure_assignments[dependency["artifact_id"]] = (
                        dependency, dependency_raw)
        if not origin_assignments:
            _reject("factorized selected F/R attempts have no proposal origins")
    except FactorizedBraidedSourceRejected:
        raise
    except (
            IDENTITY.BRAIDED.CausalDiscoveryBraidedPositiveRejected,
            SURVIVOR.CausalSurvivorIdentityRejected,
            KeyError, IndexError, TypeError, ValueError) as exc:
        raise FactorizedBraidedSourceRejected(
            "factorized selected F/R attempt evidence is incomplete") from exc
    return {
        "fusion_subject": fusion_reference,
        "fusion_subject_raw": fusion_raw,
        "fusion_receipt": fusion_receipt,
        "fusion_receipt_raw": fusion_receipt_raw,
        "fusion_receipt_reference": fusion_receipt_reference,
        "braided_subject": braided_reference,
        "braided_subject_raw": braided_raw,
        "braided_receipt": braided_receipt,
        "braided_receipt_raw": braided_receipt_raw,
        "braided_receipt_reference": braided_receipt_reference,
        "origin_assignments": tuple(
            origin_assignments[artifact_id]
            for artifact_id in sorted(origin_assignments)),
        "origin_closure_assignments": tuple(
            origin_closure_assignments[artifact_id]
            for artifact_id in sorted(origin_closure_assignments)),
    }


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
    parent_path = result_root / IDENTITY.BRAIDED.RESULT_FILE
    identity_path = result_root / IDENTITY.RESULT_FILE
    subject_path = result_root / IDENTITY.BRAIDED.OUTPUT_SPEC_FILE
    parent_raw_before = _read_regular(
        parent_path, "factorized braided discovery result")
    identity_raw_before = _read_regular(
        identity_path, "factorized braided identity")
    subject_raw_before = _read_regular(
        subject_path, "factorized braided exact presentation")
    identity = _parse_exact(
        identity_raw_before, "factorized braided identity")
    parent = _parse_exact(
        parent_raw_before, "factorized braided discovery result")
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
    parent_raw_after = _read_regular(
        parent_path, "factorized braided discovery result")
    subject_raw_after = _read_regular(
        subject_path, "factorized braided exact presentation")
    if (
            identity_raw_after != identity_raw_before or
            parent_raw_after != parent_raw_before or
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
        pair = _selected_primary_pair(parent, result_root, survivor)
        if pair["braided_subject_raw"] != subject_raw_after:
            _reject(
                "factorized selected R bytes differ from the published output")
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
        "parent": parent,
        "parent_raw": parent_raw_after,
        "survivor": survivor,
        "subject": subject_reference,
        "subject_raw": subject_raw_after,
        "kernel": kernel,
        "kernel_raw": kernel_raw,
        "logical_n": body["logical_n"],
        "logical_f": body["logical_f"],
        "logical_r": body["logical_r"],
        "fusion_sp2_identity": body["fusion_semantic_parent"],
        "braided_sp2_identity": body["semantic_subject"],
        **pair,
    }
