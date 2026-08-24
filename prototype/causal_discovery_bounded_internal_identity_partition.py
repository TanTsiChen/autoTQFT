#!/usr/bin/env python3
"""Lane-neutral exact partition of bounded SP2 identity occurrences.

The bounded discovery runners retain every ordered SP2 occurrence.  This
module groups only byte-identical ``(equivalence_ruleset, semantic_subject)``
pairs while preserving the full occurrence order and multiplicity.  It is a
small algebra-free handoff for downstream own-canon or admission work.

The input must be the already-validated bounded scientific projection.  This
module does not validate the upstream result or validity archive, perform an
own-canon lookup, compare an external database, or decide category
equivalence between distinct groups.  Its document is therefore useful as a
candidate-scoped partition, never as a standalone identity/product verdict.
"""

from __future__ import annotations

import functools
import hashlib
import os
from typing import Any

import jsonschema

import canonical_identity as CI


SCHEMA = "bounded-internal-identity-partition@v1-candidate"
AUTHORITY = (
    "bounded_verified_occurrence_byte_exact_subject_partition_"
    "no_upstream_validation_no_global_equivalence_no_own_canon_no_product")
GROUP_PREFIX = "bounded-identity-subject-group-sha256:"
PARTITION_PREFIX = "bounded-internal-identity-partition-sha256:"

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "causal_discovery_bounded_internal_identity_partition_v1_candidate."
    "schema.json")

_PROJECTION_KEYS = {
    "validity", "outcome", "identity_occurrence_count",
    "identity_occurrences", "all_exact_valid_identity_occurrences_retained",
    "first_positive_short_circuit_used",
    "local_category_algebra_recomputed_post_freeze",
}
_OCCURRENCE_KEYS = {
    "survivor_locator", "fusion_archive_binding",
    "braided_archive_binding", "fusion_semantic_parent", "semantic_subject",
    "equivalence_ruleset",
}
_FALSE_AUTHORITIES = (
    "upstream_result_validation_authority",
    "standalone_durable_identity_authority",
    "distinct_group_category_inequivalence_authority",
    "global_equivalence_quotient_authority",
    "own_canon_lookup_authority",
    "own_canon_partition_authority",
    "new_product_identity_authority",
    "three_database_comparison_authority",
    "three_database_unmatched_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
)


class BoundedInternalIdentityPartitionRejected(ValueError):
    """The projection or candidate partition is not exact and complete."""


class BoundedInternalIdentityPartitionUnavailable(RuntimeError):
    """The strict candidate schema cannot be loaded."""


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise BoundedInternalIdentityPartitionRejected(
            "identity partition input is not exact JSON") from exc


def _canonical_bytes(value: Any) -> bytes:
    try:
        return CI.canonical_bytes(value)
    except (TypeError, ValueError) as exc:
        raise BoundedInternalIdentityPartitionRejected(
            "identity partition input has no exact canonical encoding") \
            from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


@functools.lru_cache(maxsize=1)
def _schema_validator() -> jsonschema.Draft202012Validator:
    try:
        with open(SCHEMA_PATH, "rb") as handle:
            schema = CI.loads_exact_json(handle.read().decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise BoundedInternalIdentityPartitionUnavailable(
            "identity partition schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _group_id(subject_key: dict[str, Any]) -> str:
    return GROUP_PREFIX + _sha256(
        b"autoTQFT\0bounded-identity-subject-group@v1\0" +
        _canonical_bytes(subject_key))


def _partition_id(body: dict[str, Any]) -> str:
    return PARTITION_PREFIX + _sha256(
        b"autoTQFT\0bounded-internal-identity-partition@v1\0" +
        _canonical_bytes(body))


def _require_projection(projection: Any) -> dict[str, Any]:
    exact = _copy_exact(projection)
    if type(exact) is not dict or set(exact) != _PROJECTION_KEYS:
        raise BoundedInternalIdentityPartitionRejected(
            "bounded scientific projection has the wrong exact fields")
    occurrences = exact["identity_occurrences"]
    count = exact["identity_occurrence_count"]
    if (
            type(occurrences) is not list or type(count) is not int or
            count < 0 or count != len(occurrences) or
            exact["all_exact_valid_identity_occurrences_retained"] is not
                True or
            exact["first_positive_short_circuit_used"] is not False or
            exact["local_category_algebra_recomputed_post_freeze"] is not
                False or
            type(exact["validity"]) is not dict or
            type(exact["outcome"]) is not str or not exact["outcome"]):
        raise BoundedInternalIdentityPartitionRejected(
            "bounded scientific projection is incomplete or malformed")
    for ordinal, row in enumerate(occurrences, start=1):
        if type(row) is not dict or set(row) != _OCCURRENCE_KEYS:
            raise BoundedInternalIdentityPartitionRejected(
                "identity occurrence has the wrong exact fields")
        if (
                type(row["survivor_locator"]) is not dict or
                type(row["semantic_subject"]) is not dict or
                type(row["equivalence_ruleset"]) is not str or
                not row["equivalence_ruleset"]):
            raise BoundedInternalIdentityPartitionRejected(
                "identity occurrence lacks its exact subject domain")
        survivor_ordinal = row["survivor_locator"].get("survivor_ordinal")
        if type(survivor_ordinal) is not int or survivor_ordinal != ordinal:
            raise BoundedInternalIdentityPartitionRejected(
                "identity occurrence order differs from survivor order")
        # Exercise canonical encoding before any grouping or digesting.
        _canonical_bytes(row)
    return exact


def _partition_body(projection: dict[str, Any]) -> dict[str, Any]:
    projection_raw = _canonical_bytes(projection)
    groups_by_key: dict[bytes, dict[str, Any]] = {}
    group_id_sources: dict[str, bytes] = {}
    occurrence_index = []

    for ordinal, row in enumerate(projection["identity_occurrences"], 1):
        subject_key = {
            "equivalence_ruleset": row["equivalence_ruleset"],
            "semantic_subject": _copy_exact(row["semantic_subject"]),
        }
        subject_key_raw = _canonical_bytes(subject_key)
        group = groups_by_key.get(subject_key_raw)
        if group is None:
            identity_subject_group_id = _group_id(subject_key)
            prior = group_id_sources.get(identity_subject_group_id)
            if prior is not None and prior != subject_key_raw:
                raise BoundedInternalIdentityPartitionRejected(
                    "distinct identity subjects collided under one group ID")
            group_id_sources[identity_subject_group_id] = subject_key_raw
            group = {
                "identity_subject_group_ordinal": len(groups_by_key) + 1,
                "identity_subject_group_id": identity_subject_group_id,
                "equivalence_ruleset": row["equivalence_ruleset"],
                "semantic_subject": _copy_exact(row["semantic_subject"]),
                "semantic_subject_sha256": _sha256(
                    _canonical_bytes(row["semantic_subject"])),
                "first_candidate_occurrence_ordinal": ordinal,
                "candidate_occurrence_ordinals": [],
                "survivor_locators": [],
            }
            groups_by_key[subject_key_raw] = group
        group["candidate_occurrence_ordinals"].append(ordinal)
        group["survivor_locators"].append(
            _copy_exact(row["survivor_locator"]))
        occurrence_index.append({
            "candidate_occurrence_ordinal": ordinal,
            "survivor_locator": _copy_exact(row["survivor_locator"]),
            "identity_subject_group_id": group["identity_subject_group_id"],
            "semantic_subject_sha256": group["semantic_subject_sha256"],
            "equivalence_ruleset": row["equivalence_ruleset"],
        })

    groups = []
    for group in groups_by_key.values():
        public = _copy_exact(group)
        public["candidate_occurrence_count"] = len(
            public["candidate_occurrence_ordinals"])
        groups.append(public)

    body = {
        "authority": AUTHORITY,
        "input_scientific_projection": {
            "byte_count": len(projection_raw),
            "sha256": _sha256(projection_raw),
        },
        "grouping_rule": (
            "byte_identical_equivalence_ruleset_and_semantic_subject@v1"),
        "candidate_identity_occurrence_count": len(occurrence_index),
        "unique_identity_subject_group_count": len(groups),
        "duplicate_candidate_occurrence_count": (
            len(occurrence_index) - len(groups)),
        "identity_subject_groups": groups,
        "candidate_occurrence_index": occurrence_index,
        "group_order_is_first_occurrence_order": True,
        "all_candidate_occurrences_retained": True,
        "candidate_occurrence_order_preserved": True,
        "candidate_occurrence_multiplicity_preserved": True,
        "distinct_group_inequivalence_interpreted": False,
        "own_canon_lookup_performed": False,
        "external_database_lookup_performed": False,
        "implementation_source_binding_required_by_consumer": True,
        "persistent_artifact_emitted": False,
        **{field: False for field in _FALSE_AUTHORITIES},
    }
    return body


def _validate_document(document: Any, projection: dict[str, Any]) -> dict[str, Any]:
    exact = _copy_exact(document)
    try:
        _schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise BoundedInternalIdentityPartitionRejected(
            "identity partition schema rejected the document") from exc
    expected_body = _partition_body(projection)
    if (
            exact["partition_id"] != _partition_id(exact["body"]) or
            exact["body"] != expected_body or
            exact["body"]["authority"] != AUTHORITY or
            any(exact["body"][field] is not False
                for field in _FALSE_AUTHORITIES)):
        raise BoundedInternalIdentityPartitionRejected(
            "identity partition changed its exact occurrence partition or "
            "authority boundary")
    return exact


def build_partition(scientific_projection: Any) -> dict[str, Any]:
    """Build one authority-false exact occurrence partition in memory."""
    projection = _require_projection(scientific_projection)
    body = _partition_body(projection)
    document = {
        "schema": SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "partition_id": _partition_id(body),
        "body": body,
    }
    return _validate_document(document, projection)


def validate_partition(
        document: Any, scientific_projection: Any) -> dict[str, Any]:
    """Replay the exact partition against the same validated projection."""
    projection = _require_projection(scientific_projection)
    return _validate_document(document, projection)
