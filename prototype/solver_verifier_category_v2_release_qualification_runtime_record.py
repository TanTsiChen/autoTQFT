"""Exact record boundary for the ADR-0042 qualification Runtime.

This module deliberately knows only the immutable document shape, content
address, typed source occurrences, and no-authority boundary.  The fixed
Runtime-v12 module separately validates the selected component, identity,
profile, and source semantics.  Keeping this parser independent prevents a
component/Runtime source-hash cycle.
"""

import hashlib

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_qualification_candidate as QUAL
import solver_verifier_contract as CONTRACT


SCHEMA = QUAL.QUALIFICATION_RUNTIME_SCHEMA
RUNTIME_PREFIX = "atlas-category-release-qualification-runtime-sha256-"
RUNTIME_TAG = "autotqft-atlas-category-release-qualification-runtime@v1"
PROFILE_REGISTRY_SOURCE_LOGICAL_NAME = (
    "generated/category-v2-release-qualification-profile-registry.json")

FALSE_AUTHORITY_FIELDS = tuple(sorted(set(
    RELEASE._FALSE_AUTHORITY_FIELDS + (
        "scientific_authority",
        "admission_authority",
    ))))


class CategoryReleaseQualificationRuntimeRecordRejected(ValueError):
    """The exact assurance-qualification Runtime record failed closed."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def content_id(body):
    return RUNTIME_PREFIX + _sha256(CI.canonical_bytes([RUNTIME_TAG, body]))


def _validate_reference(reference, label, schemas=None):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CategoryReleaseQualificationRuntimeRecordRejected(
            label + " is not an exact artifact reference") from exc
    if schemas is not None and reference["artifact_schema"] not in set(
            schemas):
        raise CategoryReleaseQualificationRuntimeRecordRejected(
            label + " has the wrong artifact schema")
    return reference


def validate_runtime(document):
    top = {
        "schema", "canonicalizer", "digest_algorithm", "runtime_id", "body"}
    if not isinstance(document, dict) or set(document) != top:
        raise CategoryReleaseQualificationRuntimeRecordRejected(
            "qualification Runtime has the wrong envelope")
    body = document["body"]
    required = {
        "activation", "authority", "contract_version",
        "base_category_release_runtime", "effective_component_registry",
        "qualification_identity_registry",
        "identity_registry_semantic_sha256", "profile_registry",
        "profile_component_binding", "components",
        "execution_runtime_schema", "exact_source_bytes_required",
        "caller_selected_callbacks", "scalar_a1_release_adapter_selected",
        "assurance_qualification_candidate_bridge_selected",
        "pair_exact_membership_assurance_coverage_selected",
        "partition_exact_membership_and_pair_coverage_selected",
        "transitive_runtime_source_closure_selected",
        "released_roots_established", "fresh_release_assurance_established",
        "assurance_qualification_candidate_bridge_established",
        "released_assurance_qualified_pair_partition_established",
        "identical_presentation_multiple_origin_qualified",
        "current_scope_closure_established",
        "general_matrix_category_identity_established",
        "normalized_state_assembly_runtime_unified", "activation_blockers",
        "deferred_requirements", "open_requirements",
        *FALSE_AUTHORITY_FIELDS,
    }
    if not isinstance(body, dict) or set(body) != required:
        raise CategoryReleaseQualificationRuntimeRecordRejected(
            "qualification Runtime has the wrong body")
    if (
            document["schema"] != SCHEMA or
            document["canonicalizer"] != CONTRACT.CANONICALIZER or
            document["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            document["runtime_id"] != content_id(body) or
            body["activation"] != "release-candidate" or
            any(body[field] is not True for field in (
                "exact_source_bytes_required",
                "scalar_a1_release_adapter_selected",
                "assurance_qualification_candidate_bridge_selected",
                "pair_exact_membership_assurance_coverage_selected",
                "partition_exact_membership_and_pair_coverage_selected",
                "transitive_runtime_source_closure_selected",
                "assurance_qualification_candidate_bridge_established")) or
            body["caller_selected_callbacks"] is not False or
            any(body[field] is not False for field in (
                "released_roots_established",
                "fresh_release_assurance_established",
                "released_assurance_qualified_pair_partition_established",
                "identical_presentation_multiple_origin_qualified",
                "current_scope_closure_established",
                "general_matrix_category_identity_established",
                "normalized_state_assembly_runtime_unified")) or
            any(body[field] is not False
                for field in FALSE_AUTHORITY_FIELDS)):
        raise CategoryReleaseQualificationRuntimeRecordRejected(
            "qualification Runtime crossed its candidate boundary")
    _validate_reference(
        body["base_category_release_runtime"],
        "qualification Runtime predecessor", ("json-document-source@v1",))
    _validate_reference(
        body["effective_component_registry"],
        "qualification effective component", ("json-document-source@v1",))
    _validate_reference(
        body["qualification_identity_registry"],
        "qualification identity registry", ("json-document-source@v1",))
    _validate_reference(
        body["profile_registry"], "qualification profile registry",
        (CLOSURE.PROFILE_REGISTRY_SCHEMA,))
    if (
            not isinstance(body["identity_registry_semantic_sha256"], str) or
            len(body["identity_registry_semantic_sha256"]) != 64 or
            any(character not in "0123456789abcdef"
                for character in body[
                    "identity_registry_semantic_sha256"])):
        raise CategoryReleaseQualificationRuntimeRecordRejected(
            "qualification identity semantic digest changed")
    if not isinstance(body["components"], list) or not body["components"]:
        raise CategoryReleaseQualificationRuntimeRecordRejected(
            "qualification Runtime has no source closure")
    names = []
    for row in body["components"]:
        if (
                not isinstance(row, dict) or
                set(row) != {"logical_name", "artifact"} or
                not isinstance(row["logical_name"], str) or
                not row["logical_name"]):
            raise CategoryReleaseQualificationRuntimeRecordRejected(
                "qualification Runtime source row changed")
        _validate_reference(row["artifact"], "qualification Runtime source")
        names.append(row["logical_name"])
    if names != sorted(names) or len(names) != len(set(names)):
        raise CategoryReleaseQualificationRuntimeRecordRejected(
            "qualification Runtime sources repeat or are not ordered")
    profile_sources = [
        row["artifact"] for row in body["components"]
        if row["logical_name"] == PROFILE_REGISTRY_SOURCE_LOGICAL_NAME]
    if len(profile_sources) != 1:
        raise CategoryReleaseQualificationRuntimeRecordRejected(
            "qualification Runtime lacks one profile-registry source alias")
    profile_source = profile_sources[0]
    profile_reference = body["profile_registry"]
    if (
            profile_source["artifact_schema"] != "json-document-source@v1" or
            profile_source["media_type"] != "application/json" or
            any(profile_source[field] != profile_reference[field]
                for field in ("sha256", "byte_count", "media_type"))):
        raise CategoryReleaseQualificationRuntimeRecordRejected(
            "profile-registry source alias differs from the typed binding")
    for field in ("activation_blockers", "deferred_requirements",
                  "open_requirements"):
        values = body[field]
        if (
                not isinstance(values, list) or
                not all(isinstance(value, str) and value for value in values) or
                len(values) != len(set(values))):
            raise CategoryReleaseQualificationRuntimeRecordRejected(
                "qualification Runtime requirement list changed")
    CI.canonical_bytes(document)
    return document


def loads_runtime(raw):
    if not isinstance(raw, bytes):
        raise CategoryReleaseQualificationRuntimeRecordRejected(
            "qualification Runtime is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CategoryReleaseQualificationRuntimeRecordRejected(
            "qualification Runtime is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CategoryReleaseQualificationRuntimeRecordRejected(
            "qualification Runtime bytes are not canonical")
    return validate_runtime(document)


def artifact_occurrences(document):
    validate_runtime(document)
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
    return tuple(CLOSURE.DependencyOccurrence(
        role=role, occurrence=occurrence, reference=_copy_exact(reference))
        for role, occurrence, reference in rows)
