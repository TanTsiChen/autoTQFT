"""Validate the one-receipt current terminal independent Julia replay."""

import hashlib
import re

import canonical_identity as CI


SCHEMA = (
    "scalar-a1-release-current-terminal-independent-replay@v1-candidate")
RECEIPT_TAG = (
    "autotqft-scalar-a1-release-current-terminal-independent-replay@v1")
RECEIPT_PREFIX = (
    "scalar-a1-release-current-terminal-independent-replay-sha256-")
AUTHORITY = (
    "independent_current_terminal_artifact_and_occurrence_replay_no_"
    "scientific_or_release_authority")
CURRENT_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "1bf070c0684082a4232e29f7f4299920a2a11925bb6e4cb3d78b78cf3a7adde6")
_MANIFEST_ID = re.compile(
    r"^closed-artifact-closure-manifest-sha256-[0-9a-f]{64}$")

_TRUE_FIELDS = (
    "all_artifact_payload_digests_checked",
    "complete_88_profile_registry_independently_validated",
    "every_archived_artifact_independently_profile_validated",
    "all_typed_occurrences_independently_extracted",
    "complete_terminal_profile_projection_replayed",
    "selected_origin_support_projection_replayed",
)
_FALSE_FIELDS = (
    "historical_manifest_identity_required",
    "category_algebra_recomputed",
    "complete_primary_mathematical_independent_replay",
    "complete_execution_influence_closure",
    "exact_source_byte_closure",
    "portable_release_package_complete",
    "fresh_end_to_end_milestone_complete",
    "scientific_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
    "genesis_authority",
)
_BODY_FIELDS = {
    "activation", "authority", "manifest_id", "profile_registry_id",
    "profile_count", "artifact_count", "typed_occurrence_count",
    "unsupported_profile_count", *_TRUE_FIELDS, *_FALSE_FIELDS,
}


class ScalarA1ReleaseCurrentTerminalIndependentReplayRejected(ValueError):
    """The current independent terminal receipt failed closed."""


def _receipt_id(body):
    digest = hashlib.sha256(
        CI.canonical_bytes([RECEIPT_TAG, body])).hexdigest()
    return RECEIPT_PREFIX + digest


def validate_receipt(document, *, observation_facts=None):
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", "receipt_id", "body"} or
            document["schema"] != SCHEMA or
            not isinstance(document["body"], dict) or
            set(document["body"]) != _BODY_FIELDS or
            document["receipt_id"] != _receipt_id(document["body"])):
        raise ScalarA1ReleaseCurrentTerminalIndependentReplayRejected(
            "current terminal independent receipt identity changed")
    body = document["body"]
    if (
            body["activation"] !=
                "current-scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            not isinstance(body["manifest_id"], str) or
            _MANIFEST_ID.fullmatch(body["manifest_id"]) is None or
            body["profile_registry_id"] != CURRENT_PROFILE_REGISTRY_ID or
            body["profile_count"] != 88 or
            not isinstance(body["artifact_count"], int) or
            isinstance(body["artifact_count"], bool) or
            body["artifact_count"] <= 0 or
            not isinstance(body["typed_occurrence_count"], int) or
            isinstance(body["typed_occurrence_count"], bool) or
            body["typed_occurrence_count"] <= 0 or
            body["unsupported_profile_count"] != 0 or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise ScalarA1ReleaseCurrentTerminalIndependentReplayRejected(
            "current terminal independent receipt changed its exact claims")
    if observation_facts is not None and (
            body["manifest_id"] != observation_facts["manifest_id"] or
            body["profile_registry_id"] !=
                observation_facts["profile_registry_id"] or
            body["artifact_count"] != observation_facts["artifact_count"] or
            body["typed_occurrence_count"] !=
                observation_facts["dependency_occurrence_count"]):
        raise ScalarA1ReleaseCurrentTerminalIndependentReplayRejected(
            "independent receipt differs from the current observation")
    return document


def loads_receipt(raw, *, observation_facts=None):
    if not isinstance(raw, bytes):
        raise ScalarA1ReleaseCurrentTerminalIndependentReplayRejected(
            "current terminal independent receipt is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseCurrentTerminalIndependentReplayRejected(
            "current terminal independent receipt is not exact JSON") \
            from exc
    if CI.canonical_bytes(document) != raw:
        raise ScalarA1ReleaseCurrentTerminalIndependentReplayRejected(
            "current terminal independent receipt is not canonical")
    return validate_receipt(
        document, observation_facts=observation_facts)
