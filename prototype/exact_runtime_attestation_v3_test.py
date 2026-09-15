"""Focused immutability and portability controls for the C7 runtime overlay."""

import copy
import json
import os

import jsonschema

from autotqft.backends import exact_runtime as V1
import exact_runtime_attestation_v3 as V3


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("exact-runtime v3 accepted " + label)


def _rehash(attestation):
    attestation["attestation_id"] = V3._attestation_id(
        attestation["observation_context"], attestation["body"])
    return attestation


def main():
    environment = dict(os.environ)
    attestation = V3.observe(environment, repo=REPO)
    V3.validate_live(attestation, repo=REPO)
    V3.validate_recorded(attestation, repo=REPO)
    assert attestation["schema"] == V3.SCHEMA
    assert attestation["observation_context"] == V3.OBSERVATION_CONTEXT
    assert set(attestation["body"]) == set(V1.REQUIRED_KEYS)
    assert attestation["attestation_id"].startswith(
        "exact-runtime-attestation-v3-sha256:")

    surrogate = V3._surrogate(attestation["body"])
    V1.validate_live(surrogate, repo=REPO)
    assert surrogate["schema"] == V1.SCHEMA
    assert surrogate["attestation_id"] != attestation["attestation_id"]
    wrong_engine = copy.deepcopy(attestation)
    wrong_engine["body"] = V1.observe({}, python_exact=True)["body"]
    rejects(lambda: V3.validate_recorded(_rehash(wrong_engine)),
            "a Python primary observation as independent native C7")

    wrong_context = copy.deepcopy(attestation)
    wrong_context["observation_context"] = V3.BASE_VALIDATION_CONTEXT
    _rehash(wrong_context)
    rejects(
        lambda: V3.validate_recorded(wrong_context, repo=REPO),
        "a v1 context in the v3 envelope")
    stale = copy.deepcopy(attestation)
    stale["body"]["oscar_environment"]["manifest_toml_sha256"] = "0" * 64
    _rehash(stale)
    V3.validate_recorded(stale, repo=object())
    rejects(
        lambda: V3.validate_live(stale, repo=REPO),
        "a stale pinned manifest for fresh execution")
    altered = copy.deepcopy(attestation)
    altered["body"]["oscar_environment"]["manifest_toml_sha256"] = "0" * 64
    rejects(lambda: V3.validate_recorded(altered), "altered recorded bytes")
    rejects(
        lambda: V3.observe(
            environment,
            observation_context=V3.BASE_VALIDATION_CONTEXT,
            repo=REPO),
        "an unsupported observation context")

    encoded = json.dumps(attestation, sort_keys=True)
    for physical_path in (
            REPO,
            environment["JULIA_BIN"],
            environment["JULIA_VERIFY_PROJECT"]):
        assert physical_path not in encoded

    print(
        "exact_runtime_attestation_v3_test: immutable v1 body validation, "
        "domain-separated C7 context, pinned-environment rejection, and "
        "path-free portability passed")


if __name__ == "__main__":
    main()
