#!/usr/bin/env python3
"""Read-only original archive controls and disposable archive fixtures."""

from __future__ import annotations

import contextlib
import copy
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
from types import SimpleNamespace

from autotqft.search import execution as EXECUTION
from autotqft.evidence import exact_json as CI, construction as CONSTRUCTION
from autotqft.evidence import category_contract as SPEC_CONTRACT
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import receipt as RECEIPT
from autotqft.search import execution as COMPLETION
from autotqft.completion import contract as CONTRACT
from autotqft.identity import complete_scalar as IDENTITY
from autotqft.identity import spine as SPINE
from autotqft.search import braided_ty as BRAIDED_TY
from autotqft.search import candidate as CANDIDATE
from autotqft.search.pointed_quadratic import BICHARACTER as POINTED
from autotqft.completion import deligne as STACKED
from autotqft.search.presented import BRAIDED as PRESENTED
from autotqft.search import subcategory as SUBCATEGORY
from autotqft.search.representation import DIHEDRAL, S3_DOUBLE
from autotqft.search import pointed_quadratic as POINTED_QUADRATIC_MODULE
from autotqft.search.programs import retained as RETAINED
from autotqft.verification import closed_object as CLOSED
from autotqft.evidence import finite_symmetry as RESULT


POINTED_QUADRATIC = POINTED_QUADRATIC_MODULE.V4
POINTED_QUADRATIC_Z2_Z4 = POINTED_QUADRATIC_MODULE.Z2_Z4
POINTED_QUADRATIC_Z3_Z3 = POINTED_QUADRATIC_MODULE.Z3_Z3



# Compact original archives are read-only in production. These fixtures exercise
# their recorded joins; they are not a compatibility writer or a new public API.
FIXTURE = sys.modules[__name__]


def load_candidate_source(source_candidate_file, source_root):
    path = Path(CANDIDATE.resolve_file(source_root, source_candidate_file))
    return RESULT._parse_source(RESULT._read_regular(path, "archive fixture input"), root=source_root)


def prepare_presentation(source, spec, profile, source_mode, *, construction=None):
    """Retain actual inputs and optional construction around complete data.

    Supplied data needs no constructor or synthetic construction artifact.
    Method provenance remains in the source input; neither is proof authority.
    """
    if source_mode not in CONTRACT.SOURCE_MODES:
        RESULT._reject("unsupported finite-symmetry source mode")
    spec_raw = CI.canonical_bytes(spec)
    presentation = CONTRACT.artifact_reference(spec_raw, profile)
    candidate_reference = RESULT._reference(source["candidate"]["candidate_record_id"],
                                      CANDIDATE.SCHEMA, source["candidate_raw"])
    references = [candidate_reference, source["parameter_reference"], presentation]
    raw_by_id = {
        source["candidate"]["candidate_record_id"]: source["candidate_raw"],
        source["parameter_reference"]["artifact_id"]: source["parameter_raw"],
        presentation["artifact_id"]: spec_raw,
    }
    construction_data, construction_references = {}, {}
    if construction is not None:
        # Store the complete output once, not both inside CONSTRUCTION and SPEC.
        recorded = {"schema": construction["schema"], "body": {
            **{k: v for k, v in construction["body"].items() if k != "spec"},
            "parameter": source["parameter_reference"], "complete_presentation": presentation,
        }}
        construction_raw = CI.canonical_bytes(recorded)
        producer = RESULT._reference("construction", recorded["schema"], construction_raw)
        references.append(producer)
        raw_by_id[producer["artifact_id"]] = construction_raw
        construction_references["construction"] = producer
        construction_data["construction"] = recorded
    # The retained-result boundary checks the published proof and joins.
    return {
        "source_mode": source_mode, "presentation_profile": profile,
        "proposal_reference": presentation, "spec": spec,
        "spec_raw": spec_raw,
        "construction_artifacts": {"availability": "retained" if construction is not None else "not_recorded",
            "references": construction_references, "provenance_only": []},
        **({"construction_data": construction_data} if construction_data else {}),
        "artifact_bytes": raw_by_id,
        "artifact_inventory": sorted(
            ({"artifact_id": ref["artifact_id"], "byte_count": ref["byte_count"], "sha256": ref["sha256"]}
             for ref in references),
            key=lambda row: row["artifact_id"]),
    }


def complete(source, source_mode):
    """Build an original archive fixture, not a live production path."""
    spec, profile, construction, _auxiliary = EXECUTION.resolve_parameter(source["parameter"])
    return prepare_presentation(source, spec, profile, source_mode,
                                         construction=construction)


def verify(source, resolved, environment):
    reference, raw = resolved["proposal_reference"], resolved["spec_raw"]
    braided = resolved["presentation_profile"] == EXECUTION.BRAIDED_PRESENTATION_PROFILE
    categorical_profile = "braided_fusion_category" if braided else "fusion_category"
    scalar_only = braided and resolved["spec"]["indexing"] == "scalar@v1"
    splitting_basis = source["parameter"]["body"].get("splitting_basis")
    if splitting_basis is None:
        splitting_basis = CONSTRUCTION.splitting_basis(
            resolved["spec"], resolved.get("construction_data", {}).get("construction", {}).get("body"))
    coefficient_coordinates = source["parameter"]["body"].get("coefficient_coordinates")
    near_group_source = source["parameter"]["body"].get("near_group_source")
    auxiliary = {} if splitting_basis is None else {"splitting_basis_raw": CI.canonical_bytes(splitting_basis)}
    if coefficient_coordinates is not None:
        auxiliary["coefficient_home_raw"] = CI.canonical_bytes(coefficient_coordinates)
    if near_group_source is not None:
        auxiliary["near_group_source_raw"] = CI.canonical_bytes(near_group_source)
    execution = CLOSED.execute_closed_presentation(
        reference, raw, categorical_profile, environment=environment, scalar_only=scalar_only, **auxiliary)
    if not isinstance(execution, CLOSED.ClosedObjectExecution):
        raise RESULT.FiniteSymmetryVerifiedCategoryRejected("complete verifier returned an untyped execution")
    receipt = execution.receipt
    kernel = RECEIPT.recorded_kernel(receipt, execution.artifact_bytes, schema=CLOSED.KERNEL_SCHEMA)
    proof = RESULT.bind_complete_proof(
        reference, CI.canonical_bytes(receipt), CI.canonical_bytes(kernel),
        categorical_profile=categorical_profile, scalar_only=scalar_only,
        splitting_basis=splitting_basis, coefficient_coordinates=coefficient_coordinates,
        near_group_source=near_group_source)
    return dict(proof, execution=execution)


def write_archive(source_candidate_file, *, source_root, output_directory,
                  environment=None, verification_output_directory=None,
                  source_mode="research"):
    """Make a disposable original-format fixture for reader qualification only."""
    if source_mode not in CONTRACT.SOURCE_MODES:
        RESULT._reject("unsupported archive source mode")
    target = Path(output_directory)
    if target.exists():
        RESULT._reject("archive fixture output exists")
    source = load_candidate_source(source_candidate_file, source_root)
    resolved = complete(source, source_mode)
    configured = os.environ.copy() if environment is None else environment
    proof = verify(source, resolved, configured)
    if verification_output_directory is not None:
        CLOSED.persist_closed_execution(proof["execution"], verification_output_directory)
    if proof["receipt"]["body"]["outcome"] != "PROVED":
        raise ValueError("archive fixtures require a complete positive proof")
    identity, identity_raw, unavailable = None, None, None
    if resolved["spec"]["indexing"] == "scalar@v1" and resolved["presentation_profile"] == EXECUTION.BRAIDED_PRESENTATION_PROFILE:
        try:
            identity = IDENTITY.compute_complete_scalar_braided_identity_kernel(resolved["spec_raw"], configured)
        except IDENTITY.CompleteScalarIdentityUnavailable as exc:
            unavailable = type(exc).__name__
        else:
            identity_raw = CI.canonical_bytes(identity)
    result = RESULT._document(source, resolved, proof, identity, identity_raw)
    retained = {**resolved["artifact_bytes"],
                proof["receipt"]["receipt_id"]: proof["receipt_raw"],
                proof["kernel_reference"]["artifact_id"]: proof["kernel_raw"]}
    if identity_raw is not None:
        retained[result["body"]["artifacts"]["identity_kernel"]["artifact_id"]] = identity_raw
    target.mkdir()
    for role, reference in result["body"]["artifacts"].items():
        (target / RESULT._ARTIFACT_FILES[role]).write_bytes(retained[reference["artifact_id"]])
    for artifact_id, name in RESULT._sidecars(result).items():
        (target / name).write_bytes(retained[artifact_id])
    (target / RESULT.RESULT_FILE).write_bytes(CI.canonical_bytes(result))
    summary = RESULT.reopen(target)
    return dict(summary, **({"identity_unavailable": unavailable} if unavailable else {}))


def _rejects(action, label, error=RESULT.FiniteSymmetryVerifiedCategoryRejected):
    try:
        action()
    except error:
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


def _exercise_constructed_splitting_selection():
    """Recorded proof inputs, not today's optimization, govern reopening."""
    from autotqft.search import representation as REP
    reference = _artifact("subject","spec@v3",b"{}")
    data = {"simple_modules": [{"label":"1","vector_space_dimension":1}],
            "fusion_basis": {"channels":[]}}
    resolved = {"spec":{"indexing":"multiplicity@v2"},
                "construction_data":{"construction":{"body":{"representation_data":data}}}}
    witness = CONSTRUCTION.splitting_basis(resolved["spec"], resolved["construction_data"]["construction"]["body"])
    assert witness == data
    body = {"subject":reference,"outcome":"PROVED","execution_trace":[{"evidence_artifacts":[]}]}
    # Mock only the already-qualified proof reader to isolate the exact join;
    # native positive/adverse tests qualify the scientific basis proof itself.
    with patch.object(CLOSED,"validate_proof",return_value={"receipt":{"body":body}}):
        RESULT._proved_proof(reference,b"",b"",constructed=resolved)
        raw = CI.canonical_bytes(witness)
        body["execution_trace"][0]["evidence_artifacts"] = [REFERENCE.build(
            "splitting-basis-sha256-"+hashlib.sha256(raw).hexdigest(),CLOSED.SPLITTING_BASIS_SCHEMA,raw)]
        RESULT._proved_proof(reference,b"",b"",constructed=resolved)
        wrong = copy.deepcopy(resolved)
        wrong["construction_data"]["construction"]["body"]["representation_data"]["fusion_basis"] = {}
        _rejects(lambda: RESULT._proved_proof(reference,b"",b"",constructed=wrong),"changed constructed basis")
        _rejects(lambda: RESULT._proved_proof(reference,b"",b""),"absent recorded basis")
        _rejects(lambda: RESULT._proved_proof(reference,b"",b"",constructed=resolved,splitting_basis={}),
                 "different explicit basis")
        # Projective coordinates use the existing untrusted splitting input,
        # never the ordinary representation/metric contract.
        projective = dict(witness,graded_associator={"unit":0,"multiplication_table":[[0]],
            "object_grades":{"1":[0]},"values":[[[{"rat":[1,1]}]]]})
        for constructor, group in ((REP.S3_TWISTED_DOUBLE, "S3"), (REP.A4_TWISTED_DOUBLE, "A4")):
            # Public routing only: constructor mathematics has separate native controls.
            with patch.object(REP.REP, "quantum_double", return_value=({"labels":["1"]},projective)) as build:
                construction = constructor.construct(constructor.build_parameter(cyclic_cocycle=1))["body"]
            build.assert_called_once_with(group=group, cyclic_cocycle=1, with_splitting_basis=True)
            assert construction["splitting_basis"] == projective and "representation_data" not in construction
            assert CONSTRUCTION.splitting_basis({"indexing":"scalar@v1"},construction) is None
        resolved["construction_data"]["construction"]["body"] = {"splitting_basis":projective}
        assert CONSTRUCTION.splitting_basis(resolved["spec"], resolved["construction_data"]["construction"]["body"]) == projective
        raw = CI.canonical_bytes(projective)
        body["execution_trace"][0]["evidence_artifacts"] = [REFERENCE.build(
            "splitting-basis-sha256-"+hashlib.sha256(raw).hexdigest(),CLOSED.SPLITTING_BASIS_SCHEMA,raw)]
        RESULT._proved_proof(reference,b"",b"",constructed=resolved)
        projective["graded_associator"]["values"][0][0][0] = {"rat":[-1,1]}
        _rejects(lambda: RESULT._proved_proof(reference,b"",b"",constructed=resolved),"changed recorded associator")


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


def _operations(events):
    def verify(_source, resolved, _environment):
        events.append("verify")
        proof = _proof(resolved["proposal_reference"])
        return dict(proof, execution=SimpleNamespace(receipt=proof["receipt"]))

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
    }


@contextlib.contextmanager
def _patched_operations(operations):
    with contextlib.ExitStack() as stack:
        for owner, name, replacement in (
                (FIXTURE, "verify", "verify"),
                (RESULT, "_proved_proof", "proof_validate"),
                (IDENTITY, "compute_complete_scalar_braided_identity_kernel", "identity_compute"),
                (IDENTITY, "validate_complete_scalar_braided_identity_kernel", "identity_validate")):
            stack.enter_context(patch.object(owner, name, operations[replacement]))
        yield


def _run(candidate_file, source, output, operations):
    with _patched_operations(operations):
        return write_archive(candidate_file, source_root=source, output_directory=output)


def _reopen(output, operations):
    with _patched_operations(operations):
        return RESULT.reopen(output)


def main():
    _exercise_receipt_kernel_join()
    _exercise_constructed_splitting_selection()
    result_schema = CI.loads_exact_json(
        RESULT._SCHEMA_PATH.read_text(encoding="utf-8"))
    # One result boundary now retains either full profile. Null identity is
    # not scalar SP2; the recorded request/proof determines NF versus NFR.
    assert result_schema["properties"]["body"]["properties"]["parameter_schema"] == {
        "type": "string", "minLength": 1}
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
        stacked = PRESENTED.build_parameter(
            {"method_id": "deterministic-deligne-product@v1", "origin": "deterministic-construction"},
            {"left_id": RESULT.ID_PREFIX + "a" * 64, "right_id": RESULT.ID_PREFIX + "b" * 64},
            STACKED.product_spec(pointed_spec, unit_spec))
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
        with patch.object(FIXTURE, "complete", wraps=complete) as completed:
            with patch.object(POINTED.math, "construct",
                              wraps=POINTED.math.construct) as formulas:
                control = _run(control_file, source, control_output, operations)
                assert completed.call_count == 1
                # Fresh output is referenced without repeating its formula;
                # the ordinary verifier and recorded-input joins remain.
                assert formulas.call_count == 1
        guided = _run(guided_file, source, guided_output, operations)
        assert events.count("verify") == 2
        assert events.count("identity-compute") == 2
        assert events.count("identity-validate") == 2  # One complete original read per fixture.
        assert control["disposition"] == (
            "TERMINAL_COMPLETE_VERIFIED_IDENTITY")
        with _patched_operations(_operations([])):
            default_result = RESULT.inspect_retained_result(control_output)
        assert default_result["source_mode"] == "research"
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

        # A missing/exhausted graph backend leaves the actual complete proof
        # retainable; neither failure refutes this category or fakes identity.
        for failure in (ImportError("graph backend absent"), MemoryError("graph allocation")):
            SPINE._canonical_based_ring_cached.cache_clear()
            output = parent / type(failure).__name__
            with patch.object(SPINE, "_tensor_graph", side_effect=failure):
                unresolved = write_archive(control_file, source_root=source,
                                             output_directory=output)
            assert unresolved["disposition"] == "COMPLETE_VERIFIED_IDENTITY_UNRESOLVED"
            assert unresolved["identity_unavailable"] == "CompleteScalarIdentityUnavailable"
            assert RESULT.reopen(output)["disposition"] == unresolved["disposition"]

        # A retained proof binds its producer-selected subject address. A new
        # address convention is not a new mathematical acceptance condition.
        recorded_output = parent / "recorded-subject"
        with patch.object(CONTRACT, "artifact_reference", side_effect=lambda raw, profile:
                REFERENCE.build("original-complete-presentation", profile, raw)):
            recorded = _run(control_file, source, recorded_output, _operations([]))
        original_files = {p.name: p.read_bytes() for p in recorded_output.iterdir()}
        with patch.object(CONTRACT, "artifact_reference",
                          side_effect=AssertionError("read reconstructed a current subject ID")), \
                patch("subprocess.Popen", side_effect=AssertionError("read launched algebra")), \
                _patched_operations(_operations([])):
            assert RESULT.reopen(recorded_output) == recorded
            inspected = RESULT.inspect_retained_result(recorded_output)
            assert inspected["complete_presentation_reference"]["artifact_id"] == "original-complete-presentation"
        assert original_files == {p.name: p.read_bytes() for p in recorded_output.iterdir()}

        # A known construction or external check is not source-blind discovery.
        # All modes share exact verification, retention and original-result reads.
        for mode in sorted(CONTRACT.SOURCE_MODES):
            mode_output = parent / mode
            with _patched_operations(_operations([])):
                summary = write_archive(control_file, source_root=source,
                                          output_directory=mode_output, source_mode=mode)
                inspected = RESULT.inspect_retained_result(mode_output)
                assert inspected["source_mode"] == inspected["result"]["body"]["source_mode"] == mode
                assert inspected["complete_spec_raw"] == default_result["complete_spec_raw"]
                assert summary["braided_category_identity_id"] == control["braided_category_identity_id"]
                assert set(inspected["construction_artifacts"]["references"]) == {"construction"}
                assert not (mode_output / "SOLVER_REQUEST.json").exists()
                assert not (mode_output / "PROPOSAL_BUNDLE.json").exists()
                assert RESULT.reopen(mode_output) == summary
        with patch.object(POINTED, "construct", side_effect=AssertionError("invalid mode entered algebra")):
            _rejects(lambda: write_archive(control_file, source_root=source,
                     output_directory=parent / "wrong-mode", source_mode="unknown"),
                     "an unknown source mode")

        parameter_path = source / "control-parameter.json"
        parameter_raw = parameter_path.read_bytes()
        original_candidate_loader = CANDIDATE.load_parameter_candidate
        original_source = load_candidate_source(control_file, source)
        original_completion = COMPLETION.complete_parameter(original_source["parameter"])
        assert set(original_completion) == {"schema", "body"}

        def swap_parameter_after_load(document, **input_source):
            frozen = original_candidate_loader(document, **input_source)
            parameter_path.write_bytes(CI.canonical_bytes(POINTED.all_parameters()[1]))
            return frozen

        with patch.object(CANDIDATE, "load_parameter_candidate", side_effect=swap_parameter_after_load) as intake:
            frozen_source = load_candidate_source(control_file, source)
            assert COMPLETION.complete_parameter(frozen_source["parameter"]) == original_completion
        assert intake.call_count == 1
        parameter_path.write_bytes(parameter_raw)
        with patch.object(CANDIDATE, "load_parameter_candidate", side_effect=AssertionError("completion repeats intake")), \
                patch.object(RESULT, "_closed_presentation", side_effect=AssertionError("fresh construction reopens itself")):
            resolved = complete(original_source, "synthetic_regression")
        assert resolved["spec"] == original_completion["body"]["spec"]
        for arguments in ({}, {"root": source, "parameter_raw": parameter_raw},
                          {"parameter_raw": parameter_raw + b"\n"}):
            _rejects(lambda: RESULT._parse_source((source / control_file).read_bytes(), **arguments),
                     "missing, ambiguous or changed exact input")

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

        with patch.object(FIXTURE, "complete", no_work), \
                patch.object(COMPLETION, "FAMILIES", {}), \
                patch.object(POINTED, "construct", no_work), \
                patch.object(POINTED, "validate_parameter", no_work), \
                patch.object(SPEC_CONTRACT, "validate_complete_spec_v3", no_work), \
                patch.object(RESULT.SPEC, "validate_complete", no_work), \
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

        with patch.object(FIXTURE, "complete", no_work):
            _rejects(
                lambda: _run(control_file, source, control_output, operations),
                "a completed result as resume input before starting work")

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
                ("stacked", stacked, PRESENTED, (16, 27, 9)),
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

        original_cases = (
                ("pointed", control_file), ("stacked", "stacked-candidate.json"),
                ("braided-subcategory", "braided-subcategory-candidate.json"))
        for stem, candidate_file in original_cases:
            real_output = parent / (stem + "-production-output")
            with patch.object(FIXTURE, "complete", wraps=complete) as completed:
                real = write_archive(
                    candidate_file, source_root=os.fspath(source),
                    output_directory=os.fspath(real_output),
                    environment=os.environ.copy())
                assert completed.call_count == 1
            with patch.object(FIXTURE, "complete", no_work), \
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
                    inventory = list(RETAINED.retained_roots(None))
                    assert len(inventory) == 1
                    assert inventory[0]["result_id"] == real["result_id"]
                    assert list(RETAINED.retained_roots(None, result_ids={real["result_id"]})) == inventory
                    leaf = real_output / RESULT._SPEC_FILE
                    original = leaf.read_bytes()
                    try:
                        leaf.write_bytes(original + b" ")
                        unavailable = []
                        assert list(RETAINED.retained_roots(None, unavailable=unavailable)) == []
                        assert len(unavailable) == 1 and set(unavailable[0]) == {"input_ordinal", "error_type"}
                        assert list(RETAINED.retained_roots(None, result_ids={real["result_id"]})) == []
                    finally:
                        leaf.write_bytes(original)
                    assert list(RETAINED.retained_roots(None)) == inventory
                    assert list(RETAINED.retained_roots(None, result_ids={real["result_id"]})) == inventory
            assert real["disposition"] == "TERMINAL_COMPLETE_VERIFIED_IDENTITY"
            assert real["complete_exact_nfr_materialized"] is True
            # A completed public read must not import the constructor catalogue,
            # even in a fresh interpreter with no cached scientific modules.
            from autotqft.realization.category_input import export_category_input
            original_files = {p.name: p.read_bytes() for p in real_output.iterdir()}
            cold = subprocess.run([sys.executable, "-B", "-c", """
import sys
from autotqft.realization.category_input import export_category_input
from autotqft.evidence.exact_json import canonical_bytes
sys.stdout.buffer.write(canonical_bytes(export_category_input(sys.argv[1])))
# Original structured records still have a candidate parser; their product
# cutover is separate. Reading must not load dispatch or proposal constructors.
assert not any('autotqft.search.' + name in sys.modules for name in (
    'execution', 'subcategory', 'pointed_quadratic', 'braided_ty', 'representation', 'quantum_group'))
""", os.fspath(real_output)], capture_output=True, check=True, timeout=30)
            assert cold.stdout == CI.canonical_bytes(export_category_input(real_output))
            assert original_files == {p.name: p.read_bytes() for p in real_output.iterdir()}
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
        f"real_archive_fixtures={len(original_cases)} completion_calls=1 reopen_completion_calls=0 "
        "original_artifacts=true read_only=true authority=false")


if __name__ == "__main__":
    main()
