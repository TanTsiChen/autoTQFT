"""Resolved support-v3 and primary-only claim-v2 successor records.

These records consume the fixed-runtime compact C7 closure.  They do not run
the category solver again.  Complete-envelope roots are used only to prove
exact compatibility with the existing v1 semantic claim key and N parent
claim; they are not relabelled as native successor records.
"""

import copy

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import complete_envelope_cr1_bridge as ENVELOPE
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_successor_claim_compat as CLAIM_COMPAT
import solver_verifier_cr1_successor_compact as COMPACT
import solver_verifier_cr1_successor_resolved as RESOLVED


ROLE = "resolved_artifact_validator"
SCOPE = "receipt_backed_compact_support_and_primary_claim"
COMPONENT_PROFILE = (
    "fixed-runtime-compact-support-v3-claim-v2-validator@candidate-1")

CLAIM_KEY_INPUT_SCHEMA = (
    "atlas-successor-claim-key-compatibility-input@v1")
N_PARENT_INPUT_SCHEMA = (
    "atlas-successor-n-parent-claim-compatibility-input@v1")

_COMPATIBILITY_AUTHORITY = (
    "exact_legacy_claim_semantics_input_no_new_scientific_authority")
_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority",
    "current_view_authority", "released_authority", "writer_authority",
    "product_authority",
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _same(left, right, label):
    try:
        COMPACT.C7._same(left, right, label)
    except ValueError as exc:
        raise COMPACT.SuccessorCompactRejected(
            label + " identity join changed") from exc


def _identity(reference, label):
    try:
        return COMPACT.C7._reference_identity(reference, label)
    except (KeyError, TypeError, ValueError) as exc:
        raise COMPACT.SuccessorCompactRejected(
            label + " is not an exact identity reference") from exc


def _artifact_reference(document, id_field, schema, validator):
    validator(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(document[id_field], schema, raw)


def support_reference(document):
    return _artifact_reference(
        document, "support_id", COMPACT.SUPPORT_SCHEMA,
        COMPACT.validate_support)


def claim_reference(document):
    return _artifact_reference(
        document, "claim_id", COMPACT.CLAIM_SCHEMA,
        COMPACT.validate_claim)


def support_document(c7_result, *, fusion_support=None):
    """Mint one exact support carrier from a compact C7 result."""
    COMPACT.validate_c7_result(c7_result)
    c7_body = c7_result["body"]
    level = c7_body["level"]
    if level == "F":
        if fusion_support is not None:
            raise COMPACT.SuccessorCompactRejected(
                "F support acquired a fusion support parent")
        fusion_reference = None
    else:
        if fusion_support is None:
            raise COMPACT.SuccessorCompactRejected(
                "R support lacks its F support parent")
        COMPACT.validate_support(fusion_support)
        if (
                fusion_support["body"]["level"] != "F" or
                fusion_support["body"]["runtime_contract"] !=
                    c7_body["runtime_contract"] or
                fusion_support["body"]["context_compatibility_root"] !=
                    c7_body["context_compatibility_root"] or
                fusion_support["body"]["direct_c7_result"] !=
                    c7_body["fusion_receipt_backed_result"] or
                fusion_support["body"]["semantic_subject"] !=
                    c7_body["semantic_parent"]):
            raise COMPACT.SuccessorCompactRejected(
                "R support changed its exact F support/C7/subject join")
        fusion_reference = support_reference(fusion_support)

    body = {
        "activation": "release-candidate",
        "authority": "receipt_backed_primary_only_support_no_admission",
        "level": level,
        "support_profile": COMPACT._SUPPORT_PROFILES[level],
        "compatibility_scope": COMPACT.CONTEXT_COMPATIBILITY_SCOPE,
        "runtime_contract": _copy_exact(c7_body["runtime_contract"]),
        "presentation_evidence": _copy_exact(
            c7_body["presentation_evidence"]),
        "direct_c7_result": COMPACT.c7_result_reference(c7_result),
        "context_compatibility_root": _copy_exact(
            c7_body["context_compatibility_root"]),
        "semantic_parent": _copy_exact(c7_body["semantic_parent"]),
        "semantic_subject": _copy_exact(c7_body["semantic_subject"]),
        "fusion_support": fusion_reference,
        "assurance_status": COMPACT.ASSURANCE_STATUS,
        "complete_support_accounting": True,
        "category_algebra_recomputed": False,
        "independent_mathematical_replay_consumed": False,
        "scientific_authority": False,
        "admission_authority": False,
        "current_view_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": COMPACT.SUPPORT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "support_id": COMPACT._document_id(
            COMPACT._SUPPORT_PREFIX, COMPACT._SUPPORT_TAG, body),
        "body": body,
    }
    return COMPACT.validate_support(document)


def _load_support(reference, resolved, label):
    return COMPACT._load_resolved_reference(
        reference, resolved, expected_schema=COMPACT.SUPPORT_SCHEMA,
        loader=COMPACT.loads_support, id_field="support_id", label=label)


def _load_claim(reference, resolved, label):
    return COMPACT._load_resolved_reference(
        reference, resolved, expected_schema=COMPACT.CLAIM_SCHEMA,
        loader=COMPACT.loads_claim, id_field="claim_id", label=label)


def validate_resolved_support(
        document, resolved, *, runtime_validator):
    """Validate support from the already closed C7 evidence, without solve."""
    COMPACT.validate_support(document)
    COMPACT._resolved_exact_document(
        document, resolved, artifact_id=document["support_id"],
        artifact_schema=COMPACT.SUPPORT_SCHEMA,
        label="receipt-backed support-v3")
    body = document["body"]
    c7_result = COMPACT._load_resolved_reference(
        body["direct_c7_result"], resolved,
        expected_schema=COMPACT.C7_RESULT_SCHEMA,
        loader=COMPACT.loads_c7_result, id_field="result_id",
        label="support-v3 direct C7 result")
    c7_body = c7_result["body"]
    for support_field, c7_field in (
            ("runtime_contract", "runtime_contract"),
            ("presentation_evidence", "presentation_evidence"),
            ("context_compatibility_root", "context_compatibility_root"),
            ("semantic_parent", "semantic_parent"),
            ("semantic_subject", "semantic_subject")):
        if body[support_field] != c7_body[c7_field]:
            raise COMPACT.SuccessorCompactRejected(
                "support-v3 changed its direct C7 " + support_field)
    if body["level"] != c7_body["level"]:
        raise COMPACT.SuccessorCompactRejected(
            "support-v3 changed its direct C7 level")

    reconstructed = RESOLVED.validate_resolved_c7_result(
        c7_result, resolved, runtime_validator=runtime_validator)
    if body["level"] == "F":
        if body["fusion_support"] is not None:
            raise COMPACT.SuccessorCompactRejected(
                "resolved F support acquired an F support parent")
    else:
        fusion = _load_support(
            body["fusion_support"], resolved,
            "resolved R support F parent")
        if (
                fusion["body"]["level"] != "F" or
                fusion["body"]["runtime_contract"] !=
                    body["runtime_contract"] or
                fusion["body"]["context_compatibility_root"] !=
                    body["context_compatibility_root"] or
                fusion["body"]["direct_c7_result"] !=
                    c7_body["fusion_receipt_backed_result"] or
                fusion["body"]["semantic_subject"] !=
                    body["semantic_parent"]):
            raise COMPACT.SuccessorCompactRejected(
                "resolved R support changed its F support joins")
        validate_resolved_support(
            fusion, resolved, runtime_validator=runtime_validator)
    return reconstructed


def _compatibility_document(schema, payload):
    document = {
        "schema": schema,
        "activation": "differential-compatibility-only",
        "authority": _COMPATIBILITY_AUTHORITY,
        "compatibility_scope": COMPACT.CLAIM_COMPATIBILITY_SCOPE,
        **_copy_exact(payload),
    }
    document.update({field: False for field in _FALSE_AUTHORITY_FIELDS})
    CI.canonical_bytes(document)
    return document


def _validate_compatibility_boundary(document, schema, payload_fields):
    expected_fields = {
        "schema", "activation", "authority", "compatibility_scope",
        *payload_fields, *_FALSE_AUTHORITY_FIELDS,
    }
    if (
            not isinstance(document, dict) or
            set(document) != expected_fields or
            document["schema"] != schema or
            document["activation"] != "differential-compatibility-only" or
            document["authority"] != _COMPATIBILITY_AUTHORITY or
            document["compatibility_scope"] !=
                COMPACT.CLAIM_COMPATIBILITY_SCOPE or
            any(document[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise COMPACT.SuccessorCompactRejected(
            "claim compatibility input crossed its fixed boundary")


def _validate_claim_key_input(document, level, semantic_subject):
    _validate_compatibility_boundary(
        document, CLAIM_KEY_INPUT_SCHEMA, {"claim_level", "claim_key"})
    if document["claim_level"] != level:
        raise COMPACT.SuccessorCompactRejected(
            "claim-key compatibility input changed level")
    try:
        claim_key = CLAIM_COMPAT.claim_key_identity(document["claim_key"])
        expected = CLAIM_COMPAT.claim_key(level, semantic_subject)
        _same(claim_key, expected, "legacy semantic claim key")
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, COMPACT.SuccessorCompactRejected):
            raise
        raise COMPACT.SuccessorCompactRejected(
            "claim-key compatibility input differs from v1 semantics") \
            from exc
    return claim_key


def pack_claim_key_compatibility_input(level, semantic_subject):
    if level not in {"F", "R"}:
        raise COMPACT.SuccessorCompactRejected(
            "compact claim key supports only F or R")
    try:
        K2.validate_spine_identity(semantic_subject, expected_level=level)
        claim_key = CLAIM_COMPAT.claim_key(level, semantic_subject)
    except ValueError as exc:
        raise COMPACT.SuccessorCompactRejected(
            "compact claim key requires an exact semantic subject") from exc
    document = _compatibility_document(CLAIM_KEY_INPUT_SCHEMA, {
        "claim_level": level,
        "claim_key": claim_key,
    })
    _validate_claim_key_input(document, level, semantic_subject)
    return ENVELOPE.pack_root_document(
        document, root_profile=COMPACT.CLAIM_COMPATIBILITY_SCOPE)


def _validate_n_parent_input(
        document, *, runtime_identity=None, subject_record=None):
    _validate_compatibility_boundary(
        document, N_PARENT_INPUT_SCHEMA, {"n_claim"})
    if (runtime_identity is None) != (subject_record is None):
        raise COMPACT.SuccessorCompactRejected(
            "N-parent compatibility validation is incomplete")
    if runtime_identity is not None:
        try:
            CLAIM_COMPAT.validate_n_claim(
                document["n_claim"], runtime_identity, subject_record)
        except (KeyError, TypeError, ValueError) as exc:
            raise COMPACT.SuccessorCompactRejected(
                "N-parent compatibility input differs from v1 semantics") \
                from exc
    return document["n_claim"]["canonical_identity"]


def pack_n_parent_claim_compatibility_input(
        atlas_runtime_identity, subject_record):
    try:
        n_claim = CLAIM_COMPAT.build_n_claim(
            atlas_runtime_identity, subject_record)
    except (KeyError, TypeError, ValueError) as exc:
        raise COMPACT.SuccessorCompactRejected(
            "N-parent compatibility claim could not be built exactly") \
            from exc
    document = _compatibility_document(
        N_PARENT_INPUT_SCHEMA, {"n_claim": n_claim})
    _validate_n_parent_input(
        document, runtime_identity=atlas_runtime_identity,
        subject_record=subject_record)
    return ENVELOPE.pack_root_document(
        document, root_profile=COMPACT.CLAIM_COMPATIBILITY_SCOPE)


def claim_document(
        support, *, semantic_claim_key_compatibility_root,
        required_parent_claim):
    """Mint one primary-only F/R claim from resolved-support references."""
    COMPACT.validate_support(support)
    support_body = support["body"]
    level = support_body["level"]
    COMPACT._validate_reference(
        semantic_claim_key_compatibility_root, ENVELOPE.ROOT_SCHEMA,
        "claim semantic-key compatibility root")
    if level == "F":
        COMPACT._validate_reference(
            required_parent_claim, ENVELOPE.ROOT_SCHEMA,
            "F claim N-parent compatibility root")
        required_reference = _copy_exact(required_parent_claim)
    else:
        COMPACT.validate_claim(required_parent_claim)
        if (
                required_parent_claim["body"]["level"] != "F" or
                required_parent_claim["body"]["runtime_contract"] !=
                    support_body["runtime_contract"] or
                required_parent_claim["body"]["support_record"] !=
                    support_body["fusion_support"] or
                required_parent_claim["body"]["semantic_subject"] !=
                    support_body["semantic_parent"]):
            raise COMPACT.SuccessorCompactRejected(
                "R claim changed its F claim/support/subject parent")
        required_reference = claim_reference(required_parent_claim)
    profile = COMPACT._CLAIM_LEVEL[level]
    body = {
        "activation": "release-candidate",
        "authority": "primary_receipt_backed_candidate_claim_no_admission",
        "level": level,
        "claim_contract": COMPACT._CLAIM_CONTRACT,
        "subject_kind": profile["subject_kind"],
        "compatibility_scope": COMPACT.CLAIM_COMPATIBILITY_SCOPE,
        "runtime_contract": _copy_exact(support_body["runtime_contract"]),
        "support_record": support_reference(support),
        "semantic_subject": _copy_exact(support_body["semantic_subject"]),
        "semantic_claim_key_compatibility_root": _copy_exact(
            semantic_claim_key_compatibility_root),
        "required_parent_claim": required_reference,
        "asserted_proposition": profile["asserted_proposition"],
        "asserted_value": "PROVED",
        "equivalence_profile": profile["equivalence_profile"],
        "assurance_status": COMPACT.ASSURANCE_STATUS,
        "record_is_scientific_claim": True,
        "independent_mathematical_replay_consumed": False,
        "complete_claim_support_accounting": True,
        "scientific_authority": False,
        "admission_authority": False,
        "current_view_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": COMPACT.CLAIM_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "claim_id": COMPACT._document_id(
            COMPACT._CLAIM_PREFIX, COMPACT._CLAIM_TAG, body),
        "body": body,
    }
    return COMPACT.validate_claim(document)


def _unpack_compatibility_root(reference, resolved, expected_schema):
    try:
        root = ENVELOPE.loads_logical_root(
            resolved.artifact_bytes(reference["artifact_id"]))
        if root["body"]["root_profile"] != (
                COMPACT.CLAIM_COMPATIBILITY_SCOPE):
            raise COMPACT.SuccessorCompactRejected(
                "claim compatibility root has a different scope")
        document = ENVELOPE.unpack_root_document(resolved, reference)
    except (KeyError, TypeError, ValueError,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved) as exc:
        if isinstance(exc, COMPACT.SuccessorCompactRejected):
            raise
        raise COMPACT.SuccessorCompactRejected(
            "claim compatibility root did not roundtrip exactly") from exc
    if document.get("schema") != expected_schema:
        raise COMPACT.SuccessorCompactRejected(
            "claim compatibility root has the wrong logical schema")
    return document


def _unpack_context_root(reference, resolved, logical_n):
    try:
        root = ENVELOPE.loads_logical_root(
            resolved.artifact_bytes(reference["artifact_id"]))
        if root["body"]["root_profile"] != (
                COMPACT.CONTEXT_COMPATIBILITY_SCOPE):
            raise COMPACT.SuccessorCompactRejected(
                "N-parent context root has a different scope")
        context = ENVELOPE.unpack_root_document(resolved, reference)
        validated = COMPACT._validate_context_compatibility_input(
            context, logical_n)
    except (KeyError, TypeError, ValueError,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved) as exc:
        if isinstance(exc, COMPACT.SuccessorCompactRejected):
            raise
        raise COMPACT.SuccessorCompactRejected(
            "N-parent context root did not validate exactly") from exc
    return context, validated


def validate_resolved_claim(
        document, resolved, *, runtime_validator):
    """Validate v1 key/N-parent compatibility and the compact F->R chain."""
    COMPACT.validate_claim(document)
    COMPACT._resolved_exact_document(
        document, resolved, artifact_id=document["claim_id"],
        artifact_schema=COMPACT.CLAIM_SCHEMA,
        label="receipt-backed claim-v2")
    body = document["body"]
    support = _load_support(
        body["support_record"], resolved, "claim-v2 support")
    if (
            support["body"]["level"] != body["level"] or
            support["body"]["runtime_contract"] !=
                body["runtime_contract"] or
            support["body"]["semantic_subject"] !=
                body["semantic_subject"]):
        raise COMPACT.SuccessorCompactRejected(
            "claim-v2 changed its support/runtime/subject join")
    reconstructed = validate_resolved_support(
        support, resolved, runtime_validator=runtime_validator)
    semantic_subject = _identity(
        reconstructed["payload"]["semantic_subject"],
        "claim-v2 reconstructed semantic subject")
    key_input = _unpack_compatibility_root(
        body["semantic_claim_key_compatibility_root"], resolved,
        CLAIM_KEY_INPUT_SCHEMA)
    _validate_claim_key_input(
        key_input, body["level"], semantic_subject)

    if body["level"] == "F":
        n_input = _unpack_compatibility_root(
            body["required_parent_claim"], resolved,
            N_PARENT_INPUT_SCHEMA)
        logical_n = _identity(
            reconstructed["payload"]["n_logical_presentation"],
            "F claim reconstructed logical N")
        context_reference = support["body"]["context_compatibility_root"]
        context, context_projection = _unpack_context_root(
            context_reference, resolved, logical_n)
        atlas_runtime = _identity(
            reconstructed["payload"]["atlas_runtime_contract"],
            "F claim reconstructed Atlas runtime")
        n_claim = _validate_n_parent_input(
            n_input, runtime_identity=atlas_runtime,
            subject_record=context["subject_record"])
        n_key = CLAIM_COMPAT.reference_identity(
            n_claim["payload"]["assertion"]["claim_key"],
            "F claim N-parent key")
        n_subject = _identity(
            n_key["payload"]["subject"], "F claim N-parent subject")
        f_parent = _identity(
            reconstructed["payload"]["semantic_parent"],
            "F claim based-ring parent")
        _same(n_subject, f_parent, "F claim N-parent based ring")
        _same(
            context_projection[2], f_parent,
            "F claim context/N-parent based ring")
        n_runtime = _identity(
            n_claim["payload"]["runtime_contract"],
            "F claim N-parent runtime")
        _same(n_runtime, atlas_runtime, "F claim N-parent Atlas runtime")
    else:
        fusion_claim = _load_claim(
            body["required_parent_claim"], resolved,
            "R claim F parent")
        if (
                fusion_claim["body"]["level"] != "F" or
                fusion_claim["body"]["runtime_contract"] !=
                    body["runtime_contract"] or
                fusion_claim["body"]["support_record"] !=
                    support["body"]["fusion_support"] or
                fusion_claim["body"]["semantic_subject"] !=
                    support["body"]["semantic_parent"]):
            raise COMPACT.SuccessorCompactRejected(
                "R claim changed its resolved F parent joins")
        validate_resolved_claim(
            fusion_claim, resolved, runtime_validator=runtime_validator)
    return document
