#!/usr/bin/env python3
"""Compile one factorized braided survivor into the lane-neutral member.

This process-local adapter consumes three already-closed roots: the original
braided discovery/identity, its two-path C6 receipt archive, and its
independent C7 archive.  It replays exact byte and parent joins, then calls the
existing lane-neutral ADR-0042 builder.  It runs no category algebra and
publishes no durable, admission, release, novelty, writer, or product state.
"""

from __future__ import annotations

import builtins
import hashlib

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_verified_category as COMMON
import theory_factorized_braided_independent_c7_archive as C7
import theory_factorized_braided_source_reopen as SOURCE
import theory_factorized_braided_two_path_c6_archive as C6


class FactorizedBraidedVerifiedCategoryAdapterRejected(ValueError):
    """The factorized C6/C7/source evidence graph did not close."""


_SOURCE_PATH = __file__
_PRODUCTION_OPEN = builtins.open
_PRODUCTION_SHA256 = hashlib.sha256
_PRODUCTION_SOURCE_REOPEN = SOURCE.reopen
_PRODUCTION_C6_REOPEN = C6.reopen
_PRODUCTION_C7_REOPEN = C7.reopen
_PRODUCTION_C6_OPEN_ARCHIVE = C6.ARCHIVE.open_archive_session
_PRODUCTION_C7_OPEN_ARCHIVE = C7.ARCHIVE.open_archive_session
_PRODUCTION_C6_REGISTRY = C6._profile_registry
_PRODUCTION_C7_REGISTRY = C7._profile_registry
_PRODUCTION_COMMON_BUILD = COMMON.build_braided_member_candidate
_PRODUCTION_COMMON_VALIDATE = COMMON.validate_member_with_artifacts
_PRODUCTION_COMMON_REFERENCE = COMMON.member_reference
with _PRODUCTION_OPEN(_SOURCE_PATH, "rb") as _handle:
    _SOURCE_RAW = _handle.read()
_SOURCE_SHA256 = _PRODUCTION_SHA256(_SOURCE_RAW).hexdigest()

_PRODUCTION_BINDINGS = (
    (SOURCE, "reopen", _PRODUCTION_SOURCE_REOPEN),
    (C6, "reopen", _PRODUCTION_C6_REOPEN),
    (C7, "reopen", _PRODUCTION_C7_REOPEN),
    (C6.ARCHIVE, "open_archive_session", _PRODUCTION_C6_OPEN_ARCHIVE),
    (C7.ARCHIVE, "open_archive_session", _PRODUCTION_C7_OPEN_ARCHIVE),
    (C6, "_profile_registry", _PRODUCTION_C6_REGISTRY),
    (C7, "_profile_registry", _PRODUCTION_C7_REGISTRY),
    (COMMON, "build_braided_member_candidate", _PRODUCTION_COMMON_BUILD),
    (COMMON, "validate_member_with_artifacts", _PRODUCTION_COMMON_VALIDATE),
    (COMMON, "member_reference", _PRODUCTION_COMMON_REFERENCE),
    (builtins, "open", _PRODUCTION_OPEN),
    (hashlib, "sha256", _PRODUCTION_SHA256),
)


def _reject(message):
    raise FactorizedBraidedVerifiedCategoryAdapterRejected(message)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _require_callpoints():
    if any(getattr(owner, name, None) is not expected
           for owner, name, expected in _PRODUCTION_BINDINGS):
        _reject("factorized verified-category callpoint closure changed")
    try:
        with _PRODUCTION_OPEN(_SOURCE_PATH, "rb") as handle:
            current = handle.read()
    except OSError as exc:
        raise FactorizedBraidedVerifiedCategoryAdapterRejected(
            "factorized verified-category source is unavailable") from exc
    if (
            current != _SOURCE_RAW or
            _PRODUCTION_SHA256(current).hexdigest() != _SOURCE_SHA256):
        _reject("factorized verified-category source changed after import")


def _document_reference(document, id_field, schema):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(document[id_field], schema, raw), raw


def _put(store, reference, raw):
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        _reject("factorized verified-category artifact bytes changed")
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise CI.IdentityCollisionError(
            "factorized verified-category artifact address collided")
    store[reference["artifact_id"]] = raw


def _retain_reference(references, store, reference):
    artifact_id = reference["artifact_id"]
    try:
        raw = store[artifact_id]
    except KeyError as exc:
        raise FactorizedBraidedVerifiedCategoryAdapterRejected(
            "factorized verified-category reference lost its bytes") from exc
    expected = CONTRACT.artifact_reference(
        artifact_id, reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        _reject("factorized verified-category reference changed")
    prior = references.get(artifact_id)
    if prior is not None and prior != reference:
        raise CI.IdentityCollisionError(
            "factorized verified-category reference address collided")
    references[artifact_id] = _copy_exact(reference)


def _archive_state(module, directory, manifest_id):
    try:
        registry = module._profile_registry()
        archive = module.ARCHIVE.open_archive_session(registry)
        resolved = archive.load(directory, manifest_id)
        if (
                not isinstance(resolved, CLOSURE.ResolvedArtifactClosure) or
                len(resolved.root_ids) != 1):
            _reject("factorized assurance closure shape changed")
        registry_reference = resolved.manifest["body"]["profile_registry"]
        registry_id = registry_reference["artifact_id"]
        if (
                registry_reference != registry.reference or
                registry_id not in resolved.artifact_ids):
            _reject("factorized assurance profile registry changed")
        root_id = resolved.root_ids[0]
        root_raw = resolved.artifact_bytes(root_id)
        root = module._root_loader(root_raw)
        reference = module._root_reference(root)
        if reference["artifact_id"] != root_id:
            _reject("factorized assurance root address changed")
        artifacts = {
            artifact_id: resolved.artifact_bytes(artifact_id)
            for artifact_id in resolved.artifact_ids
            if artifact_id != registry_id}
        artifacts[root_id] = root_raw
        return root, reference, artifacts
    except (
            C6.ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            KeyError, OSError, TypeError, ValueError) as exc:
        if isinstance(exc, FactorizedBraidedVerifiedCategoryAdapterRejected):
            raise
        raise FactorizedBraidedVerifiedCategoryAdapterRejected(
            "factorized assurance archive did not reopen") from exc


def _logical_reference(identity, schema):
    raw = CI.canonical_bytes(identity)
    return CONTRACT.artifact_reference(identity["id"], schema, raw), raw


def _compile_reopened(source, c6_root, c6_reference, c6_artifacts,
                      c7_root, c7_reference, c7_artifacts):
    c6_body = c6_root["body"]
    c7_body = c7_root["body"]
    paths = c6_body["paths"]
    c7_row = c7_body["row"]
    identity_reference, identity_raw = _document_reference(
        source["identity"], "result_id", SOURCE.IDENTITY.SCHEMA)
    parent_reference, parent_raw = _document_reference(
        source["parent"], "result_id", SOURCE.IDENTITY.BRAIDED.SCHEMA)
    if (
            c6_body["source_discovery"] != identity_reference or
            c7_body["source_braided_identity"] != identity_reference or
            paths["fusion"]["subject"] != source["fusion_subject"] or
            paths["braided"]["subject"] != source["braided_subject"] or
            paths["braided"]["parent_fusion_subject"] !=
                source["fusion_subject"] or
            paths["fusion"]["primary_receipt"] !=
                source["fusion_receipt_reference"] or
            paths["braided"]["primary_receipt"] !=
                source["braided_receipt_reference"] or
            c7_row["subject"] != source["braided_subject"] or
            c7_row["fusion_category_identity_id"] !=
                source["fusion_sp2_identity"]["id"] or
            c7_row["braided_category_identity_id"] !=
                source["braided_sp2_identity"]["id"] or
            c7_row["fusion_outcome"] != "PROVED" or
            c7_row["braided_outcome"] != "PROVED"):
        _reject("factorized C6/C7/source exact joins changed")
    artifacts = dict(c6_artifacts)
    for artifact_id, raw in c7_artifacts.items():
        prior = artifacts.get(artifact_id)
        if prior is not None and prior != raw:
            raise CI.IdentityCollisionError(
                "factorized assurance closures collided")
        artifacts[artifact_id] = raw
    for reference, raw in (
            (identity_reference, identity_raw),
            (parent_reference, parent_raw),
            (source["fusion_subject"], source["fusion_subject_raw"]),
            (source["braided_subject"], source["braided_subject_raw"]),
            (source["fusion_receipt_reference"],
             source["fusion_receipt_raw"]),
            (source["braided_receipt_reference"],
             source["braided_receipt_raw"])):
        _put(artifacts, reference, raw)
    origins = []
    for reference, raw in source["origin_closure_assignments"]:
        _put(artifacts, reference, raw)
    for reference, raw in source["origin_assignments"]:
        _put(artifacts, reference, raw)
        origins.append(reference)
    origins.sort(key=lambda row: row["artifact_id"])
    if (
            not origins or
            len({row["artifact_id"] for row in origins}) != len(origins)):
        _reject("factorized proposal origins are absent or repeated")
    logicals = (
        (source["logical_n"], N_ARTIFACT.LOGICAL_SCHEMA),
        (source["logical_f"], F_ARTIFACT.LOGICAL_SCHEMA),
        (source["logical_r"], R_ARTIFACT.LOGICAL_SCHEMA),
    )
    for identity, schema in logicals:
        reference, raw = _logical_reference(identity, schema)
        _put(artifacts, reference, raw)
    rank = len(CI.loads_exact_json(
        source["braided_subject_raw"].decode("utf-8"))["labels"])
    member, assignments = _PRODUCTION_COMMON_BUILD(
        source_lane="category_coordinates",
        source_member_key=(
            "factorized-braided/" +
            source["identity"]["candidate_record_id"]),
        simple_object_rank=rank,
        source_execution_root=identity_reference,
        local_validity_assurance=c6_reference,
        identity_assurance=c7_reference,
        origin_evidence=parent_reference,
        origin_support=origins,
        physical_fusion_presentation=source["fusion_subject"],
        physical_braided_presentation=source["braided_subject"],
        logical_n=source["logical_n"], logical_f=source["logical_f"],
        logical_r=source["logical_r"],
        primary_fusion_validity_receipt=paths["fusion"]["primary_receipt"],
        independent_fusion_validity_receipt=paths["fusion"][
            "independent_receipt"],
        fusion_assurance_receipt=paths["fusion"]["assurance_receipt"],
        primary_braided_validity_receipt=paths["braided"]["primary_receipt"],
        independent_braided_validity_receipt=paths["braided"][
            "independent_receipt"],
        braided_assurance_receipt=paths["braided"]["assurance_receipt"],
        fusion_source_sp2_identity=source["fusion_sp2_identity"],
        braided_source_sp2_identity=source["braided_sp2_identity"])
    for reference, raw in assignments:
        _put(artifacts, reference, raw)
    member_reference = _PRODUCTION_COMMON_REFERENCE(member)
    member_raw = CI.canonical_bytes(member)
    _put(artifacts, member_reference, member_raw)
    _PRODUCTION_COMMON_VALIDATE(member, artifacts)
    references = {}
    for root, reference in (
            (c6_root, c6_reference), (c7_root, c7_reference)):
        _retain_reference(references, artifacts, reference)
        for child in root["body"]["artifact_index"]:
            _retain_reference(references, artifacts, child)
    for reference in (
            identity_reference, parent_reference,
            source["fusion_subject"], source["braided_subject"],
            source["fusion_receipt_reference"],
            source["braided_receipt_reference"]):
        _retain_reference(references, artifacts, reference)
    for reference, _raw in (
            *source["origin_closure_assignments"],
            *source["origin_assignments"], *assignments,
            (member_reference, member_raw)):
        _retain_reference(references, artifacts, reference)
    for identity, schema in logicals:
        reference, _raw = _logical_reference(identity, schema)
        _retain_reference(references, artifacts, reference)
    if set(references) != set(artifacts):
        _reject("factorized verified-category assignment closure is incomplete")
    artifact_assignments = tuple(
        (references[artifact_id], artifacts[artifact_id])
        for artifact_id in sorted(artifacts))
    generated = tuple(sorted(
        [*assignments, (member_reference, member_raw)],
        key=lambda row: row[0]["artifact_id"]))
    return {
        "verified_category_member": member,
        "verified_category_member_reference": member_reference,
        "generated_assignments": generated,
        "artifact_assignments": artifact_assignments,
        "artifact_bytes_by_id": dict(artifacts),
        "source_discovery_identity": identity_reference,
        "source_two_path_c6": c6_reference,
        "source_independent_c7": c7_reference,
        "category_algebra_recomputed": False,
        "standalone_durable_authority": False,
        "scientific_authority": False,
        "category_admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def compile_factorized_verified_member(
        discovery_directory, source_root, c6_directory, c6_manifest_id,
        c7_directory, c7_manifest_id, *, repo=SOURCE.DISCOVERY.REPO):
    """Compile one exact factorized survivor without rerunning its algebra."""
    _require_callpoints()
    try:
        source = _PRODUCTION_SOURCE_REOPEN(
            discovery_directory, source_root, repo=repo)
        _PRODUCTION_C6_REOPEN(
            discovery_directory, source_root, c6_directory, c6_manifest_id,
            repo=repo)
        _PRODUCTION_C7_REOPEN(
            discovery_directory, source_root, c7_directory, c7_manifest_id,
            repo=repo)
        c6_root, c6_reference, c6_artifacts = _archive_state(
            C6, c6_directory, c6_manifest_id)
        c7_root, c7_reference, c7_artifacts = _archive_state(
            C7, c7_directory, c7_manifest_id)
        return _compile_reopened(
            source, c6_root, c6_reference, c6_artifacts,
            c7_root, c7_reference, c7_artifacts)
    except (
            SOURCE.FactorizedBraidedSourceRejected,
            C6.FactorizedBraidedTwoPathC6Rejected,
            C7.FactorizedBraidedIndependentC7ArchiveRejected,
            COMMON.LaneNeutralVerifiedCategoryRejected,
            KeyError, OSError, TypeError, UnicodeError, ValueError) as exc:
        if isinstance(
                exc, FactorizedBraidedVerifiedCategoryAdapterRejected):
            raise
        raise FactorizedBraidedVerifiedCategoryAdapterRejected(
            "factorized verified-category compilation failed closed") from exc
