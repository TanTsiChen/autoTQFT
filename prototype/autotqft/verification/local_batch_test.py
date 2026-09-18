"""Complete one-shot and persistent verification controls with shared fixtures."""

import copy
import os
import subprocess
import tempfile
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
    return _kernel(execution, BATCH.BATCH_SCHEMA)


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
    if kernel_schema == CHILD.CHILD_KERNEL_SCHEMA and kernel["detail"] == python_zero:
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
        "implementation": BATCH._implementation_snapshot,
        "write": BATCH._write_snapshot,
        "observe": BATCH.RUNTIME.observe,
        "launch": BATCH._launch_kernel_process,
    }

    def implementation(mode):
        counts["implementation_snapshot"] += 1
        return originals["implementation"](mode)

    def write(root, sources):
        counts["snapshot_write"] += 1
        return originals["write"](root, sources)

    def observe(*arguments, **keywords):
        counts["runtime_observation"] += 1
        return originals["observe"](*arguments, **keywords)

    def launch(arguments, *, environment):
        counts["kernel_launch"] += 1
        return originals["launch"](arguments, environment=environment)

    BATCH._implementation_snapshot = implementation
    BATCH._write_snapshot = write
    BATCH.RUNTIME.observe = observe
    BATCH._launch_kernel_process = launch
    try:
        result = action()
    finally:
        BATCH._implementation_snapshot = originals["implementation"]
        BATCH._write_snapshot = originals["write"]
        BATCH.RUNTIME.observe = originals["observe"]
        BATCH._launch_kernel_process = originals["launch"]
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
    old_reference, _ = BATCH._batch_reference(old_batch)

    def changed_batch(alter):
        batch = copy.deepcopy(old_batch)
        alter(batch)
        reference, raw = BATCH._batch_reference(batch)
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
        OBJECT.resolve_recorded_execution(receipt_raw, lambda ref:
            raw if ref == reference else execution.artifact_bytes(ref["artifact_id"]))

    rejects(lambda: changed_batch(lambda b: b["results"][0].update(subject_sha256="0" * 64)),
            "a re-bound batch with the wrong subject digest")
    rejects(lambda: changed_batch(lambda b: b["results"][0]["kernel"]["fusion"].update(detail="changed")),
            "a re-bound batch with a different selected kernel")
    rejects(lambda: changed_batch(lambda b: b["results"][-1]["kernel"].update(outcome="PROVED")),
            "a malformed later sibling hidden behind a positive first result")
    rejects(lambda: changed_batch(lambda b: b["diagnostics"].update(fusion_presentation_evaluation_count=0)),
            "a re-bound batch with incomplete aggregate evaluation")
    rejects(lambda: changed_batch(lambda b: b["diagnostics"].update(
                validated_kernel_result_completed=False, kernel_runtime_binding_validation_count=0)),
            "scientific results without a validated shared runtime")


def _assert_subject_receipts(executions, references, route):
    runtime_ids = set()
    implementation_ids = set()
    reuse_keys = set()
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
        reuse_keys.add(body["reuse_key"])
    assert len(runtime_ids) == 1
    assert len(implementation_ids) == 1
    assert len(reuse_keys) == len(executions)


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
    from solver_verifier_normal_return_batch_archive_candidate_test import category_output
    scalar = OBJECT.SCALAR
    braided = REP.dihedral(3)
    fusion = dict(braided, R={})

    def item(name, spec, role):
        raw = CI.canonical_bytes(spec)
        return _reference(name, "complete-exact-n%s-presentation@v1" % role, raw), raw

    parents = [item("python-f-" + str(i), fusion, "f") for i in range(2)]
    positive = item("python-r", braided, "fr")
    with patch("subprocess.Popen", side_effect=AssertionError("selected batch launched native")):
        executions = BATCH.execute_primary_batch(parents, environment={})
        assert len(executions) == 2
        _public_roundtrip(executions)
        for execution in executions:
            body = execution.receipt["body"]
            assert body["outcome"] == "PROVED" and body["fresh_process"] is False
            assert body["verification_route_profile"] == "exact-scalar-closed-object@v1"
            assert _kernel(execution, OBJECT.KERNEL_SCHEMA)["braided"] is None
            assert not any(ref["artifact_schema"] == BATCH.BATCH_SCHEMA
                for stage in body["execution_trace"] for ref in stage["evidence_artifacts"])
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
            assert _kernel(row, CHILD.CHILD_KERNEL_SCHEMA)["fusion_validity_recomputed"] is False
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
            with patch.object(BATCH, "validate_fusion_parent", wraps=BATCH.validate_fusion_parent) as checked, \
                    patch.object(scalar, "check", side_effect=AssertionError("request-bound R repeated C4")):
                routed = BATCH.verify_one_proposal(
                    proposal, proposal_id, parent_execution=executions[0], environment={})
                assert checked.call_count == 1
            assert _scientific_signature(routed, CHILD.CHILD_KERNEL_SCHEMA) == (
                _scientific_signature(verified[0], CHILD.CHILD_KERNEL_SCHEMA))
            assert routed.receipt["body"]["parent_receipt_ids"] == [executions[0].receipt["receipt_id"]]
            with patch.object(BATCH, "_python_child_kernel", side_effect=AssertionError("wrong parent ran child algebra")), \
                    patch.object(BATCH.RUNTIME, "observe", side_effect=AssertionError("wrong parent observed runtime")):
                _rejects(lambda: BATCH.verify_one_proposal(
                    proposal, proposal_id, parent_execution=executions[1], environment={}),
                    BATCH.BraidedChildRejected, "same N/F under another requested parent occurrence")
                parent_inputs = prepared["request"]["body"]["input_artifacts"]
                other = COMPLETION.prepare_scalar_braiding(executions[1])["request"]["body"]["input_artifacts"]
                for changed_inputs in ([], list(reversed(parent_inputs)),
                        [other[0], parent_inputs[1]], [parent_inputs[0], other[1]]):
                    _rejects(lambda: BATCH.execute_braided_child_presentation(
                        executions[0], *proposal.proposal(proposal_id),
                        request_inputs=changed_inputs, environment={}),
                        BATCH.BraidedChildRejected, "changed exact request parent fields")
            assert before == {key: proposal.artifact_bytes(key) for key in proposal.artifact_ids}
        print("EXACT_REQUEST_PARENT_PASS full Rep(D3) child; both R quantifiers; occurrence and receipt swaps refused")
        with patch.object(BATCH.sys, "stderr", Mock(write=Mock(side_effect=OSError("observer")))):
            observed = BATCH.execute_braided_child_batch(executions[0], [positive], environment={})
        assert observed[0].receipt == verified[0].receipt
        assert observed[0].artifact_ids == verified[0].artifact_ids
        assert all(observed[0].artifact_bytes(key) == verified[0].artifact_bytes(key)
                   for key in verified[0].artifact_ids)
        # A route name does not replace complete N/F versus N/F/R typing.
        import solver_verifier_causal_category_attempt as ATTEMPT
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
    with patch.object(BATCH, "_common_execution_state", side_effect=RuntimeError("native fallback")) as native, \
            patch.object(BATCH, "_python_batch", side_effect=AssertionError("part of mixed batch ran")):
        rejects(lambda: BATCH.execute_primary_batch(mixed), "native fallback unavailable")
        assert len(native.call_args.args[1]) == 2
        with patch.object(scalar, "selected_presentation", return_value=None):
            rejects(lambda: CHILD.execute_braided_child_presentation(executions[0], *positive),
                    "single-child native fallback unavailable")
        assert native.call_args.args[:3] == ("braided_child", (positive,), "fusion_category")
        assert native.call_args.kwargs["parent"]["raw"] == parents[0][1]
    failure = Mock(receipt={"body": {"outcome": "IMPLEMENTATION_FAILURE"}})
    verify = Mock(return_value=failure)
    rejects(lambda: BATCH._python_batch(parents, "F", verify), "partial result tuple")
    assert verify.call_count == 1
    print("PYTHON_COMPLETE_BATCH_PASS full_F=true parent_bound_R=true native_fallback=true observer_inert=true")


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
        persistent_worker=True), "a one-shot result selected as persistent")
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
        "kernel_process_launch_attempt_count": 1,
        "kernel_process_started_count": 1,
        "runtime_attestation_observation_count": 1,
        "kernel_runtime_binding_validation_count": 1,
        "exact_n_domain_count": 2,
        "based_ring_evaluation_count": 2,
        "fusion_presentation_evaluation_count": 4,
        "braided_presentation_evaluation_count": 0,
        "parent_load_count": 0,
        "shared_process_local_batch": True,
        "fresh_process_per_item": False,
        "independent_replay_shared": False,
        "validated_kernel_result_completed": True,
    }

    # A malformed row violates a shared-kernel output invariant.  It poisons
    # the whole batch; no sibling PROVED result is retained.  Aggregate and
    # per-item evaluation-accounting disagreement has the same disposition.
    malformed_row = copy.deepcopy(primary_batch)
    del malformed_row["results"][0]["kernel"]["outcome"]
    poisoned = BATCH.validate_kernel_batch(
        malformed_row, "primary", tuple(primary_items), "fusion_category")
    assert [row["kernel"]["outcome"] for row in poisoned["results"]] == [
        "IMPLEMENTATION_FAILURE"] * len(primary_items)
    assert poisoned["diagnostics"][
        "validated_kernel_result_completed"] is False
    assert all(
        not any(row["evaluation"].values()) for row in poisoned["results"])
    original_run_kernel = BATCH._run_kernel
    BATCH._run_kernel = (
        lambda *_arguments, **_keywords: copy.deepcopy(malformed_row))
    try:
        poisoned_executions = BATCH.execute_primary_batch(primary_items)
    finally:
        BATCH._run_kernel = original_run_kernel
    assert len(poisoned_executions) == len(primary_items)
    assert [
        row.receipt["body"]["outcome"]
        for row in poisoned_executions] == [
            "IMPLEMENTATION_FAILURE"] * len(primary_items)
    assert all(
        row.receipt["body"]["outcome"] != "PROVED"
        for row in poisoned_executions)
    assert _batch_document(poisoned_executions[0])["diagnostics"][
        "validated_kernel_result_completed"] is False
    _public_roundtrip(poisoned_executions)
    unauthenticated = copy.deepcopy(primary_batch)
    unauthenticated["diagnostics"].update(
        validated_kernel_result_completed=False, kernel_runtime_binding_validation_count=0)
    poisoned_unbound = BATCH.validate_kernel_batch(
        unauthenticated, "primary", tuple(primary_items), "fusion_category")
    assert all(row["kernel"]["outcome"] == "IMPLEMENTATION_FAILURE"
               for row in poisoned_unbound["results"])
    bad_count = copy.deepcopy(primary_batch)
    bad_count["diagnostics"][
        "fusion_presentation_evaluation_count"] -= 1
    poisoned_count = BATCH.validate_kernel_batch(
        bad_count, "primary", tuple(primary_items), "fusion_category")
    assert [
        row["kernel"]["outcome"]
        for row in poisoned_count["results"]] == [
            "IMPLEMENTATION_FAILURE"] * len(primary_items)

    # The old single-object endpoint stays an independent focused oracle for
    # this same implementation family.  Runtime/source identities differ by
    # design; exact scientific stages and outcomes must not.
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
        children, [row[0] for row in child_items], BATCH.CHILD_ROUTE)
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
        "kernel_process_launch_attempt_count": 1,
        "kernel_process_started_count": 1,
        "runtime_attestation_observation_count": 1,
        "kernel_runtime_binding_validation_count": 1,
        "exact_n_domain_count": 0,
        "based_ring_evaluation_count": 0,
        "fusion_presentation_evaluation_count": 0,
        "braided_presentation_evaluation_count": 3,
        "parent_load_count": 1,
        "shared_process_local_batch": True,
        "fresh_process_per_item": False,
        "independent_replay_shared": False,
        "validated_kernel_result_completed": True,
    }
    child_oracles = tuple(
        CHILD.execute_braided_child_presentation(parent, reference, raw)
        for reference, raw in child_items)
    new_child_signatures = [
        _scientific_signature(row, CHILD.CHILD_KERNEL_SCHEMA)
        for row in children]
    old_child_signatures = [
        _scientific_signature(row, CHILD.CHILD_KERNEL_SCHEMA)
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
        BATCH._implementation_snapshot,
        BATCH.RUNTIME.observe,
        BATCH._launch_kernel_process,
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

    BATCH._implementation_snapshot = counted_snapshot
    BATCH.RUNTIME.observe = counted_runtime
    BATCH._launch_kernel_process = counted_kernel
    try:
        rejects(
            lambda: BATCH.execute_braided_child_batch(
                parent, [(noncanonical_reference, noncanonical)]),
            "noncanonical child JSON")
    finally:
        (BATCH._implementation_snapshot, BATCH.RUNTIME.observe,
         BATCH._launch_kernel_process) = originals
    assert launches == {"snapshot": 0, "runtime": 0, "kernel": 0}
    rejects(
        lambda: CHILD.execute_braided_child_presentation(
            parent, noncanonical_reference, noncanonical),
        "the old child oracle's noncanonical boundary")

    # A started kernel process that stops without an output produces one
    # item-scoped non-verdict receipt per input.  It never becomes DISPROVED
    # and never drops a sibling from the returned accounting.
    original_launch = BATCH._launch_kernel_process

    class Stopped:
        returncode = 137

    BATCH._launch_kernel_process = (
        lambda _arguments, *, environment: Stopped())
    try:
        # Genuine multiplicity inputs still require the native process.
        # A failed unused backend must not stop qualified Python scalar work.
        stopped = BATCH.execute_primary_batch(matrix_items)
    finally:
        BATCH._launch_kernel_process = original_launch
    assert len(stopped) == 2
    assert [row.receipt["body"]["outcome"] for row in stopped] == [
        "IMPLEMENTATION_FAILURE", "IMPLEMENTATION_FAILURE"]
    stopped_batch = _batch_document(stopped[0])
    assert stopped_batch["diagnostics"][
        "validated_kernel_result_completed"] is False
    assert stopped_batch["diagnostics"][
        "kernel_process_launch_attempt_count"] == 1
    assert stopped_batch["diagnostics"]["kernel_process_started_count"] == 1
    assert all(
        row.receipt["body"]["outcome"] != "DISPROVED" for row in stopped)
    _public_roundtrip(stopped)

    def could_not_start(_arguments, *, environment):
        del environment
        raise OSError("focused launch failure")

    BATCH._launch_kernel_process = could_not_start
    try:
        unstarted = BATCH.execute_primary_batch(matrix_items)
    finally:
        BATCH._launch_kernel_process = original_launch
    assert len(unstarted) == 2
    assert [row.receipt["body"]["outcome"] for row in unstarted] == [
        "IMPLEMENTATION_FAILURE", "IMPLEMENTATION_FAILURE"]
    unstarted_batch = _batch_document(unstarted[0])
    assert unstarted_batch["diagnostics"][
        "kernel_process_launch_attempt_count"] == 1
    assert unstarted_batch["diagnostics"][
        "kernel_process_started_count"] == 0
    assert unstarted_batch["diagnostics"][
        "validated_kernel_result_completed"] is False
    _public_roundtrip(unstarted)

    print(
        "local_batch_test: one snapshot, one "
        "runtime observation, and one kernel launch serve each immutable "
        "multi-item F/R batch; exact N-domain C1 is reused only under the "
        "complete canonical coefficient-function key (including sparse vs "
        "explicit-zero N storage), every surviving scalar or matrix F and "
        "every R presentation keeps its full C4/C5 scientific checks and "
        "subject-bound receipt, bad "
        "items are isolated, duplicate exact bytes remain separately bound "
        "when separately addressed, old single-object scientific signatures "
        "match, noncanonical child bytes fail before launch, generic backend "
        "or malformed shared-output failures poison every sibling, and "
        "process launch failures/stops remain distinguished complete-"
        "accounting non-verdicts")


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
    counts = {
        "implementation_snapshot": 0,
        "snapshot_write": 0,
        "runtime_observation": 0,
        "worker_launch": 0,
    }
    originals = {
        "implementation": BATCH._implementation_snapshot,
        "write": BATCH._write_snapshot,
        "observe": BATCH.RUNTIME.observe,
        "launch": BATCH._launch_worker,
    }

    def implementation():
        counts["implementation_snapshot"] += 1
        return originals["implementation"]()

    def write(root, sources):
        counts["snapshot_write"] += 1
        return originals["write"](root, sources)

    def observe(*arguments, **keywords):
        counts["runtime_observation"] += 1
        return originals["observe"](*arguments, **keywords)

    def launch(arguments, *, environment):
        counts["worker_launch"] += 1
        assert arguments[-4] == "campaign"
        assert arguments == BATCH.PROCESS.configured_julia_command(
            environment, *arguments[-5:], repo=BATCH._REPO)
        return originals["launch"](arguments, environment=environment)

    BATCH._implementation_snapshot = implementation
    BATCH._write_snapshot = write
    BATCH.RUNTIME.observe = observe
    BATCH._launch_worker = launch
    try:
        session = BATCH.LocalVerificationCampaignSession()
    finally:
        BATCH._implementation_snapshot = originals["implementation"]
        BATCH._write_snapshot = originals["write"]
        BATCH.RUNTIME.observe = originals["observe"]
        BATCH._launch_worker = originals["launch"]
    assert counts == {
        "implementation_snapshot": 1,
        "snapshot_write": 1,
        "runtime_observation": 1,
        "worker_launch": 1,
    }
    return session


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
    assert telemetry["runtime_attestation_process_launch_count"] == 1
    assert telemetry["runtime_attestation_file_write_count"] == 2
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
            "runtime_attestation_byte_count", "temporary_subject_byte_count",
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
        rank_one_batch, "primary", (rank_one_item,), "fusion_category"),
        BATCH.LocalVerificationBatchRejected,
        "a persistent result selected as one-shot")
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

    # The current one-shot implementation is the development differential.
    # Only the execution topology differs; scientific stage outcomes and the
    # complete predicate trace are identical.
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
            _scientific_signature(row, CHILD.CHILD_KERNEL_SCHEMA)
            for row in (*child_good, *child_bad)
        ] == [
            _scientific_signature(row, CHILD.CHILD_KERNEL_SCHEMA)
            for row in one_shot_children
        ]

        # Stored worker output remains independently validated on the Python
        # side.  Self-consistent false-authority or count-type mutations fail.
        changed_authority = copy.deepcopy(child_batch)
        changed_authority["writer_invoked"] = True
        _rejects(
            lambda: BATCH.validate_kernel_batch(
                changed_authority, "braided_child", (bad_braided_item,),
                "fusion_category", persistent_worker=True,
                parent_raw=fusion_raw,
                parent_receipt_raw=CI.canonical_bytes(
                    primary_fusion[0].receipt)),
            BATCH.LocalVerificationBatchRejected,
            "a writer-authority escalation")
        changed_count = copy.deepcopy(child_batch)
        changed_count["diagnostics"][
            "braided_presentation_evaluation_count"] = True
        _rejects(
            lambda: BATCH.validate_kernel_batch(
                changed_count, "braided_child", (bad_braided_item,),
                "fusion_category", persistent_worker=True,
                parent_raw=fusion_raw,
                parent_receipt_raw=CI.canonical_bytes(
                    primary_fusion[0].receipt)),
            BATCH.LocalVerificationBatchRejected,
            "a Boolean scientific count")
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



if __name__ == "__main__":
    check_python()
    print("local_batch_test: one-shot complete controls START", flush=True)
    check_one_shot()
    print("local_batch_test: persistent complete controls START", flush=True)
    check_persistent()
    print("local_batch_test: both complete execution contracts PASS", flush=True)
