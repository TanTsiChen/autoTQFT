#!/usr/bin/env python3
"""Exact, authority-free profiles for the full-determinant C4 toric probe.

Both arms start from the reviewed localized-v7 exact-GB profile and enable the
same complete associator-determinant toric analysis.  The v8 arm preserves the
original unbounded candidate probe.  Its v9 successor changes only that
untrusted shortcut: each bounded-membership stage receives a finite watchdog
budget.  A miss or timeout in either arm falls through to the unchanged
complete localized-v7 exact route.  This module fixes proposer profiles only;
it neither launches a solver nor qualifies a toric certificate or strategy.
"""

from __future__ import annotations

import hashlib
from typing import Any

import canonical_identity as CI
import solver_verifier_causal_proposal_exact_gb_profile_v4_candidate as V4


PROFILE_SCHEMA = (
    "causal-proposal-toric-full-determinant-profile@v5-candidate")
PROFILE_TAG = "autotqft-causal-proposal-toric-full-determinant-profile@v5"
ARM = "exact_gb_toric_full_determinant_v8"
BOUNDED_ARM = "exact_gb_toric_full_determinant_bounded_v9"
ARMS = (ARM, BOUNDED_ARM)
PROFILE_NAME = (
    "fixed-experimental-exact-scalar-fr-toric-full-determinant-v8@v5-candidate")
BOUNDED_PROFILE_NAME = (
    "fixed-experimental-exact-scalar-fr-toric-full-determinant-bounded-"
    "v9@v5-candidate")
FULL_DETERMINANT_CONTROL = "AUTOTQFT_C4_TORIC_FULL_DETERMINANT"
BRANCH_VARIABLE_CONTROL = "AUTOTQFT_C4_TORIC_MAX_BRANCH_VARIABLES"
EXACT_PROBE_CONTROL = "AUTOTQFT_C4_TORIC_EXACT_PROBE_BUDGET"
BOUNDED_STAGE_CONTROL = "AUTOTQFT_C4_BOUNDED_STAGE_BUDGET"
FULL_DETERMINANT_VALUE = "1"
BRANCH_VARIABLE_VALUE = "12"
EXACT_PROBE_VALUE = "0"
# This limits only the nonauthoritative membership shortcut.  It is generous
# relative to the completed small prefixes while preventing one observed
# generator-prefix complexity cliff from occupying the worker for days.
BOUNDED_STAGE_VALUE = "900"
FALLBACK_ARM = "exact_gb_localized_m1_incremental_std_v7"
FALLBACK_STRATEGY = "localized_m1_incremental_std_v7"
EXACT_GB_CONTROL = V4.EXACT_GB_CONTROL
PRESOLVE_CONTROL = V4.PRESOLVE_CONTROL
SCRUB_KEYS = tuple(V4.SCRUB_KEYS)

_BASE_DOCUMENT = V4.profile_document(FALLBACK_ARM)
_BASE_ITEMS = tuple(sorted(_BASE_DOCUMENT["solver_environment"].items()))
_REGISTRY_DIGEST = _BASE_DOCUMENT["theory_boundary_registry_sha256"]
_CONTROL_COUNT = _BASE_DOCUMENT["theory_boundary_control_count"]
_PROFILE_NAME_ITEMS = (
    (ARM, PROFILE_NAME),
    (BOUNDED_ARM, BOUNDED_PROFILE_NAME),
)
_TORIC_ITEMS = (
    (FULL_DETERMINANT_CONTROL, FULL_DETERMINANT_VALUE),
    (BRANCH_VARIABLE_CONTROL, BRANCH_VARIABLE_VALUE),
    (EXACT_PROBE_CONTROL, EXACT_PROBE_VALUE),
)
_BOUNDED_ITEMS = ((BOUNDED_STAGE_CONTROL, BOUNDED_STAGE_VALUE),)
if dict(_BASE_ITEMS).get(PRESOLVE_CONTROL) != "1":
    raise RuntimeError("localized-v7 baseline changed presolve contract")
if dict(_BASE_ITEMS).get(EXACT_GB_CONTROL) != FALLBACK_STRATEGY:
    raise RuntimeError("localized-v7 baseline changed exact fallback")
if any(key in dict(_BASE_ITEMS) for key, _value in _TORIC_ITEMS):
    raise RuntimeError("localized-v7 baseline unexpectedly fixes toric controls")
if any(key not in SCRUB_KEYS for key, _value in _TORIC_ITEMS):
    raise RuntimeError("toric profile control is absent from the scrub registry")
if BOUNDED_STAGE_CONTROL in dict(_BASE_ITEMS):
    raise RuntimeError("localized-v7 baseline unexpectedly fixes stage budget")
if BOUNDED_STAGE_CONTROL not in SCRUB_KEYS:
    raise RuntimeError("bounded stage budget is absent from the scrub registry")


class CausalProposalToricProfileV5Rejected(ValueError):
    """The fixed toric proposer profile changed exact contract."""


def _profile_name(selected: str) -> str:
    if type(selected) is str:
        for arm, name in _PROFILE_NAME_ITEMS:
            if selected == arm:
                return name
    raise CausalProposalToricProfileV5Rejected(
        "toric full-determinant arm is unsupported: profile")


def _toric_items(selected: str) -> tuple[tuple[str, str], ...]:
    _profile_name(selected)
    return _TORIC_ITEMS + (
        _BOUNDED_ITEMS if selected == BOUNDED_ARM else ())


def _profile_items(selected: str) -> tuple[tuple[str, str], ...]:
    environment = dict(_BASE_ITEMS)
    environment.update(dict(_toric_items(selected)))
    return tuple(sorted(environment.items()))


def _profile_document(selected: str) -> dict[str, Any]:
    items = _profile_items(selected)
    environment = dict(items)
    document = {
        "schema": PROFILE_SCHEMA,
        "profile": _profile_name(selected),
        "arm": selected,
        "experimental_control": FULL_DETERMINANT_CONTROL,
        "experimental_value": environment[FULL_DETERMINANT_CONTROL],
        "fixed_presolve_control": PRESOLVE_CONTROL,
        "fixed_presolve_value": environment[PRESOLVE_CONTROL],
        "fixed_exact_gb_control": EXACT_GB_CONTROL,
        "fixed_exact_gb_value": environment[EXACT_GB_CONTROL],
        "fixed_toric_branch_control": BRANCH_VARIABLE_CONTROL,
        "fixed_toric_branch_value": environment[BRANCH_VARIABLE_CONTROL],
        "fixed_toric_exact_probe_control": EXACT_PROBE_CONTROL,
        "fixed_toric_exact_probe_value": environment[EXACT_PROBE_CONTROL],
        "fallback_profile_arm": FALLBACK_ARM,
        "solver_environment": environment,
        "solver_environment_sha256": hashlib.sha256(CI.canonical_bytes([
            PROFILE_TAG, selected, list(items),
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
        "toric_certificate_qualification_authority": False,
        "exact_backend_equivalence_authority": False,
        "category_equivalence_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "standalone_authority": False,
    }
    if selected == BOUNDED_ARM:
        document["fixed_bounded_stage_control"] = BOUNDED_STAGE_CONTROL
        document["fixed_bounded_stage_value"] = environment[
            BOUNDED_STAGE_CONTROL]
    return document


_BASE_PROFILE_BYTES = CI.canonical_bytes(_BASE_DOCUMENT)
_EXPECTED_PROFILE_BYTES = tuple(
    (arm, CI.canonical_bytes(_profile_document(arm))) for arm in ARMS)


def _expected_profile_bytes(selected: str) -> bytes:
    _profile_name(selected)
    for arm, raw in _EXPECTED_PROFILE_BYTES:
        if selected == arm:
            return raw
    raise CausalProposalToricProfileV5Rejected(
        "toric full-determinant arm is unsupported")


def validate_profile_document(
        document: dict[str, Any], selected: str) -> dict[str, Any]:
    if (
            type(document) is not dict or
            CI.canonical_bytes(document) != _expected_profile_bytes(selected)):
        raise CausalProposalToricProfileV5Rejected(
            "toric full-determinant profile changed exact content")
    return document


def profile_document(selected: str) -> dict[str, Any]:
    """Return a fresh copy of one fixed authority-free profile."""
    return CI.loads_exact_json(
        _expected_profile_bytes(selected).decode("utf-8"))


def profile_reference(selected: str) -> dict[str, Any]:
    raw = _expected_profile_bytes(selected)
    digest = hashlib.sha256(raw).hexdigest()
    return {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": (
            "causal-proposal-toric-full-determinant-profile-sha256-" +
            digest),
        "artifact_schema": PROFILE_SCHEMA,
        "media_type": "application/json",
        "byte_count": len(raw),
        "sha256": digest,
    }


def validate_profiled_environment(
        environment: dict[str, str], selected: str) -> dict[str, str]:
    if (
            type(environment) is not dict or
            any(type(key) is not str or type(value) is not str
                for key, value in environment.items())):
        raise CausalProposalToricProfileV5Rejected(
            "toric environment is not an exact string mapping")
    profile = dict(_profile_items(selected))
    if any(environment.get(key) != value for key, value in profile.items()):
        raise CausalProposalToricProfileV5Rejected(
            "toric environment differs from the fixed arm")
    if any(key in environment for key in set(SCRUB_KEYS) - set(profile)):
        raise CausalProposalToricProfileV5Rejected(
            "toric environment retained a scrubbed ambient control")
    return dict(environment)


def build_profiled_environment(
        environment: dict[str, str], selected: str) -> dict[str, str]:
    if (
            type(environment) is not dict or
            any(type(key) is not str or type(value) is not str
                for key, value in environment.items())):
        raise CausalProposalToricProfileV5Rejected(
            "toric ambient environment is not a string mapping")
    clean = dict(environment)
    for key in SCRUB_KEYS:
        clean.pop(key, None)
    clean.update(_profile_items(selected))
    return validate_profiled_environment(clean, selected)


def validate_toric_successor(
        selected: str = ARM) -> tuple[dict[str, Any], dict[str, Any]]:
    base = CI.loads_exact_json(_BASE_PROFILE_BYTES.decode("utf-8"))
    successor = profile_document(selected)
    base_environment = base["solver_environment"]
    successor_environment = successor["solver_environment"]
    differences = {
        key for key in set(base_environment) | set(successor_environment)
        if base_environment.get(key) != successor_environment.get(key)}
    if differences != {key for key, _value in _toric_items(selected)}:
        raise CausalProposalToricProfileV5Rejected(
            "toric successor differs outside its exact controls")
    if (
            successor_environment[PRESOLVE_CONTROL] != "1" or
            successor_environment[EXACT_GB_CONTROL] != FALLBACK_STRATEGY):
        raise CausalProposalToricProfileV5Rejected(
            "toric successor changed its complete exact fallback")
    if selected == BOUNDED_ARM:
        predecessor = profile_document(ARM)["solver_environment"]
        bounded_differences = {
            key for key in set(predecessor) | set(successor_environment)
            if predecessor.get(key) != successor_environment.get(key)}
        if bounded_differences != {BOUNDED_STAGE_CONTROL}:
            raise CausalProposalToricProfileV5Rejected(
                "bounded toric successor changed more than its watchdog")
    return base, successor


validate_toric_successor()
validate_toric_successor(BOUNDED_ARM)
