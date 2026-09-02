#!/usr/bin/env python3
"""Exact, authority-free profiles for focused C4 Groebner experiments.

All arms reuse the reviewed presolve-on scalar F/R environment.  The sole
experimental dimension is ``AUTOTQFT_C4_EXACT_GB``: one arm selects the
ordinary complete ``std`` computation, the complete ``incremental_std_v1``
computation, one of its complete coverage-ordered successors, or the complete
batch experiments.  The localized-first arm additionally selects the exact
all-M1 Rabinowitsch presentation qualified by the C4 witness tests.  This
module only fixes profiles; it does not launch a solver, validate a proposal,
or authorize a strategy switch.
"""

from __future__ import annotations

import hashlib
from typing import Any

import canonical_identity as CI
import solver_verifier_causal_proposal_profile_v3_candidate as V3


PROFILE_SCHEMA = "causal-proposal-exact-gb-profile@v4-candidate"
PROFILE_TAG = "autotqft-causal-proposal-exact-gb-profile@v4"
EXACT_GB_CONTROL = "AUTOTQFT_C4_EXACT_GB"
PRESOLVE_CONTROL = V3.PRESOLVE_CONTROL
ARMS = (
    "exact_gb_std",
    "exact_gb_incremental_std_v1",
    "exact_gb_incremental_coverage_std_v2",
    "exact_gb_incremental_term_coverage_std_v3",
    "exact_gb_incremental_batch8_std_v4",
    "exact_gb_incremental_batch8_mstd_v5",
    "exact_gb_incremental_batch4_mstd_v6",
    "exact_gb_localized_m1_incremental_std_v7",
)
_PROFILE_NAME_ITEMS = (
    ("exact_gb_std", "fixed-experimental-exact-scalar-fr-gb-std@v4-candidate"),
    (
        "exact_gb_incremental_std_v1",
        "fixed-experimental-exact-scalar-fr-gb-incremental-std-v1@v4-candidate",
    ),
    (
        "exact_gb_incremental_coverage_std_v2",
        "fixed-experimental-exact-scalar-fr-gb-incremental-coverage-std-v2@v4-candidate",
    ),
    (
        "exact_gb_incremental_term_coverage_std_v3",
        "fixed-experimental-exact-scalar-fr-gb-incremental-term-coverage-std-v3@v4-candidate",
    ),
    (
        "exact_gb_incremental_batch8_std_v4",
        "fixed-experimental-exact-scalar-fr-gb-incremental-batch8-std-v4@v4-candidate",
    ),
    (
        "exact_gb_incremental_batch8_mstd_v5",
        "fixed-experimental-exact-scalar-fr-gb-incremental-batch8-mstd-v5@v4-candidate",
    ),
    (
        "exact_gb_incremental_batch4_mstd_v6",
        "fixed-experimental-exact-scalar-fr-gb-incremental-batch4-mstd-v6@v4-candidate",
    ),
    (
        "exact_gb_localized_m1_incremental_std_v7",
        "fixed-experimental-exact-scalar-fr-gb-localized-m1-incremental-std-v7@v4-candidate",
    ),
)
_STRATEGY_ITEMS = (
    ("exact_gb_std", "std"),
    ("exact_gb_incremental_std_v1", "incremental_std_v1"),
    (
        "exact_gb_incremental_coverage_std_v2",
        "incremental_coverage_std_v2",
    ),
    (
        "exact_gb_incremental_term_coverage_std_v3",
        "incremental_term_coverage_std_v3",
    ),
    (
        "exact_gb_incremental_batch8_std_v4",
        "incremental_batch8_std_v4",
    ),
    (
        "exact_gb_incremental_batch8_mstd_v5",
        "incremental_batch8_mstd_v5",
    ),
    (
        "exact_gb_incremental_batch4_mstd_v6",
        "incremental_batch4_mstd_v6",
    ),
    (
        "exact_gb_localized_m1_incremental_std_v7",
        "localized_m1_incremental_std_v7",
    ),
)

SCRUB_KEYS = tuple(V3.SCRUB_KEYS)
_BASE_DOCUMENT = V3.profile_document("presolve_on")
_BASE_ITEMS = tuple(sorted(_BASE_DOCUMENT["solver_environment"].items()))
_REGISTRY_DIGEST = _BASE_DOCUMENT["theory_boundary_registry_sha256"]
_CONTROL_COUNT = _BASE_DOCUMENT["theory_boundary_control_count"]
if dict(_BASE_ITEMS).get(PRESOLVE_CONTROL) != "1":
    raise RuntimeError("reviewed presolve-on baseline changed")
if EXACT_GB_CONTROL in dict(_BASE_ITEMS):
    raise RuntimeError("reviewed baseline unexpectedly fixes exact GB strategy")
if EXACT_GB_CONTROL not in SCRUB_KEYS:
    raise RuntimeError("exact GB strategy is absent from the scrub registry")


class CausalProposalExactGBProfileV4Rejected(ValueError):
    """A selected exact-GB arm or environment changed contract."""


def _selected(items, arm: str, label: str) -> str:
    if type(arm) is str:
        for candidate, value in items:
            if arm == candidate:
                return value
    raise CausalProposalExactGBProfileV4Rejected(
        "exact GB differential arm is unsupported: " + label)


def _profile_items(arm: str) -> tuple[tuple[str, str], ...]:
    environment = dict(_BASE_ITEMS)
    environment[EXACT_GB_CONTROL] = _selected(
        _STRATEGY_ITEMS, arm, "strategy")
    return tuple(sorted(environment.items()))


def _profile_document(arm: str) -> dict[str, Any]:
    items = _profile_items(arm)
    return {
        "schema": PROFILE_SCHEMA,
        "profile": _selected(_PROFILE_NAME_ITEMS, arm, "profile"),
        "arm": arm,
        "experimental_control": EXACT_GB_CONTROL,
        "experimental_value": dict(items)[EXACT_GB_CONTROL],
        "fixed_presolve_control": PRESOLVE_CONTROL,
        "fixed_presolve_value": dict(items)[PRESOLVE_CONTROL],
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
        "exact_backend_equivalence_authority": False,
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
    _selected(_STRATEGY_ITEMS, arm, "strategy")
    for candidate, raw in _EXPECTED_PROFILE_BYTES:
        if arm == candidate:
            return raw
    raise CausalProposalExactGBProfileV4Rejected(
        "exact GB differential arm is unsupported")


def validate_profile_document(
        document: dict[str, Any], arm: str) -> dict[str, Any]:
    if (
            type(document) is not dict or
            CI.canonical_bytes(document) != _expected_profile_bytes(arm)):
        raise CausalProposalExactGBProfileV4Rejected(
            "exact GB arm profile changed exact content")
    return document


def profile_document(arm: str) -> dict[str, Any]:
    """Return a fresh copy of one fixed authority-free profile."""
    return CI.loads_exact_json(_expected_profile_bytes(arm).decode("utf-8"))


def profile_reference(arm: str) -> dict[str, Any]:
    raw = _expected_profile_bytes(arm)
    digest = hashlib.sha256(raw).hexdigest()
    return {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": "causal-proposal-exact-gb-profile-sha256-" + digest,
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
        raise CausalProposalExactGBProfileV4Rejected(
            "exact GB environment is not an exact string mapping")
    profile = dict(_profile_items(arm))
    if any(environment.get(key) != value for key, value in profile.items()):
        raise CausalProposalExactGBProfileV4Rejected(
            "exact GB environment differs from its exact arm")
    if any(key in environment for key in set(SCRUB_KEYS) - set(profile)):
        raise CausalProposalExactGBProfileV4Rejected(
            "exact GB environment retained a scrubbed ambient control")
    return dict(environment)


def build_profiled_environment(
        environment: dict[str, str], arm: str) -> dict[str, str]:
    if (
            type(environment) is not dict or
            any(type(key) is not str or type(value) is not str
                for key, value in environment.items())):
        raise CausalProposalExactGBProfileV4Rejected(
            "exact GB ambient environment is not a string mapping")
    clean = dict(environment)
    for key in SCRUB_KEYS:
        clean.pop(key, None)
    clean.update(_profile_items(arm))
    return validate_profiled_environment(clean, arm)


def validate_exact_pair() -> tuple[dict[str, Any], dict[str, Any]]:
    standard = profile_document("exact_gb_std")
    incremental = profile_document("exact_gb_incremental_std_v1")
    standard_environment = standard["solver_environment"]
    incremental_environment = incremental["solver_environment"]
    differences = {
        key for key in set(standard_environment) | set(incremental_environment)
        if standard_environment.get(key) != incremental_environment.get(key)}
    if differences != {EXACT_GB_CONTROL}:
        raise CausalProposalExactGBProfileV4Rejected(
            "exact GB arms differ outside the one reviewed control")
    if (
            standard_environment[PRESOLVE_CONTROL] != "1" or
            incremental_environment[PRESOLVE_CONTROL] != "1"):
        raise CausalProposalExactGBProfileV4Rejected(
            "exact GB pair changed the fixed presolve-on baseline")
    return standard, incremental

validate_exact_pair()
