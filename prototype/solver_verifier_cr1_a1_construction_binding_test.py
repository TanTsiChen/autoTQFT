"""Focused adversarial tests for candidate A1 construction binding."""

import copy
import hashlib
import inspect
import json
import os
import pickle
import threading

import jsonschema

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_a1_construction_binding as BINDING
import symmetry_a1_s1 as A1
import symmetry_a1_s1_campaign as CAMPAIGN


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RELEASE_ROOT = os.path.join(
    REPO, *CAMPAIGN.RELEASE_ROOT_RELATIVE.split("/"))
A1_RELEASE_LEVELS = (1, 2, 3, 4)


def rejects(action, label, contains=None):
    try:
        action()
    except (
            AttributeError, TypeError, ValueError, RuntimeError,
            jsonschema.ValidationError,
            CLOSURE.ArtifactIdentityCollision) as exc:
        if contains is not None:
            assert contains in str(exc), (label, exc)
        return
    raise AssertionError("A1 construction binding accepted " + label)


def _reference(name, schema, document=None):
    value = (
        {"schema": "a1-construction-binding-test-evidence@v1", "name": name}
        if document is None else document)
    raw = CI.canonical_bytes(value)
    return CONTRACT.artifact_reference(
        "a1-binding-test-" + name + "-" + hashlib.sha256(raw).hexdigest(),
        schema, raw)


def _document_reference(document, schema, id_field):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(document[id_field], schema, raw)


def _content_reference(document, schema, prefix):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        prefix + hashlib.sha256(raw).hexdigest(), schema, raw)


def _remint(document, change):
    changed = copy.deepcopy(document)
    change(changed["body"])
    changed["receipt_id"] = BINDING._content_id(changed["body"])
    return changed


def _changed_identity(identity, field, value):
    payload = copy.deepcopy(identity["payload"])
    payload[field] = value
    return CI.mint_identity(identity["domain"], identity["namespace"], payload)


def _runtime_document(filename):
    with open(os.path.join(HERE, filename), encoding="utf-8") as handle:
        return json.load(handle)


def _fixture(level=1, *, released=None):
    if released is None:
        released = CAMPAIGN.load_evidence(
            RELEASE_ROOT, fresh_validate_members=False)
    _run, artifacts, persisted = released
    artifact = next(
        row for row in artifacts
        if row["family_member_identity"]["payload"]["coordinates"][
            "level"] == level)
    family_row = next(
        row for row in persisted["family_replay"]["members"]
        if row["level"] == level)
    ordinary = family_row["ordinary_spine_integration"]
    fusion = ordinary["f_spine_identity"]
    braided = ordinary["r_spine_identity"]
    construction = BINDING.construction_presentation_identity(
        artifact["family_manifest_identity"],
        artifact["family_member_identity"])

    membership_runtime = _runtime_document(
        "atlas_runtime_contract_v8_candidate.json")
    independent_runtime = _runtime_document(
        "atlas_runtime_contract_v9_candidate.json")
    evidence = {
        "source_closure_manifest": _reference(
            "source-manifest", CLOSURE.MANIFEST_SCHEMA),
        "source_receipt_assembly": _reference(
            "source-assembly",
            BINDING.CR1.RECEIPT_ASSEMBLY_SCHEMA),
        "source_receipt_root": _reference(
            "source-root",
            BINDING.CR1.RUNTIME_BOUND_SYMMETRY_SCHEMA),
        "source_proposal_origin": _reference(
            "source-origin", "scientific-proposal-origin@v1-candidate"),
        "source_materialization": _reference(
            "source-primary", A1.PRIMARY_SCHEMA),
        "source_presentation": _reference(
            "source-presentation",
            BINDING.CR1.PROPOSAL.BRAIDED_PRESENTATION_PROFILE),
        "source_adapter_records": [
            {"level": level, "artifact": _reference(
                "source-adapter-" + level.lower(),
                "scientific-verification-receipt-adapter-record@v1-candidate")}
            for level in ("F", "R")],
        "family_release_replay": _content_reference(
            persisted, CAMPAIGN.REPLAY_SCHEMA,
            "a1-family-release-replay-test-sha256-"),
        "family_manifest_identity": K2.canonical_identity_reference(
            artifact["family_manifest_identity"]),
        "family_member_identity": K2.canonical_identity_reference(
            artifact["family_member_identity"]),
        "construction_replay_identity": _document_reference(
            artifact["construction_replay_identity"],
            BINDING._CONSTRUCTION_REPLAY_IDENTITY_ARTIFACT_SCHEMA, "id"),
        "category_membership_manifest": _reference(
            "membership-manifest",
            "scientific-cr1-category-membership-manifest@v1-candidate"),
        "category_membership_receipts": [
            {"level": level, "artifact": _reference(
                "membership-receipt-" + level.lower(),
                "scientific-cr1-category-membership-receipt@v1-candidate")}
            for level in ("F", "R")],
        "independent_closure_manifest": _reference(
            "independent-closure-manifest", CLOSURE.MANIFEST_SCHEMA),
        "independent_c7_manifest": _reference(
            "independent-manifest",
            "scientific-cr1-independent-c7-manifest@v1-candidate"),
        "independent_c7_replays": [
            {"level": level, "artifact": _reference(
                "independent-replay-" + level.lower(),
                "scientific-cr1-independent-c7-replay@v1-candidate")}
            for level in ("F", "R")],
        "membership_runtime": _document_reference(
            membership_runtime, membership_runtime["schema"], "runtime_id"),
        "independent_c7_runtime": _document_reference(
            independent_runtime, independent_runtime["schema"], "runtime_id"),
        "effective_component_registry": independent_runtime["body"][
            "effective_component_registry"],
        "membership_component_binding": K2.canonical_identity_reference(
            membership_runtime["body"]["profile_component_binding"]),
        "independent_c7_component_binding":
            K2.canonical_identity_reference(
                independent_runtime["body"]["profile_component_binding"]),
    }
    receipt = BINDING._receipt_document(
        evidence, construction, fusion, braided)
    # This is only a structural receipt fixture.  Focused permit mechanics use
    # a stubbed validator below and therefore establish no current-closure C7
    # result; the real closure is exercised only by the long integrated lane.
    return receipt, artifact, persisted


def _assert_structural_positive(level, fixture):
    """Check one passive receipt/projection without claiming a live C7 replay."""
    receipt, artifact, persisted = fixture
    assert BINDING.validate_receipt(receipt) == receipt
    member = artifact["family_member_identity"]
    assert member["payload"]["coordinates"]["level"] == level
    assert receipt["body"]["evidence"]["family_member_identity"] == (
        K2.canonical_identity_reference(member))
    expected_construction = BINDING.construction_presentation_identity(
        artifact["family_manifest_identity"], member)
    assert CI.compare_identity_for_write(
        receipt["body"]["construction_presentation"]["canonical_identity"],
        expected_construction)

    family_rows = [
        row for row in persisted["family_replay"]["members"]
        if row["level"] == level]
    assert len(family_rows) == 1
    ordinary = family_rows[0]["ordinary_spine_integration"]
    assert CI.compare_identity_for_write(
        receipt["body"]["fusion_parent_support"]["canonical_identity"],
        ordinary["f_spine_identity"])
    assert CI.compare_identity_for_write(
        receipt["body"]["category_output"]["canonical_identity"],
        ordinary["r_spine_identity"])

    projection = BINDING._passive_projection_document(receipt)
    assert projection["edge_profile"] == (
        "internal_category_construction@v1")
    assert projection["key_endpoints"] == [{
        "schema": "scientific-edge-endpoint@v1",
        "role": "construction_presentation",
        "endpoint_profile": "construction_presentation",
        "subject_kind": "construction_presentation",
        "identity": K2.canonical_identity_reference(expected_construction),
    }]
    assert projection["result_endpoints"][0]["role"] == "category_output"
    assert projection["result_endpoints"][0]["identity"] == (
        receipt["body"]["category_output"])
    assert projection["assertion_payload"] == {}
    assert all(
        receipt["body"][field] is False and projection[field] is False
        for field in BINDING._FALSE_AUTHORITY_FIELDS)
    return projection


def _cross_level_structural_controls(fixtures):
    """Reject family/presentation joins taken from different released levels."""
    for index, level in enumerate(A1_RELEASE_LEVELS):
        other_level = A1_RELEASE_LEVELS[(index + 1) % len(A1_RELEASE_LEVELS)]
        receipt, _artifact, _persisted = fixtures[level]
        _other_receipt, other_artifact, other_persisted = fixtures[other_level]

        changed = copy.deepcopy(receipt)
        changed["body"]["evidence"]["family_member_identity"] = (
            K2.canonical_identity_reference(
                other_artifact["family_member_identity"]))
        changed["receipt_id"] = BINDING._content_id(changed["body"])
        rejects(
            lambda changed=changed: BINDING.validate_receipt(changed),
            "a level-%d member under the level-%d construction key" % (
                other_level, level),
            "construction presentation")

        other_candidate = other_artifact[
            "construction_replay_identity"]["payload"]["candidate"]
        other_rows = [
            row for row in other_persisted["family_replay"]["members"]
            if row["level"] == other_level]
        assert len(other_rows) == 1
        other_ordinary = other_rows[0]["ordinary_spine_integration"]
        rejects(
            lambda level=level, other_candidate=other_candidate,
                   other_ordinary=other_ordinary: BINDING._family_evidence(
                       level, other_candidate["spec"],
                       other_ordinary["f_spine_identity"],
                       other_ordinary["r_spine_identity"]),
            "level-%d source coordinates joined to level-%d family evidence" % (
                other_level, level),
            "exact bytes")


def _poisoned_operational_controls(receipt):
    import atlas_f_primary_artifact as PRIMARY_F
    import atlas_fr_independent_c7 as INDEPENDENT_C7
    import atlas_fr_receipt_backed_subject as PRIMARY_C7
    import atlas_r_primary_artifact as PRIMARY_R
    import solver_verifier_braided_child_executor as C5
    import solver_verifier_object_executor as C4

    def forbidden(*_args, **_kwargs):
        raise AssertionError(
            "receipt replay or MC-5 projection invoked category algebra")

    controls = (
        (C4, "execute_closed_presentation"),
        (C5, "execute_braided_child_presentation"),
        (PRIMARY_F, "build_validity_proposition"),
        (PRIMARY_R, "build_validity_proposition"),
        (PRIMARY_C7, "resolve_subject_from_receipt"),
        (INDEPENDENT_C7, "replay_category_identity"),
        (A1, "generate_primary"),
        (A1, "ordinary_spine_integration"),
        (A1, "validate_artifact"),
    )
    originals = [(owner, name, getattr(owner, name)) for owner, name in controls]
    forged = object.__new__(
        BINDING.ValidatedA1ConstructionBindingCredential)
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden)
        rejects(
            lambda: BINDING.validate_operational_receipt(
                receipt, credential_capability=None),
            "an algebra-poisoned receipt without a credential", "credential")
        rejects(
            lambda: BINDING.validate_operational_receipt(
                receipt, credential_capability=forged),
            "an object.__new__ forged credential", "credential")
        rejects(
            lambda: BINDING.project_internal_category_construction(
                receipt, credential_capability=forged),
            "a projection under a forged credential", "credential")
        rejects(
            lambda: BINDING.mint_receipt(forged),
            "receipt minting under a forged credential", "credential")
        run, family_artifacts, family_persisted = CAMPAIGN.load_evidence(
            RELEASE_ROOT, fresh_validate_members=False)
        assert BINDING._validate_committed_a1_release(
            run, family_artifacts, family_persisted) == family_persisted
        projection = BINDING._passive_projection_document(receipt)
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)
    return projection, forged


def _fresh_c7_observation_controls(receipt):
    """Exercise the one-shot permit without running the long C7 campaign."""
    _membership, independent_c7 = BINDING._category_validator_modules()
    closure_manifest = {
        "schema": "a1-binding-observation-test-closure@v1",
        "manifest_id": "a1-binding-observation-test-closure",
        "body": {"fixture": "exact-same-closure-transaction"},
    }
    closure_raw = CI.canonical_bytes(closure_manifest)

    def resolved_fixture():
        return CLOSURE.ResolvedArtifactClosure(
            closure_raw, closure_manifest["manifest_id"], {}, {}, ())

    resolved = resolved_fixture()
    equal_bytes_new_closure = resolved_fixture()
    independent_manifest = {
        "schema": "a1-binding-observation-test-manifest@v1",
        "body": {"levels": ["F", "R"]},
    }
    original_manifest_raw = CI.canonical_bytes(independent_manifest)
    replay_calls = []
    derive_calls = []
    mutation = {"validator": None, "derive": None}
    original_validate = independent_c7.validate_resolved_manifest
    original_derive = BINDING._derive_receipt_after_exact_joins

    def counted_validate(manifest, supplied_resolved):
        assert manifest is not independent_manifest
        if mutation["validator"] == "caller_aba":
            independent_manifest["body"]["levels"] = ["F"]
            assert CI.canonical_bytes(manifest) == original_manifest_raw
            independent_manifest["body"]["levels"] = ["F", "R"]
        elif mutation["validator"] == "private_nonrestoring":
            manifest["body"]["levels"] = ["F"]
        replay_calls.append((
            CI.canonical_bytes(manifest), supplied_resolved))
        return manifest

    def fixed_receipt(_source, manifest, _resolved):
        assert manifest is not independent_manifest
        if mutation["derive"] == "caller_aba":
            independent_manifest["body"]["levels"] = ["F"]
            assert CI.canonical_bytes(manifest) == original_manifest_raw
            independent_manifest["body"]["levels"] = ["F", "R"]
        elif mutation["derive"] == "private_nonrestoring":
            manifest["body"]["levels"] = ["F"]
        derive_calls.append(CI.canonical_bytes(manifest))
        return receipt

    independent_c7.validate_resolved_manifest = counted_validate
    BINDING._derive_receipt_after_exact_joins = fixed_receipt
    try:
        rejects(
            lambda: BINDING.observe_fresh_independent_c7_for_a1(
                independent_manifest, object()),
            "a fresh-C7 observation without a resolved closure",
            "resolved independent-C7 closure")
        assert replay_calls == []

        mutation["validator"] = "caller_aba"
        observation = BINDING.observe_fresh_independent_c7_for_a1(
            independent_manifest, resolved)
        mutation["validator"] = None
        assert len(replay_calls) == 1
        assert replay_calls[-1][0] == original_manifest_raw
        assert CI.canonical_bytes(independent_manifest) == original_manifest_raw
        assert observation.scientific_authority is False
        assert observation.released_authority is False
        assert observation.product_authority is False
        rejects(
            lambda: BINDING._FreshIndependentC7Observation(),
            "a caller-constructed fresh-C7 observation", "fixed A1 replay")
        rejects(lambda: copy.copy(observation), "a copied C7 observation")
        rejects(
            lambda: copy.deepcopy(observation),
            "a deep-copied C7 observation")
        rejects(
            lambda: pickle.dumps(observation),
            "a serialized C7 observation", "process-local")
        rejects(
            lambda: CI.canonical_bytes(observation),
            "a JSON-serialized C7 observation")
        rejects(
            lambda: object.__setattr__(observation, "_forged", True),
            "state injection into a C7 observation")

        mutation["derive"] = "caller_aba"
        optimized_capability = BINDING.issue_after_fresh_replay(
            resolved, independent_manifest, resolved,
            fresh_c7_observation=observation)
        mutation["derive"] = None
        assert derive_calls[-1] == original_manifest_raw
        assert CI.canonical_bytes(independent_manifest) == original_manifest_raw
        optimized = BINDING.mint_receipt(optimized_capability)
        assert len(replay_calls) == 1
        rejects(
            lambda: BINDING.issue_after_fresh_replay(
                resolved, independent_manifest, resolved,
                fresh_c7_observation=observation),
            "a second use of one fresh-C7 observation", "live unused")
        assert len(replay_calls) == 1

        mutation["validator"] = "private_nonrestoring"
        rejects(
            lambda: BINDING.observe_fresh_independent_c7_for_a1(
                independent_manifest, resolved),
            "non-restoring mutation of the private validator snapshot",
            "private independent-C7 manifest snapshot changed")
        mutation["validator"] = None
        assert CI.canonical_bytes(independent_manifest) == original_manifest_raw

        derive_mutation = BINDING.observe_fresh_independent_c7_for_a1(
            independent_manifest, resolved)
        mutation["derive"] = "private_nonrestoring"
        rejects(
            lambda: BINDING.issue_after_fresh_replay(
                resolved, independent_manifest, resolved,
                fresh_c7_observation=derive_mutation),
            "non-restoring mutation of the private derive snapshot",
            "private independent-C7 manifest snapshot changed")
        mutation["derive"] = None
        # The failed derive did not consume the still exact observation.
        BINDING.issue_after_fresh_replay(
            resolved, independent_manifest, resolved,
            fresh_c7_observation=derive_mutation)

        before_cross_closure = len(replay_calls)
        cross_closure = BINDING.observe_fresh_independent_c7_for_a1(
            independent_manifest, resolved)
        assert len(replay_calls) == before_cross_closure + 1
        rejects(
            lambda: BINDING.issue_after_fresh_replay(
                equal_bytes_new_closure, independent_manifest,
                equal_bytes_new_closure,
                fresh_c7_observation=cross_closure),
            "a byte-equal but new closure transaction", "another closure")
        assert len(replay_calls) == before_cross_closure + 1
        # A mismatch does not silently replay or consume the valid permit.
        BINDING.issue_after_fresh_replay(
            resolved, independent_manifest, resolved,
            fresh_c7_observation=cross_closure)
        assert len(replay_calls) == before_cross_closure + 1

        before_cross_manifest = len(replay_calls)
        cross_manifest = BINDING.observe_fresh_independent_c7_for_a1(
            independent_manifest, resolved)
        changed_manifest = copy.deepcopy(independent_manifest)
        changed_manifest["body"]["levels"] = ["F"]
        rejects(
            lambda: BINDING.issue_after_fresh_replay(
                resolved, changed_manifest, resolved,
                fresh_c7_observation=cross_manifest),
            "a fresh-C7 observation under changed manifest bytes",
            "exact closure bytes changed")
        assert len(replay_calls) == before_cross_manifest + 1
        BINDING.issue_after_fresh_replay(
            resolved, independent_manifest, resolved,
            fresh_c7_observation=cross_manifest)

        forged = object.__new__(
            BINDING._FreshIndependentC7Observation)
        before_forgery = len(replay_calls)
        rejects(
            lambda: BINDING.issue_after_fresh_replay(
                resolved, independent_manifest, resolved,
                fresh_c7_observation=forged),
            "an object.__new__ forged C7 observation", "live unused")
        assert len(replay_calls) == before_forgery

        cross_process = BINDING.observe_fresh_independent_c7_for_a1(
            independent_manifest, resolved)
        real_getpid = BINDING.os.getpid
        parent_pid = real_getpid()
        try:
            BINDING.os.getpid = lambda: parent_pid + 1
            rejects(
                lambda: BINDING.issue_after_fresh_replay(
                    resolved, independent_manifest, resolved,
                    fresh_c7_observation=cross_process),
                "a cross-process fresh-C7 observation", "another process")
        finally:
            BINDING.os.getpid = real_getpid
        BINDING.issue_after_fresh_replay(
            resolved, independent_manifest, resolved,
            fresh_c7_observation=cross_process)

        raced = BINDING.observe_fresh_independent_c7_for_a1(
            independent_manifest, resolved)
        barrier = threading.Barrier(3)
        successes = []
        failures = []

        def consume_once():
            barrier.wait()
            try:
                successes.append(BINDING.issue_after_fresh_replay(
                    resolved, independent_manifest, resolved,
                    fresh_c7_observation=raced))
            except BINDING.A1ConstructionBindingRejected as exc:
                failures.append(exc)

        workers = [threading.Thread(target=consume_once) for _ in range(2)]
        for worker in workers:
            worker.start()
        barrier.wait()
        for worker in workers:
            worker.join()
        assert len(successes) == 1
        assert len(failures) == 1
        assert isinstance(failures[0], BINDING.A1ConstructionBindingRejected)
        assert "live unused" in str(failures[0])

        mutation["validator"] = "private_nonrestoring"
        rejects(
            lambda: BINDING.issue_after_fresh_replay(
                resolved, independent_manifest, resolved),
            "non-restoring mutation of a fallback validator snapshot",
            "private independent-C7 manifest snapshot changed")
        mutation["validator"] = None
        assert CI.canonical_bytes(independent_manifest) == original_manifest_raw

        before_fallback = len(replay_calls)
        mutation["validator"] = "caller_aba"
        fallback_capability = BINDING.issue_after_fresh_replay(
            resolved, independent_manifest, resolved)
        mutation["validator"] = None
        fallback = BINDING.mint_receipt(fallback_capability)
        assert len(replay_calls) == before_fallback + 1
        assert replay_calls[-1][0] == original_manifest_raw
        assert CI.canonical_bytes(independent_manifest) == original_manifest_raw
        assert CI.canonical_bytes(optimized) == CI.canonical_bytes(fallback)
    finally:
        mutation["validator"] = None
        mutation["derive"] = None
        independent_manifest["body"]["levels"] = ["F", "R"]
        independent_c7.validate_resolved_manifest = original_validate
        BINDING._derive_receipt_after_exact_joins = original_derive


def main():
    released = CAMPAIGN.load_evidence(
        RELEASE_ROOT, fresh_validate_members=False)
    fixtures = {
        level: _fixture(level, released=released)
        for level in A1_RELEASE_LEVELS
    }
    projections = {
        level: _assert_structural_positive(level, fixtures[level])
        for level in A1_RELEASE_LEVELS
    }
    assert len({
        fixtures[level][0]["body"]["construction_presentation"]["id"]
        for level in A1_RELEASE_LEVELS
    }) == len(A1_RELEASE_LEVELS)
    assert len({
        projections[level]["result_endpoints"][0]["identity"]["id"]
        for level in A1_RELEASE_LEVELS
    }) == len(A1_RELEASE_LEVELS)
    _cross_level_structural_controls(fixtures)

    # Keep the process-local credential, mutation, and authority suite on its
    # original level-1 representative.  Only the passive structural claim above
    # is asserted for all four members; the live C7 qualification remains the
    # separate long integrated test.
    receipt, artifact, persisted = fixtures[1]
    with open(BINDING.__file__, encoding="utf-8") as handle:
        binding_source = handle.read()
    assert (
        "scientific-ref: "
        "Bonderson_SU2k_q6j_FR@caltech_thesis_2007" in binding_source)
    assert "mints no theorem or category-validity claim" in binding_source
    projection, forged = _poisoned_operational_controls(receipt)
    _fresh_c7_observation_controls(receipt)
    assert projection["edge_profile"] == (
        "internal_category_construction@v1")
    assert len(projection["key_endpoints"]) == 1
    assert len(projection["result_endpoints"]) == 1
    assert projection["result_endpoints"][0]["role"] == "category_output"
    assert projection["result_endpoints"][0]["identity"]["id"] == (
        receipt["body"]["category_output"]["id"])
    assert projection["assertion_payload"] == {}
    assert receipt["body"]["fusion_parent_support"]["id"] not in (
        CI.canonical_json(projection["result_endpoints"]))
    assert all(
        receipt["body"][field] is False
        for field in BINDING._FALSE_AUTHORITY_FIELDS)
    assert all(
        projection[field] is False
        for field in BINDING._FALSE_AUTHORITY_FIELDS)

    rejects(
        lambda: BINDING.validate_operational_receipt(
            receipt, credential_capability=None),
        "a receipt without the live result credential", "credential")
    rejects(
        lambda: BINDING.project_internal_category_construction(
            receipt, credential_capability=receipt),
        "a serialized receipt used as its own credential", "credential")
    rejects(
        lambda: BINDING.ValidatedA1ConstructionBindingCredential(),
        "a caller-constructed capability", "fresh replay")
    assert not hasattr(BINDING, "_ISSUER_TOKEN")
    rejects(
        lambda: object.__setattr__(
            forged, "_expected_raw", CI.canonical_bytes(receipt)),
        "object.__setattr__ state injection into a forged capability")
    rejects(lambda: copy.copy(forged), "a copied forged capability")
    rejects(lambda: copy.deepcopy(forged), "a deep-copied forged capability")
    rejects(lambda: pickle.dumps(forged), "a serialized forged capability")
    assert forged.scientific_authority is False
    assert forged.released_authority is False
    assert forged.product_authority is False
    assert BINDING._require_issuing_process(os.getpid()) == os.getpid()
    rejects(
        lambda: BINDING._require_issuing_process(os.getpid() + 1),
        "a process-local capability inherited across fork", "another process")

    bad_member_payload = copy.deepcopy(
        artifact["family_member_identity"]["payload"])
    bad_member_payload["coverage_ordinal"] += 1
    bad_member = CI.mint_identity(
        artifact["family_member_identity"]["domain"], "FPM",
        bad_member_payload)
    rejects(
        lambda: BINDING.construction_presentation_identity(
            artifact["family_manifest_identity"], bad_member),
        "an A1-looking member outside its exact manifest ordinal",
        "family-member")

    python_equal_left = {"coordinate": 1}
    python_equal_right = {"coordinate": True}
    assert python_equal_left == python_equal_right
    assert CI.canonical_bytes(python_equal_left) != CI.canonical_bytes(
        python_equal_right)
    rejects(
        lambda: BINDING._require_exact_presentation_bytes(
            python_equal_left, python_equal_right,
            "CR-1/A1 presentation join"),
        "Python-equal but exact-byte-different presentation values",
        "exact bytes")

    MEMBERSHIP, INDEPENDENT_C7 = BINDING._category_validator_modules()
    current_membership, current_independent = (
        BINDING._current_category_runtime_documents())
    assert BINDING._validate_fixed_category_runtime_documents(
        current_membership, current_independent,
        registry_id=INDEPENDENT_C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID) == (
            current_membership, current_independent)
    rejects(
        lambda: BINDING._validate_fixed_category_runtime_documents(
            current_membership, current_independent,
            registry_id="closed-artifact-profile-registry-sha256-" +
                "0" * 64),
        "an unsupported independent-C7 Runtime mode", "unsupported")

    alternate_membership = copy.deepcopy(current_membership)
    alternate_membership["body"]["effective_component_registry"] = (
        _reference(
            "alternate-membership-effective-registry",
            "json-document-source@v1"))
    alternate_membership["runtime_id"] = MEMBERSHIP._content_id(
        MEMBERSHIP._RUNTIME_PREFIX, MEMBERSHIP._RUNTIME_TAG,
        alternate_membership["body"])
    MEMBERSHIP.validate_runtime(alternate_membership)
    rejects(
        lambda: BINDING._validate_fixed_category_runtime_documents(
            alternate_membership, current_independent,
            registry_id=(
                INDEPENDENT_C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID)),
        "a well-formed substitute for the flat-current membership Runtime",
        "flat-current")

    alternate_independent = copy.deepcopy(current_independent)
    alternate_independent["body"]["effective_component_registry"] = (
        _reference(
            "alternate-independent-effective-registry",
            "json-document-source@v1"))
    alternate_independent["runtime_id"] = INDEPENDENT_C7._content_id(
        INDEPENDENT_C7._RUNTIME_PREFIX, INDEPENDENT_C7._RUNTIME_TAG,
        alternate_independent["body"])
    INDEPENDENT_C7.validate_runtime(alternate_independent)
    rejects(
        lambda: BINDING._validate_fixed_category_runtime_documents(
            current_membership, alternate_independent,
            registry_id=(
                INDEPENDENT_C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID)),
        "a well-formed substitute for the current independent-C7 Runtime",
        "flat-current")

    alternate_component_runtime = copy.deepcopy(current_independent)
    current_binding = alternate_component_runtime["body"][
        "profile_component_binding"]
    alternate_component_payload = copy.deepcopy(current_binding["payload"])
    alternate_component_payload["implementation_id"] = (
        "a1-binding-test-alternate-component")
    alternate_component_runtime["body"]["profile_component_binding"] = (
        CI.mint_identity(
            current_binding["domain"], current_binding["namespace"],
            alternate_component_payload))
    alternate_component_runtime["runtime_id"] = INDEPENDENT_C7._content_id(
        INDEPENDENT_C7._RUNTIME_PREFIX, INDEPENDENT_C7._RUNTIME_TAG,
        alternate_component_runtime["body"])
    INDEPENDENT_C7.validate_runtime(alternate_component_runtime)
    rejects(
        lambda: BINDING._validate_fixed_category_runtime_documents(
            current_membership, alternate_component_runtime,
            registry_id=(
                INDEPENDENT_C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID)),
        "a well-formed substitute for the current C7 component",
        "flat-current")

    family_run, family_artifacts, family_persisted = released
    changed_family = copy.deepcopy(family_persisted)
    changed_family["family_replay"]["checks"][
        "category_rank_census_claimed"] = True
    rejects(
        lambda: BINDING._validate_committed_a1_release(
            family_run, family_artifacts, changed_family),
        "a self-consistent-looking substitute for the immutable A1 release",
        "immutable binding")

    fusion = receipt["body"]["fusion_parent_support"]["canonical_identity"]
    braided = receipt["body"]["category_output"]["canonical_identity"]
    wrong_f = _changed_identity(
        fusion, "canonical_f_orbit_signature",
        CI.canonical_json({"fixture": "wrong-f"}))
    changed = _remint(
        receipt,
        lambda body: body.__setitem__(
            "fusion_parent_support",
            K2.canonical_identity_reference(wrong_f)))
    rejects(
        lambda: BINDING.validate_receipt(changed),
        "an R category paired with the wrong F parent", "R-to-F")

    wrong_r = _changed_identity(
        braided, "canonical_joint_fr_orbit_signature",
        CI.canonical_json({"fixture": "same-F-wrong-R"}))
    changed = _remint(
        receipt,
        lambda body: body.__setitem__(
            "category_output", K2.canonical_identity_reference(wrong_r)))
    assert BINDING.validate_receipt(changed) == changed
    rejects(
        lambda: BINDING._require_credential_receipt_bytes(changed, receipt),
        "another R orbit over the same exact F parent", "credential")

    for field, label in (
            ("source_proposal_origin", "ownership substitution"),
            ("source_materialization", "materialization substitution"),
            ("family_release_replay", "family substitution"),
            ("independent_closure_manifest",
             "independent closure substitution"),
            ("membership_runtime", "runtime substitution")):
        original = receipt["body"]["evidence"][field]
        substituted = _reference(
            "substituted-" + field,
            original["artifact_schema"])
        changed = _remint(
            receipt,
            lambda body, field=field, substituted=substituted:
                body["evidence"].__setitem__(field, substituted))
        assert BINDING.validate_receipt(changed) == changed
        rejects(
            lambda changed=changed: BINDING._require_credential_receipt_bytes(
                changed, receipt),
            label, "credential")

    component = receipt["body"]["evidence"][
        "independent_c7_component_binding"]["canonical_identity"]
    component_payload = copy.deepcopy(component["payload"])
    component_payload["fixture_substitution"] = True
    wrong_component = CI.mint_identity(
        component["domain"], component["namespace"], component_payload)
    changed = _remint(
        receipt,
        lambda body: body["evidence"].__setitem__(
            "independent_c7_component_binding",
            K2.canonical_identity_reference(wrong_component)))
    assert BINDING.validate_receipt(changed) == changed
    rejects(
        lambda: BINDING._require_credential_receipt_bytes(changed, receipt),
        "a component substitution", "credential")

    family = persisted["family_replay"]["members"][1]
    alternate_member = fixtures[2][1]
    assert alternate_member["family_member_identity"]["id"] == (
        family["family_member_identity_id"])
    changed = copy.deepcopy(receipt)
    changed["body"]["evidence"]["family_member_identity"] = (
        K2.canonical_identity_reference(
            alternate_member["family_member_identity"]))
    changed["receipt_id"] = BINDING._content_id(changed["body"])
    rejects(
        lambda: BINDING.validate_receipt(changed),
        "a family member substituted without its exact construction key",
        "construction presentation")

    changed = _remint(
        receipt,
        lambda body: body.__setitem__("product_authority", True))
    rejects(
        lambda: BINDING.validate_receipt(changed),
        "self-granted product authority")

    collision_reference = _reference(
        "collision", "a1-binding-test-opaque@v1")
    collision_raw = CI.canonical_bytes({
        "schema": "a1-construction-binding-test-evidence@v1",
        "name": "collision"})
    rejects(
        lambda: BINDING._index_exact_evidence_assignments((
            (collision_reference, collision_raw),
            (collision_reference, collision_raw + b" "),
        )),
        "equal artifact address with unequal exact bytes", "collision")

    assert "credential_capability" in inspect.signature(
        BINDING.validate_operational_receipt).parameters
    assert "credential_capability" in inspect.signature(
        BINDING.project_internal_category_construction).parameters
    issue_parameters = inspect.signature(
        BINDING.issue_after_fresh_replay).parameters
    assert issue_parameters["fresh_c7_observation"].kind is (
        inspect.Parameter.KEYWORD_ONLY)
    assert set(inspect.signature(
        BINDING.observe_fresh_independent_c7_for_a1).parameters) == {
            "independent_manifest", "independent_resolved"}
    assert all(
        forbidden not in inspect.signature(
            BINDING.validate_operational_receipt).parameters
        for forbidden in (
            "validator", "validators", "callback", "callbacks",
            "endpoint_validator", "witness_validator"))

    print(
        "solver_verifier_cr1_a1_construction_binding_test: PASS "
        "(released A1 levels 1-4 have distinct candidate-only exact family/"
        "SP2 receipts and passive MC-5 projections; cross-level joins fail; "
        "the level-1 credential suite retains one R output with exact F parent "
        "support; missing credential, "
        "wrong F/R, ownership/materialization/family/runtime/component, "
        "equal-address unequal-bytes, authority, and all algebra-poison "
        "controls passed; process-local credentials are nonpersistent and no "
        "MC-5 rule was released)")


if __name__ == "__main__":
    main()
