"""Focused cross-language controls for independent L0 obstruction replay."""

import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

import jsonschema

import canonical_identity as CI
import category_l0_obstruction_partition_candidate as P


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RUNNER = HERE / "jl" / "l0_obstruction_independent_assurance.jl"
SCHEMA_PATH = (
    HERE / "schemas" /
    "category_l0_obstruction_independent_assurance_v1_candidate.schema.json")


def candidate_replay(rank):
    released = CI.loads_exact_json(
        (ROOT / "rings" / ("rings_rank%d.json" % rank)).read_text())
    source = released["replay"]
    replay = {
        "schema": P.REPLAY_SCHEMA,
        "plan_id": "L0PC2P-sha256-" + "1" * 64,
        "plan_sha256": "2" * 64,
        "code_snapshot": "3" * 40,
        "enumerator_ruleset": P.REPLAY_RULESET,
        "rank": rank,
        "fusion_multiplicity_window_max": 1,
        "replayed_subtrees": source["replayed_subtrees"],
        "accepted_ring_count": source["accepted_ring_count"],
        "accepted_ring_encoding": P.LEAF_ENCODING,
        "accepted_ring_list_sha256": source["accepted_ring_list_sha256"],
        "checks": dict(P._REPLAY_CHECKS),
        "candidate_replay_complete": True,
        "claim_grade": "NONAUTHORITATIVE_CANDIDATE_REPLAY",
        "authorities": dict(P._FALSE_REPLAY_AUTHORITIES),
        "rings": copy.deepcopy(source["rings"]),
    }
    return replay, CI.canonical_bytes(replay)


def run_julia(julia, replay_path, partition_path):
    environment = {
        "PATH": os.environ.get("PATH", ""),
        "LANG": "C",
        "LC_ALL": "C",
        "JULIA_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1",
        "OMP_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
        "BLIS_NUM_THREADS": "1",
        "VECLIB_MAXIMUM_THREADS": "1",
        "JULIA_LOAD_PATH": "@:@stdlib",
    }
    depot = os.environ.get("JULIA_DEPOT_PATH")
    if depot:
        environment["JULIA_DEPOT_PATH"] = depot
    return subprocess.run(
        [
            julia,
            "--startup-file=no",
            "--history-file=no",
            "--project=" + str(HERE / "jl"),
            str(RUNNER),
            str(replay_path),
            str(partition_path),
            "6" * 40,
        ],
        cwd=ROOT,
        env=environment,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


def rebind_partition(document):
    body_raw = CI.canonical_bytes(document["body"])
    document["partition_id"] = P.ID_PREFIX + hashlib.sha256(
        body_raw).hexdigest()
    return CI.canonical_bytes(document)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-julia", action="store_true")
    args = parser.parse_args(argv)
    schema = json.loads(SCHEMA_PATH.read_text())
    jsonschema.Draft202012Validator.check_schema(schema)
    assert schema["additionalProperties"] is False
    assert RUNNER.is_file()
    module = HERE / "jl" / "src" / "L0ObstructionIndependentAssurance.jl"
    text = module.read_text()
    assert "Verify.perron_dims" in text
    assert "Nemo.minpoly" in text
    assert '"solver_skip_qualified" => false' in text
    if not args.run_julia:
        print("category L0 independent obstruction assurance: UNRUN (default)")
        return

    julia = os.environ.get("JULIA_BIN", "").strip()
    if not julia or not Path(julia).is_file():
        raise ValueError("--run-julia requires JULIA_BIN as an exact file")
    replay, replay_raw = candidate_replay(4)
    partition = P.build_partition(
        replay, replay_raw, code_snapshot="4" * 40, target="braided")
    partition_raw = CI.canonical_bytes(partition)
    with tempfile.TemporaryDirectory() as temporary:
        temporary = Path(temporary)
        replay_path = temporary / "replay.json"
        partition_path = temporary / "partition.json"
        replay_path.write_bytes(replay_raw)
        partition_path.write_bytes(partition_raw)
        completed = run_julia(julia, replay_path, partition_path)
        if completed.returncode != 0:
            raise AssertionError(completed.stderr.decode("utf-8", "replace"))
        result = CI.loads_exact_json(completed.stdout.decode("utf-8"))
        assert CI.canonical_bytes(result) == completed.stdout
        jsonschema.validate(result, schema)
        assert result["body"]["totals"] == {
            "exact_negative_candidate_count": 1,
            "undecided_by_cheap_obstructions_count": 9,
            "unresolved_count": 0,
            "d_number_decision_count": 10,
        }
        assert result["body"]["ring_count"] == 10
        assert len(result["body"]["source_bindings"]) == 16
        assert result["body"]["boundary"] == {
            "independent_implementation": True,
            "independent_language": "Julia",
            "independent_exact_algebra_engine": "Nemo-QQBar",
            "candidate_activated": False,
            "solver_skip_qualified": False,
            "complete_search_partition_claimed": False,
        }
        assert all(
            value is False
            for value in result["body"]["authorities"].values())
        assert all(
            row["primary_independent_class_equal"] is True and
            row["primary_independent_conditions_equal"] is True
            for row in result["body"]["rows"])
        assert result["body"]["target"] == "braided"
        fusion_partition = P.build_partition(
            replay, replay_raw, code_snapshot="4" * 40, target="fusion")
        partition_path.write_bytes(CI.canonical_bytes(fusion_partition))
        fusion_run = run_julia(julia, replay_path, partition_path)
        assert fusion_run.returncode == 0, fusion_run.stderr.decode()
        fusion_result = CI.loads_exact_json(fusion_run.stdout.decode())
        jsonschema.validate(fusion_result, schema)
        assert fusion_result["body"]["target"] == "fusion"
        assert fusion_result["body"]["totals"] == result["body"]["totals"]
        retagged = copy.deepcopy(partition)
        retagged["body"]["target"] = "fusion"
        partition_path.write_bytes(rebind_partition(retagged))
        retagged_run = run_julia(julia, replay_path, partition_path)
        assert retagged_run.returncode != 0
        assert retagged_run.stdout == b""
        malformed = copy.deepcopy(result)
        malformed["body"]["rank"] = True
        try:
            jsonschema.validate(malformed, schema)
        except jsonschema.ValidationError:
            pass
        else:
            raise AssertionError("strict schema accepted bool-as-int rank")

        forged = copy.deepcopy(partition)
        negative = next(
            row for row in forged["body"]["rows"]
            if row["partition_class"] == P.EXACT_NEGATIVE)
        obstruction = CI.loads_exact_json(negative["obstruction_result_json"])
        condition = next(
            row for row in obstruction["conditions"]
            if row["name"] == "fpdim_is_d_number")
        condition["certificate"]["minimal_polynomial_coefficients"][1] += 1
        forged_result = CI.canonical_bytes(obstruction)
        negative["obstruction_result_json"] = forged_result.decode("utf-8")
        negative["obstruction_result_byte_count"] = len(forged_result)
        negative["obstruction_result_sha256"] = hashlib.sha256(
            forged_result).hexdigest()
        partition_path.write_bytes(rebind_partition(forged))
        rejected = run_julia(julia, replay_path, partition_path)
        assert rejected.returncode != 0
        assert rejected.stdout == b""

        replay_path.write_bytes(replay_raw)
        forged_source = copy.deepcopy(partition)
        forged_source["body"]["source_bindings"][0]["sha256"] = "0" * 64
        partition_path.write_bytes(rebind_partition(forged_source))
        rejected = run_julia(julia, replay_path, partition_path)
        assert rejected.returncode != 0
        assert rejected.stdout == b""

        forged_replay = copy.deepcopy(replay)
        forged_replay["authorities"]["scientific_authority"] = True
        forged_replay_raw = CI.canonical_bytes(forged_replay)
        replay_path.write_bytes(forged_replay_raw)
        forged_join = copy.deepcopy(partition)
        input_binding = forged_join["body"]["input_replay"]
        input_binding["sha256"] = hashlib.sha256(
            forged_replay_raw).hexdigest()
        input_binding["byte_count"] = len(forged_replay_raw)
        partition_path.write_bytes(rebind_partition(forged_join))
        rejected = run_julia(julia, replay_path, partition_path)
        assert rejected.returncode != 0
        assert rejected.stdout == b""

    print("category L0 independent obstruction assurance: PASS")


if __name__ == "__main__":
    main()
