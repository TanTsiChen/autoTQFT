"""Release a finite category-coordinate L0 based-ring window.

The static manifest declares the mathematical coordinates.  A release artifact
binds one complete durable L0 campaign per listed rank.  Authority requires a
fresh clean-snapshot Julia replay of every subtree and an independent Python
based-ring plus collision-safe-identity replay of every accepted leaf.

This is bounded enumeration's first quantifier only.  It proves a complete list
of based rings inside the declared rank-by-multiplicity window; it does not
claim that every ring categorifies or enumerate any ring's F/R solutions.

The same owner derives, publishes and reads the canonical rank documents.
Completed reads check the complete recorded release, every rank and independent
based-ring mathematics; they neither rerun the enumeration nor compare its
recorded implementation to current code.
"""

import argparse
import copy
import glob
import functools
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.identity import spine as SPINE
from autotqft.verification import based_ring as VBR


MANIFEST_SCHEMA = "category-coordinate-window-manifest@v1"
RELEASE_SCHEMA = "category-coordinate-window-release@v1"
SEARCH_PROFILE = "multiplicity-free-based-rings@v1"
ENUMERATOR_RULESET = (
    "enum-multfree@v1-duality-frobenius-associativity-stabilizer")
MEMBER_GRADE = "REPLAYED_EXHAUSTION"
RELEASE_GRADE = "REPLAYED_FINITE_WINDOW_EXHAUSTION"
L0_PLAN_SCHEMA = "l0-exhaustion-plan@v1"
L0_INDEX_SCHEMA = "l0-exhaustion-index@v1"
L0_REPLAY_SCHEMA = "l0-exhaustion-replay@v1"
L0_LEAF_ENCODING = "canonical-exact-json-lines@v1"

# Inputs forbidden to a source-blind producer. The seven external-source
# variables and the internal prior-product KB_DIR have distinct provenance,
# but neither may affect proposal or construction.
FORBIDDEN_BLIND_INPUT_ENVIRONMENT = {
    "AUTOTQFT_EXTERNAL_DB_ROOT",
    "ANYONWIKI_DIR",
    "GANNONHOEHN_DIR",
    "KAC_ARCHIVE",
    "KAC_BIN",
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
    "KB_DIR",
}

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "category_l0_release_v1.schema.json")
_L0_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "l0_exhaustion_v1.schema.json")
_DEFAULT_PROJECT = os.path.join(_HERE, "jl")
_CAMPAIGN_SCRIPT = os.path.join(
    _HERE, "jl", "l0_exhaustion_campaign.jl")
_SAFE_PATH = re.compile(
    r"^(?!/)(?!.*//)(?!.*(?:^|/)\.{1,2}(?:/|$))"
    r"(?!.*\\)(?!.*\/$)[^\x00]+$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_SNAPSHOT = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")


@functools.lru_cache(maxsize=1)
def _validator():
    with open(_SCHEMA_PATH, encoding="utf-8") as handle:
        return jsonschema.Draft202012Validator(json.load(handle))


@functools.lru_cache(maxsize=1)
def _l0_validator():
    with open(_L0_SCHEMA_PATH, encoding="utf-8") as handle:
        return jsonschema.Draft202012Validator(json.load(handle))


def _leaf_list_digest(leaves):
    return hashlib.sha256(b"\n".join(
        CI.canonical_bytes(leaf) for leaf in leaves)).hexdigest()


def _leaf_sort_key(leaf):
    return (
        leaf["pair_count"],
        tuple(leaf["canonical_cellvec"]),
    )


def based_ring_spec_from_l0_leaf(leaf):
    """Decode one persisted L0 leaf into the shared based-ring spec.

    L0 uses one-based integer dual labels and compact positive ``N`` rows.
    Downstream obstruction, identity, and category routes consume the common
    ``BasedRingPresentationSpec@v1`` form.  Keep that conversion here so a
    candidate lane cannot silently acquire a second convention bridge.
    """
    if not isinstance(leaf, dict) or set(leaf) != {
            "schema", "rank", "dual", "aut_order", "pair_count",
            "canonical_cellvec", "N"}:
        raise ValueError("L0 accepted ring has an invalid field set")
    rank = leaf["rank"]
    if isinstance(rank, bool) or not isinstance(rank, int) or rank < 1:
        raise ValueError("L0 accepted ring has an invalid rank")
    labels = [str(index) for index in range(1, rank + 1)]
    dual_values = leaf["dual"]
    canonical_cell_vector = leaf["canonical_cellvec"]
    fusion_rows = leaf["N"]
    if (
            leaf["schema"] != "l0-accepted-ring@v1" or
            not isinstance(dual_values, list) or
            len(dual_values) != rank or
            any(
                isinstance(value, bool) or not isinstance(value, int) or
                value < 1 or value > rank
                for value in dual_values) or
            not isinstance(canonical_cell_vector, list) or
            len(canonical_cell_vector) != (rank - 1) ** 3 or
            any(
                isinstance(value, bool) or not isinstance(value, int) or
                value not in (0, 1)
                for value in canonical_cell_vector) or
            not isinstance(fusion_rows, list) or
            any(
                not isinstance(row, list) or len(row) != 4 or
                any(label not in labels for label in row[:3]) or
                isinstance(row[3], bool) or row[3] != 1
                for row in fusion_rows) or
            isinstance(leaf["aut_order"], bool) or
            not isinstance(leaf["aut_order"], int) or
            leaf["aut_order"] < 1 or
            isinstance(leaf["pair_count"], bool) or
            not isinstance(leaf["pair_count"], int) or
            leaf["pair_count"] < 0):
        raise ValueError("L0 accepted ring has inconsistent rank metadata")
    dual = {
        label: str(dual_values[index])
        for index, label in enumerate(labels)
    }
    spec = {
        "schema_version": "BasedRingPresentationSpec@v1",
        "convention_version":
            "autotqft-basedring-conventions@v0-draft",
        "basis_labels": labels,
        "unit_label": "1",
        "dual": dual,
        "fusion_coefficients": [
            {"a": row[0], "b": row[1], "c": row[2], "n": row[3]}
            for row in fusion_rows
        ],
    }
    verdict = VBR.check(spec)
    if verdict["outcome"] != VBR.PROVED:
        raise ValueError(
            "L0 accepted ring fails independent exact based-ring replay")
    return spec


def _leaf_based_ring_identity(leaf):
    spec = based_ring_spec_from_l0_leaf(leaf)
    rank = leaf["rank"]
    labels = spec["basis_labels"]
    identity = SPINE.mint_based_ring_identity(labels, "1", leaf["N"])
    payload = identity["payload"]
    if (
            payload["rank"] != rank or
            payload["dual_pair_count"] != leaf["pair_count"] or
            payload["canonical_cell_vector"] !=
                leaf["canonical_cellvec"] or
            payload["automorphism_order"] != leaf["aut_order"] or
            payload["N"] != leaf["N"]):
        raise ValueError(
            "L0 leaf and canonical based-ring identity disagree")
    return identity


def validate_l0_replay(document):
    """Validate the complete persisted replay and return leaf identities."""
    _l0_validator().validate(document)
    if document["schema"] != L0_REPLAY_SCHEMA:
        raise ValueError("origin does not reference an L0 replay")
    rings = document["rings"]
    if (
            document["accepted_ring_count"] != len(rings) or
            document["accepted_ring_encoding"] != L0_LEAF_ENCODING or
            document["accepted_ring_list_sha256"] !=
                _leaf_list_digest(rings) or
            rings != sorted(rings, key=_leaf_sort_key) or
            any(
                leaf["rank"] != document["rank"]
                for leaf in rings)):
        raise ValueError("L0 replay accepted-ring union is inconsistent")
    identities = [
        _leaf_based_ring_identity(leaf)
        for leaf in rings
    ]
    if len({identity["id"] for identity in identities}) != len(identities):
        raise ValueError("L0 replay repeats one based-ring identity")
    return identities


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _source_blind_environment(base=None):
    environment = dict(os.environ if base is None else base)
    for name in FORBIDDEN_BLIND_INPUT_ENVIRONMENT:
        environment.pop(name, None)
    return environment


def _canonical_file(path, label):
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise ValueError("%s is unavailable" % label) from exc
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, json.JSONDecodeError) as exc:
        raise ValueError("%s is not strict exact JSON" % label) from exc
    if CI.canonical_bytes(document) != raw:
        raise ValueError("%s is not canonical exact JSON" % label)
    return document, raw


def _portable_path(root, relative):
    if not isinstance(relative, str) or not _SAFE_PATH.fullmatch(relative):
        raise ValueError("category L0 artifact path is not portable")
    root = os.path.realpath(os.path.abspath(root))
    path = os.path.realpath(os.path.join(root, *relative.split("/")))
    if os.path.commonpath([root, path]) != root:
        raise ValueError("category L0 artifact escapes its evidence root")
    return path


def _binding(relative, raw):
    if not _SAFE_PATH.fullmatch(relative):
        raise ValueError("category L0 artifact binding is not portable")
    return {"file": relative, "sha256": _sha256(raw)}


def validate_manifest(manifest):
    try:
        _validator().validate(manifest)
    except jsonschema.ValidationError as exc:
        raise ValueError("invalid category L0 window manifest") from exc
    if manifest.get("schema") != MANIFEST_SCHEMA:
        raise ValueError("document is not a category L0 window manifest")
    ranks = manifest["coordinate_system"]["categorical_rank_points"]
    if (
            not ranks or
            any(
                not isinstance(rank, int) or isinstance(rank, bool)
                for rank in ranks) or
            ranks != list(range(1, max(ranks) + 1))):
        raise ValueError(
            "category L0 rank points must be the explicit contiguous window from one")
    if (
            manifest["search_profile"] != SEARCH_PROFILE or
            manifest["enumerator_ruleset"] != ENUMERATOR_RULESET or
            manifest["required_member_claim_grade"] != MEMBER_GRADE or
            manifest["release_claim_grade"] != RELEASE_GRADE):
        raise ValueError("category L0 manifest ruleset or grade changed")
    CI.canonical_bytes(manifest)
    return manifest


def load_manifest(path):
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
        manifest = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, UnicodeDecodeError, ValueError, json.JSONDecodeError) as exc:
        raise ValueError(
            "category L0 window manifest is not strict exact JSON") from exc
    return validate_manifest(manifest)


def _rank_directory(rank):
    return "ranks/rank-%04d" % rank


def _artifact_paths(rank):
    directory = _rank_directory(rank)
    return {
        "directory": directory,
        "plan": directory + "/plan.json",
        "index": directory + "/index.json",
        "replay": directory + "/replay.json",
    }


def _validate_l0_document(document, expected_schema, label):
    try:
        _l0_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise ValueError("%s fails the L0 artifact schema" % label) from exc
    if document.get("schema") != expected_schema:
        raise ValueError("%s has the wrong L0 schema" % label)
    return document


def _identity_list_digest(identities):
    return _sha256(b"\n".join(
        CI.canonical_bytes(identity) for identity in identities))


def _implementation_digest(sources):
    return _sha256(CI.canonical_bytes(sources))


def _manifest_project_digest(sources):
    matches = [
        source["sha256"]
        for source in sources
        if source.get("path") == "prototype/jl/Manifest.toml"
    ]
    if len(matches) != 1 or not _SHA256.fullmatch(matches[0]):
        raise ValueError("L0 plan does not bind one Julia project manifest")
    return matches[0]


def _replay_checks_exact(replay):
    expected = {
        "deterministic_plan_rebuilt": True,
        "prefix_cover_exact": True,
        "all_subtrees_completed": True,
        "all_subtrees_freshly_replayed": True,
        "all_counters_reproduced": True,
        "all_accepted_leaf_digests_reproduced": True,
        "all_accepted_rings_rung0_proved": True,
        "accepted_ring_union_disjoint": True,
    }
    if replay.get("checks") != expected:
        raise ValueError("L0 replay does not carry the complete exact check set")


def _load_member(evidence_root, rank):
    paths = _artifact_paths(rank)
    documents = {}
    raw = {}
    for name, schema in (
            ("plan", L0_PLAN_SCHEMA),
            ("index", L0_INDEX_SCHEMA),
            ("replay", L0_REPLAY_SCHEMA)):
        document, blob = _canonical_file(
            _portable_path(evidence_root, paths[name]),
            "rank-%d L0 %s" % (rank, name))
        documents[name] = _validate_l0_document(
            document, schema, "rank-%d L0 %s" % (rank, name))
        raw[name] = blob

    plan = documents["plan"]
    index = documents["index"]
    replay = documents["replay"]
    if (
            plan["rank"] != rank or
            plan["fusion_multiplicity_window_max"] != 1 or
            plan["search_profile"] != SEARCH_PROFILE or
            plan["enumerator_ruleset"] != ENUMERATOR_RULESET or
            not _SNAPSHOT.fullmatch(plan["code_snapshot"]) or
            index["rank"] != rank or
            index["fusion_multiplicity_window_max"] != 1 or
            index["plan_id"] != plan["plan_id"] or
            index["plan_sha256"] != plan["plan_sha256"] or
            index["campaign_state"] != "COMPLETE_UNREPLAYED" or
            index["completed_subtrees"] != index["total_subtrees"] or
            index["pending_subtrees"] != 0 or
            index["scientific_exhaustion_claim"] is not False or
            replay["rank"] != rank or
            replay["fusion_multiplicity_window_max"] != 1 or
            replay["enumerator_ruleset"] != ENUMERATOR_RULESET or
            replay["code_snapshot"] != plan["code_snapshot"] or
            replay["plan_id"] != plan["plan_id"] or
            replay["plan_sha256"] != plan["plan_sha256"] or
            replay["replayed_subtrees"] != index["total_subtrees"] or
            replay["scientific_exhaustion_claim"] is not True or
            replay["claim_grade"] != MEMBER_GRADE):
        raise ValueError("rank-%d L0 plan/index/replay binding differs" % rank)
    _replay_checks_exact(replay)

    identities = validate_l0_replay(replay)
    if len(identities) != replay["accepted_ring_count"]:
        raise ValueError("rank-%d independent ring replay count differs" % rank)

    sources = plan["implementation_sources"]
    return {
        "member": {
            "categorical_rank": rank,
            "campaign_directory": paths["directory"],
            "plan": _binding(paths["plan"], raw["plan"]),
            "index": _binding(paths["index"], raw["index"]),
            "replay": _binding(paths["replay"], raw["replay"]),
            "plan_id": plan["plan_id"],
            "plan_sha256": plan["plan_sha256"],
            "replayed_subtrees": replay["replayed_subtrees"],
            "accepted_ring_count": replay["accepted_ring_count"],
            "accepted_ring_list_sha256":
                replay["accepted_ring_list_sha256"],
            "based_ring_identity_list_sha256":
                _identity_list_digest(identities),
        },
        "code_snapshot": plan["code_snapshot"],
        "implementation_sources_sha256":
            _implementation_digest(sources),
        "project_manifest_sha256": _manifest_project_digest(sources),
        "replay_document": replay,
        "replay_bytes": raw["replay"],
        "campaign_directory_absolute":
            _portable_path(evidence_root, paths["directory"]),
    }


def _julia_runtime():
    executable = os.environ.get("JULIA_BIN", "").strip()
    if not executable:
        executable = shutil.which("julia") or ""
    if not executable:
        raise ValueError("JULIA_BIN is required for category L0 replay")
    project = os.environ.get(
        "JULIA_VERIFY_PROJECT", _DEFAULT_PROJECT).strip()
    if not os.path.isfile(executable) and shutil.which(executable) is None:
        raise ValueError("configured Julia executable is unavailable")
    if not os.path.isdir(project):
        raise ValueError("configured Julia project is unavailable")
    return os.path.realpath(executable), os.path.realpath(project)


def _run(command, *, environment=None):
    return subprocess.run(
        command,
        cwd=_ROOT,
        env=_source_blind_environment(environment),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False)


def _governed_replayer_and_runtime():
    julia, project = _julia_runtime()
    version = _run([julia, "--version"])
    if version.returncode != 0:
        raise ValueError("Julia version query failed")
    try:
        julia_version = version.stdout.decode("utf-8").strip()
    except UnicodeDecodeError as exc:
        raise ValueError("Julia version output is not UTF-8") from exc
    if not julia_version:
        raise ValueError("Julia version output is empty")

    def replay(campaign_directory, persisted_bytes):
        with tempfile.TemporaryDirectory(
                prefix="autotqft-category-l0-replay-") as temporary:
            output = os.path.join(temporary, "replay.json")
            completed = _run([
                julia,
                "--project=" + project,
                "--startup-file=no",
                _CAMPAIGN_SCRIPT,
                "replay",
                campaign_directory,
                output,
            ])
            if completed.returncode != 0:
                detail = completed.stderr.decode(
                    "utf-8", errors="replace").strip()
                raise ValueError(
                    "clean-snapshot L0 fresh replay failed" +
                    (": " + detail if detail else ""))
            try:
                with open(output, "rb") as handle:
                    reproduced = handle.read()
            except OSError as exc:
                raise ValueError("L0 fresh replay emitted no artifact") from exc
            if reproduced != persisted_bytes:
                raise ValueError("L0 fresh replay bytes differ")

    return replay, {"julia_version": julia_version}


def _window_digest(members):
    payload = [
        "autotqft.category-coordinate.l0-window-ring-set@v1",
        [
            {
                "categorical_rank": member["categorical_rank"],
                "accepted_ring_count": member["accepted_ring_count"],
                "accepted_ring_list_sha256":
                    member["accepted_ring_list_sha256"],
                "based_ring_identity_list_sha256":
                    member["based_ring_identity_list_sha256"],
            }
            for member in members
        ],
    ]
    return _sha256(CI.canonical_bytes(payload))


def _derive_release(manifest, evidence_root, *, producer_runtime):
    validate_manifest(manifest)
    ranks = manifest["coordinate_system"]["categorical_rank_points"]
    states = [_load_member(evidence_root, rank) for rank in ranks]
    snapshots = {state["code_snapshot"] for state in states}
    source_digests = {
        state["implementation_sources_sha256"] for state in states}
    project_digests = {
        state["project_manifest_sha256"] for state in states}
    if len(snapshots) != 1:
        raise ValueError("category L0 rank campaigns use different code snapshots")
    if len(source_digests) != 1 or len(project_digests) != 1:
        raise ValueError("category L0 rank campaigns use different implementations")
    if (
            not isinstance(producer_runtime, dict) or
            set(producer_runtime) != {"julia_version"} or
            not isinstance(producer_runtime["julia_version"], str) or
            not producer_runtime["julia_version"]):
        raise ValueError("category L0 producer runtime is invalid")

    members = [state["member"] for state in states]
    release = {
        "schema": RELEASE_SCHEMA,
        "manifest": manifest,
        "manifest_sha256": _sha256(CI.canonical_bytes(manifest)),
        "code_snapshot": next(iter(snapshots)),
        "implementation_sources_sha256": next(iter(source_digests)),
        "producer_runtime": {
            "julia_version": producer_runtime["julia_version"],
            "julia_project_manifest_sha256": next(iter(project_digests)),
        },
        "members": members,
        "total_accepted_based_ring_count": sum(
            member["accepted_ring_count"] for member in members),
        "window_ring_set_sha256": _window_digest(members),
        "checks": {
            "manifest_scope_exact": True,
            "all_rank_points_present_once": True,
            "one_clean_code_snapshot": True,
            "all_member_plans_and_indices_bound": True,
            "all_subtree_covers_freshly_replayed": True,
            "all_member_replay_bytes_reproduced": True,
            "all_accepted_rings_independently_rechecked": True,
            "all_based_ring_identities_collision_safe": True,
            "external_source_firewall_closed": True,
        },
        "scientific_exhaustion_claim": True,
        "claim_grade": RELEASE_GRADE,
    }
    try:
        _validator().validate(release)
    except jsonschema.ValidationError as exc:
        raise ValueError("category L0 release artifact is invalid") from exc
    CI.canonical_bytes(release)
    return release, states


def _assemble_release(
        manifest, evidence_root, *, fresh_replayer, producer_runtime):
    if not callable(fresh_replayer):
        raise ValueError("category L0 release requires a fresh replayer")
    release, states = _derive_release(
        manifest, evidence_root, producer_runtime=producer_runtime)
    for state in states:
        fresh_replayer(
            state["campaign_directory_absolute"],
            state["replay_bytes"])
    return release


def build_release(manifest, evidence_root):
    """Build release evidence through the fixed clean-snapshot replay path."""
    fresh_replayer, runtime = _governed_replayer_and_runtime()
    return _assemble_release(
        manifest,
        evidence_root,
        fresh_replayer=fresh_replayer,
        producer_runtime=runtime)


def _validate_release_with_replayer(
        release, evidence_root, *, fresh_replayer):
    release, states = validate_release_evidence(release, evidence_root)
    for state in states:
        fresh_replayer(
            state["campaign_directory_absolute"],
            state["replay_bytes"])
    return release


def validate_release_evidence(release, evidence_root):
    """Validate persisted release evidence without reexecuting its subtrees.

    This is the downstream-writer seam for a release artifact that was already
    emitted by :func:`build_release`.  It validates the release schema, every
    bound plan/index/replay byte, the exact subtree cover summaries, every
    accepted based ring, and every collision-safe based-ring identity.  It
    deliberately does *not* grant release authority on its own: creating or
    freshly revalidating a release still requires ``build_release`` or
    ``validate_release``, both of which reexecute every subtree.
    """
    try:
        _validator().validate(release)
    except jsonschema.ValidationError as exc:
        raise ValueError("invalid category L0 release artifact") from exc
    if release.get("schema") != RELEASE_SCHEMA:
        raise ValueError("document is not a category L0 release artifact")
    runtime = release["producer_runtime"]
    rebuilt, states = _derive_release(
        release["manifest"],
        evidence_root,
        producer_runtime={"julia_version": runtime["julia_version"]})
    if CI.canonical_bytes(rebuilt) != CI.canonical_bytes(release):
        raise ValueError("category L0 release does not match its exact evidence")
    return release, states


def validate_release(release, evidence_root):
    """Freshly validate a release; no caller-supplied command runner exists."""
    fresh_replayer, _runtime = _governed_replayer_and_runtime()
    return _validate_release_with_replayer(
        release, evidence_root, fresh_replayer=fresh_replayer)


def load_release(path, evidence_root):
    release, _raw = _canonical_file(path, "category L0 release artifact")
    return validate_release(release, evidence_root)


def write_release(path, release):
    raw = CI.canonical_bytes(release)
    try:
        with open(path, "xb") as handle:
            handle.write(raw)
    except FileExistsError as exc:
        raise ValueError("refusing to replace category L0 release artifact") from exc


RANK_SCHEMA = "rings@v2"
CANON_SCHEMA = "category-l0-canon@v1"
RELEASE_RELATIVE = (
    "rings/category_l0_multfree_ranks_1_7_release_v1.json")
MANIFEST_RELATIVE = "rings/category_l0_canon_v1.json"
RANK_FILE_TEMPLATE = "rings/rings_rank%d.json"
WRITER_TARGETS = {
    MANIFEST_RELATIVE,
    *(RANK_FILE_TEMPLATE % rank for rank in range(1, 8)),
}

_CANON_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "category_l0_canon_v1.schema.json")


@functools.lru_cache(maxsize=1)
def _canon_validator():
    with open(_CANON_SCHEMA_PATH, encoding="utf-8") as handle:
        return jsonschema.Draft202012Validator(json.load(handle))


def _validate_canon_schema(document, expected_schema, label):
    try:
        _canon_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise ValueError("%s fails the category L0 canon schema" % label) from exc
    if document.get("schema") != expected_schema:
        raise ValueError("%s has the wrong schema" % label)
    CI.canonical_bytes(document)
    return document


def _member_map(release):
    members = release.get("members")
    if not isinstance(members, list):
        raise ValueError("category L0 release members are unavailable")
    result = {}
    for member in members:
        rank = member.get("categorical_rank") if isinstance(member, dict) else None
        if (
                not isinstance(rank, int) or isinstance(rank, bool) or
                rank < 1 or rank in result):
            raise ValueError("category L0 release repeats or misstates a rank")
        result[rank] = member
    return result


def _validate_release_shape(release):
    try:
        _validator().validate(release)
    except jsonschema.ValidationError as exc:
        raise ValueError("canonical category L0 release is invalid") from exc
    if (
            release.get("schema") != RELEASE_SCHEMA or
            release.get("claim_grade") != RELEASE_GRADE or
            release.get("scientific_exhaustion_claim") is not True):
        raise ValueError("canonical category L0 release lacks release authority")
    return release


def _validate_replay_member(replay, replay_raw, member):
    if CI.canonical_bytes(replay) != replay_raw:
        raise ValueError("category L0 replay bytes are not canonical")
    identities = validate_l0_replay(replay)
    _replay_checks_exact(replay)
    if (
            replay["rank"] != member["categorical_rank"] or
            replay["plan_id"] != member["plan_id"] or
            replay["plan_sha256"] != member["plan_sha256"] or
            replay["replayed_subtrees"] != member["replayed_subtrees"] or
            replay["accepted_ring_count"] != member["accepted_ring_count"] or
            replay["accepted_ring_list_sha256"] !=
                member["accepted_ring_list_sha256"] or
            _sha256(replay_raw) != member["replay"]["sha256"] or
            _identity_list_digest(identities) !=
                member["based_ring_identity_list_sha256"]):
        raise ValueError("category L0 replay differs from its release member")
    return identities


def _release_binding(release, release_raw, member):
    return {
        "file": RELEASE_RELATIVE,
        "sha256": _sha256(release_raw),
        "schema": release["schema"],
        "claim_grade": release["claim_grade"],
        "manifest_sha256": release["manifest_sha256"],
        "code_snapshot": release["code_snapshot"],
        "window_ring_set_sha256": release["window_ring_set_sha256"],
        "member_sha256": _sha256(CI.canonical_bytes(member)),
        "plan_id": member["plan_id"],
        "plan_sha256": member["plan_sha256"],
        "replay_sha256": member["replay"]["sha256"],
        "accepted_ring_list_sha256":
            member["accepted_ring_list_sha256"],
        "based_ring_identity_list_sha256":
            member["based_ring_identity_list_sha256"],
    }


def _rank_document(release, release_raw, member, replay, replay_raw):
    _validate_replay_member(replay, replay_raw, member)
    document = {
        "schema": RANK_SCHEMA,
        "rank": member["categorical_rank"],
        "count": member["accepted_ring_count"],
        "fusion_multiplicity_window_max": 1,
        "release_binding":
            _release_binding(release, release_raw, member),
        "replay": copy.deepcopy(replay),
        "checks": {
            "release_member_exact": True,
            "replay_bytes_exact": True,
            "accepted_ring_list_exact": True,
            "all_rings_independently_rung0_proved": True,
            "all_based_ring_identities_collision_safe": True,
            "historical_ring_list_not_used_as_input": True,
        },
    }
    return document


def _derive_canon(release, release_raw, states):
    """Derive all canonical documents from release-bound replay states."""
    _validate_release_shape(release)
    if CI.canonical_bytes(release) != release_raw:
        raise ValueError("canonical category L0 release bytes differ")
    ranks = release["manifest"]["coordinate_system"][
        "categorical_rank_points"]
    members = _member_map(release)
    state_map = {}
    for state in states:
        member = state.get("member") if isinstance(state, dict) else None
        rank = member.get("categorical_rank") if isinstance(member, dict) else None
        if rank in state_map or rank not in members or member != members.get(rank):
            raise ValueError("category L0 writer states differ from the release")
        state_map[rank] = state
    if ranks != sorted(members) or ranks != sorted(state_map):
        raise ValueError("category L0 writer rank set is incomplete")

    documents = {}
    rows = []
    for rank in ranks:
        member = members[rank]
        state = state_map[rank]
        replay = state.get("replay_document")
        replay_raw = state.get("replay_bytes")
        if not isinstance(replay, dict) or not isinstance(replay_raw, bytes):
            raise ValueError("category L0 writer lacks exact replay bytes")
        document = _rank_document(
            release, release_raw, member, replay, replay_raw)
        relative = RANK_FILE_TEMPLATE % rank
        raw = CI.canonical_bytes(document)
        documents[rank] = document
        rows.append({
            "categorical_rank": rank,
            "file": relative,
            "sha256": _sha256(raw),
            "count": document["count"],
            "accepted_ring_list_sha256":
                member["accepted_ring_list_sha256"],
            "based_ring_identity_list_sha256":
                member["based_ring_identity_list_sha256"],
        })

    manifest = {
        "schema": CANON_SCHEMA,
        "release_file": RELEASE_RELATIVE,
        "release_sha256": _sha256(release_raw),
        "release_manifest_sha256": release["manifest_sha256"],
        "code_snapshot": release["code_snapshot"],
        "window_ring_set_sha256": release["window_ring_set_sha256"],
        "rank_files": rows,
        "total_accepted_based_ring_count": sum(
            document["count"] for document in documents.values()),
        "checks": {
            "released_rank_set_exact": True,
            "all_rank_files_bound": True,
            "all_replays_independently_checked": True,
            "all_based_ring_identities_collision_safe": True,
            "source_blind_release_only": True,
            "manifest_written_after_rank_files": True,
        },
    }
    if (
            manifest["total_accepted_based_ring_count"] !=
            release["total_accepted_based_ring_count"]):
        raise ValueError("category L0 canon total differs from the release")
    return manifest, documents


def validate_canon_documents(release, release_raw, manifest, documents):
    """Independently validate a complete in-memory canonical ring set."""
    # Rebuild from the independently checked replays, then compare every field.
    # Schemas on both the input and the freshly constructed copy repeat that
    # same boundary; no rank or release member is omitted from this comparison.
    try:
        states = [{
            "member": member,
            "replay_document": documents[member["categorical_rank"]]["replay"],
            "replay_bytes": CI.canonical_bytes(
                documents[member["categorical_rank"]]["replay"]),
        } for member in release["members"]]
    except (KeyError, TypeError) as exc:
        raise ValueError("category L0 canon lacks a complete replay set") from exc
    rebuilt_manifest, rebuilt_documents = _derive_canon(
        release, release_raw, states)
    if CI.canonical_bytes(rebuilt_manifest) != CI.canonical_bytes(manifest):
        raise ValueError("category L0 canon manifest does not reproduce")
    if set(rebuilt_documents) != set(documents):
        raise ValueError("category L0 canon rank-file set differs")
    for rank, rebuilt in rebuilt_documents.items():
        if CI.canonical_bytes(rebuilt) != CI.canonical_bytes(documents[rank]):
            raise ValueError("rank-%d category L0 canon differs" % rank)
    return manifest


def load_canon(root=_ROOT):
    """Load and independently validate the committed canonical ring set."""
    release, release_raw = _canonical_file(
        _portable_path(root, RELEASE_RELATIVE),
        "canonical category L0 release")
    manifest, _manifest_raw = _canonical_file(
        _portable_path(root, MANIFEST_RELATIVE),
        "category L0 canon manifest")
    _validate_canon_schema(manifest, CANON_SCHEMA, "category L0 canon manifest")
    documents = {}
    listed = set()
    for row in manifest["rank_files"]:
        rank = row["categorical_rank"]
        relative = row["file"]
        if rank in documents or relative in listed:
            raise ValueError("category L0 canon repeats a rank file")
        document, raw = _canonical_file(
            _portable_path(root, relative),
            "rank-%d category L0 canon" % rank)
        if _sha256(raw) != row["sha256"]:
            raise ValueError("rank-%d category L0 canon digest differs" % rank)
        documents[rank] = document
        listed.add(relative)
    actual = {
        os.path.relpath(path, root).replace(os.sep, "/")
        for path in glob.glob(os.path.join(root, "rings", "rings_rank*.json"))
    }
    if actual != listed:
        raise ValueError("category L0 canon rank-file universe differs")
    validate_canon_documents(
        release, release_raw, manifest, documents)
    return manifest, documents


def _run_git(arguments):
    completed = subprocess.run(
        ["git", "-C", _ROOT, *arguments],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False)
    if completed.returncode != 0:
        raise ValueError("category L0 writer Git precondition failed")
    return completed.stdout


def _validate_worktree_status(raw, *, allow_writer_targets):
    changes = [entry for entry in raw.split(b"\0") if entry]
    for entry in changes:
        if len(entry) < 4 or entry[2:3] != b" ":
            raise ValueError("category L0 writer cannot parse Git status")
        status = entry[:2]
        try:
            path = entry[3:].decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError("category L0 writer sees a non-UTF-8 path") from exc
        if (
                not allow_writer_targets or
                b"R" in status or b"C" in status or
                path not in WRITER_TARGETS):
            raise ValueError(
                "category L0 canonical writer sees an unrelated worktree change")


def _require_clean_committed_release(*, allow_writer_targets=False):
    status = _run_git([
        "status", "--porcelain=v1", "-z", "--untracked-files=all"])
    _validate_worktree_status(
        status, allow_writer_targets=allow_writer_targets)
    committed = _run_git(["show", "HEAD:" + RELEASE_RELATIVE])
    with open(os.path.join(_ROOT, *RELEASE_RELATIVE.split("/")), "rb") as handle:
        current = handle.read()
    if committed != current:
        raise ValueError("category L0 canonical release is not committed at HEAD")


def _require_source_blind_environment(environment=None):
    environment = os.environ if environment is None else environment
    present = sorted(
        name for name in FORBIDDEN_BLIND_INPUT_ENVIRONMENT
        if name in environment)
    if present:
        raise ValueError(
            "category L0 canonical writer sees forbidden blind inputs: " +
            ", ".join(present))


def derive_from_evidence(evidence_root):
    release, release_raw = _canonical_file(
        os.path.join(_ROOT, *RELEASE_RELATIVE.split("/")),
        "canonical category L0 release")
    release, states = validate_release_evidence(
        release, evidence_root)
    return release, release_raw, *_derive_canon(
        release, release_raw, states)


def _write_new(path, raw):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        with open(path, "xb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
    except FileExistsError as exc:
        raise ValueError("refusing to replace staged category L0 output") from exc


def _replace(path, raw):
    directory = os.path.dirname(path)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".category-l0-canon-", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except Exception:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def _create_staging_directory(path):
    parent = os.path.dirname(path)
    if not parent or parent == path:
        raise ValueError("category L0 staging output has no safe parent")
    os.makedirs(parent, exist_ok=True)
    try:
        os.mkdir(path)
    except FileExistsError as exc:
        raise ValueError("category L0 staging output already exists") from exc


def write_staging(evidence_root, output_directory):
    _require_source_blind_environment()
    _require_clean_committed_release()
    release, release_raw, manifest, documents = derive_from_evidence(
        evidence_root)
    output = os.path.realpath(os.path.abspath(output_directory))
    rings_root = os.path.realpath(os.path.join(_ROOT, "rings"))
    if output == rings_root or os.path.commonpath([rings_root, output]) == rings_root:
        raise ValueError("staging output cannot be inside the canonical rings tree")
    _create_staging_directory(output)
    for rank, document in sorted(documents.items()):
        _write_new(
            os.path.join(output, "rings_rank%d.json" % rank),
            CI.canonical_bytes(document))
    _write_new(
        os.path.join(output, os.path.basename(MANIFEST_RELATIVE)),
        CI.canonical_bytes(manifest))
    return release, release_raw, manifest, documents


def promote(evidence_root):
    """Replace the complete canonical rank set; publish its manifest last."""
    _require_source_blind_environment()
    # A prior stopped promotion may have replaced a strict subset of these
    # exact targets.  Allow only that recoverable state; every unrelated change
    # still blocks before evidence is read or canonical data is replaced.
    _require_clean_committed_release(allow_writer_targets=True)
    release, release_raw, manifest, documents = derive_from_evidence(
        evidence_root)
    expected = {
        RANK_FILE_TEMPLATE % rank for rank in sorted(documents)}
    actual = {
        os.path.relpath(path, _ROOT).replace(os.sep, "/")
        for path in glob.glob(os.path.join(_ROOT, "rings", "rings_rank*.json"))
    }
    if actual != expected:
        raise ValueError("canonical rank-file universe differs from the release")
    # All documents and all evidence have already validated in memory.  Rank
    # files are replaced first; the exact set-binding manifest is published
    # last, so consumers fail closed if the process stops between writes.
    for rank, document in sorted(documents.items()):
        _replace(
            os.path.join(_ROOT, *RANK_FILE_TEMPLATE.split("/")[:-1],
                         "rings_rank%d.json" % rank),
            CI.canonical_bytes(document))
    _replace(
        os.path.join(_ROOT, *MANIFEST_RELATIVE.split("/")),
        CI.canonical_bytes(manifest))
    load_canon(_ROOT)
    return release, release_raw, manifest, documents


def main(arguments=None):
    parser = argparse.ArgumentParser(
        description="build, publish or read a finite category L0 window")
    commands = parser.add_subparsers(dest="action", required=True)
    build = commands.add_parser("build")
    build.add_argument("manifest")
    build.add_argument("evidence_root")
    build.add_argument("output")
    validate = commands.add_parser("validate")
    validate.add_argument("release")
    validate.add_argument("evidence_root")
    staging = commands.add_parser("canon-build")
    staging.add_argument("evidence_root")
    staging.add_argument("output_directory")
    promote_parser = commands.add_parser("canon-promote")
    promote_parser.add_argument("evidence_root")
    commands.add_parser("canon-validate")
    args = parser.parse_args(arguments)
    if args.action.startswith("canon-"):
        if args.action == "canon-build":
            _release, _raw, manifest, documents = write_staging(
                args.evidence_root, args.output_directory)
        elif args.action == "canon-promote":
            _release, _raw, manifest, documents = promote(args.evidence_root)
        else:
            manifest, documents = load_canon(_ROOT)
        summary = {key: manifest[key] for key in (
            "schema", "total_accepted_based_ring_count", "release_sha256")}
        summary["rank_points"] = sorted(documents)
    else:
        if args.action == "build":
            release = build_release(load_manifest(args.manifest), args.evidence_root)
            write_release(args.output, release)
        else:
            release = load_release(args.release, args.evidence_root)
        summary = {key: release[key] for key in (
            "schema", "claim_grade", "code_snapshot", "total_accepted_based_ring_count")}
        summary["rank_points"] = [member["categorical_rank"] for member in release["members"]]
        if args.action == "build":
            summary["output"] = os.path.basename(args.output)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
