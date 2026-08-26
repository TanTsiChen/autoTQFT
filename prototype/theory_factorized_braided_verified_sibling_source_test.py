#!/usr/bin/env python3
"""Cheap capability and dependency guards for the sibling source adapter."""

import ast
import builtins
import copy
import hashlib
import inspect
import os
import pathlib
import pickle

import canonical_identity as CI
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_survivor_identity as SURVIVOR
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_campaign as LOCAL_CAMPAIGN
import solver_verifier_proposal_adapters as PROPOSAL
import theory_factorized_braided_source_reopen as SOURCE
import theory_factorized_braided_verified_sibling_source as SIBLING


def rejects(action, label):
    try:
        action()
    except (AttributeError, KeyError, OSError, TypeError, ValueError,
            RuntimeError):
        return
    raise AssertionError("factorized sibling adapter accepted " + label)


def guarded_replacement(owner, name):
    original = getattr(owner, name)
    entered = []

    def forged(*_arguments, **_keywords):
        entered.append(name)
        raise AssertionError("forged sibling dependency entered")

    setattr(owner, name, forged)
    try:
        rejects(
            lambda: SIBLING.reopen_verified_braided_siblings(
                "missing-discovery", "missing-root"),
            "a replaced " + name + " callpoint")
        assert entered == []
    finally:
        setattr(owner, name, original)


def static_scope_checks():
    path = pathlib.Path(SIBLING.__file__).resolve()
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
    assert "_build_public_api" not in vars(SIBLING)
    assert "source_token" not in vars(SIBLING)
    assert "identity_token" not in vars(SIBLING)
    assert tuple(inspect.signature(
        SIBLING.reopen_verified_braided_siblings).parameters) == (
            "discovery_directory", "source_root", "repo")
    assert tuple(inspect.signature(
        SIBLING.resolve_verified_sibling_identities).parameters) == (
            "source", "environment")
    assert tuple(inspect.signature(
        SIBLING.validate_verified_sibling_source).parameters) == ("source",)
    assert tuple(inspect.signature(
        SIBLING.validate_verified_sibling_identities).parameters) == (
            "identities",)


def main():
    source_type = SIBLING.FactorizedBraidedVerifiedSiblingSource
    identity_type = SIBLING.FactorizedBraidedVerifiedSiblingIdentities
    rejects(
        lambda: source_type({}, (), {}),
        "direct source construction")
    rejects(
        lambda: identity_type(object(), {}, ()),
        "direct identity construction")
    unissued_source = object.__new__(source_type)
    unissued_identity = object.__new__(identity_type)
    rejects(
        lambda: SIBLING.validate_verified_sibling_source(unissued_source),
        "an unissued source")
    rejects(
        lambda: SIBLING.validate_verified_sibling_identities(
            unissued_identity),
        "unissued identities")
    rejects(
        lambda: SIBLING.resolve_verified_sibling_identities(object()),
        "a caller-selected source")
    rejects(lambda: copy.copy(unissued_source), "a copied source")
    rejects(lambda: copy.deepcopy(unissued_source), "a deep-copied source")
    rejects(lambda: pickle.dumps(unissued_source), "a pickled source")
    original_reopen = SIBLING.reopen_verified_braided_siblings

    for owner, name in (
            (CI, "canonical_bytes"),
            (CI, "canonical_json"),
            (CI, "loads_exact_json"),
            (CONTRACT, "artifact_reference"),
            (CONTRACT, "document_reference"),
            (CONTRACT, "_validate_artifact_reference"),
            (CONTRACT, "validate_verification_receipt"),
            (SOURCE, "reopen"),
            (ATTEMPT, "load_completed_attempt"),
            (ATTEMPT, "CompletedCausalCategoryAttempt"),
            (ATTEMPT.CompletedCausalCategoryAttempt, "terminal"),
            (ATTEMPT, "terminal_reference"),
            (LOCAL_CAMPAIGN, "LocalVerificationCampaignSession"),
            (SURVIVOR, "resolve_braided_survivor_identity_batch"),
            (SURVIVOR, "validate_immediate_batch_result"),
            (SURVIVOR, "_validate_document"),
            (SURVIVOR, "_validate_batch_document"),
            (SURVIVOR, "_load_spec"),
            (ATTEMPT.BATCH_ARCHIVE, "loads_selection_qualification"),
            (PROPOSAL, "ORIGIN_SCHEMA"),
            (CONTRACT, "RECEIPT_SCHEMA"),
            (ATTEMPT.BATCH_ARCHIVE, "SELECTION_SCHEMA"),
            (SURVIVOR, "RESULT_SCHEMA"),
            (SURVIVOR, "BATCH_RESULT_SCHEMA"),
            (SOURCE.IDENTITY.BRAIDED, "SCHEMA"),
            (SOURCE.IDENTITY, "SCHEMA"),
            (SOURCE.DISCOVERY, "_BRAIDED_DIRECTORY"),
            (SOURCE.IDENTITY.BRAIDED, "ATTEMPT_DIRECTORY"),
            (os.path, "realpath"),
            (os.path, "join"),
            (hashlib, "sha256"),
            (builtins, "open")):
        guarded_replacement(owner, name)

    for name in (
            "SOURCE_SCHEMA", "IDENTITY_SET_SCHEMA", "_SOURCE_PREFIX",
            "_IDENTITY_PREFIX", "_FALSE_AUTHORITIES"):
        original = getattr(SIBLING, name)
        setattr(SIBLING, name, "tampered")
        try:
            rejects(
                lambda: original_reopen("missing-discovery", "missing-root"),
                "a replaced " + name + " protocol constant")
        finally:
            setattr(SIBLING, name, original)

    SIBLING.reopen_verified_braided_siblings = lambda *_args, **_kwargs: None
    try:
        rejects(
            lambda: original_reopen("missing-discovery", "missing-root"),
            "a replaced public reopen route")
    finally:
        SIBLING.reopen_verified_braided_siblings = original_reopen

    original_authority = source_type.scientific_authority
    source_type.scientific_authority = property(lambda _self: True)
    try:
        rejects(
            lambda: original_reopen("missing-discovery", "missing-root"),
            "a replaced source authority property")
    finally:
        source_type.scientific_authority = original_authority

    for capability_type in (source_type, identity_type):
        for field in (
                "scientific_authority", "execution_authority",
                "category_identity_authority", "admission_authority",
                "release_authority", "writer_authority",
                "product_authority"):
            assert getattr(capability_type, field).fget is not None

    static_scope_checks()
    print(
        "theory_factorized_braided_verified_sibling_source_test=PASS "
        "source_capability=sealed identity_capability=sealed producer=0 "
        "fresh_c4_c5=required atomic_sp2=required durable_publication=false "
        "authority=false")


if __name__ == "__main__":
    main()
