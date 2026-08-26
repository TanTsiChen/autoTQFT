#!/usr/bin/env python3
"""Focused checks for the factorized-siblings/A1 profile successor."""

from dataclasses import replace
import copy
import tempfile

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_causal_symmetry_a1_evidence_profile_test as A1_FIXTURE
import solver_verifier_lane_neutral_factorized_siblings_a1_admission_profile_registry \
    as PROFILE
import solver_verifier_lane_neutral_multi_route_evidence_profile as EVIDENCE
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_normal_return_batch_archive_candidate_test as \
    ARCHIVE_FIXTURE
import theory_factorized_braided_verified_category_adapter as FACTORIZED
import theory_factorized_braided_verified_category_adapter_test as FIXTURE


def rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError):
        return
    raise AssertionError("factorized-siblings/A1 registry accepted " + label)


def reference(schema, label):
    return CONTRACT.artifact_reference(
        "test-artifact-" + label, schema, b"{}")


def sibling_member():
    result = FACTORIZED._compile_reopened(*FIXTURE._fixture())
    member = copy.deepcopy(result["verified_category_member"])
    route = EVIDENCE._ROUTES["category_factorized_sibling_v1"]
    for field in EVIDENCE._SOURCE_FIELDS:
        member["body"][field]["artifact_schema"] = route["schemas"][field]
    member["body"]["source_member_key"] = "factorized-braided-sibling/test"
    member["member_id"] = COMMON._content_id(member["body"])
    COMMON.validate_member(member)
    return member


def indexed_root(schema, prefix, id_field):
    body = {
        "artifact_index": [],
        **{field: False for field in PROFILE._FALSE_AUTHORITIES},
    }
    return {
        "schema": schema,
        id_field: prefix + PROFILE._sha256(CI.canonical_bytes(body)),
        "body": body,
    }


def source_document():
    origin = reference(PROFILE.PROPOSAL.ORIGIN_SCHEMA, "origin")

    def row(ordinal, *, parent=False, selected=False):
        value = {
            "verification_ordinal": ordinal,
            "proposal": reference(
                "complete-exact-nf-presentation@v1" if parent else
                "complete-exact-nfr-presentation@v1",
                "proposal-%d" % ordinal),
            "receipt": reference(CONTRACT.RECEIPT_SCHEMA,
                                 "receipt-%d" % ordinal),
            "selection_qualification": reference(
                PROFILE.ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA,
                "selection-%d" % ordinal),
            "origin_support": [origin],
        }
        if not parent:
            value.update({
                "sibling_ordinal": ordinal,
                "child_verification_ordinal": ordinal,
                "selected_by_predecessor": selected,
            })
        return value

    body = {
        "source_parent_result": reference(
            PROFILE.FACTORIZED_SOURCE.IDENTITY.BRAIDED.SCHEMA,
            "parent-result"),
        "source_selected_identity": reference(
            PROFILE.FACTORIZED_SOURCE.IDENTITY.SCHEMA,
            "selected-identity"),
        "fusion_attempt_id": "fusion-attempt",
        "fusion_terminal_manifest_id": "fusion-terminal",
        "braiding_attempt_id": "braided-attempt",
        "braiding_terminal_manifest_id": "braided-terminal",
        "parent": row(1, parent=True),
        "archived_fusion_count": 2,
        "proved_fusion_count": 2,
        "archived_child_count": 2,
        "proved_sibling_count": 2,
        "nonproved_child_count": 0,
        "siblings": [row(1, selected=True), row(2)],
        "producer_rerun": False,
        "source_result_deep_reopened": True,
        "completed_attempts_deep_reopened": True,
        "all_archived_children_accounted": True,
        "predecessor_selection_retained_not_privileged": True,
        **{field: False for field in PROFILE.SIBLING._FALSE_AUTHORITIES},
    }
    return {
        "schema": PROFILE.SIBLING.SOURCE_SCHEMA,
        "source_id": PROFILE.SIBLING._SOURCE_PREFIX +
            PROFILE._sha256(CI.canonical_bytes(body)),
        "body": body,
    }


def identity_document(source_id, source_rows):
    rows = [{
        "sibling_ordinal": row["sibling_ordinal"],
        "proposal": row["proposal"],
        "identity_result": reference(
            PROFILE.SURVIVOR.RESULT_SCHEMA,
            "identity-%d" % row["sibling_ordinal"]),
    } for row in source_rows]
    body = {
        "source_id": source_id,
        "identity_batch": reference(
            PROFILE.SURVIVOR.BATCH_RESULT_SCHEMA, "identity-batch"),
        "sibling_count": 2,
        "rows": rows,
        "fresh_verifier_process_count": 1,
        "c4_reexecution_count": 2,
        "c5_reexecution_count": 2,
        "sp2_batch_process_count": 1,
        "producer_rerun": False,
        "all_receipts_byte_identical": True,
        "all_occurrences_evaluated": True,
        "atomic_sp2_batch": True,
        **{field: False for field in PROFILE.SIBLING._FALSE_AUTHORITIES},
    }
    return {
        "schema": PROFILE.SIBLING.IDENTITY_SET_SCHEMA,
        "identity_set_id": PROFILE.SIBLING._IDENTITY_PREFIX +
            PROFILE._sha256(CI.canonical_bytes(body)),
        "body": body,
    }


def category_selection():
    bridge = ARCHIVE_FIXTURE.build_bridge()
    with tempfile.TemporaryDirectory() as temporary:
        session = PROFILE.ATTEMPT.BATCH_ARCHIVE.open_normal_return_batch_archive_session()
        archived = session.archive_bridge(bridge, temporary + "/archive")
        reloaded = session.load(temporary + "/archive", archived.manifest_id)
        return reloaded.qualify(reloaded.proposal_ids[0])


def main():
    base, registry = PROFILE._compiled_registry_pair()
    assert registry is PROFILE._compile_unchecked()
    assert registry is (
        PROFILE.
        compile_lane_neutral_factorized_siblings_a1_admission_profile_registry_candidate())
    assert len(base._profiles) == PROFILE.BASE_PROFILE_COUNT == 149
    assert len(registry._profiles) == PROFILE.COMBINED_PROFILE_COUNT == 157
    assert set(PROFILE._NEW_SCHEMAS).issubset(registry._profiles)

    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    changed = {
        schema for schema, row in base_rows.items()
        if rows.get(schema) != row}
    assert changed == {
        COMMON.SCHEMA, PROFILE.ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA,
        CONTRACT.RECEIPT_SCHEMA}
    assert all(
        target in rows
        for profile in registry._profiles.values()
        for _role, targets in profile.dependency_rules
        for target in targets)

    member = sibling_member()
    common = registry._profiles[COMMON.SCHEMA]
    assert EVIDENCE.route_name(member) == "category_factorized_sibling_v1"
    assert common.validator(CI.canonical_bytes(member)) == member
    assert len(common.dependency_extractor(member)) == 21

    selection_schema = PROFILE.ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA
    selection_profile = registry._profiles[selection_schema]
    category = category_selection()
    category_raw = CI.canonical_bytes(category)
    assert selection_profile.validator(category_raw) == category
    assert selection_profile.dependency_extractor(category) == ()
    a1_document, a1_raw = next(
        (document, raw)
        for schema, document, raw in A1_FIXTURE._attempt_artifacts()
        if schema == selection_schema)
    assert selection_profile.validator(a1_raw) == a1_document
    assert selection_profile.dependency_extractor(a1_document) == (
        base._profiles[selection_schema].dependency_extractor(a1_document))

    for schema, prefix, id_field in (
            (PROFILE.MEMBER.MEMBER_SET_SCHEMA,
             PROFILE.MEMBER._MEMBER_SET_PREFIX, "member_set_id"),
            (PROFILE.MEMBER.C6_ASSURANCE_SCHEMA,
             PROFILE.MEMBER._C6_ASSURANCE_PREFIX, "assurance_id"),
            (PROFILE.MEMBER.C7_ASSURANCE_SCHEMA,
             PROFILE.MEMBER._C7_ASSURANCE_PREFIX, "assurance_id")):
        document = indexed_root(schema, prefix, id_field)
        profile = registry._profiles[schema]
        assert profile.validator(CI.canonical_bytes(document)) == document
        assert profile.dependency_extractor(document) == ()
        changed_document = copy.deepcopy(document)
        changed_document["body"]["scientific_authority"] = True
        changed_document[id_field] = prefix + PROFILE._sha256(
            CI.canonical_bytes(changed_document["body"]))
        rejects(
            lambda d=changed_document, p=profile:
                p.validator(CI.canonical_bytes(d)),
            "an authority-bearing indexed root")

    source = source_document()
    source_profile = registry._profiles[PROFILE.SIBLING.SOURCE_SCHEMA]
    assert source_profile.validator(CI.canonical_bytes(source)) == source
    source_occurrences = source_profile.dependency_extractor(source)
    assert len(source_occurrences) == 14
    identities = identity_document(
        source["source_id"], source["body"]["siblings"])
    identity_profile = registry._profiles[PROFILE.SIBLING.IDENTITY_SET_SCHEMA]
    assert identity_profile.validator(CI.canonical_bytes(identities)) == (
        identities)
    assert len(identity_profile.dependency_extractor(identities)) == 5

    changed_profiles = dict(registry._profiles)
    changed_profiles[COMMON.SCHEMA] = replace(
        changed_profiles[COMMON.SCHEMA],
        identity_validation_profile="forged-sibling-member@v1")
    forged = CLOSURE.compile_candidate_profile_registry(tuple(
        changed_profiles[schema] for schema in sorted(changed_profiles)))
    assert forged.document["registry_id"] != registry.document["registry_id"]

    print(
        "solver_verifier_lane_neutral_factorized_siblings_a1_admission_"
        "profile_registry_test=PASS base=149 new=8 changed_base=3 "
        "combined=157 routes=3 sibling_dependencies=21 authority=false "
        "registry_id=" + registry.document["registry_id"])


if __name__ == "__main__":
    main()
