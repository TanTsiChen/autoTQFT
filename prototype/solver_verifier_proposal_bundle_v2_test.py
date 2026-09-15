#!/usr/bin/env python3
"""Adversarial controls for additive proposal-accounting v2."""

from autotqft.completion import contract as COMPLETION
import copy

from autotqft.evidence import exact_json as CI
import solver_verifier_contract as V1


def reject(callable_):
    try:
        callable_()
    except (TypeError, ValueError, KeyError):
        return
    raise AssertionError("invalid v2 proposal accounting was accepted")


def reference(name, schema="test-artifact@v1"):
    raw = CI.canonical_bytes({"name": name})
    return V1.artifact_reference(name, schema, raw)


def request(query="enumerate_declared_finite_solution_domain", *, route="test-route@v1",
            inputs=None):
    if inputs is None:
        inputs = [reference("input-a")]
    return COMPLETION.build_request(
        query_kind=query,
        target_profile="test-target@v1",
        presentation_profile="test-presentation@v1",
        input_artifacts=inputs,
        exact_coordinate_domain=inputs[0],
        solver_route_profile=route,
        equivalence_profile="test-equivalence@v1",
        source_mode="synthetic_regression")


def proposal(name, origins):
    return {
        "proposal_artifact": reference(name, "test-presentation@v1"),
        "origin_ids": sorted(origins),
        "coordinate_closure": "solver_asserted_complete_unverified",
        "verification_state": "NOT_YET_VERIFIED",
        "source_mode": "synthetic_regression",
    }


def assignment(row, origin_id):
    return {
        "origin_id": origin_id,
        "proposal_artifact": copy.deepcopy(row["proposal_artifact"]),
    }


def remint_invocation(row):
    row["invocation_id"] = COMPLETION._invocation_id({
        key: value for key, value in row.items() if key != "invocation_id"})


def remint_bundle(bundle):
    bundle["bundle_id"] = COMPLETION._mint(COMPLETION.BUNDLE_V2_SCHEMA, bundle["body"])["bundle_id"]


def base_bundle():
    req = request()
    proposals = [
        proposal("proposal-a", ["origin-1", "origin-2"]),
        proposal("proposal-b", ["origin-3"]),
    ]
    invocations = [
        COMPLETION.build_invocation(
            req, 1, COMPLETION.NORMAL_RETURN,
            [assignment(proposals[0], "origin-1"),
             assignment(proposals[0], "origin-2")],
            [reference("return-batch-1", "solver-return-batch@v1")]),
        COMPLETION.build_invocation(
            req, 2, COMPLETION.NORMAL_RETURN,
            [assignment(proposals[1], "origin-3")],
            [reference("return-batch-2", "solver-return-batch@v1")]),
    ]
    bundle = COMPLETION.build_bundle_v2(
        req, "COMPLETED", proposals, [], [], invocations,
        COMPLETION.raw_candidates_not_exposed())
    return req, bundle


def main():
    req, bundle = base_bundle()
    COMPLETION.validate_bundle_v2(bundle, req)
    accounting = bundle["body"]["proposal_accounting"]
    assert accounting[
        "adapter_declared_normal_return_presentations_observed"] == 3
    assert accounting["distinct_complete_presentations"] == 2
    assert accounting["byte_duplicate_materializations"] == 1

    broken = copy.deepcopy(bundle)
    broken["body"]["proposal_accounting"]["invocations"][1][
        "invocation_ordinal"] = 3
    remint_invocation(broken["body"]["proposal_accounting"]["invocations"][1])
    remint_bundle(broken)
    reject(lambda: COMPLETION.validate_bundle_v2(broken, req))

    # Origin ownership is part of the exact invocation declaration, not merely
    # a set-level union of origin IDs.
    broken = copy.deepcopy(bundle)
    first = broken["body"]["proposal_accounting"]["invocations"][0]
    second = broken["body"]["proposal_accounting"]["invocations"][1]
    first["observed_presentations"][0]["proposal_artifact"] = copy.deepcopy(
        bundle["body"]["proposals"][1]["proposal_artifact"])
    second["observed_presentations"][0]["proposal_artifact"] = copy.deepcopy(
        bundle["body"]["proposals"][0]["proposal_artifact"])
    remint_invocation(first)
    remint_invocation(second)
    remint_bundle(broken)
    reject(lambda: COMPLETION.validate_bundle_v2(broken, req))

    # Invocation identity and reuse bind the exact request, not merely a route
    # label and an input-artifact list.
    other_request = COMPLETION.build_request(
        query_kind=req["body"]["query_kind"],
        target_profile="different-target@v1",
        presentation_profile=req["body"]["presentation_profile"],
        input_artifacts=req["body"]["input_artifacts"],
        exact_coordinate_domain=req["body"]["exact_coordinate_domain"],
        solver_route_profile=req["body"]["solver_route_profile"],
        equivalence_profile=req["body"]["equivalence_profile"],
        source_mode=req["body"]["source_mode"])
    req_invocation = bundle["body"]["proposal_accounting"]["invocations"][0]
    other_invocation = COMPLETION.build_invocation(
        other_request, 1, COMPLETION.NORMAL_RETURN,
        req_invocation["observed_presentations"],
        req_invocation["return_batch_artifacts"])
    assert req_invocation["invocation_id"] != other_invocation["invocation_id"]
    broken = copy.deepcopy(bundle)
    broken["body"]["proposal_accounting"]["invocations"][0] = other_invocation
    remint_bundle(broken)
    reject(lambda: COMPLETION.validate_bundle_v2(broken, req))

    # Different artifact labels cannot split one exact byte presentation into
    # two purportedly distinct proposals.
    shared_raw = CI.canonical_bytes({"same": "presentation"})
    aliased_proposals = []
    for artifact_id, origin_id in (("alias-a", "alias-origin-a"),
                                   ("alias-b", "alias-origin-b")):
        aliased_proposals.append({
            "proposal_artifact": V1.artifact_reference(
                artifact_id, "test-presentation@v1", shared_raw),
            "origin_ids": [origin_id],
            "coordinate_closure": "solver_asserted_complete_unverified",
            "verification_state": "NOT_YET_VERIFIED",
            "source_mode": "synthetic_regression",
        })
    aliased_invocation = COMPLETION.build_invocation(
        req, 1, COMPLETION.NORMAL_RETURN,
        [assignment(aliased_proposals[0], "alias-origin-a"),
         assignment(aliased_proposals[1], "alias-origin-b")],
        [reference("aliased-return-batch", "solver-return-batch@v1")])
    reject(lambda: COMPLETION.build_bundle_v2(
        req, "COMPLETED", aliased_proposals, [], [], [aliased_invocation],
        COMPLETION.raw_candidates_not_exposed()))

    wrong_profile = copy.deepcopy(bundle)
    proposal_row = wrong_profile["body"]["proposals"][0]
    proposal_row["proposal_artifact"]["artifact_schema"] = (
        "wrong-presentation@v1")
    for invocation in wrong_profile["body"]["proposal_accounting"][
            "invocations"]:
        for observed in invocation["observed_presentations"]:
            if observed["proposal_artifact"]["artifact_id"] == "proposal-a":
                observed["proposal_artifact"] = copy.deepcopy(
                    proposal_row["proposal_artifact"])
        remint_invocation(invocation)
    remint_bundle(wrong_profile)
    reject(lambda: COMPLETION.validate_bundle_v2(wrong_profile, req))

    reject(lambda: COMPLETION.build_invocation(
        req, 1, COMPLETION.NORMAL_RETURN, [], []))

    broken = copy.deepcopy(bundle)
    row = broken["body"]["proposal_accounting"]["invocations"][0]
    row["observed_presentations"] = row["observed_presentations"][:1]
    remint_invocation(row)
    remint_bundle(broken)
    reject(lambda: COMPLETION.validate_bundle_v2(broken, req))

    broken = copy.deepcopy(bundle)
    row = broken["body"]["proposal_accounting"]["invocations"][1]
    row["observed_presentations"][0]["origin_id"] = "origin-extra"
    remint_invocation(row)
    remint_bundle(broken)
    reject(lambda: COMPLETION.validate_bundle_v2(broken, req))

    broken = copy.deepcopy(bundle)
    row = broken["body"]["proposal_accounting"]["invocations"][1]
    row["observed_presentations"][0]["origin_id"] = "origin-1"
    remint_invocation(row)
    remint_bundle(broken)
    reject(lambda: COMPLETION.validate_bundle_v2(broken, req))

    stopped_request = request(query="find_one_presentation")
    stopped_invocation = COMPLETION.build_invocation(
        stopped_request, 1, COMPLETION.NO_NORMAL_RETURN, [], [])
    stopped = COMPLETION.build_bundle_v2(
        stopped_request, "RESOURCE_STOPPED", [], [], [],
        [stopped_invocation], COMPLETION.raw_candidates_not_exposed())
    COMPLETION.validate_bundle_v2(stopped, stopped_request)
    broken = copy.deepcopy(stopped)
    broken["body"]["execution_outcome"] = "COMPLETED"
    remint_bundle(broken)
    reject(lambda: COMPLETION.validate_bundle_v2(
        broken, stopped_request))

    empty_return = COMPLETION.build_bundle_v2(
        stopped_request, "COMPLETED", [], [], [],
        [COMPLETION.build_invocation(
            stopped_request, 1, COMPLETION.NORMAL_RETURN, [],
            [reference("empty-return-batch", "solver-return-batch@v1")])],
        COMPLETION.raw_candidates_not_exposed())
    COMPLETION.validate_bundle_v2(empty_return, stopped_request)
    assert empty_return["body"]["certificate_candidates"] == []
    assert empty_return["body"]["search_exhaustion_authority"] is False

    certificate_raw = CI.canonical_bytes({"candidate": "coverage"})
    coverage = {
        "certificate_kind": "solution_family_coverage",
        "artifact": V1.artifact_reference(
            "coverage-candidate", "coverage-candidate@v1", certificate_raw),
        "scientific_authority": False,
    }
    with_coverage = COMPLETION.build_bundle_v2(
        req, "COMPLETED", bundle["body"]["proposals"], [coverage], [],
        bundle["body"]["proposal_accounting"]["invocations"],
        COMPLETION.raw_candidates_not_exposed())
    COMPLETION.validate_bundle_v2(with_coverage, req)
    normalized = COMPLETION.normalized_proposal_accounting(with_coverage, req)
    assert normalized["raw_candidate_accounting_state"] == COMPLETION.RAW_NOT_EXPOSED
    assert normalized["c8_set_claim_authority"] is False

    manifest_state = COMPLETION.raw_candidate_disposition_manifest_bound(
        reference("raw-disposition-manifest", "raw-disposition-manifest@v1"))
    manifest_bundle = COMPLETION.build_bundle_v2(
        req, "COMPLETED", bundle["body"]["proposals"], [], [],
        bundle["body"]["proposal_accounting"]["invocations"], manifest_state)
    assert COMPLETION.normalized_proposal_accounting(
        manifest_bundle, req)["c8_set_claim_authority"] is False

    parameter = reference("a1-parameter", "symmetry-constructor-parameter@v1-candidate")
    ruleset = reference("a1-ruleset", "symmetry-construction-ruleset@v1-candidate")
    a1_request = request(
        query="complete_partial_presentation",
        route="a1-wzw-q6j-fr-constructor@v1",
        inputs=[parameter, ruleset])
    a1_state = COMPLETION.raw_candidates_not_applicable_constructor(
        a1_request, [parameter], [ruleset])
    a1_bundle = COMPLETION.build_bundle_v2(
        a1_request, "COMPLETED", [], [], [],
        [COMPLETION.build_invocation(
            a1_request, 1, COMPLETION.NORMAL_RETURN, [],
            [reference("a1-return-batch", "solver-return-batch@v1")])],
        a1_state)
    COMPLETION.validate_bundle_v2(a1_bundle, a1_request)
    wrong = copy.deepcopy(a1_state)
    wrong["constructor_profile"] = "test-route@v1"
    reject(lambda: COMPLETION.build_bundle_v2(
        a1_request, "COMPLETED", [], [], [],
        [COMPLETION.build_invocation(
            a1_request, 1, COMPLETION.NORMAL_RETURN, [],
            [reference("a1-return-batch", "solver-return-batch@v1")])],
        wrong))

    substituted = copy.deepcopy(a1_state)
    substituted_parameter = copy.deepcopy(parameter)
    substituted_parameter["byte_count"] += 1
    substituted_parameter["sha256"] = "0" * 64
    substituted["constructor_parameter_artifacts"] = [substituted_parameter]
    reject(lambda: COMPLETION.build_bundle_v2(
        a1_request, "COMPLETED", [], [], [],
        [COMPLETION.build_invocation(
            a1_request, 1, COMPLETION.NORMAL_RETURN, [],
            [reference("a1-return-batch", "solver-return-batch@v1")])],
        substituted))

    unrelated_parameter = reference("unrelated-a1-input", "test-artifact@v1")
    unrelated_ruleset = reference("unrelated-a1-rules", "test-artifact@v1")
    unrelated_a1_request = request(
        query="complete_partial_presentation",
        route="a1-wzw-q6j-fr-constructor@v1",
        inputs=[unrelated_parameter, unrelated_ruleset])
    unrelated_state = COMPLETION.raw_candidates_not_applicable_constructor(
        unrelated_a1_request, [unrelated_parameter], [unrelated_ruleset])
    reject(lambda: COMPLETION.build_bundle_v2(
        unrelated_a1_request, "COMPLETED", [], [], [],
        [COMPLETION.build_invocation(
            unrelated_a1_request, 1, COMPLETION.NORMAL_RETURN, [],
            [reference("unrelated-return-batch", "solver-return-batch@v1")])],
        unrelated_state))

    # A self-consistent declared subset remains structurally representable, but
    # the generic layer explicitly has no D5 authority until returned-batch
    # artifacts are replayed by the registered producer-specific checker.
    subset = COMPLETION.build_bundle_v2(
        req, "COMPLETED", [bundle["body"]["proposals"][0]], [], [],
        [bundle["body"]["proposal_accounting"]["invocations"][0]],
        COMPLETION.raw_candidates_not_exposed())
    assert subset["body"]["proposal_accounting"][
        "d5_lossless_accounting_authority"] is False
    assert COMPLETION.normalized_proposal_accounting(
        subset, req)["d5_lossless_accounting_authority"] is False

    v1_true = COMPLETION.build_bundle(
        req, "COMPLETED", [], 0, 0, True)
    v1_false = COMPLETION.build_bundle(
        req, "COMPLETED", [], 0, 0, False)
    assert COMPLETION.normalized_proposal_accounting(
        v1_true, req)["raw_candidate_accounting_state"] == (
            COMPLETION.LEGACY_V1_OPAQUE_TRUE)
    assert COMPLETION.normalized_proposal_accounting(
        v1_false, req)["raw_candidate_accounting_state"] == (
            COMPLETION.LEGACY_V1_OPAQUE_FALSE)
    assert COMPLETION.normalized_proposal_accounting(
        v1_true, req)["batch_boundary_state"] == "NOT_EXPRESSED_IN_V1"
    assert COMPLETION.normalized_proposal_accounting(
        v1_true, req)[
            "adapter_declared_normal_return_presentations_observed"] is None
    assert COMPLETION.normalized_proposal_accounting(
        v1_true, req)["legacy_complete_presentations_materialized"] == 0
    assert COMPLETION.normalized_proposal_accounting(
        v1_true, req)["c8_set_claim_authority"] is False

    print("solver_verifier_proposal_bundle_v2_test: all controls pass")


if __name__ == "__main__":
    main()
