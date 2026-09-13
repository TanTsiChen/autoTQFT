"""Single-writer promotion of a released category-coordinate L0 window.

The finite-window release is the authority; historical ``rings@v1`` files are
never an input.  The writer validates every plan/index/replay binding in the
external evidence root, independently rechecks every based ring and canonical
identity, and then derives one ``rings@v2`` document per released rank.  A
small canon manifest binds the exact rank-file set and is written last, so a
crash during promotion is fail-closed for consumers.

Fresh subtree execution belongs to ``category_l0_release.py build/validate``.
This downstream writer accepts only the committed canonical release artifact
that those commands emitted; its evidence-only validation cannot create a new
release claim.
"""

import argparse
import copy
import functools
import glob
import hashlib
import json
import os
import re
import subprocess
import tempfile

import jsonschema

from autotqft.evidence import exact_json as CI
import category_l0_release as RELEASE
import kb_identity_v2 as K2
import spine_origin as ORIGIN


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

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "category_l0_canon_v1.schema.json")
_SAFE_REPO_PATH = re.compile(
    r"^(?!/)(?!.*//)(?!.*(?:^|/)\.{1,2}(?:/|$))"
    r"(?!.*\\)(?!.*\/$)[^\x00]+$")


@functools.lru_cache(maxsize=1)
def _validator():
    with open(_SCHEMA_PATH, encoding="utf-8") as handle:
        return jsonschema.Draft202012Validator(json.load(handle))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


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


def _validate_schema(document, expected_schema, label):
    try:
        _validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise ValueError("%s fails the category L0 canon schema" % label) from exc
    if document.get("schema") != expected_schema:
        raise ValueError("%s has the wrong schema" % label)
    CI.canonical_bytes(document)
    return document


def _identity_list_digest(identities):
    return _sha256(b"\n".join(
        CI.canonical_bytes(identity) for identity in identities))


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
        RELEASE._validator().validate(release)
    except jsonschema.ValidationError as exc:
        raise ValueError("canonical category L0 release is invalid") from exc
    if (
            release.get("schema") != RELEASE.RELEASE_SCHEMA or
            release.get("claim_grade") != RELEASE.RELEASE_GRADE or
            release.get("scientific_exhaustion_claim") is not True):
        raise ValueError("canonical category L0 release lacks release authority")
    return release


def _validate_replay_member(replay, replay_raw, member):
    if CI.canonical_bytes(replay) != replay_raw:
        raise ValueError("category L0 replay bytes are not canonical")
    identities = ORIGIN.validate_l0_replay(
        replay,
        K2.mint_based_ring_identity,
        K2.validate_based_ring_identity)
    RELEASE._replay_checks_exact(replay)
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
    _validate_schema(document, RANK_SCHEMA, "category L0 rank document")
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
    _validate_schema(manifest, CANON_SCHEMA, "category L0 canon manifest")
    return manifest, documents


def validate_canon_documents(release, release_raw, manifest, documents):
    """Independently validate a complete in-memory canonical ring set."""
    _validate_schema(manifest, CANON_SCHEMA, "category L0 canon manifest")
    members = _member_map(_validate_release_shape(release))
    states = []
    for rank, member in sorted(members.items()):
        document = documents.get(rank)
        _validate_schema(
            document, RANK_SCHEMA, "rank-%d category L0 canon" % rank)
        replay = document["replay"]
        states.append({
            "member": member,
            "replay_document": replay,
            "replay_bytes": CI.canonical_bytes(replay),
        })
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


def _portable_repo_path(root, relative):
    if not isinstance(relative, str) or not _SAFE_REPO_PATH.fullmatch(relative):
        raise ValueError("category L0 canon path is not portable")
    root = os.path.realpath(os.path.abspath(root))
    path = os.path.realpath(os.path.join(root, *relative.split("/")))
    if os.path.commonpath([root, path]) != root:
        raise ValueError("category L0 canon path escapes the repository")
    return path


def load_canon(root=_ROOT):
    """Load and independently validate the committed canonical ring set."""
    release, release_raw = _canonical_file(
        _portable_repo_path(root, RELEASE_RELATIVE),
        "canonical category L0 release")
    manifest, _manifest_raw = _canonical_file(
        _portable_repo_path(root, MANIFEST_RELATIVE),
        "category L0 canon manifest")
    _validate_schema(manifest, CANON_SCHEMA, "category L0 canon manifest")
    documents = {}
    listed = set()
    for row in manifest["rank_files"]:
        rank = row["categorical_rank"]
        relative = row["file"]
        if rank in documents or relative in listed:
            raise ValueError("category L0 canon repeats a rank file")
        document, raw = _canonical_file(
            _portable_repo_path(root, relative),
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
        name for name in RELEASE.FORBIDDEN_BLIND_INPUT_ENVIRONMENT
        if name in environment)
    if present:
        raise ValueError(
            "category L0 canonical writer sees forbidden blind inputs: " +
            ", ".join(present))


def derive_from_evidence(evidence_root):
    release, release_raw = _canonical_file(
        os.path.join(_ROOT, *RELEASE_RELATIVE.split("/")),
        "canonical category L0 release")
    release, states = RELEASE.validate_release_evidence(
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
        description="derive or validate released category L0 canonical rings")
    subparsers = parser.add_subparsers(dest="action", required=True)
    build = subparsers.add_parser("build")
    build.add_argument("evidence_root")
    build.add_argument("output_directory")
    promote_parser = subparsers.add_parser("promote")
    promote_parser.add_argument("evidence_root")
    subparsers.add_parser("validate")
    args = parser.parse_args(arguments)
    if args.action == "build":
        _release, _raw, manifest, documents = write_staging(
            args.evidence_root, args.output_directory)
    elif args.action == "promote":
        _release, _raw, manifest, documents = promote(args.evidence_root)
    else:
        manifest, documents = load_canon(_ROOT)
    print(json.dumps({
        "schema": manifest["schema"],
        "rank_points": sorted(documents),
        "total_accepted_based_ring_count":
            manifest["total_accepted_based_ring_count"],
        "release_sha256": manifest["release_sha256"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
