"""Read actual predecessor proofs without retaining their retired executor.

The optional corpus argument selects original primary/dependent/native proofs
captured before retirement. No test fabricates a positive mathematical verdict.
Standalone trace controls test the recorded protocol, not category mathematics.
"""

import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from itertools import product
from io import StringIO
from contextlib import redirect_stdout
from unittest.mock import patch

from autotqft.evidence import exact_json as CI, category as CATEGORY_PROOF
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import receipt as RECEIPT, closed_object as OBJECT


def rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("original proof accepted " + label)


def _failed_kernel(profile):
    kernel = dict(schema=OBJECT.CHILD_KERNEL_SCHEMA if profile is None else OBJECT.KERNEL_SCHEMA,
        indexing="UNKNOWN", outcome="IMPLEMENTATION_FAILURE",
        contract=dict(outcome="IMPLEMENTATION_FAILURE", detail="negative reader control"),
        braided=None)
    kernel["parent_binding" if profile is None else "fusion"] = None
    if profile is not None:
        kernel["categorical_profile"] = profile
    return kernel


def _kernel_reference(kernel):
    raw = CI.canonical_bytes(kernel)
    prefix = "braided-child" if kernel["schema"] == OBJECT.CHILD_KERNEL_SCHEMA else "closed-object"
    return REFERENCE.build(prefix + "-kernel-sha256-" + hashlib.sha256(raw).hexdigest(),
                           kernel["schema"], raw), raw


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
    return _kernel(execution, OBJECT.CAMPAIGN_BATCH_SCHEMA)


def kernel_trace_cases():
    """Enumerate the declared traces independently of the production walker."""
    outcomes = ("PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
                "UNRESOLVED", "UNSUPPORTED", "IMPLEMENTATION_FAILURE")
    for profile, scalar_only in (("fusion_category", False),
                                 ("braided_fusion_category", False),
                                 ("braided_fusion_category", True), (None, False)):
        dependent = profile is None
        seed = _failed_kernel(profile)
        middle = "parent_binding" if dependent else "fusion"
        valid = {(outcome, None, None, outcome) for outcome in outcomes[1:]}
        valid.update(("PROVED", outcome, None, outcome) for outcome in outcomes[1:])
        valid.update([("PROVED", "PROVED", None, "PROVED")] if profile == "fusion_category" else
                     [("PROVED", "PROVED", outcome, outcome) for outcome in outcomes])
        for contract, second, braided, outcome, indexing in product(
                (None, *outcomes), (None, *outcomes), (None, *outcomes), outcomes,
                ("UNKNOWN", "scalar@v1", "multiplicity@v2")):
            kernel = dict(seed, indexing=indexing, outcome=outcome)
            for name, stage in zip(("contract", middle, "braided"), (contract, second, braided)):
                kernel[name] = None if stage is None else {"outcome": stage, "detail": "control"}
            expected = (contract, second, braided, outcome) in valid
            expected &= contract != "PROVED" or (dependent and second != "PROVED") or indexing != "UNKNOWN"
            if scalar_only:
                expected &= indexing == ("scalar@v1" if contract == "PROVED" else "UNKNOWN")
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
            if field in ("scope", "detail"):
                assert check(missing) is missing
            else:
                rejects(lambda: check(missing), "missing " + field)
            if isinstance(value, dict):
                for bad in ({}, {"outcome": "RESOURCE_STOPPED", "detail": "control"}):
                    rejects(lambda: check(dict(kernel, **{field: bad})), "malformed stage " + field)
                changed = dict(kernel, **{field: dict(value, detail="", observation="changed")})
                assert check(changed) is changed
        observed = dict(kernel, solver_invoked=True, scope="changed diagnostic")
        assert check(observed) is observed
        rejects(lambda: check(dict(kernel, schema="other")), "changed kernel schema")
    print("KERNEL_TRACE_PASS %d complete outcome/index/route combinations" % count, flush=True)


def _rebound(receipt, **changes):
    """Adversarial original-data mutation, never a new verification result."""
    changed = dict(receipt, body=dict(receipt["body"], **changes))
    changed["receipt_id"] = "verification-receipt-sha256-" + RECEIPT._document_digest(changed["body"])
    return changed


def _retired_receipt_metadata(execution, reader):
    """Old evidence keeps its recorded bytes, not today's builder shape."""
    receipt = copy.deepcopy(execution.receipt)
    receipt["body"].update(reuse_key="verification-reuse-sha256-" + "0" * 64,
        reuse_collision_policy="sha256_address_hit_requires_exact_artifact_byte_comparison")
    receipt["receipt_id"] = "verification-receipt-sha256-" + RECEIPT._document_digest(receipt["body"])
    raw = CI.canonical_bytes(receipt)
    with patch.object(RECEIPT, "_build", side_effect=AssertionError("rebuilt saved receipt")):
        original = reader(raw, lambda ref: execution.artifact_bytes(ref["artifact_id"]))
    assert original.receipt == receipt
    assert original.artifact_bytes(receipt["receipt_id"]) == raw


def _recorded_dependent_controls(parent, execution):
    receipt = execution.receipt
    receipt_raw = CI.canonical_bytes(receipt)
    read = lambda ref: execution.artifact_bytes(ref["artifact_id"])
    with patch.object(subprocess, "Popen", side_effect=AssertionError("retained child ran a process")):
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
        changed = _rebound(receipt, parent_receipt_ids=parent_ids or body["parent_receipt_ids"],
                           execution_trace=trace)
        replacements = dict(extra or {})
        replacements[new_ref["artifact_id"]] = changed_raw
        def supplied(ref):
            return replacements[ref["artifact_id"]] if ref["artifact_id"] in replacements else read(ref)
        rejects(lambda: OBJECT.resolve_recorded_braided_child(CI.canonical_bytes(changed), supplied), label)

    references = RECEIPT.artifact_references(receipt)
    child_kernel, = [ref for ref in references.values() if ref["artifact_schema"] == OBJECT.CHILD_KERNEL_SCHEMA]
    false_kernel = _failed_kernel(None)
    if body["outcome"] != "IMPLEMENTATION_FAILURE":
        ref, changed_raw = _kernel_reference(false_kernel)
        rebound(child_kernel, ref, changed_raw, "child receipt contradicts its re-bound kernel")
    if body["outcome"] == "PROVED":
        bad_parent = _failed_kernel("fusion_category")
        ref, changed_raw = OBJECT.kernel_reference(bad_parent)
        parent_body = parent.receipt["body"]
        trace = copy.deepcopy(parent_body["execution_trace"])
        for row in trace:
            row["evidence_artifacts"] = sorted(
                [ref if r == parent_kernel else r for r in row["evidence_artifacts"]], key=lambda r:r["artifact_id"])
        contradictory = _rebound(parent.receipt, execution_trace=trace)
        old_parent = RECEIPT.document_reference(parent.receipt)
        new_parent = RECEIPT.document_reference(contradictory)
        rebound(old_parent, new_parent, CI.canonical_bytes(contradictory), "positive child over a contradictory full F proof",
            extra={ref["artifact_id"]:changed_raw}, parent_ids=[contradictory["receipt_id"]])
    for batch_ref in (ref for ref in references.values() if ref["artifact_schema"] == OBJECT.CAMPAIGN_BATCH_SCHEMA):
        for key in ("parent_sha256", "parent_receipt_sha256"):
            batch = CI.loads_canonical_document(read(batch_ref))
            batch[key] = "0"*64
            changed_raw = CI.canonical_bytes(batch)
            ref = REFERENCE.build("local-verification-campaign-batch-sha256-" + hashlib.sha256(changed_raw).hexdigest(),
                                  OBJECT.CAMPAIGN_BATCH_SCHEMA, changed_raw)
            rebound(batch_ref, ref, changed_raw, "dependent batch rebound to another " + key)


def _receiving_tamper_controls(execution):
    """Rebind changed batch bytes, so rejection must reach semantic joins."""
    old_batch = _batch_document(execution)
    def batch_reference(batch):
        raw = CI.canonical_bytes(batch)
        return REFERENCE.build("local-verification-campaign-batch-sha256-" +
            hashlib.sha256(raw).hexdigest(), OBJECT.CAMPAIGN_BATCH_SCHEMA, raw), raw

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
        receipt = _rebound(execution.receipt, execution_trace=trace)
        receipt_raw = CI.canonical_bytes(receipt)
        receive = lambda: OBJECT.resolve_recorded_execution(receipt_raw, lambda ref:
            raw if ref == reference else execution.artifact_bytes(ref["artifact_id"]))
        if rejected:
            rejects(receive, label)
        else:
            receive()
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



def _source_parent_controls(root, temporary):
    from autotqft.identity import cyclic_near_group as ORBIT
    from autotqft.search.programs import validate as VALIDATE
    parent = CATEGORY_PROOF.read(root, include_construction=False)
    payload = CATEGORY_PROOF.mathematical_inputs(parent)
    source = CATEGORY_PROOF.near_group_source(parent)
    assert source["group_orders"] == []
    assert source["a"] == payload["near_group_source"]["body"]["a"]
    proposed = Path(temporary) / "candidate.json"
    proposed.write_bytes(CI.source_bytes(payload))
    record = {"categorical_profile": "fusion_category", "artifact": "candidate.json"}
    assert VALIDATE.read_validation_input(record, {}, temporary, parent) == payload
    changed = copy.deepcopy(payload)
    changed["near_group_source"]["body"]["ansatz_key"] = "different original input"
    proposed.write_bytes(CI.source_bytes(changed))
    rejects(lambda: VALIDATE.read_validation_input(record, {}, temporary, parent),
            "another original source witness")
    view = ORBIT.inspect_source_parent(parent)
    assert view["source_orbit"] == ORBIT.source_orbit(source)
    assert view["invertible_objects"]["checks"][0]["checked_nonzero_rows"] == 5
    output = StringIO()
    with redirect_stdout(output):
        ORBIT.main(["inspect", str(root)])
    assert json.loads(output.getvalue()) == view
    unrelated = dict(parent, result=copy.deepcopy(parent["result"]))
    unrelated["result"]["body"]["execution_trace"][0]["evidence_artifacts"] = []
    rejects(lambda: CATEGORY_PROOF.near_group_source(unrelated), "NF proof without source theorem")


def original_object_controls(path):
    """Actual complete proofs, negatives and parent/source consumers, read-only."""
    original = Path(path).read_bytes()
    corpus = json.loads(original)
    cold = r"""
import json, subprocess, sys
from pathlib import Path
for name in ("autotqft.verification.category", "autotqft.backends.category_execution",
             "autotqft.completion", "autotqft.search", "autotqft.dshworker",
             "autotqft.verification.local_batch"):
    sys.modules[name] = None
def refuse(*args, **kwargs):
    raise AssertionError("original proof reader launched a process")
subprocess.Popen = refuse
from autotqft.verification import closed_object as reader
data = json.loads(Path(sys.argv[1]).read_bytes())
for proof in data["proofs"].values():
    raw = data["artifacts"][proof["receipt_id"]].encode()
    read = (reader.resolve_recorded_braided_child
            if proof["body"]["verifier_role"] == "dependent_exact" else reader.resolve_recorded_execution)
    result = read(raw, lambda ref: data["artifacts"][ref["artifact_id"]].encode())
    assert result.receipt == proof
"""
    completed = subprocess.run([sys.executable, "-B", "-c", cold, str(path)],
                               capture_output=True, timeout=30)
    assert completed.returncode == 0, completed.stderr.decode()
    artifacts = {key:value.encode("utf-8") for key,value in corpus["artifacts"].items()}
    executions = {}
    from autotqft.verification import category as CURRENT, scalar as SCALAR
    with patch.object(subprocess, "Popen", side_effect=AssertionError("original reader ran algebra")), \
            patch.object(CURRENT, "verify", side_effect=AssertionError("reader verified category")), \
            patch.object(SCALAR, "check_fusion_data", side_effect=AssertionError("reader checked F")), \
            patch.object(SCALAR, "check_braiding_data", side_effect=AssertionError("reader checked R")):
        for name, receipt in corpus["proofs"].items():
            raw = artifacts[receipt["receipt_id"]]
            assert CI.loads_canonical_document(raw) == receipt
            reader = (OBJECT.resolve_recorded_braided_child if receipt["body"]["verifier_role"] == "dependent_exact"
                      else OBJECT.resolve_recorded_execution)
            execution = reader(raw, lambda ref: artifacts[ref["artifact_id"]])
            executions[name] = execution
            assert execution.receipt == receipt
            with patch.object(RECEIPT.json, "loads", side_effect=AssertionError("display decoded receipt")):
                shown = repr(execution)
                assert len(shown) < 256
                assert type(execution).__name__ in shown
                assert str(len(execution.artifact_ids)) in shown
                assert str(execution) == shown
                assert len(repr({"original": execution})) < 300
            _retired_receipt_metadata(execution, reader)
            # Check every original artifact, including source, runtime, full F
            # parent and auxiliary inputs. No reminted result hides this damage.
            for identity in execution.artifact_ids:
                if identity == receipt["receipt_id"]:
                    rejects(lambda: reader(raw + b" ", lambda ref: artifacts[ref["artifact_id"]]),
                            "changed root bytes")
                else:
                    rejects(lambda: reader(raw, lambda ref: artifacts[ref["artifact_id"]] +
                            (b" " if ref["artifact_id"] == identity else b"")),
                            "changed original artifact")
            with tempfile.TemporaryDirectory(prefix="original-category-read-") as temporary:
                root = Path(temporary)/"original"
                CATEGORY_PROOF.persist(execution, root)
                before = {p.name:p.read_bytes() for p in root.iterdir()}
                assert CATEGORY_PROOF.reopen_receipt_archive(root).receipt == receipt
                if receipt["body"]["outcome"] == "PROVED":
                    from autotqft.realization.category_input import export_category_input
                    product = CATEGORY_PROOF.read(root)
                    expected = CI.loads_source_json(artifacts[receipt["body"]["subject"]["artifact_id"]])
                    assert CI.loads_source_json(product["complete_spec_raw"]) == expected
                    assert export_category_input(root)["complete_presentation"] == expected
                    if name == "near-group":
                        _source_parent_controls(root, temporary)
                else:
                    rejects(lambda: CATEGORY_PROOF.read(root), "negative proof as complete positive input")
                assert before == {p.name:p.read_bytes() for p in root.iterdir()}
        for parent, child in (("python-nf", "python-child-positive"), ("python-nf", "python-child-negative"),
                              ("matrix-nf", "matrix-child-positive"), ("matrix-nf", "matrix-child-negative")):
            _recorded_dependent_controls(executions[parent], executions[child])
        _receiving_tamper_controls(executions["matrix-nf"])
    assert Path(path).read_bytes() == original
    print("ORIGINAL_OBJECT_READER_PASS", len(executions), "actual proofs; all original artifacts unchanged", flush=True)


if __name__ == "__main__":
    check_kernel_traces()
    if len(sys.argv) > 1:
        original_object_controls(sys.argv[1])
