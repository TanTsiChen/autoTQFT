"""Focused transport and exact parent replay progress for scalar refinements."""

import hashlib
import os
import subprocess
import tempfile
from types import SimpleNamespace

import atlas_balanced_scalar_subject as BALANCED
import atlas_pivotal_scalar_subject as PIVOTAL
import canonical_identity as CI


PREFIX = b"AUTOTQFT_PROGRESS "
FIXTURE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "fixtures",
    "scalar_refinement_z3_parent.spec.json")
ONE = {"rat": [1, 1]}
ZETA = {
    "coeffs": [1, 1, 1],
    "root_index": 1,
    "root_order": "real_imag_lex_exact@v1",
}
CASES = {
    "pivotal": {
        "module": PIVOTAL,
        "child": {
            "schema": "atlas-pivotal-scalar-subject-input@v1-candidate",
            "coordinates": {"1": ONE, "a": ONE, "b": ONE},
        },
        "stdout_sha256":
            "aa22d987c2ca3eb1be8d77641ceffdebcae56de89ac91251ae8e812817e16e69",
        "context": "ATLAS_PIVOTAL_SCALAR_SUBJECT_PARENT_REPLAY",
        "unit_id": "fusion-parent-replay",
        "phases": {"SCALAR_PENTAGON"},
    },
    "balanced": {
        "module": BALANCED,
        "child": {
            "schema": "atlas-balanced-scalar-subject-input@v1-candidate",
            "coordinates": {"1": ONE, "a": ZETA, "b": ONE},
        },
        "stdout_sha256":
            "de279e2ea277f0b7d1effceca870be493d09711a5556eb6e344f11aec3a1a1e9",
        "context": "ATLAS_BALANCED_SCALAR_SUBJECT_PARENT_REPLAY",
        "unit_id": "braided-parent-replay",
        "phases": {"SCALAR_PENTAGON", "SCALAR_HEXAGON"},
    },
}


def _fixture(name=None):
    with open(FIXTURE, encoding="utf-8") as handle:
        document = CI.loads_exact_json(handle.read())
    if name == "pivotal":
        document["R"] = {}
    return document


def _assert_python_transport(name, case):
    module = case["module"]
    document = _fixture(name)
    child = case["child"]
    receipt = {"schema": "focused-%s-kernel" % name}
    original_transport = module._transport
    original_run = module.subprocess.run
    original_pullback = getattr(module, "_pullback_kernel_labels", None)
    old_julia = os.environ.get("JULIA_BIN")
    old_project = os.environ.get("JULIA_VERIFY_PROJECT")
    calls = []

    def fake_run(argv, **kwargs):
        calls.append((tuple(argv), dict(kwargs)))
        with open(argv[-2], "rb") as handle:
            assert handle.read() == CI.canonical_bytes(document)
        with open(argv[-1], "rb") as handle:
            assert handle.read() == CI.canonical_bytes(child)
        return SimpleNamespace(
            returncode=0,
            stdout=CI.canonical_bytes(receipt).decode("utf-8"),
            stderr=None,
        )

    try:
        os.environ["JULIA_BIN"] = "/focused/fake/julia"
        os.environ["JULIA_VERIFY_PROJECT"] = "/focused/fake/project"
        if name == "pivotal":
            module._transport = lambda _logical: (document, child)
        else:
            module._transport = lambda _logical: (
                document, child, ["1", "a", "b"], ["1", "a", "b"])
            module._pullback_kernel_labels = (
                lambda kernel, _source, _tokens: kernel)
        module.subprocess.run = fake_run
        assert module._run_kernel(object()) == receipt
        assert len(calls) == 1
        argv, kwargs = calls[0]
        assert argv[-3] == module.JULIA_DRIVER
        assert kwargs["stdout"] is subprocess.PIPE
        assert kwargs["stderr"] is None
        assert kwargs["text"] is True
        assert kwargs["check"] is False
        assert "capture_output" not in kwargs

        module.subprocess.run = lambda _argv, **_kwargs: SimpleNamespace(
            returncode=9, stdout="", stderr=None)
        try:
            module._run_kernel(object())
        except RuntimeError as failure:
            assert str(failure).endswith("return code 9")
        else:
            raise AssertionError("nonzero refinement subject kernel accepted")
    finally:
        module._transport = original_transport
        module.subprocess.run = original_run
        if original_pullback is not None:
            module._pullback_kernel_labels = original_pullback
        if old_julia is None:
            os.environ.pop("JULIA_BIN", None)
        else:
            os.environ["JULIA_BIN"] = old_julia
        if old_project is None:
            os.environ.pop("JULIA_VERIFY_PROJECT", None)
        else:
            os.environ["JULIA_VERIFY_PROJECT"] = old_project


def _progress_events(stderr):
    return [
        CI.loads_exact_json(line[len(PREFIX):].decode("utf-8"))
        for line in stderr.splitlines()
        if line.startswith(PREFIX)
    ]


def _assert_real_driver(name, case):
    module = case["module"]
    with tempfile.TemporaryDirectory() as temporary:
        spec_path = os.path.join(temporary, "parent.spec.json")
        child_path = os.path.join(temporary, "child.json")
        with open(spec_path, "wb") as handle:
            handle.write(CI.canonical_bytes(_fixture(name)))
        with open(child_path, "wb") as handle:
            handle.write(CI.canonical_bytes(case["child"]))
        completed = subprocess.run(
            [
                os.environ["JULIA_BIN"],
                "--startup-file=no",
                "--history-file=no",
                "--project=" + os.environ["JULIA_VERIFY_PROJECT"],
                module.JULIA_DRIVER,
                spec_path,
                child_path,
            ],
            cwd=module._REPO,
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    assert completed.returncode == 0, completed.stderr.decode(
        "utf-8", "replace")
    digest = hashlib.sha256(completed.stdout).hexdigest()
    assert digest == case["stdout_sha256"], "%s:%s" % (name, digest)
    assert PREFIX not in completed.stdout
    result = CI.loads_exact_json(completed.stdout.decode("utf-8"))
    assert result["profile_outcome"] == "PROVED"
    assert result["released_authority"] is False
    assert result["product_authority"] is False

    events = _progress_events(completed.stderr)
    assert events
    assert {event["context"] for event in events} == {case["context"]}
    assert {event["unit_id"] for event in events} == {case["unit_id"]}
    assert {event["phase"] for event in events} == case["phases"]
    grouped = {}
    for event in events:
        assert event["schema"] == (
            "scientific-operational-progress-event@v1-candidate")
        assert event["lane"] == "atlas_%s_scalar_subject" % name
        assert event["unit_kind"] == "EQUATION_PREDICATE"
        assert all(event[field] is False for field in (
            "scientific_authority", "execution_authority",
            "resume_authority", "standalone_authority"))
        grouped.setdefault(event["phase"], []).append(event)
    for rows in grouped.values():
        assert rows[0]["state"] == "STARTED"
        assert rows[-1]["state"] == "RETURNED"
        assert rows[-1]["unit_ordinal"] == rows[-1]["unit_count"]


def main():
    for name, case in CASES.items():
        _assert_python_transport(name, case)
    if not os.environ.get("JULIA_BIN") or not os.environ.get(
            "JULIA_VERIFY_PROJECT"):
        print(
            "atlas_refinement_scalar_subject_parent_progress_test: "
            "cheap PASS; real UNRUN")
        return
    for name, case in CASES.items():
        _assert_real_driver(name, case)
    print(
        "atlas_refinement_scalar_subject_parent_progress_test: Python "
        "routing and real exact-output parent progress PASS")


if __name__ == "__main__":
    main()
