"""ops: the AGENT OPERATIONS LAYER (skeleton; the lead's design rulings, 2026-07-22).

The operations analog of "parallel rules live in committed machinery": every orchestration
action is a committed, deterministic VERB; the agent supplies intent parameters and never
improvises shell.  State lives in machine-readable REGISTRIES (never parsed from logs);
verbs are idempotent (agent-crash/compaction safe); the same verb set will drive local and
cluster backends; and the layer PHYSICALLY contains no verb that edits data content -- the
mechanization red line as structure, not discipline.

Verbs:
  status                          one pane: campaigns (live/exited, progress), audit, git
  launch <kind> <items...>        snapshot HEAD -> env from the committed manifest ->
                                  detached launch (+watchdogs) -> registry entry
  campaign list | kill <id> | log <id> | resume <id> [--budget N] [--jobs N]
           [--mem-envelope-gb G] |
           harvest <id>
                                  resume re-runs the SAME snapshot code on the SAME run
                                  dir (ring_pipeline's idempotent resume: terminal rings
                                  skipped, TIMEOUT/UNRESOLVED re-run) -- the retry-wave
                                  primitive; items come from the registry, never the
                                  committed ledger (machine-local paths stay local)
                                  harvest is currently implemented for the two-phase C4
                                  NOCAT campaign: whole-set validation precedes every KB write
  ship -m <msg> <files...>        prove the requested files are the whole outbound unit ->
                                  commit -> one development gate -> push the exact tested
                                  commit to its configured upstream, with a serial lock (general harvest remains
                                  with the kb-ingest playbook; C4 NOCAT has the narrow verb above)
  audit                           the no-leak coverage audit
  query --sql <ro-sql> | --report <name>
                                  analysis face: free READ-ONLY SQL for exploration; NAMED
                                  committed reports for conclusions (the lead's ruling)
  agent state | next | step | enqueue | loop | gate | reclaim
                                  the autonomous work loop (scheduler over ledger `exec:`
                                  tasks -> untrusted executor backend -> mechanical
                                  adjudication -> ledger advance; loop drains to NOOP with
                                  lease/retry supervision, gate lists the async human-gate
                                  queue; design owner docs/design/agent-system.md)

Registry: <work>/campaigns.json (durable operational state, not canon).
Env manifest: assembled mechanically -- depot=<work>/depot, project=repo prototype/jl,
sysimage=latest matching Manifest hash if present, KB=repo kb, witness=<work>/wit_<id>.
"""
import argparse
import fcntl
import json
import math
import os
import signal
import shutil
import sqlite3
import subprocess
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
WORK = os.path.expanduser(os.environ.get("AUTOTQFT_WORK", "~/autoTQFT-data/work"))
REG = os.path.join(WORK, "campaigns.json")
PRODUCTION_EXTERNAL_SOURCE_ENVIRONMENT = frozenset({
    "AUTOTQFT_EXTERNAL_DB_ROOT",
    "ANYONWIKI_DIR",
    "GANNONHOEHN_DIR",
    "KAC_ARCHIVE",
    "KAC_BIN",
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
})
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

REPORTS = {
    "classification": "SELECT class_type, COUNT(*) FROM entries GROUP BY class_type ORDER BY 2 DESC",
    "spine-coverage": "SELECT (SELECT COUNT(DISTINCT entry_id) FROM spine_members)*1.0/COUNT(*) "
                      "AS entry_cover FROM entries",
    "windows": "SELECT ruleset, reach_rung, reach_completeness, COUNT(*) FROM entries "
               "WHERE ruleset IS NOT NULL GROUP BY 1,2,3",
    "rings-by-status": "SELECT ring, COUNT(*) n FROM entries GROUP BY ring ORDER BY n DESC LIMIT 20",
}


def _reg():
    return json.load(open(REG)) if os.path.exists(REG) else {"campaigns": {}}


def _save(reg):
    os.makedirs(WORK, exist_ok=True)
    json.dump(reg, open(REG, "w"), indent=1, sort_keys=True)


def _alive(pid):
    try:
        os.kill(int(pid), 0)
        return True
    except Exception:                                      # noqa: BLE001
        return False


def _acquire_ship_lock(lock):
    """Hold one process-scoped ship lock without an elapsed-time expiry."""
    os.makedirs(os.path.dirname(lock), exist_ok=True)
    handle = open(lock, "a+", encoding="utf-8")
    try:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        handle.close()
        raise SystemExit(
            "REFUSED: a ship is in flight (lock held); serialize commits")
    handle.seek(0)
    handle.truncate()
    handle.write(str(os.getpid()) + "\n")
    handle.flush()
    return handle


def _campaign_pgid(campaign):
    return int(campaign.get("pgid", campaign["pid"]))


def _campaign_group_exists(campaign):
    try:
        os.killpg(_campaign_pgid(campaign), 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def _campaign_group_commands(campaign):
    pgid = _campaign_pgid(campaign)
    rows = []
    for line in _sh(["ps", "-axo", "pgid=,command="]).stdout.splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) == 2 and parts[0].isdigit() and int(parts[0]) == pgid:
            rows.append(parts[1])
    return rows


def _campaign_markers(campaign):
    markers = set()
    for path in (campaign.get("run_dir"), campaign.get("snap_dir")):
        if path:
            markers.add(os.path.abspath(path))
            markers.add(os.path.realpath(path))
    return markers


def _campaign_commands_match(campaign, commands):
    markers = _campaign_markers(campaign)
    if not markers:
        return False
    for command in commands:
        executable = command.casefold()
        if (
            ("python" in executable or "julia" in executable) and
            any(marker in command for marker in markers)
        ):
            return True
    return False


def _campaign_alive(campaign):
    return (
        _campaign_group_exists(campaign) and
        _campaign_commands_match(
            campaign, _campaign_group_commands(campaign)))


def _terminate_campaign_group(campaign):
    """Terminate exactly the detached process group recorded at launch.

    A ring pipeline owns Julia descendants.  Signalling only its Python group
    leader can orphan the active exact worker and defeat both the memory
    envelope and serial-worker policy.
    """
    if not _campaign_group_exists(campaign):
        return False
    pgid = _campaign_pgid(campaign)
    commands = _campaign_group_commands(campaign)
    if not commands or not _campaign_commands_match(campaign, commands):
        raise RuntimeError(
            "process group %s does not match the recorded campaign" % pgid)
    os.killpg(pgid, signal.SIGTERM)
    return True


def _campaign_progress(campaign):
    """Return one current progress cardinality, never accumulated retry rows.

    A resumed ring campaign appends to its human log, so counting every status
    line makes one 18-item campaign appear as 36/18 after a single retry wave.
    The machine-readable run summary is overwritten per wave and preserves the
    campaign cardinality.  The capped log count remains a best-effort fallback
    while a first wave is still running or for older campaign kinds.
    """
    total = campaign.get("n_items")
    run_dir = campaign.get("run_dir")
    if run_dir:
        summary_path = os.path.join(run_dir, "run_summary.json")
        try:
            with open(summary_path) as fh:
                rows = json.load(fh).get("rows")
            if isinstance(rows, list):
                progress = len(rows)
                return min(progress, total) if isinstance(total, int) else progress
        except (OSError, ValueError, TypeError, AttributeError):
            pass
    log_path = campaign.get("log")
    if not log_path or not os.path.exists(log_path):
        return None
    try:
        with open(log_path, errors="replace") as fh:
            progress = sum("json  " in line for line in fh)
    except OSError:
        return None
    return min(progress, total) if isinstance(total, int) else progress


def _pipeline_command(
        kind, snapshot_directory, run_directory, items,
        budget, jobs, mem_envelope):
    if kind not in ("production", "nocat"):
        raise ValueError("pipeline command requires production or NOCAT kind")
    inner = [
        sys.executable,
        os.path.join(snapshot_directory, "prototype", "ring_pipeline.py"),
        "--run", run_directory, "--jobs", str(jobs),
        "--budget", str(budget)]
    inner.append("--no-ingest")
    if mem_envelope:
        inner += ["--mem-envelope-gb", str(mem_envelope)]
    inner += items
    return inner


def _resume_pipeline_command(
        campaign, *, budget_override=None, jobs_override=None,
        mem_envelope_override=None):
    """Build a production/NOCAT resume command with explicit resource overrides.

    Resource settings are operational controls, not scientific scope. In
    particular, a prior soft memory-pressure envelope must not become a
    permanent boundary merely because a campaign is being resumed.
    """
    budget = (
        campaign["budget"] if budget_override is None
        else int(budget_override))
    jobs = campaign["jobs"] if jobs_override is None else int(jobs_override)
    mem_envelope = (
        campaign.get("mem_envelope_gb", 0)
        if mem_envelope_override is None
        else float(mem_envelope_override))
    if budget < 0:
        raise ValueError("resume budget must be nonnegative")
    if jobs <= 0:
        raise ValueError("resume jobs must be positive")
    if not math.isfinite(mem_envelope) or mem_envelope < 0:
        raise ValueError("resume memory envelope must be finite and nonnegative")
    inner = _pipeline_command(
        campaign["kind"],
        campaign["snap_dir"],
        campaign["run_dir"],
        campaign["items"],
        budget,
        jobs,
        mem_envelope,
    )
    return inner, budget, jobs, mem_envelope


def _sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def _committed_manifest_path(value, label):
    path = os.path.realpath(
        value if os.path.isabs(value) else os.path.join(REPO, value))
    try:
        inside = os.path.commonpath([REPO, path]) == REPO
    except ValueError:
        inside = False
    if not inside:
        raise SystemExit(
            "REFUSED: %s manifest must live inside the repository" % label)
    relative = os.path.relpath(path, REPO)
    committed = _sh([
        "git", "-C", REPO, "cat-file", "-e", "HEAD:%s" % relative,
    ]).returncode == 0
    if not committed:
        raise SystemExit(
            "REFUSED: %s manifest is not present in HEAD; freeze the code "
            "and manifest before campaign launch" % label)
    return path, relative


def _archive_covers(relative, roots):
    return any(
        relative == root or relative.startswith(root.rstrip("/") + "/")
        for root in roots)


def _snapshot_production_inputs(
        snapshot_root, manifest_relative, source_spec_directory):
    """Validate and copy exact manifest-bound specs into the frozen snapshot."""
    manifest_path = os.path.join(snapshot_root, manifest_relative)
    source_spec_directory = os.path.realpath(source_spec_directory)
    if not os.path.isdir(source_spec_directory):
        raise SystemExit(
            "REFUSED: production specification directory is absent")
    command = [
        sys.executable,
        os.path.join(snapshot_root, "prototype", "production_specs.py"),
        "validate",
        manifest_path,
        source_spec_directory,
        "--repo", snapshot_root,
        "--require-autonomous",
    ]
    resolved = _sh(command)
    if resolved.returncode != 0:
        raise SystemExit(
            "REFUSED: production manifest/spec validation failed in the "
            "frozen snapshot: %s" %
            (resolved.stderr or resolved.stdout).strip()[-1000:])
    source_paths = [
        line.strip() for line in resolved.stdout.splitlines()
        if line.strip()
    ]
    if not source_paths:
        raise SystemExit(
            "REFUSED: production manifest resolved no specifications")
    target_directory = os.path.join(
        snapshot_root, "_manifest_bound_production_specs")
    os.makedirs(target_directory)
    for source in source_paths:
        source = os.path.realpath(source)
        try:
            inside = (
                os.path.commonpath(
                    [source_spec_directory, source]) ==
                source_spec_directory)
        except ValueError:
            inside = False
        if not inside or os.path.dirname(source) != source_spec_directory:
            raise SystemExit(
                "REFUSED: production manifest resolved a nonlocal spec path")
        shutil.copyfile(
            source, os.path.join(target_directory, os.path.basename(source)))

    rebound = _sh([
        sys.executable,
        os.path.join(snapshot_root, "prototype", "production_specs.py"),
        "validate",
        manifest_path,
        target_directory,
        "--repo", snapshot_root,
        "--require-autonomous",
    ])
    if rebound.returncode != 0:
        raise SystemExit(
            "REFUSED: copied production specifications failed frozen "
            "revalidation: %s" %
            (rebound.stderr or rebound.stdout).strip()[-1000:])
    items = [
        line.strip() for line in rebound.stdout.splitlines()
        if line.strip()
    ]
    manifest = json.load(open(manifest_path))
    if len(items) != manifest["n_specs"]:
        raise SystemExit(
            "REFUSED: frozen production specification count is inconsistent")
    return manifest, items


def _snapshot_production_environment(
        snapshot_root, manifest_relative, spec_directory, base_environment,
        *, verify_registry_closure=True):
    """Revalidate and install only the frozen production environment."""
    manifest_path = os.path.join(snapshot_root, manifest_relative)
    if verify_registry_closure:
        registry_check = _sh(
            [
                sys.executable,
                os.path.join(
                    snapshot_root,
                    "prototype",
                    "theory_boundary_registry_test.py"),
            ],
            cwd=snapshot_root,
        )
        if registry_check.returncode != 0:
            raise SystemExit(
                "REFUSED: frozen theory boundary registry is not closed over "
                "the production sources: %s" %
                (registry_check.stderr or registry_check.stdout).strip()[-1000:])
    validation = _sh([
        sys.executable,
        os.path.join(snapshot_root, "prototype", "production_specs.py"),
        "validate",
        manifest_path,
        spec_directory,
        "--repo", snapshot_root,
        "--require-autonomous",
    ])
    if validation.returncode != 0:
        raise SystemExit(
            "REFUSED: frozen production campaign no longer validates: %s" %
            (validation.stderr or validation.stdout).strip()[-1000:])
    manifest = json.load(open(manifest_path))
    registry = json.load(open(os.path.join(
        snapshot_root, "prototype", "theory_boundary_registry.json")))
    audited_controls = {
        control
        for entry in registry["entries"]
        for control in entry["controls"]
    }
    thread_controls = set(manifest["thread_environment"])
    environment = dict(base_environment)
    for key in (
            audited_controls |
            thread_controls |
            PRODUCTION_EXTERNAL_SOURCE_ENVIRONMENT):
        environment.pop(key, None)
    environment.update(manifest["solver_environment"])
    environment.update(manifest["thread_environment"])
    if any(
            key in environment
            for key in PRODUCTION_EXTERNAL_SOURCE_ENVIRONMENT):
        raise SystemExit(
            "REFUSED: production source firewall did not close")
    return environment


def _env_manifest(cid, snapshot=None, snap_dir=None):
    code_root = snap_dir or REPO
    project = os.path.join(code_root, "prototype", "jl")
    env = dict(os.environ)
    env.update({
        "JULIA_DEPOT_PATH": os.path.join(WORK, "depot"),
        "JULIA_VERIFY_PROJECT": project,
        "KB_DIR": os.path.join(REPO, "kb"),
        "WITNESS_DIR": os.path.join(WORK, "wit_%s" % cid),
        "AUTOTQFT_DATA": os.path.dirname(WORK),
    })
    if snapshot:
        env["AUTOTQFT_CODE_SNAPSHOT"] = snapshot
    r = _sh(["sh", os.path.join(project, "latest_sysimage.sh"), project, WORK])
    if r.stdout.strip():
        env["JULIA_SYSIMAGE"] = r.stdout.strip()
    return env


def _nocat_algorithm_env(env, algorithm, threads_per_worker=1):
    """Apply the committed NOCAT algorithm and within-worker thread policy."""
    env = dict(env)
    if threads_per_worker != 1:
        raise ValueError("the exact C4 worker currently supports one thread")
    for key in NOCAT_ALGORITHM_ENV | NOCAT_THREAD_ENV:
        env.pop(key, None)
    env.update({
        "AUTOTQFT_PENTAGON_ENGINE": algorithm["pentagon_engine"],
        "AUTOTQFT_PENTAGON_PRESOLVE": "1" if algorithm["pentagon_presolve"] else "0",
        "AUTOTQFT_PRESOLVE_UNITS": "1" if algorithm["presolve_m1_units"] else "0",
        "AUTOTQFT_PRESOLVE_BUDGET": str(algorithm["presolve_budget_seconds"]),
        "AUTOTQFT_PRESOLVE_MAX_POPS":
            str(algorithm["presolve_max_pops"]),
        "AUTOTQFT_PRESOLVE_FALLBACK_MAX_POPS":
            str(algorithm["presolve_fallback_max_pops"]),
        "AUTOTQFT_C4_CERTIFICATE_FIRST":
            "1" if algorithm["c4_certificate_first"] else "0",
        "AUTOTQFT_C4_GAUGE_BASIS": algorithm["c4_gauge_basis"],
        "AUTOTQFT_C4_CANDIDATE_SEARCH": algorithm["c4_candidate_search"],
        "AUTOTQFT_C4_CANDIDATE_WINDOW": str(algorithm["c4_candidate_window"]),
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


def cmd_status(args):
    reg = _reg()
    out = {"campaigns": [], "git": {}, "audit": None}
    for cid, c in sorted(reg["campaigns"].items()):
        live = _campaign_alive(c)
        prog = _campaign_progress(c)
        out["campaigns"].append({"id": cid, "kind": c["kind"], "pid": c["pid"],
                                 "live": live, "snapshot": c["snapshot"],
                                 "verdicted": prog, "total": c.get("n_items")})
    r = _sh(["git", "-C", REPO, "log", "--oneline", "-1"])
    out["git"]["head"] = r.stdout.strip()
    r = _sh(["git", "-C", REPO, "status", "--porcelain"])
    out["git"]["dirty_files"] = len([l for l in r.stdout.splitlines() if l.strip()])
    try:
        sys.path.insert(0, _HERE)
        import coverage_audit
        doc = coverage_audit.audit()
        out["audit"] = {
            "accounting_green": doc["accounting_green"],
            "audited_scope_complete": doc["audited_scope_complete"],
            "deferred": doc["deferred_total"],
            "leaks": doc["leaks_total"],
        }
    except Exception as e:                                 # noqa: BLE001
        out["audit"] = {"error": str(e)[:120]}
    if args.json:
        print(json.dumps(out, indent=1, sort_keys=True))
    else:
        for c in out["campaigns"]:
            print("%-14s %-10s pid=%-6s %-6s snap=%s  %s/%s" %
                  (c["id"], c["kind"], c["pid"], "LIVE" if c["live"] else "exited",
                   c["snapshot"], c["verdicted"], c["total"]))
        print("git:", out["git"]["head"], " dirty:", out["git"]["dirty_files"])
        print("audit:", out["audit"])


def cmd_launch(args):
    items = list(args.items)
    manifest_rel = None
    nocat_spec_dir = None
    production_spec_dir = None
    production_manifest = None
    nocat_algorithm = None
    jobs = 2 if args.jobs is None else args.jobs
    budget = (
        (0 if args.kind == "production" else 3600)
        if args.budget is None else args.budget)
    # Resource protection is opt-in for non-manifest launches.  The theory
    # development profile supplies 8 GiB explicitly; a hidden default must not
    # terminate an otherwise feasible scientific computation.
    mem_envelope = (
        0.0 if args.mem_envelope_gb is None else args.mem_envelope_gb)
    threads_per_worker = 1
    if jobs < 0:
        raise SystemExit("REFUSED: launch jobs must be nonnegative")
    if budget < 0:
        raise SystemExit("REFUSED: launch budget must be nonnegative")
    if not math.isfinite(mem_envelope) or mem_envelope < 0:
        raise SystemExit(
            "REFUSED: launch memory envelope must be finite and nonnegative")
    if args.kind == "production":
        if len(args.items) != 2:
            raise SystemExit(
                "production launch requires: "
                "<committed-manifest.json> <spec-dir>")
        worktree_status = _sh([
                "git", "-C", REPO, "status", "--porcelain",
                "--untracked-files=all",
        ])
        if worktree_status.returncode != 0:
            raise SystemExit(
                "REFUSED: could not establish the production worktree state")
        if worktree_status.stdout.strip():
            raise SystemExit(
                "REFUSED: autonomous production launch requires a clean "
                "worktree matching HEAD")
        _manifest, manifest_rel = _committed_manifest_path(
            args.items[0], "production")
        production_spec_dir = args.items[1]
        items = []
    elif args.kind == "nocat":
        if len(args.items) != 2:
            raise SystemExit("nocat launch requires: <committed-manifest.json> <spec-dir>")
        _manifest, manifest_rel = _committed_manifest_path(
            args.items[0], "NOCAT")
        nocat_spec_dir = args.items[1]

    sha = _sh(["git", "-C", REPO, "rev-parse", "HEAD"]).stdout.strip()
    cid = "%s-%s-%d" % (args.kind, sha[:8], int(time.time()) % 100000)
    snap = os.path.join(WORK, "snap_%s" % cid)
    os.makedirs(snap, exist_ok=True)
    archive_paths = ["prototype", "kb/registry"]
    if args.kind == "production":
        archive_paths.append("rings")
    if manifest_rel and not _archive_covers(manifest_rel, archive_paths):
        archive_paths.append(manifest_rel)
    if _sh(["git", "-C", REPO, "cat-file", "-e",
            "HEAD:kb/validity_events.jsonl"]).returncode == 0:
        archive_paths.append("kb/validity_events.jsonl")
    archive_command = ["git", "-C", REPO, "archive", "HEAD"]
    if args.kind != "production":
        archive_command += archive_paths
    tar = subprocess.Popen(archive_command, stdout=subprocess.PIPE)
    subprocess.run(["tar", "-x", "-C", snap], stdin=tar.stdout, check=True)
    tar.wait()
    if args.kind == "production":
        production_manifest, items = _snapshot_production_inputs(
            snap, manifest_rel, production_spec_dir)
    elif args.kind == "nocat":
        snap_manifest = os.path.join(snap, manifest_rel)
        man = json.load(open(snap_manifest))
        resolved = _sh([
            sys.executable, os.path.join(snap, "prototype", "nocat_recert.py"),
            "resolve", "--manifest", snap_manifest, "--spec-dir", nocat_spec_dir,
        ])
        if resolved.returncode != 0:
            raise SystemExit("NOCAT manifest resolution failed from the frozen snapshot: %s" %
                             (resolved.stderr or resolved.stdout).strip()[-500:])
        items = [line for line in resolved.stdout.splitlines() if line.strip()]
        policy = man["execution"]
        nocat_algorithm = policy["algorithm"]
        jobs = (
            int(policy["jobs"]) if args.jobs is None else args.jobs)
        threads_per_worker = int(policy["threads_per_worker"])
        budget = (
            int(policy["budget_seconds"])
            if args.budget is None else args.budget)
        mem_envelope = (
            float(policy["mem_envelope_gb"])
            if args.mem_envelope_gb is None else args.mem_envelope_gb)
        if jobs < 0 or budget < 0:
            raise SystemExit(
                "REFUSED: manifest jobs and budget must be nonnegative")
        if not math.isfinite(mem_envelope) or mem_envelope < 0:
            raise SystemExit(
                "REFUSED: manifest memory envelope must be finite and nonnegative")
    rundir = os.path.join(WORK, "run_%s" % cid)
    os.makedirs(rundir, exist_ok=True)
    log = os.path.join(rundir, "campaign.log")
    if args.kind in ("production", "nocat"):
        inner = _pipeline_command(
            args.kind, snap, rundir, items,
            budget, jobs, mem_envelope)
    elif args.kind in ("s2-ring", "s2-hex", "s2-spine", "s2-edges"):
        mode = args.kind.split("-", 1)[1]
        inner = [sys.executable, os.path.join(snap, "prototype", "s2_campaign.py"),
                 "--mode", mode, "--results", os.path.join(rundir, "results.jsonl"),
                 "--code", os.path.join(snap, "prototype"),
                 "--jobs", str(jobs), "--budget", str(budget)]
        if mem_envelope:
            inner += ["--mem-envelope-gb", str(mem_envelope)]
        inner += items
    else:
        raise SystemExit("unknown campaign kind %s" % args.kind)
    env = _env_manifest(cid, sha, snap)
    if production_manifest is not None:
        env = _snapshot_production_environment(
            snap, manifest_rel,
            os.path.dirname(items[0]), env)
        product_kb_staging = os.path.join(rundir, "product_kb_staging")
        os.makedirs(product_kb_staging)
        env["KB_DIR"] = product_kb_staging
    elif nocat_algorithm is not None:
        env = _nocat_algorithm_env(env, nocat_algorithm, threads_per_worker)
    with open(log, "w") as lf:
        proc = subprocess.Popen(inner, env=env, stdout=lf, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL, start_new_session=True)   # detached
    reg = _reg()
    reg["campaigns"][cid] = {"kind": args.kind, "pid": proc.pid, "pgid": proc.pid,
                             "snapshot": sha,
                             "snap_dir": snap, "run_dir": rundir, "log": log,
                             "n_items": len(items), "items": items,
                             "budget": budget, "jobs": jobs,
                             "threads_per_worker": threads_per_worker,
                             "mem_envelope_gb": mem_envelope,
                             "ingest": args.kind not in ("production", "nocat"),
                             "launched": int(time.time())}
    if manifest_rel:
        reg["campaigns"][cid]["manifest_rel"] = manifest_rel
        if nocat_algorithm is not None:
            reg["campaigns"][cid]["algorithm"] = nocat_algorithm
    _save(reg)
    print("launched %s pid=%d snapshot=%s run=%s" % (cid, proc.pid, sha, rundir))


def cmd_campaign(args):
    reg = _reg()
    if args.action == "list":
        for cid, c in sorted(reg["campaigns"].items()):
            print("%-24s %-10s pid=%-6s %s" % (cid, c["kind"], c["pid"],
                                               "LIVE" if _campaign_alive(c) else "exited"))
    elif args.action == "kill":
        c = reg["campaigns"][args.id]
        if not _campaign_alive(c):
            print("already exited")
        else:
            try:
                _terminate_campaign_group(c)
            except RuntimeError as exc:
                raise SystemExit("REFUSED: %s" % exc)
            print("killed process group", _campaign_pgid(c))
    elif args.action == "log":
        c = reg["campaigns"][args.id]
        print(open(c["log"]).read()[-4000:])
    elif args.action == "resume":
        c = reg["campaigns"][args.id]
        if _campaign_alive(c):
            raise SystemExit("REFUSED: campaign %s is still live (pid %s)"
                             % (args.id, c["pid"]))
        if c["kind"] not in ("production", "nocat"):
            raise SystemExit("resume is implemented for production/NOCAT campaigns only "
                             "(the s2 drivers own their own resume semantics)")
        items = c.get("items")
        if not items:
            raise SystemExit("REFUSED: registry entry %s has no recorded items; "
                             "record them in the registry first (machine-local paths "
                             "never go through the committed ledger)" % args.id)
        try:
            inner, budget, jobs, mem_envelope = _resume_pipeline_command(
                c, budget_override=args.budget, jobs_override=args.jobs,
                mem_envelope_override=args.mem_envelope_gb)
        except ValueError as exc:
            raise SystemExit("REFUSED: %s" % exc)
        env = _env_manifest(args.id, c["snapshot"], c["snap_dir"])
        if c["kind"] == "production":
            manifest_relative = c.get("manifest_rel")
            if not manifest_relative:
                raise SystemExit(
                    "REFUSED: production registry entry lacks its frozen manifest")
            env = _snapshot_production_environment(
                c["snap_dir"], manifest_relative,
                os.path.dirname(items[0]), env)
            product_kb_staging = os.path.join(
                c["run_dir"], "product_kb_staging")
            os.makedirs(product_kb_staging, exist_ok=True)
            env["KB_DIR"] = product_kb_staging
        elif c["kind"] == "nocat":
            algorithm = c.get("algorithm")
            if not isinstance(algorithm, dict):
                raise SystemExit("REFUSED: NOCAT registry entry lacks its frozen algorithm policy")
            env = _nocat_algorithm_env(
                env, algorithm, int(c.get("threads_per_worker", 1)))
        with open(c["log"], "a") as lf:
            proc = subprocess.Popen(inner, env=env, stdout=lf,
                                    stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL, start_new_session=True)
        c.update(pid=proc.pid, pgid=proc.pid, budget=budget, jobs=jobs,
                 mem_envelope_gb=mem_envelope,
                 resumed=int(time.time()))
        _save(reg)
        print("resumed %s pid=%d budget=%d run=%s" % (args.id, proc.pid, budget,
                                                      c["run_dir"]))
    elif args.action == "harvest":
        c = reg["campaigns"][args.id]
        if _campaign_alive(c):
            raise SystemExit("REFUSED: campaign %s is still live (pid %s)" %
                             (args.id, c["pid"]))
        if c["kind"] != "nocat" or not c.get("manifest_rel"):
            raise SystemExit("harvest is currently implemented for NOCAT campaigns only")
        manifest = os.path.join(c["snap_dir"], c["manifest_rel"])
        cmd = [sys.executable,
               os.path.join(c["snap_dir"], "prototype", "nocat_recert.py"),
               "harvest", "--manifest", manifest, "--run", c["run_dir"]]
        r = subprocess.run(cmd, env=_env_manifest(args.id, c["snapshot"], c["snap_dir"]),
                           capture_output=True, text=True)
        print((r.stdout + r.stderr).strip())
        if r.returncode != 0:
            raise SystemExit(r.returncode)


def _ship_upstream():
    """Resolve one explicit remote branch before creating the local commit."""
    branch = _sh([
        "git", "-C", REPO, "symbolic-ref", "--quiet", "--short", "HEAD",
    ], cwd=REPO)
    if branch.returncode != 0 or not (branch.stdout or "").strip():
        raise SystemExit(
            "REFUSED: ship requires a checked-out branch with a configured upstream")
    branch_name = (branch.stdout or "").strip()
    remote = _sh([
        "git", "-C", REPO, "config", "--get",
        "branch.%s.remote" % branch_name,
    ], cwd=REPO)
    merge = _sh([
        "git", "-C", REPO, "config", "--get",
        "branch.%s.merge" % branch_name,
    ], cwd=REPO)
    remote_name = (remote.stdout or "").strip()
    remote_ref = (merge.stdout or "").strip()
    if (remote.returncode != 0 or merge.returncode != 0 or
            not remote_name or remote_name == "." or
            not remote_ref.startswith("refs/heads/")):
        raise SystemExit(
            "REFUSED: ship requires one configured remote branch upstream")
    return remote_name, remote_ref


def _ship_status(files):
    return _sh([
        "git", "-C", REPO, "status", "--porcelain=v1", "-z",
        "--untracked-files=all", *files,
    ], cwd=REPO)


def cmd_ship(args):
    lock = os.path.join(WORK, "ops_ship.lock")
    lock_handle = _acquire_ship_lock(lock)
    try:
        remote_name, remote_ref = _ship_upstream()
        index = _sh([
            "git", "-C", REPO, "diff", "--cached", "--quiet", "--",
        ], cwd=REPO)
        if index.returncode == 1:
            raise SystemExit(
                "REFUSED: ship requires an initially empty index; review the "
                "already staged files first")
        if index.returncode != 0:
            raise SystemExit("REFUSED: ship could not inspect the initial index")

        whole_status = _ship_status([])
        selected_status = _ship_status(["--"] + list(args.files))
        if whole_status.returncode != 0 or selected_status.returncode != 0:
            raise SystemExit("REFUSED: ship could not inspect the requested file set")
        if (whole_status.stdout or "") != (selected_status.stdout or ""):
            raise SystemExit(
                "REFUSED: worktree changes exist outside the requested ship files")

        subprocess.run(
            ["git", "-C", REPO, "add", "--"] + args.files, check=True)
        staged = _sh([
            "git", "-C", REPO, "diff", "--cached", "--name-only", "-z",
        ], cwd=REPO)
        selected_staged = _sh([
            "git", "-C", REPO, "diff", "--cached", "--name-only", "-z",
            "--", *args.files,
        ], cwd=REPO)
        if (staged.returncode != 0 or selected_staged.returncode != 0 or
                not (staged.stdout or "")):
            raise SystemExit(
                "REFUSED: requested ship files produced no inspectable staged delta")
        if (staged.stdout or "") != (selected_staged.stdout or ""):
            raise SystemExit(
                "REFUSED: staged set exceeds the requested ship files")
        unstaged = _sh([
            "git", "-C", REPO, "diff", "--quiet", "--",
        ], cwd=REPO)
        untracked = _sh([
            "git", "-C", REPO, "ls-files", "--others", "--exclude-standard",
        ], cwd=REPO)
        if (unstaged.returncode not in (0, 1) or untracked.returncode != 0):
            raise SystemExit("REFUSED: ship could not close the staged file set")
        if unstaged.returncode == 1 or (untracked.stdout or "").strip():
            raise SystemExit(
                "REFUSED: worktree changed while the requested ship files were staged")

        subprocess.run(
            ["git", "-C", REPO, "commit", "-q", "-m", args.message],
            check=True)
        tested_head_result = _sh(
            ["git", "-C", REPO, "rev-parse", "HEAD"], cwd=REPO)
        if tested_head_result.returncode != 0:
            raise SystemExit(
                "REFUSED: committed locally, but its object could not be resolved")
        tested_head = (tested_head_result.stdout or "").strip()
        status = _sh(
            ["git", "-C", REPO, "status", "--porcelain=v1"], cwd=REPO)
        if status.returncode != 0 or (status.stdout or "").strip():
            raise SystemExit(
                "REFUSED: committed locally, but the worktree is not clean; "
                "the development gate was not started")
        g = subprocess.run(
            ["sh", os.path.join(REPO, "scripts", "prepush_suites.sh")],
            cwd=REPO)
        if g.returncode != 0:
            raise SystemExit(
                "REFUSED: committed locally, but development-push gate failed "
                "(exit %d); nothing was pushed" %
                g.returncode)
        current_head = _sh(
            ["git", "-C", REPO, "rev-parse", "HEAD"], cwd=REPO)
        if current_head.returncode != 0:
            raise SystemExit(
                "REFUSED: gate passed but current commit could not be resolved")
        if (current_head.stdout or "").strip() != tested_head:
            raise SystemExit(
                "REFUSED: HEAD changed while the development-push gate ran; "
                "the current commit was not tested")
        status = _sh(
            ["git", "-C", REPO, "status", "--porcelain=v1"], cwd=REPO)
        if status.returncode != 0 or (status.stdout or "").strip():
            raise SystemExit(
                "REFUSED: gate passed but the tested worktree is not clean")
        # The native hook normally owns direct pushes.  Ship has just run the
        # same gate after committing, so push the exact tested object and avoid
        # executing that identical gate a second time.
        r = _sh([
            "git", "-C", REPO, "push", "--no-verify", remote_name,
            tested_head + ":" + remote_ref], cwd=REPO)
        if r.returncode != 0:
            raise SystemExit(
                "REFUSED: exact tested commit was not pushed")
        lines = ((r.stdout or "") + (r.stderr or "")).strip().splitlines()
        print(lines[-1] if lines else "exact tested commit pushed")
    finally:
        fcntl.flock(lock_handle.fileno(), fcntl.LOCK_UN)
        lock_handle.close()


def cmd_audit(_args):
    sys.path.insert(0, _HERE)
    import coverage_audit
    doc = coverage_audit.audit()
    for s in doc["sets"]:
        flag = "OK " if s["unaccounted"] == 0 else "LEAK"
        print(flag, s["set"], "unaccounted=%d" % s["unaccounted"])
    print(
        "NO-LEAK ACCOUNTING:",
        "GREEN" if doc["accounting_green"] else
        "RED (%d)" % doc["leaks_total"])
    print(
        "AUDITED COVERAGE SCOPE:",
        "COMPLETE" if doc["audited_scope_complete"] else
        "OPEN (%d deferred)" % doc["deferred_total"])
    return 0 if doc["accounting_green"] else 1


def cmd_conformance(_args):
    """One command, any harness, any model vendor: broad contributor conformance."""
    checks = []

    def run(name, cmd):
        r = _sh(cmd, cwd=REPO)
        tail = ((r.stdout or "") + (r.stderr or "")).strip().splitlines()[-3:]
        checks.append((name, r.returncode == 0, tail))

    run("shell syntax", ["bash", "-n",
                         os.path.join(REPO, "scripts", "privacy_scan.sh"),
                         os.path.join(REPO, "scripts", "test_privacy_scan.sh"),
                         os.path.join(REPO, "scripts", "prepush_suites.sh"),
                         os.path.join(
                             REPO, "scripts", "scientific_milestone_suites.sh")])
    run("development-push gate", [
        "sh", os.path.join(REPO, "scripts", "prepush_suites.sh")])
    run("coverage audit", [sys.executable, os.path.join(_HERE, "coverage_audit.py")])
    run("adapter drift", [sys.executable,
                          os.path.join(REPO, "harness", "gen_adapters.py"), "--check"])
    hooks = _sh(["git", "-C", REPO, "config", "core.hooksPath"]).stdout.strip()
    ok = all(passed for _, passed, _t in checks)
    for name, passed, tail in checks:
        print("%-24s %s" % (name, "PASS" if passed else "FAIL"))
        if not passed:
            for l in tail:
                print("    " + l)
    if hooks != "scripts/githooks":
        print("%-24s WARN (run ./scripts/install_githooks.sh for the vendor-neutral"
              " commit/push gates)" % "git hooksPath")
    print("CONFORMANCE:", "PASS" if ok else "FAIL")
    raise SystemExit(0 if ok else 1)


def cmd_agent(args):
    sys.path.insert(0, os.path.join(REPO, "harness", "system"))
    import agent_system
    s = agent_system.AgentSystem()
    if args.action == "state":
        print(json.dumps(s.main_agent_state(), indent=1, sort_keys=True))
    elif args.action == "next":
        if args.scheduler == "main-agent":
            state = s.main_agent_state()
            for action in state["eligible_actions"]:
                print("%-12s %-24s %s" % (
                    action["task"], action["kind"], action["title"]))
            for row in state["visible_skips"]:
                print("%-12s SKIP %s" % (
                    row["task"], row["reason"]))
            if not state["eligible_actions"]:
                print("NOOP: no eligible agent task")
            elif state["fallback"]["action_fingerprint"]:
                fallback = [
                    action for action in state["eligible_actions"]
                    if action["action_fingerprint"] ==
                    state["fallback"]["action_fingerprint"]
                ][0]
                print("FIFO fallback:", fallback["task"])
        else:
            picks, skips = s.eligible()
            for t, d in picks:
                print("%-12s %-24s %s" % (
                    t["task"], d["kind"], t["title"]))
            for tid, reason in skips:
                print("%-12s SKIP %s" % (tid, reason))
            if not picks:
                print("NOOP: no eligible agent task")
    elif args.action == "step":
        if args.scheduler == "main-agent" and args.id is None:
            r = s.strategic_step(
                controller_backend=args.controller_backend,
                worker_backend=args.backend,
                controller_budget_s=args.controller_budget)
        else:
            r = s.step(
                backend=args.backend, task_id=args.id,
                budget_s=args.budget)
        print(json.dumps(r, indent=1, sort_keys=True))
        raise SystemExit(0 if r["verdict"] in ("ACCEPTED", "NOOP") else 1)
    elif args.action == "loop":
        while True:
            if args.scheduler == "main-agent":
                rs = s.strategic_loop(
                    controller_backend=args.controller_backend,
                    worker_backend=args.backend,
                    controller_budget_s=args.controller_budget,
                    max_steps=args.max_steps)
            else:
                rs = s.loop(
                    backend=args.backend, max_steps=args.max_steps)
            for r in rs:
                print(json.dumps(r, sort_keys=True), flush=True)
            bad = [r for r in rs if r["verdict"] in ("RUNNER_ERROR", "ABORT")]
            if bad:
                raise SystemExit(1)
            waiting = s.waiting(rs)
            if not (args.poll and waiting):
                raise SystemExit(0)
            print(json.dumps({"verdict": "POLL", "waiting": waiting,
                              "sleep_s": args.poll}, sort_keys=True), flush=True)
            time.sleep(args.poll)
    elif args.action == "gate":
        rows = s.gate()
        for t in rows:
            print("%-12s %s" % (t["task"], t["title"]))
            if t["notes"]:
                print("             %s" % t["notes"][-1])
        if not rows:
            print("human gate: empty")
    elif args.action == "reclaim":
        print(json.dumps({"reclaimed": s.reclaim()}))
    elif args.action == "enqueue":
        if not (args.id and args.title and args.kind):
            raise SystemExit("enqueue needs: agent enqueue <id> <title> --kind K "
                             "[--param k=v ...]")
        params = dict(p.split("=", 1) for p in (args.param or []))
        note = "exec: " + json.dumps({"kind": args.kind, "params": params},
                                     sort_keys=True)
        r = _sh([sys.executable, os.path.join(REPO, "scripts", "task_ledger.py"),
                 "add", args.id, args.title, "--note", note])
        print((r.stdout + r.stderr).strip())
        raise SystemExit(r.returncode)


def cmd_query(args):
    db = os.path.join(REPO, "kb", "index.sqlite")
    con = sqlite3.connect("file:%s?mode=ro" % db, uri=True)    # READ-ONLY enforced
    sql = REPORTS[args.report] if args.report else args.sql
    for row in con.execute(sql):
        print("\t".join(str(x) for x in row))


def main():
    ap = argparse.ArgumentParser(prog="autotqft", description="agent operations layer")
    sub = ap.add_subparsers(dest="verb", required=True)
    p = sub.add_parser("status"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("launch")
    p.add_argument("kind"); p.add_argument("items", nargs="+")
    p.add_argument(
        "--jobs", type=int, default=None,
        help="worker count; omitted uses the manifest policy or 2")
    p.add_argument(
        "--budget", type=int, default=None,
        help="per-item wall-clock limit in seconds; omitted uses the manifest "
             "policy or 3600, and 0 disables the limit")
    p.add_argument(
        "--mem-envelope-gb", type=float, default=None,
        help="soft per-worker memory watchdog; omitted uses the manifest policy "
             "or leaves it off, and 0 disables it")
    p = sub.add_parser("campaign")
    p.add_argument("action", choices=["list", "kill", "log", "resume", "harvest"])
    p.add_argument("id", nargs="?")
    p.add_argument(
        "--budget", type=int,
        help="resume wall-clock limit in seconds; 0 disables the limit")
    p.add_argument("--jobs", type=int)
    p.add_argument(
        "--mem-envelope-gb", type=float,
        help="resume override for the soft per-worker memory pressure envelope; "
             "0 disables it")
    p = sub.add_parser("ship")
    p.add_argument("-m", "--message", required=True); p.add_argument("files", nargs="+")
    sub.add_parser("audit")
    sub.add_parser("conformance")
    p = sub.add_parser("agent")
    p.add_argument("action", choices=["state", "next", "step", "enqueue", "loop",
                                      "gate", "reclaim"])
    p.add_argument("id", nargs="?"); p.add_argument("title", nargs="?")
    p.add_argument("--kind"); p.add_argument("--param", action="append")
    p.add_argument("--backend", default="claude-cli",
                   choices=["claude-cli", "openai-compat", "fake"])
    p.add_argument(
        "--controller-backend", default="claude-cli",
        choices=["claude-cli", "openai-compat", "fake"],
        help="main-agent scheduler only; worker tasks still use --backend")
    p.add_argument(
        "--scheduler", default="main-agent",
        choices=["main-agent", "fifo"],
        help="step/loop default to constrained main-agent nomination; fifo is "
             "the explicit deterministic fallback/debug surface")
    p.add_argument(
        "--controller-budget", type=int, default=300,
        help="operational main-agent session watchdog; 0 disables it, and a "
             "stop falls back to FIFO without consuming a task attempt")
    p.add_argument("--budget", type=int, default=None)
    p.add_argument("--max-steps", type=int, default=20)
    p.add_argument("--poll", type=int, default=0,
                   help="loop only: sleep N seconds and re-check while tasks are "
                        "WAITING (campaign still live); 0 = exit on WAITING")
    p = sub.add_parser("query")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--sql"); g.add_argument("--report", choices=sorted(REPORTS))
    args = ap.parse_args()
    {"status": cmd_status, "launch": cmd_launch, "campaign": cmd_campaign,
     "ship": cmd_ship, "audit": cmd_audit, "query": cmd_query,
     "conformance": cmd_conformance, "agent": cmd_agent}[args.verb](args)


if __name__ == "__main__":
    main()
