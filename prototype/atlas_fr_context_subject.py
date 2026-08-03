"""Context-bound scalar F and joint F/R semantic-subject candidate.

This component consumes the exact ADR 0037 based-ring equivalence-context
relation before quotienting one proved-valid scalar presentation.  Julia
reconstructs the certified pullback and complete canonical ``Aut(N)`` action,
then computes the accepted saturated character-lattice orbit key without a
second factorial based-ring sweep.  Python independently validates the full
identity envelope and the saturated lattice.  The legacy exhaustive resolvers
remain unchanged as differential oracles.

The result identifies one presentation orbit.  It does not prove solution-set
exhaustion, enumerate all braidings, admit a record, or grant writer, release,
or product authority.
"""

import hashlib
import os
import subprocess
import tempfile

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_f_scalar_subject as F_SUBJECT
import atlas_r_primary_artifact as R_ARTIFACT
import atlas_r_scalar_subject as R_SUBJECT
import atlas_record_engine as RECORD_ENGINE
import based_ring_canonical_release_candidate as BASED_RING
import canonical_identity as CI
import identity_domain_registry_artifact_v11 as IDENTITIES
import kb_identity_v2 as K2


KERNEL_SCHEMA = "atlas-context-bound-fr-subject-kernel@v1-candidate"
CONTEXT_INPUT_SCHEMA = (
    "atlas-context-bound-fr-equivalence-context-input@v1-candidate")
RESULT_BODY_SCHEMA = (
    "atlas-context-bound-subject-resolution-result-body@v1")
CANDIDATE_AUTHORITY = (
    "context_bound_candidate_only_no_admission_no_writer_no_product_"
    "authority")

F_SCOPE = "fusion_category_scalar_with_based_ring_context"
R_SCOPE = "braided_fusion_category_scalar_with_based_ring_context"
F_RESOLUTION_PROFILE = (
    "one-complete-scalar-f-presentation-orbit-from-admitted-context@"
    "candidate-v1")
R_RESOLUTION_PROFILE = (
    "one-complete-scalar-joint-fr-presentation-orbit-from-admitted-context@"
    "candidate-v1")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
JULIA_DRIVER = os.path.join(
    _HERE, "jl", "atlas_fr_context_subject_driver.jl")

# The mathematical equivalence relation is unchanged from the existing
# exhaustive scalar resolvers.  The admitted context supplies the complete
# based-ring relabeling action; it does not weaken the gauge quotient.
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1

_RESULT_PROFILE = {
    "object_kind": "scientific_context_bound_subject_resolution_result",
    "identity_profile": (
        "scientific-context-bound-subject-resolution-result-body@v1"),
    "equivalence_ruleset": (
        "exact-admitted-context-proposition-parent-component-result-body-"
        "equality@v1"),
}
_SUBJECT_RECORD_PROFILE = {
    "object_kind": "scientific_subject_resolution_record",
    "identity_profile": "scientific-subject-resolution-record-body@v1",
    "equivalence_ruleset": (
        "exact-subject-artifact-proposition-evidence-component-"
        "support-body-equality@v1"),
}
_RELATION_RECORD_PROFILE = {
    "object_kind": "scientific_artifact_relation_record",
    "identity_profile": "scientific-artifact-relation-record-body@v1",
    "equivalence_ruleset": (
        "exact-artifact-subject-endpoint-scope-support-body-equality@v1"),
}
_ASSURANCE_PROFILE = {
    "object_kind": "scientific_successor_assurance_bundle",
    "identity_profile": "scientific-successor-assurance-bundle-body@v1",
    "equivalence_ruleset": (
        "exact-target-package-e3-proposition-component-support-"
        "accounting-body-equality@v1"),
}
_RECEIPT_PROFILE = {
    "object_kind": "scientific_record_admission_receipt",
    "identity_profile": "scientific-record-admission-receipt-body@v1",
    "equivalence_ruleset": (
        "exact-record-assurance-runtime-admission-body-equality@v1"),
}
_MANIFEST_PROFILE = {
    "object_kind": "scientific_record_admission_manifest",
    "identity_profile": "scientific-record-admission-manifest-body@v1",
    "equivalence_ruleset": (
        "exact-closed-record-receipt-dependency-manifest-body-equality@v1"),
}
_CONTEXT_PROFILE = {
    "object_kind": "atlas_equivalence_context",
    "identity_profile": "based-ring-equivalence-context-body@v1",
    "equivalence_ruleset": (
        "exact-canonical-pullback-and-complete-automorphism-action-body-"
        "equality@v1"),
}

_IDENTITY_REGISTRY, _IDENTITY_RAW = IDENTITIES.load_registry(
    expected_semantic_sha256=
        IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_PROFILE_ENTRIES = IDENTITIES.resolve_profiles(
    _IDENTITY_REGISTRY,
    (
        _RESULT_PROFILE, _SUBJECT_RECORD_PROFILE, _RELATION_RECORD_PROFILE,
        _ASSURANCE_PROFILE, _RECEIPT_PROFILE, _MANIFEST_PROFILE,
        _CONTEXT_PROFILE,
    ),
    expected_registry_semantic_sha256=
        IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_RESULT_ENTRY = _PROFILE_ENTRIES[_RESULT_PROFILE["identity_profile"]]

_COMMON_KERNEL_FIELDS = {
    "schema", "level", "profile_outcome", "context_profile",
    "source_context_semantic_sha256",
    "transported_context_semantic_sha256",
    "context_reconstruction_completed",
    "complete_automorphism_action_consumed",
    "exhaustive_based_ring_reenumeration_performed",
    "based_ring_automorphism_order", "gauge_signature_schema",
    "semantic_orbit_identity_computed",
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
    "component_binding", "validity_proposition", "logical_presentation",
    "based_ring_subject_support", "equivalence_context_relation",
    "context_relation_admission_receipt", "context_admission_manifest",
    "equivalence_context", "semantic_parent", "fusion_context_result",
    "kernel_receipt", "semantic_subject", "context_consumed",
    "complete_automorphism_action_consumed",
    "semantic_orbit_identity_computed",
    "solution_family_exhaustion_computed",
    "solution_set_orbit_partition_computed",
    "global_braiding_enumeration_computed", "released_authority",
    "product_authority",
}


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _same_identity(left, right, label):
    CI.validate_identity(left)
    CI.validate_identity(right)
    if (
            left["id"] != right["id"] or
            not CI.compare_identity_for_write(left, right)):
        raise ValueError(label + " identities differ")


def _reference(identity):
    CI.validate_identity(identity)
    return {
        "schema": K2.IDENTITY_REFERENCE_SCHEMA,
        "id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _reference_identity(reference, label):
    K2.validate_identity_reference(reference)
    identity = reference["canonical_identity"]
    if reference["id"] != identity["id"]:
        raise ValueError(label + " reference differs from its identity")
    return identity


def _mint_result(payload):
    return CI.mint_identity(
        _RESULT_ENTRY["domain"], _RESULT_ENTRY["namespace"], payload)


def _validate_registered_identity(profile, identity):
    entry = _PROFILE_ENTRIES[profile["identity_profile"]]
    CI.validate_identity(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] !=
                entry["digest_algorithm"]):
        raise ValueError(
            "context-bound input differs from its identity profile")
    return identity


def _validate_result_identity(identity):
    return _validate_registered_identity(_RESULT_PROFILE, identity)


def _validate_component_binding(binding, scope):
    CI.validate_identity(binding, expected_namespace="VC")
    payload = binding["payload"]
    if (
            not isinstance(payload, dict) or
            payload.get("role") != "subject_and_parent_validator" or
            payload.get("scope") != scope or
            payload.get("released_authority") is not False or
            payload.get("product_authority") is not False):
        raise ValueError(
            "context-bound subject component binding has the wrong scope")
    return binding


def _typed_document(document, schema, address_field, profile):
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", address_field, "canonical_identity"} or
            document.get("schema") != schema):
        raise ValueError("invalid context-support typed document")
    identity = _validate_registered_identity(
        profile, document["canonical_identity"])
    if document[address_field] != identity["id"]:
        raise ValueError("context-support document address changed")
    return identity


def _support_identity(identity):
    body = identity.get("payload")
    if not isinstance(body, dict):
        raise ValueError("context-support record has no exact body")
    if body.get("schema") == "scientific-subject-resolution-record-body@v1":
        profile = _SUBJECT_RECORD_PROFILE
        required = {
            "schema", "runtime_contract", "support_profile", "subject_kind",
            "subject", "primary_artifacts", "propositions",
            "evidence_package", "evidence_replay_results",
            "component_bindings", "support_dependencies", "outcome",
            "equivalence_context_consumed", "complete_support_accounting",
            "released_authority", "product_authority",
        }
        if (
                set(body) != required or
                body["support_profile"] !=
                    "based-ring-from-n-validity-and-canonical@candidate-v1" or
                body["subject_kind"] != "based_ring" or
                body["support_dependencies"] != [] or
                body["outcome"] != "PROVED_RESOLVED" or
                body["equivalence_context_consumed"] is not False):
            raise ValueError("invalid based-ring subject-support record body")
        kind = "scientific_subject_resolution_record"
    elif body.get("schema") == "scientific-artifact-relation-record-body@v1":
        profile = _RELATION_RECORD_PROFILE
        required = {
            "schema", "runtime_contract", "relation_profile",
            "artifact_class", "artifact", "subject_kind", "subject",
            "primary_artifact", "propositions", "evidence_package",
            "evidence_replay_results", "component_bindings",
            "support_dependencies", "endpoints", "allowed_consumer_scopes",
            "outcome", "required_for_n_subject",
            "context_is_category_identity", "complete_support_accounting",
            "released_authority", "product_authority",
        }
        if (
                set(body) != required or
                body["relation_profile"] !=
                    "based-ring-equivalence-context-to-f-or-fr@candidate-v1" or
                body["artifact_class"] != "equivalence_context" or
                body["subject_kind"] != "based_ring" or
                body["allowed_consumer_scopes"] != [
                    "based_ring_equivalence_context_for_f_or_fr"] or
                body["outcome"] != "PROVED_RELATED" or
                body["required_for_n_subject"] is not False or
                body["context_is_category_identity"] is not False):
            raise ValueError("invalid based-ring context-relation record body")
        kind = "scientific_artifact_relation_record"
    else:
        raise ValueError("context support uses an unknown record family")
    _validate_registered_identity(profile, identity)
    if (
            body["complete_support_accounting"] is not True or
            body["released_authority"] is not False or
            body["product_authority"] is not False):
        raise ValueError("context-support record crossed its authority boundary")
    return kind


def _receipt_record(receipt):
    _validate_registered_identity(_RECEIPT_PROFILE, receipt)
    body = receipt["payload"]
    required = {
        "schema", "activation", "runtime_contract", "record_kind", "record",
        "assurance_bundle", "support_dependencies", "decision",
        "baseline_validity", "baseline_lifecycle", "record_is_product_row",
        "released_authority", "product_authority",
    }
    if (
            not isinstance(body, dict) or set(body) != required or
            body["schema"] != "scientific-record-admission-receipt-body@v1" or
            body["activation"] != "release-candidate" or
            body["decision"] != "CANDIDATE_VALIDATED_NOT_RELEASED" or
            body["baseline_validity"] != "VALID" or
            body["baseline_lifecycle"] != "ACTIVE" or
            body["record_is_product_row"] is not False or
            body["released_authority"] is not False or
            body["product_authority"] is not False):
        raise ValueError("invalid context-support admission receipt")
    record = _reference_identity(body["record"], "admission record")
    kind = _support_identity(record)
    if body["record_kind"] != kind:
        raise ValueError("admission receipt changed its record kind")
    assurance = _reference_identity(
        body["assurance_bundle"], "admission assurance")
    _validate_registered_identity(_ASSURANCE_PROFILE, assurance)
    assurance_body = assurance["payload"]
    if (
            not isinstance(assurance_body, dict) or
            assurance_body.get("schema") !=
                "scientific-successor-assurance-bundle-body@v1" or
            assurance_body.get("activation") != "release-candidate" or
            assurance_body.get("complete_support_accounting") is not True or
            assurance_body.get("released_authority") is not False or
            assurance_body.get("product_authority") is not False):
        raise ValueError("invalid context-support assurance boundary")
    _same_identity(
        _reference_identity(
            assurance_body["target_record"], "assurance target"),
        record, "assurance target")
    if assurance_body["target_record_kind"] != kind:
        raise ValueError("assurance changed its target record kind")
    if body["support_dependencies"] != record["payload"][
            "support_dependencies"]:
        raise ValueError("receipt changed the record support dependencies")
    return record


def _validate_candidate_admission_closure(
        relation_identity, subject_identity, relation_receipt,
        admission_manifest):
    receipt_identity = _typed_document(
        relation_receipt,
        "scientific-record-admission-receipt@v1-candidate",
        "receipt_id", _RECEIPT_PROFILE)
    _same_identity(
        _receipt_record(receipt_identity), relation_identity,
        "context relation admission")
    manifest_identity = _typed_document(
        admission_manifest,
        "scientific-record-admission-manifest@v1-candidate",
        "manifest_id", _MANIFEST_PROFILE)
    body = manifest_identity["payload"]
    required = {
        "schema", "activation", "runtime_contract", "lineage_status",
        "extends", "admission_receipts", "record_count",
        "record_kind_counts", "dependency_edge_index",
        "receipt_accounting_sha256", "dependency_accounting_sha256",
        "released_admission_established", "product_authority",
    }
    if (
            not isinstance(body, dict) or set(body) != required or
            body["schema"] != "scientific-record-admission-manifest-body@v1" or
            body["activation"] != "release-candidate" or
            body["lineage_status"] !=
                "single-revision-candidate-state-lineage-deferred" or
            body["extends"] != [] or
            body["released_admission_established"] is not False or
            body["product_authority"] is not False):
        raise ValueError("invalid context-support admission manifest")
    references = body["admission_receipts"]
    if (
            not isinstance(references, list) or
            references != sorted(references, key=CI.canonical_json) or
            len({CI.canonical_json(row) for row in references}) !=
                len(references)):
        raise ValueError("context-support admission receipts are not canonical")
    receipts = []
    records = {}
    kinds = {}
    for reference in references:
        receipt = _reference_identity(reference, "manifest receipt")
        record = _receipt_record(receipt)
        if record["id"] in records:
            raise ValueError("manifest gives one record multiple receipts")
        records[record["id"]] = record
        receipts.append(receipt)
        kind = _support_identity(record)
        kinds[kind] = kinds.get(kind, 0) + 1
    if receipt_identity["id"] not in {row["id"] for row in receipts}:
        raise ValueError("manifest omits the context-relation receipt")
    if relation_identity["id"] not in records or subject_identity["id"] not in records:
        raise ValueError("manifest is not closed over context support")
    _same_identity(
        records[relation_identity["id"]], relation_identity,
        "manifest relation record")
    _same_identity(
        records[subject_identity["id"]], subject_identity,
        "manifest subject record")

    def dependencies(record):
        return [
            ("support_dependency", _reference_identity(
                reference, "manifest support dependency"))
            for reference in record["payload"]["support_dependencies"]]

    edges = RECORD_ENGINE.build_dependency_edges(
        records, dependencies,
        edge_schema="scientific-record-dependency-edge@v1",
        dependency_field="dependency_record",
        dependent_field="dependent_record")
    RECORD_ENGINE.validate_acyclic(
        records, edges,
        dependency_field="dependency_record",
        dependent_field="dependent_record")
    counts = [
        {"record_kind": kind, "count": kinds[kind]}
        for kind in sorted(kinds)]
    if (
            body["record_count"] != len(records) or
            body["record_kind_counts"] != counts or
            body["dependency_edge_index"] != edges or
            body["receipt_accounting_sha256"] !=
                RECORD_ENGINE.accounting_sha256(references) or
            body["dependency_accounting_sha256"] !=
                RECORD_ENGINE.accounting_sha256(edges)):
        raise ValueError("context-support manifest accounting changed")
    relation_runtime = _reference_identity(
        relation_identity["payload"]["runtime_contract"],
        "relation runtime")
    subject_runtime = _reference_identity(
        subject_identity["payload"]["runtime_contract"], "subject runtime")
    receipt_runtime = _reference_identity(
        receipt_identity["payload"]["runtime_contract"], "receipt runtime")
    manifest_runtime = _reference_identity(
        body["runtime_contract"], "manifest runtime")
    for candidate in (subject_runtime, receipt_runtime, manifest_runtime):
        _same_identity(candidate, relation_runtime, "context-support runtime")
    return receipt_identity, manifest_identity


def _validate_context_support(
        context_relation_record, subject_record, equivalence_context,
        context_relation_admission_receipt, context_admission_manifest, *,
        logical_identity):
    relation_identity = _typed_document(
        context_relation_record,
        "scientific-artifact-relation-record@v1-candidate",
        "support_record_id", _RELATION_RECORD_PROFILE)
    subject_identity = _typed_document(
        subject_record,
        "scientific-subject-resolution-record@v1-candidate",
        "support_record_id", _SUBJECT_RECORD_PROFILE)
    if _support_identity(relation_identity) != (
            "scientific_artifact_relation_record"):
        raise ValueError("context relation has the wrong record kind")
    if _support_identity(subject_identity) != (
            "scientific_subject_resolution_record"):
        raise ValueError("context subject support has the wrong record kind")
    relation = relation_identity["payload"]
    if len(relation["support_dependencies"]) != 1:
        raise ValueError("context relation does not have exact subject support")
    _same_identity(
        _reference_identity(
            relation["support_dependencies"][0],
            "context subject-support dependency"),
        subject_identity, "context subject-support dependency")
    _validate_registered_identity(_CONTEXT_PROFILE, equivalence_context)
    _same_identity(
        _reference_identity(relation["artifact"], "equivalence context"),
        equivalence_context, "equivalence context")
    _same_identity(
        _reference_identity(relation["primary_artifact"], "context logical N"),
        logical_identity, "context logical N")
    based_ring_subject = _reference_identity(
        relation["subject"], "context based-ring subject")
    K2.validate_based_ring_identity(based_ring_subject)
    _same_identity(
        _reference_identity(
            subject_identity["payload"]["subject"],
            "subject-support based ring"),
        based_ring_subject, "subject-support based ring")
    receipt_identity, manifest_identity = (
        _validate_candidate_admission_closure(
            relation_identity, subject_identity,
            context_relation_admission_receipt,
            context_admission_manifest))
    return (
        relation_identity, subject_identity, based_ring_subject,
        receipt_identity, manifest_identity)


def _f_inputs(proposition_identity, logical_identity, based_ring_subject):
    F_ARTIFACT.validate_validity_proposition(proposition_identity)
    payload = proposition_identity["payload"]
    resolution = payload["semantic_identity_resolution"]
    if (
            payload["outcome"] != "PROVED_VALID" or
            payload["semantic_subject"] is not None or
            resolution != {
                "required": True,
                "computed": False,
                "genuine_multiplicity": False,
                "status":
                    "PENDING_CONTENT_BOUND_SCALAR_EQUIVALENCE_COMPONENT",
            }):
        if resolution.get("genuine_multiplicity") is True:
            raise ValueError(
                "genuine multiplicity remains unresolved equivalence@v2")
        raise ValueError(
            "context-bound F resolution requires proved-valid complete "
            "scalar data")
    logical_f = payload["logical_presentation"]
    _same_identity(
        logical_f["payload"]["n_logical_presentation"], logical_identity,
        "context-bound F logical N")
    _same_identity(
        payload["based_ring_semantic_parent"], based_ring_subject,
        "context-bound F based-ring parent")
    return logical_f


def _r_inputs(proposition_identity, logical_identity, based_ring_subject):
    R_ARTIFACT.validate_validity_proposition(proposition_identity)
    payload = proposition_identity["payload"]
    resolution = payload["semantic_identity_resolution"]
    if (
            payload["outcome"] != "PROVED_VALID" or
            payload["semantic_subject"] is not None or
            resolution != {
                "required": True,
                "computed": False,
                "genuine_multiplicity": False,
                "status":
                    "PENDING_CONTENT_BOUND_JOINT_FR_EQUIVALENCE_COMPONENT",
            }):
        if resolution.get("genuine_multiplicity") is True:
            raise ValueError(
                "genuine multiplicity remains unresolved equivalence@v2")
        raise ValueError(
            "context-bound joint F/R resolution requires proved-valid "
            "complete scalar data")
    logical_r = payload["logical_presentation"]
    logical_f = logical_r["payload"]["f_logical_presentation"]
    _same_identity(
        logical_f["payload"]["n_logical_presentation"], logical_identity,
        "context-bound R logical N")
    f_proposition = payload["f_validity_proposition"]
    _f_inputs(f_proposition, logical_identity, based_ring_subject)
    return logical_r, f_proposition


def _context_material(document):
    return {
        "canonical_payload": _copy_exact(document["canonical_payload"]),
        "selector": document["selector"],
        "canonical_to_source_labels": _copy_exact(
            document["canonical_to_source_labels"]),
        "automorphism_representation":
            document["automorphism_representation"],
        "canonical_label_image_permutations": _copy_exact(
            document["canonical_label_image_permutations"]),
    }


def _context_transport(equivalence_context, spec, source_labels):
    _validate_registered_identity(_CONTEXT_PROFILE, equivalence_context)
    payload = equivalence_context["payload"]
    required = {
        "canonical_payload", "selector", "canonical_to_source_labels",
        "automorphism_representation",
        "canonical_label_image_permutations",
    }
    if not required <= set(payload):
        raise ValueError("equivalence context omits orbit data")
    if (
            payload["selector"] != "legacy-exhaustive-primary@v1" or
            payload["automorphism_representation"] !=
                "complete-canonical-label-image-permutations@v1"):
        raise ValueError("equivalence context changed its orbit profile")
    tokens = spec["labels"]
    if len(source_labels) != len(tokens):
        raise ValueError("context transport changed based-ring rank")
    source_to_token = dict(zip(source_labels, tokens))
    pullback = payload["canonical_to_source_labels"]
    if (
            len(pullback) != len(source_labels) or
            set(pullback) != set(source_labels)):
        raise ValueError("equivalence context has an invalid source pullback")
    transported = {
        "schema": CONTEXT_INPUT_SCHEMA,
        "canonical_payload": _copy_exact(payload["canonical_payload"]),
        "selector": payload["selector"],
        "canonical_to_source_labels": [
            source_to_token[label] for label in pullback],
        "automorphism_representation":
            payload["automorphism_representation"],
        "canonical_label_image_permutations": _copy_exact(
            payload["canonical_label_image_permutations"]),
        "source_context_semantic_sha256": hashlib.sha256(
            CI.canonical_bytes(payload)).hexdigest(),
    }
    CI.canonical_bytes(transported)
    return transported


def _run_kernel(
        level, logical_identity, equivalence_context, *,
        julia_bin=None, julia_project=None):
    if level == "F":
        spec = F_SUBJECT._scalar_transport(logical_identity)
        source_labels = logical_identity["payload"]["basis_labels"]
    elif level == "R":
        spec = R_SUBJECT._scalar_transport(logical_identity)
        source_labels = logical_identity["payload"]["basis_labels"]
    else:
        raise ValueError("context-bound subject level must be F or R")
    context = _context_transport(
        equivalence_context, spec, source_labels)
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
            "context-bound F/R Julia runtime is unavailable")
    try:
        with tempfile.TemporaryDirectory() as temporary:
            spec_path = os.path.join(temporary, "subject.spec.json")
            context_path = os.path.join(temporary, "context.json")
            with open(spec_path, "wb") as handle:
                handle.write(CI.canonical_bytes(spec))
            with open(context_path, "wb") as handle:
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
            "context-bound F/R Julia process could not start") from exc
    if completed.returncode != 0:
        raise BASED_RING.ReleaseCandidateUnresolved(
            "context-bound F/R Julia replay did not complete; no verdict "
            "follows")
    try:
        kernel = CI.loads_exact_json(completed.stdout)
    except ValueError as exc:
        raise BASED_RING.ReleaseCandidateDisagreement(
            "context-bound F/R Julia result is not exact JSON") from exc
    return kernel, context


def _validate_common_kernel(kernel, level, context_input):
    expected_fields = _F_KERNEL_FIELDS if level == "F" else _R_KERNEL_FIELDS
    if not isinstance(kernel, dict) or set(kernel) != expected_fields:
        raise BASED_RING.ReleaseCandidateDisagreement(
            "context-bound F/R kernel emitted an invalid result shape")
    expected_source_digest = context_input["source_context_semantic_sha256"]
    expected_transport_digest = hashlib.sha256(CI.canonical_bytes(
        _context_material(context_input))).hexdigest()
    if (
            kernel["schema"] != KERNEL_SCHEMA or
            kernel["level"] != level or
            kernel["profile_outcome"] != "PROVED" or
            kernel["context_profile"] !=
                "admitted-based-ring-equivalence-context@candidate-v1" or
            kernel["source_context_semantic_sha256"] !=
                expected_source_digest or
            kernel["transported_context_semantic_sha256"] !=
                expected_transport_digest or
            kernel["context_reconstruction_completed"] is not True or
            kernel["complete_automorphism_action_consumed"] is not True or
            kernel["exhaustive_based_ring_reenumeration_performed"] is not
                False or
            kernel["semantic_orbit_identity_computed"] is not True or
            kernel["solution_family_exhaustion_computed"] is not False or
            kernel["solution_set_orbit_partition_computed"] is not False or
            kernel["global_braiding_enumeration_computed"] is not False or
            kernel["released_authority"] is not False or
            kernel["product_authority"] is not False):
        raise BASED_RING.ReleaseCandidateDisagreement(
            "context-bound F/R kernel crossed its scientific boundary")
    order = kernel["based_ring_automorphism_order"]
    canonical_order = context_input["canonical_payload"][
        "automorphism_order"]
    supplied_order = len(
        context_input["canonical_label_image_permutations"])
    if (
            not isinstance(order, int) or isinstance(order, bool) or
            order < 1 or order != canonical_order or order != supplied_order):
        raise BASED_RING.ReleaseCandidateDisagreement(
            "context-bound F/R automorphism accounting disagrees")


def _old_f_kernel(kernel):
    return {
        "schema": F_SUBJECT.KERNEL_SCHEMA,
        "profile_outcome": kernel["profile_outcome"],
        "equivalence_ruleset": kernel["equivalence_ruleset"],
        "canonicalization": kernel["canonicalization"],
        "gauge_signature_schema": kernel["gauge_signature_schema"],
        "complete_coordinate_universe":
            kernel["complete_coordinate_universe"],
        "scalar_coordinate_count": kernel["scalar_coordinate_count"],
        "based_ring_automorphism_order":
            kernel["based_ring_automorphism_order"],
        "semantic_subject": _copy_exact(kernel["semantic_subject"]),
        "released_authority": False,
        "product_authority": False,
    }


def _old_r_kernel(kernel):
    fields = {
        "profile_outcome", "equivalence_ruleset",
        "fusion_parent_equivalence_ruleset", "canonicalization",
        "gauge_signature_schema", "complete_f_coordinate_universe",
        "complete_r_coordinate_universe", "complete_joint_coordinate_universe",
        "scalar_f_coordinate_count", "scalar_r_coordinate_count",
        "joint_coordinate_count", "scalar_gauge_vertex_count",
        "f_character_lattice_rank", "joint_character_lattice_rank",
        "based_ring_automorphism_order", "fusion_semantic_parent",
        "semantic_subject", "semantic_orbit_identity_computed",
        "solution_family_exhaustion_computed",
        "solution_set_orbit_partition_computed",
        "global_braiding_enumeration_computed", "released_authority",
        "product_authority",
    }
    result = {field: _copy_exact(kernel[field]) for field in fields}
    result["schema"] = R_SUBJECT.KERNEL_SCHEMA
    return result


def _validate_f_kernel(kernel, proposition_identity, context_input):
    _validate_common_kernel(kernel, "F", context_input)
    return F_SUBJECT._validate_kernel(
        _old_f_kernel(kernel), proposition_identity)


def _validate_r_kernel(kernel, proposition_identity, context_input):
    _validate_common_kernel(kernel, "R", context_input)
    old = _old_r_kernel(kernel)
    f_proposition = proposition_identity["payload"][
        "f_validity_proposition"]
    fusion_resolution = R_SUBJECT._fusion_resolution_from_joint_kernel(
        old, f_proposition)
    fusion_parent = fusion_resolution["semantic_subject"]
    subject = R_SUBJECT._validate_kernel(
        old, proposition_identity, fusion_parent)
    return fusion_parent, subject


def _result_payload(
        level, scope, component_binding, proposition_identity,
        logical_presentation, subject_support_identity,
        relation_identity, relation_receipt_identity,
        admission_manifest_identity, equivalence_context, semantic_parent,
        fusion_context_result, kernel, semantic_subject):
    profile = F_RESOLUTION_PROFILE if level == "F" else R_RESOLUTION_PROFILE
    return {
        "schema": RESULT_BODY_SCHEMA,
        "authority": CANDIDATE_AUTHORITY,
        "resolution_profile": profile,
        "scope": scope,
        "level": level,
        "component_binding": _reference(component_binding),
        "validity_proposition": _reference(proposition_identity),
        "logical_presentation": _reference(logical_presentation),
        "based_ring_subject_support": _reference(subject_support_identity),
        "equivalence_context_relation": _reference(relation_identity),
        "context_relation_admission_receipt": _reference(
            relation_receipt_identity),
        "context_admission_manifest": _reference(
            admission_manifest_identity),
        "equivalence_context": _reference(equivalence_context),
        "semantic_parent": _reference(semantic_parent),
        "fusion_context_result": (
            None if fusion_context_result is None else
            _reference(fusion_context_result)),
        "kernel_receipt": _copy_exact(kernel),
        "semantic_subject": _reference(semantic_subject),
        "context_consumed": True,
        "complete_automorphism_action_consumed": True,
        "semantic_orbit_identity_computed": True,
        "solution_family_exhaustion_computed": False,
        "solution_set_orbit_partition_computed": False,
        "global_braiding_enumeration_computed": False,
        "released_authority": False,
        "product_authority": False,
    }


def _validate_existing_f_result(
        result, *, component_binding, proposition_identity,
        logical_presentation, subject_support_identity, relation_identity,
        relation_receipt_identity, admission_manifest_identity,
        equivalence_context, based_ring_subject, context_input,
        expected_fusion_parent):
    _validate_result_identity(result)
    payload = result["payload"]
    if not isinstance(payload, dict) or set(payload) != _RESULT_FIELDS:
        raise ValueError("invalid context-bound F result body")
    _validate_component_binding(component_binding, F_SCOPE)
    joins = (
        ("component_binding", component_binding),
        ("validity_proposition", proposition_identity),
        ("logical_presentation", logical_presentation),
        ("based_ring_subject_support", subject_support_identity),
        ("equivalence_context_relation", relation_identity),
        ("context_relation_admission_receipt", relation_receipt_identity),
        ("context_admission_manifest", admission_manifest_identity),
        ("equivalence_context", equivalence_context),
        ("semantic_parent", based_ring_subject),
    )
    for field, expected in joins:
        _same_identity(
            _reference_identity(payload[field], "F-result " + field),
            expected, "F-result " + field)
    if payload["fusion_context_result"] is not None:
        raise ValueError("F result acquired a fusion-result parent")
    subject = _validate_f_kernel(
        payload["kernel_receipt"], proposition_identity, context_input)
    _same_identity(subject, expected_fusion_parent, "joint-kernel F parent")
    _same_identity(
        _reference_identity(payload["semantic_subject"], "F result subject"),
        subject, "F result subject")
    expected_payload = _result_payload(
        "F", F_SCOPE, component_binding, proposition_identity,
        logical_presentation, subject_support_identity, relation_identity,
        relation_receipt_identity, admission_manifest_identity,
        equivalence_context, based_ring_subject, None,
        payload["kernel_receipt"], subject)
    expected = _mint_result(expected_payload)
    _same_identity(result, expected, "context-bound F result")
    return subject


def resolve_subject(
        proposition_identity, *, scope, component_binding,
        context_relation_record, subject_record, equivalence_context,
        context_relation_admission_receipt, context_admission_manifest,
        logical_identity,
        fusion_context_result=None, fusion_component_binding=None,
        julia_bin=None, julia_project=None):
    """Resolve one exact F or R subject from a validated admitted context.

    The caller-facing successor support validator must freshly validate the
    receipt and manifest before calling this component.  This pure component
    independently checks their exact typed identity, closed dependency graph,
    accounting, runtime joins, and candidate/no-authority boundary.
    """
    if scope not in (F_SCOPE, R_SCOPE):
        raise ValueError("context-bound subject component rejects this scope")
    _validate_component_binding(component_binding, scope)
    (
        relation_identity, subject_support_identity, based_ring_subject,
        relation_receipt_identity, admission_manifest_identity,
    ) = _validate_context_support(
        context_relation_record, subject_record, equivalence_context,
        context_relation_admission_receipt, context_admission_manifest,
        logical_identity=logical_identity)

    if scope == F_SCOPE:
        if fusion_context_result is not None or fusion_component_binding is not None:
            raise ValueError("F resolution received an R-only fusion result")
        logical = _f_inputs(
            proposition_identity, logical_identity, based_ring_subject)
        kernel, context_input = _run_kernel(
            "F", logical, equivalence_context,
            julia_bin=julia_bin, julia_project=julia_project)
        subject = _validate_f_kernel(
            kernel, proposition_identity, context_input)
        payload = _result_payload(
            "F", scope, component_binding, proposition_identity, logical,
            subject_support_identity, relation_identity,
            relation_receipt_identity, admission_manifest_identity,
            equivalence_context,
            based_ring_subject, None, kernel, subject)
        return _mint_result(payload)

    logical, f_proposition = _r_inputs(
        proposition_identity, logical_identity, based_ring_subject)
    if fusion_context_result is None or fusion_component_binding is None:
        raise ValueError(
            "joint F/R resolution requires its exact context-bound F result")
    _validate_component_binding(fusion_component_binding, F_SCOPE)
    kernel, context_input = _run_kernel(
        "R", logical, equivalence_context,
        julia_bin=julia_bin, julia_project=julia_project)
    fusion_parent, subject = _validate_r_kernel(
        kernel, proposition_identity, context_input)
    f_logical = logical["payload"]["f_logical_presentation"]
    _validate_existing_f_result(
        fusion_context_result,
        component_binding=fusion_component_binding,
        proposition_identity=f_proposition,
        logical_presentation=f_logical,
        subject_support_identity=subject_support_identity,
        relation_identity=relation_identity,
        relation_receipt_identity=relation_receipt_identity,
        admission_manifest_identity=admission_manifest_identity,
        equivalence_context=equivalence_context,
        based_ring_subject=based_ring_subject,
        context_input=context_input,
        expected_fusion_parent=fusion_parent)
    payload = _result_payload(
        "R", scope, component_binding, proposition_identity, logical,
        subject_support_identity, relation_identity,
        relation_receipt_identity, admission_manifest_identity,
        equivalence_context,
        fusion_parent, fusion_context_result, kernel, subject)
    return _mint_result(payload)


def validate_resolution_result(result, proposition_identity, **inputs):
    """Freshly replay one result under the identical explicit input closure."""
    _validate_result_identity(result)
    expected = resolve_subject(proposition_identity, **inputs)
    _same_identity(result, expected, "context-bound resolution result")
    if not CI.compare_identity_for_write(result, expected):
        raise ValueError("context-bound resolution result does not replay")
    return result
