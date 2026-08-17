"""Exact no-algebra C6 assurance join for causal A1 levels 1--4.

The primary qualification and the separately implemented local-validity replay
are different evidence paths.  Neither path alone is the composite assurance
used by later admission work.  This module accepts only their already-validated
process-local capabilities, then replays the complete byte/inventory and
structural evidence closures and proves, for every level and for both the F
and R propositions, that they concern the same exact subject.

The join evaluates no category algebra.  It does not compute C7, category
identity, equivalence, admission, release, current-view, writer, product,
family-census, or genesis propositions.  Its only positive output is a
candidate C6 assurance for each of the eight closed F/R propositions.
"""

import hashlib
import os

import canonical_identity as CI
import solver_verifier_causal_symmetry_a1_independent_c6 as INDEPENDENT
import solver_verifier_causal_symmetry_a1_independent_c6_runner as RUNNER
import solver_verifier_causal_symmetry_a1_primary_qualification as PRIMARY
import solver_verifier_contract as CONTRACT


SCHEMA = "scientific-causal-a1-c6-assurance-result@v1-candidate"
MEMBER_SCHEMA = "scientific-causal-a1-c6-assurance-member@v1-candidate"
SOURCE_CLOSURE_SCHEMA = (
    "scientific-causal-a1-c6-assurance-source-closure@v1-candidate")
IMPLEMENTATION_SCHEMA = (
    "scientific-causal-a1-c6-assurance-join-implementation@v1-candidate")
JOIN_CONTEXT_SCHEMA = (
    "scientific-causal-a1-c6-assurance-join-context@v1-candidate")

AUTHORITY = (
    "four_distinct_a1_subject_two_path_c6_assurance_candidate_"
    "no_c7_no_identity_no_admission_no_release")
MEMBER_AUTHORITY = (
    "one_a1_subject_exact_primary_independent_c6_join_"
    "no_category_or_product_authority")
SOURCE_CLOSURE_AUTHORITY = (
    "complete_process_local_source_execution_byte_inventory_"
    "no_scientific_verdict")
IMPLEMENTATION_AUTHORITY = (
    "exact_no_algebra_evidence_join_implementation_"
    "no_independent_math_no_release")
JOIN_CONTEXT_AUTHORITY = (
    "source_runtime_and_implementation_bound_c6_evidence_join_"
    "no_category_algebra_no_release")

RESULT_PREFIX = "causal-a1-c6-assurance-result-sha256-"
MEMBER_PREFIX = "causal-a1-c6-assurance-member-sha256-"
SOURCE_CLOSURE_PREFIX = "causal-a1-c6-source-closure-sha256-"
IMPLEMENTATION_PREFIX = "causal-a1-c6-join-implementation-sha256-"
JOIN_CONTEXT_PREFIX = "causal-a1-c6-join-context-sha256-"

RESULT_TAG = "autotqft-causal-a1-c6-assurance-result@v1"
MEMBER_TAG = "autotqft-causal-a1-c6-assurance-member@v1"
SOURCE_CLOSURE_TAG = "autotqft-causal-a1-c6-source-closure@v1"
IMPLEMENTATION_TAG = "autotqft-causal-a1-c6-join-implementation@v1"
JOIN_CONTEXT_TAG = "autotqft-causal-a1-c6-join-context@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_LEVELS = (1, 2, 3, 4)
_RANKS = (2, 3, 4, 5)

_COMPONENT_FILES = (
    "prototype/solver_verifier_causal_symmetry_a1_c6_assurance.py",
    "prototype/solver_verifier_contract.py",
    "prototype/canonical_identity.py",
)

_PROPOSITION_PROFILE = {
    "F": "fusion-category-validity@v1",
    "R": "braided-fusion-category-validity@v1",
}
_ASSURANCE_ROUTE_PROFILE = {
    "F": "symmetry-a1-two-path-c6-fusion-assurance@v1",
    "R": "symmetry-a1-two-path-c6-braided-assurance@v1",
}

_RESULT_TRUE_FIELDS = (
    "complete_primary_source_execution_closure_bound",
    "complete_independent_source_execution_closure_bound",
    "one_distinct_subject_per_level",
    "one_fusion_and_one_braided_assurance_per_level",
    "all_primary_local_validity_receipts_proved",
    "all_independent_local_validity_receipts_proved",
    "primary_independent_implementations_distinct",
    "exact_subject_receipt_runtime_implementation_join_established",
    "candidate_c6_assurance_established",
    "two_path_c6_assurance_established",
    "category_algebra_not_recomputed_by_join",
)

_MEMBER_TRUE_FIELDS = (
    "exact_primary_and_independent_subject_agreement",
    "primary_fusion_validity_proved",
    "primary_braided_validity_proved",
    "independent_fusion_validity_proved",
    "independent_braided_validity_proved",
    "primary_independent_implementations_distinct",
    "fusion_c6_assurance_established",
    "braided_c6_assurance_established",
    "braided_assurance_bound_to_same_member_fusion_assurance",
    "category_algebra_not_recomputed_by_join",
)

_FALSE_FIELDS = (
    "independent_c7_assurance_established",
    "category_identity_computed",
    "equivalence_computed",
    "construction_to_category_identity_membership_established",
    "admission_authority",
    "release_qualification_established",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "solution_family_exhaustion_computed",
    "symmetry_family_exhaustion_computed",
    "category_rank_census_authority",
    "external_union_authority",
    "genesis_authority",
    "scientific_authority",
)


class CausalA1C6AssuranceRejected(ValueError):
    """The exact primary/independent A1 C6 join failed closed."""


_EXECUTION_FACTORY_TOKEN = object()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(value):
    raw = value if isinstance(value, bytes) else CI.canonical_bytes(value)
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256([tag, body])


def _validate_reference(reference, schema, label, *, media_type=None):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1C6AssuranceRejected(
            label + " is not an exact artifact reference") from exc
    allowed = {schema} if isinstance(schema, str) else set(schema)
    if reference["artifact_schema"] not in allowed:
        raise CausalA1C6AssuranceRejected(label + " changed profile")
    if media_type is not None and reference["media_type"] != media_type:
        raise CausalA1C6AssuranceRejected(label + " changed media type")
    return reference


def _reference_matches_raw(reference, raw, label):
    _validate_reference(
        reference, reference["artifact_schema"], label,
        media_type=reference["media_type"])
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1C6AssuranceRejected(
            label + " cannot be rebound to exact bytes") from exc
    if expected != reference:
        raise CausalA1C6AssuranceRejected(
            label + " bytes differ from their exact reference")
    return raw


def _put_artifact(store, reference, raw):
    _reference_matches_raw(reference, raw, "A1 C6 assurance artifact")
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise CI.IdentityCollisionError(
            "A1 C6 assurance artifact address has unequal bytes")
    store[reference["artifact_id"]] = raw


def _put_raw(store, artifact_id, raw):
    if not isinstance(raw, bytes):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 assurance source artifact is not bytes")
    prior = store.get(artifact_id)
    if prior is not None and prior != raw:
        raise CI.IdentityCollisionError(
            "A1 C6 source artifact address has unequal bytes")
    store[artifact_id] = raw


def _document_from_store(store, reference, schema, label):
    _validate_reference(reference, schema, label)
    try:
        raw = store[reference["artifact_id"]]
    except KeyError as exc:
        raise CausalA1C6AssuranceRejected(label + " is absent") from exc
    _reference_matches_raw(reference, raw, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise CausalA1C6AssuranceRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CausalA1C6AssuranceRejected(
            label + " is not canonical exact JSON")
    return document


def _raw_from_store(store, reference, label):
    _validate_reference(reference, reference["artifact_schema"], label)
    try:
        raw = store[reference["artifact_id"]]
    except KeyError as exc:
        raise CausalA1C6AssuranceRejected(label + " is absent") from exc
    return _reference_matches_raw(reference, raw, label)


def _result_reference(document):
    exact = validate_result(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(exact["result_id"], SCHEMA, raw)


def result_reference(document):
    return _result_reference(document)


def _member_reference(document):
    exact = validate_member(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(
        exact["assurance_member_id"], MEMBER_SCHEMA, raw)


def _source_closure_reference(document):
    exact = validate_source_closure(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(
        exact["closure_id"], SOURCE_CLOSURE_SCHEMA, raw)


def _implementation_reference(document):
    exact = validate_implementation(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(
        exact["implementation_id"], IMPLEMENTATION_SCHEMA, raw)


def _join_context_reference(document):
    exact = validate_join_context(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(
        exact["context_id"], JOIN_CONTEXT_SCHEMA, raw)


def _component_reference(relative, raw):
    artifact_id = "causal-a1-c6-join-component-sha256-" + _sha256([
        "autotqft-causal-a1-c6-join-component@v1", relative, _sha256(raw),
    ])
    return CONTRACT.artifact_reference(
        artifact_id, "python-source@v1", raw, media_type="text/plain")


def _implementation_snapshot():
    rows = []
    sources = {}
    for relative in _COMPONENT_FILES:
        path = os.path.join(_REPO, relative)
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise CausalA1C6AssuranceRejected(
                "A1 C6 join component is unavailable: " + relative) from exc
        sources[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile": "a1-exact-c6-evidence-join@v1",
        "components": rows,
        "exact_reference_and_byte_validation_performed": True,
        "primary_and_independent_receipt_bindings_replayed": True,
        "complete_source_execution_inventories_required": True,
        "category_algebra_recomputed": False,
        "pentagon_recomputed": False,
        "hexagon_recomputed": False,
        "c7_computed": False,
        "complete_transitive_python_closure_claimed": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": IMPLEMENTATION_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "implementation_id": _content_id(
            IMPLEMENTATION_PREFIX, IMPLEMENTATION_TAG, body),
        "body": body,
    }
    validate_implementation(document)
    raw = CI.canonical_bytes(document)
    return (
        document, raw, _implementation_reference(document), sources)


def validate_implementation(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalA1C6AssuranceRejected(
            "A1 C6 join implementation is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "implementation_id", "body"} or
            exact["schema"] != IMPLEMENTATION_SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict)):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 join implementation envelope changed")
    body = exact["body"]
    required = {
        "authority", "implementation_profile", "components",
        "exact_reference_and_byte_validation_performed",
        "primary_and_independent_receipt_bindings_replayed",
        "complete_source_execution_inventories_required",
        "category_algebra_recomputed", "pentagon_recomputed",
        "hexagon_recomputed", "c7_computed",
        "complete_transitive_python_closure_claimed",
        "admission_authority", "release_authority", "writer_authority",
        "product_authority",
    }
    rows = body.get("components")
    if (
            set(body) != required or
            body["authority"] != IMPLEMENTATION_AUTHORITY or
            body["implementation_profile"] !=
                "a1-exact-c6-evidence-join@v1" or
            not isinstance(rows, list) or
            [row.get("logical_name") for row in rows
             if isinstance(row, dict)] != sorted(_COMPONENT_FILES) or
            any(not isinstance(row, dict) or
                set(row) != {"logical_name", "artifact"} for row in rows) or
            any(body[field] is not True for field in (
                "exact_reference_and_byte_validation_performed",
                "primary_and_independent_receipt_bindings_replayed",
                "complete_source_execution_inventories_required")) or
            any(body[field] is not False for field in (
                "category_algebra_recomputed", "pentagon_recomputed",
                "hexagon_recomputed", "c7_computed",
                "complete_transitive_python_closure_claimed",
                "admission_authority", "release_authority",
                "writer_authority", "product_authority"))):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 join implementation changed its boundary")
    for row in rows:
        _validate_reference(
            row["artifact"], "python-source@v1",
            "A1 C6 join implementation component", media_type="text/plain")
    if exact["implementation_id"] != _content_id(
            IMPLEMENTATION_PREFIX, IMPLEMENTATION_TAG, body):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 join implementation address changed")
    return exact


def _source_closure(source_role, source_result, execution):
    rows = []
    for artifact_id in execution.artifact_ids:
        raw = execution.artifact_bytes(artifact_id)
        rows.append({
            "artifact_id": artifact_id,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        })
    rows.sort(key=lambda row: row["artifact_id"])
    body = {
        "authority": SOURCE_CLOSURE_AUTHORITY,
        "source_role": source_role,
        "source_result": _copy_exact(source_result),
        "artifact_count": len(rows),
        "artifacts": rows,
        "complete_process_local_source_artifact_inventory_bound": True,
        "source_result_exact_bytes_included": True,
        "scientific_verdict_granted": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": SOURCE_CLOSURE_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "closure_id": _content_id(
            SOURCE_CLOSURE_PREFIX, SOURCE_CLOSURE_TAG, body),
        "body": body,
    }
    return validate_source_closure(document)


def validate_source_closure(document, *, source_role=None):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalA1C6AssuranceRejected(
            "A1 C6 source closure is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or set(exact) != {
                "schema", "canonicalizer", "digest_algorithm", "closure_id",
                "body"} or
            exact["schema"] != SOURCE_CLOSURE_SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict)):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 source closure envelope changed")
    body = exact["body"]
    required = {
        "authority", "source_role", "source_result", "artifact_count",
        "artifacts",
        "complete_process_local_source_artifact_inventory_bound",
        "source_result_exact_bytes_included", "scientific_verdict_granted",
        "admission_authority", "release_authority", "writer_authority",
        "product_authority",
    }
    role_schemas = {
        "primary_qualification": PRIMARY.SCHEMA,
        "independent_c6": INDEPENDENT.SCHEMA,
    }
    role = body.get("source_role")
    rows = body.get("artifacts")
    if (
            set(body) != required or
            body["authority"] != SOURCE_CLOSURE_AUTHORITY or
            role not in role_schemas or
            (source_role is not None and role != source_role) or
            not isinstance(rows, list) or not rows or
            rows != sorted(rows, key=lambda row: row["artifact_id"]) or
            any(not isinstance(row, dict) or set(row) != {
                "artifact_id", "byte_count", "sha256"} for row in rows) or
            any(not isinstance(row["artifact_id"], str) or
                not row["artifact_id"] or
                not isinstance(row["byte_count"], int) or
                isinstance(row["byte_count"], bool) or
                row["byte_count"] < 0 or
                not isinstance(row["sha256"], str) or
                len(row["sha256"]) != 64 for row in rows) or
            len({row["artifact_id"] for row in rows}) != len(rows) or
            body["artifact_count"] != len(rows) or
            body["complete_process_local_source_artifact_inventory_bound"]
                is not True or
            body["source_result_exact_bytes_included"] is not True or
            any(body[field] is not False for field in (
                "scientific_verdict_granted", "admission_authority",
                "release_authority", "writer_authority",
                "product_authority"))):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 source closure changed its exact inventory boundary")
    _validate_reference(
        body["source_result"], role_schemas[role],
        "A1 C6 source closure result")
    if body["source_result"]["artifact_id"] not in {
            row["artifact_id"] for row in rows}:
        raise CausalA1C6AssuranceRejected(
            "A1 C6 source closure omitted its source result bytes")
    if exact["closure_id"] != _content_id(
            SOURCE_CLOSURE_PREFIX, SOURCE_CLOSURE_TAG, body):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 source closure address changed")
    return exact


def _validate_inventory_bytes(closure, source_ids, store, label):
    rows = closure["body"]["artifacts"]
    expected_ids = {row["artifact_id"] for row in rows}
    if set(source_ids) != expected_ids:
        raise CausalA1C6AssuranceRejected(
            label + " source artifact inventory is partial or expanded")
    for row in rows:
        try:
            raw = store[row["artifact_id"]]
        except KeyError as exc:
            raise CausalA1C6AssuranceRejected(
                label + " source artifact bytes are absent") from exc
        if len(raw) != row["byte_count"] or _sha256(raw) != row["sha256"]:
            raise CausalA1C6AssuranceRejected(
                label + " source artifact bytes changed")


def _join_context(
        primary_runtime, independent_runtime, primary_closure,
        independent_closure, implementation, component_closure):
    body = {
        "authority": JOIN_CONTEXT_AUTHORITY,
        "source_primary_qualification_runtime": _copy_exact(primary_runtime),
        "source_independent_c6_runtime": _copy_exact(independent_runtime),
        "source_primary_execution_closure": _copy_exact(primary_closure),
        "source_independent_execution_closure": _copy_exact(
            independent_closure),
        "join_implementation": _copy_exact(implementation),
        "join_component_closure": _copy_exact(component_closure),
        "per_receipt_runtime_bindings_required": True,
        "complete_source_execution_inventories_required": True,
        "caller_selected_callbacks": False,
        "category_algebra_recomputed": False,
        "independent_replay_recomputed": False,
        "c7_computed": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": JOIN_CONTEXT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "context_id": _content_id(
            JOIN_CONTEXT_PREFIX, JOIN_CONTEXT_TAG, body),
        "body": body,
    }
    return validate_join_context(document)


def validate_join_context(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalA1C6AssuranceRejected(
            "A1 C6 join context is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or set(exact) != {
                "schema", "canonicalizer", "digest_algorithm", "context_id",
                "body"} or
            exact["schema"] != JOIN_CONTEXT_SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict)):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 join context envelope changed")
    body = exact["body"]
    required = {
        "authority", "source_primary_qualification_runtime",
        "source_independent_c6_runtime", "source_primary_execution_closure",
        "source_independent_execution_closure", "join_implementation",
        "join_component_closure", "per_receipt_runtime_bindings_required",
        "complete_source_execution_inventories_required",
        "caller_selected_callbacks", "category_algebra_recomputed",
        "independent_replay_recomputed", "c7_computed",
        "admission_authority", "release_authority", "writer_authority",
        "product_authority",
    }
    if (
            set(body) != required or
            body["authority"] != JOIN_CONTEXT_AUTHORITY or
            any(body[field] is not True for field in (
                "per_receipt_runtime_bindings_required",
                "complete_source_execution_inventories_required")) or
            any(body[field] is not False for field in (
                "caller_selected_callbacks", "category_algebra_recomputed",
                "independent_replay_recomputed", "c7_computed",
                "admission_authority", "release_authority",
                "writer_authority", "product_authority"))):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 join context crossed its evidence-only boundary")
    for field, schema in (
            ("source_primary_qualification_runtime", PRIMARY.RUNTIME.SCHEMA),
            ("source_independent_c6_runtime", RUNNER.RUNTIME.SCHEMA),
            ("source_primary_execution_closure", SOURCE_CLOSURE_SCHEMA),
            ("source_independent_execution_closure", SOURCE_CLOSURE_SCHEMA),
            ("join_implementation", IMPLEMENTATION_SCHEMA)):
        _validate_reference(body[field], schema, "A1 C6 context " + field)
    closure = body["join_component_closure"]
    if (
            not isinstance(closure, list) or not closure or
            closure != sorted(
                closure, key=lambda reference: reference["artifact_id"]) or
            len({reference["artifact_id"] for reference in closure}) !=
                len(closure)):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 join component closure is incomplete or noncanonical")
    for reference in closure:
        _validate_reference(
            reference, "python-source@v1",
            "A1 C6 join component closure", media_type="text/plain")
    if exact["context_id"] != _content_id(
            JOIN_CONTEXT_PREFIX, JOIN_CONTEXT_TAG, body):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 join context address changed")
    return exact


def _assurance_plan():
    return [
        {
            "predicate_id": "exact_evidence_binding",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": "exact-primary-independent-evidence-binding@v1",
        },
        {
            "predicate_id": "two_path_local_validity_join",
            "cost_class": "C6_independent_replay",
            "depends_on": ["exact_evidence_binding"],
            "proposition": "two-path-local-validity-assurance@v1",
        },
    ]


def _assurance_document(
        level, subject, primary_receipt, independent_receipt,
        primary_implementation, independent_implementation,
        primary_runtime, independent_runtime, primary_qualification,
        independent_qualification, primary_closure, independent_closure,
        join_implementation, join_context, component_closure,
        *, fusion_assurance=None):
    if level not in {"F", "R"}:
        raise CausalA1C6AssuranceRejected(
            "A1 C6 assurance received an unknown category level")
    if level == "F" and fusion_assurance is not None:
        raise CausalA1C6AssuranceRejected(
            "A1 fusion assurance acquired a fusion parent")
    if level == "R":
        _validate_reference(
            fusion_assurance, CONTRACT.RECEIPT_SCHEMA,
            "A1 braided C6 fusion-parent assurance")
    contract_evidence = [
        subject, primary_receipt, independent_receipt,
        primary_implementation, independent_implementation,
        primary_runtime, independent_runtime, primary_qualification,
        independent_qualification, primary_closure, independent_closure,
        join_implementation, join_context,
    ]
    if fusion_assurance is not None:
        contract_evidence.append(fusion_assurance)
    contract_evidence = sorted(
        contract_evidence, key=lambda reference: reference["artifact_id"])
    if len({reference["artifact_id"] for reference in contract_evidence}) != (
            len(contract_evidence)):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 assurance evidence roles collapsed to one artifact")
    replay_evidence = sorted(
        [primary_receipt, independent_receipt] +
        ([] if fusion_assurance is None else [fusion_assurance]),
        key=lambda reference: reference["artifact_id"])
    trace = [
        {
            "predicate_id": "exact_evidence_binding",
            "outcome": "PROVED",
            "evidence_artifacts": contract_evidence,
        },
        {
            "predicate_id": "two_path_local_validity_join",
            "outcome": "PROVED",
            "evidence_artifacts": replay_evidence,
        },
    ]
    return CONTRACT.build_assurance_composite_receipt(
        subject=subject,
        proposition_profile=_PROPOSITION_PROFILE[level],
        verification_route_profile=_ASSURANCE_ROUTE_PROFILE[level],
        runtime_contract=join_context,
        implementation=join_implementation,
        component_closure=component_closure,
        parent_receipt_ids=sorted([
            primary_receipt["artifact_id"],
            independent_receipt["artifact_id"],
        ]),
        parent_implementation_ids=sorted([
            primary_implementation["artifact_id"],
            independent_implementation["artifact_id"],
        ]),
        predicate_plan=_assurance_plan(), execution_trace=trace,
        outcome="PROVED")


def _path_fields(level):
    return {
        "category_level", "subject", "primary_receipt",
        "independent_receipt", "primary_implementation",
        "independent_implementation", "primary_runtime",
        "independent_runtime", "assurance_receipt",
        "fusion_parent_assurance",
    }


def _validate_path_shape(path, level):
    if (
            not isinstance(path, dict) or set(path) != _path_fields(level) or
            path.get("category_level") != level):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 member " + level + " path changed shape")
    for field, schema in (
            ("subject", "complete-exact-nf-presentation@v1" if level == "F"
             else "complete-exact-nfr-presentation@v1"),
            ("primary_receipt", CONTRACT.RECEIPT_SCHEMA),
            ("independent_receipt", CONTRACT.RECEIPT_SCHEMA),
            ("primary_implementation", {
                PRIMARY.LOCAL.IMPLEMENTATION_SCHEMA,
            }),
            ("independent_implementation", RUNNER.IMPLEMENTATION_SCHEMA),
            ("primary_runtime", PRIMARY.RUNTIME.SCHEMA),
            ("independent_runtime", RUNNER.RUNTIME.SCHEMA),
            ("assurance_receipt", CONTRACT.RECEIPT_SCHEMA)):
        _validate_reference(path[field], schema, "A1 C6 path " + field)
    if level == "F":
        if path["fusion_parent_assurance"] is not None:
            raise CausalA1C6AssuranceRejected(
                "A1 F C6 path acquired a fusion assurance parent")
    else:
        _validate_reference(
            path["fusion_parent_assurance"], CONTRACT.RECEIPT_SCHEMA,
            "A1 R C6 fusion assurance parent")
    return path


def validate_member(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalA1C6AssuranceRejected(
            "A1 C6 assurance member is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "assurance_member_id", "body"} or
            exact["schema"] != MEMBER_SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict)):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 assurance member envelope changed")
    body = exact["body"]
    required = {
        "activation", "authority", "source_lane", "level", "rank",
        "source_primary_qualification", "source_independent_qualification",
        "based_ring_identity", "physical_presentation", "fusion_projection",
        "logical_n", "logical_f", "logical_r", "fusion_path",
        "braided_path", *_MEMBER_TRUE_FIELDS, *_FALSE_FIELDS,
    }
    if (
            set(body) != required or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != MEMBER_AUTHORITY or
            body["source_lane"] != "symmetry_coordinates" or
            body["level"] not in _LEVELS or
            body["rank"] != body["level"] + 1 or
            any(body[field] is not True for field in _MEMBER_TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 assurance member crossed its candidate boundary")
    for field, schema in (
            ("source_primary_qualification", PRIMARY.QUALIFICATION_SCHEMA),
            ("source_independent_qualification", INDEPENDENT.MEMBER_SCHEMA),
            ("based_ring_identity", "canonical-identity@v1"),
            ("physical_presentation", "complete-exact-nfr-presentation@v1"),
            ("fusion_projection", "complete-exact-nf-presentation@v1"),
            ("logical_n", "atlas-n-logical-coordinate-presentation@v2"),
            ("logical_f", "atlas-f-logical-coordinate-presentation@v1"),
            ("logical_r", "atlas-r-logical-coordinate-presentation@v1")):
        _validate_reference(body[field], schema, "A1 C6 member " + field)
    f_path = _validate_path_shape(body["fusion_path"], "F")
    r_path = _validate_path_shape(body["braided_path"], "R")
    if (
            f_path["subject"] != body["fusion_projection"] or
            r_path["subject"] != body["physical_presentation"] or
            r_path["fusion_parent_assurance"] !=
                f_path["assurance_receipt"]):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 member crossed its exact F/R subject or assurance parent")
    if exact["assurance_member_id"] != _content_id(
            MEMBER_PREFIX, MEMBER_TAG, body):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 assurance member address changed")
    return exact


def validate_result(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalA1C6AssuranceRejected(
            "A1 C6 assurance result is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or set(exact) != {
                "schema", "canonicalizer", "digest_algorithm", "result_id",
                "body"} or
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict)):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 assurance result envelope changed")
    body = exact["body"]
    required = {
        "activation", "authority", "source_lane",
        "source_primary_qualification", "source_independent_c6",
        "source_primary_execution_closure",
        "source_independent_execution_closure", "join_implementation",
        "join_context", "levels", "ranks", "member_count",
        "assurance_count", "members", *_RESULT_TRUE_FIELDS, *_FALSE_FIELDS,
    }
    rows = body.get("members")
    row_fields = {
        "level", "rank", "based_ring_identity", "physical_presentation",
        "fusion_projection", "source_primary_qualification",
        "source_independent_qualification", "fusion_assurance",
        "braided_assurance", "assurance_member",
    }
    if (
            set(body) != required or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["source_lane"] != "symmetry_coordinates" or
            body["levels"] != list(_LEVELS) or
            body["ranks"] != list(_RANKS) or
            body["member_count"] != len(_LEVELS) or
            body["assurance_count"] != 2 * len(_LEVELS) or
            not isinstance(rows, list) or len(rows) != len(_LEVELS) or
            [row.get("level") for row in rows
             if isinstance(row, dict)] != list(_LEVELS) or
            [row.get("rank") for row in rows
             if isinstance(row, dict)] != list(_RANKS) or
            any(not isinstance(row, dict) or set(row) != row_fields
                for row in rows) or
            any(body[field] is not True for field in _RESULT_TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 assurance result changed its finite candidate scope")
    for field, schema in (
            ("source_primary_qualification", PRIMARY.SCHEMA),
            ("source_independent_c6", INDEPENDENT.SCHEMA),
            ("source_primary_execution_closure", SOURCE_CLOSURE_SCHEMA),
            ("source_independent_execution_closure", SOURCE_CLOSURE_SCHEMA),
            ("join_implementation", IMPLEMENTATION_SCHEMA),
            ("join_context", JOIN_CONTEXT_SCHEMA)):
        _validate_reference(body[field], schema, "A1 C6 result " + field)
    based_rings = set()
    f_subjects = set()
    r_subjects = set()
    assurances = set()
    members = set()
    for row in rows:
        for field, schema in (
                ("based_ring_identity", "canonical-identity@v1"),
                ("physical_presentation",
                 "complete-exact-nfr-presentation@v1"),
                ("fusion_projection", "complete-exact-nf-presentation@v1"),
                ("source_primary_qualification",
                 PRIMARY.QUALIFICATION_SCHEMA),
                ("source_independent_qualification",
                 INDEPENDENT.MEMBER_SCHEMA),
                ("fusion_assurance", CONTRACT.RECEIPT_SCHEMA),
                ("braided_assurance", CONTRACT.RECEIPT_SCHEMA),
                ("assurance_member", MEMBER_SCHEMA)):
            _validate_reference(row[field], schema, "A1 C6 result " + field)
        based_rings.add(row["based_ring_identity"]["artifact_id"])
        f_subjects.add(row["fusion_projection"]["artifact_id"])
        r_subjects.add(row["physical_presentation"]["artifact_id"])
        assurances.update({
            row["fusion_assurance"]["artifact_id"],
            row["braided_assurance"]["artifact_id"],
        })
        members.add(row["assurance_member"]["artifact_id"])
    if any(len(values) != len(_LEVELS) for values in (
            based_rings, f_subjects, r_subjects, members)) or (
            len(assurances) != 2 * len(_LEVELS)):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 assurance collapsed or repeated distinct subjects")
    if exact["result_id"] != _content_id(
            RESULT_PREFIX, RESULT_TAG, body):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 assurance result address changed")
    return exact


def _validate_receipt_path(
        store, path, level, primary_qualification,
        independent_qualification, primary_closure, independent_closure,
        join_implementation, join_context, component_closure,
        independent_component_closure,
        *, primary_fusion_receipt=None, independent_fusion_receipt=None,
        fusion_assurance=None):
    _validate_path_shape(path, level)
    primary = _document_from_store(
        store, path["primary_receipt"], CONTRACT.RECEIPT_SCHEMA,
        "A1 C6 primary " + level + " receipt")
    independent = _document_from_store(
        store, path["independent_receipt"], CONTRACT.RECEIPT_SCHEMA,
        "A1 C6 independent " + level + " receipt")
    assurance = _document_from_store(
        store, path["assurance_receipt"], CONTRACT.RECEIPT_SCHEMA,
        "A1 C6 composite " + level + " receipt")
    try:
        CONTRACT.validate_verification_receipt(primary)
        CONTRACT.validate_verification_receipt(independent)
        CONTRACT.validate_verification_receipt(assurance)
    except Exception as exc:
        raise CausalA1C6AssuranceRejected(
            "A1 C6 " + level + " receipt failed exact validation") from exc
    primary_body = primary["body"]
    independent_body = independent["body"]
    primary_role = "primary_exact" if level == "F" else "dependent_exact"
    if (
            primary_body["verifier_role"] != primary_role or
            primary_body["verification_scope"] !=
                "one_closed_presentation" or
            primary_body["subject"] != path["subject"] or
            primary_body["proposition_profile"] !=
                _PROPOSITION_PROFILE[level] or
            primary_body["outcome"] != "PROVED" or
            primary_body["implementation"] != path[
                "primary_implementation"] or
            primary_body["runtime_contract"] != path["primary_runtime"]):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 primary " + level + " path changed proposition or binding")
    if level == "F":
        if primary_body["parent_receipt_ids"]:
            raise CausalA1C6AssuranceRejected(
                "A1 C6 primary F receipt acquired a parent")
    elif (
            primary_fusion_receipt is None or
            primary_body["parent_receipt_ids"] != [
                primary_fusion_receipt["artifact_id"]]):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 primary R receipt changed its same-member F parent")
    if (
            independent_body["verifier_role"] !=
                "independent_exact_replay" or
            independent_body["verification_scope"] !=
                "one_closed_presentation" or
            independent_body["subject"] != path["subject"] or
            independent_body["proposition_profile"] !=
                _PROPOSITION_PROFILE[level] or
            independent_body["outcome"] != "PROVED" or
            independent_body["implementation"] != path[
                "independent_implementation"] or
            independent_body["runtime_contract"] != path[
                "independent_runtime"] or
            independent_body["component_closure"] !=
                independent_component_closure or
            independent_body["parent_receipt_ids"] != [
                primary["receipt_id"]] or
            independent_body["parent_implementation_ids"] != [
                primary_body["implementation"]["artifact_id"]] or
            independent_body["fresh_process"] is not True or
            independent_body["independent_from_parent"] is not True or
            independent_body["implementation"] == primary_body[
                "implementation"]):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 independent " + level +
            " path changed subject, parent, runtime, or implementation")
    if level == "R":
        if independent_fusion_receipt is None:
            raise CausalA1C6AssuranceRejected(
                "A1 C6 independent R path lacks its same-member F receipt")
        trace_references = {
            reference["artifact_id"]
            for trace in independent_body["execution_trace"]
            for reference in trace["evidence_artifacts"]
        }
        if independent_fusion_receipt["artifact_id"] not in trace_references:
            raise CausalA1C6AssuranceRejected(
                "A1 C6 independent R path changed its same-member F evidence")
    for trace in independent_body["execution_trace"]:
        for reference in trace["evidence_artifacts"]:
            _raw_from_store(
                store, reference,
                "A1 C6 independent " + level + " trace evidence")
    for reference in independent_body["component_closure"]:
        _raw_from_store(
            store, reference,
            "A1 C6 independent " + level + " component")
    for reference, label in (
            (path["primary_implementation"], "primary implementation"),
            (path["independent_implementation"],
             "independent implementation"),
            (path["primary_runtime"], "primary runtime"),
            (path["independent_runtime"], "independent runtime")):
        _raw_from_store(store, reference, "A1 C6 " + label)
    expected = _assurance_document(
        level, path["subject"], path["primary_receipt"],
        path["independent_receipt"], path["primary_implementation"],
        path["independent_implementation"], path["primary_runtime"],
        path["independent_runtime"], primary_qualification,
        independent_qualification, primary_closure, independent_closure,
        join_implementation, join_context, component_closure,
        fusion_assurance=fusion_assurance)
    if assurance != expected or path["assurance_receipt"] != (
            CONTRACT.document_reference(expected)):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 " + level + " assurance changed its exact evidence join")
    return assurance


def _source_stores(primary_execution, independent_execution):
    if not isinstance(
            primary_execution, PRIMARY.CausalA1PrimaryQualificationExecution):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 join requires a fresh primary qualification execution")
    if not isinstance(
            independent_execution,
            INDEPENDENT.CausalA1IndependentC6Execution):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 join requires a fresh independent C6 execution")
    primary_store = {
        artifact_id: primary_execution.artifact_bytes(artifact_id)
        for artifact_id in primary_execution.artifact_ids}
    independent_store = {
        artifact_id: independent_execution.artifact_bytes(artifact_id)
        for artifact_id in independent_execution.artifact_ids}
    # Both inputs are immutable, process-local capabilities whose factories
    # already performed their complete mathematical validation.  The join
    # snapshots their bytes; it must not obtain a second C1/C4/C5 execution by
    # calling either source execution's mathematical closure validator again.
    return primary_store, independent_store


def _validate_primary_source_structure(primary, store):
    """Replay primary bytes, runtimes and selected code without algebra."""
    try:
        exact = PRIMARY.validate_result(primary)
        body = exact["body"]
        implementation = PRIMARY._validate_implementation(
            _document_from_store(
                store, body["primary_qualification_implementation"],
                PRIMARY.IMPLEMENTATION_SCHEMA,
                "A1 C6 primary qualification implementation"))
        for row in implementation["body"]["components"]:
            raw = _raw_from_store(
                store, row["artifact"],
                "A1 C6 primary qualification component")
            if row["artifact"] != PRIMARY._component_reference(
                    row["logical_name"], raw):
                raise CausalA1C6AssuranceRejected(
                    "A1 C6 primary component changed logical-name binding")
        PRIMARY._validate_recorded_runtime(
            store, body["primary_qualification_runtime"],
            "candidate_equivalence_fresh_replay_process",
            "A1 C6 primary qualification runtime")
    except Exception as exc:
        if isinstance(exc, CausalA1C6AssuranceRejected):
            raise
        raise CausalA1C6AssuranceRejected(
            "A1 C6 primary structural closure is invalid") from exc
    return exact


def _validate_independent_source_structure(independent, store):
    """Replay independent bytes, runtime and recorded kernel without algebra."""
    try:
        exact = INDEPENDENT.validate_result(independent)
        body = exact["body"]
        INDEPENDENT._validate_input_manifest(
            _document_from_store(
                store, body["input_manifest"], INDEPENDENT.INPUT_SCHEMA,
                "A1 C6 independent input manifest"),
            body)
        implementation = _document_from_store(
            store, body["implementation"], RUNNER.IMPLEMENTATION_SCHEMA,
            "A1 C6 independent implementation")
        component_closure = INDEPENDENT._validate_independent_implementation(
            implementation, store)
        runtime = _document_from_store(
            store, body["runtime_contract"], RUNNER.RUNTIME.SCHEMA,
            "A1 C6 independent runtime")
        RUNNER.RUNTIME.validate_recorded(runtime, repo=RUNNER._REPO)
        kernel_input = _document_from_store(
            store, body["kernel_input"], RUNNER.KERNEL_INPUT_SCHEMA,
            "A1 C6 independent kernel input")
        kernel = _document_from_store(
            store, body["kernel_result"], RUNNER.KERNEL_OUTPUT_SCHEMA,
            "A1 C6 independent kernel result")
        RUNNER.validate_kernel_output(kernel, kernel_input)
    except Exception as exc:
        if isinstance(exc, CausalA1C6AssuranceRejected):
            raise
        raise CausalA1C6AssuranceRejected(
            "A1 C6 independent structural closure is invalid") from exc
    return exact, component_closure


def _merge_stores(*stores):
    merged = {}
    for store in stores:
        for artifact_id, raw in store.items():
            _put_raw(merged, artifact_id, raw)
    return merged


def _member_document(body):
    document = {
        "schema": MEMBER_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "assurance_member_id": _content_id(MEMBER_PREFIX, MEMBER_TAG, body),
        "body": body,
    }
    return validate_member(document)


def _validate_execution_closure(
        result, artifacts, primary_source_ids, independent_source_ids):
    exact = validate_result(result)
    body = exact["body"]
    primary_closure = validate_source_closure(_document_from_store(
        artifacts, body["source_primary_execution_closure"],
        SOURCE_CLOSURE_SCHEMA, "A1 C6 primary source closure"),
        source_role="primary_qualification")
    independent_closure = validate_source_closure(_document_from_store(
        artifacts, body["source_independent_execution_closure"],
        SOURCE_CLOSURE_SCHEMA, "A1 C6 independent source closure"),
        source_role="independent_c6")
    _validate_inventory_bytes(
        primary_closure, primary_source_ids, artifacts, "primary")
    _validate_inventory_bytes(
        independent_closure, independent_source_ids, artifacts, "independent")
    primary_store = {
        artifact_id: artifacts[artifact_id]
        for artifact_id in primary_source_ids}
    independent_store = {
        artifact_id: artifacts[artifact_id]
        for artifact_id in independent_source_ids}
    primary = _document_from_store(
        primary_store, body["source_primary_qualification"], PRIMARY.SCHEMA,
        "A1 C6 source primary result")
    independent = _document_from_store(
        independent_store, body["source_independent_c6"], INDEPENDENT.SCHEMA,
        "A1 C6 source independent result")
    primary = _validate_primary_source_structure(primary, primary_store)
    independent, independent_component_closure = (
        _validate_independent_source_structure(
            independent, independent_store))
    primary_reference = PRIMARY.result_reference(primary)
    independent_reference = INDEPENDENT.result_reference(independent)
    if (
            body["source_primary_qualification"] != primary_reference or
            body["source_independent_c6"] != independent_reference or
            primary_closure["body"]["source_result"] != primary_reference or
            independent_closure["body"]["source_result"] !=
                independent_reference or
            independent["body"]["source_primary_qualification"] !=
                primary_reference):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 join source results do not share one exact execution")

    implementation = validate_implementation(_document_from_store(
        artifacts, body["join_implementation"], IMPLEMENTATION_SCHEMA,
        "A1 C6 join implementation"))
    implementation_body = implementation["body"]
    component_closure = sorted(
        [row["artifact"] for row in implementation_body["components"]],
        key=lambda reference: reference["artifact_id"])
    for row in implementation_body["components"]:
        raw = _raw_from_store(
            artifacts, row["artifact"], "A1 C6 join component")
        if row["artifact"] != _component_reference(row["logical_name"], raw):
            raise CausalA1C6AssuranceRejected(
                "A1 C6 join component changed logical-name binding")
    join_context = validate_join_context(_document_from_store(
        artifacts, body["join_context"], JOIN_CONTEXT_SCHEMA,
        "A1 C6 join context"))
    context_body = join_context["body"]
    if (
            context_body["source_primary_qualification_runtime"] !=
                primary["body"]["primary_qualification_runtime"] or
            context_body["source_independent_c6_runtime"] !=
                independent["body"]["runtime_contract"] or
            context_body["source_primary_execution_closure"] !=
                body["source_primary_execution_closure"] or
            context_body["source_independent_execution_closure"] !=
                body["source_independent_execution_closure"] or
            context_body["join_implementation"] !=
                body["join_implementation"] or
            context_body["join_component_closure"] != component_closure):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 join context changed a source or implementation binding")

    primary_by_level = {
        row["level"]: row for row in primary["body"]["members"]}
    independent_by_level = {
        row["level"]: row for row in independent["body"]["members"]}
    if set(primary_by_level) != set(_LEVELS) or set(
            independent_by_level) != set(_LEVELS):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 source member domain is partial")
    for result_row in body["members"]:
        level = result_row["level"]
        primary_row = primary_by_level[level]
        independent_row = independent_by_level[level]
        member = validate_member(_document_from_store(
            artifacts, result_row["assurance_member"], MEMBER_SCHEMA,
            "A1 C6 assurance member"))
        member_body = member["body"]
        if any(result_row[field] != member_body[field] for field in (
                "level", "rank", "based_ring_identity",
                "physical_presentation", "fusion_projection")) or (
                result_row["source_primary_qualification"] !=
                    member_body["source_primary_qualification"] or
                result_row["source_independent_qualification"] !=
                    member_body["source_independent_qualification"] or
                result_row["fusion_assurance"] !=
                    member_body["fusion_path"]["assurance_receipt"] or
                result_row["braided_assurance"] !=
                    member_body["braided_path"]["assurance_receipt"]):
            raise CausalA1C6AssuranceRejected(
                "A1 C6 result row differs from its member assurance")
        primary_qualification = PRIMARY.validate_qualification(
            _document_from_store(
                primary_store, member_body["source_primary_qualification"],
                PRIMARY.QUALIFICATION_SCHEMA,
                "A1 C6 source primary member qualification"))
        independent_qualification = INDEPENDENT.validate_member(
            _document_from_store(
                independent_store,
                member_body["source_independent_qualification"],
                INDEPENDENT.MEMBER_SCHEMA,
                "A1 C6 source independent member qualification"))
        pbody = primary_qualification["body"]
        ibody = independent_qualification["body"]
        if (
                primary_row["qualification"] !=
                    member_body["source_primary_qualification"] or
                independent_row["qualification"] !=
                    member_body["source_independent_qualification"] or
                ibody["source_qualification"] !=
                    member_body["source_primary_qualification"] or
                any(member_body[field] != pbody[field] for field in (
                    "level", "rank", "based_ring_identity",
                    "physical_presentation", "fusion_projection",
                    "logical_n", "logical_f", "logical_r")) or
                any(member_body[field] != ibody[field] for field in (
                    "level", "rank", "based_ring_identity",
                    "physical_presentation", "fusion_projection",
                    "logical_n", "logical_f", "logical_r"))):
            raise CausalA1C6AssuranceRejected(
                "A1 C6 member crossed or changed a source subject")
        f_path = member_body["fusion_path"]
        r_path = member_body["braided_path"]
        expected_path_bindings = {
            "F": (
                pbody["primary_fusion_validity_receipt"],
                ibody["independent_fusion_validity_receipt"]),
            "R": (
                pbody["primary_braided_validity_receipt"],
                ibody["independent_braided_validity_receipt"]),
        }
        for path, category_level in ((f_path, "F"), (r_path, "R")):
            if (
                    path["primary_receipt"] !=
                        expected_path_bindings[category_level][0] or
                    path["independent_receipt"] !=
                        expected_path_bindings[category_level][1] or
                    path["independent_implementation"] !=
                        ibody["independent_implementation"] or
                    path["independent_runtime"] !=
                        ibody["independent_runtime"]):
                raise CausalA1C6AssuranceRejected(
                    "A1 C6 member changed a source receipt/runtime binding")
        primary_f_receipt = _document_from_store(
            primary_store, f_path["primary_receipt"],
            CONTRACT.RECEIPT_SCHEMA,
            "A1 C6 primary F structural receipt")
        primary_r_receipt = _document_from_store(
            primary_store, r_path["primary_receipt"],
            CONTRACT.RECEIPT_SCHEMA,
            "A1 C6 primary R structural receipt")
        try:
            # This validates exact runtime, selected implementation/component
            # bytes, typed kernel bytes and the F->R evidence edge.  It never
            # executes the F or R mathematical kernel.
            PRIMARY._validate_receipt_evidence_closure(
                primary_store, primary_r_receipt, r_path["subject"],
                braided=True, parent_receipt=primary_f_receipt)
        except Exception as exc:
            raise CausalA1C6AssuranceRejected(
                "A1 C6 primary F/R structural closure is invalid") from exc
        _validate_receipt_path(
            artifacts, f_path, "F",
            member_body["source_primary_qualification"],
            member_body["source_independent_qualification"],
            body["source_primary_execution_closure"],
            body["source_independent_execution_closure"],
            body["join_implementation"], body["join_context"],
            component_closure, independent_component_closure)
        _validate_receipt_path(
            artifacts, r_path, "R",
            member_body["source_primary_qualification"],
            member_body["source_independent_qualification"],
            body["source_primary_execution_closure"],
            body["source_independent_execution_closure"],
            body["join_implementation"], body["join_context"],
            component_closure, independent_component_closure,
            primary_fusion_receipt=f_path["primary_receipt"],
            independent_fusion_receipt=f_path["independent_receipt"],
            fusion_assurance=f_path["assurance_receipt"])
    result_reference = _result_reference(exact)
    _document_from_store(
        artifacts, result_reference, SCHEMA,
        "A1 C6 assurance result")
    expected_artifact_ids = set(primary_source_ids) | set(
        independent_source_ids)
    expected_artifact_ids.update({
        body["source_primary_execution_closure"]["artifact_id"],
        body["source_independent_execution_closure"]["artifact_id"],
        body["join_implementation"]["artifact_id"],
        body["join_context"]["artifact_id"],
        result_reference["artifact_id"],
    })
    expected_artifact_ids.update(
        reference["artifact_id"] for reference in component_closure)
    for row in body["members"]:
        expected_artifact_ids.update({
            row["fusion_assurance"]["artifact_id"],
            row["braided_assurance"]["artifact_id"],
            row["assurance_member"]["artifact_id"],
        })
    if set(artifacts) != expected_artifact_ids:
        raise CausalA1C6AssuranceRejected(
            "A1 C6 assurance artifact inventory is partial or expanded")
    return exact


class CausalA1C6AssuranceExecution:
    """Immutable process-local candidate assurance plus exact source sets."""

    __slots__ = (
        "_result_raw", "_artifact_bytes", "_primary_source_ids",
        "_independent_source_ids", "_sealed")

    def __init__(
            self, result, artifacts, primary_source_ids,
            independent_source_ids, *, _factory_token=None):
        if _factory_token is not _EXECUTION_FACTORY_TOKEN:
            raise CausalA1C6AssuranceRejected(
                "A1 C6 assurance execution lacks its exact factory")
        primary_ids = tuple(sorted(primary_source_ids))
        independent_ids = tuple(sorted(independent_source_ids))
        exact = _validate_execution_closure(
            result, artifacts, primary_ids, independent_ids)
        object.__setattr__(self, "_result_raw", CI.canonical_bytes(exact))
        object.__setattr__(self, "_artifact_bytes", dict(artifacts))
        object.__setattr__(self, "_primary_source_ids", primary_ids)
        object.__setattr__(self, "_independent_source_ids", independent_ids)
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("A1 C6 assurance executions are immutable")

    def __reduce__(self):
        raise TypeError("A1 C6 assurance executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("A1 C6 assurance executions are process-local")

    @property
    def result(self):
        return validate_result(CI.loads_exact_json(
            self._result_raw.decode("utf-8")))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    @property
    def primary_source_artifact_ids(self):
        return self._primary_source_ids

    @property
    def independent_source_artifact_ids(self):
        return self._independent_source_ids

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise CausalA1C6AssuranceRejected(
                "artifact is outside this A1 C6 assurance execution") from exc


def validate_execution(execution):
    if not isinstance(execution, CausalA1C6AssuranceExecution):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 assurance requires its process-local capability")
    artifacts = {
        artifact_id: execution.artifact_bytes(artifact_id)
        for artifact_id in execution.artifact_ids}
    return _validate_execution_closure(
        execution.result, artifacts,
        execution.primary_source_artifact_ids,
        execution.independent_source_artifact_ids)


def execute_c6_assurance(primary_execution, independent_execution):
    """Join the exact A1 primary and independent local-validity executions."""
    primary_store, independent_store = _source_stores(
        primary_execution, independent_execution)
    primary = primary_execution.result
    independent = independent_execution.result
    primary_reference = PRIMARY.result_reference(primary)
    independent_reference = INDEPENDENT.result_reference(independent)
    if independent["body"]["source_primary_qualification"] != (
            primary_reference):
        raise CausalA1C6AssuranceRejected(
            "independent C6 result belongs to another primary execution")
    primary_closure = _source_closure(
        "primary_qualification", primary_reference, primary_execution)
    independent_closure = _source_closure(
        "independent_c6", independent_reference, independent_execution)
    primary_closure_raw = CI.canonical_bytes(primary_closure)
    independent_closure_raw = CI.canonical_bytes(independent_closure)
    primary_closure_reference = _source_closure_reference(primary_closure)
    independent_closure_reference = _source_closure_reference(
        independent_closure)

    implementation, implementation_raw, implementation_reference, sources = (
        _implementation_snapshot())
    component_closure = sorted(
        [row["artifact"] for row in implementation["body"]["components"]],
        key=lambda reference: reference["artifact_id"])
    join_context = _join_context(
        primary["body"]["primary_qualification_runtime"],
        independent["body"]["runtime_contract"],
        primary_closure_reference, independent_closure_reference,
        implementation_reference, component_closure)
    join_context_raw = CI.canonical_bytes(join_context)
    join_context_reference = _join_context_reference(join_context)

    artifacts = _merge_stores(primary_store, independent_store)
    _put_artifact(
        artifacts, primary_closure_reference, primary_closure_raw)
    _put_artifact(
        artifacts, independent_closure_reference, independent_closure_raw)
    _put_artifact(artifacts, implementation_reference, implementation_raw)
    for row in implementation["body"]["components"]:
        _put_artifact(
            artifacts, row["artifact"], sources[row["logical_name"]])
    _put_artifact(artifacts, join_context_reference, join_context_raw)

    primary_by_level = {
        row["level"]: row for row in primary["body"]["members"]}
    independent_by_level = {
        row["level"]: row for row in independent["body"]["members"]}
    if set(primary_by_level) != set(_LEVELS) or set(
            independent_by_level) != set(_LEVELS):
        raise CausalA1C6AssuranceRejected(
            "A1 C6 source executions do not contain all four members")
    result_rows = []
    for level in _LEVELS:
        primary_row = primary_by_level[level]
        independent_row = independent_by_level[level]
        primary_qualification = PRIMARY.validate_qualification(
            _document_from_store(
                primary_store, primary_row["qualification"],
                PRIMARY.QUALIFICATION_SCHEMA,
                "A1 C6 source primary qualification"))
        independent_qualification = INDEPENDENT.validate_member(
            _document_from_store(
                independent_store, independent_row["qualification"],
                INDEPENDENT.MEMBER_SCHEMA,
                "A1 C6 source independent qualification"))
        pbody = primary_qualification["body"]
        ibody = independent_qualification["body"]
        if (
                ibody["source_qualification"] !=
                    primary_row["qualification"] or
                any(pbody[field] != ibody[field] for field in (
                    "level", "rank", "based_ring_identity",
                    "physical_presentation", "fusion_projection",
                    "logical_n", "logical_f", "logical_r")) or
                any(primary_row[field] != independent_row[field] for field in (
                    "level", "rank", "based_ring_identity",
                    "physical_presentation")) or
                independent_row["fusion_projection"] !=
                    pbody["fusion_projection"]):
            raise CausalA1C6AssuranceRejected(
                "A1 C6 source paths crossed or changed one member subject")

        paths = {}
        for category_level, subject_field, primary_field, independent_field in (
                ("F", "fusion_projection",
                 "primary_fusion_validity_receipt",
                 "independent_fusion_validity_receipt"),
                ("R", "physical_presentation",
                 "primary_braided_validity_receipt",
                 "independent_braided_validity_receipt")):
            subject = pbody[subject_field]
            primary_receipt_reference = pbody[primary_field]
            independent_receipt_reference = ibody[independent_field]
            primary_receipt = _document_from_store(
                artifacts, primary_receipt_reference, CONTRACT.RECEIPT_SCHEMA,
                "A1 C6 primary " + category_level + " receipt")
            independent_receipt = _document_from_store(
                artifacts, independent_receipt_reference,
                CONTRACT.RECEIPT_SCHEMA,
                "A1 C6 independent " + category_level + " receipt")
            primary_implementation = primary_receipt["body"]["implementation"]
            independent_implementation = independent_receipt["body"][
                "implementation"]
            primary_runtime = primary_receipt["body"]["runtime_contract"]
            independent_runtime = independent_receipt["body"][
                "runtime_contract"]
            fusion_assurance = (
                None if category_level == "F" else
                paths["F"]["assurance_receipt"])
            assurance = _assurance_document(
                category_level, subject, primary_receipt_reference,
                independent_receipt_reference, primary_implementation,
                independent_implementation, primary_runtime,
                independent_runtime, primary_row["qualification"],
                independent_row["qualification"],
                primary_closure_reference, independent_closure_reference,
                implementation_reference, join_context_reference,
                component_closure, fusion_assurance=fusion_assurance)
            assurance_raw = CI.canonical_bytes(assurance)
            assurance_reference = CONTRACT.document_reference(assurance)
            _put_artifact(artifacts, assurance_reference, assurance_raw)
            path = {
                "category_level": category_level,
                "subject": subject,
                "primary_receipt": primary_receipt_reference,
                "independent_receipt": independent_receipt_reference,
                "primary_implementation": primary_implementation,
                "independent_implementation": independent_implementation,
                "primary_runtime": primary_runtime,
                "independent_runtime": independent_runtime,
                "assurance_receipt": assurance_reference,
                "fusion_parent_assurance": fusion_assurance,
            }
            _validate_path_shape(path, category_level)
            paths[category_level] = path
        member_body = {
            "activation": "scientific-milestone-candidate",
            "authority": MEMBER_AUTHORITY,
            "source_lane": "symmetry_coordinates",
            "level": level,
            "rank": level + 1,
            "source_primary_qualification": primary_row["qualification"],
            "source_independent_qualification": independent_row[
                "qualification"],
            "based_ring_identity": pbody["based_ring_identity"],
            "physical_presentation": pbody["physical_presentation"],
            "fusion_projection": pbody["fusion_projection"],
            "logical_n": pbody["logical_n"],
            "logical_f": pbody["logical_f"],
            "logical_r": pbody["logical_r"],
            "fusion_path": paths["F"],
            "braided_path": paths["R"],
            **{field: True for field in _MEMBER_TRUE_FIELDS},
            **{field: False for field in _FALSE_FIELDS},
        }
        member = _member_document(member_body)
        member_raw = CI.canonical_bytes(member)
        member_reference = _member_reference(member)
        _put_artifact(artifacts, member_reference, member_raw)
        result_rows.append({
            "level": level,
            "rank": level + 1,
            "based_ring_identity": pbody["based_ring_identity"],
            "physical_presentation": pbody["physical_presentation"],
            "fusion_projection": pbody["fusion_projection"],
            "source_primary_qualification": primary_row["qualification"],
            "source_independent_qualification": independent_row[
                "qualification"],
            "fusion_assurance": paths["F"]["assurance_receipt"],
            "braided_assurance": paths["R"]["assurance_receipt"],
            "assurance_member": member_reference,
        })

    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "source_lane": "symmetry_coordinates",
        "source_primary_qualification": primary_reference,
        "source_independent_c6": independent_reference,
        "source_primary_execution_closure": primary_closure_reference,
        "source_independent_execution_closure":
            independent_closure_reference,
        "join_implementation": implementation_reference,
        "join_context": join_context_reference,
        "levels": list(_LEVELS),
        "ranks": list(_RANKS),
        "member_count": len(result_rows),
        "assurance_count": 2 * len(result_rows),
        "members": result_rows,
        **{field: True for field in _RESULT_TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    result = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "result_id": _content_id(RESULT_PREFIX, RESULT_TAG, body),
        "body": body,
    }
    validate_result(result)
    result_raw = CI.canonical_bytes(result)
    _put_artifact(artifacts, _result_reference(result), result_raw)
    return CausalA1C6AssuranceExecution(
        result, artifacts, primary_execution.artifact_ids,
        independent_execution.artifact_ids,
        _factory_token=_EXECUTION_FACTORY_TOKEN)
