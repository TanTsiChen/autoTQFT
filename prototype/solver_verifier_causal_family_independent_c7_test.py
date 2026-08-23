"""Focused exact and adversarial checks for family-batched independent C7."""

import contextlib
import copy
import hashlib
import inspect
import io
from pathlib import Path
import re
import subprocess
import types

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_fr_independent_c7 as INDEPENDENT
import atlas_r_primary_artifact as R_ARTIFACT
import canonical_identity as CI
import kb_identity_v2 as K2
import solver_verifier_causal_family_identity as PRIMARY
import solver_verifier_causal_family_independent_c7 as C7
import solver_verifier_causal_finite_family_package as PACKAGE
import solver_verifier_contract as CONTRACT


_LABELS = ["1", "x"]
_N = [
    ["1", "1", "1", 1],
    ["1", "x", "x", 1],
    ["x", "1", "x", 1],
    ["x", "x", "1", 1],
]

_PROGRESS_FIELDS = {
    "schema", "lane", "context", "phase", "unit_kind", "unit_id",
    "unit_ordinal", "unit_count", "state", "scientific_authority",
    "execution_authority", "resume_authority", "standalone_authority",
}


def _rejects(action, label, exception=C7.CausalFamilyIndependentC7Rejected):
    try:
        action()
    except exception:
        return
    raise AssertionError("family independent C7 accepted " + label)


def _reference(artifact_id, schema, marker=None):
    raw = CI.canonical_bytes({
        "fixture": artifact_id if marker is None else marker})
    return CONTRACT.artifact_reference(artifact_id, schema, raw)


def _signature(marker):
    return CI.canonical_json({
        "schema": INDEPENDENT.GAUGE_SIGNATURE_SCHEMA,
        "lattice_canonicalization": INDEPENDENT.LATTICE_CANONICALIZATION,
        "support_pattern": [1],
        "saturated_kernel_basis": [[1]],
        "invariant_vector": [{"rat": [marker, 1]}],
    })


def _result():
    f_signature = _signature(1)
    r_signature = _signature(-1)
    f_identity = K2.mint_spine_identity(
        "F", _LABELS, "1", _N,
        canonical_f_orbit_signature=f_signature)
    r_identity = K2.mint_spine_identity(
        "R", _LABELS, "1", _N,
        canonical_f_orbit_signature=f_signature,
        canonical_joint_fr_orbit_signature=r_signature)
    f_presentation = _reference(
        "family-independent-c7-fixture-f",
        "complete-exact-nf-presentation@v1")
    r_presentation = _reference(
        "family-independent-c7-fixture-r",
        "complete-exact-nfr-presentation@v1")
    fusion = [{
        "presentation": f_presentation,
        "logical_presentation": _reference(
            "family-independent-c7-fixture-logical-f",
            F_ARTIFACT.LOGICAL_SCHEMA),
        "primary_category_identity": copy.deepcopy(f_identity),
        "independent_category_identity": copy.deepcopy(f_identity),
        "canonical_f_orbit_signature": f_signature,
        "signature_candidates": [{
            "candidate_id": "F-000001-00000000",
            "signature": f_signature,
        }],
        "signature_candidate_count": 1,
    }]
    braided = [{
        "presentation": r_presentation,
        "parent_fusion_presentation": copy.deepcopy(f_presentation),
        "logical_presentation": _reference(
            "family-independent-c7-fixture-logical-r",
            R_ARTIFACT.LOGICAL_SCHEMA),
        "primary_category_identity": copy.deepcopy(r_identity),
        "independent_fusion_parent": copy.deepcopy(f_identity),
        "independent_category_identity": copy.deepcopy(r_identity),
        "canonical_joint_fr_orbit_signature": r_signature,
        "signature_candidates": [{
            "candidate_id": "R-000001-00000000",
            "signature": r_signature,
        }],
        "signature_candidate_count": 1,
    }]
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": C7.AUTHORITY,
        "source_lane": "category_coordinates",
        "source_package": _reference(
            "family-independent-c7-fixture-package", PACKAGE.SCHEMA),
        "primary_identity_result": _reference(
            "family-independent-c7-fixture-primary", PRIMARY.SCHEMA),
        "implementation": _reference(
            "family-independent-c7-fixture-implementation",
            C7.IMPLEMENTATION_SCHEMA),
        "runtime_contract": _reference(
            "family-independent-c7-fixture-runtime",
            INDEPENDENT.EXECUTION_RUNTIME.SCHEMA),
        "evaluator_input": _reference(
            "family-independent-c7-fixture-evaluator-input",
            INDEPENDENT.EVALUATOR_INPUT_SCHEMA),
        "evaluator_output": _reference(
            "family-independent-c7-fixture-evaluator-output",
            INDEPENDENT.EVALUATOR_OUTPUT_SCHEMA),
        "canonical_based_ring_payload": copy.deepcopy(
            f_identity["payload"]["based_ring_identity"]["payload"]),
        "canonical_to_source_minimizers": [["1", "x"]],
        "fusion_replays": fusion,
        "braided_replays": braided,
        "fusion_replay_count": 1,
        "braided_replay_count": 1,
        "minimizer_count": 1,
        **{field: True for field in C7._TRUE_FIELDS},
        **{field: False for field in C7._FALSE_FIELDS},
    }
    return {
        "schema": C7.SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "replay_id": C7._content_id(C7.RESULT_PREFIX, C7.RESULT_TAG, body),
        "body": body,
    }


def _remint(document):
    document["replay_id"] = C7._content_id(
        C7.RESULT_PREFIX, C7.RESULT_TAG, document["body"])
    return document


def _progress_events(stream):
    events = []
    for line in stream.getvalue().splitlines():
        assert line.startswith("AUTOTQFT_PROGRESS ")
        events.append(CI.loads_exact_json(
            line.removeprefix("AUTOTQFT_PROGRESS ")))
    return events


def _exercise_operational_progress(result):
    assert C7._PROGRESS_PREFIX == "AUTOTQFT_PROGRESS "
    assert C7._PROGRESS_SCHEMA == (
        "scientific-operational-progress-event@v1-candidate")
    progress = io.StringIO()
    with contextlib.redirect_stderr(progress):
        for state in ("STARTED", "RETURNED"):
            C7._emit_operational_progress(
                phase="CANONICAL_MINIMIZER_ATLAS",
                unit_kind="ATLAS_STAGE",
                unit_id="family-canonical-minimizer-atlas",
                unit_ordinal=1, unit_count=1, state=state)
        for ordinal in range(1, 9):
            for state in ("STARTED", "RETURNED"):
                C7._emit_operational_progress(
                    phase="OUTER_UNIT",
                    unit_kind=(
                        "F_PRESENTATION" if ordinal <= 4 else
                        "R_PRESENTATION"),
                    unit_id="synthetic-c7-unit-%02d" % ordinal,
                    unit_ordinal=ordinal, unit_count=8, state=state)
    events = _progress_events(progress)
    assert len(events) == 18
    assert all(set(event) == _PROGRESS_FIELDS for event in events)
    assert all(
        event["schema"] == C7._PROGRESS_SCHEMA and
        event["lane"] == "category_independent_c7" and
        event["context"] == "FAMILY_REPLAY" and
        event["state"] in {"STARTED", "RETURNED"} and
        all(event[field] is False for field in (
            "scientific_authority", "execution_authority",
            "resume_authority", "standalone_authority"))
        for event in events)
    outer = [event for event in events if event["phase"] == "OUTER_UNIT"]
    assert [(event["unit_ordinal"], event["state"]) for event in outer] == [
        (ordinal, state)
        for ordinal in range(1, 9)
        for state in ("STARTED", "RETURNED")
    ]
    assert all(word not in progress.getvalue()
               for word in ("PASS", "COMPLETE", "ETA", "%"))

    original_stderr = C7.sys.stderr

    class BrokenStderr:
        def write(self, _value):
            raise OSError("synthetic stderr failure")

        def flush(self):
            raise OSError("synthetic stderr failure")

    exact_before = CI.canonical_bytes(result)
    try:
        C7.sys.stderr = BrokenStderr()
        C7._emit_operational_progress(
            phase="OUTER_UNIT", unit_kind="F_PRESENTATION",
            unit_id="synthetic-c7-unit-01", unit_ordinal=1,
            unit_count=8, state="STARTED")
    finally:
        C7.sys.stderr = original_stderr
    assert CI.canonical_bytes(result) == exact_before

    batch_source = inspect.getsource(C7._batch_replay)
    assert batch_source.count('phase="OUTER_UNIT"') == 4
    assert batch_source.count('phase="CANONICAL_MINIMIZER_ATLAS"') == 2
    assert batch_source.count('state="STARTED"') == 3
    assert batch_source.count('state="RETURNED"') == 3


def _exercise_evaluator_transport():
    document = {
        "schema": INDEPENDENT.EVALUATOR_INPUT_SCHEMA,
        "candidates": [{
            "candidate_id": "F-000001-00000000",
            "support_values": [{"rat": [1, 1]}],
            "saturated_kernel_basis": [[1]],
        }],
    }
    output = {
        "schema": INDEPENDENT.EVALUATOR_OUTPUT_SCHEMA,
        "input_sha256": INDEPENDENT._sha256(CI.canonical_bytes(document)),
        "candidate_count": 1,
        "results": [{
            "candidate_id": "F-000001-00000000",
            "invariant_vector": [{"rat": [1, 1]}],
        }],
        "exact_algebraic_arithmetic": True,
        "primary_c7_orbit_implementation_imported": False,
        "category_identity_minted": False,
        "category_verdict_issued": False,
        "released_authority": False,
        "product_authority": False,
    }
    calls = []
    transport_event = {
        "schema": "scientific-operational-progress-event@v1-candidate",
        "lane": "category_independent_c7",
        "context": "JULIA_EVALUATOR",
        "phase": "CANDIDATE",
        "unit_kind": "INVARIANT_CANDIDATE",
        "unit_id": "F-000001-00000000",
        "unit_ordinal": 1,
        "unit_count": 1,
        "state": "STARTED",
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }
    original_observe = INDEPENDENT.EXECUTION_RUNTIME.observe
    original_run = INDEPENDENT.subprocess.run

    def fake_run(arguments, **kwargs):
        calls.append((arguments, kwargs))
        print(
            "AUTOTQFT_PROGRESS " + CI.canonical_json(transport_event),
            file=__import__("sys").stderr, flush=True)
        return types.SimpleNamespace(
            returncode=0, stdout=CI.canonical_json(output))

    try:
        INDEPENDENT.EXECUTION_RUNTIME.observe = (
            lambda *_args, **_kwargs: {"synthetic_runtime": True})
        INDEPENDENT.subprocess.run = fake_run
        visible = io.StringIO()
        with contextlib.redirect_stderr(visible):
            observed, runtime = INDEPENDENT._run_evaluator(
                document, julia_bin="/synthetic/julia",
                julia_project="/synthetic/project")
    finally:
        INDEPENDENT.EXECUTION_RUNTIME.observe = original_observe
        INDEPENDENT.subprocess.run = original_run
    assert observed == output
    assert runtime == {"synthetic_runtime": True}
    assert len(calls) == 1
    _arguments, kwargs = calls[0]
    assert kwargs["stdout"] is subprocess.PIPE
    assert kwargs["stderr"] is None
    assert "capture_output" not in kwargs
    assert _progress_events(visible) == [transport_event]

    driver = Path(INDEPENDENT.JULIA_DRIVER).read_text(encoding="utf-8")
    assert 'const PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "' in driver
    assert "scientific-operational-progress-event@v1-candidate" in driver
    emitter = driver.split("function _emit_progress", 1)[1].split(
        "function _reject", 1)[0]
    assert set(re.findall(r'^\s*"([^"]+)"\s*=>', emitter, re.MULTILINE)) == (
        _PROGRESS_FIELDS)
    assert driver.count("write(stdout") == 1
    assert "write(stderr, PROGRESS_PREFIX)" in driver
    assert '"STARTED"' in driver and '"RETURNED"' in driver
    assert all(word not in emitter for word in ("PASS", "COMPLETE", "ETA", "%"))
    assert all(word not in inspect.getsource(C7._emit_operational_progress)
               for word in ("PASS", "COMPLETE", "ETA", "%"))


def _fake_dependency_batch_run(*, broken_stderr):
    common_n = {"id": "fake-common-logical-n", "payload": {}}
    common_based_ring = {
        "id": "fake-common-based-ring",
        "payload": {
            "labels": ["1"], "unit": "1", "N": [],
            "automorphism_order": 2,
        },
    }
    fusion = [{
        "presentation": {"artifact_id": "fake-f-%02d" % ordinal},
        "spec": {"kind": "F", "ordinal": ordinal},
    } for ordinal in range(1, 5)]
    braided = [{
        "presentation": {"artifact_id": "fake-r-%02d" % ordinal},
        "parent_fusion_presentation": {
            "artifact_id": "fake-f-%02d" % ordinal},
        "spec": {"kind": "R", "ordinal": ordinal},
    } for ordinal in range(1, 5)]

    def primary_identity(level, ordinal):
        return {
            "id": "fake-primary-%s-%02d" % (level, ordinal),
            "payload": {
                "based_ring_identity": copy.deepcopy(common_based_ring),
            },
        }

    primary_f = {
        row["presentation"]["artifact_id"]: {
            "category_identity": primary_identity("F", ordinal)}
        for ordinal, row in enumerate(fusion, 1)
    }
    primary_r = {
        row["presentation"]["artifact_id"]: {
            "category_identity": primary_identity("R", ordinal)}
        for ordinal, row in enumerate(braided, 1)
    }
    captured_evaluator_inputs = []
    captured_metadata = []

    def logical_coordinates(spec, *, include_r):
        ordinal = spec["ordinal"]
        logical_f = {"id": "fake-logical-f-%02d" % ordinal}
        return {
            "N": copy.deepcopy(common_n),
            "F": logical_f,
            "R": ({"id": "fake-logical-r-%02d" % ordinal}
                  if include_r else None),
        }

    def signature_candidate(candidate_id, _values, _matrix, _cache):
        return (
            {
                "candidate_id": candidate_id,
                "support_values": [],
                "saturated_kernel_basis": [],
            },
            {
                "candidate_id": candidate_id,
                "support_pattern": [],
                "saturated_kernel_basis": [],
            },
        )

    def run_evaluator(document):
        captured_evaluator_inputs.append(copy.deepcopy(document))
        return (
            {
                "schema": INDEPENDENT.EVALUATOR_OUTPUT_SCHEMA,
                "results": [],
            },
            {"runtime": "fake-exact-runtime"},
        )

    def complete_signatures(metadata, _evaluator_output):
        captured_metadata.append(copy.deepcopy(metadata))
        rows = [{
            "candidate_id": row["candidate_id"],
            "signature": CI.canonical_json({
                "candidate_id": row["candidate_id"]}),
        } for row in metadata]
        return rows, min(row["signature"] for row in rows)

    def mint_spine(level, _based_ring, f_signature, joint_signature=None):
        payload = {
            "based_ring_identity": copy.deepcopy(common_based_ring),
            "canonical_f_orbit_signature": f_signature,
        }
        if level == "R":
            payload["canonical_joint_fr_orbit_signature"] = joint_signature
        return {
            "id": "%s-fake-sp2-%s" % (
                level, hashlib.sha256(
                    CI.canonical_bytes(payload)).hexdigest()),
            "payload": payload,
        }

    def logical_reference(identity, schema):
        raw = CI.canonical_bytes(identity)
        return ({
            "artifact_id": identity["id"],
            "artifact_schema": schema,
            "sha256": hashlib.sha256(raw).hexdigest(),
        }, raw)

    patches = [
        (C7, "_primary_rows", lambda _result: (primary_f, primary_r)),
        (C7, "_logical_coordinates", logical_coordinates),
        (C7, "_same_identity", lambda *_args, **_kwargs: None),
        (C7, "_registered_based_ring_from_canonical_payload",
         lambda _payload: copy.deepcopy(common_based_ring)),
        (C7, "_mint_spine_with_validated_based_ring", mint_spine),
        (C7, "_logical_reference", logical_reference),
        (C7, "_retain_logical_artifact",
         lambda _store, _reference, _raw: None),
        (C7, "_require_exact_f_projection",
         lambda _r, f, _label: f),
        (INDEPENDENT, "_n_data",
         lambda _logical_n: (["source"], "source", {})),
        (INDEPENDENT, "_canonical_ring_and_minimizers",
         lambda *_args: ({
             "labels": ["1"], "unit": "1", "N": [],
             "automorphism_order": 2,
         }, [("minimizer-a",), ("minimizer-b",)])),
        (INDEPENDENT, "_coordinate_data",
         lambda *_args: (["f-key"], ["r-key"], [], [[0]], [[0]])),
        (INDEPENDENT, "_source_f_table",
         lambda logical, *_args: logical["id"]),
        (INDEPENDENT, "_source_r_table",
         lambda logical, *_args: logical["id"]),
        (INDEPENDENT, "_pull_values",
         lambda keys, table, minimizer: [
             {"rat": [len(keys) + len(table) + len(minimizer), 1]}]),
        (INDEPENDENT, "_signature_candidate", signature_candidate),
        (INDEPENDENT, "_run_evaluator", run_evaluator),
        (INDEPENDENT, "_complete_signatures", complete_signatures),
    ]
    originals = [
        (owner, name, getattr(owner, name)) for owner, name, _value in patches]
    progress = io.StringIO()
    original_stderr = C7.sys.stderr

    class BrokenStderr:
        def write(self, _value):
            raise OSError("synthetic stderr failure")

        def flush(self):
            raise OSError("synthetic stderr failure")

    try:
        for owner, name, value in patches:
            setattr(owner, name, value)
        if broken_stderr:
            C7.sys.stderr = BrokenStderr()
            replay = C7._batch_replay(fusion, braided, {})
        else:
            with contextlib.redirect_stderr(progress):
                replay = C7._batch_replay(fusion, braided, {})
    finally:
        C7.sys.stderr = original_stderr
        for owner, name, value in originals:
            setattr(owner, name, value)
    assert len(captured_evaluator_inputs) == 1
    assert len(captured_metadata) == 1
    return {
        "replay_raw": CI.canonical_bytes(replay),
        "evaluator_input_raw": CI.canonical_bytes(
            captured_evaluator_inputs[0]),
        "metadata_raw": CI.canonical_bytes(captured_metadata[0]),
        "candidate_ids": [
            row["candidate_id"]
            for row in captured_evaluator_inputs[0]["candidates"]],
        "fusion_order": [
            row["presentation"]["artifact_id"]
            for row in replay["fusion_replays"]],
        "braided_order": [
            row["presentation"]["artifact_id"]
            for row in replay["braided_replays"]],
        "progress": progress,
    }


def _exercise_production_batch_progress():
    baseline = _fake_dependency_batch_run(broken_stderr=False)
    fail_open = _fake_dependency_batch_run(broken_stderr=True)
    for field in (
            "replay_raw", "evaluator_input_raw", "metadata_raw",
            "candidate_ids", "fusion_order", "braided_order"):
        assert fail_open[field] == baseline[field]
    expected_ids = [
        "%s-%06d-%08d" % (level, scientific_ordinal, minimizer_index)
        for level in ("F", "R")
        for scientific_ordinal in range(1, 5)
        for minimizer_index in range(2)
    ]
    assert baseline["candidate_ids"] == expected_ids
    assert baseline["fusion_order"] == [
        "fake-f-%02d" % ordinal for ordinal in range(1, 5)]
    assert baseline["braided_order"] == [
        "fake-r-%02d" % ordinal for ordinal in range(1, 5)]
    events = _progress_events(baseline["progress"])
    outer = [event for event in events if event["phase"] == "OUTER_UNIT"]
    assert [(event["unit_ordinal"], event["state"]) for event in outer] == [
        (ordinal, state)
        for ordinal in range(1, 9)
        for state in ("STARTED", "RETURNED")
    ]


def main():
    result = _result()
    assert hashlib.sha256(CI.canonical_bytes(result)).hexdigest() == (
        "391413282b39e19a10261b6fe689646f3a9edc9b57bba27613faedc7f4bf44cb")
    assert [
        C7._signature_candidate_id(level, ordinal, minimizer)
        for level in ("F", "R")
        for ordinal in (1, 2)
        for minimizer in (0, 1)
    ] == [
        "F-000001-00000000", "F-000001-00000001",
        "F-000002-00000000", "F-000002-00000001",
        "R-000001-00000000", "R-000001-00000001",
        "R-000002-00000000", "R-000002-00000001",
    ]
    batch_source = inspect.getsource(C7._batch_replay)
    assert "for scientific_ordinal, row in enumerate(braided, 1):" in (
        batch_source)
    assert "progress_ordinal = len(fusion) + scientific_ordinal" in (
        batch_source)
    assert '_signature_candidate_id(\n                "R", scientific_ordinal' in (
        batch_source)
    assert C7.validate_result(result) == result
    _exercise_operational_progress(result)
    _exercise_evaluator_transport()
    _exercise_production_batch_progress()

    changed = copy.deepcopy(result)
    changed["body"]["released_authority"] = True
    _rejects(
        lambda: C7.validate_result(_remint(changed)),
        "release authority")

    changed = copy.deepcopy(result)
    changed["body"]["fusion_replays"][0]["signature_candidates"] = []
    changed["body"]["fusion_replays"][0]["signature_candidate_count"] = 0
    _rejects(
        lambda: C7.validate_result(_remint(changed)),
        "an incomplete minimizer fibre")

    changed = copy.deepcopy(result)
    malformed = CI.loads_exact_json(changed["body"]["fusion_replays"][0][
        "signature_candidates"][0]["signature"])
    malformed["saturated_kernel_basis"][0].append(0)
    changed["body"]["fusion_replays"][0]["signature_candidates"][0][
        "signature"] = CI.canonical_json(malformed)
    _rejects(
        lambda: C7.validate_result(_remint(changed)),
        "a malformed invariant lattice")

    changed = copy.deepcopy(result)
    changed["body"]["braided_replays"][0][
        "parent_fusion_presentation"] = _reference(
            "family-independent-c7-fixture-other-f",
            "complete-exact-nf-presentation@v1")
    _rejects(
        lambda: C7.validate_result(_remint(changed)),
        "an absent F parent")

    changed = copy.deepcopy(result)
    changed["body"]["fusion_replays"][0][
        "primary_category_identity"] = K2.mint_spine_identity(
            "F", _LABELS, "1", _N,
            canonical_f_orbit_signature=_signature(2))
    _rejects(
        lambda: C7.validate_result(_remint(changed)),
        "primary-independent SP2 disagreement")

    changed = copy.deepcopy(result)
    changed["body"]["canonical_to_source_minimizers"] = [
        ["1", "x"], ["1", "x"]]
    changed["body"]["minimizer_count"] = 2
    _rejects(
        lambda: C7.validate_result(_remint(changed)),
        "a repeated canonical-label minimizer")

    _rejects(
        lambda: C7.CausalFamilyIndependentC7Execution(result, {}),
        "a caller-forged execution capability")

    retained = {}
    first = _reference(
        "family-independent-c7-logical-collision",
        F_ARTIFACT.LOGICAL_SCHEMA, marker=1)
    second = _reference(
        "family-independent-c7-logical-collision",
        F_ARTIFACT.LOGICAL_SCHEMA, marker=2)
    C7._retain_logical_artifact(
        retained, first, CI.canonical_bytes({"fixture": 1}))
    _rejects(
        lambda: C7._retain_logical_artifact(
            retained, second, CI.canonical_bytes({"fixture": 2})),
        "unequal bytes at one logical address",
        exception=CI.IdentityCollisionError)

    _rejects(
        lambda: C7._reference_matches_raw({}, b"{}", "malformed fixture"),
        "a malformed evidence reference")

    print(
        "solver_verifier_causal_family_independent_c7_test: one common "
        "based ring, complete minimizer-fibre accounting, exact F/R parent "
        "projection, authority ceiling, signature-lattice shape, address "
        "collision, unforgeable-capability, and operational progress controls "
        "passed")


if __name__ == "__main__":
    main()
