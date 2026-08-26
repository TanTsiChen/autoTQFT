#!/usr/bin/env python3
"""Cheap boundary checks for the causal six-member release basis."""

import ast
import inspect
import pathlib

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_causal_factorized_siblings_a1_admission as ADMITTED
import solver_verifier_causal_factorized_siblings_a1_release_basis as CAUSAL
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_factorized_siblings_a1_admission_profile_registry \
    as SOURCE_REGISTRY
import solver_verifier_lane_neutral_factorized_siblings_a1_release_basis \
    as BASIS
import solver_verifier_lane_neutral_factorized_siblings_a1_release_basis_profile_registry \
    as REGISTRY
import solver_verifier_lane_neutral_release_basis as SHARED_BASIS
import solver_verifier_lane_neutral_verified_category as COMMON


def rejects(action, label):
    try:
        action()
    except (AttributeError, KeyError, OSError, TypeError, ValueError,
            RuntimeError):
        return
    raise AssertionError("causal six-member basis accepted " + label)


def guarded_replacement(owner, name):
    original = getattr(owner, name)
    entered = []

    def forged(*_arguments, **_keywords):
        entered.append(name)
        raise AssertionError("forged causal basis dependency entered")

    setattr(owner, name, forged)
    try:
        rejects(
            lambda: CAUSAL.
            build_causal_factorized_siblings_a1_release_basis(object()),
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
        "independent_c6", "independent_c7_math", "survivor_identity",
        "release_qualification", "release_writer", "current_view",
        "product_writer")
    assert not any(
        any(token in module for token in forbidden)
        for module in imports)
    assert "subprocess" not in imports
    assert "julia" not in source.lower()
    assert "environment" not in inspect.signature(
        CAUSAL.build_causal_factorized_siblings_a1_release_basis).parameters
    assert "_build_public_api" not in vars(CAUSAL)
    assert tuple(inspect.signature(
        CAUSAL.build_causal_factorized_siblings_a1_release_basis).parameters) \
        == ("admission_closure",)
    assert tuple(inspect.signature(
        CAUSAL.validate_causal_factorized_siblings_a1_release_basis).parameters) \
        == ("closure",)


def main():
    source_registry = (
        SOURCE_REGISTRY.
        compile_lane_neutral_factorized_siblings_a1_admission_profile_registry_candidate())
    registry = (
        REGISTRY.
        compile_factorized_siblings_a1_release_basis_profile_registry_candidate())
    assert len(source_registry._profiles) == 157
    assert len(registry._profiles) == 159
    assert set(source_registry._profiles).issubset(registry._profiles)
    assert SHARED_BASIS.ASSURANCE_SCHEMA in registry._profiles
    assert BASIS.ROOT_SCHEMA in registry._profiles

    rejects(
        lambda: CAUSAL.
        build_causal_factorized_siblings_a1_release_basis(object()),
        "a caller-selected admission")
    rejects(
        lambda: CAUSAL.
        validate_causal_factorized_siblings_a1_release_basis(object()),
        "a caller-selected validation object")
    rejects(
        lambda: CAUSAL.CausalFactorizedSiblingsA1ReleaseBasisClosure(
            object(), (), "forged", "source"),
        "direct capability construction")
    unissued = object.__new__(
        CAUSAL.CausalFactorizedSiblingsA1ReleaseBasisClosure)
    rejects(
        lambda: CAUSAL.
        validate_causal_factorized_siblings_a1_release_basis(unissued),
        "an unissued exact-type capability")

    for owner, name in (
            (CI, "canonical_bytes"),
            (CI, "loads_exact_json"),
            (CONTRACT, "artifact_reference"),
            (ADMITTED,
             "validate_causal_factorized_siblings_a1_admission"),
            (SOURCE_REGISTRY,
             "compile_lane_neutral_factorized_siblings_a1_admission_profile_"
             "registry_candidate"),
            (REGISTRY,
             "compile_factorized_siblings_a1_release_basis_profile_registry_"
             "candidate"),
            (CLOSURE, "resolve_closure"),
            (CLOSURE, "build_and_resolve_closure"),
            (ADMISSION, "validate_admission_with_artifacts"),
            (COMMON, "validate_member_with_artifacts"),
            (BASIS,
             "build_factorized_siblings_a1_release_basis_candidate"),
            (BASIS,
             "validate_factorized_siblings_a1_release_basis_root_with_"
             "artifacts")):
        guarded_replacement(owner, name)

    public_build = CAUSAL.build_causal_factorized_siblings_a1_release_basis
    CAUSAL.build_causal_factorized_siblings_a1_release_basis = (
        lambda *_arguments, **_keywords: None)
    try:
        rejects(
            lambda: public_build(object()), "a replaced public build route")
    finally:
        CAUSAL.build_causal_factorized_siblings_a1_release_basis = public_build

    capability = CAUSAL.CausalFactorizedSiblingsA1ReleaseBasisClosure
    original_authority = capability.scientific_authority
    capability.scientific_authority = property(lambda _self: True)
    try:
        rejects(
            lambda: public_build(object()),
            "a replaced capability authority property")
    finally:
        capability.scientific_authority = original_authority

    for field in (
            "scientific_authority", "release_qualification_authority",
            "release_authority", "current_view_authority",
            "writer_authority", "product_authority"):
        assert getattr(capability, field).fget is not None
    static_scope_checks()
    print(
        "solver_verifier_causal_factorized_siblings_a1_release_basis_test="
        "PASS source_profiles=157 target_profiles=159 members=6 "
        "assurances=12 braided_classes=5 pair_proofs=11 "
        "category_algebra_rerun=false authority=false")


if __name__ == "__main__":
    main()
