#!/usr/bin/env python3
"""Focused controls for the causal-family release package boundary."""

import os
import subprocess
import sys

import canonical_identity as CI
import solver_verifier_causal_family_release_package as PACKAGE
import solver_verifier_contract as CONTRACT


def reject(function, label, exceptions=(
        PACKAGE.CausalFamilyReleasePackageRejected,
        CI.IdentityCollisionError)):
    try:
        function()
    except exceptions:
        return
    raise AssertionError("accepted " + label)


def main():
    # The production entrypoint must import its reviewed sibling modules even
    # when isolated mode intentionally ignores the caller's PYTHONPATH.
    driver = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "run_solver_verifier_causal_family_release.py")
    bootstrap = subprocess.run(
        [sys.executable, "-I", driver, "--help"], check=False,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    assert bootstrap.returncode == 0, bootstrap.stderr

    # A JSON source artifact is an exact byte leaf.  Its formatting is source
    # evidence, not a second scientific-document encoding.
    source_raw = b'{\n  "source": true\n}\n'
    source_reference = CONTRACT.artifact_reference(
        "focused-opaque-json-source", "json-document-source@v1",
        source_raw)
    root_raw = CI.canonical_bytes({
        "schema": "focused-release-root@v1",
        "component": source_reference,
    })
    root_reference = CONTRACT.artifact_reference(
        "focused-release-root", "focused-release-root@v1", root_raw)
    index = PACKAGE._reference_inventory(
        {
            root_reference["artifact_id"]: root_raw,
            source_reference["artifact_id"]: source_raw,
        },
        (root_reference,), source_boundary_ids=set())
    assert [row["artifact_id"] for row in index] == [
        "focused-opaque-json-source", "focused-release-root"]

    # The identical noncanonical bytes cannot masquerade as a semantic JSON
    # result, and every derived object must be both referenced and present.
    semantic_reference = CONTRACT.artifact_reference(
        "focused-noncanonical-semantic", "focused-semantic-result@v1",
        source_raw)
    reject(
        lambda: PACKAGE._reference_inventory(
            {semantic_reference["artifact_id"]: source_raw},
            (semantic_reference,), source_boundary_ids=set()),
        "noncanonical semantic JSON")

    absent_raw = CI.canonical_bytes({"schema": "focused-child@v1"})
    absent_reference = CONTRACT.artifact_reference(
        "focused-absent-child", "focused-child@v1", absent_raw)
    dangling_raw = CI.canonical_bytes({
        "schema": "focused-dangling-root@v1",
        "child": absent_reference,
    })
    dangling_reference = CONTRACT.artifact_reference(
        "focused-dangling-root", "focused-dangling-root@v1", dangling_raw)
    reject(
        lambda: PACKAGE._reference_inventory(
            {dangling_reference["artifact_id"]: dangling_raw},
            (dangling_reference,), source_boundary_ids=set()),
        "dangling derived reference")

    reject(
        lambda: PACKAGE._reference_inventory(
            {
                root_reference["artifact_id"]: root_raw,
                source_reference["artifact_id"]: source_raw,
                "focused-unreferenced-object": b"unreferenced",
            },
            (root_reference,), source_boundary_ids=set()),
        "unreferenced derived object")

    print(
        "solver_verifier_causal_family_release_package_test: isolated driver "
        "bootstrap and reference-driven exact closure pass")


if __name__ == "__main__":
    main()
