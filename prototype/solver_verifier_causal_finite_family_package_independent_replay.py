#!/usr/bin/env python3
"""Independent physical replay of one causal finite-family package.

This reader intentionally imports only the Python standard library.  It does
not import the package writer, causal supervisor, normal-return archive,
solver, verifier, category algebra, identity, admission, or database code.
It starts from one physical package root and independently reconstructs:

* exact canonical package/object bytes and the package-wide reference closure;
* every terminal, intent, and normal-return batch archive;
* the registered manifest graph for each of those archives;
* the archived proposal set, complete origin-owner projection, and selection
  qualification for every packaged presentation; and
* the exact positive receipt roles and their package-local causal dependency
  graph.

The result is deliberately a *physical and role replay*.  C4/C5 object
validity, C7 equivalence, C8 coverage/quotient/accounting mathematics, SP2
identity, admission, current-view selection, and writing are not recomputed
here and receive no authority.
"""

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import unicodedata


PACKAGE_SCHEMA = "scientific-causal-scalar-finite-family-package@v1-candidate"
PACKAGE_TAG = "autotqft-causal-scalar-finite-family-package@v1"
PACKAGE_PREFIX = "causal-scalar-finite-family-package-sha256-"
PACKAGE_AUTHORITY = (
    "durable_complete_causal_finite_family_evidence_index_no_independent_"
    "replay_no_identity_no_admission_no_writer")
PACKAGE_PROFILE = "scalar-multiplicity-free-declared-finite-domain@v1"

REPLAY_SCHEMA = (
    "scientific-causal-scalar-finite-family-physical-replay@v1-candidate")
REPLAY_TAG = "autotqft-causal-scalar-finite-family-physical-replay@v1"
REPLAY_PREFIX = "causal-scalar-finite-family-physical-replay-sha256-"
REPLAY_AUTHORITY = (
    "independent_physical_archive_and_role_replay_no_category_algebra_no_"
    "identity_no_admission_no_writer")

REFERENCE_SCHEMA = "scientific-artifact-reference@v1"
REGISTRY_SCHEMA = "closed-artifact-profile-registry@v1-candidate"
MANIFEST_SCHEMA = "closed-artifact-closure-manifest@v1-candidate"
INTENT_SCHEMA = "scientific-causal-category-attempt-intent@v1-candidate"
TERMINAL_SCHEMA = "scientific-causal-category-attempt-terminal@v1-candidate"
BATCH_ROOT_SCHEMA = (
    "scientific-solver-normal-return-batch-archive-root@v1-candidate")
SELECTION_SCHEMA = (
    "scientific-archived-proposal-selection-qualification@v1-candidate")
REQUEST_SCHEMA = "scientific-solver-request@v1-candidate"
V1_BUNDLE_SCHEMA = "scientific-solver-proposal-bundle@v1-candidate"
V2_BUNDLE_SCHEMA = "scientific-solver-proposal-bundle@v2-candidate"
NORMAL_RETURN_REPLAY_SCHEMA = (
    "scientific-solver-normal-return-replay-receipt@v1-candidate")
BRIDGE_SCHEMA = "scientific-real-resolved-proposal-batch-v2-bridge@v1-candidate"
RECEIPT_SCHEMA = "scientific-verification-receipt@v1-candidate"
ORIGIN_SCHEMA = "scientific-proposal-origin@v1-candidate"
COMPONENT_SCHEMA = "producer-component-bytes@v1-candidate"
N_SCHEMA = "complete-exact-n-presentation@v1"
NF_SCHEMA = "complete-exact-nf-presentation@v1"
NFR_SCHEMA = "complete-exact-nfr-presentation@v1"
CAMPAIGN_SNAPSHOT_SCHEMA = (
    "scientific-causal-proposal-campaign-snapshot@v1-candidate")
PROFILED_CAMPAIGN_SNAPSHOT_SCHEMA = (
    "scientific-causal-profiled-proposal-campaign-snapshot@v2-candidate")

_ARCHIVE_ADDRESS_TAG = "autotqft-closed-artifact-archive-address@v1"
_REGISTRY_TAG = "autotqft-closed-artifact-profile-registry@v1"
_MANIFEST_TAG = "autotqft-closed-artifact-closure-manifest@v1"
_INTENT_TAG = "autotqft-causal-category-attempt-intent@v1"
_TERMINAL_TAG = "autotqft-causal-category-attempt-terminal@v1"
_BATCH_ROOT_TAG = "autotqft-normal-return-batch-archive-root@v1"
_SELECTION_TAG = "autotqft-archived-proposal-selection@v1"
_EXECUTION_V1_TAG = "autotqft-scientific-execution-contract@v1"
_EXECUTION_V2_TAG = "autotqft-scientific-execution-contract@v2"
_NORMAL_RETURN_REPLAY_TAG = (
    "autotqft-producer-specific-normal-return-replay@v1")
_REUSE_TAG = "autotqft-verification-reuse-key@v1"

_REGISTRY_PREFIX = "closed-artifact-profile-registry-sha256-"
_MANIFEST_PREFIX = "closed-artifact-closure-manifest-sha256-"
_INTENT_PREFIX = "causal-category-attempt-sha256-"
_TERMINAL_PREFIX = "causal-category-terminal-sha256-"
_BATCH_ROOT_PREFIX = "normal-return-batch-archive-root-sha256-"
_SELECTION_PREFIX = "archived-proposal-selection-sha256-"
_REQUEST_PREFIX = "solver-request-sha256-"
_V2_BUNDLE_PREFIX = "solver-proposal-bundle-v2-sha256-"
_NORMAL_RETURN_REPLAY_PREFIX = (
    "solver-normal-return-replay-receipt-sha256-")
_RECEIPT_PREFIX = "verification-receipt-sha256-"
_REUSE_PREFIX = "verification-reuse-sha256-"

_PACKAGE_OBJECT_DIRECTORY = "causal-finite-family-objects"
_PACKAGE_ROOT_DIRECTORY = "causal-finite-family-packages"

_ARTIFACT_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:@/-]*$")
_PROFILE = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")
_MEDIA_TYPE = re.compile(
    r"^[a-z0-9][a-z0-9.+-]*/[a-z0-9][a-z0-9.+-]*$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_ATTEMPT_ID = re.compile(r"^causal-category-attempt-sha256-[0-9a-f]{64}$")
_MANIFEST_ID = re.compile(
    r"^closed-artifact-closure-manifest-sha256-[0-9a-f]{64}$")

_PACKAGE_TRUE_FIELDS = (
    "all_attempt_terminals_bound",
    "every_returned_presentation_dispositioned",
    "every_positive_fusion_parent_has_one_braiding_terminal",
    "finite_domain_coverage_receipts_bound",
    "required_quotient_receipts_bound",
    "terminal_domain_accounting_receipt_bound",
    "every_package_role_object_indexed",
)
_PACKAGE_FALSE_FIELDS = (
    "category_algebra_recomputed_during_packaging",
    "independent_package_replay_complete",
    "quotient_identity_consistency_established",
    "category_identity_authority",
    "equivalence_authority",
    "admission_authority",
    "current_view_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
    "genesis_authority",
    "unbounded_census_authority",
    "scientific_authority",
)
_PACKAGE_BODY_FIELDS = {
    "activation", "authority", "package_profile", "source_lane",
    "families", "global_joint_quotient_receipt",
    "terminal_domain_accounting_receipt", "artifact_index",
    "artifact_index_sha256", "family_count", "fusion_presentation_count",
    "braided_presentation_count", "empty_family_count",
    *_PACKAGE_TRUE_FIELDS, *_PACKAGE_FALSE_FIELDS,
}
_FAMILY_FIELDS = {
    "family_kind", "parent_fusion_presentation", "attempt_id",
    "terminal_manifest_id", "attempt_terminal", "terminal_kind",
    "presentations", "coverage_receipt", "family_quotient_receipt",
}
_PRESENTATION_FIELDS = {
    "presentation", "selection_qualification", "verification_receipt",
    "origin_artifacts",
}

_NO_AUTHORITY_RECEIPT_FIELDS = (
    "repeated_same_implementation_counts_as_independent",
    "unknown_coordinates_selected", "solver_invoked",
    "heuristic_pruning_used", "search_authority", "admission_authority",
    "writer_authority", "product_authority",
)

_BATCH_FALSE_AUTHORITY_FIELDS = (
    "archive_persistence_authority", "archive_observation_authority",
    "causal_invocation_provenance_authority",
    "arbitrary_interruption_losslessness_authority",
    "raw_candidate_disposition_authority", "coverage_authority",
    "c8_set_claim_authority", "search_exhaustion_authority",
    "family_exhaustion_authority",
    "constructor_semantics_authentication_authority",
    "equivalence_authority", "scientific_authority", "verdict_authority",
    "object_validity_authority", "identity_authority",
    "category_identity_authority", "admission_authority",
    "release_authority", "current_view_authority", "writer_authority",
    "product_authority", "genesis_authority",
)

_REPLAY_TRUE_FIELDS = (
    "package_root_independently_replayed",
    "all_package_objects_independently_replayed",
    "package_reference_closure_independently_reconstructed",
    "all_attempt_archives_independently_replayed",
    "manifest_graphs_independently_reconstructed",
    "archived_returned_presentation_sets_independently_reconstructed",
    "complete_origin_owner_sets_independently_reconstructed",
    "selection_qualifications_independently_reconstructed",
    "receipt_roles_and_positive_outcomes_independently_replayed",
    "causal_parent_links_independently_replayed",
    "package_physical_replay_complete",
    "fresh_process",
)
_REPLAY_FALSE_FIELDS = (
    "producer_execution_reinvoked",
    "normal_return_producer_semantics_independently_recomputed",
    "category_algebra_recomputed",
    "object_validity_independently_recomputed",
    "finite_domain_coverage_independently_recomputed",
    "equivalence_quotients_independently_recomputed",
    "terminal_domain_accounting_independently_recomputed",
    "mathematical_replay_complete",
    "quotient_identity_consistency_established",
    "category_identity_authority", "equivalence_authority",
    "admission_authority", "current_view_authority", "release_authority",
    "writer_authority", "product_authority", "external_union_authority",
    "genesis_authority", "unbounded_census_authority",
    "scientific_authority",
)
_REPLAY_BODY_FIELDS = {
    "activation", "authority", "package_id", "package_sha256",
    "source_lane", "family_count", "fusion_presentation_count",
    "braided_presentation_count", "empty_family_count",
    "package_artifact_count", "package_reference_occurrence_count",
    "package_cross_archive_reference_count", "attempt_count",
    "archive_manifest_count", "archive_artifact_occurrence_count",
    "archive_unique_artifact_count",
    "implementation_profile", "implementation_byte_count",
    "implementation_sha256", *_REPLAY_TRUE_FIELDS, *_REPLAY_FALSE_FIELDS,
}


class IndependentCausalFiniteFamilyReplayRejected(ValueError):
    """The independent physical replay failed closed without a verdict."""


def _reject(message):
    raise IndependentCausalFiniteFamilyReplayRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _canonical_string(value):
    if unicodedata.normalize("NFC", value) != value:
        _reject("exact JSON contains a non-NFC string")
    output = ['"']
    escapes = {
        '"': '\\"', "\\": "\\\\", "\b": "\\b", "\f": "\\f",
        "\n": "\\n", "\r": "\\r", "\t": "\\t",
    }
    for character in value:
        codepoint = ord(character)
        if 0xD800 <= codepoint <= 0xDFFF:
            _reject("exact JSON contains a Unicode surrogate")
        if character in escapes:
            output.append(escapes[character])
        elif codepoint < 0x20:
            output.append("\\u%04x" % codepoint)
        else:
            output.append(character)
    output.append('"')
    return "".join(output)


def _canonical_text(value):
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return _canonical_string(value)
    if isinstance(value, list):
        return "[" + ",".join(_canonical_text(item) for item in value) + "]"
    if isinstance(value, dict):
        if not all(isinstance(key, str) for key in value):
            _reject("exact JSON object has a non-string key")
        return "{" + ",".join(
            _canonical_string(key) + ":" + _canonical_text(value[key])
            for key in sorted(value)) + "}"
    _reject("exact JSON contains an unsupported value")


def _canonical_bytes(value):
    return _canonical_text(value).encode("utf-8")


def _loads_exact(raw, label):
    if not isinstance(raw, bytes):
        _reject(label + " is not exact bytes")

    def object_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                _reject(label + " repeats a JSON key")
            result[key] = value
        return result

    def forbidden_number(_value):
        _reject(label + " contains a non-integer JSON number")

    try:
        document = json.loads(
            raw.decode("utf-8"), object_pairs_hook=object_pairs,
            parse_float=forbidden_number, parse_constant=forbidden_number)
    except IndependentCausalFiniteFamilyReplayRejected:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError) as exc:
        raise IndependentCausalFiniteFamilyReplayRejected(
            label + " is not exact UTF-8 JSON") from exc
    if _canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document


def _require_keys(value, expected, label):
    if not isinstance(value, dict) or set(value) != set(expected):
        _reject(label + " changed its exact field set")
    return value


def _document_id(prefix, tag, schema, body):
    return prefix + _sha256(_canonical_bytes([tag, schema, body]))


def _reference(value, label, schema=None, media_type=None):
    required = {
        "schema", "artifact_id", "artifact_schema", "media_type",
        "byte_count", "sha256",
    }
    _require_keys(value, required, label)
    if (
            value["schema"] != REFERENCE_SCHEMA or
            not isinstance(value["artifact_id"], str) or
            _ARTIFACT_ID.fullmatch(value["artifact_id"]) is None or
            not isinstance(value["artifact_schema"], str) or
            _PROFILE.fullmatch(value["artifact_schema"]) is None or
            not isinstance(value["media_type"], str) or
            _MEDIA_TYPE.fullmatch(value["media_type"]) is None or
            isinstance(value["byte_count"], bool) or
            not isinstance(value["byte_count"], int) or
            value["byte_count"] < 0 or
            not isinstance(value["sha256"], str) or
            _SHA256.fullmatch(value["sha256"]) is None):
        _reject(label + " is not an exact compact artifact reference")
    if schema is not None and value["artifact_schema"] != schema:
        _reject(label + " has the wrong artifact schema")
    if media_type is not None and value["media_type"] != media_type:
        _reject(label + " has the wrong media type")
    return value


def _reference_matches_raw(reference, raw, label):
    _reference(reference, label)
    if (
            not isinstance(raw, bytes) or
            reference["byte_count"] != len(raw) or
            reference["sha256"] != _sha256(raw)):
        _reject(label + " bytes differ from their compact reference")


def _reference_for(artifact_id, schema, raw, media_type="application/json"):
    reference = {
        "schema": REFERENCE_SCHEMA,
        "artifact_id": artifact_id,
        "artifact_schema": schema,
        "media_type": media_type,
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }
    return _reference(reference, "reconstructed artifact reference")


def _sorted_references(values, label, allow_empty=True):
    if not isinstance(values, list) or (not allow_empty and not values):
        _reject(label + " is not an eligible reference list")
    for value in values:
        _reference(value, label)
    ids = [value["artifact_id"] for value in values]
    if ids != sorted(ids) or len(ids) != len(set(ids)):
        _reject(label + " is not a canonical unique reference set")
    return values


def _assert_real_directory(path, label):
    absolute = os.path.abspath(path)
    try:
        metadata = os.lstat(absolute)
    except OSError as exc:
        raise IndependentCausalFiniteFamilyReplayRejected(
            label + " is unavailable") from exc
    if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISDIR(metadata.st_mode):
        _reject(label + " is not a real directory")
    return absolute


def _read_regular(path, label):
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise IndependentCausalFiniteFamilyReplayRejected(
            label + " is unavailable") from exc
    try:
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode):
            _reject(label + " is not a regular file")
        chunks = []
        while True:
            chunk = os.read(descriptor, 1024 * 1024)
            if not chunk:
                return b"".join(chunks)
            chunks.append(chunk)
    finally:
        os.close(descriptor)


def _layout_name(kind, address, suffix):
    return _sha256(_canonical_bytes([
        _ARCHIVE_ADDRESS_TAG, kind, address])) + suffix


def _all_references(value):
    if isinstance(value, dict):
        if set(value) == {
                "schema", "artifact_id", "artifact_schema", "media_type",
                "byte_count", "sha256"} and value.get("schema") == (
                    REFERENCE_SCHEMA):
            yield _reference(value, "embedded artifact reference")
            return
        for key in sorted(value):
            yield from _all_references(value[key])
    elif isinstance(value, list):
        for item in value:
            yield from _all_references(item)


def _validate_registry(document):
    _require_keys(
        document,
        {"schema", "canonicalizer", "digest_algorithm", "registry_id", "body"},
        "profile registry")
    body = _require_keys(document["body"], {
        "activation", "authority", "profiles",
        "caller_selected_validator_authority", "scientific_authority",
        "admission_authority", "writer_authority", "product_authority",
    }, "profile registry body")
    expected = _document_id(
        _REGISTRY_PREFIX, _REGISTRY_TAG, REGISTRY_SCHEMA, body)
    if (
            document["schema"] != REGISTRY_SCHEMA or
            document["canonicalizer"] != "autotqft-exact-json@v1" or
            document["digest_algorithm"] != "sha256" or
            document["registry_id"] != expected or
            body["activation"] != "proposal-only" or
            body["authority"] !=
                "compiled_profile_descriptors_no_verdict_no_release_authority" or
            any(body[field] is not False for field in (
                "caller_selected_validator_authority", "scientific_authority",
                "admission_authority", "writer_authority", "product_authority"))):
        _reject("profile registry changed its exact identity or authority")
    profiles = body["profiles"]
    if not isinstance(profiles, list) or not profiles:
        _reject("profile registry is empty")
    names = []
    for row in profiles:
        _require_keys(row, {
            "artifact_schema", "media_type", "byte_validation_profile",
            "identity_validation_profile", "dependency_extraction_profile",
            "dependency_rules",
        }, "profile descriptor")
        name = row["artifact_schema"]
        if not isinstance(name, str) or _PROFILE.fullmatch(name) is None:
            _reject("profile registry contains an invalid schema")
        names.append(name)
        rules = row["dependency_rules"]
        if not isinstance(rules, list):
            _reject("profile dependency rules are not a list")
        roles = []
        for rule in rules:
            _require_keys(
                rule, {"role", "target_artifact_schemas"},
                "profile dependency rule")
            targets = rule["target_artifact_schemas"]
            if (
                    not isinstance(rule["role"], str) or
                    not isinstance(targets, list) or not targets or
                    targets != sorted(set(targets))):
                _reject("profile dependency rule is not canonical")
            roles.append(rule["role"])
        if roles != sorted(set(roles)):
            _reject("profile dependency roles are not canonical")
    if names != sorted(set(names)):
        _reject("profile descriptors are not a canonical unique set")
    known = set(names)
    for row in profiles:
        for rule in row["dependency_rules"]:
            if not set(rule["target_artifact_schemas"]).issubset(known):
                _reject("profile dependency rule targets an absent profile")
    return document


def _edge_key(edge):
    return (
        edge["dependent_artifact_id"], edge["occurrence"], edge["role"],
        edge["dependency_artifact_id"],
    )


def _validate_manifest(document):
    _require_keys(
        document,
        {"schema", "canonicalizer", "digest_algorithm", "manifest_id", "body"},
        "closure manifest")
    body = _require_keys(document["body"], {
        "activation", "authority", "reference_schema", "profile_registry",
        "roots", "artifact_index", "dependency_occurrences",
        "artifact_count", "dependency_occurrence_count",
        "unresolved_behavior", "collision_policy", "scientific_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority",
    }, "closure manifest body")
    expected = _document_id(
        _MANIFEST_PREFIX, _MANIFEST_TAG, MANIFEST_SCHEMA, body)
    if (
            document["schema"] != MANIFEST_SCHEMA or
            document["canonicalizer"] != "autotqft-exact-json@v1" or
            document["digest_algorithm"] != "sha256" or
            document["manifest_id"] != expected or
            body["activation"] != "proposal-only" or
            body["authority"] !=
                "exact_byte_closure_no_verdict_no_identity_no_admission_no_writer" or
            body["reference_schema"] != REFERENCE_SCHEMA or
            body["unresolved_behavior"] !=
                "missing_or_corrupt_bytes_publish_no_root_and_emit_no_scientific_verdict" or
            body["collision_policy"] !=
                "equal_artifact_id_unequal_exact_bytes_retain_both_quarantine_and_publish_no_root" or
            any(body[field] is not False for field in (
                "scientific_authority", "category_identity_authority",
                "admission_authority", "writer_authority", "product_authority"))):
        _reject("closure manifest changed identity or authority")
    index = _sorted_references(body["artifact_index"], "closure artifact index")
    if len(index) < 2 or body["artifact_count"] != len(index):
        _reject("closure artifact accounting changed")
    index_by_id = {row["artifact_id"]: row for row in index}
    registry = _reference(
        body["profile_registry"], "closure profile registry",
        schema=REGISTRY_SCHEMA, media_type="application/json")
    if index_by_id.get(registry["artifact_id"]) != registry:
        _reject("closure profile registry is absent from its exact index")
    roots = body["roots"]
    if (
            not isinstance(roots, list) or not roots or
            roots != sorted(set(roots)) or
            not set(roots).issubset(index_by_id) or
            registry["artifact_id"] in roots):
        _reject("closure roots are not a canonical indexed set")
    edges = body["dependency_occurrences"]
    if not isinstance(edges, list) or edges != sorted(edges, key=_edge_key):
        _reject("closure dependency occurrences are not canonical")
    occurrence_keys = []
    outgoing = {
        artifact_id: [] for artifact_id in index_by_id
        if artifact_id != registry["artifact_id"]}
    for edge in edges:
        _require_keys(edge, {
            "dependent_artifact_id", "occurrence", "role",
            "dependency_artifact_id",
        }, "closure dependency occurrence")
        dependent = edge["dependent_artifact_id"]
        dependency = edge["dependency_artifact_id"]
        if (
                dependent not in outgoing or dependency not in outgoing or
                not isinstance(edge["occurrence"], str) or
                not isinstance(edge["role"], str)):
            _reject("closure dependency occurrence has an invalid endpoint")
        occurrence_keys.append((dependent, edge["occurrence"]))
        outgoing[dependent].append(dependency)
    if (
            len(occurrence_keys) != len(set(occurrence_keys)) or
            body["dependency_occurrence_count"] != len(edges)):
        _reject("closure dependency occurrence accounting changed")

    state = {}
    for start in outgoing:
        if state.get(start) == "closed":
            continue
        stack = [(start, False)]
        while stack:
            artifact_id, exiting = stack.pop()
            if exiting:
                state[artifact_id] = "closed"
                continue
            marker = state.get(artifact_id)
            if marker == "closed":
                continue
            if marker == "active":
                _reject("closure dependency graph contains a cycle")
            state[artifact_id] = "active"
            stack.append((artifact_id, True))
            for dependency in reversed(outgoing[artifact_id]):
                if state.get(dependency) == "active":
                    _reject("closure dependency graph contains a cycle")
                if state.get(dependency) != "closed":
                    stack.append((dependency, False))
    reachable = set()
    stack = list(roots)
    while stack:
        artifact_id = stack.pop()
        if artifact_id in reachable:
            continue
        reachable.add(artifact_id)
        stack.extend(outgoing[artifact_id])
    if reachable != set(outgoing):
        _reject("closure index is not exactly its root dependency closure")
    return document


def _expected_registry_profiles(kind):
    if kind == "terminal":
        schemas = {TERMINAL_SCHEMA, INTENT_SCHEMA, BATCH_ROOT_SCHEMA}
        return {
            TERMINAL_SCHEMA: {
                "artifact_schema": TERMINAL_SCHEMA,
                "media_type": "application/json",
                "byte_validation_profile": "autotqft-exact-json@v1",
                "identity_validation_profile":
                    "causal-attempt-terminal-content-address@candidate-v1",
                "dependency_extraction_profile":
                    "causal-attempt-dependencies@candidate-v1",
                "dependency_rules": [{
                    "role": "batch_root_snapshot",
                    "target_artifact_schemas": [BATCH_ROOT_SCHEMA],
                }, {
                    "role": "intent_snapshot",
                    "target_artifact_schemas": [INTENT_SCHEMA],
                }],
            },
            INTENT_SCHEMA: {
                "artifact_schema": INTENT_SCHEMA,
                "media_type": "application/json",
                "byte_validation_profile": "autotqft-exact-json@v1",
                "identity_validation_profile":
                    "cross-archive-intent-snapshot-content-address@candidate-v1",
                "dependency_extraction_profile": "no-dependencies@v1",
                "dependency_rules": [],
            },
            BATCH_ROOT_SCHEMA: {
                "artifact_schema": BATCH_ROOT_SCHEMA,
                "media_type": "application/json",
                "byte_validation_profile": "autotqft-exact-json@v1",
                "identity_validation_profile":
                    "cross-archive-batch-root-snapshot-content-address@candidate-v1",
                "dependency_extraction_profile": "no-dependencies@v1",
                "dependency_rules": [],
            },
        }
    if kind == "intent":
        json_schemas = sorted({
            REQUEST_SCHEMA, RECEIPT_SCHEMA, N_SCHEMA, NF_SCHEMA,
            TERMINAL_SCHEMA, SELECTION_SCHEMA, CAMPAIGN_SNAPSHOT_SCHEMA,
            PROFILED_CAMPAIGN_SNAPSHOT_SCHEMA,
        })
        targets = sorted([*json_schemas, COMPONENT_SCHEMA])
        result = {
            INTENT_SCHEMA: {
                "artifact_schema": INTENT_SCHEMA,
                "media_type": "application/json",
                "byte_validation_profile": "autotqft-exact-json@v1",
                "identity_validation_profile":
                    "causal-attempt-intent-content-address@candidate-v1",
                "dependency_extraction_profile":
                    "causal-attempt-dependencies@candidate-v1",
                "dependency_rules": [{
                    "role": "bound_artifact",
                    "target_artifact_schemas": targets,
                }],
            },
            COMPONENT_SCHEMA: {
                "artifact_schema": COMPONENT_SCHEMA,
                "media_type": "application/octet-stream",
                "byte_validation_profile": "autotqft-exact-bytes@v1",
                "identity_validation_profile":
                    "producer-component-content-address@candidate-v1",
                "dependency_extraction_profile": "no-dependencies@v1",
                "dependency_rules": [],
            },
        }
        for schema in json_schemas:
            result[schema] = {
                "artifact_schema": schema,
                "media_type": "application/json",
                "byte_validation_profile": "autotqft-exact-json@v1",
                "identity_validation_profile":
                    "intent-bound-json-content-address@candidate-v1",
                "dependency_extraction_profile": "no-dependencies@v1",
                "dependency_rules": [],
            }
        return result
    if kind == "batch":
        child_schemas = sorted({
            REQUEST_SCHEMA, V1_BUNDLE_SCHEMA, RECEIPT_SCHEMA,
            V2_BUNDLE_SCHEMA, NORMAL_RETURN_REPLAY_SCHEMA, BRIDGE_SCHEMA,
            ORIGIN_SCHEMA,
            "scientific-scalar-category-proposal-output@v1-candidate",
            "scientific-scalar-fusion-atlas-proposal-output@v1-candidate",
            "scientific-scalar-fusion-coverage-candidate@v1-candidate",
            "exact-polynomial-witness@v1", "symmetry-a1-s1-primary-output@v1",
            N_SCHEMA, NF_SCHEMA, NFR_SCHEMA,
            "symmetry-constructor-parameter@v1-candidate",
            "symmetry-construction-ruleset@v1-candidate",
        })
        result = {
            BATCH_ROOT_SCHEMA: {
                "artifact_schema": BATCH_ROOT_SCHEMA,
                "media_type": "application/json",
                "byte_validation_profile": "autotqft-exact-json@v1",
                "identity_validation_profile":
                    "normal-return-batch-archive-root-content-address@candidate-v1",
                "dependency_extraction_profile":
                    "complete-normal-return-archive-index@v1",
                "dependency_rules": [{
                    "role": "archived_artifact",
                    "target_artifact_schemas": child_schemas,
                }],
            },
        }
        for schema in child_schemas:
            result[schema] = {
                "artifact_schema": schema,
                "media_type": "application/json",
                "byte_validation_profile": "autotqft-exact-json@v1",
                "identity_validation_profile":
                    "exact-bridge-artifact-content-address@candidate-v1",
                "dependency_extraction_profile": "no-dependencies@v1",
                "dependency_rules": [],
            }
        return result
    _reject("independent archive reader received an unknown closure kind")


def _read_closure(directory, manifest_id, kind):
    directory = _assert_real_directory(directory, kind + " archive")
    objects = _assert_real_directory(
        os.path.join(directory, "objects"), kind + " archive objects")
    roots = _assert_real_directory(
        os.path.join(directory, "roots"), kind + " archive roots")
    if not isinstance(manifest_id, str) or _MANIFEST_ID.fullmatch(
            manifest_id) is None:
        _reject(kind + " archive has an invalid manifest identity")
    manifest_raw = _read_regular(
        os.path.join(
            roots, _layout_name("manifest", manifest_id, ".json")),
        kind + " archive manifest")
    manifest = _validate_manifest(_loads_exact(
        manifest_raw, kind + " archive manifest"))
    if manifest["manifest_id"] != manifest_id:
        _reject(kind + " archive path and manifest identity differ")
    references = {
        row["artifact_id"]: row
        for row in manifest["body"]["artifact_index"]}
    raw_by_id = {}
    documents = {}
    for artifact_id in sorted(references):
        raw = _read_regular(
            os.path.join(
                objects, _layout_name("artifact", artifact_id, ".bin")),
            kind + " archived artifact")
        _reference_matches_raw(
            references[artifact_id], raw, kind + " archived artifact")
        raw_by_id[artifact_id] = raw
        if references[artifact_id]["media_type"] == "application/json":
            documents[artifact_id] = _loads_exact(
                raw, kind + " archived JSON artifact")
    registry_ref = manifest["body"]["profile_registry"]
    registry = _validate_registry(documents[registry_ref["artifact_id"]])
    if registry["registry_id"] != registry_ref["artifact_id"]:
        _reject(kind + " archive registry reference differs from its bytes")
    expected_profiles = _expected_registry_profiles(kind)
    actual_profiles = {
        row["artifact_schema"]: row
        for row in registry["body"]["profiles"]}
    if actual_profiles != expected_profiles:
        _reject(kind + " archive profile registry changed exact semantics")
    for reference in references.values():
        if reference["artifact_id"] == registry_ref["artifact_id"]:
            continue
        descriptor = actual_profiles.get(reference["artifact_schema"])
        if descriptor is None or descriptor["media_type"] != reference["media_type"]:
            _reject(kind + " archive artifact differs from its profile registry")
    return {
        "manifest": manifest,
        "references": references,
        "raw": raw_by_id,
        "documents": documents,
        "roots": list(manifest["body"]["roots"]),
        "artifact_count": len(references),
    }


def _assert_manifest_edges(closure, expected, label):
    expected = sorted(expected, key=_edge_key)
    if closure["manifest"]["body"]["dependency_occurrences"] != expected:
        _reject(label + " manifest graph differs from independent extraction")


def _validate_intent(document):
    _require_keys(
        document,
        {"schema", "canonicalizer", "digest_algorithm", "attempt_id", "body"},
        "causal attempt intent")
    body = document["body"]
    if (
            document["schema"] != INTENT_SCHEMA or
            document["canonicalizer"] != "autotqft-exact-json@v1" or
            document["digest_algorithm"] != "sha256" or
            document["attempt_id"] != _document_id(
                _INTENT_PREFIX, _INTENT_TAG, INTENT_SCHEMA, body) or
            body.get("authority") !=
                "prelaunch_intent_only_no_causal_provenance_no_scientific_verdict_no_identity_no_admission_no_release_no_writer_no_product" or
            body.get("scientific_verdict") != "NONE" or
            any(value is not False for field, value in body.items()
                if field.endswith("_authority"))):
        _reject("causal attempt intent changed identity or authority")
    if (
            body.get("lane") != "category_coordinates" or
            body.get("mode") not in {"fusion", "fusion_atlas", "braiding"} or
            body.get("selected_component_bytes_bound") is not True or
            body.get("producer_launch_observed") is not False or
            body.get("producer_return_observed") is not False):
        _reject("causal attempt intent changed its prelaunch boundary")
    _reference(body.get("request_reference"), "intent request", REQUEST_SCHEMA)
    inputs = body.get("input_artifacts")
    components = body.get("producer_components")
    if not isinstance(inputs, list) or not inputs or not isinstance(components, list):
        _reject("causal attempt intent lacks inputs or components")
    for reference in inputs:
        _reference(reference, "intent input")
    roles = [row.get("role") for row in components if isinstance(row, dict)]
    expected_roles = [
        "julia_category_driver", "julia_manifest", "julia_project",
        "python_causal_supervisor", "python_proposal_adapter",
    ]
    if body["mode"] == "fusion_atlas":
        expected_roles.append("python_fusion_coverage_candidate_builder")
    if roles != sorted(expected_roles):
        _reject("causal intent producer-component roles changed")
    for row in components:
        _require_keys(row, {"role", "artifact"}, "intent component binding")
        _reference(
            row["artifact"], "intent component", COMPONENT_SCHEMA,
            "application/octet-stream")
    expected_routes = {
        "fusion": {"scalar-pentagon-normal-return-batch@v1"},
        "fusion_atlas": {
            "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1"},
        "braiding": {
            "scalar-hexagon-normal-return-batch@v1",
            "scalar-hexagon-enumeration-normal-return-batch@v1"},
    }[body["mode"]]
    if body.get("solver_route_profile") not in expected_routes:
        _reject("causal attempt mode and route differ")
    upstream = body.get("upstream_parent_binding")
    if body["mode"] in {"fusion", "fusion_atlas"}:
        if upstream is not None or [row["artifact_schema"] for row in inputs] != [
                N_SCHEMA]:
            _reject("fusion attempt changed its N-only parent boundary")
    else:
        if not isinstance(upstream, dict):
            _reject("braiding attempt lacks its exact fusion parent binding")
        _require_keys(upstream, {
            "parent_attempt_id", "parent_attempt_terminal",
            "parent_selection_qualification", "parent_presentation",
            "positive_parent_receipt",
        }, "braiding parent binding")
        _reference(
            upstream["parent_attempt_terminal"], "parent terminal",
            TERMINAL_SCHEMA)
        _reference(
            upstream["parent_selection_qualification"], "parent selection",
            SELECTION_SCHEMA)
        _reference(
            upstream["parent_presentation"], "parent presentation", NF_SCHEMA)
        _reference(
            upstream["positive_parent_receipt"], "parent receipt",
            RECEIPT_SCHEMA)
        if inputs != [
                upstream["parent_presentation"],
                upstream["positive_parent_receipt"]]:
            _reject("braiding request inputs differ from its parent binding")
    return document


def _validate_terminal(document):
    _require_keys(
        document,
        {"schema", "canonicalizer", "digest_algorithm", "terminal_id", "body"},
        "causal attempt terminal")
    body = document["body"]
    if (
            document["schema"] != TERMINAL_SCHEMA or
            document["canonicalizer"] != "autotqft-exact-json@v1" or
            document["digest_algorithm"] != "sha256" or
            document["terminal_id"] != _document_id(
                _TERMINAL_PREFIX, _TERMINAL_TAG, TERMINAL_SCHEMA, body) or
            body.get("authority") !=
                "local_supervisor_and_archive_order_observation_only_no_trusted_causal_provenance_no_scientific_verdict_no_identity_no_admission_no_release_no_writer_no_product" or
            body.get("scientific_verdict") != "NONE" or
            any(value is not False for field, value in body.items()
                if field.endswith("_authority"))):
        _reject("causal terminal changed identity or authority")
    required_true = (
        "producer_launch_observed", "producer_zero_exit_observed",
        "producer_normal_return_causally_observed",
        "complete_batch_archived_before_terminal",
        "fresh_batch_archive_replayed_before_terminal",
    )
    if (
            body.get("process_boundary_outcome") != "NORMAL_RETURN" or
            body.get("producer_declared_execution_outcome") != "COMPLETED" or
            any(body.get(field) is not True for field in required_true) or
            body.get("category_verifier_invoked_before_terminal") is not False or
            body.get("direct_child_invocation_count") != 0):
        _reject("causal terminal changed strict archive-before-verifier order")
    _reference(body.get("intent_root"), "terminal intent", INTENT_SCHEMA)
    _reference(
        body.get("batch_archive_root"), "terminal batch root",
        BATCH_ROOT_SCHEMA)
    _reference(body.get("request_reference"), "terminal request", REQUEST_SCHEMA)
    return document


def _validate_batch_root(document):
    _require_keys(
        document,
        {"schema", "canonicalizer", "digest_algorithm", "root_id", "body"},
        "normal-return batch root")
    body = document["body"]
    if (
            document["schema"] != BATCH_ROOT_SCHEMA or
            document["canonicalizer"] != "autotqft-exact-json@v1" or
            document["digest_algorithm"] != "sha256" or
            document["root_id"] != _document_id(
                _BATCH_ROOT_PREFIX, _BATCH_ROOT_TAG, BATCH_ROOT_SCHEMA, body) or
            body.get("activation") != "proposal-only" or
            body.get("authority") !=
                "proposal_only_exact_replayed_normal_return_bridge_archive_root_no_causal_provenance_no_scientific_verdict_no_identity_no_admission_no_release_no_writer_no_product" or
            body.get("scientific_verdict") != "NONE" or
            any(body.get(field) is not False
                for field in _BATCH_FALSE_AUTHORITY_FIELDS)):
        _reject("normal-return batch root changed identity or authority")
    index = _sorted_references(
        body.get("artifact_index"), "normal-return batch artifact index",
        allow_empty=False)
    proposals = _sorted_references(
        body.get("proposal_artifacts"), "normal-return proposals")
    origins = _sorted_references(
        body.get("origin_artifacts"), "normal-return origins")
    index_by_id = {row["artifact_id"]: row for row in index}
    for field in (
            "request_reference", "v1_proposal_bundle_reference",
            "v2_proposal_bundle_reference", "producer_return_reference",
            "normal_return_replay_receipt_reference",
            "bridge_envelope_reference"):
        reference = _reference(body.get(field), "batch root " + field)
        if index_by_id.get(reference["artifact_id"]) != reference:
            _reject("batch root named role is absent from its complete index")
    for reference in [*proposals, *origins]:
        if index_by_id.get(reference["artifact_id"]) != reference:
            _reject("batch root proposal/origin is absent from its index")
    observed = body.get("authenticated_normal_return_presentation_count")
    distinct = body.get("distinct_proposal_count")
    if (
            body.get("artifact_count") != len(index) or
            body.get("origin_count") != len(origins) or
            observed != len(origins) or distinct != len(proposals) or
            body.get("byte_duplicate_materialization_count") !=
                observed - distinct or observed < distinct or
            body.get("artifact_index_sha256") != _sha256(_canonical_bytes([
                "autotqft-normal-return-archive-artifact-index@v1", index])) or
            body.get("complete_bridge_artifact_inventory_bound") is not True or
            body.get("complete_replayed_normal_return_projection_bound") is not True or
            body.get("durable_archive_publication_required_before_selection")
                is not True or
            body.get("producer_or_solver_reinvoked") is not False or
            body.get("category_verifier_replayed") is not False):
        _reject("normal-return batch accounting changed")
    return document


def _validate_v2_bundle(document, reference):
    _require_keys(
        document,
        {"schema", "canonicalizer", "digest_algorithm", "bundle_id", "body"},
        "v2 proposal bundle")
    body = document["body"]
    if (
            document["schema"] != V2_BUNDLE_SCHEMA or
            document["canonicalizer"] != "autotqft-exact-json@v1" or
            document["digest_algorithm"] != "sha256" or
            document["bundle_id"] != _document_id(
                _V2_BUNDLE_PREFIX, _EXECUTION_V2_TAG, V2_BUNDLE_SCHEMA, body)):
        _reject("v2 proposal bundle changed exact identity")
    _reference_matches_raw(reference, _canonical_bytes(document), "v2 bundle")
    proposals = body.get("proposals")
    if not isinstance(proposals, list) or proposals != sorted(
            proposals, key=lambda row: row["proposal_artifact"]["artifact_id"]):
        _reject("v2 proposals are not in canonical order")
    proposal_ids = []
    origin_ids = []
    expected_assignments = []
    for row in proposals:
        if not isinstance(row, dict):
            _reject("v2 proposal row is malformed")
        presentation = _reference(
            row.get("proposal_artifact"), "v2 proposal artifact")
        origins = row.get("origin_ids")
        if (
                not isinstance(origins, list) or not origins or
                origins != sorted(set(origins)) or
                row.get("coordinate_closure") !=
                    "solver_asserted_complete_unverified" or
                row.get("verification_state") != "NOT_YET_VERIFIED" or
                row.get("source_mode") != body.get("source_mode")):
            _reject("v2 proposal owner or state changed")
        proposal_ids.append(presentation["artifact_id"])
        origin_ids.extend(origins)
        expected_assignments.extend({
            "origin_id": origin_id,
            "proposal_artifact": presentation,
        } for origin_id in origins)
    if (
            len(proposal_ids) != len(set(proposal_ids)) or
            len(origin_ids) != len(set(origin_ids))):
        _reject("v2 proposal or origin identity is repeated")
    accounting = body.get("proposal_accounting")
    if not isinstance(accounting, dict):
        _reject("v2 bundle lacks proposal accounting")
    invocations = accounting.get("invocations")
    if not isinstance(invocations, list) or len(invocations) != 1:
        _reject("independent package replay requires one direct invocation")
    invocation = invocations[0]
    observed_assignments = invocation.get("observed_presentations")
    if (
            invocation.get("boundary_outcome") != "NORMAL_RETURN" or
            not isinstance(observed_assignments, list) or
            sorted(observed_assignments, key=lambda row: (
                row["origin_id"], row["proposal_artifact"]["artifact_id"])) !=
            sorted(expected_assignments, key=lambda row: (
                row["origin_id"], row["proposal_artifact"]["artifact_id"]))):
        _reject("v2 invocation differs from the complete owner projection")
    observed = len(origin_ids)
    distinct = len(proposal_ids)
    counts = {
        "adapter_declared_normal_return_presentations_observed": observed,
        "complete_presentations_retained": observed,
        "distinct_complete_presentations": distinct,
        "byte_duplicate_materializations": observed - distinct,
        "emitted_distinct_proposals": distinct,
    }
    if (
            any(accounting.get(field) != expected
                for field, expected in counts.items()) or
            accounting.get(
                "all_adapter_declared_normal_return_presentations_retained")
                is not True or
            accounting.get("normal_return_observation_authentication_authority")
                is not False or
            accounting.get("d5_lossless_accounting_authority") is not False):
        _reject("v2 proposal accounting changed")
    return document, invocation


def _validate_normal_return_replay(
        document, reference, request_reference, v2_reference, invocation):
    _require_keys(
        document,
        {"schema", "canonicalizer", "digest_algorithm", "receipt_id", "body"},
        "normal-return replay receipt")
    body = document["body"]
    if (
            document["schema"] != NORMAL_RETURN_REPLAY_SCHEMA or
            document["canonicalizer"] != "autotqft-exact-json@v1" or
            document["digest_algorithm"] != "sha256" or
            document["receipt_id"] != _document_id(
                _NORMAL_RETURN_REPLAY_PREFIX, _NORMAL_RETURN_REPLAY_TAG,
                NORMAL_RETURN_REPLAY_SCHEMA, body) or
            body.get("request_reference") != request_reference or
            body.get("proposal_bundle_reference") != v2_reference or
            body.get("invocation_id") != invocation.get("invocation_id") or
            body.get("invocation_ordinal") != invocation.get("invocation_ordinal") or
            body.get("input_artifacts") != invocation.get("input_artifacts") or
            len(invocation.get("return_batch_artifacts", [])) != 1 or
            body.get("return_batch_artifact") !=
                invocation["return_batch_artifacts"][0] or
            body.get("adapter_normal_return_batch_authenticated") is not True or
            body.get("adapter_normal_return_batch_retention_authenticated")
                is not True or
            body.get("scientific_verdict") != "NONE" or
            any(value is not False for field, value in body.items()
                if field.endswith("_authority"))):
        _reject("normal-return replay receipt changed its exact boundary")
    _reference_matches_raw(
        reference, _canonical_bytes(document), "normal-return replay receipt")
    reconstructed = body.get("reconstructed_presentations")
    proposal_refs = body.get("proposal_artifacts")
    if (
            not isinstance(reconstructed, list) or
            [row.get("solver_index") for row in reconstructed] !=
                list(range(1, len(reconstructed) + 1)) or
            not isinstance(proposal_refs, list)):
        _reject("normal-return reconstructed rows changed order")
    reconstructed_assignments = sorted([{
        "origin_id": row["origin_artifact"]["artifact_id"],
        "proposal_artifact": row["proposal_artifact"],
    } for row in reconstructed], key=lambda row: (
        row["origin_id"], row["proposal_artifact"]["artifact_id"]))
    expected_assignments = sorted(
        invocation["observed_presentations"], key=lambda row: (
            row["origin_id"], row["proposal_artifact"]["artifact_id"]))
    if reconstructed_assignments != expected_assignments:
        _reject("normal-return receipt changed the invocation owner projection")
    observed = len(reconstructed)
    distinct = len(proposal_refs)
    if (
            body.get("authenticated_normal_return_presentation_count") != observed or
            body.get("distinct_proposal_count") != distinct or
            body.get("byte_duplicate_materialization_count") != observed - distinct):
        _reject("normal-return replay receipt counts changed")
    return document


def _validate_origin(
        document, reference, *, source_lane, route, source_mode,
        input_artifacts, producer_return, reconstructed_row,
        proposal_reference):
    _require_keys(
        document,
        {"schema", "canonicalizer", "digest_algorithm", "origin_id", "body"},
        "proposal origin")
    body = _require_keys(document["body"], {
        "authority", "lane", "route", "source_mode", "input_artifacts",
        "producer_artifacts", "raw_origin_id", "solver_index",
        "proposal_artifact", "scientific_verdict", "coverage_authority",
        "equivalence_authority", "category_identity_authority",
        "admission_authority", "writer_authority", "product_authority",
    }, "proposal origin body")
    expected_id = "proposal-origin-sha256-" + _sha256(_canonical_bytes([
        "autotqft-scientific-proposal-origin@v1", body]))
    if (
            document["schema"] != ORIGIN_SCHEMA or
            document["canonicalizer"] != "autotqft-exact-json@v1" or
            document["digest_algorithm"] != "sha256" or
            document["origin_id"] != expected_id or
            body["authority"] !=
                "untrusted_proposal_origin_no_verdict_no_identity_no_writer" or
            body["lane"] != source_lane or body["route"] != route or
            body["source_mode"] != source_mode or
            body["input_artifacts"] != input_artifacts or
            body["producer_artifacts"] != [producer_return] or
            body["raw_origin_id"] != reconstructed_row["raw_origin_id"] or
            body["solver_index"] != reconstructed_row["solver_index"] or
            body["proposal_artifact"] != proposal_reference or
            body["scientific_verdict"] != "NONE" or
            any(body[field] is not False for field in (
                "coverage_authority", "equivalence_authority",
                "category_identity_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        _reject("proposal origin changed its exact provenance binding")
    _reference_matches_raw(reference, _canonical_bytes(document), "proposal origin")
    return document


def _receipt_reuse_payload(body):
    return {
        "subject": body["subject"],
        "proposition_profile": body["proposition_profile"],
        "verification_route_profile": body["verification_route_profile"],
        "runtime_contract": body["runtime_contract"],
        "implementation": body["implementation"],
        "component_closure": body["component_closure"],
        "verifier_role": body["verifier_role"],
        "verification_scope": body["verification_scope"],
        "parent_receipt_ids": body["parent_receipt_ids"],
        "parent_implementation_ids": body["parent_implementation_ids"],
        "predicate_plan": body["predicate_plan"],
        "reuse_collision_policy": body["reuse_collision_policy"],
        "fresh_process": body["fresh_process"],
        "independent_from_parent": body["independent_from_parent"],
    }


def _validate_positive_receipt(document, reference, role, scope, subject=None):
    fields = {
        "authority", "verifier_role", "verification_scope", "subject",
        "proposition_profile", "verification_route_profile",
        "runtime_contract", "implementation", "component_closure",
        "parent_receipt_ids", "parent_implementation_ids", "predicate_plan",
        "execution_trace", "outcome", "reuse_key", "fresh_process",
        "reuse_collision_policy", "independent_from_parent",
        "repeated_same_implementation_counts_as_independent",
        "unknown_coordinates_selected", "solver_invoked",
        "heuristic_pruning_used", "search_authority", "admission_authority",
        "writer_authority", "product_authority",
    }
    _require_keys(
        document,
        {"schema", "canonicalizer", "digest_algorithm", "receipt_id", "body"},
        "verification receipt")
    body = _require_keys(document["body"], fields, "verification receipt body")
    if (
            document["schema"] != RECEIPT_SCHEMA or
            document["canonicalizer"] != "autotqft-exact-json@v1" or
            document["digest_algorithm"] != "sha256" or
            document["receipt_id"] != _document_id(
                _RECEIPT_PREFIX, _EXECUTION_V1_TAG, RECEIPT_SCHEMA, body) or
            body["authority"] !=
                "scoped_exact_candidate_receipt_no_admission_no_writer_no_product" or
            body["verifier_role"] != role or
            body["verification_scope"] != scope or
            body["outcome"] != "PROVED" or
            body["reuse_collision_policy"] !=
                "sha256_address_hit_requires_exact_artifact_byte_comparison" or
            any(body[field] is not False
                for field in _NO_AUTHORITY_RECEIPT_FIELDS)):
        _reject("verification receipt changed identity, role, or authority")
    if subject is not None and body["subject"] != subject:
        _reject("verification receipt changed its exact subject")
    _reference_matches_raw(
        reference, _canonical_bytes(document), "verification receipt")
    component_ids = [row["artifact_id"] for row in body["component_closure"]]
    if component_ids != sorted(set(component_ids)):
        _reject("verification receipt component closure is not canonical")
    if (
            body["parent_receipt_ids"] !=
                sorted(set(body["parent_receipt_ids"])) or
            body["parent_implementation_ids"] !=
                sorted(set(body["parent_implementation_ids"]))):
        _reject("verification receipt parent identities are not canonical")
    plan = body["predicate_plan"]
    trace = body["execution_trace"]
    if (
            not isinstance(plan, list) or not plan or
            not isinstance(trace, list) or len(trace) != len(plan) or
            any(trace[index].get("predicate_id") != item.get("predicate_id") or
                trace[index].get("outcome") != "PROVED"
                for index, item in enumerate(plan))):
        _reject("positive receipt does not prove its complete recorded plan")
    reuse = _REUSE_PREFIX + _sha256(_canonical_bytes([
        _REUSE_TAG, _receipt_reuse_payload(body)]))
    if body["reuse_key"] != reuse:
        _reject("verification receipt reuse key changed its complete binding")
    return document


def _selection_document(batch, proposal, origins):
    root = batch["root"]
    root_reference = batch["root_reference"]
    body = root["body"]
    selected_origins = sorted(origins, key=lambda row: row["artifact_id"])
    selection_body = {
        "authority":
            "archived_proposal_and_complete_v2_owner_projection_only_no_scientific_verdict_no_identity_no_admission_no_release_no_writer_no_product",
        "archive_manifest_id": batch["manifest_id"],
        "batch_archive_root": root_reference,
        "request_reference": body["request_reference"],
        "v1_proposal_bundle_reference": body["v1_proposal_bundle_reference"],
        "v2_proposal_bundle_reference": body["v2_proposal_bundle_reference"],
        "producer_return_reference": body["producer_return_reference"],
        "normal_return_replay_receipt_reference":
            body["normal_return_replay_receipt_reference"],
        "bridge_envelope_reference": body["bridge_envelope_reference"],
        "solver_route_profile": body["solver_route_profile"],
        "invocation_id": body["invocation_id"],
        "selected_proposal": proposal,
        "selected_origin_artifacts": selected_origins,
        "selected_origin_count": len(selected_origins),
        "selected_origin_accounting_sha256": _sha256(_canonical_bytes([
            "autotqft-archived-selected-proposal-origins@v1",
            selected_origins])),
        "proposal_owner_accounting_sha256":
            body["proposal_owner_accounting_sha256"],
        "selection_input_surface":
            "fresh_loaded_capability_and_proposal_id_only",
        "complete_selected_owner_set_derived_from_archived_v2_bundle": True,
        "all_selected_origins_reopened_from_archive": True,
        "physical_archive_reload_required_for_qualification": True,
        "fresh_archive_reload_observed": True,
        "archive_session_load_path_exercised": True,
        "standalone_document_establishes_physical_archive": False,
        "archive_aware_revalidation_required": True,
        "archive_persistence_authority": False,
        "archive_observation_authority": False,
        "producer_normal_return_causally_established": False,
        "causal_invocation_provenance_authority": False,
        "arbitrary_interruption_losslessness_authority": False,
        "raw_candidate_disposition_authority": False,
        "coverage_authority": False,
        "c8_set_claim_authority": False,
        "search_exhaustion_authority": False,
        "family_exhaustion_authority": False,
        "constructor_semantics_authentication_authority": False,
        "equivalence_authority": False,
        "scientific_verdict": "NONE",
        "scientific_authority": False,
        "verdict_authority": False,
        "object_validity_authority": False,
        "identity_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "current_view_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "genesis_authority": False,
    }
    return {
        "schema": SELECTION_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "qualification_id": _document_id(
            _SELECTION_PREFIX, _SELECTION_TAG, SELECTION_SCHEMA,
            selection_body),
        "body": selection_body,
    }


def _validate_package(document):
    _require_keys(document, {"schema", "package_id", "body"}, "family package")
    body = _require_keys(document["body"], _PACKAGE_BODY_FIELDS, "package body")
    if (
            document["schema"] != PACKAGE_SCHEMA or
            document["package_id"] != _document_id(
                PACKAGE_PREFIX, PACKAGE_TAG, PACKAGE_SCHEMA, body) or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != PACKAGE_AUTHORITY or
            body["package_profile"] != PACKAGE_PROFILE or
            body["source_lane"] not in {
                "category_coordinates", "symmetry_coordinates"} or
            any(body[field] is not True for field in _PACKAGE_TRUE_FIELDS) or
            any(body[field] is not False for field in _PACKAGE_FALSE_FIELDS)):
        _reject("causal family package changed identity or claim boundary")
    families = body["families"]
    if not isinstance(families, list) or not families:
        _reject("causal family package has no fusion family")
    expected_order = sorted(families, key=lambda row: (
        0 if row["family_kind"] == "fusion" else 1,
        "" if row["parent_fusion_presentation"] is None else
        row["parent_fusion_presentation"]["artifact_id"],
        row["attempt_id"],
    ))
    if families != expected_order:
        _reject("causal families are not in canonical order")
    fusion_families = []
    all_presentations = []
    attempts = []
    for family in families:
        _require_keys(family, _FAMILY_FIELDS, "causal family")
        kind = family["family_kind"]
        if kind not in {"fusion", "braiding"}:
            _reject("causal family kind is unsupported")
        if (
                not isinstance(family["attempt_id"], str) or
                _ATTEMPT_ID.fullmatch(family["attempt_id"]) is None or
                not isinstance(family["terminal_manifest_id"], str) or
                _MANIFEST_ID.fullmatch(family["terminal_manifest_id"]) is None):
            _reject("causal family has an invalid physical locator")
        attempts.append(family["attempt_id"])
        _reference(
            family["attempt_terminal"], "family terminal", TERMINAL_SCHEMA)
        presentations = family["presentations"]
        if not isinstance(presentations, list) or presentations != sorted(
                presentations,
                key=lambda row: row["presentation"]["artifact_id"]):
            _reject("family presentations are not in canonical order")
        if (
                (family["terminal_kind"] == "nonempty_solution_family") !=
                bool(presentations) or
                family["terminal_kind"] not in {
                    "nonempty_solution_family", "empty_solution_domain"}):
            _reject("family terminal kind differs from its presentations")
        for row in presentations:
            _require_keys(row, _PRESENTATION_FIELDS, "family presentation")
            _reference(
                row["presentation"], "family presentation artifact",
                NF_SCHEMA if kind == "fusion" else NFR_SCHEMA)
            _reference(
                row["selection_qualification"], "family selection",
                SELECTION_SCHEMA)
            _reference(
                row["verification_receipt"], "family verification receipt",
                RECEIPT_SCHEMA)
            _sorted_references(
                row["origin_artifacts"], "family origin owner set",
                allow_empty=False)
            if any(origin["artifact_schema"] != ORIGIN_SCHEMA
                   for origin in row["origin_artifacts"]):
                _reject("family origin owner set has the wrong profile")
            all_presentations.append(row["presentation"]["artifact_id"])
        _reference(
            family["coverage_receipt"], "family coverage receipt",
            RECEIPT_SCHEMA)
        if kind == "fusion":
            fusion_families.append(family)
            if family["parent_fusion_presentation"] is not None:
                _reject("fusion family acquired a parent presentation")
            if presentations:
                _reference(
                    family["family_quotient_receipt"], "fusion quotient",
                    RECEIPT_SCHEMA)
            elif family["family_quotient_receipt"] is not None:
                _reject("empty fusion family acquired a quotient")
        else:
            _reference(
                family["parent_fusion_presentation"], "braiding parent",
                NF_SCHEMA)
            if family["family_quotient_receipt"] is not None:
                _reject("per-parent R family acquired a local quotient")
    if len(fusion_families) != 1:
        _reject("package does not contain exactly one fusion domain")
    if len(attempts) != len(set(attempts)):
        _reject("package assigns one attempt to multiple families")
    if len(all_presentations) != len(set(all_presentations)):
        _reject("package repeats one presentation across families")
    fusion_rows = fusion_families[0]["presentations"]
    fusion_by_id = {
        row["presentation"]["artifact_id"]: row["presentation"]
        for row in fusion_rows}
    braiding = [row for row in families if row["family_kind"] == "braiding"]
    parents = [row["parent_fusion_presentation"] for row in braiding]
    if (
            {row["artifact_id"] for row in parents} != set(fusion_by_id) or
            len(parents) != len(fusion_by_id) or
            any(fusion_by_id[row["artifact_id"]] != row for row in parents)):
        _reject("braiding families do not partition positive fusion parents")
    braided_count = sum(len(row["presentations"]) for row in braiding)
    if braided_count:
        _reference(
            body["global_joint_quotient_receipt"], "global joint quotient",
            RECEIPT_SCHEMA)
    elif body["global_joint_quotient_receipt"] is not None:
        _reject("empty braided union acquired a global quotient")
    _reference(
        body["terminal_domain_accounting_receipt"], "terminal accounting",
        RECEIPT_SCHEMA)
    index = _sorted_references(
        body["artifact_index"], "package artifact index", allow_empty=False)
    if body["artifact_index_sha256"] != _sha256(_canonical_bytes([
            "autotqft-causal-finite-family-artifact-index@v1", index])):
        _reject("package artifact-index digest changed")
    if (
            body["family_count"] != len(families) or
            body["fusion_presentation_count"] != len(fusion_rows) or
            body["braided_presentation_count"] != braided_count or
            body["empty_family_count"] != sum(
                row["terminal_kind"] == "empty_solution_domain"
                for row in families)):
        _reject("package family accounting changed")
    index_by_id = {row["artifact_id"]: row for row in index}
    for reference in _all_references(families):
        if index_by_id.get(reference["artifact_id"]) != reference:
            _reject("package family role is absent from its artifact index")
    for reference in (
            body["global_joint_quotient_receipt"],
            body["terminal_domain_accounting_receipt"]):
        if reference is not None and index_by_id.get(
                reference["artifact_id"]) != reference:
            _reject("package global role is absent from its artifact index")
    return document


def _read_package(archive_directory, package_id):
    archive = _assert_real_directory(archive_directory, "package archive")
    roots = _assert_real_directory(
        os.path.join(archive, _PACKAGE_ROOT_DIRECTORY),
        "package root directory")
    objects = _assert_real_directory(
        os.path.join(archive, _PACKAGE_OBJECT_DIRECTORY),
        "package object directory")
    if not isinstance(package_id, str) or not package_id.startswith(PACKAGE_PREFIX):
        _reject("causal family package identity is invalid")
    package_raw = _read_regular(
        os.path.join(
            roots, _layout_name("causal-family-package", package_id, ".json")),
        "causal family package root")
    package = _validate_package(_loads_exact(package_raw, "family package root"))
    if package["package_id"] != package_id:
        _reject("package path and internal identity differ")
    references = {
        row["artifact_id"]: row for row in package["body"]["artifact_index"]}
    raw_by_id = {}
    documents = {}
    occurrences = []
    external_references = {}
    for artifact_id in sorted(references):
        raw = _read_regular(
            os.path.join(
                objects,
                _layout_name("causal-family-artifact", artifact_id, ".bin")),
            "causal family package object")
        _reference_matches_raw(
            references[artifact_id], raw, "causal family package object")
        raw_by_id[artifact_id] = raw
        if references[artifact_id]["media_type"] == "application/json":
            # Package evidence includes both canonical scientific documents
            # and exact source bytes whose media type happens to be JSON.
            # With no package-level profile registry, media type alone cannot
            # promote pretty-printed source bytes to the exact-JSON contract.
            # This mirrors the causal collector: only successfully parsed
            # canonical JSON contributes structural reference occurrences;
            # every role document is still required below via _document_for.
            try:
                document = _loads_exact(
                    raw, "causal family package JSON object " + artifact_id)
            except IndependentCausalFiniteFamilyReplayRejected:
                continue
            documents[artifact_id] = document
            for embedded in _all_references(document):
                assigned = references.get(embedded["artifact_id"])
                if assigned is not None and assigned != embedded:
                    _reject("package object has a conflicting embedded reference")
                if assigned is None:
                    prior = external_references.get(embedded["artifact_id"])
                    if prior is not None and prior != embedded:
                        _reject(
                            "package objects disagree on one cross-archive "
                            "reference")
                    external_references[embedded["artifact_id"]] = embedded
                occurrences.append((artifact_id, embedded["artifact_id"]))
    role_ids = {
        reference["artifact_id"]
        for reference in _all_references(package["body"]["families"])}
    for value in (
            package["body"]["global_joint_quotient_receipt"],
            package["body"]["terminal_domain_accounting_receipt"]):
        if value is not None:
            role_ids.add(value["artifact_id"])
    discovered = role_ids | {
        dependency for _owner, dependency in occurrences
        if dependency in references}
    if discovered != set(references):
        _reject(
            "package artifact index is not exactly its causal role/reference "
            "closure")
    return {
        "archive": archive,
        "package": package,
        "package_raw": package_raw,
        "references": references,
        "raw": raw_by_id,
        "documents": documents,
        "reference_occurrence_count": len(occurrences),
        "external_references": external_references,
    }


def _document_for(package_state, reference, label):
    try:
        document = package_state["documents"][reference["artifact_id"]]
        raw = package_state["raw"][reference["artifact_id"]]
    except KeyError as exc:
        raise IndependentCausalFiniteFamilyReplayRejected(
            label + " is absent from the package object store") from exc
    _reference_matches_raw(reference, raw, label)
    return document, raw


def _validate_attempt(package_state, family):
    archive = package_state["archive"]
    attempt_id = family["attempt_id"]
    attempt_directory = _assert_real_directory(
        os.path.join(archive, "attempt-" + _sha256(attempt_id.encode("ascii"))),
        "causal attempt directory")
    terminal_closure = _read_closure(
        os.path.join(attempt_directory, "terminal"),
        family["terminal_manifest_id"], "terminal")
    if len(terminal_closure["roots"]) != 1:
        _reject("terminal archive does not have exactly one root")
    terminal_id = terminal_closure["roots"][0]
    terminal = _validate_terminal(terminal_closure["documents"][terminal_id])
    terminal_raw = terminal_closure["raw"][terminal_id]
    terminal_reference = _reference_for(
        terminal["terminal_id"], TERMINAL_SCHEMA, terminal_raw)
    if terminal_reference != family["attempt_terminal"]:
        _reject("package terminal differs from its physical attempt root")
    terminal_body = terminal["body"]
    if terminal_body["attempt_id"] != attempt_id:
        _reject("terminal archive belongs to another attempt")
    terminal_edges = [{
        "dependent_artifact_id": terminal_id,
        "occurrence": "batch-00000001",
        "role": "batch_root_snapshot",
        "dependency_artifact_id":
            terminal_body["batch_archive_root"]["artifact_id"],
    }, {
        "dependent_artifact_id": terminal_id,
        "occurrence": "intent-00000001",
        "role": "intent_snapshot",
        "dependency_artifact_id": terminal_body["intent_root"]["artifact_id"],
    }]
    _assert_manifest_edges(terminal_closure, terminal_edges, "terminal archive")

    intent_closure = _read_closure(
        os.path.join(attempt_directory, "intent"),
        terminal_body["intent_archive_manifest_id"], "intent")
    if intent_closure["roots"] != [attempt_id]:
        _reject("intent archive root differs from the attempt identity")
    intent = _validate_intent(intent_closure["documents"][attempt_id])
    intent_raw = intent_closure["raw"][attempt_id]
    if (
            intent_raw != terminal_closure["raw"][
                terminal_body["intent_root"]["artifact_id"]] or
            terminal_body["intent_root"] != _reference_for(
                attempt_id, INTENT_SCHEMA, intent_raw)):
        _reject("intent archive differs from the terminal snapshot")
    intent_values = [intent["body"]["request_reference"]]
    intent_values.extend(intent["body"]["input_artifacts"])
    intent_values.extend(
        row["artifact"] for row in intent["body"]["producer_components"])
    upstream = intent["body"]["upstream_parent_binding"]
    if upstream is not None:
        intent_values.extend((
            upstream["parent_attempt_terminal"],
            upstream["parent_selection_qualification"],
        ))
    intent_edges = [{
        "dependent_artifact_id": attempt_id,
        "occurrence": "artifact-%08d" % index,
        "role": "bound_artifact",
        "dependency_artifact_id": reference["artifact_id"],
    } for index, reference in enumerate(intent_values)]
    _assert_manifest_edges(intent_closure, intent_edges, "intent archive")

    batch_closure = _read_closure(
        os.path.join(attempt_directory, "batch"),
        terminal_body["batch_archive_manifest_id"], "batch")
    if len(batch_closure["roots"]) != 1:
        _reject("batch archive does not have exactly one root")
    batch_root_id = batch_closure["roots"][0]
    batch_root = _validate_batch_root(
        batch_closure["documents"][batch_root_id])
    batch_root_raw = batch_closure["raw"][batch_root_id]
    batch_root_reference = _reference_for(
        batch_root_id, BATCH_ROOT_SCHEMA, batch_root_raw)
    if (
            batch_root_reference != terminal_body["batch_archive_root"] or
            batch_root_raw != terminal_closure["raw"][batch_root_id]):
        _reject("batch archive differs from the terminal snapshot")
    batch_edges = [{
        "dependent_artifact_id": batch_root_id,
        "occurrence": "artifact-%08d" % index,
        "role": "archived_artifact",
        "dependency_artifact_id": reference["artifact_id"],
    } for index, reference in enumerate(batch_root["body"]["artifact_index"])]
    _assert_manifest_edges(batch_closure, batch_edges, "batch archive")
    batch_expected_ids = {
        batch_root_id,
        batch_closure["manifest"]["body"]["profile_registry"]["artifact_id"],
        *[row["artifact_id"] for row in batch_root["body"]["artifact_index"]],
    }
    if set(batch_closure["references"]) != batch_expected_ids:
        _reject("batch closure differs from its complete root index")

    root_body = batch_root["body"]
    if (
            root_body["request_reference"] != intent["body"]["request_reference"] or
            root_body["solver_route_profile"] !=
                intent["body"]["solver_route_profile"] or
            terminal_body["request_reference"] !=
                intent["body"]["request_reference"] or
            terminal_body["mode"] != intent["body"]["mode"] or
            terminal_body["solver_route_profile"] !=
                intent["body"]["solver_route_profile"]):
        _reject("attempt intent, terminal, and batch semantics differ")
    expected_mode = "fusion_atlas" if family["family_kind"] == "fusion" else (
        "braiding")
    if terminal_body["mode"] != expected_mode:
        _reject("package family kind differs from its attempt mode")

    v2_reference = root_body["v2_proposal_bundle_reference"]
    v2 = batch_closure["documents"][v2_reference["artifact_id"]]
    v2, invocation = _validate_v2_bundle(v2, v2_reference)
    if (
            invocation["request_reference"] != root_body["request_reference"] or
            invocation["solver_route_profile"] != root_body["solver_route_profile"] or
            invocation["invocation_id"] != root_body["invocation_id"]):
        _reject("batch invocation differs from its root")
    replay_reference = root_body["normal_return_replay_receipt_reference"]
    replay_document = batch_closure["documents"][replay_reference["artifact_id"]]
    _validate_normal_return_replay(
        replay_document, replay_reference, root_body["request_reference"],
        v2_reference, invocation)
    reconstructed_by_origin = {
        row["origin_artifact"]["artifact_id"]: row
        for row in replay_document["body"]["reconstructed_presentations"]}
    proposals = {
        row["proposal_artifact"]["artifact_id"]: row
        for row in v2["body"]["proposals"]}
    packaged = {
        row["presentation"]["artifact_id"]: row
        for row in family["presentations"]}
    if set(proposals) != set(packaged):
        _reject("package presentations differ from the archived returned set")
    root_index = {
        row["artifact_id"]: row for row in root_body["artifact_index"]}
    root_origin_ids = {
        row["artifact_id"] for row in root_body["origin_artifacts"]}
    owner_union = {
        origin_id for proposal in proposals.values()
        for origin_id in proposal["origin_ids"]}
    if owner_union != root_origin_ids:
        _reject("batch root origin set differs from the v2 owner union")
    presentation_receipts = {}
    for proposal_id in sorted(proposals):
        proposal = proposals[proposal_id]
        row = packaged[proposal_id]
        origins = sorted(
            [root_index[origin_id] for origin_id in proposal["origin_ids"]],
            key=lambda reference: reference["artifact_id"])
        if (
                row["presentation"] != proposal["proposal_artifact"] or
                row["origin_artifacts"] != origins):
            _reject("package presentation or complete owner set changed")
        if (
                package_state["raw"][proposal_id] !=
                    batch_closure["raw"][proposal_id] or
                any(package_state["raw"][origin["artifact_id"]] !=
                    batch_closure["raw"][origin["artifact_id"]]
                    for origin in origins)):
            _reject("package presentation/origin bytes differ from the batch")
        for origin in origins:
            origin_id = origin["artifact_id"]
            try:
                reconstructed_row = reconstructed_by_origin[origin_id]
                origin_document = batch_closure["documents"][origin_id]
            except KeyError as exc:
                raise IndependentCausalFiniteFamilyReplayRejected(
                    "archived origin is absent from the independently "
                    "reconstructed normal return") from exc
            _validate_origin(
                origin_document, origin,
                source_lane=package_state["package"]["body"]["source_lane"],
                route=root_body["solver_route_profile"],
                source_mode=v2["body"]["source_mode"],
                input_artifacts=invocation["input_artifacts"],
                producer_return=root_body["producer_return_reference"],
                reconstructed_row=reconstructed_row,
                proposal_reference=proposal["proposal_artifact"])
        expected_selection = _selection_document({
            "root": batch_root,
            "root_reference": batch_root_reference,
            "manifest_id": terminal_body["batch_archive_manifest_id"],
        }, proposal["proposal_artifact"], origins)
        selection, selection_raw = _document_for(
            package_state, row["selection_qualification"],
            "package selection qualification")
        if selection != expected_selection or selection_raw != _canonical_bytes(
                expected_selection):
            _reject("package selection differs from independent owner derivation")
        receipt, _raw = _document_for(
            package_state, row["verification_receipt"],
            "package object verification receipt")
        expected_role = "primary_exact" if family["family_kind"] == "fusion" \
            else "dependent_exact"
        _validate_positive_receipt(
            receipt, row["verification_receipt"], expected_role,
            "one_closed_presentation", row["presentation"])
        presentation_receipts[proposal_id] = receipt
    physical_references = {}
    for closure in (terminal_closure, intent_closure, batch_closure):
        for artifact_id, reference in closure["references"].items():
            prior = physical_references.get(artifact_id)
            if prior is not None and prior != reference:
                _reject("one causal attempt archive disagrees on a reference")
            physical_references[artifact_id] = reference
    return {
        "family": family,
        "terminal": terminal,
        "intent": intent,
        "batch_root": batch_root,
        "v2": v2,
        "presentation_receipts": presentation_receipts,
        "archive_manifest_count": 3,
        "archive_artifact_count": (
            terminal_closure["artifact_count"] +
            intent_closure["artifact_count"] +
            batch_closure["artifact_count"]),
        "physical_references": physical_references,
    }


def _validate_receipt_dag(package_state, attempt_states):
    package = package_state["package"]
    fusion_states = [
        state for state in attempt_states
        if state["family"]["family_kind"] == "fusion"]
    if len(fusion_states) != 1:
        _reject("independent receipt replay lacks one fusion family")
    fusion = fusion_states[0]
    f_receipts = {
        proposal_id: receipt["receipt_id"]
        for proposal_id, receipt in fusion["presentation_receipts"].items()}
    for receipt in fusion["presentation_receipts"].values():
        if receipt["body"]["parent_receipt_ids"]:
            _reject("fusion object receipt acquired parent dependencies")
    f_family = fusion["family"]
    f_coverage, _raw = _document_for(
        package_state, f_family["coverage_receipt"], "fusion C8 receipt")
    _validate_positive_receipt(
        f_coverage, f_family["coverage_receipt"],
        "set_certificate_exact_replay",
        "declared_solution_family" if f_family["presentations"] else
        "declared_empty_locus")
    if set(f_coverage["body"]["parent_receipt_ids"]) != set(f_receipts.values()):
        _reject("fusion coverage receipt changed its object-receipt parents")
    if f_family["family_quotient_receipt"] is not None:
        f_quotient, _raw = _document_for(
            package_state, f_family["family_quotient_receipt"],
            "fusion quotient receipt")
        _validate_positive_receipt(
            f_quotient, f_family["family_quotient_receipt"],
            "equivalence_certificate_exact_replay",
            "global_presentation_quotient")
        if set(f_quotient["body"]["parent_receipt_ids"]) != {
                f_coverage["receipt_id"], *f_receipts.values()}:
            _reject("fusion quotient receipt changed its complete parent set")

    r_coverage_ids = set()
    r_object_ids = set()
    for state in attempt_states:
        family = state["family"]
        if family["family_kind"] != "braiding":
            continue
        parent_id = family["parent_fusion_presentation"]["artifact_id"]
        parent_receipt_id = f_receipts[parent_id]
        upstream = state["intent"]["body"]["upstream_parent_binding"]
        f_row = next(
            row for row in f_family["presentations"]
            if row["presentation"]["artifact_id"] == parent_id)
        if (
                upstream["parent_attempt_id"] != f_family["attempt_id"] or
                upstream["parent_attempt_terminal"] !=
                    f_family["attempt_terminal"] or
                upstream["parent_selection_qualification"] !=
                    f_row["selection_qualification"] or
                upstream["parent_presentation"] != f_row["presentation"] or
                upstream["positive_parent_receipt"] !=
                    f_row["verification_receipt"]):
            _reject("braiding attempt changed its causal fusion-parent link")
        child_ids = set()
        for receipt in state["presentation_receipts"].values():
            if receipt["body"]["parent_receipt_ids"] != [parent_receipt_id]:
                _reject("braided child receipt changed its exact F parent")
            child_ids.add(receipt["receipt_id"])
        r_object_ids.update(child_ids)
        coverage, _raw = _document_for(
            package_state, family["coverage_receipt"], "braiding C8 receipt")
        _validate_positive_receipt(
            coverage, family["coverage_receipt"],
            "set_certificate_exact_replay",
            "declared_solution_family" if family["presentations"] else
            "declared_empty_locus")
        expected_parents = child_ids | ({parent_receipt_id}
            if family["presentations"] else set())
        if set(coverage["body"]["parent_receipt_ids"]) != expected_parents:
            _reject("braiding coverage receipt changed its complete parent set")
        r_coverage_ids.add(coverage["receipt_id"])

    global_reference = package["body"]["global_joint_quotient_receipt"]
    global_receipt_id = None
    if global_reference is not None:
        global_receipt, _raw = _document_for(
            package_state, global_reference, "global joint quotient receipt")
        _validate_positive_receipt(
            global_receipt, global_reference,
            "equivalence_certificate_exact_replay",
            "global_presentation_quotient")
        expected = r_coverage_ids | r_object_ids | set(f_receipts.values())
        if set(global_receipt["body"]["parent_receipt_ids"]) != expected:
            _reject("global joint quotient changed its complete parent set")
        global_receipt_id = global_receipt["receipt_id"]

    accounting_reference = package["body"][
        "terminal_domain_accounting_receipt"]
    accounting, _raw = _document_for(
        package_state, accounting_reference, "terminal accounting receipt")
    _validate_positive_receipt(
        accounting, accounting_reference, "set_certificate_exact_replay",
        "family_materialization_accounting")
    expected_accounting = set(f_receipts.values()) | r_coverage_ids
    if global_receipt_id is not None:
        expected_accounting.add(global_receipt_id)
    if set(accounting["body"]["parent_receipt_ids"]) != expected_accounting:
        _reject("terminal accounting receipt changed its complete parent set")


def _build_replay_receipt(package_state, attempt_states):
    package = package_state["package"]
    try:
        implementation_raw = _read_regular(
            os.path.abspath(__file__), "independent replay implementation")
    except OSError as exc:
        raise IndependentCausalFiniteFamilyReplayRejected(
            "independent replay implementation bytes are unavailable") from exc
    archive_artifact_ids = {
        artifact_id for state in attempt_states
        for artifact_id in state["physical_references"]}
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": REPLAY_AUTHORITY,
        "package_id": package["package_id"],
        "package_sha256": _sha256(package_state["package_raw"]),
        "source_lane": package["body"]["source_lane"],
        "family_count": package["body"]["family_count"],
        "fusion_presentation_count":
            package["body"]["fusion_presentation_count"],
        "braided_presentation_count":
            package["body"]["braided_presentation_count"],
        "empty_family_count": package["body"]["empty_family_count"],
        "package_artifact_count": len(package_state["references"]),
        "package_reference_occurrence_count":
            package_state["reference_occurrence_count"],
        "package_cross_archive_reference_count":
            len(package_state["external_references"]),
        "attempt_count": len(attempt_states),
        "archive_manifest_count": sum(
            state["archive_manifest_count"] for state in attempt_states),
        "archive_artifact_occurrence_count": sum(
            state["archive_artifact_count"] for state in attempt_states),
        "archive_unique_artifact_count": len(archive_artifact_ids),
        "implementation_profile":
            "python-stdlib-only-fresh-process-independent-reader@v1",
        "implementation_byte_count": len(implementation_raw),
        "implementation_sha256": _sha256(implementation_raw),
        **{field: True for field in _REPLAY_TRUE_FIELDS},
        **{field: False for field in _REPLAY_FALSE_FIELDS},
    }
    return {
        "schema": REPLAY_SCHEMA,
        "receipt_id": _document_id(
            REPLAY_PREFIX, REPLAY_TAG, REPLAY_SCHEMA, body),
        "body": body,
    }


def validate_replay_receipt(document, package_document=None):
    _require_keys(document, {"schema", "receipt_id", "body"}, "replay receipt")
    body = _require_keys(document["body"], _REPLAY_BODY_FIELDS, "replay body")
    if (
            document["schema"] != REPLAY_SCHEMA or
            document["receipt_id"] != _document_id(
                REPLAY_PREFIX, REPLAY_TAG, REPLAY_SCHEMA, body) or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != REPLAY_AUTHORITY or
            body["implementation_profile"] !=
                "python-stdlib-only-fresh-process-independent-reader@v1" or
            any(body[field] is not True for field in _REPLAY_TRUE_FIELDS) or
            any(body[field] is not False for field in _REPLAY_FALSE_FIELDS)):
        _reject("independent physical replay receipt changed its claim boundary")
    count_fields = (
        "family_count", "fusion_presentation_count",
        "braided_presentation_count", "empty_family_count",
        "package_artifact_count", "package_reference_occurrence_count",
        "package_cross_archive_reference_count", "attempt_count",
        "archive_manifest_count", "archive_artifact_occurrence_count",
        "archive_unique_artifact_count",
        "implementation_byte_count",
    )
    if any(
            isinstance(body[field], bool) or not isinstance(body[field], int) or
            body[field] < 0 for field in count_fields):
        _reject("independent replay receipt has an invalid count")
    if (
            body["family_count"] <= 0 or body["attempt_count"] !=
                body["family_count"] or
            body["archive_manifest_count"] != 3 * body["attempt_count"] or
            body["archive_unique_artifact_count"] >
                body["archive_artifact_occurrence_count"] or
            body["package_cross_archive_reference_count"] >
                body["package_reference_occurrence_count"] or
            body["implementation_byte_count"] <= 0 or
            _SHA256.fullmatch(body["implementation_sha256"]) is None or
            _SHA256.fullmatch(body["package_sha256"]) is None):
        _reject("independent replay receipt accounting changed")
    if package_document is not None:
        package = _validate_package(package_document)
        package_body = package["body"]
        if (
                body["package_id"] != package["package_id"] or
                body["source_lane"] != package_body["source_lane"] or
                body["family_count"] != package_body["family_count"] or
                body["fusion_presentation_count"] !=
                    package_body["fusion_presentation_count"] or
                body["braided_presentation_count"] !=
                    package_body["braided_presentation_count"] or
                body["empty_family_count"] !=
                    package_body["empty_family_count"] or
                body["package_artifact_count"] !=
                    len(package_body["artifact_index"])):
            _reject("independent replay receipt differs from its package")
    return document


def loads_replay_receipt(raw, package_document=None):
    return validate_replay_receipt(
        _loads_exact(raw, "independent replay receipt"),
        package_document=package_document)


def replay(archive_directory, package_id):
    package_state = _read_package(archive_directory, package_id)
    package = package_state["package"]
    if package["body"]["source_lane"] != "category_coordinates":
        _reject(
            "this replay version has no independent symmetry-attempt reader; "
            "no scientific verdict was emitted")
    attempt_states = [
        _validate_attempt(package_state, family)
        for family in package["body"]["families"]]
    physical_references = {}
    for state in attempt_states:
        for artifact_id, reference in state["physical_references"].items():
            prior = physical_references.get(artifact_id)
            if prior is not None and prior != reference:
                _reject("physical attempt archives disagree on one reference")
            physical_references[artifact_id] = reference
    for artifact_id, reference in package_state["external_references"].items():
        if physical_references.get(artifact_id) != reference:
            _reject(
                "package cross-archive reference does not resolve exactly in "
                "the independently replayed attempts")
    _validate_receipt_dag(package_state, attempt_states)
    receipt = _build_replay_receipt(package_state, attempt_states)
    return validate_replay_receipt(receipt, package_document=package)


def _write_new(path, raw):
    absolute = os.path.abspath(path)
    parent = _assert_real_directory(os.path.dirname(absolute), "receipt parent")
    if os.path.dirname(absolute) != parent or os.path.lexists(absolute):
        _reject("independent replay output must be absent under a real directory")
    try:
        with open(absolute, "xb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
    except OSError as exc:
        raise IndependentCausalFiniteFamilyReplayRejected(
            "independent replay receipt could not be published") from exc


def main():
    parser = argparse.ArgumentParser(
        description="independently replay one physical causal family package")
    parser.add_argument("--archive-directory", required=True)
    parser.add_argument("--package-id", required=True)
    parser.add_argument("--output", required=True)
    arguments = parser.parse_args()
    receipt = replay(arguments.archive_directory, arguments.package_id)
    _write_new(arguments.output, _canonical_bytes(receipt))
    print(receipt["receipt_id"], flush=True)


if __name__ == "__main__":
    try:
        main()
    except IndependentCausalFiniteFamilyReplayRejected as exc:
        print("INDEPENDENT_PHYSICAL_REPLAY_REJECTED: " + str(exc), file=sys.stderr)
        raise SystemExit(2)
