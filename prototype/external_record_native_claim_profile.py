"""Proposal-only native scientific-claim inventory for one external record.

This is the first, deliberately non-authoritative surface of ADR 0031 D2.  It
content-binds one pinned source occurrence, a caller-declared interpretation
stack, every raw field selected by that stack, and an exactly-once inventory of
scientific assertions and explicit non-assertions.  It does not compare a
product object, reproduce an assertion, identify a category, adjudicate an
external error, admit a claim, or write scientific state.

The internal item accounting is mechanically exact, including equality between
the adapter-declared source-field occurrence universe and the union named by
all items.  Completeness relative to the source is still a proposition of the
bound source adapter and semantic profile; a later independent source replay
must establish it.  Declarations about deterministic operation, source
derivation, or product blindness are likewise adapter declarations, not
authenticated facts or authority.
"""

import hashlib
import ipaddress
import os
import posixpath
import re
import unicodedata
import urllib.parse

import jsonschema

from autotqft.evidence import exact_json as CI


SCHEMA = "external-record-native-claim-profile@v1-candidate"
AUTHORITY = (
    "untrusted_external_record_native_claim_profile_proposal_no_reproduction_"
    "no_mapping_no_external_error_no_admission_no_writer_no_product")
PROFILE_STATE = (
    "SOURCE_ADAPTER_PROPOSAL_PENDING_INDEPENDENT_SOURCE_REPLAY")
CANONICALIZER = "autotqft-exact-json@v1"
DIGEST_ALGORITHM = "sha256"

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "external_record_native_claim_profile_v1_candidate.schema.json")

_ARTIFACT_PROTOCOL = "autotqft-external-native-artifact-reference@v1"
_SOURCE_OCCURRENCE_PROTOCOL = (
    "autotqft-external-native-source-occurrence@v1")
_RAW_FIELD_PROTOCOL = "autotqft-external-native-raw-field@v1"
_ITEM_PROTOCOL = "autotqft-external-native-profile-item@v1"
_PROFILE_PROTOCOL = "autotqft-external-record-native-claim-profile@v1"
_BINDING_PROTOCOL = "autotqft-external-native-binding-closure@v2"

_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_PROFILE = re.compile(r"^[a-z0-9][a-z0-9._/-]*@v[0-9]+(?:-candidate)?$")
_SOURCE_LOCAL_OCCURRENCE_SEGMENT = re.compile(
    r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

_SOURCE_IDS = {"anyonwiki", "gannon_hoehn", "kac"}
_BINDING_ROLES = (
    "parse_envelope",
    "source_schema",
    "source_adapter",
    "semantic_profile",
)
_SOURCE_LOCATOR_KINDS = {
    "SOURCE_RELATIVE_POSIX_PATH",
    "PUBLIC_HTTPS_URL",
    "SOURCE_LOCAL_LOGICAL_KEY",
}
_FIELD_LOCATOR_PROFILES = {
    "json-pointer@v1",
    "source-specific-logical-key@v1",
}
_DNS_LABEL = re.compile(
    r"^(?:[a-z0-9]|[a-z0-9][a-z0-9-]{0,61}[a-z0-9])$")
_PERCENT_ESCAPE = re.compile(r"%[0-9A-F]{2}")
_CREDENTIAL_QUERY_KEYS = {
    "access_token", "api_key", "apikey", "auth", "authorization",
    "credential", "password", "signature", "signed", "token",
}
_RAW_FIELDS_FORBIDDEN = "FORBIDDEN"
_RAW_FIELDS_REQUIRED = "REQUIRED"
_RAW_FIELDS_OPTIONAL = "OPTIONAL"

# This is an exhaustive semantic registry, not merely a list of accepted
# strings.  Adding a new non-assertion kind therefore requires an explicit
# decision about present-raw-field and raw-free-evidence semantics; an adjacent
# kind cannot silently inherit a permissive default branch.
_NON_ASSERTION_KIND_RULES = {
    "SOURCE_FIELD_ABSENT": {
        "raw_field_policy": _RAW_FIELDS_FORBIDDEN,
        "raw_free_evidence_required": False,
    },
    # A versioned finite query may deliberately omit a field that the source
    # program could otherwise compute.  This is scientifically different from
    # observing that a requested field is absent, and it must survive native-
    # profile reproduction as its own source state.
    "SOURCE_NOT_REQUESTED": {
        "raw_field_policy": _RAW_FIELDS_FORBIDDEN,
        "raw_free_evidence_required": False,
    },
    "SOURCE_PARSE_UNRESOLVED": {
        "raw_field_policy": _RAW_FIELDS_OPTIONAL,
        "raw_free_evidence_required": True,
    },
    "SOURCE_LOCATOR_UNAVAILABLE": {
        "raw_field_policy": _RAW_FIELDS_FORBIDDEN,
        "raw_free_evidence_required": False,
    },
    "SOURCE_INTEGRITY_RESIDUAL": {
        "raw_field_policy": _RAW_FIELDS_OPTIONAL,
        "raw_free_evidence_required": True,
    },
    # The source displays a present value, but the bound source documentation
    # does not authenticate the scientific proposition or polarity encoded by
    # that value.  Preserve the raw field without promoting it to an assertion.
    "SOURCE_SEMANTICS_UNRESOLVED": {
        "raw_field_policy": _RAW_FIELDS_REQUIRED,
        "raw_free_evidence_required": False,
    },
    "SOURCE_METADATA_NONASSERTION": {
        "raw_field_policy": _RAW_FIELDS_REQUIRED,
        "raw_free_evidence_required": False,
    },
}
_NON_ASSERTION_KINDS = frozenset(_NON_ASSERTION_KIND_RULES)
_COMPARISON_MODES = {
    "EXACT_EQUALITY_REQUIRED",
    "PRECISION_CERTIFIED_AGREEMENT_REQUIRED",
}


class NativeClaimProfileRejected(ValueError):
    """The proposal is malformed or its exact internal accounting is stale."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _domain_digest(protocol, payload):
    return _sha256(CI.canonical_bytes([protocol, payload]))


def _schema():
    return CI.loads_exact_json(open(SCHEMA_PATH, encoding="utf-8").read())


def artifact_reference(artifact_schema, raw, *, media_type="application/json"):
    """Mint a portable exact-byte reference for one source-side artifact."""
    if not isinstance(raw, bytes):
        raise NativeClaimProfileRejected("artifact content is not frozen bytes")
    if (
            not isinstance(artifact_schema, str) or not artifact_schema or
            not isinstance(media_type, str) or not media_type):
        raise NativeClaimProfileRejected("artifact type metadata is invalid")
    digest = _sha256(raw)
    payload = {
        "artifact_schema": artifact_schema,
        "byte_count": len(raw),
        "media_type": media_type,
        "sha256": digest,
    }
    return {
        "artifact_id": "external-native-artifact-sha256-" +
                       _domain_digest(_ARTIFACT_PROTOCOL, payload),
        **payload,
    }


def _validate_artifact_reference(reference):
    if not isinstance(reference, dict):
        raise NativeClaimProfileRejected("artifact reference is not an object")
    required = {
        "artifact_id", "artifact_schema", "byte_count", "media_type", "sha256",
    }
    if set(reference) != required:
        raise NativeClaimProfileRejected("artifact reference shape changed")
    if (
            not isinstance(reference["artifact_schema"], str) or
            not reference["artifact_schema"] or
            not isinstance(reference["media_type"], str) or
            not reference["media_type"] or
            isinstance(reference["byte_count"], bool) or
            not isinstance(reference["byte_count"], int) or
            reference["byte_count"] < 0 or
            not isinstance(reference["sha256"], str) or
            _SHA256.fullmatch(reference["sha256"]) is None):
        raise NativeClaimProfileRejected("artifact reference metadata is invalid")
    payload = {
        "artifact_schema": reference["artifact_schema"],
        "byte_count": reference["byte_count"],
        "media_type": reference["media_type"],
        "sha256": reference["sha256"],
    }
    expected = "external-native-artifact-sha256-" + _domain_digest(
        _ARTIFACT_PROTOCOL, payload)
    if reference["artifact_id"] != expected:
        raise NativeClaimProfileRejected(
            "artifact identity does not bind its exact metadata")
    return reference


def _validate_portable_text(value, label, *, nonempty=True):
    if (
            not isinstance(value, str) or
            (nonempty and not value) or
            value != unicodedata.normalize("NFC", value) or
            any(ord(character) < 32 or ord(character) == 127
                for character in value)):
        raise NativeClaimProfileRejected(label + " is not portable text")
    return value


def _validate_logical_key(value, label):
    _validate_portable_text(value, label)
    if (
            "\\" in value or value.startswith("/") or value.endswith("/") or
            any(character.isspace() for character in value) or
            any(part in {"", ".", ".."} for part in value.split("/"))):
        raise NativeClaimProfileRejected(label + " is not a source-local key")
    return value


def _validate_source_local_occurrence_id(source_id, value):
    """Require a source-namespaced logical ID, never a locator or URI."""
    _validate_portable_text(value, "source-local occurrence ID")
    prefix = source_id + ":"
    if not value.startswith(prefix):
        raise NativeClaimProfileRejected(
            "source-local occurrence ID is outside its source namespace")
    segments = value[len(prefix):].split(":")
    if (
            not segments or
            any(_SOURCE_LOCAL_OCCURRENCE_SEGMENT.fullmatch(segment) is None
                for segment in segments)):
        raise NativeClaimProfileRejected(
            "source-local occurrence ID is not a logical identifier")
    return value


def _validate_source_relative_posix_path(value):
    _validate_portable_text(value, "source-relative POSIX locator")
    if (
            value.startswith("/") or "\\" in value or
            re.match(r"^[A-Za-z]:", value) is not None or
            posixpath.normpath(value) != value or
            any(part in {"", ".", ".."} for part in value.split("/"))):
        raise NativeClaimProfileRejected(
            "source locator is not a canonical source-relative POSIX path")


def _validate_public_https_url(value):
    _validate_portable_text(value, "public HTTPS locator")
    if "\\" in value or any(character.isspace() for character in value):
        raise NativeClaimProfileRejected("public HTTPS locator is not portable")
    try:
        parsed = urllib.parse.urlsplit(value)
        port = parsed.port
    except ValueError as exc:
        raise NativeClaimProfileRejected(
            "public HTTPS locator is malformed") from exc
    if (
            parsed.scheme != "https" or not parsed.netloc or
            parsed.username is not None or parsed.password is not None or
            parsed.hostname is None):
        raise NativeClaimProfileRejected(
            "source URL must be credential-free public HTTPS")
    hostname = parsed.hostname
    if hostname != hostname.lower():
        raise NativeClaimProfileRejected(
            "public HTTPS hostname is not canonical lowercase")
    try:
        address = ipaddress.ip_address(hostname)
    except ValueError:
        try:
            hostname.encode("ascii")
        except UnicodeEncodeError as exc:
            raise NativeClaimProfileRejected(
                "public HTTPS hostname must use portable ASCII/IDNA form") from exc
        labels = hostname.rstrip(".").split(".")
        if (
                hostname.endswith(".") or len(labels) < 2 or
                any(_DNS_LABEL.fullmatch(label) is None for label in labels) or
                hostname.endswith((".local", ".localhost", ".internal"))):
            raise NativeClaimProfileRejected(
                "source URL hostname is not a public DNS name")
    else:
        if not address.is_global:
            raise NativeClaimProfileRejected(
                "source URL address is not publicly routable")
    if port is not None and not 1 <= port <= 65535:
        raise NativeClaimProfileRejected("public HTTPS URL port is invalid")
    decoded_path = urllib.parse.unquote(parsed.path)
    if (
            "\\" in decoded_path or
            any(part in {".", ".."} for part in decoded_path.split("/"))):
        raise NativeClaimProfileRejected(
            "public HTTPS locator contains path traversal")
    for match in re.finditer("%", value):
        if _PERCENT_ESCAPE.fullmatch(value[match.start():match.start() + 3]) is None:
            raise NativeClaimProfileRejected(
                "public HTTPS locator has a noncanonical percent escape")
    for key, _unused_value in urllib.parse.parse_qsl(
            parsed.query, keep_blank_values=True):
        normalized_key = key.lower().replace("-", "_")
        if (
                normalized_key in _CREDENTIAL_QUERY_KEYS or
                normalized_key.startswith("x_amz_") or
                normalized_key.startswith("x_goog_")):
            raise NativeClaimProfileRejected(
                "source URL contains a credential-bearing query parameter")


def build_source_locator(locator_kind, value):
    """Build one typed, portable source-occurrence locator."""
    locator = {"locator_kind": locator_kind, "value": value}
    _validate_source_locator(locator)
    return locator


def _validate_source_locator(locator):
    if (
            not isinstance(locator, dict) or
            set(locator) != {"locator_kind", "value"} or
            locator.get("locator_kind") not in _SOURCE_LOCATOR_KINDS):
        raise NativeClaimProfileRejected("source locator type is not registered")
    kind = locator["locator_kind"]
    value = locator["value"]
    if kind == "SOURCE_RELATIVE_POSIX_PATH":
        _validate_source_relative_posix_path(value)
    elif kind == "PUBLIC_HTTPS_URL":
        _validate_public_https_url(value)
    else:
        _validate_logical_key(value, "source-local logical locator")
    return locator


def build_field_locator(locator_profile, value):
    """Build one field locator under a registered interpretation profile."""
    locator = {"locator_profile": locator_profile, "value": value}
    _validate_field_locator(locator)
    return locator


def _validate_field_locator(locator):
    if (
            not isinstance(locator, dict) or
            set(locator) != {"locator_profile", "value"} or
            locator.get("locator_profile") not in _FIELD_LOCATOR_PROFILES):
        raise NativeClaimProfileRejected("field locator profile is not registered")
    profile = locator["locator_profile"]
    value = locator["value"]
    _validate_portable_text(value, "field locator", nonempty=False)
    if "\\" in value:
        raise NativeClaimProfileRejected("field locator contains a backslash")
    if profile == "json-pointer@v1":
        if value and not value.startswith("/"):
            raise NativeClaimProfileRejected(
                "JSON Pointer field locator does not match its profile")
        index = 0
        while index < len(value):
            if value[index] == "~":
                if index + 1 >= len(value) or value[index + 1] not in "01":
                    raise NativeClaimProfileRejected(
                        "JSON Pointer field locator has an invalid escape")
                index += 2
            else:
                index += 1
    else:
        _validate_logical_key(value, "source-specific field locator")
    return locator


def build_source_occurrence(
        source_id, source_local_occurrence_id, locator,
        source_snapshot, source_record):
    """Content-bind one source-local occurrence and its exact source bytes."""
    body = {
        "source_id": source_id,
        "source_local_occurrence_id": source_local_occurrence_id,
        "locator": _copy_exact(locator),
        "source_snapshot": _copy_exact(source_snapshot),
        "source_record": _copy_exact(source_record),
    }
    occurrence = {
        "source_occurrence_id": "external-source-occurrence-sha256-" +
                                _domain_digest(
                                    _SOURCE_OCCURRENCE_PROTOCOL, body),
        **body,
    }
    return _validate_source_occurrence(occurrence)


def _validate_source_occurrence(occurrence):
    required = {
        "source_occurrence_id", "source_id", "source_local_occurrence_id",
        "locator", "source_snapshot", "source_record",
    }
    if not isinstance(occurrence, dict) or set(occurrence) != required:
        raise NativeClaimProfileRejected("source occurrence shape changed")
    if occurrence["source_id"] not in _SOURCE_IDS:
        raise NativeClaimProfileRejected("source occurrence names an unknown source")
    _validate_source_local_occurrence_id(
        occurrence["source_id"], occurrence["source_local_occurrence_id"])
    _validate_source_locator(occurrence["locator"])
    _validate_artifact_reference(occurrence["source_snapshot"])
    _validate_artifact_reference(occurrence["source_record"])
    if (
            occurrence["source_snapshot"]["artifact_id"] ==
            occurrence["source_record"]["artifact_id"]):
        raise NativeClaimProfileRejected(
            "source snapshot and source record are aliased")
    body = {key: occurrence[key] for key in required - {"source_occurrence_id"}}
    expected = "external-source-occurrence-sha256-" + _domain_digest(
        _SOURCE_OCCURRENCE_PROTOCOL, body)
    if occurrence["source_occurrence_id"] != expected:
        raise NativeClaimProfileRejected("source occurrence identity is stale")
    return occurrence


def binding_digest(source_occurrence, bindings):
    """Return the exact source-occurrence and interpretation closure digest."""
    exact_occurrence = _copy_exact(source_occurrence)
    _validate_source_occurrence(exact_occurrence)
    if not isinstance(bindings, dict) or set(bindings) != set(_BINDING_ROLES):
        raise NativeClaimProfileRejected(
            "native-profile binding roles are incomplete")
    exact = {}
    artifact_ids = [
        exact_occurrence["source_snapshot"]["artifact_id"],
        exact_occurrence["source_record"]["artifact_id"],
    ]
    for role in _BINDING_ROLES:
        reference = _copy_exact(bindings[role])
        _validate_artifact_reference(reference)
        exact[role] = reference
        artifact_ids.append(reference["artifact_id"])
    if len(artifact_ids) != len(set(artifact_ids)):
        raise NativeClaimProfileRejected(
            "one artifact was aliased across distinct native-profile roles")
    return _domain_digest(_BINDING_PROTOCOL, {
        "source_occurrence": exact_occurrence,
        "interpretation_bindings": exact,
    })


def build_raw_field(
        source_occurrence, bindings, source_field_occurrence_key, raw_item_id,
        field_locator, raw_field_artifact):
    """Build one content-derived raw-field occurrence binding."""
    closure = binding_digest(source_occurrence, bindings)
    body = {
        "binding_digest": closure,
        "source_field_occurrence_key": source_field_occurrence_key,
        "raw_item_id": raw_item_id,
        "field_locator": _copy_exact(field_locator),
        "raw_field_artifact": _copy_exact(raw_field_artifact),
    }
    _validate_field_locator(body["field_locator"])
    _validate_artifact_reference(body["raw_field_artifact"])
    raw_field = {
        "raw_field_id": "external-native-raw-field-sha256-" +
                        _domain_digest(_RAW_FIELD_PROTOCOL, body),
        **body,
    }
    _validate_raw_field(raw_field, closure)
    return raw_field


def _validate_raw_field(raw_field, expected_binding_digest):
    required = {
        "raw_field_id", "binding_digest", "source_field_occurrence_key",
        "raw_item_id", "field_locator", "raw_field_artifact",
    }
    if not isinstance(raw_field, dict) or set(raw_field) != required:
        raise NativeClaimProfileRejected("raw-field binding shape changed")
    for field in ("source_field_occurrence_key", "raw_item_id"):
        if not isinstance(raw_field[field], str) or not raw_field[field]:
            raise NativeClaimProfileRejected("raw-field locator is empty")
    _validate_field_locator(raw_field["field_locator"])
    if raw_field["binding_digest"] != expected_binding_digest:
        raise NativeClaimProfileRejected(
            "raw field escaped its source interpretation closure")
    _validate_artifact_reference(raw_field["raw_field_artifact"])
    body = {key: raw_field[key] for key in required - {"raw_field_id"}}
    expected = "external-native-raw-field-sha256-" + _domain_digest(
        _RAW_FIELD_PROTOCOL, body)
    if raw_field["raw_field_id"] != expected:
        raise NativeClaimProfileRejected("raw-field identity is stale")
    return raw_field


def _raw_field_semantic_signature(raw_field):
    """Identity-independent key used to reject renamed duplicate fields."""
    return CI.canonical_bytes({
        "binding_digest": raw_field["binding_digest"],
        "raw_item_id": raw_field["raw_item_id"],
        "field_locator": raw_field["field_locator"],
        "raw_field_artifact": raw_field["raw_field_artifact"],
    })


def explicit_profiles(state, profile_ids=()):
    """Build an explicit convention/unit/order applicability declaration."""
    result = {
        "state": state,
        "profile_ids": sorted(profile_ids),
    }
    _validate_explicit_profiles(result, "semantic profile set")
    return result


def _validate_explicit_profiles(value, label):
    if not isinstance(value, dict) or set(value) != {"state", "profile_ids"}:
        raise NativeClaimProfileRejected(label + " shape changed")
    profiles = value["profile_ids"]
    if (
            not isinstance(profiles, list) or
            profiles != sorted(profiles) or
            len(profiles) != len(set(profiles)) or
            any(not isinstance(profile, str) or
                _PROFILE.fullmatch(profile) is None for profile in profiles)):
        raise NativeClaimProfileRejected(label + " is not a canonical profile set")
    if value["state"] == "DECLARED":
        if not profiles:
            raise NativeClaimProfileRejected(label + " is declared but empty")
    elif value["state"] == "NOT_APPLICABLE":
        if profiles:
            raise NativeClaimProfileRejected(
                label + " has profiles despite being not applicable")
    else:
        raise NativeClaimProfileRejected(label + " has an unknown state")


def build_assertion_item(
        source_occurrence, bindings, native_item_key,
        source_field_occurrence_keys,
        raw_field_ids, *, assertion_profile, assertion_payload,
        subject_level, source_subject_key, epistemic_qualifier,
        conventions, units, coordinate_ordering, comparison_mode):
    """Build one typed, unverified source-assertion inventory item."""
    assertion = {
        "assertion_profile": assertion_profile,
        "assertion_payload": _copy_exact(assertion_payload),
        "subject": {
            "subject_level": subject_level,
            "source_subject_key": source_subject_key,
        },
        "epistemic_qualifier": epistemic_qualifier,
        "conventions": _copy_exact(conventions),
        "units": _copy_exact(units),
        "coordinate_ordering": _copy_exact(coordinate_ordering),
        "comparison_mode": comparison_mode,
    }
    body = {
        "binding_digest": binding_digest(source_occurrence, bindings),
        "native_item_key": native_item_key,
        "item_kind": "SCIENTIFIC_ASSERTION",
        "source_field_occurrence_keys": sorted(source_field_occurrence_keys),
        "raw_field_ids": sorted(raw_field_ids),
        "assertion": assertion,
    }
    item = {
        "item_id": "external-native-profile-item-sha256-" +
                   _domain_digest(_ITEM_PROTOCOL, body),
        **body,
    }
    _validate_item(item, body["binding_digest"])
    return item


def build_non_assertion_item(
        source_occurrence, bindings, native_item_key, item_kind,
        source_field_occurrence_keys, raw_field_ids, *, detail_profile,
        evidence_artifacts=()):
    """Build one explicit absence/omission, residual, or metadata item."""
    if item_kind not in _NON_ASSERTION_KINDS:
        raise NativeClaimProfileRejected("unknown non-assertion item kind")
    body = {
        "binding_digest": binding_digest(source_occurrence, bindings),
        "native_item_key": native_item_key,
        "item_kind": item_kind,
        "source_field_occurrence_keys": sorted(source_field_occurrence_keys),
        "raw_field_ids": sorted(raw_field_ids),
        "non_assertion": {
            "state": item_kind,
            "detail_profile": detail_profile,
            "evidence_artifacts": sorted(
                (_copy_exact(reference) for reference in evidence_artifacts),
                key=lambda reference: reference["artifact_id"]),
        },
    }
    item = {
        "item_id": "external-native-profile-item-sha256-" +
                   _domain_digest(_ITEM_PROTOCOL, body),
        **body,
    }
    _validate_item(item, body["binding_digest"])
    return item


def _validate_string_set(values, label, *, nonempty=True):
    if (
            not isinstance(values, list) or
            (nonempty and not values) or
            values != sorted(values) or
            len(values) != len(set(values)) or
            any(not isinstance(value, str) or not value for value in values)):
        raise NativeClaimProfileRejected(label + " is not a canonical string set")


def _validate_item(item, expected_binding_digest):
    common = {
        "item_id", "binding_digest", "native_item_key", "item_kind",
        "source_field_occurrence_keys", "raw_field_ids",
    }
    if not isinstance(item, dict):
        raise NativeClaimProfileRejected("native-profile item is not an object")
    kind = item.get("item_kind")
    expected_fields = common | (
        {"assertion"} if kind == "SCIENTIFIC_ASSERTION" else
        {"non_assertion"})
    if set(item) != expected_fields:
        raise NativeClaimProfileRejected("native-profile item shape changed")
    if (
            item["binding_digest"] != expected_binding_digest or
            not isinstance(item["native_item_key"], str) or
            not item["native_item_key"]):
        raise NativeClaimProfileRejected(
            "native-profile item escaped its interpretation closure")
    _validate_string_set(
        item["source_field_occurrence_keys"], "item source-field keys")
    _validate_string_set(
        item["raw_field_ids"], "item raw-field IDs", nonempty=False)

    if kind == "SCIENTIFIC_ASSERTION":
        if not item["raw_field_ids"]:
            raise NativeClaimProfileRejected(
                "scientific assertion does not name its present raw field")
        assertion = item["assertion"]
        required = {
            "assertion_profile", "assertion_payload", "subject",
            "epistemic_qualifier", "conventions", "units",
            "coordinate_ordering", "comparison_mode",
        }
        if not isinstance(assertion, dict) or set(assertion) != required:
            raise NativeClaimProfileRejected("scientific assertion shape changed")
        for field in ("assertion_profile", "epistemic_qualifier"):
            if (
                    not isinstance(assertion[field], str) or
                    _PROFILE.fullmatch(assertion[field]) is None):
                raise NativeClaimProfileRejected(
                    "scientific assertion has an unversioned semantic term")
        subject = assertion["subject"]
        if (
                not isinstance(subject, dict) or
                set(subject) != {"subject_level", "source_subject_key"} or
                not isinstance(subject["subject_level"], str) or
                _PROFILE.fullmatch(subject["subject_level"]) is None or
                not isinstance(subject["source_subject_key"], str) or
                not subject["source_subject_key"]):
            raise NativeClaimProfileRejected("scientific assertion subject is invalid")
        _validate_artifact_reference(assertion["assertion_payload"])
        for field in ("conventions", "units", "coordinate_ordering"):
            _validate_explicit_profiles(
                assertion[field], "scientific assertion " + field)
        if assertion["comparison_mode"] not in _COMPARISON_MODES:
            raise NativeClaimProfileRejected(
                "scientific assertion comparison mode is invalid")
    elif kind in _NON_ASSERTION_KINDS:
        non_assertion = item["non_assertion"]
        required = {"state", "detail_profile", "evidence_artifacts"}
        if (
                not isinstance(non_assertion, dict) or
                set(non_assertion) != required or
                non_assertion["state"] != kind or
                not isinstance(non_assertion["detail_profile"], str) or
                _PROFILE.fullmatch(non_assertion["detail_profile"]) is None):
            raise NativeClaimProfileRejected("non-assertion state is invalid")
        evidence = non_assertion["evidence_artifacts"]
        if (
                not isinstance(evidence, list) or
                evidence != sorted(
                    evidence, key=lambda reference: reference["artifact_id"])):
            raise NativeClaimProfileRejected(
                "non-assertion evidence is not canonically ordered")
        evidence_ids = []
        for reference in evidence:
            _validate_artifact_reference(reference)
            evidence_ids.append(reference["artifact_id"])
        if len(evidence_ids) != len(set(evidence_ids)):
            raise NativeClaimProfileRejected(
                "non-assertion evidence contains an alias")
        rule = _NON_ASSERTION_KIND_RULES[kind]
        raw_field_policy = rule["raw_field_policy"]
        if (
                raw_field_policy == _RAW_FIELDS_FORBIDDEN and
                item["raw_field_ids"]):
            raise NativeClaimProfileRejected(
                "absent, unrequested, or unavailable source content names "
                "a present raw field")
        if (
                raw_field_policy == _RAW_FIELDS_REQUIRED and
                not item["raw_field_ids"]):
            raise NativeClaimProfileRejected(
                "present source content does not name its raw field")
        if raw_field_policy not in {
                _RAW_FIELDS_FORBIDDEN, _RAW_FIELDS_REQUIRED,
                _RAW_FIELDS_OPTIONAL}:
            raise NativeClaimProfileRejected(
                "non-assertion kind has no registered raw-field semantics")
        if (
                not item["raw_field_ids"] and
                rule["raw_free_evidence_required"] and not evidence):
            raise NativeClaimProfileRejected(
                "raw-free parse or integrity state lacks explicit evidence")
    else:
        raise NativeClaimProfileRejected("unknown native-profile item kind")

    body = {key: item[key] for key in expected_fields - {"item_id"}}
    expected = "external-native-profile-item-sha256-" + _domain_digest(
        _ITEM_PROTOCOL, body)
    if item["item_id"] != expected:
        raise NativeClaimProfileRejected("native-profile item identity is stale")
    return item


def _item_semantic_signature(item):
    """Identity-independent key used to reject renamed duplicate items."""
    payload = {
        "binding_digest": item["binding_digest"],
        "item_kind": item["item_kind"],
        "source_field_occurrence_keys": item[
            "source_field_occurrence_keys"],
        "raw_field_ids": item["raw_field_ids"],
    }
    if item["item_kind"] == "SCIENTIFIC_ASSERTION":
        payload["assertion"] = item["assertion"]
    else:
        payload["non_assertion"] = item["non_assertion"]
    return CI.canonical_bytes(payload)


def _accounting(
        binding_closure, raw_fields, items,
        adapter_declared_native_item_keys,
        adapter_declared_raw_field_occurrence_keys,
        adapter_declared_source_field_occurrence_keys):
    """Account exactly over adapter declarations pending independent replay."""
    adapter_declared_native_item_keys = sorted(
        adapter_declared_native_item_keys)
    adapter_declared_raw_field_occurrence_keys = sorted(
        adapter_declared_raw_field_occurrence_keys)
    adapter_declared_source_field_occurrence_keys = sorted(
        adapter_declared_source_field_occurrence_keys)
    _validate_string_set(
        adapter_declared_native_item_keys,
        "adapter-declared native-item keys")
    _validate_string_set(
        adapter_declared_raw_field_occurrence_keys,
        "adapter-declared raw-field keys", nonempty=False)
    _validate_string_set(
        adapter_declared_source_field_occurrence_keys,
        "adapter-declared source-field occurrence keys")
    actual_native_item_keys = sorted(
        item["native_item_key"] for item in items)
    actual_raw_field_occurrence_keys = sorted(
        field["source_field_occurrence_key"] for field in raw_fields)
    actual_source_field_occurrence_keys = sorted({
        key
        for item in items
        for key in item["source_field_occurrence_keys"]
    })
    if actual_native_item_keys != adapter_declared_native_item_keys:
        raise NativeClaimProfileRejected(
            "native items are not a bijection with the adapter declaration")
    if (
            actual_raw_field_occurrence_keys !=
            adapter_declared_raw_field_occurrence_keys):
        raise NativeClaimProfileRejected(
            "raw fields are not a bijection with the adapter declaration")
    if (
            actual_source_field_occurrence_keys !=
            adapter_declared_source_field_occurrence_keys):
        raise NativeClaimProfileRejected(
            "item source-field occurrence union differs from the adapter "
            "declaration")
    assertion_ids = sorted(
        item["item_id"] for item in items
        if item["item_kind"] == "SCIENTIFIC_ASSERTION")
    non_assertion_ids = sorted(
        item["item_id"] for item in items
        if item["item_kind"] != "SCIENTIFIC_ASSERTION")
    expected_ids = sorted(assertion_ids + non_assertion_ids)
    raw_field_ids = sorted(field["raw_field_id"] for field in raw_fields)
    return {
        "binding_digest": binding_closure,
        "declaration_state": (
            "ADAPTER_DECLARED_PENDING_INDEPENDENT_SOURCE_REPLAY"),
        "adapter_declared_native_item_keys": (
            adapter_declared_native_item_keys),
        "adapter_declared_raw_field_occurrence_keys": (
            adapter_declared_raw_field_occurrence_keys),
        "adapter_declared_source_field_occurrence_keys": (
            adapter_declared_source_field_occurrence_keys),
        "expected_item_ids": expected_ids,
        "assertion_item_ids": assertion_ids,
        "non_assertion_item_ids": non_assertion_ids,
        "raw_field_ids": raw_field_ids,
        "expected_item_count": len(expected_ids),
        "assertion_item_count": len(assertion_ids),
        "non_assertion_item_count": len(non_assertion_ids),
        "raw_field_count": len(raw_field_ids),
        "all_adapter_declared_items_accounted_exactly_once": True,
        "all_bound_raw_fields_referenced": True,
    }


def build_profile(
        *, source_occurrence, bindings, raw_fields, items,
        adapter_declared_native_item_keys,
        adapter_declared_raw_field_occurrence_keys,
        adapter_declared_source_field_occurrence_keys):
    """Build and validate one immutable proposal for one source-local record."""
    exact_source_occurrence = _copy_exact(source_occurrence)
    _validate_source_occurrence(exact_source_occurrence)
    exact_bindings = _copy_exact(bindings)
    closure = binding_digest(exact_source_occurrence, exact_bindings)
    exact_raw_fields = sorted(
        (_copy_exact(field) for field in raw_fields),
        key=lambda field: field["source_field_occurrence_key"])
    exact_items = sorted(
        (_copy_exact(item) for item in items),
        key=lambda item: item["native_item_key"])
    body = {
        "authority": AUTHORITY,
        "profile_state": PROFILE_STATE,
        "source_occurrence": exact_source_occurrence,
        "bindings": exact_bindings,
        "adapter_declarations": {
            "declaration_state": (
                "ADAPTER_DECLARED_PENDING_INDEPENDENT_SOURCE_REPLAY"),
            "deterministic_operation_declared": True,
            "source_derived_only_declared": True,
            "product_blind_operation_declared": True,
            "product_artifacts_observed_declared": False,
            "candidate_matches_observed_declared": False,
            "post_product_profile_selection_declared": False,
            "validation_derived_values_relabelled_as_source_declared": False,
        },
        "raw_fields": exact_raw_fields,
        "items": exact_items,
        "item_accounting": _accounting(
            closure, exact_raw_fields, exact_items,
            adapter_declared_native_item_keys,
            adapter_declared_raw_field_occurrence_keys,
            adapter_declared_source_field_occurrence_keys),
        "claim_boundaries": {
            "source_occurrence_authentication_authority": False,
            "source_derivation_authentication_authority": False,
            "adapter_declaration_authentication_authority": False,
            "product_blindness_authentication_authority": False,
            "adapter_inventory_completeness_authority": False,
            "comparison_authentication_authority": False,
            "source_assertion_authentication_authority": False,
            "source_semantic_completeness_authority": False,
            "native_profile_reproduction_authority": False,
            "exact_category_mapping_authority": False,
            "external_error_authority": False,
            "admission_authority": False,
            "writer_authority": False,
            "product_authority": False,
        },
    }
    document = {
        "schema": SCHEMA,
        "canonicalizer": CANONICALIZER,
        "digest_algorithm": DIGEST_ALGORITHM,
        "profile_id": "external-record-native-claim-profile-sha256-" +
                      _domain_digest(_PROFILE_PROTOCOL, body),
        "body": body,
    }
    return validate_profile(document)


def validate_profile(document):
    """Validate shape, identities, and exact internal item accounting only."""
    try:
        CI.canonical_bytes(document)
        jsonschema.Draft202012Validator(_schema()).validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise NativeClaimProfileRejected(
            "native claim-profile structural contract failed") from exc
    body = document["body"]
    if (
            document["canonicalizer"] != CANONICALIZER or
            document["digest_algorithm"] != DIGEST_ALGORITHM or
            body["authority"] != AUTHORITY or
            body["profile_state"] != PROFILE_STATE):
        raise NativeClaimProfileRejected(
            "native claim-profile contract metadata changed")
    expected_profile_id = "external-record-native-claim-profile-sha256-" + (
        _domain_digest(_PROFILE_PROTOCOL, body))
    if document["profile_id"] != expected_profile_id:
        raise NativeClaimProfileRejected("native claim-profile identity is stale")

    closure = binding_digest(body["source_occurrence"], body["bindings"])
    raw_fields = body["raw_fields"]
    items = body["items"]
    if raw_fields != sorted(
            raw_fields, key=lambda field: field["source_field_occurrence_key"]):
        raise NativeClaimProfileRejected("raw fields are not canonically ordered")
    raw_ids = []
    field_keys = []
    raw_semantic_signatures = []
    raw_by_id = {}
    for raw_field in raw_fields:
        _validate_raw_field(raw_field, closure)
        raw_ids.append(raw_field["raw_field_id"])
        field_keys.append(raw_field["source_field_occurrence_key"])
        raw_semantic_signatures.append(
            _raw_field_semantic_signature(raw_field))
        raw_by_id[raw_field["raw_field_id"]] = raw_field
    if (
            len(raw_ids) != len(set(raw_ids)) or
            len(field_keys) != len(set(field_keys)) or
            len(raw_semantic_signatures) != len(set(raw_semantic_signatures))):
        raise NativeClaimProfileRejected("raw-field identities or locators are aliased")

    if items != sorted(items, key=lambda item: item["native_item_key"]):
        raise NativeClaimProfileRejected("native-profile items are not canonically ordered")
    item_ids = []
    item_keys = []
    item_semantic_signatures = []
    referenced_raw_ids = set()
    for item in items:
        _validate_item(item, closure)
        item_ids.append(item["item_id"])
        item_keys.append(item["native_item_key"])
        item_semantic_signatures.append(_item_semantic_signature(item))
        for raw_field_id in item["raw_field_ids"]:
            if raw_field_id not in raw_by_id:
                raise NativeClaimProfileRejected(
                    "native-profile item references an unknown raw field")
            referenced_raw_ids.add(raw_field_id)
        projected_field_keys = sorted(
            raw_by_id[raw_field_id]["source_field_occurrence_key"]
            for raw_field_id in item["raw_field_ids"])
        if (
                item["raw_field_ids"] and
                item["source_field_occurrence_keys"] != projected_field_keys):
            raise NativeClaimProfileRejected(
                "item source-field keys are not the exact raw-field projection")
    if (
            len(item_ids) != len(set(item_ids)) or
            len(item_keys) != len(set(item_keys)) or
            len(item_semantic_signatures) != len(set(item_semantic_signatures))):
        raise NativeClaimProfileRejected("native-profile items are duplicated or aliased")
    if referenced_raw_ids != set(raw_ids):
        raise NativeClaimProfileRejected(
            "one or more bound raw fields are omitted from the item inventory")

    accounting = body["item_accounting"]
    expected_accounting = _accounting(
        closure, raw_fields, items,
        accounting["adapter_declared_native_item_keys"],
        accounting["adapter_declared_raw_field_occurrence_keys"],
        accounting["adapter_declared_source_field_occurrence_keys"])
    if body["item_accounting"] != expected_accounting:
        raise NativeClaimProfileRejected(
            "native-profile exactly-once item accounting is stale")
    return document


def _artifact_references(document):
    occurrence = document["body"]["source_occurrence"]
    references = [
        occurrence["source_snapshot"], occurrence["source_record"],
        *document["body"]["bindings"].values(),
    ]
    for raw_field in document["body"]["raw_fields"]:
        references.append(raw_field["raw_field_artifact"])
    for item in document["body"]["items"]:
        if item["item_kind"] == "SCIENTIFIC_ASSERTION":
            references.append(item["assertion"]["assertion_payload"])
        else:
            references.extend(item["non_assertion"]["evidence_artifacts"])
    return references


def validate_artifact_closure(document, artifact_bytes_by_id):
    """Resolve every referenced artifact and reject omissions, extras, or drift."""
    validate_profile(document)
    if not isinstance(artifact_bytes_by_id, dict):
        raise NativeClaimProfileRejected("artifact closure is not an exact byte map")
    references = {}
    for reference in _artifact_references(document):
        _validate_artifact_reference(reference)
        prior = references.get(reference["artifact_id"])
        if prior is not None and prior != reference:
            raise NativeClaimProfileRejected(
                "one artifact identity aliases unequal reference metadata")
        references[reference["artifact_id"]] = reference
    if set(artifact_bytes_by_id) != set(references):
        raise NativeClaimProfileRejected(
            "artifact byte closure omits or adds a referenced artifact")
    for artifact_id, reference in references.items():
        raw = artifact_bytes_by_id[artifact_id]
        if not isinstance(raw, bytes):
            raise NativeClaimProfileRejected("artifact closure value is not bytes")
        if artifact_reference(
                reference["artifact_schema"], raw,
                media_type=reference["media_type"]) != reference:
            raise NativeClaimProfileRejected(
                "artifact bytes differ from their content-derived reference")
    return document


def loads_exact_profile(raw_bytes):
    """Parse canonical UTF-8 bytes with duplicate-key and float rejection."""
    if not isinstance(raw_bytes, bytes):
        raise NativeClaimProfileRejected("native claim profile is not frozen bytes")
    try:
        document = CI.loads_exact_json(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise NativeClaimProfileRejected(
            "native claim profile is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw_bytes:
        raise NativeClaimProfileRejected(
            "native claim profile bytes are not canonical")
    return validate_profile(document)
