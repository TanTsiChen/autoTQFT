"""Strict completeness-request and rank-one independent-replay regression.

This environment-dependent test launches the Manifest-pinned Julia runner on
an N-only tensor-unit category, requires global F and braided completeness,
validates the emitted ``ring_result@v2``, and independently reconstructs every
F/R and quotient claim.  It guards the non-atlas F-quotient membership seam:
a certified quotient must persist its exhaustive Aut(N) witnesses and replay.
It also proves that supplied F or F/R data cannot satisfy a request to
enumerate every F-equivalence class.

Run through the permanent repository environment:

    "$AUTOTQFT_PYTHON" prototype/rank_one_braided_replay_test.py
"""

import copy
import json
import os
import subprocess
import tempfile

import braided_campaign
import db_schema


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RUNNER = os.path.join(HERE, "jl", "ring_runner.jl")
REPLAYER = os.path.join(HERE, "jl", "braided_result_replay.jl")


def _all_true(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, dict):
        return bool(value) and all(_all_true(item) for item in value.values())
    return False


def _julia_base():
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT must be set by "
            ".autotqft/env.local")
    return [
        julia,
        "--startup-file=no",
        "--history-file=no",
        "--project=" + project,
    ]


def _run_runner(specification, directory, environment):
    os.makedirs(directory)
    spec_path = os.path.join(directory, "input.json")
    with open(spec_path, "w", encoding="utf-8") as handle:
        json.dump(specification, handle, sort_keys=True)
        handle.write("\n")
    subprocess.run(
        [*_julia_base(), RUNNER, spec_path, directory],
        cwd=ROOT,
        env=environment,
        check=True,
        capture_output=True,
        text=True,
    )
    result_path = os.path.join(directory, "ring_result.json")
    result = db_schema.validate_ring_result(
        json.load(open(result_path, encoding="utf-8")))
    return result_path, result


def main():
    exact_rank_one = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "R1_STRICT_REPLAY",
        "cat": "",
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }
    environment = os.environ.copy()
    environment.update({
        "AUTOTQFT_GLOBAL_F_COVERAGE": "1",
        "AUTOTQFT_GLOBAL_F_COMPLETENESS": "1",
        "AUTOTQFT_F_COVERAGE_ROUTE": "full_ideal_atlas",
        "AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS": "1",
        "AUTOTQFT_NOCAT_AUDIT": "0",
        "AUTOTQFT_C4_UNBOUNDED_FALLBACK": "1",
    })

    with tempfile.TemporaryDirectory() as temporary:
        result_path, result = _run_runner(
            exact_rank_one,
            os.path.join(temporary, "rank_one"),
            environment)
        quotient = result["f_completeness"]["quotient"]
        assert result["pipeline_status"] == "OK"
        braided_campaign._validate_parent_only_result_shape(result)
        assert result["f_completeness"]["certified"] is True
        assert quotient["certified"] is True
        assert quotient["membership_witnesses"]
        assert quotient["membership_replay"]["replayed"] is True
        assert quotient["membership_replay"]["checks"][
            "complete_f_key_universe"] is True
        joint_replay = result["braided_completeness"]["quotient"][
            "membership_replay"]
        assert joint_replay["replayed"] is True
        assert joint_replay["checks"][
            "complete_joint_key_universe"] is True

        replay_run = subprocess.run(
            [*_julia_base(), REPLAYER, result_path],
            cwd=ROOT,
            env=environment,
            check=False,
            capture_output=True,
            text=True,
        )
        if replay_run.returncode != 0:
            raise AssertionError(
                "strict rank-one replay failed: %s" %
                (replay_run.stdout or replay_run.stderr).strip())
        replay = json.loads(replay_run.stdout)
        assert replay["schema"] == "braided-result-replay@v1"
        assert replay["replayed"] is True
        assert _all_true(replay["checks"])
        assert replay["checks"]["f_quotient_replayed"] is True
        assert replay["checks"]["joint_quotient_replayed"] is True
        assert "atlas_preferred_r4_projection_bound" not in replay["checks"]

        hidden_child = copy.deepcopy(result)
        hidden_child["braidings"][0]["refinement_children"] = []
        hidden_child_path = os.path.join(
            temporary, "rank_one", "ring_result_hidden_child.json")
        with open(hidden_child_path, "w", encoding="utf-8") as handle:
            json.dump(hidden_child, handle, sort_keys=True)
            handle.write("\n")
        hidden_child_replay = subprocess.run(
            [*_julia_base(), REPLAYER, hidden_child_path],
            cwd=ROOT,
            env=environment,
            check=False,
            capture_output=True,
            text=True,
        )
        assert hidden_child_replay.returncode != 0
        hidden_child_result = json.loads(hidden_child_replay.stdout)
        assert hidden_child_result["replayed"] is False
        assert (
            hidden_child_result["checks"][
                "braided_parent_row_shapes_bound"] is False)

        partial_r4 = copy.deepcopy(result)
        partial_r4["r4"]["route"] = "full_ideal_atlas_preferred_chart"
        partial_r4_path = os.path.join(
            temporary, "rank_one", "ring_result_partial_r4.json")
        with open(partial_r4_path, "w", encoding="utf-8") as handle:
            json.dump(partial_r4, handle, sort_keys=True)
            handle.write("\n")
        partial_r4_replay = subprocess.run(
            [*_julia_base(), REPLAYER, partial_r4_path],
            cwd=ROOT,
            env=environment,
            check=False,
            capture_output=True,
            text=True,
        )
        assert partial_r4_replay.returncode != 0
        partial_r4_result = json.loads(partial_r4_replay.stdout)
        assert partial_r4_result["replayed"] is False
        assert partial_r4_result["checks"][
            "atlas_preferred_r4_projection_bound"] is False

        semion = {
            "schema": "spec@v3",
            "indexing": "scalar@v1",
            "ring": "R2_SUPPLIED_SEMION",
            "cat": "supplied",
            "labels": ["1", "s"],
            "unit": "1",
            "N": [
                ["1", "1", "1", 1],
                ["1", "s", "s", 1],
                ["s", "1", "s", 1],
                ["s", "s", "1", 1],
            ],
            "F": {
                "s|s|s|s|1|1": {"rat": [-1, 1]},
            },
            "R": {},
            "unrecognised": [],
            "multiplicity_free": True,
        }
        supplied_environment = environment.copy()
        supplied_environment.update({
            "AUTOTQFT_GLOBAL_F_COVERAGE": "0",
            "AUTOTQFT_GLOBAL_F_COMPLETENESS": "1",
            "AUTOTQFT_F_COVERAGE_ROUTE": "auto",
            "AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS": "0",
        })
        _, supplied_f_result = _run_runner(
            semion,
            os.path.join(temporary, "supplied_f"),
            supplied_environment)
        assert supplied_f_result["pentagon"]["status"] == "F_PRESENT"
        assert supplied_f_result["pipeline_status"] == "UNRESOLVED"
        assert "f_completeness" not in supplied_f_result

        semion["ring"] = "R2_SUPPLIED_FULL_SEMION"
        semion["R"] = {
            "s|s|1": {
                "coeffs": [1, 0, 1],
                "root_order": "real_imag_lex_exact@v1",
                "root_index": 2,
            },
        }
        _, supplied_full_result = _run_runner(
            semion,
            os.path.join(temporary, "supplied_full"),
            supplied_environment)
        assert supplied_full_result["pentagon"]["status"] == "FULL_DATA"
        assert supplied_full_result["pipeline_status"] == "UNRESOLVED"
        assert "f_completeness" not in supplied_full_result

    print(
        "rank_one_braided_replay_test: strict producer/replayer and supplied-"
        "data completeness-request guards pass")


if __name__ == "__main__":
    main()
