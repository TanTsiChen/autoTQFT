#!/usr/bin/env python3
"""Cheap boundary checks for the current category-coordinate compiler.

The complete positive path requires an exact current independent-C7 closure.
This focused test therefore does not manufacture scientific evidence.  It
locks the current-vs-historical registry boundary, public closure guard, and
the absence of heavy or downstream authority routes.  The existing C6
normalizer and common-member tests own their positive mathematical fixtures.
"""

import ast
import inspect
import pathlib

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_scalar_a1_adapter as CATEGORY_ADAPTER
import solver_verifier_causal_category_verified_category_adapter as COMPILER
import solver_verifier_cr1_category_c6_composite as C6_COMPOSITE
import solver_verifier_cr1_independent_c7 as C7
import solver_verifier_lane_neutral_verified_category as COMMON


def rejects(action, label):
    try:
        action()
    except (AttributeError, KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("category compiler accepted " + label)


def registry_only_resolved(registry_id):
    reference = {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": registry_id,
        "artifact_schema": CLOSURE.PROFILE_REGISTRY_SCHEMA,
        "sha256": "0" * 64,
        "byte_count": 1,
        "media_type": "application/json",
    }
    manifest = {"body": {"profile_registry": reference}}
    return CLOSURE.ResolvedArtifactClosure(
        CI.canonical_bytes(manifest), "category-compiler-registry-control",
        {registry_id: reference}, {registry_id: b"x"}, ())


def guarded_replacement(owner, name):
    original = getattr(owner, name)
    entered = []

    def forged(*_args, **_keywords):
        entered.append(name)
        raise AssertionError("forged compiler dependency entered")

    setattr(owner, name, forged)
    try:
        rejects(
            lambda: COMPILER.compile_category_verified_member({}, object()),
            "a replaced " + name + " callpoint")
        assert entered == []
    finally:
        setattr(owner, name, original)


def static_scope_checks():
    path = pathlib.Path(COMPILER.__file__).resolve()
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))
    imports = {
        alias.name
        for node in tree.body if isinstance(node, ast.Import)
        for alias in node.names
    }
    forbidden = (
        "causal_proposal_campaign", "causal_category_attempt",
        "equivalence_executor", "candidate_admission", "release_writer",
        "product_writer",
    )
    assert not any(
        any(token in module for token in forbidden)
        for module in imports)
    assert "solver_invoked" not in source
    assert "_build_public_api" not in vars(COMPILER)
    signature = inspect.signature(CATEGORY_ADAPTER.adapt_membership_chain)
    expected = signature.parameters["expected_registry_id"]
    assert expected.kind is inspect.Parameter.KEYWORD_ONLY
    assert expected.default == C7.COMBINED_PROFILE_REGISTRY_ID


def main():
    historical = registry_only_resolved(C7.COMBINED_PROFILE_REGISTRY_ID)
    current = registry_only_resolved(
        C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID)
    CATEGORY_ADAPTER._require_registry(historical)
    CATEGORY_ADAPTER._require_registry(
        current,
        expected_registry_id=C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID)
    rejects(
        lambda: CATEGORY_ADAPTER._require_registry(current),
        "the current registry through the historical default")
    rejects(
        lambda: CATEGORY_ADAPTER._require_registry(
            historical,
            expected_registry_id=C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID),
        "historical bytes through the explicit current route")
    rejects(
        lambda: CATEGORY_ADAPTER._require_registry(
            current, expected_registry_id="unknown-registry"),
        "an unknown registry mode")

    rejects(
        lambda: COMPILER.compile_category_verified_member({}, object()),
        "a non-resolved closure")
    rejects(
        lambda: COMPILER.compile_category_verified_member({}, current),
        "a current registry without a C7 root")

    for owner, name in (
            (C7, "validate_manifest"),
            (CATEGORY_ADAPTER, "adapt_membership_chain"),
            (C6_COMPOSITE, "compose_category_c6_assurance_receipts"),
            (COMMON, "build_braided_member_candidate"),
            (COMMON, "validate_member_with_artifacts"),
            (CI, "canonical_bytes")):
        guarded_replacement(owner, name)

    original_registry = C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID
    C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID = "changed-current-registry"
    try:
        rejects(
            lambda: COMPILER.compile_category_verified_member({}, object()),
            "a reminted current-registry constant")
    finally:
        C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID = original_registry

    static_scope_checks()
    print(
        "solver_verifier_causal_category_verified_category_adapter_test: "
        "PASS; current registry is explicit, the public compiler is "
        "closure-guarded, and no scientific evidence was synthesized")


if __name__ == "__main__":
    main()
