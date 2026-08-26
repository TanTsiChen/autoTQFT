#!/usr/bin/env python3
"""Cheap boundary controls for factorized category-only admission."""

import ast
import inspect
import pathlib

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_factorized_category_admission as CAUSAL
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_factorized_category_admission_profile_registry \
    as REGISTRY
import solver_verifier_lane_neutral_factorized_profile_registry as SOURCE_REGISTRY
import solver_verifier_lane_neutral_verified_category as COMMON
import theory_factorized_braided_lane_neutral_archive as SOURCE


def rejects(action, label):
    try:
        action()
    except (AttributeError, KeyError, OSError, TypeError, ValueError,
            RuntimeError):
        return
    raise AssertionError("factorized category admission accepted " + label)


def guarded_replacement(owner, name):
    original = getattr(owner, name)
    entered = []

    def forged(*_arguments, **_keywords):
        entered.append(name)
        raise AssertionError("forged factorized admission dependency entered")

    setattr(owner, name, forged)
    try:
        rejects(
            lambda: CAUSAL.build_causal_factorized_category_admission(
                "unused", "closed-artifact-closure-manifest-sha256-" +
                "0" * 64),
            "a replaced " + name + " callpoint")
        assert entered == []
    finally:
        setattr(owner, name, original)


def static_scope_checks():
    path = pathlib.Path(CAUSAL.__file__).resolve()
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))
    imports = {
        alias.name
        for node in tree.body if isinstance(node, ast.Import)
        for alias in node.names
    }
    forbidden = (
        "proposal_campaign", "category_attempt", "object_executor",
        "independent_c6", "independent_c7_math", "release_qualification",
        "release_writer", "current_view", "product_writer",
    )
    assert not any(
        any(token in module for token in forbidden)
        for module in imports)
    assert "subprocess" not in imports
    assert "julia" not in source.lower()
    assert "_build_public_api" not in vars(CAUSAL)
    assert "_bind_public" not in vars(CAUSAL)
    assert tuple(inspect.signature(
        CAUSAL.build_causal_factorized_category_admission).parameters) == (
            "archive_directory", "manifest_id")
    assert tuple(inspect.signature(
        CAUSAL.validate_causal_factorized_category_admission).parameters) == (
            "closure",)


def main():
    registry = (
        REGISTRY.
        compile_lane_neutral_factorized_category_admission_profile_registry_candidate())
    source_registry = (
        SOURCE_REGISTRY.
        compile_lane_neutral_factorized_profile_registry_candidate())
    assert len(source_registry._profiles) == REGISTRY.BASE_PROFILE_COUNT == 95
    assert len(registry._profiles) == REGISTRY.COMBINED_PROFILE_COUNT == 97
    assert set(source_registry._profiles).issubset(registry._profiles)
    assert ADMISSION.SCHEMA in registry._profiles

    rejects(
        lambda: CAUSAL.build_causal_factorized_category_admission(
            "unused", ""),
        "an empty source manifest ID")
    rejects(
        lambda: CAUSAL.build_causal_factorized_category_admission(
            "unused", object()),
        "a caller-selected source manifest object")
    rejects(
        lambda: CAUSAL.validate_causal_factorized_category_admission(object()),
        "a caller-selected validation object")
    rejects(
        lambda: CAUSAL.CausalFactorizedCategoryAdmissionClosure(
            object(), (), "forged", "forged"),
        "direct capability construction")
    unissued = object.__new__(
        CAUSAL.CausalFactorizedCategoryAdmissionClosure)
    rejects(
        lambda: CAUSAL.validate_causal_factorized_category_admission(unissued),
        "an unissued exact-type capability")

    for owner, name in (
            (CI, "canonical_bytes"),
            (CI, "loads_exact_json"),
            (CONTRACT, "artifact_reference"),
            (SOURCE, "reopen"),
            (ARCHIVE, "open_archive_session"),
            (SOURCE_REGISTRY,
             "compile_lane_neutral_factorized_profile_registry_candidate"),
            (REGISTRY,
             "compile_lane_neutral_factorized_category_admission_profile_"
             "registry_candidate"),
            (ADMISSION, "build_admission_candidate"),
            (ADMISSION, "validate_admission_with_artifacts"),
            (COMMON, "validate_member_with_artifacts"),
            (CLOSURE, "build_and_resolve_closure"),
            (CLOSURE, "resolve_closure")):
        guarded_replacement(owner, name)

    original_build = CAUSAL.build_causal_factorized_category_admission
    CAUSAL.build_causal_factorized_category_admission = (
        lambda *_arguments, **_keywords: None)
    try:
        rejects(
            lambda: original_build(
                "unused", "closed-artifact-closure-manifest-sha256-" +
                "0" * 64),
            "a replaced public build route")
    finally:
        CAUSAL.build_causal_factorized_category_admission = original_build

    capability_type = CAUSAL.CausalFactorizedCategoryAdmissionClosure
    original_property = capability_type.scientific_authority
    capability_type.scientific_authority = property(lambda _self: True)
    try:
        rejects(
            lambda: original_build(
                "unused", "closed-artifact-closure-manifest-sha256-" +
                "0" * 64),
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
        "solver_verifier_causal_factorized_category_admission_test=PASS "
        "source_profiles=95 successor_profiles=97 category_only=true "
        "durable_source_reopen_required=true category_algebra_rerun=false "
        "producer_verifier_release_routes=false authority=false")


if __name__ == "__main__":
    main()
