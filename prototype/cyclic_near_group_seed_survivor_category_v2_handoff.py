#!/usr/bin/env python3
"""Join complete proved fusion parents to the existing category-v2 layer.

Fresh pairs consume the general executor directly; historical Z5 bundles keep
their read-only entrypoint. Both preserve each endpoint's positive parent proof
and share the existing complete C7 replayer and partition/archive owner. The
validated parent-kernel provenance is projected into a separately retained
mathematical result for the unchanged generic replayer.

The pair adapter decides one frozen pair only.  A thin optional assembler feeds
terminal adapted pairs into the existing selected-scope, partition, exact
closure, and root-last archive owners.  It adds no pair algorithm or schema and
grants no stable category identity, global quotient, census, novelty, release,
writer, or product authority. The explicitly selected cyclic theorem route
reuses the full source-orbit criterion only after fresh source/Cuntz/F/metric
premises are joined to each complete positive parent. Its records never claim
that the matrix-gauge algorithm executed.
"""

from __future__ import annotations

import hashlib
from functools import lru_cache, partial
from itertools import combinations
from pathlib import Path
import tempfile

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import cyclic_near_group_seed_survivor_equivalence as EQUIVALENCE
import cyclic_near_group_seed_survivor_verification as SURVIVOR
from autotqft.backends import exact_runtime as RUNTIME
import solver_verifier_category_v2_candidate as CATEGORY_V2
import solver_verifier_category_v2_matrix_pair_adapter as MATRIX_PAIR
import solver_verifier_contract as CONTRACT
import solver_verifier_equivalence_executor as PAIR
import solver_verifier_frozen_family as FAMILY
import solver_verifier_matrix_equivalence_executor as MATRIX_EXECUTOR
from autotqft.verification import closed_object as OBJECT
from autotqft.verification import cyclic_near_group as SOURCE_PARENT
from autotqft.identity.cyclic_near_group import canonical_source_orbit
from autotqft.evidence import files as FILES


class SurvivorCategoryV2HandoffRejected(ValueError):
    """The reopened pair could not cross the exact category-v2 boundary."""


# A theorem application, not the matrix-gauge algorithm or a braided identity.
# scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1#corollary-5
CYCLIC_THEOREM_ASSURANCE = "evans-gannon-corollary5-complete-unitary-parents@v1"
CYCLIC_THEOREM_RULESET = "complex-linear-fusion-equivalence@v1"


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


def _implementation_occurrences(document):
    return tuple(
        _occurrence(
            "validator_component", "component-%08d" % index,
            row["artifact"])
        for index, row in enumerate(document["body"]["components"]))


def _loads_positive_parent_receipt(raw, *, subject_schemas):
    document = CONTRACT.loads_exact_document(raw)
    body = document["body"]
    if (
            body["verifier_role"] != "primary_exact" or
            body["verification_scope"] != "one_closed_presentation" or
            body["subject"]["artifact_schema"] not in subject_schemas or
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


@lru_cache(maxsize=3)
def _category_v2_profile_registry(*, subject_schemas=(SURVIVOR.SUBJECT_SCHEMA,),
        theorem_pairs=False):
    """Keep the historical registry exact; select modern spec profiles explicitly."""
    if (not isinstance(subject_schemas, tuple) or not subject_schemas or
            subject_schemas != tuple(sorted(set(subject_schemas))) or
            not set(subject_schemas) <= {SURVIVOR.SUBJECT_SCHEMA, "spec@v3"}):
        _reject("partition requires an explicit supported complete-subject profile set")
    if type(theorem_pairs) is not bool:
        _reject("partition requires an explicit theorem-route selection")
    no_dependencies = lambda _document: ()
    profiles = (
        *(_profile(
            schema, (),
            lambda raw: MATRIX_PAIR.loads_matrix_presentation_artifact(
                raw, "spec@v3"),
            no_dependencies,
            ("z5-" if schema == SURVIVOR.SUBJECT_SCHEMA else "") +
            "matrix-complete-nf-exact-byte-content-address@candidate-v1",
            canonical_json=False) for schema in subject_schemas),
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
                ("pair_subject_presentation", subject_schemas),
                ("pair_terminal_evidence", tuple(sorted((
                    MATRIX_PAIR.PAIR_RESULT_SCHEMA,
                    MATRIX_PAIR.PROVED_PARENT_REPLAY_SCHEMA,
                    PAIR.PAIR_SCHEMA,
                ) + ((SOURCE_PARENT.PROFILE,) if theorem_pairs else ())))),
            ), CATEGORY_V2.loads_pair_disposition,
            CATEGORY_V2.artifact_occurrences,
            "z5-proved-parent-category-v2-pair-content-address@candidate-v1"),
        _profile(
            OBJECT.IMPLEMENTATION_SCHEMA, (
                ("validator_component", tuple(sorted(_SOURCE_MEDIA))),
            ), partial(OBJECT.loads_recorded_implementation, scalar_only=False),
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
                ("proved_parent_subject", subject_schemas),
            ), PAIR.loads_exact_presentation_pair,
            _proved_parent_pair_occurrences,
            "z5-exact-proved-parent-pair-content-address@candidate-v1"),
        _profile(
            FAMILY.SCHEMA, (
                ("proved_parent_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
                ("proved_parent_subject", subject_schemas),
            ), FAMILY.loads_exact_frozen_parent_family,
            _proved_parent_family_occurrences,
            "z5-frozen-proved-parent-family-content-address@candidate-v1"),
        _profile(
            CATEGORY_V2.SCOPE_SCHEMA, (
                ("scope_member_local_validity", (CONTRACT.RECEIPT_SCHEMA,)),
                ("scope_member_presentation", subject_schemas),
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
                ("verified_subject", subject_schemas),
                ("verifier_implementation", (
                    OBJECT.IMPLEMENTATION_SCHEMA,)),
            ), partial(_loads_positive_parent_receipt, subject_schemas=subject_schemas),
            _receipt_occurrences,
            "z5-positive-primary-receipt-content-address@candidate-v1"),
    )
    if theorem_pairs:
        profiles += (
            _profile(SOURCE_PARENT.SOURCE_SCHEMA, (), _loads_cyclic_source,
                no_dependencies, "canonical-cyclic-source-recorded-bytes@v1"),
            _profile(SOURCE_PARENT.PROFILE, (
                ("theorem_source", (SOURCE_PARENT.SOURCE_SCHEMA,)),
                ("theorem_subject", subject_schemas),
                ("theorem_parent", (CONTRACT.RECEIPT_SCHEMA,)),
            ), _loads_source_parent_report, _source_parent_occurrences,
                "complete-cyclic-source-parent-recorded-bindings@v1"),
        )
    registry = CLOSURE.compile_candidate_profile_registry(profiles)
    if (not theorem_pairs and subject_schemas == (SURVIVOR.SUBJECT_SCHEMA,) and
            registry.document["registry_id"] != Z5_CATEGORY_V2_PROFILE_REGISTRY_ID):
        _reject("Z5 matrix handoff profile registry differs from its binding")
    return registry


def _loads_cyclic_source(raw):
    source = CLOSURE.parse_canonical_exact_json(raw)
    canonical_source_orbit(source)  # Complete tuple/domain check, not source algebra.
    return source


def _loads_source_parent_report(raw):
    report = CLOSURE.parse_canonical_exact_json(raw)
    if (set(report) != {"source", "subject", "positive_parent_receipt", "check"}
            or not isinstance(report["check"], dict)
            or report["check"].get("profile") != SOURCE_PARENT.PROFILE):
        _reject("theorem premise report changed its complete source-parent profile")
    return report


def _source_parent_occurrences(report):
    return tuple(_occurrence(role, field, report[field]) for role, field in (
        ("theorem_source", "source"), ("theorem_subject", "subject"),
        ("theorem_parent", "positive_parent_receipt")))


def _theorem_pair(subjects, reports, sources):
    """Apply the finite criterion after the complete parent premises are joined.

    Reopening repeats this discrete comparison, not Cuntz or metric execution.
    The exact canonical tuple is compared, never its digest alone. The theorem
    concerns C-linear tensor equivalence of these C*-categories; it provides
    neither an explicit matrix gauge nor a braided/anti-linear equivalence.
    """
    if (len(subjects) != 2 or len({s["presentation"]["artifact_id"] for s in subjects}) != 2
            or any(s["category_level"] != "F" or s["categorical_profile"] != "fusion_category"
                or s["mathematical_ruleset"] != CYCLIC_THEOREM_RULESET for s in subjects)):
        _reject("theorem pair requires two complete compatible fusion subjects")
    selected = [reports[s["presentation"]["artifact_id"]] for s in subjects]
    if any(report["subject"] != subject["presentation"] or
            report["positive_parent_receipt"] != subject["local_validity_evidence"]
            for subject, (_, report) in zip(subjects, selected)):
        _reject("theorem pair changed its positive source/parent correspondence")
    tuples = [canonical_source_orbit(sources[r[1]["source"]["artifact_id"]])[
        "canonical_tuple"] for r in selected]
    if tuples[0]["order"] != tuples[1]["order"]:
        _reject("theorem pair requires one cyclic group order")
    equivalent = CI.canonical_bytes(tuples[0]) == CI.canonical_bytes(tuples[1])
    return CATEGORY_V2._assemble_pair_disposition_candidate(*subjects,
        disposition="EQUIVALENT" if equivalent else "DISTINCT",
        decision_basis="exact_equivalence_witness" if equivalent else "exact_distinctness_obstruction",
        assurance_profile=CYCLIC_THEOREM_ASSURANCE,
        terminal_evidence=tuple(r[0] for r in selected))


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
    if not isinstance(execution, CONTRACT.ReceiptEvidence):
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
                    parent["body"]["outcome"] != "PROVED" or
                    parent["body"]["proposition_profile"] != "fusion-category-validity@v1"):
                _reject("positive parent proves a different pair subject")
            references = SURVIVOR._artifact_references(parent)
            for reference in references.values():
                retain(reference)
            OBJECT.resolve_recorded_execution(parent_raw,
                lambda reference: raw_by_id[reference["artifact_id"]])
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
        observation = MATRIX_PAIR.observe_fresh_terminal_replay(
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


def build_terminal_partition_closure(
        adapted_pairs, classes, *, subject_schemas=(SURVIVOR.SUBJECT_SCHEMA,),
        theorem_pairs=False, selected_scope=None):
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
            terminal_assignments = (adapted["theorem_premise_assignments"]
                if theorem_pairs else (adapted["replay_receipt_assignment"],
                    adapted["matrix_result_projection_assignment"]))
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
                *source_assignments, *terminal_assignments):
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
    if selected_scope is not None and scope != selected_scope:
        _reject("terminal pairs do not cover the entire supplied selected scope")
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

    registry = _category_v2_profile_registry(subject_schemas=subject_schemas,
        theorem_pairs=theorem_pairs)
    try:
        resolved, _ = CLOSURE.build_and_resolve_closure(
            (partition_reference,), tuple(assignments.values()), registry)
    except (CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            TypeError, ValueError) as exc:
        raise SurvivorCategoryV2HandoffRejected(
            "terminal category-v2 partition closure did not resolve") from exc
    # The builder already validated these immutable assignments completely.
    # Physical archive loading below is the separate read boundary.
    reopened = _reopen_partition_closure(resolved, subject_schemas=subject_schemas,
        theorem_pairs=theorem_pairs)
    reopened["profile_registry"] = registry
    return reopened


def _reopen_partition_closure(resolved, *, subject_schemas=(SURVIVOR.SUBJECT_SCHEMA,),
        theorem_pairs=False):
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
    parents = {}
    for member in scope["canonical_identity"]["payload"]["members"]:
        reference = member["local_validity_evidence"]
        if not isinstance(reference, dict) or resolved.artifact_reference(
                reference["artifact_id"]) != reference:
            _reject("partition member lost its positive parent reference")
        receipt_raw = resolved.artifact_bytes(reference["artifact_id"])
        receipt = _loads_positive_parent_receipt(receipt_raw, subject_schemas=subject_schemas)
        if receipt["body"]["subject"] != member["presentation"]:
            _reject("partition member differs from its proved subject")
        parents[member["presentation"]["artifact_id"]] = OBJECT.resolve_recorded_execution(receipt_raw,
            lambda ref: resolved.artifact_bytes(ref["artifact_id"]))
    pairs = []
    for proof in partition_body["pair_proofs"]:
        reference = proof["pair_disposition"]
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            _reject("terminal partition archive changed one pair proof")
        pairs.append(CATEGORY_V2.loads_pair_disposition(
            resolved.artifact_bytes(reference["artifact_id"])))
    if theorem_pairs:
        reports, sources = {}, {}
        for pair in pairs:
            body = pair["canonical_identity"]["payload"]
            if body["assurance_profile"] != CYCLIC_THEOREM_ASSURANCE:
                _reject("theorem partition mixed an unqualified pair route")
            for reference in body["terminal_evidence"]:
                if (reference["artifact_schema"] != SOURCE_PARENT.PROFILE or
                        resolved.artifact_reference(reference["artifact_id"]) != reference):
                    _reject("theorem pair lost its complete premise reference")
                report = _loads_source_parent_report(resolved.artifact_bytes(reference["artifact_id"]))
                key = report["subject"]["artifact_id"]
                if key in reports:
                    if reports[key] != (reference, report):
                        _reject("theorem partition changed a parent's premise report")
                    continue
                if key not in parents:
                    _reject("theorem premise refers outside the selected parents")
                source_ref = report["source"]
                if resolved.artifact_reference(source_ref["artifact_id"]) != source_ref:
                    _reject("theorem premise changed its source reference")
                source_raw = resolved.artifact_bytes(source_ref["artifact_id"])
                SOURCE_PARENT.validate_recorded_source_parent(source_raw, parents[key], report)
                sources[source_ref["artifact_id"]] = _loads_cyclic_source(source_raw)
                reports[key] = (reference, report)
        if set(reports) != set(parents):
            _reject("theorem partition omitted a complete parent premise")
        for pair in pairs:
            expected = _theorem_pair(pair["canonical_identity"]["payload"]["subjects"], reports, sources)
            if pair != expected:
                _reject("theorem pair contradicts its complete source criterion")
    elif any(p["canonical_identity"]["payload"]["assurance_profile"] == CYCLIC_THEOREM_ASSURANCE
            for p in pairs):
        _reject("theorem evidence requires its explicitly selected reader")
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
        adapted_pairs, classes, output_directory, *, subject_schemas=(SURVIVOR.SUBJECT_SCHEMA,),
        theorem_pairs=False, selected_scope=None):
    """Persist a terminal finite partition through the common archive."""
    built = build_terminal_partition_closure(adapted_pairs, classes, subject_schemas=subject_schemas,
        theorem_pairs=theorem_pairs, selected_scope=selected_scope)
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
    replay = _reopen_partition_closure(reopened, subject_schemas=subject_schemas,
        theorem_pairs=theorem_pairs)
    if (
            replay["selected_scope"] != built["selected_scope"] or
            replay["partition"] != built["partition"] or
            replay["pair_dispositions"] != built["pair_dispositions"]):
        _reject("persisted terminal category-v2 partition changed")
    replay["archive_result"] = result
    return replay


def reopen_terminal_partition_archive(
        output_directory, manifest_id, *, subject_schemas=(SURVIVOR.SUBJECT_SCHEMA,),
        theorem_pairs=False):
    """Publicly reopen one persisted terminal partition without category algebra."""
    registry = _category_v2_profile_registry(subject_schemas=subject_schemas, theorem_pairs=theorem_pairs)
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
    return _reopen_partition_closure(resolved, subject_schemas=subject_schemas, theorem_pairs=theorem_pairs)


def archive_cyclic_theorem_partition(selected_scope, source_parents, output_directory, *, environment=None):
    """Check all supplied parents once, then archive their theorem partition.

    ``source_parents`` contains exact source bytes and complete ClosedObjectExecution
    values. The separate frozen scope fixes the entire denominator before checks;
    missing/duplicate parents reject. No saved premise report is accepted. The
    finite planner and archive are unchanged owners, and original parents are
    immutable. Failure produces no pair or category-nonexistence conclusion.
    """
    CATEGORY_V2.validate_selected_scope(selected_scope)
    members = selected_scope["canonical_identity"]["payload"]["members"]
    by_id = {m["presentation"]["artifact_id"]: m for m in members}
    inputs, sources = {}, {}
    for source_raw, execution in source_parents:
        if not isinstance(execution, OBJECT.ClosedObjectExecution):
            _reject("theorem partition requires resolved complete positive parents")
        receipt = execution.receipt
        subject_id = receipt["body"]["subject"]["artifact_id"]
        if subject_id in inputs or subject_id not in by_id:
            _reject("theorem partition repeated a parent or left its frozen scope")
        member = by_id[subject_id]
        if (member["presentation"] != receipt["body"]["subject"] or
                member["local_validity_evidence"] != CONTRACT.document_reference(receipt) or
                member["category_level"] != "F" or member["categorical_profile"] != "fusion_category" or
                member["mathematical_ruleset"] != CYCLIC_THEOREM_RULESET):
            _reject("theorem partition changed a complete parent or equivalence scope")
        source = _loads_cyclic_source(source_raw)
        sources[source["artifact_id"]] = source
        inputs[subject_id] = (source_raw, execution)
    if len(inputs) < 2 or set(inputs) != set(by_id):
        _reject("theorem partition requires every member of its frozen multi-parent scope")
    if len({s["body"]["order"] for s in sources.values()}) != 1:
        _reject("theorem partition requires one cyclic group order")
    output = Path(output_directory)
    if output.exists() or output.is_symlink() or not output.parent.is_dir():
        _reject("theorem partition output must be fresh before any computation")

    assignments, reports, groups = {}, {}, {}
    for subject_id, (source_raw, execution) in sorted(inputs.items()):
        report = SOURCE_PARENT.replay_source_parent(source_raw, execution, environment=environment)
        raw = CI.canonical_bytes(report)
        ref = CONTRACT.artifact_reference("cyclic-source-parent-sha256-" + hashlib.sha256(raw).hexdigest(),
            SOURCE_PARENT.PROFILE, raw)
        reports[subject_id] = (ref, report)
        _put_assignment(assignments, ref, raw, "complete theorem premise")
        _put_assignment(assignments, report["source"], source_raw, "complete theorem source")
        receipt = execution.receipt
        receipt_ref = CONTRACT.document_reference(receipt)
        references = [receipt_ref] + [row.reference for row in _receipt_occurrences(receipt)]
        for reference in references:
            _put_assignment(assignments, reference, execution.artifact_bytes(reference["artifact_id"]),
                "positive theorem parent")
        orbit = canonical_source_orbit(sources[report["source"]["artifact_id"]])
        groups.setdefault(CI.canonical_json(orbit["canonical_tuple"]), []).append(by_id[subject_id])

    classes = sorted((sorted(group, key=lambda m: m["subject_key"]) for group in groups.values()),
        key=lambda group: group[0]["subject_key"])
    edges = [(group[0], member) for group in classes for member in group[1:]]
    edges.extend(combinations([group[0] for group in classes], 2))
    pairs = [_theorem_pair(edge, reports, sources) for edge in edges]
    planned = CATEGORY_V2.plan_selected_partition(members, pairs)
    if planned["next_pair"] is not None or planned["processed_member_count"] != len(members):
        _reject("theorem edges failed complete selected-partition accounting")
    adapted = [dict(pair_disposition=pair,
        source_artifact_assignments=tuple(assignments.values()) if index == 0 else (),
        theorem_premise_assignments=())
        for index, pair in enumerate(planned["required_pair_dispositions"])]
    profiles = tuple(sorted({m["presentation"]["artifact_schema"] for m in members}))
    return archive_terminal_partition_closure(adapted, planned["classes"], output_directory,
        subject_schemas=profiles, theorem_pairs=True, selected_scope=selected_scope)
