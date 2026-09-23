#!/usr/bin/env python3
"""Focused controls for the contracted finite-symmetry result boundary."""

from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import os
from pathlib import Path
import shutil
import tempfile
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import receipt as RECEIPT
from autotqft.completion import finite_symmetry as COMPLETION, contract as CONTRACT
from autotqft.identity import complete_scalar as IDENTITY
from autotqft.search import braided_ty as BRAIDED_TY
from autotqft.search import candidate as CANDIDATE
from autotqft.search.pointed_quadratic import BICHARACTER as POINTED
from autotqft.search import deligne as STACKED
from autotqft.search import subcategory as SUBCATEGORY
from autotqft.search.representation import DIHEDRAL, S3_DOUBLE
from autotqft.search import pointed_quadratic as POINTED_QUADRATIC_MODULE
from autotqft.search.programs import retained as RETAINED
from autotqft.verification import closed_object as CLOSED
from autotqft.evidence import finite_symmetry as RESULT


POINTED_QUADRATIC = POINTED_QUADRATIC_MODULE.V4
POINTED_QUADRATIC_Z2_Z4 = POINTED_QUADRATIC_MODULE.Z2_Z4
POINTED_QUADRATIC_Z3_Z3 = POINTED_QUADRATIC_MODULE.Z3_Z3


def _rejects(action, label):
    try:
        action()
    except RESULT.FiniteSymmetryVerifiedCategoryRejected:
        return
    raise AssertionError("finite-symmetry result accepted " + label)


def _write_source(root, stem, parameter, constructor,
                  producer_kind, producer_ruleset, *, lane="symmetry_coordinate"):
    payload = stem + "-parameter.json"
    candidate_file = stem + "-candidate.json"
    (root / payload).write_bytes(CI.canonical_bytes(parameter))
    candidate = CANDIDATE.build_parameter_candidate(
        os.fspath(root), payload, constructor.PARAMETER_SCHEMA, lane,
        producer_kind, producer_ruleset)
    (root / candidate_file).write_bytes(CI.canonical_bytes(candidate))
    return candidate_file, candidate


def _artifact(stem, schema, raw=b"test\n"):
    return REFERENCE.build(
        stem + "-sha256-" + hashlib.sha256(raw).hexdigest(), schema, raw)


def _proof(reference):
    kernel = {
        "schema": CLOSED.KERNEL_SCHEMA,
        "scope": CLOSED.KERNEL_SCOPE,
        "categorical_profile": "braided_fusion_category",
        "indexing": "scalar@v1",
        "contract": {"outcome": "PROVED", "detail": "contract proved"},
        "fusion": {"outcome": "PROVED", "detail": "fusion proved"},
        "braided": {"outcome": "PROVED", "detail": "braiding proved"},
        "outcome": "PROVED",
        "detail": "complete braided presentation proved",
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "heuristic_pruning_used": False,
        "solution_family_exhaustion_computed": False,
        "equivalence_computed": False,
        "global_quotient_computed": False,
        "category_identity_computed": False,
        "writer_invoked": False,
    }
    kernel_raw = CI.canonical_bytes(kernel)
    kernel_reference = _artifact(
        "closed-object-kernel", CLOSED.KERNEL_SCHEMA, kernel_raw)
    plan = [{
        "predicate_id": "contract",
        "cost_class": "C0_contract_bytes",
        "depends_on": [],
        "proposition": "exact-spec-v3-contract-and-indexing@v1",
    }, {
        "predicate_id": "fusion_coherence",
        "cost_class": "C4_global_coherence",
        "depends_on": ["contract"],
        "proposition": "exact-fusion-category-validity@v1",
    }, {
        "predicate_id": "braided_coherence",
        "cost_class": "C5_child_profile",
        "depends_on": ["fusion_coherence"],
        "proposition": "exact-braided-fusion-category-validity@v1",
    }]
    trace = [{
        "predicate_id": row["predicate_id"],
        "outcome": "PROVED",
        "evidence_artifacts": [kernel_reference],
    } for row in plan]
    receipt = RECEIPT.build_primary(
        subject=reference,
        proposition_profile="braided-fusion-category-validity@v1",
        verification_route_profile="exact-scalar-closed-object@v1",
        runtime_contract=_artifact("runtime", "runtime-attestation@v1"),
        implementation=_artifact("implementation", "implementation@v1"),
        component_closure=[_artifact("component", "python-source@v1")],
        predicate_plan=plan,
        execution_trace=trace,
        outcome="PROVED")
    return RESULT._proved_proof(
        reference, CI.canonical_bytes(receipt), kernel_raw)


def _exercise_receipt_kernel_join():
    reference = _artifact("subject", "spec@v3", b"{}")
    proof = _proof(reference)
    for mutation in ("negative-kernel", "wrong-route", "missing-predicate"):
        body = copy.deepcopy(proof["receipt"]["body"])
        kernel = copy.deepcopy(proof["kernel"])
        if mutation == "negative-kernel":
            kernel.update(outcome="DISPROVED", braided=None)
            kernel["fusion"]["outcome"] = "DISPROVED"
        elif mutation == "wrong-route":
            body["verification_route_profile"] = "exact-matrix-closed-object@v1"
        else:
            body["predicate_plan"] = body["predicate_plan"][:-1]
            body["execution_trace"] = body["execution_trace"][:-1]
        kernel_raw = CI.canonical_bytes(kernel)
        kernel_reference = _artifact("closed-object-kernel", CLOSED.KERNEL_SCHEMA, kernel_raw)
        receipt = RECEIPT.build_primary(
            subject=reference, proposition_profile=body["proposition_profile"],
            verification_route_profile=body["verification_route_profile"],
            runtime_contract=body["runtime_contract"], implementation=body["implementation"],
            component_closure=body["component_closure"], predicate_plan=body["predicate_plan"],
            execution_trace=[dict(row, evidence_artifacts=[kernel_reference])
                             for row in body["execution_trace"]], outcome="PROVED")
        try:
            RESULT._proved_proof(reference, CI.canonical_bytes(receipt), kernel_raw)
        except RESULT.FiniteSymmetryVerifiedCategoryRejected:
            pass
        else:
            raise AssertionError("public proof accepted " + mutation)


def _identity(spec_raw):
    subject = CI.mint_identity(
        "autotqft.test.finite-symmetry-sp2.v1", "SP", {
            "schema": "spine-canonical-key@v3",
            "level": "R",
            "spec_sha256": hashlib.sha256(spec_raw).hexdigest(),
        })
    return {
        "schema": IDENTITY.KERNEL_SCHEMA,
        "semantic_subject": subject,
        "test_only": True,
    }


def _operations(events, *, interrupt=False):
    def verify(_source, resolved, _environment):
        events.append("verify")
        if interrupt:
            raise RuntimeError("synthetic verifier interruption")
        return _proof(resolved["proposal_reference"])

    def identity_compute(spec_raw, _environment):
        events.append("identity-compute")
        return _identity(spec_raw)

    def identity_validate(spec_raw, kernel):
        events.append("identity-validate")
        assert kernel == _identity(spec_raw)
        return kernel

    return {
        "verify": verify,
        "proof_validate": RESULT._proved_proof,
        "identity_compute": identity_compute,
        "identity_validate": identity_validate,
        "mkdtemp": tempfile.mkdtemp,
        "replace": os.replace,
        "rmtree": shutil.rmtree,
    }


@contextlib.contextmanager
def _patched_operations(operations):
    with contextlib.ExitStack() as stack:
        for owner, name, replacement in (
                (RESULT, "_production_verify", "verify"),
                (RESULT, "_proved_proof", "proof_validate"),
                (IDENTITY, "compute_complete_scalar_braided_identity_kernel", "identity_compute"),
                (IDENTITY, "validate_complete_scalar_braided_identity_kernel", "identity_validate"),
                (tempfile, "mkdtemp", "mkdtemp"),
                (os, "replace", "replace"),
                (shutil, "rmtree", "rmtree")):
            stack.enter_context(patch.object(owner, name, operations[replacement]))
        yield


def _run(candidate_file, source, output, operations):
    with _patched_operations(operations):
        return RESULT.run_real(candidate_file, source_root=source, output_directory=output)


def _reopen(output, operations):
    with _patched_operations(operations):
        return RESULT.reopen(output)


def _v3_archive(source_file, source_root, current_root, output):
    """Test-only original generic serialization, using its still-owned writer.

    Reuse the actual proof/identity; production never dual-writes this shape.
    """
    source = RESULT._load_source(source_file, source_root)
    # Exercise recorded historical accounting, without resurrecting its writer
    # in the live constructor interface.
    c = source["family"]["constructor"]
    construction = COMPLETION.complete_candidate(source["candidate_raw"], parameter_raw=source["parameter_raw"])
    spec_raw = CI.canonical_bytes(construction["body"]["spec"])
    members = {
        "source_candidate": (RESULT._reference(source["candidate"]["candidate_record_id"], CANDIDATE.SCHEMA,
                                               source["candidate_raw"]), source["candidate_raw"]),
        "source_parameter": (source["parameter_reference"], source["parameter_raw"]),
        "complete_presentation": (CONTRACT.presentation_reference(spec_raw, COMPLETION.BRAIDED_PRESENTATION_PROFILE), spec_raw),
    }
    for role, doc in (
            ("stratum", c.stratum_document()),
            ("ruleset", {"schema": c.PARAMETER_SCHEMA.replace("parameter@", "ruleset@"),
                         "body": {"scope": "recorded historical rule"}})):
        raw = CI.canonical_bytes(doc)
        members[role] = (RESULT._reference("historical-" + role, doc["schema"], raw), raw)
        construction["body"][role] = members[role][0]
    construction["body"]["parameter"] = source["parameter_reference"]
    raw = CI.canonical_bytes(construction)
    members["construction"] = (RESULT._reference("historical-construction", c.CONSTRUCTION_SCHEMA, raw), raw)
    subject, spec_raw = members["complete_presentation"]
    inputs = [members[key] for key in ("source_candidate", "source_parameter", "stratum", "ruleset")]
    request = CONTRACT.build_request(
        "braided-fusion-category-validity@v1", subject["artifact_schema"], [r for r, _ in inputs],
        members["source_parameter"][0], source["family"]["route"], "no-equivalence-claim@v1", "synthetic_regression")
    batch = CONTRACT.materialize_batch(request,
        [{"origin_id": source["candidate"]["candidate_record_id"] + "/original", "spec": CI.loads_canonical_document(spec_raw)}],
        "COMPLETED", 1, "original single construction", lane="symmetry_coordinates", route=source["family"]["route"],
        source_mode="synthetic_regression", presentation_profile=subject["artifact_schema"],
        input_artifacts=[r for r, _ in inputs], retained_input_bytes=inputs,
        producer_artifacts=[members["construction"][0]], retained_producer_bytes=[members["construction"]])
    resolved = RESULT._closed_proposal(source, request, batch.bundle, spec_raw, batch.artifact_bytes)
    proof = RESULT._proved_proof(subject, (current_root / RESULT._RECEIPT_FILE).read_bytes(),
                                (current_root / RESULT._VERIFIER_KERNEL_FILE).read_bytes())
    identity_raw = (current_root / RESULT._IDENTITY_KERNEL_FILE).read_bytes()
    identity = CI.loads_canonical_document(identity_raw)
    document = RESULT._document(source, resolved, proof, identity, identity_raw, schema=RESULT._V3_SCHEMA)
    output.mkdir()
    for role, ref in document["body"]["artifacts"].items():
        raw = batch.artifact_bytes(ref["artifact_id"]) if ref["artifact_id"] in batch.artifact_ids else (current_root / RESULT._ARTIFACT_FILES[role]).read_bytes()
        RESULT._write(output / RESULT._ARTIFACT_FILES[role], raw, role)
    for artifact_id, filename in RESULT._sidecars(document).items():
        RESULT._write(output / filename, batch.artifact_bytes(artifact_id), "original v3 sidecar")
    RESULT._write_document(output / RESULT.RESULT_FILE, document, "original v3 result")


def main():
    _exercise_receipt_kernel_join()
    result_schema = CI.loads_exact_json(
        RESULT._SCHEMA_PATH.read_text(encoding="utf-8"))
    # One result boundary now retains either full profile. Null identity is
    # not scalar SP2; the recorded request/proof determines NF versus NFR.
    assert set(result_schema["properties"]["body"]["properties"]
               ["parameter_schema"]["enum"]) == set(COMPLETION.FAMILIES)
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert RESULT.main([]) == 0
    assert stream.getvalue() == (
        "finite-symmetry verified category: UNRUN "
        "(explicit --run-real required)\n")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-finite-symmetry-result-test-") as temporary:
        parent = Path(temporary)
        source = parent / "source"
        source.mkdir()
        pointed = POINTED.all_parameters()[0]
        pointed_spec = POINTED.construct(pointed)["body"]["spec"]
        unit_spec = copy.deepcopy(pointed_spec)
        unit = unit_spec["unit"]
        unit_spec.update(labels=[unit], N=[[unit, unit, unit, 1]], F={}, R={})
        stacked = STACKED.build_parameter(
            RESULT.ID_PREFIX + "a" * 64, pointed_spec,
            RESULT.ID_PREFIX + "b" * 64, unit_spec)
        control_file, control_candidate = _write_source(
            source, "control", pointed, POINTED,
            "deterministic_enumerator", "pointed-test-control@v1")
        guided_file, guided_candidate = _write_source(
            source, "guided", pointed, POINTED,
            "main_agent", "pointed-test-guided@v1")

        events = []
        operations = _operations(events)
        control_output = parent / "control-output"
        guided_output = parent / "guided-output"
        with patch.object(RESULT, "_resolve", wraps=RESULT._resolve) as completed:
            with patch.object(POINTED, "_construction_document",
                              wraps=POINTED._construction_document) as formulas:
                control = _run(control_file, source, control_output, operations)
                assert completed.call_count == 1
                # Fresh output is referenced without repeating its formula;
                # the ordinary verifier and recorded-input joins remain.
                assert formulas.call_count == 1
        guided = _run(guided_file, source, guided_output, operations)
        assert events.count("verify") == 2
        assert events.count("identity-compute") == 2
        assert events.count("identity-validate") == 2  # One complete staging read per result.
        assert control["disposition"] == (
            "TERMINAL_COMPLETE_VERIFIED_IDENTITY")
        assert control["braided_category_identity_id"] == guided[
            "braided_category_identity_id"]
        assert control["proposal_artifact_id"] == guided[
            "proposal_artifact_id"]
        assert control["result_id"] != guided["result_id"]
        assert control["source_candidate_record_id"] == control_candidate[
            "candidate_record_id"]
        assert guided["source_candidate_record_id"] == guided_candidate[
            "candidate_record_id"]
        assert control["proposal_method_origin"]["producer_kind"] == (
            "deterministic_enumerator")
        assert guided["proposal_method_origin"]["producer_kind"] == "main_agent"
        assert (control_output / RESULT._SPEC_FILE).read_bytes() == (
            guided_output / RESULT._SPEC_FILE).read_bytes()
        assert all(control[field] is False for field in RESULT._FALSE_AUTHORITIES)

        original_root = parent / "original-v3"
        _v3_archive(control_file, source, control_output, original_root)
        original_files = {p.name: p.read_bytes() for p in original_root.iterdir()}
        with _patched_operations(operations), patch.object(RESULT, "_resolve", side_effect=AssertionError("old result reconstructed")), \
                patch.object(RESULT, "_read_regular", wraps=RESULT._read_regular) as reads:
            original = RESULT.inspect_retained_result(original_root)
            assert original["result"]["schema"] == RESULT._V3_SCHEMA
            assert original["construction_artifacts"]["availability"] == "retained_v3"
            assert original["source_mode"] == "synthetic_regression"
            assert original["complete_spec_raw"] == (control_output / RESULT._SPEC_FILE).read_bytes()
        paths = [Path(call.args[0]) for call in reads.call_args_list]
        assert len(paths) == len(set(paths)) == len(original_files)
        assert original_files == {p.name: p.read_bytes() for p in original_root.iterdir()}

        # A known construction or external check is not source-blind discovery.
        # All modes share exact verification, retention and original-result reads.
        for mode in sorted(CONTRACT.SOURCE_MODES):
            mode_output = parent / mode
            with _patched_operations(_operations([])):
                summary = RESULT.run_real(control_file, source_root=source,
                                          output_directory=mode_output, source_mode=mode)
                inspected = RESULT.inspect_retained_result(mode_output)
                assert inspected["source_mode"] == inspected["result"]["body"]["source_mode"] == mode
                assert set(inspected["construction_artifacts"]["references"]) == {"construction"}
                assert not (mode_output / RESULT._REQUEST_FILE).exists()
                assert not (mode_output / RESULT._BUNDLE_FILE).exists()
                assert RESULT.reopen(mode_output) == summary
        with patch.object(POINTED, "construct", side_effect=AssertionError("invalid mode entered algebra")):
            _rejects(lambda: RESULT.run_real(control_file, source_root=source,
                     output_directory=parent / "wrong-mode", source_mode="unknown"),
                     "an unknown source mode")

        parameter_path = source / "control-parameter.json"
        parameter_raw = parameter_path.read_bytes()
        original_candidate_loader = COMPLETION.CANDIDATE.load_parameter_candidate
        original_completion = COMPLETION.complete_candidate(
            (source / control_file).read_bytes(), root=os.fspath(source))
        assert set(original_completion) == {"schema", "body"}

        def swap_parameter_after_load(document, **input_source):
            frozen = original_candidate_loader(document, **input_source)
            parameter_path.write_bytes(CI.canonical_bytes(
                POINTED.all_parameters()[1]))
            return frozen

        COMPLETION.CANDIDATE.load_parameter_candidate = swap_parameter_after_load
        try:
            frozen_completion = COMPLETION.complete_candidate(
                (source / control_file).read_bytes(), root=os.fspath(source))
            # A post-freeze file replacement must not change the exact input
            # or full output. It need not invalidate the already frozen bytes.
            assert frozen_completion == original_completion
        finally:
            COMPLETION.CANDIDATE.load_parameter_candidate = original_candidate_loader
            parameter_path.write_bytes(parameter_raw)

        with patch.object(CANDIDATE, "resolve_file", side_effect=AssertionError("frozen completion reread input")):
            from_bytes = COMPLETION.complete_candidate(
                (source / control_file).read_bytes(), parameter_raw=parameter_raw)
        assert from_bytes == original_completion
        for arguments in ({}, {"root": source, "parameter_raw": parameter_raw},
                          {"parameter_raw": parameter_raw + b"\n"}):
            try:
                COMPLETION.complete_candidate((source / control_file).read_bytes(), **arguments)
            except COMPLETION.FiniteSymmetryCompletionRejected:
                pass
            else:
                raise AssertionError("completion accepted missing, ambiguous or changed exact input")

        reopened = _reopen(control_output, operations)
        assert reopened == control
        with _patched_operations(operations):
            retained = RESULT.inspect_retained_result(control_output, control)
            assert RESULT.inspect_retained_result(control_output) == retained
        assert retained["result"]["result_id"] == control["result_id"]
        assert retained["source_candidate_raw"] == (
            source / control_file).read_bytes()
        assert retained["result"]["schema"] == RESULT.SCHEMA
        assert retained["result_reference"]["artifact_schema"] == RESULT.SCHEMA
        construction = retained["construction_artifacts"]
        assert construction["availability"] == "retained"
        assert set(construction["references"]) == {"construction"}
        references = list(retained["result"]["body"]["artifacts"].values()) + list(
            construction["references"].values()) + [retained["result_reference"]]
        ordered = references[::-1] + references[:1]
        individual = [RESULT.read_retained_artifact(control_output, ref) for ref in ordered]
        with patch.object(RESULT, "_read_exact", wraps=RESULT._read_exact) as reads, \
                patch.object(RESULT, "_topology", wraps=RESULT._topology) as topology:
            assert RESULT.read_retained_artifacts(control_output, iter(ordered)) == individual
        assert topology.call_count == 1
        # One opening and one requested terminal member, not one per attachment.
        assert sum(Path(call.args[0]).name == RESULT.RESULT_FILE
                   for call in reads.call_args_list) == 2
        assert RESULT.read_retained_artifacts(control_output, []) == []
        _rejects(lambda: RESULT.read_retained_artifacts(control_output,
                 [references[0], dict(references[-1], byte_count=0)]),
                 "a bad final member after valid members")
        for role, document in retained["construction_data"].items():
            assert CI.canonical_bytes(document) == RESULT.read_retained_artifact(
                control_output, construction["references"][role])
        retained["construction_data"]["construction"]["body"].clear()
        with _patched_operations(operations):
            retained = RESULT.inspect_retained_result(control_output)
        assert retained["construction_data"]["construction"]["body"]
        for reference in references:
            raw = RESULT.read_retained_artifact(control_output, reference)
            assert len(raw) == reference["byte_count"]
            assert hashlib.sha256(raw).hexdigest() == reference["sha256"]
            for changed in (dict(reference, byte_count=0),
                            dict(reference, artifact_schema="wrong@v1"),
                            dict(reference, artifact_id="not-a-member"),
                            dict(reference, media_type="text/plain")):
                _rejects(lambda: RESULT.read_retained_artifact(control_output, changed),
                         "an altered artifact reference")
        assert not construction["provenance_only"]
        for component in construction["provenance_only"]:
            _rejects(lambda: RESULT.read_retained_artifact(control_output, component["artifact"]),
                     "provenance-only implementation bytes as an archived member")

        def no_work(*_args, **_kwargs):
            raise AssertionError("retained read entered construction or algebra")

        with patch.object(RESULT, "_resolve", no_work), \
                patch.object(POINTED, "construct", no_work), \
                patch.object(POINTED, "validate_parameter", no_work), \
                patch("subprocess.Popen", no_work):
            parameter_path.unlink()
            try:
                assert _reopen(control_output, operations) == control
                with _patched_operations(operations):
                    assert RESULT.inspect_retained_result(control_output, control) == retained
                for reference in references:
                    RESULT.read_retained_artifact(control_output, reference)
            finally:
                parameter_path.write_bytes(parameter_raw)
            # Damaged storage never falls back to historical reconstruction.
            sidecar = control_output / "CONSTRUCTION.json"
            saved = sidecar.read_bytes()
            sidecar.unlink()
            _rejects(lambda: _reopen(control_output, operations),
                     "a missing recorded artifact")
            sidecar.write_bytes(saved)

        for name in sorted(path.name for path in control_output.iterdir()):
            leaf = control_output / name
            raw = leaf.read_bytes()
            leaf.write_bytes(raw + b"\n")
            _rejects(lambda: _reopen(control_output, operations),
                     "corruption of " + name)
            for reference in references:
                if reference["sha256"] == hashlib.sha256(raw).hexdigest():
                    _rejects(lambda: RESULT.read_retained_artifact(control_output, reference),
                             "corruption on public artifact read: " + name)
            leaf.write_bytes(raw)

        leaf = control_output / "CONSTRUCTION.json"
        raw = leaf.read_bytes()
        other = parent / "borrowed-artifact"
        other.write_bytes(raw)
        leaf.unlink()
        leaf.symlink_to(other)
        _rejects(lambda: _reopen(control_output, operations),
                 "a linked artifact")
        leaf.unlink()
        os.link(other, leaf)
        _rejects(lambda: _reopen(control_output, operations),
                 "a hard-linked artifact")
        leaf.unlink()
        leaf.write_bytes(raw)

        # Rehashing a false terminal count or contradictory inventory does not
        # satisfy either the strict document or the complete recorded join.
        result_path = control_output / RESULT.RESULT_FILE
        result_raw = result_path.read_bytes()
        for mutate in (
                lambda body: body.update(verified_category_count=2),
                lambda body: body["proposal_artifact_inventory"].append(
                    body["proposal_artifact_inventory"][-1]),
                lambda body: body["proposal_artifact_inventory"].pop(),
                lambda body: body["proposal_artifact_inventory"][0].update(
                    byte_count=0)):
            document = CI.loads_exact_json(result_raw.decode())
            mutate(document["body"])
            document["result_id"] = RESULT._content_id(document["body"])
            result_path.write_bytes(CI.canonical_bytes(document))
            _rejects(lambda: _reopen(control_output, operations),
                     "a reminted contradictory result")
        result_path.write_bytes(result_raw)

        extra = control_output / "EXTRA"
        extra.write_bytes(b"not part of the result\n")
        _rejects(
            lambda: _reopen(control_output, operations),
            "an extra result leaf")
        extra.unlink()

        spec_path = control_output / RESULT._SPEC_FILE
        spec_raw = spec_path.read_bytes()
        spec_path.write_bytes(spec_raw + b"\n")
        _rejects(
            lambda: _reopen(control_output, operations),
            "changed complete N/F/R bytes")
        spec_path.write_bytes(spec_raw)

        receipt_path = control_output / RESULT._RECEIPT_FILE
        receipt_raw = receipt_path.read_bytes()
        receipt_path.write_bytes(receipt_raw + b"\n")
        _rejects(
            lambda: _reopen(control_output, operations),
            "changed verification receipt bytes")
        receipt_path.write_bytes(receipt_raw)

        with patch.object(RESULT, "_resolve", no_work):
            _rejects(
                lambda: _run(control_file, source, control_output, operations),
                "a completed result as resume input before starting work")

        interrupted_output = parent / "interrupted-output"
        _rejects(
            lambda: _run(
                control_file, source, interrupted_output,
                _operations([], interrupt=True)),
            "an interrupted verifier")
        assert not interrupted_output.exists()
        assert not tuple(parent.glob(".autotqft-finite-symmetry-*"))

        def reject_identity(*_args):
            raise ValueError("synthetic invalid identity kernel")

        with patch.object(os, "replace", wraps=os.replace) as published:
            _rejects(lambda: _run(control_file, source, interrupted_output, {
                **operations, "identity_validate": reject_identity,
                "replace": published}), "invalid identity before publication")
            assert published.call_count == 0
        assert not interrupted_output.exists()
        assert not tuple(parent.glob(".autotqft-finite-symmetry-*"))

        def interrupted_publish(*_args):
            raise OSError("synthetic publication interruption")

        _rejects(lambda: _run(control_file, source, interrupted_output,
                            {**operations, "replace": interrupted_publish}),
                 "interruption after complete staging")
        assert not interrupted_output.exists()
        assert not tuple(parent.glob(".autotqft-finite-symmetry-*"))

        wrong_file, _wrong_candidate = _write_source(
            source, "wrong-lane", pointed, POINTED,
            "main_agent", "pointed-test-wrong@v1",
            lane="category_coordinate")
        _rejects(
            lambda: _run(
                wrong_file, source, parent / "wrong-output", operations),
            "a category-coordinate parameter")

        for stem, parameter, constructor, expected_counts in (
                ("ty", BRAIDED_TY.V4.all_parameters()[0], BRAIDED_TY.V4,
                 (28, 106, 19)),
                ("ty-e3", BRAIDED_TY.E3.build_parameter(
                    [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
                    1, [1, 1, 1], 1), BRAIDED_TY.E3,
                 (88, 722, 71)),
                ("quadratic", POINTED_QUADRATIC.build_parameter([1, 3], 1),
                 POINTED_QUADRATIC, (16, 27, 9)),
                ("quadratic-z2-z4",
                 POINTED_QUADRATIC_Z2_Z4.build_parameter([1, 1], 1),
                 POINTED_QUADRATIC_Z2_Z4, (64, 343, 49)),
                ("quadratic-z3-z3",
                 POINTED_QUADRATIC_Z3_Z3.build_parameter([1, 1], 0),
                 POINTED_QUADRATIC_Z3_Z3, (81, 512, 64)),
                ("stacked", stacked, STACKED, (16, 27, 9)),
                ("braided-subcategory", SUBCATEGORY.BRAIDED.build_parameter(
                    control["result_id"], pointed_spec, pointed_spec["labels"]),
                 SUBCATEGORY.BRAIDED, (16, 27, 9)),
                ("dihedral", DIHEDRAL.build_parameter(3), DIHEDRAL, (11, 24, 6)),
                ("s3-double", S3_DOUBLE.build_parameter(), S3_DOUBLE, (116, 2623, 101))):
            candidate_file, _candidate = _write_source(
                source, stem, parameter, constructor,
                "deterministic_enumerator", stem + "-test@v1")
            output = parent / (stem + "-output")
            summary = _run(candidate_file, source, output, operations)
            assert summary["complete_exact_nfr_materialized"] is True
            spec = CI.loads_exact_json(
                (output / RESULT._SPEC_FILE).read_text(encoding="utf-8"))
            assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (
                expected_counts)
            with _patched_operations(operations), patch.object(
                    constructor, "validate_parameter", no_work):
                inspected = RESULT.inspect_retained_result(output, summary)
            for reference in inspected["construction_artifacts"]["references"].values():
                assert RESULT.read_retained_artifact(output, reference)

        from autotqft.search.programs import validate as VALIDATE
        for stage, owner, method, failure in (
                ("verification", RESULT, "_production_verify", ValueError("parameter proof failed")),
                ("identity", IDENTITY, "compute_complete_scalar_braided_identity_kernel",
                 ValueError("candidate identity failed")),
                ("retention", RESULT, "_document",
                 RESULT.FiniteSymmetryVerifiedCategoryRejected("parameter result schema failed"))):
            output = parent / (stage + "-failure")
            with _patched_operations(operations), patch.object(owner, method, side_effect=failure):
                try:
                    RESULT.run_real(control_file, source_root=source, output_directory=output)
                except RESULT.FiniteSymmetryVerifiedCategoryRejected as exc:
                    assert exc.stage_reached == VALIDATE.stage_of(exc) == stage
                    assert VALIDATE.classify(exc)[0] == "unresolved"
                else:
                    raise AssertionError("failed owning stage became a positive result")
            assert not output.exists()

        production_cases = (
                ("pointed", control_file), ("stacked", "stacked-candidate.json"),
                ("braided-subcategory", "braided-subcategory-candidate.json"))
        for stem, candidate_file in production_cases:
            real_output = parent / (stem + "-production-output")
            with patch.object(RESULT, "_resolve", wraps=RESULT._resolve) as completed:
                real = RESULT.run_real(
                    candidate_file, source_root=os.fspath(source),
                    output_directory=os.fspath(real_output), repo=RESULT.DEFAULT_REPO,
                    environment=os.environ.copy())
                assert completed.call_count == 1
            with patch.object(RESULT, "_resolve", no_work), \
                    patch.object(POINTED, "stratum_document", no_work), \
                    patch("subprocess.Popen", no_work):
                assert RESULT.reopen(real_output) == real
                with patch.object(RESULT, "_read_regular", wraps=RESULT._read_regular) as reads, \
                        patch.object(RESULT, "_proved_proof", wraps=RESULT._proved_proof) as proof_check:
                    inspected = RESULT.inspect_retained_result(real_output)
                assert proof_check.call_count == 1
                paths = [Path(call.args[0]) for call in reads.call_args_list]
                assert len(paths) == len(set(paths))
                assert set(paths) == set(real_output.iterdir())
                assert RESULT.inspect_retained_result(real_output, real) == inspected
                for prior in ({}, dict(real, result_id="different-result")):
                    _rejects(lambda: RESULT.inspect_retained_result(real_output, prior),
                             "changed prior summary")
                # A prior success cannot hide a damaged proof. Inspection alone
                # owns the complete check, not just its spec/source projection.
                for name in (RESULT._VERIFIER_KERNEL_FILE, RESULT._IDENTITY_KERNEL_FILE):
                    leaf = real_output / name
                    original = leaf.read_bytes()
                    try:
                        leaf.write_bytes(original + b" ")
                        for prior in (None, real):
                            _rejects(lambda: RESULT.inspect_retained_result(real_output, prior),
                                     "damaged proof after an earlier successful read")
                    finally:
                        leaf.write_bytes(original)
                    assert RESULT.inspect_retained_result(real_output) == inspected
                # Actual closed evidence, not a mocked validity verdict: a
                # previously good path must not hide later damage or repair.
                with patch.object(RETAINED, "_roots", return_value=(real_output,)):
                    inventory = RETAINED.retained_roots(None)
                    assert len(inventory) == 1
                    assert inventory[0]["result_id"] == real["result_id"]
                    assert RETAINED.retained_roots(None, result_ids={real["result_id"]}) == inventory
                    leaf = real_output / RESULT._SPEC_FILE
                    original = leaf.read_bytes()
                    try:
                        leaf.write_bytes(original + b" ")
                        unavailable = []
                        assert RETAINED.retained_roots(None, unavailable=unavailable) == []
                        assert len(unavailable) == 1 and set(unavailable[0]) == {"input_ordinal", "error_type"}
                        assert RETAINED.retained_roots(None, result_ids={real["result_id"]}) == []
                    finally:
                        leaf.write_bytes(original)
                    assert RETAINED.retained_roots(None) == inventory
                    assert RETAINED.retained_roots(None, result_ids={real["result_id"]}) == inventory
            assert real["disposition"] == "TERMINAL_COMPLETE_VERIFIED_IDENTITY"
            assert real["complete_exact_nfr_materialized"] is True
            identity_kernel = CI.loads_exact_json(
                (real_output / RESULT._IDENTITY_KERNEL_FILE).read_text(
                    encoding="utf-8"))
            result_document = CI.loads_exact_json(
                (real_output / RESULT.RESULT_FILE).read_text(encoding="utf-8"))
            assert identity_kernel["schema"] == IDENTITY.KERNEL_SCHEMA
            assert "upstream_validity_receipts_consumed_by_python" not in (
                identity_kernel)
            assert result_document["body"][
                "identity_domain_lattice_and_envelope_validated_against_complete_spec"
            ] is True
            assert "identity_kernel_validated_against_complete_spec" not in (
                result_document["body"])

    print(
        "autotqft.evidence.finite_symmetry_test: PASS "
        "finite_and_composition_controls=true complete=true qualified_verifier=true identity=true "
        f"production_vertical={len(production_cases)} completion_calls=1 reopen_completion_calls=0 "
        "closed_artifacts=true atomic=true resume=false authority=false")


if __name__ == "__main__":
    main()
