"""Complete one-shot and persistent verification controls with shared fixtures."""

import copy
import os
import pickle
import subprocess
import sys
import tempfile
from io import StringIO
from itertools import product
from unittest.mock import Mock, patch
from pathlib import Path

from autotqft.evidence import exact_json as CI
from autotqft.verification import local_batch as CHILD
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import receipt as RECEIPT
from autotqft.verification import local_batch as BATCH
from autotqft.verification import closed_object as OBJECT


HERE = os.fspath(Path(__file__).resolve().parents[2])


def rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("local verification batch accepted " + label)


def _reference(artifact_id, schema, raw):
    return REFERENCE.build(artifact_id, schema, raw)


def _rank_one(cat):
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "LOCAL_BATCH_RANK_ONE",
        "cat": cat,
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _kernel(execution, schema):
    receipt = execution.receipt
    references = {
        reference["artifact_id"]: reference
        for row in receipt["body"]["execution_trace"]
        for reference in row["evidence_artifacts"]
        if reference["artifact_schema"] == schema
    }
    assert len(references) == 1
    reference = next(iter(references.values()))
    return CI.loads_exact_json(
        execution.artifact_bytes(reference["artifact_id"]).decode("utf-8"))


def _batch_document(execution):
    return _kernel(execution, BATCH.CAMPAIGN_BATCH_SCHEMA)


def kernel_trace_cases():
    """Enumerate the declared traces independently of the production walker."""
    outcomes = ("PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
                "UNRESOLVED", "UNSUPPORTED", "IMPLEMENTATION_FAILURE")
    for profile, scalar_only in (("fusion_category", False),
                                 ("braided_fusion_category", False),
                                 ("braided_fusion_category", True), (None, False)):
        dependent = profile is None
        seed = (OBJECT.child_implementation_failure("control") if dependent else
                OBJECT.implementation_failure(profile, "control"))
        middle = "parent_binding" if dependent else "fusion"
        valid = {(outcome, None, None, outcome) for outcome in outcomes[1:]}
        valid.update(("PROVED", outcome, None, outcome) for outcome in outcomes[1:])
        valid.update([("PROVED", "PROVED", None, "PROVED")] if profile == "fusion_category" else
                     [("PROVED", "PROVED", outcome, outcome) for outcome in outcomes])
        flags = tuple(product((False, True), repeat=2)) if dependent else ((None, None),)
        for contract, second, braided, outcome, indexing, (consumed, evaluated) in product(
                (None, *outcomes), (None, *outcomes), (None, *outcomes), outcomes,
                ("UNKNOWN", "scalar@v1", "multiplicity@v2"), flags):
            kernel = dict(seed, indexing=indexing, outcome=outcome)
            for name, stage in zip(("contract", middle, "braided"), (contract, second, braided)):
                kernel[name] = None if stage is None else {"outcome": stage, "detail": "control"}
            expected = (contract, second, braided, outcome) in valid
            expected &= contract != "PROVED" or (dependent and second != "PROVED") or indexing != "UNKNOWN"
            if scalar_only:
                expected &= indexing == ("scalar@v1" if contract == "PROVED" else "UNKNOWN")
            if dependent:
                kernel.update(parent_fusion_receipt_consumed=consumed,
                              braided_child_predicate_evaluated=evaluated)
                expected &= consumed == (contract == "PROVED")
                expected &= evaluated == (contract == second == "PROVED")
            yield kernel, profile, scalar_only, expected


def check_kernel_traces():
    count, positive = 0, {}
    for kernel, profile, scalar_only, expected in kernel_trace_cases():
        check = (OBJECT.validate_braided_child_kernel if profile is None else
                 lambda value: OBJECT.validate_closed_object_kernel(value, profile, scalar_only=scalar_only))
        if expected:
            assert check(kernel) is kernel
            if kernel["outcome"] == "PROVED":
                positive[profile, scalar_only] = kernel
        else:
            rejects(lambda: check(kernel), "invalid fixed kernel trace")
        count += 1
    for (profile, scalar_only), kernel in positive.items():
        check = (OBJECT.validate_braided_child_kernel if profile is None else
                 lambda value: OBJECT.validate_closed_object_kernel(value, profile, scalar_only=scalar_only))
        for field, value in kernel.items():
            missing = dict(kernel)
            del missing[field]
            rejects(lambda: check(missing), "missing " + field)
            if type(value) is bool:
                for bad in (not value, int(value), None, "false"):
                    rejects(lambda: check(dict(kernel, **{field: bad})), "non-exact flag " + field)
            elif isinstance(value, dict):
                for bad in ({}, {"outcome": "PROVED", "detail": ""},
                            {"outcome": "RESOURCE_STOPPED", "detail": "control"},
                            dict(value, extra=True)):
                    rejects(lambda: check(dict(kernel, **{field: bad})), "malformed stage " + field)
        rejects(lambda: check(dict(kernel, extra=True)), "extra kernel authority")
        rejects(lambda: check(dict(kernel, schema="other")), "changed kernel schema")
        rejects(lambda: check(dict(kernel, scope="other")), "changed kernel scope")
    print("KERNEL_TRACE_PASS %d complete outcome/index/route/flag combinations" % count, flush=True)


def _assert_dependent_evidence(parent, execution):
    """Preserve complete standalone-child obligations on current consumers."""
    body = execution.receipt["body"]
    assert body["verifier_role"] == "dependent_exact"
    assert body["verification_scope"] == "one_closed_presentation"
    assert body["proposition_profile"] == "braided-fusion-category-validity@v1"
    assert body["parent_receipt_ids"] == [parent.receipt["receipt_id"]]
    assert [row["cost_class"] for row in body["predicate_plan"]] == [
        "C0_contract_bytes", "C0_contract_bytes", "C5_child_profile"]
    kernel = _kernel(execution, OBJECT.CHILD_KERNEL_SCHEMA)
    stages = ["parent_receipt_contract"]
    if kernel["contract"]["outcome"] == "PROVED":
        stages.append("parent_nf_binding")
    if kernel["parent_binding"] is not None and kernel["parent_binding"]["outcome"] == "PROVED":
        stages.append("braided_coherence")
    assert [row["predicate_id"] for row in body["execution_trace"]] == stages
    assert kernel["fusion_validity_recomputed"] is False
    raw = lambda ref: execution.artifact_bytes(ref["artifact_id"])
    implementation_raw = raw(body["implementation"])
    implementation = CI.loads_exact_json(implementation_raw.decode())
    references = RECEIPT.artifact_references(execution.receipt)
    kernel_ref, = [ref for ref in references.values() if ref["artifact_schema"] == OBJECT.CHILD_KERNEL_SCHEMA]
    arguments = dict(runtime=(body["runtime_contract"], raw(body["runtime_contract"])),
        implementation=(implementation, implementation_raw, body["implementation"], body["component_closure"],
                        {row["logical_name"]: raw(row["artifact"]) for row in implementation["body"]["components"]}),
        verification_route_profile=body["verification_route_profile"], fresh_process=body["fresh_process"])
    batches = [ref for ref in references.values() if ref["artifact_schema"] == BATCH.CAMPAIGN_BATCH_SCHEMA]
    if batches:
        batch_ref, = batches
        arguments["batch_evidence"] = batch_ref, raw(batch_ref)
    parent_state = OBJECT.validate_fusion_parent(parent)
    subject = body["subject"], raw(body["subject"])
    rebuild = lambda **changes: OBJECT.BraidedChildExecution.from_validated_kernel(
        parent, parent_state, subject, kernel, **(arguments | changes))
    rebuilt = rebuild()
    assert rebuilt.artifact_ids == execution.artifact_ids
    assert all(rebuilt.artifact_bytes(key) == execution.artifact_bytes(key) for key in execution.artifact_ids)
    _recorded_dependent_controls(parent, execution)
    rejects(lambda: rebuild(runtime=(body["runtime_contract"], b"{}")), "changed dependent runtime evidence")
    rejects(lambda: rebuild(batch_evidence=(kernel_ref, raw(kernel_ref))), "repeated dependent batch identity")
    rejects(lambda: rebuild(batch_evidence=(REFERENCE.build("assembly-batch", "test-batch@v1", b"{}"),
                                          b"changed")), "dependent batch bytes outside their reference")
    rejects(lambda: pickle.dumps(execution), "serializable dependent execution")
    if body["outcome"] == "PROVED":
        spec = CI.loads_exact_json(subject[1].decode())
        detail = "both hexagon equations hold"
        if spec["indexing"] == "multiplicity@v2":
            n = {tuple(row[:3]): row[3] for row in spec["N"]}
            labels = spec["labels"]
            blocks = sum(any(n.get((c, a, e), 0) * n.get((e, b, d), 0) for e in labels)
                         for a in labels for b in labels for c in labels for d in labels)
            detail = "both matrix hexagon equations hold on %d path-space blocks" % blocks
        assert kernel == {
            "schema": OBJECT.CHILD_KERNEL_SCHEMA, "scope": OBJECT.CHILD_KERNEL_SCOPE,
            "outcome": "PROVED", "indexing": spec["indexing"], "detail": detail,
            "contract": {"outcome": "PROVED", "detail":
                "exact parent receipt and complete parent/child spec@v3 bytes loaded"},
            "parent_binding": {"outcome": "PROVED", "detail":
                "child labels, unit, N, indexing, and complete F data exactly match the proved parent"},
            "braided": {"outcome": "PROVED", "detail": detail},
            "parent_fusion_receipt_consumed": True, "braided_child_predicate_evaluated": True,
            **{field: False for field in (
                "fusion_validity_recomputed", "unknown_coordinates_selected", "solver_invoked",
                "heuristic_pruning_used", "solution_family_exhaustion_computed", "equivalence_computed",
                "global_quotient_computed", "category_identity_computed", "writer_invoked")},
        }, kernel
        family = RECEIPT.SuppliedParents(body["proposition_profile"], [{
            "subject_reference": subject[0], "subject_bytes": subject[1], "receipt": execution.receipt}])
        assert family.parent_receipt(subject[0]["artifact_id"]) == execution.receipt


def _retired_receipt_metadata(execution, reader):
    """Old evidence keeps its recorded bytes, not today's builder shape."""
    receipt = copy.deepcopy(execution.receipt)
    receipt["body"].update(reuse_key="verification-reuse-sha256-" + "0" * 64,
        reuse_collision_policy="sha256_address_hit_requires_exact_artifact_byte_comparison")
    receipt["receipt_id"] = "verification-receipt-sha256-" + RECEIPT._document_digest(receipt["body"])
    raw = CI.canonical_bytes(receipt)
    with patch.object(RECEIPT, "build_primary", side_effect=AssertionError("rebuilt saved primary")), \
            patch.object(RECEIPT, "build_dependent_object_receipt", side_effect=AssertionError("rebuilt saved child")), \
            patch.object(OBJECT, "implementation_document", side_effect=AssertionError("rebuilt saved implementation")):
        original = reader(raw, lambda ref: execution.artifact_bytes(ref["artifact_id"]))
    assert original.receipt == receipt
    assert original.artifact_bytes(receipt["receipt_id"]) == raw


def _recorded_dependent_controls(parent, execution):
    receipt = execution.receipt
    receipt_raw = CI.canonical_bytes(receipt)
    read = lambda ref: execution.artifact_bytes(ref["artifact_id"])
    with patch.object(subprocess, "Popen", side_effect=AssertionError("retained child ran a process")), \
            patch.object(OBJECT, "_implementation_snapshot", side_effect=AssertionError("current primary source")), \
            patch.object(CHILD, "snapshot_implementation", side_effect=AssertionError("current child source")):
        reopened = OBJECT.resolve_recorded_braided_child(receipt_raw, read)
        _retired_receipt_metadata(execution, OBJECT.resolve_recorded_braided_child)
    assert reopened.artifact_ids == execution.artifact_ids
    assert all(reopened.artifact_bytes(key) == execution.artifact_bytes(key) for key in execution.artifact_ids)
    rejects(lambda: OBJECT.resolve_recorded_execution(receipt_raw, read), "dependent proof at a primary-only reader")
    parent_kernel, = [ref for ref in RECEIPT.artifact_references(parent.receipt).values()
                     if ref["artifact_schema"] == OBJECT.KERNEL_SCHEMA]
    def missing_parent(ref):
        if ref == parent_kernel:
            raise KeyError("missing complete F proof")
        return read(ref)
    rejects(lambda: OBJECT.resolve_recorded_braided_child(receipt_raw, missing_parent), "child without its complete F proof")

    body = receipt["body"]
    def rebound(old_ref, new_ref, changed_raw, label, *, extra=None, parent_ids=None):
        trace = copy.deepcopy(body["execution_trace"])
        for row in trace:
            row["evidence_artifacts"] = sorted(
                [new_ref if ref == old_ref else ref for ref in row["evidence_artifacts"]],
                key=lambda ref: ref["artifact_id"])
        changed = RECEIPT.build_dependent_object_receipt(
            **{key: body[key] for key in ("subject", "proposition_profile", "verification_route_profile",
                "runtime_contract", "implementation", "component_closure", "predicate_plan", "outcome", "fresh_process")},
            parent_receipt_ids=parent_ids or body["parent_receipt_ids"], execution_trace=trace)
        replacements = dict(extra or {})
        replacements[new_ref["artifact_id"]] = changed_raw
        def supplied(ref):
            return replacements[ref["artifact_id"]] if ref["artifact_id"] in replacements else read(ref)
        rejects(lambda: OBJECT.resolve_recorded_braided_child(CI.canonical_bytes(changed), supplied), label)

    references = RECEIPT.artifact_references(receipt)
    child_kernel, = [ref for ref in references.values() if ref["artifact_schema"] == OBJECT.CHILD_KERNEL_SCHEMA]
    false_kernel = OBJECT.child_implementation_failure("recorded failure cannot be presented as another outcome")
    if body["outcome"] != "IMPLEMENTATION_FAILURE":
        ref, changed_raw = OBJECT._child_kernel_reference(false_kernel)
        rebound(child_kernel, ref, changed_raw, "child receipt contradicts its re-bound kernel")
    if body["outcome"] == "PROVED":
        bad_parent = OBJECT.implementation_failure("fusion_category", "parent proof unavailable")
        ref, changed_raw = OBJECT.kernel_reference(bad_parent)
        parent_body = parent.receipt["body"]
        trace = copy.deepcopy(parent_body["execution_trace"])
        for row in trace:
            row["evidence_artifacts"] = sorted(
                [ref if r == parent_kernel else r for r in row["evidence_artifacts"]], key=lambda r:r["artifact_id"])
        contradictory = RECEIPT.build_primary(
            **{key: parent_body[key] for key in ("subject", "proposition_profile", "verification_route_profile",
                "runtime_contract", "implementation", "component_closure", "predicate_plan", "outcome")}, execution_trace=trace)
        old_parent = RECEIPT.document_reference(parent.receipt)
        new_parent = RECEIPT.document_reference(contradictory)
        rebound(old_parent, new_parent, CI.canonical_bytes(contradictory), "positive child over a contradictory full F proof",
            extra={ref["artifact_id"]:changed_raw}, parent_ids=[contradictory["receipt_id"]])
    for batch_ref in (ref for ref in references.values() if ref["artifact_schema"] == CHILD.CAMPAIGN_BATCH_SCHEMA):
        for key in ("parent_sha256", "parent_receipt_sha256"):
            batch = CI.loads_canonical_document(read(batch_ref))
            batch[key] = "0"*64
            changed_raw = CI.canonical_bytes(batch)
            ref = REFERENCE.build("local-verification-campaign-batch-sha256-" + CHILD._sha256(changed_raw),
                                  CHILD.CAMPAIGN_BATCH_SCHEMA, changed_raw)
            rebound(batch_ref, ref, changed_raw, "dependent batch rebound to another " + key)


def _scientific_signature(execution, kernel_schema):
    """Compare the entire mathematical kernel, not only verdict labels."""
    kernel = _kernel(execution, kernel_schema)
    # The established single-object/child catch blocks describe their subject
    # differently from a batch item. Check those exact diagnostic pairs; do not
    # discard details or any mathematical/accounting field from the comparison.
    if kernel["detail"] == "the item failed the exact closed-presentation contract":
        assert kernel["outcome"] == "INPUT_INVALID" and kernel["indexing"] == "UNKNOWN"
        assert kernel["contract"] == {"outcome": "INPUT_INVALID",
                                      "detail": "exact presentation contract failure"}
        subject, detail = (("subject", "exact closed-presentation contract failure")
                           if kernel_schema == OBJECT.KERNEL_SCHEMA else
                           ("parent or child", "exact parent/child presentation contract failure"))
        kernel["detail"] = "the " + subject + " failed the exact closed-presentation contract"
        kernel["contract"]["detail"] = detail
    python_zero = "R^{aa}_b = 0: a degenerate (non-invertible) braiding eigenvalue, not a braiding"
    if kernel_schema == OBJECT.CHILD_KERNEL_SCHEMA and kernel["detail"] == python_zero:
        # Exact native/Python diagnostic pair for this supplied Z3 zero-R
        # counterexample. Preserve the coordinate, full stage trace and every
        # outcome/authority field; no generic diagnostic stripping.
        assert kernel["outcome"] == "DISPROVED"
        assert kernel["braided"] == {"outcome": "DISPROVED", "detail": python_zero}
        kernel["detail"] = kernel["braided"]["detail"] = "degenerate R-symbol (a|a|b)"
    return (execution.receipt["body"]["outcome"], kernel,
            tuple((row["predicate_id"], row["outcome"])
                  for row in execution.receipt["body"]["execution_trace"]))


def _instrumented(action):
    counts = {
        "implementation_snapshot": 0,
        "snapshot_write": 0,
        "runtime_observation": 0,
        "kernel_launch": 0,
    }
    originals = {
        "implementation": BATCH.snapshot_implementation,
        "write": BATCH._write_snapshot,
        "observe": BATCH.RUNTIME.observe,
        "launch": BATCH._launch_worker,
    }

    def implementation(*args, **kwargs):
        counts["implementation_snapshot"] += 1
        return originals["implementation"](*args, **kwargs)

    def write(root, sources):
        counts["snapshot_write"] += 1
        return originals["write"](root, sources)

    def observe(*arguments, **keywords):
        counts["runtime_observation"] += 1
        return originals["observe"](*arguments, **keywords)

    def launch(arguments, *, environment):
        counts["kernel_launch"] += 1
        assert arguments[-2] == "campaign"
        assert arguments == BATCH.PROCESS.configured_julia_command(
            environment, *arguments[-3:], repo=BATCH._REPO)
        return originals["launch"](arguments, environment=environment)

    BATCH.snapshot_implementation = implementation
    BATCH._write_snapshot = write
    BATCH.RUNTIME.observe = observe
    BATCH._launch_worker = launch
    try:
        result = action()
    finally:
        BATCH.snapshot_implementation = originals["implementation"]
        BATCH._write_snapshot = originals["write"]
        BATCH.RUNTIME.observe = originals["observe"]
        BATCH._launch_worker = originals["launch"]
    assert counts == {
        "implementation_snapshot": 1,
        "snapshot_write": 1,
        "runtime_observation": 1,
        "kernel_launch": 1,
    }
    return result


def _public_roundtrip(executions):
    """Actual retained-reader acceptance, including nonpositive outcomes."""
    with tempfile.TemporaryDirectory(prefix="autotqft-primary-batch-receiving-") as temporary:
        for ordinal, execution in enumerate(executions):
            root = Path(temporary) / str(ordinal)
            OBJECT.persist_closed_execution(execution, root)
            reopened = OBJECT.reopen_closed_execution(root)
            assert reopened.receipt == execution.receipt
            assert reopened.artifact_ids == execution.artifact_ids
            for identity in execution.artifact_ids:
                assert reopened.artifact_bytes(identity) == execution.artifact_bytes(identity)


def _receiving_tamper_controls(execution):
    """Rebind changed batch bytes, so rejection must reach semantic joins."""
    old_batch = _batch_document(execution)
    def batch_reference(batch):
        raw = CI.canonical_bytes(batch)
        return REFERENCE.build("local-verification-campaign-batch-sha256-" +
            BATCH._sha256(raw), BATCH.CAMPAIGN_BATCH_SCHEMA, raw), raw

    old_reference, _ = batch_reference(old_batch)

    def changed_batch(alter, label, *, rejected=True):
        batch = copy.deepcopy(old_batch)
        alter(batch)
        reference, raw = batch_reference(batch)
        body = execution.receipt["body"]
        trace = copy.deepcopy(body["execution_trace"])
        for row in trace:
            row["evidence_artifacts"] = sorted(
                [reference if ref == old_reference else ref
                 for ref in row["evidence_artifacts"]], key=lambda ref: ref["artifact_id"])
        receipt = RECEIPT.build_primary(
            **{key: body[key] for key in (
                "subject", "proposition_profile", "verification_route_profile",
                "runtime_contract", "implementation", "component_closure",
                "predicate_plan", "outcome")}, execution_trace=trace)
        receipt_raw = CI.canonical_bytes(receipt)
        receive = lambda: OBJECT.resolve_recorded_execution(receipt_raw, lambda ref:
            raw if ref == reference else execution.artifact_bytes(ref["artifact_id"]))
        if rejected:
            rejects(receive, label)
        else:
            receive()
        store = {key: execution.artifact_bytes(key) for key in execution.artifact_ids
                 if key not in {old_reference["artifact_id"], execution.receipt["receipt_id"]}}
        store[reference["artifact_id"]] = raw
        parent = OBJECT.ClosedObjectExecution(receipt_raw, store)
        with patch.object(OBJECT, "resolve_recorded_execution", wraps=OBJECT.resolve_recorded_execution) as read:
            if rejected:
                rejects(lambda: OBJECT.validate_fusion_parent(parent), label + " used as an F parent")
            else:
                OBJECT.validate_fusion_parent(parent)
            assert read.call_count == 1

    changed_batch(lambda b: b["results"][0].update(subject_sha256="0" * 64),
            "a re-bound batch with the wrong subject digest")
    changed_batch(lambda b: b["results"][0]["kernel"]["fusion"].update(detail="changed"),
            "a re-bound batch with a different selected kernel")
    changed_batch(lambda b: b["results"][-1]["kernel"].update(outcome="PROVED"),
            "a malformed later sibling hidden behind a positive first result")
    changed_batch(lambda b: b["diagnostics"].update(fusion_presentation_evaluation_count=0),
            "changed aggregate telemetry", rejected=False)
    changed_batch(lambda b: b["diagnostics"].update(worker_runtime_binding_consumed=False),
            "changed observation metadata", rejected=False)


def _assert_subject_receipts(executions, references, route):
    runtime_ids = set()
    implementation_ids = set()
    receipt_ids = set()
    routes = (
        [route] * len(executions) if isinstance(route, str) else list(route))
    assert len(routes) == len(executions)
    for execution, reference, expected_route in zip(
            executions, references, routes):
        receipt = execution.receipt
        RECEIPT.validate_scoped(receipt)
        body = receipt["body"]
        assert body["subject"] == reference
        assert body["verification_scope"] == "one_closed_presentation"
        assert body["verification_route_profile"] == expected_route
        assert body["unknown_coordinates_selected"] is False
        assert body["solver_invoked"] is False
        assert body["writer_authority"] is False
        assert body["product_authority"] is False
        assert body["fresh_process"] is False
        runtime_ids.add(body["runtime_contract"]["artifact_id"])
        implementation_ids.add(body["implementation"]["artifact_id"])
        assert "reuse_key" not in body
        receipt_ids.add(receipt["receipt_id"])
    assert len(runtime_ids) == 1
    assert len(implementation_ids) == 1
    assert len(receipt_ids) == len(executions)


def _assert_generic_exception_poison_boundary():
    """Exercise the Julia shared-loop exception boundary directly."""
    driver = os.path.join(
        HERE, "jl", "scientific_local_verification_driver.jl")
    control = r'''
include(ARGS[1])
typed = _item_failure(
    "primary", "fusion_category",
    Verify.SpecificationInputError("typed bad input"))
@assert typed["outcome"] == "INPUT_INVALID"
unsupported = _item_failure(
    "primary", "fusion_category",
    Verify.VerifierCapabilityError("typed capability boundary"))
@assert unsupported["outcome"] == "UNSUPPORTED"
request = Dict{String,Any}(
    "mode" => "primary",
    "items" => [
        Dict{String,Any}(
            "item_id" => "poison-first",
            "subject_path" => "must-not-be-read-first",
            "categorical_profile" => "fusion_category"),
        Dict{String,Any}(
            "item_id" => "sibling-must-not-run",
            "subject_path" => "must-not-be-read-sibling",
            "categorical_profile" => "fusion_category"),
    ],
)
calls = Ref(0)
function injected_generic(
        _path, _profile, _cache, _counters; progress = nothing)
    calls[] += 1
    calls[] == 1 && _item_failure(
        "primary", "fusion_category",
        ErrorException("generic backend poison"))
    error("a sibling ran after generic backend poison")
end
threw = Ref(false)
try
    verify_batch(request; primary_evaluator = injected_generic)
catch error
    threw[] = error isa ErrorException &&
        occursin("generic backend poison", sprint(showerror, error))
end
@assert threw[]
@assert calls[] == 1
labels=["1","x"]
coefficients=Dict(("1","1","1")=>big(1),("1","x","x")=>big(1),
                  ("x","1","x")=>big(1),("x","x","1")=>big(1))
loaded=(data=(labels,"1",coefficients,nothing,nothing),)
certified=Verify._certify_based_ring_domain_loaded(loaded)
@assert certified.verdict[1]==:PROVED
saved=certified.domain.key
@assert saved==Verify._based_ring_domain_key(loaded)
for row in saved[3]
    key=row[1:3]
    haskey(coefficients,key) && @assert row[4] !== coefficients[key]
end
coefficients[("x","x","x")]=big(0)
@assert saved==Verify._based_ring_domain_key(loaded)
labels[2]="changed"
@assert saved!=Verify._based_ring_domain_key(loaded)
labels[2]="x"
coefficients[("x","x","1")]=big(2)
@assert saved!=Verify._based_ring_domain_key(loaded)
'''
    completed = subprocess.run(
        [
            os.environ["JULIA_BIN"], "--startup-file=no",
            "--history-file=no",
            "--project=" + os.environ["JULIA_VERIFY_PROJECT"],
            "-e", control, driver,
        ],
        check=False, capture_output=True, text=True)
    assert completed.returncode == 0, (completed.stdout, completed.stderr)


def check_python():
    """Complete selected F/R consumers, no native or fabricated batch evidence."""
    from unittest.mock import Mock, patch
    from autotqft.completion import representations as REP
    from autotqft.completion import scalar as COMPLETION
    from autotqft.evidence.scalar_batch_test import category_output
    scalar = OBJECT.SCALAR
    braided = REP.dihedral(3)
    fusion = dict(braided, R={})

    def item(name, spec, role):
        raw = CI.canonical_bytes(spec)
        return _reference(name, "complete-exact-n%s-presentation@v1" % role, raw), raw

    parents = [item("python-f-" + str(i), fusion, "f") for i in range(2)]
    positive = item("python-r", braided, "fr")
    with patch.object(BATCH.subprocess, "Popen") as launch:
        BATCH._launch_worker(["selected-exact-worker"], environment={})
    assert launch.call_args.kwargs["stdout"] is BATCH.subprocess.PIPE
    assert launch.call_args.kwargs["stderr"] is None
    assert launch.call_args.kwargs["stdin"] is BATCH.subprocess.PIPE
    with patch("subprocess.Popen", side_effect=AssertionError("selected batch launched native")):
        executions = BATCH.execute_primary_batch(parents, environment={})
        assert len(executions) == 2
        _public_roundtrip(executions)
        for execution in executions:
            body = execution.receipt["body"]
            _retired_receipt_metadata(execution, OBJECT.resolve_recorded_execution)
            assert body["outcome"] == "PROVED" and body["fresh_process"] is False
            assert body["verification_route_profile"] == "exact-scalar-closed-object@v1"
            assert _kernel(execution, OBJECT.KERNEL_SCHEMA)["braided"] is None
            assert not any(ref["artifact_schema"] == BATCH.CAMPAIGN_BATCH_SCHEMA
                for stage in body["execution_trace"] for ref in stage["evidence_artifacts"])
        # A typed frozen byte container is not proof authority. Every address
        # below binds its actual bytes, but the positive label contradicts the
        # complete parent kernel. C5 must refuse it without rerunning C4.
        parent = executions[0]
        kernel = _kernel(parent, OBJECT.KERNEL_SCHEMA)
        old_kernel_ref, = [ref for ref in RECEIPT.artifact_references(parent.receipt).values()
                           if ref["artifact_schema"] == OBJECT.KERNEL_SCHEMA]
        kernel.update(outcome="DISPROVED", detail="parent fusion counterexample",
                      fusion={"outcome": "DISPROVED", "detail": "parent fusion counterexample"})
        kernel_ref, kernel_raw = OBJECT.kernel_reference(kernel)
        body = parent.receipt["body"]
        trace = copy.deepcopy(body["execution_trace"])
        for stage in trace:
            stage["evidence_artifacts"] = [kernel_ref if ref == old_kernel_ref else ref
                                            for ref in stage["evidence_artifacts"]]
        receipt = RECEIPT.build_primary(**{key: body[key] for key in (
            "subject", "proposition_profile", "verification_route_profile", "runtime_contract",
            "implementation", "component_closure", "predicate_plan", "outcome")}, execution_trace=trace)
        store = {key: parent.artifact_bytes(key) for key in parent.artifact_ids
                 if key not in {parent.receipt["receipt_id"], old_kernel_ref["artifact_id"]}}
        store[kernel_ref["artifact_id"]] = kernel_raw
        forged = OBJECT.ClosedObjectExecution(CI.canonical_bytes(receipt), store)
        with patch.object(scalar, "check", side_effect=AssertionError("parent receiving repeated C4")):
            rejects(lambda: OBJECT.validate_fusion_parent(forged), "positive F label over a disproved kernel")
        bad = copy.deepcopy(braided)
        bad["R"][sorted(bad["R"])[0]] = {"rat": [0, 1]}
        changed = copy.deepcopy(braided)
        changed["F"][sorted(changed["F"])[0]] = {"rat": [2, 1]}
        zero = copy.deepcopy(braided)
        nonunit = next(label for label in braided["labels"] if label != braided["unit"])
        zero["N"].append([braided["unit"], braided["unit"], nonunit, 0])
        children = [positive, item("zero-r", bad, "fr"),
                    item("changed-f", changed, "fr"), item("explicit-zero-n", zero, "fr")]
        with patch.object(scalar, "check", side_effect=AssertionError("dependent R repeated C4")):
            verified = BATCH.execute_braided_child_batch(executions[0], children, environment={})
        assert [row.receipt["body"]["outcome"] for row in verified] == [
            "PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INVALID"]
        for row in verified:
            body = row.receipt["body"]
            assert body["parent_receipt_ids"] == [executions[0].receipt["receipt_id"]]
            assert body["fresh_process"] is False
            assert _kernel(row, OBJECT.CHILD_KERNEL_SCHEMA)["fusion_validity_recomputed"] is False
            _assert_dependent_evidence(executions[0], row)
        rejects(lambda: BATCH.execute_braided_child_presentation(object(), *positive), "non-capability F parent")
        rejects(lambda: BATCH.execute_braided_child_presentation(executions[0], positive[0], positive[1] + b"\n"),
                "dependent subject bytes outside their reference")
        # Equal N/F values do not authorize replacing the request's exact
        # parent occurrence or positive receipt. Both R quantifiers use the
        # same guard, before any child predicate/runtime observation.
        for full_domain in (False, True):
            prepared = COMPLETION.prepare_scalar_braiding(
                executions[0], full_domain=full_domain, source_mode="synthetic_regression")
            proposal = COMPLETION.complete_scalar_return(prepared, category_output(
                "braiding", [{"origin_id": "exact-parent/r", "spec": braided}]))
            proposal_id, = proposal.proposal_ids
            before = {key: proposal.artifact_bytes(key) for key in proposal.artifact_ids}
            with patch.object(OBJECT, "validate_fusion_parent", wraps=OBJECT.validate_fusion_parent) as checked, \
                    patch.object(scalar, "check", side_effect=AssertionError("request-bound R repeated C4")):
                routed = BATCH.verify_one_proposal(
                    proposal, proposal_id, parent_execution=executions[0], environment={})
                assert checked.call_count == 1
            assert _scientific_signature(routed, OBJECT.CHILD_KERNEL_SCHEMA) == (
                _scientific_signature(verified[0], OBJECT.CHILD_KERNEL_SCHEMA))
            assert routed.receipt["body"]["parent_receipt_ids"] == [executions[0].receipt["receipt_id"]]
            with patch.object(BATCH, "_python_child_kernel", side_effect=AssertionError("wrong parent ran child algebra")), \
                    patch.object(BATCH.RUNTIME, "observe", side_effect=AssertionError("wrong parent observed runtime")):
                _rejects(lambda: BATCH.verify_one_proposal(
                    proposal, proposal_id, parent_execution=executions[1], environment={}),
                    OBJECT.BraidedChildRejected, "same N/F under another requested parent occurrence")
                parent_inputs = prepared["request"]["body"]["input_artifacts"]
                other = COMPLETION.prepare_scalar_braiding(executions[1])["request"]["body"]["input_artifacts"]
                for changed_inputs in ([], list(reversed(parent_inputs)),
                        [other[0], parent_inputs[1]], [parent_inputs[0], other[1]]):
                    _rejects(lambda: BATCH.execute_braided_child_presentation(
                        executions[0], *proposal.proposal(proposal_id),
                        request_inputs=changed_inputs, environment={}),
                        OBJECT.BraidedChildRejected, "changed exact request parent fields")
            assert before == {key: proposal.artifact_bytes(key) for key in proposal.artifact_ids}
        print("EXACT_REQUEST_PARENT_PASS full Rep(D3) child; both R quantifiers; occurrence and receipt swaps refused")
        with patch.object(BATCH.sys, "stderr", Mock(write=Mock(side_effect=OSError("observer")))):
            observed = BATCH.execute_braided_child_batch(executions[0], [positive], environment={})
        assert observed[0].receipt == verified[0].receipt
        assert observed[0].artifact_ids == verified[0].artifact_ids
        assert all(observed[0].artifact_bytes(key) == verified[0].artifact_bytes(key)
                   for key in verified[0].artifact_ids)
        # A route name does not replace complete N/F versus N/F/R typing.
        from autotqft.search import scalar_attempt as ATTEMPT
        nfr_primary = OBJECT.execute_closed_presentation(*positive,
            "braided_fusion_category", environment={}, scalar_only=True)
        wrongly_typed = dict(role="fusion", proposal_ids=[positive[0]["artifact_id"]],
            all_archived_proposals_locally_verified=True,
            verification_rows=[dict(proposal_reference=positive[0], receipt=nfr_primary.receipt)])
        rejects(lambda: ATTEMPT.validate_verification_summary(wrongly_typed, "fusion"),
                "a braided primary receipt relabelled as a fusion-batch receipt")
        with patch.object(scalar, "check", side_effect=ValueError("injected predicate failure")):
            rejects(lambda: BATCH.execute_primary_batch(parents, environment={}),
                    "partial Python batch after implementation failure")

    # Selection is whole-batch, not a hidden omitted item or a partial result.
    missing = copy.deepcopy(fusion)
    del missing["F"][sorted(missing["F"])[0]]
    mixed = [parents[0], item("missing-f", missing, "f")]
    with patch.object(BATCH.LocalVerificationCampaignSession, "_state", side_effect=RuntimeError("native fallback")) as native, \
            patch.object(BATCH.LocalVerificationCampaignSession, "__init__", return_value=None), \
            patch.object(BATCH.LocalVerificationCampaignSession, "__enter__", lambda self: self), \
            patch.object(BATCH.LocalVerificationCampaignSession, "__exit__", return_value=False), \
            patch.object(BATCH, "_python_batch", side_effect=AssertionError("part of mixed batch ran")):
        rejects(lambda: BATCH.execute_primary_batch(mixed), "native fallback unavailable")
        assert len(native.call_args.args[1]) == 2
        with patch.object(scalar, "selected_presentation", return_value=None):
            rejects(lambda: CHILD.execute_braided_child_presentation(executions[0], *positive),
                    "single-child native fallback unavailable")
        assert native.call_args.args[:3] == ("braided_child", (positive,), "fusion_category")
        assert native.call_args.kwargs["parent_raw"] == parents[0][1]
    failure = Mock(receipt={"body": {"outcome": "IMPLEMENTATION_FAILURE"}})
    verify = Mock(return_value=failure)
    rejects(lambda: BATCH._python_batch(parents, "F", verify), "partial result tuple")
    assert verify.call_count == 1
    print("PYTHON_COMPLETE_BATCH_PASS full_F=true parent_bound_R=true native_fallback=true observer_inert=true")


def check_worker_cleanup():
    from autotqft.completion import scalar as COMPLETION
    for cls in (BATCH.LocalVerificationCampaignSession, COMPLETION.CausalProposalCampaignSession):
        for returncode in (None, 0, 7):
            code = ("import time; print('ready', flush=True); time.sleep(10)" if returncode is None else
                    "raise SystemExit(%d)" % returncode)
            with subprocess.Popen([sys.executable, "-c", code], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as process:
                if returncode is None:
                    assert process.stdout.readline() == "ready\n" and process.poll() is None
                else:
                    assert process.wait() == returncode
                session = object.__new__(cls)
                session._process, session._temporary = process, tempfile.TemporaryDirectory()
                temporary = session._temporary.name
                session._stderr_reader = reader = StringIO()
                session._abort()
                assert process.poll() is not None
                assert all(stream.closed for stream in (process.stdin, process.stdout, process.stderr))
                assert not Path(temporary).exists() and session._process is session._temporary is None
                if cls is COMPLETION.CausalProposalCampaignSession:
                    assert reader.closed and session._stderr_reader is None
                reader.close()
                session._abort()


def check_worker_control():
    expected = "AUTOTQFT_CAMPAIGN_RESULT request-000001"
    for invalid in ("", expected, "unexpected\n", "x" * 4096 + "\n",
                    "AUTOTQFT_CAMPAIGN_RESULT request-000002\n"):
        stream = StringIO(invalid + ("" if invalid in ("", expected) else expected + "\n"))
        session = object.__new__(BATCH.LocalVerificationCampaignSession)
        session._process = Mock(stdout=stream)
        _rejects(lambda: session._read_marker(expected), BATCH.LocalVerificationCampaignUnavailable,
                 "an invalid control prefix followed by a matching response")
        assert stream.tell() <= 1024
    stream = StringIO(expected + "\n" + "next response\n")
    session._process = Mock(stdout=stream)
    session._read_marker(expected)
    assert stream.read() == "next response\n"


def check_one_shot():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "local_batch_test: one-shot runtime "
            "unavailable; no scientific verdict")
        return

    _assert_generic_exception_poison_boundary()

    fixture = os.path.join(
        HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
    braided = CI.loads_exact_json(open(fixture, encoding="utf-8").read())
    braided["cat"] = "local-batch-z3"
    fusion = copy.deepcopy(braided)
    fusion["R"] = {}

    fusion_raw = CI.canonical_bytes(fusion)
    fusion_explicit_zero = copy.deepcopy(fusion)
    fusion_explicit_zero["N"].append(["1", "1", "a", 0])
    fusion_explicit_zero_raw = CI.canonical_bytes(fusion_explicit_zero)
    incomplete_fusion = copy.deepcopy(fusion)
    del incomplete_fusion["F"][sorted(incomplete_fusion["F"])[0]]
    incomplete_fusion_raw = CI.canonical_bytes(incomplete_fusion)
    rank_one_raw = CI.canonical_bytes(_rank_one("local-batch-rank-one"))
    malformed_raw = CI.canonical_bytes({"schema": "spec@v3"})
    primary_items = [
        (_reference(
            "local-batch-f-z3-a", "complete-exact-nf-presentation@v1",
            fusion_raw), fusion_raw),
        (_reference(
            "local-batch-f-z3-b", "complete-exact-nf-presentation@v1",
            fusion_explicit_zero_raw), fusion_explicit_zero_raw),
        (_reference(
            "local-batch-f-z3-incomplete",
            "complete-exact-nf-presentation@v1", incomplete_fusion_raw),
         incomplete_fusion_raw),
        (_reference(
            "local-batch-f-rank-one",
            "complete-exact-nf-presentation@v1", rank_one_raw),
         rank_one_raw),
        (_reference(
            "local-batch-f-malformed",
            "complete-exact-nf-presentation@v1", malformed_raw),
         malformed_raw),
    ]
    primary = _instrumented(
        lambda: BATCH.execute_primary_batch(primary_items))
    assert [row.receipt["body"]["outcome"] for row in primary] == [
        "PROVED", "PROVED", "INPUT_INCOMPLETE", "PROVED", "INPUT_INVALID"]
    _assert_subject_receipts(
        primary, [row[0] for row in primary_items],
        [BATCH.PRIMARY_ROUTE["scalar@v1"]] * 4 +
        [BATCH.PRIMARY_ROUTE["UNKNOWN"]])
    primary_batch = _batch_document(primary[0])
    assert BATCH.validate_kernel_batch(
        primary_batch, "primary", tuple(primary_items), "fusion_category") == primary_batch
    rejects(lambda: BATCH.validate_kernel_batch(
        primary_batch, "primary", tuple(primary_items), "fusion_category",
        persistent_worker=False), "a worker result relabelled as historical one-shot")
    for field in ("item_count", "result_count"):
        changed = copy.deepcopy(primary_batch)
        changed[field] = float(changed[field])
        rejects(lambda: BATCH.validate_kernel_batch(
            changed, "primary", tuple(primary_items), "fusion_category"),
            "a non-integer occurrence count")
    assert all(_batch_document(row) == primary_batch for row in primary)
    _public_roundtrip(primary)
    _receiving_tamper_controls(primary[0])
    assert primary_batch["item_ids"] == [
        reference["artifact_id"] for reference, _raw in primary_items]
    assert primary_batch["diagnostics"] == {
        **BATCH._CAMPAIGN_BOOLEAN_DIAGNOSTICS,
        "exact_n_domain_count": 2,
        "based_ring_evaluation_count": 2,
        "fusion_presentation_evaluation_count": 4,
        "braided_presentation_evaluation_count": 0,
        "parent_load_count": 0,
    }

    # A malformed row violates a shared-kernel output invariant.  It poisons
    # the whole batch; no sibling PROVED result is retained. Telemetry is not
    # a mathematical verdict or a required execution topology.
    malformed_row = copy.deepcopy(primary_batch)
    del malformed_row["results"][0]["kernel"]["outcome"]
    _rejects(lambda: BATCH.validate_kernel_batch(
        malformed_row, "primary", tuple(primary_items), "fusion_category"),
        BATCH.LocalVerificationBatchRejected, "malformed sibling as a partial batch")
    with patch.object(BATCH.LocalVerificationCampaignSession, "_write_request",
                      return_value=malformed_row):
        _rejects(lambda: BATCH.execute_primary_batch(primary_items),
                 BATCH.LocalVerificationCampaignUnavailable,
                 "a successful prefix from malformed worker output")
    bad_count = copy.deepcopy(primary_batch)
    bad_count["diagnostics"]["fusion_presentation_evaluation_count"] -= 1
    BATCH.validate_kernel_batch(bad_count, "primary", tuple(primary_items), "fusion_category")
    assert bad_count["results"] == primary_batch["results"]

    # The single-object endpoint is a scientific differential for the same
    # implementation family, not an algorithmically independent verifier.
    # Runtime/source identities differ; exact scientific stages must not.
    primary_oracles = tuple(
        OBJECT.execute_closed_presentation(
            reference, raw, "fusion_category")
        for reference, raw in primary_items)
    assert [
        _scientific_signature(row, OBJECT.KERNEL_SCHEMA)
        for row in primary] == [
        _scientific_signature(row, OBJECT.KERNEL_SCHEMA)
        for row in primary_oracles]
    assert all(
        row.receipt["body"]["verification_route_profile"] ==
            "exact-scalar-closed-object@v1"
        for row in primary_oracles[:-1])

    # Genuine multiplicity/matrix control: two separately addressed closed
    # presentations share exactly one complete N-domain C1 proof, while each
    # independently executes the full matrix C4 verifier.  The established
    # one-object endpoint remains the scientific differential oracle.
    matrix_fixture = os.path.join(
        HERE, "fixtures", "a4_neargroup_classification_certificate.json")
    matrix_certificate = CI.loads_exact_json(
        open(matrix_fixture, encoding="utf-8").read())
    matrix_spec = matrix_certificate["classes"][0]["representative_spec"]
    matrix_raw = CI.canonical_bytes(matrix_spec)
    matrix_items = [
        (_reference(
            "local-batch-f-a4-matrix-a",
            "complete-exact-nf-presentation@v1", matrix_raw), matrix_raw),
        (_reference(
            "local-batch-f-a4-matrix-b",
            "complete-exact-nf-presentation@v1", matrix_raw), matrix_raw),
    ]
    matrix_batch = _instrumented(
        lambda: BATCH.execute_primary_batch(matrix_items))
    assert [row.receipt["body"]["outcome"] for row in matrix_batch] == [
        "PROVED", "PROVED"]
    _public_roundtrip(matrix_batch)
    _assert_subject_receipts(
        matrix_batch, [row[0] for row in matrix_items],
        BATCH.PRIMARY_ROUTE["multiplicity@v2"])
    matrix_diagnostics = _batch_document(matrix_batch[0])["diagnostics"]
    assert matrix_diagnostics["exact_n_domain_count"] == 1
    assert matrix_diagnostics["based_ring_evaluation_count"] == 1
    assert matrix_diagnostics["fusion_presentation_evaluation_count"] == 2
    assert matrix_diagnostics["braided_presentation_evaluation_count"] == 0
    matrix_oracles = tuple(
        OBJECT.execute_closed_presentation(
            reference, raw, "fusion_category")
        for reference, raw in matrix_items)
    assert [
        _scientific_signature(row, OBJECT.KERNEL_SCHEMA)
        for row in matrix_batch] == [
        _scientific_signature(row, OBJECT.KERNEL_SCHEMA)
        for row in matrix_oracles]

    parent_reference = _reference(
        "local-batch-r-parent", "complete-exact-nf-presentation@v1",
        fusion_raw)
    parent = OBJECT.execute_closed_presentation(
        parent_reference, fusion_raw, "fusion_category")
    assert parent.receipt["body"]["outcome"] == "PROVED"

    braided_raw = CI.canonical_bytes(braided)
    bad_r = copy.deepcopy(braided)
    bad_r["R"][sorted(bad_r["R"])[0]] = {"rat": [0, 1]}
    bad_r_raw = CI.canonical_bytes(bad_r)
    complete_braided = _instrumented(lambda: BATCH.execute_primary_batch([
        (_reference("public-batch-full-z3", "complete-exact-nfr-presentation@v1", braided_raw), braided_raw),
        (_reference("public-batch-bad-z3", "complete-exact-nfr-presentation@v1", bad_r_raw), bad_r_raw),
    ], "braided_fusion_category"))
    assert [row.receipt["body"]["outcome"] for row in complete_braided] == ["PROVED", "DISPROVED"]
    _public_roundtrip(complete_braided)
    changed_f = copy.deepcopy(braided)
    changed_f["F"][sorted(changed_f["F"])[0]] = {"rat": [2, 1]}
    changed_f_raw = CI.canonical_bytes(changed_f)
    child_malformed_raw = CI.canonical_bytes({"schema": "spec@v3"})
    child_items = [
        (_reference(
            "local-batch-r-z3-a", "complete-exact-nfr-presentation@v1",
            braided_raw), braided_raw),
        (_reference(
            "local-batch-r-z3-b", "complete-exact-nfr-presentation@v1",
            braided_raw), braided_raw),
        (_reference(
            "local-batch-r-z3-bad-r", "complete-exact-nfr-presentation@v1",
            bad_r_raw), bad_r_raw),
        (_reference(
            "local-batch-r-z3-changed-f",
            "complete-exact-nfr-presentation@v1", changed_f_raw),
         changed_f_raw),
        (_reference(
            "local-batch-r-malformed",
            "complete-exact-nfr-presentation@v1", child_malformed_raw),
         child_malformed_raw),
    ]
    children = _instrumented(
        lambda: BATCH.execute_braided_child_batch(parent, child_items))
    assert [row.receipt["body"]["outcome"] for row in children] == [
        "PROVED", "PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INVALID"]
    _assert_subject_receipts(
        children, [row[0] for row in child_items], OBJECT.CHILD_ROUTE)
    assert all(
        row.receipt["body"]["parent_receipt_ids"] == [
            parent.receipt["receipt_id"]]
        for row in children)
    assert all(
        row.receipt["body"]["fresh_process"] is False
        for row in children)
    child_batch = _batch_document(children[0])
    assert all(_batch_document(row) == child_batch for row in children)
    assert child_batch["diagnostics"] == {
        **BATCH._CAMPAIGN_BOOLEAN_DIAGNOSTICS,
        "exact_n_domain_count": 0,
        "based_ring_evaluation_count": 0,
        "fusion_presentation_evaluation_count": 0,
        "braided_presentation_evaluation_count": 3,
        "parent_load_count": 1,
    }
    child_oracles = tuple(
        CHILD.execute_braided_child_presentation(parent, reference, raw)
        for reference, raw in child_items)
    for execution in (*children, *child_oracles):
        _assert_dependent_evidence(parent, execution)
    # A primary NF proof can contain unused R data, but such an input is not
    # the declared empty-R parent of a dependent braiding completion.
    parent_with_r = OBJECT.execute_closed_presentation(
        _reference("parent-with-r", "complete-exact-nf-presentation@v1", braided_raw),
        braided_raw, "fusion_category")
    assert parent_with_r.receipt["body"]["outcome"] == "PROVED"
    rejects(lambda: CHILD.execute_braided_child_presentation(parent_with_r, *child_items[0]),
            "NF parent carrying supplied R coordinates")
    new_child_signatures = [
        _scientific_signature(row, OBJECT.CHILD_KERNEL_SCHEMA)
        for row in children]
    old_child_signatures = [
        _scientific_signature(row, OBJECT.CHILD_KERNEL_SCHEMA)
        for row in child_oracles]
    assert new_child_signatures == old_child_signatures, (
        new_child_signatures, old_child_signatures)

    # The child boundary, unlike the primary object's existing boundary,
    # rejects noncanonical persisted JSON before any scientific process starts.
    noncanonical = braided_raw + b"\n"
    noncanonical_reference = _reference(
        "local-batch-r-noncanonical",
        "complete-exact-nfr-presentation@v1", noncanonical)
    launches = {"snapshot": 0, "runtime": 0, "kernel": 0}
    originals = (
        BATCH.snapshot_implementation,
        BATCH.RUNTIME.observe,
        BATCH._launch_worker,
    )

    def counted_snapshot(*arguments, **keywords):
        launches["snapshot"] += 1
        return originals[0](*arguments, **keywords)

    def counted_runtime(*arguments, **keywords):
        launches["runtime"] += 1
        return originals[1](*arguments, **keywords)

    def counted_kernel(*arguments, **keywords):
        launches["kernel"] += 1
        return originals[2](*arguments, **keywords)

    BATCH.snapshot_implementation = counted_snapshot
    BATCH.RUNTIME.observe = counted_runtime
    BATCH._launch_worker = counted_kernel
    try:
        rejects(
            lambda: BATCH.execute_braided_child_batch(
                parent, [(noncanonical_reference, noncanonical)]),
            "noncanonical child JSON")
    finally:
        (BATCH.snapshot_implementation, BATCH.RUNTIME.observe,
         BATCH._launch_worker) = originals
    assert launches == {"snapshot": 0, "runtime": 0, "kernel": 0}
    rejects(
        lambda: CHILD.execute_braided_child_presentation(
            parent, noncanonical_reference, noncanonical),
        "the old child oracle's noncanonical boundary")

    # Startup failure or premature death returns no partial tuple and creates
    # no manufactured item receipt. The archived producer input remains the
    # retry unit; native worker failures are not category refutations.
    with subprocess.Popen(
            [sys.executable, "-c", "raise SystemExit(137)"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as stopped:
        assert stopped.wait() == 137
        with patch.object(BATCH, "_launch_worker", return_value=stopped):
            _rejects(lambda: BATCH.execute_primary_batch(matrix_items),
                     BATCH.LocalVerificationCampaignUnavailable,
                     "premature worker death as a mathematical result")
    with patch.object(BATCH, "_launch_worker", side_effect=OSError("focused launch failure")):
        _rejects(lambda: BATCH.execute_primary_batch(matrix_items),
                 BATCH.LocalVerificationCampaignUnavailable,
                 "an unstarted worker as a mathematical result")

    print(
        "local_batch_test: disposable canonical worker; complete scalar/matrix "
        "N/F/R and parent-dependent science match single-input controls; "
        "within-batch exact-N reuse, current retained reads, adverse bindings "
        "and whole-operation failure controls PASS")


def _rejects(action, expected, label):
    try:
        action()
    except expected:
        return
    raise AssertionError("persistent verifier accepted " + label)


def _assert_campaign_receipt(execution, expected_subject, expected_mode):
    RECEIPT.validate_scoped(execution.receipt)
    body = execution.receipt["body"]
    assert "telemetry" not in CI.canonical_json(execution.receipt)
    assert body["subject"] == expected_subject
    assert body["fresh_process"] is False
    assert body["unknown_coordinates_selected"] is False
    assert body["solver_invoked"] is False
    assert body["writer_authority"] is False
    assert body["product_authority"] is False
    batch = _kernel(execution, BATCH.CAMPAIGN_BATCH_SCHEMA)
    assert batch["mode"] == expected_mode
    assert batch["scope"] == BATCH.CAMPAIGN_BATCH_SCOPE
    assert batch["item_count"] == 1
    assert batch["result_count"] == 1
    assert batch["item_ids"] == [expected_subject["artifact_id"]]
    assert all(batch[field] is False for field in BATCH._FALSE_BATCH_FIELDS)
    diagnostics = batch["diagnostics"]
    assert diagnostics["worker_runtime_binding_consumed"] is True
    assert diagnostics["shared_process_campaign_worker"] is True
    assert diagnostics["fresh_process_per_batch"] is False
    assert diagnostics["independent_replay_shared"] is False
    assert diagnostics["validated_campaign_result_completed"] is True
    implementation_reference = body["implementation"]
    implementation = CI.loads_exact_json(
        execution.artifact_bytes(
            implementation_reference["artifact_id"]).decode("utf-8"))
    implementation_body = implementation["body"]
    assert implementation_body["one_julia_process_per_worker"] is True
    assert implementation_body["runtime_observations_per_worker"] == 1
    assert implementation_body[
        "one_runtime_observation_per_verifier_context"] is False
    assert implementation_body["multiple_separately_bound_immutable_batches"] is True
    assert implementation_body["fresh_process_per_batch"] is False
    assert implementation_body["exact_n_domain_reuse_across_batches"] is False
    assert implementation_body["unexpected_backend_failure_poisons_worker"] is True
    assert implementation_body["untrusted_proposer_process_shared"] is False
    assert implementation_body["independent_replay_shared"] is False
    return batch


def _instrumented_session():
    return _instrumented(BATCH.LocalVerificationCampaignSession)


def _assert_telemetry(telemetry, *, batch_count, primary_count, child_count):
    assert set(telemetry) == {
        *BATCH._TELEMETRY_INTEGER_FIELDS, "result_outcome_counts"}
    assert all(
        type(telemetry[field]) is int and telemetry[field] >= 0
        for field in BATCH._TELEMETRY_INTEGER_FIELDS)
    assert set(telemetry["result_outcome_counts"]) == (
        RECEIPT.OUTCOMES)
    assert all(
        type(value) is int and value >= 0
        for value in telemetry["result_outcome_counts"].values())
    assert telemetry["implementation_snapshot_count"] == 1
    assert telemetry["runtime_observation_count"] == 1
    assert telemetry["runtime_attestation_process_launch_count"] == 0
    assert telemetry["runtime_attestation_file_write_count"] == 0
    assert telemetry["runtime_attestation_byte_count"] == 0
    assert telemetry["worker_process_launch_attempt_count"] == 1
    assert telemetry["worker_process_started_count"] == 1
    assert telemetry["worker_restart_count"] == 0
    assert telemetry["batch_request_count"] == batch_count
    assert telemetry["sealed_batch_count"] == batch_count
    assert telemetry["last_sealed_batch_ordinal"] == batch_count
    assert telemetry["item_request_count"] == batch_count
    assert telemetry["primary_batch_count"] == primary_count
    assert telemetry["braided_child_batch_count"] == child_count
    assert telemetry["temporary_subject_file_write_count"] == batch_count
    assert telemetry["temporary_parent_file_write_count"] == 2 * child_count
    assert telemetry["temporary_request_file_write_count"] == batch_count
    assert telemetry["temporary_result_file_read_count"] == batch_count
    assert telemetry["temporary_request_directory_cleanup_count"] == batch_count
    assert telemetry["explicit_fsync_count"] == 0
    for field in (
            "implementation_snapshot_elapsed_ns",
            "snapshot_write_elapsed_ns", "runtime_observation_elapsed_ns",
            "worker_startup_elapsed_ns", "request_transport_write_elapsed_ns",
            "batch_roundtrip_elapsed_ns", "result_transport_read_elapsed_ns",
            "request_cleanup_elapsed_ns", "snapshot_byte_count",
            "temporary_subject_byte_count",
            "temporary_request_byte_count", "temporary_result_byte_count"):
        assert telemetry[field] > 0
    if child_count:
        assert telemetry["temporary_parent_byte_count"] > 0
    else:
        assert telemetry["temporary_parent_byte_count"] == 0


def check_persistent():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "local_batch_test: persistent runtime "
            "unavailable; no scientific verdict")
        return

    fixture = os.path.join(
        HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
    braided = CI.loads_exact_json(open(fixture, encoding="utf-8").read())
    braided["cat"] = "persistent-campaign-z3"
    fusion = copy.deepcopy(braided)
    fusion["R"] = {}
    fusion_raw = CI.canonical_bytes(fusion)
    rank_one_raw = CI.canonical_bytes(dict(_rank_one("persistent-campaign-rank-one"), ring="CAMPAIGN_RANK_ONE"))
    fusion_item = (
        _reference(
            "persistent-campaign-f-z3",
            "complete-exact-nf-presentation@v1", fusion_raw),
        fusion_raw,
    )
    rank_one_item = (
        _reference(
            "persistent-campaign-f-rank-one",
            "complete-exact-nf-presentation@v1", rank_one_raw),
        rank_one_raw,
    )

    # Two immutable batches share exactly one implementation snapshot and
    # Julia process. One observation has separately bound primary and child
    # contexts. The batches do not share a C1 verdict: each
    # accounts for its own complete N and F proof.
    session = _instrumented_session()
    runtime_rows = {mode: CI.loads_exact_json(raw.decode("utf-8"))
                    for mode, raw in session._runtime_raws.items()}
    assert runtime_rows["primary"]["body"] == runtime_rows["braided_child"]["body"]
    assert runtime_rows["primary"]["observation_context"] == BATCH.PRIMARY_CONTEXT
    assert runtime_rows["braided_child"]["observation_context"] == BATCH.CHILD_CONTEXT
    assert runtime_rows["primary"]["attestation_id"] != runtime_rows["braided_child"]["attestation_id"]
    # Startup cannot authorize a batch without the actual worker's complete
    # runtime. Failure must reap the process and its temporary input staging.
    native = {key: value for key, value in runtime_rows["primary"]["body"].items()
              if key not in {"python_runtime", "resource_controls"}}
    malformed = copy.deepcopy(native)
    malformed["julia_runtime"] = "malformed"
    incompatible = copy.deepcopy(native)
    incompatible["julia_runtime"]["version"] = "9.9.9"
    for raw in (None, b"{", b"null", b"[]", CI.canonical_bytes(malformed), CI.canonical_bytes(incompatible)):
        with subprocess.Popen(
                [sys.executable, "-c", "import time; print('AUTOTQFT_CAMPAIGN_READY canonical', flush=True); time.sleep(10)"],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as failed:
            roots = []
            def unobserved(arguments, *, environment):
                root = Path(arguments[-1])
                roots.append(root)
                if raw is not None:
                    (root / "runtime-observation.json").write_bytes(raw)
                return failed
            with patch.object(BATCH, "_launch_worker", side_effect=unobserved):
                _rejects(BATCH.LocalVerificationCampaignSession,
                         BATCH.LocalVerificationCampaignUnavailable, "an unobserved worker")
            assert failed.returncode is not None
            assert failed.stdin.closed and failed.stdout.closed
            assert len(roots) == 1 and not roots[0].exists()
    assert not (
        set(OBJECT.VERIFY_ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT) &
        set(session._environment))
    primary_fusion = session.execute_primary_batch([fusion_item])
    primary_rank_one = session.execute_primary_batch([rank_one_item])
    assert [row.receipt["body"]["outcome"] for row in (
            *primary_fusion, *primary_rank_one)] == ["PROVED", "PROVED"]
    fusion_batch = _assert_campaign_receipt(
        primary_fusion[0], fusion_item[0], "primary")
    rank_one_batch = _assert_campaign_receipt(
        primary_rank_one[0], rank_one_item[0], "primary")
    original_batch_bytes = CI.canonical_bytes(rank_one_batch)
    validated = BATCH.validate_kernel_batch(
        rank_one_batch, "primary", (rank_one_item,), "fusion_category",
        persistent_worker=True)
    assert CI.canonical_bytes(validated) == original_batch_bytes
    assert CI.canonical_bytes(rank_one_batch) == original_batch_bytes
    _rejects(lambda: BATCH.validate_kernel_batch(
        rank_one_batch, "primary", (rank_one_item,), "fusion_category",
        persistent_worker=False), BATCH.LocalVerificationBatchRejected,
        "a worker result selected as historical one-shot")
    for field in ("item_count", "result_count"):
        for value in (True, 1.0):
            changed = copy.deepcopy(rank_one_batch)
            changed[field] = value
            _rejects(lambda: BATCH.validate_kernel_batch(
                changed, "primary", (rank_one_item,), "fusion_category",
                persistent_worker=True), BATCH.LocalVerificationBatchRejected,
                "a Boolean or non-integer occurrence count")
    changed = copy.deepcopy(rank_one_batch)
    del changed["results"][0]["kernel"]["outcome"]
    _rejects(lambda: BATCH.validate_kernel_batch(
        changed, "primary", (rank_one_item,), "fusion_category",
        persistent_worker=True), BATCH.LocalVerificationBatchRejected,
        "a poisoned persistent result")
    for batch in (fusion_batch, rank_one_batch):
        assert batch["diagnostics"]["exact_n_domain_count"] == 1
        assert batch["diagnostics"]["based_ring_evaluation_count"] == 1
        assert batch["diagnostics"][
            "fusion_presentation_evaluation_count"] == 1
        assert batch["diagnostics"][
            "braided_presentation_evaluation_count"] == 0
        assert batch["diagnostics"]["parent_load_count"] == 0
    assert (
        primary_fusion[0].receipt["body"]["implementation"] ==
        primary_rank_one[0].receipt["body"]["implementation"])
    assert (
        primary_fusion[0].receipt["body"]["runtime_contract"] ==
        primary_rank_one[0].receipt["body"]["runtime_contract"])
    _public_roundtrip((*primary_fusion, *primary_rank_one))
    _assert_telemetry(
        session.telemetry, batch_count=2, primary_count=2, child_count=0)
    assert session.telemetry["result_outcome_counts"]["PROVED"] == 2
    assert session.telemetry["scientific_exact_n_domain_count"] == 2
    assert session.telemetry["scientific_based_ring_evaluation_count"] == 2
    assert session.telemetry[
        "scientific_fusion_presentation_evaluation_count"] == 2
    assert session.telemetry[
        "scientific_braided_presentation_evaluation_count"] == 0
    assert session.telemetry["scientific_parent_load_count"] == 0

    # The ordinary selected Python batch is a distinct exact mathematical
    # differential; no independent-algorithm claim follows from worker reuse.
    one_shot_primary = BATCH.execute_primary_batch(
        [fusion_item, rank_one_item])
    assert [
        _scientific_signature(row, OBJECT.KERNEL_SCHEMA)
        for row in (*primary_fusion, *primary_rank_one)
    ] == [
        _scientific_signature(row, OBJECT.KERNEL_SCHEMA)
        for row in one_shot_primary
    ]

    braided_raw = CI.canonical_bytes(braided)
    bad_braided = copy.deepcopy(braided)
    bad_braided["R"][sorted(bad_braided["R"])[0]] = {"rat": [0, 1]}
    bad_braided_raw = CI.canonical_bytes(bad_braided)
    braided_item = (
        _reference(
            "persistent-campaign-r-z3",
            "complete-exact-nfr-presentation@v1", braided_raw),
        braided_raw,
    )
    bad_braided_item = (
        _reference(
            "persistent-campaign-r-z3-bad",
            "complete-exact-nfr-presentation@v1", bad_braided_raw),
        bad_braided_raw,
    )

    # The same canonical verifier worker opens the exact positive F parent
    # once per R batch and runs complete C5 for every eligible child.  It never
    # shares a process with the untrusted proposer.
    try:
        child_good = session.execute_braided_child_batch(
            primary_fusion[0], [braided_item])
        child_bad = session.execute_braided_child_batch(
            primary_fusion[0], [bad_braided_item])
        assert [row.receipt["body"]["outcome"] for row in (
                *child_good, *child_bad)] == ["PROVED", "DISPROVED"]
        assert (
            child_good[0].receipt["body"]["implementation"] ==
            primary_fusion[0].receipt["body"]["implementation"])
        assert (
            child_good[0].receipt["body"]["runtime_contract"] !=
            primary_fusion[0].receipt["body"]["runtime_contract"])
        for execution, item in zip(
                (*child_good, *child_bad),
                (braided_item, bad_braided_item)):
            child_batch = _assert_campaign_receipt(
                execution, item[0], "braided_child")
            assert child_batch["diagnostics"]["exact_n_domain_count"] == 0
            assert child_batch["diagnostics"][
                "based_ring_evaluation_count"] == 0
            assert child_batch["diagnostics"][
                "fusion_presentation_evaluation_count"] == 0
            assert child_batch["diagnostics"][
                "braided_presentation_evaluation_count"] == 1
            assert child_batch["diagnostics"]["parent_load_count"] == 1
            assert execution.receipt["body"]["parent_receipt_ids"] == [
                primary_fusion[0].receipt["receipt_id"]]
        _assert_telemetry(
            session.telemetry, batch_count=4,
            primary_count=2, child_count=2)
        assert session.telemetry["result_outcome_counts"]["PROVED"] == 3
        assert session.telemetry["result_outcome_counts"]["DISPROVED"] == 1
        assert sum(session.telemetry["result_outcome_counts"].values()) == 4
        assert session.telemetry["scientific_exact_n_domain_count"] == 2
        assert session.telemetry[
            "scientific_based_ring_evaluation_count"] == 2
        assert session.telemetry[
            "scientific_fusion_presentation_evaluation_count"] == 2
        assert session.telemetry[
            "scientific_braided_presentation_evaluation_count"] == 2
        assert session.telemetry["scientific_parent_load_count"] == 2
        one_shot_children = BATCH.execute_braided_child_batch(
            primary_fusion[0], [braided_item, bad_braided_item])
        assert [
            _scientific_signature(row, OBJECT.CHILD_KERNEL_SCHEMA)
            for row in (*child_good, *child_bad)
        ] == [
            _scientific_signature(row, OBJECT.CHILD_KERNEL_SCHEMA)
            for row in one_shot_children
        ]

        # Process declarations and cost observations do not override the
        # separately checked subject, parent and complete mathematical kernel.
        for diagnostics in ({}, {"braided_presentation_evaluation_count": True},
                            {"runtime_attestation_observation_count": 17, "note": "new progress field"}):
            observed = copy.deepcopy(child_batch)
            observed["diagnostics"] = diagnostics
            observed["writer_invoked"] = True  # metadata grants no writer authority
            BATCH.validate_kernel_batch(
                observed, "braided_child", (bad_braided_item,), "fusion_category",
                persistent_worker=True, parent_raw=fusion_raw,
                parent_receipt_raw=CI.canonical_bytes(primary_fusion[0].receipt))
            assert observed["results"] == child_batch["results"]
    except BaseException:
        session._abort()
        raise

    _rejects(
        session.__reduce__, TypeError,
        "serialization of process-local worker state")

    # A command that attempts to escape the isolated session root terminates
    # the exact worker.  The public session then poisons itself; no later
    # candidate can inherit backend state or receive a verdict.
    outside = os.path.join(
        os.path.dirname(session._root), "campaign-path-escape-control")
    malformed_command = {
        "schema": BATCH.CAMPAIGN_COMMAND_SCHEMA,
        "command": "verify",
        "request_id": "path-escape-control",
        "request_path": outside,
        "output_path": outside + "-output",
    }
    session._process.stdin.write(CI.canonical_json(malformed_command) + "\n")
    session._process.stdin.flush()
    session._process.wait()
    _rejects(
        lambda: session.execute_primary_batch([rank_one_item]),
        BATCH.LocalVerificationCampaignUnavailable,
        "reuse after unexpected worker death")
    assert session.telemetry["worker_poison_count"] == 1
    assert session.telemetry["batch_request_count"] == 4
    session.close()

    print(
        "local_batch_test: persistent "
        "canonical worker, exact C1/C4/C5 scientific differential, one "
        "verifier launch, immutable batch accounting, worker poison PASS")



def check_matrix_child():
    """Multiplicity-two dependent C5 and the separate primary public reader."""
    if not (os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT")):
        print("local_batch_test: matrix child runtime unavailable; no scientific verdict")
        return
    from autotqft.completion import representations
    spec = representations.group_representation("a4")
    assert spec["indexing"] == "multiplicity@v2" and max(row[3] for row in spec["N"]) == 2
    fusion_raw = CI.canonical_bytes(dict(spec, R={}))
    parent_item = _reference("matrix-child-a4-parent", "complete-exact-nf-presentation@v1", fusion_raw), fusion_raw
    bad_r = dict(spec, R={key: {"rat": [0, 1]} for key in spec["R"]})
    changed_f = copy.deepcopy(spec)
    changed_f["F"][next(key for key, value in spec["F"].items() if value != {"rat": [2, 1]})] = {"rat": [2, 1]}
    items = []
    for label, document in (("positive", spec), ("zero-r", bad_r), ("changed-f", changed_f)):
        raw = CI.canonical_bytes(document)
        items.append((_reference("matrix-child-" + label, "complete-exact-nfr-presentation@v1", raw), raw))
    with BATCH.LocalVerificationCampaignSession() as session:
        parent, = session.execute_primary_batch([parent_item])
        assert parent.receipt["body"]["outcome"] == "PROVED"
        before = {key: parent.artifact_bytes(key) for key in parent.artifact_ids}
        children = session.execute_braided_child_batch(parent, items)
        assert [row.receipt["body"]["outcome"] for row in children] == ["PROVED", "DISPROVED", "INPUT_INVALID"]
        assert session.telemetry["batch_request_count"] == 2
        # Public category roots consume a complete primary proof, not a child
        # receipt on its own. Qualify that distinct contract in the same worker.
        primary, = session.execute_primary_batch([items[0]], "braided_fusion_category")
        assert primary.receipt["body"]["outcome"] == "PROVED"
        assert session.telemetry["batch_request_count"] == 3
    for child in children:
        _assert_dependent_evidence(parent, child)
    diagnostics = _batch_document(children[0])["diagnostics"]
    assert diagnostics["parent_load_count"] == 1
    assert diagnostics["based_ring_evaluation_count"] == diagnostics["fusion_presentation_evaluation_count"] == 0
    assert diagnostics["braided_presentation_evaluation_count"] == 2
    assert all(parent.artifact_bytes(key) == raw for key, raw in before.items())
    from autotqft.realization import category_input, lattice_task
    from autotqft.dshworker import Worker
    with tempfile.TemporaryDirectory(prefix="matrix-primary-input-") as temporary:
        root = Path(temporary) / "proof"
        OBJECT.persist_closed_execution(primary, root)
        proof_bytes = {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}
        with patch("subprocess.Popen", side_effect=AssertionError("matrix input read launched a process")):
            exported = category_input.export_category_input(root)
        assert exported["complete_presentation"] == spec
        assert exported["presentation_summary"]["completeness"] == "complete_N_F_R"
        structure, = (row for row in exported["construction_context"]["structures"]
                      if row["role"] == "double_braiding")
        assert structure["kind"] == "matrix_braiding"
        assert structure["data"]["transparent_simple_objects"] == spec["labels"]
        assert structure["checks"][0]["predicate"] == "complete_N_R_matrix_double_braiding"
        brief = Path(temporary) / "brief.md"
        brief.write_text("Read supplied exact category structure; no physical realization is assumed.\n")
        task = Path(temporary) / "task"
        with patch("subprocess.Popen", side_effect=AssertionError("matrix task read launched a process")):
            lattice_task.prepare_lattice_task(task, category_root=root, brief=brief)
            worker = Worker(Path(temporary) / "reader", "lattice-proposal", task)
            index = exported["construction_context"]["structures"].index(structure)
            answer = worker.dispatch("lattice-proposal.read", {
                "resource": "inputs/category.json",
                "json_path": ["construction_context", "structures", index, "data"]})
        assert CI.loads_exact_json(answer["text"]) == structure["data"]
        assert all(path.read_bytes() == raw for path, raw in proof_bytes.items())
        old_view = copy.deepcopy(exported)
        old_view["construction_context"]["structures"].remove(structure)
        category_input.check_category_input(old_view, exported)
        forged = copy.deepcopy(exported)
        next(row for row in forged["construction_context"]["structures"]
             if row["role"] == "double_braiding")["data"]["transparent_simple_objects"] = []
        _rejects(lambda: category_input.check_category_input(forged, exported), ValueError,
                 "forged matrix monodromy in category input")
    print("MATRIX_DEPENDENT_PASS complete Rep(A4), positive/zero-R/changed-F, exact parent retained; no repeated C1/C4 for children; separate primary public task/worker read PASS", flush=True)


if __name__ == "__main__":
    check_kernel_traces()
    check_worker_cleanup()
    check_worker_control()
    check_python()
    print("local_batch_test: one-shot complete controls START", flush=True)
    check_one_shot()
    print("local_batch_test: persistent complete controls START", flush=True)
    check_persistent()
    check_matrix_child()
    print("local_batch_test: both complete execution contracts PASS", flush=True)
