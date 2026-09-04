"""Whole-set barrier regression for the two-phase C4 NOCAT re-certification campaign."""
import hashlib
import copy
import json
import os
import tempfile

import nocat_recert as NR
from db_schema_test import _ring_result_empty


def _write(path, doc):
    with open(path, "w") as fh:
        json.dump(doc, fh, sort_keys=True)


def main():
    with tempfile.TemporaryDirectory() as td:
        specdir = os.path.join(td, "specs")
        rundir = os.path.join(td, "run")
        ringdir = os.path.join(rundir, "R4_999")
        proofdir = os.path.join(ringdir, "nocat")
        for path in (specdir, proofdir):
            os.makedirs(path)

        spec = {
            "schema": "spec@v1", "ring": "R4_999", "cat": "candidate",
            "labels": ["1", "a", "b", "c"], "unit": "1", "N": [],
            "F": {}, "R": {}, "unrecognised": [], "multiplicity_free": True,
        }
        spec_name = "0001_R4_999.json"
        _write(os.path.join(specdir, spec_name), spec)
        payload_sha = NR._payload_sha(NR._n_object(spec))
        manifest = {
            "schema": NR.SCHEMA, "id": "test", "ruling": "test",
            "ruleset": "autotqft-rules@0.2",
            "execution": {
                "budget_seconds": 60, "jobs": 1,
                "threads_per_worker": 1,
                "mem_envelope_gb": 1, "ingest": False,
                "resource_policy": dict(NR.RESOURCE_POLICY),
                "algorithm": {
                    "pentagon_engine": "singular",
                    "pentagon_presolve": True,
                    "presolve_m1_units": True,
                    "presolve_budget_seconds": 10,
                    "presolve_max_pops": 1024,
                    "presolve_fallback_max_pops": 2048,
                    "c4_certificate_first": True,
                    "c4_gauge_basis": "cost_aware",
                    "c4_candidate_search": "adaptive_term_count",
                    "c4_candidate_window": 2048,
                    "c4_candidate_window_min_generators": 32768,
                    "c4_bounded_gb": "std",
                    "c4_bounded_stage_budget_seconds": 20,
                    "c4_slice_degree_bounds": [2, 3, 4, 6, 8],
                    "c4_strata_degree_bounds": [2, 3, 4, 6, 8],
                    "c4_strata_gauge": "m1_basis",
                    "c4_strata_cover": "product_then_pivots",
                    "c4_generator_core": "term_count_geometric_prefix",
                    "c4_generator_core_threshold": 4096,
                    "c4_witness_smax": 16,
                    "c4_unbounded_fallback": True,
                    "c4_toric_full_determinant": True,
                    "c4_toric_max_branch_variables": 12,
                    "stop_after_fusion_counterexample": True,
                },
            },
            "rings": [{
                "ring": "R4_999", "spec": spec_name,
                "payload_sha256": payload_sha,
            }],
            "invalidated_targets": [],
        }
        manifest_path = os.path.join(td, "manifest.json")
        _write(manifest_path, manifest)
        test_kb = os.path.join(td, "kb")
        assert NR.resolve_specs(
            manifest_path, specdir, kb_dir=test_kb, repo=td) == [
            os.path.join(specdir, spec_name)
        ]
        watchdogs_off = copy.deepcopy(manifest)
        watchdogs_off["execution"]["budget_seconds"] = 0
        watchdogs_off["execution"]["mem_envelope_gb"] = 0
        watchdogs_off["execution"]["algorithm"][
            "presolve_budget_seconds"] = 0
        watchdogs_off["execution"]["algorithm"]["presolve_max_pops"] = 0
        watchdogs_off["execution"]["algorithm"][
            "presolve_fallback_max_pops"] = 0
        watchdogs_off["execution"]["algorithm"][
            "c4_bounded_stage_budget_seconds"] = 0
        _write(manifest_path, watchdogs_off)
        assert NR.resolve_specs(
            manifest_path, specdir, kb_dir=test_kb, repo=td) == [
            os.path.join(specdir, spec_name)
        ]
        _write(manifest_path, manifest)
        spec["F"] = {"1|1|1|1|1|1": {"rat": [1, 1]}}
        _write(os.path.join(specdir, spec_name), spec)
        try:
            NR.resolve_specs(
                manifest_path, specdir, kb_dir=test_kb, repo=td)
        except ValueError as exc:
            assert "N-only" in str(exc)
        else:
            raise AssertionError("C4 manifest admitted a supplied F-table")
        spec["F"] = {}
        _write(os.path.join(specdir, spec_name), spec)
        algorithm = manifest["execution"]["algorithm"]
        env = NR.algorithm_environment({
            "KEEP_ME": "yes",
            "AUTOTQFT_PENTAGON_ENGINE": "ambient-engine",
            "AUTOTQFT_PRESOLVE_STATS_ONLY": "1",
            "AUTOTQFT_PRESOLVE_COMPONENTS": "1",
            "AUTOTQFT_PRESOLVE_MAX_POPS": "1",
            "AUTOTQFT_PRESOLVE_FALLBACK_MAX_POPS": "1",
            "AUTOTQFT_C4_CERTIFICATE_FIRST": "0",
            "AUTOTQFT_C4_GAUGE_BASIS": "default",
            "AUTOTQFT_C4_GAUGE_COMPLEMENT": "3,7",
            "AUTOTQFT_C4_CANDIDATE_SEARCH": "ambient",
            "AUTOTQFT_C4_CANDIDATE_WINDOW": "1",
            "AUTOTQFT_C4_CANDIDATE_WINDOW_MIN_GENERATORS": "1",
            "AUTOTQFT_C4_BOUNDED_GB": "slimgb",
            "AUTOTQFT_C4_BOUNDED_STAGE_BUDGET": "9999",
            "AUTOTQFT_C4_STRATA_GAUGE": "none",
            "AUTOTQFT_C4_STRATA_COVER": "per_pivot",
            "AUTOTQFT_C4_GENERATOR_CORE": "ambient",
            "AUTOTQFT_C4_GENERATOR_CORE_THRESHOLD": "1",
            "AUTOTQFT_C4_UNBOUNDED_FALLBACK": "1",
            "AUTOTQFT_C4_EXACT_GB": "ambient",
            "AUTOTQFT_C4_EXACT_PROBE_BUDGET": "1",
            "AUTOTQFT_C4_TORIC_EXACT_PROBE_BUDGET": "1",
            "AUTOTQFT_C4_TORIC_FULL_DETERMINANT": "0",
            "AUTOTQFT_C4_TORIC_MAX_BRANCH_VARIABLES": "1",
            "AUTOTQFT_NOCAT_AUDIT": "0",
            "JULIA_NUM_THREADS": "auto",
            "OPENBLAS_NUM_THREADS": "8",
            "OMP_NUM_THREADS": "8",
        }, algorithm)
        assert env["KEEP_ME"] == "yes"
        assert env["AUTOTQFT_PENTAGON_ENGINE"] == "singular"
        assert env["AUTOTQFT_PENTAGON_PRESOLVE"] == "1"
        assert env["AUTOTQFT_PRESOLVE_UNITS"] == "1"
        assert env["AUTOTQFT_PRESOLVE_MAX_POPS"] == "1024"
        assert env["AUTOTQFT_PRESOLVE_FALLBACK_MAX_POPS"] == "2048"
        assert env["AUTOTQFT_C4_CERTIFICATE_FIRST"] == "1"
        assert env["AUTOTQFT_C4_GAUGE_BASIS"] == "cost_aware"
        assert "AUTOTQFT_C4_GAUGE_COMPLEMENT" not in env
        assert env["AUTOTQFT_C4_CANDIDATE_SEARCH"] == "adaptive_term_count"
        assert env["AUTOTQFT_C4_CANDIDATE_WINDOW"] == "2048"
        assert env["AUTOTQFT_C4_CANDIDATE_WINDOW_MIN_GENERATORS"] == "32768"
        assert env["AUTOTQFT_C4_BOUNDED_GB"] == "std"
        assert env["AUTOTQFT_C4_BOUNDED_STAGE_BUDGET"] == "20"
        assert env["AUTOTQFT_C4_SLICE_DEGREE_BOUNDS"] == "2,3,4,6,8"
        assert env["AUTOTQFT_C4_STRATA_GAUGE"] == "m1_basis"
        assert env["AUTOTQFT_C4_STRATA_COVER"] == "product_then_pivots"
        assert env["AUTOTQFT_C4_GENERATOR_CORE"] == "term_count_geometric_prefix"
        assert env["AUTOTQFT_C4_GENERATOR_CORE_THRESHOLD"] == "4096"
        assert env["AUTOTQFT_C4_UNBOUNDED_FALLBACK"] == "1"
        assert "AUTOTQFT_C4_EXACT_GB" not in env
        assert "AUTOTQFT_C4_EXACT_PROBE_BUDGET" not in env
        assert "AUTOTQFT_C4_TORIC_EXACT_PROBE_BUDGET" not in env
        assert env["AUTOTQFT_C4_TORIC_FULL_DETERMINANT"] == "1"
        assert env["AUTOTQFT_C4_TORIC_MAX_BRANCH_VARIABLES"] == "12"
        assert env["AUTOTQFT_NOCAT_AUDIT"] == "1"
        assert "AUTOTQFT_PRESOLVE_STATS_ONLY" not in env
        assert "AUTOTQFT_PRESOLVE_COMPONENTS" not in env
        for key in NR.NOCAT_THREAD_ENV:
            assert env[key] == "1"

        command, command_env = NR.campaign_invocation(
            manifest_path, specdir, os.path.join(td, "campaign-run"),
            env={"KEEP_ME": "yes"}, python="/python",
            kb_dir=test_kb, repo=td)
        assert command[:2] == [
            "/python", os.path.join(os.path.dirname(NR.__file__), "ring_pipeline.py")]
        assert command[2:9] == [
            "--run", os.path.join(td, "campaign-run"),
            "--jobs", "1", "--budget", "60", "--no-ingest"]
        assert command[9:11] == ["--mem-envelope-gb", "1"]
        assert command[11:] == [os.path.join(specdir, spec_name)]
        assert command_env["KEEP_ME"] == "yes"
        assert command_env["AUTOTQFT_PENTAGON_ENGINE"] == "singular"
        assert command_env["JULIA_NUM_THREADS"] == "1"

        witness_path = os.path.join(proofdir, "slice_empty.json")
        with open(witness_path, "wb") as fh:
            fh.write(b"whole-set replay witness\n")
        result = _ring_result_empty()
        result["pentagon"]["proof"]["slice"]["witness"]["sha256"] = hashlib.sha256(
            open(witness_path, "rb").read()).hexdigest()
        _write(os.path.join(ringdir, "ring_result.json"), result)
        summary = {
            "schema": "ring_pipeline_run@v1", "n_specs": 1,
            "counts": {"EMPTY": 1},
            "rows": [{"spec": spec_name, "status": "EMPTY"}],
        }
        _write(os.path.join(rundir, "run_summary.json"), summary)
        rows = NR.validate_run(
            manifest_path, rundir, kb_dir=test_kb, repo=td)
        assert len(rows) == 1 and rows[0][0] == "R4_999"

        release_calls = []
        original_release = NR.kb_ingest.release_c4_ruleset
        NR.kb_ingest.release_c4_ruleset = lambda: release_calls.append(True)
        try:
            try:
                NR.harvest(manifest_path, rundir, check_only=False)
            except NR.kb_ingest.NativeIngestNoIndependentNocatReplay:
                pass
            else:
                raise AssertionError(
                    "producer witness bindings upgraded the NOCAT KB")
        finally:
            NR.kb_ingest.release_c4_ruleset = original_release
        assert release_calls == []

        summary["rows"].append({"spec": spec_name, "status": "EMPTY"})
        _write(os.path.join(rundir, "run_summary.json"), summary)
        try:
            NR.validate_run(
                manifest_path, rundir, kb_dir=test_kb, repo=td)
        except ValueError as exc:
            assert "exact spec partition" in str(exc)
        else:
            raise AssertionError("duplicate campaign summary row crossed the whole-set barrier")
    print("nocat_recert_test: exact producer-evidence audit and no-harvest boundary pass")


if __name__ == "__main__":
    main()
