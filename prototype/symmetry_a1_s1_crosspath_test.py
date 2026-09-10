"""Fresh replay and scope controls for the released A1 cross-path."""

import copy
import os
from unittest import mock

import jsonschema

import canonical_identity as CI
import db_schema
import kb_identity_v2 as K2
import symmetry_a1_s1_crosspath as CROSSPATH


def rejects(function, label, contains=None):
    try:
        function()
    except (ValueError, jsonschema.ValidationError) as exc:
        if contains is not None:
            assert contains in str(exc), (label, exc)
        return
    raise AssertionError("invalid cross-path state accepted: " + label)


def main():
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    manifest, _manifest_raw = CROSSPATH._manifest(repo)
    release_root = os.path.join(repo, *CROSSPATH.RELEASE_ROOT_RELATIVE.split("/"))
    original_bytes = CROSSPATH._tree_rows(release_root)

    # The solve manifest selects an N-only L0 leaf and a symmetry coordinate;
    # it contains no expected F/R table or target spine identity.
    assert set(manifest["category_target"]) == {
        "ring", "categorical_rank", "canon_position", "canon_manifest",
        "canon_rank_file", "accepted_ring_list_sha256",
        "based_ring_identity_id",
    }
    assert manifest["phase_contract"] == CROSSPATH.EXPECTED_PHASE_CONTRACT
    assert manifest["claim_boundaries"] == (
        CROSSPATH.EXPECTED_CLAIM_BOUNDARIES)
    assert manifest["phase_contract"]["solve_reads_symmetry_release"] is False

    release, replay = CROSSPATH.validate_promoted_release(repo=repo)
    assert release["claim_grade"] == CROSSPATH.CLAIM_GRADE
    assert replay["claim_grade"] == CROSSPATH.CLAIM_GRADE
    assert release["scientific_projection_sha256"] == (
        "7c56d4b6c849ff532cd0635ead11a33debd84a1bb6d81fac442f13e6a9a2ddb7")
    assert replay["scientific_projection_sha256"] == (
        release["scientific_projection_sha256"])

    category = replay["category_phase"]
    assert category["f_raw_solution_count"] == 2
    assert category["f_equivalence_orbit_count"] == 2
    assert category["braided_raw_solution_count"] == 4
    assert category["joint_f_r_equivalence_orbit_count"] == 4
    assert category["global_f_completeness_certified"] is True
    assert category["global_braided_completeness_certified"] is True
    assert category["independent_replay"]["replayed"] is True
    assert CROSSPATH.BRAIDED._all_true(
        category["independent_replay"]["checks"])
    assert "atlas_preferred_r4_projection_bound" not in (
        category["independent_replay"]["checks"])

    rows = replay["category_presentations"]
    assert [row["pair_ordinal"] for row in rows] == [1, 2, 3, 4]
    assert [row["exact_f_identity_match"] for row in rows] == [
        False, False, True, True]
    assert [row["exact_joint_f_r_identity_match"] for row in rows] == [
        False, False, False, True]
    assert replay["unique_exact_joint_f_r_match_pair_ordinal"] == 4
    assert len({
        row["ordinary_spine_integration"]["r_spine_identity"]["id"]
        for row in rows}) == 4
    for row in rows:
        K2.validate_spine_identity(
            row["ordinary_spine_integration"]["f_spine_identity"],
            expected_level="F")
        K2.validate_spine_identity(
            row["ordinary_spine_integration"]["r_spine_identity"],
            expected_level="R")

    symmetry = replay["symmetry_phase"]
    K2.validate_based_ring_identity(symmetry["based_ring_identity"])
    target_f = symmetry["ordinary_spine_integration"]["f_spine_identity"]
    target_r = symmetry["ordinary_spine_integration"]["r_spine_identity"]
    assert CI.compare_identity_for_write(
        rows[3]["ordinary_spine_integration"]["f_spine_identity"], target_f)
    assert CI.compare_identity_for_write(
        rows[3]["ordinary_spine_integration"]["r_spine_identity"], target_r)
    assert replay["claim_boundaries"] == (
        CROSSPATH.EXPECTED_CLAIM_BOUNDARIES)

    evidence_root = os.path.join(
        repo, *CROSSPATH.RELEASE_ROOT_RELATIVE.split("/"), "evidence")
    run, _run_raw = CROSSPATH._exact_json_file(
        os.path.join(evidence_root, CROSSPATH.RUN_FILE),
        "test cross-path run", require_canonical=True)
    spec = db_schema.load_scalar_spec(os.path.join(
        evidence_root, CROSSPATH.CATEGORY_ROOT, "R2_001.json"))
    result, _result_raw = CROSSPATH._json_file(os.path.join(
        evidence_root, CROSSPATH.CATEGORY_ROOT, "R2_001",
        "ring_result.json"), "test cross-path ring result")
    CROSSPATH._validate_strict_result(result, spec, run["code_snapshot"])
    weakened_f = copy.deepcopy(result)
    weakened_f["f_completeness"]["certified"] = False
    rejects(
        lambda: CROSSPATH._validate_strict_result(
            weakened_f, spec, run["code_snapshot"]),
        "global F completeness removed",
        "overall F completeness")
    weakened_braided = copy.deepcopy(result)
    weakened_braided["braided_completeness"]["certified"] = False
    rejects(
        lambda: CROSSPATH._validate_strict_result(
            weakened_braided, spec, run["code_snapshot"]),
        "global braided completeness removed",
        "global braided completeness")
    wrong_snapshot = copy.deepcopy(result)
    wrong_snapshot["source"]["git_sha"] = "0" * 40
    rejects(
        lambda: CROSSPATH._validate_strict_result(
            wrong_snapshot, spec, run["code_snapshot"]),
        "category result rebound to another code snapshot",
        "strict global F/R authority")
    rejects(
        lambda: CROSSPATH._unique_json_object([
            ("claim", True), ("claim", False)]),
        "duplicate evidence key collapsed",
        "duplicate JSON key")

    # Completed evidence does not need a fixed fresh producer or today's
    # source hash. The explicit non-algebra read retains every original join.
    with mock.patch.object(CROSSPATH.BRAIDED, "_replay_result",
                           side_effect=AssertionError("unexpected fresh algebra")):
        loaded = CROSSPATH._load_category_phase(evidence_root, fresh_replay=False, repo=repo)
    assert loaded[1] == run and loaded[2] == spec and loaded[3] == result
    source_path = os.path.join(evidence_root, CROSSPATH.CATEGORY_ROOT, "R2_001.json")
    original_reader = CROSSPATH._file_bytes
    def corrupted(path, label):
        raw = original_reader(path, label)
        return raw + b"\n" if path == source_path else raw
    with mock.patch.object(CROSSPATH, "_file_bytes", side_effect=corrupted):
        rejects(lambda: CROSSPATH._load_category_phase(evidence_root, fresh_replay=False, repo=repo),
                "changed completed source", "artifact digest differs")
    for name in ("solve_category", "compare_category_to_symmetry", "promote_campaign",
                 "_install_bytes", "_write_document", "_clean_snapshot"):
        assert not hasattr(CROSSPATH, name)
    assert CROSSPATH._tree_rows(release_root) == original_bytes

    print(
        "symmetry A1 S1 cross-path test: PASS "
        "(2 F orbits, 4 joint F/R orbits, unique pair 4)")


if __name__ == "__main__":
    main()
