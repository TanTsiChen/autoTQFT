#!/usr/bin/env python3
"""Adversarial controls for durable-before-selection batch retention."""

import copy
import os
import pickle
import sys
import tempfile
import types

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import solver_verifier_contract as CONTRACT
import solver_verifier_normal_return_batch_archive_candidate as BATCH_ARCHIVE
import solver_verifier_normal_return_replay_candidate as REPLAY
import solver_verifier_proposal_adapters as ADAPTER
import solver_verifier_proposal_bundle_v2 as BUNDLE_V2
import solver_verifier_real_batch_v2_bridge_candidate as BRIDGE


class SimulatedCrash(RuntimeError):
    pass


def reject(action, label, expected=(TypeError, ValueError, KeyError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("normal-return batch archive accepted " + label)


def parent_spec():
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "NORMAL_RETURN_BATCH_ARCHIVE_VEC_Z2",
        "cat": "normal-return-batch-archive-parent",
        "labels": ["1", "x"],
        "unit": "1",
        "N": [
            ["1", "1", "1", 1],
            ["1", "x", "x", 1],
            ["x", "1", "x", 1],
            ["x", "x", "1", 1],
        ],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def fusion_child(parent, sign):
    child = copy.deepcopy(parent)
    child["F"] = {"x|x|x|x|1|1": {"rat": [sign, 1]}}
    return child


def category_output(rows):
    return {
        "schema": ADAPTER.CATEGORY_OUTPUT_SCHEMA,
        "authority": ADAPTER._OUTPUT_AUTHORITY,
        "mode": "fusion",
        "execution_outcome": "COMPLETED",
        "detail": "focused A(o1,o2 duplicate) plus B(o3) archive return",
        "raw_engine_candidates_seen": len(rows),
        "complete_presentations": copy.deepcopy(rows),
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "empty_locus_authority": False,
        "exact_equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def build_bridge():
    parent = parent_spec()
    parent_raw = CI.canonical_bytes(parent)
    parent_reference = CONTRACT.artifact_reference(
        "normal-return-batch-archive-n-parent",
        "complete-exact-n-presentation@v1", parent_raw)
    request = CONTRACT.build_solver_request(
        query_kind="find_one_presentation",
        target_profile="fusion-category-validity@v1",
        presentation_profile=ADAPTER.FUSION_PRESENTATION_PROFILE,
        input_artifacts=[parent_reference],
        exact_coordinate_domain=parent_reference,
        solver_route_profile=REPLAY.FUSION_ROUTE,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode="synthetic_regression")
    rows = [
        {"origin_id": "archive/o1", "spec": fusion_child(parent, -1)},
        {"origin_id": "archive/o2", "spec": fusion_child(parent, -1)},
        {"origin_id": "archive/o3", "spec": fusion_child(parent, 1)},
    ]
    output = category_output(rows)
    ADAPTER._validate_category_output(output, "fusion", parent)
    output_raw = CI.canonical_bytes(output)
    output_reference = CONTRACT.artifact_reference(
        "category-producer-output-sha256-" + REPLAY._sha256(output_raw),
        ADAPTER.CATEGORY_OUTPUT_SCHEMA, output_raw)
    batch = ADAPTER._resolved_batch(
        request, rows, "COMPLETED", len(rows), output["detail"],
        lane="category_coordinates",
        route=REPLAY.FUSION_ROUTE,
        source_mode="synthetic_regression",
        presentation_profile=ADAPTER.FUSION_PRESENTATION_PROFILE,
        input_artifacts=[parent_reference],
        retained_input_bytes=[(parent_reference, parent_raw)],
        producer_artifacts=[output_reference],
        retained_producer_bytes=[(output_reference, output_raw)])
    return BRIDGE.bridge_resolved_proposal_batch(batch)


def proposal_roles(bridge):
    result = {}
    for row in bridge.v2_bundle["body"]["proposals"]:
        reference = row["proposal_artifact"]
        spec = CI.loads_exact_json(
            bridge.artifact_bytes(reference["artifact_id"]).decode("utf-8"))
        sign = spec["F"]["x|x|x|x|1|1"]["rat"][0]
        result["A" if sign == -1 else "B"] = (
            reference["artifact_id"], tuple(row["origin_ids"]))
    assert set(result) == {"A", "B"}
    assert len(result["A"][1]) == 2
    assert len(result["B"][1]) == 1
    return result


def clone_bridge(
        bridge, *, artifacts=None, v1_raw=None, v2_raw=None,
        receipt_raw=None, envelope_raw=None):
    if artifacts is None:
        artifacts = {
            artifact_id: bridge.artifact_bytes(artifact_id)
            for artifact_id in bridge.artifact_ids}
    return BRIDGE.ResolvedProposalBatchV2Bridge(
        bridge._request_raw,
        bridge._v1_bundle_raw if v1_raw is None else v1_raw,
        bridge._v2_bundle_raw if v2_raw is None else v2_raw,
        bridge._replay_receipt_raw if receipt_raw is None else receipt_raw,
        bridge._envelope_raw if envelope_raw is None else envelope_raw,
        artifacts, _factory_token=BRIDGE._FACTORY_TOKEN)


def remint_invocation(invocation):
    invocation["invocation_id"] = BUNDLE_V2._invocation_id({
        key: value for key, value in invocation.items()
        if key != "invocation_id"})


def owner_swapped_v2(bridge):
    bundle = copy.deepcopy(bridge.v2_bundle)
    first, second = bundle["body"]["proposals"]
    first_owner = first["origin_ids"][0]
    second_owner = second["origin_ids"][0]
    first["origin_ids"][0] = second_owner
    second["origin_ids"][0] = first_owner
    first["origin_ids"].sort()
    second["origin_ids"].sort()
    invocation = bundle["body"]["proposal_accounting"]["invocations"][0]
    invocation["observed_presentations"] = sorted(
        ({
            "origin_id": origin_id,
            "proposal_artifact": copy.deepcopy(row["proposal_artifact"]),
        } for row in bundle["body"]["proposals"]
         for origin_id in row["origin_ids"]),
        key=lambda row: (
            row["origin_id"], row["proposal_artifact"]["artifact_id"]))
    remint_invocation(invocation)
    bundle["bundle_id"] = BUNDLE_V2._bundle_id(bundle["body"])
    BUNDLE_V2.validate_solver_proposal_bundle(bundle, bridge.request)
    return bundle


def owner_swapped_v1(bridge):
    bundle = copy.deepcopy(bridge.v1_bundle)
    first, second = bundle["body"]["proposals"]
    first_owner = first["origin_ids"][0]
    second_owner = second["origin_ids"][0]
    first["origin_ids"][0] = second_owner
    second["origin_ids"][0] = first_owner
    first["origin_ids"].sort()
    second["origin_ids"].sort()
    bundle = CONTRACT._mint_document(CONTRACT.BUNDLE_SCHEMA, bundle["body"])
    CONTRACT.validate_solver_proposal_bundle(bundle, bridge.request)
    return bundle


def roots(archive):
    directory = os.path.join(archive, "roots")
    if not os.path.isdir(directory):
        return []
    return [name for name in os.listdir(directory) if not name.startswith(".")]


def reject_archive(session, bridge, label):
    with tempfile.TemporaryDirectory() as temporary:
        reject(
            lambda: session.archive_bridge(
                bridge, os.path.join(temporary, "archive")),
            label)


def in_memory_only_state(session, bridge):
    """Reproduce the old private-token exploit without publishing a root."""
    state = BATCH_ARCHIVE._state_from_bridge(bridge)
    root = BATCH_ARCHIVE._build_archive_root(state)
    root_raw = CI.canonical_bytes(root)
    root_reference = BATCH_ARCHIVE.archive_root_reference(root)
    assignments = [
        (reference, state["resolver"][artifact_id])
        for artifact_id, reference in sorted(state["references"].items())]
    assignments.append((root_reference, root_raw))
    resolved, _canonical_assignments = (
        BATCH_ARCHIVE.CLOSURE.build_and_resolve_closure(
            [root_reference], assignments, session._registry))
    return BATCH_ARCHIVE._state_from_loaded_closure(resolved)


def main():
    bridge = build_bridge()
    roles = proposal_roles(bridge)
    a_id, a_origins = roles["A"]
    b_id, b_origins = roles["B"]
    assert set(a_origins).isdisjoint(b_origins)
    session = BATCH_ARCHIVE.open_normal_return_batch_archive_session()
    assert session.scientific_authority is False
    assert session.writer_authority is False
    reject(lambda: pickle.dumps(session), "a serialized archive session")

    # Archiving may reopen exact producer-return bytes, but must not invoke a
    # solver, category verifier, selection policy, or independent C7 replay.
    originals = (
        ADAPTER._run_category_driver,
        ADAPTER.verify_one_proposal,
        ADAPTER.A1.generate_primary,
        BATCH_ARCHIVE.qualify_archived_proposal,
    )

    def fatal(*_args, **_kwargs):
        raise AssertionError("forbidden heavy/downstream operation during archive")

    ADAPTER._run_category_driver = fatal
    ADAPTER.verify_one_proposal = fatal
    ADAPTER.A1.generate_primary = fatal
    BATCH_ARCHIVE.qualify_archived_proposal = fatal
    assert all(
        getattr(value, "__name__", "") !=
            "solver_verifier_cr1_independent_c7"
        for value in BATCH_ARCHIVE.__dict__.values())
    c7_module_name = "solver_verifier_cr1_independent_c7"
    prior_c7_module = sys.modules.get(c7_module_name)
    fake_c7 = types.ModuleType(c7_module_name)
    fake_c7.validate_replay = fatal
    sys.modules[c7_module_name] = fake_c7
    positive_temporary = tempfile.TemporaryDirectory()
    archive = os.path.join(positive_temporary.name, "archive")
    try:
        capability = session.archive_bridge(bridge, archive)
        assert capability.archive_persistence_authority is False
        assert capability.archive_observation_authority is False
        assert capability.arbitrary_interruption_losslessness_authority \
            is False
        assert capability.scientific_authority is False
        assert capability.release_authority is False
        assert capability.writer_authority is False
        assert set(capability.proposal_ids) == {a_id, b_id}
        manifest_id = capability.manifest_id
        reject(
            lambda: pickle.dumps(capability),
            "a serialized fresh-loaded handle")
        # The public load path creates another zero-authority handle only
        # after a physical root/object replay.
        reloaded = session.load(archive, manifest_id)
        assert reloaded.root_id == capability.root_id
    finally:
        if prior_c7_module is None:
            del sys.modules[c7_module_name]
        else:
            sys.modules[c7_module_name] = prior_c7_module
        (
            ADAPTER._run_category_driver,
            ADAPTER.verify_one_proposal,
            ADAPTER.A1.generate_primary,
            BATCH_ARCHIVE.qualify_archived_proposal,
        ) = originals

    qa = reloaded.qualify(a_id)
    qb = reloaded.qualify(b_id)
    for qualification in (qa, qb):
        BATCH_ARCHIVE.validate_selection_qualification_with_archive(
            qualification, reloaded)
        body = qualification["body"]
        assert body["archive_manifest_id"] == reloaded.manifest_id
        assert body["fresh_archive_reload_observed"] is True
        assert body["archive_session_load_path_exercised"] is True
        assert body["standalone_document_establishes_physical_archive"] \
            is False
        assert body["archive_aware_revalidation_required"] is True
        assert body["archive_persistence_authority"] is False
        assert body["archive_observation_authority"] is False
        assert body["producer_normal_return_causally_established"] is False
        assert body["arbitrary_interruption_losslessness_authority"] is False
        assert body["scientific_verdict"] == "NONE"
        for field, value in body.items():
            if field.endswith("_authority"):
                assert value is False, field
    assert {
        row["artifact_id"]
        for row in qa["body"]["selected_origin_artifacts"]} == set(a_origins)
    assert {
        row["artifact_id"]
        for row in qb["body"]["selected_origin_artifacts"]} == set(b_origins)
    assert qa["body"]["selected_origin_count"] == 2
    assert qb["body"]["selected_origin_count"] == 1

    # One transaction-scoped multi-selection performs one complete physical
    # load, retains the whole validated batch, and derives both owner sets.
    # Archive-aware multi-validation performs one further complete load; it
    # must not regress to one O(batch) load per proposal.
    physical_loads = {"count": 0}
    index_builds = {"count": 0}
    original_physical_load = ARCHIVE.DurableClosureArchiveSession.load
    original_selection_indexes = BATCH_ARCHIVE._selection_indexes

    def counted_physical_load(archive_session, *args, **kwargs):
        physical_loads["count"] += 1
        return original_physical_load(archive_session, *args, **kwargs)

    def counted_selection_indexes(*args, **kwargs):
        index_builds["count"] += 1
        return original_selection_indexes(*args, **kwargs)

    ARCHIVE.DurableClosureArchiveSession.load = counted_physical_load
    BATCH_ARCHIVE._selection_indexes = counted_selection_indexes
    try:
        qualified_many = reloaded.qualify_many()
        assert physical_loads["count"] == 1
        assert index_builds["count"] == 1
        assert tuple(
            row["body"]["selected_proposal"]["artifact_id"]
            for row in qualified_many) == tuple(sorted((a_id, b_id)))
        assert qualified_many == (
            qa if a_id < b_id else qb,
            qb if a_id < b_id else qa,
        )
        validated_many = (
            BATCH_ARCHIVE.validate_selection_qualifications_with_archive(
                tuple(reversed(qualified_many)), reloaded))
        assert validated_many == qualified_many
        assert physical_loads["count"] == 2
        assert index_builds["count"] == 2
    finally:
        ARCHIVE.DurableClosureArchiveSession.load = original_physical_load
        BATCH_ARCHIVE._selection_indexes = original_selection_indexes
    assert reloaded.qualify_many([a_id]) == (qa,)
    loaded_state = BATCH_ARCHIVE._capability_state(reloaded)
    indexed_root_id, proposals_by_id, origins_by_id = (
        BATCH_ARCHIVE._selection_indexes(loaded_state))
    assert indexed_root_id == loaded_state["root"]["root_id"]
    reject(
        lambda: BATCH_ARCHIVE._qualification_from_state(
            loaded_state, a_id, selection_indexes=(
                "another-archive-root", proposals_by_id, origins_by_id)),
        "selection indexes reused across archive roots")
    reject(
        lambda: reloaded.qualify_many([a_id, a_id]),
        "a repeated multi-selection proposal identity")
    reject(
        lambda: reloaded.qualify_many(["outside-archive"]),
        "an out-of-archive multi-selection proposal identity")
    reject(
        lambda: BATCH_ARCHIVE.
            validate_selection_qualifications_with_archive((qa, qa), reloaded),
        "repeated documents in archive-aware multi-validation")
    reject(
        lambda: BATCH_ARCHIVE.qualify_archived_proposal(
            reloaded, a_id, list(a_origins)),
        "a caller-supplied origin list")
    reject(
        lambda: BATCH_ARCHIVE.qualify_archived_proposal(bridge, a_id),
        "selection before a durable archive root")

    # A content-addressed but owner-trimmed qualification remains powerless
    # and, more importantly, cannot validate against the archived capability.
    trimmed = copy.deepcopy(qa)
    trimmed["body"]["selected_origin_artifacts"] = trimmed["body"][
        "selected_origin_artifacts"][:1]
    trimmed["body"]["selected_origin_count"] = 1
    trimmed["body"]["selected_origin_accounting_sha256"] = (
        BATCH_ARCHIVE._reference_digest(
            "autotqft-archived-selected-proposal-origins@v1",
            trimmed["body"]["selected_origin_artifacts"]))
    trimmed["qualification_id"] = BATCH_ARCHIVE._document_id(
        BATCH_ARCHIVE._SELECTION_PREFIX, BATCH_ARCHIVE._SELECTION_TAG,
        BATCH_ARCHIVE.SELECTION_SCHEMA, trimmed["body"])
    BATCH_ARCHIVE.validate_selection_qualification(trimmed)
    reject(
        lambda: BATCH_ARCHIVE.validate_selection_qualification_with_archive(
            trimmed, reloaded),
        "a content-addressed but incomplete owner set")
    for field in (
            "archive_persistence_authority",
            "archive_observation_authority"):
        escalated = copy.deepcopy(qa)
        escalated["body"][field] = True
        escalated["qualification_id"] = BATCH_ARCHIVE._document_id(
            BATCH_ARCHIVE._SELECTION_PREFIX,
            BATCH_ARCHIVE._SELECTION_TAG,
            BATCH_ARCHIVE.SELECTION_SCHEMA, escalated["body"])
        reject(
            lambda escalated=escalated: (
                BATCH_ARCHIVE.validate_selection_qualification(escalated)),
            "a reminted " + field)
    positive_temporary.cleanup()

    # Regression for the private-token exploit: an attacker can assemble the
    # complete closure entirely in memory and call private constructors.  The
    # resulting handle still has zero authority, and qualification performs a
    # new physical path/manifest read, so no archive means no document.
    forged_state = in_memory_only_state(session, bridge)
    with tempfile.TemporaryDirectory() as temporary:
        unpublished_path = os.path.join(temporary, "never-published")
        forged = BATCH_ARCHIVE.FreshLoadedNormalReturnBatch(
            session, unpublished_path, forged_state,
            _factory_token=BATCH_ARCHIVE._CAPABILITY_TOKEN)
        assert forged.archive_persistence_authority is False
        assert forged.archive_observation_authority is False
        assert forged.arbitrary_interruption_losslessness_authority is False
        assert forged.scientific_authority is False
        assert forged.release_authority is False
        assert forged.writer_authority is False
        reject(
            lambda: forged.qualify(a_id),
            "an in-memory private-token closure as a physical archive")
        assert not os.path.exists(unpublished_path)

    # Missing proposal B or its unique o3 owner cannot be archived even when
    # a factory-shaped bridge object is forged around the remaining bytes.
    artifacts = {
        artifact_id: bridge.artifact_bytes(artifact_id)
        for artifact_id in bridge.artifact_ids}
    missing_b = dict(artifacts)
    del missing_b[b_id]
    reject_archive(
        session, clone_bridge(bridge, artifacts=missing_b),
        "a bridge missing proposal B")
    missing_o3 = dict(artifacts)
    del missing_o3[b_origins[0]]
    reject_archive(
        session, clone_bridge(bridge, artifacts=missing_o3),
        "a bridge missing B's o3 owner")

    # A validly reminted v2 owner swap is stale against the receipt/envelope;
    # a validly reminted v1 owner swap differs from v2.  Neither is repaired
    # by choosing one representation as authoritative.
    swapped_v2 = owner_swapped_v2(bridge)
    swapped_v2_raw = CI.canonical_bytes(swapped_v2)
    swapped_v2_artifacts = dict(artifacts)
    del swapped_v2_artifacts[bridge.v2_bundle["bundle_id"]]
    swapped_v2_artifacts[swapped_v2["bundle_id"]] = swapped_v2_raw
    reject_archive(
        session,
        clone_bridge(
            bridge, artifacts=swapped_v2_artifacts,
            v2_raw=swapped_v2_raw),
        "a reminted v2 owner swap")

    swapped_v1 = owner_swapped_v1(bridge)
    swapped_v1_raw = CI.canonical_bytes(swapped_v1)
    swapped_v1_artifacts = dict(artifacts)
    del swapped_v1_artifacts[bridge.v1_bundle["bundle_id"]]
    swapped_v1_artifacts[swapped_v1["bundle_id"]] = swapped_v1_raw
    reject_archive(
        session,
        clone_bridge(
            bridge, artifacts=swapped_v1_artifacts,
            v1_raw=swapped_v1_raw),
        "a v1/v2 owner mismatch")

    stale_receipt = copy.deepcopy(bridge.normal_return_replay_receipt)
    stale_receipt["body"]["distinct_proposal_count"] -= 1
    stale_receipt_raw = CI.canonical_bytes(stale_receipt)
    stale_artifacts = dict(artifacts)
    stale_artifacts[stale_receipt["receipt_id"]] = stale_receipt_raw
    reject_archive(
        session,
        clone_bridge(
            bridge, artifacts=stale_artifacts,
            receipt_raw=stale_receipt_raw),
        "a stale replay receipt")

    # Physical corruption after root publication fails closed on fresh load.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        capability = session.archive_bridge(bridge, archive)
        object_path = ARCHIVE._object_path(
            os.path.join(archive, "objects"), b_id)
        with open(object_path, "ab") as handle:
            handle.write(b" ")
        reject(
            lambda: session.load(archive, capability.manifest_id),
            "corrupt archived proposal bytes")
        reject(
            lambda: capability.qualify(b_id),
            "a stale handle after archived proposal corruption")

    # A crash before generic root publication returns no selection capability
    # and leaves no published archive root.  Generic archive tests separately
    # cover every object/root/fsync fault boundary and retry path.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        original_publish_root = ARCHIVE._publish_root

        def crash_before_root(*_args, **_kwargs):
            raise SimulatedCrash("before normal-return archive root")

        ARCHIVE._publish_root = crash_before_root
        try:
            reject(
                lambda: session.archive_bridge(bridge, archive),
                "a pre-root crash as successful archive",
                expected=(SimulatedCrash,))
        finally:
            ARCHIVE._publish_root = original_publish_root
        assert roots(archive) == []
        reject(
            lambda: BATCH_ARCHIVE.qualify_archived_proposal(bridge, a_id),
            "selection after a pre-root crash")

    print(
        "solver_verifier_normal_return_batch_archive_candidate_test: exact "
        "request/v1/v2/producer/replay/bridge/proposal/origin inventory is "
        "published objects-first/root-last and freshly reloaded before "
        "selection; transaction-scoped qualify_many loads and indexes the "
        "complete root-bound batch once while A retains o1+o2 and B/o3 "
        "remains archived and later "
        "selectable; missing B/o3, owner swaps, v1/v2 mismatch, stale "
        "receipt, corruption, caller owner lists, in-memory private-token "
        "forgery, and pre-root selection fail closed; each qualification "
        "reopens the physical path and archive invokes no solver, verifier, "
        "selection policy, or C7; every archive/scientific/identity/release/"
        "writer/product authority remains false")


if __name__ == "__main__":
    main()
