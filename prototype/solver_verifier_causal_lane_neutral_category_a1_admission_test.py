#!/usr/bin/env python3
"""Cheap boundary checks for the causal category/A1 admission connector.

The positive route requires a real current independent-C7 category closure;
this test does not manufacture one.  It instead locks the exact input types,
profile successor, callpoint closure, authority boundary, and absence of
solver/release/current-view entrypoints.  A later real route test owns the
positive five-member graph once those current category bytes exist.
"""

import ast
import inspect
import pathlib

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_category_verified_category_adapter as CATEGORY
import solver_verifier_causal_lane_neutral_category_a1_admission as CONNECT
import solver_verifier_causal_symmetry_a1_transitive_closure as A1
import solver_verifier_lane_neutral_category_a1_admission_profile_registry \
    as REGISTRY
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_level1_cross_lane_join as CROSS_LANE
import solver_verifier_resolved_artifact_subclosure as SUBCLOSURE


def rejects(action, label):
    try:
        action()
    except (AttributeError, KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("category/A1 connector accepted " + label)


def registry_only_resolved():
    registry = (
        REGISTRY.
        compile_lane_neutral_category_a1_admission_profile_registry_candidate())
    reference = registry.reference
    manifest = {
        "body": {
            "profile_registry": reference,
        },
    }
    return CLOSURE.ResolvedArtifactClosure(
        CI.canonical_bytes(manifest), "category-a1-input-type-control",
        {reference["artifact_id"]: reference},
        {reference["artifact_id"]: registry.raw}, ())


def guarded_replacement(owner, name):
    original = getattr(owner, name)
    entered = []

    def forged(*_args, **_keywords):
        entered.append(name)
        raise AssertionError("forged connector dependency entered")

    setattr(owner, name, forged)
    try:
        rejects(
            lambda: CONNECT.build_lane_neutral_category_a1_admission_closure(
                {}, object(), object()),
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
        "independent_c7_math", "release_qualification", "release_writer",
        "current_view", "product_writer",
    )
    assert not any(
        any(token in module for token in forbidden)
        for module in imports)
    assert "subprocess" not in imports
    assert "julia" not in source.lower()
    assert "_build_public_api" not in vars(CONNECT)
    assert "_bind_public" not in vars(CONNECT)
    signature = inspect.signature(
        CONNECT.build_lane_neutral_category_a1_admission_closure)
    assert tuple(signature.parameters) == (
        "independent_c7_manifest", "category_resolved", "a1_closure")


def main():
    registry = (
        REGISTRY.
        compile_lane_neutral_category_a1_admission_profile_registry_candidate())
    assert len(registry._profiles) == REGISTRY.COMBINED_PROFILE_COUNT == 143
    assert ADMISSION.SCHEMA in registry._profiles
    assert CROSS_LANE.SCHEMA in registry._profiles

    resolved = registry_only_resolved()
    rejects(
        lambda: CONNECT.build_lane_neutral_category_a1_admission_closure(
            {}, object(), object()),
        "two caller-selected objects")
    rejects(
        lambda: CONNECT.build_lane_neutral_category_a1_admission_closure(
            {}, resolved, object()),
        "a non-A1 capability")
    rejects(
        lambda: CONNECT.validate_lane_neutral_category_a1_admission_closure(
            object()),
        "a caller-selected validation object")
    rejects(
        lambda: CONNECT.CausalLaneNeutralCategoryA1AdmissionClosure(
            object(), (), "forged"),
        "a direct capability construction")

    for owner, name in (
            (CATEGORY, "compile_category_verified_member"),
            (A1, "validate_a1_transitive_closure"),
            (REGISTRY,
             "compile_lane_neutral_category_a1_admission_profile_registry_"
             "candidate"),
            (CLOSURE, "build_and_resolve_closure"),
            (SUBCLOSURE, "reachable_artifact_assignments"),
            (CROSS_LANE, "build_level_one_cross_lane_join"),
            (ADMISSION, "build_admission_candidate"),
            (CI, "canonical_bytes")):
        guarded_replacement(owner, name)

    original = CONNECT.build_lane_neutral_category_a1_admission_closure
    CONNECT.build_lane_neutral_category_a1_admission_closure = (
        lambda *_args, **_keywords: None)
    try:
        rejects(
            lambda: original({}, object(), object()),
            "a replaced public build route")
    finally:
        CONNECT.build_lane_neutral_category_a1_admission_closure = original

    original_property = (
        CONNECT.CausalLaneNeutralCategoryA1AdmissionClosure.
        scientific_authority)
    setattr(
        CONNECT.CausalLaneNeutralCategoryA1AdmissionClosure,
        "scientific_authority", property(lambda _self: True))
    try:
        rejects(
            lambda: original({}, object(), object()),
            "a replaced capability authority property")
    finally:
        setattr(
            CONNECT.CausalLaneNeutralCategoryA1AdmissionClosure,
            "scientific_authority", original_property)

    assert all(
        getattr(
            CONNECT.CausalLaneNeutralCategoryA1AdmissionClosure,
            field).fget is not None
        for field in (
            "scientific_authority", "admission_authority",
            "category_identity_authority", "standalone_durable_authority",
            "lifecycle_authority", "release_authority",
            "current_view_authority",
            "writer_authority", "product_authority"))
    static_scope_checks()
    print(
        "solver_verifier_causal_lane_neutral_category_a1_admission_test: "
        "PASS; the connector accepts only exact current category and A1 "
        "closures, targets the 143-profile admission graph, guards every "
        "connection callpoint, and exposes no scientific, admission, "
        "release, current-view, writer, or product authority")


if __name__ == "__main__":
    main()
