"""Adversarial regressions for claim-calibrated Stage-I verification lanes."""

import copy
import json
import os
import tempfile

import jsonschema

import discovery_claims as CLAIMS


def _must_fail(action, error_types=(ValueError, jsonschema.ValidationError)):
    try:
        action()
    except error_types:
        return
    raise AssertionError("off-contract discovery claim plan was accepted")


def _lane_ids(plan, field="blocking_lanes"):
    return [row["id"] for row in plan[field]]


def _obligation_ids(plan, field="blocking_lanes"):
    return {
        item for row in plan[field] for item in row["obligations"]
    }


def _dimension_map(plan):
    return {
        row["id"]: row["disposition"]
        for row in plan["completeness_dimensions"]
    }


def _write(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)


def main():
    registry, raw = CLAIMS.load_registry()
    assert registry["schema"] == "discovery-claim-registry@v1"
    assert len(registry["lanes"]) == 16
    assert len(registry["categorical_profiles"]) == 8
    assert len(registry["claim_scopes"]) == 5
    assert set(registry["discovery_campaign_allowed_claims"]) == {
        "object_existence", "reference_scoped_novelty"}
    lanes = {row["id"]: row for row in registry["lanes"]}
    claims = {row["id"]: row for row in registry["claim_scopes"]}
    obligations = {row["id"]: row for row in registry["obligations"]}
    assert lanes["external_route_qualification"]["source_access"] == (
        "pinned_read_only_for_no_ingest_qualification")
    assert lanes["external_union_validation"]["authority"] == (
        "guarded_validation_annex_no_product_writer")
    assert claims["product_genesis"]["parents"] == [
        "finite_window_census", "symmetry_family_coverage"]
    assert "three_source_route_qualification_item_accounting" in (
        claims["product_genesis"]["obligations"])
    assert "product_exactly_once_category_identity" in (
        claims["product_genesis"]["obligations"])
    assert "three_source_native_profile_record_union_disposition" in (
        claims["product_genesis"]["obligations"])
    assert "external_validation_claim_separation" in (
        claims["product_genesis"]["obligations"])
    assert "external_source_entity_resolution" not in obligations
    assert claims["product_genesis"][
        "required_completeness_dimensions"] == [
            "product_item_accounting",
            "external_native_profile_record_union_disposition",
        ]

    fusion = CLAIMS.compile_plan(
        "scalar@v1", "fusion_category", ["object_existence"])
    CLAIMS.validate_plan(fusion)
    assert _lane_ids(fusion) == [
        "candidate_intake", "fusion_validity", "independent_replay"]
    assert _lane_ids(fusion, "nonblocking_enrichment_lanes") == []
    assert "scalar_exact_coordinate_indexing" in _obligation_ids(fusion)
    assert "matrix_exact_coordinate_indexing" not in _obligation_ids(fusion)
    dimensions = _dimension_map(fusion)
    assert dimensions["object_coordinate_closure"] == (
        "required_for_blocking_claim")
    assert all(
        disposition == "retained_outside_selected_claim"
        for dimension, disposition in dimensions.items()
        if dimension != "object_coordinate_closure")

    # A stronger profile can run as separate nonblocking work.  It never
    # changes the blocking lower-profile plan.
    optional_braiding = CLAIMS.compile_plan(
        "scalar@v1", "fusion_category", ["object_existence"],
        ["braided_fusion_category"])
    assert optional_braiding["blocking_lanes"] == fusion["blocking_lanes"]
    assert _lane_ids(
        optional_braiding, "nonblocking_enrichment_lanes") == [
            "braided_enrichment"]
    assert _obligation_ids(
        optional_braiding, "nonblocking_enrichment_lanes") == {
            "complete_exact_r_presentation",
            "exact_hexagons",
            "exact_muger_center",
        }

    # Multiplicity chooses the complete matrix indexing checker.  It does not
    # pull a general matrix solver, solution exhaustion, or global quotient
    # into a positive candidate claim.
    braided_novelty = CLAIMS.compile_plan(
        "multiplicity@v2", "braided_fusion_category",
        ["reference_scoped_novelty"])
    assert braided_novelty["blocking_claims"] == [
        "object_existence", "reference_scoped_novelty"]
    assert _lane_ids(braided_novelty) == [
        "candidate_intake",
        "fusion_validity",
        "braided_enrichment",
        "independent_replay",
        "candidate_novelty",
    ]
    braided_obligations = _obligation_ids(braided_novelty)
    assert "matrix_exact_coordinate_indexing" in braided_obligations
    assert "finite_generator_cover_exhaustion" not in braided_obligations
    assert "exact_solution_family_exhaustion" not in braided_obligations
    assert "global_exactly_once_equivalence_quotient" not in (
        braided_obligations)
    novelty_dimensions = _dimension_map(braided_novelty)
    assert novelty_dimensions["object_coordinate_closure"] == (
        "required_for_blocking_claim")
    assert novelty_dimensions[
        "candidate_reference_universe_disposition"] == (
            "required_for_blocking_claim")
    assert novelty_dimensions["solution_family_exhaustion"] == (
        "retained_outside_selected_claim")
    assert novelty_dimensions[
        "global_equivalence_quotient_exhaustion"] == (
            "retained_outside_selected_claim")

    # The profile graph is branched rather than a linear "run everything"
    # ladder.  Ribbon does not imply compatible unitarity, but its exact
    # dual-parent subject now requires the induced spherical/pivotal path.
    ribbon = CLAIMS.compile_plan(
        "scalar@v1", "ribbon_fusion_category", ["object_existence"])
    assert _lane_ids(ribbon) == [
        "candidate_intake",
        "fusion_validity",
        "braided_enrichment",
        "pivotal_enrichment",
        "balanced_enrichment",
        "ribbon_enrichment",
        "independent_replay",
    ]
    assert "pivotal_enrichment" in _lane_ids(ribbon)
    assert "modular_enrichment" not in _lane_ids(ribbon)
    assert "compatible_unitarity_enrichment" not in _lane_ids(ribbon)

    unitary = CLAIMS.compile_plan(
        "scalar@v1", "compatible_unitary_ribbon_category",
        ["object_existence"])
    assert "compatible_unitarity_enrichment" in _lane_ids(unitary)
    assert "modular_enrichment" not in _lane_ids(unitary)

    # An optional profile must actually refine the blocking profile.  A
    # sibling branch cannot be smuggled into a braided claim as "higher".
    _must_fail(lambda: CLAIMS.compile_plan(
        "scalar@v1", "braided_fusion_category", ["object_existence"],
        ["pivotal_fusion_category"]))
    _must_fail(lambda: CLAIMS.compile_plan(
        "scalar@v1", "fusion_category", ["finite_window_census"]))
    _must_fail(lambda: CLAIMS.compile_plan(
        "scalar@v1", "fusion_category", ["product_genesis"]))

    plan_mutations = []
    missing_lane = copy.deepcopy(braided_novelty)
    missing_lane["blocking_lanes"] = missing_lane["blocking_lanes"][:-1]
    plan_mutations.append(missing_lane)
    promoted_dimension = copy.deepcopy(fusion)
    promoted_dimension["completeness_dimensions"][2]["disposition"] = (
        "required_for_blocking_claim")
    plan_mutations.append(promoted_dimension)
    stale_registry = copy.deepcopy(fusion)
    stale_registry["registry"]["file_sha256"] = "0" * 64
    plan_mutations.append(stale_registry)
    promoted_optional = copy.deepcopy(optional_braiding)
    promoted_optional["blocking_lanes"].append(
        promoted_optional["nonblocking_enrichment_lanes"].pop())
    plan_mutations.append(promoted_optional)
    for mutation in plan_mutations:
        _must_fail(lambda mutation=mutation: CLAIMS.validate_plan(mutation))

    with tempfile.TemporaryDirectory(
            prefix="autotqft-discovery-claims-") as root:
        def mutated_registry(name, mutate):
            document = copy.deepcopy(registry)
            mutate(document)
            path = os.path.join(root, name)
            _write(path, document)
            return path

        duplicate = mutated_registry(
            "duplicate.json",
            lambda document: document["lanes"].append(
                copy.deepcopy(document["lanes"][0])))
        _must_fail(lambda: CLAIMS.load_registry(duplicate))

        cycle = mutated_registry(
            "cycle.json",
            lambda document: document["categorical_profiles"][0][
                "parents"].append("fusion_category"))
        _must_fail(lambda: CLAIMS.load_registry(cycle))

        global_discovery = mutated_registry(
            "global-discovery.json",
            lambda document: document[
                "discovery_campaign_allowed_claims"].append(
                    "finite_window_census"))
        _must_fail(lambda: CLAIMS.load_registry(global_discovery))

        source_leak = mutated_registry(
            "source-leak.json",
            lambda document: document["lanes"][1].update(
                source_access="pinned_read_only_after_candidate_freeze"))
        _must_fail(lambda: CLAIMS.load_registry(source_leak))

        qualification_leak = mutated_registry(
            "qualification-leak.json",
            lambda document: next(
                row for row in document["lanes"]
                if row["id"] == "external_route_qualification").update(
                    source_access="pinned_read_only_after_product_freeze"))
        _must_fail(lambda: CLAIMS.load_registry(qualification_leak))

        annex_writer_leak = mutated_registry(
            "annex-writer-leak.json",
            lambda document: next(
                row for row in document["lanes"]
                if row["id"] == "external_union_validation").update(
                    authority="guarded_product_authority"))
        _must_fail(lambda: CLAIMS.load_registry(annex_writer_leak))

        novelty_dimension_leak = mutated_registry(
            "novelty-dimension-leak.json",
            lambda document: next(
                row for row in document["claim_scopes"]
                if row["id"] == "product_genesis")[
                    "required_completeness_dimensions"].__setitem__(
                        1, "candidate_reference_universe_disposition"))
        _must_fail(lambda: CLAIMS.load_registry(novelty_dimension_leak))

        forced_external_identity = mutated_registry(
            "forced-external-identity.json",
            lambda document: next(
                row for row in document["claim_scopes"]
                if row["id"] == "product_genesis")["obligations"].__setitem__(
                    7, "external_candidate_centered_equivalence"))
        _must_fail(lambda: CLAIMS.load_registry(forced_external_identity))

        profile_global_work = mutated_registry(
            "profile-global.json",
            lambda document: document["categorical_profiles"][0][
                "obligations"].append(
                    "global_exactly_once_equivalence_quotient"))
        _must_fail(lambda: CLAIMS.load_registry(profile_global_work))

        duplicate_bytes = (
            b'{"schema":"discovery-claim-registry@v1",'
            b'"schema":"discovery-claim-registry@v1"}')
        _must_fail(lambda: CLAIMS._load_exact_json_bytes(
            duplicate_bytes, "duplicate control"))
        float_bytes = raw.replace(
            b'"claim_planning_only_no_verdict_no_writer"', b'1.5', 1)
        _must_fail(lambda: CLAIMS._load_exact_json_bytes(
            float_bytes, "floating control"))

    print(
        "discovery_claims_test: claim/profile DAG, non-escalation, required "
        "profile escalation, branch independence, qualification/blind/"
        "post-freeze source phases, and completeness-term separation pass")


if __name__ == "__main__":
    main()
