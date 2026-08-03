#!/usr/bin/env python3
"""Install source-pinned optional SAT evidence tools outside Git content.

The resulting receipt is machine-local provenance only.  Proof validity comes
from exact independent replay, never from this installer, a source tag, a
binary digest, a solver return code, or the reference checker by itself.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile


REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST_PATH = os.path.join(
    REPO, "prototype", "toolchains", "sat_evidence_toolchain_v1.json")
DEFAULT_TARGET = os.path.join(
    REPO, ".autotqft", "tools", "sat-evidence-v1")
RECEIPT_NAME = "install-receipt.json"


def _canonical_bytes(value):
    return (json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ) + "\n").encode("utf-8")


def _sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def _load_manifest():
    with open(MANIFEST_PATH, encoding="utf-8") as handle:
        manifest = json.load(handle)
    if (
            not isinstance(manifest, dict) or
            manifest.get("schema") != "sat-evidence-toolchain-manifest@v1" or
            manifest.get("authority") !=
                "machine-install-provenance-only-no-scientific-authority" or
            not isinstance(manifest.get("tools"), list) or
            len(manifest["tools"]) != 2):
        raise ValueError("SAT evidence toolchain manifest is invalid")
    return manifest


def _run(command, cwd):
    completed = subprocess.run(
        command,
        cwd=cwd,
        text=True,
        stdout=None,
        stderr=None,
        check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError(
            "command failed with status %d: %s"
            % (completed.returncode, " ".join(command)))


def _verify_source(source, expected_commit):
    completed = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=source,
        text=True,
        capture_output=True,
        check=False,
    )
    if (
            completed.returncode != 0 or
            completed.stdout.strip() != expected_commit):
        raise RuntimeError("checked-out third-party source commit is incorrect")


def _build_tool(tool, source, jobs):
    _run([
        "git", "clone", "--depth", "1", "--branch", tool["release_tag"],
        tool["repository"], source,
    ], cwd=os.path.dirname(source))
    _verify_source(source, tool["source_commit"])
    _run(["./configure"], cwd=source)
    _run(["make", "-j%d" % jobs], cwd=source)
    executable = os.path.join(source, tool["executable_relative_path"])
    if not os.path.isfile(executable) or not os.access(executable, os.X_OK):
        raise RuntimeError("built tool executable is missing")
    return executable


def _receipt_for_install(manifest, staging, records):
    return {
        "schema": "sat-evidence-toolchain-install-receipt@v1",
        "authority": "machine-install-provenance-only-no-scientific-authority",
        "toolchain_id": manifest["toolchain_id"],
        "manifest_semantic_sha256": hashlib.sha256(
            _canonical_bytes(manifest)).hexdigest(),
        "tools": records,
        "claim_boundaries": manifest["claim_boundaries"],
    }


def _validate_existing(target, manifest):
    receipt_path = os.path.join(target, RECEIPT_NAME)
    try:
        with open(receipt_path, encoding="utf-8") as handle:
            receipt = json.load(handle)
    except (OSError, ValueError):
        return None
    if (
            receipt.get("schema") !=
                "sat-evidence-toolchain-install-receipt@v1" or
            receipt.get("toolchain_id") != manifest["toolchain_id"] or
            receipt.get("manifest_semantic_sha256") != hashlib.sha256(
                _canonical_bytes(manifest)).hexdigest() or
            not isinstance(receipt.get("tools"), list)):
        return None
    expected = {tool["id"]: tool for tool in manifest["tools"]}
    if {record.get("id") for record in receipt["tools"]} != set(expected):
        return None
    for record in receipt["tools"]:
        tool = expected[record["id"]]
        if record.get("source_commit") != tool["source_commit"]:
            return None
        executable = os.path.join(target, record.get("executable", ""))
        if (
                not os.path.isfile(executable) or
                not os.access(executable, os.X_OK) or
                _sha256_file(executable) != record.get("executable_sha256")):
            return None
    return receipt


def _print_exports(target, receipt):
    by_id = {record["id"]: record for record in receipt["tools"]}
    cadical = os.path.join(
        target, by_id["cadical-lrat-producer"]["executable"])
    checker = os.path.join(
        target, by_id["lrat-trim-reference-checker"]["executable"])
    print("SAT evidence tools are installed and receipt-verified.")
    print('export AUTOTQFT_CADICAL_LRAT_PRODUCER_BIN="%s"' % cadical)
    print('export AUTOTQFT_LRAT_REFERENCE_CHECKER_BIN="%s"' % checker)


def install(target, jobs):
    manifest = _load_manifest()
    target = os.path.abspath(target)
    if os.path.exists(target):
        receipt = _validate_existing(target, manifest)
        if receipt is None:
            raise RuntimeError(
                "target already exists but does not match the pinned receipt; "
                "move it aside or choose a different --target")
        _print_exports(target, receipt)
        return

    parent = os.path.dirname(target)
    os.makedirs(parent, exist_ok=True)
    staging = tempfile.mkdtemp(prefix=".sat-evidence-v1.", dir=parent)
    try:
        records = []
        for tool in manifest["tools"]:
            relative_source = os.path.join("sources", tool["id"])
            source = os.path.join(staging, relative_source)
            os.makedirs(os.path.dirname(source), exist_ok=True)
            executable = _build_tool(tool, source, jobs)
            relative_executable = os.path.relpath(executable, staging)
            records.append({
                "id": tool["id"],
                "role": tool["role"],
                "source_commit": tool["source_commit"],
                "release_tag": tool["release_tag"],
                "executable": relative_executable,
                "executable_sha256": _sha256_file(executable),
            })
        receipt = _receipt_for_install(manifest, staging, records)
        with open(os.path.join(staging, RECEIPT_NAME), "wb") as handle:
            handle.write(_canonical_bytes(receipt))
        os.replace(staging, target)
        staging = None
    finally:
        if staging is not None:
            shutil.rmtree(staging)
    verified = _validate_existing(target, manifest)
    if verified is None:
        raise RuntimeError("installed SAT evidence receipt did not replay")
    _print_exports(target, verified)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="install optional source-pinned LRAT evidence tools")
    parser.add_argument(
        "--target", default=DEFAULT_TARGET,
        help="machine-local install directory (default: ignored .autotqft path)")
    parser.add_argument(
        "--jobs", type=int, default=1,
        help="native build jobs only; this is not a scientific search limit")
    args = parser.parse_args(argv)
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    install(args.target, args.jobs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
