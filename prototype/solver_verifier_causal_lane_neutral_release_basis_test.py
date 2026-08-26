#!/usr/bin/env python3
"""Cheap boundary controls for the causal release-basis adapter.

The positive production route requires an issued category/A1 admission
capability, whose category side in turn requires real current-C7 bytes.  This
test does not manufacture that capability.  The pure release-basis contract
test owns the complete synthetic 5/10/4/7 graph; this file locks the causal
input type, registry, callpoint closure, and authority boundary.
"""

import ast
import inspect
import pathlib

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_lane_neutral_category_a1_admission as ADMITTED
import solver_verifier_causal_lane_neutral_release_basis as CAUSAL
import solver_verifier_lane_neutral_release_basis as BASIS
import solver_verifier_lane_neutral_release_basis_profile_registry as REGISTRY


def rejects(action, label):
    try:
        action()
    except (AttributeError, KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("causal release basis accepted " + label)


def guarded_replacement(owner, name):
    original = getattr(owner, name)
    entered = []

    def forged(*_arguments, **_keywords):
        entered.append(name)
        raise AssertionError("forged release-basis dependency entered")

    setattr(owner, name, forged)
    try:
        rejects(
            lambda: CAUSAL.build_causal_lane_neutral_release_basis(object()),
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
        for alias in node.names}
    forbidden = (
        "proposal_campaign", "category_attempt", "object_executor",
        "independent_c7_math", "release_qualification", "current_view",
        "release_writer", "product_writer",
    )
    assert not any(
        any(token in module for token in forbidden) for module in imports)
    assert "subprocess" not in imports
    assert "julia" not in source.lower()
    assert "_build_public_api" not in vars(CAUSAL)
    signature = inspect.signature(
        CAUSAL.build_causal_lane_neutral_release_basis)
    assert tuple(signature.parameters) == ("admission_closure",)


def main():
    registry = (
        REGISTRY.compile_lane_neutral_release_basis_profile_registry_candidate())
    assert len(registry._profiles) == 145
    assert BASIS.ASSURANCE_SCHEMA in registry._profiles
    assert BASIS.ROOT_SCHEMA in registry._profiles
    rejects(
        lambda: CAUSAL.build_causal_lane_neutral_release_basis(object()),
        "a caller-selected object")
    rejects(
        lambda: CAUSAL.validate_causal_lane_neutral_release_basis(object()),
        "a caller-selected validation object")
    rejects(
        lambda: CAUSAL.CausalLaneNeutralReleaseBasisClosure(
            object(), (), "forged"),
        "direct capability construction")

    for owner, name in (
            (ADMITTED,
             "validate_lane_neutral_category_a1_admission_closure"),
            (BASIS, "build_release_basis_candidate"),
            (BASIS, "loads_root"),
            (BASIS, "validate_root_with_artifacts"),
            (REGISTRY,
             "compile_lane_neutral_release_basis_profile_registry_candidate"),
            (CLOSURE, "build_and_resolve_closure"),
            (CLOSURE, "resolve_closure"),
            (CI, "canonical_bytes")):
        guarded_replacement(owner, name)

    original = CAUSAL.build_causal_lane_neutral_release_basis
    CAUSAL.build_causal_lane_neutral_release_basis = lambda _value: None
    try:
        rejects(
            lambda: original(object()),
            "a replaced public build route")
    finally:
        CAUSAL.build_causal_lane_neutral_release_basis = original

    original_property = (
        CAUSAL.CausalLaneNeutralReleaseBasisClosure.release_authority)
    setattr(
        CAUSAL.CausalLaneNeutralReleaseBasisClosure,
        "release_authority", property(lambda _self: True))
    try:
        rejects(
            lambda: original(object()),
            "a replaced capability authority property")
    finally:
        setattr(
            CAUSAL.CausalLaneNeutralReleaseBasisClosure,
            "release_authority", original_property)

    assert all(
        getattr(CAUSAL.CausalLaneNeutralReleaseBasisClosure, field).fget
        is not None
        for field in (
            "scientific_authority", "release_qualification_authority",
            "release_authority", "current_view_authority",
            "writer_authority", "product_authority"))
    static_scope_checks()
    print(
        "solver_verifier_causal_lane_neutral_release_basis_test: PASS; "
        "only the issued category/A1 admission capability can enter the "
        "145-profile release-basis route, every connection callpoint is "
        "guarded, and no scientific, qualification, release, current-view, "
        "writer, or product authority is exposed")


if __name__ == "__main__":
    main()
