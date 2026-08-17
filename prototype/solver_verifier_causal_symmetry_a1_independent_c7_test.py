#!/usr/bin/env python3
"""Focused structural and adversarial controls for A1 independent C7."""

import copy
import json
import os

import canonical_identity as CI
import kb_identity_v2 as K2
import solver_verifier_causal_family_independent_c7 as FAMILY_C7
import solver_verifier_causal_symmetry_a1_c6_assurance as C6_ASSURANCE
import solver_verifier_causal_symmetry_a1_independent_c7 as C7
import solver_verifier_contract as CONTRACT


def _rejects(action, label):
    try:
        action()
    except C7.CausalA1IndependentC7Rejected:
        return
    raise AssertionError("A1 independent C7 accepted " + label)


def _reference(artifact_id, schema, marker=None):
    raw = CI.canonical_bytes({
        "fixture": artifact_id if marker is None else marker})
    return CONTRACT.artifact_reference(artifact_id, schema, raw)


def _cyclic_n(rank):
    labels = [str(index) for index in range(1, rank + 1)]
    rows = []
    for left in range(rank):
        for right in range(rank):
            rows.append([
                labels[left], labels[right], labels[(left + right) % rank], 1])
    return labels, rows


def _signature(level, rank):
    dimension = 1 if level == "F" else 2
    return CI.canonical_json({
        "schema": "scalar-gauge-orbit-signature@v2",
        "lattice_canonicalization": "autotqft-saturated-row-hnf@v1",
        "support_pattern": [1] * dimension,
        "saturated_kernel_basis": [
            [1 if left == right else 0 for right in range(dimension)]
            for left in range(dimension)],
        "invariant_vector": [
            {"rat": [rank + index, 1]} for index in range(dimension)],
    })


def _member(level):
    rank = level + 1
    labels, n_rows = _cyclic_n(rank)
    f_signature = _signature("F", rank)
    r_signature = _signature("R", rank)
    f_identity = K2.mint_spine_identity(
        "F", labels, "1", n_rows,
        canonical_f_orbit_signature=f_signature)
    r_identity = K2.mint_spine_identity(
        "R", labels, "1", n_rows,
        canonical_f_orbit_signature=f_signature,
        canonical_joint_fr_orbit_signature=r_signature)
    based_ring = f_identity["payload"]["based_ring_identity"]
    based_ring_ref = CONTRACT.artifact_reference(
        based_ring["id"], "canonical-identity@v1",
        CI.canonical_bytes(based_ring))
    receipt = lambda role: _reference(
        "a1-c7-fixture-%s-level-%d" % (role, level),
        CONTRACT.RECEIPT_SCHEMA)
    crosspath = (
        _reference(
            "a1-c7-fixture-crosspath",
            "symmetry-category-crosspath-replay@v1")
        if level == 1 else None)
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": C7.MEMBER_AUTHORITY,
        "source_lane": "symmetry_coordinates",
        "level": level,
        "rank": rank,
        "source_c6_member": _reference(
            "a1-c7-fixture-c6-member-%d" % level,
            C6_ASSURANCE.MEMBER_SCHEMA),
        "based_ring_identity": based_ring_ref,
        "fusion_subject": _reference(
            "a1-c7-fixture-f-subject-%d" % level,
            "complete-exact-nf-presentation@v1"),
        "braided_subject": _reference(
            "a1-c7-fixture-r-subject-%d" % level,
            "complete-exact-nfr-presentation@v1"),
        "logical_f": _reference(
            "a1-c7-fixture-logical-f-%d" % level,
            C7.F_ARTIFACT.LOGICAL_SCHEMA),
        "logical_r": _reference(
            "a1-c7-fixture-logical-r-%d" % level,
            C7.R_ARTIFACT.LOGICAL_SCHEMA),
        "primary_fusion_c6_receipt": receipt("primary-f"),
        "independent_fusion_c6_receipt": receipt("independent-f"),
        "fusion_c6_assurance_receipt": receipt("assurance-f"),
        "primary_braided_c6_receipt": receipt("primary-r"),
        "independent_braided_c6_receipt": receipt("independent-r"),
        "braided_c6_assurance_receipt": receipt("assurance-r"),
        "primary_f_sp2_identity": copy.deepcopy(f_identity),
        "primary_r_sp2_identity": copy.deepcopy(r_identity),
        "independent_f_math": _reference(
            "a1-c7-fixture-f-math-%d" % level, C7.C7.MATH_SCHEMA),
        "independent_r_math": _reference(
            "a1-c7-fixture-r-math-%d" % level, C7.C7.MATH_SCHEMA),
        "independent_f_runtime": _reference(
            "a1-c7-fixture-f-runtime-%d" % level, C7.C7_RUNTIME.SCHEMA),
        "independent_r_runtime": _reference(
            "a1-c7-fixture-r-runtime-%d" % level, C7.C7_RUNTIME.SCHEMA),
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
    return C7.validate_member(document)


def _remint_member(document):
    document["member_id"] = C7._content_id(
        C7.MEMBER_PREFIX, C7.MEMBER_TAG, document["body"])
    return document


def _fixture_result():
    members = [_member(level) for level in (1, 2, 3, 4)]
    implementation, _sources = C7._implementation_snapshot()
    implementation_ref = C7.implementation_reference(implementation)
    generated = C7._generated_index([
        implementation_ref,
        *(C7._member_reference(member) for member in members),
    ])
    source_inventory = [{
        "artifact_id": "a1-c7-fixture-source-root",
        "byte_count": 2,
        "sha256": C7._sha256(b"{}"),
    }]
    result = C7._result_document(
        _reference("a1-c7-fixture-source-root", C6_ASSURANCE.SCHEMA),
        source_inventory, implementation_ref, generated, members)
    return result, members


def _remint_result(document):
    document["result_id"] = C7._content_id(
        C7.RESULT_PREFIX, C7.RESULT_TAG, document["body"])
    return document


def _source_binding_inputs(member):
    body = member["body"]
    source_body = {
        "level": body["level"],
        "rank": body["rank"],
        "based_ring_identity": copy.deepcopy(body["based_ring_identity"]),
        "fusion_projection": copy.deepcopy(body["fusion_subject"]),
        "physical_presentation": copy.deepcopy(body["braided_subject"]),
        "logical_f": copy.deepcopy(body["logical_f"]),
        "logical_r": copy.deepcopy(body["logical_r"]),
        "fusion_path": {
            "primary_receipt": copy.deepcopy(
                body["primary_fusion_c6_receipt"]),
            "independent_receipt": copy.deepcopy(
                body["independent_fusion_c6_receipt"]),
            "assurance_receipt": copy.deepcopy(
                body["fusion_c6_assurance_receipt"]),
        },
        "braided_path": {
            "primary_receipt": copy.deepcopy(
                body["primary_braided_c6_receipt"]),
            "independent_receipt": copy.deepcopy(
                body["independent_braided_c6_receipt"]),
            "assurance_receipt": copy.deepcopy(
                body["braided_c6_assurance_receipt"]),
        },
    }
    return {
        "member": {"body": source_body},
        "source_member_reference": copy.deepcopy(body["source_c6_member"]),
        "source_body": source_body,
        "primary_f_identity": copy.deepcopy(body["primary_f_sp2_identity"]),
        "primary_r_identity": copy.deepcopy(body["primary_r_sp2_identity"]),
        "based_ring": copy.deepcopy(
            body["primary_f_sp2_identity"]["payload"][
                "based_ring_identity"]),
    }


def _math_fixture(logical, primary, fusion_parent, runtime, *, level):
    reconstructed = C7._reconstruct_math_evidence(logical, level=level)
    f_signature = CI.loads_exact_json(
        primary["payload"]["canonical_f_orbit_signature"])
    r_signature = (
        None if level == "F" else
        CI.loads_exact_json(
            primary["payload"]["canonical_joint_fr_orbit_signature"]))
    results = []
    for row in reconstructed["signature_metadata"]:
        signature = (
            f_signature if row["candidate_id"].startswith("F-") else
            r_signature)
        results.append({
            "candidate_id": row["candidate_id"],
            "invariant_vector": copy.deepcopy(signature["invariant_vector"]),
        })
    evaluator_input = copy.deepcopy(reconstructed["evaluator_input"])
    evaluator_output = {
        "schema": C7.C7.EVALUATOR_OUTPUT_SCHEMA,
        "input_sha256": C7._sha256(CI.canonical_bytes(evaluator_input)),
        "candidate_count": len(results),
        "results": results,
        "exact_algebraic_arithmetic": True,
        "primary_c7_orbit_implementation_imported": False,
        "category_identity_minted": False,
        "category_verdict_issued": False,
        "released_authority": False,
        "product_authority": False,
    }
    signature_rows, _minimum = C7.C7._complete_signatures(
        reconstructed["signature_metadata"], evaluator_output)
    f_rows = [
        row for row in signature_rows
        if row["candidate_id"].startswith("F-")]
    r_rows = [
        row for row in signature_rows
        if row["candidate_id"].startswith("R-")]
    body = {
        "level": level,
        "scope": (
            "one-complete-multiplicity-free-presentation-full-sp2-replay"),
        "algorithm": C7._INDEPENDENT_C7_ALGORITHM,
        "equivalence_ruleset": (
            C7.C7.F_EQUIVALENCE_RULESET if level == "F" else
            C7.C7.R_EQUIVALENCE_RULESET),
        "logical_presentation": copy.deepcopy(logical),
        "primary_semantic_subject": copy.deepcopy(primary),
        "independent_semantic_subject": copy.deepcopy(primary),
        "independent_fusion_parent": copy.deepcopy(fusion_parent),
        "canonical_based_ring_payload": copy.deepcopy(
            reconstructed["canonical_payload"]),
        "canonical_to_source_minimizers": copy.deepcopy(
            reconstructed["minimizers"]),
        "complete_minimizer_fibre": True,
        "based_ring_automorphism_order": len(reconstructed["minimizers"]),
        "scalar_f_coordinate_count": reconstructed[
            "scalar_f_coordinate_count"],
        "scalar_r_coordinate_count": reconstructed[
            "scalar_r_coordinate_count"],
        "scalar_gauge_vertex_count": reconstructed[
            "scalar_gauge_vertex_count"],
        "f_character_matrix_sha256": reconstructed[
            "f_character_matrix_sha256"],
        "joint_character_matrix_sha256": reconstructed[
            "joint_character_matrix_sha256"],
        "invariant_evaluation_input": evaluator_input,
        "invariant_evaluation_output": evaluator_output,
        "exact_runtime_attestation": copy.deepcopy(runtime),
        "all_f_signature_candidates": f_rows,
        "all_joint_fr_signature_candidates": r_rows,
        "canonical_f_orbit_signature": min(
            row["signature"] for row in f_rows),
        "canonical_joint_fr_orbit_signature": (
            None if level == "F" else
            min(row["signature"] for row in r_rows)),
        "complete_sp2_envelope_agreement": True,
        "category_algebra_recomputed": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "solution_family_exhaustion_computed": False,
        "solution_set_orbit_partition_computed": False,
        "global_braiding_enumeration_computed": False,
        "c8_computed": False,
        "admission_authority": False,
        "current_view_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    return {"schema": C7.C7.MATH_SCHEMA, "body": body}


def main():
    result, members = _fixture_result()
    assert C7.validate_result(result) == result
    assert all(C7.validate_member(member) == member for member in members)
    assert len(result["body"]["pairwise_non_equivalence"]) == 6
    assert [row["member_levels"] for row in result["body"][
        "identity_classes"]] == [[1], [2], [3], [4]]

    crosspath_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "symmetry", "a1_s1_category_crosspath_level_1_release_v1",
        "evidence", "crosspath_replay.json")
    with open(crosspath_path, "rb") as handle:
        crosspath_raw = handle.read()
    crosspath = CI.loads_exact_json(crosspath_raw.decode("utf-8"))
    crosspath_ref = CONTRACT.artifact_reference(
        "a1-c7-focused-real-crosspath",
        "symmetry-category-crosspath-replay@v1", crosspath_raw)
    selected_row = [
        row for row in crosspath["category_presentations"]
        if row["exact_joint_f_r_identity_match"]][0]
    selected = selected_row["ordinary_spine_integration"]
    assert C7._validate_crosspath_intersection(
        crosspath, crosspath_ref, selected["f_spine_identity"],
        selected["r_spine_identity"]) == (crosspath_ref, 4)
    changed_crosspath = copy.deepcopy(crosspath)
    changed_crosspath["checks"][
        "category_global_f_quotient_replayed"] = False
    _rejects(
        lambda: C7._validate_crosspath_intersection(
            changed_crosspath, crosspath_ref, selected["f_spine_identity"],
            selected["r_spine_identity"]),
        "a weakened level-one full-category cross-path")

    source_inputs = _source_binding_inputs(members[0])
    binding_crosspath_ref = members[0]["body"][
        "level_1_category_crosspath"]
    assert C7._validate_member_source_bindings(
        members[0]["body"], source_inputs, binding_crosspath_ref, 4) == (
            members[0]["body"])
    source_bound_fields = (
        "level", "rank", "source_c6_member", "based_ring_identity",
        "fusion_subject", "braided_subject", "logical_f", "logical_r",
        "primary_fusion_c6_receipt", "independent_fusion_c6_receipt",
        "fusion_c6_assurance_receipt", "primary_braided_c6_receipt",
        "independent_braided_c6_receipt", "braided_c6_assurance_receipt",
        "level_1_category_crosspath", "level_1_crosspath_pair_ordinal",
        "level_1_crosspath_exact_intersection",
    )
    for field in source_bound_fields:
        changed_body = copy.deepcopy(members[0]["body"])
        value = changed_body[field]
        if isinstance(value, bool):
            changed_body[field] = not value
        elif isinstance(value, int):
            changed_body[field] = value + 1
        else:
            changed_body[field] = copy.deepcopy(value)
            changed_body[field]["artifact_id"] += "-changed"
        _rejects(
            lambda body=changed_body: C7._validate_member_source_bindings(
                body, source_inputs, binding_crosspath_ref, 4),
            "a changed exact source binding for " + field)
    changed_body = copy.deepcopy(members[0]["body"])
    changed_body["primary_f_sp2_identity"] = copy.deepcopy(
        members[1]["body"]["primary_f_sp2_identity"])
    _rejects(
        lambda: C7._validate_member_source_bindings(
            changed_body, source_inputs, binding_crosspath_ref, 4),
        "a changed source primary F identity")
    changed_body = copy.deepcopy(members[0]["body"])
    changed_body["primary_r_sp2_identity"] = copy.deepcopy(
        members[1]["body"]["primary_r_sp2_identity"])
    _rejects(
        lambda: C7._validate_member_source_bindings(
            changed_body, source_inputs, binding_crosspath_ref, 4),
        "a changed source primary R identity")

    spec_path = os.path.join(
        os.path.dirname(crosspath_path), selected_row["spec"])
    with open(spec_path, encoding="utf-8") as handle:
        spec = json.load(handle)
    logical = FAMILY_C7._logical_coordinates(spec, include_r=True)
    julia, project = C7._runtime_paths(os.environ)
    runtime_environment = dict(os.environ)
    runtime_environment["JULIA_BIN"] = julia
    runtime_environment["JULIA_VERIFY_PROJECT"] = project
    runtime = C7.C7_RUNTIME.observe(
        runtime_environment, operational_timeout_seconds=None, repo=C7._REPO)
    f_math = _math_fixture(
        logical["F"], selected["f_spine_identity"],
        selected["f_spine_identity"], runtime, level="F")
    r_math = _math_fixture(
        logical["R"], selected["r_spine_identity"],
        selected["f_spine_identity"], runtime, level="R")
    assert C7._validate_math(
        f_math, logical["F"], selected["f_spine_identity"], level="F") == (
            f_math)
    assert C7._validate_math(
        r_math, logical["R"], selected["r_spine_identity"], level="R") == (
            r_math)

    changed_math = copy.deepcopy(f_math)
    changed_math["body"]["algorithm"] = "shape-only-independent-c7@v0"
    _rejects(
        lambda: C7._validate_math(
            changed_math, logical["F"], selected["f_spine_identity"],
            level="F"),
        "a changed independent algorithm")
    changed_math = copy.deepcopy(f_math)
    changed_math["body"]["scalar_f_coordinate_count"] += 1
    _rejects(
        lambda: C7._validate_math(
            changed_math, logical["F"], selected["f_spine_identity"],
            level="F"),
        "a changed complete F-coordinate count")
    changed_math = copy.deepcopy(f_math)
    changed_math["body"]["f_character_matrix_sha256"] = "0" * 64
    _rejects(
        lambda: C7._validate_math(
            changed_math, logical["F"], selected["f_spine_identity"],
            level="F"),
        "a changed F character matrix")
    changed_math = copy.deepcopy(f_math)
    changed_math["body"]["joint_character_matrix_sha256"] = "0" * 64
    _rejects(
        lambda: C7._validate_math(
            changed_math, logical["F"], selected["f_spine_identity"],
            level="F"),
        "joint-F/R evidence crossing the F boundary")
    changed_math = copy.deepcopy(f_math)
    changed_math["body"]["invariant_evaluation_input"]["candidates"][0][
        "support_values"][0] = {"rat": [7, 1]}
    _rejects(
        lambda: C7._validate_math(
            changed_math, logical["F"], selected["f_spine_identity"],
            level="F"),
        "a candidate detached from the logical coordinate values")
    changed_math = copy.deepcopy(f_math)
    changed_math["body"]["invariant_evaluation_output"]["results"][0][
        "invariant_vector"][0] = {"rat": [7, 1]}
    _rejects(
        lambda: C7._validate_math(
            changed_math, logical["F"], selected["f_spine_identity"],
            level="F"),
        "an evaluator vector detached from its signature")
    changed_math = copy.deepcopy(r_math)
    changed_math["body"]["all_joint_fr_signature_candidates"][0][
        "signature"] = changed_math["body"]["all_f_signature_candidates"][0][
            "signature"]
    _rejects(
        lambda: C7._validate_math(
            changed_math, logical["R"], selected["r_spine_identity"],
            level="R"),
        "a joint-F/R signature detached from evaluator vectors")

    changed = copy.deepcopy(result)
    changed["body"]["release_authority"] = True
    _rejects(
        lambda: C7.validate_result(_remint_result(changed)),
        "release authority")

    changed = copy.deepcopy(result)
    changed["body"]["pairwise_non_equivalence"].pop()
    changed["body"]["unordered_pair_count"] = 5
    _rejects(
        lambda: C7.validate_result(_remint_result(changed)),
        "a partial unordered-pair quantifier")

    changed = copy.deepcopy(result)
    changed["body"]["pairwise_non_equivalence"][0]["obstruction"] = (
        "identity_string_inequality")
    _rejects(
        lambda: C7.validate_result(_remint_result(changed)),
        "a non-theorem cross-member obstruction")

    changed = copy.deepcopy(result)
    changed["body"]["identity_classes"][1]["member_levels"] = [1, 2]
    _rejects(
        lambda: C7.validate_result(_remint_result(changed)),
        "a collapsed distinct-rank identity class")

    changed = copy.deepcopy(result)
    changed["body"]["members"][1]["category_identity"] = copy.deepcopy(
        members[0]["body"]["independent_r_sp2_identity"])
    changed["body"]["members"][1]["based_ring_identity"] = copy.deepcopy(
        members[0]["body"]["based_ring_identity"])
    _rejects(
        lambda: C7.validate_result(_remint_result(changed)),
        "a declared-rank-three result row carrying a rank-two SP2")

    changed = copy.deepcopy(result)
    changed["body"]["quantifier"]["global_category_census_claimed"] = True
    _rejects(
        lambda: C7.validate_result(_remint_result(changed)),
        "a global category census claim")

    changed = copy.deepcopy(members[1])
    changed["body"]["level_1_category_crosspath"] = _reference(
        "a1-c7-fixture-leaked-crosspath",
        "symmetry-category-crosspath-replay@v1")
    changed["body"]["level_1_crosspath_pair_ordinal"] = 4
    changed["body"]["level_1_crosspath_exact_intersection"] = True
    _rejects(
        lambda: C7.validate_member(_remint_member(changed)),
        "a level-two fabricated category cross-path")

    changed = copy.deepcopy(members[0])
    changed["body"]["primary_r_sp2_identity"] = copy.deepcopy(
        members[1]["body"]["primary_r_sp2_identity"])
    _rejects(
        lambda: C7.validate_member(_remint_member(changed)),
        "primary-independent SP2 disagreement")

    changed = copy.deepcopy(members[1])
    for field in (
            "primary_f_sp2_identity", "primary_r_sp2_identity",
            "independent_f_sp2_identity", "independent_r_sp2_identity"):
        changed["body"][field] = copy.deepcopy(members[0]["body"][field])
    changed["body"]["based_ring_identity"] = copy.deepcopy(
        members[0]["body"]["based_ring_identity"])
    _rejects(
        lambda: C7.validate_member(_remint_member(changed)),
        "a declared-rank-three member carrying internally consistent rank-two "
        "F/R SP2 identities")

    implementation, _sources = C7._implementation_snapshot()
    changed = copy.deepcopy(implementation)
    changed["body"]["primary_c7_orbit_implementation_imported"] = True
    changed["implementation_id"] = C7._content_id(
        C7.IMPLEMENTATION_PREFIX, C7.IMPLEMENTATION_TAG, changed["body"])
    _rejects(
        lambda: C7.validate_implementation(changed),
        "a primary C7 orbit implementation")

    _rejects(
        lambda: C7.CausalA1IndependentC7Execution(result, {}, ()),
        "a caller-forged execution capability")

    print(
        "solver_verifier_causal_symmetry_a1_independent_c7_test: exact "
        "four-member and six-pair quantifiers, singleton category identities, "
        "level-one-only cross-path scope, exact C6 field joins, rank-to-SP2 "
        "binding, independently reconstructed math transcript, independent "
        "implementation boundary, "
        "and all admission/release/writer/product/census/novelty ceilings passed")


if __name__ == "__main__":
    main()
