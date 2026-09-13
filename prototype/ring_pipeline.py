"""ring_pipeline: the one-command mechanical orchestrator (docs/design/ring-pipeline.md).

intake scalar spec@v1 compatibility or exact spec@v3 production
(partial layers OK: N-only / N+F / N+F+R) -> schema gate ->
jl/ring_runner.jl (rung-0
gate, verify present layers, solve missing ones, certify every proposal, R4, gauge classes, classify
every braiding; ONE in-process Julia run per ring) -> ring_result@v2 validation -> route
(quarantine | KB ingest) -> run summary.  Data plane only: no human/LLM connective tissue anywhere
(the mechanization ruling); anomalies FLAG-AND-CONTINUE into quarantine.jsonl, never a halt.

Idempotent resume: a ring whose valid ring_result.json exists with a terminal status is not re-run
(its ingest IS re-attempted -- ingestion is idempotent); UNRESOLVED/TIMEOUT rings re-run on resume.

Parallelism (--jobs N): the exact-algebra kernels are single-CPU, so rings run as N CONCURRENT
subprocesses -- process isolation is the correctness grain (Singular's kernel has global state and
is not thread-safe; per-ring processes are immune by construction).  Workers only produce artifacts;
quarantine writes and KB ingestion are serialized in the main thread (events.jsonl seq numbering is
read-modify-write and must never interleave).  Within-ring parallelism is deliberately absent: a
ring's latency is dominated by one Groebner basis, and campaigns have plenty of rings.

A positive ``--budget`` is an operational wall-clock limit.  ``--budget 0``
disables it; this never changes theorem scope or proof admission.

Usage:
  python3 ring_pipeline.py --run <run_dir> [--jobs 1] [--budget 1800] [--no-ingest] <spec.json | dir> ...

Env:  JULIA_VERIFY_PROJECT  Julia project for the exact core (default: prototype/jl)
      JULIA_BIN             julia executable (default: julia); JULIA_DEPOT_PATH passes through
      JULIA_SYSIMAGE        optional Manifest-matched sysimage (passed through as Julia -J)
      KB_DIR                ingest target override (kb_ingest); ANYONWIKI_DIR enables the optional
                            answer-key closed-loop grade (production runs leave it unset)
"""
from autotqft.completion import contract as COMPLETION
import argparse
import concurrent.futures
import hashlib
import json
import math
import os
import re
import signal
import subprocess
import sys
import threading
import time

import jsonschema

import db_schema
import kb_ingest
import canonical_identity as canonical
import solver_verifier_contract as solver_contract

_HERE = os.path.dirname(os.path.abspath(__file__))
TERMINAL = {
    "OK", "GATE_FAILED", "UNSUPPORTED", "EMPTY", "COUNTEREXAMPLE",
}   # UNRESOLVED is resumable; COUNTEREXAMPLE is terminal but never ingestible

_CHILDREN = {}                                             # pid -> ring (rule 9a watchdog registry)
_MEM_KILLED = set()
_PEAK_TREE_RSS_KB = {}                                    # sampled aggregate tree RSS; advisory
_LOCK = threading.Lock()
_WATCHDOG_POLL_S = 2

NOCAT_CONTRACT_ROOT = "solver_contract_attempts"
NOCAT_FIND_REQUEST_FILE = "find_one_request.json"
NOCAT_EMPTY_REQUEST_FILE = "empty_domain_request.json"
NOCAT_FIND_BUNDLE_FILE = "find_one_proposal_bundle.json"
NOCAT_EMPTY_BUNDLE_FILE = "empty_domain_proposal_bundle.json"
_NOCAT_ATTEMPT = re.compile(r"^attempt-([0-9]{6})$")


NOCAT_ALGORITHM_ENV = {
    "AUTOTQFT_PENTAGON_ENGINE", "AUTOTQFT_PENTAGON_PRESOLVE",
    "AUTOTQFT_PRESOLVE_UNITS", "AUTOTQFT_PRESOLVE_BUDGET",
    "AUTOTQFT_PRESOLVE_MAX_POPS",
    "AUTOTQFT_PRESOLVE_FALLBACK_MAX_POPS",
    "AUTOTQFT_PRESOLVE_STATS_ONLY", "AUTOTQFT_PRESOLVE_COMPONENTS",
    "AUTOTQFT_MSOLVE_DRYRUN",
    "AUTOTQFT_C4_CERTIFICATE_FIRST",
    "AUTOTQFT_C4_GAUGE_BASIS", "AUTOTQFT_C4_GAUGE_COMPLEMENT",
    "AUTOTQFT_C4_CANDIDATE_SEARCH", "AUTOTQFT_C4_CANDIDATE_WINDOW",
    "AUTOTQFT_C4_CANDIDATE_WINDOW_MIN_GENERATORS",
    "AUTOTQFT_C4_BOUNDED_GB", "AUTOTQFT_C4_BOUNDED_STAGE_BUDGET",
    "AUTOTQFT_C4_SLICE_DEGREE_BOUNDS", "AUTOTQFT_C4_STRATA_DEGREE_BOUNDS",
    "AUTOTQFT_C4_STRATA_GAUGE", "AUTOTQFT_C4_STRATA_COVER",
    "AUTOTQFT_C4_GENERATOR_CORE",
    "AUTOTQFT_C4_GENERATOR_CORE_THRESHOLD",
    "AUTOTQFT_C4_WITNESS_SMAX", "AUTOTQFT_C4_UNBOUNDED_FALLBACK",
    "AUTOTQFT_C4_EXACT_GB", "AUTOTQFT_C4_EXACT_PROBE_BUDGET",
    "AUTOTQFT_C4_TORIC_EXACT_PROBE_BUDGET",
    "AUTOTQFT_C4_TORIC_FULL_DETERMINANT",
    "AUTOTQFT_C4_TORIC_MAX_BRANCH_VARIABLES",
    "AUTOTQFT_NOCAT_AUDIT",
}
NOCAT_THREAD_ENV = {
    "JULIA_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
    "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS",
}


def nocat_algorithm_environment(env, algorithm, threads_per_worker=1):
    """Return the frozen C4/NOCAT algorithm and worker-thread environment."""
    env = dict(env)
    if threads_per_worker != 1:
        raise ValueError("the exact C4 worker currently supports one thread")
    for key in NOCAT_ALGORITHM_ENV | NOCAT_THREAD_ENV:
        env.pop(key, None)
    env.update({
        "AUTOTQFT_PENTAGON_ENGINE": algorithm["pentagon_engine"],
        "AUTOTQFT_PENTAGON_PRESOLVE":
            "1" if algorithm["pentagon_presolve"] else "0",
        "AUTOTQFT_PRESOLVE_UNITS":
            "1" if algorithm["presolve_m1_units"] else "0",
        "AUTOTQFT_PRESOLVE_BUDGET":
            str(algorithm["presolve_budget_seconds"]),
        "AUTOTQFT_PRESOLVE_MAX_POPS": str(algorithm["presolve_max_pops"]),
        "AUTOTQFT_PRESOLVE_FALLBACK_MAX_POPS":
            str(algorithm["presolve_fallback_max_pops"]),
        "AUTOTQFT_C4_CERTIFICATE_FIRST":
            "1" if algorithm["c4_certificate_first"] else "0",
        "AUTOTQFT_C4_GAUGE_BASIS": algorithm["c4_gauge_basis"],
        "AUTOTQFT_C4_CANDIDATE_SEARCH": algorithm["c4_candidate_search"],
        "AUTOTQFT_C4_CANDIDATE_WINDOW":
            str(algorithm["c4_candidate_window"]),
        "AUTOTQFT_C4_CANDIDATE_WINDOW_MIN_GENERATORS":
            str(algorithm["c4_candidate_window_min_generators"]),
        "AUTOTQFT_C4_BOUNDED_GB": algorithm["c4_bounded_gb"],
        "AUTOTQFT_C4_BOUNDED_STAGE_BUDGET":
            str(algorithm["c4_bounded_stage_budget_seconds"]),
        "AUTOTQFT_C4_SLICE_DEGREE_BOUNDS":
            ",".join(map(str, algorithm["c4_slice_degree_bounds"])),
        "AUTOTQFT_C4_STRATA_DEGREE_BOUNDS":
            ",".join(map(str, algorithm["c4_strata_degree_bounds"])),
        "AUTOTQFT_C4_STRATA_GAUGE": algorithm["c4_strata_gauge"],
        "AUTOTQFT_C4_STRATA_COVER": algorithm["c4_strata_cover"],
        "AUTOTQFT_C4_GENERATOR_CORE": algorithm["c4_generator_core"],
        "AUTOTQFT_C4_GENERATOR_CORE_THRESHOLD":
            str(algorithm["c4_generator_core_threshold"]),
        "AUTOTQFT_C4_WITNESS_SMAX": str(algorithm["c4_witness_smax"]),
        "AUTOTQFT_C4_UNBOUNDED_FALLBACK":
            "1" if algorithm["c4_unbounded_fallback"] else "0",
        "AUTOTQFT_C4_TORIC_FULL_DETERMINANT":
            "1" if algorithm["c4_toric_full_determinant"] else "0",
        "AUTOTQFT_C4_TORIC_MAX_BRANCH_VARIABLES":
            str(algorithm["c4_toric_max_branch_variables"]),
        "AUTOTQFT_NOCAT_AUDIT":
            "1" if algorithm["stop_after_fusion_counterexample"] else "0",
    })
    env.update({key: str(threads_per_worker) for key in NOCAT_THREAD_ENV})
    return env


def _process_snapshot():
    """Return pid -> (parent pid, RSS KiB) for one coherent process-table sample."""
    out = subprocess.run(
        ["ps", "-axo", "pid=,ppid=,rss="],
        capture_output=True, text=True, timeout=10, check=False).stdout
    rows = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 3 and all(part.isdigit() for part in parts):
            pid, ppid, rss_kb = map(int, parts)
            rows[pid] = (ppid, rss_kb)
    return rows


def _process_tree(root_pid, snapshot=None):
    """Return (pid, depth, RSS KiB) for root and every observed descendant."""
    if root_pid <= 1 or root_pid == os.getpid():
        raise ValueError("refusing an unsafe process-tree root")
    snapshot = _process_snapshot() if snapshot is None else snapshot
    if root_pid not in snapshot:
        return []
    children = {}
    for pid, (ppid, _rss_kb) in snapshot.items():
        children.setdefault(ppid, []).append(pid)
    rows = []
    stack = [(root_pid, 0)]
    seen = set()
    while stack:
        pid, depth = stack.pop()
        if pid in seen or pid not in snapshot:
            continue
        seen.add(pid)
        rows.append((pid, depth, snapshot[pid][1]))
        stack.extend((child, depth + 1)
                     for child in children.get(pid, ()))
    return rows


def _signal_if_present(pid, sig):
    try:
        os.kill(pid, sig)
    except ProcessLookupError:
        pass


def _kill_process_tree(root_pid, snapshot=None):
    """Stop and kill exactly one worker tree, never the surrounding campaign group."""
    first = _process_tree(root_pid, snapshot)
    depths = {pid: depth for pid, depth, _rss_kb in first}

    # Stop the known tree before the final snapshot so the Julia parent cannot
    # create another Singular child between discovery and termination.
    for pid, _depth, _rss_kb in sorted(first, key=lambda row: row[1]):
        _signal_if_present(pid, signal.SIGSTOP)
    second = _process_tree(root_pid)
    for pid, depth, _rss_kb in second:
        depths[pid] = max(depths.get(pid, depth), depth)
        _signal_if_present(pid, signal.SIGSTOP)

    # A failed ps sample must not defeat the direct-worker stop.
    depths.setdefault(root_pid, 0)
    for pid, _depth in sorted(
            depths.items(), key=lambda row: row[1], reverse=True):
        _signal_if_present(pid, signal.SIGKILL)
    return set(depths)


def _watchdog_sample(env_gb):
    """Sample aggregate worker-tree RSS once and terminate breached trees."""
    snapshot = _process_snapshot()
    with _LOCK:
        roots = list(_CHILDREN)
    for root_pid in roots:
        tree = _process_tree(root_pid, snapshot)
        if not tree:
            continue
        rss_kb = sum(row[2] for row in tree)
        breached = False
        with _LOCK:
            if root_pid not in _CHILDREN:
                continue
            _PEAK_TREE_RSS_KB[root_pid] = max(
                _PEAK_TREE_RSS_KB.get(root_pid, 0), rss_kb)
            if rss_kb / (1 << 20) > env_gb:
                _MEM_KILLED.add(root_pid)
                breached = True
        if breached:
            _kill_process_tree(root_pid, snapshot)


def _watchdog(env_gb):
    """Aggregate worker-tree RSS breach -> honest, resumable MEM_BUDGET."""
    while True:
        time.sleep(_WATCHDOG_POLL_S)
        try:
            _watchdog_sample(env_gb)
        except Exception:                                  # noqa: BLE001
            pass


def _collect(paths):
    specs = []
    for p in paths:
        if os.path.isdir(p):
            specs += [os.path.join(p, f) for f in sorted(os.listdir(p)) if f.endswith(".json")]
        else:
            specs.append(p)
    return specs


def _timeout_seconds(budget):
    """Translate the CLI's zero sentinel to subprocess' unlimited timeout."""
    return None if budget == 0 else budget


def _strict_evidence_absent(result, env):
    """Whether the current request is stronger than one valid terminal artifact.

    Resume is an execution optimization only.  It may reuse an artifact exactly
    when that artifact already contains every requested proof layer; a terminal
    status alone cannot erase a newly requested scientific quantifier.
    """
    if result.get("pentagon", {}).get("status") != "SOLVED":
        return False
    fcomp = result.get("f_completeness", {})
    wants_coverage = env.get(
        "AUTOTQFT_GLOBAL_F_COVERAGE", "0") == "1"
    wants_complete = env.get(
        "AUTOTQFT_GLOBAL_F_COMPLETENESS", "0") == "1"
    wants_full_atlas = env.get(
        "AUTOTQFT_F_COVERAGE_ROUTE", "auto") == "full_ideal_atlas"
    wants_braided = env.get(
        "AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS", "0") == "1"
    return (
        (wants_coverage and
         not fcomp.get("coverage", {}).get("certified", False)) or
        (wants_complete and
         not fcomp.get("certified", False)) or
        (wants_full_atlas and
         fcomp.get("coverage", {}).get("route") !=
         "full_ideal_child_chart_atlas") or
        (wants_braided and
         not result.get(
             "braided_completeness", {}).get("certified", False))
    )


def _quarantine(rundir, ring, reason, detail):
    """MAIN-THREAD ONLY (append serialization)."""
    with open(os.path.join(rundir, "quarantine.jsonl"), "a") as fh:
        fh.write(json.dumps({"ring": ring, "reason": reason, "detail": str(detail)[:500],
                             "ts": int(time.time())}, sort_keys=True) + "\n")


def _write_canonical_new(path, document):
    raw = canonical.canonical_bytes(document)
    with open(path, "xb") as handle:
        handle.write(raw)
    return raw


def _load_canonical_contract(path, label):
    if os.path.islink(path) or not os.path.isfile(path):
        raise ValueError("%s is absent or not a regular file" % label)
    raw = open(path, "rb").read()
    try:
        document = canonical.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ValueError("%s is not strict exact JSON: %s" % (label, exc)) from exc
    if canonical.canonical_bytes(document) != raw:
        raise ValueError("%s bytes are not canonical" % label)
    return document, raw


def _next_nocat_contract_attempt(outdir):
    root = os.path.join(outdir, NOCAT_CONTRACT_ROOT)
    if os.path.lexists(root) and (os.path.islink(root) or not os.path.isdir(root)):
        raise ValueError("NOCAT solver-contract root is not a real directory")
    os.makedirs(root, exist_ok=True)
    numbers = []
    for name in os.listdir(root):
        match = _NOCAT_ATTEMPT.fullmatch(name)
        path = os.path.join(root, name)
        if match is None or os.path.islink(path) or not os.path.isdir(path):
            raise ValueError("NOCAT solver-contract root has an unexpected member")
        numbers.append(int(match.group(1)))
    number = max(numbers, default=0) + 1
    if number > 999999:
        raise ValueError("NOCAT solver-contract attempt namespace is exhausted")
    attempt = os.path.join(root, "attempt-%06d" % number)
    os.mkdir(attempt)
    return attempt


def _prepare_nocat_contract(outdir, spec_path, spec_document, budget):
    """Compile the two scientifically distinct NOCAT solver requests."""
    attempt = _next_nocat_contract_attempt(outdir)
    raw = open(spec_path, "rb").read()
    digest = hashlib.sha256(raw).hexdigest()
    input_reference = solver_contract.artifact_reference(
        "nocat-input-sha256-" + digest,
        str(spec_document["schema"]), raw, "application/json")
    controls = COMPLETION.operational_controls(
        wall_time_stop_seconds=None if budget == 0 else budget,
        worker_count=1)
    common = {
        "presentation_profile": "complete-exact-scalar-presentation@v1",
        "input_artifacts": [input_reference],
        "exact_coordinate_domain": input_reference,
        "equivalence_profile": "no-equivalence-claim@v1",
        "source_mode": "external_validation_no_ingest",
        "operational_controls": controls,
    }
    find_request = COMPLETION.build_request(
        query_kind="find_one_presentation",
        target_profile="fusion-category@v1",
        solver_route_profile=(
            "historical-nocat-counterexample-scalar-pentagon@v1"),
        **common)
    empty_request = COMPLETION.build_request(
        query_kind="propose_empty_domain_certificate",
        target_profile="scalar-fusion-category-empty-locus@v1",
        solver_route_profile="historical-nocat-global-empty-locus@v1",
        **common)
    _write_canonical_new(
        os.path.join(attempt, NOCAT_FIND_REQUEST_FILE), find_request)
    _write_canonical_new(
        os.path.join(attempt, NOCAT_EMPTY_REQUEST_FILE), empty_request)
    return attempt, find_request, empty_request


def _validate_contract_artifact_directory(
        attempt, directory_name, references, *, exact_json):
    directory = os.path.join(attempt, directory_name)
    expected = {}
    for reference in references:
        artifact_id = reference["artifact_id"]
        if (os.path.basename(artifact_id) != artifact_id or
                "/" in artifact_id or "\\" in artifact_id):
            raise ValueError("solver artifact identity is not path-safe")
        expected[artifact_id + ".json"] = reference
    if not os.path.lexists(directory):
        if expected:
            raise ValueError("solver bundle cites an absent artifact directory")
        return {}
    if os.path.islink(directory) or not os.path.isdir(directory):
        raise ValueError("solver artifact directory is not a real directory")
    names = sorted(os.listdir(directory))
    if names != sorted(expected):
        raise ValueError("solver bundle and artifact directory are not a bijection")
    raw_by_id = {}
    for name in names:
        path = os.path.join(directory, name)
        if os.path.islink(path) or not os.path.isfile(path):
            raise ValueError("solver artifact is not a regular file")
        raw = open(path, "rb").read()
        reference = expected[name]
        if (len(raw) != reference["byte_count"] or
                hashlib.sha256(raw).hexdigest() != reference["sha256"]):
            raise ValueError("solver artifact bytes differ from their reference")
        if exact_json:
            try:
                value = canonical.loads_exact_json(raw.decode("utf-8"))
            except (UnicodeDecodeError, ValueError) as exc:
                raise ValueError(
                    "solver presentation is not strict exact JSON") from exc
            if canonical.canonical_bytes(value) != raw:
                raise ValueError("solver presentation bytes are not canonical")
        raw_by_id[reference["artifact_id"]] = raw
    return raw_by_id


def _load_nocat_bundle(attempt, filename, request, proposal_directory,
                       certificate_directory):
    path = os.path.join(attempt, filename)
    if not os.path.exists(path):
        return None, {}
    bundle, _raw = _load_canonical_contract(path, filename)
    COMPLETION.validate_bundle(bundle, request)
    proposal_raw = _validate_contract_artifact_directory(
        attempt, proposal_directory,
        [row["proposal_artifact"] for row in bundle["body"]["proposals"]],
        exact_json=True)
    _validate_contract_artifact_directory(
        attempt, certificate_directory,
        [row["artifact"] for row in bundle["body"]["certificate_candidates"]],
        exact_json=False)
    return bundle, proposal_raw


def _validate_nocat_contract_attempt(
        attempt, expected_find_request, expected_empty_request,
        result=None, partial=False):
    find_request, _raw = _load_canonical_contract(
        os.path.join(attempt, NOCAT_FIND_REQUEST_FILE),
        "NOCAT find-one request")
    empty_request, _raw = _load_canonical_contract(
        os.path.join(attempt, NOCAT_EMPTY_REQUEST_FILE),
        "NOCAT empty-domain request")
    if (find_request != expected_find_request or
            empty_request != expected_empty_request):
        raise ValueError("persisted NOCAT requests differ from the compiled requests")
    COMPLETION.validate_request(find_request)
    COMPLETION.validate_request(empty_request)

    find_bundle, find_raw = _load_nocat_bundle(
        attempt, NOCAT_FIND_BUNDLE_FILE, find_request,
        "find_one_proposals", "find_one_certificate_candidates")
    empty_bundle, empty_raw = _load_nocat_bundle(
        attempt, NOCAT_EMPTY_BUNDLE_FILE, empty_request,
        "empty_domain_proposals", "empty_domain_certificate_candidates")
    if partial or result is None:
        return find_bundle, empty_bundle
    for bundle in (find_bundle, empty_bundle):
        if (bundle is not None and
                bundle["body"]["execution_outcome"] != "COMPLETED"):
            raise ValueError("a normal NOCAT result retained a nonterminal solver bundle")

    status = result["pipeline_status"]
    if status in {"COUNTEREXAMPLE", "EMPTY"} and find_bundle is None:
        raise ValueError("terminal NOCAT result lacks its find-one accounting")
    if status == "COUNTEREXAMPLE":
        selected_name = result["pentagon"]["counterexample_spec"]
        if os.path.basename(selected_name) != selected_name:
            raise ValueError("NOCAT counterexample result has an unsafe spec name")
        outdir = os.path.dirname(os.path.dirname(attempt))
        selected_path = os.path.join(outdir, selected_name)
        if os.path.islink(selected_path) or not os.path.isfile(selected_path):
            raise ValueError("NOCAT counterexample spec is absent")
        selected_raw = open(selected_path, "rb").read()
        if not any(raw == selected_raw for raw in {
                **find_raw, **empty_raw}.values()):
            raise ValueError(
                "NOCAT counterexample is absent from the lossless proposal archive")
    elif status == "EMPTY":
        if empty_bundle is None:
            raise ValueError("NOCAT EMPTY result lacks its empty-domain request bundle")
        kinds = [row["certificate_kind"] for row in
                 empty_bundle["body"]["certificate_candidates"]]
        accounting = empty_bundle["body"]["materialization_accounting"]
        if (kinds != ["empty_locus"] or
                accounting["all_raw_candidate_dispositions_accounted"] is not True):
            raise ValueError(
                "NOCAT EMPTY result lacks one fully accounted empty-locus candidate")
    return find_bundle, empty_bundle


def run_one(spec_path, rundir, budget, julia, project):
    """WORKER: one ring's solve/certify chain -- artifact production only, no shared-state writes
    (quarantine + ingest happen in the main thread).  Returns
    {status, ring, quarantine: (reason, detail)|None, ingest: (result_path, outdir)|None}."""
    def out(status, ring, quarantine=None, ingest=None):
        return {"status": status, "ring": ring, "quarantine": quarantine, "ingest": ingest}
    try:
        doc = db_schema.load_scalar_spec(spec_path)
    except Exception as e:                                 # noqa: BLE001
        ring = os.path.basename(spec_path)
        return out(
            "INPUT_INVALID", ring,
            quarantine=("INPUT_INVALID", "invalid specification: %s" % e))
    ring = doc.get("ring") or os.path.basename(spec_path).replace(".json", "")
    outdir = os.path.join(rundir, ring)
    rpath = os.path.join(outdir, "ring_result.json")
    if os.path.exists(rpath):                              # idempotent resume
        try:
            prev = db_schema.validate_ring_result(json.load(open(rpath)))
            if prev["pipeline_status"] in TERMINAL:
                if _strict_evidence_absent(prev, os.environ):
                    raise ValueError(
                        "resume requests strict evidence absent from the prior artifact")
                ing = (rpath, outdir) if prev["pipeline_status"] in ("OK", "EMPTY") else None
                return out("SKIP(%s)" % prev["pipeline_status"], ring, ingest=ing)
        except (jsonschema.ValidationError, ValueError):
            pass                                           # invalid artifact -> re-run the ring
    # The scalar runner retains legacy v1 as a compatibility input, while
    # autonomous producers enter through exact-root scalar spec@v3. Matrix
    # v2/v3 documents belong to the separately gated multiplicity lane and are
    # never silently projected here. The byte loader above also rejects a
    # repeated JSON member before it can be collapsed by the host parser.
    os.makedirs(outdir, exist_ok=True)
    nocat_contract_attempt = None
    nocat_find_request = None
    nocat_empty_request = None
    if os.environ.get("AUTOTQFT_NOCAT_AUDIT", "0") == "1":
        try:
            (nocat_contract_attempt,
             nocat_find_request,
             nocat_empty_request) = _prepare_nocat_contract(
                 outdir, spec_path, doc, budget)
        except (OSError, ValueError, solver_contract.ExecutionContractRejected) as exc:
            return out(
                "CONTRACT_BREACH", ring,
                quarantine=("CONTRACT_BREACH", exc))

    def validate_nocat_attempt(*, result=None, partial=False):
        if nocat_contract_attempt is None:
            return None
        return _validate_nocat_contract_attempt(
            nocat_contract_attempt, nocat_find_request, nocat_empty_request,
            result=result, partial=partial)

    cmd = [julia]
    if os.environ.get("JULIA_SYSIMAGE"):
        cmd += ["-J", os.environ["JULIA_SYSIMAGE"]]
    cmd += ["--project=%s" % project, os.path.join(_HERE, "jl", "ring_runner.jl"),
            os.path.abspath(spec_path), os.path.abspath(outdir)]
    if nocat_contract_attempt is not None:
        cmd.append(os.path.abspath(nocat_contract_attempt))
    with open(os.path.join(outdir, "runner.log"), "w") as log:   # log = human debris, never data
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
        with _LOCK:
            _CHILDREN[proc.pid] = ring
        try:
            proc.wait(timeout=_timeout_seconds(budget))
            with _LOCK:
                mem_killed = proc.pid in _MEM_KILLED
            if mem_killed:                                 # rule 9a honest lane (resumable)
                try:
                    validate_nocat_attempt(partial=True)
                except ValueError as exc:
                    return out(
                        "CONTRACT_BREACH", ring,
                        quarantine=("CONTRACT_BREACH", exc))
                return out("MEM_BUDGET", ring,
                           quarantine=(
                               "MEM_BUDGET",
                               "sampled aggregate worker-tree RSS envelope "
                               "breached (resumable)"))
        except subprocess.TimeoutExpired:
            _kill_process_tree(proc.pid)
            if proc.poll() is None:
                proc.kill()
            proc.wait(timeout=10)
            try:
                validate_nocat_attempt(partial=True)
            except ValueError as exc:
                return out(
                    "CONTRACT_BREACH", ring,
                    quarantine=("CONTRACT_BREACH", exc))
            return out("TIMEOUT_BUDGET", ring,
                       quarantine=("TIMEOUT_BUDGET", "budget %ds exceeded (resumable)" % budget))
        finally:
            with _LOCK:
                _CHILDREN.pop(proc.pid, None)
                _MEM_KILLED.discard(proc.pid)
                _PEAK_TREE_RSS_KB.pop(proc.pid, None)
    if not os.path.exists(rpath):
        try:
            validate_nocat_attempt(partial=True)
        except ValueError as exc:
            return out(
                "CONTRACT_BREACH", ring,
                quarantine=("CONTRACT_BREACH", exc))
        return out("RUNNER_ERROR", ring,
                   quarantine=("RUNNER_ERROR", "no ring_result.json; see %s/runner.log" % ring))
    try:
        res = db_schema.validate_ring_result(json.load(open(rpath)))
    except (jsonschema.ValidationError, ValueError) as e:
        return out("CONTRACT_BREACH", ring, quarantine=("CONTRACT_BREACH", getattr(e, "message", e)))
    try:
        validate_nocat_attempt(result=res)
    except ValueError as exc:
        return out(
            "CONTRACT_BREACH", ring,
            quarantine=("CONTRACT_BREACH", exc))
    st = res["pipeline_status"]
    if st in ("GATE_FAILED", "UNSUPPORTED"):               # intake-DISPROVED semantics: annex, source-attributed
        return out(st, ring, quarantine=(st, res.get("gate", {}).get("detail", "")))
    # EMPTY remains a producer artifact.  The native writer gives it no NOCAT
    # authority until an independent content-replay adapter exists.
    ing = (rpath, outdir) if st in ("OK", "EMPTY") else None
    return out(st, ring, ingest=ing)


def main():
    ap = argparse.ArgumentParser(description="the one-command mechanical ring pipeline")
    ap.add_argument(
        "paths", nargs="+",
        help=(
            "intake scalar spec@v1 compatibility or "
            "spec@v3 production files/directories"))
    ap.add_argument("--run", required=True, help="run directory (artifacts, quarantine, summary)")
    ap.add_argument("--jobs", type=int, default=0,
                    help="concurrent rings (process-per-ring workers); 0 = mechanical default "
                         "min(cpu_count-2, n_specs) -- an efficiency parameter ONLY (results are "
                         "jobs-invariant by construction); explicit value always wins")
    ap.add_argument(
        "--budget", type=int, default=1800,
        help="per-ring wall-clock limit in seconds; 0 disables the limit")
    ap.add_argument("--no-ingest", action="store_true", help="stop after artifacts (no KB writes)")
    ap.add_argument("--mem-envelope-gb", type=float, default=0,
                    help="rule 9a sampled aggregate worker-tree RSS envelope; "
                         "breach -> MEM_BUDGET (0 = off)")
    args = ap.parse_args()
    if args.jobs < 0:
        ap.error("--jobs must be nonnegative")
    if args.budget < 0:
        ap.error("--budget must be nonnegative")
    if not math.isfinite(args.mem_envelope_gb) or args.mem_envelope_gb < 0:
        ap.error("--mem-envelope-gb must be finite and nonnegative")
    julia = os.environ.get("JULIA_BIN", "julia")
    project = os.environ.get("JULIA_VERIFY_PROJECT", os.path.join(_HERE, "jl"))
    os.environ["RING_BUDGET_S"] = str(args.budget)         # runner records it; the window stamps it
    os.makedirs(args.run, exist_ok=True)
    specs = _collect(args.paths)
    jobs = args.jobs or max(1, min((os.cpu_count() or 4) - 2, len(specs)))
    if args.mem_envelope_gb:                               # rule 9a watchdog (daemon)
        threading.Thread(target=_watchdog, args=(args.mem_envelope_gb,), daemon=True).start()
    counts, rows = {}, {}
    t0 = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
        futs = {pool.submit(run_one, sp, args.run, args.budget, julia, project): sp for sp in specs}
        for fut in concurrent.futures.as_completed(futs):  # workers compute; main thread ALONE writes
            sp = futs[fut]
            r = fut.result()
            if r["quarantine"]:
                _quarantine(args.run, r["ring"], *r["quarantine"])
            if r["ingest"] and not args.no_ingest:
                try:
                    kb_ingest.ingest_ring_result(
                        *r["ingest"])  # serialized: events.jsonl seq stays strict
                except kb_ingest.NativeIngestCompatibilityOnly:
                    # Legacy spec@v1 remains verifier-readable evidence, but
                    # current category minting requires an exact spec@v3
                    # remint.  This is a typed no-ingest disposition, not a
                    # scientific refutation or an operational quarantine.
                    r["status"] = "COMPATIBILITY_ONLY_NO_INGEST"
                except kb_ingest.NativeIngestRepresentationNotWritable:
                    # Current exact matrix evidence remains in ring_result;
                    # the legacy debug-KB payload type is scalar-only and must
                    # not mislabel it as multiplicity-free.
                    r["status"] = "REPRESENTATION_NO_INGEST"
                except kb_ingest.NativeIngestNoIndependentNocatReplay:
                    # The artifact and its byte-bound witnesses are retained,
                    # but producer self-attestation cannot mint a theorem.
                    r["status"] = "NOCAT_NO_INDEPENDENT_REPLAY"
                except kb_ingest.NativeIngestCategoryContractNotWritable:
                    # Exact scalar category evidence remains in ring_result;
                    # the historical KB envelope/ruleset cannot truthfully
                    # type the current classifier vocabulary or payload.
                    r["status"] = "CATEGORY_CONTRACT_NO_INGEST"
            counts[r["status"]] = counts.get(r["status"], 0) + 1
            rows[sp] = {
                "spec": os.path.basename(sp),
                "ring": r["ring"],
                "status": r["status"],
            }
            print("%-40s %s" % (os.path.basename(sp), r["status"]))
            sys.stdout.flush()
    try:                                                   # coarse peak-RSS telemetry (advisory):
        import resource                                    # max across ALL child processes
        peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
        peak_gb = round(peak / (1 << 30 if sys.platform == "darwin" else 1 << 20) *
                        (1 if sys.platform == "darwin" else 1 / 1024), 3)
    except Exception:                                      # noqa: BLE001
        peak_gb = None
    summary = {"schema": "ring_pipeline_run@v1", "n_specs": len(specs), "counts": counts,
               "rows": [rows[sp] for sp in specs],         # submission order: deterministic summary
               "jobs": jobs, "jobs_requested": args.jobs, "budget_seconds": args.budget,
               "aggregate_worker_tree_memory_envelope_gb":
                   args.mem_envelope_gb,
               "global_f_coverage_requested":
                   os.environ.get("AUTOTQFT_GLOBAL_F_COVERAGE", "0") == "1",
               "global_f_completeness_requested":
                   os.environ.get("AUTOTQFT_GLOBAL_F_COMPLETENESS", "0") == "1",
               "f_coverage_route":
                   os.environ.get("AUTOTQFT_F_COVERAGE_ROUTE", "auto"),
               "global_braided_completeness_requested":
                   os.environ.get(
                       "AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS", "0") == "1",
               "peak_child_rss_gb": peak_gb,               # advisory; never trust-chain
               "ingest": not args.no_ingest, "total_seconds": round(time.time() - t0, 2)}
    with open(os.path.join(args.run, "run_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=1, sort_keys=True)
    # quarantine + summary are EVIDENCE (annex lane) -- archive durably when the data home is
    # configured (env AUTOTQFT_DATA), so a scratch-dir run's intake-DISPROVED/TIMEOUT records
    # survive machine cleanup (the quarantine-durability debt)
    home = os.environ.get("AUTOTQFT_DATA")
    if home:
        dst = os.path.join(os.path.expanduser(home), "run-logs")
        os.makedirs(dst, exist_ok=True)
        tag = os.path.basename(os.path.abspath(args.run))
        for src, name in ((os.path.join(args.run, "quarantine.jsonl"), "quarantine_%s.jsonl" % tag),
                          (os.path.join(args.run, "run_summary.json"), "run_summary_%s.json" % tag)):
            if os.path.exists(src):
                with open(src, "rb") as f, open(os.path.join(dst, name), "wb") as g:
                    g.write(f.read())
    print("PIPELINE DONE:", json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    main()
