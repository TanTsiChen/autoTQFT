"""Independent stdlib replay of the scalar/A1 profile descriptor snapshot.

This reader imports neither the profile compiler, the primary snapshot loader,
the CR-1 closure implementation, nor the repository canonical-identity module.
It independently checks exact JSON bytes, the content-derived registry ID, the
closed profile descriptor universe, and complete reachability from the one
accepted type-level root.  It binds no validator callback and grants no
authority.
"""

import hashlib
import json
import re
import unicodedata


PROFILE_REGISTRY_SCHEMA = "closed-artifact-profile-registry@v1-candidate"
PROFILE_REGISTRY_TAG = "autotqft-closed-artifact-profile-registry@v1"
PROFILE_REGISTRY_PREFIX = "closed-artifact-profile-registry-sha256-"
EXPECTED_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "128fa9e2ad3cbfdb445da27b72a1d46a71806b15cbb7d07ac5926796fceb718f")
EXPECTED_PROFILE_COUNT = 85
ROOT_ARTIFACT_SCHEMA = (
    "scientific-category-release-partition-origin-support-qualification@"
    "v1-candidate")

_PROFILE = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")
_MEDIA_TYPE = re.compile(
    r"^[a-z0-9][a-z0-9.+-]*/[a-z0-9][a-z0-9.+-]*$")
_ROLE = re.compile(r"^[a-z][a-z0-9_.:-]*$")


class IndependentScalarA1ProfileSnapshotRejected(ValueError):
    """The independent descriptor replay failed closed."""


def _canonical_string(value):
    if unicodedata.normalize("NFC", value) != value:
        raise IndependentScalarA1ProfileSnapshotRejected(
            "snapshot string is not NFC")
    out = ['"']
    escapes = {
        '"': '\\"',
        "\\": "\\\\",
        "\b": "\\b",
        "\f": "\\f",
        "\n": "\\n",
        "\r": "\\r",
        "\t": "\\t",
    }
    for character in value:
        codepoint = ord(character)
        if 0xD800 <= codepoint <= 0xDFFF:
            raise IndependentScalarA1ProfileSnapshotRejected(
                "snapshot string contains a surrogate")
        if character in escapes:
            out.append(escapes[character])
        elif codepoint < 0x20:
            out.append("\\u%04x" % codepoint)
        else:
            out.append(character)
    out.append('"')
    return "".join(out)


def _canonical(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return _canonical_string(value)
    if isinstance(value, list):
        return "[" + ",".join(_canonical(item) for item in value) + "]"
    if isinstance(value, dict):
        if not all(isinstance(key, str) for key in value):
            raise IndependentScalarA1ProfileSnapshotRejected(
                "snapshot object has a non-string key")
        keys = sorted(value)
        return "{" + ",".join(
            _canonical_string(key) + ":" + _canonical(value[key])
            for key in keys) + "}"
    raise IndependentScalarA1ProfileSnapshotRejected(
        "snapshot contains a value outside exact JSON")


def _no_duplicate_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise IndependentScalarA1ProfileSnapshotRejected(
                "snapshot repeats a JSON member")
        value[key] = item
    return value


def _exact_keys(value, expected, label):
    if not isinstance(value, dict) or set(value) != set(expected):
        raise IndependentScalarA1ProfileSnapshotRejected(
            label + " changed its exact field universe")


def _validate_profile(row):
    _exact_keys(row, (
        "artifact_schema", "media_type", "byte_validation_profile",
        "identity_validation_profile", "dependency_extraction_profile",
        "dependency_rules"), "profile descriptor")
    for field in (
            "artifact_schema", "byte_validation_profile",
            "identity_validation_profile", "dependency_extraction_profile"):
        if not isinstance(row[field], str) or not _PROFILE.fullmatch(row[field]):
            raise IndependentScalarA1ProfileSnapshotRejected(
                "profile descriptor contains an invalid profile name")
    if (
            not isinstance(row["media_type"], str) or
            not _MEDIA_TYPE.fullmatch(row["media_type"])):
        raise IndependentScalarA1ProfileSnapshotRejected(
            "profile descriptor contains an invalid media type")
    rules = row["dependency_rules"]
    if not isinstance(rules, list):
        raise IndependentScalarA1ProfileSnapshotRejected(
            "profile dependency rules are not a list")
    roles = []
    for rule in rules:
        _exact_keys(
            rule, ("role", "target_artifact_schemas"),
            "profile dependency rule")
        role = rule["role"]
        targets = rule["target_artifact_schemas"]
        if not isinstance(role, str) or not _ROLE.fullmatch(role):
            raise IndependentScalarA1ProfileSnapshotRejected(
                "profile dependency role is invalid")
        if (
                not isinstance(targets, list) or not targets or
                targets != sorted(targets) or
                len(targets) != len(set(targets)) or
                any(not isinstance(target, str) or
                    not _PROFILE.fullmatch(target) for target in targets)):
            raise IndependentScalarA1ProfileSnapshotRejected(
                "profile dependency targets are not canonical")
        roles.append(role)
    if roles != sorted(roles) or len(roles) != len(set(roles)):
        raise IndependentScalarA1ProfileSnapshotRejected(
            "profile dependency roles are not canonical")


def replay(raw):
    if not isinstance(raw, bytes):
        raise IndependentScalarA1ProfileSnapshotRejected(
            "snapshot is not an exact byte sequence")
    canonical_raw = raw[:-1] if raw.endswith(b"\n") else raw
    if canonical_raw.endswith(b"\n"):
        raise IndependentScalarA1ProfileSnapshotRejected(
            "snapshot has more than one trailing newline")
    try:
        document = json.loads(
            canonical_raw.decode("utf-8"),
            object_pairs_hook=_no_duplicate_object,
            parse_float=lambda _value: (_ for _ in ()).throw(
                IndependentScalarA1ProfileSnapshotRejected(
                    "snapshot contains a floating-point value")))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise IndependentScalarA1ProfileSnapshotRejected(
            "snapshot is not exact UTF-8 JSON") from exc
    if _canonical(document).encode("utf-8") != canonical_raw:
        raise IndependentScalarA1ProfileSnapshotRejected(
            "snapshot is not in the independent canonical spelling")

    _exact_keys(document, (
        "schema", "canonicalizer", "digest_algorithm", "registry_id",
        "body"), "profile registry")
    if (
            document["schema"] != PROFILE_REGISTRY_SCHEMA or
            document["canonicalizer"] != "autotqft-exact-json@v1" or
            document["digest_algorithm"] != "sha256"):
        raise IndependentScalarA1ProfileSnapshotRejected(
            "profile registry changed its fixed envelope")
    body = document["body"]
    _exact_keys(body, (
        "activation", "authority", "profiles",
        "caller_selected_validator_authority", "scientific_authority",
        "admission_authority", "writer_authority", "product_authority"),
        "profile registry body")
    if (
            body["activation"] != "proposal-only" or
            body["authority"] !=
                "compiled_profile_descriptors_no_verdict_no_release_authority" or
            any(body[field] is not False for field in (
                "caller_selected_validator_authority",
                "scientific_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise IndependentScalarA1ProfileSnapshotRejected(
            "profile registry crossed its no-authority boundary")

    profiles = body["profiles"]
    if not isinstance(profiles, list) or len(profiles) != EXPECTED_PROFILE_COUNT:
        raise IndependentScalarA1ProfileSnapshotRejected(
            "profile registry changed its complete profile count")
    for row in profiles:
        _validate_profile(row)
    schemas = [row["artifact_schema"] for row in profiles]
    if schemas != sorted(schemas) or len(schemas) != len(set(schemas)):
        raise IndependentScalarA1ProfileSnapshotRejected(
            "profile registry schemas are not canonical and unique")
    rows = {row["artifact_schema"]: row for row in profiles}
    for row in profiles:
        for rule in row["dependency_rules"]:
            if not set(rule["target_artifact_schemas"]).issubset(rows):
                raise IndependentScalarA1ProfileSnapshotRejected(
                    "profile dependency graph is not closed")

    expected_id = PROFILE_REGISTRY_PREFIX + hashlib.sha256(
        _canonical([
            PROFILE_REGISTRY_TAG, PROFILE_REGISTRY_SCHEMA, body
        ]).encode("utf-8")).hexdigest()
    if expected_id != document["registry_id"] or expected_id != EXPECTED_REGISTRY_ID:
        raise IndependentScalarA1ProfileSnapshotRejected(
            "profile registry ID does not bind the exact body")

    reachable = set()
    edges = []
    pending = [ROOT_ARTIFACT_SCHEMA]
    while pending:
        schema = pending.pop()
        if schema in reachable:
            continue
        if schema not in rows:
            raise IndependentScalarA1ProfileSnapshotRejected(
                "profile root reaches an unknown schema")
        reachable.add(schema)
        for rule in rows[schema]["dependency_rules"]:
            for target in rule["target_artifact_schemas"]:
                edges.append((schema, rule["role"], target))
                pending.append(target)
    if reachable != set(rows):
        raise IndependentScalarA1ProfileSnapshotRejected(
            "profile root does not reach the complete registry")
    return {
        "registry_id": expected_id,
        "root_artifact_schema": ROOT_ARTIFACT_SCHEMA,
        "reachable_artifact_schemas": sorted(reachable),
        "typed_dependency_edges": sorted(edges),
        "profile_count": len(reachable),
        "validator_callback_binding_established": False,
        "instance_occurrence_closure_established": False,
        "release_authority": False,
    }
