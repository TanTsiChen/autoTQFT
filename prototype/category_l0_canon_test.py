"""Canonical L0 single-writer, replay, identity, and mutation controls."""

import copy
import json
import os
import shutil
import subprocess
import tempfile

from autotqft.evidence import exact_json as CI
import category_l0_canon as CANON
import category_l0_release as RELEASE


HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(
    HERE, "campaigns", "category_l0_multfree_ranks_1_7_release_v1.json")
FIXTURE = os.path.join(HERE, "jl", "category_l0_release_fixture.jl")


def _must_fail(action):
    try:
        action()
    except Exception:
        return
    raise AssertionError("invalid category L0 canonical state was accepted")


def _julia_runtime():
    executable = os.environ.get("JULIA_BIN", "").strip()
    executable = executable or shutil.which("julia") or ""
    project = os.environ.get(
        "JULIA_VERIFY_PROJECT", os.path.join(HERE, "jl")).strip()
    if not executable or not os.path.isdir(project):
        raise AssertionError("category L0 canon test requires Julia")
    return executable, project


def _run_fixture(arguments, *, environment=None):
    julia, project = _julia_runtime()
    completed = subprocess.run(
        [
            julia,
            "--project=" + project,
            "--startup-file=no",
            FIXTURE,
            *arguments,
        ],
        cwd=os.path.dirname(HERE),
        env=environment,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False)
    if completed.returncode != 0:
        raise AssertionError(
            completed.stderr.decode("utf-8", errors="replace"))


def _test_replayer(campaign_directory, persisted_bytes):
    with tempfile.TemporaryDirectory(
            prefix="autotqft-category-l0-canon-replay-") as temporary:
        output = os.path.join(temporary, "replay.json")
        _run_fixture(["replay", campaign_directory, output])
        with open(output, "rb") as handle:
            if handle.read() != persisted_bytes:
                raise ValueError("category L0 canon fixture replay differs")


def _test_manifest(largest_rank):
    manifest = copy.deepcopy(RELEASE.load_manifest(MANIFEST))
    manifest["id"] = "category-l0-canon-test-ranks-1-through-%d" % largest_rank
    manifest["coordinate_system"]["categorical_rank_points"] = list(
        range(1, largest_rank + 1))
    return RELEASE.validate_manifest(manifest)


def _write_repository_canon(root, release_raw, manifest, documents):
    rings = os.path.join(root, "rings")
    os.makedirs(rings, exist_ok=True)
    with open(
            os.path.join(rings, os.path.basename(CANON.RELEASE_RELATIVE)),
            "wb") as handle:
        handle.write(release_raw)
    with open(
            os.path.join(rings, os.path.basename(CANON.MANIFEST_RELATIVE)),
            "wb") as handle:
        handle.write(CI.canonical_bytes(manifest))
    for rank, document in documents.items():
        with open(
                os.path.join(rings, "rings_rank%d.json" % rank),
                "wb") as handle:
            handle.write(CI.canonical_bytes(document))


def main():
    CANON._require_source_blind_environment({})
    poisoned = {
        name: "must-not-affect-category-l0-canon"
        for name in RELEASE.FORBIDDEN_BLIND_INPUT_ENVIRONMENT
    }
    _must_fail(lambda: CANON._require_source_blind_environment(poisoned))
    CANON._validate_worktree_status(b"", allow_writer_targets=False)
    recoverable = (
        b" M rings/rings_rank1.json\0"
        b"?? rings/category_l0_canon_v1.json\0")
    CANON._validate_worktree_status(
        recoverable, allow_writer_targets=True)
    _must_fail(lambda: CANON._validate_worktree_status(
        recoverable, allow_writer_targets=False))
    _must_fail(lambda: CANON._validate_worktree_status(
        b" M prototype/category_l0_canon.py\0",
        allow_writer_targets=True))
    _must_fail(lambda: CANON._validate_worktree_status(
        b"R  rings/rings_rank1.json\0rings/old.json\0",
        allow_writer_targets=True))

    with tempfile.TemporaryDirectory(
            prefix="autotqft-category-l0-staging-parent-") as temporary:
        nested = os.path.join(temporary, "not-yet-present", "staging")
        CANON._create_staging_directory(nested)
        assert os.path.isdir(nested)
        _must_fail(lambda: CANON._create_staging_directory(nested))

    with tempfile.TemporaryDirectory(
            prefix="autotqft-category-l0-canon-") as evidence:
        _run_fixture(["build", evidence, "4"])
        release = RELEASE._assemble_release(
            _test_manifest(4),
            evidence,
            fresh_replayer=_test_replayer,
            producer_runtime={"julia_version": "test-only-julia"})
        release, states = RELEASE.validate_release_evidence(
            release, evidence)
        release_raw = CI.canonical_bytes(release)
        manifest, documents = CANON._derive_canon(
            release, release_raw, states)

        assert manifest["schema"] == CANON.CANON_SCHEMA
        assert sorted(documents) == [1, 2, 3, 4]
        assert [documents[rank]["count"] for rank in sorted(documents)] == [
            1, 2, 4, 10]
        assert manifest["total_accepted_based_ring_count"] == 17
        assert all(
            document["schema"] == CANON.RANK_SCHEMA and
            document["replay"] == states[rank - 1]["replay_document"] and
            document["checks"]["historical_ring_list_not_used_as_input"]
            for rank, document in sorted(documents.items()))
        CANON.validate_canon_documents(
            release, release_raw, manifest, documents)

        changed = copy.deepcopy(documents)
        changed[3]["release_binding"]["sha256"] = "1" * 64
        _must_fail(lambda: CANON.validate_canon_documents(
            release, release_raw, manifest, changed))

        changed = copy.deepcopy(documents)
        changed[2]["release_binding"]["member_sha256"] = "2" * 64
        _must_fail(lambda: CANON.validate_canon_documents(
            release, release_raw, manifest, changed))

        changed = copy.deepcopy(documents)
        changed[4]["replay"]["rings"][0]["N"][0][3] = 2
        _must_fail(lambda: CANON.validate_canon_documents(
            release, release_raw, manifest, changed))

        changed = copy.deepcopy(documents)
        changed[1]["checks"]["accepted_ring_list_exact"] = False
        _must_fail(lambda: CANON.validate_canon_documents(
            release, release_raw, manifest, changed))

        missing = copy.deepcopy(documents)
        missing.pop(3)
        _must_fail(lambda: CANON.validate_canon_documents(
            release, release_raw, manifest, missing))

        changed_manifest = copy.deepcopy(manifest)
        changed_manifest["rank_files"][2]["sha256"] = "3" * 64
        _must_fail(lambda: CANON.validate_canon_documents(
            release, release_raw, changed_manifest, documents))

        changed_manifest = copy.deepcopy(manifest)
        changed_manifest["total_accepted_based_ring_count"] = 16
        _must_fail(lambda: CANON.validate_canon_documents(
            release, release_raw, changed_manifest, documents))

        _must_fail(lambda: CANON.validate_canon_documents(
            release, release_raw + b"\n", manifest, documents))

        changed_release = copy.deepcopy(release)
        changed_release["window_ring_set_sha256"] = "4" * 64
        _must_fail(lambda: CANON.validate_canon_documents(
            changed_release, CI.canonical_bytes(changed_release),
            manifest, documents))

        with tempfile.TemporaryDirectory(
                prefix="autotqft-category-l0-repository-") as repository:
            _write_repository_canon(
                repository, release_raw, manifest, documents)
            loaded_manifest, loaded_documents = CANON.load_canon(repository)
            assert loaded_manifest == manifest
            assert loaded_documents == documents

            changed_manifest = copy.deepcopy(manifest)
            changed_manifest["rank_files"][0]["sha256"] = "5" * 64
            _write_repository_canon(
                repository, release_raw, changed_manifest, documents)
            _must_fail(lambda: CANON.load_canon(repository))

            _write_repository_canon(
                repository, release_raw, manifest, documents)
            missing_path = os.path.join(repository, "rings", "rings_rank3.json")
            os.unlink(missing_path)
            _must_fail(lambda: CANON.load_canon(repository))

            _write_repository_canon(
                repository, release_raw, manifest, documents)
            extra_path = os.path.join(repository, "rings", "rings_rank99.json")
            with open(extra_path, "wb") as handle:
                handle.write(CI.canonical_bytes(documents[4]))
            _must_fail(lambda: CANON.load_canon(repository))
            os.unlink(extra_path)

            changed_release = copy.deepcopy(release)
            changed_release["producer_runtime"]["julia_version"] = (
                "mutated-test-runtime")
            _write_repository_canon(
                repository, CI.canonical_bytes(changed_release),
                manifest, documents)
            _must_fail(lambda: CANON.load_canon(repository))

    print(
        "category_l0_canon_test: release-only derivation, complete rank-set "
        "binding, file-universe and release-digest enforcement, embedded "
        "exact replay, independent based-ring identities, source firewall, "
        "and mutations pass")


if __name__ == "__main__":
    main()
