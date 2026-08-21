#!/usr/bin/env python3
"""Focused A1 C7-to-lane-neutral category-handoff controls."""

import copy
import json
import os

import canonical_identity as CI
import db_schema as DBS
import solver_verifier_causal_symmetry_a1_c6_assurance as C6
import solver_verifier_causal_symmetry_a1_construction_membership as CONSTRUCTION
import solver_verifier_causal_symmetry_a1_independent_c7 as C7
import solver_verifier_causal_symmetry_a1_primary_qualification as PRIMARY
import solver_verifier_causal_symmetry_a1_verified_category_adapter as ADAPTER
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_lane_neutral_verified_category_test as COMMON_TEST


def _rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("A1 verified-category adapter accepted " + label)


def _reference(name, schema, raw=None, *, media_type="application/json"):
    if raw is None:
        raw = CI.canonical_bytes({"fixture": name})
    return CONTRACT.artifact_reference(
        name, schema, raw, media_type=media_type), raw


def _put(store, reference, raw):
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise AssertionError("focused source fixture address collision")
    store[reference["artifact_id"]] = raw


def _document_reference(document, id_field, schema):
    return CONTRACT.artifact_reference(
        document[id_field], schema, CI.canonical_bytes(document))


def _construction(level, physical_r, origins, store):
    refs = {}
    for name, schema in (
            ("package", CONSTRUCTION.PACKAGE.SCHEMA),
            ("manifest", "canonical-identity@v1"),
            ("family-member", "canonical-identity@v1"),
            ("construction-replay", "canonical-identity@v1"),
            ("construction-artifact", CONSTRUCTION.A1.ARTIFACT_SCHEMA),
            ("implementation", CONSTRUCTION.IMPLEMENTATION_SCHEMA),
            ("runtime", CONSTRUCTION.RUNTIME.SCHEMA),
            ("fresh-replay", CONSTRUCTION.A1.INDEPENDENT_SCHEMA)):
        reference, raw = _reference(
            "focused-a1-%s-level-%d" % (name, level), schema)
        refs[name] = reference
        _put(store, reference, raw)
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": CONSTRUCTION.MEMBERSHIP_AUTHORITY,
        "source_package": refs["package"],
        "source_lane": "symmetry_coordinates",
        "level": level,
        "construction_ruleset": CONSTRUCTION.A1.RULESET,
        "data_profile": CONSTRUCTION.A1.DATA_PROFILE,
        "category_output_profile":
            CONSTRUCTION.ADAPTER.BRAIDED_PRESENTATION_PROFILE,
        "family_manifest_identity": refs["manifest"],
        "family_member_identity": refs["family-member"],
        "construction_replay_identity": refs["construction-replay"],
        "construction_artifact": refs["construction-artifact"],
        "physical_presentation": physical_r,
        "proposal_origins": copy.deepcopy(origins),
        "implementation": refs["implementation"],
        "runtime_contract": refs["runtime"],
        "fresh_construction_replay": refs["fresh-replay"],
        **{field: True for field in CONSTRUCTION._TRUE_FIELDS},
        **{field: False for field in CONSTRUCTION._FALSE_FIELDS},
    }
    document = {
        "schema": CONSTRUCTION.MEMBERSHIP_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "membership_id": CONSTRUCTION._content_id(
            CONSTRUCTION.MEMBERSHIP_PREFIX,
            CONSTRUCTION.MEMBERSHIP_TAG, body),
        "body": body,
    }
    CONSTRUCTION.validate_membership(document)
    reference = CONSTRUCTION.membership_reference(document)
    _put(store, reference, CI.canonical_bytes(document))
    return document, reference, refs["package"]


def _qualification(
        level, based_ring_ref, physical_f, physical_r, logical_refs,
        construction_ref, package_ref, primary_f_ref, primary_r_ref,
        f_identity, r_identity, store):
    refs = {}
    for name, schema in (
            ("transport", PRIMARY.TRANSPORT_SCHEMA),
            ("sp2-integration", PRIMARY.PRIMARY_SP2_SCHEMA),
            ("implementation", PRIMARY.IMPLEMENTATION_SCHEMA),
            ("runtime", PRIMARY.RUNTIME.SCHEMA)):
        reference, raw = _reference(
            "focused-a1-primary-%s-level-%d" % (name, level), schema)
        refs[name] = reference
        _put(store, reference, raw)
    f_identity_ref = CONTRACT.artifact_reference(
        f_identity["id"], "canonical-identity@v1",
        CI.canonical_bytes(f_identity))
    r_identity_ref = CONTRACT.artifact_reference(
        r_identity["id"], "canonical-identity@v1",
        CI.canonical_bytes(r_identity))
    _put(store, f_identity_ref, CI.canonical_bytes(f_identity))
    _put(store, r_identity_ref, CI.canonical_bytes(r_identity))
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": PRIMARY.QUALIFICATION_AUTHORITY,
        "source_package": package_ref,
        "source_construction_membership": construction_ref,
        "source_lane": "symmetry_coordinates",
        "level": level,
        "rank": level + 1,
        "based_ring_identity": based_ring_ref,
        "physical_presentation": physical_r,
        "fusion_projection": physical_f,
        "logical_transport": refs["transport"],
        "logical_n": logical_refs["N"],
        "logical_f": logical_refs["F"],
        "logical_r": logical_refs["R"],
        "primary_fusion_validity_receipt": primary_f_ref,
        "primary_braided_validity_receipt": primary_r_ref,
        "primary_sp2_integration": refs["sp2-integration"],
        "primary_f_sp2_identity": f_identity_ref,
        "primary_r_sp2_identity": r_identity_ref,
        "primary_qualification_implementation": refs["implementation"],
        "primary_qualification_runtime": refs["runtime"],
        "coordinate_counts": {"focused_exact_transport": True},
        **{field: True for field in PRIMARY._MEMBER_TRUE_FIELDS},
        **{field: False for field in PRIMARY._FALSE_FIELDS},
    }
    document = {
        "schema": PRIMARY.QUALIFICATION_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "qualification_id": PRIMARY._content_id(
            PRIMARY.QUALIFICATION_PREFIX, PRIMARY.QUALIFICATION_TAG, body),
        "body": body,
    }
    PRIMARY.validate_qualification(document)
    reference = PRIMARY.qualification_reference(document)
    _put(store, reference, CI.canonical_bytes(document))
    return document, reference


def _c6_member(
        level, based_ring_ref, physical_f, physical_r, logical_refs,
        qualification_ref, f_receipts, r_receipts, store):
    independent_q, independent_q_raw = _reference(
        "focused-a1-independent-q-level-%d" % level,
        C6.INDEPENDENT.MEMBER_SCHEMA)
    primary_impl, primary_impl_raw = _reference(
        "focused-a1-primary-impl-level-%d" % level,
        C6.PRIMARY.LOCAL.IMPLEMENTATION_SCHEMA)
    independent_impl, independent_impl_raw = _reference(
        "focused-a1-independent-impl-level-%d" % level,
        C6.RUNNER.IMPLEMENTATION_SCHEMA)
    primary_runtime, primary_runtime_raw = _reference(
        "focused-a1-primary-runtime-level-%d" % level,
        C6.PRIMARY.RUNTIME.SCHEMA)
    independent_runtime, independent_runtime_raw = _reference(
        "focused-a1-independent-runtime-level-%d" % level,
        C6.RUNNER.RUNTIME.SCHEMA)
    for reference, raw in (
            (independent_q, independent_q_raw),
            (primary_impl, primary_impl_raw),
            (independent_impl, independent_impl_raw),
            (primary_runtime, primary_runtime_raw),
            (independent_runtime, independent_runtime_raw)):
        _put(store, reference, raw)
    f_path = {
        "category_level": "F",
        "subject": physical_f,
        "primary_receipt": f_receipts[3],
        "independent_receipt": f_receipts[4],
        "primary_implementation": primary_impl,
        "independent_implementation": independent_impl,
        "primary_runtime": primary_runtime,
        "independent_runtime": independent_runtime,
        "assurance_receipt": f_receipts[5],
        "fusion_parent_assurance": None,
    }
    r_path = {
        "category_level": "R",
        "subject": physical_r,
        "primary_receipt": r_receipts[3],
        "independent_receipt": r_receipts[4],
        "primary_implementation": primary_impl,
        "independent_implementation": independent_impl,
        "primary_runtime": primary_runtime,
        "independent_runtime": independent_runtime,
        "assurance_receipt": r_receipts[5],
        "fusion_parent_assurance": f_receipts[5],
    }
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": C6.MEMBER_AUTHORITY,
        "source_lane": "symmetry_coordinates",
        "level": level,
        "rank": level + 1,
        "source_primary_qualification": qualification_ref,
        "source_independent_qualification": independent_q,
        "based_ring_identity": based_ring_ref,
        "physical_presentation": physical_r,
        "fusion_projection": physical_f,
        "logical_n": logical_refs["N"],
        "logical_f": logical_refs["F"],
        "logical_r": logical_refs["R"],
        "fusion_path": f_path,
        "braided_path": r_path,
        **{field: True for field in C6._MEMBER_TRUE_FIELDS},
        **{field: False for field in C6._FALSE_FIELDS},
    }
    document = C6._member_document(body)
    reference = _document_reference(
        document, "assurance_member_id", C6.MEMBER_SCHEMA)
    _put(store, reference, CI.canonical_bytes(document))
    return document, reference


def _c7_member(
        level, based_ring_ref, physical_f, physical_r, logical_refs,
        c6_ref, f_receipts, r_receipts, f_identity, r_identity, store):
    refs = {}
    for name, schema in (
            ("f-math", C7.C7.MATH_SCHEMA),
            ("r-math", C7.C7.MATH_SCHEMA),
            ("f-runtime", C7.C7_RUNTIME.SCHEMA),
            ("r-runtime", C7.C7_RUNTIME.SCHEMA)):
        reference, raw = _reference(
            "focused-a1-c7-%s-level-%d" % (name, level), schema)
        refs[name] = reference
        _put(store, reference, raw)
    crosspath = None
    if level == 1:
        crosspath, crosspath_raw = _reference(
            "focused-a1-level-one-crosspath",
            "symmetry-category-crosspath-replay@v1")
        _put(store, crosspath, crosspath_raw)
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": C7.MEMBER_AUTHORITY,
        "source_lane": "symmetry_coordinates",
        "level": level,
        "rank": level + 1,
        "source_c6_member": c6_ref,
        "based_ring_identity": based_ring_ref,
        "fusion_subject": physical_f,
        "braided_subject": physical_r,
        "logical_f": logical_refs["F"],
        "logical_r": logical_refs["R"],
        "primary_fusion_c6_receipt": f_receipts[3],
        "independent_fusion_c6_receipt": f_receipts[4],
        "fusion_c6_assurance_receipt": f_receipts[5],
        "primary_braided_c6_receipt": r_receipts[3],
        "independent_braided_c6_receipt": r_receipts[4],
        "braided_c6_assurance_receipt": r_receipts[5],
        "primary_f_sp2_identity": copy.deepcopy(f_identity),
        "primary_r_sp2_identity": copy.deepcopy(r_identity),
        "independent_f_math": refs["f-math"],
        "independent_r_math": refs["r-math"],
        "independent_f_runtime": refs["f-runtime"],
        "independent_r_runtime": refs["r-runtime"],
        "independent_f_sp2_identity": copy.deepcopy(f_identity),
        "independent_r_sp2_identity": copy.deepcopy(r_identity),
        "fusion_equivalence_ruleset": C7.C7.F_EQUIVALENCE_RULESET,
        "braided_equivalence_ruleset": C7.C7.R_EQUIVALENCE_RULESET,
        "level_1_category_crosspath": crosspath,
        "level_1_crosspath_pair_ordinal": 4 if level == 1 else None,
        "level_1_crosspath_exact_intersection": level == 1,
        **{field: True for field in C7._MEMBER_TRUE_FIELDS},
        **{field: False for field in C7._FALSE_FIELDS},
    }
    document = {
        "schema": C7.MEMBER_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "member_id": C7._content_id(C7.MEMBER_PREFIX, C7.MEMBER_TAG, body),
        "body": body,
    }
    C7.validate_member(document)
    reference = _document_reference(document, "member_id", C7.MEMBER_SCHEMA)
    _put(store, reference, CI.canonical_bytes(document))
    return document, reference


def _source_fixture():
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    release = os.path.join(repo, "symmetry", "a1_s1_levels_1_4_release_v1")
    with open(os.path.join(release, "family_replay.json"), encoding="utf-8") \
            as handle:
        family = json.load(handle)["family_replay"]
    replay_by_level = {row["level"]: row for row in family["members"]}
    store = {}
    c7_members = []
    for level in (1, 2, 3, 4):
        identity_path = os.path.join(
            release, "members", "level-%04d" % level,
            "construction_replay_identity.json")
        with open(identity_path, encoding="utf-8") as handle:
            spec = json.load(handle)["payload"]["candidate"]["spec"]
        DBS.validate_spec_v3(spec)
        physical_r_raw = CI.canonical_bytes(spec)
        physical_f_doc = copy.deepcopy(spec)
        physical_f_doc["R"] = {}
        DBS.validate_spec_v3(physical_f_doc)
        physical_f_raw = CI.canonical_bytes(physical_f_doc)
        physical_f = CONTRACT.artifact_reference(
            "focused-a1-physical-f-level-%d" % level,
            "complete-exact-nf-presentation@v1", physical_f_raw)
        physical_r = CONTRACT.artifact_reference(
            "focused-a1-physical-r-level-%d" % level,
            "complete-exact-nfr-presentation@v1", physical_r_raw)
        _put(store, physical_f, physical_f_raw)
        _put(store, physical_r, physical_r_raw)

        logical = PRIMARY._logical_coordinates(spec)
        logical_refs = {}
        for key, schema in (
                ("N", PRIMARY.N_ARTIFACT.LOGICAL_SCHEMA),
                ("F", PRIMARY.F_ARTIFACT.LOGICAL_SCHEMA),
                ("R", PRIMARY.R_ARTIFACT.LOGICAL_SCHEMA)):
            identity = logical["logical_" + key.lower()]
            raw = CI.canonical_bytes(identity)
            reference = CONTRACT.artifact_reference(
                identity["id"], schema, raw)
            logical_refs[key] = reference
            _put(store, reference, raw)

        spine = replay_by_level[level]["ordinary_spine_integration"]
        f_identity = spine["f_spine_identity"]
        r_identity = spine["r_spine_identity"]
        based_ring = f_identity["payload"]["based_ring_identity"]
        based_ring_ref = CONTRACT.artifact_reference(
            based_ring["id"], "canonical-identity@v1",
            CI.canonical_bytes(based_ring))
        _put(store, based_ring_ref, CI.canonical_bytes(based_ring))

        f_receipts = COMMON_TEST._receipts("F", physical_f)
        r_receipts = COMMON_TEST._receipts(
            "R", physical_r, f_receipts[3], f_receipts[4])
        for receipt in (*f_receipts[:3], *r_receipts[:3]):
            reference = CONTRACT.document_reference(receipt)
            _put(store, reference, CI.canonical_bytes(receipt))

        origins = []
        for ordinal in (1, 2):
            origin, origin_raw = _reference(
                "focused-a1-origin-level-%d-%d" % (level, ordinal),
                CONSTRUCTION.ADAPTER.ORIGIN_SCHEMA)
            origins.append(origin)
            _put(store, origin, origin_raw)
        origins.sort(key=lambda ref: ref["artifact_id"])
        _construction_doc, construction_ref, package_ref = _construction(
            level, physical_r, origins, store)
        _qualification_doc, qualification_ref = _qualification(
            level, based_ring_ref, physical_f, physical_r, logical_refs,
            construction_ref, package_ref, f_receipts[3], r_receipts[3],
            f_identity, r_identity, store)
        _c6_doc, c6_ref = _c6_member(
            level, based_ring_ref, physical_f, physical_r, logical_refs,
            qualification_ref, f_receipts, r_receipts, store)
        c7_doc, _c7_ref = _c7_member(
            level, based_ring_ref, physical_f, physical_r, logical_refs,
            c6_ref, f_receipts, r_receipts, f_identity, r_identity, store)
        c7_members.append(c7_doc)

    implementation, _sources = C7._implementation_snapshot()
    implementation_ref = C7.implementation_reference(implementation)
    generated = C7._generated_index([
        implementation_ref,
        *(_document_reference(member, "member_id", C7.MEMBER_SCHEMA)
          for member in c7_members),
    ])
    source_root, _source_root_raw = _reference(
        "focused-a1-c6-source-root", C6.SCHEMA, b"{}")
    result = C7._result_document(
        source_root,
        [{
            "artifact_id": source_root["artifact_id"],
            "byte_count": 2,
            "sha256": C7._sha256(b"{}"),
        }],
        implementation_ref, generated, c7_members)
    result_ref = C7.result_reference(result)
    _put(store, result_ref, CI.canonical_bytes(result))
    return result, store


def _remint_result(document):
    document["result_id"] = ADAPTER._content_id(document["body"])
    return document


def main():
    source, store = _source_fixture()
    result, generated = ADAPTER._compile_validated_source(
        source, store.__getitem__, _test_token=ADAPTER._SYNTHETIC_TEST_TOKEN)
    assert ADAPTER.validate_result(result) == result
    assert len(generated) == 20
    assert [row["level"] for row in result["body"]["members"]] == [1, 2, 3, 4]
    assert [row["rank"] for row in result["body"]["members"]] == [2, 3, 4, 5]
    assert result["body"]["members"][0][
        "level_1_crosspath_support"] is not None
    assert all(row["level_1_crosspath_support"] is None
               for row in result["body"]["members"][1:])
    assert all(result["body"][field] is False for field in (
        "focused_synthetic_compilation_authority",
        "cross_lane_common_membership_merge_established",
        "category_admission_authority", "release_authority",
        "own_canon_reference_authority", "three_database_comparison_authority",
        "novelty_authority", "writer_authority", "product_authority"))
    for row in result["body"]["members"]:
        raw = generated[row["verified_category_member"]["artifact_id"]][0]
        member = CI.loads_exact_json(raw.decode("utf-8"))
        assert COMMON.validate_member(member) == member
        assert member["body"]["source_lane"] == "symmetry_coordinates"
        assert member["body"]["category_algebra_not_recomputed"] is True

    _rejects(
        lambda: ADAPTER._compile_validated_source(
            source, store.__getitem__),
        "a public synthetic compilation seam")

    changed = copy.deepcopy(result)
    changed["body"]["novelty_authority"] = True
    _rejects(
        lambda: ADAPTER.validate_result(_remint_result(changed)),
        "novelty authority")

    changed = copy.deepcopy(result)
    changed["body"]["members"][1]["level_1_crosspath_support"] = copy.deepcopy(
        result["body"]["members"][0]["level_1_crosspath_support"])
    _rejects(
        lambda: ADAPTER.validate_result(_remint_result(changed)),
        "a level-two crosspath claim")

    partial_store = dict(store)
    origin_id = CI.loads_exact_json(
        store[result["body"]["members"][0][
            "source_construction_membership"]["artifact_id"]].decode(
                "utf-8"))["body"]["proposal_origins"][0]["artifact_id"]
    partial_store.pop(origin_id)
    _rejects(
        lambda: ADAPTER._compile_validated_source(
            source, partial_store.__getitem__,
            _test_token=ADAPTER._SYNTHETIC_TEST_TOKEN),
        "an omitted construction origin")

    original_validator = C7.validate_execution
    entered = {"count": 0}

    def forged_validator(_execution):
        entered["count"] += 1
        return source

    C7.validate_execution = forged_validator
    try:
        _rejects(
            lambda: ADAPTER.compile_verified_category_handoff(object()),
            "a replaced public C7 validator")
        assert entered["count"] == 0
    finally:
        C7.validate_execution = original_validator
    original_artifact_bytes = C7.CausalA1IndependentC7Execution.artifact_bytes

    def forged_artifact_bytes(_execution, _artifact_id):
        entered["count"] += 1
        return b"{}"

    C7.CausalA1IndependentC7Execution.artifact_bytes = forged_artifact_bytes
    try:
        _rejects(
            lambda: ADAPTER.compile_verified_category_handoff(object()),
            "a replaced C7 artifact loader")
        assert entered["count"] == 0
    finally:
        C7.CausalA1IndependentC7Execution.artifact_bytes = (
            original_artifact_bytes)
    _rejects(
        lambda: ADAPTER.compile_verified_category_handoff(object()),
        "a caller-forged C7 capability")

    source_text = open(ADAPTER.__file__, encoding="utf-8").read()
    for forbidden_import in (
            "import solver_verifier_cr1",
            "import solver_verifier_causal_family_admission",
            "import current_view", "import writer", "import product"):
        assert forbidden_import not in source_text

    print(
        "solver_verifier_causal_symmetry_a1_verified_category_adapter_test: "
        "four exact C7/C6/primary/construction members reached lane-neutral "
        "ADR-0042 F/R identity and membership candidates; all origins and "
        "level-one-only crosspath support were retained; synthetic/public "
        "seams, authority elevation, origin omission, and replaced C7 route "
        "failed closed without construction or category-algebra replay")


if __name__ == "__main__":
    main()
