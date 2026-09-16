"""Strict completeness-request and rank-one independent-replay regression.

This environment-dependent test reads a real retained result for an
N-only tensor-unit category, requires global F and braided completeness,
validates its original ``ring_result@v2``, and independently reconstructs every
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
from pathlib import Path
import shutil
import subprocess
import tempfile
from unittest.mock import patch

import db_schema
from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
import solver_verifier_proposal_adapters as ADAPTER


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIXTURE = Path(HERE) / "fixtures/rank_one_braided_replay"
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


def main():
    environment = os.environ.copy()
    original = {path.name: path.read_bytes() for path in FIXTURE.glob("*.json")}
    assert len(original) == 4
    with tempfile.TemporaryDirectory() as temporary:
        directory = Path(temporary) / "rank_one"
        shutil.copytree(FIXTURE, directory)
        result_path = str(directory / "ring_result.json")
        result = db_schema.validate_ring_result(json.loads(original["ring_result.json"]))
        assert result["env"]["global_f_coverage_requested"] is True
        assert result["env"]["global_f_completeness_requested"] is True
        assert result["env"]["global_braided_completeness_requested"] is True
        assert result["env"]["nocat_audit_requested"] is False
        quotient = result["f_completeness"]["quotient"]
        assert result["pipeline_status"] == "OK"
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
        assert replay["checks"]["parent_only_authority_bound"] is True
        assert replay["checks"]["f_parent_row_shapes_bound"] is True
        assert replay["checks"]["braided_parent_row_shapes_bound"] is True
        assert replay["checks"]["f_quotient_replayed"] is True
        assert replay["checks"]["joint_quotient_replayed"] is True
        assert "atlas_preferred_r4_projection_bound" not in replay["checks"]

        # Exercise the actual independent replayer's complete parent boundary,
        # not a second Python copy of its row-shape predicate.
        for mutation, failed_check in (
                ("missing_authority", "parent_only_authority_bound"),
                ("hidden_f_child", "f_parent_row_shapes_bound"),
                ("missing_f_field", "f_parent_row_shapes_bound"),
                ("hidden_braided_child", "braided_parent_row_shapes_bound"),
                ("missing_braided_field", "braided_parent_row_shapes_bound")):
            malformed = copy.deepcopy(result)
            if mutation == "missing_authority":
                malformed.pop("output_authority")
            else:
                row = malformed[
                    "f_classes" if "_f_" in mutation else "braidings"][0]
                if mutation.startswith("missing_"):
                    row.pop("spec")
                else:
                    row["refinement_children"] = []
            malformed_path = os.path.join(
                temporary, "rank_one", "ring_result_" + mutation + ".json")
            with open(malformed_path, "w", encoding="utf-8") as handle:
                json.dump(malformed, handle, sort_keys=True)
                handle.write("\n")
            malformed_replay = subprocess.run(
                [*_julia_base(), REPLAYER, malformed_path],
                cwd=ROOT, env=environment, check=False,
                capture_output=True, text=True)
            assert malformed_replay.returncode != 0
            malformed_result = json.loads(malformed_replay.stdout)
            assert malformed_result["replayed"] is False
            assert malformed_result["checks"][failed_check] is False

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
        def reject_supplied(specification):
            raw = CI.canonical_bytes(specification)
            reference = REFERENCE.build("supplied-not-n-only", "complete-exact-n-presentation@v1", raw)
            with patch("subprocess.Popen", side_effect=AssertionError("invalid request launched algebra")):
                for proposer in (ADAPTER.propose_scalar_fusion_children,
                                 ADAPTER.propose_scalar_fusion_atlas,
                                 ADAPTER.propose_scalar_fusion_empty):
                    try:
                        proposer(reference, raw, environment=environment)
                    except ADAPTER.ProposalAdapterRejected:
                        pass
                    else:
                        raise AssertionError("supplied F/F/R entered N-only completion")
        reject_supplied(semion)

        semion["ring"] = "R2_SUPPLIED_FULL_SEMION"
        semion["R"] = {
            "s|s|1": {
                "coeffs": [1, 0, 1],
                "root_order": "real_imag_lex_exact@v1",
                "root_index": 2,
            },
        }
        reject_supplied(semion)

    assert original == {path.name: path.read_bytes() for path in FIXTURE.glob("*.json")}
    print(
        "rank_one_braided_replay_test: original strict result/replayer and current supplied-"
        "data completeness-request guards pass")


if __name__ == "__main__":
    main()
