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
            manifest["theory_boundary_disposition"]["blockers"]) == 14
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
        "production_specs_test: exact own-canon target set, spec bytes, "
        "scientific windows, ruleset, and boundary launch gate pass")


if __name__ == "__main__":
    main()
