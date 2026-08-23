#!/usr/bin/env python3
"""Two exact, authority-free solver profiles for one presolve differential.

The profiles are deliberately not caller-extensible.  They are the reviewed
production scalar F/R environment with exactly one experimental dimension:
``AUTOTQFT_PENTAGON_PRESOLVE`` is either ``"0"`` or ``"1"``.  Ambient
theory/source controls are scrubbed before the selected profile is installed.
"""

from __future__ import annotations

import hashlib
import os
from typing import Any

import canonical_identity as CI
import solver_verifier_causal_proposal_profile_v2_candidate as V2


PROFILE_SCHEMA = "causal-proposal-solver-profile@v3-candidate"
PROFILE_TAG = "autotqft-causal-proposal-solver-profile@v3"
PRESOLVE_CONTROL = "AUTOTQFT_PENTAGON_PRESOLVE"
ARMS = ("presolve_off", "presolve_on")
_PROFILE_NAME_ITEMS = (
    ("presolve_off", "reviewed-exact-scalar-fr-presolve-off@v3-candidate"),
    ("presolve_on", "reviewed-exact-scalar-fr-presolve-on@v3-candidate"),
)

SCRUB_KEYS = tuple(V2._SCRUB_KEYS)
_REGISTRY_DIGEST = V2._REGISTRY_DIGEST
_CONTROL_COUNT = len(V2._THEORY_CONTROLS)
_BASE_ITEMS = tuple(V2._PROFILE_ITEMS)
if dict(_BASE_ITEMS).get(PRESOLVE_CONTROL) != "1":
    raise RuntimeError("reviewed presolve baseline changed")


class CausalProposalProfileV3Rejected(ValueError):
    """A selected arm or exact profiled environment changed contract."""


def _make_public_api():
    """Capture every profile byte and callpoint outside module-global state."""
    canonical_bytes = CI.canonical_bytes
    canonical_loads = CI.loads_exact_json
    sha256 = hashlib.sha256
    arms = tuple(ARMS)
    names = tuple(_PROFILE_NAME_ITEMS)
    base_items = tuple(_BASE_ITEMS)
    scrub_keys = tuple(SCRUB_KEYS)
    schema = PROFILE_SCHEMA
    tag = PROFILE_TAG
    control = PRESOLVE_CONTROL
    registry_digest = _REGISTRY_DIGEST
    control_count = _CONTROL_COUNT

    def name_impl(arm: str) -> str:
        for candidate, name in names:
            if arm == candidate and type(arm) is str:
                return name
        raise CausalProposalProfileV3Rejected(
            "presolve differential arm is unsupported")

    def items_impl(arm: str) -> tuple[tuple[str, str], ...]:
        name_impl(arm)
        environment = dict(base_items)
        environment[control] = "0" if arm == "presolve_off" else "1"
        return tuple(sorted(environment.items()))

    def digest_impl(arm: str) -> str:
        return sha256(canonical_bytes([
            tag, arm, list(items_impl(arm)),
        ])).hexdigest()

    def document_impl(arm: str) -> dict[str, Any]:
        items = items_impl(arm)
        return {
            "schema": schema,
            "profile": name_impl(arm),
            "arm": arm,
            "experimental_control": control,
            "experimental_value": dict(items)[control],
            "solver_environment": dict(items),
            "solver_environment_sha256": digest_impl(arm),
            "theory_boundary_registry_sha256": registry_digest,
            "theory_boundary_control_count": control_count,
            "ambient_scrub_precedes_exact_profile_install": True,
            "source_blind": True,
            "solver_executed": False,
            "verifier_executed": False,
            "scientific_authority": False,
            "execution_authority": False,
            "categorifiability_authority": False,
            "category_validity_authority": False,
            "candidate_search_completeness_authority": False,
            "category_equivalence_authority": False,
            "admission_authority": False,
            "release_authority": False,
            "writer_authority": False,
            "product_authority": False,
            "standalone_authority": False,
        }

    expected = tuple(
        (arm, canonical_bytes(document_impl(arm))) for arm in arms)

    def expected_impl(arm: str) -> bytes:
        name_impl(arm)
        for candidate, raw in expected:
            if arm == candidate:
                return raw
        raise CausalProposalProfileV3Rejected(
            "presolve differential arm is unsupported")

    def validate_impl(document: dict[str, Any], arm: str) -> dict[str, Any]:
        if (
                type(document) is not dict or
                canonical_bytes(document) != expected_impl(arm)):
            raise CausalProposalProfileV3Rejected(
                "presolve arm profile changed exact content")
        return document

    def validate_profile_public(
            document: dict[str, Any], arm: str) -> dict[str, Any]:
        if validate_profile_document is not validate_profile_public:
            raise CausalProposalProfileV3Rejected(
                "presolve profile validator binding changed")
        return validate_impl(document, arm)

    def profile_public(arm: str) -> dict[str, Any]:
        if profile_document is not profile_public:
            raise CausalProposalProfileV3Rejected(
                "presolve profile document binding changed")
        return validate_impl(document_impl(arm), arm)

    def reference_public(arm: str) -> dict[str, Any]:
        if profile_reference is not reference_public:
            raise CausalProposalProfileV3Rejected(
                "presolve profile reference binding changed")
        raw = expected_impl(arm)
        digest = sha256(raw).hexdigest()
        return {
            "schema": "scientific-artifact-reference@v1",
            "artifact_id": "causal-proposal-solver-profile-sha256-" + digest,
            "artifact_schema": schema,
            "media_type": "application/json",
            "byte_count": len(raw),
            "sha256": digest,
        }

    def validate_environment_impl(
            environment: dict[str, str], arm: str) -> dict[str, str]:
        if (
                type(environment) is not dict or
                any(type(key) is not str or type(value) is not str
                    for key, value in environment.items())):
            raise CausalProposalProfileV3Rejected(
                "profiled environment is not an exact string mapping")
        profile = dict(items_impl(arm))
        if any(environment.get(key) != value for key, value in profile.items()):
            raise CausalProposalProfileV3Rejected(
                "profiled environment differs from its exact arm")
        forbidden = set(scrub_keys) - set(profile)
        if any(key in environment for key in forbidden):
            raise CausalProposalProfileV3Rejected(
                "profiled environment retained a scrubbed ambient control")
        return dict(environment)

    def build_environment_public(
            environment: dict[str, str], arm: str) -> dict[str, str]:
        if build_profiled_environment is not build_environment_public:
            raise CausalProposalProfileV3Rejected(
                "profiled environment builder binding changed")
        if (
                type(environment) is not dict or
                any(type(key) is not str or type(value) is not str
                    for key, value in environment.items())):
            raise CausalProposalProfileV3Rejected(
                "presolve differential environment is not a string mapping")
        clean = dict(environment)
        for key in scrub_keys:
            clean.pop(key, None)
        clean.update(items_impl(arm))
        return validate_environment_impl(clean, arm)

    def validate_environment_public(
            environment: dict[str, str], arm: str) -> dict[str, str]:
        if validate_profiled_environment is not validate_environment_public:
            raise CausalProposalProfileV3Rejected(
                "profiled environment validator binding changed")
        return validate_environment_impl(environment, arm)

    def validate_pair_public() -> tuple[dict[str, Any], dict[str, Any]]:
        if validate_exact_pair is not validate_pair_public:
            raise CausalProposalProfileV3Rejected(
                "presolve pair validator binding changed")
        off = canonical_loads(expected_impl("presolve_off").decode("utf-8"))
        on = canonical_loads(expected_impl("presolve_on").decode("utf-8"))
        off_environment = off["solver_environment"]
        on_environment = on["solver_environment"]
        differences = {
            key for key in set(off_environment) | set(on_environment)
            if off_environment.get(key) != on_environment.get(key)}
        if differences != {control}:
            raise CausalProposalProfileV3Rejected(
                "presolve arms differ outside the one reviewed control")
        return off, on

    return (
        validate_profile_public, profile_public, reference_public,
        build_environment_public, validate_environment_public,
        validate_pair_public,
    )


(
    validate_profile_document,
    profile_document,
    profile_reference,
    build_profiled_environment,
    validate_profiled_environment,
    validate_exact_pair,
) = _make_public_api()

del _make_public_api

validate_exact_pair()
