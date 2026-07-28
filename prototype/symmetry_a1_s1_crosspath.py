"""Governed category/symmetry cross-path replay for A1 level one.

The category phase receives only the released L0 ``R2_001`` fusion tensor.  It
must finish and freeze its strict complete F/R evidence before the comparison
phase imports or reads the A1 symmetry release.  The finite manifest contains
no expected F table, R table, or spine identity.

This closes one concrete dual-lane agreement proposition.  It is not a rank
census, an expansion of the A1 family manifest, a unitarity proof, a novelty
claim, or a product ingestion path.
"""

import argparse
import copy
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

import braided_campaign as BRAIDED
import canonical_identity as CI
import category_l0_canon as L0_CANON
import db_schema
import kb_identity_v2 as K2


MANIFEST_SCHEMA = "symmetry-category-crosspath-manifest@v1"
RUN_SCHEMA = "symmetry-category-crosspath-run@v1"
COMPARISON_SCHEMA = "symmetry-category-crosspath-replay@v1"
RELEASE_SCHEMA = "symmetry-category-crosspath-release@v1"
PROMOTION_SCHEMA = "symmetry-category-crosspath-promotion@v1"
CLAIM_GRADE = "FULL_CATEGORY_CROSSPATH_REPLAYED"

MANIFEST_RELATIVE = (
    "prototype/campaigns/"
    "symmetry_a1_s1_category_crosspath_level_1_v1.json")
RELEASE_ROOT_RELATIVE = (
    "symmetry/a1_s1_category_crosspath_level_1_release_v1")
RUN_FILE = "run.json"
CATEGORY_REPLAY_FILE = "category_replay.json"
COMPARISON_FILE = "crosspath_replay.json"
RELEASE_FILE = "release.json"
PROMOTION_FILE = "promotion_attestation.json"
CATEGORY_ROOT = "category"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_COMMIT = re.compile(r"^[0-9a-f]{40}$")
_SAFE_RELATIVE = re.compile(
    r"^(?!/)(?!.*//)(?!.*(?:^|/)\.{1,2}(?:/|$))"
    r"(?!.*\\)(?!.*\/$)[^\x00]+$")

EXPECTED_SCIENTIFIC_CONTRACT = {
    "category_input": "N_only_spec@v3_scalar_from_category-l0-canon@v1",
    "f_coverage": "full_ideal_child_chart_atlas",
    "f_equivalence": "equivalence@v1:Aut(N)_semidirect_Gauge",
    "braided_coverage":
        "all_raw_hexagon_solutions_per_certified_f_table",
    "braided_equivalence": BRAIDED.JOINT_EQUIVALENCE_RULESET,
    "independent_category_replay": "braided-result-replay@v1",
    "symmetry_replay": "symmetry-a1-s1-independent-replay@v1",
    "crosspath_comparison":
        "collision_safe_exact_joint_F_R_spine_identity",
}
EXPECTED_PHASE_CONTRACT = {
    "solve_reads_symmetry_release": False,
    "comparison_starts_after_category_evidence_frozen": True,
    "external_source_input_used": False,
    "prior_product_kb_input_used": False,
    "product_ingest_performed": False,
}
EXPECTED_CLAIM_BOUNDARIES = {
    "complete_exact_N_F_R_for_selected_member": True,
    "global_category_census_claimed": False,
    "unlisted_symmetry_parameter_claimed": False,
    "compatible_unitarity_claimed": False,
    "external_union_evaluated": False,
    "novelty_claimed": False,
    "microscopic_realization_claimed": False,
    "topological_phase_claimed": False,
}


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _file_bytes(path, label):
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError as exc:
        raise ValueError("%s is unavailable" % label) from exc


def _exact_json_file(path, label, *, require_canonical=False):
    raw = _file_bytes(path, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, json.JSONDecodeError) as exc:
        raise ValueError("%s is not strict exact JSON" % label) from exc
    if require_canonical and CI.canonical_bytes(document) != raw:
        raise ValueError("%s is not canonical exact JSON" % label)
    return document, raw


def _unique_json_object(pairs):
    document = {}
    for key, value in pairs:
        if key in document:
            raise ValueError("duplicate JSON key %r" % key)
        document[key] = value
    return document


def _reject_json_constant(value):
    raise ValueError("non-standard JSON numeric constant %r" % value)


def _json_file(path, label):
    """Load solver evidence with duplicate rejection but permit finite telemetry.

    ``ring_result@v2`` intentionally contains approximate diagnostic and timing
    floats alongside its exact proof objects.  Such bytes are never canonical
    identities; they remain raw-hash bound and schema checked instead.
    """
    raw = _file_bytes(path, label)
    try:
        document = json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=_reject_json_constant)
    except (UnicodeDecodeError, ValueError, json.JSONDecodeError) as exc:
        raise ValueError("%s is not duplicate-free finite JSON" % label) from exc
    return document, raw


def _git(repo, *arguments):
    completed = subprocess.run(
        ["git", "-C", repo, *arguments],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False)
    if completed.returncode != 0:
        raise ValueError("cross-path Git precondition failed")
    return completed.stdout


def _repo_path(repo, relative, *, require_file=True):
    if not isinstance(relative, str) or _SAFE_RELATIVE.fullmatch(relative) is None:
        raise ValueError("cross-path repository path is unsafe")
    root = os.path.realpath(repo)
    path = os.path.realpath(os.path.join(root, *relative.split("/")))
    if os.path.commonpath([root, path]) != root:
        raise ValueError("cross-path repository path escapes the repository")
    if require_file and not os.path.isfile(path):
        raise ValueError("cross-path repository file is unavailable")
    return path


def _outside_repository(path, repo):
    output = os.path.realpath(os.path.abspath(path))
    root = os.path.realpath(os.path.abspath(repo))
    if output == root or os.path.commonpath([root, output]) == root:
        raise ValueError("cross-path work evidence must live outside the repository")
    return output


def _require_source_blind_environment(environment=None):
    environment = os.environ if environment is None else environment
    forbidden = set(BRAIDED.EXTERNAL_SOURCE_ENVIRONMENT) | {"KB_DIR"}
    present = sorted(name for name in forbidden if name in environment)
    if present:
        raise ValueError(
            "cross-path category phase sees forbidden inputs: " +
            ", ".join(present))


def _clean_snapshot(repo):
    if _git(repo, "status", "--porcelain=v1", "--untracked-files=all"):
        raise ValueError("cross-path execution requires a clean worktree")
    snapshot = _git(repo, "rev-parse", "HEAD").decode("ascii").strip()
    tree = _git(repo, "rev-parse", "HEAD^{tree}").decode("ascii").strip()
    if _COMMIT.fullmatch(snapshot) is None or _COMMIT.fullmatch(tree) is None:
        raise ValueError("cross-path snapshot is not a full Git identity")
    return snapshot, tree


def _validate_historical_snapshot(repo, snapshot, tree):
    if _COMMIT.fullmatch(str(snapshot)) is None or _COMMIT.fullmatch(
            str(tree)) is None:
        raise ValueError("cross-path historical snapshot is malformed")
    if _git(repo, "cat-file", "-t", snapshot).strip() != b"commit":
        raise ValueError("cross-path historical snapshot is unavailable")
    historical_tree = _git(
        repo, "rev-parse", snapshot + "^{tree}").decode("ascii").strip()
    if historical_tree != tree:
        raise ValueError("cross-path historical tree binding differs")


def _install_bytes(path, raw):
    directory = os.path.dirname(path)
    os.makedirs(directory, exist_ok=True)
    pending = path + ".pending-" + _sha256(raw)
    if os.path.exists(path):
        if os.path.islink(path) or _file_bytes(path, "resumed artifact") != raw:
            raise ValueError("resumed cross-path artifact differs")
        if os.path.exists(pending):
            if os.path.islink(pending) or _file_bytes(
                    pending, "resumed pending artifact") != raw:
                raise ValueError("resumed pending cross-path artifact differs")
            os.unlink(pending)
        return _sha256(raw)
    try:
        with open(pending, "xb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
    except FileExistsError:
        if os.path.islink(pending) or _file_bytes(
                pending, "resumed pending artifact") != raw:
            raise ValueError("resumed pending cross-path artifact differs")
    try:
        os.link(pending, path)
    except FileExistsError:
        if os.path.islink(path) or _file_bytes(path, "resumed artifact") != raw:
            raise ValueError("resumed cross-path artifact differs")
    os.unlink(pending)
    directory_fd = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(directory_fd)
    finally:
        os.close(directory_fd)
    return _sha256(raw)


def _write_document(path, document):
    return _install_bytes(path, CI.canonical_bytes(document))


def _manifest(repo):
    path = _repo_path(repo, MANIFEST_RELATIVE)
    document, raw = _exact_json_file(path, "cross-path manifest")
    required = {
        "schema", "id", "claim", "category_target", "symmetry_target",
        "scientific_contract", "phase_contract", "resource_policy",
        "claim_boundaries",
    }
    if not isinstance(document, dict):
        raise ValueError("cross-path manifest is not an object")
    category = document.get("category_target", {})
    symmetry = document.get("symmetry_target", {})
    if (
            set(document) != required or
            document.get("schema") != MANIFEST_SCHEMA or
            document.get("id") != "a1-s1-category-crosspath-level-1-v1" or
            not isinstance(document.get("claim"), str) or
            not document["claim"] or
            category != {
                "ring": "R2_001",
                "categorical_rank": 2,
                "canon_position": 1,
                "canon_manifest": L0_CANON.MANIFEST_RELATIVE,
                "canon_rank_file": "rings/rings_rank2.json",
                "accepted_ring_list_sha256":
                    "f418cb42698c9a2fbbb6947a59ab11a069068284ee209a8ab692c520186fbee3",
                "based_ring_identity_id":
                    "BR2-sha256-194b1a4bb1e91895d8fd02dcf1069f0bb603090cd31ae7226490557d230f7b49",
            } or
            symmetry != {
                "family_release":
                    "symmetry/a1_s1_levels_1_4_release_v1",
                "level": 1,
            } or
            document.get("scientific_contract") !=
                EXPECTED_SCIENTIFIC_CONTRACT or
            document.get("phase_contract") != EXPECTED_PHASE_CONTRACT or
            document.get("resource_policy") != BRAIDED.RESOURCE_POLICY or
            document.get("claim_boundaries") != EXPECTED_CLAIM_BOUNDARIES):
        raise ValueError("cross-path manifest has changed scientific meaning")
    return document, raw


def _category_origin(repo, manifest):
    canon_manifest, documents = L0_CANON.load_canon(repo)
    target = manifest["category_target"]
    rows = {
        row["categorical_rank"]: row
        for row in canon_manifest["rank_files"]}
    row = rows.get(target["categorical_rank"])
    if row is None or row["file"] != target["canon_rank_file"]:
        raise ValueError("cross-path target is absent from the released L0 canon")
    _canon_row, leaf, spec = BRAIDED._canon_spec(repo, target["ring"])
    identity = K2.mint_based_ring_identity(
        spec["labels"], spec["unit"], spec["N"])
    if (
            row["accepted_ring_list_sha256"] !=
                target["accepted_ring_list_sha256"] or
            identity["id"] != target["based_ring_identity_id"] or
            documents[target["categorical_rank"]]["replay"]["rings"][
                target["canon_position"] - 1] != leaf or
            spec.get("F") != {} or spec.get("R") != {} or
            spec.get("cat") != ""):
        raise ValueError("cross-path N-only origin binding differs")
    canon_path = _repo_path(repo, target["canon_manifest"])
    rank_path = _repo_path(repo, target["canon_rank_file"])
    canon_raw = _file_bytes(canon_path, "category L0 canon manifest")
    rank_raw = _file_bytes(rank_path, "category L0 rank file")
    if _sha256(rank_raw) != row["sha256"]:
        raise ValueError("cross-path L0 rank-file bytes differ")
    origin = {
        "canon_manifest": {
            "file": target["canon_manifest"],
            "sha256": _sha256(canon_raw),
        },
        "rank_file": {
            "file": target["canon_rank_file"],
            "sha256": _sha256(rank_raw),
            "accepted_ring_list_sha256":
                row["accepted_ring_list_sha256"],
        },
        "categorical_rank": target["categorical_rank"],
        "canon_position": target["canon_position"],
        "accepted_ring_sha256": _sha256(CI.canonical_bytes(leaf)),
        "based_ring_identity": identity,
    }
    CI.canonical_bytes(origin)
    return origin, spec


def _relative_artifact(path):
    if not isinstance(path, str) or _SAFE_RELATIVE.fullmatch(path) is None:
        raise ValueError("cross-path artifact reference is unsafe")
    return path


def _referenced_category_files(result):
    references = {"ring_result.json"}
    for row in result["f_classes"]:
        references.add(_relative_artifact(row["spec"]))
    for row in result["braidings"]:
        references.add(_relative_artifact(row["spec"]))
    coverage = result["f_completeness"]["coverage"]
    for leaf in coverage.get("atlas", {}).get("leaves", []):
        references.add(_relative_artifact(leaf["witness"]["file"]))
    for row in result["hex_completeness"]:
        references.add(_relative_artifact(row["witness"]["file"]))
    return sorted(references)


def _validate_run_summary(summary, ring):
    required = {
        "schema", "n_specs", "counts", "rows", "jobs",
        "jobs_requested", "budget_seconds",
        "aggregate_worker_tree_memory_envelope_gb",
        "global_f_coverage_requested",
        "global_f_completeness_requested", "f_coverage_route",
        "global_braided_completeness_requested", "peak_child_rss_gb",
        "ingest", "total_seconds",
    }
    if (
            not isinstance(summary, dict) or set(summary) != required or
            summary.get("schema") != "ring_pipeline_run@v1" or
            summary.get("n_specs") != 1 or
            summary.get("counts") != {"OK": 1} or
            summary.get("rows") != [{
                "spec": ring + ".json", "ring": ring, "status": "OK"}] or
            summary.get("jobs") != 1 or
            summary.get("jobs_requested") != 1 or
            summary.get("budget_seconds") != 0 or
            summary.get("aggregate_worker_tree_memory_envelope_gb") != 0 or
            summary.get("global_f_coverage_requested") is not True or
            summary.get("global_f_completeness_requested") is not True or
            summary.get("f_coverage_route") != "full_ideal_atlas" or
            summary.get("global_braided_completeness_requested") is not True or
            summary.get("ingest") is not False):
        raise ValueError("cross-path run summary weakens the strict solve")
    return summary


def _validate_strict_result(result, spec, snapshot):
    db_schema.validate_ring_result(result)
    BRAIDED._validate_parent_only_result_shape(result)
    fcomp = result.get("f_completeness", {})
    coverage = fcomp.get("coverage", {})
    fquotient = fcomp.get("quotient", {})
    braided = result.get("braided_completeness", {})
    bquotient = braided.get("quotient", {})
    env = result.get("env", {})
    if (
            result.get("ring") != spec["ring"] or
            result.get("source") != {"git_sha": snapshot} or
            result.get("object") != BRAIDED._fusion_tensor_object(spec) or
            result.get("pipeline_status") != "OK" or
            result.get("budget_s") != 0.0 or
            result.get("output_authority") != BRAIDED.OUTPUT_AUTHORITY or
            env.get("global_f_coverage_requested") is not True or
            env.get("global_f_completeness_requested") is not True or
            env.get("global_braided_completeness_requested") is not True or
            env.get("f_coverage_route") != "full_ideal_atlas" or
            env.get("nocat_audit_requested") is not False or
            env.get("julia_threads") != 1 or
            result.get("pentagon", {}).get("status") != "SOLVED" or
            fcomp.get("certified") is not True or
            coverage.get("certified") is not True or
            coverage.get("route") != "full_ideal_child_chart_atlas" or
            coverage.get("scope") != "all_nondegenerate_gauge_orbits" or
            fquotient.get("certified") is not True or
            fquotient.get("equivalence") !=
                EXPECTED_SCIENTIFIC_CONTRACT["f_equivalence"] or
            braided.get("certified") is not True or
            braided.get("parent_f_completeness") is not True or
            braided.get("solution_coverage", {}).get("certified") is not True or
            braided.get("solution_coverage", {}).get("scope") !=
                EXPECTED_SCIENTIFIC_CONTRACT["braided_coverage"] or
            bquotient.get("certified") is not True or
            bquotient.get("gauge_action_ruleset") !=
                BRAIDED.JOINT_EQUIVALENCE_RULESET or
            any(row.get("certified") is not True
                for row in result.get("hex_completeness", [])) or
            len(result.get("hex_completeness", [])) !=
                len(result.get("f_classes", []))):
        raise ValueError("cross-path result lacks strict global F/R authority")
    return result


def _artifact_rows(raw_run_root, result, spec_raw):
    rows = [{
        "file": CATEGORY_ROOT + "/" + result["ring"] + ".json",
        "sha256": _sha256(spec_raw),
        "source": None,
        "raw": spec_raw,
    }]
    summary_path = os.path.join(raw_run_root, "run_summary.json")
    summary, summary_raw = _json_file(
        summary_path, "cross-path run summary")
    _validate_run_summary(summary, result["ring"])
    rows.append({
        "file": CATEGORY_ROOT + "/run_summary.json",
        "sha256": _sha256(summary_raw),
        "source": summary_path,
        "raw": summary_raw,
    })
    ring_root = os.path.join(raw_run_root, result["ring"])
    for relative in _referenced_category_files(result):
        source = os.path.realpath(os.path.join(ring_root, *relative.split("/")))
        if os.path.commonpath([os.path.realpath(ring_root), source]) != os.path.realpath(
                ring_root) or not os.path.isfile(source) or os.path.islink(source):
            raise ValueError("cross-path referenced category artifact is unavailable")
        raw = _file_bytes(source, "cross-path category artifact")
        rows.append({
            "file": CATEGORY_ROOT + "/" + result["ring"] + "/" + relative,
            "sha256": _sha256(raw),
            "source": source,
            "raw": raw,
        })
    rows.sort(key=lambda row: row["file"])
    if len({row["file"] for row in rows}) != len(rows):
        raise ValueError("cross-path category artifact set repeats a path")
    return rows


def _run_document(
        manifest, manifest_raw, snapshot, tree, origin, spec, artifact_rows):
    document = {
        "schema": RUN_SCHEMA,
        "code_snapshot": snapshot,
        "code_tree": tree,
        "manifest": {
            "file": MANIFEST_RELATIVE,
            "sha256": _sha256(manifest_raw),
            "id": manifest["id"],
        },
        "category_origin": origin,
        "category_input_spec_sha256": _sha256(CI.canonical_bytes(spec)),
        "category_artifacts": [
            {"file": row["file"], "sha256": row["sha256"]}
            for row in artifact_rows],
        "solver_contract": {
            "environment": copy.deepcopy(BRAIDED.FROZEN_SOLVER_ENVIRONMENT),
            "ring_worker_count": 1,
            "threads_per_worker": 1,
            "operational_wall_time_seconds_per_ring": 0,
            "aggregate_worker_tree_memory_envelope_gb": 0,
            "ingest": False,
        },
        "phase_contract": copy.deepcopy(EXPECTED_PHASE_CONTRACT),
        "resource_policy": copy.deepcopy(BRAIDED.RESOURCE_POLICY),
    }
    CI.canonical_bytes(document)
    return document


def _category_phase_expected_files(run):
    return {
        RUN_FILE,
        CATEGORY_REPLAY_FILE,
        *(row["file"] for row in run["category_artifacts"]),
    }


def _actual_files(root):
    files = set()
    for directory, subdirectories, filenames in os.walk(root):
        if any(os.path.islink(os.path.join(directory, name))
               for name in subdirectories + filenames):
            raise ValueError("cross-path evidence contains a symlink")
        for filename in filenames:
            relative = os.path.relpath(
                os.path.join(directory, filename), root).replace(os.sep, "/")
            files.add(relative)
    return files


def _load_category_phase(root, *, fresh_replay=True, allow_comparison=True,
                         repo=REPO):
    root = os.path.realpath(os.path.abspath(root))
    run, _run_raw = _exact_json_file(
        os.path.join(root, RUN_FILE), "cross-path run", require_canonical=True)
    required_run = {
        "schema", "code_snapshot", "code_tree", "manifest",
        "category_origin", "category_input_spec_sha256",
        "category_artifacts", "solver_contract", "phase_contract",
        "resource_policy",
    }
    if (
            not isinstance(run, dict) or set(run) != required_run or
            run.get("schema") != RUN_SCHEMA or
            run.get("phase_contract") != EXPECTED_PHASE_CONTRACT or
            run.get("resource_policy") != BRAIDED.RESOURCE_POLICY or
            run.get("solver_contract") != {
                "environment": BRAIDED.FROZEN_SOLVER_ENVIRONMENT,
                "ring_worker_count": 1,
                "threads_per_worker": 1,
                "operational_wall_time_seconds_per_ring": 0,
                "aggregate_worker_tree_memory_envelope_gb": 0,
                "ingest": False,
            }):
        raise ValueError("cross-path run envelope is invalid")
    _validate_historical_snapshot(
        repo, run["code_snapshot"], run["code_tree"])
    manifest, manifest_raw = _manifest(repo)
    if run["manifest"] != {
            "file": MANIFEST_RELATIVE,
            "sha256": _sha256(manifest_raw),
            "id": manifest["id"]}:
        raise ValueError("cross-path run manifest binding differs")
    expected_origin, expected_spec = _category_origin(repo, manifest)
    if (run["category_origin"] != expected_origin or
            run["category_input_spec_sha256"] !=
            _sha256(CI.canonical_bytes(expected_spec))):
        raise ValueError("cross-path category origin differs")
    rows = run["category_artifacts"]
    if (
            not isinstance(rows, list) or not rows or
            any(not isinstance(row, dict) for row in rows) or
            [row.get("file") for row in rows] !=
                sorted(row.get("file") for row in rows) or
            len({row.get("file") for row in rows}) != len(rows) or
            any(set(row) != {"file", "sha256"} or
                _SAFE_RELATIVE.fullmatch(str(row.get("file"))) is None or
                _SHA256.fullmatch(str(row.get("sha256"))) is None
                for row in rows)):
        raise ValueError("cross-path category artifact manifest is invalid")
    for row in rows:
        path = os.path.join(root, *row["file"].split("/"))
        if _sha256(_file_bytes(path, "cross-path category artifact")) != row[
                "sha256"]:
            raise ValueError("cross-path category artifact digest differs")
    spec_path = os.path.join(
        root, CATEGORY_ROOT, manifest["category_target"]["ring"] + ".json")
    spec = db_schema.load_scalar_spec(spec_path)
    if spec != expected_spec:
        raise ValueError("cross-path persisted N-only spec differs")
    ring_root = os.path.join(
        root, CATEGORY_ROOT, manifest["category_target"]["ring"])
    result_path = os.path.join(ring_root, "ring_result.json")
    result, _result_raw = _json_file(
        result_path, "cross-path ring result")
    _validate_strict_result(result, spec, run["code_snapshot"])
    summary, _summary_raw = _json_file(
        os.path.join(root, CATEGORY_ROOT, "run_summary.json"),
        "cross-path run summary")
    _validate_run_summary(summary, result["ring"])
    referenced = {
        CATEGORY_ROOT + "/" + result["ring"] + ".json",
        CATEGORY_ROOT + "/run_summary.json",
        *(CATEGORY_ROOT + "/" + result["ring"] + "/" + relative
          for relative in _referenced_category_files(result)),
    }
    if {row["file"] for row in rows} != referenced:
        raise ValueError("cross-path category artifact universe differs")
    replay, _replay_raw = _exact_json_file(
        os.path.join(root, CATEGORY_REPLAY_FILE),
        "cross-path category replay", require_canonical=True)
    if (
            replay.get("schema") != "braided-result-replay@v1" or
            replay.get("ring") != result["ring"] or
            replay.get("replayed") is not True or
            replay.get("ring_result_sha256") !=
                _sha256(_file_bytes(result_path, "cross-path ring result")) or
            not BRAIDED._all_true(replay.get("checks", {}))):
        raise ValueError("cross-path persisted category replay is incomplete")
    if fresh_replay:
        current_replay = BRAIDED._replay_result(
            result_path, run["code_snapshot"], 1, repo=repo)
        if current_replay != replay:
            raise ValueError("cross-path category replay did not reproduce")
    expected_files = _category_phase_expected_files(run)
    actual = _actual_files(root)
    if allow_comparison:
        expected_files.add(COMPARISON_FILE)
    if actual != expected_files:
        raise ValueError("cross-path evidence file universe differs")
    return manifest, run, spec, result, replay


def solve_category(output_root, *, repo=REPO):
    """Freeze strict category evidence without importing the symmetry lane."""
    _require_source_blind_environment()
    snapshot, tree = _clean_snapshot(repo)
    output_root = _outside_repository(output_root, repo)
    if os.path.exists(os.path.join(output_root, RUN_FILE)):
        manifest, run, _spec, _result, replay = _load_category_phase(
            output_root, fresh_replay=True, allow_comparison=False, repo=repo)
        if run["code_snapshot"] != snapshot:
            raise ValueError("resumed cross-path evidence uses another snapshot")
        return {"manifest": manifest, "run": run, "category_replay": replay}
    if os.path.exists(output_root) and _actual_files(output_root):
        raise ValueError("cross-path output root contains incomplete evidence")
    parent = os.path.dirname(output_root)
    os.makedirs(parent, exist_ok=True)
    manifest, manifest_raw = _manifest(repo)
    origin, spec = _category_origin(repo, manifest)
    spec_raw = CI.canonical_bytes(spec)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-a1-crosspath-category-", dir=parent) as temporary:
        spec_path = os.path.join(temporary, spec["ring"] + ".json")
        with open(spec_path, "wb") as handle:
            handle.write(spec_raw)
        raw_run_root = os.path.join(temporary, "run")
        environment = BRAIDED.algorithm_environment(
            code_snapshot=snapshot, threads_per_worker=1)
        for name in set(BRAIDED.EXTERNAL_SOURCE_ENVIRONMENT) | {
                "KB_DIR", "AUTOTQFT_DATA", "OUT"}:
            environment.pop(name, None)
        command = [
            sys.executable,
            os.path.join(repo, "prototype", "ring_pipeline.py"),
            spec_path,
            "--run", raw_run_root,
            "--jobs", "1",
            "--budget", "0",
            "--mem-envelope-gb", "0",
            "--no-ingest",
        ]
        completed = subprocess.run(
            command, cwd=repo, env=environment,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, check=False)
        if completed.returncode != 0:
            lines = completed.stdout.strip().splitlines()
            raise ValueError(
                "cross-path category solver failed: " +
                (lines[-1] if lines else "no diagnostic"))
        result_path = os.path.join(
            raw_run_root, spec["ring"], "ring_result.json")
        result, _result_raw = _json_file(
            result_path, "cross-path raw ring result")
        _validate_strict_result(result, spec, snapshot)
        replay = BRAIDED._replay_result(
            result_path, snapshot, 1, repo=repo)
        artifact_rows = _artifact_rows(
            raw_run_root, result, spec_raw)
        run = _run_document(
            manifest, manifest_raw, snapshot, tree, origin, spec,
            artifact_rows)
        os.makedirs(output_root, exist_ok=True)
        _write_document(os.path.join(output_root, RUN_FILE), run)
        for row in artifact_rows:
            _install_bytes(
                os.path.join(output_root, *row["file"].split("/")),
                row["raw"])
        _write_document(
            os.path.join(output_root, CATEGORY_REPLAY_FILE), replay)
    # The independent replay above already ran against the raw producer tree.
    # This pass checks only byte-preserving materialization; the comparison
    # phase independently replays the frozen copy before reading A1.
    _load_category_phase(
        output_root, fresh_replay=False, allow_comparison=False, repo=repo)
    return {"manifest": manifest, "run": run, "category_replay": replay}


def _symmetry_target(repo, manifest):
    # Imported only after _load_category_phase has closed category evidence.
    import symmetry_a1_s1 as A1
    import symmetry_a1_s1_campaign as A1_CAMPAIGN

    release_relative = manifest["symmetry_target"]["family_release"]
    if release_relative != A1_CAMPAIGN.RELEASE_ROOT_RELATIVE:
        raise ValueError("cross-path symmetry release binding differs")
    release_root = _repo_path(repo, release_relative, require_file=False)
    run, artifacts, persisted = A1_CAMPAIGN.load_evidence(
        release_root, fresh_validate_members=False)
    A1_CAMPAIGN._validate_historical_implementation(repo, run)
    level = manifest["symmetry_target"]["level"]
    matches = [
        (row, artifact)
        for row, artifact in zip(persisted["persisted_members"], artifacts)
        if row["level"] == level]
    if len(matches) != 1:
        raise ValueError("cross-path symmetry target is not unique")
    persisted_row, artifact = matches[0]
    A1.validate_artifact(artifact)
    symmetry_replay = A1.independent_replay([artifact])
    candidate = artifact[
        "construction_replay_identity"]["payload"]["candidate"]
    target_spine = A1.ordinary_spine_integration(candidate["spec"])
    family_rows = [
        row for row in persisted["family_replay"]["members"]
        if row["level"] == level]
    if len(family_rows) != 1:
        raise ValueError("cross-path family replay target is not unique")
    family_row = family_rows[0]
    if (
            family_row["artifact"] != persisted_row["artifact"] or
            family_row["artifact_sha256"] !=
                persisted_row["artifact_sha256"] or
            family_row["ordinary_spine_integration"] != target_spine or
            family_row["based_ring_identity"] !=
                candidate["based_ring_identity"]):
        raise ValueError("cross-path symmetry target replay differs")
    family_replay_path = os.path.join(release_root, A1_CAMPAIGN.REPLAY_FILE)
    family_raw = _file_bytes(
        family_replay_path, "A1 family replay")
    binding = {
        "release_root": release_relative,
        "family_replay": {
            "file": release_relative + "/" + A1_CAMPAIGN.REPLAY_FILE,
            "sha256": _sha256(family_raw),
            "family_cover_grade":
                persisted["family_replay"]["family_cover_grade"],
        },
        "producer_code_snapshot": run["code_snapshot"],
        "level": level,
        "artifact": persisted_row["artifact"],
        "artifact_sha256": persisted_row["artifact_sha256"],
        "family_member_identity_id":
            artifact["family_member_identity"]["id"],
        "construction_replay_identity_id":
            artifact["construction_replay_identity"]["id"],
        "based_ring_identity": candidate["based_ring_identity"],
        "ordinary_spine_integration": target_spine,
        "independent_replay": symmetry_replay,
    }
    CI.canonical_bytes(binding)
    return binding


def _without_operational(value):
    if isinstance(value, dict):
        return {
            key: _without_operational(item)
            for key, item in value.items()
            if key not in {
                "seconds", "timings", "budget_s", "env",
                # Approximate classifier conveniences have exact siblings and
                # are neither identity input nor fresh-run comparison data.
                "twist_h", "gauss",
            }}
    if isinstance(value, list):
        return [_without_operational(item) for item in value]
    if isinstance(value, float):
        raise ValueError(
            "scientific projection retained an approximate float")
    return value


def _build_comparison(root, manifest, run, spec, result, replay, *, repo=REPO):
    import symmetry_a1_s1 as A1

    symmetry = _symmetry_target(repo, manifest)
    if not CI.compare_identity_for_write(
            run["category_origin"]["based_ring_identity"],
            symmetry["based_ring_identity"]):
        raise ValueError("category and symmetry targets have different based rings")
    ring_root = os.path.join(
        root, CATEGORY_ROOT, manifest["category_target"]["ring"])
    rows = []
    for pair_ordinal, braid_row in enumerate(result["braidings"], 1):
        path = os.path.join(ring_root, braid_row["spec"])
        presentation = db_schema.load_scalar_spec(path)
        if (
                presentation["labels"] != spec["labels"] or
                presentation["unit"] != spec["unit"] or
                presentation["N"] != spec["N"] or
                not presentation["F"] or not presentation["R"]):
            raise ValueError("cross-path braided presentation is incomplete")
        spine = A1.ordinary_spine_integration(presentation)
        f_match = CI.compare_identity_for_write(
            spine["f_spine_identity"],
            symmetry["ordinary_spine_integration"]["f_spine_identity"])
        r_match = CI.compare_identity_for_write(
            spine["r_spine_identity"],
            symmetry["ordinary_spine_integration"]["r_spine_identity"])
        if r_match and not f_match:
            raise ValueError("joint F/R identity matched without its F parent")
        rows.append({
            "pair_ordinal": pair_ordinal,
            "f_k": braid_row["f_k"],
            "r_k": braid_row["k"],
            "braided_equivalence_orbit":
                braid_row["braided_equivalence_orbit"],
            "terminal_verdict": braid_row["verdict"],
            "spec": CATEGORY_ROOT + "/" + result["ring"] + "/" +
                braid_row["spec"],
            "spec_sha256": _sha256(_file_bytes(
                path, "cross-path braided presentation")),
            "ordinary_spine_integration": spine,
            "exact_f_identity_match": f_match,
            "exact_joint_f_r_identity_match": r_match,
        })
    matches = [
        row["pair_ordinal"] for row in rows
        if row["exact_joint_f_r_identity_match"]]
    if len(matches) != 1:
        raise ValueError("cross-path does not have exactly one exact F/R match")
    scientific_projection = {
        "category_input_spec": spec,
        "category_result": _without_operational({
            key: result[key]
            for key in (
                "schema", "ring", "object", "gate", "pentagon", "r4",
                "f_classes", "f_completeness", "hex_completeness",
                "braidings", "braided_completeness", "output_authority")
        }),
        "category_independent_replay_checks": replay["checks"],
        "symmetry_target": {
            "level": symmetry["level"],
            "based_ring_identity": symmetry["based_ring_identity"],
            "ordinary_spine_integration":
                symmetry["ordinary_spine_integration"],
            "independent_replay": symmetry["independent_replay"],
        },
        "category_presentations": rows,
        "unique_exact_joint_f_r_match_pair_ordinal": matches[0],
    }
    projection_sha256 = _sha256(CI.canonical_bytes(scientific_projection))
    document = {
        "schema": COMPARISON_SCHEMA,
        "claim_grade": CLAIM_GRADE,
        "code_snapshot": run["code_snapshot"],
        "category_phase": {
            "f_raw_solution_count": len(result["f_classes"]),
            "f_equivalence_orbit_count":
                result["f_completeness"]["quotient"]["n_orbits"],
            "braided_raw_solution_count": len(result["braidings"]),
            "joint_f_r_equivalence_orbit_count":
                result["braided_completeness"]["quotient"]["n_orbits"],
            "global_f_completeness_certified": True,
            "global_braided_completeness_certified": True,
            "ring_result_sha256": replay["ring_result_sha256"],
            "independent_replay": replay,
        },
        "symmetry_phase": symmetry,
        "category_presentations": rows,
        "unique_exact_joint_f_r_match_pair_ordinal": matches[0],
        "scientific_projection": scientific_projection,
        "scientific_projection_sha256": projection_sha256,
        "checks": {
            "category_solve_frozen_before_symmetry_release_read": True,
            "category_input_was_N_only": True,
            "category_global_f_coverage_replayed": True,
            "category_global_f_quotient_replayed": True,
            "category_all_hexagon_solution_sets_replayed": True,
            "category_joint_f_r_quotient_replayed": True,
            "all_category_presentations_freshly_verified": True,
            "symmetry_formula_and_general_verifier_replayed": True,
            "based_ring_identity_equal": True,
            "exact_joint_f_r_identity_match_unique": True,
            "external_source_input_used": False,
            "product_ingest_performed": False,
        },
        "claim_boundaries": copy.deepcopy(EXPECTED_CLAIM_BOUNDARIES),
    }
    CI.canonical_bytes(document)
    return document


def compare_category_to_symmetry(output_root, *, repo=REPO):
    """Read A1 only after the already frozen category phase validates."""
    _require_source_blind_environment()
    output_root = _outside_repository(output_root, repo)
    manifest, run, spec, result, replay = _load_category_phase(
        output_root, fresh_replay=True, allow_comparison=False, repo=repo)
    comparison = _build_comparison(
        output_root, manifest, run, spec, result, replay, repo=repo)
    _write_document(os.path.join(output_root, COMPARISON_FILE), comparison)
    persisted, _raw = _exact_json_file(
        os.path.join(output_root, COMPARISON_FILE),
        "written cross-path comparison", require_canonical=True)
    if persisted != comparison:
        raise ValueError("written cross-path comparison bytes differ")
    # File-universe and byte checks are cheap.  Do not repeat the same exact
    # algebra in this call: validate_campaign and promotion each own their
    # explicit fresh scientific replay.
    _load_category_phase(
        output_root, fresh_replay=False, allow_comparison=True, repo=repo)
    return comparison


def validate_campaign(output_root, *, repo=REPO):
    output_root = os.path.realpath(os.path.abspath(output_root))
    manifest, run, spec, result, replay = _load_category_phase(
        output_root, fresh_replay=True, allow_comparison=True, repo=repo)
    persisted, _raw = _exact_json_file(
        os.path.join(output_root, COMPARISON_FILE),
        "cross-path comparison", require_canonical=True)
    expected = _build_comparison(
        output_root, manifest, run, spec, result, replay, repo=repo)
    if persisted != expected:
        raise ValueError("cross-path comparison did not freshly reproduce")
    return persisted


def _tree_rows(root):
    rows = []
    for relative in sorted(_actual_files(root)):
        raw = _file_bytes(
            os.path.join(root, *relative.split("/")),
            "cross-path tree artifact")
        rows.append({"file": relative, "sha256": _sha256(raw)})
    return rows


def _tree_digest(rows):
    return _sha256(CI.canonical_bytes(rows))


def promote_campaign(output_root, *, repo=REPO):
    """Freshly reproduce, compare scientific content, then publish once."""
    _require_source_blind_environment()
    snapshot, _tree = _clean_snapshot(repo)
    output_root = _outside_repository(output_root, repo)
    source_comparison = validate_campaign(output_root, repo=repo)
    source_run, _raw = _exact_json_file(
        os.path.join(output_root, RUN_FILE), "cross-path source run",
        require_canonical=True)
    if source_run["code_snapshot"] != snapshot:
        raise ValueError("cross-path promotion source uses another snapshot")
    parent = os.path.dirname(output_root)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-a1-crosspath-fresh-", dir=parent) as fresh_root:
        solve_category(fresh_root, repo=repo)
        fresh_comparison = compare_category_to_symmetry(
            fresh_root, repo=repo)
        if (
                fresh_comparison["scientific_projection"] !=
                    source_comparison["scientific_projection"] or
                fresh_comparison["scientific_projection_sha256"] !=
                    source_comparison["scientific_projection_sha256"]):
            raise ValueError("fresh cross-path solve changed scientific content")
        source_rows = _tree_rows(output_root)
        fresh_rows = _tree_rows(fresh_root)
        attestation = {
            "schema": PROMOTION_SCHEMA,
            "code_snapshot": snapshot,
            "source_evidence_artifact_set_sha256":
                _tree_digest(source_rows),
            "fresh_evidence_artifact_set_sha256":
                _tree_digest(fresh_rows),
            "scientific_projection_sha256":
                fresh_comparison["scientific_projection_sha256"],
            "checks": {
                "fresh_category_solver_rerun_before_promotion": True,
                "fresh_independent_category_replay_passed": True,
                "fresh_symmetry_replay_passed": True,
                "source_and_fresh_scientific_projections_equal": True,
                "operational_timing_or_memory_not_used_as_scientific_input":
                    True,
                "product_ingest_performed": False,
            },
        }
        release_root = os.path.join(
            repo, *RELEASE_ROOT_RELATIVE.split("/"))
        if os.path.exists(release_root):
            raise ValueError("refusing to replace a cross-path release")
        os.makedirs(release_root)
        for row in fresh_rows:
            raw = _file_bytes(
                os.path.join(fresh_root, *row["file"].split("/")),
                "fresh cross-path artifact")
            _install_bytes(
                os.path.join(release_root, "evidence", *row["file"].split("/")),
                raw)
        _write_document(
            os.path.join(release_root, PROMOTION_FILE), attestation)
        release_rows = _tree_rows(release_root)
        release = {
            "schema": RELEASE_SCHEMA,
            "claim_grade": CLAIM_GRADE,
            "code_snapshot": snapshot,
            "manifest": {
                "file": MANIFEST_RELATIVE,
                "sha256": _sha256(_file_bytes(
                    _repo_path(repo, MANIFEST_RELATIVE),
                    "cross-path manifest")),
            },
            "evidence_root": "evidence",
            "scientific_projection_sha256":
                fresh_comparison["scientific_projection_sha256"],
            "promotion_attestation_sha256": _sha256(CI.canonical_bytes(attestation)),
            "artifact_set_sha256": _tree_digest(release_rows),
            "artifacts": release_rows,
            "checks": {
                "release_written_only_after_fresh_reproduction": True,
                "release_file_written_last": True,
                "immutable_no_overwrite_writer": True,
                "external_source_input_used": False,
                "product_ingest_performed": False,
            },
        }
        _write_document(os.path.join(release_root, RELEASE_FILE), release)
    return validate_promoted_release(repo=repo)


def validate_promoted_release(*, repo=REPO):
    release_root = os.path.join(repo, *RELEASE_ROOT_RELATIVE.split("/"))
    release, _release_raw = _exact_json_file(
        os.path.join(release_root, RELEASE_FILE),
        "cross-path release", require_canonical=True)
    required = {
        "schema", "claim_grade", "code_snapshot", "manifest",
        "evidence_root", "scientific_projection_sha256",
        "promotion_attestation_sha256", "artifact_set_sha256", "artifacts",
        "checks",
    }
    if (
            not isinstance(release, dict) or set(release) != required or
            release.get("schema") != RELEASE_SCHEMA or
            release.get("claim_grade") != CLAIM_GRADE or
            release.get("evidence_root") != "evidence" or
            release.get("checks") != {
                "release_written_only_after_fresh_reproduction": True,
                "release_file_written_last": True,
                "immutable_no_overwrite_writer": True,
                "external_source_input_used": False,
                "product_ingest_performed": False,
            }):
        raise ValueError("cross-path release envelope is invalid")
    manifest, manifest_raw = _manifest(repo)
    if release["manifest"] != {
            "file": MANIFEST_RELATIVE, "sha256": _sha256(manifest_raw)}:
        raise ValueError("cross-path release manifest binding differs")
    actual_without_release = [
        row for row in _tree_rows(release_root)
        if row["file"] != RELEASE_FILE]
    if (
            release["artifacts"] != actual_without_release or
            release["artifact_set_sha256"] !=
                _tree_digest(actual_without_release) or
            _actual_files(release_root) != {
                RELEASE_FILE, *(row["file"] for row in release["artifacts"])}):
        raise ValueError("cross-path release artifact universe differs")
    attestation, attestation_raw = _exact_json_file(
        os.path.join(release_root, PROMOTION_FILE),
        "cross-path promotion attestation", require_canonical=True)
    if (
            not isinstance(attestation, dict) or
            set(attestation) != {
                "schema", "code_snapshot",
                "source_evidence_artifact_set_sha256",
                "fresh_evidence_artifact_set_sha256",
                "scientific_projection_sha256", "checks"} or
            attestation.get("schema") != PROMOTION_SCHEMA or
            _sha256(attestation_raw) !=
                release["promotion_attestation_sha256"] or
            attestation.get("code_snapshot") != release["code_snapshot"] or
            attestation.get("scientific_projection_sha256") !=
                release["scientific_projection_sha256"] or
            attestation.get("checks") != {
                "fresh_category_solver_rerun_before_promotion": True,
                "fresh_independent_category_replay_passed": True,
                "fresh_symmetry_replay_passed": True,
                "source_and_fresh_scientific_projections_equal": True,
                "operational_timing_or_memory_not_used_as_scientific_input":
                    True,
                "product_ingest_performed": False,
            }):
        raise ValueError("cross-path promotion attestation is invalid")
    evidence_root = os.path.join(release_root, "evidence")
    comparison = validate_campaign(evidence_root, repo=repo)
    evidence_rows = _tree_rows(evidence_root)
    if (
            _tree_digest(evidence_rows) !=
                attestation["fresh_evidence_artifact_set_sha256"] or
            comparison["scientific_projection_sha256"] !=
                release["scientific_projection_sha256"] or
            comparison["code_snapshot"] != release["code_snapshot"]):
        raise ValueError("cross-path promoted evidence differs")
    return release, comparison


def main(arguments=None):
    parser = argparse.ArgumentParser(
        description="governed A1 level-one category/symmetry cross-path")
    commands = parser.add_subparsers(dest="action", required=True)
    for name in ("solve", "compare", "validate", "promote"):
        command = commands.add_parser(name)
        command.add_argument("output_root")
    commands.add_parser("release-validate")
    args = parser.parse_args(arguments)
    if args.action == "solve":
        result = solve_category(args.output_root)
        output = {
            "schema": result["run"]["schema"],
            "code_snapshot": result["run"]["code_snapshot"],
            "category_replayed": result["category_replay"]["replayed"],
            "symmetry_release_read": False,
        }
    elif args.action == "compare":
        comparison = compare_category_to_symmetry(args.output_root)
        output = {
            "schema": comparison["schema"],
            "claim_grade": comparison["claim_grade"],
            "unique_match_pair_ordinal":
                comparison["unique_exact_joint_f_r_match_pair_ordinal"],
        }
    elif args.action == "validate":
        comparison = validate_campaign(args.output_root)
        output = {
            "schema": comparison["schema"],
            "claim_grade": comparison["claim_grade"],
            "scientific_projection_sha256":
                comparison["scientific_projection_sha256"],
        }
    elif args.action == "promote":
        release, comparison = promote_campaign(args.output_root)
        output = {
            "schema": release["schema"],
            "claim_grade": release["claim_grade"],
            "scientific_projection_sha256":
                comparison["scientific_projection_sha256"],
        }
    else:
        release, comparison = validate_promoted_release()
        output = {
            "schema": release["schema"],
            "claim_grade": release["claim_grade"],
            "scientific_projection_sha256":
                comparison["scientific_projection_sha256"],
        }
    print(json.dumps(output, sort_keys=True))


if __name__ == "__main__":
    main()
