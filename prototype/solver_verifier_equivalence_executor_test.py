"""Adversarial and exact-kernel controls for the parent-receipt C7 path."""

import copy
import hashlib
import json
import os
from pathlib import Path
import pickle
import subprocess
import sys
import tempfile
from unittest import mock

from autotqft.evidence import exact_json as CI
from autotqft.verification.receipt import ReceiptEvidence
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import receipt as RECEIPT
import solver_verifier_equivalence_executor as EXECUTOR
from autotqft.verification import closed_object as OBJECT


HERE = os.path.dirname(os.path.abspath(__file__))


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("pair-equivalence executor accepted " + label)


def _reference(identity, raw, schema="complete-exact-nfr-presentation@v1"):
    return REFERENCE.build(identity, schema, raw)


def _positive_receipt(subject, suffix, profile, *, route="exact-scalar-closed-object@v1",
                      outcome="PROVED"):
    runtime = _reference(
        "runtime-" + suffix, b"runtime:" + suffix.encode("ascii"),
        "runtime-contract@v1")
    implementation = _reference(
        "implementation-" + suffix,
        b"implementation:" + suffix.encode("ascii"),
        "validator-implementation@v1")
    component = _reference(
        "component-" + suffix, b"component:" + suffix.encode("ascii"),
        "validator-component@v1")
    evidence = _reference(
        "evidence-" + suffix, b"evidence:" + suffix.encode("ascii"),
        "exact-predicate-evidence@v1")
    plan = [
        {
            "predicate_id": "contract",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": "exact-contract-and-indexing@v1",
        },
        {
            "predicate_id": "based_ring",
            "cost_class": "C1_based_ring",
            "depends_on": ["contract"],
            "proposition": "exact-based-ring-validity@v1",
        },
        {
            "predicate_id": "local_blocks",
            "cost_class": "C3_local_blocks",
            "depends_on": ["based_ring"],
            "proposition": "complete-exact-coordinate-blocks@v1",
        },
        {
            "predicate_id": "pentagon",
            "cost_class": "C4_global_coherence",
            "depends_on": ["local_blocks"],
            "proposition": "exact-pentagon-coherence@v1",
        },
        {
            "predicate_id": "braiding",
            "cost_class": "C5_child_profile",
            "depends_on": ["pentagon"],
            "proposition": "exact-hexagon-coherence@v1",
        },
    ]
    trace = [{
        "predicate_id": item["predicate_id"],
        "outcome": "PROVED",
        "evidence_artifacts": [evidence],
    } for item in plan]
    if outcome != "PROVED":
        trace = [dict(trace[0], outcome=outcome)]
    return RECEIPT.build_primary(
        subject=subject,
        proposition_profile=profile,
        verification_route_profile=route,
        runtime_contract=runtime,
        implementation=implementation,
        component_closure=[component],
        predicate_plan=plan,
        execution_trace=trace,
        outcome=outcome)


def _family(raw_a, raw_b, profile="braided-fusion-category-validity@v1", *,
            prefix="z3", schema="complete-exact-nfr-presentation@v1",
            route="exact-scalar-closed-object@v1"):
    subject_a = _reference(prefix + "-presentation-a", raw_a, schema)
    subject_b = _reference(prefix + "-presentation-b", raw_b, schema)
    receipt_a = _positive_receipt(subject_a, prefix + "-a", profile, route=route)
    receipt_b = _positive_receipt(subject_b, prefix + "-b", profile, route=route)
    resolved = RECEIPT.SuppliedParents(profile, [
        {
            "subject_reference": subject_b,
            "subject_bytes": raw_b,
            "receipt": receipt_b,
        },
        {
            "subject_reference": subject_a,
            "subject_bytes": raw_a,
            "receipt": receipt_a,
        },
    ])
    return resolved.manifest_document(), resolved, (receipt_a, receipt_b)


def supplied_parent_controls():
    """Complete finite membership is a dependency, never C8 exhaustion."""
    profile = "braided-fusion-category-validity@v1"
    raw_a, raw_b = b'{"object":"a"}', b'{"object":"b"}'
    subject_a, subject_b = _reference("parent-a", raw_a), _reference("parent-b", raw_b)
    receipt_a = _positive_receipt(subject_a, "a", profile)
    receipt_b = _positive_receipt(subject_b, "b", profile)
    rows = [dict(subject_reference=subject_b, subject_bytes=raw_b, receipt=receipt_b),
            dict(subject_reference=subject_a, subject_bytes=raw_a, receipt=receipt_a)]
    parents = RECEIPT.SuppliedParents(profile, rows)
    document = parents.manifest_document()
    raw = CI.canonical_bytes(document)
    assert parents.member_ids == ("parent-a", "parent-b")
    assert parents.member_proposition_profile == profile
    assert parents.subject_bytes("parent-a") == raw_a
    assert parents.parent_receipt("parent-a") == receipt_a
    assert parents.manifest_reference() == REFERENCE.build(
        document["manifest_id"], RECEIPT.FAMILY_SCHEMA, raw)
    assert RECEIPT.loads_supplied_parent_manifest(raw) == document
    assert document["body"]["member_set_semantics"] == (
        "exactly_the_supplied_frozen_members_no_solution_domain_claim")
    assert document["body"]["scientific_verdict"] == "NONE"
    for field in ("solution_family_exhaustion_authority", "exact_equivalence_authority",
                  "global_quotient_authority", "category_identity_authority",
                  "admission_authority", "writer_authority", "product_authority"):
        assert document["body"][field] is False
    changed = parents.manifest_document()
    changed["body"]["members"].clear()
    rows[0]["receipt"]["body"]["outcome"] = "UNRESOLVED"
    rows[1]["subject_reference"]["artifact_id"] = "mutated-input"
    assert CI.canonical_bytes(parents.manifest_document()) == raw
    assert parents.parent_receipt("parent-b")["body"]["outcome"] == "PROVED"
    row = dict(subject_reference=document["body"]["members"][0]["subject"],
               subject_bytes=raw_a, receipt=parents.parent_receipt("parent-a"))
    duplicate = _reference("different-id-same-bytes", raw_a)
    for members, label in (
            ([], "empty membership"),
            ([row, row], "repeated subject and receipt"),
            ([row, dict(subject_reference=duplicate, subject_bytes=raw_a,
                        receipt=_positive_receipt(duplicate, "copy", profile))], "byte-identical members"),
            ([dict(row, subject_bytes=raw_b)], "changed subject bytes"),
            ([dict(row, subject_bytes=bytearray(raw_a))], "mutable subject bytes"),
            ([{key:value for key,value in row.items() if key != "receipt"}], "missing parent proof"),
            ([dict(row, ambient="unselected")], "ambient input"),
            ([dict(row, receipt=rows[0]["receipt"])], "non-positive or detached parent"),
            ([dict(row, receipt=_positive_receipt(row["subject_reference"], "unresolved", profile,
                                                outcome="UNRESOLVED"))], "valid unresolved parent"),
            ([dict(row, receipt=parents.parent_receipt("parent-b"))], "positive proof for another subject")):
        rejects(lambda: RECEIPT.SuppliedParents(profile, members), label)
    rejects(lambda: RECEIPT.SuppliedParents("fusion-category-validity@v1", [row]),
            "another parent proposition")
    rejects(lambda: RECEIPT.loads_supplied_parent_manifest(raw + b"\n"), "noncanonical manifest")
    for mutation, label in (
            (lambda body: body.__setitem__("solution_family_exhaustion_authority", True), "C8 authority"),
            (lambda body: body["members"].reverse(), "noncanonical membership"),
            (lambda body: body["members"].append(body["members"][0]), "duplicated membership"),
            (lambda body: body["members"][0].__setitem__("parent_receipt_id",
                         body["members"][1]["parent_receipt_id"]), "wrong receipt binding")):
        changed = copy.deepcopy(document)
        mutation(changed["body"])
        changed["manifest_id"] = RECEIPT._family_id(changed["body"])
        rejects(lambda: RECEIPT.loads_supplied_parent_manifest(CI.canonical_bytes(changed)), label)
    print("supplied_parent_controls: exact one-pass positive parents, complete finite membership, "
          "immutable reads and no C8/equivalence/identity authority passed", flush=True)


def _remint_pair(pair, mutation):
    body = copy.deepcopy(pair["body"])
    mutation(body)
    return {
        "schema": EXECUTOR.PAIR_SCHEMA,
        "canonicalizer": EXECUTOR.PAIR_CANONICALIZER,
        "digest_algorithm": EXECUTOR.PAIR_DIGEST_ALGORITHM,
        "pair_id": EXECUTOR._pair_id(body),
        "body": body,
    }


def exercise_evidence_assembly(execution, resolved):
    """Complete result reconstruction does not rerun or strengthen its proof."""
    assert isinstance(execution, ReceiptEvidence)
    receipt = execution.receipt
    body = receipt["body"]
    read = lambda ref: execution.artifact_bytes(ref["artifact_id"])
    pair = EXECUTOR.loads_exact_presentation_pair(read(body["subject"]))
    implementation_raw = read(body["implementation"])
    implementation = CI.loads_exact_json(implementation_raw.decode())
    kernel_ref = body["execution_trace"][1]["evidence_artifacts"][0]
    options = dict(
        kernel_artifact=(kernel_ref, read(kernel_ref)),
        runtime=(body["runtime_contract"], read(body["runtime_contract"])),
        implementation=(implementation, implementation_raw, body["implementation"],
            body["component_closure"], {row["logical_name"]: read(row["artifact"])
                                      for row in implementation["body"]["components"]}),
        predicate_id=body["predicate_plan"][1]["predicate_id"],
        proposition_profile=body["proposition_profile"],
        verification_route_profile=body["verification_route_profile"],
        outcome=body["outcome"])
    rebuilt = EXECUTOR.assemble_pair_evidence(resolved, pair, **options)
    assert rebuilt.receipt == receipt and rebuilt.artifact_ids == execution.artifact_ids
    assert all(rebuilt.artifact_bytes(key) == execution.artifact_bytes(key)
               for key in execution.artifact_ids)
    for field in ("kernel_artifact", "runtime"):
        damaged = dict(options)
        damaged[field] = (options[field][0], options[field][1] + b" ")
        rejects(lambda: EXECUTOR.assemble_pair_evidence(resolved, pair, **damaged),
                "mismatched " + field + " bytes")
    receipt["body"]["outcome"] = "UNRESOLVED"
    assert rebuilt.receipt == execution.receipt
    rejects(lambda: copy.deepcopy(rebuilt), "copyable receipt evidence")
    rejects(lambda: rebuilt.artifact_bytes("absent-artifact"), "missing evidence")


def scalar_controls():
    fixture = os.path.join(
        HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
    original = CI.loads_exact_json(open(fixture, encoding="utf-8").read())
    first = copy.deepcopy(original)
    second = copy.deepcopy(original)
    first["cat"] = "pointed-z3-parent-receipt-control-a"
    second["cat"] = "pointed-z3-parent-receipt-control-b"
    raw_a = CI.canonical_bytes(first)
    raw_b = CI.canonical_bytes(second)
    family, resolved, parents = _family(raw_a, raw_b)

    pair = EXECUTOR.build_exact_presentation_pair(
        resolved, "z3-presentation-b", "z3-presentation-a",
        "braided_fusion_category")
    EXECUTOR.validate_exact_presentation_pair(pair)
    pair_raw = CI.canonical_bytes(pair)
    assert EXECUTOR.loads_exact_presentation_pair(pair_raw) == pair
    assert [
        row["subject"]["artifact_id"]
        for row in pair["body"]["members"]
    ] == ["z3-presentation-a", "z3-presentation-b"]
    assert "frozen_parent_family" not in pair["body"]
    third = copy.deepcopy(original)
    third["cat"] = "pointed-z3-unrelated-parent-control"
    third_raw = CI.canonical_bytes(third)
    third_ref = _reference("z3-presentation-c", third_raw)
    third_receipt = _positive_receipt(third_ref, "z3-c", resolved.member_proposition_profile)
    ambient = RECEIPT.SuppliedParents(resolved.member_proposition_profile,
        [dict(subject_reference=p["body"]["subject"], receipt=p,
              subject_bytes=resolved.subject_bytes(p["body"]["subject"]["artifact_id"]))
         for p in parents] + [dict(subject_reference=third_ref, subject_bytes=third_raw,
                                  receipt=third_receipt)])
    with mock.patch.object(RECEIPT.SuppliedParents, "manifest_document",
            side_effect=AssertionError("C7 read an ambient member denominator")):
        assert EXECUTOR.build_exact_presentation_pair(ambient, "z3-presentation-a",
            "z3-presentation-b", "braided_fusion_category") == pair
    assert pair["body"]["scientific_verdict"] == "NONE"
    for field in (
            "solution_family_exhaustion_authority",
            "exact_equivalence_authority", "global_quotient_authority",
            "category_identity_authority", "admission_authority",
            "writer_authority", "product_authority"):
        assert pair["body"][field] is False

    rejects(
        lambda: EXECUTOR.loads_exact_presentation_pair(pair_raw + b"\n"),
        "noncanonical persisted pair bytes")
    rejects(
        lambda: EXECUTOR.build_exact_presentation_pair(
            resolved, "z3-presentation-a", "z3-presentation-a",
            "braided_fusion_category"),
        "a self-pair")
    rejects(
        lambda: EXECUTOR.build_exact_presentation_pair(
            resolved, "z3-presentation-a", "ambient-presentation",
            "braided_fusion_category"),
        "an ambient family member")
    rejects(
        lambda: EXECUTOR.validate_exact_presentation_pair(_remint_pair(
            pair,
            lambda body: body.__setitem__(
                "global_quotient_authority", True))),
        "global quotient authority")
    rejects(
        lambda: EXECUTOR.validate_exact_presentation_pair(_remint_pair(
            pair, lambda body: body["members"].reverse())),
        "noncanonical pair order")

    _fusion_family, fusion_resolved, _fusion_parents = _family(
        raw_a, raw_b, profile="fusion-category-validity@v1")
    rejects(
        lambda: EXECUTOR.build_exact_presentation_pair(
            fusion_resolved, "z3-presentation-a", "z3-presentation-b",
            "braided_fusion_category"),
        "fusion-only parents as braided parents")

    if os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT"):
        execution = EXECUTOR.execute_exact_presentation_pair(
            resolved, "z3-presentation-b", "z3-presentation-a",
            "braided_fusion_category")
        exercise_evidence_assembly(execution, resolved)
        exercise_evidence_assembly(execution, ambient)
        assert third_ref["artifact_id"] not in execution.artifact_ids
        assert third_receipt["receipt_id"] not in execution.artifact_ids
        assert resolved.manifest_reference()["artifact_id"] not in execution.artifact_ids
        receipt = execution.receipt
        RECEIPT.validate_scoped(receipt)
        body = receipt["body"]
        assert body["verification_scope"] == "exact_presentation_pair"
        assert body["outcome"] == "PROVED"
        assert body["parent_receipt_ids"] == sorted(
            receipt["receipt_id"] for receipt in parents)
        assert [
            item["cost_class"] for item in body["predicate_plan"]
        ] == ["C0_contract_bytes", "C7_identity_equivalence"]
        assert body["solver_invoked"] is False
        assert body["search_authority"] is False
        assert body["writer_authority"] is False
        kernel_reference = body["execution_trace"][1][
            "evidence_artifacts"][0]
        kernel = CI.loads_exact_json(
            execution.artifact_bytes(
                kernel_reference["artifact_id"]).decode("utf-8"))
        assert kernel["outcome"] == "EQUIVALENT"
        assert kernel["evidence"]["proved_parent_receipt_mode"] is True
        assert kernel["evidence"]["frozen_pair_id"] == pair["pair_id"]
        assert kernel["evidence"]["global_quotient_claimed"] is False
        for reference in (
                [body["subject"], body["runtime_contract"],
                 body["implementation"]] +
                body["component_closure"] +
                body["execution_trace"][0]["evidence_artifacts"] +
                body["execution_trace"][1]["evidence_artifacts"]):
            raw = execution.artifact_bytes(reference["artifact_id"])
            assert REFERENCE.build(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"]) == reference
        rejects(
            lambda: pickle.dumps(execution),
            "a serializable execution capability")
        rejects(
            lambda: copy.copy(execution),
            "a copyable execution capability")
        exact_status = "exact parent-receipt C7 kernel"
    else:
        exact_status = "structural-only runtime-unavailable control"

    print(
        "solver_verifier_equivalence_executor_test: canonical frozen pair, "
        "profile-strength boundary, exact parent dependencies, C0-to-C7 "
        "receipt, no quotient/identity/writer authority, and " +
        exact_status + " passed")


def _renamed(document):
    rename = {"1": "u", "a": "x", "b": "y"}
    result = copy.deepcopy(document)
    result["labels"] = [rename[label] for label in document["labels"]]
    result["unit"] = rename[document["unit"]]
    result["N"] = [
        [rename[a], rename[b], rename[c], multiplicity]
        for a, b, c, multiplicity in document["N"]
    ]
    result["F"] = {
        "|".join(rename[value] for value in key.split("|")): value
        for key, value in document["F"].items()
    }
    result["R"] = {
        "|".join(rename[value] for value in key.split("|")): value
        for key, value in document["R"].items()
    }
    result["ring"] = "renamed-z3-control"
    result["cat"] = "renamed-z3-control"
    return result


def _opposite_braiding(document):
    result = copy.deepcopy(document)
    for value in result["R"].values():
        value["root_index"] = 3 - value["root_index"]
    result["cat"] = "opposite-braiding-control"
    return result


def _matrix_indexed(document):
    result = copy.deepcopy(document)
    result["indexing"] = "multiplicity@v2"
    result["F"] = {
        key + "|1|1|1|1": value for key, value in result["F"].items()
    }
    result["R"] = {
        key + "|1|1": value for key, value in result["R"].items()
    }
    return result


def _n_only_nonisomorphic():
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "labels": ["1", "x"],
        "unit": "1",
        "N": [
            ["1", "1", "1", 1],
            ["1", "x", "x", 1],
            ["x", "1", "x", 1],
            ["x", "x", "1", 1],
        ],
        "F": {},
        "R": {},
        "ring": "incomplete-z2-control",
        "cat": "not-a-proved-category-control",
        "multiplicity_free": True,
        "unrecognised": [],
    }


def _z2_spec():
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "candidate-equivalence-progress-z2",
        "cat": "candidate-equivalence-progress-z2",
        "labels": ["0", "1"],
        "unit": "0",
        "N": [[str(a), str(b), str((a + b) % 2), 1]
              for a in range(2) for b in range(2)],
        "F": {"1|1|1|1|0|0": {"rat": [1, 1]}},
        "R": {"1|1|0": {"rat": [1, 1]}},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def exact_standalone_controls():
    """Qualify the retained native N-only/scalar boundary and real progress."""
    if not os.environ.get("JULIA_BIN") or not os.environ.get("JULIA_VERIFY_PROJECT"):
        raise RuntimeError("Standalone exact pair controls require the native runtime")
    raw = open(os.path.join(HERE, "fixtures", "scalar_refinement_z3_parent.spec.json"), "rb").read()
    candidate = CI.loads_exact_json(raw.decode("utf-8"))
    incomplete = copy.deepcopy(candidate)
    incomplete["R"] = {}
    invalid = _n_only_nonisomorphic()
    invalid["N"] = invalid["N"][:-1]
    invalid["ring"] = "invalid-based-ring-control"
    cases = (
        ("equivalent", _renamed(candidate), "EQUIVALENT"),
        ("distinct", _opposite_braiding(candidate), "DISTINCT"),
        ("incomplete", incomplete, "INDETERMINATE"),
        ("matrix", _matrix_indexed(candidate), "UNSUPPORTED"),
        ("n_only_nonisomorphic", _n_only_nonisomorphic(), "DISTINCT"),
        ("invalid_based_ring", invalid, "INPUT_INVALID"),
    )
    *_, snapshot = EXECUTOR._implementation_snapshot()
    environment = EXECUTOR.pair_environment(snapshot)
    runtime = EXECUTOR.RUNTIME.observe(environment,
        observation_context="candidate_equivalence_solver_process",
        operational_timeout_seconds=None, repo=EXECUTOR._REPO)
    for name, reference, outcome in cases:
        kernel = EXECUTOR._run_kernel(raw, CI.canonical_bytes(reference),
            "braided_fusion_category", runtime,
            implementation_snapshot=snapshot, environment=environment)
        EXECUTOR._validate_kernel(kernel, "braided_fusion_category")
        assert kernel["outcome"] == outcome, (name, kernel)
        if name == "n_only_nonisomorphic":
            assert kernel["proof_kind"] == "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION"
        forged = copy.deepcopy(kernel)
        forged["outcome"] = "EQUIVALENT" if outcome != "EQUIVALENT" else "INDETERMINATE"
        rejects(lambda: EXECUTOR._validate_kernel(forged, "braided_fusion_category"),
                "a proof-kind/outcome substitution")
    mismatch = copy.deepcopy(runtime)
    mismatch["body"]["thread_environment"]["julia_threads"] += 1
    kernel = EXECUTOR._run_kernel(raw, raw, "braided_fusion_category", mismatch,
        implementation_snapshot=snapshot, environment=environment)
    assert kernel["outcome"] == "INDETERMINATE"
    assert kernel["proof_kind"] == "IMPLEMENTATION_FAILURE"
    for changed, expected in (({}, "RUNTIME_UNAVAILABLE"), (environment, "RUNTIME_ATTESTATION_UNAVAILABLE")):
        kernel = EXECUTOR._run_kernel(raw, raw, "braided_fusion_category", None,
            implementation_snapshot=snapshot, environment=changed)
        assert kernel["outcome"] == "INDETERMINATE" and kernel["proof_kind"] == expected

    observations = []
    run = subprocess.run
    def capture(*args, **kwargs):
        completed = run(*args, **{**kwargs, "stderr": subprocess.PIPE})
        observations.append(completed.stderr)
        return completed
    with mock.patch.object(EXECUTOR.subprocess, "run", side_effect=capture):
        z2 = CI.canonical_bytes(_z2_spec())
        result = EXECUTOR._run_kernel(z2, z2, "braided_fusion_category", runtime,
            implementation_snapshot=snapshot, environment=environment)
    assert result["outcome"] == "EQUIVALENT"
    assert result["evidence"] == {
        "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
        "based_ring_isomorphism_count": 1,
        "isomorphisms_examined_before_witness": 1,
        "relabeling": {"0": "0", "1": "1"},
        "complete_coordinate_universe": True,
        "arithmetic": "EXACT_QQBAR_AND_INTEGER_LATTICE",
    }
    prefix = b"AUTOTQFT_PROGRESS "
    events = [CI.loads_exact_json(line[len(prefix):].decode("utf-8"))
              for raw_stderr in observations for line in raw_stderr.splitlines()
              if line.startswith(prefix)]
    assert events and {e["lane"] for e in events} == {"candidate_equivalence"}
    assert {e["unit_id"] for e in events} == {"candidate-profile", "reference-profile",
        "based-ring-isomorphism-search", "gauge-orbit-relabelings"}
    assert {"SCALAR_PENTAGON", "SCALAR_HEXAGON", "BASED_RING_ISOMORPHISM_SEARCH",
            "GAUGE_ORBIT_RELABELING"} <= {e["phase"] for e in events}
    for phase, count, kind in (("BASED_RING_ISOMORPHISM_SEARCH", None, "SEARCH_NODE"),
                               ("GAUGE_ORBIT_RELABELING", 1, "GAUGE_RELABELING")):
        selected = [e for e in events if e["phase"] == phase]
        assert selected[0]["state"] == "STARTED" and selected[-1]["state"] == "RETURNED"
        assert {e["unit_count"] for e in selected} == {count}
        assert {e["unit_kind"] for e in selected} == {kind}
    assert all(e[field] is False for e in events for field in
               ("scientific_authority", "execution_authority", "resume_authority", "standalone_authority"))
    assert {"prototype/jl/scientific_exact_verifier_progress.jl",
            "prototype/jl/src/CanonicalIdentity.jl"} <= set(snapshot)
    print("pair standalone controls: six full dispositions, invalid/runtime controls and real internal progress PASS")


def _exercise_progress_transport():
    observed = {}
    original_run = EXECUTOR.subprocess.run

    class Completed:
        returncode = 7

    def fake_run(argv, **kwargs):
        observed["argv"] = tuple(argv)
        observed["kwargs"] = dict(kwargs)
        return Completed()

    try:
        EXECUTOR.subprocess.run = fake_run
        kernel = EXECUTOR._matrix_run_kernel(
            b"{}", b"{}", "fusion_category", {}, b"{}",
            implementation_snapshot={
                relative: b"source"
                for relative in EXECUTOR._MATRIX_JULIA_SNAPSHOT_FILES
            },
            environment={
                "JULIA_BIN": "/operational/fake-julia",
                "JULIA_VERIFY_PROJECT": "/operational/fake-project",
            })
    finally:
        EXECUTOR.subprocess.run = original_run

    assert kernel["proof_kind"] == "RUNTIME_FAILURE"
    assert observed["kwargs"]["stdout"] is EXECUTOR.subprocess.DEVNULL
    assert observed["kwargs"]["stderr"] is None
    assert observed["kwargs"]["check"] is False
    assert observed["argv"][-1].endswith("proved-parent-pair.json")

    try:
        EXECUTOR.subprocess.run = fake_run
        experimental = EXECUTOR._matrix_run_kernel(
            b"{}", b"{}", "fusion_category", {}, b"{}",
            implementation_snapshot={
                relative: b"source"
                for relative in EXECUTOR._MATRIX_JULIA_SNAPSHOT_FILES
            },
            environment={
                "JULIA_BIN": "/operational/fake-julia",
                "JULIA_VERIFY_PROJECT": "/operational/fake-project",
            },
            coefficient_home_experiment=(
                EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT))
    finally:
        EXECUTOR.subprocess.run = original_run
    assert experimental["proof_kind"] == "RUNTIME_FAILURE"
    assert observed["argv"][-1] == (
        EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT)
    assert experimental["evidence"] == {
        "nondefault_coefficient_home_experiment": True,
        "coefficient_home_construction_requested":
            EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT,
        "coefficient_home_construction_observed": "NOT_REACHED",
        "default_coefficient_home_route_changed": False,
    }


def matrix_controls():
    _exercise_progress_transport()
    fixture = os.path.join(HERE, "fixtures", "mult_control_a4.spec.json")
    classification_fixture = os.path.join(
        HERE, "fixtures", "a4_neargroup_classification_certificate.json")
    original = json.load(open(fixture, encoding="utf-8"))
    first = copy.deepcopy(original)
    second = copy.deepcopy(original)
    first["cat"] = "a4-matrix-receipt-control-a"
    second["cat"] = "a4-matrix-receipt-control-b"
    raw_a = json.dumps(
        first, sort_keys=True, separators=(",", ":")).encode("utf-8")
    raw_b = json.dumps(
        second, sort_keys=True, separators=(",", ":")).encode("utf-8")
    _, resolved, parents = _family(raw_a, raw_b, "fusion-category-validity@v1",
        prefix="a4-matrix", schema="spec@v2", route="exact-matrix-closed-object@v1")

    execution = EXECUTOR.execute_exact_matrix_presentation_pair(
        resolved,
        "a4-matrix-presentation-b",
        "a4-matrix-presentation-a",
        "fusion_category")
    exercise_evidence_assembly(execution, resolved)
    receipt = execution.receipt
    RECEIPT.validate_scoped(receipt)
    body = receipt["body"]
    assert body["verification_scope"] == "exact_presentation_pair"
    assert body["outcome"] == "PROVED"
    assert body["parent_receipt_ids"] == sorted(
        parent["receipt_id"] for parent in parents)
    assert [
        item["cost_class"] for item in body["predicate_plan"]
    ] == ["C0_contract_bytes", "C7_identity_equivalence"]
    assert body["solver_invoked"] is False
    assert body["search_authority"] is False
    assert body["writer_authority"] is False

    kernel_reference = body["execution_trace"][1][
        "evidence_artifacts"][0]
    kernel = CI.loads_exact_json(
        execution.artifact_bytes(
            kernel_reference["artifact_id"]).decode("utf-8"))
    assert kernel["outcome"] == "EQUIVALENT"
    assert kernel["proof_kind"] == (
        "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH")
    assert kernel["evidence"]["proved_parent_receipt_mode"] is True
    assert kernel["evidence"][
        "repeated_object_verification_skipped"] is True
    assert kernel["evidence"][
        "scientific_process_runtime_attested"] is True
    assert kernel["evidence"]["global_quotient_claimed"] is False

    classification = json.load(open(classification_fixture, encoding="utf-8"))
    twisted = next(
        row["representative_spec"] for row in classification["classes"]
        if "nontrivial" in row["class_id"])
    twisted_raw = json.dumps(
        twisted, sort_keys=True, separators=(",", ":")).encode("utf-8")
    _, distinct_resolved, distinct_parents = _family(raw_a, twisted_raw, "fusion-category-validity@v1",
        prefix="a4-matrix", schema="spec@v2", route="exact-matrix-closed-object@v1")
    distinct_execution = EXECUTOR.execute_exact_matrix_presentation_pair(
        distinct_resolved,
        "a4-matrix-presentation-a",
        "a4-matrix-presentation-b",
        "fusion_category")
    exercise_evidence_assembly(distinct_execution, distinct_resolved)
    distinct_receipt = distinct_execution.receipt
    RECEIPT.validate_scoped(distinct_receipt)
    distinct_body = distinct_receipt["body"]
    assert distinct_body["outcome"] == "DISPROVED"
    assert distinct_body["parent_receipt_ids"] == sorted(
        parent["receipt_id"] for parent in distinct_parents)
    distinct_kernel_reference = distinct_body["execution_trace"][1][
        "evidence_artifacts"][0]
    distinct_kernel = CI.loads_exact_json(
        distinct_execution.artifact_bytes(
            distinct_kernel_reference["artifact_id"]).decode("utf-8"))
    assert distinct_kernel["outcome"] == "DISTINCT"
    assert distinct_kernel["proof_kind"] == (
        "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION")
    assert distinct_kernel["evidence"][
        "based_ring_isomorphism_search_exhausted"] is True
    assert len(distinct_kernel["evidence"][
        "unit_ideal_certificates"]) == 2
    assert distinct_kernel["evidence"][
        "repeated_object_verification_skipped"] is True
    assert distinct_kernel["evidence"]["global_quotient_claimed"] is False

    relative_execution = EXECUTOR.execute_exact_matrix_presentation_pair(
        distinct_resolved,
        "a4-matrix-presentation-a",
        "a4-matrix-presentation-b",
        "fusion_category",
        coefficient_home_experiment=(
            EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT))
    exercise_evidence_assembly(relative_execution, distinct_resolved)
    relative_receipt = relative_execution.receipt
    RECEIPT.validate_scoped(relative_receipt)
    relative_body = relative_receipt["body"]
    assert relative_body["outcome"] == distinct_body["outcome"]
    relative_kernel_reference = relative_body["execution_trace"][1][
        "evidence_artifacts"][0]
    relative_kernel = CI.loads_exact_json(
        relative_execution.artifact_bytes(
            relative_kernel_reference["artifact_id"]).decode("utf-8"))
    assert relative_kernel["outcome"] == distinct_kernel["outcome"]
    assert relative_kernel["proof_kind"] == distinct_kernel["proof_kind"]
    assert relative_kernel["evidence"][
        "nondefault_coefficient_home_experiment"] is True
    assert relative_kernel["evidence"][
        "coefficient_home_construction_requested"] == (
            EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT)
    assert relative_kernel["evidence"][
        "coefficient_home_construction_observed"] == (
            EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT)
    assert relative_kernel["evidence"][
        "default_coefficient_home_route_changed"] is False

    relative_pair = EXECUTOR.build_exact_presentation_pair(
        distinct_resolved,
        "a4-matrix-presentation-a",
        "a4-matrix-presentation-b",
        "fusion_category")
    relative_ordered_ids = [
        row["subject"]["artifact_id"]
        for row in relative_pair["body"]["members"]]
    relative_candidate_raw = distinct_resolved.subject_bytes(
        relative_ordered_ids[0])
    relative_reference_raw = distinct_resolved.subject_bytes(
        relative_ordered_ids[1])
    EXECUTOR.validate_matrix_kernel(
        relative_kernel, relative_pair,
        relative_candidate_raw, relative_reference_raw)
    rejects(
        lambda: EXECUTOR.validate_matrix_kernel(
            relative_kernel, relative_pair,
            relative_candidate_raw, relative_reference_raw,
            coefficient_home_experiment=None),
        "an experimental kernel as a default-route result")
    partial_experiment = copy.deepcopy(relative_kernel)
    del partial_experiment["evidence"][
        "default_coefficient_home_route_changed"]
    rejects(
        lambda: EXECUTOR.validate_matrix_kernel(
            partial_experiment, relative_pair,
            relative_candidate_raw, relative_reference_raw,
            coefficient_home_experiment=(
                EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT)),
        "partial coefficient-home experiment evidence")
    wrong_observation = copy.deepcopy(relative_kernel)
    wrong_observation["evidence"][
        "coefficient_home_construction_observed"] = "unknown-route"
    rejects(
        lambda: EXECUTOR.validate_matrix_kernel(
            wrong_observation, relative_pair,
            relative_candidate_raw, relative_reference_raw,
            coefficient_home_experiment=(
                EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT)),
        "an unregistered observed coefficient-home route")
    rejects(
        lambda: EXECUTOR.execute_exact_matrix_presentation_pair(
            distinct_resolved,
            "a4-matrix-presentation-a",
            "a4-matrix-presentation-b",
            "fusion_category",
            coefficient_home_experiment="unknown-route"),
        "an unregistered coefficient-home experiment")

    for reference in (
            [body["subject"], body["runtime_contract"],
             body["implementation"]] +
            body["component_closure"] +
            body["execution_trace"][0]["evidence_artifacts"] +
            body["execution_trace"][1]["evidence_artifacts"]):
        raw = execution.artifact_bytes(reference["artifact_id"])
        assert REFERENCE.build(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"]) == reference

    rejects(lambda: pickle.dumps(execution), "a serializable execution")
    rejects(lambda: copy.copy(execution), "a copyable execution")

    _, fusion_resolved, _ = _family(raw_a, raw_b, "fusion-category-validity@v1",
        prefix="a4-matrix", schema="spec@v2", route="exact-matrix-closed-object@v1")
    rejects(
        lambda: EXECUTOR.execute_exact_matrix_presentation_pair(
            fusion_resolved,
            "a4-matrix-presentation-a",
            "a4-matrix-presentation-b",
            "braided_fusion_category"),
        "fusion-only parents as braided parents")

    print(
        "matrix pair controls: exact frozen "
        "matrix parents, in-process runtime attestation, C0-to-C7 receipt, "
        "complete equivalent and all-isomorphism unit-ideal decisions, no "
        "repeated local validity, and no quotient/identity/writer authority "
        "passed")




def _actual_pair(parents, indexes):
    members = [dict(subject_reference=p.receipt["body"]["subject"],
        subject_bytes=p.artifact_bytes(p.receipt["body"]["subject"]["artifact_id"]),
        receipt=p.receipt) for p in parents]
    resolved = RECEIPT.SuppliedParents("fusion-category-validity@v1", members)
    selected = RECEIPT.SuppliedParents("fusion-category-validity@v1", [members[i] for i in indexes])
    keys = selected.member_ids
    assert EXECUTOR.build_exact_presentation_pair(resolved, *keys, "fusion_category") == (
        EXECUTOR.build_exact_presentation_pair(selected, *keys, "fusion_category"))
    execution = EXECUTOR.execute_exact_matrix_presentation_pair(resolved, *keys, "fusion_category")
    exercise_evidence_assembly(execution, selected)
    for member in members:
        if member["subject_reference"]["artifact_id"] not in keys:
            assert member["subject_reference"]["artifact_id"] not in execution.artifact_ids
            assert member["receipt"]["receipt_id"] not in execution.artifact_ids
    artifacts = {}
    for parent in parents:
        for key in parent.artifact_ids:
            raw = parent.artifact_bytes(key)
            assert artifacts.setdefault(key, raw) == raw
    return execution, artifacts


def _contradictory_parent(execution):
    receipt = execution.receipt
    old = next(r for r in RECEIPT.artifact_references(receipt).values() if r["artifact_schema"] == OBJECT.KERNEL_SCHEMA)
    kernel = CI.loads_canonical_document(execution.artifact_bytes(old["artifact_id"]))
    kernel["outcome"] = kernel["fusion"]["outcome"] = "DISPROVED"
    ref, raw = OBJECT.kernel_reference(kernel)
    for row in receipt["body"]["execution_trace"]:
        row["evidence_artifacts"] = [ref if r == old else r for r in row["evidence_artifacts"]]
    body = receipt["body"]
    forged = RECEIPT.build_primary(**{k:body[k] for k in (
        "subject", "proposition_profile", "verification_route_profile", "runtime_contract",
        "implementation", "component_closure", "predicate_plan", "execution_trace", "outcome")})
    artifacts = {key:execution.artifact_bytes(key) for key in execution.artifact_ids}
    artifacts[ref["artifact_id"]] = raw
    artifacts[forged["receipt_id"]] = CI.canonical_bytes(forged)
    return dict(subject=forged["body"]["subject"], parent_receipt=RECEIPT.document_reference(forged)), artifacts


def recorded_matrix_controls(record, artifacts):
    """Hash-consistent but semantically false result/replay joins must fail."""
    original = EXECUTOR.read_matrix_pair_evidence(record, artifacts)
    cases = [
        ("result", ("subjects", "candidate", "sha256"), "0"*64),
        ("result", ("subjects", "reference", "sha256"), "0"*64),
        ("replay", ("proposal_terminal_replay_valid",), False),
        ("replay", ("proof_replay", "implementation_independent"), True),
        ("replay", ("proof_replay", "repeated_object_verification_skipped"), 1),
        ("replay", ("proof_replay", "unit_fixing_based_ring_isomorphism_count_recomputed"), True),
        ("replay", ("proof_replay", "closed_object_proposition_consumed_from_parent_receipts"), "not-proved"),
        ("replay", ("authority", "category_identity"), True),
    ]
    cases.extend(("replay", ("bindings", key, "sha256"), "0"*64)
        for key in ("candidate", "reference", "serialized_result", "proved_parent_pair"))
    with mock.patch.object(subprocess, "run", side_effect=AssertionError("recorded read ran algebra")), \
            mock.patch.object(OBJECT, "_implementation_snapshot", side_effect=AssertionError("current-source lock")):
        for kind, path, value in cases:
            document = copy.deepcopy(original[kind])
            target = document
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
            raw = CI.canonical_bytes(document)
            ref = REFERENCE.build("matrix-join-negative-"+hashlib.sha256(raw).hexdigest(),
                record[kind]["artifact_schema"], raw)
            changed = {**record, kind:ref}
            changed_artifacts = {**artifacts, ref["artifact_id"]:raw}
            rejects(lambda: EXECUTOR.read_matrix_pair_evidence(changed, changed_artifacts), "changed exact pair/replay proposition")
        rejects(lambda: EXECUTOR.read_matrix_pair_evidence({k:v for k,v in record.items() if k != "result"}, artifacts), "missing pair result")
        # Pair claims still bind their actual endpoints and positive profile.
        for mutation in (
                lambda body: body["members"][0].__setitem__("subject", body["members"][1]["subject"]),
                lambda body: body.__setitem__("member_proposition_profile", "braided-fusion-category-validity@v1")):
            pair = _remint_pair(original["pair"], mutation)
            pair_raw = CI.canonical_bytes(pair)
            pair_ref = REFERENCE.build(pair["pair_id"], EXECUTOR.PAIR_SCHEMA, pair_raw)
            changed_artifacts = {**artifacts, pair["pair_id"]:pair_raw}
            rejects(lambda: EXECUTOR.read_matrix_pair_evidence({**record, "pair":pair_ref}, changed_artifacts), "changed pair premise")
    return len(cases)+3


def selected_partition_controls():
    """Real complete C4 parents -> C7 -> exact replay -> finite selected view."""
    certificate = CI.loads_exact_json((Path(HERE)/"fixtures/a4_neargroup_classification_certificate.json").read_text())
    base = certificate["classes"][0]["representative_spec"]
    left, right = copy.deepcopy(base), copy.deepcopy(base)
    left["cat"], right["cat"] = "a4-z5-survivor-pair-control-left", "a4-z5-survivor-pair-control-right"
    third = dict(schema="spec@v3", indexing="multiplicity@v2", ring="Z2_MATRIX_RANK_DISTINCT_CONTROL",
        cat="z2-matrix-rank-distinct-control", labels=["1", "s"], unit="1",
        N=[["1","1","1",1],["1","s","s",1],["s","1","s",1],["s","s","1",1]],
        F={"s|s|s|s|1|1|1|1|1|1":{"rat":[1,1]}}, R={}, unrecognised=[], multiplicity_free=True)
    with tempfile.TemporaryDirectory(prefix="matrix-selected-partition-") as temporary:
        parents = []
        for index, spec in enumerate((left, right, third)):
            raw = CI.canonical_bytes(spec)
            ref = REFERENCE.build("cyclic-near-group-complete-nf-sha256-"+hashlib.sha256(raw).hexdigest(),
                "complete-exact-nf-presentation@v1", raw)
            execution = OBJECT.execute_closed_presentation(ref, raw, "fusion_category")
            assert execution.receipt["body"]["outcome"] == "PROVED"
            root = Path(temporary)/str(index)
            OBJECT.persist_closed_execution(execution, root)
            parents.append(OBJECT.reopen_closed_execution(root))
        records, artifacts, original_results = [], {}, []
        for indexes in ((0,1),(0,2)):
            execution, raw = _actual_pair(parents, indexes)
            with mock.patch.object(OBJECT, "execute_closed_presentation", side_effect=AssertionError("C7 repeated C4")):
                record, complete = EXECUTOR.replay_matrix_pair_execution(execution, raw,
                    julia_bin=os.environ["JULIA_BIN"], julia_project=os.environ["JULIA_VERIFY_PROJECT"])
            opened = EXECUTOR.read_matrix_pair_evidence(record, complete)
            assert opened["result"]["outcome"] == ("EQUIVALENT" if indexes == (0,1) else "DISTINCT")
            assert opened["result"]["proof_kind"] == ("EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH"
                if indexes == (0,1) else "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION")
            assert recorded_matrix_controls(record, complete) == 15
            records.append(record)
            original_results.append(opened["result"])
            for key, value in complete.items():
                assert artifacts.setdefault(key,value) == value
        scope = [dict(subject=p.receipt["body"]["subject"],
            parent_receipt=RECEIPT.document_reference(p.receipt)) for p in parents]
        with mock.patch.object(subprocess, "run", side_effect=AssertionError("partition read ran algebra")), \
                mock.patch.object(OBJECT, "_implementation_snapshot", side_effect=AssertionError("current-source lock")):
            with mock.patch.object(OBJECT, "resolve_recorded_execution", wraps=OBJECT.resolve_recorded_execution) as reopened:
                view = EXECUTOR.plan_matrix_partition(scope, records, artifacts)
            assert reopened.call_count == 3
            assert view["plan"]["status"] == "COMPLETE" and view["selected_scope_only"] is True
            assert sorted(map(len,view["plan"]["classes"])) == [1,2]
            assert view["plan"]["selected_member_count"] == 3
            assert view["plan"]["terminal_input_pair_count"] == len(view["plan"]["required_pairs"]) == 2
            assert EXECUTOR.plan_matrix_partition(reversed(scope), reversed(records), artifacts) == view
            assert EXECUTOR.plan_matrix_partition(scope, records[:1], artifacts)["plan"]["status"] == "PAIR_REQUIRED"
            rejects(lambda: EXECUTOR.plan_matrix_partition(scope[:2], records, artifacts), "pair outside scope")
            rejects(lambda: EXECUTOR.plan_matrix_partition(scope+scope[:1], records, artifacts), "duplicate parent")
            rejects(lambda: EXECUTOR.plan_matrix_partition(scope, records+records[:1], artifacts), "duplicate pair")
            unsupported = copy.deepcopy(scope[0])
            unsupported["subject"]["artifact_schema"] = "spec@v2"
            with mock.patch.object(OBJECT, "resolve_recorded_execution", side_effect=AssertionError("unqualified profile crossed intake")):
                rejects(lambda: EXECUTOR.plan_matrix_partition([unsupported], [], artifacts), "unqualified selected subject domain")
            malformed, wrong_artifacts = _contradictory_parent(parents[0])
            rejects(lambda: EXECUTOR.plan_matrix_partition([malformed], [], wrong_artifacts), "positive receipt contradicts full parent proof")
            missing = dict(artifacts)
            kernel = next(r for r in RECEIPT.artifact_references(parents[2].receipt).values() if r["artifact_schema"] == OBJECT.KERNEL_SCHEMA)
            missing.pop(kernel["artifact_id"])
            try:
                EXECUTOR.plan_matrix_partition(scope, records[:1], missing)
            except (ValueError, KeyError):
                pass
            else:
                raise AssertionError("unselected pair endpoint escaped complete scope validation")
        # The original scientific records, not an extra identity envelope,
        # are sufficient to reproduce the exact finite view.
        packed = CI.canonical_bytes(dict(records=records, view=view))
        saved = CI.loads_canonical_document(packed)
        assert CI.canonical_bytes(EXECUTOR.plan_matrix_partition(scope, saved["records"], artifacts)) == CI.canonical_bytes(saved["view"])
    print("COMPLETE_MATRIX_SELECTED_PARTITION_PASS parents=3 classes=2 terminal_pairs=2 semantic_negatives=30", flush=True)
    return dict(presentations=[left,right,third], pair_results=original_results, view=view)


def main():
    supplied_parent_controls()
    scalar_controls()
    matrix_controls()


if __name__ == "__main__":
    if sys.argv[1:] == ["--standalone"]:
        exact_standalone_controls()
    elif sys.argv[1:] == ["--selected-partition"]:
        selected_partition_controls()
    elif sys.argv[1:]:
        raise SystemExit("usage: solver_verifier_equivalence_executor_test.py [--standalone|--selected-partition]")
    else:
        main()
