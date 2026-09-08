#!/usr/bin/env python3
"""Join complete proved matrix pairs to the existing category-v2 layer.

Fresh pairs consume the general executor directly; historical Z5 bundles keep
their read-only entrypoint. Both preserve each endpoint's positive parent proof
and share the existing complete C7 replayer and partition/archive owner. The
validated parent-kernel provenance is projected into a separately retained
mathematical result for the unchanged generic replayer.

The pair adapter decides one frozen pair only.  A thin optional assembler feeds
terminal adapted pairs into the existing selected-scope, partition, exact
closure, and root-last archive owners.  It adds no pair algorithm or schema and
grants no stable category identity, global quotient, census, novelty, release,
writer, or product authority.
"""

from __future__ import annotations

import hashlib
from functools import lru_cache
from pathlib import Path, PurePosixPath
import tempfile

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import cyclic_near_group_seed_survivor_equivalence as EQUIVALENCE
import cyclic_near_group_seed_survivor_verification as SURVIVOR
import exact_runtime_attestation as RUNTIME
import solver_verifier_category_v2_candidate as CATEGORY_V2
import solver_verifier_category_v2_matrix_pair_adapter as MATRIX_PAIR
import solver_verifier_contract as CONTRACT
import solver_verifier_equivalence_executor as PAIR
import solver_verifier_frozen_family as FAMILY
import solver_verifier_matrix_equivalence_executor as MATRIX_EXECUTOR
from autotqft.verification import closed_object as OBJECT
from autotqft.evidence import files as FILES


class SurvivorCategoryV2HandoffRejected(ValueError):
    """The reopened pair could not cross the exact category-v2 boundary."""


def _reject(message):
    raise SurvivorCategoryV2HandoffRejected(message)


def _occurrence(role, occurrence, reference):
    return CLOSURE.DependencyOccurrence(
        role=role, occurrence=occurrence, reference=reference)


def _proved_parent_family_occurrences(document):
    rows = []
    for index, member in enumerate(document["body"]["members"]):
        rows.extend((
            _occurrence(
                "proved_parent_subject", "subject-%08d" % index,
                member["subject"]),
            _occurrence(
                "proved_parent_receipt", "receipt-%08d" % index,
                member["parent_receipt"]),
        ))
    return tuple(rows)


def _proved_parent_pair_occurrences(document):
    rows = [
        _occurrence(
            "proved_parent_family", "family",
            document["body"]["frozen_parent_family"]),
    ]
    rows.extend(_proved_parent_family_occurrences(document))
    return tuple(rows)


Z5_CATEGORY_V2_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "0427fdc42808b0e8a120bd5edb77be9e63068787f3c0f51ecfb9dfbd8f6a995d")

_SOURCE_MEDIA = {
    "implementation-source@v1": "text/plain",
    "json-document-source@v1": "application/json",
    "json-schema-source@v1": "application/json",
    "julia-source@v1": "text/plain",
    "python-source@v1": "text/plain",
}


def _profile(
        schema, rules, validator, extractor, identity_profile, *,
        media_type="application/json", canonical_json=True):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type=media_type,
        byte_validation_profile=(
            "autotqft-exact-json@v1" if canonical_json else
            "duplicate-key-rejecting-json-bytes@v1"),
        identity_validation_profile=identity_profile,
        dependency_extraction_profile=(
            "fixed-z5-survivor-occurrences@candidate-v1" if rules else
            "no-dependencies@v1"),
        dependency_rules=rules,
        validator=validator,
        dependency_extractor=extractor)


def _source_profile(schema, media_type):
    def validate(raw):
        if not isinstance(raw, bytes):
            _reject("Z5 closure source is not exact bytes")
        return raw

    return _profile(
        schema, (), validate, lambda _raw: (),
        "z5-existing-opaque-artifact-identity-" + schema + "@v1",
        media_type=media_type, canonical_json=False)


def _loads_recorded_runtime(raw):
    document = CLOSURE.parse_canonical_exact_json(raw)
    RUNTIME.validate_recorded(document)
    return document


def _loads_closed_object_kernel(raw):
    document = CLOSURE.parse_canonical_exact_json(raw)
    OBJECT.validate_closed_object_kernel(
        document, document.get("categorical_profile"))
    return document


def _loads_closed_object_implementation(raw):
    document = CLOSURE.parse_canonical_exact_json(raw)
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "canonicalizer", "digest_algorithm",
                "implementation_id", "body"} or
            document.get("schema") != OBJECT.IMPLEMENTATION_SCHEMA or
            document.get("canonicalizer") != CONTRACT.CANONICALIZER or
            document.get("digest_algorithm") != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document.get("body"), dict)):
        _reject("Z5 closed-object implementation contract changed")
    body = document["body"]
    false_fields = (
        "unknown_coordinates_selected", "solver_invoked",
        "solution_family_exhaustion_authority", "equivalence_authority",
        "global_quotient_authority", "category_identity_authority",
        "admission_authority", "writer_authority", "product_authority",
    )
    if (
            set(body) != {
                "authority", "implementation_profile", "components",
                *false_fields} or
            body["authority"] != OBJECT.IMPLEMENTATION_AUTHORITY or
            body["implementation_profile"] !=
                "exact-spec-v3-scalar-or-multiplicity-closed-object@v1" or
            any(body[field] is not False for field in false_fields) or
            not isinstance(body["components"], list)):
        _reject("Z5 closed-object implementation crossed its authority")
    logical_names = []
    artifact_ids = []
    for row in body["components"]:
        if (
                not isinstance(row, dict) or
                set(row) != {"logical_name", "artifact"} or
                not isinstance(row["logical_name"], str) or
                not row["logical_name"]):
            _reject("Z5 closed-object implementation component is malformed")
        logical_name = row["logical_name"]
        reference = row["artifact"]
        CONTRACT._validate_artifact_reference(reference)
        suffix = logical_name.rsplit(".", 1)[-1]
        expected_schema = (
            "julia-source@v1" if suffix == "jl" else
            "json-schema-source@v1" if (
                suffix == "json" and (
                    "/schemas/" in logical_name or
                    logical_name.endswith(".schema.json"))) else
            "json-document-source@v1" if suffix == "json" else
            "python-source@v1" if suffix == "py" else
            "implementation-source@v1")
        expected_media = _SOURCE_MEDIA[expected_schema]
        expected_id = "closed-object-component-sha256-" + hashlib.sha256(
            CI.canonical_bytes([
                "autotqft-closed-object-component@v1", logical_name,
                reference["sha256"]])).hexdigest()
        if (
                reference["artifact_schema"] != expected_schema or
                reference["media_type"] != expected_media or
                reference["artifact_id"] != expected_id):
            _reject("Z5 closed-object implementation binding changed")
        logical_names.append(logical_name)
        artifact_ids.append(reference["artifact_id"])
    if (
            not logical_names or logical_names != sorted(set(logical_names)) or
            any(PurePosixPath(name).is_absolute() or ".." in PurePosixPath(name).parts or
                PurePosixPath(name).as_posix() != name or "\\" in name
                for name in logical_names) or
            len(artifact_ids) != len(set(artifact_ids))):
        _reject("Z5 closed-object implementation closure changed")
    expected_id = "closed-object-implementation-sha256-" + hashlib.sha256(
        CI.canonical_bytes([
            "autotqft-closed-object-implementation@v1", body])).hexdigest()
    if document["implementation_id"] != expected_id:
        _reject("Z5 closed-object implementation identity changed")
    return document


def _implementation_occurrences(document):
    return tuple(
        _occurrence(
            "validator_component", "component-%08d" % index,
            row["artifact"])
        for index, row in enumerate(document["body"]["components"]))


def _loads_positive_parent_receipt(raw):
    document = CONTRACT.loads_exact_document(raw)
    body = document["body"]
    if (
            body["verifier_role"] != "primary_exact" or
            body["verification_scope"] != "one_closed_presentation" or
            body["subject"]["artifact_schema"] != SURVIVOR.SUBJECT_SCHEMA or
            body["proposition_profile"] != "fusion-category-validity@v1" or
            body["verification_route_profile"] !=
                "exact-matrix-closed-object@v1" or
            body["runtime_contract"]["artifact_schema"] != RUNTIME.SCHEMA or
            body["implementation"]["artifact_schema"] !=
                OBJECT.IMPLEMENTATION_SCHEMA or
            any(reference["artifact_schema"] not in _SOURCE_MEDIA
                for reference in body["component_closure"]) or
            any(reference["artifact_schema"] != OBJECT.KERNEL_SCHEMA
                for trace in body["execution_trace"]
                for reference in trace["evidence_artifacts"]) or
            body["outcome"] != "PROVED" or
            body["parent_receipt_ids"] or
            body["parent_implementation_ids"] or
            body["fresh_process"] is not False or
            body["independent_from_parent"] is not False):
        _reject("Z5 local-validity receipt is not a proved primary parent")
    return document


def _receipt_occurrences(document):
    body = document["body"]
    rows = [
        _occurrence("verified_subject", "subject", body["subject"]),
        _occurrence("runtime_contract", "runtime", body["runtime_contract"]),
        _occurrence(
            "verifier_implementation", "implementation",
            body["implementation"]),
    ]
    rows.extend(
        _occurrence(
            "validator_component", "component-%08d" % index, reference)
        for index, reference in enumerate(body["component_closure"]))
    rows.extend(
        _occurrence(
            "predicate_evidence", "trace-%08d-evidence-%08d" % (
                trace_index, evidence_index), reference)
        for trace_index, trace in enumerate(body["execution_trace"])
        for evidence_index, reference in enumerate(trace["evidence_artifacts"]))
    return tuple(rows)


@lru_cache(maxsize=1)
def _compile_z5_category_v2_profile_registry_unchecked():
    """Compile only the 17 artifact types in the fixed Z5 proposition."""
    no_dependencies = lambda _document: ()
    profiles = (
        _profile(
            SURVIVOR.SUBJECT_SCHEMA, (),
            lambda raw: MATRIX_PAIR.loads_matrix_presentation_artifact(
                raw, "spec@v3"),
            no_dependencies,
            "z5-matrix-complete-nf-exact-byte-content-address@candidate-v1",
            canonical_json=False),
        _profile(
            RUNTIME.SCHEMA, (), _loads_recorded_runtime, no_dependencies,
            "z5-recorded-exact-runtime-content-address@candidate-v1"),
        *tuple(_source_profile(schema, media_type)
               for schema, media_type in sorted(_SOURCE_MEDIA.items())),
        _profile(
            MATRIX_PAIR.PAIR_RESULT_SCHEMA, (),
            MATRIX_PAIR.loads_pair_result_artifact, no_dependencies,
            "matrix-pair-result-exact-byte-content-address@candidate-v1",
            canonical_json=False),
        _profile(
            MATRIX_PAIR.PROVED_PARENT_REPLAY_SCHEMA, (),
            MATRIX_PAIR.loads_proved_parent_replay_receipt_artifact,
            no_dependencies,
            "matrix-proved-parent-pair-replay-exact-byte-content-address@"
            "candidate-v1",
            canonical_json=False),
        _profile(
            CATEGORY_V2.PAIR_SCHEMA, (
                ("pair_subject_local_validity", (CONTRACT.RECEIPT_SCHEMA,)),
                ("pair_subject_presentation", (SURVIVOR.SUBJECT_SCHEMA,)),
                ("pair_terminal_evidence", tuple(sorted((
                    MATRIX_PAIR.PAIR_RESULT_SCHEMA,
                    MATRIX_PAIR.PROVED_PARENT_REPLAY_SCHEMA,
                    PAIR.PAIR_SCHEMA,
                )))),
            ), CATEGORY_V2.loads_pair_disposition,
            CATEGORY_V2.artifact_occurrences,
            "z5-proved-parent-category-v2-pair-content-address@candidate-v1"),
        _profile(
            OBJECT.IMPLEMENTATION_SCHEMA, (
                ("validator_component", tuple(sorted(_SOURCE_MEDIA))),
            ), _loads_closed_object_implementation,
            _implementation_occurrences,
            "z5-closed-object-implementation-content-address@candidate-v1"),
        _profile(
            OBJECT.KERNEL_SCHEMA, (), _loads_closed_object_kernel,
            no_dependencies,
            "z5-closed-object-kernel-content-address@candidate-v1"),
        _profile(
            PAIR.PAIR_SCHEMA, (
                ("proved_parent_family", (FAMILY.SCHEMA,)),
                ("proved_parent_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
                ("proved_parent_subject", (SURVIVOR.SUBJECT_SCHEMA,)),
            ), PAIR.loads_exact_presentation_pair,
            _proved_parent_pair_occurrences,
            "z5-exact-proved-parent-pair-content-address@candidate-v1"),
        _profile(
            FAMILY.SCHEMA, (
                ("proved_parent_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
                ("proved_parent_subject", (SURVIVOR.SUBJECT_SCHEMA,)),
            ), FAMILY.loads_exact_frozen_parent_family,
            _proved_parent_family_occurrences,
            "z5-frozen-proved-parent-family-content-address@candidate-v1"),
        _profile(
            CATEGORY_V2.SCOPE_SCHEMA, (
                ("scope_member_local_validity", (CONTRACT.RECEIPT_SCHEMA,)),
                ("scope_member_presentation", (SURVIVOR.SUBJECT_SCHEMA,)),
            ), CATEGORY_V2.loads_selected_scope,
            CATEGORY_V2.artifact_occurrences,
            "category-v2-selected-scope-content-address@v1"),
        _profile(
            CATEGORY_V2.PARTITION_SCHEMA, (
                ("pair_disposition", (CATEGORY_V2.PAIR_SCHEMA,)),
                ("selected_scope", (CATEGORY_V2.SCOPE_SCHEMA,)),
            ), CATEGORY_V2.loads_partition, CATEGORY_V2.artifact_occurrences,
            "category-v2-selected-partition-content-address@v1"),
        _profile(
            CONTRACT.RECEIPT_SCHEMA, (
                ("predicate_evidence", (OBJECT.KERNEL_SCHEMA,)),
                ("runtime_contract", (RUNTIME.SCHEMA,)),
                ("validator_component", tuple(sorted(_SOURCE_MEDIA))),
                ("verified_subject", (SURVIVOR.SUBJECT_SCHEMA,)),
                ("verifier_implementation", (
                    OBJECT.IMPLEMENTATION_SCHEMA,)),
            ), _loads_positive_parent_receipt, _receipt_occurrences,
            "z5-positive-primary-receipt-content-address@candidate-v1"),
    )
    registry = CLOSURE.compile_candidate_profile_registry(profiles)
    schemas = tuple(row["artifact_schema"]
                    for row in registry.document["body"]["profiles"])
    if len(schemas) != 17 or schemas != tuple(sorted({
            SURVIVOR.SUBJECT_SCHEMA,
            RUNTIME.SCHEMA,
            *_SOURCE_MEDIA,
            MATRIX_PAIR.PAIR_RESULT_SCHEMA,
            MATRIX_PAIR.PROVED_PARENT_REPLAY_SCHEMA,
            CATEGORY_V2.PAIR_SCHEMA,
            OBJECT.IMPLEMENTATION_SCHEMA,
            OBJECT.KERNEL_SCHEMA,
            PAIR.PAIR_SCHEMA,
            FAMILY.SCHEMA,
            CATEGORY_V2.SCOPE_SCHEMA,
            CATEGORY_V2.PARTITION_SCHEMA,
            CONTRACT.RECEIPT_SCHEMA,
    })):
        _reject("Z5 closure profile universe changed")
    return registry


def _z5_category_v2_profile_registry():
    registry = _compile_z5_category_v2_profile_registry_unchecked()
    if registry.document["registry_id"] != (
            Z5_CATEGORY_V2_PROFILE_REGISTRY_ID):
        _reject("Z5 matrix handoff profile registry differs from its binding")
    return registry


def _bound_raw(path, reference, label):
    raw = FILES.read_regular(path, label)
    try:
        observed = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            label + " has an invalid exact-byte reference") from exc
    if observed != reference:
        _reject(label + " bytes differ from the reopened archive reference")
    return raw


def _put_assignment(store, reference, raw, label):
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            label + " is not one exact artifact assignment") from exc
    if expected != reference:
        _reject(label + " bytes differ from their compact reference")
    prior = store.get(reference["artifact_id"])
    assignment = (reference, raw)
    if prior is not None and prior != assignment:
        _reject(label + " collides with unequal exact bytes")
    store[reference["artifact_id"]] = assignment


def _reopen_terminal_materials(output_root):
    # The archive owner checks the whole source/family/pair proof closure once.
    # Bound rereads below preserve those exact bytes for the native consumer;
    # they do not implement a second family or positive-parent validator.
    document = EQUIVALENCE.reopen_equivalence(output_root)
    body = document["body"]
    if (
            body["terminal_pair_decision"] is not True or
            body["matrix_pair_outcome"] not in {"EQUIVALENT", "DISTINCT"}):
        _reject("survivor pair archive has no terminal matrix decision")
    output = Path(output_root).absolute().resolve(strict=True)
    paths = {row["reference"]["artifact_id"]: output / row["file"]
             for row in body["artifact_index"]}

    def bound(reference):
        try:
            path = paths[reference["artifact_id"]]
        except KeyError as exc:
            raise SurvivorCategoryV2HandoffRejected(
                "survivor pair omitted a bound dependency") from exc
        return path, _bound_raw(path, reference, "survivor pair dependency")

    pair_reference = body["exact_presentation_pair"]
    pair_path, pair_raw = bound(pair_reference)
    pair = PAIR.loads_exact_presentation_pair(pair_raw)
    kernel_reference = body["matrix_pair_kernel"]
    _kernel_path, kernel_raw = bound(kernel_reference)
    source_assignments = {}

    def retain(reference):
        path, raw = bound(reference)
        _put_assignment(source_assignments, reference, raw,
                        "proved-parent dependency")
        return path, raw

    retain(pair["body"]["frozen_parent_family"])
    endpoints = []
    for member in pair["body"]["members"]:
        subject, parent_receipt = member["subject"], member["parent_receipt"]
        subject_path, _subject_raw = retain(subject)
        _parent_path, parent_raw = retain(parent_receipt)
        parent = CONTRACT.loads_exact_document(parent_raw)
        for reference in SURVIVOR._artifact_references(parent).values():
            retain(reference)
        endpoints.append({
            "presentation_path": subject_path,
            "presentation_reference": subject,
            "parent_receipt_reference": parent_receipt,
            "parent_receipt_raw": parent_raw,
        })
    return {
        "document": document,
        "pair": pair,
        "pair_path": pair_path,
        "pair_reference": pair_reference,
        "pair_raw": pair_raw,
        "candidate": endpoints[0],
        "reference": endpoints[1],
        "kernel_raw": kernel_raw,
        "kernel_reference": kernel_reference,
        "source_artifact_assignments": tuple(
            source_assignments[key] for key in sorted(source_assignments)),
    }


def _mathematical_kernel_projection(pair, kernel_raw):
    try:
        kernel = CI.loads_exact_json(kernel_raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "matrix pair kernel is not exact JSON") from exc
    if CI.canonical_bytes(kernel) != kernel_raw:
        _reject("matrix pair kernel is not canonical exact JSON")
    expected_parent_evidence = MATRIX_EXECUTOR._expected_parent_evidence(pair)
    evidence = kernel["evidence"]
    if any(
            evidence.get(key) != value
            for key, value in expected_parent_evidence.items()):
        _reject("matrix pair kernel lost its exact proved-parent provenance")
    projected = CI.loads_exact_json(CI.canonical_json(kernel))
    for key in expected_parent_evidence:
        projected["evidence"].pop(key)
    projection_raw = CI.canonical_bytes(projected)
    digest = hashlib.sha256(projection_raw).hexdigest()
    projection_reference = CONTRACT.artifact_reference(
        "matrix-pair-result-sha256-" + digest,
        MATRIX_PAIR.PAIR_RESULT_SCHEMA, projection_raw)
    return projection_reference, projection_raw


def adapt_matrix_pair_execution(
        execution, parent_artifact_bytes, *, julia_bin, julia_project):
    """Consume an exact matrix pair directly, without a legacy Z5 bundle.

    Parent bytes must close the recorded positive proofs. The existing C7
    replayer checks the pair before the existing partition/archive consumer;
    neither partial solver state nor a new persistence envelope is introduced.
    """
    if not isinstance(execution, PAIR.PairEquivalenceExecution):
        _reject("matrix pair requires its exact execution artifacts")
    receipt = execution.receipt
    CONTRACT.validate_verification_receipt(receipt)
    pair_reference = receipt["body"]["subject"]
    pair_raw = execution.artifact_bytes(pair_reference["artifact_id"])
    pair = PAIR.loads_exact_presentation_pair(pair_raw)
    if (pair["body"]["categorical_profile"] != "fusion_category" or
            pair_reference != CONTRACT.artifact_reference(pair["pair_id"], PAIR.PAIR_SCHEMA, pair_raw) or
            receipt["body"]["verification_scope"] != "exact_presentation_pair" or
            receipt["body"]["verifier_role"] != "equivalence_certificate_exact_replay" or
            receipt["body"]["proposition_profile"] !=
                "exact-fusion-category-presentation-equivalence@v2-matrix-candidate" or
            receipt["body"]["verification_route_profile"] !=
                "exact-proved-parent-matrix-full-gauge-pair@v1"):
        _reject("partition handoff left the complete fusion-pair scope")
    raw_by_id = dict(parent_artifact_bytes)
    for artifact_id in execution.artifact_ids:
        raw = execution.artifact_bytes(artifact_id)
        if raw_by_id.setdefault(artifact_id, raw) != raw:
            _reject("pair and parent closures disagree on an artifact")
    assignments = {}

    def retain(reference):
        try:
            raw = raw_by_id[reference["artifact_id"]]
        except KeyError as exc:
            raise SurvivorCategoryV2HandoffRejected("matrix pair lacks a parent dependency") from exc
        _put_assignment(assignments, reference, raw, "matrix pair dependency")
        return raw

    retain(pair_reference)
    family_reference = pair["body"]["frozen_parent_family"]
    family_raw = retain(family_reference)
    family = FAMILY.loads_exact_frozen_parent_family(family_raw)
    if (family_reference != CONTRACT.artifact_reference(
            family["manifest_id"], FAMILY.SCHEMA, family_raw) or
            family["body"]["member_proposition_profile"] !=
                pair["body"]["member_proposition_profile"] or
            any(member not in family["body"]["members"]
                for member in pair["body"]["members"])):
        _reject("matrix pair differs from its frozen family membership")
    kernels = [ref for row in receipt["body"]["execution_trace"]
               if row["predicate_id"] == "exact_matrix_pair_equivalence"
               for ref in row["evidence_artifacts"]
               if ref["artifact_schema"] == MATRIX_EXECUTOR.KERNEL_SCHEMA]
    if len(kernels) != 1:
        _reject("matrix pair has no unique exact kernel")
    kernel_reference = kernels[0]
    kernel_raw = raw_by_id[kernel_reference["artifact_id"]]
    _put_assignment({}, kernel_reference, kernel_raw, "matrix pair kernel")
    kernel = CI.loads_exact_json(kernel_raw.decode("utf-8"))
    endpoints = []
    with tempfile.TemporaryDirectory(prefix="autotqft-matrix-pair-inputs-") as temporary:
        root = Path(temporary)
        pair_path = root / "pair.json"
        FILES.write_bytes_new(pair_path, pair_raw)
        for index, member in enumerate(pair["body"]["members"]):
            subject_raw = retain(member["subject"])
            parent_raw = retain(member["parent_receipt"])
            parent = CONTRACT.loads_exact_document(parent_raw)
            if (parent["body"]["subject"] != member["subject"] or
                    parent["body"]["outcome"] != "PROVED"):
                _reject("positive parent proves a different pair subject")
            references = SURVIVOR._artifact_references(parent)
            for reference in references.values():
                retain(reference)
            object_kernels = [ref for ref in references.values()
                              if ref["artifact_schema"] == OBJECT.KERNEL_SCHEMA]
            if len(object_kernels) != 1:
                _reject("positive parent has no unique object kernel")
            OBJECT.validate_proof(parent_raw,
                raw_by_id[object_kernels[0]["artifact_id"]], "fusion_category")
            path = root / ("subject-%d.json" % index)
            FILES.write_bytes_new(path, subject_raw)
            endpoints.append(dict(presentation_path=path,
                presentation_reference=member["subject"],
                parent_receipt_reference=member["parent_receipt"],
                parent_receipt_raw=parent_raw))
        MATRIX_EXECUTOR._validate_kernel(kernel, pair,
            raw_by_id[pair["body"]["members"][0]["subject"]["artifact_id"]],
            raw_by_id[pair["body"]["members"][1]["subject"]["artifact_id"]])
        if (kernel["outcome"] not in {"EQUIVALENT", "DISTINCT"} or
                receipt["body"]["outcome"] != MATRIX_EXECUTOR._receipt_outcome(kernel)):
            _reject("matrix pair has no consistent terminal proof")
        materials = dict(pair=pair, pair_path=pair_path, pair_reference=pair_reference,
            pair_raw=pair_raw, candidate=endpoints[0], reference=endpoints[1],
            kernel_raw=kernel_raw, kernel_reference=kernel_reference,
            source_artifact_assignments=tuple(assignments[key] for key in sorted(assignments)))
        return _adapt_terminal_materials(materials, julia_bin=julia_bin, julia_project=julia_project)


def adapt_reopened_terminal_pair(output_root, *, julia_bin, julia_project):
    """Read an immutable historical pair and replay its existing C7 proof."""
    return _adapt_terminal_materials(_reopen_terminal_materials(output_root),
        julia_bin=julia_bin, julia_project=julia_project)


def _adapt_terminal_materials(materials, *, julia_bin, julia_project):
    candidate = materials["candidate"]
    reference = materials["reference"]
    projection_reference, projection_raw = _mathematical_kernel_projection(
        materials["pair"], materials["kernel_raw"])
    with tempfile.TemporaryDirectory(
            prefix="autotqft-z5-category-v2-handoff-") as temporary:
        projection_path = Path(temporary) / "matrix-result.json"
        with open(projection_path, "xb") as handle:
            handle.write(projection_raw)
        observation = MATRIX_PAIR.observe_fresh_proved_parent_terminal_replay(
            candidate_path=str(candidate["presentation_path"]),
            candidate_reference=candidate["presentation_reference"],
            reference_path=str(reference["presentation_path"]),
            reference_reference=reference["presentation_reference"],
            profile="fusion_category",
            result_path=str(projection_path),
            result_reference=projection_reference,
            proved_parent_pair_path=str(materials["pair_path"]),
            proved_parent_pair_reference=materials["pair_reference"],
            julia_bin=julia_bin,
            julia_project=julia_project)
    adapted = (
        MATRIX_PAIR.adapt_proved_parent_terminal_observation_with_positive_parents(
            observation,
            candidate_parent_receipt_raw=candidate["parent_receipt_raw"],
            reference_parent_receipt_raw=reference["parent_receipt_raw"]))
    pair_body = adapted["pair_disposition"]["canonical_identity"]["payload"]
    kernel = CI.loads_exact_json(materials["kernel_raw"].decode("utf-8"))
    if pair_body["disposition"] != kernel["outcome"]:
        _reject("category-v2 pair disposition differs from its source kernel")
    expected_local_validity = {
        endpoint["presentation_reference"]["artifact_id"]:
            endpoint["parent_receipt_reference"]
        for endpoint in (candidate, reference)
    }
    observed_local_validity = {
        subject["presentation"]["artifact_id"]:
            subject["local_validity_evidence"]
        for subject in pair_body["subjects"]
    }
    if observed_local_validity != expected_local_validity:
        _reject("category-v2 endpoints lost their positive parent bindings")
    adapted["source_matrix_pair_kernel"] = materials["kernel_reference"]
    source_assignments = {
        item[0]["artifact_id"]: item
        for item in materials["source_artifact_assignments"]}
    _put_assignment(
        source_assignments, materials["pair_reference"],
        materials["pair_raw"], "proved-parent exact presentation pair")
    adapted["source_artifact_assignments"] = tuple(
        source_assignments[key] for key in sorted(source_assignments))
    adapted["matrix_result_projection_assignment"] = (
        projection_reference, projection_raw)
    adapted["projection_grants_additional_authority"] = False
    return adapted


def _category_v2_assignment(document, reference_builder):
    raw = CI.canonical_bytes(document)
    reference = reference_builder(document)
    return reference, raw


def build_terminal_partition_closure(adapted_pairs, classes):
    """Close terminal pair handoffs as one existing category-v2 partition."""
    try:
        adapted_values = list(adapted_pairs)
    except TypeError as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "terminal pair handoffs are not iterable") from exc
    if not adapted_values:
        _reject("terminal partition requires at least one pair handoff")

    assignments = {}
    pair_documents = []
    subjects = {}
    for index, adapted in enumerate(adapted_values):
        if not isinstance(adapted, dict):
            _reject("terminal pair handoff changed its result envelope")
        try:
            pair = adapted["pair_disposition"]
            source_assignments = adapted["source_artifact_assignments"]
            replay_assignment = adapted["replay_receipt_assignment"]
            projection_assignment = adapted[
                "matrix_result_projection_assignment"]
        except KeyError as exc:
            raise SurvivorCategoryV2HandoffRejected(
                "terminal pair handoff lacks its exact closure assignments"
            ) from exc
        CATEGORY_V2.validate_pair_disposition(pair)
        body = pair["canonical_identity"]["payload"]
        if body["disposition"] not in {"EQUIVALENT", "DISTINCT"}:
            _reject("terminal partition received a nonterminal pair")
        pair_documents.append(pair)
        for subject in body["subjects"]:
            key = subject["subject_key"]
            prior = subjects.get(key)
            if prior is not None and prior != subject:
                _reject(
                    "one partition subject changed across terminal pairs")
            subjects[key] = subject
        for reference, raw in (
                *source_assignments, replay_assignment,
                projection_assignment):
            _put_assignment(
                assignments, reference, raw,
                "terminal pair closure artifact %d" % index)
        pair_reference, pair_raw = _category_v2_assignment(
            pair, CATEGORY_V2.pair_disposition_reference)
        _put_assignment(
            assignments, pair_reference, pair_raw,
            "terminal category-v2 pair disposition")

    pair_documents.sort(
        key=lambda row: CATEGORY_V2.pair_disposition_reference(row)[
            "artifact_id"])
    scope = CATEGORY_V2.build_selected_scope(tuple(subjects.values()))
    partition = CATEGORY_V2.build_partition(
        scope, classes, tuple(pair_documents))
    scope_reference, scope_raw = _category_v2_assignment(
        scope, CATEGORY_V2.selected_scope_reference)
    partition_reference, partition_raw = _category_v2_assignment(
        partition, CATEGORY_V2.partition_reference)
    _put_assignment(
        assignments, scope_reference, scope_raw,
        "terminal category-v2 selected scope")
    _put_assignment(
        assignments, partition_reference, partition_raw,
        "terminal category-v2 partition")

    registry = _z5_category_v2_profile_registry()
    try:
        resolved, canonical_assignments = CLOSURE.build_and_resolve_closure(
            (partition_reference,), tuple(assignments.values()), registry)
        fresh = CLOSURE.resolve_closure(
            CI.canonical_bytes(resolved.manifest), canonical_assignments,
            registry)
    except (CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            TypeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "terminal category-v2 partition closure did not resolve") from exc
    if (
            fresh.manifest_id != resolved.manifest_id or
            fresh.root_ids != (partition_reference["artifact_id"],) or
            fresh.artifact_ids != resolved.artifact_ids):
        _reject("fresh terminal partition closure replay changed")
    reopened = _reopen_partition_closure(fresh)
    reopened["profile_registry"] = registry
    return reopened


def _reopen_partition_closure(resolved):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("terminal partition archive did not reopen as one closure")
    if len(resolved.root_ids) != 1:
        _reject("terminal partition archive changed its root count")
    partition = CATEGORY_V2.loads_partition(
        resolved.artifact_bytes(resolved.root_ids[0]))
    partition_body = partition["canonical_identity"]["payload"]
    scope_reference = partition_body["selected_scope"]
    if resolved.artifact_reference(
            scope_reference["artifact_id"]) != scope_reference:
        _reject("terminal partition archive changed its selected scope")
    scope = CATEGORY_V2.loads_selected_scope(
        resolved.artifact_bytes(scope_reference["artifact_id"]))
    # Typed/hash-complete artifacts alone do not join a positive receipt to
    # its actual mathematical result. This is a read-only semantic check;
    # neither current implementation hashes nor a new native run are required.
    for member in scope["canonical_identity"]["payload"]["members"]:
        reference = member["local_validity_evidence"]
        if not isinstance(reference, dict) or resolved.artifact_reference(
                reference["artifact_id"]) != reference:
            _reject("partition member lost its positive parent reference")
        receipt_raw = resolved.artifact_bytes(reference["artifact_id"])
        receipt = _loads_positive_parent_receipt(receipt_raw)
        if receipt["body"]["subject"] != member["presentation"]:
            _reject("partition member differs from its proved subject")
        kernels = [r for r in SURVIVOR._artifact_references(receipt).values()
                   if r["artifact_schema"] == OBJECT.KERNEL_SCHEMA]
        if len(kernels) != 1 or resolved.artifact_reference(
                kernels[0]["artifact_id"]) != kernels[0]:
            _reject("partition parent must bind one complete exact kernel")
        OBJECT.validate_proof(receipt_raw,
            resolved.artifact_bytes(kernels[0]["artifact_id"]),
            "fusion_category")
    pairs = []
    for proof in partition_body["pair_proofs"]:
        reference = proof["pair_disposition"]
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            _reject("terminal partition archive changed one pair proof")
        pairs.append(CATEGORY_V2.loads_pair_disposition(
            resolved.artifact_bytes(reference["artifact_id"])))
    CATEGORY_V2.validate_partition_with_dependencies(
        partition, scope, tuple(pairs))
    return {
        "selected_scope": scope,
        "partition": partition,
        "pair_dispositions": tuple(pairs),
        "resolved_closure": resolved,
        "scientific_authority": False,
        "category_identity_authority": False,
        "census_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def archive_terminal_partition_closure(
        adapted_pairs, classes, output_directory):
    """Persist a terminal finite partition through the common archive."""
    built = build_terminal_partition_closure(adapted_pairs, classes)
    output = Path(output_directory).absolute()
    if (
            output.exists() or output.is_symlink() or
            not output.parent.is_dir() or output.parent.is_symlink()):
        _reject("terminal partition output must be one fresh local directory")
    session = ARCHIVE.open_archive_session(built["profile_registry"])
    try:
        result = session.archive(built["resolved_closure"], str(output))
        reopened = session.load(str(output), result["manifest_id"])
    except (ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "terminal category-v2 partition archive failed") from exc
    replay = _reopen_partition_closure(reopened)
    if (
            replay["selected_scope"] != built["selected_scope"] or
            replay["partition"] != built["partition"] or
            replay["pair_dispositions"] != built["pair_dispositions"]):
        _reject("persisted terminal category-v2 partition changed")
    replay["archive_result"] = result
    return replay


def reopen_terminal_partition_archive(output_directory, manifest_id):
    """Publicly reopen one persisted terminal partition without category algebra."""
    registry = _z5_category_v2_profile_registry()
    session = ARCHIVE.open_archive_session(registry)
    try:
        resolved = session.load(
            str(Path(output_directory).absolute()), manifest_id)
    except (ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "terminal category-v2 partition archive did not reopen") from exc
    return _reopen_partition_closure(resolved)
