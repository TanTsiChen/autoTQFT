"""Focused immutability and portability controls for the C6 runtime overlay."""

import copy
import json
import os

import jsonschema

from autotqft.backends import exact_runtime as V1
import exact_runtime_attestation_v2 as V2


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("exact-runtime v2 accepted " + label)


def _rehash(attestation):
    attestation["attestation_id"] = V2._attestation_id(
        attestation["observation_context"], attestation["body"])
    return attestation


def main():
    environment = dict(os.environ)
    attestation = V2.observe(environment, repo=REPO)
    V2.validate_live(attestation, repo=REPO)
    V2.validate_recorded(attestation, repo=REPO)
    assert attestation["schema"] == V2.SCHEMA
    assert attestation["observation_context"] == V2.OBSERVATION_CONTEXT
    assert set(attestation["body"]) == set(V1.REQUIRED_KEYS)
    assert attestation["attestation_id"].startswith(
        "exact-runtime-attestation-v2-sha256:")

    # The immutable v1 body remains the validator of every environment field;
    # only the context and identity domain are new.
    surrogate = V2._surrogate(attestation["body"])
    V1.validate_live(surrogate, repo=REPO)
    assert surrogate["schema"] == V1.SCHEMA
    assert surrogate["attestation_id"] != attestation["attestation_id"]

    wrong_context = copy.deepcopy(attestation)
    wrong_context["observation_context"] = V2.BASE_VALIDATION_CONTEXT
    _rehash(wrong_context)
    rejects(
        lambda: V2.validate_recorded(wrong_context, repo=REPO),
        "a v1 context in the v2 envelope")
    stale = copy.deepcopy(attestation)
    stale["body"]["oscar_environment"]["manifest_toml_sha256"] = "0" * 64
    _rehash(stale)
    rejects(
        lambda: V2.validate_recorded(stale, repo=REPO),
        "a stale pinned manifest")
    rejects(
        lambda: V2.observe(
            environment,
            observation_context=V2.BASE_VALIDATION_CONTEXT,
            repo=REPO),
        "an unsupported observation context")

    encoded = json.dumps(attestation, sort_keys=True)
    for physical_path in (
            REPO,
            environment["JULIA_BIN"],
            environment["JULIA_VERIFY_PROJECT"]):
        assert physical_path not in encoded

    print(
        "exact_runtime_attestation_v2_test: immutable v1 body validation, "
        "domain-separated C6 context, pinned-environment rejection, and "
        "path-free portability passed")


if __name__ == "__main__":
    main()
