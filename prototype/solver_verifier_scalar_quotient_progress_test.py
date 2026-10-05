"""Full F and joint F/R quotient progress controls over one native owner."""

import ast
import os
from pathlib import Path
import subprocess

from autotqft.evidence import exact_json as CI
from autotqft.identity import scalar_quotient as QUOTIENT

PREFIX = b"AUTOTQFT_PROGRESS "
HERE = os.path.dirname(os.path.abspath(__file__))


def check(mode, context, prefix, reconstruction):
    with open(QUOTIENT.__file__, encoding="utf-8") as handle:
        tree = ast.parse(handle.read())
    kernel = next(node for node in tree.body
                  if isinstance(node, ast.FunctionDef) and node.name == "_run_kernel")
    calls = [
        node for node in ast.walk(kernel)
        if isinstance(node, ast.Call) and
        isinstance(node.func, ast.Attribute) and
        isinstance(node.func.value, ast.Name) and
        node.func.value.id == "subprocess" and node.func.attr == "run"]
    assert len(calls) == 1
    stderr = [kw.value for kw in calls[0].keywords if kw.arg == "stderr"]
    assert len(stderr) == 1
    assert isinstance(stderr[0], ast.Constant) and stderr[0].value is None

    component_files = set(QUOTIENT.component_files(mode))
    snapshot_files = set(QUOTIENT._JULIA_SNAPSHOT_FILES)
    for path in (
            "prototype/jl/scientific_exact_verifier_progress.jl",
            "prototype/jl/src/CanonicalIdentity.jl",
            "prototype/jl/scientific_scalar_quotient_driver.jl"):
        assert path in component_files
        assert path in snapshot_files
    _doc, _raw, _ref, _closure, snapshot = QUOTIENT.snapshot_implementation(mode)
    assert set(snapshot) == component_files

    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        print(mode + " quotient progress: UNRUN")
        return
    # Exercise the same isolated mathematical source set as production. A
    # checkout-local run can silently supply a missing transitive include.
    files = {path.removeprefix("prototype/"): snapshot[path]
             for path in QUOTIENT._JULIA_SNAPSHOT_FILES}
    files["jl/scalar_quotient_test.jl"] = Path(HERE, "jl", "scalar_quotient_test.jl").read_bytes()
    with QUOTIENT.PROCESS.staged_julia_inputs(files, prefix="scalar-quotient-progress-") as root:
        completed = subprocess.run(
            QUOTIENT.PROCESS.configured_julia_command(os.environ,
                Path(root, "jl", "scalar_quotient_test.jl"), mode, repo=QUOTIENT._REPO),
            cwd=QUOTIENT._REPO, check=False,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert completed.returncode == 0, (
        completed.stdout + b"\n" + completed.stderr).decode("utf-8", "replace")
    assert "scalar_" + mode + "_quotient_test: PASS\n" in completed.stdout.decode("utf-8")
    events = [
        CI.loads_exact_json(line[len(PREFIX):].decode("utf-8"))
        for line in completed.stderr.splitlines() if line.startswith(PREFIX)]
    assert events
    assert {event["lane"] for event in events} == {"scalar_" + mode + "_quotient"}
    assert {event["context"] for event in events} == {context}
    assert all(event["unit_kind"] == (
        "EXACT_VALUE" if event["phase"] == "EXACT_SPEC_VALUE_RECONSTRUCTION"
        else "QUOTIENT_WORK_ITEM") for event in events)
    phases = {event["phase"] for event in events}
    assert set(reconstruction).union({
        prefix + "_GAUGE_MATRIX", prefix + "_GAUGE_SIGNATURE",
        prefix + "_GAUGE_KERNEL", prefix + "_GAUGE_INVARIANT",
        "RING_AUTOMORPHISM_SEARCH", prefix + "_ORBIT_MEMBERSHIP",
    }).issubset(phases)
    automorphisms = [
        event for event in events if event["phase"] == "RING_AUTOMORPHISM_SEARCH"]
    assert automorphisms[0]["state"] == "STARTED"
    assert automorphisms[-1]["state"] == "RETURNED"
    assert all(event["unit_count"] is None for event in automorphisms)
    for phase in reconstruction:
        rows = [event for event in events if event["phase"] == phase]
        assert rows[0]["state"] == "STARTED"
        assert rows[-1]["state"] == "RETURNED"
        assert {event["unit_count"] for event in rows} == {1}
    for event in events:
        for field in (
                "scientific_authority", "execution_authority",
                "resume_authority", "standalone_authority"):
            assert event[field] is False
    print("%s quotient progress: PASS events=%d" % (mode, len(events)))


def main():
    check("fusion", "GLOBAL_FUSION_QUOTIENT", "FUSION",
          ("COORDINATE_DOMAIN_RECONSTRUCTION", "PROPOSAL_RECONSTRUCTION"))
    check("braiding", "GLOBAL_JOINT_FR_QUOTIENT", "JOINT",
          ("PAIR_RECONSTRUCTION",))


if __name__ == "__main__":
    main()
