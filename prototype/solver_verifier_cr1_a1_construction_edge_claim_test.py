#!/usr/bin/env python3
"""Focused controls for the proposal-only A1 construction edge claim.

The four positive fixtures exercise exact ontology and capability mechanics.
They do not substitute for the long current-source C6/C7 replay: the binding
receipt fixture and independent-C7 callback are explicitly structural.  The
real scientific replay remains owned by the integrated CR-1 lane.
"""

import copy
import hashlib
import json
import os
import pickle
import re
import sys

import atlas_claim_record as CLAIMS
import atlas_edge_record as EDGES
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_cr1_a1_construction_binding as BINDING
import solver_verifier_cr1_a1_construction_binding_test as BINDING_TEST
import solver_verifier_cr1_a1_construction_edge_claim as EDGE
import symmetry_a1_s1_campaign as CAMPAIGN


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RELEASE_ROOT = os.path.join(
    REPO, *CAMPAIGN.RELEASE_ROOT_RELATIVE.split("/"))
_PLACEHOLDER = re.compile(
    r"^a1-binding-test-(.+)-([0-9a-f]{64})$")


def rejects(action, label, contains=None):
    try:
        action()
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        if contains is not None:
            assert contains in str(exc), (label, exc)
        return
    raise AssertionError("A1 construction edge accepted " + label)


def progress(phase, state):
    print(
        "A1_CONSTRUCTION_EDGE_CLAIM_TEST phase=%s state=%s authority=false" %
        (phase, state), file=sys.stderr, flush=True)


def _candidate_raws(artifact, persisted):
    values = [
        CI.canonical_bytes(artifact["construction_replay_identity"]),
        CI.canonical_bytes(persisted),
    ]
    for filename in (
            "atlas_runtime_contract_v8_candidate.json",
            "atlas_runtime_contract_v9_candidate.json"):
        path = os.path.join(HERE, filename)
        with open(path, "rb") as handle:
            raw = handle.read()
        values.extend((raw, CI.canonical_bytes(json.loads(raw))))
        runtime = json.loads(raw)
        wanted = runtime["body"]["effective_component_registry"]
        rows = [
            row for row in runtime["body"]["components"]
            if row["artifact"] == wanted]
        assert len(rows) == 1
        component_path = os.path.join(REPO, rows[0]["logical_name"])
        with open(component_path, "rb") as handle:
            component_raw = handle.read()
        values.extend((
            component_raw,
            CI.canonical_bytes(json.loads(component_raw)),
        ))
    return values


def _binding_artifacts(receipt, artifact, persisted):
    candidates = _candidate_raws(artifact, persisted)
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


def _structural_permits(fixtures):
    """Issue real process-local permits around explicitly stubbed science."""
    _membership, independent_c7 = BINDING._category_validator_modules()
    closure_manifest = {
        "schema": "a1-edge-claim-test-closure@v1",
        "manifest_id": "a1-edge-claim-test-closure",
        "body": {"fixture": "structural-no-scientific-authority"},
    }
    resolved = CLOSURE.ResolvedArtifactClosure(
        CI.canonical_bytes(closure_manifest),
        closure_manifest["manifest_id"], {}, {}, ())
    independent_manifest = {
        "schema": "a1-edge-claim-test-independent-manifest@v1",
        "body": {"levels": ["F", "R"], "fixture": True},
    }
    current = {"receipt": None}
    original_validate = independent_c7.validate_resolved_manifest
    original_derive = BINDING._derive_receipt_after_exact_joins

    def structural_validate(manifest, supplied):
        assert supplied is resolved
        assert manifest["body"]["levels"] == ["F", "R"]
        return manifest

    def structural_derive(source, manifest, supplied):
        assert source is resolved and supplied is resolved
        assert manifest["body"]["fixture"] is True
        return current["receipt"]

    independent_c7.validate_resolved_manifest = structural_validate
    BINDING._derive_receipt_after_exact_joins = structural_derive
    permits = {}
    try:
        for level in sorted(fixtures):
            current["receipt"] = fixtures[level][0]
            permits[level] = BINDING.issue_after_fresh_replay(
                resolved, independent_manifest, resolved)
            assert CI.canonical_bytes(BINDING.mint_receipt(
                permits[level])) == CI.canonical_bytes(current["receipt"])
    finally:
        independent_c7.validate_resolved_manifest = original_validate
        BINDING._derive_receipt_after_exact_joins = original_derive
    return permits


def main():
    progress("fixtures", "STARTED")
    released = CAMPAIGN.load_evidence(
        RELEASE_ROOT, fresh_validate_members=False)
    fixtures = {
        level: BINDING_TEST._fixture(level, released=released)
        for level in BINDING_TEST.A1_RELEASE_LEVELS
    }
    permits = _structural_permits(fixtures)
    progress("fixtures", "RETURNED")

    resolved = {}
    progress("four-edge-claims", "STARTED")
    for level in sorted(fixtures):
        receipt, artifact, persisted = fixtures[level]
        evidence = _binding_artifacts(receipt, artifact, persisted)
        edge = EDGE.issue_after_validated_binding(
            receipt, credential_capability=permits[level],
            binding_evidence_artifacts=evidence)
        document = edge.document
        body = document["body"]
        assert EDGE.validate_package(document) == document
        assert EDGE.package_reference(document)["artifact_id"] == document[
            "edge_claim_package_id"]
        assert EDGE.validate_package_with_artifacts(
            document,
            {artifact_id: edge.artifact_bytes(artifact_id)
             for artifact_id in edge.artifact_ids}) == document
        assert body["level"] == level
        assert body["edge_profile"] == BINDING.EDGE_PROFILE
        assert body["binding_evidence_artifact_count"] == len(evidence)
        assert body["binding_evidence_bytes_reopened"] is True
        assert body["proposal_edge_claim_record_established"] is True
        assert body["live_binding_credential_serialized"] is False
        assert body["issuance_history_authenticated"] is False
        assert body["category_algebra_recomputed"] is False
        assert body["independent_construction_replay_completed"] is False
        assert body["scientific_edge_admission_established"] is False
        assert body["product_edge_adequacy_established"] is False
        assert all(body[field] is False
                   for field in EDGE._FALSE_AUTHORITY_FIELDS)

        claim = CI.loads_exact_json(edge.artifact_bytes(
            body["edge_claim"]["artifact_id"]).decode("utf-8"))
        projection = CI.loads_exact_json(edge.artifact_bytes(
            body["edge_projection"]["artifact_id"]).decode("utf-8"))
        assert claim["schema"] == CLAIMS.CLAIM_SCHEMA
        assert projection["schema"] == EDGES.EDGE_RECORD_PROJECTION_SCHEMA
        assert projection["edge_record_id"] == claim["claim_id"]
        assert projection["product_authority"] is False
        assert projection["edge_profile"]["id"] == BINDING.EDGE_PROFILE
        assert projection["result"]["result_endpoints"][0]["identity"][
            "id"] == body["category_output"]["id"]
        resolved[level] = edge
    progress("four-edge-claims", "RETURNED")

    assert len({
        edge.document["body"]["edge_claim"]["artifact_id"]
        for edge in resolved.values()
    }) == 4
    assert len({
        edge.document["body"]["category_output"]["id"]
        for edge in resolved.values()
    }) == 4

    first = resolved[1]
    first_document = first.document
    first_artifacts = {
        artifact_id: first.artifact_bytes(artifact_id)
        for artifact_id in first.artifact_ids
    }
    rejects(
        lambda: setattr(first, "_document_raw", b"{}"),
        "mutable resolved state")
    rejects(lambda: pickle.dumps(first), "a serialized resolved package")
    rejects(
        lambda: EDGE.ResolvedA1ConstructionEdgeClaim(
            first_document, first_artifacts),
        "a resolved package constructed without the live issuer",
        "live issuer")
    rejects(
        lambda: first.artifact_bytes("absent"),
        "an absent retained artifact")

    extra = dict(first_artifacts)
    extra["unaccounted-artifact"] = b"{}"
    rejects(
        lambda: EDGE.validate_package_with_artifacts(first_document, extra),
        "an overcomplete retained artifact closure", "not exact")

    missing = dict(first_artifacts)
    missing.pop(first_document["body"]["binding_evidence_artifacts"][0][
        "artifact_id"])
    rejects(
        lambda: EDGE.validate_package_with_artifacts(first_document, missing),
        "an incomplete binding evidence closure", "incomplete")

    changed = copy.deepcopy(first_document)
    changed["body"]["level"] = 2
    rejects(
        lambda: EDGE.validate_package(changed),
        "a changed level under the old package address")

    changed_artifacts = dict(first_artifacts)
    proof_id = first_document["body"]["edge_proof_package"]["artifact_id"]
    changed_artifacts[proof_id] += b"\n"
    rejects(
        lambda: EDGE.validate_package_with_artifacts(
            first_document, changed_artifacts),
        "changed proof bytes", "bytes differ")

    receipt, artifact, persisted = fixtures[1]
    changed_receipt = copy.deepcopy(receipt)
    changed_receipt["body"]["category_output"] = copy.deepcopy(
        fixtures[2][0]["body"]["category_output"])
    changed_receipt["receipt_id"] = BINDING._content_id(
        changed_receipt["body"])
    rejects(
        lambda: EDGE.issue_after_validated_binding(
            changed_receipt, credential_capability=permits[1],
            binding_evidence_artifacts=_binding_artifacts(
                receipt, artifact, persisted)),
        "a changed receipt under another live credential", "live validated")

    # Durable validation must not call the live credential projection again.
    original_projection = BINDING.project_internal_category_construction
    try:
        BINDING.project_internal_category_construction = lambda *_a, **_k: (
            (_ for _ in ()).throw(AssertionError(
                "durable replay called the live credential projection")))
        assert EDGE.validate_package_with_artifacts(
            first_document, first_artifacts) == first_document
    finally:
        BINDING.project_internal_category_construction = original_projection

    print(
        "solver_verifier_cr1_a1_construction_edge_claim_test: PASS "
        "four_distinct_a1_edges=true exact_binding_closure=true "
        "generic_atlas_claim_and_projection=true live_credential_not_"
        "serialized=true durable_structural_replay=true authority=false "
        "scientific_replay=STRUCTURAL_FIXTURE_ONLY")


if __name__ == "__main__":
    main()
