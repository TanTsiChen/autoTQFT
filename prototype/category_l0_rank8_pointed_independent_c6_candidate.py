#!/usr/bin/env python3
"""Independent C6 assurance for the three rank-eight pointed candidates.

The input is the separately archived primary local-verification closure.  This
successor reopens that closure, transports all three complete scalar N/F/R
presentations to the existing independent Atlas F/R implementation, and runs
one fresh Julia process.  It then publishes content-bound independent receipts
and the complete independent implementation/runtime/kernel closure through the
existing closed-artifact archive.

The source archive remains an explicit input on every reopen.  This result is
candidate assurance evidence only: it grants no category identity, external
comparison, novelty, admission, release, writer, or product authority.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import os
from pathlib import Path

import jsonschema

import canonical_identity as CI
import category_l0_rank8_pointed_local_verification_candidate as PRIMARY
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import exact_runtime_attestation_v2 as RUNTIME
import solver_verifier_causal_family_independent_c6 as C6
import solver_verifier_contract as CONTRACT


SCHEMA = "category-l0-rank8-pointed-independent-c6@v1-candidate"
ID_PREFIX = "category-l0-rank8-pointed-independent-c6-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-pointed-independent-c6-implementation-sha256-")
ROUTE_PROFILE = "rank8-pointed-independent-matrix-fusion-braided@v1"
PROPOSITION_PROFILE = "braided-fusion-category-validity@v1"

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_pointed_independent_c6_v1_candidate.schema.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_pointed_independent_c6_candidate.py",
    "prototype/schemas/category_l0_rank8_pointed_independent_c6_v1_candidate.schema.json",
    "prototype/category_l0_rank8_pointed_local_verification_candidate.py",
    "prototype/schemas/category_l0_rank8_pointed_local_verification_v1_candidate.schema.json",
    "prototype/solver_verifier_causal_family_independent_c6.py",
    "prototype/solver_verifier_contract.py",
    "prototype/closed_artifact_archive.py",
    "prototype/closed_artifact_closure.py",
    "prototype/exact_runtime_attestation_v2.py",
    "prototype/canonical_identity.py",
    "requirements.txt",
)
_CHILD_PROFILES = {
    PRIMARY.SCHEMA: "application/json",
    PRIMARY.SUBJECT_SCHEMA: "application/json",
    CONTRACT.RECEIPT_SCHEMA: "application/json",
    C6.INPUT_SCHEMA: "application/json",
    C6.KERNEL_SCHEMA: "application/json",
    C6.IMPLEMENTATION_SCHEMA: "application/json",
    RUNTIME.SCHEMA: "application/json",
    "implementation-source@v1": "text/plain",
    "json-document-source@v1": "application/json",
    "json-schema-source@v1": "application/json",
    "julia-source@v1": "text/plain",
    "python-source@v1": "text/plain",
}
_OPAQUE_SOURCE_SCHEMAS = {
    "json-document-source@v1",
    "json-schema-source@v1",
}
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "equivalence_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
}


class Rank8PointedIndependentC6Rejected(ValueError):
    """The source archive, independent evidence, or durable join failed."""


class Rank8PointedIndependentC6Unavailable(RuntimeError):
    """The fresh independent Julia kernel did not return normally."""


def _reject(message):
    raise Rank8PointedIndependentC6Rejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _parse_json(raw, label):
    if not isinstance(raw, bytes):
        _reject(label + " is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise Rank8PointedIndependentC6Rejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document


def _binding(relative):
    raw = (_ROOT / relative).read_bytes()
    return {"path": relative, "byte_count": len(raw), "sha256": _sha256(raw)}


def _implementation_reference():
    bindings = [_binding(relative) for relative in _SOURCE_PATHS]
    return {
        "implementation_id": IMPLEMENTATION_PREFIX + _sha256(
            CI.canonical_bytes(bindings)),
        "source_bindings": bindings,
    }


@functools.lru_cache(maxsize=1)
def _schema_validator():
    schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _validate_root(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8PointedIndependentC6Rejected(
            "rank-eight pointed C6 root fails its strict schema") from exc
    body = document["body"]
    if document["assurance_id"] != ID_PREFIX + _sha256(
            CI.canonical_bytes(body)):
        _reject("rank-eight pointed C6 identity is stale")
    artifact_ids = [row["artifact_id"] for row in body["artifact_index"]]
    if artifact_ids != sorted(artifact_ids) or len(artifact_ids) != len(
            set(artifact_ids)):
        _reject("rank-eight pointed C6 artifact index changed")
    return document


def _root_document(body):
    exact = _copy_exact(body)
    return _validate_root({
        "schema": SCHEMA,
        "assurance_id": ID_PREFIX + _sha256(CI.canonical_bytes(exact)),
        "body": exact,
    })


def _root_reference(document):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["assurance_id"], SCHEMA, raw)


def _root_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="assurance_artifact",
            occurrence="artifact-%08d" % ordinal,
            reference=reference)
        for ordinal, reference in enumerate(
            document["body"]["artifact_index"], 1))


def _root_loader(raw):
    return _validate_root(_parse_json(raw, "pointed C6 root"))


def _primary_root_loader(raw):
    return PRIMARY._root_loader(raw)


def _subject_loader(raw):
    return PRIMARY._subject_loader(raw)


def _receipt_loader(raw):
    try:
        return CONTRACT.loads_exact_document(raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise Rank8PointedIndependentC6Rejected(
            "pointed C6 receipt is invalid") from exc


def _runtime_loader(raw):
    document = _parse_json(raw, "pointed C6 runtime")
    try:
        return RUNTIME.validate_recorded(document, repo=C6._REPO)
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise Rank8PointedIndependentC6Rejected(
            "pointed C6 runtime binding changed") from exc


def _canonical_json_loader(raw):
    return _parse_json(raw, "pointed C6 evidence")


def _opaque_loader(raw):
    if not isinstance(raw, bytes):
        _reject("pointed C6 source is not exact bytes")
    return raw


def _no_dependencies(_value):
    return ()


@functools.lru_cache(maxsize=1)
def _profile_registry():
    targets = tuple(sorted(_CHILD_PROFILES))
    profiles = [CLOSURE.ArtifactProfile(
        artifact_schema=SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "rank8-pointed-independent-c6-root-content-address@candidate-v1"),
        dependency_extraction_profile=(
            "complete-rank8-pointed-independent-c6-index@v1"),
        dependency_rules=(("assurance_artifact", targets),),
        validator=_root_loader,
        dependency_extractor=_root_occurrences,
    )]
    for schema, media_type in sorted(_CHILD_PROFILES.items()):
        if schema == PRIMARY.SCHEMA:
            loader = _primary_root_loader
        elif schema == PRIMARY.SUBJECT_SCHEMA:
            loader = _subject_loader
        elif schema == CONTRACT.RECEIPT_SCHEMA:
            loader = _receipt_loader
        elif schema == RUNTIME.SCHEMA:
            loader = _runtime_loader
        elif schema in _OPAQUE_SOURCE_SCHEMAS:
            loader = _opaque_loader
        elif media_type == "application/json":
            loader = _canonical_json_loader
        else:
            loader = _opaque_loader
        profiles.append(CLOSURE.ArtifactProfile(
            artifact_schema=schema,
            media_type=media_type,
            byte_validation_profile=(
                "exact-byte-sequence@v1"
                if schema in _OPAQUE_SOURCE_SCHEMAS or
                   media_type != "application/json"
                else "autotqft-exact-json@v1"),
            identity_validation_profile=(
                "rank8-pointed-independent-c6-child-content-address@candidate-v1"),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=loader,
            dependency_extractor=_no_dependencies,
        ))
    return CLOSURE.compile_candidate_profile_registry(tuple(profiles))


def _open_primary(archive_directory, manifest_id):
    try:
        summary = PRIMARY.reopen(archive_directory, manifest_id)
        archive = PRIMARY.ARCHIVE.open_archive_session(
            PRIMARY._profile_registry())
        resolved = archive.load(str(Path(archive_directory).absolute()), manifest_id)
    except (
            PRIMARY.Rank8PointedLocalVerificationRejected,
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise Rank8PointedIndependentC6Rejected(
            "pointed C6 source archive did not physically reopen") from exc
    if PRIMARY._deep_validate(resolved) != summary:
        _reject("pointed C6 source archive changed between reopens")
    root_id = resolved.root_ids[0]
    root_raw = resolved.artifact_bytes(root_id)
    root = PRIMARY._root_loader(root_raw)
    return summary, resolved, root, root_raw


def _source_inventory(resolved, root):
    fusion = []
    braided = []
    rows = []
    for row in root["body"]["rows"]:
        subject = row["subject"]
        subject_raw = resolved.artifact_bytes(subject["artifact_id"])
        spec = _subject_loader(subject_raw)
        receipt_raw = resolved.artifact_bytes(row["receipt"]["artifact_id"])
        receipt = _receipt_loader(receipt_raw)
        body = receipt["body"]
        if (
                body["subject"] != subject or
                body["outcome"] != "PROVED" or
                body["proposition_profile"] != PROPOSITION_PROFILE or
                [trace["predicate_id"] for trace in body["execution_trace"]]
                    != ["contract", "fusion_coherence", "braided_coherence"] or
                any(trace["outcome"] != "PROVED"
                    for trace in body["execution_trace"])):
            _reject("pointed C6 source lacks one complete positive receipt")
        common = {"presentation": subject, "spec": spec}
        fusion.append(common)
        braided.append({
            **common,
            "parent_fusion_presentation": subject,
        })
        rows.append({
            "workload_ordinal": row["workload_ordinal"],
            "ring_ordinal": row["ring_ordinal"],
            "subject": _copy_exact(subject),
            "subject_raw": subject_raw,
            "primary_receipt": receipt,
            "primary_receipt_reference": _copy_exact(row["receipt"]),
            "primary_receipt_raw": receipt_raw,
        })
    return fusion, braided, rows


def _predicate_plan():
    return [{
        "predicate_id": "contract",
        "cost_class": "C0_contract_bytes",
        "depends_on": [],
        "proposition": "rank8-pointed-primary-archive-transport-binding@v1",
    }, {
        "predicate_id": "fusion_coherence",
        "cost_class": "C4_global_coherence",
        "depends_on": ["contract"],
        "proposition": "independent-exact-fusion-category-validity@v1",
    }, {
        "predicate_id": "braided_coherence",
        "cost_class": "C5_child_profile",
        "depends_on": ["fusion_coherence"],
        "proposition": "independent-exact-braided-category-validity@v1",
    }]


def _put(store, reference, raw):
    C6._reference_matches_raw(reference, raw, "pointed independent C6 evidence")
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        _reject("pointed independent C6 artifact identity collided")
    store[reference["artifact_id"]] = (reference, raw)


def _execute(source_summary, source_root, source_root_raw, fusion, braided, rows,
             environment):
    input_state = C6._input_document(
        source_summary["verification_id"], fusion, braided)
    (implementation, implementation_raw, implementation_reference,
     component_closure, sources) = C6._implementation_snapshot()
    clean = C6._scrubbed_environment(environment)
    try:
        runtime = RUNTIME.observe(
            clean, observation_context=RUNTIME.OBSERVATION_CONTEXT,
            operational_timeout_seconds=None, repo=C6._REPO)
        kernel, kernel_raw = C6._run_kernel(input_state, runtime, clean)
    except C6.CausalFamilyIndependentC6Unavailable as exc:
        raise Rank8PointedIndependentC6Unavailable(
            "pointed independent C6 kernel did not close") from exc
    runtime_raw = CI.canonical_bytes(runtime)
    runtime_reference = CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, runtime_raw)
    kernel_reference = CONTRACT.artifact_reference(
        C6.KERNEL_PREFIX + C6._sha256(kernel_raw), C6.KERNEL_SCHEMA, kernel_raw)
    input_reference = input_state["reference"]
    source_root_reference = CONTRACT.artifact_reference(
        source_root["verification_id"], PRIMARY.SCHEMA, source_root_raw)
    f_by_id = {
        row["presentation_id"]: row["fusion"]
        for row in kernel["fusion_results"]}
    r_by_id = {
        row["presentation_id"]: row
        for row in kernel["braided_results"]}
    artifacts = {}
    _put(artifacts, source_root_reference, source_root_raw)
    _put(artifacts, implementation_reference, implementation_raw)
    _put(artifacts, runtime_reference, runtime_raw)
    _put(artifacts, input_reference, input_state["raw"])
    _put(artifacts, kernel_reference, kernel_raw)
    for component in implementation["body"]["components"]:
        _put(
            artifacts, component["artifact"],
            sources[component["logical_name"]])
    output_rows = []
    for row in rows:
        subject = row["subject"]
        presentation_id = subject["artifact_id"]
        fusion_stage = f_by_id[presentation_id]
        braided_stage = r_by_id[presentation_id]["braided"]
        outcome = (
            fusion_stage["outcome"] if fusion_stage["outcome"] != "PROVED"
            else braided_stage["outcome"])
        trace = [{
            "predicate_id": "contract",
            "outcome": "PROVED",
            "evidence_artifacts": [input_reference],
        }, {
            "predicate_id": "fusion_coherence",
            "outcome": fusion_stage["outcome"],
            "evidence_artifacts": [kernel_reference],
        }]
        if fusion_stage["outcome"] == "PROVED":
            trace.append({
                "predicate_id": "braided_coherence",
                "outcome": braided_stage["outcome"],
                "evidence_artifacts": [kernel_reference],
            })
        primary = row["primary_receipt"]
        receipt = CONTRACT.build_independent_object_receipt(
            subject=subject,
            proposition_profile=PROPOSITION_PROFILE,
            verification_route_profile=ROUTE_PROFILE,
            runtime_contract=runtime_reference,
            implementation=implementation_reference,
            component_closure=component_closure,
            primary_receipt_id=primary["receipt_id"],
            primary_implementation_id=primary["body"]["implementation"][
                "artifact_id"],
            predicate_plan=_predicate_plan(),
            execution_trace=trace,
            outcome=outcome)
        receipt_raw = CI.canonical_bytes(receipt)
        receipt_reference = CONTRACT.document_reference(receipt)
        _put(artifacts, subject, row["subject_raw"])
        _put(
            artifacts, row["primary_receipt_reference"],
            row["primary_receipt_raw"])
        _put(artifacts, receipt_reference, receipt_raw)
        output_rows.append({
            "workload_ordinal": row["workload_ordinal"],
            "ring_ordinal": row["ring_ordinal"],
            "subject": _copy_exact(subject),
            "primary_receipt": _copy_exact(
                row["primary_receipt_reference"]),
            "independent_receipt": receipt_reference,
            "fusion_outcome": fusion_stage["outcome"],
            "braided_outcome": braided_stage["outcome"],
            "outcome": outcome,
        })
    return {
        "source_root_reference": source_root_reference,
        "implementation": implementation,
        "implementation_reference": implementation_reference,
        "runtime_reference": runtime_reference,
        "input_reference": input_reference,
        "kernel_reference": kernel_reference,
        "kernel": kernel,
        "rows": output_rows,
        "artifacts": artifacts,
    }


def _build_body(source_manifest_id, execution):
    rows = execution["rows"]
    all_proved = all(row["outcome"] == "PROVED" for row in rows)
    return {
        "implementation": _implementation_reference(),
        "source_verification_manifest_id": source_manifest_id,
        "source_verification": execution["source_root_reference"],
        "independent_implementation": execution["implementation_reference"],
        "runtime_contract": execution["runtime_reference"],
        "kernel_input": execution["input_reference"],
        "kernel_result": execution["kernel_reference"],
        "rows": rows,
        "artifact_index": sorted(
            [reference for reference, _raw in execution["artifacts"].values()],
            key=lambda row: row["artifact_id"]),
        "member_count": 3,
        "fusion_execution_count": execution["kernel"][
            "fusion_execution_count"],
        "braided_execution_count": execution["kernel"][
            "braided_kernel_execution_count"],
        "one_fresh_independent_process": True,
        "primary_implementation_excluded_from_independent_kernel": True,
        "every_primary_and_independent_outcome_proved": all_proved,
        "independent_c6_assurance_established": all_proved,
        "solver_invoked": False,
        "independent_c7_executed": False,
        **dict(_FALSE_AUTHORITIES),
    }


def _deep_validate(resolved, source_archive_directory, source_manifest_id):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("pointed C6 reopen is not a resolved closure")
    if len(resolved.root_ids) != 1:
        _reject("pointed C6 closure has the wrong root count")
    root_id = resolved.root_ids[0]
    root = _root_loader(resolved.artifact_bytes(root_id))
    if root["assurance_id"] != root_id:
        _reject("pointed C6 root identity changed")
    body = root["body"]
    if (
            body["implementation"] != _implementation_reference() or
            body["source_verification_manifest_id"] != source_manifest_id):
        _reject("pointed C6 implementation or source manifest changed")
    indexed = {row["artifact_id"]: row for row in body["artifact_index"]}
    closure_children = set(resolved.artifact_ids) - {
        root_id, resolved.manifest["body"]["profile_registry"]["artifact_id"]}
    if set(indexed) != closure_children:
        _reject("pointed C6 index differs from its physical closure")

    source_summary, source_resolved, source_root, source_root_raw = (
        _open_primary(source_archive_directory, source_manifest_id))
    source_reference = CONTRACT.artifact_reference(
        source_root["verification_id"], PRIMARY.SCHEMA, source_root_raw)
    if (
            body["source_verification"] != source_reference or
            resolved.artifact_bytes(source_reference["artifact_id"]) !=
                source_root_raw):
        _reject("pointed C6 source verification root changed")
    fusion, braided, source_rows = _source_inventory(
        source_resolved, source_root)
    input_state = C6._input_document(
        source_summary["verification_id"], fusion, braided)
    if (
            body["kernel_input"] != input_state["reference"] or
            resolved.artifact_bytes(input_state["reference"]["artifact_id"]) !=
                input_state["raw"]):
        _reject("pointed C6 independent input changed")
    (implementation, implementation_raw, implementation_reference,
     component_closure, sources) = C6._implementation_snapshot()
    if body["independent_implementation"] != implementation_reference:
        _reject("pointed C6 independent implementation changed")
    if resolved.artifact_bytes(
            implementation_reference["artifact_id"]) != implementation_raw:
        _reject("pointed C6 independent implementation bytes changed")
    for component in implementation["body"]["components"]:
        reference = component["artifact"]
        if resolved.artifact_bytes(reference["artifact_id"]) != sources[
                component["logical_name"]]:
            _reject("pointed C6 independent source bytes changed")
    runtime_raw = resolved.artifact_bytes(body["runtime_contract"]["artifact_id"])
    runtime = _runtime_loader(runtime_raw)
    if CONTRACT.artifact_reference(
            runtime["attestation_id"], RUNTIME.SCHEMA,
            runtime_raw) != body["runtime_contract"]:
        _reject("pointed C6 runtime reference changed")
    kernel_raw = resolved.artifact_bytes(body["kernel_result"]["artifact_id"])
    kernel = C6._validate_kernel(
        _canonical_json_loader(kernel_raw), input_state["document"])
    if CONTRACT.artifact_reference(
            C6.KERNEL_PREFIX + C6._sha256(kernel_raw), C6.KERNEL_SCHEMA,
            kernel_raw) != body["kernel_result"]:
        _reject("pointed C6 kernel reference changed")
    f_by_id = {
        row["presentation_id"]: row["fusion"]
        for row in kernel["fusion_results"]}
    r_by_id = {
        row["presentation_id"]: row["braided"]
        for row in kernel["braided_results"]}
    recursively_referenced = {
        body["source_verification"]["artifact_id"]:
            body["source_verification"],
        implementation_reference["artifact_id"]: implementation_reference,
        body["runtime_contract"]["artifact_id"]: body["runtime_contract"],
        body["kernel_input"]["artifact_id"]: body["kernel_input"],
        body["kernel_result"]["artifact_id"]: body["kernel_result"],
    }
    for component in implementation["body"]["components"]:
        reference = component["artifact"]
        recursively_referenced[reference["artifact_id"]] = reference
    receipt_ids = []
    for source_row, row in zip(source_rows, body["rows"]):
        if (
                row["workload_ordinal"] != source_row["workload_ordinal"] or
                row["ring_ordinal"] != source_row["ring_ordinal"] or
                row["subject"] != source_row["subject"] or
                row["primary_receipt"] !=
                    source_row["primary_receipt_reference"]):
            _reject("pointed C6 row changed its primary binding")
        for reference, raw in (
                (row["subject"], source_row["subject_raw"]),
                (row["primary_receipt"], source_row["primary_receipt_raw"])):
            if resolved.artifact_bytes(reference["artifact_id"]) != raw:
                _reject("pointed C6 copied primary bytes changed")
            recursively_referenced[reference["artifact_id"]] = reference
        receipt_raw = resolved.artifact_bytes(
            row["independent_receipt"]["artifact_id"])
        receipt = _receipt_loader(receipt_raw)
        primary = source_row["primary_receipt"]
        presentation_id = row["subject"]["artifact_id"]
        if (
                CONTRACT.document_reference(receipt) !=
                    row["independent_receipt"] or
                receipt["body"]["subject"] != row["subject"] or
                receipt["body"]["proposition_profile"] !=
                    PROPOSITION_PROFILE or
                receipt["body"]["verification_route_profile"] !=
                    ROUTE_PROFILE or
                receipt["body"]["parent_receipt_ids"] != [
                    primary["receipt_id"]] or
                receipt["body"]["parent_implementation_ids"] != [
                    primary["body"]["implementation"]["artifact_id"]] or
                receipt["body"]["implementation"] !=
                    implementation_reference or
                receipt["body"]["component_closure"] != component_closure or
                receipt["body"]["runtime_contract"] !=
                    body["runtime_contract"] or
                [trace["predicate_id"] for trace in receipt["body"][
                    "execution_trace"]] != [
                        "contract", "fusion_coherence", "braided_coherence"] or
                any(trace["outcome"] != "PROVED" for trace in receipt[
                    "body"]["execution_trace"]) or
                receipt["body"]["outcome"] != "PROVED" or
                row["fusion_outcome"] != f_by_id[presentation_id]["outcome"] or
                row["braided_outcome"] != r_by_id[presentation_id]["outcome"] or
                row["outcome"] != "PROVED"):
            _reject("pointed C6 independent receipt changed")
        recursively_referenced[row["independent_receipt"][
            "artifact_id"]] = row["independent_receipt"]
        receipt_ids.append(receipt["receipt_id"])
    if (
            body["fusion_execution_count"] != 3 or
            body["braided_execution_count"] != 3 or
            not body["every_primary_and_independent_outcome_proved"] or
            not body["independent_c6_assurance_established"]):
        _reject("pointed C6 positive accounting changed")
    if set(recursively_referenced) != set(indexed):
        _reject("pointed C6 retained an extra or missing artifact")
    if any(indexed[artifact_id] != reference
           for artifact_id, reference in recursively_referenced.items()):
        _reject("pointed C6 artifact reference changed")
    return {
        "assurance_id": root["assurance_id"],
        "manifest_id": resolved.manifest_id,
        "source_verification_id": source_summary["verification_id"],
        "source_verification_manifest_id": source_manifest_id,
        "member_count": 3,
        "workload_ordinals": [row["workload_ordinal"] for row in body["rows"]],
        "ring_ordinals": [row["ring_ordinal"] for row in body["rows"]],
        "independent_receipt_ids": receipt_ids,
        "fusion_execution_count": 3,
        "braided_execution_count": 3,
        "every_primary_and_independent_outcome_proved": True,
        "independent_c6_assurance_established": True,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def run_real(source_archive_directory, source_manifest_id, output_directory,
             *, environment=None):
    output = Path(output_directory).absolute()
    if output.exists() or output.is_symlink() or not output.parent.is_dir():
        _reject("pointed C6 output must be one fresh directory")
    source_summary, source_resolved, source_root, source_root_raw = (
        _open_primary(source_archive_directory, source_manifest_id))
    fusion, braided, rows = _source_inventory(source_resolved, source_root)
    execution = _execute(
        source_summary, source_root, source_root_raw, fusion, braided, rows,
        os.environ.copy() if environment is None else environment)
    body = _build_body(source_manifest_id, execution)
    root = _root_document(body)
    root_raw = CI.canonical_bytes(root)
    root_reference = _root_reference(root)
    assignments = list(execution["artifacts"].values())
    assignments.append((root_reference, root_raw))
    registry = _profile_registry()
    resolved, _canonical = CLOSURE.build_and_resolve_closure(
        [root_reference], assignments, registry)
    archive = ARCHIVE.open_archive_session(registry)
    result = archive.archive(resolved, str(output))
    reopened = archive.load(str(output), result["manifest_id"])
    return _deep_validate(
        reopened, source_archive_directory, source_manifest_id)


def reopen(source_archive_directory, source_manifest_id,
           assurance_archive_directory, assurance_manifest_id):
    archive = ARCHIVE.open_archive_session(_profile_registry())
    try:
        resolved = archive.load(
            str(Path(assurance_archive_directory).absolute()),
            assurance_manifest_id)
    except Exception as exc:
        raise Rank8PointedIndependentC6Rejected(
            "rank-eight pointed C6 archive did not reopen") from exc
    return _deep_validate(
        resolved, source_archive_directory, source_manifest_id)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--source-archive")
    parser.add_argument("--source-manifest-id")
    parser.add_argument("--output-dir")
    parser.add_argument("--reopen-manifest-id")
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print("rank8 pointed independent C6: UNRUN (explicit --run-real required)")
        return 0
    for field in ("source_archive", "source_manifest_id", "output_dir"):
        if not getattr(arguments, field):
            parser.error("--run-real requires --" + field.replace("_", "-"))
    if arguments.reopen_manifest_id:
        result = reopen(
            arguments.source_archive, arguments.source_manifest_id,
            arguments.output_dir, arguments.reopen_manifest_id)
    else:
        result = run_real(
            arguments.source_archive, arguments.source_manifest_id,
            arguments.output_dir, environment=os.environ.copy())
    print(CI.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
