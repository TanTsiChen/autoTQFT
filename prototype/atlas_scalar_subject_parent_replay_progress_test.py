"""Focused transport and exact parent-replay progress for scalar subjects."""

import copy
import hashlib
import os
import subprocess
import tempfile
from types import SimpleNamespace

import atlas_f_scalar_subject as F
import atlas_r_scalar_subject as R
import canonical_identity as CI


PREFIX = b"AUTOTQFT_PROGRESS "
FIXTURE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "fixtures",
    "scalar_refinement_z3_parent.spec.json")
EXPECTED = {
    "F": {
        "module": F,
        "stdout_sha256":
            "51a78b223fc7420725083978711f07f9f2629dfcc47041afc29401fe92e11a91",
        "context": "ATLAS_F_SCALAR_SUBJECT_PARENT_REPLAY",
        "unit_id": "fusion-parent-replay",
        "phases": {"SCALAR_PENTAGON"},
    },
    "R": {
        "module": R,
        "stdout_sha256":
            "9d2586f277a3c2cff4175be1562f9284cd10d33011c1e8b41175d7bd96362357",
        "context": "ATLAS_R_SCALAR_SUBJECT_PARENT_REPLAY",
        "unit_id": "braided-parent-replay",
        "phases": {"SCALAR_PENTAGON", "SCALAR_HEXAGON"},
    },
}


def _fixture(name):
    with open(FIXTURE, encoding="utf-8") as handle:
        document = CI.loads_exact_json(handle.read())
    if name == "F":
        document = copy.deepcopy(document)
        document["R"] = {}
    return document


def _assert_python_transport(name, expected):
    module = expected["module"]
    document = _fixture(name)
    receipt = {
        "schema": "atlas-%s-scalar-subject-kernel@focused-fake" % name.lower(),
        "profile_outcome": "PROVED",
    }
    original_transport = module._scalar_transport
    original_run = module.subprocess.run
    old_julia = os.environ.get("JULIA_BIN")
    old_project = os.environ.get("JULIA_VERIFY_PROJECT")
    calls = []

    def fake_run(argv, **kwargs):
        calls.append((tuple(argv), dict(kwargs)))
        with open(argv[-1], "rb") as handle:
            assert handle.read() == CI.canonical_bytes(document)
        return SimpleNamespace(
            returncode=0,
            stdout=CI.canonical_bytes(receipt).decode("utf-8"),
            stderr=None,
        )

    try:
        os.environ["JULIA_BIN"] = "/focused/fake/julia"
        os.environ["JULIA_VERIFY_PROJECT"] = "/focused/fake/project"
        module._scalar_transport = lambda _logical: document
        module.subprocess.run = fake_run
        assert module._run_kernel(object()) == receipt
        assert len(calls) == 1
        argv, kwargs = calls[0]
        assert argv[-2] == module.JULIA_DRIVER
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
            raise AssertionError("nonzero scalar subject kernel was accepted")
    finally:
        module._scalar_transport = original_transport
        module.subprocess.run = original_run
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


def _assert_real_driver(name, expected):
    module = expected["module"]
    document = _fixture(name)
    with tempfile.TemporaryDirectory() as temporary:
        path = os.path.join(temporary, "input.spec.json")
        with open(path, "wb") as handle:
            handle.write(CI.canonical_bytes(document))
        completed = subprocess.run(
            [
                os.environ["JULIA_BIN"],
                "--startup-file=no",
                "--history-file=no",
                "--project=" + os.environ["JULIA_VERIFY_PROJECT"],
                module.JULIA_DRIVER,
                path,
            ],
            cwd=module._REPO,
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    assert completed.returncode == 0, completed.stderr.decode(
        "utf-8", "replace")
    assert hashlib.sha256(completed.stdout).hexdigest() == expected[
        "stdout_sha256"]
    assert PREFIX not in completed.stdout
    result = CI.loads_exact_json(completed.stdout.decode("utf-8"))
    assert result["profile_outcome"] == "PROVED"
    assert result["released_authority"] is False
    assert result["product_authority"] is False

    events = _progress_events(completed.stderr)
    assert events
    assert {event["context"] for event in events} == {expected["context"]}
    assert {event["unit_id"] for event in events} == {expected["unit_id"]}
    assert {event["phase"] for event in events} == expected["phases"]
    grouped = {}
    for event in events:
        assert event["schema"] == (
            "scientific-operational-progress-event@v1-candidate")
        assert event["lane"] == "atlas_%s_scalar_subject" % name.lower()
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
    for name, expected in EXPECTED.items():
        _assert_python_transport(name, expected)
        with open(expected["module"].JULIA_DRIVER, encoding="utf-8") as handle:
            assert (
                'include(joinpath(@__DIR__, '
                '"scientific_exact_verifier_progress.jl"))' in handle.read())
    if not os.environ.get("JULIA_BIN") or not os.environ.get(
            "JULIA_VERIFY_PROJECT"):
        print(
            "atlas_scalar_subject_parent_replay_progress_test: cheap PASS; "
            "real UNRUN")
        return
    for name, expected in EXPECTED.items():
        _assert_real_driver(name, expected)
    print(
        "atlas_scalar_subject_parent_replay_progress_test: Python routing "
        "and real exact-output F/R parent progress PASS")


if __name__ == "__main__":
    main()
