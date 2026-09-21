"""Exact genuine-multiplicity control for the typed object executor."""

import copy
import os
from pathlib import Path
import subprocess
import tempfile
from unittest import mock

from autotqft.evidence import exact_json as CI
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import closed_object as EXECUTOR
from autotqft.verification import local_batch as BATCH
from solver_verifier_object_executor_test import _exercise_retention, rejects


HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    certificate_path = os.path.join(
        HERE, "fixtures", "a4_neargroup_classification_certificate.json")
    certificate = CI.loads_exact_json(
        open(certificate_path, encoding="utf-8").read())
    presentation = certificate["classes"][0]["representative_spec"]
    raw = CI.canonical_bytes(presentation)
    subject = REFERENCE.build(
        "typed-closed-object-a4-matrix-control",
        "complete-exact-nf-presentation@v1", raw)

    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_object_matrix_test: runtime unavailable; "
            "no scientific verdict")
        return
    execution = EXECUTOR.execute_closed_presentation(
        subject, raw, "fusion_category")
    receipt = execution.receipt
    RECEIPT.validate_scoped(receipt)
    body = receipt["body"]
    assert body["outcome"] == "PROVED"
    assert body["verification_scope"] == "one_closed_presentation"
    assert body["verification_route_profile"] == (
        "exact-matrix-closed-object@v1")
    assert [row["cost_class"] for row in body["predicate_plan"]] == [
        "C0_contract_bytes", "C4_global_coherence"]
    kernel_reference, = [ref for ref in body["execution_trace"][-1]["evidence_artifacts"]
                         if ref["artifact_schema"] == EXECUTOR.KERNEL_SCHEMA]
    kernel = CI.loads_exact_json(
        execution.artifact_bytes(
            kernel_reference["artifact_id"]).decode("utf-8"))
    assert kernel["indexing"] == "multiplicity@v2"
    assert kernel["fusion"]["outcome"] == "PROVED"
    assert kernel["solver_invoked"] is False
    assert kernel["equivalence_computed"] is False
    # Use the existing native arithmetic constructor/codec, not a second
    # Python implementation of number fields or exact coordinate recognition.
    with tempfile.TemporaryDirectory(prefix="matrix-coordinate-control-") as temporary:
        source = Path(temporary) / "subject.json"
        source.write_bytes(raw)
        encoded = subprocess.run([
            os.environ["JULIA_BIN"], "--startup-file=no", "--history-file=no",
            "--project=" + os.environ["JULIA_VERIFY_PROJECT"], "-e", '''
include(joinpath(ARGS[1], "src", "Verify.jl"))
import JSON
loaded = Verify._load_matrix_spec_envelope(ARGS[2])
original = unique([v for block in values(loaded.data[4]) for v in values(block)])
inputs = unique(vcat(original, conj.(original), [Verify.QQb(0), Verify.QQb(1)]))
CF = Verify.CoefficientFields
home = CF.relative_coefficient_home(inputs; reduced=true, descriptor=false, keep_relative=true)
JSON.print(stdout, CF.coefficient_home_coordinates(home; encode_scalar=Verify.Exact.serialize_qqbar))
''', os.path.join(HERE, "jl"), str(source)], check=True, capture_output=True)
        coordinates = CI.loads_exact_json(encoded.stdout.decode("utf-8"))
        coordinate_raw = CI.canonical_bytes(coordinates)
        with mock.patch.object(BATCH, "_launch_worker", wraps=BATCH._launch_worker) as launch, \
                mock.patch.object(BATCH, "snapshot_implementation", wraps=BATCH.snapshot_implementation) as snapshot, \
                mock.patch.object(BATCH, "validate_kernel_batch", wraps=BATCH.validate_kernel_batch) as validate:
            transported = EXECUTOR.execute_closed_presentation(
                subject, raw, "fusion_category", coefficient_home_raw=coordinate_raw)
        assert launch.call_count == snapshot.call_count == validate.call_count == 1
        arguments, keywords = validate.call_args
        emitted = copy.deepcopy(arguments[0])
        emitted["results"][0]["coefficient_home_sha256"] = "0" * 64
        rejects(lambda: BATCH.validate_kernel_batch(emitted, *arguments[1:], **keywords),
                "worker silently substituted coordinate input")
        rejects(lambda: BATCH.validate_kernel_batch(*arguments, **(keywords | {"coefficient_evidence": None})),
                "worker used unrequested coordinates")
        transported_body = transported.receipt["body"]
        assert transported_body["outcome"] == "PROVED"
        assert transported_body["verification_route_profile"] == body["verification_route_profile"]
        assert transported_body["execution_trace"][1:] == body["execution_trace"][1:]
        assert not any(ref["artifact_schema"] == BATCH.CAMPAIGN_BATCH_SCHEMA
                       for ref in RECEIPT.artifact_references(transported.receipt).values())
        assert transported.artifact_bytes(kernel_reference["artifact_id"]) == execution.artifact_bytes(
            kernel_reference["artifact_id"])
        refs = [ref for ref in transported_body["execution_trace"][0]["evidence_artifacts"]
                if ref["artifact_schema"] == EXECUTOR.COEFFICIENT_COORDINATES_SCHEMA]
        assert len(refs) == 1
        assert transported.artifact_bytes(refs[0]["artifact_id"]) == coordinate_raw
        _exercise_retention(transported)
        braided = EXECUTOR.execute_closed_presentation(
            subject, raw, "braided_fusion_category", coefficient_home_raw=coordinate_raw)
        assert braided.receipt["body"]["outcome"] == "INPUT_INCOMPLETE"
        assert braided.receipt["body"]["execution_trace"][1]["outcome"] == "PROVED"

        missing = copy.deepcopy(presentation)
        del missing["F"][next(iter(missing["F"]))]
        missing_raw = CI.canonical_bytes(missing)
        missing_subject = REFERENCE.build("incomplete-matrix-control", "spec@v3", missing_raw)
        incomplete = EXECUTOR.execute_closed_presentation(
            missing_subject, missing_raw, "fusion_category", coefficient_home_raw=coordinate_raw)
        assert incomplete.receipt["body"]["outcome"] == "INPUT_INCOMPLETE"
        broken = copy.deepcopy(coordinates)
        broken["values"] = []
        for label, bad in (("missing-images", CI.canonical_bytes(broken)),
                           ("malformed", b'{"fields":[],"fields":[],"values":[]}')):
            failed = EXECUTOR.execute_closed_presentation(
                subject, raw, "fusion_category", coefficient_home_raw=bad)
            assert failed.receipt["body"]["outcome"] == "IMPLEMENTATION_FAILURE", label
            destination = Path(temporary) / label
            EXECUTOR.persist_closed_execution(failed, destination)
            with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("no reexecution")):
                assert EXECUTOR.reopen_closed_execution(destination).receipt == failed.receipt
        scalar = CI.canonical_bytes(dict(presentation, indexing="scalar@v1"))
        rejects(lambda: EXECUTOR.execute_closed_presentation(
            REFERENCE.build("wrong-route", "spec@v3", scalar), scalar,
            "fusion_category", coefficient_home_raw=coordinate_raw), "matrix coordinates on a scalar route")
    print(
        "solver_verifier_object_matrix_test: exact A4 N=2 matrix "
        "fusion-object receipt, exact coordinate transport, retained positives/nonresults "
        "and no solver/set/equivalence authority passed")


if __name__ == "__main__":
    main()
