"""Governed positive-strata campaign: source/spec resolution and whole-set harvest.

The historical S2 summary admitted operational exits into an exactly-once aggregate.  This
replacement freezes one complete AnyonWiki-local rank-window partition, resolves exact N-only
specs from that pinned source, and refuses harvest unless every active target has one certified
result, every referenced witness byte is present, and every witness independently replays.

The five named W1 targets are part of the source universe but are explicit residuals because their
main-slice F-symbol enumeration is still unresolved.  Closing this campaign therefore closes only
the declared 23-target stratum obligation.  It does not claim global positive-F enumeration or the
complete three-source record-union validation target.

The frozen v1 manifest predates ADR 0031 and retains its historical
``object-level union`` wording as snapshot-bound evidence.  That field is not
current project policy and must not be used to infer category identity or an
object-union cardinality.  Current policy is recorded separately below rather
than rewriting the historical manifest and its released fixture.
"""
import argparse
import collections
import glob
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import tarfile

import db_anyonwiki
import db_schema
import gen_sources_manifest


SCHEMA = "positive-strata-manifest@v1"
FIXTURE_SCHEMA = "positive-strata-campaign@v1"
MANIFEST_RELPATH = "prototype/campaigns/positive_strata_v1.json"
SHA256 = re.compile(r"^[0-9a-f]{64}$")
COMMIT = re.compile(r"^[0-9a-f]{40}$")
RING = re.compile(r"^FR_([1-9][0-9]*)_1_([0-9]+)_([1-9][0-9]*)$")
ALGORITHM_KEYS = {
    "knife_db", "knife_s", "knife_only", "witness_smax",
    "strata_gauge", "strata_cover", "generator_core_strategy",
    "generator_core_threshold", "bounded_gb_engine",
}
RESOURCE_POLICY = {
    "time_is_hard_constraint": False,
    "memory_is_hard_constraint": False,
    "resource_exit": "UNRESOLVED",
    "retry_may_raise_or_disable_limits": True,
    "closure_requires_zero_resource_exits": True,
}
STRATA_ENV = {
    "AUTOTQFT_KNIFE_DB", "AUTOTQFT_KNIFE_S", "AUTOTQFT_KNIFE_ONLY",
    "AUTOTQFT_STRATA_WITNESS_SMAX", "AUTOTQFT_STRATA_GAUGE",
    "AUTOTQFT_STRATA_COVER", "AUTOTQFT_STRATA_GENERATOR_CORE",
    "AUTOTQFT_STRATA_GENERATOR_CORE_THRESHOLD",
    "AUTOTQFT_STRATA_BOUNDED_GB",
}
THREAD_ENV = {
    "JULIA_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
    "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS",
}
EXTERNAL_ENV = {
    "ANYONWIKI_DIR", "GANNONHOEHN_DIR", "KAC_ARCHIVE", "KAC_BIN",
    "KAC_SOURCE_CAPTURE", "KAC_VALIDATION_DERIVED",
}
CURRENT_PROJECT_EXTERNAL_VALIDATION_TARGET = (
    "terminal native-profile disposition of the complete three-source "
    "record union after lossless source-local enumeration, with exact "
    "category mapping reported separately wherever proved"
)
FROZEN_SCOPE = {
    "external_databases": [
        {"access": "online", "name": "AnyonWiki"},
        {"access": "online", "name": "Gannon-Hoehn-Yamauchi"},
        {"access": "local_generated", "name": "Kac"},
    ],
    "external_union_claim": False,
    "kind": "anyonwiki_historical_positive_strata_subcampaign",
    "project_external_validation_target": (
        "object-level union of all three external databases after lossless "
        "source-local enumeration and exact entity resolution"
    ),
}
_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)


def _canonical_bytes(doc):
    return json.dumps(
        doc, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def _sha_bytes(payload):
    return hashlib.sha256(payload).hexdigest()


def _sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _safe_repo_path(repo, relpath):
    if not isinstance(relpath, str) or os.path.isabs(relpath):
        raise ValueError("repository artifact path must be relative")
    path = os.path.realpath(os.path.join(repo, relpath))
    if os.path.commonpath([os.path.realpath(repo), path]) != os.path.realpath(repo):
        raise ValueError("repository artifact path escapes the repository")
    return path


def _positive_ladder(value):
    return (
        isinstance(value, list) and value and
        all(isinstance(v, int) and not isinstance(v, bool) and v > 0 for v in value) and
        value == sorted(set(value))
    )


def _validate_execution(execution):
    if not isinstance(execution, dict):
        raise ValueError("manifest execution policy is missing")
    algorithm = execution.get("algorithm")
    if not isinstance(algorithm, dict) or set(algorithm) != ALGORITHM_KEYS:
        raise ValueError("manifest must declare the complete positive-strata algorithm")
    if (
        not _positive_ladder(algorithm["knife_db"]) or
        not _positive_ladder(algorithm["knife_s"]) or
        algorithm["knife_only"] is not True or
        not isinstance(algorithm["witness_smax"], int) or
        isinstance(algorithm["witness_smax"], bool) or
        algorithm["witness_smax"] <= 0 or
        algorithm["strata_gauge"] != "m1_basis" or
        algorithm["strata_cover"] not in
            ("auto", "per_pivot", "product_then_pivots") or
        algorithm["generator_core_strategy"] != "term_count_geometric_prefix" or
        not isinstance(algorithm["generator_core_threshold"], int) or
        isinstance(algorithm["generator_core_threshold"], bool) or
        algorithm["generator_core_threshold"] <= 0 or
        algorithm["bounded_gb_engine"] != "std"
    ):
        raise ValueError("manifest positive-strata algorithm is unsupported or incomplete")
    resource = execution.get("resource_policy")
    if resource != RESOURCE_POLICY:
        raise ValueError("manifest must declare resource limits scientifically non-semantic")
    memory = execution.get("mem_envelope_gb")
    if (
        execution.get("jobs") != 1 or
        execution.get("threads_per_worker") != 1 or
        execution.get("ingest") is not False or
        not isinstance(execution.get("budget_seconds"), int) or
        isinstance(execution.get("budget_seconds"), bool) or
        execution["budget_seconds"] < 0 or
        not isinstance(memory, (int, float)) or isinstance(memory, bool) or
        not math.isfinite(memory) or memory < 0
    ):
        raise ValueError(
            "manifest must specify a serial, single-threaded, no-ingest run "
            "with nonnegative, disable-able resource watchdogs")
    return algorithm


def _legacy_target_set(doc):
    strata = doc.get("strata", {})
    certified = strata.get("certified_rings", [])
    timed_out = strata.get("timeout_rings", [])
    if (
        not isinstance(certified, list) or not isinstance(timed_out, list) or
        len(certified) != len(set(certified)) or
        len(timed_out) != len(set(timed_out)) or
        set(certified) & set(timed_out)
    ):
        raise ValueError("superseded fixture does not contain a disjoint target partition")
    return set(certified) | set(timed_out)


def _validate_released_fixture(doc, manifest, manifest_sha256):
    campaign = doc.get("campaign", {})
    coverage = doc.get("coverage", {})
    targets = doc.get("targets")
    evidence = doc.get("evidence", {})
    expected_source = {
        "name": manifest["source"]["name"],
        "git_commit": manifest["source"]["git_commit"],
        "universe": manifest["source"]["universe"],
    }
    expected_campaign = {
        "id": manifest["id"],
        "manifest_sha256": manifest_sha256,
        "claim": manifest["claim"],
        "scope": manifest["scope"],
        "source": expected_source,
        "survivor_policy": manifest["survivor_policy"],
        "algorithm": manifest["execution"]["algorithm"],
        "resource_policy": manifest["execution"]["resource_policy"],
    }
    if (
        doc.get("schema") != FIXTURE_SCHEMA or
        set(doc) != {
            "schema", "campaign", "coverage", "attempts", "targets", "evidence"} or
        not isinstance(campaign, dict) or
        set(campaign) != {
            "id", "manifest_sha256", "code_snapshot", "prototype_tree_git_oid",
            "claim", "scope", "source", "survivor_policy", "algorithm",
            "resource_policy"} or
        any(campaign.get(key) != value for key, value in expected_campaign.items()) or
        not COMMIT.fullmatch(str(campaign.get("code_snapshot", ""))) or
        not COMMIT.fullmatch(str(campaign.get("prototype_tree_git_oid", "")))
    ):
        raise ValueError("released positive-strata fixture is not manifest-bound")

    active = manifest["targets"]
    deferred = manifest["deferred_targets"]
    if (
        not isinstance(targets, list) or
        [row.get("ring") for row in targets if isinstance(row, dict)] != active or
        doc.get("attempts") != {"CERTIFIED": len(active)} or
        coverage != {
            "active_exactly_once": True,
            "active_targets": len(active),
            "anyonwiki_source_slice": len(active) + len(deferred),
            "certified_targets": len(active),
            "deferred_targets": deferred,
            "external_union_evaluated": False,
            "witnesses_expected": coverage.get("witnesses_expected"),
            "witnesses_replayed": coverage.get("witnesses_expected"),
        } or
        not isinstance(coverage.get("witnesses_expected"), int) or
        isinstance(coverage.get("witnesses_expected"), bool) or
        coverage["witnesses_expected"] < 0 or
        set(evidence) != {
            "results_sha256", "replay_sha256", "witness_set_sha256"} or
        any(not SHA256.fullmatch(str(value)) for value in evidence.values())
    ):
        raise ValueError("released positive-strata fixture coverage is incomplete")

    target_keys = {
        "ring", "attempts", "route", "seconds", "spec_sha256",
        "n_payload_sha256", "pivots", "m1_pivots", "strata_pivots",
        "strata_cover", "witnesses",
    }
    witness_keys = {"file", "kind", "pivot", "ring", "sha256", "replay_checks"}
    witness_files = set()
    witness_count = 0
    for row in targets:
        counts = [row.get(key) for key in ("pivots", "m1_pivots", "strata_pivots")]
        seconds = row.get("seconds")
        witnesses = row.get("witnesses")
        if (
            set(row) != target_keys or
            row.get("attempts") != {"CERTIFIED": 1} or
            row.get("route") != "replayed_empty_pivot_strata" or
            not isinstance(seconds, (int, float)) or isinstance(seconds, bool) or
            not math.isfinite(seconds) or seconds < 0 or
            any(not SHA256.fullmatch(str(row.get(key, "")))
                for key in ("spec_sha256", "n_payload_sha256")) or
            any(not isinstance(value, int) or isinstance(value, bool) or value < 0
                for value in counts) or
            row["pivots"] != row["m1_pivots"] + row["strata_pivots"] or
            row.get("strata_cover") not in ("trivial", "per_pivot", "product") or
            not isinstance(witnesses, list)
        ):
            raise ValueError("released positive-strata target row is malformed")
        for witness in witnesses:
            checks = witness.get("replay_checks") if isinstance(witness, dict) else None
            if (
                not isinstance(witness, dict) or set(witness) != witness_keys or
                witness.get("kind") != "empty" or witness.get("ring") != row["ring"] or
                not isinstance(witness.get("pivot"), str) or not witness["pivot"] or
                not isinstance(witness.get("file"), str) or
                not witness["file"].startswith(row["ring"] + "/") or
                not SHA256.fullmatch(str(witness.get("sha256", ""))) or
                not isinstance(checks, dict) or not checks or
                not all(value is True for value in checks.values()) or
                witness["file"] in witness_files
            ):
                raise ValueError(
                    "released positive-strata witness receipt is malformed or unreplayed")
            witness_files.add(witness["file"])
            witness_count += 1
    if witness_count != coverage["witnesses_expected"]:
        raise ValueError("released positive-strata witness accounting is incomplete")
    return set(active)


def load_manifest(path, repo=None):
    repo = _REPO if repo is None else os.path.realpath(repo)
    doc = json.load(open(path))
    if doc.get("schema") != SCHEMA or doc.get("id") != "positive-strata-v1":
        raise ValueError("positive-strata manifest schema or id is not current")
    if doc.get("admission_routes") != ["replayed_empty_pivot_strata"]:
        raise ValueError("positive-strata admission route is not exact")
    survivor_policy = doc.get("survivor_policy")
    if (
        not isinstance(survivor_policy, str) or
        "full-ideal child-chart" not in survivor_policy or
        "never omitted" not in survivor_policy
    ):
        raise ValueError("positive-strata survivor policy is not fail-closed")
    if doc.get("scope") != FROZEN_SCOPE:
        raise ValueError(
            "positive-strata scope must disclaim the three-database external union")
    _validate_execution(doc.get("execution"))
    source = doc.get("source", {})
    universe = source.get("universe", {})
    data_tree = source.get("data_tree", {})
    if (
        source.get("name") != "AnyonWiki" or
        not COMMIT.fullmatch(str(source.get("git_commit", ""))) or
        data_tree.get("algorithm") != "autotqft-tree-sha256-nul@v1" or
        data_tree.get("root_contract") != "anyonwiki-data-root@v1" or
        not SHA256.fullmatch(str(data_tree.get("sha256", ""))) or
        not isinstance(data_tree.get("n_files"), int) or
        isinstance(data_tree.get("n_files"), bool) or
        data_tree["n_files"] <= 0 or
        set(data_tree) != {
            "algorithm", "n_files", "root_contract", "sha256"} or
        universe != {
            "multiplicity_free": True,
            "rank_max": 5,
            "rank_min": 1,
            "requires_numeric_categories": True,
        }
    ):
        raise ValueError("positive-strata source universe is not fully pinned")
    source_manifest_path = _safe_repo_path(repo, "sources/manifest.json")
    try:
        source_manifest = json.load(open(source_manifest_path))
        anyonwiki_pin = source_manifest["sources"]["anyonwiki"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise ValueError(
            "repository external-source manifest is missing or malformed") from exc
    if (
        source_manifest.get("schema") != "sources-manifest@v3" or
        source_manifest.get("content_hash_contract", {}).get(
            "tree_identity_algorithm") != data_tree["algorithm"] or
        anyonwiki_pin.get("git_head") != source["git_commit"] or
        anyonwiki_pin.get("tree_sha256") != data_tree["sha256"] or
        anyonwiki_pin.get("n_hashed_files") != data_tree["n_files"] or
        anyonwiki_pin.get("tree_root_contract", {}).get("id") !=
            data_tree["root_contract"]
    ):
        raise ValueError(
            "positive-strata source pin differs from sources/manifest.json")
    targets = doc.get("targets")
    deferred = doc.get("deferred_targets")
    if (
        not isinstance(targets, list) or not targets or
        not isinstance(deferred, list) or
        targets != sorted(targets, key=_ring_sort_key) or
        len(targets) != len(set(targets)) or
        any(not RING.fullmatch(str(ring)) for ring in targets)
    ):
        raise ValueError("positive-strata active target set is empty, malformed, or noncanonical")
    deferred_rings = []
    for row in deferred:
        if (
            not isinstance(row, dict) or set(row) != {"ring", "reason"} or
            not RING.fullmatch(str(row.get("ring", ""))) or
            not isinstance(row.get("reason"), str) or "UNRESOLVED" not in row["reason"]
        ):
            raise ValueError("positive-strata deferred target is malformed or falsely terminal")
        deferred_rings.append(row["ring"])
    if (
        deferred_rings != sorted(deferred_rings, key=_ring_sort_key) or
        len(deferred_rings) != len(set(deferred_rings)) or
        set(targets) & set(deferred_rings)
    ):
        raise ValueError("positive-strata active/deferred partition overlaps or is noncanonical")
    supersedes = doc.get("supersedes", {})
    if set(supersedes) != {"path", "schema", "sha256"}:
        raise ValueError("positive-strata supersession binding is incomplete")
    old_path = _safe_repo_path(repo, supersedes["path"])
    if (
        supersedes["schema"] != "s2-campaign-harvest@v1" or
        not SHA256.fullmatch(str(supersedes["sha256"])) or
        not os.path.isfile(old_path)
    ):
        raise ValueError("positive-strata fixture transition binding is incomplete")
    fixture = json.load(open(old_path))
    if _sha_file(old_path) == supersedes["sha256"]:
        if fixture.get("schema") != supersedes["schema"]:
            raise ValueError("superseded positive-strata fixture schema differs")
        fixture_targets = _legacy_target_set(fixture)
    elif fixture.get("schema") == FIXTURE_SCHEMA:
        fixture_targets = _validate_released_fixture(
            fixture, doc, _sha_file(path))
    else:
        raise ValueError(
            "positive-strata fixture is neither the bound predecessor nor a bound release")
    if set(targets) != fixture_targets:
        raise ValueError("active targets do not exactly replace the released strata target set")
    return doc


def _ring_sort_key(ring):
    match = RING.fullmatch(str(ring))
    if match is None:
        return (10**9,)
    return tuple(int(part) for part in ring.split("_")[1:])


def _git_output(args, cwd):
    run = subprocess.run(
        ["git", "-C", cwd] + list(args), capture_output=True, text=True)
    if run.returncode:
        raise ValueError("source git check failed: %s" % (run.stderr or run.stdout).strip())
    return run.stdout.strip()


def _git_bytes(args, cwd):
    run = subprocess.run(
        ["git", "-C", cwd] + list(args), capture_output=True)
    if run.returncode:
        raise ValueError(
            "repository snapshot check failed: %s" %
            (run.stderr or run.stdout).decode(errors="replace").strip())
    return run.stdout


def _prototype_tree_oid(repo, commit):
    oid = _git_output(["rev-parse", commit + ":prototype"], repo)
    if not COMMIT.fullmatch(oid):
        raise ValueError("prototype tree object is not a SHA-1 Git object")
    return oid


def validate_code_snapshot(repo, code_dir, commit):
    """Prove that ``code_dir`` is the exact tracked ``prototype/`` tree at ``commit``."""
    repo = os.path.realpath(repo)
    code_dir = os.path.realpath(code_dir)
    if not os.path.isdir(code_dir):
        raise ValueError("campaign code snapshot prototype directory is missing")
    records = _git_bytes(
        ["ls-tree", "-r", "-z", commit, "--", "prototype"], repo)
    expected = {}
    for record in records.split(b"\0"):
        if not record:
            continue
        metadata, raw_path = record.split(b"\t", 1)
        mode, kind, oid = metadata.decode("ascii").split()
        path = raw_path.decode("utf-8")
        if kind != "blob" or mode not in ("100644", "100755"):
            raise ValueError(
                "campaign prototype snapshot contains an unsupported Git entry")
        prefix = "prototype/"
        if not path.startswith(prefix):
            raise ValueError("campaign prototype tree contains an unexpected path")
        expected[path[len(prefix):]] = (mode, oid)
    if not expected:
        raise ValueError("campaign prototype snapshot is empty")

    actual = {}
    for directory, names, files in os.walk(
            code_dir, topdown=True, followlinks=False):
        names[:] = sorted(name for name in names if name != "__pycache__")
        for name in names:
            if os.path.islink(os.path.join(directory, name)):
                raise ValueError("campaign code snapshot contains a symbolic link")
        for name in sorted(files):
            if name.endswith((".pyc", ".pyo")):
                continue
            path = os.path.join(directory, name)
            if os.path.islink(path) or not os.path.isfile(path):
                raise ValueError(
                    "campaign code snapshot contains a non-regular file")
            relative = os.path.relpath(path, code_dir)
            if os.sep != "/":
                relative = relative.replace(os.sep, "/")
            actual[relative] = path
    if set(actual) != set(expected):
        raise ValueError(
            "campaign code snapshot file set differs from the pinned prototype tree")
    for relative, path in actual.items():
        mode, oid = expected[relative]
        actual_oid = _git_output(
            ["hash-object", "--no-filters", path], repo)
        executable = bool(os.stat(path).st_mode & 0o111)
        if actual_oid != oid or executable != (mode == "100755"):
            raise ValueError(
                "campaign code snapshot bytes or mode differ: %s" % relative)
    return _prototype_tree_oid(repo, commit)


def source_universe(manifest, source_root=None):
    source_root = source_root or os.environ.get("ANYONWIKI_DIR")
    if not source_root:
        raise ValueError("ANYONWIKI_DIR is required to resolve the pinned validation source")
    try:
        source_root = gen_sources_manifest._resolve_anyonwiki(source_root)
    except RuntimeError as exc:
        raise ValueError(str(exc)) from exc
    source_root = os.path.realpath(source_root)
    if _git_output(["rev-parse", "HEAD"], source_root) != manifest["source"]["git_commit"]:
        raise ValueError("AnyonWiki checkout does not match the manifest commit")
    if _git_output(["status", "--porcelain", "--untracked-files=all"], source_root):
        raise ValueError("AnyonWiki checkout is not a pristine pinned tree")
    universe = manifest["source"]["universe"]
    numeric = os.path.join(source_root, "data", "NumericCategories")
    fusion = os.path.join(source_root, "data", "FusionRings")
    if not os.path.isdir(numeric) or not os.path.isdir(fusion):
        raise ValueError("AnyonWiki checkout lacks the required source directories")
    source_tree = manifest["source"]["data_tree"]
    tree_sha, n_files, _suffixes = gen_sources_manifest.portable_tree_identity(
        os.path.join(source_root, "data"))
    if (
        tree_sha != source_tree["sha256"] or
        n_files != source_tree["n_files"]
    ):
        raise ValueError(
            "AnyonWiki data tree differs from the manifest content pin")
    records = {}
    for ring in sorted(os.listdir(numeric), key=_ring_sort_key):
        match = RING.fullmatch(ring)
        if match is None:
            continue
        rank = int(match.group(1))
        if not universe["rank_min"] <= rank <= universe["rank_max"]:
            continue
        ring_path = os.path.join(fusion, ring)
        if not os.path.isdir(os.path.join(numeric, ring)) or not os.path.isdir(ring_path):
            raise ValueError("source universe contains an unmatched NumericCategories ring")
        record = db_anyonwiki.parse_ring(ring_path)
        if record.get("rank") != rank:
            raise ValueError("source ring rank differs from its identifier")
        if any(int(value) > 1 for value in record["N"].values()):
            if universe["multiplicity_free"]:
                continue
        records[ring] = record
    declared = set(manifest["targets"]) | {
        row["ring"] for row in manifest["deferred_targets"]}
    if set(records) != declared:
        raise ValueError(
            "manifest active/deferred partition differs from the pinned source universe: "
            "missing=%s extra=%s" %
            (sorted(set(records) - declared, key=_ring_sort_key),
             sorted(declared - set(records), key=_ring_sort_key)))
    return source_root, records


def _spec(record):
    labels = [str(index + 1) for index in range(int(record["rank"]))]
    rows = [
        [str(a + 1), str(b + 1), str(c + 1), int(value)]
        for (a, b, c), value in sorted(record["N"].items())
        if int(value)
    ]
    doc = {
        "schema": db_schema.SPEC_V1,
        "ring": str(record["id"]),
        "cat": "",
        "labels": labels,
        "unit": "1",
        "N": rows,
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }
    db_schema.validate_spec(doc)
    return doc


def _n_payload_sha(spec):
    payload = {
        "labels": list(spec["labels"]),
        "unit": str(spec["unit"]),
        "N": sorted(spec["N"]),
    }
    return _sha_bytes(_canonical_bytes(payload))


def prepare_specs(manifest_path, spec_dir, source_root=None, repo=None):
    manifest = load_manifest(manifest_path, repo=repo)
    source_root, records = source_universe(manifest, source_root)
    os.makedirs(spec_dir, exist_ok=True)
    rows = []
    for ring in manifest["targets"]:
        spec = _spec(records[ring])
        path = os.path.join(spec_dir, ring + ".json")
        with open(path, "w") as fh:
            json.dump(spec, fh, sort_keys=True, separators=(",", ":"))
            fh.write("\n")
        rows.append({
            "ring": ring,
            "file": os.path.basename(path),
            "spec_sha256": _sha_file(path),
            "n_payload_sha256": _n_payload_sha(spec),
        })
    index = {
        "schema": "positive-strata-spec-set@v1",
        "campaign": manifest["id"],
        "manifest_sha256": _sha_file(manifest_path),
        "source_git_commit": manifest["source"]["git_commit"],
        "n_specs": len(rows),
        "specs": rows,
    }
    with open(os.path.join(spec_dir, "campaign_specs.json"), "w") as fh:
        json.dump(index, fh, indent=1, sort_keys=True)
        fh.write("\n")
    return [os.path.abspath(os.path.join(spec_dir, row["file"])) for row in rows]


def resolve_specs(manifest_path, spec_dir, source_root=None, repo=None):
    manifest = load_manifest(manifest_path, repo=repo)
    _source_root, records = source_universe(manifest, source_root)
    paths = []
    for ring in manifest["targets"]:
        path = os.path.join(spec_dir, ring + ".json")
        if not os.path.isfile(path):
            raise ValueError("missing positive-strata spec: %s.json" % ring)
        supplied = db_schema.validate_spec(
            db_schema.load_spec_document(path))
        expected = _spec(records[ring])
        if supplied != expected:
            raise ValueError("positive-strata spec differs from pinned source N: %s" % ring)
        paths.append(os.path.abspath(path))
    expected_rows = [
        {
            "ring": ring,
            "file": os.path.basename(path),
            "spec_sha256": _sha_file(path),
            "n_payload_sha256":
                _n_payload_sha(db_schema.load_spec_document(path)),
        }
        for ring, path in zip(manifest["targets"], paths)
    ]
    index_path = os.path.join(spec_dir, "campaign_specs.json")
    if not os.path.isfile(index_path):
        raise ValueError("positive-strata spec set lacks campaign_specs.json")
    expected_index = {
        "schema": "positive-strata-spec-set@v1",
        "campaign": manifest["id"],
        "manifest_sha256": _sha_file(manifest_path),
        "source_git_commit": manifest["source"]["git_commit"],
        "n_specs": len(expected_rows),
        "specs": expected_rows,
    }
    if json.load(open(index_path)) != expected_index:
        raise ValueError("positive-strata spec-set index is stale or incomplete")
    actual_files = {
        os.path.basename(path)
        for path in glob.glob(os.path.join(spec_dir, "*.json"))
    }
    expected_files = {"campaign_specs.json"}
    expected_files.update(row["file"] for row in expected_rows)
    if actual_files != expected_files:
        raise ValueError("positive-strata spec directory is not an exact manifest partition")
    return paths


def validate_spec_paths(
        manifest_path, paths, source_root=None, repo=None):
    """Require one exact, duplicate-free supplied path for every governed target."""
    if not isinstance(paths, list) or not paths:
        raise ValueError("positive-strata launch has no supplied specs")
    supplied = [os.path.realpath(path) for path in paths]
    if len(supplied) != len(set(supplied)):
        raise ValueError("positive-strata launch contains duplicate specs")
    parents = {os.path.dirname(path) for path in supplied}
    if len(parents) != 1:
        raise ValueError("positive-strata specs must share one governed directory")
    expected = [
        os.path.realpath(path) for path in resolve_specs(
            manifest_path, next(iter(parents)),
            source_root=source_root, repo=repo)
    ]
    if supplied != expected:
        raise ValueError(
            "positive-strata launch paths differ from the canonical target order")
    return expected


def algorithm_env(manifest, base_env=None):
    """Return a scrubbed child environment whose exact search policy is manifest-derived."""
    algorithm = _validate_execution(manifest["execution"])
    env = dict(os.environ if base_env is None else base_env)
    for key in STRATA_ENV | THREAD_ENV | EXTERNAL_ENV:
        env.pop(key, None)
    env.update({
        "AUTOTQFT_KNIFE_DB": ",".join(map(str, algorithm["knife_db"])),
        "AUTOTQFT_KNIFE_S": ",".join(map(str, algorithm["knife_s"])),
        "AUTOTQFT_KNIFE_ONLY": "1" if algorithm["knife_only"] else "0",
        "AUTOTQFT_STRATA_WITNESS_SMAX": str(algorithm["witness_smax"]),
        "AUTOTQFT_STRATA_GAUGE": algorithm["strata_gauge"],
        "AUTOTQFT_STRATA_COVER": algorithm["strata_cover"],
        "AUTOTQFT_STRATA_GENERATOR_CORE":
            algorithm["generator_core_strategy"],
        "AUTOTQFT_STRATA_GENERATOR_CORE_THRESHOLD":
            str(algorithm["generator_core_threshold"]),
        "AUTOTQFT_STRATA_BOUNDED_GB": algorithm["bounded_gb_engine"],
    })
    env.update({key: "1" for key in THREAD_ENV})
    return env


def campaign_identity(manifest_path, code_snapshot, repo, code_dir):
    if not COMMIT.fullmatch(str(code_snapshot)):
        raise ValueError("manifest-bound campaign requires a full code snapshot commit")
    manifest = load_manifest(manifest_path)
    repo = os.path.realpath(repo)
    code_tree = validate_code_snapshot(repo, code_dir, code_snapshot)
    blob = _git_bytes(
        ["show", code_snapshot + ":" + MANIFEST_RELPATH], repo)
    if _sha_bytes(blob) != _sha_file(manifest_path):
        raise ValueError(
            "campaign manifest bytes differ from the declared code snapshot")
    return {
        "id": manifest["id"],
        "manifest_sha256": _sha_file(manifest_path),
        "code_snapshot": code_snapshot,
        "prototype_tree_git_oid": code_tree,
    }


def _read_rows(path):
    rows = []
    with open(path) as fh:
        for line_number, line in enumerate(fh, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except ValueError as exc:
                raise ValueError("invalid JSONL row %d in %s" %
                                 (line_number, os.path.basename(path))) from exc
            if not isinstance(row, dict):
                raise ValueError("campaign JSONL rows must be objects")
            rows.append(row)
    return rows


def _validate_campaign_identity(row, expected):
    if row.get("campaign") != expected:
        raise ValueError("campaign row is not bound to the frozen manifest and code snapshot")
    operational = row.get("operational")
    if not isinstance(operational, dict):
        raise ValueError("campaign row lacks operational telemetry")
    budget = operational.get("budget_seconds")
    memory = operational.get("mem_envelope_gb")
    jobs = operational.get("jobs")
    threads = operational.get("threads_per_worker")
    if (
        not isinstance(budget, int) or isinstance(budget, bool) or budget < 0 or
        not isinstance(jobs, int) or isinstance(jobs, bool) or jobs <= 0 or
        threads != 1 or
        not isinstance(memory, (int, float)) or isinstance(memory, bool) or
        not math.isfinite(memory) or memory < 0
    ):
        raise ValueError("campaign operational telemetry is malformed")
    if (
        not isinstance(row.get("attempt_id"), str) or
        not row["attempt_id"] or
        not isinstance(row.get("attempt_status"), str) or
        not row["attempt_status"]
    ):
        raise ValueError("campaign row lacks an attempt identity or outcome")


def _attempt_outcome(row):
    status = row.get("status")
    if status not in (None, "OK"):
        return str(status)
    return "CERTIFIED" if row.get("certified") is True else "NOT_CERTIFIED"


def _all_checks_true(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, dict):
        return bool(value) and all(_all_checks_true(item) for item in value.values())
    if isinstance(value, list):
        return bool(value) and all(_all_checks_true(item) for item in value)
    return False


def _validate_code_snapshot(repo, identity):
    commit = identity.get("code_snapshot")
    manifest_sha = identity.get("manifest_sha256")
    tree_oid = identity.get("prototype_tree_git_oid")
    if (
        not COMMIT.fullmatch(str(commit or "")) or
        not SHA256.fullmatch(str(manifest_sha or "")) or
        not COMMIT.fullmatch(str(tree_oid or ""))
    ):
        raise ValueError("campaign code identity is malformed")
    check = subprocess.run(
        ["git", "-C", repo, "cat-file", "-e", commit + "^{commit}"],
        capture_output=True, text=True)
    if check.returncode:
        raise ValueError("campaign code snapshot is not present in repository history")
    blob = subprocess.run(
        ["git", "-C", repo, "show", commit + ":" + MANIFEST_RELPATH],
        capture_output=True)
    if blob.returncode or _sha_bytes(blob.stdout) != manifest_sha:
        raise ValueError("campaign manifest bytes are not part of the declared code snapshot")
    if _prototype_tree_oid(repo, commit) != tree_oid:
        raise ValueError(
            "campaign prototype tree differs from the declared code snapshot")


def validate_campaign(
        manifest_path, spec_dir, results_path, replay_path, witness_root,
        source_root=None, repo=None):
    repo = _REPO if repo is None else os.path.realpath(repo)
    manifest = load_manifest(manifest_path, repo=repo)
    spec_paths = resolve_specs(
        manifest_path, spec_dir, source_root=source_root, repo=repo)
    spec_documents = [
        db_schema.load_spec_document(path) for path in spec_paths
    ]
    specs = {
        document["ring"]: {
            "spec_sha256": _sha_file(path),
            "n_payload_sha256": _n_payload_sha(document),
        }
        for path, document in zip(spec_paths, spec_documents)
    }
    result_rows = _read_rows(results_path)
    if not result_rows:
        raise ValueError("positive-strata campaign has no result rows")
    identities = {
        json.dumps(row.get("campaign"), sort_keys=True)
        for row in result_rows if isinstance(row.get("campaign"), dict)
    }
    if len(identities) != 1:
        raise ValueError("positive-strata result rows mix campaign identities")
    identity = json.loads(next(iter(identities)))
    expected_identity = {
        "id": manifest["id"],
        "manifest_sha256": _sha_file(manifest_path),
        "code_snapshot": identity.get("code_snapshot"),
        "prototype_tree_git_oid": identity.get("prototype_tree_git_oid"),
    }
    if identity != expected_identity or not COMMIT.fullmatch(
            str(identity.get("code_snapshot", ""))):
        raise ValueError("positive-strata result identity is malformed")
    _validate_code_snapshot(repo, identity)
    by_ring = collections.defaultdict(list)
    for row in result_rows:
        if row.get("kind") != "strata":
            raise ValueError("positive-strata results contain an unexpected row kind")
        ring = row.get("ring")
        if ring not in manifest["targets"]:
            raise ValueError("positive-strata results contain an unexpected ring")
        _validate_campaign_identity(row, identity)
        by_ring[ring].append(row)
    if set(by_ring) != set(manifest["targets"]):
        raise ValueError("positive-strata results are missing active targets")

    expected_witnesses = {}
    target_docs = []
    attempt_counts = collections.Counter()
    algorithm = manifest["execution"]["algorithm"]
    for ring in manifest["targets"]:
        attempts = by_ring[ring]
        successes = [
            row for row in attempts
            if (
                row.get("status") in (None, "OK") and
                row.get("attempt_status") == "OK" and
                row.get("certified") is True
            )
        ]
        if len(successes) != 1:
            raise ValueError(
                "%s has %d certified terminal rows; exactly one is required" %
                (ring, len(successes)))
        for row in attempts:
            attempt_counts[_attempt_outcome(row)] += 1
        row = successes[0]
        if row.get("input_binding") != specs[ring]:
            raise ValueError("%s result is not bound to the exact input spec" % ring)
        if row.get("route") != "replayed_empty_pivot_strata":
            raise ValueError(
                "%s did not close through a supported governed route" % ring)
        if row.get("campaign_algorithm") != algorithm:
            raise ValueError("%s result algorithm differs from the manifest" % ring)
        pivots = int(row.get("pivots", -1))
        m1_pivots = int(row.get("m1_pivots", -1))
        strata_pivots = int(row.get("strata_pivots", -1))
        strata = row.get("strata")
        if (
            min(pivots, m1_pivots, strata_pivots) < 0 or
            pivots != m1_pivots + strata_pivots or
            not isinstance(strata, list) or len(strata) != strata_pivots or
            len(row.get("m1", [])) != m1_pivots
        ):
            raise ValueError("%s pivot accounting is incomplete" % ring)
        if strata_pivots:
            if (
                row.get("strata_gauge") != algorithm["strata_gauge"] or
                row.get("strata_cover_policy") != algorithm["strata_cover"] or
                row.get("knife_ladder") != {
                    "db": algorithm["knife_db"],
                    "s": algorithm["knife_s"],
                    "witness_smax": algorithm["witness_smax"],
                    "knife_only": algorithm["knife_only"],
                } or
                len(row.get("gauge_complement_indices", [])) != strata_pivots
            ):
                raise ValueError("%s stratum policy differs from the manifest" % ring)
        witnesses = []
        seen_pivots = set()
        for stratum in strata:
            pivot = stratum.get("pivot")
            ref = stratum.get("witness")
            if (
                not isinstance(pivot, str) or not pivot or pivot in seen_pivots or
                stratum.get("dim") != -1 or not isinstance(ref, dict) or
                set(ref) != {"file", "kind", "sha256"} or
                ref.get("kind") != "empty" or
                os.path.basename(str(ref.get("file", ""))) != ref.get("file") or
                not SHA256.fullmatch(str(ref.get("sha256", "")))
            ):
                raise ValueError("%s contains an unproved or malformed pivot stratum" % ring)
            seen_pivots.add(pivot)
            path = os.path.join(witness_root, ring, ref["file"])
            if not os.path.isfile(path) or _sha_file(path) != ref["sha256"]:
                raise ValueError("%s witness bytes are missing or changed" % ring)
            key = (ring, ref["file"])
            if key in expected_witnesses:
                raise ValueError("%s has duplicate witness references" % ring)
            expected_witnesses[key] = {
                "ring": ring,
                "pivot": pivot,
                "file": os.path.join(ring, ref["file"]),
                "kind": ref["kind"],
                "sha256": ref["sha256"],
            }
            witnesses.append(expected_witnesses[key])
        target_doc = {
            "ring": ring,
            "route": row["route"],
            "spec_sha256": specs[ring]["spec_sha256"],
            "n_payload_sha256": specs[ring]["n_payload_sha256"],
            "pivots": pivots,
            "m1_pivots": m1_pivots,
            "strata_pivots": strata_pivots,
            "strata_cover": row.get("strata_cover", "trivial"),
            "seconds": row.get("seconds"),
            "attempts": dict(collections.Counter(
                _attempt_outcome(attempt) for attempt in attempts)),
            "witnesses": witnesses,
        }
        if "sampled_peak_rss_gb" in row:
            target_doc["sampled_peak_rss_gb"] = row["sampled_peak_rss_gb"]
        target_docs.append(target_doc)

    actual_witness_files = {
        os.path.realpath(path)
        for path in glob.glob(os.path.join(witness_root, "*", "*.json"))
    }
    referenced_witness_files = {
        os.path.realpath(os.path.join(witness_root, ring, name))
        for ring, name in expected_witnesses
    }
    if actual_witness_files != referenced_witness_files:
        raise ValueError(
            "witness directory is not an exact partition of result references")

    replay_rows = _read_rows(replay_path)
    replay_by_key = {}
    for row in replay_rows:
        if row.get("kind") != "witness_replay" or row.get("system") != "strata":
            raise ValueError("positive-strata replay contains an unexpected row")
        _validate_campaign_identity(row, identity)
        key = (row.get("ring"), row.get("witness"))
        if key in replay_by_key:
            raise ValueError("positive-strata replay contains duplicate witness rows")
        replay_by_key[key] = row
    if set(replay_by_key) != set(expected_witnesses):
        raise ValueError("positive-strata replay is missing or adding witness rows")
    for key, expected in expected_witnesses.items():
        replay = replay_by_key[key]
        if (
            replay.get("replayed") is not True or
            not isinstance(replay.get("checks"), dict) or
            not _all_checks_true(replay["checks"])
        ):
            raise ValueError("positive-strata witness replay failed")
        expected["replay_checks"] = replay["checks"]

    witness_digest_rows = [
        [ring, name, expected_witnesses[(ring, name)]["sha256"]]
        for ring, name in sorted(expected_witnesses)
    ]
    doc = {
        "schema": FIXTURE_SCHEMA,
        "campaign": {
            **identity,
            "source": {
                "name": manifest["source"]["name"],
                "git_commit": manifest["source"]["git_commit"],
                "universe": manifest["source"]["universe"],
            },
            "claim": manifest["claim"],
            "scope": manifest["scope"],
            "survivor_policy": manifest["survivor_policy"],
            "algorithm": algorithm,
            "resource_policy": manifest["execution"]["resource_policy"],
        },
        "coverage": {
            "anyonwiki_source_slice": len(manifest["targets"]) +
                len(manifest["deferred_targets"]),
            "external_union_evaluated": False,
            "active_targets": len(manifest["targets"]),
            "certified_targets": len(target_docs),
            "deferred_targets": manifest["deferred_targets"],
            "active_exactly_once": True,
            "witnesses_expected": len(expected_witnesses),
            "witnesses_replayed": len(replay_by_key),
        },
        "attempts": dict(sorted(attempt_counts.items())),
        "targets": target_docs,
        "evidence": {
            "results_sha256": _sha_file(results_path),
            "replay_sha256": _sha_file(replay_path),
            "witness_set_sha256": _sha_bytes(_canonical_bytes(witness_digest_rows)),
        },
    }
    return doc


def _archive(manifest_path, spec_dir, results_path, replay_path, witness_root, out, doc):
    home = os.environ.get("AUTOTQFT_DATA")
    if not home:
        return None
    tag = "%s-%s" % (doc["campaign"]["id"], doc["campaign"]["code_snapshot"][:12])
    destination = os.path.join(os.path.expanduser(home), "campaigns", tag)
    os.makedirs(destination, exist_ok=True)
    for path in (
            manifest_path, os.path.join(spec_dir, "campaign_specs.json"),
            results_path, replay_path, out):
        if os.path.isfile(path):
            shutil.copy2(path, destination)
    if os.path.isdir(witness_root):
        archive = os.path.join(destination, "witnesses.tar.gz")
        with tarfile.open(archive, "w:gz") as handle:
            handle.add(witness_root, arcname="witnesses")
    return destination


def harvest(
        manifest_path, spec_dir, results_path, replay_path, witness_root, out,
        source_root=None, repo=None, check_only=False):
    doc = validate_campaign(
        manifest_path, spec_dir, results_path, replay_path, witness_root,
        source_root=source_root, repo=repo)
    if not check_only:
        with open(out, "w") as fh:
            json.dump(doc, fh, indent=1, sort_keys=True)
            fh.write("\n")
        destination = _archive(
            manifest_path, spec_dir, results_path, replay_path,
            witness_root, out, doc)
        if destination:
            print("positive-strata evidence archived")
        print("positive-strata fixture ->", out)
    print(
        "positive-strata: %d/%d active targets and %d/%d witnesses pass "
        "the AnyonWiki-local whole-set barrier; %d source-slice targets remain "
        "named-deferred; the three-database external union was not evaluated" %
        (doc["coverage"]["certified_targets"], doc["coverage"]["active_targets"],
         doc["coverage"]["witnesses_replayed"], doc["coverage"]["witnesses_expected"],
         len(doc["coverage"]["deferred_targets"])))
    return doc


def main():
    parser = argparse.ArgumentParser(
        description="governed positive-strata campaign barrier")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("prepare", "resolve"):
        command = sub.add_parser(name)
        command.add_argument("--manifest", required=True)
        command.add_argument("--spec-dir", required=True)
        command.add_argument("--source")
        command.add_argument("--repo")
    command = sub.add_parser("harvest")
    command.add_argument("--manifest", required=True)
    command.add_argument("--spec-dir", required=True)
    command.add_argument("--source")
    command.add_argument("--repo")
    command.add_argument("--results", required=True)
    command.add_argument("--replay", required=True)
    command.add_argument("--witness-root", required=True)
    command.add_argument("--out", required=True)
    command.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    if args.command == "prepare":
        paths = prepare_specs(
            args.manifest, args.spec_dir, source_root=args.source, repo=args.repo)
        print("positive-strata specs: %d -> %s" % (len(paths), args.spec_dir))
    elif args.command == "resolve":
        for path in resolve_specs(
                args.manifest, args.spec_dir, source_root=args.source, repo=args.repo):
            print(path)
    else:
        harvest(
            args.manifest, args.spec_dir, args.results, args.replay,
            args.witness_root, args.out, source_root=args.source, repo=args.repo,
            check_only=args.check_only)


if __name__ == "__main__":
    main()
