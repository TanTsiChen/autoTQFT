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


def _make_public_api():
    canonical_bytes = CI.canonical_bytes
    canonical_loads = CI.loads_exact_json
    sha256 = hashlib.sha256
    arm = ARM
    bounded_arm = BOUNDED_ARM
    arms = tuple(ARMS)
    profile_names = tuple(_PROFILE_NAME_ITEMS)
    schema = PROFILE_SCHEMA
    tag = PROFILE_TAG
    base_items = tuple(_BASE_ITEMS)
    toric_items = tuple(_TORIC_ITEMS)
    bounded_items = tuple(_BOUNDED_ITEMS)
    scrub_keys = tuple(SCRUB_KEYS)
    presolve_control = PRESOLVE_CONTROL
    exact_gb_control = EXACT_GB_CONTROL
    fallback_arm = FALLBACK_ARM
    fallback_strategy = FALLBACK_STRATEGY
    full_control = FULL_DETERMINANT_CONTROL
    branch_control = BRANCH_VARIABLE_CONTROL
    exact_probe_control = EXACT_PROBE_CONTROL
    bounded_stage_control = BOUNDED_STAGE_CONTROL
    registry_digest = _REGISTRY_DIGEST
    control_count = _CONTROL_COUNT
    base_expected = canonical_bytes(_BASE_DOCUMENT)

    def selected_value(items, selected: str, label: str) -> str:
        if type(selected) is str:
            for candidate, value in items:
                if selected == candidate:
                    return value
        raise CausalProposalToricProfileV5Rejected(
            "toric full-determinant arm is unsupported: " + label)

    def require_arm(selected: str) -> None:
        selected_value(profile_names, selected, "profile")

    def toric_items_impl(selected: str) -> tuple[tuple[str, str], ...]:
        require_arm(selected)
        return toric_items + (bounded_items if selected == bounded_arm else ())

    def items_impl(selected: str) -> tuple[tuple[str, str], ...]:
        require_arm(selected)
        environment = dict(base_items)
        environment.update(dict(toric_items_impl(selected)))
        return tuple(sorted(environment.items()))

    def digest_impl(selected: str) -> str:
        return sha256(canonical_bytes([
            tag, selected, list(items_impl(selected)),
        ])).hexdigest()

    def document_impl(selected: str) -> dict[str, Any]:
        items = items_impl(selected)
        environment = dict(items)
        document = {
            "schema": schema,
            "profile": selected_value(profile_names, selected, "profile"),
            "arm": selected,
            "experimental_control": full_control,
            "experimental_value": environment[full_control],
            "fixed_presolve_control": presolve_control,
            "fixed_presolve_value": environment[presolve_control],
            "fixed_exact_gb_control": exact_gb_control,
            "fixed_exact_gb_value": environment[exact_gb_control],
            "fixed_toric_branch_control": branch_control,
            "fixed_toric_branch_value": environment[branch_control],
            "fixed_toric_exact_probe_control": exact_probe_control,
            "fixed_toric_exact_probe_value": environment[exact_probe_control],
            "fallback_profile_arm": fallback_arm,
            "solver_environment": environment,
            "solver_environment_sha256": digest_impl(selected),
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
            "toric_certificate_qualification_authority": False,
            "exact_backend_equivalence_authority": False,
            "category_equivalence_authority": False,
            "admission_authority": False,
            "release_authority": False,
            "writer_authority": False,
            "product_authority": False,
            "standalone_authority": False,
        }
        if selected == bounded_arm:
            document["fixed_bounded_stage_control"] = bounded_stage_control
            document["fixed_bounded_stage_value"] = environment[
                bounded_stage_control]
        return document

    expected = tuple(
        (selected, canonical_bytes(document_impl(selected)))
        for selected in arms)

    def expected_impl(selected: str) -> bytes:
        require_arm(selected)
        for candidate, raw in expected:
            if selected == candidate:
                return raw
        raise CausalProposalToricProfileV5Rejected(
            "toric full-determinant arm is unsupported")

    def validate_impl(document: dict[str, Any], selected: str) -> dict[str, Any]:
        require_arm(selected)
        if (
                type(document) is not dict or
                canonical_bytes(document) != expected_impl(selected)):
            raise CausalProposalToricProfileV5Rejected(
                "toric full-determinant profile changed exact content")
        return document

    def validate_profile_public(
            document: dict[str, Any], selected: str) -> dict[str, Any]:
        if validate_profile_document is not validate_profile_public:
            raise CausalProposalToricProfileV5Rejected(
                "toric profile validator binding changed")
        return validate_impl(document, selected)

    def profile_public(selected: str) -> dict[str, Any]:
        if profile_document is not profile_public:
            raise CausalProposalToricProfileV5Rejected(
                "toric profile document binding changed")
        require_arm(selected)
        return validate_impl(
            canonical_loads(expected_impl(selected).decode("utf-8")), selected)

    def reference_public(selected: str) -> dict[str, Any]:
        if profile_reference is not reference_public:
            raise CausalProposalToricProfileV5Rejected(
                "toric profile reference binding changed")
        require_arm(selected)
        raw = expected_impl(selected)
        digest = sha256(raw).hexdigest()
        return {
            "schema": "scientific-artifact-reference@v1",
            "artifact_id": (
                "causal-proposal-toric-full-determinant-profile-sha256-" +
                digest),
            "artifact_schema": schema,
            "media_type": "application/json",
            "byte_count": len(raw),
            "sha256": digest,
        }

    def validate_environment_impl(
            environment: dict[str, str], selected: str) -> dict[str, str]:
        if (
                type(environment) is not dict or
                any(type(key) is not str or type(value) is not str
                    for key, value in environment.items())):
            raise CausalProposalToricProfileV5Rejected(
                "toric environment is not an exact string mapping")
        profile = dict(items_impl(selected))
        if any(environment.get(key) != value for key, value in profile.items()):
            raise CausalProposalToricProfileV5Rejected(
                "toric environment differs from the fixed arm")
        forbidden = set(scrub_keys) - set(profile)
        if any(key in environment for key in forbidden):
            raise CausalProposalToricProfileV5Rejected(
                "toric environment retained a scrubbed ambient control")
        return dict(environment)

    def build_environment_public(
            environment: dict[str, str], selected: str) -> dict[str, str]:
        if build_profiled_environment is not build_environment_public:
            raise CausalProposalToricProfileV5Rejected(
                "toric environment builder binding changed")
        if (
                type(environment) is not dict or
                any(type(key) is not str or type(value) is not str
                    for key, value in environment.items())):
            raise CausalProposalToricProfileV5Rejected(
                "toric ambient environment is not a string mapping")
        clean = dict(environment)
        for key in scrub_keys:
            clean.pop(key, None)
        clean.update(items_impl(selected))
        return validate_environment_impl(clean, selected)

    def validate_environment_public(
            environment: dict[str, str], selected: str) -> dict[str, str]:
        if validate_profiled_environment is not validate_environment_public:
            raise CausalProposalToricProfileV5Rejected(
                "toric environment validator binding changed")
        return validate_environment_impl(environment, selected)

    def validate_successor_public(
            selected: str = arm) -> tuple[dict[str, Any], dict[str, Any]]:
        if validate_toric_successor is not validate_successor_public:
            raise CausalProposalToricProfileV5Rejected(
                "toric successor validator binding changed")
        base = canonical_loads(base_expected.decode("utf-8"))
        successor = canonical_loads(expected_impl(selected).decode("utf-8"))
        base_environment = base["solver_environment"]
        successor_environment = successor["solver_environment"]
        differences = {
            key
            for key in set(base_environment) | set(successor_environment)
            if base_environment.get(key) != successor_environment.get(key)
        }
        if differences != {
                key for key, _value in toric_items_impl(selected)}:
            raise CausalProposalToricProfileV5Rejected(
                "toric successor differs outside its exact controls")
        if (
                successor_environment[presolve_control] != "1" or
                successor_environment[exact_gb_control] != fallback_strategy):
            raise CausalProposalToricProfileV5Rejected(
                "toric successor changed its complete exact fallback")
        if selected == bounded_arm:
            predecessor = canonical_loads(
                expected_impl(arm).decode("utf-8"))
            predecessor_environment = predecessor["solver_environment"]
            bounded_differences = {
                key
                for key in (
                    set(predecessor_environment) |
                    set(successor_environment))
                if predecessor_environment.get(key) !=
                successor_environment.get(key)
            }
            if bounded_differences != {bounded_stage_control}:
                raise CausalProposalToricProfileV5Rejected(
                    "bounded toric successor changed more than its watchdog")
        return base, successor

    return (
        validate_profile_public, profile_public, reference_public,
        build_environment_public, validate_environment_public,
        validate_successor_public,
    )


(
    validate_profile_document,
    profile_document,
    profile_reference,
    build_profiled_environment,
    validate_profiled_environment,
    validate_toric_successor,
) = _make_public_api()

del _make_public_api

validate_toric_successor()
validate_toric_successor(BOUNDED_ARM)
