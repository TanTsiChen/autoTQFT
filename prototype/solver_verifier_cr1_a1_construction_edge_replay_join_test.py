#!/usr/bin/env python3
"""Focused controls for the four-member A1 construction-edge replay join.

The existing focused C6/C7 fixture substitutes its independent arithmetic
callback and therefore supplies contract evidence only.  The public join still
requires the exact process-local edge and transitive-closure capability types;
no synthetic public constructor or admission authority is introduced here.
"""

import copy
import hashlib
import os
import pickle
import re
import sys

import canonical_identity as CI
import solver_verifier_causal_symmetry_a1_construction_membership as \
    CONSTRUCTION
import solver_verifier_causal_symmetry_a1_transitive_closure as TRANSITIVE
import solver_verifier_causal_symmetry_a1_transitive_closure_test as \
    TRANSITIVE_TEST
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_a1_construction_binding as BINDING
import solver_verifier_cr1_a1_construction_binding_test as BINDING_TEST
import solver_verifier_cr1_a1_construction_edge_claim as EDGE
import solver_verifier_cr1_a1_construction_edge_claim_test as EDGE_TEST
import solver_verifier_cr1_a1_construction_edge_replay_join as JOIN
import symmetry_a1_s1_campaign as CAMPAIGN


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RELEASE_ROOT = os.path.join(
    REPO, *CAMPAIGN.RELEASE_ROOT_RELATIVE.split("/"))
_PLACEHOLDER = re.compile(r"^a1-binding-test-(.+)-([0-9a-f]{64})$")


def rejects(action, label, contains=None):
    try:
        action()
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        if contains is not None:
            assert contains in str(exc), (label, exc)
        return
    raise AssertionError("A1 construction-edge replay join accepted " + label)


def progress(phase, state):
    print(
        "A1_CONSTRUCTION_EDGE_REPLAY_JOIN_TEST phase=%s state=%s "
        "authority=false" % (phase, state), file=sys.stderr, flush=True)


def _remint_receipt(receipt):
    receipt["receipt_id"] = BINDING._content_id(receipt["body"])
    return BINDING.validate_receipt(receipt)


def _fixtures():
    released = CAMPAIGN.load_evidence(
        RELEASE_ROOT, fresh_validate_members=False)
    fixtures = {}
    presentation_raws = {}
    for level in BINDING_TEST.A1_RELEASE_LEVELS:
        receipt, artifact, persisted = BINDING_TEST._fixture(
            level, released=released)
        receipt = copy.deepcopy(receipt)
        spec = artifact["construction_replay_identity"]["payload"][
            "candidate"]["spec"]
        raw = CI.canonical_bytes(spec)
        receipt["body"]["evidence"]["source_presentation"] = (
            CONTRACT.artifact_reference(
                "a1-edge-join-source-presentation-level-%d" % level,
                BINDING.CR1.PROPOSAL.BRAIDED_PRESENTATION_PROFILE, raw))
        receipt = _remint_receipt(receipt)
        fixtures[level] = (receipt, artifact, persisted)
        presentation_raws[level] = raw
    return fixtures, presentation_raws


def _binding_artifacts(receipt, artifact, persisted, presentation_raw):
    candidates = EDGE_TEST._candidate_raws(artifact, persisted)
    candidates.append(presentation_raw)
    result = {}
    for reference in EDGE._binding_evidence_references(receipt):
        match = _PLACEHOLDER.fullmatch(reference["artifact_id"])
        local = list(candidates)
        if match is not None:
            local.append(CI.canonical_bytes({
                "schema": "a1-construction-binding-test-evidence@v1",
                "name": match.group(1),
            }))
        matching = [
            raw for raw in local
            if len(raw) == reference["byte_count"] and
            hashlib.sha256(raw).hexdigest() == reference["sha256"]]
        assert len(matching) == 1, reference["artifact_id"]
        result[reference["artifact_id"]] = matching[0]
    return result


def _edges(fixtures, presentation_raws):
    permits = EDGE_TEST._structural_permits(fixtures)
    edges = {}
    for level in sorted(fixtures):
        receipt, artifact, persisted = fixtures[level]
        edges[level] = EDGE.issue_after_validated_binding(
            receipt, credential_capability=permits[level],
            binding_evidence_artifacts=_binding_artifacts(
                receipt, artifact, persisted, presentation_raws[level]))
    return edges


def _closure():
    progress("primary-and-archive-fixture", "STARTED")
    primary, archive_assignments = TRANSITIVE_TEST._primary_with_archives()
    progress("primary-and-archive-fixture", "RETURNED")
    progress("independent-c6-fixture", "STARTED")
    independent = TRANSITIVE_TEST.FIXTURE._independent_execution(primary)
    c6 = TRANSITIVE_TEST.FIXTURE._assurance_execution(primary, independent)
    progress("independent-c6-fixture", "RETURNED")
    progress("independent-c7-fixture", "STARTED")
    c7 = TRANSITIVE_TEST._c7_execution(c6, primary)
    handoff = TRANSITIVE_TEST.HANDOFF.compile_verified_category_handoff(c7)
    progress("independent-c7-fixture", "RETURNED")
    progress("typed-transitive-closure", "STARTED")
    closure = TRANSITIVE.build_a1_transitive_closure(
        c6, c7, handoff, archive_assignments)
    progress("typed-transitive-closure", "RETURNED")
    return closure


def main():
    progress("fixtures", "STARTED")
    fixtures, presentation_raws = _fixtures()
    edges = _edges(fixtures, presentation_raws)
    closure = _closure()
    progress("fixtures", "RETURNED")

    progress("exact-four-edge-join", "STARTED")
    ordered = [edges[level] for level in sorted(edges)]
    execution = JOIN.join_four_a1_construction_edges(ordered, closure)
    result = JOIN.validate_execution(execution)
    body = result["body"]
    assert body["levels"] == [1, 2, 3, 4]
    assert body["member_count"] == 4
    assert body["edge_profile"] == BINDING.EDGE_PROFILE
    assert body["independent_construction_replay_completed"] is True
    assert body["complete_exact_n_f_r_presentation_bytes_equal"] is True
    assert body["source_f_and_r_sp2_outputs_equal"] is True
    assert all(body[field] is False for field in JOIN._FALSE_FIELDS)
    assert len({
        row["edge_claim_package"]["artifact_id"]
        for row in body["members"]}) == 4
    assert len({
        row["verified_category_member"]["artifact_id"]
        for row in body["members"]}) == 4
    result_ref = JOIN.result_reference(result)
    assert execution.artifact_bytes(result_ref["artifact_id"]) == (
        CI.canonical_bytes(result))
    progress("exact-four-edge-join", "RETURNED")

    progress("adversarial", "STARTED")
    progress("scope-and-capability-negatives", "STARTED")
    rejects(
        lambda: JOIN.join_four_a1_construction_edges(ordered[:-1], closure),
        "three edges", "four exact edge")
    rejects(
        lambda: JOIN.join_four_a1_construction_edges(
            [ordered[0], ordered[0], ordered[2], ordered[3]], closure),
        "a repeated level", "repeat or omit")
    rejects(
        lambda: JOIN.join_four_a1_construction_edges(ordered, object()),
        "a caller-selected closure", "exact A1 closure")
    progress("scope-and-capability-negatives", "RETURNED")

    progress("cross-level-presentation-negative", "STARTED")
    wrong_presentation_fixtures = dict(fixtures)
    receipt, artifact, persisted = wrong_presentation_fixtures[1]
    changed = copy.deepcopy(receipt)
    changed["body"]["evidence"]["source_presentation"] = (
        CONTRACT.artifact_reference(
            "a1-edge-join-wrong-source-presentation",
            BINDING.CR1.PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
            presentation_raws[2]))
    wrong_presentation_fixtures[1] = (
        _remint_receipt(changed), artifact, persisted)
    wrong_raws = dict(presentation_raws)
    wrong_raws[1] = presentation_raws[2]
    wrong_edges = _edges(wrong_presentation_fixtures, wrong_raws)
    rejects(
        lambda: JOIN.join_four_a1_construction_edges(
            [wrong_edges[level] for level in sorted(wrong_edges)], closure),
        "a source presentation from another level", "source and construction")
    progress("cross-level-presentation-negative", "RETURNED")

    progress("cross-level-output-negative", "STARTED")
    wrong_output_fixtures = dict(fixtures)
    receipt, artifact, persisted = wrong_output_fixtures[1]
    changed = copy.deepcopy(receipt)
    changed["body"]["fusion_parent_support"] = copy.deepcopy(
        fixtures[2][0]["body"]["fusion_parent_support"])
    changed["body"]["category_output"] = copy.deepcopy(
        fixtures[2][0]["body"]["category_output"])
    wrong_output_fixtures[1] = (_remint_receipt(changed), artifact, persisted)
    wrong_edges = _edges(wrong_output_fixtures, presentation_raws)
    rejects(
        lambda: JOIN.join_four_a1_construction_edges(
            [wrong_edges[level] for level in sorted(wrong_edges)], closure),
        "another level's exact category output", "SP2 output")
    progress("cross-level-output-negative", "RETURNED")

    progress("route-and-object-negatives", "STARTED")
    original = CONSTRUCTION.validate_membership
    entered = []

    def forged(_document):
        entered.append(True)
        raise AssertionError("replaced construction validator entered")

    CONSTRUCTION.validate_membership = forged
    try:
        rejects(
            lambda: JOIN.join_four_a1_construction_edges(ordered, closure),
            "a replaced construction validator", "route changed")
        assert entered == []
    finally:
        CONSTRUCTION.validate_membership = original

    rejects(
        lambda: setattr(execution, "_result_raw", b"{}"),
        "execution mutation")
    rejects(lambda: pickle.dumps(execution), "execution serialization")
    rejects(
        lambda: JOIN.A1ConstructionEdgeReplayJoinExecution(
            ordered, closure, result, {}),
        "a caller-constructed join capability", "exact factory")

    with open(JOIN.__file__, encoding="utf-8") as handle:
        source = handle.read()
    for forbidden in (
            "import atlas_edge_catalog", "import atlas_admission",
            "import current_view", "import writer", "import product"):
        assert forbidden not in source
    progress("route-and-object-negatives", "RETURNED")
    progress("adversarial", "RETURNED")

    print(
        "solver_verifier_cr1_a1_construction_edge_replay_join_test: PASS; "
        "four exact proposal edges joined the existing A1 formula/C6/C7/"
        "typed-closure evidence at identical family member, construction "
        "replay, complete presentation bytes, and F/R SP2 output; cross-level "
        "presentation/output, partial/repeated scope, replaced validator, "
        "forged capability, mutation, and serialization failed closed; "
        "admission/catalog/P2/release/writer/product authorities remain false")


if __name__ == "__main__":
    main()
