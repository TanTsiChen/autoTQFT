"""Read the integrated direct downstream typed-occurrence observation.

The persisted manifest was emitted only after both real scalar/A1 routes,
direct assurance qualification, direct selected-origin support, four fresh
Julia projections, crossed-route controls, and the separate Layer-B binding
completed.  This reader revalidates the exact manifest and compares every
upstream non-source artifact identity with the frozen historical observation.

The historical full-test imports are not part of this reader.  Successful
reload proves an integrated output differential and exact observed instance
edges; it does not prove clean execution influence, source-byte closure,
independent reconstruction, package trust, or release authority.
"""

import os

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import scalar_a1_release_instance_occurrence_observation as HISTORICAL
import scalar_a1_release_profile_registry_snapshot as SNAPSHOT
import solver_verifier_category_v2_release_origin_support_candidate \
    as SUPPORT
import solver_verifier_category_v2_release_qualification_candidate as QUAL
import solver_verifier_category_v2_release_qualification_direct_runtime \
    as DIRECT_RUNTIME


_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OBSERVATION = os.path.join(
    _HERE,
    "scalar_a1_release_direct_downstream_occurrence_observation_v1_"
    "candidate.json")
TERMINAL_ROOT_ID = (
    "ROQ2-sha256-"
    "596b31543d02eca2d26fe4e292c6a047231865ea7a91e313c1eeea1d593d7fc4")

_SOURCE_SCHEMAS = frozenset({
    "implementation-source@v1",
    "json-document-source@v1",
    "json-schema-source@v1",
    "julia-source@v1",
    "python-source@v1",
})
_DOWNSTREAM_REMINT_SCHEMAS = frozenset({
    QUAL.QUALIFICATION_RUNTIME_SCHEMA,
    QUAL.PAIR_QUALIFICATION_SCHEMA,
    QUAL.PARTITION_QUALIFICATION_SCHEMA,
    SUPPORT.ORIGIN_SUPPORT_SCHEMA,
    SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA,
})
_FALSE_MANIFEST_AUTHORITY_FIELDS = (
    "scientific_authority",
    "category_identity_authority",
    "admission_authority",
    "writer_authority",
    "product_authority",
)


class ScalarA1ReleaseDirectDownstreamObservationRejected(ValueError):
    """The observed direct downstream instance graph failed closed."""


def _artifact_ids_by_schema(document):
    rows = {}
    for reference in document["body"]["artifact_index"]:
        rows.setdefault(reference["artifact_schema"], set()).add(
            reference["artifact_id"])
    return rows


def _preserved_artifact_ids(document):
    return {
        reference["artifact_id"]
        for reference in document["body"]["artifact_index"]
        if reference["artifact_schema"] not in (
            _SOURCE_SCHEMAS | _DOWNSTREAM_REMINT_SCHEMAS)
    }


def _validate_manifest_boundary(document):
    try:
        CLOSURE.validate_closure_manifest(document)
    except (TypeError, ValueError) as exc:
        raise ScalarA1ReleaseDirectDownstreamObservationRejected(
            "direct downstream observation is not a closure manifest") \
            from exc
    body = document["body"]
    if (
            body["profile_registry"]["artifact_id"] != SNAPSHOT.REGISTRY_ID or
            any(body[field] is not False
                for field in _FALSE_MANIFEST_AUTHORITY_FIELDS)):
        raise ScalarA1ReleaseDirectDownstreamObservationRejected(
            "direct downstream observation crossed its no-authority scope")


def validate_observation(
        document, *, historical=None, runtime_document=None):
    """Validate the exact observed successor/historical differential."""
    _validate_manifest_boundary(document)
    if historical is None:
        historical, _raw = HISTORICAL.load_observation()
    else:
        try:
            CLOSURE.validate_closure_manifest(historical)
        except (TypeError, ValueError) as exc:
            raise ScalarA1ReleaseDirectDownstreamObservationRejected(
                "historical comparison manifest is invalid") from exc
    if runtime_document is None:
        runtime_document, _raw = DIRECT_RUNTIME.load_registry()
    else:
        DIRECT_RUNTIME.validate_registry(runtime_document)

    body = document["body"]
    references = {
        row["artifact_id"]: row for row in body["artifact_index"]}
    if (
            body["roots"] != [TERMINAL_ROOT_ID] or
            references.get(TERMINAL_ROOT_ID, {}).get("artifact_schema") !=
                SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA):
        raise ScalarA1ReleaseDirectDownstreamObservationRejected(
            "direct downstream observation changed its sole terminal root")
    runtime_reference = DIRECT_RUNTIME.runtime_reference(runtime_document)
    runtime_ids = {
        artifact_id for artifact_id, reference in references.items()
        if reference["artifact_schema"] == QUAL.QUALIFICATION_RUNTIME_SCHEMA}
    if runtime_ids != {runtime_reference["artifact_id"]} or \
            references.get(runtime_reference["artifact_id"]) != \
            runtime_reference:
        raise ScalarA1ReleaseDirectDownstreamObservationRejected(
            "observation does not contain exactly the fixed direct Runtime")

    expected_runtime_occurrences = {
        (occurrence.role, occurrence.occurrence,
         occurrence.reference["artifact_id"])
        for occurrence in DIRECT_RUNTIME.RUNTIME_RECORD.artifact_occurrences(
            runtime_document)}
    actual_runtime_occurrences = {
        (edge["role"], edge["occurrence"], edge["dependency_artifact_id"])
        for edge in body["dependency_occurrences"]
        if edge["dependent_artifact_id"] == runtime_reference["artifact_id"]}
    if actual_runtime_occurrences != expected_runtime_occurrences:
        raise ScalarA1ReleaseDirectDownstreamObservationRejected(
            "direct Runtime typed occurrences differ from its exact record")
    if not {
            artifact_id
            for _role, _occurrence, artifact_id in expected_runtime_occurrences
            }.issubset(references):
        raise ScalarA1ReleaseDirectDownstreamObservationRejected(
            "a direct Runtime occurrence lacks an indexed exact artifact")

    historical_runtime_ids = _artifact_ids_by_schema(historical).get(
        QUAL.QUALIFICATION_RUNTIME_SCHEMA, set())
    if references.keys() & historical_runtime_ids:
        raise ScalarA1ReleaseDirectDownstreamObservationRejected(
            "historical qualification Runtime leaked into successor graph")
    preserved = _preserved_artifact_ids(document)
    historical_preserved = _preserved_artifact_ids(historical)
    if preserved != historical_preserved:
        raise ScalarA1ReleaseDirectDownstreamObservationRejected(
            "upstream scientific artifact identities changed across remint")

    by_schema = _artifact_ids_by_schema(document)
    expected_counts = {
        QUAL.PAIR_QUALIFICATION_SCHEMA: 1,
        QUAL.PARTITION_QUALIFICATION_SCHEMA: 1,
        SUPPORT.ORIGIN_SUPPORT_SCHEMA: 4,
        SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA: 1,
    }
    for schema, count in expected_counts.items():
        if len(by_schema.get(schema, ())) != count:
            raise ScalarA1ReleaseDirectDownstreamObservationRejected(
                "direct downstream artifact multiplicity changed: " + schema)

    return {
        "manifest_id": document["manifest_id"],
        "historical_manifest_id": historical["manifest_id"],
        "direct_runtime_id": runtime_document["runtime_id"],
        "artifact_count": body["artifact_count"],
        "dependency_occurrence_count": body[
            "dependency_occurrence_count"],
        "direct_runtime_typed_occurrence_count": len(
            expected_runtime_occurrences),
        "preserved_upstream_artifact_count": len(preserved),
        "integrated_direct_downstream_differential_complete": True,
        "clean_execution_influence_closure_complete": False,
        "exact_source_byte_closure_complete": False,
        "independent_reconstruction_complete": False,
        "portable_package_complete": False,
        "scientific_authority": False,
        "release_authority": False,
    }


def load_observation(path=DEFAULT_OBSERVATION):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseDirectDownstreamObservationRejected(
            "direct downstream observation is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise ScalarA1ReleaseDirectDownstreamObservationRejected(
            "direct downstream observation bytes are not canonical")
    validate_observation(document)
    return document, raw
