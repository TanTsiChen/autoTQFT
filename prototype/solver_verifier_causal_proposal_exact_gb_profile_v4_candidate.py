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


def _make_public_api():
    """Capture the complete fixed pair outside mutable module-global state."""
    canonical_bytes = CI.canonical_bytes
    canonical_loads = CI.loads_exact_json
    sha256 = hashlib.sha256
    arms = tuple(ARMS)
    names = tuple(_PROFILE_NAME_ITEMS)
    strategies = tuple(_STRATEGY_ITEMS)
    base_items = tuple(_BASE_ITEMS)
    scrub_keys = tuple(SCRUB_KEYS)
    schema = PROFILE_SCHEMA
    tag = PROFILE_TAG
    exact_control = EXACT_GB_CONTROL
    presolve_control = PRESOLVE_CONTROL
    registry_digest = _REGISTRY_DIGEST
    control_count = _CONTROL_COUNT

    def selected(items, arm: str, label: str) -> str:
        if type(arm) is str:
            for candidate, value in items:
                if arm == candidate:
                    return value
        raise CausalProposalExactGBProfileV4Rejected(
            "exact GB differential arm is unsupported: " + label)

    def name_impl(arm: str) -> str:
        return selected(names, arm, "profile")

    def strategy_impl(arm: str) -> str:
        return selected(strategies, arm, "strategy")

    def items_impl(arm: str) -> tuple[tuple[str, str], ...]:
        environment = dict(base_items)
        environment[exact_control] = strategy_impl(arm)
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
            "experimental_control": exact_control,
            "experimental_value": dict(items)[exact_control],
            "fixed_presolve_control": presolve_control,
            "fixed_presolve_value": dict(items)[presolve_control],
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
            "exact_backend_equivalence_authority": False,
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
        strategy_impl(arm)
        for candidate, raw in expected:
            if arm == candidate:
                return raw
        raise CausalProposalExactGBProfileV4Rejected(
            "exact GB differential arm is unsupported")

    def validate_impl(document: dict[str, Any], arm: str) -> dict[str, Any]:
        if (
                type(document) is not dict or
                canonical_bytes(document) != expected_impl(arm)):
            raise CausalProposalExactGBProfileV4Rejected(
                "exact GB arm profile changed exact content")
        return document

    def validate_profile_public(
            document: dict[str, Any], arm: str) -> dict[str, Any]:
        if validate_profile_document is not validate_profile_public:
            raise CausalProposalExactGBProfileV4Rejected(
                "exact GB profile validator binding changed")
        return validate_impl(document, arm)

    def profile_public(arm: str) -> dict[str, Any]:
        if profile_document is not profile_public:
            raise CausalProposalExactGBProfileV4Rejected(
                "exact GB profile document binding changed")
        return validate_impl(document_impl(arm), arm)

    def reference_public(arm: str) -> dict[str, Any]:
        if profile_reference is not reference_public:
            raise CausalProposalExactGBProfileV4Rejected(
                "exact GB profile reference binding changed")
        raw = expected_impl(arm)
        digest = sha256(raw).hexdigest()
        return {
            "schema": "scientific-artifact-reference@v1",
            "artifact_id": "causal-proposal-exact-gb-profile-sha256-" + digest,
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
            raise CausalProposalExactGBProfileV4Rejected(
                "exact GB environment is not an exact string mapping")
        profile = dict(items_impl(arm))
        if any(environment.get(key) != value for key, value in profile.items()):
            raise CausalProposalExactGBProfileV4Rejected(
                "exact GB environment differs from its exact arm")
        forbidden = set(scrub_keys) - set(profile)
        if any(key in environment for key in forbidden):
            raise CausalProposalExactGBProfileV4Rejected(
                "exact GB environment retained a scrubbed ambient control")
        return dict(environment)

    def build_environment_public(
            environment: dict[str, str], arm: str) -> dict[str, str]:
        if build_profiled_environment is not build_environment_public:
            raise CausalProposalExactGBProfileV4Rejected(
                "exact GB environment builder binding changed")
        if (
                type(environment) is not dict or
                any(type(key) is not str or type(value) is not str
                    for key, value in environment.items())):
            raise CausalProposalExactGBProfileV4Rejected(
                "exact GB ambient environment is not a string mapping")
        clean = dict(environment)
        for key in scrub_keys:
            clean.pop(key, None)
        clean.update(items_impl(arm))
        return validate_environment_impl(clean, arm)

    def validate_environment_public(
            environment: dict[str, str], arm: str) -> dict[str, str]:
        if validate_profiled_environment is not validate_environment_public:
            raise CausalProposalExactGBProfileV4Rejected(
                "exact GB environment validator binding changed")
        return validate_environment_impl(environment, arm)

    def validate_pair_public() -> tuple[dict[str, Any], dict[str, Any]]:
        if validate_exact_pair is not validate_pair_public:
            raise CausalProposalExactGBProfileV4Rejected(
                "exact GB pair validator binding changed")
        standard = canonical_loads(expected_impl("exact_gb_std").decode("utf-8"))
        incremental = canonical_loads(
            expected_impl("exact_gb_incremental_std_v1").decode("utf-8"))
        standard_environment = standard["solver_environment"]
        incremental_environment = incremental["solver_environment"]
        differences = {
            key for key in set(standard_environment) | set(incremental_environment)
            if standard_environment.get(key) != incremental_environment.get(key)}
        if differences != {exact_control}:
            raise CausalProposalExactGBProfileV4Rejected(
                "exact GB arms differ outside the one reviewed control")
        if (
                standard_environment[presolve_control] != "1" or
                incremental_environment[presolve_control] != "1"):
            raise CausalProposalExactGBProfileV4Rejected(
                "exact GB pair changed the fixed presolve-on baseline")
        return standard, incremental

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
