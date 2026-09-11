"""Historical strict-campaign reader and shared A1 contract controls."""
import copy
import glob
import json
import os
import re
import tempfile

import braided_campaign as campaign


MANIFEST = os.path.join(
    os.path.dirname(__file__), "campaigns", "braided_multfree_v1.json")


def _rejects(call, reason):
    try:
        call()
    except (ValueError, KeyError, TypeError):
        return
    raise AssertionError(reason)


def _write_json(path, value):
    with open(path, "w") as handle:
        json.dump(value, handle, indent=1, sort_keys=True)
        handle.write("\n")


def _summary(manifest, controls):
    rows = [
        {"spec": target["spec"], "ring": target["ring"], "status": "OK"}
        for target in manifest["targets"]
    ]
    return {
        "schema": "ring_pipeline_run@v1",
        "n_specs": len(rows),
        "counts": {"OK": len(rows)},
        "rows": rows,
        "jobs": controls["ring_worker_count"],
        "jobs_requested": controls["ring_worker_count"],
        "budget_seconds":
            controls["operational_wall_time_seconds_per_ring"],
        "aggregate_worker_tree_memory_envelope_gb":
            controls["aggregate_worker_tree_memory_envelope_gb"],
        "global_f_coverage_requested": True,
        "global_f_completeness_requested": True,
        "f_coverage_route": "full_ideal_atlas",
        "global_braided_completeness_requested": True,
        "ingest": False,
    }


def main():
    manifest = campaign.load_manifest(MANIFEST)
    for name in ("prepare_specs", "launch", "validate_campaign", "main",
                 "_git_output", "_validate_clean_code_snapshot", "_launch_identity"):
        assert not hasattr(campaign, name)
    assert len(manifest["targets"]) == 16
    assert manifest["historical_product_snapshot"]["fusion_parent_count"] == 100
    assert manifest["historical_product_snapshot"]["braided_child_count"] == 201
    assert manifest["scope"]["finite_rank_window_exhaustion_claim"] is False
    assert manifest["scope"]["external_union_evaluated"] is False
    assert manifest["resource_policy"] == campaign.RESOURCE_POLICY
    assert (
        manifest["scientific_contract"]["exact_value_contract"] ==
        campaign.EXACT_VALUE_CONTRACT)
    assert (
        manifest["scientific_contract"]["f_point_count_model"] ==
        campaign.F_POINT_COUNT_MODEL)
    assert (
        manifest["scientific_contract"]["f_coverage"] ==
        campaign.F_COVERAGE_CONTRACT)
    assert (
        manifest["scientific_contract"]["output_authority"] ==
        campaign.OUTPUT_AUTHORITY)

    historical_child = json.load(open(os.path.join(
        campaign.KB, "objects", "SOLVED__R3_003__1__R1.json")))
    assert campaign._historical_braided_scope_routing(historical_child)
    future_negative = copy.deepcopy(historical_child)
    future_negative["classification"]["type"] = "future_no_category"
    assert not campaign._historical_braided_scope_routing(future_negative)
    disguised_nocat = copy.deepcopy(historical_child)
    disguised_nocat["classification"]["type"] = "no_categorification"
    assert not campaign._historical_braided_scope_routing(disguised_nocat)

    original_canon_loader = campaign.L0_CANON.load_canon
    try:
        campaign.L0_CANON.load_canon = lambda _repo: (_ for _ in ()).throw(
            ValueError("released canon unavailable"))
        _rejects(
            lambda: campaign._canon_spec(campaign.REPO, "R1_001"),
            "the braided consumer bypassed the released canon")
    finally:
        campaign.L0_CANON.load_canon = original_canon_loader

    parent_only_result = {
        "output_authority": campaign.OUTPUT_AUTHORITY,
        "f_classes": [{
            "k": 1,
            "spec": "solved_F.json",
            "verdict": "PROVED",
            "detail": "exact parent",
        }],
        "braidings": [{
            "f_k": 1,
            "k": 1,
            "spec": "solved_FR.json",
            "verdict": "MTC_pseudounitary",
            "detail": "exact braided parent",
            "seconds": 0.0,
            "braided_gauge_class": 1,
            "braided_equivalence_orbit": 1,
            "pseudo_unitary": True,
            "spherical_structure": "PROVED",
            "ribbon_structure": "PROVED",
        }],
    }
    assert campaign._validate_parent_only_result_shape(parent_only_result)
    missing_authority = copy.deepcopy(parent_only_result)
    missing_authority.pop("output_authority")
    _rejects(
        lambda: campaign._validate_parent_only_result_shape(
            missing_authority),
        "a strict artifact without parent-only authority was admitted")
    hidden_f_child = copy.deepcopy(parent_only_result)
    hidden_f_child["f_classes"][0]["refinement_children"] = []
    _rejects(
        lambda: campaign._validate_parent_only_result_shape(hidden_f_child),
        "a refinement child entered through an open F-parent row")
    hidden_braided_child = copy.deepcopy(parent_only_result)
    hidden_braided_child["braidings"][0]["balanced_children"] = []
    _rejects(
        lambda: campaign._validate_parent_only_result_shape(
            hidden_braided_child),
        "a refinement child entered through an open braided-parent row")

    with tempfile.TemporaryDirectory() as temporary_root:
        spec_dir = os.path.join(temporary_root, "specs")
        os.mkdir(spec_dir)
        paths = []
        canon_state = campaign._load_canon_state(campaign.REPO)
        for target in manifest["targets"]:
            path = os.path.join(spec_dir, target["spec"])
            _write_json(path, campaign._canon_spec(
                campaign.REPO, target["ring"], canon_state=canon_state)[2])
            paths.append(path)
        assert len(paths) == 16
        assert paths == campaign.resolve_specs(MANIFEST, spec_dir)
        assert [os.path.basename(path) for path in paths] == [
            target["spec"] for target in manifest["targets"]]
        first_spec = json.load(open(paths[0]))
        assert first_spec["schema"] == "spec@v3"
        assert first_spec["indexing"] == "scalar@v1"
        assert first_spec["F"] == {} and first_spec["R"] == {}
        assert first_spec["cat"] == ""

        _write_json(os.path.join(spec_dir, "campaign_manifest.json"), {})
        _rejects(
            lambda: campaign.resolve_specs(MANIFEST, spec_dir),
            "an unrelated JSON file entered the exact launch partition")
        os.remove(os.path.join(spec_dir, "campaign_manifest.json"))

        tampered_spec = json.load(open(paths[0]))
        tampered_spec["cat"] = "historical-answer"
        _write_json(paths[0], tampered_spec)
        _rejects(
            lambda: campaign.resolve_specs(MANIFEST, spec_dir),
            "a historical-answer-tagged spec entered the blind campaign")
        _write_json(paths[0], first_spec)

        manifest_copy = copy.deepcopy(manifest)
        manifest_copy["historical_product_snapshot"][
            "fusion_parent_identity_sha256"] = "0" * 64
        tampered_manifest_path = os.path.join(
            temporary_root, "tampered_manifest.json")
        _write_json(tampered_manifest_path, manifest_copy)
        _rejects(
            lambda: campaign.load_manifest(tampered_manifest_path),
            "a stale historical product snapshot was admitted")

        manifest_copy = copy.deepcopy(manifest)
        manifest_copy["targets"].pop()
        _write_json(tampered_manifest_path, manifest_copy)
        _rejects(
            lambda: campaign.load_manifest(tampered_manifest_path),
            "an incomplete current-product target set was admitted")

        manifest_copy = copy.deepcopy(manifest)
        manifest_copy["scope"]["external_union_evaluated"] = True
        _write_json(tampered_manifest_path, manifest_copy)
        _rejects(
            lambda: campaign.load_manifest(tampered_manifest_path),
            "the product campaign was allowed to claim external-union evaluation")

        for field, false_value in (
                ("exact_value_contract", "spec@v2"),
                ("f_point_count_model", "scheme_length_only"),
                ("output_authority", "refinement_children")):
            manifest_copy = copy.deepcopy(manifest)
            manifest_copy["scientific_contract"][field] = false_value
            _write_json(tampered_manifest_path, manifest_copy)
            _rejects(
                lambda: campaign.load_manifest(tampered_manifest_path),
                "campaign admitted a false %s" % field)

    poisoned_environment = {
        "UNRELATED_KEEP": "yes",
        **{
            name: "external-source-poison"
            for name in campaign.EXTERNAL_SOURCE_ENVIRONMENT
        },
        **{
            name: "ambient-solver-poison"
            for name in campaign.SOLVER_CONTROL_ENVIRONMENT
        },
        **{
            name: "99"
            for name in campaign.THREAD_CONTROL_ENVIRONMENT
        },
    }
    child_environment = campaign.algorithm_environment(
        poisoned_environment,
        code_snapshot="a" * 40,
        threads_per_worker=2)
    assert child_environment["UNRELATED_KEEP"] == "yes"
    assert all(
        name not in child_environment
        for name in campaign.EXTERNAL_SOURCE_ENVIRONMENT)
    assert all(
        child_environment[name] == value
        for name, value in campaign.FROZEN_SOLVER_ENVIRONMENT.items())
    assert (
        child_environment["AUTOTQFT_C4_UNBOUNDED_FALLBACK"] == "1")
    assert all(
        child_environment[name] == "2"
        for name in campaign.THREAD_CONTROL_ENVIRONMENT)
    assert child_environment["AUTOTQFT_CODE_SNAPSHOT"] == "a" * 40
    assert all(
        name in campaign.FROZEN_SOLVER_ENVIRONMENT or
        name not in child_environment
        for name in campaign.SOLVER_CONTROL_ENVIRONMENT)

    # A new production Julia environment control cannot silently bypass the
    # scrub-and-freeze boundary.
    julia_paths = [
        os.path.join(campaign.REPO, "prototype", "jl", "ring_runner.jl"),
        *glob.glob(os.path.join(
            campaign.REPO, "prototype", "jl", "src", "*.jl")),
    ]
    production_controls = set()
    for path in julia_paths:
        production_controls.update(re.findall(
            r"AUTOTQFT_[A-Z0-9_]+", open(path).read()))
    allowed_controls = (
        campaign.SOLVER_CONTROL_ENVIRONMENT |
        # These two strings are output prefixes, not environment controls.
        {"AUTOTQFT_CODE_SNAPSHOT", "AUTOTQFT_PROGRESS", "AUTOTQFT_SINGULAR_PROGRESS"})
    assert production_controls <= allowed_controls, sorted(
        production_controls - allowed_controls)

    controls = {
        "ring_worker_count": 1,
        "threads_per_worker": 1,
        "operational_wall_time_seconds_per_ring": 0,
        "aggregate_worker_tree_memory_envelope_gb": 0,
        "ingest": False,
    }
    launch_identity = {"operational_controls": controls}
    summary = _summary(manifest, controls)
    assert len(campaign._validate_run_summary(
        summary, manifest, launch_identity)) == 16

    wrong_memory_record = copy.deepcopy(summary)
    wrong_memory_record[
        "aggregate_worker_tree_memory_envelope_gb"] = 8
    _rejects(
        lambda: campaign._validate_run_summary(
            wrong_memory_record, manifest, launch_identity),
        "the recorded memory envelope was allowed to differ from launch")

    unresolved_summary = copy.deepcopy(summary)
    unresolved_summary["rows"][0]["status"] = "TIMEOUT_BUDGET"
    unresolved_summary["counts"] = {
        "OK": len(summary["rows"]) - 1, "TIMEOUT_BUDGET": 1}
    _rejects(
        lambda: campaign._validate_run_summary(
            unresolved_summary, manifest, launch_identity),
        "a resource exit was admitted into whole-set closure")

    print(
        "braided_campaign_test: exact 16-ring target, blind specs, source "
        "firewall, semantic controls, and whole-set summary pass")


if __name__ == "__main__":
    main()
