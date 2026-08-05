"""Integrated scalar/A1 controls from receipt-backed C7 through C6 assurance."""

import copy
import os
import tempfile
from functools import lru_cache

import jsonschema

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_f_scalar_subject as F_SUBJECT
import atlas_fr_context_subject as OLD_CONTEXT
import atlas_fr_context_subject_test as FIX
import atlas_fr_independent_c7 as INDEPENDENT_C7_MATH
import atlas_fr_receipt_backed_subject as SUBJECT
import atlas_r_primary_artifact as R_ARTIFACT
import atlas_r_scalar_subject as R_SUBJECT
import atlas_record_engine as RECORD_ENGINE
import atlas_runtime_contract_v1 as RUNTIME
import atlas_runtime_contract_v3 as RUNTIME_V3
import atlas_runtime_contract_v4 as RUNTIME_V4
import atlas_runtime_contract_v5 as RUNTIME_V5
import atlas_runtime_contract_v6 as RUNTIME_V6
import atlas_runtime_contract_v7 as RUNTIME_V7
import atlas_runtime_contract_v8 as RUNTIME_V8
import atlas_runtime_contract_v9 as RUNTIME_V9
import atlas_successor_claim_v1 as LEGACY_CLAIM
import atlas_successor_admission_v1 as ADMISSION
import atlas_successor_admission_v2 as ADMISSION_V2
import atlas_successor_admission_v3 as ADMISSION_V3
import atlas_support_record_v1 as SUPPORT
import atlas_validator_component_registry_v12 as EVIDENCE_COMPONENTS
import atlas_validator_component_registry_v13 as CONTEXT_COMPONENTS
import atlas_validator_component_registry_v15 as COMPONENTS
import atlas_validator_component_effective_v18 as EFFECTIVE_ASSURANCE
import atlas_validator_component_effective_v19 as EFFECTIVE_NATIVE
import atlas_validator_component_effective_v20 as EFFECTIVE_ADMISSION
import atlas_validator_component_effective_v21 as EFFECTIVE_MEMBERSHIP
import atlas_validator_component_effective_v22 as EFFECTIVE_C7
import atlas_validator_component_registry_v18 as ASSURANCE_COMPONENT
import atlas_validator_component_registry_v19 as NATIVE_COMPONENT
import atlas_validator_component_registry_v20 as ADMISSION_COMPONENT
import atlas_validator_component_registry_v21 as MEMBERSHIP_COMPONENT
import atlas_validator_component_registry_v22 as C7_COMPONENT
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_cr1_successor_adapter as ADAPTER
import solver_verifier_cr1_successor_adapter_test as ADAPTER_FIX
import solver_verifier_cr1_successor_claim_compat as CLAIM_COMPAT
import solver_verifier_cr1_successor_compact as COMPACT
import solver_verifier_cr1_successor_records as RECORDS
import solver_verifier_cr1_successor_resolved as RESOLVED
import solver_verifier_cr1_c6_assurance as ASSURANCE
import solver_verifier_cr1_independent_c6 as C6
import solver_verifier_cr1_independent_c6_records as C6_RECORDS
import solver_verifier_cr1_native_n_context as NATIVE
import solver_verifier_cr1_candidate_admission as CANDIDATE_ADMISSION
import solver_verifier_cr1_category_membership as CATEGORY_MEMBERSHIP
import solver_verifier_cr1_independent_c7 as INDEPENDENT_C7
import solver_verifier_cr1_successor_compact_c6 as C6_COMPACT
import solver_verifier_object_executor as OBJECT


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError(
        "invalid receipt-backed C7 behavior accepted: " + label)


def rejects_before_kernel(action, label):
    original = SUBJECT._run_kernel

    def forbidden(*_args, **_kwargs):
        raise AssertionError(
            "receipt-backed C7 ran an expensive kernel before rejecting " +
            label)

    SUBJECT._run_kernel = forbidden
    try:
        rejects(action, label)
    finally:
        SUBJECT._run_kernel = original


def _same(left, right):
    return (
        left["id"] == right["id"] and
        RECORD_ENGINE.compare_identity_for_write_streaming(left, right))


def _identity(reference):
    return reference["canonical_identity"]


@lru_cache(maxsize=None)
def _compile_profile_registry(compiler):
    """Compile each immutable profile descriptor set once per test process."""
    return compiler()


def _remint(identity, change):
    payload = copy.deepcopy(identity["payload"])
    change(payload)
    return RECORD_ENGINE.mint_identity_streaming(
        identity["domain"], identity["namespace"], payload)


def _certificate_coordinates(logical_n):
    """Recover the exact complete N presentation used by this transaction."""
    FIX.N.validate_logical_presentation_identity(logical_n)
    payload = logical_n["payload"]
    labels = payload["basis_labels"]
    rank = len(labels)
    rows = []
    for a in range(rank):
        for b in range(rank):
            for c in range(rank):
                value = payload["coefficients"][(a * rank + b) * rank + c]
                if value:
                    rows.append([labels[a], labels[b], labels[c], value])
    return list(labels), payload["unit_label"], rows


def _run_with_fatal_julia_algebra_guard(
        level, logical_identity, equivalence_context, *,
        julia_bin, julia_project):
    """Run production C7 while pentagon/hexagon entrypoints are fatal."""
    production_driver = SUBJECT.JULIA_DRIVER
    guarded_driver = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "jl",
        "atlas_fr_receipt_backed_subject_no_local_algebra_test.jl")
    SUBJECT.JULIA_DRIVER = guarded_driver
    try:
        return SUBJECT._run_kernel(
            level, logical_identity, equivalence_context,
            julia_bin=julia_bin, julia_project=julia_project)
    finally:
        SUBJECT.JULIA_DRIVER = production_driver


def run_receipt_backed_controls(
        *, old_f_result, old_r_result, logical_n, logical_f, logical_r,
        f_adapter, r_adapter, adapter_session, adapter_resolved,
        context_relation_record, subject_record, equivalence_context,
        context_relation_admission_receipt, context_admission_manifest,
        old_f_component_binding, julia_bin, julia_project, route_label):
    """Run one route through the new path and its unchanged old oracle."""
    adapter_session.validate_adapter_records(
        (f_adapter, r_adapter), adapter_resolved)
    f_adapter_body = f_adapter["canonical_identity"]["payload"]
    r_adapter_body = r_adapter["canonical_identity"]["payload"]
    assert _same(
        _identity(f_adapter_body["logical_coordinates"][
            "n_logical_presentation"]), logical_n)
    assert _same(
        _identity(f_adapter_body["logical_coordinates"][
            "f_logical_presentation"]), logical_f)
    assert _same(
        _identity(r_adapter_body["logical_coordinates"][
            "r_logical_presentation"]), logical_r)

    registry, _raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    resolver = COMPONENTS.resolve_component(
        COMPONENTS.ROLE, scope=SUBJECT.F_SCOPE, registry=registry)
    assert resolver is SUBJECT.resolve_subject_from_receipt
    f_component = COMPONENTS.component_binding(
        COMPONENTS.ROLE, scope=SUBJECT.F_SCOPE, registry=registry)
    r_component = COMPONENTS.component_binding(
        COMPONENTS.ROLE, scope=SUBJECT.R_SCOPE, registry=registry)

    common = {
        "context_relation_record": context_relation_record,
        "subject_record": subject_record,
        "equivalence_context": equivalence_context,
        "context_relation_admission_receipt":
            context_relation_admission_receipt,
        "context_admission_manifest": context_admission_manifest,
        "julia_bin": julia_bin,
        "julia_project": julia_project,
    }

    def forbidden_algebra(*_args, **_kwargs):
        raise AssertionError(
            "receipt-backed C7 invoked local category algebra or the old "
            "proposition-driven subject resolver")

    controls = (
        (F_ARTIFACT, "build_validity_proposition"),
        (R_ARTIFACT, "build_validity_proposition"),
        (F_SUBJECT, "resolve_scalar_subject"),
        (R_SUBJECT, "resolve_scalar_subject"),
        (OLD_CONTEXT, "resolve_subject"),
        (OBJECT, "execute_closed_presentation"),
    )
    originals = [(owner, name, getattr(owner, name)) for owner, name in controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden_algebra)
        f_result = resolver(
            f_adapter, scope=SUBJECT.F_SCOPE,
            component_binding=f_component, **common)
        r_result = resolver(
            r_adapter, scope=SUBJECT.R_SCOPE,
            component_binding=r_component,
            fusion_receipt_backed_result=f_result,
            fusion_component_binding=f_component, **common)
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)

    f_body = f_result["payload"]
    r_body = r_result["payload"]
    for body in (f_body, r_body):
        assert body["primary_receipt_evidence_consumed"] is True
        assert body["category_algebra_recomputed"] is False
        assert body["independent_mathematical_replay_consumed"] is False
        assert body["assurance_status"] == (
            "PRIMARY_ONLY_NOT_ADMISSIBLE")
        assert body["solution_family_exhaustion_computed"] is False
        assert body["solution_set_orbit_partition_computed"] is False
        assert body["global_braiding_enumeration_computed"] is False
        for field in (
                "admission_authority", "current_view_authority",
                "released_authority", "writer_authority",
                "product_authority"):
            assert body[field] is False
        assert body["kernel_receipt"][
            "local_category_algebra_recomputed"] is False
        assert body["kernel_receipt"]["solver_invoked"] is False

    assert _same(
        _identity(f_body["semantic_subject"]),
        _identity(old_f_result["payload"]["semantic_subject"]))
    assert _same(
        _identity(r_body["semantic_subject"]),
        _identity(old_r_result["payload"]["semantic_subject"]))
    assert _same(
        _identity(r_body["semantic_parent"]),
        _identity(f_body["semantic_subject"]))
    assert _same(
        _identity(r_body["fusion_receipt_backed_result"]), f_result)

    guarded_f_kernel, _guarded_f_context = (
        _run_with_fatal_julia_algebra_guard(
            "F", logical_f, equivalence_context,
            julia_bin=julia_bin, julia_project=julia_project))
    guarded_r_kernel, _guarded_r_context = (
        _run_with_fatal_julia_algebra_guard(
            "R", logical_r, equivalence_context,
            julia_bin=julia_bin, julia_project=julia_project))
    assert CI.canonical_bytes(guarded_f_kernel) == CI.canonical_bytes(
        f_body["kernel_receipt"])
    assert CI.canonical_bytes(guarded_r_kernel) == CI.canonical_bytes(
        r_body["kernel_receipt"])

    rejects_before_kernel(
        lambda: resolver(
            f_adapter, scope=SUBJECT.F_SCOPE,
            component_binding=old_f_component_binding, **common),
        "old proposition-driven component in the receipt-backed scope")
    rejects_before_kernel(
        lambda: resolver(
            r_adapter, scope=SUBJECT.R_SCOPE,
            component_binding=r_component, **common),
        "R resolution without its exact F result")
    changed_f = _remint(
        f_result,
        lambda body: body.__setitem__(
            "independent_mathematical_replay_consumed", True))
    rejects_before_kernel(
        lambda: resolver(
            r_adapter, scope=SUBJECT.R_SCOPE,
            component_binding=r_component,
            fusion_receipt_backed_result=changed_f,
            fusion_component_binding=f_component, **common),
        "F parent result with invented independent assurance")
    changed_adapter = ADAPTER_FIX._remint(
        f_adapter,
        lambda body: body["logical_coordinates"].__setitem__(
            "f_logical_presentation",
            body["logical_coordinates"]["n_logical_presentation"]))
    rejects_before_kernel(
        lambda: resolver(
            changed_adapter, scope=SUBJECT.F_SCOPE,
            component_binding=f_component, **common),
        "changed adapter coordinate join")
    changed_predicate = ADAPTER_FIX._remint(
        f_adapter,
        lambda body: body["predicate_projection"][
            "execution_trace_rows"][0].__setitem__(
                "predicate_id", "braided_coherence"))
    rejects_before_kernel(
        lambda: resolver(
            changed_predicate, scope=SUBJECT.F_SCOPE,
            component_binding=f_component, **common),
        "changed receipt predicate projection")
    changed_parent = ADAPTER_FIX._remint(
        f_adapter,
        lambda body: body.__setitem__("scientific_authority", True))
    changed_r_parent = ADAPTER_FIX._remint(
        r_adapter,
        lambda body: body["parent_adapter_records"].__setitem__(
            0, RECORD_ENGINE.identity_reference(
                changed_parent["canonical_identity"], streaming=True,
                copy_identity=False)))
    rejects_before_kernel(
        lambda: resolver(
            changed_r_parent, scope=SUBJECT.R_SCOPE,
            component_binding=r_component,
            fusion_receipt_backed_result=f_result,
            fusion_component_binding=f_component, **common),
        "R adapter with an invalid embedded F-parent adapter")

    print(
        "atlas_fr_receipt_backed_subject_test: native " + route_label +
        " receipt-backed F/R "
        "C7 subjects equal the unchanged proposition-driven oracle, no C4/C5 "
        "Python or Julia entrypoint was called, exact adapter/context/F-to-R "
        "joins and primary-only no-admission controls passed")
    return f_result, r_result


def _merge_exact_assignments(*sources):
    merged = {}
    for source in sources:
        for reference, raw in source:
            artifact_id = reference["artifact_id"]
            prior = merged.get(artifact_id)
            if prior is not None:
                if prior != (reference, raw):
                    raise CI.IdentityCollisionError(
                        "compact closure assignment address collided")
                continue
            merged[artifact_id] = (copy.deepcopy(reference), raw)
    return tuple(merged[key] for key in sorted(merged))


def _resolved_assignments_without_registry(resolved):
    rows = []
    for artifact_id in resolved.artifact_ids:
        reference = resolved.artifact_reference(artifact_id)
        if reference["artifact_schema"] == CLOSURE.PROFILE_REGISTRY_SCHEMA:
            continue
        rows.append((reference, resolved.artifact_bytes(artifact_id)))
    return tuple(rows)


def _resolved_dependency_assignments(resolved, root_references):
    """Extract exactly the dependency closure of selected resolved roots."""
    outgoing = {}
    for edge in resolved.manifest["body"]["dependency_occurrences"]:
        outgoing.setdefault(edge["dependent_artifact_id"], []).append(
            edge["dependency_artifact_id"])
    reachable = set()
    pending = []
    for reference in root_references:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise AssertionError("selected dependency root changed identity")
        pending.append(reference["artifact_id"])
    while pending:
        artifact_id = pending.pop()
        if artifact_id in reachable:
            continue
        reachable.add(artifact_id)
        pending.extend(outgoing.get(artifact_id, ()))
    return tuple(
        (resolved.artifact_reference(artifact_id),
         resolved.artifact_bytes(artifact_id))
        for artifact_id in sorted(reachable))


def _assert_exact_occurrences(manifest, document, extractor, id_field):
    artifact_id = document[id_field]
    actual = sorted(
        (row["occurrence"], row["role"], row["dependency_artifact_id"])
        for row in manifest["body"]["dependency_occurrences"]
        if row["dependent_artifact_id"] == artifact_id)
    expected = sorted(
        (row.occurrence, row.role, row.reference["artifact_id"])
        for row in extractor(document))
    assert actual == expected


def run_compact_closure_controls(
        *, f_result, r_result, f_adapter, r_adapter, adapter_resolved,
        context_relation_record, subject_record, equivalence_context,
        context_relation_admission_receipt, context_admission_manifest,
        route_label):
    """Close and freshly resolve exact F->R compact bytes without solving."""
    runtime_document, _runtime_raw = RUNTIME_V3.load_registry(
        expected_semantic_sha256=RUNTIME_V3.REGISTRY_SEMANTIC_SHA256)
    runtime_reference = RUNTIME_V3.runtime_reference(runtime_document)
    runtime_validator = RUNTIME_V3.open_resolved_validator()
    assert runtime_validator.runtime_reference == runtime_reference
    runtime_assignments = RUNTIME_V3.artifact_assignments(runtime_document)
    registry = _compile_profile_registry(
        COMPACT.compile_successor_profile_registry_candidate)
    for result, row, level in zip(
            (f_result, r_result),
            runtime_document["body"][
                "receipt_backed_c7_component_bindings"],
            ("F", "R")):
        assert row["level"] == level
        assert _same(
            row["component"],
            _identity(result["payload"]["component_binding"]))

    def forbidden_algebra(*_args, **_kwargs):
        raise AssertionError(
            "compact closure invoked a category solver or algebra resolver")

    controls = (
        (F_ARTIFACT, "build_validity_proposition"),
        (R_ARTIFACT, "build_validity_proposition"),
        (F_SUBJECT, "resolve_scalar_subject"),
        (R_SUBJECT, "resolve_scalar_subject"),
        (OLD_CONTEXT, "resolve_subject"),
        (OBJECT, "execute_closed_presentation"),
        (SUBJECT, "_run_kernel"),
        (SUBJECT, "resolve_subject_from_receipt"),
    )
    originals = [(owner, name, getattr(owner, name)) for owner, name in controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden_algebra)

        context_graph = COMPACT.pack_context_compatibility_input(
            context_relation_record, subject_record, equivalence_context,
            context_relation_admission_receipt, context_admission_manifest)
        based_ring = _identity(f_result["payload"]["semantic_parent"])
        based_ring_reference = COMPACT._based_ring_reference(based_ring)
        based_ring_raw = CI.canonical_bytes(based_ring)
        f_subject = COMPACT.semantic_subject_document(
            _identity(f_result["payload"]["semantic_subject"]))
        r_subject = COMPACT.semantic_subject_document(
            _identity(r_result["payload"]["semantic_subject"]))
        f_compact = COMPACT.c7_result_document(
            f_result, runtime_reference=runtime_reference,
            adapter_document=f_adapter,
            context_compatibility_root=context_graph.root_reference,
            semantic_parent=based_ring, semantic_subject=f_subject)
        r_compact = COMPACT.c7_result_document(
            r_result, runtime_reference=runtime_reference,
            adapter_document=r_adapter,
            context_compatibility_root=context_graph.root_reference,
            semantic_parent=f_subject, semantic_subject=r_subject,
            fusion_receipt_backed_result=f_compact)

        explicit = [
            (based_ring_reference, based_ring_raw),
            (COMPACT._adapter_reference(f_adapter),
             CI.canonical_bytes(f_adapter)),
            (COMPACT._adapter_reference(r_adapter),
             CI.canonical_bytes(r_adapter)),
            (COMPACT.semantic_subject_reference(f_subject),
             CI.canonical_bytes(f_subject)),
            (COMPACT.semantic_subject_reference(r_subject),
             CI.canonical_bytes(r_subject)),
            (COMPACT.c7_result_reference(f_compact),
             CI.canonical_bytes(f_compact)),
            (COMPACT.c7_result_reference(r_compact),
             CI.canonical_bytes(r_compact)),
        ]
        assignments = _merge_exact_assignments(
            _resolved_assignments_without_registry(adapter_resolved),
            runtime_assignments, context_graph.assignments, explicit)
        resolved, canonical_assignments = CLOSURE.build_and_resolve_closure(
            [COMPACT.c7_result_reference(r_compact)], assignments, registry)
        reconstructed_f = RESOLVED.validate_resolved_c7_result(
            f_compact, resolved, runtime_validator=runtime_validator)
        reconstructed_r = RESOLVED.validate_resolved_c7_result(
            r_compact, resolved, runtime_validator=runtime_validator)
        assert _same(reconstructed_f, f_result)
        assert _same(reconstructed_r, r_result)
        assert runtime_validator.full_validation_count == 2

        manifest_raw = CI.canonical_bytes(resolved.manifest)
        fresh = CLOSURE.resolve_closure(
            manifest_raw, canonical_assignments, registry)
        fresh_f = RESOLVED.validate_resolved_c7_result(
            f_compact, fresh, runtime_validator=runtime_validator)
        fresh_r = RESOLVED.validate_resolved_c7_result(
            r_compact, fresh, runtime_validator=runtime_validator)
        assert _same(fresh_f, f_result)
        assert _same(fresh_r, r_result)
        assert runtime_validator.full_validation_count == 4
        assert fresh.root_ids == (r_compact["result_id"],)
        assert fresh.artifact_ids == resolved.artifact_ids
        for artifact_id in fresh.artifact_ids:
            assert fresh.artifact_reference(artifact_id) == (
                resolved.artifact_reference(artifact_id))
            assert fresh.artifact_bytes(artifact_id) == (
                resolved.artifact_bytes(artifact_id))

        manifest = fresh.manifest
        _assert_exact_occurrences(
            manifest, f_compact, COMPACT.c7_result_occurrences, "result_id")
        _assert_exact_occurrences(
            manifest, r_compact, COMPACT.c7_result_occurrences, "result_id")
        _assert_exact_occurrences(
            manifest, f_subject, COMPACT.semantic_subject_occurrences,
            "semantic_subject_id")
        _assert_exact_occurrences(
            manifest, r_subject, COMPACT.semantic_subject_occurrences,
            "semantic_subject_id")
        assert manifest["body"]["artifact_count"] == len(
            manifest["body"]["artifact_index"])
        assert manifest["body"]["dependency_occurrence_count"] == len(
            manifest["body"]["dependency_occurrences"])
        assert fresh.scientific_authority is False
        assert fresh.independent_evidence is False

        collision_reference, collision_raw = explicit[-1]
        rejects(
            lambda: CLOSURE.build_and_resolve_closure(
                [COMPACT.c7_result_reference(r_compact)],
                assignments + ((collision_reference, collision_raw + b" "),),
                registry),
            "equal compact artifact ID with unequal exact bytes")

        rejects(
            lambda: RECORDS.support_document(r_compact),
            "R support-v3 without its exact F support parent")
        f_support = RECORDS.support_document(f_compact)
        r_support = RECORDS.support_document(
            r_compact, fusion_support=f_support)
        for level, support in (("F", f_support), ("R", r_support)):
            # support-v3 is deliberately a compact content-addressed
            # document, not a legacy canonical-identity envelope.  Exercise
            # each old admission parser on the complete real representation.
            rejects(
                lambda support=support: ADMISSION._support_identity(support),
                f"support-v3 {level} document accepted by admission-v1")
            rejects(
                lambda support=support: ADMISSION_V2._support_identity(
                    support),
                f"support-v3 {level} document accepted by admission-v2")
            rejects(
                lambda support=support: ADMISSION_V3._record_kind(support),
                f"support-v3 {level} document accepted by admission-v3")
        f_semantic_identity = _identity(
            f_result["payload"]["semantic_subject"])
        r_semantic_identity = _identity(
            r_result["payload"]["semantic_subject"])
        f_key_graph = RECORDS.pack_claim_key_compatibility_input(
            "F", f_semantic_identity)
        r_key_graph = RECORDS.pack_claim_key_compatibility_input(
            "R", r_semantic_identity)
        atlas_runtime_identity = _identity(
            subject_record["canonical_identity"]["payload"][
                "runtime_contract"])
        for level, semantic_identity in (
                ("F", f_semantic_identity),
                ("R", r_semantic_identity)):
            assert CI.canonical_bytes(CLAIM_COMPAT.claim_key(
                level, semantic_identity)) == CI.canonical_bytes(
                    LEGACY_CLAIM._claim_key(level, semantic_identity))
        assert CI.canonical_bytes(CLAIM_COMPAT.build_n_claim(
            atlas_runtime_identity, subject_record)) == CI.canonical_bytes(
                LEGACY_CLAIM.build_n_claim(
                    atlas_runtime_identity, subject_record))
        n_parent_graph = RECORDS.pack_n_parent_claim_compatibility_input(
            atlas_runtime_identity, subject_record)
        f_claim = RECORDS.claim_document(
            f_support,
            semantic_claim_key_compatibility_root=
                f_key_graph.root_reference,
            required_parent_claim=n_parent_graph.root_reference)
        r_claim = RECORDS.claim_document(
            r_support,
            semantic_claim_key_compatibility_root=
                r_key_graph.root_reference,
            required_parent_claim=f_claim)
        for level, claim in (("F", f_claim), ("R", r_claim)):
            rejects(
                lambda claim=claim: ADMISSION._support_identity(claim),
                f"claim-v2 {level} document accepted by admission-v1")
            rejects(
                lambda claim=claim: ADMISSION_V2._support_identity(claim),
                f"claim-v2 {level} document accepted by admission-v2")
            rejects(
                lambda claim=claim: ADMISSION_V3.CLAIMS.claim_identity(
                    claim),
                f"claim-v2 {level} document accepted by admission-v3")
        rejects(
            lambda: RECORDS.claim_document(
                r_support,
                semantic_claim_key_compatibility_root=
                    r_key_graph.root_reference,
                required_parent_claim=r_claim),
            "R claim-v2 with an R claim instead of its exact F parent")
        record_explicit = [
            (RECORDS.support_reference(f_support),
             CI.canonical_bytes(f_support)),
            (RECORDS.support_reference(r_support),
             CI.canonical_bytes(r_support)),
            (RECORDS.claim_reference(f_claim), CI.canonical_bytes(f_claim)),
            (RECORDS.claim_reference(r_claim), CI.canonical_bytes(r_claim)),
        ]
        record_assignments = _merge_exact_assignments(
            assignments, f_key_graph.assignments, r_key_graph.assignments,
            n_parent_graph.assignments, record_explicit)
        record_resolved, record_canonical_assignments = (
            CLOSURE.build_and_resolve_closure(
                [RECORDS.claim_reference(r_claim)], record_assignments,
                registry))
        assert _same(
            RECORDS.validate_resolved_support(
                f_support, record_resolved,
                runtime_validator=runtime_validator),
            f_result)
        assert _same(
            RECORDS.validate_resolved_support(
                r_support, record_resolved,
                runtime_validator=runtime_validator),
            r_result)
        RECORDS.validate_resolved_claim(
            f_claim, record_resolved, runtime_validator=runtime_validator)
        RECORDS.validate_resolved_claim(
            r_claim, record_resolved, runtime_validator=runtime_validator)
        assert runtime_validator.full_validation_count == 6

        record_fresh = CLOSURE.resolve_closure(
            CI.canonical_bytes(record_resolved.manifest),
            record_canonical_assignments, registry)
        RECORDS.validate_resolved_claim(
            f_claim, record_fresh, runtime_validator=runtime_validator)
        RECORDS.validate_resolved_claim(
            r_claim, record_fresh, runtime_validator=runtime_validator)
        assert runtime_validator.full_validation_count == 8
        assert record_fresh.root_ids == (r_claim["claim_id"],)
        assert record_fresh.artifact_ids == record_resolved.artifact_ids
        for artifact_id in record_fresh.artifact_ids:
            assert record_fresh.artifact_reference(artifact_id) == (
                record_resolved.artifact_reference(artifact_id))
            assert record_fresh.artifact_bytes(artifact_id) == (
                record_resolved.artifact_bytes(artifact_id))
        record_manifest = record_fresh.manifest
        for record in (f_support, r_support):
            _assert_exact_occurrences(
                record_manifest, record, COMPACT.support_occurrences,
                "support_id")
        for record in (f_claim, r_claim):
            _assert_exact_occurrences(
                record_manifest, record, COMPACT.claim_occurrences,
                "claim_id")
        assert record_fresh.scientific_authority is False
        assert record_fresh.independent_evidence is False
        claim_collision_reference, claim_collision_raw = record_explicit[-1]
        rejects(
            lambda: CLOSURE.build_and_resolve_closure(
                [RECORDS.claim_reference(r_claim)],
                record_assignments + ((
                    claim_collision_reference, claim_collision_raw + b" "),),
                registry),
            "equal claim-v2 ID with unequal exact bytes")

        rejects(
            lambda: RECORDS.validate_resolved_claim(
                f_claim, record_fresh, runtime_validator=None),
            "claim-v2 without a fixed Runtime-v3 capability")

        wrong_key_f_claim = RECORDS.claim_document(
            f_support,
            semantic_claim_key_compatibility_root=
                r_key_graph.root_reference,
            required_parent_claim=n_parent_graph.root_reference)
        wrong_key_r_claim = RECORDS.claim_document(
            r_support,
            semantic_claim_key_compatibility_root=
                r_key_graph.root_reference,
            required_parent_claim=wrong_key_f_claim)
        wrong_key_assignments = _merge_exact_assignments(
            assignments, r_key_graph.assignments,
            n_parent_graph.assignments, record_explicit[:2], (
                (RECORDS.claim_reference(wrong_key_f_claim),
                 CI.canonical_bytes(wrong_key_f_claim)),
                (RECORDS.claim_reference(wrong_key_r_claim),
                 CI.canonical_bytes(wrong_key_r_claim)),
            ))
        wrong_key_resolved, _wrong_key_canonical = (
            CLOSURE.build_and_resolve_closure(
                [RECORDS.claim_reference(wrong_key_r_claim)],
                wrong_key_assignments, registry))
        rejects(
            lambda: RECORDS.validate_resolved_claim(
                wrong_key_r_claim, wrong_key_resolved,
                runtime_validator=runtime_validator),
            "F claim-v2 with an exact R semantic claim key")

        wrong_n_claim = CLAIM_COMPAT.build_n_claim(
            atlas_runtime_identity, subject_record)
        wrong_n_payload = copy.deepcopy(
            wrong_n_claim["canonical_identity"]["payload"])
        wrong_n_payload["assertion"]["claim_scope"][
            "category_census_completeness_computed"] = True
        wrong_n_identity = CI.mint_identity(
            CLAIM_COMPAT.CLAIM_DOMAIN, CLAIM_COMPAT.CLAIM_NAMESPACE,
            wrong_n_payload)
        wrong_n_claim = {
            "schema": CLAIM_COMPAT.CLAIM_DOCUMENT_SCHEMA,
            "claim_id": wrong_n_identity["id"],
            "canonical_identity": wrong_n_identity,
        }
        wrong_n_input = RECORDS._compatibility_document(
            RECORDS.N_PARENT_INPUT_SCHEMA, {"n_claim": wrong_n_claim})
        wrong_n_graph = RECORDS.ENVELOPE.pack_root_document(
            wrong_n_input,
            root_profile=COMPACT.CLAIM_COMPATIBILITY_SCOPE)
        wrong_n_f_claim = RECORDS.claim_document(
            f_support,
            semantic_claim_key_compatibility_root=
                f_key_graph.root_reference,
            required_parent_claim=wrong_n_graph.root_reference)
        wrong_n_r_claim = RECORDS.claim_document(
            r_support,
            semantic_claim_key_compatibility_root=
                r_key_graph.root_reference,
            required_parent_claim=wrong_n_f_claim)
        wrong_n_assignments = _merge_exact_assignments(
            assignments, f_key_graph.assignments, r_key_graph.assignments,
            wrong_n_graph.assignments, record_explicit[:2], (
                (RECORDS.claim_reference(wrong_n_f_claim),
                 CI.canonical_bytes(wrong_n_f_claim)),
                (RECORDS.claim_reference(wrong_n_r_claim),
                 CI.canonical_bytes(wrong_n_r_claim)),
            ))
        wrong_n_resolved, _wrong_n_canonical = (
            CLOSURE.build_and_resolve_closure(
                [RECORDS.claim_reference(wrong_n_r_claim)],
                wrong_n_assignments, registry))
        rejects(
            lambda: RECORDS.validate_resolved_claim(
                wrong_n_r_claim, wrong_n_resolved,
                runtime_validator=runtime_validator),
            "F claim-v2 whose N parent overclaims census completeness")

        changed_authority = copy.deepcopy(f_claim)
        changed_authority["body"]["scientific_authority"] = True
        changed_authority["claim_id"] = COMPACT._document_id(
            COMPACT._CLAIM_PREFIX, COMPACT._CLAIM_TAG,
            changed_authority["body"])
        rejects(
            lambda: COMPACT.validate_claim(changed_authority),
            "claim-v2 with scientific authority before assurance/admission")
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)

    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " compact F-to-R closure "
        "reconstructed exact SP2/XR2 identities through a fresh resolver, "
        "then validated support-v3 and v1-key/N-parent-compatible claim-v2; "
        "all dependency occurrences and bytes survived, collisions were "
        "rejected, and no C4/C5 solver or category-algebra resolver ran")
    return {
        "f_claim": f_claim,
        "r_claim": r_claim,
        "resolved": record_fresh,
        "assignments": _resolved_assignments_without_registry(record_fresh),
    }


def _assurance_control_plane():
    component, _component_raw = ASSURANCE_COMPONENT.load_registry(
        expected_semantic_sha256=
            ASSURANCE_COMPONENT.REGISTRY_SEMANTIC_SHA256)
    effective, _effective_raw = EFFECTIVE_ASSURANCE.load_registry(
        expected_semantic_sha256=
            EFFECTIVE_ASSURANCE.REGISTRY_SEMANTIC_SHA256)
    runtime, _runtime_raw = RUNTIME_V5.load_registry(
        expected_semantic_sha256=RUNTIME_V5.REGISTRY_SEMANTIC_SHA256)

    compiler = EFFECTIVE_ASSURANCE.resolve_component(
        ASSURANCE_COMPONENT.ROLE, scope=ASSURANCE_COMPONENT.SCOPE,
        registry=effective)
    assert compiler is (
        ASSURANCE.compile_successor_c6_assurance_profile_registry_candidate)
    registry = _compile_profile_registry(compiler)
    assert registry.document["registry_id"] == (
        ASSURANCE.COMBINED_PROFILE_REGISTRY_ID)
    assert len(registry.document["body"]["profiles"]) == (
        ASSURANCE.COMBINED_PROFILE_COUNT)
    base = _compile_profile_registry(
        C6_COMPACT.compile_successor_c6_profile_registry_candidate)
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    combined_rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    assert all(combined_rows[schema] == row
               for schema, row in base_rows.items())

    binding = EFFECTIVE_ASSURANCE.component_binding(
        ASSURANCE_COMPONENT.ROLE, scope=ASSURANCE_COMPONENT.SCOPE,
        registry=effective)
    EFFECTIVE_ASSURANCE.validate_component_binding(
        binding, ASSURANCE_COMPONENT.ROLE,
        scope=ASSURANCE_COMPONENT.SCOPE, registry=effective)
    assert runtime["body"]["profile_component_binding"] == binding
    assert runtime["body"]["profile_registry"] == {
        "schema": CLOSURE.PROFILE_REGISTRY_SCHEMA,
        "registry_id": registry.document["registry_id"],
    }
    assert "independent_c6_assurance_and_admission" not in (
        effective["open_requirements"])
    for requirement in (
            "receipt_backed_c6_candidate_admission",
            "native_compact_atlas_n_context_profiles",
            "released_c6_assurance_profile_and_environment_authority"):
        assert requirement in effective["open_requirements"]

    dependency_paths = set(
        component["supplemental_components"][0]["dependency_paths"])
    for required in (
            "prototype/solver_verifier_cr1_c6_assurance.py",
            "prototype/solver_verifier_cr1_independent_c6_records.py",
            "prototype/solver_verifier_cr1_successor_compact.py"):
        assert required in dependency_paths
    rejects(
        lambda: ASSURANCE_COMPONENT.validate_registry(
            component, require_released=True),
        "released authority from the C6 assurance source overlay")
    rejects(
        lambda: EFFECTIVE_ASSURANCE.validate_registry(
            effective, require_released=True),
        "released authority from the effective assurance overlay")
    rejects(
        lambda: RUNTIME_V5.validate_registry(runtime, require_released=True),
        "released authority from the assurance RuntimeContract")

    changed_runtime = copy.deepcopy(runtime)
    changed_runtime["body"]["profile_registry"]["registry_id"] = (
        "closed-artifact-profile-registry-sha256-" + "0" * 64)
    rejects(
        lambda: RUNTIME_V5.validate_registry(changed_runtime),
        "a substituted assurance profile registry binding")
    assignments = RUNTIME_V5.artifact_assignments(runtime)
    assert any(
        reference == RUNTIME_V5.runtime_reference(runtime)
        for reference, _raw in assignments)
    runtime_capability = RUNTIME_V5.open_assurance_runtime()
    rejects(
        lambda: copy.copy(runtime_capability),
        "a copied source-bound assurance runtime capability")
    return runtime, runtime_capability, assignments, registry


def _native_control_plane():
    component, _component_raw = NATIVE_COMPONENT.load_registry(
        expected_semantic_sha256=NATIVE_COMPONENT.REGISTRY_SEMANTIC_SHA256)
    effective, _effective_raw = EFFECTIVE_NATIVE.load_registry(
        expected_semantic_sha256=EFFECTIVE_NATIVE.REGISTRY_SEMANTIC_SHA256)
    runtime, _runtime_raw = RUNTIME_V6.load_registry(
        expected_semantic_sha256=RUNTIME_V6.REGISTRY_SEMANTIC_SHA256)

    compiler = EFFECTIVE_NATIVE.resolve_component(
        NATIVE_COMPONENT.ROLE, scope=NATIVE_COMPONENT.SCOPE,
        registry=effective)
    assert compiler is NATIVE.compile_native_n_context_profile_registry_candidate
    registry = _compile_profile_registry(compiler)
    assert registry.document["registry_id"] == (
        NATIVE.COMBINED_PROFILE_REGISTRY_ID)
    assert len(registry.document["body"]["profiles"]) == (
        NATIVE.COMBINED_PROFILE_COUNT)
    base = _compile_profile_registry(
        ASSURANCE.compile_successor_c6_assurance_profile_registry_candidate)
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    combined_rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    assert all(combined_rows[schema] == row
               for schema, row in base_rows.items())
    assert set(combined_rows) - set(base_rows) == {
        NATIVE.SUBJECT_RECORD_SCHEMA,
        NATIVE.RELATION_RECORD_SCHEMA,
        NATIVE.EQUIVALENCE_CONTEXT_SCHEMA,
        NATIVE.ADMISSION_RECEIPT_SCHEMA,
        NATIVE.ADMISSION_MANIFEST_SCHEMA,
        NATIVE.N_SUPPORT_SCHEMA,
        NATIVE.CONTEXT_SUPPORT_SCHEMA,
        NATIVE.CLAIM_VALIDATION_SCHEMA,
        NATIVE.RUNTIME_SCHEMA,
    }

    binding = EFFECTIVE_NATIVE.component_binding(
        NATIVE_COMPONENT.ROLE, scope=NATIVE_COMPONENT.SCOPE,
        registry=effective)
    EFFECTIVE_NATIVE.validate_component_binding(
        binding, NATIVE_COMPONENT.ROLE,
        scope=NATIVE_COMPONENT.SCOPE, registry=effective)
    assert runtime["body"]["profile_component_binding"] == binding
    assert runtime["body"]["profile_registry"] == {
        "schema": CLOSURE.PROFILE_REGISTRY_SCHEMA,
        "registry_id": registry.document["registry_id"],
    }
    assert "native_compact_atlas_n_context_profiles" not in (
        effective["open_requirements"])
    for requirement in (
            "receipt_backed_c6_candidate_admission",
            "released_c6_assurance_profile_and_environment_authority",
            "released_native_n_context_profile_and_environment_authority"):
        assert requirement in effective["open_requirements"]

    dependency_paths = set(
        component["supplemental_components"][0]["dependency_paths"])
    for required in (
            "prototype/solver_verifier_cr1_native_n_context.py",
            "prototype/solver_verifier_cr1_c6_assurance.py",
            "prototype/solver_verifier_cr1_independent_c6_records.py",
            "prototype/based_ring_canonicalization_integration.py",
            "prototype/schemas/"
            "scientific_cr1_native_n_context_v1_candidate.schema.json"):
        assert required in dependency_paths
    rejects(
        lambda: NATIVE_COMPONENT.validate_registry(
            component, require_released=True),
        "released authority from the native N/context source overlay")
    rejects(
        lambda: EFFECTIVE_NATIVE.validate_registry(
            effective, require_released=True),
        "released authority from the native N/context effective overlay")
    rejects(
        lambda: RUNTIME_V6.validate_registry(runtime, require_released=True),
        "released authority from the native N/context RuntimeContract")

    changed_runtime = copy.deepcopy(runtime)
    changed_runtime["body"]["profile_registry"]["registry_id"] = (
        "closed-artifact-profile-registry-sha256-" + "0" * 64)
    rejects(
        lambda: RUNTIME_V6.validate_registry(changed_runtime),
        "a substituted native N/context profile registry binding")
    assignments = RUNTIME_V6.artifact_assignments(runtime)
    assert any(
        reference == RUNTIME_V6.runtime_reference(runtime)
        for reference, _raw in assignments)
    runtime_capability = RUNTIME_V6.open_native_context_runtime()
    rejects(
        lambda: copy.copy(runtime_capability),
        "a copied source-bound native N/context runtime capability")
    return runtime, runtime_capability, assignments, registry


def _candidate_admission_control_plane():
    component, _component_raw = ADMISSION_COMPONENT.load_registry(
        expected_semantic_sha256=
            ADMISSION_COMPONENT.REGISTRY_SEMANTIC_SHA256)
    effective, _effective_raw = EFFECTIVE_ADMISSION.load_registry(
        expected_semantic_sha256=
            EFFECTIVE_ADMISSION.REGISTRY_SEMANTIC_SHA256)
    runtime, _runtime_raw = RUNTIME_V7.load_registry(
        expected_semantic_sha256=RUNTIME_V7.REGISTRY_SEMANTIC_SHA256)

    compiler = EFFECTIVE_ADMISSION.resolve_component(
        ADMISSION_COMPONENT.ROLE, scope=ADMISSION_COMPONENT.SCOPE,
        registry=effective)
    assert compiler is (
        CANDIDATE_ADMISSION.
        compile_candidate_admission_profile_registry_candidate)
    registry = _compile_profile_registry(compiler)
    assert registry.document["registry_id"] == (
        CANDIDATE_ADMISSION.COMBINED_PROFILE_REGISTRY_ID)
    assert len(registry.document["body"]["profiles"]) == (
        CANDIDATE_ADMISSION.COMBINED_PROFILE_COUNT)
    base = _compile_profile_registry(
        NATIVE.compile_native_n_context_profile_registry_candidate)
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    combined_rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    assert all(combined_rows[schema] == row
               for schema, row in base_rows.items())
    assert set(combined_rows) - set(base_rows) == {
        CANDIDATE_ADMISSION.ASSURANCE_SCHEMA,
        CANDIDATE_ADMISSION.RECEIPT_SCHEMA,
        CANDIDATE_ADMISSION.MANIFEST_SCHEMA,
        CANDIDATE_ADMISSION.RUNTIME_SCHEMA,
    }

    binding = EFFECTIVE_ADMISSION.component_binding(
        ADMISSION_COMPONENT.ROLE, scope=ADMISSION_COMPONENT.SCOPE,
        registry=effective)
    EFFECTIVE_ADMISSION.validate_component_binding(
        binding, ADMISSION_COMPONENT.ROLE,
        scope=ADMISSION_COMPONENT.SCOPE, registry=effective)
    assert runtime["body"]["profile_component_binding"] == binding
    assert runtime["body"]["profile_registry"] == {
        "schema": CLOSURE.PROFILE_REGISTRY_SCHEMA,
        "registry_id": registry.document["registry_id"],
    }
    assert "receipt_backed_c6_candidate_admission" not in (
        effective["open_requirements"])
    for requirement in (
            "released_native_n_context_profile_and_environment_authority",
            "exact_category_canon_and_current_view_integration",
            "released_candidate_admission_profile_and_environment_authority"):
        assert requirement in effective["open_requirements"]

    dependency_paths = set(
        component["supplemental_components"][0]["dependency_paths"])
    for required in (
            "prototype/solver_verifier_cr1_candidate_admission.py",
            "prototype/solver_verifier_cr1_native_n_context.py",
            "prototype/solver_verifier_cr1_c6_assurance.py",
            "prototype/schemas/"
            "scientific_cr1_candidate_admission_v1_candidate.schema.json"):
        assert required in dependency_paths
    rejects(
        lambda: ADMISSION_COMPONENT.validate_registry(
            component, require_released=True),
        "released authority from the candidate-admission source overlay")
    rejects(
        lambda: EFFECTIVE_ADMISSION.validate_registry(
            effective, require_released=True),
        "released authority from the candidate-admission effective overlay")
    rejects(
        lambda: RUNTIME_V7.validate_registry(runtime, require_released=True),
        "released authority from the candidate-admission RuntimeContract")

    changed_runtime = copy.deepcopy(runtime)
    changed_runtime["body"]["profile_registry"]["registry_id"] = (
        "closed-artifact-profile-registry-sha256-" + "0" * 64)
    rejects(
        lambda: RUNTIME_V7.validate_registry(changed_runtime),
        "a substituted candidate-admission profile registry binding")
    changed_media = copy.deepcopy(runtime)
    python_component = next(
        row for row in changed_media["body"]["components"]
        if row["artifact"]["artifact_schema"] == "python-source@v1")
    python_component["artifact"]["media_type"] = "application/json"
    rejects(
        lambda: CANDIDATE_ADMISSION.validate_runtime(changed_media),
        "a Python source component mislabeled as JSON media")
    assignments = RUNTIME_V7.artifact_assignments(runtime)
    assert any(
        reference == RUNTIME_V7.runtime_reference(runtime)
        for reference, _raw in assignments)
    runtime_capability = RUNTIME_V7.open_candidate_admission_runtime()
    rejects(
        lambda: copy.copy(runtime_capability),
        "a copied source-bound candidate-admission runtime capability")
    rejects(
        lambda: CANDIDATE_ADMISSION.ValidatedCandidateAdmissionRuntime(
            runtime),
        "a caller-constructed candidate-admission runtime capability")
    return runtime, runtime_capability, assignments, registry


def _category_membership_control_plane():
    component, _component_raw = MEMBERSHIP_COMPONENT.load_registry(
        expected_semantic_sha256=
            MEMBERSHIP_COMPONENT.REGISTRY_SEMANTIC_SHA256)
    effective, _effective_raw = EFFECTIVE_MEMBERSHIP.load_registry(
        expected_semantic_sha256=
            EFFECTIVE_MEMBERSHIP.REGISTRY_SEMANTIC_SHA256)
    runtime, _runtime_raw = RUNTIME_V8.load_registry(
        expected_semantic_sha256=RUNTIME_V8.REGISTRY_SEMANTIC_SHA256)

    compiler = EFFECTIVE_MEMBERSHIP.resolve_component(
        MEMBERSHIP_COMPONENT.ROLE, scope=MEMBERSHIP_COMPONENT.SCOPE,
        registry=effective)
    assert compiler is (
        CATEGORY_MEMBERSHIP.
        compile_category_membership_profile_registry_candidate)
    registry = _compile_profile_registry(compiler)
    assert registry.document["registry_id"] == (
        CATEGORY_MEMBERSHIP.COMBINED_PROFILE_REGISTRY_ID)
    assert len(registry.document["body"]["profiles"]) == (
        CATEGORY_MEMBERSHIP.COMBINED_PROFILE_COUNT)
    base = _compile_profile_registry(
        CANDIDATE_ADMISSION.
        compile_candidate_admission_profile_registry_candidate)
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    combined_rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    assert all(combined_rows[schema] == row
               for schema, row in base_rows.items())
    assert set(combined_rows) - set(base_rows) == {
        CATEGORY_MEMBERSHIP.ASSURANCE_SCHEMA,
        CATEGORY_MEMBERSHIP.RECEIPT_SCHEMA,
        CATEGORY_MEMBERSHIP.MANIFEST_SCHEMA,
        CATEGORY_MEMBERSHIP.RUNTIME_SCHEMA,
    }

    binding = EFFECTIVE_MEMBERSHIP.component_binding(
        MEMBERSHIP_COMPONENT.ROLE, scope=MEMBERSHIP_COMPONENT.SCOPE,
        registry=effective)
    EFFECTIVE_MEMBERSHIP.validate_component_binding(
        binding, MEMBERSHIP_COMPONENT.ROLE,
        scope=MEMBERSHIP_COMPONENT.SCOPE, registry=effective)
    assert runtime["body"]["profile_component_binding"] == binding
    assert runtime["body"]["profile_registry"] == {
        "schema": CLOSURE.PROFILE_REGISTRY_SCHEMA,
        "registry_id": registry.document["registry_id"],
    }
    assert runtime["body"]["category_algebra_recomputed"] is False
    assert runtime["body"]["independent_c7_implementation_bound"] is False
    for requirement in (
            "independent_c7_category_identity_replay",
            "released_equivalence_identity_component_and_environment_"
            "authority",
            "current_canon_event_view_assembly_and_guarded_writer_"
            "integration"):
        assert requirement in effective["open_requirements"]

    dependency_paths = set(
        component["supplemental_components"][0]["dependency_paths"])
    for required in (
            "prototype/solver_verifier_cr1_category_membership.py",
            "prototype/solver_verifier_cr1_candidate_admission.py",
            "prototype/solver_verifier_cr1_native_n_context.py",
            "prototype/kb_identity_v2.py",
            "prototype/schemas/"
            "scientific_cr1_category_membership_v1_candidate.schema.json"):
        assert required in dependency_paths
    rejects(
        lambda: MEMBERSHIP_COMPONENT.validate_registry(
            component, require_released=True),
        "released authority from the category-membership source overlay")
    rejects(
        lambda: EFFECTIVE_MEMBERSHIP.validate_registry(
            effective, require_released=True),
        "released authority from the category-membership effective overlay")
    rejects(
        lambda: RUNTIME_V8.validate_registry(
            runtime, require_released=True),
        "released authority from the category-membership RuntimeContract")

    changed_runtime = copy.deepcopy(runtime)
    changed_runtime["body"]["independent_c7_implementation_bound"] = True
    rejects(
        lambda: CATEGORY_MEMBERSHIP.validate_runtime(changed_runtime),
        "a membership runtime claiming an absent independent C7 component")
    changed_runtime = copy.deepcopy(runtime)
    changed_runtime["body"]["profile_registry"]["registry_id"] = (
        "closed-artifact-profile-registry-sha256-" + "0" * 64)
    rejects(
        lambda: RUNTIME_V8.validate_registry(changed_runtime),
        "a substituted category-membership profile registry binding")
    assignments = RUNTIME_V8.artifact_assignments(runtime)
    assert any(
        reference == RUNTIME_V8.runtime_reference(runtime)
        for reference, _raw in assignments)
    runtime_capability = RUNTIME_V8.open_category_membership_runtime()
    rejects(
        lambda: copy.copy(runtime_capability),
        "a copied source-bound category-membership runtime capability")
    rejects(
        lambda: CATEGORY_MEMBERSHIP.ValidatedCategoryMembershipRuntime(
            runtime),
        "a caller-constructed category-membership runtime capability")
    return runtime, runtime_capability, assignments, registry


def _independent_c7_control_plane():
    component, _component_raw = C7_COMPONENT.load_registry(
        expected_semantic_sha256=C7_COMPONENT.REGISTRY_SEMANTIC_SHA256)
    effective, _effective_raw = EFFECTIVE_C7.load_registry(
        expected_semantic_sha256=EFFECTIVE_C7.REGISTRY_SEMANTIC_SHA256)
    runtime, _runtime_raw = RUNTIME_V9.load_registry(
        expected_semantic_sha256=RUNTIME_V9.REGISTRY_SEMANTIC_SHA256)

    compiler = EFFECTIVE_C7.resolve_component(
        C7_COMPONENT.ROLE, scope=C7_COMPONENT.SCOPE,
        registry=effective)
    assert compiler is (
        INDEPENDENT_C7.compile_independent_c7_profile_registry_candidate)
    registry = _compile_profile_registry(compiler)
    assert registry.document["registry_id"] == (
        INDEPENDENT_C7.COMBINED_PROFILE_REGISTRY_ID)
    assert len(registry.document["body"]["profiles"]) == (
        INDEPENDENT_C7.COMBINED_PROFILE_COUNT)
    base = _compile_profile_registry(
        CATEGORY_MEMBERSHIP.
        compile_category_membership_profile_registry_candidate)
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    combined_rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    assert all(combined_rows[schema] == row
               for schema, row in base_rows.items())
    assert set(combined_rows) - set(base_rows) == {
        INDEPENDENT_C7.IMPLEMENTATION_SCHEMA,
        INDEPENDENT_C7.RUNTIME_SCHEMA,
        INDEPENDENT_C7.REPLAY_SCHEMA,
        INDEPENDENT_C7.MANIFEST_SCHEMA,
    }

    binding = EFFECTIVE_C7.component_binding(
        C7_COMPONENT.ROLE, scope=C7_COMPONENT.SCOPE,
        registry=effective)
    EFFECTIVE_C7.validate_component_binding(
        binding, C7_COMPONENT.ROLE, scope=C7_COMPONENT.SCOPE,
        registry=effective)
    assert runtime["body"]["profile_component_binding"] == binding
    assert runtime["body"]["profile_registry"] == {
        "schema": CLOSURE.PROFILE_REGISTRY_SCHEMA,
        "registry_id": registry.document["registry_id"],
    }
    assert runtime["body"]["execution_runtime_schema"] == (
        INDEPENDENT_C7_MATH.EXECUTION_RUNTIME.SCHEMA)
    assert runtime["body"]["primary_c7_orbit_implementation_selected"] is (
        False)
    assert runtime["body"]["independent_c7_implementation_selected"] is True
    assert runtime["body"]["category_algebra_recomputed"] is False
    assert "independent_c7_category_identity_replay" not in (
        effective["open_requirements"])
    for requirement in (
            "released_equivalence_identity_component_and_environment_"
            "authority",
            "current_canon_event_view_assembly_and_guarded_writer_"
            "integration"):
        assert requirement in effective["open_requirements"]

    dependency_paths = set(
        component["supplemental_components"][0]["dependency_paths"])
    for required in (
            "prototype/solver_verifier_cr1_independent_c7.py",
            "prototype/atlas_fr_independent_c7.py",
            "prototype/canonical_gauge_lattice.py",
            "prototype/exact_runtime_attestation_v3.py",
            "prototype/jl/"
            "scientific_cr1_independent_c7_invariant_driver.jl",
            "prototype/schemas/"
            "scientific_cr1_independent_c7_v1_candidate.schema.json",
            "prototype/schemas/exact_runtime_attestation_v3.schema.json"):
        assert required in dependency_paths
    rejects(
        lambda: C7_COMPONENT.validate_registry(
            component, require_released=True),
        "released authority from the independent-C7 source overlay")
    rejects(
        lambda: EFFECTIVE_C7.validate_registry(
            effective, require_released=True),
        "released authority from the independent-C7 effective overlay")
    rejects(
        lambda: RUNTIME_V9.validate_registry(
            runtime, require_released=True),
        "released authority from the independent-C7 RuntimeContract")

    changed_runtime = copy.deepcopy(runtime)
    changed_runtime["body"][
        "primary_c7_orbit_implementation_selected"] = True
    rejects(
        lambda: INDEPENDENT_C7.validate_runtime(changed_runtime),
        "an independent-C7 runtime selecting the primary orbit code")
    changed_runtime = copy.deepcopy(runtime)
    changed_runtime["body"]["profile_registry"]["registry_id"] = (
        "closed-artifact-profile-registry-sha256-" + "0" * 64)
    rejects(
        lambda: RUNTIME_V9.validate_registry(changed_runtime),
        "a substituted independent-C7 profile registry binding")
    assignments = RUNTIME_V9.artifact_assignments(runtime)
    assert any(
        reference == RUNTIME_V9.runtime_reference(runtime)
        for reference, _raw in assignments)
    runtime_capability = RUNTIME_V9.open_independent_c7_runtime()
    rejects(
        lambda: copy.copy(runtime_capability),
        "a copied source-bound independent-C7 runtime capability")
    rejects(
        lambda: INDEPENDENT_C7.ValidatedIndependentC7Runtime(runtime),
        "a caller-constructed independent-C7 runtime capability")
    return runtime, runtime_capability, assignments, registry


def _remint_assurance(document, change):
    changed = copy.deepcopy(document)
    change(changed["body"])
    changed["assurance_id"] = ASSURANCE._content_id(
        ASSURANCE._ASSURANCE_PREFIX, ASSURANCE._ASSURANCE_TAG,
        changed["body"])
    return changed


def run_c6_assurance_controls(
        *, compact, f_adapter, r_adapter, adapter_resolved,
        assurance_runtime, assurance_runtime_capability,
        assurance_runtime_assignments,
        assurance_registry, route_label):
    """Join native 37/47-profile evidence, then replay one 49 closure."""
    route = ADAPTER.adapter_record_identity(f_adapter)["payload"]["route"]
    assert ADAPTER.adapter_record_identity(r_adapter)["payload"][
        "route"] == route
    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " assurance phase 1/3 fresh independent C6 mathematics",
        flush=True)

    def forbidden_primary(*_args, **_kwargs):
        raise AssertionError(
            "independent C6 assurance invoked primary category mathematics")

    primary_controls = (
        (F_ARTIFACT, "build_validity_proposition"),
        (R_ARTIFACT, "build_validity_proposition"),
        (OBJECT, "execute_closed_presentation"),
    )
    originals = [
        (owner, name, getattr(owner, name))
        for owner, name in primary_controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden_primary)
        execution = C6.execute_route(
            (f_adapter, r_adapter), adapter_resolved)
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)

    c6_runtime, _c6_runtime_raw = RUNTIME_V4.load_registry(
        expected_semantic_sha256=RUNTIME_V4.REGISTRY_SEMANTIC_SHA256)
    wrappers = C6_RECORDS.build_route_wrappers(
        execution,
        closure_runtime_contract=RUNTIME_V4.runtime_reference(c6_runtime))
    f_wrapper, r_wrapper = wrappers
    c6_assignments = C6_RECORDS.merge_exact_assignments(
        _resolved_assignments_without_registry(adapter_resolved),
        C6_RECORDS.execution_assignments(execution, wrappers),
        RUNTIME_V4.artifact_assignments(c6_runtime))
    c6_registry = _compile_profile_registry(
        C6_COMPACT.compile_successor_c6_profile_registry_candidate)
    c6_resolved, c6_canonical = CLOSURE.build_and_resolve_closure(
        [C6_RECORDS.wrapper_reference(r_wrapper)],
        c6_assignments, c6_registry)
    C6_RECORDS.validate_resolved_wrapper(f_wrapper, c6_resolved)
    C6_RECORDS.validate_resolved_wrapper(r_wrapper, c6_resolved)
    c6_fresh = CLOSURE.resolve_closure(
        CI.canonical_bytes(c6_resolved.manifest), c6_canonical, c6_registry)
    C6_RECORDS.validate_resolved_wrapper(f_wrapper, c6_fresh)
    C6_RECORDS.validate_resolved_wrapper(r_wrapper, c6_fresh)

    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " assurance phase 2/3 native 37/47-profile full validation and join",
        flush=True)
    runtime_validator = RUNTIME_V3.open_resolved_validator()

    def forbidden_fold_algebra(*_args, **_kwargs):
        raise AssertionError(
            "C6 assurance fold invoked C4/C5 or a category solver")

    fold_controls = (
        (C6, "_run_math"),
        (F_ARTIFACT, "build_validity_proposition"),
        (R_ARTIFACT, "build_validity_proposition"),
        (F_SUBJECT, "resolve_scalar_subject"),
        (R_SUBJECT, "resolve_scalar_subject"),
        (OLD_CONTEXT, "resolve_subject"),
        (OBJECT, "execute_closed_presentation"),
        (SUBJECT, "_run_kernel"),
        (SUBJECT, "resolve_subject_from_receipt"),
    )
    originals = [
        (owner, name, getattr(owner, name))
        for owner, name in fold_controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden_fold_algebra)
        rejects(
            lambda: ASSURANCE.open_assurance_session(
                compact["resolved"], c6_fresh,
                runtime_validator=runtime_validator,
                assurance_runtime_capability=assurance_runtime),
            "a raw Runtime-v5 document in place of its fixed capability")
        session = ASSURANCE.open_assurance_session(
            compact["resolved"], c6_fresh,
            runtime_validator=runtime_validator,
            assurance_runtime_capability=assurance_runtime_capability)
        f_assurance, r_assurance = session.build_assurances(
            compact["f_claim"], compact["r_claim"],
            f_wrapper, r_wrapper)
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)
    assert runtime_validator.full_validation_count == 2

    assurance_assignments = C6_RECORDS.merge_exact_assignments(
        compact["assignments"],
        _resolved_assignments_without_registry(c6_fresh),
        assurance_runtime_assignments,
        ((ASSURANCE.assurance_reference(f_assurance),
          CI.canonical_bytes(f_assurance)),
         (ASSURANCE.assurance_reference(r_assurance),
          CI.canonical_bytes(r_assurance))))
    resolved, canonical_assignments = CLOSURE.build_and_resolve_closure(
        [ASSURANCE.assurance_reference(r_assurance)],
        assurance_assignments, assurance_registry)

    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " assurance phase 3/3 fresh 49-profile no-algebra replay",
        flush=True)
    def forbidden_replay(*_args, **_kwargs):
        raise AssertionError(
            "fresh assurance replay reran primary/C6 mathematics or C7")

    replay_controls = (
        *fold_controls,
        (RECORDS, "validate_resolved_claim"),
        (RESOLVED, "validate_resolved_c7_result"),
    )
    originals = [
        (owner, name, getattr(owner, name))
        for owner, name in replay_controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden_replay)
        ASSURANCE.validate_resolved_assurance(f_assurance, resolved)
        ASSURANCE.validate_resolved_assurance(r_assurance, resolved)
        fresh = CLOSURE.resolve_closure(
            CI.canonical_bytes(resolved.manifest), canonical_assignments,
            assurance_registry)
        ASSURANCE.validate_resolved_assurance(f_assurance, fresh)
        ASSURANCE.validate_resolved_assurance(r_assurance, fresh)
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)

    assert fresh.root_ids == (r_assurance["assurance_id"],)
    assert fresh.artifact_ids == resolved.artifact_ids
    assert fresh.scientific_authority is False
    assert fresh.independent_evidence is False
    for document in (f_assurance, r_assurance):
        body = document["body"]
        assert body["exact_cross_lane_agreement"] is True
        assert body["independent_mathematical_replay_consumed"] is True
        assert body["native_compact_n_context_consumed"] is False
        assert body["admission_eligible"] is False
        for field in (
                "scientific_authority", "category_identity_authority",
                "equivalence_authority", "admission_authority",
                "current_view_authority", "released_authority",
                "writer_authority", "product_authority"):
            assert body[field] is False
        _assert_exact_occurrences(
            fresh.manifest, document, ASSURANCE.assurance_occurrences,
            "assurance_id")

    changed = _remint_assurance(
        f_assurance,
        lambda body: body.__setitem__(
            "native_compact_n_context_consumed", True))
    rejects(
        lambda: ASSURANCE.validate_assurance(changed),
        "assurance that invented native compact N/context evidence")
    for parser, label in (
            (ADMISSION._support_identity, "admission-v1"),
            (ADMISSION_V2._support_identity, "admission-v2"),
            (ADMISSION_V3._record_kind, "admission-v3")):
        rejects(
            lambda parser=parser: parser(r_assurance),
            "C6 assurance accepted by " + label)

    collision_reference = ASSURANCE.assurance_reference(r_assurance)
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            [collision_reference],
            assurance_assignments + ((
                collision_reference, CI.canonical_bytes(r_assurance) + b" "),),
            assurance_registry),
        "equal assurance address with unequal exact bytes")
    missing_runtime_id = RUNTIME_V5.runtime_reference(
        assurance_runtime)["artifact_id"]
    incomplete = tuple(
        assignment for assignment in assurance_assignments
        if assignment[0]["artifact_id"] != missing_runtime_id)
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            [ASSURANCE.assurance_reference(r_assurance)], incomplete,
            assurance_registry),
        "assurance without its source-bound RuntimeContract")

    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " native 37-profile primary and 47-profile independent C6 evidence "
        "joined into a fresh 49-profile no-algebra assurance closure; exact "
        "cross-lane bytes, F-to-R parentage, no-admission, collision, and "
        "missing-runtime controls passed")
    return {
        "route": route,
        "primary_resolved": compact["resolved"],
        "c6_resolved": c6_fresh,
        "f_claim": compact["f_claim"],
        "r_claim": compact["r_claim"],
        "f_wrapper": f_wrapper,
        "r_wrapper": r_wrapper,
        "f_assurance": f_assurance,
        "r_assurance": r_assurance,
        "resolved": fresh,
        "assignments": _resolved_assignments_without_registry(fresh),
    }


def run_native_n_context_controls(
        *, assurance, logical_n, subject_record, relation_record,
        equivalence_context, subject_admission_receipt,
        relation_admission_receipt, subject_admission_manifest,
        context_admission_manifest, native_runtime,
        native_runtime_capability, native_runtime_assignments,
        native_registry, route_label):
    """Join native Atlas support, then freshly replay F/R validation."""
    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " native N/context phase 1/3 exact typed support closure",
        flush=True)
    subject_document = NATIVE._subject_document(
        subject_record["canonical_identity"])
    relation_document = NATIVE._relation_document(
        relation_record["canonical_identity"])
    subject_receipt_document = NATIVE._receipt_document(
        subject_admission_receipt["canonical_identity"])
    relation_receipt_document = NATIVE._receipt_document(
        relation_admission_receipt["canonical_identity"])
    based_ring = NATIVE._based_ring_from_subject(
        subject_record["canonical_identity"])
    n_support = NATIVE.n_support_document(
        native_runtime, logical_n, based_ring, subject_document,
        subject_receipt_document, subject_admission_manifest)
    context_support = NATIVE.context_support_document(
        native_runtime, n_support, relation_document, equivalence_context,
        relation_receipt_document, context_admission_manifest)

    def assignment(reference, document):
        return (reference, CI.canonical_bytes(document))

    native_documents = (
        assignment(
            NATIVE.subject_record_reference(subject_document),
            subject_document),
        assignment(
            NATIVE.relation_record_reference(relation_document),
            relation_document),
        assignment(
            NATIVE.equivalence_context_reference(equivalence_context),
            equivalence_context),
        assignment(
            NATIVE.admission_receipt_reference(subject_receipt_document),
            subject_receipt_document),
        assignment(
            NATIVE.admission_receipt_reference(relation_receipt_document),
            relation_receipt_document),
        assignment(
            NATIVE.admission_manifest_reference(
                subject_admission_manifest),
            subject_admission_manifest),
        assignment(
            NATIVE.admission_manifest_reference(context_admission_manifest),
            context_admission_manifest),
        assignment(NATIVE.n_support_reference(n_support), n_support),
        assignment(
            NATIVE.context_support_reference(context_support),
            context_support),
    )
    assignments = _merge_exact_assignments(
        assurance["assignments"], native_runtime_assignments,
        native_documents)
    resolved, canonical_assignments = CLOSURE.build_and_resolve_closure(
        [ASSURANCE.assurance_reference(assurance["r_assurance"]),
         NATIVE.context_support_reference(context_support)],
        assignments, native_registry)
    NATIVE.validate_resolved_n_support(n_support, resolved)
    NATIVE.validate_resolved_context_support(context_support, resolved)
    fresh_support = CLOSURE.resolve_closure(
        CI.canonical_bytes(resolved.manifest), canonical_assignments,
        native_registry)
    NATIVE.validate_resolved_n_support(n_support, fresh_support)
    NATIVE.validate_resolved_context_support(context_support, fresh_support)

    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " native N/context phase 2/3 source-bound F/R claim validation",
        flush=True)

    def forbidden_algebra(*_args, **_kwargs):
        raise AssertionError(
            "native N/context validation reran E3, C4, C5, C6, C7, or a "
            "category solver")

    algebra_controls = (
        (ADMISSION, "_perform_replay"),
        (C6, "_run_math"),
        (F_ARTIFACT, "build_validity_proposition"),
        (R_ARTIFACT, "build_validity_proposition"),
        (F_SUBJECT, "resolve_scalar_subject"),
        (R_SUBJECT, "resolve_scalar_subject"),
        (OLD_CONTEXT, "resolve_subject"),
        (OBJECT, "execute_closed_presentation"),
        (SUBJECT, "_run_kernel"),
        (SUBJECT, "resolve_subject_from_receipt"),
    )
    originals = [
        (owner, name, getattr(owner, name))
        for owner, name in algebra_controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden_algebra)
        rejects(
            lambda: NATIVE.open_claim_validation_session(
                assurance["resolved"], fresh_support,
                runtime_capability=native_runtime),
            "a raw Runtime-v6 document in place of its fixed capability")
        session = NATIVE.open_claim_validation_session(
            assurance["resolved"], fresh_support,
            runtime_capability=native_runtime_capability)
        f_validation, r_validation = session.build_validations(
            assurance["f_assurance"], assurance["r_assurance"],
            n_support, context_support)
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)

    final_assignments = _merge_exact_assignments(
        assignments,
        ((NATIVE.claim_validation_reference(f_validation),
          CI.canonical_bytes(f_validation)),
         (NATIVE.claim_validation_reference(r_validation),
          CI.canonical_bytes(r_validation))))
    final_resolved, final_canonical = CLOSURE.build_and_resolve_closure(
        [NATIVE.claim_validation_reference(r_validation)],
        final_assignments, native_registry)

    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " native N/context phase 3/3 fresh 58-profile no-algebra replay",
        flush=True)
    originals = [
        (owner, name, getattr(owner, name))
        for owner, name in algebra_controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden_algebra)
        NATIVE.validate_resolved_claim_validation(
            f_validation, final_resolved)
        NATIVE.validate_resolved_claim_validation(
            r_validation, final_resolved)
        fresh = CLOSURE.resolve_closure(
            CI.canonical_bytes(final_resolved.manifest), final_canonical,
            native_registry)
        NATIVE.validate_resolved_claim_validation(f_validation, fresh)
        NATIVE.validate_resolved_claim_validation(r_validation, fresh)
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)

    assert fresh.root_ids == (r_validation["claim_validation_id"],)
    assert fresh.artifact_ids == final_resolved.artifact_ids
    assert fresh.scientific_authority is False
    assert fresh.independent_evidence is False
    for document in (f_validation, r_validation):
        body = document["body"]
        assert body["primary_claim_validated"] is True
        assert body["c6_assurance_consumed"] is True
        assert body["native_n_support_consumed"] is True
        assert body["native_equivalence_context_consumed"] is True
        assert body["candidate_admission_prerequisites_validated"] is True
        assert body["claim_validation_recomputed_category_algebra"] is False
        assert body["solution_family_exhaustion_computed"] is False
        assert body["global_quotient_computed"] is False
        for field in NATIVE._FALSE_AUTHORITY_FIELDS:
            assert body[field] is False
        _assert_exact_occurrences(
            fresh.manifest, document,
            NATIVE.claim_validation_occurrences,
            "claim_validation_id")
    _assert_exact_occurrences(
        fresh.manifest, n_support, NATIVE.n_support_occurrences,
        "n_support_id")
    _assert_exact_occurrences(
        fresh.manifest, context_support,
        NATIVE.context_support_occurrences, "context_support_id")

    changed_context = _remint(
        equivalence_context,
        lambda body: body["canonical_label_image_permutations"].pop())
    rejects(
        lambda: NATIVE.validate_equivalence_context(changed_context),
        "a partial native Aut(N) action")
    rejects(
        lambda: NATIVE.n_support_document(
            native_runtime, logical_n, based_ring, subject_document,
            subject_receipt_document, context_admission_manifest),
        "a combined context manifest substituted for subject-only support")
    def relation_only_context_support():
        relation_only_manifest = ADMISSION._manifest_document(
            ADMISSION._canonical_receipt_references(
                [relation_admission_receipt]))
        return NATIVE.context_support_document(
            native_runtime, n_support, relation_document,
            equivalence_context, relation_receipt_document,
            relation_only_manifest)

    rejects(
        relation_only_context_support,
        "a context manifest that omits the exact N-subject receipt")
    for parser, label in (
            (ADMISSION._support_identity, "admission-v1"),
            (ADMISSION_V2._support_identity, "admission-v2"),
            (ADMISSION_V3._record_kind, "admission-v3")):
        for document in (
                n_support, context_support, f_validation, r_validation):
            rejects(
                lambda parser=parser, document=document: parser(document),
                label + " accepted a native compact/validation document")

    collision_reference = NATIVE.claim_validation_reference(r_validation)
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            [collision_reference],
            final_assignments + ((
                collision_reference,
                CI.canonical_bytes(r_validation) + b" "),),
            native_registry),
        "equal native validation address with unequal exact bytes")
    missing_runtime_id = RUNTIME_V6.runtime_reference(
        native_runtime)["artifact_id"]
    incomplete = tuple(
        item for item in final_assignments
        if item[0]["artifact_id"] != missing_runtime_id)
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            [NATIVE.claim_validation_reference(r_validation)],
            incomplete, native_registry),
        "native claim validation without Runtime-v6")

    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " native N subject, complete Aut(N) context, exact subject/relation "
        "admissions, assured F/R claims, fresh descendant assurance joins, "
        "and all no-authority/no-algebra controls passed")
    return {
        "route": assurance["route"],
        "n_support": n_support,
        "context_support": context_support,
        "f_validation": f_validation,
        "r_validation": r_validation,
        "support_resolved": fresh_support,
        "resolved": fresh,
    }


def run_candidate_admission_controls(
        *, native, admission_runtime, admission_runtime_capability,
        admission_runtime_assignments, admission_registry, route_label,
        exercise_public_f_only=False):
    """Admit exact F or F/R presentations without category/release authority."""
    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " candidate admission phase 1/2 exact F/R construction",
        flush=True)

    def forbidden_algebra(*_args, **_kwargs):
        raise AssertionError(
            "candidate admission reran E3, C4, C5, C6, C7, or a category "
            "solver")

    algebra_controls = (
        (ADMISSION, "_perform_replay"),
        (C6, "_run_math"),
        (F_ARTIFACT, "build_validity_proposition"),
        (R_ARTIFACT, "build_validity_proposition"),
        (F_SUBJECT, "resolve_scalar_subject"),
        (R_SUBJECT, "resolve_scalar_subject"),
        (OLD_CONTEXT, "resolve_subject"),
        (OBJECT, "execute_closed_presentation"),
        (SUBJECT, "_run_kernel"),
        (SUBJECT, "resolve_subject_from_receipt"),
    )
    originals = [
        (owner, name, getattr(owner, name))
        for owner, name in algebra_controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden_algebra)
        rejects(
            lambda: CANDIDATE_ADMISSION.open_candidate_admission_session(
                native["resolved"],
                runtime_capability=admission_runtime),
            "a raw Runtime-v7 document in place of its fixed capability")
        session = CANDIDATE_ADMISSION.open_candidate_admission_session(
            native["resolved"],
            runtime_capability=admission_runtime_capability)
        admitted = session.build_admissions(
            native["f_validation"], native["r_validation"])
        if exercise_public_f_only:
            fusion_only = session.build_admissions(native["f_validation"])
            fusion_manifest = fusion_only["manifest"]
            assert fusion_only["fusion_assurance"] == (
                admitted["fusion_assurance"])
            assert fusion_only["fusion_receipt"] == admitted["fusion_receipt"]
        else:
            fusion_manifest = CANDIDATE_ADMISSION._manifest_document(
                admission_runtime, [admitted["fusion_receipt"]])
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)

    def assignment(reference, document):
        return (reference, CI.canonical_bytes(document))

    candidate_documents = (
        assignment(
            CANDIDATE_ADMISSION.assurance_reference(
                admitted["fusion_assurance"]),
            admitted["fusion_assurance"]),
        assignment(
            CANDIDATE_ADMISSION.receipt_reference(
                admitted["fusion_receipt"]),
            admitted["fusion_receipt"]),
        assignment(
            CANDIDATE_ADMISSION.assurance_reference(
                admitted["braided_assurance"]),
            admitted["braided_assurance"]),
        assignment(
            CANDIDATE_ADMISSION.receipt_reference(
                admitted["braided_receipt"]),
            admitted["braided_receipt"]),
        assignment(
            CANDIDATE_ADMISSION.manifest_reference(fusion_manifest),
            fusion_manifest),
        assignment(
            CANDIDATE_ADMISSION.manifest_reference(admitted["manifest"]),
            admitted["manifest"]),
    )
    assignments = _merge_exact_assignments(
        _resolved_assignments_without_registry(native["resolved"]),
        admission_runtime_assignments, candidate_documents)
    roots = [
        CANDIDATE_ADMISSION.manifest_reference(fusion_manifest),
        CANDIDATE_ADMISSION.manifest_reference(admitted["manifest"]),
    ]
    resolved, canonical_assignments = CLOSURE.build_and_resolve_closure(
        roots, assignments, admission_registry)

    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " candidate admission phase 2/2 fresh 62-profile replay",
        flush=True)
    originals = [
        (owner, name, getattr(owner, name))
        for owner, name in algebra_controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden_algebra)
        # Exercise F-only against the builder capability, then reserve the
        # deeper F/R admission for the independently fresh resolver below.
        CANDIDATE_ADMISSION.validate_resolved_manifest(
            fusion_manifest, resolved)
        fresh = CLOSURE.resolve_closure(
            CI.canonical_bytes(resolved.manifest), canonical_assignments,
            admission_registry)
        CANDIDATE_ADMISSION.validate_resolved_manifest(
            admitted["manifest"], fresh)
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)

    assert fresh.root_ids == tuple(sorted(
        reference["artifact_id"] for reference in roots))
    assert fresh.artifact_ids == resolved.artifact_ids
    assert fresh.scientific_authority is False
    assert fresh.independent_evidence is False
    for assurance in (
            admitted["fusion_assurance"], admitted["braided_assurance"]):
        body = assurance["body"]
        assert body["target_validation_freshly_resolved"] is True
        assert body["candidate_admission_prerequisites_complete"] is True
        assert body["admission_decision_emitted"] is False
        assert body["category_algebra_recomputed"] is False
        assert body["solution_family_exhaustion_computed"] is False
        assert body["global_quotient_computed"] is False
        for field in CANDIDATE_ADMISSION._FALSE_AUTHORITY_FIELDS:
            assert body[field] is False
        _assert_exact_occurrences(
            fresh.manifest, assurance,
            CANDIDATE_ADMISSION.assurance_occurrences, "assurance_id")
    for receipt in (
            admitted["fusion_receipt"], admitted["braided_receipt"]):
        body = receipt["body"]
        assert body["decision"] == "CANDIDATE_VALIDATED_NOT_RELEASED"
        assert body["candidate_admission_established"] is True
        assert body["released_admission_established"] is False
        assert body["presentation_level_only"] is True
        assert body["category_canon_membership_established"] is False
        for field in CANDIDATE_ADMISSION._FALSE_AUTHORITY_FIELDS:
            assert body[field] is False
        _assert_exact_occurrences(
            fresh.manifest, receipt,
            CANDIDATE_ADMISSION.receipt_occurrences, "receipt_id")
    for manifest in (fusion_manifest, admitted["manifest"]):
        body = manifest["body"]
        assert body["candidate_admission_complete"] is True
        assert body["released_admission_established"] is False
        assert body["current_view_established"] is False
        assert body["category_canon_membership_established"] is False
        for field in CANDIDATE_ADMISSION._FALSE_AUTHORITY_FIELDS:
            assert body[field] is False
        _assert_exact_occurrences(
            fresh.manifest, manifest,
            CANDIDATE_ADMISSION.manifest_occurrences, "manifest_id")

    rejects(
        lambda: CANDIDATE_ADMISSION._assurance_document(
            admission_runtime, native["r_validation"]),
        "an R candidate admission without its exact F parent")
    repeated = copy.deepcopy(admitted["manifest"])
    repeated["body"]["admissions"].append(copy.deepcopy(
        repeated["body"]["admissions"][-1]))
    repeated["manifest_id"] = CANDIDATE_ADMISSION._content_id(
        CANDIDATE_ADMISSION._MANIFEST_PREFIX,
        CANDIDATE_ADMISSION._MANIFEST_TAG, repeated["body"])
    rejects(
        lambda: CANDIDATE_ADMISSION.validate_manifest(repeated),
        "a candidate manifest with a repeated receipt row")
    for parser, label in (
            (ADMISSION._support_identity, "admission-v1"),
            (ADMISSION_V2._support_identity, "admission-v2"),
            (ADMISSION_V3._record_kind, "admission-v3")):
        for document in (
                admitted["fusion_assurance"], admitted["fusion_receipt"],
                admitted["braided_assurance"], admitted["braided_receipt"],
                fusion_manifest, admitted["manifest"]):
            rejects(
                lambda parser=parser, document=document: parser(document),
                label + " accepted a candidate-admission document")

    collision_reference = CANDIDATE_ADMISSION.receipt_reference(
        admitted["braided_receipt"])
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            roots,
            assignments + ((
                collision_reference,
                CI.canonical_bytes(admitted["braided_receipt"]) + b" "),),
            admission_registry),
        "equal candidate-admission address with unequal exact bytes")
    missing_runtime_id = RUNTIME_V7.runtime_reference(
        admission_runtime)["artifact_id"]
    incomplete = tuple(
        item for item in assignments
        if item[0]["artifact_id"] != missing_runtime_id)
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            roots, incomplete, admission_registry),
        "candidate admission without Runtime-v7")
    missing_target_id = NATIVE.claim_validation_reference(
        native["r_validation"])["artifact_id"]
    missing_target = tuple(
        item for item in assignments
        if item[0]["artifact_id"] != missing_target_id)
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            roots, missing_target, admission_registry),
        "candidate admission without its exact R target")
    older_registries = (
        (30, _compile_profile_registry(
            COMPACT.CR1.compile_scalar_a1_profile_registry_candidate)),
        (37, _compile_profile_registry(
            COMPACT.compile_successor_profile_registry_candidate)),
        (47, _compile_profile_registry(
            C6_COMPACT.compile_successor_c6_profile_registry_candidate)),
        (49, _compile_profile_registry(
            ASSURANCE.
            compile_successor_c6_assurance_profile_registry_candidate)),
        (58, _compile_profile_registry(
            NATIVE.compile_native_n_context_profile_registry_candidate)),
    )
    for profile_count, older_registry in older_registries:
        assert len(older_registry.document["body"]["profiles"]) == profile_count
        rejects(
            lambda older_registry=older_registry:
                CLOSURE.build_and_resolve_closure(
                    roots, assignments, older_registry),
            "candidate admission presented to the older %d-profile registry" %
            profile_count)

    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " exact F-only and F/R candidate admissions passed fresh replay; "
        "category identity, current view, release, writer, and product "
        "authority remain absent")
    return {
        "route": native["route"],
        **admitted,
        "fusion_manifest": fusion_manifest,
        "resolved": fresh,
        "assignments": _resolved_assignments_without_registry(fresh),
    }


def run_category_membership_controls(
        *, candidate_admission, membership_runtime,
        membership_runtime_capability, membership_runtime_assignments,
        membership_registry, admission_registry, route_label,
        exercise_public_f_only=False):
    """Join admitted presentations to exact SP2 identities without solving."""
    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " category membership phase 1/2 exact SP2 construction",
        flush=True)

    def forbidden_algebra(*_args, **_kwargs):
        raise AssertionError(
            "category membership reran E3, C4, C5, C6, C7, or a category "
            "solver")

    algebra_controls = (
        (ADMISSION, "_perform_replay"),
        (C6, "_run_math"),
        (F_ARTIFACT, "build_validity_proposition"),
        (R_ARTIFACT, "build_validity_proposition"),
        (F_SUBJECT, "resolve_scalar_subject"),
        (R_SUBJECT, "resolve_scalar_subject"),
        (OLD_CONTEXT, "resolve_subject"),
        (OBJECT, "execute_closed_presentation"),
        (SUBJECT, "_run_kernel"),
        (SUBJECT, "resolve_subject_from_receipt"),
    )
    originals = [
        (owner, name, getattr(owner, name))
        for owner, name in algebra_controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden_algebra)
        rejects(
            lambda: CATEGORY_MEMBERSHIP.open_category_membership_session(
                candidate_admission["resolved"],
                runtime_capability=membership_runtime),
            "a raw Runtime-v8 document in place of its fixed capability")
        session = CATEGORY_MEMBERSHIP.open_category_membership_session(
            candidate_admission["resolved"],
            runtime_capability=membership_runtime_capability)
        memberships = session.build_memberships(
            candidate_admission["fusion_receipt"],
            candidate_admission["braided_receipt"])
        if exercise_public_f_only:
            fusion_only = session.build_memberships(
                candidate_admission["fusion_receipt"])
            fusion_manifest = fusion_only["manifest"]
            assert fusion_only["fusion_assurance"] == (
                memberships["fusion_assurance"])
            assert fusion_only["fusion_receipt"] == (
                memberships["fusion_receipt"])
        else:
            fusion_manifest = CATEGORY_MEMBERSHIP._manifest_document(
                membership_runtime, [memberships["fusion_receipt"]])
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)

    def assignment(reference, document):
        return (reference, CI.canonical_bytes(document))

    membership_documents = (
        assignment(
            CATEGORY_MEMBERSHIP.assurance_reference(
                memberships["fusion_assurance"]),
            memberships["fusion_assurance"]),
        assignment(
            CATEGORY_MEMBERSHIP.receipt_reference(
                memberships["fusion_receipt"]),
            memberships["fusion_receipt"]),
        assignment(
            CATEGORY_MEMBERSHIP.assurance_reference(
                memberships["braided_assurance"]),
            memberships["braided_assurance"]),
        assignment(
            CATEGORY_MEMBERSHIP.receipt_reference(
                memberships["braided_receipt"]),
            memberships["braided_receipt"]),
        assignment(
            CATEGORY_MEMBERSHIP.manifest_reference(fusion_manifest),
            fusion_manifest),
        assignment(
            CATEGORY_MEMBERSHIP.manifest_reference(
                memberships["manifest"]),
            memberships["manifest"]),
    )
    admission_roots = (
        CANDIDATE_ADMISSION.receipt_reference(
            candidate_admission["fusion_receipt"]),
        CANDIDATE_ADMISSION.receipt_reference(
            candidate_admission["braided_receipt"]),
    )
    admission_assignments = _resolved_dependency_assignments(
        candidate_admission["resolved"], admission_roots)
    assignments = _merge_exact_assignments(
        admission_assignments,
        membership_runtime_assignments, membership_documents)
    roots = [
        CATEGORY_MEMBERSHIP.manifest_reference(fusion_manifest),
        CATEGORY_MEMBERSHIP.manifest_reference(memberships["manifest"]),
    ]
    resolved, canonical_assignments = CLOSURE.build_and_resolve_closure(
        roots, assignments, membership_registry)

    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " category membership phase 2/2 fresh 66-profile replay",
        flush=True)
    originals = [
        (owner, name, getattr(owner, name))
        for owner, name in algebra_controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden_algebra)
        CATEGORY_MEMBERSHIP.validate_resolved_manifest(
            fusion_manifest, resolved)
        fresh = CLOSURE.resolve_closure(
            CI.canonical_bytes(resolved.manifest), canonical_assignments,
            membership_registry)
        CATEGORY_MEMBERSHIP.validate_resolved_manifest(
            memberships["manifest"], fresh)
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)

    assert fresh.root_ids == tuple(sorted(
        reference["artifact_id"] for reference in roots))
    assert fresh.artifact_ids == resolved.artifact_ids
    assert fresh.scientific_authority is False
    assert fresh.independent_evidence is False

    f_identity = memberships["fusion_receipt"]["body"][
        "category_identity"]
    r_identity = memberships["braided_receipt"]["body"][
        "category_identity"]
    CATEGORY_MEMBERSHIP.K2.validate_spine_identity(
        f_identity, expected_level="F")
    CATEGORY_MEMBERSHIP.K2.validate_spine_identity(
        r_identity, expected_level="R")
    projected_f = CATEGORY_MEMBERSHIP.K2.expected_f_parent_identity(
        r_identity)
    assert projected_f == f_identity
    assert CI.compare_identity_for_write(projected_f, f_identity)

    for assurance, level in (
            (memberships["fusion_assurance"], "F"),
            (memberships["braided_assurance"], "R")):
        body = assurance["body"]
        assert body["equivalence_ruleset"] == (
            CATEGORY_MEMBERSHIP._EQUIVALENCE_RULESETS[level])
        assert body["candidate_admission_freshly_resolved"] is True
        assert body["semantic_identity_freshly_reconstructed"] is True
        assert body["complete_identity_envelope_compared"] is True
        assert body["category_algebra_recomputed"] is False
        assert body["independent_c7_assurance_established"] is False
        assert body["solution_family_exhaustion_computed"] is False
        assert body["global_quotient_computed"] is False
        for field in CATEGORY_MEMBERSHIP._FALSE_AUTHORITY_FIELDS:
            assert body[field] is False
        _assert_exact_occurrences(
            fresh.manifest, assurance,
            CATEGORY_MEMBERSHIP.assurance_occurrences, "assurance_id")

    for receipt, level in (
            (memberships["fusion_receipt"], "F"),
            (memberships["braided_receipt"], "R")):
        body = receipt["body"]
        assert body["equivalence_ruleset"] == (
            CATEGORY_MEMBERSHIP._EQUIVALENCE_RULESETS[level])
        assert body["candidate_category_identity_membership_established"] is (
            True)
        assert body["independent_c7_assurance_established"] is False
        assert body[
            "released_category_identity_membership_established"] is False
        assert body["current_canon_membership_established"] is False
        assert body["category_uniqueness_established"] is False
        for field in CATEGORY_MEMBERSHIP._FALSE_AUTHORITY_FIELDS:
            assert body[field] is False
        _assert_exact_occurrences(
            fresh.manifest, receipt,
            CATEGORY_MEMBERSHIP.receipt_occurrences, "receipt_id")

    for manifest in (fusion_manifest, memberships["manifest"]):
        body = manifest["body"]
        assert body[
            "candidate_category_identity_membership_complete"] is True
        assert body["independent_c7_assurance_established"] is False
        assert body["solution_family_exhaustion_computed"] is False
        assert body["global_quotient_computed"] is False
        assert body["released_category_canon_established"] is False
        assert body["current_view_established"] is False
        assert body["category_uniqueness_established"] is False
        for field in CATEGORY_MEMBERSHIP._FALSE_AUTHORITY_FIELDS:
            assert body[field] is False
        _assert_exact_occurrences(
            fresh.manifest, manifest,
            CATEGORY_MEMBERSHIP.manifest_occurrences, "manifest_id")

    r_target, r_semantic, r_sp2 = CATEGORY_MEMBERSHIP._membership_inputs(
        candidate_admission["braided_receipt"],
        candidate_admission["resolved"])
    rejects(
        lambda: CATEGORY_MEMBERSHIP._assurance_document(
            membership_runtime, candidate_admission["braided_receipt"],
            r_target, r_semantic, r_sp2),
        "an R category membership without its exact F parent")

    repeated = copy.deepcopy(memberships["manifest"])
    repeated["body"]["memberships"].append(copy.deepcopy(
        repeated["body"]["memberships"][-1]))
    repeated["manifest_id"] = CATEGORY_MEMBERSHIP._content_id(
        CATEGORY_MEMBERSHIP._MANIFEST_PREFIX,
        CATEGORY_MEMBERSHIP._MANIFEST_TAG, repeated["body"])
    rejects(
        lambda: CATEGORY_MEMBERSHIP.validate_manifest(repeated),
        "a category membership manifest with a repeated receipt row")

    wrong_r_payload = copy.deepcopy(r_identity["payload"])
    wrong_r_payload["canonical_f_orbit_signature"] = CI.canonical_json([
        "negative-control-distinct-f-orbit",
        wrong_r_payload["canonical_f_orbit_signature"],
    ])
    wrong_r_identity = CI.mint_identity(
        CATEGORY_MEMBERSHIP.K2.SPINE_DOMAINS["R"], "SP", wrong_r_payload)
    CATEGORY_MEMBERSHIP.K2.validate_spine_identity(
        wrong_r_identity, expected_level="R")
    assert CATEGORY_MEMBERSHIP.K2.expected_f_parent_identity(
        wrong_r_identity) != f_identity
    wrong_projection = copy.deepcopy(memberships["manifest"])
    wrong_projection["body"]["memberships"][1][
        "category_identity"] = wrong_r_identity
    wrong_projection["body"]["membership_accounting_sha256"] = (
        CATEGORY_MEMBERSHIP._sha256(CI.canonical_bytes(
            wrong_projection["body"]["memberships"])))
    wrong_projection["manifest_id"] = CATEGORY_MEMBERSHIP._content_id(
        CATEGORY_MEMBERSHIP._MANIFEST_PREFIX,
        CATEGORY_MEMBERSHIP._MANIFEST_TAG, wrong_projection["body"])
    rejects(
        lambda: CATEGORY_MEMBERSHIP.validate_manifest(wrong_projection),
        "an R identity whose exact projected F envelope differs")

    wrong_ruleset = copy.deepcopy(memberships["fusion_assurance"])
    wrong_ruleset["body"]["equivalence_ruleset"] = (
        CATEGORY_MEMBERSHIP._EQUIVALENCE_RULESETS["R"])
    wrong_ruleset["assurance_id"] = CATEGORY_MEMBERSHIP._content_id(
        CATEGORY_MEMBERSHIP._ASSURANCE_PREFIX,
        CATEGORY_MEMBERSHIP._ASSURANCE_TAG, wrong_ruleset["body"])
    rejects(
        lambda: CATEGORY_MEMBERSHIP.validate_assurance(wrong_ruleset),
        "an F category identity under the joint F/R equivalence ruleset")

    predecessor_parsers = (
        (CANDIDATE_ADMISSION.loads_assurance,
         memberships["fusion_assurance"], "assurance"),
        (CANDIDATE_ADMISSION.loads_assurance,
         memberships["braided_assurance"], "assurance"),
        (CANDIDATE_ADMISSION.loads_receipt,
         memberships["fusion_receipt"], "receipt"),
        (CANDIDATE_ADMISSION.loads_receipt,
         memberships["braided_receipt"], "receipt"),
        (CANDIDATE_ADMISSION.loads_manifest,
         fusion_manifest, "manifest"),
        (CANDIDATE_ADMISSION.loads_manifest,
         memberships["manifest"], "manifest"),
    )
    for parser, document, label in predecessor_parsers:
        rejects(
            lambda parser=parser, document=document: parser(
                CI.canonical_bytes(document)),
            "candidate-admission " + label +
            " parser accepted category-membership bytes")

    collision_reference = CATEGORY_MEMBERSHIP.receipt_reference(
        memberships["braided_receipt"])
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            roots,
            assignments + ((
                collision_reference,
                CI.canonical_bytes(memberships["braided_receipt"]) + b" "),),
            membership_registry),
        "equal category-membership address with unequal exact bytes")

    missing_runtime_id = RUNTIME_V8.runtime_reference(
        membership_runtime)["artifact_id"]
    missing_runtime = tuple(
        item for item in assignments
        if item[0]["artifact_id"] != missing_runtime_id)
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            roots, missing_runtime, membership_registry),
        "category membership without Runtime-v8")

    missing_admission_id = CANDIDATE_ADMISSION.receipt_reference(
        candidate_admission["braided_receipt"])["artifact_id"]
    missing_admission = tuple(
        item for item in assignments
        if item[0]["artifact_id"] != missing_admission_id)
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            roots, missing_admission, membership_registry),
        "category membership without its exact R admission receipt")

    predecessor_registries = (
        (30, _compile_profile_registry(
            COMPACT.CR1.compile_scalar_a1_profile_registry_candidate)),
        (37, _compile_profile_registry(
            COMPACT.compile_successor_profile_registry_candidate)),
        (47, _compile_profile_registry(
            C6_COMPACT.compile_successor_c6_profile_registry_candidate)),
        (49, _compile_profile_registry(
            ASSURANCE.
            compile_successor_c6_assurance_profile_registry_candidate)),
        (58, _compile_profile_registry(
            NATIVE.compile_native_n_context_profile_registry_candidate)),
        (62, admission_registry),
    )
    for profile_count, predecessor in predecessor_registries:
        assert len(predecessor.document["body"]["profiles"]) == profile_count
        rejects(
            lambda predecessor=predecessor:
                CLOSURE.build_and_resolve_closure(
                    roots, assignments, predecessor),
            "category membership presented to the older %d-profile registry" %
            profile_count)

    changed = copy.deepcopy(memberships["fusion_receipt"])
    changed["body"]["scientific_authority"] = True
    changed["receipt_id"] = CATEGORY_MEMBERSHIP._content_id(
        CATEGORY_MEMBERSHIP._RECEIPT_PREFIX,
        CATEGORY_MEMBERSHIP._RECEIPT_TAG, changed["body"])
    rejects(
        lambda: CATEGORY_MEMBERSHIP.validate_receipt(changed),
        "a candidate category membership claiming scientific authority")

    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " exact F-only and F/R SP2 memberships passed fresh replay; "
        "independent C7, global quotient, current canon, uniqueness, "
        "release, writer, and product authority remain absent")
    return {
        "route": candidate_admission["route"],
        **memberships,
        "fusion_manifest": fusion_manifest,
        "resolved": fresh,
        "assignments": _resolved_assignments_without_registry(fresh),
    }


def run_independent_c7_controls(
        *, category_membership, independent_runtime,
        independent_runtime_capability, independent_runtime_assignments,
        independent_registry, membership_registry, route_label):
    """Replay the complete SP2 envelope without primary C7 orbit code."""
    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " independent C7 phase 1/2 complete F/R construction",
        flush=True)

    session = INDEPENDENT_C7.open_independent_c7_session(
        category_membership["resolved"],
        runtime_capability=independent_runtime_capability)
    rejects(
        lambda: INDEPENDENT_C7.open_independent_c7_session(
            category_membership["resolved"],
            runtime_capability=independent_runtime),
        "a raw Runtime-v9 document in place of its fixed capability")

    original_evaluator = INDEPENDENT_C7_MATH._run_evaluator

    def forbidden_expensive(*_args, **_kwargs):
        raise AssertionError(
            "independent C7 ran its evaluator before a cheap join rejection")

    INDEPENDENT_C7_MATH._run_evaluator = forbidden_expensive
    try:
        rejects(
            lambda: session.build_replays(
                category_membership["fusion_receipt"],
                category_membership["manifest"]),
            "an F-only input paired with the F/R membership manifest")
    finally:
        INDEPENDENT_C7_MATH._run_evaluator = original_evaluator

    def primary_c7_forbidden(*_args, **_kwargs):
        raise AssertionError(
            "independent C7 invoked a primary C7 entrypoint")

    primary_controls = (
        (SUBJECT, "_run_kernel"),
        (F_SUBJECT, "_run_kernel"),
        (R_SUBJECT, "_run_kernel"),
        (OLD_CONTEXT, "_run_kernel"),
    )
    originals = [
        (owner, name, getattr(owner, name))
        for owner, name in primary_controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, primary_c7_forbidden)
        replays = session.build_replays(
            category_membership["fusion_receipt"],
            category_membership["manifest"],
            category_membership["braided_receipt"])
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)

    fusion_only_manifest = INDEPENDENT_C7._manifest_document(
        independent_runtime, replays["implementation"],
        category_membership["fusion_manifest"],
        [replays["fusion_replay"]])

    def assignment(reference, document):
        return reference, CI.canonical_bytes(document)

    membership_roots = (
        CATEGORY_MEMBERSHIP.manifest_reference(
            category_membership["fusion_manifest"]),
        CATEGORY_MEMBERSHIP.manifest_reference(
            category_membership["manifest"]),
    )
    membership_assignments = _resolved_dependency_assignments(
        category_membership["resolved"], membership_roots)
    replay_documents = (
        assignment(
            INDEPENDENT_C7.replay_reference(replays["fusion_replay"]),
            replays["fusion_replay"]),
        assignment(
            INDEPENDENT_C7.replay_reference(replays["braided_replay"]),
            replays["braided_replay"]),
        assignment(
            INDEPENDENT_C7.manifest_reference(fusion_only_manifest),
            fusion_only_manifest),
        assignment(
            INDEPENDENT_C7.manifest_reference(replays["manifest"]),
            replays["manifest"]),
    )
    assignments = _merge_exact_assignments(
        membership_assignments,
        independent_runtime_assignments,
        INDEPENDENT_C7.implementation_assignments(
            replays["implementation"]),
        replay_documents)
    roots = [
        INDEPENDENT_C7.manifest_reference(fusion_only_manifest),
        INDEPENDENT_C7.manifest_reference(replays["manifest"]),
    ]
    resolved, canonical_assignments = CLOSURE.build_and_resolve_closure(
        roots, assignments, independent_registry)

    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " independent C7 phase 2/2 fresh 70-profile replay",
        flush=True)
    originals = [
        (owner, name, getattr(owner, name))
        for owner, name in primary_controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, primary_c7_forbidden)
        fresh = CLOSURE.resolve_closure(
            CI.canonical_bytes(resolved.manifest), canonical_assignments,
            independent_registry)
        INDEPENDENT_C7.validate_resolved_manifest(
            replays["manifest"], fresh)
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)

    assert fresh.root_ids == tuple(sorted(
        reference["artifact_id"] for reference in roots))
    assert fresh.artifact_ids == resolved.artifact_ids
    assert fresh.scientific_authority is False
    assert fresh.independent_evidence is False
    assert replays["fusion_replay"]["body"][
        "fusion_independent_replay"] is None
    assert replays["braided_replay"]["body"][
        "fusion_independent_replay"] == INDEPENDENT_C7.replay_reference(
            replays["fusion_replay"])

    for replay, level in (
            (replays["fusion_replay"], "F"),
            (replays["braided_replay"], "R")):
        body = replay["body"]
        assert body["level"] == level
        assert body["complete_membership_join_replayed"] is True
        assert body["complete_c6_input_consumed"] is True
        assert body["complete_minimizer_fibre_consumed"] is True
        assert body["complete_sp2_envelope_compared"] is True
        assert body["independent_c7_assurance_established"] is True
        assert body["category_algebra_recomputed"] is False
        assert body["solution_family_exhaustion_computed"] is False
        assert body["global_quotient_computed"] is False
        assert body["c8_computed"] is False
        INDEPENDENT_C7_MATH.EXECUTION_RUNTIME.validate_recorded(
            body["independent_math"]["body"][
                "exact_runtime_attestation"])
        for field in INDEPENDENT_C7._FALSE_AUTHORITY_FIELDS:
            assert body[field] is False
        _assert_exact_occurrences(
            fresh.manifest, replay,
            INDEPENDENT_C7.replay_occurrences, "replay_id")

    for manifest in (fusion_only_manifest, replays["manifest"]):
        body = manifest["body"]
        assert body["complete_membership_chain_consumed"] is True
        assert body["independent_c7_assurance_established"] is True
        assert body["released_category_canon_established"] is False
        assert body["current_view_established"] is False
        assert body["category_uniqueness_established"] is False
        assert body["solution_family_exhaustion_computed"] is False
        assert body["global_quotient_computed"] is False
        for field in INDEPENDENT_C7._FALSE_AUTHORITY_FIELDS:
            assert body[field] is False
        _assert_exact_occurrences(
            fresh.manifest, manifest,
            INDEPENDENT_C7.manifest_occurrences, "manifest_id")

    collision_reference = INDEPENDENT_C7.replay_reference(
        replays["braided_replay"])
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            roots,
            assignments + ((
                collision_reference,
                CI.canonical_bytes(replays["braided_replay"]) + b" "),),
            independent_registry),
        "equal independent-C7 address with unequal exact bytes")

    missing_implementation_id = INDEPENDENT_C7.implementation_reference(
        replays["implementation"])["artifact_id"]
    missing_implementation = tuple(
        item for item in assignments
        if item[0]["artifact_id"] != missing_implementation_id)
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            roots, missing_implementation, independent_registry),
        "independent C7 without its mathematical implementation")

    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            roots, assignments, membership_registry),
        "independent C7 presented to the older 66-profile registry")

    changed = copy.deepcopy(replays["fusion_replay"])
    changed["body"]["released_authority"] = True
    changed["replay_id"] = INDEPENDENT_C7._content_id(
        INDEPENDENT_C7._REPLAY_PREFIX,
        INDEPENDENT_C7._REPLAY_TAG, changed["body"])
    rejects(
        lambda: INDEPENDENT_C7.validate_replay(changed),
        "an independent-C7 replay claiming released authority")

    changed = copy.deepcopy(replays["fusion_replay"])
    changed["body"]["independent_math"]["body"][
        "exact_runtime_attestation"]["attestation_id"] = (
            "exact-runtime-attestation-v3-sha256:" + "0" * 64)
    changed["replay_id"] = INDEPENDENT_C7._content_id(
        INDEPENDENT_C7._REPLAY_PREFIX,
        INDEPENDENT_C7._REPLAY_TAG, changed["body"])
    rejects(
        lambda: INDEPENDENT_C7.validate_replay(changed),
        "an independent-C7 replay with a forged runtime attestation")

    print(
        "atlas_fr_receipt_backed_subject_test: " + route_label +
        " exact independent F/F-R SP2 replay passed with primary C7 "
        "entrypoints poisoned; C8, family exhaustion, global quotient, "
        "uniqueness, current view, release, writer, and product authority "
        "remain absent")
    return {
        **replays,
        "fusion_manifest": fusion_only_manifest,
        "resolved": fresh,
        "assignments": _resolved_assignments_without_registry(fresh),
    }


def _component(runtime_document, role, scope):
    rows = [
        row["component"]
        for row in runtime_document["required_component_scopes"]
        if row["role"] == role and row["scope"] == scope]
    if len(rows) != 1:
        raise AssertionError("focused runtime component is not unique")
    return rows[0]


def _mint_context_receipts_in_one_transaction(
        subject_record, relation_record, execution, route_label):
    """Replay the shared E3 once; retain both exact support propositions.

    This is the production-style transaction reuse already permitted by the
    admission contract.  It is not independent evidence: the focused C7 test
    needs one valid admitted context, while the standalone admission test keeps
    its separate public-entrypoint replay controls unchanged.
    """
    transaction = ADMISSION._ReplayTransaction()

    def mint(record):
        identity = ADMISSION._support_identity(record)
        replay = ADMISSION._perform_replay(
            identity, execution, transaction)
        assurance = ADMISSION._assurance_from_replay(identity, replay)
        receipt = ADMISSION._receipt_from_assurance(
            identity, assurance["canonical_identity"])
        return assurance, receipt

    _subject_assurance, subject_receipt = mint(subject_record)
    _relation_assurance, relation_receipt = mint(relation_record)
    if len(transaction.e3) != 1:
        raise AssertionError(
            "focused " + route_label +
            " context did not reuse exactly one fully bound E3")
    subject_references = ADMISSION._canonical_receipt_references(
        [subject_receipt])
    subject_manifest = ADMISSION._manifest_document(subject_references)
    references = ADMISSION._canonical_receipt_references(
        [relation_receipt, subject_receipt])
    manifest = ADMISSION._manifest_document(references)
    return subject_receipt, relation_receipt, subject_manifest, manifest


def _run_closed_route(
        closed_route, route_label, *, runtime_identity, locator, parser,
        replayer, e3_binding, old_resolver, old_f_component, old_r_component,
        cadical, reference, julia, julia_project, assurance_runtime,
        assurance_runtime_capability, assurance_runtime_assignments,
        assurance_registry, native_runtime, native_runtime_capability,
        native_runtime_assignments, native_registry, admission_runtime,
        admission_runtime_capability, admission_runtime_assignments,
        admission_registry, membership_runtime,
        membership_runtime_capability, membership_runtime_assignments,
        membership_registry, independent_runtime,
        independent_runtime_capability, independent_runtime_assignments,
        independent_registry):
    """Exercise one distinct receipt graph through the complete candidate."""
    adapter_resolved = closed_route.fresh_resolve()
    adapter_session = ADAPTER.open_adapter_session()
    f_adapter, r_adapter = adapter_session.build_adapter_records(
        adapter_resolved)
    adapter_session.validate_adapter_records(
        (f_adapter, r_adapter), adapter_resolved)
    f_adapter_body = f_adapter["canonical_identity"]["payload"]
    r_adapter_body = r_adapter["canonical_identity"]["payload"]
    logical_n = _identity(f_adapter_body["logical_coordinates"][
        "n_logical_presentation"])
    logical_f = _identity(f_adapter_body["logical_coordinates"][
        "f_logical_presentation"])
    logical_r = _identity(r_adapter_body["logical_coordinates"][
        "r_logical_presentation"])
    assert _same(
        _identity(r_adapter_body["logical_coordinates"][
            "n_logical_presentation"]), logical_n)
    assert _same(
        _identity(r_adapter_body["logical_coordinates"][
            "f_logical_presentation"]), logical_f)

    old_n_validity = FIX.N.build_validity_proposition(logical_n)
    f_proposition = FIX.F.build_validity_proposition(
        logical_f, old_n_validity)
    r_proposition = FIX.R.build_validity_proposition(
        logical_r, f_proposition)
    certificate_labels, certificate_unit, certificate_rows = (
        _certificate_coordinates(logical_n))

    with tempfile.TemporaryDirectory() as directory:
        certificate, _generation = FIX.LRAT.build_certificate_bundle(
            certificate_labels, certificate_unit, certificate_rows, directory,
            cadical_bin=cadical)
        certificate_path = os.path.join(directory, "certificate.json")
        with open(certificate_path, "xb") as handle:
            handle.write(CI.canonical_bytes(certificate))
        package_manifest = FIX.PACKAGE.build_manifest(directory)
        location = locator(package_manifest, directory)
        parsed = parser(location, package_manifest, directory)
        e3 = replayer(
            parsed, package_manifest, directory,
            evidence_replayer_component_binding=e3_binding,
            julia_bin=julia, julia_project=julia_project,
            reference_checker=reference)
        n_validity = FIX.BASED_RING.build_n_validity_proposition(logical_n)
        canonical = FIX.BASED_RING.build_canonical_proposition(
            logical_n, parsed, e3, package_manifest,
            evidence_replayer_component_binding=e3_binding)
        n_resolution = FIX.BASED_RING.resolve_based_ring_subject(
            n_validity, canonical, parsed=parsed, e3_result=e3,
            manifest=package_manifest,
            evidence_replayer_component_binding=e3_binding)
        context = FIX.BASED_RING.build_equivalence_context(
            canonical, parsed, e3, package_manifest,
            evidence_replayer_component_binding=e3_binding)
        subject_record = SUPPORT.build_subject_resolution_record(
            runtime_identity, logical_n, n_validity, canonical, n_resolution,
            parsed=parsed, e3_result=e3, manifest=package_manifest)
        relation_record = SUPPORT.build_artifact_relation_record(
            runtime_identity, subject_record, context,
            logical_identity=logical_n, n_validity=n_validity,
            canonical_proposition=canonical,
            subject_resolution=n_resolution, parsed=parsed,
            e3_result=e3, manifest=package_manifest)
        package_identity = package_manifest["package_identity"]
        execution = ADMISSION.AdmissionExecutionContext(
            {package_identity["id"]: directory}, julia, julia_project,
            reference)
        (subject_receipt, relation_receipt, subject_admission_manifest,
         admission_manifest) = (
            _mint_context_receipts_in_one_transaction(
                subject_record, relation_record, execution, route_label))

        common = {
            "context_relation_record": relation_record,
            "subject_record": subject_record,
            "equivalence_context": context,
            "context_relation_admission_receipt": relation_receipt,
            "context_admission_manifest": admission_manifest,
            "logical_identity": logical_n,
            "julia_bin": julia,
            "julia_project": julia_project,
        }
        old_f_result = old_resolver(
            f_proposition, scope=OLD_CONTEXT.F_SCOPE,
            component_binding=old_f_component, **common)
        old_r_result = old_resolver(
            r_proposition, scope=OLD_CONTEXT.R_SCOPE,
            component_binding=old_r_component,
            fusion_context_result=old_f_result,
            fusion_component_binding=old_f_component, **common)

        f_result, r_result = run_receipt_backed_controls(
            old_f_result=old_f_result, old_r_result=old_r_result,
            logical_n=logical_n, logical_f=logical_f, logical_r=logical_r,
            f_adapter=f_adapter, r_adapter=r_adapter,
            adapter_session=adapter_session,
            adapter_resolved=adapter_resolved,
            context_relation_record=relation_record,
            subject_record=subject_record,
            equivalence_context=context,
            context_relation_admission_receipt=relation_receipt,
            context_admission_manifest=admission_manifest,
            old_f_component_binding=old_f_component,
            julia_bin=julia, julia_project=julia_project,
            route_label=route_label)
        compact = run_compact_closure_controls(
            f_result=f_result, r_result=r_result,
            f_adapter=f_adapter, r_adapter=r_adapter,
            adapter_resolved=adapter_resolved,
            context_relation_record=relation_record,
            subject_record=subject_record,
            equivalence_context=context,
            context_relation_admission_receipt=relation_receipt,
            context_admission_manifest=admission_manifest,
            route_label=route_label)
        assurance = run_c6_assurance_controls(
            compact=compact, f_adapter=f_adapter, r_adapter=r_adapter,
            adapter_resolved=adapter_resolved,
            assurance_runtime=assurance_runtime,
            assurance_runtime_capability=assurance_runtime_capability,
            assurance_runtime_assignments=assurance_runtime_assignments,
            assurance_registry=assurance_registry,
            route_label=route_label)
        native = run_native_n_context_controls(
            assurance=assurance, logical_n=logical_n,
            subject_record=subject_record, relation_record=relation_record,
            equivalence_context=context,
            subject_admission_receipt=subject_receipt,
            relation_admission_receipt=relation_receipt,
            subject_admission_manifest=subject_admission_manifest,
            context_admission_manifest=admission_manifest,
            native_runtime=native_runtime,
            native_runtime_capability=native_runtime_capability,
            native_runtime_assignments=native_runtime_assignments,
            native_registry=native_registry, route_label=route_label)
        candidate_admission = run_candidate_admission_controls(
            native=native, admission_runtime=admission_runtime,
            admission_runtime_capability=admission_runtime_capability,
            admission_runtime_assignments=admission_runtime_assignments,
            admission_registry=admission_registry, route_label=route_label,
            exercise_public_f_only=(route_label == "scalar-two-receipt"))
        category_membership = run_category_membership_controls(
            candidate_admission=candidate_admission,
            membership_runtime=membership_runtime,
            membership_runtime_capability=membership_runtime_capability,
            membership_runtime_assignments=membership_runtime_assignments,
            membership_registry=membership_registry,
            admission_registry=admission_registry, route_label=route_label,
            exercise_public_f_only=(route_label == "scalar-two-receipt"))
        independent_c7 = run_independent_c7_controls(
            category_membership=category_membership,
            independent_runtime=independent_runtime,
            independent_runtime_capability=independent_runtime_capability,
            independent_runtime_assignments=independent_runtime_assignments,
            independent_registry=independent_registry,
            membership_registry=membership_registry,
            route_label=route_label)
        assurance["native"] = native
        assurance["candidate_admission"] = candidate_admission
        assurance["category_membership"] = category_membership
        assurance["independent_c7"] = independent_c7

    print(
        "atlas_fr_receipt_backed_subject_test: one-transaction admitted " +
        route_label + " context plus unchanged old C7 differential completed")
    return assurance


def main():
    print(
        "atlas_fr_receipt_backed_subject_test: source-bound "
        "49/58/62/66/70-profile assurance, native N/context, admission, "
        "category-membership, and independent-C7 control planes",
        flush=True)
    (assurance_runtime, assurance_runtime_capability,
     assurance_runtime_assignments, assurance_registry) = (
        _assurance_control_plane())
    (native_runtime, native_runtime_capability,
     native_runtime_assignments, native_registry) = (
        _native_control_plane())
    (admission_runtime, admission_runtime_capability,
     admission_runtime_assignments, admission_registry) = (
        _candidate_admission_control_plane())
    (membership_runtime, membership_runtime_capability,
     membership_runtime_assignments, membership_registry) = (
        _category_membership_control_plane())
    (independent_runtime, independent_runtime_capability,
     independent_runtime_assignments, independent_registry) = (
        _independent_c7_control_plane())
    cadical = os.environ.get(
        "AUTOTQFT_CADICAL_LRAT_PRODUCER_BIN", "").strip()
    reference = os.environ.get(
        "AUTOTQFT_LRAT_REFERENCE_CHECKER_BIN", "").strip()
    julia = os.environ.get("JULIA_BIN", "").strip()
    julia_project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not all((cadical, reference, julia, julia_project)):
        print(
            "atlas_fr_receipt_backed_subject_test: source-bound assurance "
            "control plane available; native scalar/A1 runtime UNAVAILABLE "
            "(no scientific verdict)")
        return

    runtime_document, _raw = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SEMANTIC_SHA256)
    runtime_identity = RUNTIME.runtime_contract_identity(runtime_document)
    evidence_registry, _raw = EVIDENCE_COMPONENTS.load_registry(
        expected_semantic_sha256=EVIDENCE_COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    locator = EVIDENCE_COMPONENTS.resolve_component(
        "artifact_locator", scope="based_ring_canonical_evidence_package",
        registry=evidence_registry)
    parser = EVIDENCE_COMPONENTS.resolve_component(
        "artifact_parser", scope="based_ring_canonical_evidence_package",
        registry=evidence_registry)
    replayer = EVIDENCE_COMPONENTS.resolve_component(
        "evidence_replayer", scope="based_ring_canonicalization_e3",
        registry=evidence_registry)
    e3_binding = _component(
        runtime_document, "evidence_replayer",
        "based_ring_canonicalization_e3")

    context_registry, _raw = CONTEXT_COMPONENTS.load_registry(
        expected_semantic_sha256=CONTEXT_COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    old_resolver = CONTEXT_COMPONENTS.resolve_component(
        "subject_and_parent_validator", scope=OLD_CONTEXT.F_SCOPE,
        registry=context_registry)
    if old_resolver is not OLD_CONTEXT.resolve_subject:
        raise AssertionError("focused old C7 oracle changed entrypoint")
    old_f_component = CONTEXT_COMPONENTS.component_binding(
        "subject_and_parent_validator", scope=OLD_CONTEXT.F_SCOPE,
        registry=context_registry)
    old_r_component = CONTEXT_COMPONENTS.component_binding(
        "subject_and_parent_validator", scope=OLD_CONTEXT.R_SCOPE,
        registry=context_registry)

    scalar, symmetry = ADAPTER_FIX._closed_routes()
    assurance_results = []
    for closed_route, route_label in (
            (scalar, "scalar-two-receipt"),
            (symmetry, "A1-shared-receipt")):
        assurance_results.append(_run_closed_route(
            closed_route, route_label,
            runtime_identity=runtime_identity,
            locator=locator, parser=parser, replayer=replayer,
            e3_binding=e3_binding, old_resolver=old_resolver,
            old_f_component=old_f_component,
            old_r_component=old_r_component,
            cadical=cadical, reference=reference,
            julia=julia, julia_project=julia_project,
            assurance_runtime=assurance_runtime,
            assurance_runtime_capability=assurance_runtime_capability,
            assurance_runtime_assignments=assurance_runtime_assignments,
            assurance_registry=assurance_registry,
            native_runtime=native_runtime,
            native_runtime_capability=native_runtime_capability,
            native_runtime_assignments=native_runtime_assignments,
            native_registry=native_registry,
            admission_runtime=admission_runtime,
            admission_runtime_capability=admission_runtime_capability,
            admission_runtime_assignments=admission_runtime_assignments,
            admission_registry=admission_registry,
            membership_runtime=membership_runtime,
            membership_runtime_capability=membership_runtime_capability,
            membership_runtime_assignments=membership_runtime_assignments,
            membership_registry=membership_registry,
            independent_runtime=independent_runtime,
            independent_runtime_capability=independent_runtime_capability,
            independent_runtime_assignments=independent_runtime_assignments,
            independent_registry=independent_registry))

    scalar_assurance, symmetry_assurance = assurance_results
    assert scalar_assurance["route"] == ADAPTER.SCALAR_ROUTE
    assert symmetry_assurance["route"] == ADAPTER.A1_ROUTE
    cross_session = ASSURANCE.open_assurance_session(
        scalar_assurance["primary_resolved"],
        symmetry_assurance["c6_resolved"],
        runtime_validator=RUNTIME_V3.open_resolved_validator(),
        assurance_runtime_capability=assurance_runtime_capability)
    rejects(
        lambda: cross_session.build_assurances(
            scalar_assurance["f_claim"],
            scalar_assurance["r_claim"],
            symmetry_assurance["f_wrapper"],
            symmetry_assurance["r_wrapper"]),
        "a scalar primary closure joined to A1 independent C6 evidence")
    cross_native_session = NATIVE.open_claim_validation_session(
        scalar_assurance["resolved"],
        symmetry_assurance["native"]["support_resolved"],
        runtime_capability=native_runtime_capability)
    rejects(
        lambda: cross_native_session.build_validations(
            scalar_assurance["f_assurance"],
            scalar_assurance["r_assurance"],
            symmetry_assurance["native"]["n_support"],
            symmetry_assurance["native"]["context_support"]),
        "scalar assurances joined to A1 native N/context evidence")
    combined_native_assignments = _merge_exact_assignments(
        _resolved_assignments_without_registry(
            scalar_assurance["native"]["resolved"]),
        _resolved_assignments_without_registry(
            symmetry_assurance["native"]["resolved"]))
    combined_native, _combined_native_canonical = (
        CLOSURE.build_and_resolve_closure(
            [NATIVE.claim_validation_reference(
                scalar_assurance["native"]["r_validation"]),
             NATIVE.claim_validation_reference(
                symmetry_assurance["native"]["r_validation"])],
            combined_native_assignments, native_registry))
    cross_admission_session = (
        CANDIDATE_ADMISSION.open_candidate_admission_session(
            combined_native,
            runtime_capability=admission_runtime_capability))
    rejects(
        lambda: cross_admission_session.build_admissions(
            scalar_assurance["native"]["f_validation"],
            symmetry_assurance["native"]["r_validation"]),
        "a scalar F admission joined to an A1 R admission")
    cross_membership_session = (
        CATEGORY_MEMBERSHIP.open_category_membership_session(
            scalar_assurance["candidate_admission"]["resolved"],
            runtime_capability=membership_runtime_capability))
    rejects(
        lambda: cross_membership_session.build_memberships(
            scalar_assurance["candidate_admission"]["fusion_receipt"],
            symmetry_assurance["candidate_admission"]["braided_receipt"]),
        "a scalar F category membership joined to an A1 R admission")
    cross_c7_session = INDEPENDENT_C7.open_independent_c7_session(
        scalar_assurance["category_membership"]["resolved"],
        runtime_capability=independent_runtime_capability)
    rejects(
        lambda: cross_c7_session.build_replays(
            scalar_assurance["category_membership"]["fusion_receipt"],
            symmetry_assurance["category_membership"]["manifest"],
            symmetry_assurance["category_membership"]["braided_receipt"]),
        "a scalar F independent replay joined to an A1 R membership")

    print(
        "atlas_fr_receipt_backed_subject_test: scalar two-receipt and A1 "
        "shared-receipt routes both completed the full candidate vertical, "
        "including independent C6 assurance and native N/context claim "
        "validation, exact F/F-R candidate admission, and exact candidate "
        "SP2 membership plus independent complete C7 identity replay; "
        "cross-route evidence was rejected and C8, global quotient, current "
        "canon, uniqueness, release, writer, and product authority were not "
        "granted")


if __name__ == "__main__":
    main()
