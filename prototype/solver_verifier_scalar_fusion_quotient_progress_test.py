"""Focused real gate for scalar fusion-quotient operational progress."""

import ast
import os
import subprocess

import canonical_identity as CI
import solver_verifier_scalar_fusion_quotient as QUOTIENT


PREFIX = b"AUTOTQFT_PROGRESS "
HERE = os.path.dirname(os.path.abspath(__file__))
JULIA_TEST = os.path.join(
    HERE, "jl", "scalar_fusion_quotient_progress_test.jl")


def _stderr_is_inherited():
    source = open(QUOTIENT.__file__, encoding="utf-8").read()
    tree = ast.parse(source)
    functions = {
        node.name: node for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
    kernel = functions["_run_kernel"]
    calls = [
        node for node in ast.walk(kernel)
        if isinstance(node, ast.Call) and
        isinstance(node.func, ast.Attribute) and
        isinstance(node.func.value, ast.Name) and
        node.func.value.id == "subprocess" and node.func.attr == "run"]
    assert len(calls) == 1
    stderr = [
        keyword.value for keyword in calls[0].keywords
        if keyword.arg == "stderr"]
    assert len(stderr) == 1
    assert isinstance(stderr[0], ast.Constant) and stderr[0].value is None


def main():
    _stderr_is_inherited()
    component_files = set(QUOTIENT._COMPONENT_FILES)
    snapshot_files = set(QUOTIENT._JULIA_SNAPSHOT_FILES)
    for path in (
            "prototype/jl/scientific_exact_verifier_progress.jl",
            "prototype/jl/src/CanonicalIdentity.jl"):
        assert path in component_files
        assert path in snapshot_files
    _document, _raw, _reference, _closure, implementation_snapshot = (
        QUOTIENT._implementation_snapshot())
    assert set(implementation_snapshot) == component_files

    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        print("solver_verifier_scalar_fusion_quotient_progress_test: UNRUN")
        return
    completed = subprocess.run(
        [julia, "--startup-file=no", "--history-file=no",
         "--project=" + project, JULIA_TEST],
        cwd=QUOTIENT._REPO, check=False,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert completed.returncode == 0, (
        completed.stdout + b"\n" + completed.stderr).decode(
            "utf-8", "replace")
    assert completed.stdout.decode("utf-8").endswith(
        "scalar_fusion_quotient_progress_test: PASS\n")
    events = [
        CI.loads_exact_json(line[len(PREFIX):].decode("utf-8"))
        for line in completed.stderr.splitlines()
        if line.startswith(PREFIX)]
    assert events
    assert {event["lane"] for event in events} == {
        "scalar_fusion_quotient"}
    assert {event["context"] for event in events} == {
        "GLOBAL_FUSION_QUOTIENT"}
    assert {event["unit_kind"] for event in events} == {
        "QUOTIENT_WORK_ITEM"}
    phases = {event["phase"] for event in events}
    assert {
        "COORDINATE_DOMAIN_RECONSTRUCTION", "PROPOSAL_RECONSTRUCTION",
        "FUSION_GAUGE_MATRIX", "FUSION_GAUGE_SIGNATURE",
        "FUSION_GAUGE_KERNEL", "FUSION_GAUGE_INVARIANT",
        "RING_AUTOMORPHISM_SEARCH", "FUSION_ORBIT_MEMBERSHIP",
    }.issubset(phases)
    automorphisms = [
        event for event in events
        if event["phase"] == "RING_AUTOMORPHISM_SEARCH"]
    assert automorphisms[0]["state"] == "STARTED"
    assert automorphisms[-1]["state"] == "RETURNED"
    assert all(event["unit_count"] is None for event in automorphisms)
    for phase in (
            "COORDINATE_DOMAIN_RECONSTRUCTION",
            "PROPOSAL_RECONSTRUCTION"):
        rows = [event for event in events if event["phase"] == phase]
        assert rows[0]["state"] == "STARTED"
        assert rows[-1]["state"] == "RETURNED"
        assert {event["unit_count"] for event in rows} == {1}
    for event in events:
        for field in (
                "scientific_authority", "execution_authority",
                "resume_authority", "standalone_authority"):
            assert event[field] is False
    print(
        "solver_verifier_scalar_fusion_quotient_progress_test: PASS "
        "events=%d" % len(events))


if __name__ == "__main__":
    main()
