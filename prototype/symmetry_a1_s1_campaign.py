"""Durable finite-manifest campaign for the released A1 S1 construction lane.

The campaign is source blind, clean-snapshot bound, resumable member by member,
and no-ingest.  Its terminal proposition is exactly the parameter set in
``symmetry_a1_s1_release_v1.json``.  It persists construction identities for
the product-origin adapter and writes the family replay only after every
member, real released-L0 match, independent formula/verifier replay, and
ordinary exact scalar spine identity has closed.

The output directory is machine-local evidence under ``AUTOTQFT_WORK`` (or an
equivalent external workspace), never a canonical repository data tree.
"""

import argparse
import hashlib
import json
import os
import subprocess

import canonical_identity as CI
import symmetry_a1_s1 as A1


RUN_SCHEMA = "symmetry-a1-s1-campaign-run@v1"
REPLAY_SCHEMA = "symmetry-a1-s1-campaign-replay@v1"
RUN_FILE = "run.json"
REPLAY_FILE = "family_replay.json"
MANIFEST_RELATIVE = "prototype/campaigns/symmetry_a1_s1_release_v1.json"
RELEASE_ROOT_RELATIVE = "symmetry/a1_s1_levels_1_4_release_v1"
REPLAY_CHECKS = {
    "all_manifest_members_persisted_exactly_once": True,
    "all_origin_identity_artifacts_persisted": True,
    "family_replay_written_last": True,
    "resume_requires_byte_identity": True,
    "product_ingest_performed": False,
}

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
_IMPLEMENTATION_FILES = (
    "prototype/symmetry_a1_s1.py",
    "prototype/symmetry_a1_s1_campaign.py",
    "prototype/campaigns/symmetry_a1_s1_release_v1.json",
    "prototype/schemas/symmetry_a1_s1_artifact_v1.schema.json",
    "prototype/canonical_identity.py",
    "prototype/category_l0_canon.py",
    "prototype/db_schema.py",
    "prototype/kb_identity_v2.py",
    "prototype/spine_origin.py",
    "prototype/identity_domain_registry.py",
    "prototype/identity_domain_registry_proposal.json",
    "prototype/jl/symmetry_a1_s1_generate.jl",
    "prototype/jl/symmetry_a1_s1_replay.jl",
    "prototype/jl/symmetry_a1_s1_spine_identity.jl",
    "prototype/jl/src/A1WZW.jl",
    "prototype/jl/src/CanonicalGaugeLattice.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/GaugeClasses.jl",
    "prototype/jl/src/IdentityDomainRegistry.jl",
    "prototype/jl/src/Spine.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "rings/category_l0_multfree_ranks_1_7_release_v1.json",
    "rings/category_l0_canon_v1.json",
    *("rings/rings_rank%d.json" % rank for rank in range(1, 8)),
)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _is_sha256(value):
    return (
        isinstance(value, str) and len(value) == 64 and
        all(character in "0123456789abcdef" for character in value))


def _exact_json_file(path, label, *, require_canonical=True):
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise ValueError("%s is unavailable" % label) from exc
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, json.JSONDecodeError) as exc:
        raise ValueError("%s is not strict exact JSON" % label) from exc
    if require_canonical and CI.canonical_bytes(document) != raw:
        raise ValueError("%s is not canonical exact JSON" % label)
    return document, raw


def _git(repo, *arguments):
    completed = subprocess.run(
        ["git", "-C", repo, *arguments],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False)
    if completed.returncode != 0:
        raise ValueError("A1 S1 campaign Git precondition failed")
    return completed.stdout


def _require_source_blind_environment(environment=None):
    environment = os.environ if environment is None else environment
    present = sorted(
        name for name in A1.FORBIDDEN_BLIND_INPUT_ENVIRONMENT
        if name in environment)
    if present:
        raise ValueError(
            "A1 S1 campaign sees forbidden blind inputs: " +
            ", ".join(present))


def _repo_file(repo, relative):
    path = os.path.realpath(os.path.join(repo, *relative.split("/")))
    root = os.path.realpath(repo)
    if os.path.commonpath([root, path]) != root or not os.path.isfile(path):
        raise ValueError("A1 S1 implementation file is unavailable")
    return path


def _implementation_binding(repo):
    rows = []
    for relative in sorted(_IMPLEMENTATION_FILES):
        with open(_repo_file(repo, relative), "rb") as handle:
            raw = handle.read()
        committed = _git(repo, "show", "HEAD:" + relative)
        if committed != raw:
            raise ValueError(
                "A1 S1 implementation differs from committed HEAD")
        rows.append({"file": relative, "sha256": _sha256(raw)})
    return {
        "files": rows,
        "file_set_sha256": _sha256(CI.canonical_bytes(rows)),
    }


def _require_clean_snapshot(repo):
    if _git(
            repo, "status", "--porcelain=v1", "--untracked-files=all"):
        raise ValueError("A1 S1 campaign requires a clean repository snapshot")
    snapshot = _git(repo, "rev-parse", "HEAD").decode("ascii").strip()
    if len(snapshot) != 40:
        raise ValueError("A1 S1 campaign snapshot is not a full Git identity")
    return snapshot


def _outside_repository(path, repo):
    output = os.path.realpath(os.path.abspath(path))
    root = os.path.realpath(os.path.abspath(repo))
    if output == root or os.path.commonpath([root, output]) == root:
        raise ValueError(
            "A1 S1 campaign evidence must live outside the repository")
    return output


def _write_or_compare(path, document):
    raw = CI.canonical_bytes(document)
    directory = os.path.dirname(path)
    os.makedirs(directory, exist_ok=True)
    pending = path + ".pending-" + _sha256(raw)

    if os.path.exists(path):
        existing, existing_raw = _exact_json_file(
            path, "resumed A1 S1 campaign artifact")
        if existing_raw != raw or existing != document:
            raise ValueError(
                "resumed A1 S1 campaign artifact differs from exact replay")
        if os.path.exists(pending):
            pending_document, pending_raw = _exact_json_file(
                pending, "resumed pending A1 S1 campaign artifact")
            if pending_raw != raw or pending_document != document:
                raise ValueError(
                    "pending A1 S1 campaign artifact differs from exact replay")
            os.unlink(pending)
        return _sha256(raw)

    # Write and fsync a content-addressed sibling first, then install it with a
    # no-overwrite hard link.  If the process stops before the link or unlink,
    # the next exact replay can finish the same write; a different pending byte
    # string fails closed.  Campaign members are written once, not checkpointed
    # inside the algebraic computation.
    try:
        with open(pending, "xb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
    except FileExistsError:
        pending_document, pending_raw = _exact_json_file(
            pending, "resumed pending A1 S1 campaign artifact")
        if pending_raw != raw or pending_document != document:
            raise ValueError(
                "pending A1 S1 campaign artifact differs from exact replay")
    try:
        os.link(pending, path)
    except FileExistsError:
        existing, existing_raw = _exact_json_file(
            path, "resumed A1 S1 campaign artifact")
        if existing_raw != raw or existing != document:
            raise ValueError(
                "resumed A1 S1 campaign artifact differs from exact replay")
    os.unlink(pending)
    directory_fd = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(directory_fd)
    finally:
        os.close(directory_fd)
    return _sha256(raw)


def _validate_run(run, *, expected_implementation_files=None):
    required = {
        "schema", "code_snapshot", "family_manifest",
        "construction_ruleset", "parameter_points", "member_artifacts",
        "implementation", "environment_contract",
    }
    if (
            not isinstance(run, dict) or set(run) != required or
            run.get("schema") != RUN_SCHEMA or
            not isinstance(run.get("code_snapshot"), str) or
            len(run["code_snapshot"]) != 40 or
            any(
                character not in "0123456789abcdef"
                for character in run["code_snapshot"]) or
            run.get("construction_ruleset") != A1.RULESET or
            run.get("environment_contract") != {
                "external_source_input_used": False,
                "prior_product_kb_input_used": False,
                "operational_time_is_scientific_boundary": False,
                "operational_memory_is_scientific_boundary": False,
            }):
        raise ValueError("invalid A1 S1 campaign run envelope")
    manifest = run["family_manifest"]
    if (
            not isinstance(manifest, dict) or
            set(manifest) != {"file", "sha256"} or
            manifest.get("file") != MANIFEST_RELATIVE or
            not _is_sha256(manifest.get("sha256"))):
        raise ValueError("invalid A1 S1 campaign manifest binding")
    points = run["parameter_points"]
    if (
            not isinstance(points, list) or not points or
            any(
                not isinstance(point, dict) or set(point) != {"level"} or
                not isinstance(point["level"], int) or
                isinstance(point["level"], bool) or point["level"] <= 0
                for point in points) or
            [point["level"] for point in points] !=
                sorted({point["level"] for point in points})):
        raise ValueError("invalid A1 S1 campaign parameter set")
    expected_member_artifacts = [
        "members/level-%04d/artifact.json" % point["level"]
        for point in points]
    if run["member_artifacts"] != expected_member_artifacts:
        raise ValueError("invalid A1 S1 campaign member-artifact set")
    implementation = run["implementation"]
    if (
            not isinstance(implementation, dict) or
            set(implementation) != {"files", "file_set_sha256"} or
            not _is_sha256(implementation.get("file_set_sha256")) or
            not isinstance(implementation.get("files"), list)):
        raise ValueError("invalid A1 S1 campaign implementation binding")
    rows = implementation["files"]
    if (
            not rows or
            any(
                not isinstance(row, dict) or
                set(row) != {"file", "sha256"} or
                not isinstance(row.get("file"), str) or
                "\\" in row["file"] or "\0" in row["file"] or
                any(part in ("", ".", "..")
                    for part in row["file"].split("/")) or
                not _is_sha256(row.get("sha256"))
                for row in rows) or
            implementation["file_set_sha256"] !=
                _sha256(CI.canonical_bytes(rows))):
        raise ValueError("A1 S1 campaign implementation file set differs")
    files = [row["file"] for row in rows]
    if (files != sorted(set(files)) or
            {row["file"]: row["sha256"] for row in rows}.get(
                manifest["file"]) != manifest["sha256"] or
            (expected_implementation_files is not None and
             files != sorted(expected_implementation_files))):
        raise ValueError("A1 S1 campaign implementation file set differs")
    # A completed record declares its historical byte inventory, not today's
    # dependency set. Reading it is not a fresh proof of dependency closure.
    # New attempts still bind every current file; exact run equality controls
    # resume/replay, and historical authentication checks the recorded commit.
    CI.canonical_bytes(run)
    return run


def _validate_historical_implementation(repo, run):
    _validate_run(run)
    snapshot = run["code_snapshot"]
    if _git(repo, "cat-file", "-t", snapshot).strip() != b"commit":
        raise ValueError("A1 S1 campaign snapshot is not a Git commit")
    for row in run["implementation"]["files"]:
        raw = _git(repo, "show", snapshot + ":" + row["file"])
        if _sha256(raw) != row["sha256"]:
            raise ValueError(
                "A1 S1 historical implementation binding differs")
    return run["implementation"]


def _run_document(repo, snapshot, manifest, manifest_raw):
    implementation = _implementation_binding(repo)
    levels = [point["level"] for point in manifest["parameter_points"]]
    document = {
        "schema": RUN_SCHEMA,
        "code_snapshot": snapshot,
        "family_manifest": {
            "file": MANIFEST_RELATIVE,
            "sha256": _sha256(manifest_raw),
        },
        "construction_ruleset": A1.RULESET,
        "parameter_points": [
            {"level": level} for level in levels],
        "member_artifacts": [
            "members/level-%04d/artifact.json" % level
            for level in levels],
        "implementation": implementation,
        "environment_contract": {
            "external_source_input_used": False,
            "prior_product_kb_input_used": False,
            "operational_time_is_scientific_boundary": False,
            "operational_memory_is_scientific_boundary": False,
        },
    }
    return _validate_run(
        document, expected_implementation_files=_IMPLEMENTATION_FILES)


def _identity_path(level, name):
    return "members/level-%04d/%s.json" % (level, name)


def _expected_evidence_files(run):
    levels = [point["level"] for point in run["parameter_points"]]
    expected = {RUN_FILE, REPLAY_FILE}
    for level in levels:
        expected.add("members/level-%04d/artifact.json" % level)
        for name in (
                "family_manifest_identity",
                "family_member_identity",
                "construction_replay_identity"):
            expected.add(_identity_path(level, name))
    return expected


def _persist_member(root, artifact, *, already_validated):
    if not already_validated:
        A1.validate_artifact(artifact)
    level = artifact["family_member_identity"]["payload"][
        "coordinates"]["level"]
    relative = "members/level-%04d/artifact.json" % level
    artifact_sha256 = _write_or_compare(
        os.path.join(root, *relative.split("/")), artifact)
    identity_rows = []
    for field, filename in (
            ("family_manifest_identity", "family_manifest_identity"),
            ("family_member_identity", "family_member_identity"),
            ("construction_replay_identity", "construction_replay_identity")):
        identity = artifact[field]
        identity_relative = _identity_path(level, filename)
        identity_rows.append({
            "role": field,
            "file": identity_relative,
            "sha256": _write_or_compare(
                os.path.join(root, *identity_relative.split("/")),
                identity),
            "identity_id": identity["id"],
        })
    return {
        "level": level,
        "artifact": relative,
        "artifact_sha256": artifact_sha256,
        "identity_artifacts": identity_rows,
    }


def materialize_evidence(
        root, run, artifacts, family_replay, *, artifacts_already_validated=False):
    """Write or exactly resume one already validated in-memory campaign."""
    if (
            not isinstance(run, dict) or run.get("schema") != RUN_SCHEMA or
            not isinstance(artifacts, list) or not artifacts or
            not isinstance(family_replay, dict) or
            family_replay.get("schema") != A1.FAMILY_REPLAY_SCHEMA):
        raise ValueError("invalid A1 S1 campaign materialization input")
    _validate_run(run)
    root = os.path.realpath(os.path.abspath(root))
    os.makedirs(root, exist_ok=True)
    _write_or_compare(os.path.join(root, RUN_FILE), run)
    rows = []
    for artifact in artifacts:
        rows.append(_persist_member(
            root,
            artifact,
            already_validated=artifacts_already_validated))
    rows.sort(key=lambda row: row["level"])
    expected_levels = [
        point["level"] for point in run["parameter_points"]]
    if [row["level"] for row in rows] != expected_levels:
        raise ValueError("A1 S1 campaign materialization misses a member")
    replay = {
        "schema": REPLAY_SCHEMA,
        "run": run,
        "family_replay": family_replay,
        "persisted_members": rows,
        "checks": dict(REPLAY_CHECKS),
    }
    _write_or_compare(os.path.join(root, REPLAY_FILE), replay)
    return replay


def load_evidence(root, *, fresh_validate_members=True):
    """Validate persisted byte bindings without granting fresh-replay authority."""
    root = os.path.realpath(os.path.abspath(root))
    run, _run_raw = _exact_json_file(
        os.path.join(root, RUN_FILE), "A1 S1 campaign run")
    replay, _replay_raw = _exact_json_file(
        os.path.join(root, REPLAY_FILE), "A1 S1 campaign replay")
    if (
            run.get("schema") != RUN_SCHEMA or
            not isinstance(replay, dict) or
            set(replay) != {
                "schema", "run", "family_replay", "persisted_members",
                "checks"} or
            replay.get("schema") != REPLAY_SCHEMA or
            replay.get("run") != run or
            not isinstance(replay.get("family_replay"), dict) or
            replay["family_replay"].get("schema") !=
                A1.FAMILY_REPLAY_SCHEMA or
            replay.get("checks") != REPLAY_CHECKS):
        raise ValueError("A1 S1 persisted campaign envelope is inconsistent")
    _validate_run(run)
    actual_files = set()
    for directory, subdirectories, filenames in os.walk(root):
        if any(
                os.path.islink(os.path.join(directory, name))
                for name in subdirectories + filenames):
            raise ValueError("A1 S1 persisted campaign contains a symlink")
        actual_files.update(
            os.path.relpath(
                os.path.join(directory, filename), root).replace(os.sep, "/")
            for filename in filenames)
    if actual_files != _expected_evidence_files(run):
        raise ValueError("A1 S1 persisted campaign file universe differs")
    expected_levels = [
        point["level"] for point in run["parameter_points"]]
    rows = replay.get("persisted_members")
    if (
            not isinstance(rows, list) or
            [row.get("level") for row in rows] != expected_levels):
        raise ValueError("A1 S1 persisted member universe is incomplete")
    artifacts = []
    for row in rows:
        level = row.get("level") if isinstance(row, dict) else None
        if not isinstance(level, int) or isinstance(level, bool) or level <= 0:
            raise ValueError("A1 S1 persisted member binding is malformed")
        expected_artifact = "members/level-%04d/artifact.json" % level
        if (
                not isinstance(row, dict) or
                set(row) != {
                    "level", "artifact", "artifact_sha256",
                    "identity_artifacts"} or
                row.get("artifact") != expected_artifact or
                not _is_sha256(row.get("artifact_sha256"))):
            raise ValueError("A1 S1 persisted member binding is malformed")
        artifact, artifact_raw = _exact_json_file(
            os.path.join(root, *row["artifact"].split("/")),
            "A1 S1 persisted member artifact")
        if _sha256(artifact_raw) != row["artifact_sha256"]:
            raise ValueError("A1 S1 persisted member digest differs")
        if fresh_validate_members:
            A1.validate_artifact(artifact)
        artifacts.append(artifact)
        try:
            artifact_level = artifact["family_member_identity"]["payload"][
                "coordinates"]["level"]
        except (KeyError, TypeError):
            raise ValueError("A1 S1 persisted member artifact is malformed")
        if artifact_level != level:
            raise ValueError("A1 S1 persisted member level differs")
        expected_identities = {
            "family_manifest_identity": artifact["family_manifest_identity"],
            "family_member_identity": artifact["family_member_identity"],
            "construction_replay_identity":
                artifact["construction_replay_identity"],
        }
        identity_rows = row.get("identity_artifacts")
        expected_identity_files = {
            role: _identity_path(level, role)
            for role in expected_identities}
        if (
                not isinstance(identity_rows, list) or
                len(identity_rows) != len(expected_identities) or
                {item.get("role") for item in identity_rows
                 if isinstance(item, dict)} != set(expected_identities)):
            raise ValueError("A1 S1 persisted origin identity set differs")
        for item in identity_rows:
            if (
                    not isinstance(item, dict) or
                    set(item) != {"role", "file", "sha256", "identity_id"} or
                    item.get("file") != expected_identity_files[item["role"]] or
                    not _is_sha256(item.get("sha256")) or
                    not isinstance(item.get("identity_id"), str)):
                raise ValueError("A1 S1 persisted origin identity binding differs")
            identity, raw = _exact_json_file(
                os.path.join(root, *item["file"].split("/")),
                "A1 S1 persisted origin identity")
            expected = expected_identities[item["role"]]
            if (
                    _sha256(raw) != item["sha256"] or
                    item["identity_id"] != expected["id"] or
                    not CI.compare_identity_for_write(identity, expected)):
                raise ValueError("A1 S1 persisted origin identity differs")
    if replay["family_replay"].get("artifact_set_sha256") != _sha256(
            b"\n".join(CI.canonical_bytes(item) for item in artifacts)):
        raise ValueError("A1 S1 persisted artifact set digest differs")
    CI.canonical_bytes(replay)
    return run, artifacts, replay


def run_campaign(manifest_path, output_root, *, repo=REPO):
    """Generate or exactly resume, then freshly close, one governed run."""
    _require_source_blind_environment()
    snapshot = _require_clean_snapshot(repo)
    output_root = _outside_repository(output_root, repo)
    manifest, manifest_raw = _exact_json_file(
        manifest_path,
        "A1 S1 family manifest",
        require_canonical=False)
    A1.validate_manifest(manifest)
    expected_manifest_path = _repo_file(repo, MANIFEST_RELATIVE)
    if (
            os.path.realpath(manifest_path) != expected_manifest_path or
            _git(repo, "show", "HEAD:" + MANIFEST_RELATIVE) != manifest_raw):
        raise ValueError("A1 S1 campaign manifest is not committed at HEAD")
    run = _run_document(repo, snapshot, manifest, manifest_raw)
    os.makedirs(output_root, exist_ok=True)
    _write_or_compare(os.path.join(output_root, RUN_FILE), run)

    artifacts = []
    for point in manifest["parameter_points"]:
        level = point["level"]
        relative = "members/level-%04d/artifact.json" % level
        path = os.path.join(output_root, *relative.split("/"))
        if os.path.isfile(path):
            artifact, _raw = _exact_json_file(
                path, "resumed A1 S1 member")
            A1.validate_artifact(artifact)
        else:
            artifact = A1.build_artifact(manifest, level)
        # Persist a closed member before starting the next one.  A stopped run
        # therefore resumes the exact remaining parameter points rather than
        # repeating an already closed construction.
        _persist_member(
            output_root, artifact, already_validated=True)
        artifacts.append(artifact)
    family_replay = A1.build_family_replay(
        manifest, artifacts, repo=repo)
    replay = materialize_evidence(
        output_root,
        run,
        artifacts,
        family_replay,
        artifacts_already_validated=True)
    return replay


def validate_campaign(manifest_path, output_root, *, repo=REPO):
    """Freshly replay a persisted run from its clean matching snapshot."""
    _require_source_blind_environment()
    snapshot = _require_clean_snapshot(repo)
    output_root = _outside_repository(output_root, repo)
    run, artifacts, persisted = load_evidence(
        output_root, fresh_validate_members=False)
    if run["code_snapshot"] != snapshot:
        raise ValueError("A1 S1 campaign replay uses a different snapshot")
    manifest, manifest_raw = _exact_json_file(
        manifest_path,
        "A1 S1 family manifest",
        require_canonical=False)
    A1.validate_manifest(manifest)
    expected_manifest_path = _repo_file(repo, MANIFEST_RELATIVE)
    if (
            os.path.realpath(manifest_path) != expected_manifest_path or
            _git(repo, "show", "HEAD:" + MANIFEST_RELATIVE) != manifest_raw):
        raise ValueError("A1 S1 campaign manifest is not committed at HEAD")
    expected_run = _run_document(repo, snapshot, manifest, manifest_raw)
    if run != expected_run:
        raise ValueError("A1 S1 campaign run binding is stale")
    family_replay = A1.build_family_replay(
        manifest, artifacts, repo=repo)
    if family_replay != persisted["family_replay"]:
        raise ValueError("A1 S1 family replay did not reproduce")
    return persisted


def promote_campaign(manifest_path, output_root, *, repo=REPO):
    """Publish an already closed clean-snapshot campaign into the repo.

    The scientific calculations and fresh replay finish before the first
    repository file is written.  The destination must not exist, so this
    writer cannot silently replace a prior release.
    """
    persisted = validate_campaign(
        manifest_path, output_root, repo=repo)
    release_root = os.path.join(
        repo, *RELEASE_ROOT_RELATIVE.split("/"))
    if os.path.exists(release_root):
        raise ValueError("refusing to replace an A1 S1 family release")
    os.makedirs(release_root)
    run = persisted["run"]
    artifacts = []
    for row in persisted["persisted_members"]:
        artifact, _raw = _exact_json_file(
            os.path.join(output_root, *row["artifact"].split("/")),
            "promoted A1 S1 member")
        artifacts.append(artifact)
    promoted = materialize_evidence(
        release_root,
        run,
        artifacts,
        persisted["family_replay"],
        artifacts_already_validated=True)
    _loaded_run, _loaded_artifacts, loaded = load_evidence(
        release_root, fresh_validate_members=False)
    if loaded != promoted or loaded != persisted:
        raise ValueError("promoted A1 S1 release bytes differ")
    return promoted


def validate_promoted_release(*, repo=REPO):
    """Freshly replay the committed release with the current exact code."""
    _require_source_blind_environment()
    root = os.path.join(repo, *RELEASE_ROOT_RELATIVE.split("/"))
    run, artifacts, persisted = load_evidence(
        root, fresh_validate_members=False)
    _validate_historical_implementation(repo, run)
    manifest, manifest_raw = _exact_json_file(
        os.path.join(repo, *MANIFEST_RELATIVE.split("/")),
        "committed A1 S1 family manifest",
        require_canonical=False)
    A1.validate_manifest(manifest)
    if (
            run["family_manifest"]["file"] != MANIFEST_RELATIVE or
            run["family_manifest"]["sha256"] != _sha256(manifest_raw)):
        raise ValueError("promoted A1 S1 release manifest binding is stale")
    replayed = A1.build_family_replay(
        manifest, artifacts, repo=repo)
    if replayed != persisted["family_replay"]:
        raise ValueError("promoted A1 S1 release did not freshly replay")
    return persisted


def main(arguments=None):
    parser = argparse.ArgumentParser(
        description="run or validate the finite A1 S1 family campaign")
    subparsers = parser.add_subparsers(dest="action", required=True)
    run = subparsers.add_parser("run")
    run.add_argument("output_root")
    validate = subparsers.add_parser("validate")
    validate.add_argument("output_root")
    promote = subparsers.add_parser("promote")
    promote.add_argument("output_root")
    subparsers.add_parser("release-validate")
    args = parser.parse_args(arguments)
    manifest = os.path.join(REPO, *MANIFEST_RELATIVE.split("/"))
    if args.action == "run":
        replay = run_campaign(manifest, args.output_root)
    elif args.action == "validate":
        replay = validate_campaign(manifest, args.output_root)
    elif args.action == "promote":
        replay = promote_campaign(manifest, args.output_root)
    else:
        replay = validate_promoted_release()
    print(json.dumps({
        "schema": replay["schema"],
        "code_snapshot": replay["run"]["code_snapshot"],
        "replayed_levels": replay["family_replay"][
            "independent_replay"]["replayed_levels"],
        "family_cover_grade": replay["family_replay"][
            "family_cover_grade"],
        "product_ingest_performed": False,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
