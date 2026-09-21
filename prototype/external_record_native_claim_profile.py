"""Exact AnyonWiki source records, without a second declaration/ID graph.

The source-specific primary and independent adapters own scientific meaning.
This module checks their transport and field accounting, not source truth,
category validity, reproduction, identity or external-error authority. Original
source bytes remain content-bound; fields and assertions use source-local
keys. Historical generic native profiles use their producing Git revisions.
"""

import hashlib
import re

from autotqft.evidence import exact_json as CI


SCHEMA = "anyonwiki-source-record@v1"
AUTHORITY = "source_projection_only_no_validity_reproduction_mapping_error_or_admission"
_ARTIFACT_PROTOCOL = "autotqft-external-native-artifact-reference@v1"
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class NativeClaimProfileRejected(ValueError):
    """A source record or its exact input bytes are malformed."""


def _domain_digest(protocol, payload):
    return hashlib.sha256(CI.canonical_bytes([protocol, payload])).hexdigest()


def artifact_reference(artifact_schema, raw, *, media_type="application/json"):
    """Bind original source bytes; also used by the exact N/FP consumers."""
    if not isinstance(raw, bytes):
        raise NativeClaimProfileRejected("artifact content is not frozen bytes")
    if (
            not isinstance(artifact_schema, str) or not artifact_schema or
            not isinstance(media_type, str) or not media_type):
        raise NativeClaimProfileRejected("artifact type metadata is invalid")
    payload = {
        "artifact_schema": artifact_schema, "byte_count": len(raw),
        "media_type": media_type, "sha256": hashlib.sha256(raw).hexdigest(),
    }
    return {
        "artifact_id": "external-native-artifact-sha256-" +
                       _domain_digest(_ARTIFACT_PROTOCOL, payload),
        **payload,
    }


def _validate_artifact_reference(reference):
    required = {"artifact_id", "artifact_schema", "byte_count", "media_type", "sha256"}
    if not isinstance(reference, dict) or set(reference) != required:
        raise NativeClaimProfileRejected("artifact reference shape changed")
    if (
            not isinstance(reference["artifact_schema"], str) or
            not reference["artifact_schema"] or
            not isinstance(reference["media_type"], str) or
            not reference["media_type"] or
            type(reference["byte_count"]) is not int or
            reference["byte_count"] < 0 or
            not isinstance(reference["sha256"], str) or
            _SHA256.fullmatch(reference["sha256"]) is None):
        raise NativeClaimProfileRejected("artifact reference metadata is invalid")
    payload = {key: reference[key] for key in required - {"artifact_id"}}
    if reference["artifact_id"] != "external-native-artifact-sha256-" + (
            _domain_digest(_ARTIFACT_PROTOCOL, payload)):
        raise NativeClaimProfileRejected("artifact identity does not bind its exact metadata")
    return reference


def build_source_occurrence(record_id, source_snapshot, source_record):
    return {
        "source_id": "anyonwiki", "source_local_occurrence_id": record_id,
        "locator": {"locator_kind": "SOURCE_LOCAL_LOGICAL_KEY",
                    "value": "records/" + record_id.replace(":", "/")},
        "source_snapshot": source_snapshot, "source_record": source_record,
    }


def build_raw_field(key, raw_item_id, locator, reference):
    return {
        "source_field_occurrence_key": key, "raw_item_id": raw_item_id,
        "field_locator": {"locator_profile": "source-specific-logical-key@v1",
                          "value": locator},
        "raw_field_artifact": reference,
    }


def explicit_profiles(state, profile_ids=()):
    return {"state": state, "profile_ids": sorted(profile_ids)}


def build_assertion_item(
        native_item_key, source_field_occurrence_keys, raw_field_keys, *,
        assertion_profile, assertion_payload, subject_level, source_subject_key,
        epistemic_qualifier, conventions, units, coordinate_ordering, comparison_mode):
    return {
        "native_item_key": native_item_key, "item_kind": "SCIENTIFIC_ASSERTION",
        "source_field_occurrence_keys": sorted(source_field_occurrence_keys),
        "raw_field_keys": sorted(raw_field_keys),
        "assertion": {
            "assertion_profile": assertion_profile, "assertion_payload": assertion_payload,
            "subject": {"subject_level": subject_level, "source_subject_key": source_subject_key},
            "epistemic_qualifier": epistemic_qualifier, "conventions": conventions,
            "units": units, "coordinate_ordering": coordinate_ordering,
            "comparison_mode": comparison_mode,
        },
    }


def build_non_assertion_item(
        native_item_key, item_kind, source_field_occurrence_keys, raw_field_keys, *,
        detail_profile):
    return {
        "native_item_key": native_item_key, "item_kind": item_kind,
        "source_field_occurrence_keys": sorted(source_field_occurrence_keys),
        "raw_field_keys": sorted(raw_field_keys),
        "non_assertion": {"state": item_kind, "detail_profile": detail_profile,
                          "evidence_artifacts": []},
    }


def build_profile(*, source_occurrence, bindings, raw_fields, items):
    """Build an untrusted source record, not a proof or category object."""
    return {
        "schema": SCHEMA,
        "body": {
            "authority": AUTHORITY, "source_occurrence": source_occurrence,
            "bindings": bindings,
            "raw_fields": sorted(raw_fields, key=lambda row: row["source_field_occurrence_key"]),
            "items": sorted(items, key=lambda row: row["native_item_key"]),
        },
    }


def _keys(rows, key):
    values = [row[key] for row in rows]
    if (not all(isinstance(value, str) and value for value in values) or
            values != sorted(set(values))):
        raise NativeClaimProfileRejected("source-local keys are aliased or unordered")
    return values


def validate_profile(document):
    """Check exact transport/accounting; only independent replay checks meaning."""
    try:
        CI.canonical_bytes(document)
        if set(document) != {"schema", "body"} or document["schema"] != SCHEMA:
            raise ValueError("not a current source record")
        body = document["body"]
        if (set(body) != {"authority", "source_occurrence", "bindings", "raw_fields", "items"}
                or body["authority"] != AUTHORITY):
            raise ValueError("source record authority or fields changed")
        occurrence = body["source_occurrence"]
        record_id = occurrence["source_local_occurrence_id"]
        if not isinstance(record_id, str) or not record_id.startswith("anyonwiki:"):
            raise ValueError("invalid source-local record")
        if occurrence != build_source_occurrence(
                record_id, occurrence["source_snapshot"], occurrence["source_record"]):
            raise ValueError("source occurrence differs from its local key")
        if set(body["bindings"]) != {"parse_envelope", "source_schema", "semantic_profile"}:
            raise ValueError("source interpretation bindings changed")
        fields, items = body["raw_fields"], body["items"]
        if not isinstance(fields, list) or not isinstance(items, list) or not items:
            raise ValueError("source field/item inventory is not a list")
        field_keys = _keys(fields, "source_field_occurrence_key")
        _keys(items, "native_item_key")
        locators = set()
        for field in fields:
            if set(field) != {"source_field_occurrence_key", "raw_item_id", "field_locator", "raw_field_artifact"}:
                raise ValueError("source field shape changed")
            if not isinstance(field["raw_item_id"], str) or not field["raw_item_id"]:
                raise ValueError("source item key is absent")
            locator = field["field_locator"]
            if (set(locator) != {"locator_profile", "value"} or
                    locator["locator_profile"] != "source-specific-logical-key@v1" or
                    not isinstance(locator["value"], str) or not locator["value"]):
                raise ValueError("source field locator changed")
            identity = (field["raw_item_id"], locator["value"])
            if identity in locators:
                raise ValueError("source field locator is aliased")
            locators.add(identity)
        referenced = []
        for item in items:
            kind = item["item_kind"]
            present = kind in {"SCIENTIFIC_ASSERTION", "SOURCE_METADATA_NONASSERTION"}
            if not present and kind != "SOURCE_FIELD_ABSENT":
                raise ValueError("unsupported source item kind")
            payload_key = "assertion" if kind == "SCIENTIFIC_ASSERTION" else "non_assertion"
            if set(item) != {"native_item_key", "item_kind", "source_field_occurrence_keys", "raw_field_keys", payload_key}:
                raise ValueError("source item shape changed")
            source_keys, raw_keys = item["source_field_occurrence_keys"], item["raw_field_keys"]
            for values in (source_keys, raw_keys):
                if (not isinstance(values, list) or
                        not all(isinstance(value, str) and value for value in values) or
                        values != sorted(set(values))):
                    raise ValueError("source item keys are aliased or unordered")
            if not source_keys or bool(raw_keys) != present or (present and source_keys != raw_keys):
                raise ValueError("present/absent source field accounting differs")
            referenced.extend(raw_keys)
            if kind != "SCIENTIFIC_ASSERTION":
                payload = item[payload_key]
                if (set(payload) != {"state", "detail_profile", "evidence_artifacts"} or
                        payload["state"] != kind or payload["evidence_artifacts"] != [] or
                        not isinstance(payload["detail_profile"], str) or not payload["detail_profile"]):
                    raise ValueError("source non-assertion state changed")
        if sorted(referenced) != field_keys:
            raise ValueError("raw source fields are not accounted exactly once")
        for reference in _artifact_references(document):
            _validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise NativeClaimProfileRejected("source record contract failed: " + str(exc)) from exc
    return document


def _artifact_references(document):
    body = document["body"]
    occurrence = body["source_occurrence"]
    references = [occurrence["source_snapshot"], occurrence["source_record"],
                  *body["bindings"].values()]
    references.extend(field["raw_field_artifact"] for field in body["raw_fields"])
    references.extend(item["assertion"]["assertion_payload"] for item in body["items"]
                      if item["item_kind"] == "SCIENTIFIC_ASSERTION")
    return references


def validate_artifact_closure(document, artifact_bytes_by_id):
    """Check one closed input map once at the owning operation boundary."""
    validate_profile(document)
    if not isinstance(artifact_bytes_by_id, dict):
        raise NativeClaimProfileRejected("artifact closure is not an exact byte map")
    references = {}
    for reference in _artifact_references(document):
        prior = references.setdefault(reference["artifact_id"], reference)
        if prior != reference:
            raise NativeClaimProfileRejected("artifact identity aliases unequal metadata")
    if set(artifact_bytes_by_id) != set(references):
        raise NativeClaimProfileRejected("artifact closure omits or adds source bytes")
    for artifact_id, reference in references.items():
        if artifact_reference(reference["artifact_schema"], artifact_bytes_by_id[artifact_id],
                              media_type=reference["media_type"]) != reference:
            raise NativeClaimProfileRejected("artifact bytes differ from their reference")
    return document


def loads_exact_profile(raw_bytes):
    """Decode canonical source-record bytes; the owner checks their closure."""
    try:
        return CI.loads_canonical_document(raw_bytes, "source record")
    except (TypeError, ValueError) as exc:
        raise NativeClaimProfileRejected("source record is not canonical exact JSON") from exc
