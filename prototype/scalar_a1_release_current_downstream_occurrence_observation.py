"""Validate the current direct scalar/A1 terminal occurrence observation.

This interface is intentionally version-neutral at the development boundary.
It accepts only the complete current 88-profile terminal closure produced
with the current direct qualification Runtime.  It does not compare against,
import, or inherit authority from the frozen predecessor observation.

The manifest proves an exact indexed dependency graph and the selected
downstream surface.  It does not contain all artifact payload bytes, rerun
category algebra, independently reconstruct the graph, or grant scientific,
release, writer, or product authority.  Those are separate milestone
obligations.
"""

import hashlib
import os

import canonical_identity as CI
import closed_artifact_closure as CLOSURE


_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OBSERVATION = os.path.join(
    _HERE,
    "scalar_a1_release_current_downstream_occurrence_observation_"
    "candidate.json")
CURRENT_RUNTIME_PATH = os.path.join(
    _HERE,
    "solver_verifier_category_v2_release_qualification_direct_runtime_"
    "candidate.json")
CURRENT_RUNTIME_ID = (
    "atlas-category-release-qualification-runtime-sha256-"
    "2830ef8bc93fa6afefc335b82cd0fbc622acf3a69092e397b06492975bef9387")
CURRENT_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "1bf070c0684082a4232e29f7f4299920a2a11925bb6e4cb3d78b78cf3a7adde6")

QUALIFICATION_RUNTIME_SCHEMA = (
    "atlas-category-release-qualification-runtime@v1-candidate")
ROUTE_SCHEMA = "scientific-category-release-route-manifest@v1-candidate"
ASSURANCE_SCHEMA = "scientific-category-release-assurance@v1-candidate"
MEMBERSHIP_SCHEMA = "scientific-category-release-membership@v2-candidate"
PAIR_SCHEMA = "scientific-category-release-pair-disposition@v2-candidate"
SCOPE_SCHEMA = "scientific-category-release-selected-scope@v2-candidate"
PARTITION_SCHEMA = (
    "scientific-category-release-scope-partition@v2-candidate")
PAIR_QUALIFICATION_SCHEMA = (
    "scientific-category-release-pair-assurance-qualification@v1-candidate")
PARTITION_QUALIFICATION_SCHEMA = (
    "scientific-category-release-partition-assurance-qualification@"
    "v1-candidate")
ORIGIN_SUPPORT_SCHEMA = (
    "scientific-category-release-membership-proposal-origin-support@"
    "v1-candidate")
PARTITION_ORIGIN_SUPPORT_SCHEMA = (
    "scientific-category-release-partition-origin-support-qualification@"
    "v1-candidate")

_RUNTIME_PREFIX = "atlas-category-release-qualification-runtime-sha256-"
_RUNTIME_TAG = "autotqft-atlas-category-release-qualification-runtime@v1"

_FALSE_MANIFEST_AUTHORITY_FIELDS = (
    "scientific_authority",
    "category_identity_authority",
    "admission_authority",
    "writer_authority",
    "product_authority",
)

_EXPECTED_ARTIFACT_COUNTS = {
    ROUTE_SCHEMA: 4,
    ASSURANCE_SCHEMA: 4,
    MEMBERSHIP_SCHEMA: 4,
    PAIR_SCHEMA: 1,
    SCOPE_SCHEMA: 1,
    PARTITION_SCHEMA: 1,
    PAIR_QUALIFICATION_SCHEMA: 1,
    PARTITION_QUALIFICATION_SCHEMA: 1,
    ORIGIN_SUPPORT_SCHEMA: 4,
    PARTITION_ORIGIN_SUPPORT_SCHEMA: 1,
}


class ScalarA1ReleaseCurrentDownstreamObservationRejected(ValueError):
    """The current direct terminal occurrence graph failed closed."""


def _artifact_references_by_schema(document):
    rows = {}
    for reference in document["body"]["artifact_index"]:
        rows.setdefault(reference["artifact_schema"], []).append(reference)
    return rows


def _runtime_id(body):
    digest = hashlib.sha256(
        CI.canonical_bytes([_RUNTIME_TAG, body])).hexdigest()
    return _RUNTIME_PREFIX + digest


def _runtime_reference(document, raw):
    return {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": document["runtime_id"],
        "artifact_schema": QUALIFICATION_RUNTIME_SCHEMA,
        "media_type": "application/json",
        "byte_count": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def _load_current_runtime(path=CURRENT_RUNTIME_PATH):
    with open(path, "rb") as handle:
        file_raw = handle.read()
    raw = file_raw[:-1] if file_raw.endswith(b"\n") else file_raw
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseCurrentDownstreamObservationRejected(
            "current direct Runtime is not exact JSON") from exc
    if (
            CI.canonical_bytes(document) != raw or
            file_raw not in {raw, raw + b"\n"} or
            not isinstance(document, dict) or
            set(document) != {
                "schema", "canonicalizer", "digest_algorithm",
                "runtime_id", "body"} or
            document["schema"] != QUALIFICATION_RUNTIME_SCHEMA or
            document["canonicalizer"] != "autotqft-exact-json@v1" or
            document["digest_algorithm"] != "sha256" or
            document["runtime_id"] != CURRENT_RUNTIME_ID or
            document["runtime_id"] != _runtime_id(document["body"])):
        raise ScalarA1ReleaseCurrentDownstreamObservationRejected(
            "current direct Runtime bytes or content identity changed")
    body = document["body"]
    components = body.get("components")
    if (
            not isinstance(components, list) or len(components) != 256 or
            any(not isinstance(row, dict) or
                set(row) != {"logical_name", "artifact"}
                for row in components) or
            [row["logical_name"] for row in components] !=
                sorted({row["logical_name"] for row in components}) or
            body.get("profile_registry", {}).get("artifact_id") !=
                CURRENT_PROFILE_REGISTRY_ID or
            any(value is not False for key, value in body.items()
                if key != "authority" and key.endswith("_authority"))):
        raise ScalarA1ReleaseCurrentDownstreamObservationRejected(
            "current direct Runtime changed its exact source/no-authority "
            "boundary")
    return document, raw


def _runtime_occurrences(document):
    body = document["body"]
    rows = [
        ("base_runtime_source", "base-runtime-source",
         body["base_category_release_runtime"]),
        ("effective_component_registry", "effective-component-registry",
         body["effective_component_registry"]),
        ("qualification_identity_registry", "identity-registry",
         body["qualification_identity_registry"]),
    ]
    rows.extend(
        ("runtime_source_artifact", "source-%08d" % index,
         row["artifact"])
        for index, row in enumerate(body["components"]))
    return tuple(rows)


def _validate_manifest_boundary(document):
    try:
        CLOSURE.validate_closure_manifest(document)
    except (TypeError, ValueError) as exc:
        raise ScalarA1ReleaseCurrentDownstreamObservationRejected(
            "current downstream observation is not an exact closure "
            "manifest") from exc
    body = document["body"]
    if body["profile_registry"]["artifact_id"] != (
            CURRENT_PROFILE_REGISTRY_ID):
        raise ScalarA1ReleaseCurrentDownstreamObservationRejected(
            "current downstream observation selected another 88-profile "
            "registry")
    if any(body[field] is not False
           for field in _FALSE_MANIFEST_AUTHORITY_FIELDS):
        raise ScalarA1ReleaseCurrentDownstreamObservationRejected(
            "current downstream observation crossed its no-authority scope")


def validate_observation(document, *, runtime_document=None):
    """Validate the current direct terminal graph without historical input."""
    _validate_manifest_boundary(document)
    if runtime_document is None:
        runtime_document, runtime_raw = _load_current_runtime()
    else:
        runtime_raw = CI.canonical_bytes(runtime_document)
        if (
                runtime_document["runtime_id"] != CURRENT_RUNTIME_ID or
                runtime_document["runtime_id"] !=
                    _runtime_id(runtime_document["body"])):
            raise ScalarA1ReleaseCurrentDownstreamObservationRejected(
                "caller supplied another direct Runtime")

    body = document["body"]
    if body["profile_registry"] != runtime_document["body"][
            "profile_registry"]:
        raise ScalarA1ReleaseCurrentDownstreamObservationRejected(
            "terminal manifest and current Runtime bind different profile "
            "registry bytes")
    references = {
        row["artifact_id"]: row for row in body["artifact_index"]}
    by_schema = _artifact_references_by_schema(document)
    roots = body["roots"]
    if len(roots) != 1 or references[roots[0]]["artifact_schema"] != (
            PARTITION_ORIGIN_SUPPORT_SCHEMA):
        raise ScalarA1ReleaseCurrentDownstreamObservationRejected(
            "current downstream observation lacks one exact terminal "
            "origin-support root")

    runtime_reference = _runtime_reference(runtime_document, runtime_raw)
    runtime_rows = by_schema.get(QUALIFICATION_RUNTIME_SCHEMA, [])
    if runtime_rows != [runtime_reference]:
        raise ScalarA1ReleaseCurrentDownstreamObservationRejected(
            "current downstream observation does not contain exactly the "
            "current direct qualification Runtime")

    expected_runtime_occurrences = {
        (role, occurrence, reference["artifact_id"])
        for role, occurrence, reference in _runtime_occurrences(
            runtime_document)}
    actual_runtime_occurrences = {
        (edge["role"], edge["occurrence"],
         edge["dependency_artifact_id"])
        for edge in body["dependency_occurrences"]
        if edge["dependent_artifact_id"] == runtime_reference["artifact_id"]}
    if actual_runtime_occurrences != expected_runtime_occurrences:
        raise ScalarA1ReleaseCurrentDownstreamObservationRejected(
            "current direct Runtime typed occurrences differ from its exact "
            "record")
    if not {
            artifact_id
            for _role, _occurrence, artifact_id in
            expected_runtime_occurrences}.issubset(references):
        raise ScalarA1ReleaseCurrentDownstreamObservationRejected(
            "a current direct Runtime dependency lacks indexed exact bytes")

    for schema, expected_count in _EXPECTED_ARTIFACT_COUNTS.items():
        if len(by_schema.get(schema, ())) != expected_count:
            raise ScalarA1ReleaseCurrentDownstreamObservationRejected(
                "current downstream artifact multiplicity changed: " +
                schema)

    return {
        "manifest_id": document["manifest_id"],
        "terminal_root_id": roots[0],
        "direct_runtime_id": runtime_document["runtime_id"],
        "profile_registry_id": body["profile_registry"]["artifact_id"],
        "artifact_count": body["artifact_count"],
        "dependency_occurrence_count": body[
            "dependency_occurrence_count"],
        "direct_runtime_typed_occurrence_count": len(
            expected_runtime_occurrences),
        "selected_downstream_artifact_counts": {
            schema: len(by_schema.get(schema, ()))
            for schema in sorted(_EXPECTED_ARTIFACT_COUNTS)},
        "current_direct_terminal_occurrence_observed": True,
        "historical_differential_required": False,
        "artifact_payload_archive_replayed": False,
        "independent_reconstruction_complete": False,
        "fresh_end_to_end_milestone_complete": False,
        "scientific_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def load_observation(path=DEFAULT_OBSERVATION):
    with open(path, "rb") as handle:
        file_raw = handle.read()
    raw = file_raw[:-1] if file_raw.endswith(b"\n") else file_raw
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseCurrentDownstreamObservationRejected(
            "current downstream observation is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw or file_raw not in {
            raw, raw + b"\n"}:
        raise ScalarA1ReleaseCurrentDownstreamObservationRejected(
            "current downstream observation bytes are not canonical")
    validate_observation(document)
    return document, file_raw
