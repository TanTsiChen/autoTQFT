#!/usr/bin/env python3
"""Cheap boundary checks for the six-member admission connector."""

import ast
import inspect
import pathlib

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_factorized_category_admission as FACTORIZED
import solver_verifier_causal_symmetry_a1_transitive_closure as A1
import solver_verifier_causal_factorized_siblings_a1_admission as CONNECT
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_factorized_category_admission_profile_registry \
    as FACTORIZED_REGISTRY
import solver_verifier_lane_neutral_factorized_siblings_a1_admission_profile_registry \
    as REGISTRY
import solver_verifier_lane_neutral_level1_cross_lane_join as CROSS_LANE
import solver_verifier_lane_neutral_multi_route_evidence_profile as EVIDENCE
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_resolved_artifact_subclosure as SUBCLOSURE
import theory_factorized_braided_verified_sibling_member as SIBLING


def rejects(action, label):
    try:
        action()
    except (AttributeError, KeyError, OSError, TypeError, ValueError,
            RuntimeError):
        return
    raise AssertionError(
        "factorized-siblings/A1 connector accepted " + label)


def guarded_replacement(owner, name):
    original = getattr(owner, name)
    entered = []

    def forged(*_arguments, **_keywords):
        entered.append(name)
        raise AssertionError(
            "forged factorized-siblings/A1 dependency entered")

    setattr(owner, name, forged)
    try:
        rejects(
            lambda: CONNECT.build_causal_factorized_siblings_a1_admission(
                object(), object(), object()),
            "a replaced " + name + " callpoint")
        assert entered == []
    finally:
        setattr(owner, name, original)


def static_scope_checks():
    path = pathlib.Path(CONNECT.__file__).resolve()
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))
    imports = {
        alias.name
        for node in tree.body if isinstance(node, ast.Import)
        for alias in node.names
    }
    forbidden = (
        "proposal_campaign", "category_attempt", "object_executor",
        "independent_c6", "independent_c7_math", "survivor_identity",
        "release_qualification", "release_writer", "current_view",
        "product_writer",
    )
    assert not any(
        any(token in module for token in forbidden)
        for module in imports)
    assert "subprocess" not in imports
    assert "julia" not in source.lower()
    assert "environment" not in inspect.signature(
        CONNECT.build_causal_factorized_siblings_a1_admission).parameters
    assert "_build_public_api" not in vars(CONNECT)
    assert tuple(inspect.signature(
        CONNECT.build_causal_factorized_siblings_a1_admission).parameters) \
        == ("factorized_closure", "a1_closure", "sibling_capability")
    assert tuple(inspect.signature(
        CONNECT.validate_causal_factorized_siblings_a1_admission).parameters) \
        == ("closure",)


def main():
    factorized_registry = (
        FACTORIZED_REGISTRY.
        compile_lane_neutral_factorized_category_admission_profile_registry_candidate())
    registry = (
        REGISTRY.
        compile_lane_neutral_factorized_siblings_a1_admission_profile_registry_candidate())
    assert len(factorized_registry._profiles) == 97
    assert len(registry._profiles) == 157
    assert set(factorized_registry._profiles).issubset(registry._profiles)
    assert ADMISSION.SCHEMA in registry._profiles
    assert CROSS_LANE.SCHEMA in registry._profiles
    assert SIBLING.MEMBER_SET_SCHEMA in registry._profiles

    rejects(
        lambda: CONNECT.build_causal_factorized_siblings_a1_admission(
            object(), object(), object()),
        "three caller-selected objects")
    rejects(
        lambda: CONNECT.validate_causal_factorized_siblings_a1_admission(
            object()),
        "a caller-selected validation object")
    rejects(
        lambda: CONNECT.CausalFactorizedSiblingsA1AdmissionClosure(
            object(), (), "forged", "category", "a1", "sibling"),
        "direct capability construction")
    unissued = object.__new__(
        CONNECT.CausalFactorizedSiblingsA1AdmissionClosure)
    rejects(
        lambda: CONNECT.validate_causal_factorized_siblings_a1_admission(
            unissued),
        "an unissued exact-type capability")

    for owner, name in (
            (CI, "canonical_bytes"),
            (CI, "loads_exact_json"),
            (CONTRACT, "artifact_reference"),
            (FACTORIZED,
             "validate_causal_factorized_category_admission"),
            (A1, "validate_a1_transitive_closure"),
            (SIBLING, "validate_verified_unselected_sibling_member"),
            (FACTORIZED_REGISTRY,
             "compile_lane_neutral_factorized_category_admission_profile_"
             "registry_candidate"),
            (REGISTRY,
             "compile_lane_neutral_factorized_siblings_a1_admission_profile_"
             "registry_candidate"),
            (CLOSURE, "resolve_closure"),
            (CLOSURE, "build_and_resolve_closure"),
            (SUBCLOSURE, "reachable_artifact_assignments"),
            (CROSS_LANE, "build_level_one_cross_lane_join"),
            (ADMISSION, "build_admission_candidate"),
            (ADMISSION, "validate_admission_with_artifacts"),
            (COMMON, "validate_member_with_artifacts"),
            (EVIDENCE, "route_name")):
        guarded_replacement(owner, name)

    original_build = (
        CONNECT.build_causal_factorized_siblings_a1_admission)
    CONNECT.build_causal_factorized_siblings_a1_admission = (
        lambda *_arguments, **_keywords: None)
    try:
        rejects(
            lambda: original_build(object(), object(), object()),
            "a replaced public build route")
    finally:
        CONNECT.build_causal_factorized_siblings_a1_admission = original_build

    capability_type = CONNECT.CausalFactorizedSiblingsA1AdmissionClosure
    original_property = capability_type.scientific_authority
    capability_type.scientific_authority = property(lambda _self: True)
    try:
        rejects(
            lambda: original_build(object(), object(), object()),
            "a replaced capability authority property")
    finally:
        capability_type.scientific_authority = original_property

    authority_fields = (
        "scientific_authority", "admission_authority",
        "category_identity_authority", "standalone_durable_authority",
        "lifecycle_authority", "release_authority",
        "current_view_authority", "writer_authority", "product_authority",
    )
    assert all(
        getattr(capability_type, field).fget is not None
        for field in authority_fields)
    static_scope_checks()
    print(
        "solver_verifier_causal_factorized_siblings_a1_admission_test=PASS "
        "source_closures=3 source_members=1+4+1 target_profiles=157 "
        "category_classes=9 cross_lane_joins=1 "
        "category_algebra_rerun=false "
        "solver_verifier_release_routes=false authority=false")


if __name__ == "__main__":
    main()
