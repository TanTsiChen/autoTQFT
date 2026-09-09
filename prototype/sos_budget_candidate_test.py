"""SOS-only budget controls: real processes and complete retained certificates."""
from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
import copy
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

import lattice_numerics_energy_bound_bridge_candidate as BR
import lattice_numerics_energy_bound_bridge_candidate_test as BT
import pauli_hamiltonian_candidate as PH
import sdp_ground_energy_candidate as SDP
import sos_budget_candidate as B
import sos_dmrg_comparison_candidate as C


def rejected(call):
    try:
        call()
    except (ValueError, BR.EnergyBoundBridgeRejected):
        return
    raise AssertionError("invalid budget or artifact accepted")


def _model():
    return PH.make_hamiltonian(["a"], [(1, "X"), (1, "Z")],
                               family="budget-control", geometry={}, boundary="open", parameters={})


def _process_controls(root):
    # A real process group includes a child that outlives its parent on a
    # naive Popen.kill(). Both must stop at the declared time boundary.
    marker = root / "descendant.txt"
    code = ("import subprocess,sys,time; from pathlib import Path; "
            "p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(60)']); "
            "Path(sys.argv[1]).write_text(str(p.pid)); time.sleep(60)")
    process = subprocess.Popen([sys.executable, "-c", code, str(marker)], start_new_session=True)
    try:
        ready = time.monotonic() + 5
        while not marker.exists() and time.monotonic() < ready:
            time.sleep(0.01)
        assert marker.exists()
        started = time.monotonic()
        outcome = B._watch_process(process, started + 0.25, 1024**3, lambda: None)
        assert outcome["stop_reason"] == "TIME_LIMIT" and process.returncode != 0
        assert time.monotonic() - started < 4
        state = subprocess.run(["ps", "-p", marker.read_text(), "-o", "stat="],
                               capture_output=True, text=True)
        assert not state.stdout.strip() or state.stdout.strip().startswith("Z"), state.stdout
    finally:
        B._stop_group(process)
    process = subprocess.Popen([sys.executable, "-c", "import time; x=bytearray(32*1024**2); time.sleep(60)"],
                               start_new_session=True)
    outcome = B._watch_process(process, time.monotonic() + 5, 1024**2, lambda: None)
    assert outcome["stop_reason"] == "MEMORY_LIMIT"
    assert outcome["peak_observed_worker_rss_bytes"] > 1024**2
    process = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], start_new_session=True)
    with patch.object(B, "_rss_bytes", side_effect=OSError("injected monitor failure")):
        outcome = B._watch_process(process, time.monotonic() + 5, 1024**3, lambda: None)
    assert outcome["stop_reason"] == "RESOURCE_MONITOR_FAILED" and process.returncode != 0
    # Output observation is not resource enforcement. A broken output sink
    # leaves a successful worker's bytes and return status unchanged.
    marker = root / "scientific-bytes.txt"
    process = subprocess.Popen([sys.executable, "-c",
        "import sys,time; from pathlib import Path; time.sleep(.3); Path(sys.argv[1]).write_bytes(b'exact bytes')",
        str(marker)], start_new_session=True)
    def broken_observer():
        raise OSError("injected output failure")
    outcome = B._watch_process(process, time.monotonic() + 5, 1024**3, broken_observer)
    assert outcome["stop_reason"] == "RETURNED" and outcome["returncode"] == 0
    assert marker.read_bytes() == b"exact bytes"


def _nested_artifact_controls(root, result):
    item = result["artifacts"][0]
    artifact = json.loads(BR.run_file(root, item["path"]).read_bytes())
    payloads = {p["path"]: BR.run_file(root, p["path"]).read_bytes() for p in artifact["payloads"]}
    docs = {p["role"]: json.loads(payloads[p["path"]]) for p in artifact["payloads"]}
    _, h, _, _ = BR.load_run_inputs(root, result["inputs"]["run_config_path"])
    def validate(a, data):
        BR.validate_energy_bound_artifact(a, hamiltonian=h, problem=docs["sos_problem"],
                                          certificate=docs["sos_certificate"], payload_bytes=data)
    validate(artifact, payloads)  # ordinary public fresh exact replay still works
    forged = copy.deepcopy(artifact)
    original = forged["payloads"][0]["path"]
    moved = original.replace("/attempts/002/", "/attempts/001/")
    assert original != moved
    forged["payloads"][0]["path"] = moved
    rejected(lambda: validate(forged, {**payloads, moved: payloads[original]}))
    for identifier in ("../escape", "000", 1, "1000", "001/extra"):
        rejected(lambda: BR.sos_output_directory("lattice_numerics/work/test-model/ed/example", identifier))


def _run_controls(root):
    h = _model()
    # The selector must not request weight 2 on a one-site model.
    assert C.select_sos_method(h)["level"] == "sdp-weight-1"
    run, config = BT.prepare_common_run(root, h, SDP.global_scope())
    reference = BT.write_spectrum_reference(root, config, -2**0.5)
    before = BR.run_file(root, config).read_bytes()
    budget = {"wall_seconds": 30, "memory_mib": 1024, "max_attempts": 3}
    result = B.run_sos_budget(root, config, execution_budget=budget, reference_path=reference)
    assert result["run"]["status"] == "COMPLETED"
    assert result["comparison"]["status"] == "WITHIN_TARGET"
    assert result["schedule"]["stop_reason"] == "TARGET_REACHED"
    assert len(result["schedule"]["attempts"]) == 2
    assert result["schedule"]["best_attempt_result_path"].endswith("/attempts/002/result.json")
    assert all(x >= 0 for x in result["timing"].values())
    assert before == BR.run_file(root, config).read_bytes()
    assert result == json.loads(BR.run_file(root, run + "/outputs/sos/result.json").read_bytes())
    _nested_artifact_controls(root, result)
    try:
        B.run_sos_budget(root, config, execution_budget=budget)
    except FileExistsError:
        pass
    else:
        raise AssertionError("completed stage was overwritten")
    # Every completed attempt is immutable. A later timeout keeps its exact
    # incumbent and cannot promote the partial second attempt.
    _, config2 = BT.prepare_common_run(root, h, SDP.global_scope(), run_id="timeout")
    runner = B._run_attempt
    def timeout_second(storage, request, deadline, limits, log):
        if request["attempt_id"] == "001":
            return runner(storage, request, deadline, limits, log)
        log.write_text("injected unfinished attempt\n")
        return {"stop_reason": "TIME_LIMIT", "returncode": -15, "wall_seconds": 0.01,
                "peak_observed_worker_rss_bytes": 0, "rss_sampling_seconds": B.POLL_SECONDS}
    with patch.object(B, "_run_attempt", timeout_second):
        timed = B.run_sos_budget(root, config2, execution_budget=budget)
    assert timed["run"]["status"] == "BUDGET_EXHAUSTED"
    assert timed["certified_lower_bound"]["exact"] == {"numerator": -2, "denominator": 1}
    assert timed["schedule"]["best_attempt_result_path"].endswith("/attempts/001/result.json")
    assert timed["schedule"]["attempts"][1].get("result_path") is None
    # A worker error and a forged completion are operational failures even
    # when a previous, independently valid lower bound remains available.
    for failure in ("exit", "tamper"):
        _, cfg = BT.prepare_common_run(root, h, SDP.global_scope(), run_id=failure)
        def failed_second(storage, request, deadline, limits, log):
            if request["attempt_id"] == "001":
                return runner(storage, request, deadline, limits, log)
            if failure == "exit":
                return {"stop_reason": "RETURNED", "returncode": 7, "wall_seconds": 0.01,
                        "peak_observed_worker_rss_bytes": 0, "rss_sampling_seconds": B.POLL_SECONDS}
            outcome = runner(storage, request, deadline, limits, log)
            config_doc, _, _, _ = BR.load_run_inputs(storage, cfg)
            path = BR.run_file(storage, BR.sos_output_directory(config_doc["run"]["run_directory"], "002") + "/result.json")
            forged = json.loads(path.read_bytes())
            forged["inputs"]["hamiltonian_id"] = "forged"
            path.write_text(json.dumps(forged))
            return outcome
        with patch.object(B, "_run_attempt", failed_second):
            failed = B.run_sos_budget(root, cfg, execution_budget=budget)
        assert failed["run"]["status"] == "FAILED"
        assert failed["schedule"]["stop_reason"] == ("WORKER_FAILED" if failure == "exit" else "REOPEN_FAILED")
        assert failed["certified_lower_bound"]["exact"] == {"numerator": -2, "denominator": 1}
    # Retry admission uses the measured previous attempt; the retry changes
    # numerical controls only and still needs a complete new exact certificate.
    _, cfg_retry = BT.prepare_common_run(root, h, SDP.global_scope(), run_id="retry")
    with patch.object(B, "_diagnose", return_value={"action": "REDUCE_CERTIFICATE_REPAIR_LOSS"}):
        retry = B.run_sos_budget(root, cfg_retry, execution_budget=budget)
    attempts = retry["schedule"]["attempts"]
    assert len(attempts) == 3 and attempts[-1]["purpose"] == "numerical_refinement"
    assert attempts[-1]["minimum_remaining_seconds"] == attempts[-2]["wall_seconds"]
    assert attempts[-1]["controls"]["solver_tolerance"] == 1e-9
    assert all(a.get("result_path") for a in attempts)
    _, cfg_tail = BT.prepare_common_run(root, h, SDP.global_scope(), run_id="retry-tail")
    def expensive_return(storage, request, deadline, limits, log):
        outcome = runner(storage, request, deadline, limits, log)
        outcome["wall_seconds"] = 100.0
        return outcome
    with patch.object(B, "_diagnose", return_value={"action": "REDUCE_CERTIFICATE_REPAIR_LOSS"}), \
            patch.object(B, "_run_attempt", expensive_return):
        tail = B.run_sos_budget(root, cfg_tail, execution_budget=budget)
    assert tail["schedule"]["stop_reason"] == "INSUFFICIENT_RETRY_BUDGET"
    assert len(tail["schedule"]["attempts"]) == 2 and tail["artifacts"]
    # Complete resource settings can live under the common solver table;
    # flags override that table without rewriting its bytes.
    run3, cfg3 = BT.prepare_common_run(root, h, SDP.global_scope(), run_id="cli")
    path = BR.run_file(root, cfg3)
    path.write_text(path.read_text() + '\n[solver.sos_budget]\nwall_seconds = 30\nmemory_mib = 1024\nthreads = 1\nmax_attempts = 2\n')
    before = path.read_bytes()
    stdout = io.StringIO()
    with redirect_stdout(stdout):
        assert BR.main(["--root", str(root), "--config", cfg3, "--plan-only", "--memory-mib", "1536"]) == 0
    plan = json.loads(stdout.getvalue())
    assert plan["execution_budget"]["memory_mib"] == 1536
    assert plan["parallel_workers"] == 1
    assert not BR.run_file(root, run3 + "/outputs/sos").exists()
    ref3 = BT.write_spectrum_reference(root, cfg3, -2**0.5)
    with redirect_stdout(io.StringIO()):
        assert BR.main(["--root", str(root), "--config", cfg3, "--reference", ref3]) == 0
    assert path.read_bytes() == before
    # The public Python entry honors the same table, including attempt caps.
    _, cfg_api = BT.prepare_common_run(root, h, SDP.global_scope(), run_id="api")
    path_api = BR.run_file(root, cfg_api)
    path_api.write_text(path_api.read_text() + '\n[solver.sos_budget]\nwall_seconds = 30\nmax_attempts = 1\n')
    api_result = BR.run_sos_stage(root, cfg_api, levels=("termwise", "sdp-weight-1"))
    assert api_result["run"]["status"] == "BUDGET_EXHAUSTED"
    assert api_result["schedule"]["stop_reason"] == "ATTEMPT_LIMIT"
    assert api_result["certified_lower_bound"]["exact"] == {"numerator": -2, "denominator": 1}
    # A real early deadline leaves no accepted partial numerical result.
    run4, cfg4 = BT.prepare_common_run(root, h, SDP.global_scope(), run_id="short-budget")
    short = B.run_sos_budget(root, cfg4, execution_budget={"wall_seconds": 0.001, "memory_mib": 1024})
    assert short["run"]["status"] == "BUDGET_EXHAUSTED"
    assert not short["artifacts"] and "certified_lower_bound" not in short
    # Plan a much larger model without allocating its exponential algebra.
    big, scope, _, _ = C.build_case("heisenberg_square", "6x6")
    run5, cfg5 = BT.prepare_common_run(root, big, scope, run_id="large-plan")
    large = B.run_sos_budget(root, cfg5, execution_budget=budget, plan_only=True)
    assert large["selection"]["complete_pauli_word_count"] == 4**36
    assert large["selection"]["level"] == "sdp-u1-localized-weight-1"
    assert not BR.run_file(root, run5 + "/outputs/sos").exists()


def main():
    for invalid in ({}, {"wall_seconds": True}, {"wall_seconds": float("nan")},
                    {"wall_seconds": 0}, {"wall_seconds": 1, "memory_mib": -1},
                    {"wall_seconds": 1, "threads": False}, {"wall_seconds": 1, "max_attempts": 1000},
                    {"wall_seconds": 1, "unknown": 1}):
        rejected(lambda: B.validate_budget(invalid))
    diagnostic = {"comparison": {"status": "UNRESOLVED"}, "bounds": [{"certified": True,
                  "lower_bound": -1.0, "numerical_objective": -1.0, "native_residuals": {}}]}
    assert B._diagnose(diagnostic, 1e-4)["action"] == "BOUND_RETAINED_REFERENCE_NEEDED"
    assert B._diagnose(diagnostic, 1e-4, True)["action"] == "REVIEW_STRONGER_HIERARCHY"
    diagnostic["bounds"][0]["native_residuals"] = {"primal": 0.01}
    assert B._diagnose(diagnostic, 1e-4)["action"] == "IMPROVE_NUMERICAL_CONVERGENCE"
    with tempfile.TemporaryDirectory(prefix="sos-budget-controls-") as tmp, redirect_stderr(io.StringIO()):
        root = Path(tmp)
        _process_controls(root)
        _run_controls(root)
    print("sos_budget_candidate_test: PASS real_deadline_and_group_cleanup=true rss_stop=true "
          "monitor_failure=nonterminal observation_failure=inert exact_incumbent_retained=true "
          "tampered_completion=rejected nested_artifact_replay=true common_toml=true "
          "target_stop=true large_model_plan_only=true no_partial_resume=true")


if __name__ == "__main__":
    main()
