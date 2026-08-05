"""Receipt-backed scalar F and joint F/R C7 subject resolver.

This proposal-only component consumes one exact positive CR-1 presentation-
evidence adapter record plus the existing admitted based-ring context.  It
computes the one-presentation scalar orbit without rerunning pentagon or
hexagon.  It is primary evidence only: no independent mathematical replay,
admission, state, writer, release, or product authority follows.
"""

import copy
import json
import os
import subprocess
import tempfile
from functools import lru_cache

import jsonschema

import atlas_f_scalar_subject as F_SUBJECT
import atlas_fr_context_subject as CONTEXT
import atlas_r_scalar_subject as R_SUBJECT
import atlas_record_engine as RECORD_ENGINE
import based_ring_canonical_release_candidate as BASED_RING
import canonical_identity as CI
import identity_domain_registry_artifact_v15 as IDENTITIES
import kb_identity_v2 as K2


KERNEL_SCHEMA = "atlas-receipt-backed-fr-subject-kernel@v1-candidate"
RESULT_BODY_SCHEMA = (
    "scientific-receipt-backed-context-subject-resolution-result-body@v1")
AUTHORITY = (
    "primary_receipt_backed_c7_candidate_no_independent_assurance_no_"
    "admission_no_writer")
ASSURANCE_STATUS = "PRIMARY_ONLY_NOT_ADMISSIBLE"
ADAPTER_DOCUMENT_SCHEMA = (
    "scientific-verification-receipt-adapter-record@v1-candidate")
ADAPTER_BODY_SCHEMA = (
    "scientific-verification-receipt-adapter-record-body@v1")
ADAPTER_DOMAIN = (
    "autotqft.atlas.support.verification-receipt-adapter@candidate-v1")
ADAPTER_NAMESPACE = "VRA"
ADAPTER_AUTHORITY = (
    "receipt_bound_presentation_evidence_no_subject_no_admission_no_writer")
ADAPTER_TRANSPORT_PROFILE = (
    "exact-spec-v3-to-complete-atlas-logical-coordinates@v1")

COMPONENT_ROLE = "subject_and_parent_validator"
F_SCOPE = "fusion_category_scalar_from_cr1_receipt_with_based_ring_context"
R_SCOPE = (
    "braided_fusion_category_scalar_from_cr1_receipt_with_based_ring_context")
F_RESOLUTION_PROFILE = (
    "one-complete-scalar-f-orbit-from-cr1-receipt-and-admitted-context@"
    "candidate-v1")
R_RESOLUTION_PROFILE = (
    "one-complete-scalar-joint-fr-orbit-from-cr1-receipt-and-admitted-"
    "context@candidate-v1")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
JULIA_DRIVER = os.path.join(
    _HERE, "jl", "atlas_fr_receipt_backed_subject_driver.jl")
ADAPTER_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_verification_receipt_adapter_record_v1_candidate.schema.json")

_RESULT_PROFILE = {
    "object_kind": (
        "scientific_receipt_backed_context_subject_resolution_result"),
    "identity_profile": (
        "scientific-receipt-backed-context-subject-resolution-result-"
        "body@v1"),
    "equivalence_ruleset": (
        "exact-adapter-context-component-kernel-result-body-equality@v1"),
}

_COMMON_KERNEL_FIELDS = {
    "schema", "level", "profile_outcome", "context_profile",
    "source_context_semantic_sha256",
    "transported_context_semantic_sha256",
    "context_reconstruction_completed",
    "complete_automorphism_action_consumed",
    "exhaustive_based_ring_reenumeration_performed",
    "based_ring_automorphism_order", "gauge_signature_schema",
    "receipt_validation_performed_in_kernel",
    "local_category_algebra_recomputed", "unknown_coordinates_selected",
    "solver_invoked", "semantic_orbit_identity_computed",
    "solution_family_exhaustion_computed",
    "solution_set_orbit_partition_computed",
    "global_braiding_enumeration_computed", "released_authority",
    "product_authority",
}
_F_KERNEL_FIELDS = _COMMON_KERNEL_FIELDS | {
    "equivalence_ruleset", "canonicalization",
    "complete_coordinate_universe", "scalar_coordinate_count",
    "semantic_subject",
}
_R_KERNEL_FIELDS = _COMMON_KERNEL_FIELDS | {
    "equivalence_ruleset", "fusion_parent_equivalence_ruleset",
    "canonicalization", "complete_f_coordinate_universe",
    "complete_r_coordinate_universe", "complete_joint_coordinate_universe",
    "scalar_f_coordinate_count", "scalar_r_coordinate_count",
    "joint_coordinate_count", "scalar_gauge_vertex_count",
    "f_character_lattice_rank", "joint_character_lattice_rank",
    "fusion_semantic_parent", "semantic_subject",
}
_RESULT_FIELDS = {
    "schema", "authority", "resolution_profile", "scope", "level",
    "component_binding", "presentation_evidence", "atlas_runtime_contract",
    "cr1_runtime_contract", "logical_presentation",
    "n_logical_presentation", "based_ring_subject_support",
    "equivalence_context_relation", "context_relation_admission_receipt",
    "context_admission_manifest", "equivalence_context", "semantic_parent",
    "fusion_receipt_backed_result", "kernel_receipt", "semantic_subject",
    "primary_receipt_evidence_consumed", "context_consumed",
    "complete_automorphism_action_consumed",
    "semantic_orbit_identity_computed", "category_algebra_recomputed",
    "independent_mathematical_replay_consumed", "assurance_status",
    "solution_family_exhaustion_computed",
    "solution_set_orbit_partition_computed",
    "global_braiding_enumeration_computed", "admission_authority",
    "current_view_authority", "released_authority", "writer_authority",
    "product_authority",
}
_ADAPTER_FIELDS = {
    "schema", "activation", "authority", "adapter_profile", "route",
    "record_level", "closure_manifest_id", "closure_root", "receipt_state",
    "receipt_root", "runtime_contract", "source_role",
    "source_receipt_reference", "source_receipt",
    "source_parent_receipt_ids", "source_presentation",
    "predicate_projection", "transport_profile", "logical_coordinates",
    "primary_artifact", "parent_adapter_records", "outcome",
    "complete_source_receipt_binding", "complete_coordinate_projection",
    "complete_parent_accounting", "category_algebra_recomputed",
    "claim_scope", "record_is_scientific_claim",
    "independent_evidence_claimed", "scientific_authority",
    "category_identity_authority", "equivalence_authority",
    "admission_authority", "current_view_authority", "released_authority",
    "writer_authority", "product_authority",
}
_ADAPTER_PROFILE = {
    "F": "cr1-fusion-presentation-validity-evidence@candidate-v1",
    "R": "cr1-braided-presentation-validity-evidence@candidate-v1",
}
_PROPOSITION_PROFILE = {
    "F": "fusion-category-validity@v1",
    "R": "braided-fusion-category-validity@v1",
}
_PREDICATE = {
    "F": ("fusion_coherence", "C4_global_coherence"),
    "R": ("braided_coherence", "C5_child_profile"),
}
_PRIMARY_ARTIFACT_PROFILE = {
    "F": "f_coordinates",
    "R": "r_coordinates",
}


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


@lru_cache(maxsize=1)
def _load_adapter_schema():
    with open(ADAPTER_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return schema


def _reference(identity):
    RECORD_ENGINE.validate_identity_streaming(identity)
    return RECORD_ENGINE.identity_reference(
        identity, streaming=True, copy_identity=False)


def _reference_identity(reference, label):
    if (
            not isinstance(reference, dict) or
            set(reference) != {"schema", "id", "canonical_identity"} or
            reference.get("schema") != K2.IDENTITY_REFERENCE_SCHEMA or
            not isinstance(reference.get("id"), str)):
        raise ValueError(label + " is not an exact identity reference")
    identity = reference["canonical_identity"]
    RECORD_ENGINE.validate_identity_streaming(identity)
    if reference["id"] != identity["id"]:
        raise ValueError(label + " address changed")
    return identity


def _same(left, right, label):
    return RECORD_ENGINE.same_identity(
        left, right, label, streaming=True)


@lru_cache(maxsize=1)
def _profile_entry():
    registry, _raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    return IDENTITIES.resolve_profiles(
        registry, (_RESULT_PROFILE,),
        expected_registry_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)[
                _RESULT_PROFILE["identity_profile"]]


def _mint_result(payload):
    entry = _profile_entry()
    return RECORD_ENGINE.mint_identity_streaming(
        entry["domain"], entry["namespace"], copy.deepcopy(payload))


def _validate_result_identity(identity):
    entry = _profile_entry()
    RECORD_ENGINE.validate_identity_streaming(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise ValueError(
            "receipt-backed C7 result differs from its identity profile")
    return identity


def _validate_component_binding(binding, scope):
    RECORD_ENGINE.validate_identity_streaming(
        binding, expected_namespace="VC")
    payload = binding["payload"]
    component = payload.get("component") if isinstance(payload, dict) else None
    if (
            not isinstance(component, dict) or
            payload.get("role") != COMPONENT_ROLE or
            payload.get("scope") != scope or
            component.get("role") != COMPONENT_ROLE or
            component.get("component_profile") != (
                "exact-receipt-backed-context-bound-scalar-f-or-joint-fr-"
                "subject-validator@candidate-1") or
            component.get("entrypoint") != {
                "module": "atlas_fr_receipt_backed_subject",
                "callable": "resolve_subject_from_receipt",
            } or
            component.get("supported_scopes") != [F_SCOPE, R_SCOPE] or
            component.get("unsupported_scope_semantics") != "fail_closed" or
            component.get("implementation_status") !=
                "receipt_backed_scalar_fr_c7_candidate_not_released" or
            payload.get("released_authority") is not False or
            payload.get("product_authority") is not False):
        raise ValueError(
            "receipt-backed C7 component binding changed its scope")
    return binding


def _adapter_projection(adapter_record, level):
    """Validate the typed adapter body after caller-side closure replay.

    The registered C7 component deliberately does not import the CR-1 runtime
    or component registry.  Its caller must freshly replay the adapter against
    the resolved closure before entry; this component independently checks the
    complete content-addressed adapter envelope and every field it consumes.
    """
    if (
            isinstance(adapter_record, dict) and
            adapter_record.get("schema") == ADAPTER_DOCUMENT_SCHEMA):
        if set(adapter_record) != {
                "schema", "adapter_record_id", "canonical_identity"}:
            raise ValueError("invalid receipt-adapter typed document")
        identity = adapter_record["canonical_identity"]
        if adapter_record["adapter_record_id"] != identity.get("id"):
            raise ValueError("receipt-adapter document address changed")
        document = adapter_record
    else:
        identity = adapter_record
        document = {
            "schema": ADAPTER_DOCUMENT_SCHEMA,
            "adapter_record_id": (
                identity.get("id") if isinstance(identity, dict) else None),
            "canonical_identity": identity,
        }
    jsonschema.validate(document, _load_adapter_schema())
    RECORD_ENGINE.validate_identity_streaming(
        identity, expected_domain=ADAPTER_DOMAIN,
        expected_namespace=ADAPTER_NAMESPACE)
    body = identity["payload"]
    predicate = body.get("predicate_projection", {})
    plan = predicate.get("predicate_plan_rows", ())
    trace = predicate.get("execution_trace_rows", ())
    primary_row = body.get("primary_artifact", {})
    parent_rows = body.get("parent_adapter_records", ())
    predicate_id, cost_class = _PREDICATE[level]
    if (
            not isinstance(body, dict) or set(body) != _ADAPTER_FIELDS or
            body.get("schema") != ADAPTER_BODY_SCHEMA or
            body.get("activation") != "release-candidate" or
            body.get("authority") != ADAPTER_AUTHORITY or
            body.get("record_level") != level or
            body.get("adapter_profile") != _ADAPTER_PROFILE[level] or
            body.get("transport_profile") != ADAPTER_TRANSPORT_PROFILE or
            predicate.get("proposition_profile") !=
                _PROPOSITION_PROFILE[level] or
            predicate.get("projection_outcome") != "PROVED" or
            len(plan) != 1 or len(trace) != 1 or
            plan[0].get("predicate_id") != predicate_id or
            plan[0].get("cost_class") != cost_class or
            trace[0].get("predicate_id") != predicate_id or
            trace[0].get("outcome") != "PROVED" or
            primary_row.get("role") != "subject_coordinates" or
            primary_row.get("artifact_profile") !=
                _PRIMARY_ARTIFACT_PROFILE[level] or
            (level == "F" and parent_rows != []) or
            (level == "R" and len(parent_rows) != 1) or
            body.get("outcome") != "PROVED_PRESENTATION_VALIDITY" or
            body.get("complete_source_receipt_binding") is not True or
            body.get("complete_coordinate_projection") is not True or
            body.get("complete_parent_accounting") is not True or
            body.get("record_is_scientific_claim") is not False or
            body.get("independent_evidence_claimed") is not False or
            body.get("category_algebra_recomputed") is not False or
            any(body.get(field) is not False for field in (
                "scientific_authority", "category_identity_authority",
                "equivalence_authority", "admission_authority",
                "current_view_authority", "released_authority",
                "writer_authority", "product_authority"))):
        raise ValueError(
            "receipt-backed C7 adapter evidence crossed its boundary")
    coordinates = body["logical_coordinates"]
    logical_n = _reference_identity(
        coordinates["n_logical_presentation"], "adapter logical N")
    logical_f = _reference_identity(
        coordinates["f_logical_presentation"], "adapter logical F")
    logical_r = (
        None if coordinates["r_logical_presentation"] is None else
        _reference_identity(
            coordinates["r_logical_presentation"], "adapter logical R"))
    logical = logical_f if level == "F" else logical_r
    if logical is None:
        raise ValueError("receipt-backed R evidence omits logical R")
    primary = _reference_identity(
        primary_row["artifact"], "adapter primary artifact")
    _same(primary, logical, "adapter primary logical presentation")
    if level == "F" and logical_r is not None:
        raise ValueError("receipt-backed F evidence acquired logical R")
    return {
        "record": identity,
        "body": body,
        "logical_n": logical_n,
        "logical_f": logical_f,
        "logical_r": logical_r,
        "logical": logical,
    }


def _atlas_runtime(subject_support_identity):
    return _reference_identity(
        subject_support_identity["payload"]["runtime_contract"],
        "based-ring support RuntimeContract")


def _prepare_kernel_inputs(level, logical_identity, equivalence_context):
    if level == "F":
        spec = F_SUBJECT._scalar_transport(logical_identity)
        source_labels = logical_identity["payload"]["basis_labels"]
    elif level == "R":
        spec = R_SUBJECT._scalar_transport(logical_identity)
        source_labels = logical_identity["payload"]["basis_labels"]
    else:
        raise ValueError("receipt-backed subject level must be F or R")
    context = CONTEXT._context_transport(
        equivalence_context, spec, source_labels)
    return spec, context


def _run_kernel(
        level, logical_identity, equivalence_context, *,
        prepared_inputs=None, julia_bin=None, julia_project=None):
    if prepared_inputs is None:
        spec, context = _prepare_kernel_inputs(
            level, logical_identity, equivalence_context)
    else:
        if (
                not isinstance(prepared_inputs, tuple) or
                len(prepared_inputs) != 2):
            raise ValueError("receipt-backed C7 prepared inputs changed shape")
        spec, context = prepared_inputs
    julia = (
        os.environ.get("JULIA_BIN", "")
        if julia_bin is None else julia_bin)
    project = (
        os.environ.get("JULIA_VERIFY_PROJECT", "")
        if julia_project is None else julia_project)
    julia = julia.strip() if isinstance(julia, str) else ""
    project = project.strip() if isinstance(project, str) else ""
    if not julia or not project:
        raise BASED_RING.ReleaseCandidateUnresolved(
            "receipt-backed C7 Julia runtime is unavailable")
    try:
        with tempfile.TemporaryDirectory() as temporary:
            spec_path = os.path.join(temporary, "subject.spec.json")
            context_path = os.path.join(temporary, "context.json")
            with open(spec_path, "xb") as handle:
                handle.write(CI.canonical_bytes(spec))
            with open(context_path, "xb") as handle:
                handle.write(CI.canonical_bytes(context))
            completed = subprocess.run(
                [
                    julia,
                    "--startup-file=no",
                    "--history-file=no",
                    "--project=" + project,
                    JULIA_DRIVER,
                    level,
                    spec_path,
                    context_path,
                ],
                cwd=_REPO,
                text=True,
                capture_output=True,
                check=False)
    except OSError as exc:
        raise BASED_RING.ReleaseCandidateUnresolved(
            "receipt-backed C7 Julia process could not start") from exc
    if completed.returncode != 0:
        raise BASED_RING.ReleaseCandidateUnresolved(
            "receipt-backed C7 Julia replay did not complete; no verdict "
            "follows")
    try:
        kernel = CI.loads_exact_json(completed.stdout)
    except ValueError as exc:
        raise BASED_RING.ReleaseCandidateDisagreement(
            "receipt-backed C7 Julia result is not exact JSON") from exc
    return kernel, context


def _old_context_kernel(kernel):
    old = {
        key: _copy_exact(value)
        for key, value in kernel.items()
        if key not in {
            "receipt_validation_performed_in_kernel",
            "local_category_algebra_recomputed",
            "unknown_coordinates_selected", "solver_invoked",
        }
    }
    old["schema"] = CONTEXT.KERNEL_SCHEMA
    return old


def _validate_common_kernel(kernel, level, context_input):
    expected = _F_KERNEL_FIELDS if level == "F" else _R_KERNEL_FIELDS
    if not isinstance(kernel, dict) or set(kernel) != expected:
        raise BASED_RING.ReleaseCandidateDisagreement(
            "receipt-backed C7 kernel emitted an invalid result shape")
    if (
            kernel["schema"] != KERNEL_SCHEMA or
            kernel["level"] != level or
            kernel["receipt_validation_performed_in_kernel"] is not False or
            kernel["local_category_algebra_recomputed"] is not False or
            kernel["unknown_coordinates_selected"] is not False or
            kernel["solver_invoked"] is not False):
        raise BASED_RING.ReleaseCandidateDisagreement(
            "receipt-backed C7 kernel crossed its execution boundary")
    CONTEXT._validate_common_kernel(
        _old_context_kernel(kernel), level, context_input)


def _f_validation_view(logical_f, based_ring_subject):
    return {
        "payload": {
            "logical_presentation": logical_f,
            "based_ring_semantic_parent": based_ring_subject,
        },
    }


def _r_validation_view(logical_r):
    return {"payload": {"logical_presentation": logical_r}}


def _f_kernel_from_joint(old):
    return {
        "schema": F_SUBJECT.KERNEL_SCHEMA,
        "profile_outcome": old["profile_outcome"],
        "equivalence_ruleset": old["fusion_parent_equivalence_ruleset"],
        "canonicalization": F_SUBJECT.CANONICALIZATION,
        "gauge_signature_schema": old["gauge_signature_schema"],
        "complete_coordinate_universe":
            old["complete_f_coordinate_universe"],
        "scalar_coordinate_count": old["scalar_f_coordinate_count"],
        "based_ring_automorphism_order":
            old["based_ring_automorphism_order"],
        "semantic_subject": _copy_exact(old["fusion_semantic_parent"]),
        "released_authority": False,
        "product_authority": False,
    }


def _validate_f_kernel(
        kernel, logical_f, based_ring_subject, context_input):
    _validate_common_kernel(kernel, "F", context_input)
    old = CONTEXT._old_f_kernel(_old_context_kernel(kernel))
    return F_SUBJECT._validate_kernel(
        old, _f_validation_view(logical_f, based_ring_subject))


def _validate_r_kernel(
        kernel, logical_r, based_ring_subject, context_input):
    _validate_common_kernel(kernel, "R", context_input)
    old = CONTEXT._old_r_kernel(_old_context_kernel(kernel))
    logical_f = logical_r["payload"]["f_logical_presentation"]
    fusion_parent = F_SUBJECT._validate_kernel(
        _f_kernel_from_joint(old),
        _f_validation_view(logical_f, based_ring_subject))
    subject = R_SUBJECT._validate_kernel(
        old, _r_validation_view(logical_r), fusion_parent)
    return fusion_parent, subject


def _result_payload(
        level, component_binding, adapter, atlas_runtime,
        subject_support_identity, relation_identity,
        relation_receipt_identity, admission_manifest_identity,
        equivalence_context, semantic_parent, fusion_result, kernel,
        semantic_subject):
    return {
        "schema": RESULT_BODY_SCHEMA,
        "authority": AUTHORITY,
        "resolution_profile": (
            F_RESOLUTION_PROFILE if level == "F" else R_RESOLUTION_PROFILE),
        "scope": F_SCOPE if level == "F" else R_SCOPE,
        "level": level,
        "component_binding": _reference(component_binding),
        "presentation_evidence": _reference(adapter["record"]),
        "atlas_runtime_contract": _reference(atlas_runtime),
        "cr1_runtime_contract": _copy_exact(
            adapter["body"]["runtime_contract"]),
        "logical_presentation": _reference(adapter["logical"]),
        "n_logical_presentation": _reference(adapter["logical_n"]),
        "based_ring_subject_support": _reference(subject_support_identity),
        "equivalence_context_relation": _reference(relation_identity),
        "context_relation_admission_receipt": _reference(
            relation_receipt_identity),
        "context_admission_manifest": _reference(
            admission_manifest_identity),
        "equivalence_context": _reference(equivalence_context),
        "semantic_parent": _reference(semantic_parent),
        "fusion_receipt_backed_result": (
            None if fusion_result is None else _reference(fusion_result)),
        "kernel_receipt": _copy_exact(kernel),
        "semantic_subject": _reference(semantic_subject),
        "primary_receipt_evidence_consumed": True,
        "context_consumed": True,
        "complete_automorphism_action_consumed": True,
        "semantic_orbit_identity_computed": True,
        "category_algebra_recomputed": False,
        "independent_mathematical_replay_consumed": False,
        "assurance_status": ASSURANCE_STATUS,
        "solution_family_exhaustion_computed": False,
        "solution_set_orbit_partition_computed": False,
        "global_braiding_enumeration_computed": False,
        "admission_authority": False,
        "current_view_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def _validate_existing_f_result(
        result, *, f_component_binding, f_adapter_identity, logical_f,
        logical_n, atlas_runtime, subject_support_identity, relation_identity,
        relation_receipt_identity, admission_manifest_identity,
        equivalence_context, based_ring_subject, context_input):
    _validate_result_identity(result)
    body = result["payload"]
    if (
            not isinstance(body, dict) or set(body) != _RESULT_FIELDS or
            body["schema"] != RESULT_BODY_SCHEMA or
            body["level"] != "F" or body["scope"] != F_SCOPE or
            body["assurance_status"] != ASSURANCE_STATUS or
            body["independent_mathematical_replay_consumed"] is not False):
        raise ValueError("invalid receipt-backed F result body")
    _validate_component_binding(f_component_binding, F_SCOPE)
    joins = (
        ("component_binding", f_component_binding),
        ("presentation_evidence", f_adapter_identity),
        ("atlas_runtime_contract", atlas_runtime),
        ("logical_presentation", logical_f),
        ("n_logical_presentation", logical_n),
        ("based_ring_subject_support", subject_support_identity),
        ("equivalence_context_relation", relation_identity),
        ("context_relation_admission_receipt", relation_receipt_identity),
        ("context_admission_manifest", admission_manifest_identity),
        ("equivalence_context", equivalence_context),
        ("semantic_parent", based_ring_subject),
    )
    for field, expected in joins:
        _same(
            _reference_identity(body[field], "F result " + field),
            expected, "F result " + field)
    if body["cr1_runtime_contract"] != f_adapter_identity["payload"][
            "runtime_contract"]:
        raise ValueError("F result changed its adapter RuntimeContract")
    if body["fusion_receipt_backed_result"] is not None:
        raise ValueError("receipt-backed F result acquired an F parent result")
    subject = _validate_f_kernel(
        body["kernel_receipt"], logical_f, based_ring_subject, context_input)
    _same(
        _reference_identity(body["semantic_subject"], "F result subject"),
        subject, "F result subject")
    expected = _mint_result(_result_payload(
        "F", f_component_binding,
        {"record": f_adapter_identity, "body": {
            "runtime_contract": body["cr1_runtime_contract"]},
         "logical": logical_f, "logical_n": logical_n},
        atlas_runtime, subject_support_identity, relation_identity,
        relation_receipt_identity, admission_manifest_identity,
        equivalence_context, based_ring_subject, None,
        body["kernel_receipt"], subject))
    _same(result, expected, "receipt-backed F result")
    return subject


def resolve_subject_from_receipt(
        adapter_record, *, scope, component_binding,
        context_relation_record, subject_record, equivalence_context,
        context_relation_admission_receipt, context_admission_manifest,
        fusion_receipt_backed_result=None, fusion_component_binding=None,
        julia_bin=None, julia_project=None):
    """Resolve one scalar orbit after consuming exact receipt evidence."""
    if scope not in (F_SCOPE, R_SCOPE):
        raise ValueError("receipt-backed C7 component rejects this scope")
    level = "F" if scope == F_SCOPE else "R"
    _validate_component_binding(component_binding, scope)
    adapter = _adapter_projection(adapter_record, level)
    (
        relation_identity, subject_support_identity, based_ring_subject,
        relation_receipt_identity, admission_manifest_identity,
    ) = CONTEXT._validate_context_support(
        context_relation_record, subject_record, equivalence_context,
        context_relation_admission_receipt, context_admission_manifest,
        logical_identity=adapter["logical_n"])
    atlas_runtime = _atlas_runtime(subject_support_identity)

    if level == "F":
        if (
                fusion_receipt_backed_result is not None or
                fusion_component_binding is not None):
            raise ValueError("receipt-backed F resolution received R inputs")
        kernel, context_input = _run_kernel(
            "F", adapter["logical"], equivalence_context,
            julia_bin=julia_bin, julia_project=julia_project)
        subject = _validate_f_kernel(
            kernel, adapter["logical"], based_ring_subject, context_input)
        return _mint_result(_result_payload(
            "F", component_binding, adapter, atlas_runtime,
            subject_support_identity, relation_identity,
            relation_receipt_identity, admission_manifest_identity,
            equivalence_context, based_ring_subject, None, kernel, subject))

    if (
            fusion_receipt_backed_result is None or
            fusion_component_binding is None):
        raise ValueError(
            "receipt-backed joint F/R resolution requires its F result")
    _validate_component_binding(fusion_component_binding, F_SCOPE)
    parent_rows = adapter["body"]["parent_adapter_records"]
    if len(parent_rows) != 1:
        raise ValueError("receipt-backed R evidence lacks its F adapter parent")
    f_adapter_identity = _reference_identity(
        parent_rows[0], "R adapter F parent")
    f_adapter = _adapter_projection(f_adapter_identity, "F")
    logical_f = f_adapter["logical_f"]
    logical_n = f_adapter["logical_n"]
    _same(logical_f, adapter["logical_f"], "R adapter logical F parent")
    _same(logical_n, adapter["logical_n"], "R adapter logical N parent")

    prepared_inputs = _prepare_kernel_inputs(
        "R", adapter["logical"], equivalence_context)
    fusion_result_subject = _validate_existing_f_result(
        fusion_receipt_backed_result,
        f_component_binding=fusion_component_binding,
        f_adapter_identity=f_adapter_identity,
        logical_f=logical_f, logical_n=logical_n,
        atlas_runtime=atlas_runtime,
        subject_support_identity=subject_support_identity,
        relation_identity=relation_identity,
        relation_receipt_identity=relation_receipt_identity,
        admission_manifest_identity=admission_manifest_identity,
        equivalence_context=equivalence_context,
        based_ring_subject=based_ring_subject,
        context_input=prepared_inputs[1])
    kernel, context_input = _run_kernel(
        "R", adapter["logical"], equivalence_context,
        prepared_inputs=prepared_inputs,
        julia_bin=julia_bin, julia_project=julia_project)
    fusion_parent, subject = _validate_r_kernel(
        kernel, adapter["logical"], based_ring_subject, context_input)
    _same(
        fusion_parent, fusion_result_subject,
        "joint-kernel F parent")
    return _mint_result(_result_payload(
        "R", component_binding, adapter, atlas_runtime,
        subject_support_identity, relation_identity,
        relation_receipt_identity, admission_manifest_identity,
        equivalence_context, fusion_parent, fusion_receipt_backed_result,
        kernel, subject))


def validate_resolution_result(result, adapter_record, **inputs):
    """Freshly replay one receipt-backed C7 result and all exact joins."""
    _validate_result_identity(result)
    expected = resolve_subject_from_receipt(adapter_record, **inputs)
    _same(result, expected, "receipt-backed C7 result")
    return result
