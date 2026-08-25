#!/usr/bin/env python3
"""Focused exact joins for the factorized lane-neutral adapter."""

from __future__ import annotations

import copy
import contextlib
import io
import types

import canonical_identity as CI
import category_l0_exact_independent_c6_archive_core_candidate_test as C6_FIXTURE
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_lane_neutral_verified_category_test as COMMON_FIXTURE
import theory_factorized_braided_verified_category_adapter as ADAPTER
import theory_factorized_braided_independent_c7_archive_test as C7_FIXTURE
import theory_factorized_braided_lane_neutral_real_integration_test as REAL


def _must_reject(action, label):
    try:
        action()
    except ADAPTER.FactorizedBraidedVerifiedCategoryAdapterRejected:
        return
    raise AssertionError("factorized verified-category adapter accepted " + label)


def _document_reference(document, id_field, schema):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document[id_field], schema, raw), raw


def _fixture():
    seed_pair = C6_FIXTURE._pair()
    fusion_subject = seed_pair["fusion_subject"]
    fusion_spec = CI.loads_exact_json(
        seed_pair["fusion_subject_raw"].decode("utf-8"))
    braided_spec = CI.loads_exact_json(
        seed_pair["braided_subject_raw"].decode("utf-8"))
    braided_spec["cat"] = fusion_spec["cat"]
    braided_spec["ring"] = fusion_spec["ring"]
    braided_raw = CI.canonical_bytes(braided_spec)
    braided_subject = CONTRACT.artifact_reference(
        "factorized-focused-physical-r",
        ADAPTER.SOURCE.PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
        braided_raw)
    fusion_receipts = COMMON_FIXTURE._receipts("F", fusion_subject)
    braided_receipts = COMMON_FIXTURE._receipts(
        "R", braided_subject, fusion_receipts[3], fusion_receipts[4])
    fusion_receipt = fusion_receipts[3]
    braided_receipt = braided_receipts[3]
    pair = {
        "fusion_subject": fusion_subject,
        "fusion_subject_raw": seed_pair["fusion_subject_raw"],
        "fusion_receipt": fusion_receipts[0],
        "fusion_receipt_raw": CI.canonical_bytes(fusion_receipts[0]),
        "fusion_receipt_reference": fusion_receipt,
        "braided_subject": braided_subject,
        "braided_subject_raw": braided_raw,
        "braided_receipt": braided_receipts[0],
        "braided_receipt_raw": CI.canonical_bytes(braided_receipts[0]),
        "braided_receipt_reference": braided_receipt,
    }
    labels = fusion_spec["labels"]
    unit = fusion_spec["unit"]
    products = {
        (a, b, c): n for a, b, c, n in fusion_spec["N"]}
    duals = []
    for label in labels:
        candidates = [
            other for other in labels
            if products.get((label, other, unit)) == 1]
        assert len(candidates) == 1
        duals.append(candidates[0])
    n_blob = {
        "schema": ADAPTER.N_ARTIFACT.BLOB_SCHEMA,
        "encoding_profile": ADAPTER.N_ARTIFACT.SPARSE_ENCODING,
        "basis_labels": labels, "unit_label": unit,
        "dual_labels": duals,
        "coordinate_order": ADAPTER.N_ARTIFACT.COORDINATE_ORDER,
        "fusion_convention": ADAPTER.N_ARTIFACT.FUSION_CONVENTION,
        "value_language": ADAPTER.N_ARTIFACT.VALUE_LANGUAGE,
        "omitted_coordinate_semantics": (
            ADAPTER.N_ARTIFACT.SPARSE_OMISSION_SEMANTICS),
        "fusion_coefficients": [
            {"a": a, "b": b, "c": c, "n": n}
            for a, b, c, n in fusion_spec["N"]],
    }
    logical_n = ADAPTER.N_ARTIFACT.decode_n_blob(
        CI.canonical_bytes(n_blob))["logical_presentation"]
    logical_f = ADAPTER.F_ARTIFACT.decode_f_blob(CI.canonical_bytes(
        ADAPTER.F_ARTIFACT.blob_document_from_spec_v3(
            fusion_spec, logical_n)))["logical_presentation"]
    logical_r = ADAPTER.R_ARTIFACT.decode_r_blob(CI.canonical_bytes(
        ADAPTER.R_ARTIFACT.blob_document_from_spec_v3(
            braided_spec, logical_f)))["logical_presentation"]
    fusion_signature = CI.canonical_json(fusion_spec["F"])
    fusion_sp2 = COMMON.K2.mint_spine_identity(
        "F", labels, unit, fusion_spec["N"],
        canonical_f_orbit_signature=fusion_signature)
    braided_sp2 = COMMON.K2.mint_spine_identity(
        "R", labels, unit, fusion_spec["N"],
        canonical_f_orbit_signature=fusion_signature,
        canonical_joint_fr_orbit_signature=CI.canonical_json({
            "F": braided_spec["F"], "R": braided_spec["R"]}))
    store = {
        fusion_subject["artifact_id"]: pair["fusion_subject_raw"],
        braided_subject["artifact_id"]: pair["braided_subject_raw"],
    }
    source = {
        "fusion_subject": fusion_subject,
        "fusion_subject_raw": pair["fusion_subject_raw"],
        "fusion_receipt_reference": fusion_receipt,
        "fusion_receipt_raw": pair["fusion_receipt_raw"],
        "braided_subject": braided_subject,
        "braided_subject_raw": pair["braided_subject_raw"],
        "braided_receipt_reference": braided_receipt,
        "braided_receipt_raw": pair["braided_receipt_raw"],
        "logical_n": logical_n, "logical_f": logical_f,
        "logical_r": logical_r,
        "fusion_sp2_identity": fusion_sp2,
        "braided_sp2_identity": braided_sp2,
    }
    origins = []
    origin_closure = {}
    for name in ("fusion", "braided"):
        proposal_reference = (
            fusion_subject if name == "fusion" else braided_subject)
        proposal_raw = store[proposal_reference["artifact_id"]]
        producer_raw = CI.canonical_bytes({
            "schema": ADAPTER.SOURCE.PROPOSAL.CATEGORY_OUTPUT_SCHEMA,
            "authority": ADAPTER.SOURCE.PROPOSAL._OUTPUT_AUTHORITY,
            "mode": "braiding" if name == "braided" else "fusion",
            "execution_outcome": "COMPLETED",
            "detail": "focused exact producer fixture",
            "raw_engine_candidates_seen": 0,
            "complete_presentations": [],
            "scientific_verdict": "NONE",
            "solution_family_exhaustion_authority": False,
            "empty_locus_authority": False,
            "exact_equivalence_authority": False,
            "category_identity_authority": False,
            "admission_authority": False,
            "writer_authority": False,
            "product_authority": False,
        })
        producer_reference = CONTRACT.artifact_reference(
            "factorized-focused-" + name + "-producer",
            ADAPTER.SOURCE.PROPOSAL.CATEGORY_OUTPUT_SCHEMA, producer_raw)
        origin = ADAPTER.SOURCE.PROPOSAL._origin_document(
            "category_coordinates", "focused-" + name + "-route",
            "source_blind_discovery", [fusion_subject],
            [producer_reference], "focused-raw-" + name, 1,
            proposal_reference)
        raw = CI.canonical_bytes(origin)
        reference = CONTRACT.artifact_reference(
            origin["origin_id"], origin["schema"], raw)
        origins.append((reference, raw))
        origin_closure[proposal_reference["artifact_id"]] = (
            proposal_reference, proposal_raw)
        origin_closure[producer_reference["artifact_id"]] = (
            producer_reference, producer_raw)
    source["origin_assignments"] = tuple(origins)
    source["origin_closure_assignments"] = tuple(
        origin_closure[artifact_id] for artifact_id in sorted(origin_closure))

    fusion_receipt_document = CI.loads_exact_json(
        source["fusion_receipt_raw"].decode("utf-8"))
    braided_receipt_document = CI.loads_exact_json(
        source["braided_receipt_raw"].decode("utf-8"))
    def attempt(role, subject, receipt, origin, marker):
        terminal_raw = CI.canonical_bytes({"fixture": "terminal-" + role})
        terminal_reference = CONTRACT.artifact_reference(
            "factorized-focused-terminal-" + role,
            ADAPTER.SOURCE.IDENTITY.BRAIDED.ATTEMPT.TERMINAL_SCHEMA,
            terminal_raw)
        return {
            "role": role,
            "attempt_id": (
                "causal-category-attempt-sha256-" + marker * 64),
            "terminal_manifest_id": (
                "closed-artifact-closure-manifest-sha256-" + marker * 64),
            "terminal_reference": terminal_reference,
            "proposal_ids": [subject["artifact_id"]],
            "verification_rows": [{
                "proposal_reference": subject,
                "selection_qualification": {
                    "body": {"selected_origin_artifacts": [origin]}},
                "receipt": receipt,
            }],
            "all_archived_proposals_locally_verified": True,
        }

    fusion_attempt = attempt(
        "fusion", fusion_subject, fusion_receipt_document, origins[0][0], "1")
    braided_attempt = attempt(
        "braiding", braided_subject, braided_receipt_document,
        origins[1][0], "2")
    context = {
        "campaign": {"body": {"obligation_plan": {"fixture": True}}},
        "bindings": {
            "campaign": {
                "campaign_id": "discovery-campaign-sha256:" + "3" * 64,
                "file_sha256": "4" * 64, "byte_length": 1,
            },
            "candidate": {
                "candidate_record_id": "theory-candidate-sha256:" + "5" * 64,
                "envelope_file_sha256": "6" * 64,
                "envelope_byte_length": 1,
                "payload_kind": "partial_exact_constraints",
                "payload_schema": "fixture@v1",
                "payload_file_sha256": "7" * 64,
                "payload_byte_length": 1,
            },
            "ruleset": {"fixture": True},
        },
        "input_spec": None,
        "request": {"fixture": True},
    }
    selected = {
        "parent_verification_ordinal": 1,
        "parent_proposal_reference": fusion_subject,
        "parent_receipt_id": fusion_receipt_document["receipt_id"],
        "braiding_attempt_ordinal": 1,
        "child_verification_ordinal": 1,
        "child_proposal_reference": braided_subject,
        "child_receipt_id": braided_receipt_document["receipt_id"],
        "output_spec": {
            "file": ADAPTER.SOURCE.IDENTITY.BRAIDED.OUTPUT_SPEC_FILE,
            "schema": "spec@v3", "indexing": "scalar@v1",
            "file_sha256": braided_subject["sha256"],
            "byte_length": braided_subject["byte_count"],
        },
    }
    parent = ADAPTER.SOURCE.IDENTITY.BRAIDED._document(
        context, fusion_attempt=fusion_attempt,
        braiding_attempts=({
            "parent_verification_ordinal": 1,
            "parent_proposal_reference": fusion_subject,
            "parent_receipt_id": fusion_receipt_document["receipt_id"],
            "status": "COMPLETED", "attempt": braided_attempt,
            "nonterminal_attempt": None,
        },), selected=selected)
    identity = ADAPTER.SOURCE.IDENTITY._document(parent, {})
    identity_reference, identity_raw = _document_reference(
        identity, "result_id", identity["schema"])
    parent_reference, parent_raw = _document_reference(
        parent, "result_id", parent["schema"])
    source.update({
        "identity": identity, "identity_raw": identity_raw,
        "parent": parent, "parent_raw": parent_raw,
    })
    pair = {
        "fusion_subject": fusion_subject,
        "fusion_subject_raw": source["fusion_subject_raw"],
        "fusion_receipt": fusion_receipt_document,
        "fusion_receipt_raw": source["fusion_receipt_raw"],
        "fusion_receipt_reference": fusion_receipt,
        "braided_subject": braided_subject,
        "braided_subject_raw": source["braided_subject_raw"],
        "braided_receipt": braided_receipt_document,
        "braided_receipt_raw": source["braided_receipt_raw"],
        "braided_receipt_reference": braided_receipt,
    }
    original_kernel = ADAPTER.C6.CORE._kernel_execution
    ADAPTER.C6.CORE._kernel_execution = C6_FIXTURE._fake_kernel_execution
    try:
        c6_execution = ADAPTER.C6.CORE.execute_primary_pair(
            identity["result_id"], identity["schema"], identity_raw,
            pair, {})
    finally:
        ADAPTER.C6.CORE._kernel_execution = original_kernel
    c6_root = ADAPTER.C6._root_document(ADAPTER.C6._body(c6_execution))
    c6_reference, c6_raw = _document_reference(
        c6_root, "assurance_id", ADAPTER.C6.SCHEMA)
    c7_body, c7_assignments = C7_FIXTURE._fixture()
    c7_assignments = [
        (reference, raw) for reference, raw in c7_assignments
        if reference["artifact_schema"] not in {
            ADAPTER.SOURCE.IDENTITY.SCHEMA,
            ADAPTER.C7.CORE.SUBJECT_SCHEMA,
        }]
    c7_assignments.extend((
        (identity_reference, identity_raw),
        (braided_subject, source["braided_subject_raw"]),
    ))
    c7_body["source_braided_identity"] = identity_reference
    c7_body["row"]["coordinates"]["source_identity_result_id"] = (
        identity["result_id"])
    c7_body["row"].update({
        "subject": braided_subject,
        "fusion_category_identity_id": source["fusion_sp2_identity"]["id"],
        "braided_category_identity_id": source["braided_sp2_identity"]["id"],
        "fusion_outcome": "PROVED", "braided_outcome": "PROVED",
    })
    c7_body["artifact_index"] = sorted(
        [reference for reference, _raw in c7_assignments],
        key=lambda row: row["artifact_id"])
    c7_root = ADAPTER.C7._root_document(c7_body)
    c7_reference, c7_raw = _document_reference(
        c7_root, "assurance_id", ADAPTER.C7.SCHEMA)
    c6_artifacts = {
        reference["artifact_id"]: raw
        for reference, raw in c6_execution["artifacts"].values()}
    c6_artifacts[c6_reference["artifact_id"]] = c6_raw
    c7_artifacts = {
        reference["artifact_id"]: raw
        for reference, raw in c7_assignments}
    c7_artifacts[c7_reference["artifact_id"]] = c7_raw
    return (
        source, c6_root, c6_reference, c6_artifacts,
        c7_root, c7_reference, c7_artifacts)


def _archive_state_roundtrip(module, root, reference, artifacts):
    registry = module._profile_registry()
    references = {
        row["artifact_id"]: row for row in (
            reference, *root["body"]["artifact_index"])
    }
    assert set(references) == set(artifacts)
    registry_id = registry.reference["artifact_id"]
    resolved = ADAPTER.CLOSURE.ResolvedArtifactClosure(
        CI.canonical_bytes({"body": {
            "profile_registry": registry.reference,
        }}),
        "focused-manifest",
        {**references, registry_id: registry.reference},
        {**artifacts, registry_id: registry.raw},
        (reference["artifact_id"],),
    )
    assert registry_id in resolved.artifact_ids

    class Session:
        def load(self, directory, manifest_id):
            assert directory == "unused"
            assert manifest_id == resolved.manifest_id
            return resolved

    fake_module = types.SimpleNamespace(
        ARCHIVE=types.SimpleNamespace(
            open_archive_session=lambda supplied: (
                Session() if supplied is registry else None)),
        _profile_registry=lambda: registry,
        _root_loader=module._root_loader,
        _root_reference=module._root_reference,
    )
    reopened_root, reopened_reference, reopened_artifacts = (
        ADAPTER._archive_state(
            fake_module, "unused", resolved.manifest_id))
    assert reopened_root == root
    assert reopened_reference == reference
    assert reopened_artifacts == artifacts
    assert registry_id not in reopened_artifacts


def main():
    state = _fixture()
    _archive_state_roundtrip(
        ADAPTER.C6, state[1], state[2], state[3])
    _archive_state_roundtrip(
        ADAPTER.C7, state[4], state[5], state[6])
    compiled = ADAPTER._compile_reopened(*state)
    member = compiled["verified_category_member"]
    source, _c6, c6_reference, c6_artifacts, _c7, c7_reference, c7_artifacts = state
    full_store = compiled["artifact_bytes_by_id"]
    assert {
        reference["artifact_id"]: raw
        for reference, raw in compiled["artifact_assignments"]
    } == full_store
    assert COMMON.validate_member_with_artifacts(member, full_store) == member
    assert member["body"]["source_lane"] == "category_coordinates"
    assert member["body"]["local_validity_assurance"] == c6_reference
    assert member["body"]["identity_assurance"] == c7_reference
    assert member["body"]["category_algebra_not_recomputed"] is True
    assert compiled["category_algebra_recomputed"] is False
    assert all(compiled[field] is False for field in (
        "standalone_durable_authority", "scientific_authority",
        "category_admission_authority", "release_authority",
        "writer_authority", "product_authority"))

    changed = copy.deepcopy(state)
    changed[4]["body"]["row"]["fusion_category_identity_id"] = "forged"
    _must_reject(
        lambda: ADAPTER._compile_reopened(*changed),
        "a changed independent-C7 fusion identity")
    changed = copy.deepcopy(state)
    changed[1]["body"]["paths"]["fusion"]["primary_receipt"] = (
        changed[0]["braided_receipt_reference"])
    _must_reject(
        lambda: ADAPTER._compile_reopened(*changed),
        "a crossed primary F/R receipt")
    changed = copy.deepcopy(state)
    changed[0]["fusion_subject_raw"] = CI.canonical_bytes({"forged": True})
    _must_reject(
        lambda: ADAPTER._compile_reopened(*changed),
        "changed physical fusion bytes")

    original = ADAPTER.SOURCE.reopen
    entered = []

    def forged(*_args, **_kwargs):
        entered.append(True)
        return {}

    ADAPTER.SOURCE.reopen = forged
    try:
        _must_reject(
            lambda: ADAPTER.compile_factorized_verified_member(
                "unused", "unused", "unused", "unused", "unused",
                "unused"),
            "a replaced public source reopen callpoint")
        assert entered == []
    finally:
        ADAPTER.SOURCE.reopen = original
    ADAPTER._require_callpoints()

    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert REAL.main([]) == 0
    assert stream.getvalue() == (
        "theory factorized braided lane-neutral integration: UNRUN "
        "(explicit --run-real required)\n")

    print(
        "theory_factorized_braided_verified_category_adapter_test=PASS "
        "six_receipts=true source_c6_c7_joins=true lane_neutral=true "
        "category_algebra_recomputed=false default_unrun=true "
        "authority=false")


if __name__ == "__main__":
    main()
