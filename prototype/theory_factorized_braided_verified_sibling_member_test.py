#!/usr/bin/env python3
"""Cheap capability and dependency guards for the sibling member adapter."""

import ast
import builtins
import copy
import hashlib
import inspect
import os
import pathlib
import pickle

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_fr_independent_c7 as C7
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import canonical_identity as CI
import category_l0_exact_independent_c6_archive_core_candidate as C6
import solver_verifier_causal_survivor_identity as SURVIVOR
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_verified_category as COMMON
import theory_factorized_braided_verified_sibling_member as MEMBER
import theory_factorized_braided_verified_sibling_source as SIBLING


def rejects(action, label):
    try:
        action()
    except (AttributeError, KeyError, OSError, TypeError, ValueError,
            RuntimeError):
        return
    raise AssertionError("factorized sibling member accepted " + label)


def guarded_replacement(owner, name, public_build):
    original = getattr(owner, name)
    current_environment = dict(os.environ)
    entered = []

    def forged(*_arguments, **_keywords):
        entered.append(name)
        raise AssertionError("forged sibling-member dependency entered")

    setattr(owner, name, forged)
    try:
        rejects(
            lambda: public_build(object(), environment=current_environment),
            "a replaced " + name + " callpoint")
        assert entered == []
    finally:
        setattr(owner, name, original)


def static_scope_checks():
    path = pathlib.Path(MEMBER.__file__).resolve()
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))
    imports = {
        alias.name
        for node in tree.body if isinstance(node, ast.Import)
        for alias in node.names
    }
    assert "subprocess" not in imports
    assert not any(
        token in module
        for module in imports
        for token in (
            "proposal_campaign", "category_admission", "release_basis",
            "current_view", "writer", "product"))
    assert "closed_artifact_archive" not in imports
    assert "_build_public_api" not in vars(MEMBER)
    assert "token" not in vars(MEMBER)
    assert tuple(inspect.signature(
        MEMBER.build_verified_unselected_sibling_member).parameters) == (
            "identities", "environment")
    assert tuple(inspect.signature(
        MEMBER.validate_verified_unselected_sibling_member).parameters) == (
            "capability",)
    assert "selected_by_predecessor\": False" in source
    assert "len(source_rows) != 2" in source
    assert "fresh_independent_c6_process_count\": 1" in source
    assert "fresh_independent_c7_process_count\": 2" in source
    assert "producer_rerun\": False" in source


def main():
    capability_type = MEMBER.FactorizedBraidedVerifiedSiblingMember
    public_build = MEMBER.build_verified_unselected_sibling_member
    public_validate = MEMBER.validate_verified_unselected_sibling_member

    rejects(
        lambda: capability_type(object(), {}, ()),
        "direct capability construction")
    unissued = object.__new__(capability_type)
    rejects(lambda: public_validate(unissued), "an unissued capability")
    rejects(
        lambda: public_build(object(), environment=dict(os.environ)),
        "a caller-selected source")
    rejects(
        lambda: public_build(object(), environment={}),
        "a noncurrent environment")
    rejects(lambda: copy.copy(unissued), "a copied capability")
    rejects(lambda: copy.deepcopy(unissued), "a deep-copied capability")
    rejects(lambda: pickle.dumps(unissued), "a pickled capability")

    for owner, name in (
            (CI, "canonical_bytes"),
            (CI, "canonical_json"),
            (CI, "loads_exact_json"),
            (CONTRACT, "artifact_reference"),
            (CONTRACT, "_validate_artifact_reference"),
            (CONTRACT, "validate_verification_receipt"),
            (SIBLING, "validate_verified_sibling_identities"),
            (SIBLING, "FactorizedBraidedVerifiedSiblingIdentities"),
            (SIBLING, "FactorizedBraidedVerifiedSiblingSource"),
            (C6, "execute_primary_pair"),
            (C7, "replay_category_identity"),
            (SURVIVOR, "_validate_document"),
            (N_ARTIFACT, "validate_logical_presentation_identity"),
            (F_ARTIFACT, "validate_logical_presentation_identity"),
            (R_ARTIFACT, "validate_logical_presentation_identity"),
            (COMMON, "build_braided_member_candidate"),
            (COMMON, "validate_member"),
            (COMMON, "validate_member_with_artifacts"),
            (COMMON, "member_reference"),
            (CONTRACT, "RECEIPT_SCHEMA"),
            (SURVIVOR, "RESULT_SCHEMA"),
            (C7, "MATH_SCHEMA"),
            (SIBLING, "SOURCE_SCHEMA"),
            (SIBLING, "IDENTITY_SET_SCHEMA"),
            (COMMON, "SCHEMA"),
            (N_ARTIFACT, "LOGICAL_SCHEMA"),
            (F_ARTIFACT, "LOGICAL_SCHEMA"),
            (R_ARTIFACT, "LOGICAL_SCHEMA"),
            (CI, "IdentityCollisionError"),
            (C6, "ExactIndependentC6ArchiveCoreRejected"),
            (C6, "ExactIndependentC6ArchiveCoreUnavailable"),
            (C7, "IndependentC7Rejected"),
            (C7, "IndependentC7Unavailable"),
            (C7, "IndependentC7Disagreement"),
            (os, "environ"),
            (builtins, "open"),
            (hashlib, "sha256")):
        guarded_replacement(owner, name, public_build)

    for name in (
            "MEMBER_SET_SCHEMA", "C6_ASSURANCE_SCHEMA",
            "C7_ASSURANCE_SCHEMA", "_MEMBER_SET_PREFIX",
            "_C6_ASSURANCE_PREFIX", "_C7_ASSURANCE_PREFIX",
            "_C7_F_PREFIX", "_C7_R_PREFIX", "_FALSE_AUTHORITIES"):
        original = getattr(MEMBER, name)
        setattr(MEMBER, name, "tampered")
        try:
            rejects(
                lambda: public_build(object(), environment=dict(os.environ)),
                "a replaced " + name + " protocol constant")
        finally:
            setattr(MEMBER, name, original)

    MEMBER.build_verified_unselected_sibling_member = (
        lambda *_args, **_kwargs: None)
    try:
        rejects(
            lambda: public_build(object(), environment=dict(os.environ)),
            "a replaced public build route")
    finally:
        MEMBER.build_verified_unselected_sibling_member = public_build

    MEMBER.validate_verified_unselected_sibling_member = lambda _value: None
    try:
        rejects(
            lambda: public_build(object(), environment=dict(os.environ)),
            "a replaced public validation route")
    finally:
        MEMBER.validate_verified_unselected_sibling_member = public_validate

    original_authority = capability_type.scientific_authority
    capability_type.scientific_authority = property(lambda _self: True)
    try:
        rejects(
            lambda: public_build(object(), environment=dict(os.environ)),
            "a replaced authority property")
    finally:
        capability_type.scientific_authority = original_authority

    for field in (
            "scientific_authority", "execution_authority",
            "category_validity_authority", "category_identity_authority",
            "equivalence_authority", "external_comparison_authority",
            "novelty_authority", "activation_authority",
            "admission_authority", "release_authority",
            "current_view_authority", "writer_authority",
            "product_authority", "resume_authority",
            "standalone_authority"):
        assert getattr(capability_type, field).fget is not None

    static_scope_checks()
    print(
        "theory_factorized_braided_verified_sibling_member_test=PASS "
        "source_siblings=2 unselected_members=1 producer=0 c6=1 c7=2 "
        "durable_publication=false authority=false")


if __name__ == "__main__":
    main()
