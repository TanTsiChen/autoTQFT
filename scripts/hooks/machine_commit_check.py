"""Verify the staged tree for an agent-system machine-attested harvest commit.

The environment token is the SHA-256 of one staged harvest-commit agent-run
manifest. That manifest content-binds every other staged blob. It also
transitively binds a prior ACCEPTED whole-set harvest-validation artifact whose
file map covers the guarded writer output. This is deliberately distinct from
AUTOTQFT_DATA_COMMIT=1, which is a human acknowledgement.
"""
import hashlib
import json
import os
import posixpath
import re
import subprocess
import sys


_HEX = re.compile(r"^[0-9a-f]{64}$")
_GIT_OID = re.compile(r"^[0-9a-f]{40,64}$")
_GUARDED = (
    "kb/", "rings/", "symmetry/", "prototype/fixtures/",
    "tasks/ledger.jsonl")


def _git(root, *args, check=True):
    result = subprocess.run(
        ["git", "-C", root] + list(args),
        capture_output=True,
        check=False)
    if check and result.returncode != 0:
        raise ValueError(
            "git %s failed" % " ".join(args[:2]))
    return result


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _canonical(path):
    if not isinstance(path, str) or not path or "\\" in path:
        raise ValueError("attested paths must be non-empty POSIX strings")
    if path.startswith("/") or posixpath.normpath(path) != path:
        raise ValueError("attested path is not canonical repository-relative: %s" %
                         path)
    if path in (".", "..") or path.startswith("../"):
        raise ValueError("attested path escapes the repository: %s" % path)
    return path


def _staged_paths(root):
    changed = _git(
        root, "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"
    ).stdout
    deleted = _git(
        root, "diff", "--cached", "--name-only", "--diff-filter=D", "-z"
    ).stdout
    if deleted:
        raise ValueError("machine-attested harvest commits cannot delete files")
    return {
        p.decode("utf-8")
        for p in changed.split(b"\0")
        if p
    }


def _blob(root, path, staged):
    _canonical(path)
    spec = ":" + path if path in staged else "HEAD:" + path
    result = _git(root, "show", spec, check=False)
    if result.returncode != 0:
        raise ValueError("attested path is absent from the commit view: %s" % path)
    return result.stdout


def _json_blob(root, path, staged):
    try:
        return json.loads(_blob(root, path, staged))
    except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("%s is not valid JSON: %s" % (path, exc))


def _validate_source_acceptance(root, staged, commit_manifest, commit_doc):
    source_manifest_path = _canonical(
        commit_doc.get("source_validation_manifest"))
    source_artifact_path = _canonical(
        commit_doc.get("source_validation_artifact"))
    source_manifest_bytes = _blob(root, source_manifest_path, staged)
    source_artifact_bytes = _blob(root, source_artifact_path, staged)
    if _sha(source_manifest_bytes) != commit_doc.get(
            "source_validation_manifest_sha256"):
        raise ValueError("source validation manifest digest mismatch")
    if _sha(source_artifact_bytes) != commit_doc.get(
            "source_validation_artifact_sha256"):
        raise ValueError("source validation artifact digest mismatch")

    source_manifest = json.loads(source_manifest_bytes)
    source_doc = json.loads(source_artifact_bytes)
    if not (
        source_manifest.get("schema") == "agent-run@v1" and
        source_manifest.get("kind") == "harvest-validate" and
        source_manifest.get("verdict") == "ACCEPTED" and
        source_manifest.get("backend") == "verb" and
        source_manifest.get("artifact") == source_artifact_path and
        source_manifest.get("artifact_sha256") ==
            _sha(source_artifact_bytes)
    ):
        raise ValueError("source validation manifest is not an ACCEPTED "
                         "harvest-validate run")
    if not (
        source_doc.get("kind") == "harvest-validate" and
        source_doc.get("validation_scope") == "whole_set_closure" and
        source_doc.get("coverage_accounting_green") is True and
        source_doc.get("coverage_audited_scope_complete") is True and
        source_doc.get("whole_set_closure_eligible") is True and
        source_doc.get("operational_residual_count") == 0 and
        source_doc.get("events", {}).get("contiguous") is True and
        isinstance(source_doc.get("campaign_snapshot"), str) and
        _GIT_OID.fullmatch(source_doc["campaign_snapshot"])
    ):
        raise ValueError("source validation artifact does not establish the "
                         "declared whole-set closure")

    source_files = source_doc.get("commit_files_sha256")
    if not isinstance(source_files, dict) or not source_files:
        raise ValueError("source validation artifact has no bound writer output")
    attested = commit_manifest.get("commit_files_sha256", {})
    staged_source = 0
    for path, digest in source_files.items():
        _canonical(path)
        if not isinstance(digest, str) or not _HEX.fullmatch(digest):
            raise ValueError("invalid source file digest for %s" % path)
        if path in attested:
            if attested[path] != digest:
                raise ValueError("harvest commit does not preserve source binding "
                                 "for %s" % path)
            staged_source += 1
        elif _sha(_blob(root, path, staged)) != digest:
            raise ValueError("source-bound file differs from both HEAD and the "
                             "attested staged blob: %s" % path)
    if staged_source == 0:
        raise ValueError("harvest commit stages no source-bound writer delta")
    if not any(
        path == "tasks/ledger.jsonl" or
        any(path.startswith(prefix) for prefix in _GUARDED[:-1])
        for path in source_files
    ):
        raise ValueError("source validation binds no guarded writer output")


def validate(root, token):
    if not isinstance(token, str) or not _HEX.fullmatch(token):
        raise ValueError("AUTOTQFT_MACHINE_COMMIT must be one SHA-256 digest")
    staged = _staged_paths(root)
    if not staged:
        raise ValueError("machine-attested commit has an empty index")

    candidates = []
    for path in staged:
        if not (
            path.startswith("proposals/ops/") and
            path.endswith(".run.json")
        ):
            continue
        data = _blob(root, path, staged)
        if _sha(data) == token:
            candidates.append((path, data))
    if len(candidates) != 1:
        raise ValueError("machine token must identify exactly one staged "
                         "proposals/ops run manifest")
    manifest_path, manifest_bytes = candidates[0]
    manifest = json.loads(manifest_bytes)
    if not (
        manifest.get("schema") == "agent-run@v1" and
        manifest.get("kind") == "harvest-commit" and
        manifest.get("verdict") == "ACCEPTED" and
        manifest.get("backend") == "verb"
    ):
        raise ValueError("machine token does not identify an ACCEPTED "
                         "harvest-commit run")

    files = manifest.get("commit_files_sha256")
    if not isinstance(files, dict) or not files:
        raise ValueError("harvest-commit manifest has no file binding")
    for path, digest in files.items():
        _canonical(path)
        if not isinstance(digest, str) or not _HEX.fullmatch(digest):
            raise ValueError("invalid staged digest for %s" % path)
    expected = set(files) | {manifest_path}
    if staged != expected:
        extra = sorted(staged - expected)
        missing = sorted(expected - staged)
        raise ValueError(
            "staged set differs from attestation "
            "(extra=%s missing=%s)" % (extra, missing))
    for path, digest in files.items():
        if _sha(_blob(root, path, staged)) != digest:
            raise ValueError("staged blob digest mismatch for %s" % path)

    artifact_path = _canonical(manifest.get("artifact"))
    artifact_bytes = _blob(root, artifact_path, staged)
    if (
        files.get(artifact_path) != _sha(artifact_bytes) or
        manifest.get("artifact_sha256") != _sha(artifact_bytes)
    ):
        raise ValueError("harvest-commit artifact binding mismatch")
    commit_doc = json.loads(artifact_bytes)
    if commit_doc.get("kind") != "harvest-commit":
        raise ValueError("harvest-commit artifact kind mismatch")
    _validate_source_acceptance(root, staged, manifest, commit_doc)
    return {
        "manifest": manifest_path,
        "staged_files": len(staged),
    }


def main(argv):
    root_result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True, text=True)
    if root_result.returncode != 0:
        print("COMMIT BLOCKED: not inside a git worktree", file=sys.stderr)
        return 2
    token = os.environ.get("AUTOTQFT_MACHINE_COMMIT", "")
    try:
        result = validate(root_result.stdout.strip(), token)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print("COMMIT BLOCKED: machine attestation invalid: %s" % exc,
              file=sys.stderr)
        return 2
    print("machine_attestation=PASS files=%d manifest=%s" %
          (result["staged_files"], result["manifest"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
