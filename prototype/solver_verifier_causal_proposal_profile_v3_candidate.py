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


def _profile_name(arm: str) -> str:
    if type(arm) is str:
        for candidate, name in _PROFILE_NAME_ITEMS:
            if arm == candidate:
                return name
    raise CausalProposalProfileV3Rejected(
        "presolve differential arm is unsupported")


def _profile_items(arm: str) -> tuple[tuple[str, str], ...]:
    _profile_name(arm)
    environment = dict(_BASE_ITEMS)
    environment[PRESOLVE_CONTROL] = "0" if arm == "presolve_off" else "1"
    return tuple(sorted(environment.items()))


def _profile_document(arm: str) -> dict[str, Any]:
    items = _profile_items(arm)
    return {
        "schema": PROFILE_SCHEMA,
        "profile": _profile_name(arm),
        "arm": arm,
        "experimental_control": PRESOLVE_CONTROL,
        "experimental_value": dict(items)[PRESOLVE_CONTROL],
        "solver_environment": dict(items),
        "solver_environment_sha256": hashlib.sha256(CI.canonical_bytes([
            PROFILE_TAG, arm, list(items),
        ])).hexdigest(),
        "theory_boundary_registry_sha256": _REGISTRY_DIGEST,
        "theory_boundary_control_count": _CONTROL_COUNT,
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


_EXPECTED_PROFILE_BYTES = tuple(
    (arm, CI.canonical_bytes(_profile_document(arm))) for arm in ARMS)


def _expected_profile_bytes(arm: str) -> bytes:
    _profile_name(arm)
    for candidate, raw in _EXPECTED_PROFILE_BYTES:
        if arm == candidate:
            return raw
    raise CausalProposalProfileV3Rejected(
        "presolve differential arm is unsupported")


def validate_profile_document(
        document: dict[str, Any], arm: str) -> dict[str, Any]:
    if (
            type(document) is not dict or
            CI.canonical_bytes(document) != _expected_profile_bytes(arm)):
        raise CausalProposalProfileV3Rejected(
            "presolve arm profile changed exact content")
    return document


def profile_document(arm: str) -> dict[str, Any]:
    """Return a fresh copy of one fixed authority-free profile."""
    return CI.loads_exact_json(_expected_profile_bytes(arm).decode("utf-8"))


def profile_reference(arm: str) -> dict[str, Any]:
    raw = _expected_profile_bytes(arm)
    digest = hashlib.sha256(raw).hexdigest()
    return {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": "causal-proposal-solver-profile-sha256-" + digest,
        "artifact_schema": PROFILE_SCHEMA,
        "media_type": "application/json",
        "byte_count": len(raw),
        "sha256": digest,
    }


def validate_profiled_environment(
        environment: dict[str, str], arm: str) -> dict[str, str]:
    if (
            type(environment) is not dict or
            any(type(key) is not str or type(value) is not str
                for key, value in environment.items())):
        raise CausalProposalProfileV3Rejected(
            "profiled environment is not an exact string mapping")
    profile = dict(_profile_items(arm))
    if any(environment.get(key) != value for key, value in profile.items()):
        raise CausalProposalProfileV3Rejected(
            "profiled environment differs from its exact arm")
    if any(key in environment for key in set(SCRUB_KEYS) - set(profile)):
        raise CausalProposalProfileV3Rejected(
            "profiled environment retained a scrubbed ambient control")
    return dict(environment)


def build_profiled_environment(
        environment: dict[str, str], arm: str) -> dict[str, str]:
    if (
            type(environment) is not dict or
            any(type(key) is not str or type(value) is not str
                for key, value in environment.items())):
        raise CausalProposalProfileV3Rejected(
            "presolve differential environment is not a string mapping")
    clean = dict(environment)
    for key in SCRUB_KEYS:
        clean.pop(key, None)
    clean.update(_profile_items(arm))
    return validate_profiled_environment(clean, arm)


def validate_exact_pair() -> tuple[dict[str, Any], dict[str, Any]]:
    off = profile_document("presolve_off")
    on = profile_document("presolve_on")
    off_environment = off["solver_environment"]
    on_environment = on["solver_environment"]
    differences = {
        key for key in set(off_environment) | set(on_environment)
        if off_environment.get(key) != on_environment.get(key)}
    if differences != {PRESOLVE_CONTROL}:
        raise CausalProposalProfileV3Rejected(
            "presolve arms differ outside the one reviewed control")
    return off, on

validate_exact_pair()
