"""Focused transport and real Z2 controls for Atlas F/R replay progress."""

import hashlib
import os
import subprocess
import tempfile
from types import SimpleNamespace

import atlas_f_primary_artifact as F
import atlas_r_primary_artifact as R
import canonical_identity as CI
import solver_verifier_cr1_independent_c7 as C7


PREFIX = b"AUTOTQFT_PROGRESS "
SHARED_PROGRESS = "prototype/jl/scientific_exact_verifier_progress.jl"
EXPECTED_STDOUT_SHA256 = {
    "F": "dbe342d9fcc26302dfe54b81aacd9d64db5959c51720130720401da30956639e",
    "R": "aa5e5c5ff18a4c381d28102e955b946a7c202079abd42f4f03d612db226aa085",
}


def _z2_spec(*, braided):
    document = {
        "schema": "spec@v3",
        "indexing": "multiplicity@v2",
        "ring": "atlas-primary-progress-z2",
        "cat": "atlas-primary-progress-z2",
        "labels": ["0", "1"],
        "unit": "0",
        "N": [
            [str(a), str(b), str((a + b) % 2), 1]
            for a in range(2) for b in range(2)
        ],
        "F": {
            "1|1|1|1|0|0|1|1|1|1": {"rat": [1, 1]},
        },
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }
    if braided:
        document["R"] = {
            "1|1|0|1|1": {"rat": [1, 1]},
        }
    return document


def _replay_receipt(module):
    return {
        "schema": module.REPLAY_SCHEMA,
        "ordinary": {
            "checker": "ordinary@focused-fake",
            "outcome": "PROVED",
            "detail": "focused fake ordinary result",
        },
        "independent": {
            "checker": "independent@focused-fake",
            "outcome": "PROVED",
            "detail": "focused fake independent result",
        },
        "semantic_equivalence_computed": False,
        "released_authority": False,
        "product_authority": False,
    }


def _assert_python_transport(module, document):
    original_transport = module._transport_spec
    original_run = module.subprocess.run
    old_julia = os.environ.get("JULIA_BIN")
    old_project = os.environ.get("JULIA_VERIFY_PROJECT")
    calls = []
    receipt = _replay_receipt(module)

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
        module._transport_spec = lambda _logical: document
        module.subprocess.run = fake_run
        assert module._run_replays(object()) == receipt
        assert len(calls) == 1
        argv, kwargs = calls[0]
        assert argv[-2] == module.JULIA_DRIVER
        assert kwargs["stdout"] is subprocess.PIPE
        assert kwargs["stderr"] is None
        assert kwargs["text"] is True
        assert kwargs["check"] is False
        assert "capture_output" not in kwargs

        def failed_run(_argv, **_kwargs):
            return SimpleNamespace(returncode=7, stdout="", stderr=None)

        module.subprocess.run = failed_run
        try:
            module._run_replays(object())
        except RuntimeError as failure:
            assert str(failure).endswith("return code 7")
        else:
            raise AssertionError("nonzero Atlas replay process was accepted")
    finally:
        module._transport_spec = original_transport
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


def _assert_real_driver(name, module, document, expected_contexts):
    julia = os.environ["JULIA_BIN"]
    project = os.environ["JULIA_VERIFY_PROJECT"]
    with tempfile.TemporaryDirectory() as temporary:
        path = os.path.join(temporary, "input.spec.json")
        with open(path, "wb") as handle:
            handle.write(CI.canonical_bytes(document))
        completed = subprocess.run(
            [
                julia,
                "--startup-file=no",
                "--history-file=no",
                "--project=" + project,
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
    assert hashlib.sha256(completed.stdout).hexdigest() == (
        EXPECTED_STDOUT_SHA256[name])
    assert PREFIX not in completed.stdout
    replay = CI.loads_exact_json(completed.stdout.decode("utf-8"))
    assert replay["ordinary"]["outcome"] == "PROVED"
    assert replay["independent"]["outcome"] == "PROVED"

    events = _progress_events(completed.stderr)
    assert events
    assert {event["context"] for event in events} == set(expected_contexts)
    assert {event["unit_id"] for event in events} == set(
        expected_contexts.values())
    grouped = {}
    for event in events:
        assert event["schema"] == (
            "scientific-operational-progress-event@v1-candidate")
        assert event["lane"] == "atlas_%s_primary_dual_replay" % name.lower()
        assert event["unit_kind"] == (
            "EXACT_VALUE" if event["phase"] ==
            "EXACT_SPEC_VALUE_RECONSTRUCTION" else "EQUATION_PREDICATE")
        assert type(event["elapsed_nanoseconds"]) is int
        assert event["elapsed_nanoseconds"] >= 0
        assert all(event[field] is False for field in (
            "scientific_authority", "execution_authority",
            "resume_authority", "standalone_authority"))
        grouped.setdefault((event["context"], event["phase"]), []).append(
            event)
    assert grouped
    for rows in grouped.values():
        assert rows[0]["state"] == "STARTED"
        assert rows[-1]["state"] == "RETURNED"
        assert rows[-1]["unit_ordinal"] == rows[-1]["unit_count"]


def _assert_source_closure():
    assert SHARED_PROGRESS in C7._MATH_COMPONENT_FILES
    layer70 = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "jl", "src",
        "ScalarA1ReleaseIndependentLayer70Replay.jl")
    with open(layer70, encoding="utf-8") as handle:
        assert '"%s"' % SHARED_PROGRESS in handle.read()


def main():
    _assert_python_transport(F, _z2_spec(braided=False))
    _assert_python_transport(R, _z2_spec(braided=True))
    _assert_source_closure()
    if not os.environ.get("JULIA_BIN") or not os.environ.get(
            "JULIA_VERIFY_PROJECT"):
        print("atlas_primary_artifact_replay_progress_test: cheap PASS; real UNRUN")
        return
    _assert_real_driver(
        "F", F, _z2_spec(braided=False), {
            "ATLAS_F_PRIMARY_ORDINARY_REPLAY": "ordinary-f-replay",
            "ATLAS_F_PRIMARY_INDEPENDENT_REPLAY": "independent-f-replay",
        })
    _assert_real_driver(
        "R", R, _z2_spec(braided=True), {
            "ATLAS_R_PRIMARY_ORDINARY_REPLAY": "ordinary-r-replay",
            "ATLAS_R_PRIMARY_INDEPENDENT_REPLAY": "independent-r-replay",
        })
    print(
        "atlas_primary_artifact_replay_progress_test: Python routing and "
        "real exact-output F/R progress PASS")


if __name__ == "__main__":
    main()
