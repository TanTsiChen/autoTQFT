"""Capture the direct qualification/origin-support successor vertical.

This evidence-only harness leaves the frozen historical scalar/A1 vertical
unchanged.  It reuses that vertical to construct the reviewed upstream
scientific objects, selects the already tested direct route output, and then
substitutes only the direct qualification Runtime capability and the two
direct downstream adapters.  The historical test still performs its own
Runtime-v12 document assertions through a narrow compatibility facade; that
document is never admitted to the successor closure.

The terminal manifest is accepted only when its complete non-source,
non-downstream-remint artifact set is exactly equal to the historical
observation, its sole qualification Runtime is the direct content-addressed
record, and that Runtime has the exact typed component occurrences derived
from its bytes.  This is integrated differential evidence.  Because importing
the frozen vertical also imports predecessor modules, it is deliberately not
an execution-influence closure, independent reconstruction, or release
authority claim.
"""

import argparse
import os
import tempfile

import atlas_fr_receipt_backed_subject_test as VERTICAL
import canonical_identity as CI
import capture_scalar_a1_release_direct_route_occurrence_observation \
    as ROUTE_CAPTURE
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import scalar_a1_release_direct_profile_subregistries as PROFILES
import scalar_a1_release_instance_occurrence_observation as HISTORICAL
import solver_verifier_category_v2_release_origin_support_candidate \
    as SUPPORT
import solver_verifier_category_v2_release_origin_support_direct_adapter \
    as DIRECT_ORIGIN
import solver_verifier_category_v2_release_qualification_candidate as QUAL
import solver_verifier_category_v2_release_qualification_direct_adapter \
    as DIRECT_QUALIFICATION
import solver_verifier_category_v2_release_qualification_direct_runtime \
    as DIRECT_RUNTIME


VERTICAL._load_historical_category_release_dependencies()

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUTPUT = os.path.join(
    _HERE,
    "scalar_a1_release_direct_downstream_occurrence_observation_v1_"
    "candidate.json")

_HISTORICAL_RUNTIME = VERTICAL.CATEGORY_RELEASE_QUALIFICATION_RUNTIME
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


class DirectDownstreamOccurrenceObservationRejected(ValueError):
    """The successor vertical did not preserve its reviewed boundary."""


class _HistoricalAssertionDirectCapabilityFacade:
    """Keep frozen document assertions while issuing only direct capability.

    The historical Runtime document is test baggage and is never returned as
    an artifact assignment by either direct adapter.  The terminal manifest
    check below rejects it if that separation ever changes.
    """

    REGISTRY_SEMANTIC_SHA256 = _HISTORICAL_RUNTIME.REGISTRY_SEMANTIC_SHA256

    @staticmethod
    def load_registry(*args, **kwargs):
        return _HISTORICAL_RUNTIME.load_registry(*args, **kwargs)

    @staticmethod
    def open_category_release_qualification_runtime():
        return DIRECT_RUNTIME.open_category_release_qualification_runtime()


def _write_once(path, raw):
    directory = os.path.dirname(os.path.abspath(path))
    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-direct-downstream-", suffix=".tmp",
        dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.write(b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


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


def _assert_direct_runtime_occurrences(document, runtime_document):
    body = document["body"]
    runtime_reference = DIRECT_RUNTIME.runtime_reference(runtime_document)
    runtime_ids = {
        reference["artifact_id"]
        for reference in body["artifact_index"]
        if reference["artifact_schema"] == QUAL.QUALIFICATION_RUNTIME_SCHEMA
    }
    if runtime_ids != {runtime_reference["artifact_id"]}:
        raise DirectDownstreamOccurrenceObservationRejected(
            "terminal closure does not contain exactly the direct Runtime")

    expected = {
        (occurrence.role, occurrence.occurrence,
         occurrence.reference["artifact_id"])
        for occurrence in
        DIRECT_RUNTIME.RUNTIME_RECORD.artifact_occurrences(runtime_document)
    }
    actual = {
        (edge["role"], edge["occurrence"], edge["dependency_artifact_id"])
        for edge in body["dependency_occurrences"]
        if edge["dependent_artifact_id"] == runtime_reference["artifact_id"]
    }
    if actual != expected or len(actual) != len(
            runtime_document["body"]["components"]) + 3:
        raise DirectDownstreamOccurrenceObservationRejected(
            "direct Runtime typed occurrences differ from its exact bytes")
    indexed = {
        reference["artifact_id"] for reference in body["artifact_index"]}
    if not {dependency_id for _role, _occurrence, dependency_id in expected} \
            .issubset(indexed):
        raise DirectDownstreamOccurrenceObservationRejected(
            "a direct Runtime dependency is absent from the artifact index")


def _assert_successor_manifest(document, historical, runtime_document):
    try:
        CLOSURE.validate_closure_manifest(document)
    except (TypeError, ValueError) as exc:
        raise DirectDownstreamOccurrenceObservationRejected(
            "successor observation is not a valid closure manifest") from exc
    body = document["body"]
    if (
            body["profile_registry"]["artifact_id"] !=
                PROFILES.ORIGIN_SUPPORT_REGISTRY_ID or
            any(body[field] is not False for field in (
                "scientific_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise DirectDownstreamOccurrenceObservationRejected(
            "successor observation crossed its no-authority 85-profile scope")

    _assert_direct_runtime_occurrences(document, runtime_document)
    direct_runtime_id = runtime_document["runtime_id"]
    historical_runtime_ids = _artifact_ids_by_schema(historical).get(
        QUAL.QUALIFICATION_RUNTIME_SCHEMA, set())
    indexed = {
        reference["artifact_id"] for reference in body["artifact_index"]}
    if direct_runtime_id in historical_runtime_ids or indexed & \
            historical_runtime_ids:
        raise DirectDownstreamOccurrenceObservationRejected(
            "historical qualification Runtime leaked into successor closure")

    historical_preserved = _preserved_artifact_ids(historical)
    successor_preserved = _preserved_artifact_ids(document)
    if successor_preserved != historical_preserved:
        raise DirectDownstreamOccurrenceObservationRejected(
            "upstream scientific artifact set changed across direct remint")

    by_schema = _artifact_ids_by_schema(document)
    expected_counts = {
        QUAL.PAIR_QUALIFICATION_SCHEMA: 1,
        QUAL.PARTITION_QUALIFICATION_SCHEMA: 1,
        SUPPORT.ORIGIN_SUPPORT_SCHEMA: 4,
        SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA: 1,
    }
    for schema, count in expected_counts.items():
        if len(by_schema.get(schema, ())) != count:
            raise DirectDownstreamOccurrenceObservationRejected(
                "successor downstream artifact multiplicity changed: " +
                schema)


def main(path=DEFAULT_OUTPUT, *, archive_directory=None):
    historical, _historical_raw = HISTORICAL.load_observation()
    runtime_document, _runtime_raw = DIRECT_RUNTIME.load_registry()
    if (
            PROFILES.QUALIFICATION_REGISTRY_ID !=
                VERTICAL.CATEGORY_RELEASE_QUALIFICATION_PROFILES.
                COMBINED_PROFILE_REGISTRY_ID or
            PROFILES.ORIGIN_SUPPORT_REGISTRY_ID !=
                VERTICAL.CATEGORY_RELEASE_ORIGIN_SUPPORT_PROFILES.
                COMBINED_PROFILE_REGISTRY_ID):
        raise DirectDownstreamOccurrenceObservationRejected(
            "direct profile identities differ from reviewed predecessors")

    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-direct-downstream-capture-", suffix=".json",
        dir=os.path.dirname(os.path.abspath(path)))
    os.close(descriptor)
    originals = (
        VERTICAL.CATEGORY_RELEASE_QUALIFICATION_RUNTIME,
        VERTICAL.CATEGORY_RELEASE_QUALIFICATION_ADAPTER,
        VERTICAL.CATEGORY_RELEASE_ORIGIN_SUPPORT_ADAPTER,
    )
    try:
        VERTICAL.CATEGORY_RELEASE_QUALIFICATION_RUNTIME = (
            _HistoricalAssertionDirectCapabilityFacade)
        VERTICAL.CATEGORY_RELEASE_QUALIFICATION_ADAPTER = DIRECT_QUALIFICATION
        VERTICAL.CATEGORY_RELEASE_ORIGIN_SUPPORT_ADAPTER = DIRECT_ORIGIN
        resolved = ROUTE_CAPTURE.main(path=temporary)
    finally:
        (
            VERTICAL.CATEGORY_RELEASE_QUALIFICATION_RUNTIME,
            VERTICAL.CATEGORY_RELEASE_QUALIFICATION_ADAPTER,
            VERTICAL.CATEGORY_RELEASE_ORIGIN_SUPPORT_ADAPTER,
        ) = originals

    try:
        raw = open(temporary, "rb").read()
        document = CI.loads_exact_json(raw.decode("utf-8"))
        if raw not in {CI.canonical_bytes(document),
                       CI.canonical_bytes(document) + b"\n"}:
            raise DirectDownstreamOccurrenceObservationRejected(
                "captured successor manifest is not canonical")
        _assert_successor_manifest(document, historical, runtime_document)
        if (
                resolved.manifest != document or
                resolved.manifest_id != document["manifest_id"]):
            raise DirectDownstreamOccurrenceObservationRejected(
                "captured successor closure differs from its terminal bytes")
        archive_result = None
        if archive_directory is not None:
            registry = (
                PROFILES.
                compile_direct_origin_support_profile_registry_candidate())
            archive_result = ARCHIVE.open_archive_session(registry).archive(
                resolved, archive_directory)
            if archive_result["manifest_id"] != document["manifest_id"]:
                raise DirectDownstreamOccurrenceObservationRejected(
                    "durable successor archive changed the terminal root")
        canonical = CI.canonical_bytes(document)
        _write_once(path, canonical)
    finally:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass

    print(
        "capture_scalar_a1_release_direct_downstream_occurrence_observation: "
        + document["manifest_id"] + " artifacts="
        + str(document["body"]["artifact_count"]) + " occurrences="
        + str(document["body"]["dependency_occurrence_count"]) +
        " preserved_upstream=" + str(len(_preserved_artifact_ids(document))),
        flush=True)
    if archive_result is not None:
        print(
            "capture_scalar_a1_release_direct_downstream_occurrence_"
            "observation: durable archive " +
            archive_result["root_publication"] + " objects=" +
            str(archive_result["artifact_count"]),
            flush=True)
    return {
        "document": document,
        "resolved": resolved,
        "archive_result": archive_result,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=(
            "capture the direct terminal observation and optionally publish "
            "its exact artifacts root-last after normal completion"))
    parser.add_argument("--output", default=DEFAULT_OUTPUT)
    parser.add_argument("--archive-directory")
    arguments = parser.parse_args()
    main(arguments.output, archive_directory=arguments.archive_directory)
