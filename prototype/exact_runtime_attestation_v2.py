"""Versioned C6 context over the immutable exact-runtime v1 body.

The v2 overlay adds only a domain-separated observation context for the
receipt-backed independent C6 process.  Runtime observation and every pinned
environment check remain delegated to the unchanged v1 implementation.  No
machine-local path is persisted.
"""

import hashlib
import json
import os
from functools import lru_cache

import jsonschema

import exact_runtime_attestation as V1


SCHEMA = "exact-runtime-attestation@v2"
OBSERVATION_CONTEXT = "cr1_successor_independent_c6_process"
BASE_VALIDATION_CONTEXT = "first_positive_fresh_replay_process"
REQUIRED_KEYS = V1.REQUIRED_KEYS

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "exact_runtime_attestation_v2.schema.json")


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _attestation_id(context, body):
    return "exact-runtime-attestation-v2-sha256:" + _sha256(
        b"autoTQFT\0exact-runtime-attestation@v2\0" +
        _canonical_bytes({"observation_context": context, "body": body}))


@lru_cache(maxsize=1)
def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return schema


def _surrogate(body):
    return {
        "schema": V1.SCHEMA,
        "attestation_id": V1._attestation_id(
            BASE_VALIDATION_CONTEXT, body),
        "observation_context": BASE_VALIDATION_CONTEXT,
        "body": body,
    }


def _validate_envelope(attestation):
    jsonschema.Draft202012Validator(_load_schema()).validate(attestation)
    if (
            not isinstance(attestation, dict) or
            set(attestation) != {
                "schema", "attestation_id", "observation_context", "body"} or
            attestation["schema"] != SCHEMA or
            attestation["observation_context"] != OBSERVATION_CONTEXT or
            set(attestation["body"]) != set(REQUIRED_KEYS) or
            attestation["attestation_id"] != _attestation_id(
                attestation["observation_context"], attestation["body"])):
        raise ValueError("invalid exact-runtime v2 attestation")
    return attestation


def observe(
        environment, *, observation_context=OBSERVATION_CONTEXT,
        operational_timeout_seconds=None, repo=V1.REPO):
    if observation_context != OBSERVATION_CONTEXT:
        raise ValueError("unsupported exact-runtime v2 observation context")
    base = V1.observe(
        environment,
        observation_context=BASE_VALIDATION_CONTEXT,
        operational_timeout_seconds=operational_timeout_seconds,
        repo=repo)
    body = base["body"]
    attestation = {
        "schema": SCHEMA,
        "attestation_id": _attestation_id(observation_context, body),
        "observation_context": observation_context,
        "body": body,
    }
    return validate_live(attestation, repo=repo)


def validate_recorded(attestation, *, repo=V1.REPO):
    _validate_envelope(attestation)
    V1.validate_recorded(_surrogate(attestation["body"]), repo=repo)
    return attestation


def validate_live(attestation, *, repo=V1.REPO):
    _validate_envelope(attestation)
    V1.validate_live(_surrogate(attestation["body"]), repo=repo)
    return attestation


def validate(attestation, *, repo=V1.REPO):
    return validate_recorded(attestation, repo=repo)


def canonical_digest(attestation, *, repo=V1.REPO):
    validate_recorded(attestation, repo=repo)
    return _sha256(_canonical_bytes(attestation))
