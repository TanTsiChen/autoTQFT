"""Exact manifest, window, and boundary-gate tests for product intake."""

import copy
import json
import os
import tempfile

import production_specs as PROD


def _must_fail(action):
    try:
        action()
    except Exception:  # the contract rejects schema and semantic mutations
        return
    raise AssertionError("off-contract production campaign was accepted")


def main():
    with tempfile.TemporaryDirectory(
            prefix="autotqft-production-specs-") as root:
        out = os.path.join(root, "candidate")
        manifest = PROD.emit(
            out, 1, "development_candidate")
        assert manifest["schema"] == "production-campaign@v2"
        assert manifest["authority"] == "development_candidate"
        assert manifest["scientific_window"] == {
            "categorical_rank_window_max": 1,
            "fusion_multiplicity_window_max": 1,
        }
        assert manifest["n_specs"] == 1
        assert not manifest["theory_boundary_disposition"]["ready"]
        assert len(
            manifest["theory_boundary_disposition"]["blockers"]) == 15
        assert "nocat_content_replay_and_remint_boundary" in (
            manifest["theory_boundary_disposition"]["blockers"])
        assert (
            "legacy_kb_positive_authority_and_spine_routing_boundary" in
            manifest["theory_boundary_disposition"]["blockers"])
        assert manifest["solver_environment"] == PROD.SOLVER_ENVIRONMENT
        assert manifest["thread_environment"] == PROD.THREAD_ENVIRONMENT
        PROD.validate_campaign_manifest(manifest)
        registry, _raw = PROD.BOUNDARY.load_registry()
        controls = {
            control
            for entry in registry["entries"]
            for control in entry["controls"]
        }
        ambient = {
            **{control: "ambient-poison" for control in controls},
            **{
                key: "configured-external-source"
                for key in PROD.EXTERNAL_SOURCE_ENVIRONMENT
            },
            **{
                key: "99"
                for key in PROD.THREAD_ENVIRONMENT
            },
            "AUTOTQFT_TEST_UNRELATED": "retained",
        }
        clean = PROD.campaign_environment(
            manifest, ambient, require_autonomous=False)
        assert all(
            clean[key] == value
            for key, value in PROD.SOLVER_ENVIRONMENT.items())
        assert all(
            clean[key] == value
            for key, value in PROD.THREAD_ENVIRONMENT.items())
        assert not (
            set(clean) & PROD.EXTERNAL_SOURCE_ENVIRONMENT)
        assert not (
            (set(clean) & controls) -
            set(PROD.SOLVER_ENVIRONMENT))
        assert clean["AUTOTQFT_TEST_UNRELATED"] == "retained"
        paths = PROD.validate_spec_directory(manifest, out)
        assert len(paths) == 1
        spec = json.load(open(paths[0], encoding="utf-8"))
        assert spec["schema"] == "spec@v3"
        assert spec["indexing"] == "scalar@v1"
        assert spec["cat"] == ""
        assert spec["F"] == {} and spec["R"] == {}
        _must_fail(lambda: PROD.validate_spec_directory(
            manifest, out, require_autonomous=True))

        full_rows, full_specs = PROD._build_specs(PROD.REPO, 7)
        expected_rank_counts = {1: 1, 2: 2, 3: 4, 4: 10,
                                5: 16, 6: 39, 7: 43}
        assert len(full_rows) == len(full_specs) == 115
        assert [row["order"] for row in full_rows] == list(range(1, 116))
        assert {row["ring"] for row in full_rows} == {
            "R%d_%03d" % (rank, position)
            for rank, count in expected_rank_counts.items()
            for position in range(1, count + 1)
        }
        assert {
            rank: sum(row["rank"] == rank for row in full_rows)
            for rank in expected_rank_counts
        } == expected_rank_counts
        assert len({row["spec_sha256"] for row in full_rows}) == 115

        original_canon_loader = PROD.L0_CANON.load_canon
        try:
            PROD.L0_CANON.load_canon = lambda _repo: (_ for _ in ()).throw(
                ValueError("released canon unavailable"))
            _must_fail(lambda: PROD._build_specs(PROD.REPO, 1))
        finally:
            PROD.L0_CANON.load_canon = original_canon_loader

        autonomous_out = os.path.join(root, "autonomous")
        _must_fail(lambda: PROD.emit(
            autonomous_out, 1, "autonomous_blind_product"))
        assert not os.path.exists(autonomous_out)

        mutations = []
        for field, value in (
                ("authority", "autonomous_blind_product"),
                ("n_specs", 0),
                ("policy", "changed"),
                ("ruleset", {}),
                ("solver_environment", {}),
                ("thread_environment", {}),
                ("rings", [])):
            mutated = copy.deepcopy(manifest)
            mutated[field] = value
            mutations.append(mutated)
        mutated = copy.deepcopy(manifest)
        mutated["scientific_window"]["fusion_multiplicity_window_max"] = 2
        mutations.append(mutated)
        mutated = copy.deepcopy(manifest)
        mutated["rings"][0]["order"] = 1.0
        mutations.append(mutated)
        mutated = copy.deepcopy(manifest)
        mutated["theory_boundary_disposition"]["entries"].pop()
        mutations.append(mutated)
        for mutated in mutations:
            _must_fail(lambda mutated=mutated:
                       PROD.validate_campaign_manifest(mutated))

        spec_path = paths[0]
        original = open(spec_path, "rb").read()
        with open(spec_path, "ab") as handle:
            handle.write(b" ")
        _must_fail(lambda: PROD.validate_spec_directory(manifest, out))
        with open(spec_path, "wb") as handle:
            handle.write(original)

        extra = os.path.join(out, "extra.json")
        with open(extra, "w", encoding="utf-8") as handle:
            json.dump({}, handle)
        _must_fail(lambda: PROD.validate_spec_directory(manifest, out))
        os.remove(extra)

        _must_fail(lambda: PROD.emit(
            out, 1, "development_candidate"))
        for invalid in (0, -1, True):
            _must_fail(lambda invalid=invalid:
                       PROD.build_manifest(
                           invalid, "development_candidate"))

    print(
        "production_specs_test: released-canon-only exact target set, spec "
        "bytes, scientific windows, ruleset, and boundary launch gate pass")


if __name__ == "__main__":
    main()
