#!/usr/bin/env python3
"""Focused differential for the Kac proposal/validator replay boundary."""

from __future__ import annotations

import copy
import hashlib

import based_ring_canonical_sat as SAT
import canonical_identity as CI
import kac_rank15_external_feedback as FEEDBACK


def _tiny_subject():
    return {
        "labels": ["1", "x"],
        "unit": "1",
        "N": [
            ["1", "1", "1", 1],
            ["1", "x", "x", 1],
            ["x", "1", "x", 1],
            ["x", "x", "1", 1],
            ["x", "x", "x", 1],
        ],
        "zero_coefficients_implicit": True,
    }


def _must_fail(action, label):
    try:
        action()
    except (ValueError, RuntimeError, TypeError):
        return
    raise AssertionError("Kac canonicalization accepted " + label)


def _projection(certificate):
    payload = certificate["canonical_payload"]
    return {
        "canonicalization_route": FEEDBACK.CANONICAL_ROUTE,
        "canonical_payload_sha256": hashlib.sha256(
            CI.canonical_bytes(payload)).hexdigest(),
        "canonical_automorphism_order": payload["automorphism_order"],
        "canonicalization_proposal_only": True,
        "category_equivalence_authority": False,
    }


def _role(challenge):
    if isinstance(challenge, SAT.CompactStrictlySmallerChallenge):
        return "lex_minimality"
    if isinstance(challenge, SAT.CompactMinimizerCompletenessChallenge):
        return "minimizer_completeness"
    raise AssertionError("unexpected DRUP challenge type")


def _with_proposal(proposal, action):
    original = FEEDBACK._PRODUCTION_CANONICAL_PROPOSE
    entered = []

    def frozen_proposal(*args):
        entered.append(args)
        return copy.deepcopy(proposal)

    try:
        FEEDBACK._PRODUCTION_CANONICAL_PROPOSE = frozen_proposal
        return action(), entered
    finally:
        FEEDBACK._PRODUCTION_CANONICAL_PROPOSE = original


def main():
    subject = _tiny_subject()
    args = (subject["labels"], subject["unit"], subject["N"])

    # The extracted untrusted proposal path preserves the compatibility
    # builder's complete certificate and all four physical blobs byte-for-byte.
    proposed_certificate, proposed_blobs = (
        SAT.propose_certificate_bundle_untrusted(*args))
    original_propose = SAT.propose_certificate_bundle_untrusted
    original_validate = SAT.validate_certificate_bundle
    compatibility_calls = []

    def frozen_proposal(*unused_args):
        compatibility_calls.append("propose")
        return copy.deepcopy((proposed_certificate, proposed_blobs))

    def counted_validate(certificate, blobs):
        compatibility_calls.append("validate")
        return original_validate(certificate, blobs)

    try:
        SAT.propose_certificate_bundle_untrusted = frozen_proposal
        SAT.validate_certificate_bundle = counted_validate
        built_certificate, built_blobs = SAT.build_certificate_bundle(*args)
    finally:
        SAT.propose_certificate_bundle_untrusted = original_propose
        SAT.validate_certificate_bundle = original_validate
    assert compatibility_calls == ["propose", "validate"]
    assert CI.canonical_bytes(proposed_certificate) == CI.canonical_bytes(
        built_certificate)
    assert set(proposed_blobs) == {
        "lex-minimality.cnf",
        "lex-minimality.drup",
        "minimizer-completeness.cnf",
        "minimizer-completeness.drup",
    }
    assert proposed_blobs == built_blobs
    # This extra replay models the former Kac caller after the compatibility
    # builder.  Its scientific projection is the exact old-route oracle below.
    assert SAT.validate_certificate_bundle(
        built_certificate, built_blobs) == built_certificate
    legacy_projection = _projection(built_certificate)

    # One Kac record consumes one untrusted proposal and exactly one complete
    # validator.  The retained development differential is role-aware: both
    # proof propositions are checked once by naive RUP and once by watched RUP.
    original_naive = SAT.check_drup_naive
    original_watched = SAT.check_drup
    replay_calls = []

    def counted_naive(challenge, proof_lines):
        replay_calls.append(("naive", _role(challenge)))
        return original_naive(challenge, proof_lines)

    def counted_watched(challenge, proof_lines):
        replay_calls.append(("watched", _role(challenge)))
        return original_watched(challenge, proof_lines)

    try:
        SAT.check_drup_naive = counted_naive
        SAT.check_drup = counted_watched
        observed, proposer_calls = _with_proposal(
            (proposed_certificate, proposed_blobs),
            lambda: FEEDBACK._run_canonicalization(subject))
    finally:
        SAT.check_drup_naive = original_naive
        SAT.check_drup = original_watched
    assert len(proposer_calls) == 1
    assert replay_calls == [
        ("naive", "lex_minimality"),
        ("watched", "lex_minimality"),
        ("naive", "minimizer_completeness"),
        ("watched", "minimizer_completeness"),
    ]
    assert observed == legacy_projection

    # A forged proposer cannot turn a stale source binding into a Kac result;
    # the complete validator rejects it before either proof checker is entered.
    forged_certificate = copy.deepcopy(proposed_certificate)
    forged_certificate["source_presentation_sha256"] = "0" * 64
    proof_entered = []

    def forbidden_checker(*args, **kwargs):
        proof_entered.append((args, kwargs))
        raise AssertionError("stale source binding reached proof replay")

    try:
        SAT.check_drup_naive = forbidden_checker
        SAT.check_drup = forbidden_checker
        _must_fail(
            lambda: _with_proposal(
                (forged_certificate, proposed_blobs),
                lambda: FEEDBACK._run_canonicalization(subject)),
            "a forged proposal with a stale source binding")
    finally:
        SAT.check_drup_naive = original_naive
        SAT.check_drup = original_watched
    assert proof_entered == []

    # A proof mutation whose physical binding is consistently reminted still
    # fails the exact logical replay; hashes are never proof authority.
    forged_certificate = copy.deepcopy(proposed_certificate)
    forged_blobs = dict(proposed_blobs)
    proof_lines = SAT._proof_lines_from_blob(
        forged_blobs["lex-minimality.drup"])
    forged_proof = SAT._drup_bytes((*proof_lines[:-1], "1 0"))
    forged_blobs["lex-minimality.drup"] = forged_proof
    proof_binding = forged_certificate["statements"][
        "strictly_smaller_relabeling_does_not_exist"]["proof"]
    proof_binding["sha256"] = hashlib.sha256(forged_proof).hexdigest()
    proof_binding["byte_count"] = len(forged_proof)
    proof_binding["item_count"] = len(proof_lines)
    _must_fail(
        lambda: _with_proposal(
            (forged_certificate, forged_blobs),
            lambda: FEEDBACK._run_canonicalization(subject)),
        "a reminted invalid DRUP proposal")

    print(
        "Kac canonicalization untrusted-proposal/single-validator "
        "differential: PASS")


if __name__ == "__main__":
    main()
