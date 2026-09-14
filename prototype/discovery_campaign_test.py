"""Adversarial regressions for candidate-scoped no-ingest discovery campaigns."""

import copy
import json
import os
import subprocess
import tempfile

import jsonschema

import discovery_campaign as CAMPAIGN
import theory_candidate as CANDIDATE
from autotqft.verification import environment as ENVIRONMENT


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _must_fail(action, error_types=(ValueError, jsonschema.ValidationError)):
    try:
        action()
    except error_types:
        return
    raise AssertionError("off-contract discovery campaign was accepted")


def _write_json(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)


def _snapshot():
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()
    tree = subprocess.check_output(
        ["git", "rev-parse", "HEAD^{tree}"],
        cwd=REPO, text=True).strip()
    return {
        "commit_sha": commit,
        "tree_sha": tree,
        "worktree_state": "clean",
    }


def _rehash(campaign):
    campaign["campaign_id"] = CAMPAIGN._campaign_id(campaign["body"])
    return campaign


def _relations(campaign):
    return {
        row["id"]: row["claim_relation"]
        for row in campaign["body"][
            "theory_boundary_disposition"]["entries"]
    }


def _matrix_partial_spec():
    return {
        "schema": "spec@v3",
        "indexing": "multiplicity@v2",
        "ring": "MATRIX_PARTIAL",
        "cat": "",
        "labels": ["1", "x"],
        "unit": "1",
        "N": [
            ["1", "1", "1", 1],
            ["1", "x", "x", 1],
            ["x", "1", "x", 1],
            ["x", "x", "1", 1],
            ["x", "x", "x", 2]
        ],
        "F": {
            "x|x|x|x|1|x|1|1|2|2": {"rat": [1, 2]}
        },
        "R": {
            "x|x|x|1|2": {"rat": [1, 1]}
        },
        "unrecognised": [],
        "multiplicity_free": False
    }


def main():
    assert CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT == (
        ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-discovery-campaign-") as root:
        payload_dir = os.path.join(root, "payloads")
        os.makedirs(payload_dir)
        exact_name = "payloads/exact.json"
        fixture = os.path.join(
            HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
        with open(fixture, "rb") as source:
            exact_raw = source.read()
        with open(os.path.join(root, exact_name), "wb") as target:
            target.write(exact_raw)

        candidate = CANDIDATE.build_envelope(
            root,
            exact_name,
            "claimed_exact_presentation",
            "application/json",
            "spec@v3",
            "symmetry_coordinate",
            "deterministic_constructor",
            "discovery-campaign-test@v1",
            "scalar@v1",
            "braided_fusion_category",
            ["reference_scoped_novelty"])
        candidate_name = "candidate.json"
        _write_json(os.path.join(root, candidate_name), candidate)
        campaign = CAMPAIGN.build_campaign(
            root, candidate_name, _snapshot(), repo=REPO)
        CAMPAIGN.validate_campaign(campaign, root=root, repo=REPO)

        with open(
                os.path.join(REPO, CAMPAIGN.THEORY_BOUNDARY_FILE),
                encoding="utf-8") as handle:
            current_theory_registry = json.load(handle)
        expected_entry_count = len(current_theory_registry["entries"])
        expected_nonretired_count = sum(
            row["status"] != "retired"
            for row in current_theory_registry["entries"])

        body = campaign["body"]
        assert campaign["schema"] == "discovery-campaign@v1"
        assert campaign["campaign_id"].startswith(
            "discovery-campaign-sha256:")
        assert body["authority"] == (
            "candidate_scoped_no_ingest_no_product_writer")
        assert body["execution_policy"]["product_ingest"] == "forbidden"
        assert body["execution_policy"]["product_writer"] == "forbidden"
        assert body["execution_policy"]["resource_stop_semantics"] == (
            "OPERATIONAL_NONTERMINAL_OBLIGATION_REMAINS_OPEN")
        assert body["theory_boundary_registry"][
            "entry_count"] == expected_entry_count
        assert body["theory_boundary_registry"][
            "nonretired_entry_count"] == expected_nonretired_count
        boundary_entries = body["theory_boundary_disposition"]["entries"]
        assert len(boundary_entries) == expected_nonretired_count
        open_gaps = {
            row["id"] for row in boundary_entries
            if row["registry_status"] == "open_gap"
        }
        assert "nocat_content_replay_and_remint_boundary" in open_gaps
        assert (
            "legacy_kb_positive_authority_and_spine_routing_boundary" in
            open_gaps)
        assert body["theory_boundary_disposition"]["semantics"] == (
            "accounting_only_does_not_close_or_waive_registry_gaps")
        assert "ready" not in body["theory_boundary_disposition"]
        assert [
            row["id"]
            for row in body["theory_boundary_disposition"]["entries"]
        ] == sorted(
            row["id"]
            for row in body["theory_boundary_disposition"]["entries"])

        firewall = body["source_firewall"]
        assert set(firewall["variables"]) == (
            CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT)
        assert firewall["post_freeze_source_lanes"] == [
            "candidate_novelty"]
        assert "candidate_novelty" not in firewall["source_blind_lanes"]
        assert "proposal_search" in firewall["source_blind_lanes"]
        assert "candidate_intake" in firewall["source_blind_lanes"]
        assert "fusion_validity" in firewall["source_blind_lanes"]
        assert "braided_enrichment" in firewall["source_blind_lanes"]
        assert "finite_window_census" not in firewall["source_blind_lanes"]
        assert "blind_product_genesis" not in firewall["source_blind_lanes"]

        control_firewall = body["scientific_control_firewall"]
        expected_registry_controls = sorted({
            control
            for row in current_theory_registry["entries"]
            for control in row["controls"]
        })
        assert control_firewall[
            "registry_controls"] == expected_registry_controls
        assert control_firewall["installed_controls"] == {}
        assert "AUTOTQFT_GLOBAL_F_COMPLETENESS" in (
            control_firewall["registry_controls"])
        assert "AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS" in (
            control_firewall["registry_controls"])
        assert "AUTOTQFT_NOCAT_AUDIT" in (
            control_firewall["registry_controls"])

        relations = _relations(campaign)
        assert relations["numeric_algebraic_root_selector_resolution"] == (
            "selected_exact_input_and_identity_requirement")
        assert relations["supplied_f_r_non_enumerative_route"] == (
            "selected_nonenumerative_local_validity")
        assert relations["named_family_and_novelty_catalogue_scope"] == (
            "selected_reference_disposition_no_miss_authority")
        assert relations["kac_external_capture_window"] == (
            "selected_reference_disposition_no_miss_authority")
        assert relations["global_completeness_request_controls"] == (
            "retained_outside_selected_claim")
        assert relations["scientific_worker_resource_stops"] == (
            "operational_nonterminal")

        poisoned = {variable: "poison" for variable in firewall["variables"]}
        poisoned.update({
            variable: "poison"
            for variable in control_firewall["registry_controls"]
        })
        poisoned["KB_DIR"] = "prior-product-poison"
        poisoned["SAFE_CONTROL"] = "retained"
        clean = CAMPAIGN.source_blind_environment(
            campaign, poisoned, root=root, repo=REPO)
        assert clean == {"SAFE_CONTROL": "retained"}

        # A matrix proposal selects only the local matrix-validity part of the
        # coarse capability entry; its general solver and quotient residuals
        # remain visible and unwaived.
        matrix_name = "payloads/matrix.json"
        _write_json(os.path.join(root, matrix_name), _matrix_partial_spec())
        matrix_candidate = CANDIDATE.build_envelope(
            root,
            matrix_name,
            "partial_exact_constraints",
            "application/json",
            "spec@v3",
            "category_coordinate",
            "exact_solver",
            "discovery-campaign-test@v1",
            "multiplicity@v2",
            "braided_fusion_category",
            ["object_existence"])
        matrix_candidate_name = "matrix-candidate.json"
        _write_json(
            os.path.join(root, matrix_candidate_name), matrix_candidate)
        matrix_campaign = CAMPAIGN.build_campaign(
            root, matrix_candidate_name, _snapshot(), repo=REPO)
        matrix_relations = _relations(matrix_campaign)
        assert matrix_relations["multiplicity_free_production_boundary"] == (
            "scalar_production_route_not_selected")
        assert matrix_relations["matrix_multiplicity_stack_boundary"] == (
            "selected_local_matrix_validity_global_components_retained")
        assert matrix_campaign["body"]["source_firewall"][
            "post_freeze_source_lanes"] == []
        matrix_obligations = {
            item
            for row in matrix_campaign["body"]["obligation_plan"][
                "blocking_lanes"]
            for item in row["obligations"]
        }
        assert "matrix_exact_coordinate_indexing" in matrix_obligations
        assert "exact_solution_family_exhaustion" not in matrix_obligations
        assert "global_exactly_once_equivalence_quotient" not in (
            matrix_obligations)

        mutations = []
        missing_boundary = copy.deepcopy(campaign)
        missing_boundary["body"]["theory_boundary_disposition"][
            "entries"].pop()
        mutations.append(_rehash(missing_boundary))
        waived_gap = copy.deepcopy(campaign)
        waived_gap["body"]["theory_boundary_disposition"]["semantics"] = (
            "all_gaps_closed")
        mutations.append(_rehash(waived_gap))
        wrong_relation = copy.deepcopy(campaign)
        wrong_relation["body"]["theory_boundary_disposition"][
            "entries"][0]["claim_relation"] = (
                "selected_nonenumerative_local_validity")
        mutations.append(_rehash(wrong_relation))
        source_leak = copy.deepcopy(campaign)
        source_leak["body"]["source_firewall"]["variables"].pop()
        mutations.append(_rehash(source_leak))
        control_leak = copy.deepcopy(campaign)
        control_leak["body"]["scientific_control_firewall"][
            "registry_controls"].pop()
        mutations.append(_rehash(control_leak))
        writer = copy.deepcopy(campaign)
        writer["body"]["execution_policy"]["product_writer"] = "allowed"
        mutations.append(_rehash(writer))
        promoted_census = copy.deepcopy(campaign)
        promoted_census["body"]["obligation_plan"]["blocking_lanes"].append({
            "id": "finite_window_census",
            "obligations": ["exact_solution_family_exhaustion"],
        })
        mutations.append(_rehash(promoted_census))
        wrong_tree = copy.deepcopy(campaign)
        wrong_tree["body"]["code_snapshot"]["tree_sha"] = "0" * 40
        mutations.append(_rehash(wrong_tree))
        stale_candidate = copy.deepcopy(campaign)
        stale_candidate["body"]["candidate"]["candidate_record_id"] = (
            "theory-candidate-sha256:" + "0" * 64)
        mutations.append(_rehash(stale_candidate))
        for mutation in mutations:
            _must_fail(lambda mutation=mutation: (
                CAMPAIGN.validate_campaign(
                    mutation, root=root, repo=REPO)))

        copied_registry = os.path.join(root, "claim-registry-copy.json")
        with open(
                os.path.join(REPO, CAMPAIGN.CLAIM_REGISTRY_FILE),
                "rb") as source:
            copied_registry_raw = source.read()
        with open(copied_registry, "wb") as target:
            target.write(copied_registry_raw)
        _must_fail(lambda: CAMPAIGN.validate_campaign(
            campaign,
            root=root,
            repo=REPO,
            claim_registry_path=copied_registry))

        original_candidate = open(
            os.path.join(root, candidate_name), "rb").read()
        with open(os.path.join(root, candidate_name), "ab") as handle:
            handle.write(b"\n")
        _must_fail(lambda: CAMPAIGN.validate_campaign(
            campaign, root=root, repo=REPO))
        with open(os.path.join(root, candidate_name), "wb") as handle:
            handle.write(original_candidate)

    print(
        "discovery_campaign_test: candidate/snapshot/ruleset/registry "
        "bindings, complete claim disposition, matrix-local split, two-phase "
        "source firewall, registry-complete ambient-mode scrub, nonsemantic "
        "resources, and no-ingest/no-writer authority pass")


if __name__ == "__main__":
    main()
