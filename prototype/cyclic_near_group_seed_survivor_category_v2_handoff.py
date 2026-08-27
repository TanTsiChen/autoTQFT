#!/usr/bin/env python3
"""Adapt one reopened Z5 survivor pair to the existing category-v2 layer.

The source archive must already contain two positive complete-presentation
verifications and one terminal exact matrix pair result.  This module reopens
that complete physical closure, preserves each endpoint's own positive parent
receipt as its stable local-validity evidence, and delegates a fresh persisted
pair replay to the existing matrix/category-v2 adapter. The parent kernel's
fixed provenance extension is validated by the archive route and projected
away into a separately retained mathematical-result artifact because the
unchanged generic replayer deliberately accepts no extra evidence fields.

The returned record decides one frozen pair only.  It grants no stable category
identity, selected-scope partition, global quotient, census, novelty, release,
writer, or product authority, and this module implements no new solver.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
import tempfile

import canonical_identity as CI
import cyclic_near_group_seed_survivor_equivalence as EQUIVALENCE
import cyclic_near_group_seed_survivor_verification as SURVIVOR
import solver_verifier_category_v2_matrix_pair_adapter as MATRIX_PAIR
import solver_verifier_contract as CONTRACT
import solver_verifier_equivalence_executor as PAIR
import solver_verifier_matrix_equivalence_executor as MATRIX_EXECUTOR


class SurvivorCategoryV2HandoffRejected(ValueError):
    """The reopened pair could not cross the exact category-v2 boundary."""


def _reject(message):
    raise SurvivorCategoryV2HandoffRejected(message)


def _bound_raw(path, reference, label):
    raw = SURVIVOR._read_regular(path, label)
    try:
        observed = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            label + " has an invalid exact-byte reference") from exc
    if observed != reference:
        _reject(label + " bytes differ from the reopened archive reference")
    return raw


def _artifact_paths(output, document):
    paths = {}
    references = {}
    for row in document["body"]["artifact_index"]:
        reference = row["reference"]
        artifact_id = reference["artifact_id"]
        if artifact_id in paths:
            _reject("survivor pair artifact index repeats an identity")
        paths[artifact_id] = output.joinpath(*row["file"].split("/"))
        references[artifact_id] = reference
    return paths, references


def _reopen_terminal_materials(output_root):
    document = EQUIVALENCE.reopen_equivalence(output_root)
    body = document["body"]
    if (
            body["terminal_pair_decision"] is not True or
            body["matrix_pair_outcome"] not in {"EQUIVALENT", "DISTINCT"}):
        _reject("survivor pair archive has no terminal matrix decision")

    output = Path(output_root).absolute().resolve(strict=True)
    paths, references = _artifact_paths(output, document)

    pair_reference = body["exact_presentation_pair"]
    kernel_reference = body["matrix_pair_kernel"]
    try:
        pair_path = paths[pair_reference["artifact_id"]]
        kernel_path = paths[kernel_reference["artifact_id"]]
    except KeyError as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "survivor pair archive omitted a direct pair dependency") from exc
    if (
            references[pair_reference["artifact_id"]] != pair_reference or
            references[kernel_reference["artifact_id"]] != kernel_reference):
        _reject("survivor pair direct dependency reference changed")

    try:
        pair = PAIR.loads_exact_presentation_pair(
            _bound_raw(pair_path, pair_reference, "exact presentation pair"))
    except (TypeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "persisted exact presentation pair is invalid") from exc
    if pair["body"]["categorical_profile"] != "fusion_category":
        _reject("Z5 survivor handoff left the fusion-category profile")

    source_by_id = {
        row["subject"]["artifact_id"]: row
        for row in body["source_verifications"]
    }
    ordered_members = pair["body"]["members"]
    ordered_ids = [
        row["subject"]["artifact_id"] for row in ordered_members]
    if (
            len(source_by_id) != 2 or len(ordered_ids) != 2 or
            set(source_by_id) != set(ordered_ids)):
        _reject("survivor pair and positive source endpoints differ")

    endpoints = []
    for member in ordered_members:
        subject = member["subject"]
        source = source_by_id[subject["artifact_id"]]
        parent_receipt = source["parent_receipt"]
        if (
                source["subject"] != subject or
                member["parent_receipt"] != parent_receipt):
            _reject("survivor pair endpoint changed its positive parent")
        try:
            subject_path = paths[subject["artifact_id"]]
            parent_path = paths[parent_receipt["artifact_id"]]
        except KeyError as exc:
            raise SurvivorCategoryV2HandoffRejected(
                "survivor pair endpoint closure is incomplete") from exc
        if (
                references[subject["artifact_id"]] != subject or
                references[parent_receipt["artifact_id"]] != parent_receipt):
            _reject("survivor pair endpoint reference changed")
        endpoints.append({
            "presentation_path": subject_path,
            "presentation_reference": subject,
            "parent_receipt_reference": parent_receipt,
            "parent_receipt_raw": _bound_raw(
                parent_path, parent_receipt,
                "survivor endpoint positive parent receipt"),
        })

    kernel_raw = _bound_raw(
        kernel_path, kernel_reference, "matrix pair kernel")
    return {
        "document": document,
        "pair": pair,
        "candidate": endpoints[0],
        "reference": endpoints[1],
        "kernel_raw": kernel_raw,
        "kernel_reference": kernel_reference,
    }


def _mathematical_kernel_projection(pair, kernel_raw):
    try:
        kernel = CI.loads_exact_json(kernel_raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "matrix pair kernel is not exact JSON") from exc
    if CI.canonical_bytes(kernel) != kernel_raw:
        _reject("matrix pair kernel is not canonical exact JSON")
    expected_parent_evidence = MATRIX_EXECUTOR._expected_parent_evidence(pair)
    evidence = kernel["evidence"]
    if any(
            evidence.get(key) != value
            for key, value in expected_parent_evidence.items()):
        _reject("matrix pair kernel lost its exact proved-parent provenance")
    projected = CI.loads_exact_json(CI.canonical_json(kernel))
    for key in expected_parent_evidence:
        projected["evidence"].pop(key)
    projection_raw = CI.canonical_bytes(projected)
    digest = hashlib.sha256(projection_raw).hexdigest()
    projection_reference = CONTRACT.artifact_reference(
        "matrix-pair-result-sha256-" + digest,
        MATRIX_PAIR.PAIR_RESULT_SCHEMA, projection_raw)
    return projection_reference, projection_raw


def adapt_reopened_terminal_pair(
        output_root, *, julia_bin, julia_project):
    """Fresh-replay one complete survivor pair into category-v2 candidate data."""
    materials = _reopen_terminal_materials(output_root)
    candidate = materials["candidate"]
    reference = materials["reference"]
    projection_reference, projection_raw = _mathematical_kernel_projection(
        materials["pair"], materials["kernel_raw"])
    with tempfile.TemporaryDirectory(
            prefix="autotqft-z5-category-v2-handoff-") as temporary:
        projection_path = Path(temporary) / "matrix-result.json"
        with open(projection_path, "xb") as handle:
            handle.write(projection_raw)
        observation = MATRIX_PAIR.observe_fresh_terminal_replay(
            candidate_path=str(candidate["presentation_path"]),
            candidate_reference=candidate["presentation_reference"],
            reference_path=str(reference["presentation_path"]),
            reference_reference=reference["presentation_reference"],
            profile="fusion_category",
            result_path=str(projection_path),
            result_reference=projection_reference,
            julia_bin=julia_bin,
            julia_project=julia_project,
        )
    adapted = MATRIX_PAIR.adapt_terminal_observation_with_positive_parents(
        observation,
        candidate_parent_receipt_raw=candidate["parent_receipt_raw"],
        reference_parent_receipt_raw=reference["parent_receipt_raw"],
    )
    pair_body = adapted["pair_disposition"]["canonical_identity"]["payload"]
    archive_body = materials["document"]["body"]
    if pair_body["disposition"] != archive_body["matrix_pair_outcome"]:
        _reject("category-v2 pair disposition differs from its source archive")
    expected_local_validity = {
        endpoint["presentation_reference"]["artifact_id"]:
            endpoint["parent_receipt_reference"]
        for endpoint in (candidate, reference)
    }
    observed_local_validity = {
        subject["presentation"]["artifact_id"]:
            subject["local_validity_evidence"]
        for subject in pair_body["subjects"]
    }
    if observed_local_validity != expected_local_validity:
        _reject("category-v2 endpoints lost their positive parent bindings")
    adapted["source_matrix_pair_kernel"] = materials["kernel_reference"]
    adapted["matrix_result_projection_assignment"] = (
        projection_reference, projection_raw)
    adapted["projection_grants_additional_authority"] = False
    return adapted
