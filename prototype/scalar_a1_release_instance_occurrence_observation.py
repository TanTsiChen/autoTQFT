"""Read and project the real scalar/A1 typed-occurrence observation.

The persisted input is an ordinary proposal-only closure manifest emitted by
the complete vertical.  This module does not infer occurrences from the
85-profile type graph.  It follows only the manifest's exact instance edges.

For successor design, the historical qualification Runtime is retained as a
typed leaf and its outgoing source-component branch is cut.  That cut removes
only the Runtime-v12 implementation closure that the additive direct Runtime
must replace; it does not remove the qualification Runtime occurrence or any
scientific, route, assurance, proposal, or origin occurrence.  The resulting
projection is evidence for selecting the successor source derivation, not a
released closure and not independent reconstruction.
"""

import os

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import scalar_a1_release_profile_registry_snapshot as SNAPSHOT
import solver_verifier_category_v2_release_qualification_candidate as QUAL


_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OBSERVATION = os.path.join(
    _HERE,
    "scalar_a1_release_direct_route_occurrence_observation_v1_candidate.json")


class ScalarA1ReleaseInstanceOccurrenceObservationRejected(ValueError):
    """The observed instance graph failed its exact candidate boundary."""


def load_observation(path=DEFAULT_OBSERVATION):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseInstanceOccurrenceObservationRejected(
            "instance observation is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise ScalarA1ReleaseInstanceOccurrenceObservationRejected(
            "instance observation bytes are not canonical")
    try:
        CLOSURE.validate_closure_manifest(document)
    except (TypeError, ValueError) as exc:
        raise ScalarA1ReleaseInstanceOccurrenceObservationRejected(
            "instance observation is not a valid closure manifest") from exc
    body = document["body"]
    if (
            body["profile_registry"]["artifact_id"] != SNAPSHOT.REGISTRY_ID or
            body["scientific_authority"] is not False or
            body["admission_authority"] is not False or
            body["writer_authority"] is not False or
            body["product_authority"] is not False):
        raise ScalarA1ReleaseInstanceOccurrenceObservationRejected(
            "instance observation crossed its no-authority 85-profile scope")
    return document, raw


def project_without_historical_runtime_sources(document):
    """Return the exact reachable instance graph with Runtime-v12 as a leaf."""
    try:
        CLOSURE.validate_closure_manifest(document)
    except (TypeError, ValueError) as exc:
        raise ScalarA1ReleaseInstanceOccurrenceObservationRejected(
            "instance projection received an invalid manifest") from exc
    body = document["body"]
    references = {
        row["artifact_id"]: row for row in body["artifact_index"]}
    runtime_ids = {
        artifact_id for artifact_id, reference in references.items()
        if reference["artifact_schema"] == QUAL.QUALIFICATION_RUNTIME_SCHEMA}
    if len(runtime_ids) != 1:
        raise ScalarA1ReleaseInstanceOccurrenceObservationRejected(
            "instance graph does not contain one qualification Runtime")
    runtime_id = next(iter(runtime_ids))

    outgoing = {}
    for edge in body["dependency_occurrences"]:
        outgoing.setdefault(edge["dependent_artifact_id"], []).append(edge)
    reachable = set()
    pending = list(body["roots"])
    while pending:
        artifact_id = pending.pop()
        if artifact_id in reachable:
            continue
        if artifact_id not in references:
            raise ScalarA1ReleaseInstanceOccurrenceObservationRejected(
                "instance graph reaches an unindexed artifact")
        reachable.add(artifact_id)
        if artifact_id == runtime_id:
            continue
        pending.extend(
            edge["dependency_artifact_id"]
            for edge in outgoing.get(artifact_id, ()))

    registry_id = body["profile_registry"]["artifact_id"]
    if registry_id not in references:
        raise ScalarA1ReleaseInstanceOccurrenceObservationRejected(
            "instance graph omitted its profile registry artifact")
    retained_ids = reachable | {registry_id}
    retained_references = [
        references[artifact_id] for artifact_id in sorted(retained_ids)]
    retained_edges = [
        edge for edge in body["dependency_occurrences"]
        if edge["dependent_artifact_id"] in reachable and
        edge["dependent_artifact_id"] != runtime_id and
        edge["dependency_artifact_id"] in reachable]
    removed_ids = sorted(set(references) - retained_ids)
    removed_edges = [
        edge for edge in body["dependency_occurrences"]
        if edge not in retained_edges]
    if not removed_ids or not removed_edges:
        raise ScalarA1ReleaseInstanceOccurrenceObservationRejected(
            "historical Runtime source cut removed no implementation branch")
    if any(
            references[artifact_id]["artifact_schema"] not in {
                "implementation-source@v1", "json-document-source@v1",
                "json-schema-source@v1", "julia-source@v1",
                "python-source@v1"}
            for artifact_id in removed_ids):
        raise ScalarA1ReleaseInstanceOccurrenceObservationRejected(
            "historical Runtime cut removed a non-source artifact occurrence")

    schemas = sorted({
        reference["artifact_schema"] for reference in retained_references})
    return {
        "source_manifest_id": document["manifest_id"],
        "profile_registry": body["profile_registry"],
        "roots": list(body["roots"]),
        "qualification_runtime_leaf": runtime_id,
        "artifact_index": retained_references,
        "dependency_occurrences": retained_edges,
        "artifact_count": len(retained_references),
        "dependency_occurrence_count": len(retained_edges),
        "instance_artifact_schemas": schemas,
        "instance_artifact_schema_count": len(schemas),
        "removed_historical_runtime_source_artifact_count": len(removed_ids),
        "removed_historical_runtime_source_occurrence_count": len(
            removed_edges),
        "profile_target_union_used_as_instance_evidence": False,
        "historical_qualification_runtime_reinterpreted": False,
        "successor_runtime_source_closure_established": False,
        "independent_reconstruction_complete": False,
        "scientific_authority": False,
        "release_authority": False,
    }

