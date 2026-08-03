"""Exact common-proposition crosswalk for old and current A1 level 1 paths.

The old complete-envelope assembly contains stronger based-ring
canonicalization, support, admission, claim-dependency, state, and assembly
semantics.  The current symmetry proposal receipt proves one supplied exact
N/F/R presentation.  This module compares only their shared N coordinates,
fusion coherence, and braided coherence.  It never claims total semantic
equivalence or replacement of the old successor records.
"""

import canonical_identity as CI
import jsonschema
import atlas_f_primary_artifact as F_ARTIFACT
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import atlas_record_engine as RECORD_ENGINE
import db_schema
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT


CROSSWALK_SCHEMA = "complete-envelope-a1-scientific-crosswalk@v1-candidate"
PROJECTION_SCHEMA = "complete-envelope-a1-legacy-projection@v1-candidate"
LABEL_BIJECTION = {"0": "g0", "1": "g1"}


class A1ScientificCrosswalkRejected(ValueError):
    """The old and current paths do not prove the same scoped exact data."""


def _same_identity(left, right, label):
    try:
        RECORD_ENGINE.same_identity(left, right, label, streaming=True)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise A1ScientificCrosswalkRejected(label + " changed") from exc


def _reference_identity(reference, label):
    if (
            not isinstance(reference, dict) or
            set(reference) != {"schema", "id", "canonical_identity"} or
            reference.get("schema") != K2.IDENTITY_REFERENCE_SCHEMA or
            not isinstance(reference.get("id"), str)):
        raise A1ScientificCrosswalkRejected(
            label + " is not an exact identity reference")
    identity = reference["canonical_identity"]
    try:
        RECORD_ENGINE.validate_identity_streaming(identity)
    except ValueError as exc:
        raise A1ScientificCrosswalkRejected(
            label + " has an invalid complete identity") from exc
    if reference["id"] != identity["id"]:
        raise A1ScientificCrosswalkRejected(label + " address changed")
    return identity


class LegacyA1Projection:
    """Process-local exact old-oracle projection with no added authority."""

    __slots__ = ("_artifacts", "_claim_ids", "_sealed")
    _TOKEN = object()

    def __init__(self, token, n_artifact, f_artifact, r_artifact, claim_ids):
        if token is not self._TOKEN:
            raise TypeError("legacy A1 projections require validated parts")
        for validator, artifact in (
                (N_ARTIFACT.validate_logical_presentation_identity, n_artifact),
                (F_ARTIFACT.validate_logical_presentation_identity, f_artifact),
                (R_ARTIFACT.validate_logical_presentation_identity, r_artifact)):
            validator(artifact)
        if (
                not isinstance(claim_ids, dict) or
                set(claim_ids) != {"N", "F", "R"} or
                any(not isinstance(value, str) or not value
                    for value in claim_ids.values())):
            raise A1ScientificCrosswalkRejected(
                "legacy A1 projection lacks exact N/F/R claim identities")
        object.__setattr__(self, "_artifacts", {
            "N": CI.canonical_bytes(n_artifact),
            "F": CI.canonical_bytes(f_artifact),
            "R": CI.canonical_bytes(r_artifact),
        })
        object.__setattr__(self, "_claim_ids", dict(claim_ids))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("legacy A1 projections are immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("legacy A1 projections are process-local")

    def artifact(self, level):
        try:
            raw = self._artifacts[level]
        except KeyError as exc:
            raise A1ScientificCrosswalkRejected(
                "unknown legacy A1 projection level") from exc
        return CI.loads_exact_json(raw.decode("utf-8"))

    @property
    def claim_ids(self):
        return dict(self._claim_ids)

    @property
    def scientific_authority(self):
        return False


def projection_from_validated_oracle_parts(
        n_artifact, f_artifact, r_artifact, claim_ids):
    """Construct a projection after an external oracle validated the claims."""
    return LegacyA1Projection(
        LegacyA1Projection._TOKEN,
        n_artifact, f_artifact, r_artifact, claim_ids)


def projection_document(projection):
    """Serialize only the exact scoped projection, never process authority."""
    if not isinstance(projection, LegacyA1Projection):
        raise A1ScientificCrosswalkRejected(
            "legacy projection serialization requires validated parts")
    return {
        "schema": PROJECTION_SCHEMA,
        "artifacts": {
            level: projection.artifact(level) for level in ("N", "F", "R")
        },
        "claim_ids": projection.claim_ids,
        "oracle_completion_claimed_by_projection": False,
        "fresh_process_claimed_by_projection": False,
        "independent_implementation": False,
        "independent_evidence": False,
        "scientific_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def projection_from_document(document):
    required = {
        "schema", "artifacts", "claim_ids",
        "oracle_completion_claimed_by_projection",
        "fresh_process_claimed_by_projection", "independent_implementation",
        "independent_evidence", "scientific_authority",
        "admission_authority", "writer_authority", "product_authority",
    }
    if (
            not isinstance(document, dict) or set(document) != required or
            document.get("schema") != PROJECTION_SCHEMA or
            not isinstance(document.get("artifacts"), dict) or
            set(document["artifacts"]) != {"N", "F", "R"} or
            any(document.get(field) is not False for field in (
                "oracle_completion_claimed_by_projection",
                "fresh_process_claimed_by_projection",
                "independent_implementation", "independent_evidence",
                "scientific_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise A1ScientificCrosswalkRejected(
            "serialized legacy projection crossed its exact scoped boundary")
    projection = projection_from_validated_oracle_parts(
        document["artifacts"]["N"], document["artifacts"]["F"],
        document["artifacts"]["R"], document["claim_ids"])
    if projection_document(projection) != document:
        raise A1ScientificCrosswalkRejected(
            "serialized legacy projection did not roundtrip exactly")
    return projection


def extract_legacy_projection(assembly):
    """Extract exact N/F/R artifacts and proved claim values from the old root."""
    # These modules close the large legacy successor dependency graph at import
    # time.  Keep that cost on the legacy-assembly extraction path: a caller
    # comparing already validated exact N/F/R artifacts must not replay an
    # unrelated envelope merely by importing this module.
    import atlas_successor_assembly_v1 as ASSEMBLY
    import atlas_successor_claim_v1 as CLAIMS
    import atlas_support_record_v1 as SUPPORT_V1
    import atlas_support_record_v2 as SUPPORT_V2

    try:
        ASSEMBLY._validate_schema(assembly)
        assembly_identity = ASSEMBLY.assembly_identity(assembly)
    except (TypeError, ValueError) as exc:
        raise A1ScientificCrosswalkRejected(
            "legacy A1 assembly has an invalid exact identity") from exc
    body = assembly_identity["payload"]
    if (
            body.get("activation") != "release-candidate" or
            body.get("assembly_status") !=
                "candidate_baseline_assembly_events_deferred" or
            body.get("record_count") != 7 or
            body.get("support_record_count") != 4 or
            body.get("claim_record_count") != 3 or
            len(body.get("dependency_edge_index", ())) != 15 or
            {row.get("role") for row in body.get(
                "dependency_edge_index", ())} != {
                    "support_dependency", "required_claim"} or
            body.get("conflict_count") != 0 or
            body.get("conflict_status") != "CONFLICT_FREE" or
            body.get("closed_record_cover") is not True or
            body.get("complete_support_closure") is not True or
            body.get("physical_manifest_roundtrip_complete") is not True or
            any(body.get(field) is not False for field in (
                "event_semantics_complete", "current_view_authority",
                "single_guarded_writer_invoked", "writer_authority",
                "released_assembly_established", "product_authority"))):
        raise A1ScientificCrosswalkRejected(
            "legacy A1 assembly crossed its frozen candidate boundary")
    if body.get("baseline_active_valid_claims") != body.get("claim_history"):
        raise A1ScientificCrosswalkRejected(
            "legacy A1 assembly changed its baseline active claim set")

    artifacts = {}
    for reference in body["support_history"]:
        support = _reference_identity(reference, "legacy support record")
        support_body = support["payload"]
        if support_body.get("schema") == SUPPORT_V1.SUBJECT_BODY_SCHEMA:
            SUPPORT_V1._validate_profile_identity(
                SUPPORT_V1._SUBJECT_PROFILE, support)
            rows = support_body.get("primary_artifacts")
            if not isinstance(rows, list) or len(rows) != 1:
                raise A1ScientificCrosswalkRejected(
                    "legacy N support lacks one exact primary artifact")
            row = rows[0]
            if (
                    row.get("role") != "subject_coordinates" or
                    row.get("artifact_profile") != "n_coordinates"):
                raise A1ScientificCrosswalkRejected(
                    "legacy N support changed its primary-artifact role")
            artifacts["N"] = _reference_identity(
                row["artifact"], "legacy N artifact")
        elif support_body.get("schema") == SUPPORT_V2.BODY_SCHEMA:
            SUPPORT_V2._validate_profile_identity(support)
            level = support_body.get("resolution_level")
            if level not in {"F", "R"} or level in artifacts:
                raise A1ScientificCrosswalkRejected(
                    "legacy F/R support levels are not unique")
            row = support_body.get("primary_artifact")
            if (
                    not isinstance(row, dict) or
                    row.get("role") != "subject_coordinates" or
                    row.get("artifact_profile") !=
                        ("f_coordinates" if level == "F" else "r_coordinates")):
                raise A1ScientificCrosswalkRejected(
                    "legacy F/R support changed its primary-artifact role")
            artifacts[level] = _reference_identity(
                row["artifact"], "legacy " + level + " artifact")
        elif support_body.get("schema") == SUPPORT_V1.RELATION_BODY_SCHEMA:
            SUPPORT_V1._validate_profile_identity(
                SUPPORT_V1._RELATION_PROFILE, support)
        else:
            raise A1ScientificCrosswalkRejected(
                "legacy support history contains an unknown record kind")
    if set(artifacts) != {"N", "F", "R"}:
        raise A1ScientificCrosswalkRejected(
            "legacy support history lacks exact N/F/R artifacts")
    N_ARTIFACT.validate_logical_presentation_identity(artifacts["N"])
    F_ARTIFACT.validate_logical_presentation_identity(artifacts["F"])
    R_ARTIFACT.validate_logical_presentation_identity(artifacts["R"])

    claims = {}
    validated = {}
    runtime_cache = {}
    for reference in body["claim_history"]:
        identity = _reference_identity(reference, "legacy N/F/R claim")
        try:
            CLAIMS.validate_claim_identity(
                identity, validated=validated, runtime_cache=runtime_cache)
        except (TypeError, ValueError, RuntimeError) as exc:
            raise A1ScientificCrosswalkRejected(
                "legacy N/F/R claim did not replay exactly") from exc
        level = identity["payload"]["claim_level"]
        if level in claims:
            raise A1ScientificCrosswalkRejected(
                "legacy assembly repeats one N/F/R claim level")
        claims[level] = identity
    if set(claims) != {"N", "F", "R"}:
        raise A1ScientificCrosswalkRejected(
            "legacy assembly lacks one exact N/F/R claim chain")

    history = {
        reference["id"]: reference
        for reference in body["support_history"] + body["claim_history"]
    }
    record_history = {
        reference["id"]: reference for reference in body["record_history"]
    }
    if (
            len(history) != 7 or len(record_history) != 7 or
            history != record_history):
        raise A1ScientificCrosswalkRejected(
            "legacy A1 support and claim histories do not exactly cover records")

    for level, identity in claims.items():
        assertion = identity["payload"]["assertion"]
        value = assertion["value"]
        expected_profile = CLAIMS._LEVEL[level]["value_profile"]
        if (
                value.get("schema") != CLAIMS.VALUE_SCHEMA or
                value.get("value_profile") != expected_profile or
                (level in {"F", "R"} and value.get("exact_value") is not True) or
                assertion.get("claim_scope") != CLAIMS._scope_boundary()):
            raise A1ScientificCrosswalkRejected(
                "legacy " + level + " claim changed its exact value or scope")
        required = assertion["required_claims"]
        if level == "N" and required:
            raise A1ScientificCrosswalkRejected(
                "legacy N claim acquired an unexpected claim premise")
        if level == "F":
            if (
                    len(required) != 1 or
                    required[0]["claim"]["id"] != claims["N"]["id"]):
                raise A1ScientificCrosswalkRejected(
                    "legacy F claim lost its exact N premise")
        if level == "R":
            if (
                    len(required) != 1 or
                    required[0]["claim"]["id"] != claims["F"]["id"]):
                raise A1ScientificCrosswalkRejected(
                    "legacy R claim lost its exact F premise")

    return projection_from_validated_oracle_parts(
        artifacts["N"], artifacts["F"], artifacts["R"],
        {level: claims[level]["id"] for level in ("N", "F", "R")})


def relabel_current_a1_spec_for_legacy(spec):
    """Apply the one explicit level-1 label bijection without gauge changes."""
    try:
        db_schema.validate_spec_v3(spec)
    except (TypeError, ValueError) as exc:
        raise A1ScientificCrosswalkRejected(
            "current A1 proposal is not an exact spec@v3") from exc
    if (
            spec["labels"] != ["0", "1"] or spec["unit"] != "0" or
            spec["indexing"] != "scalar@v1" or
            spec["multiplicity_free"] is not True or
            spec["unrecognised"] != []):
        raise A1ScientificCrosswalkRejected(
            "current A1 level-1 proposal changed its exact label domain")

    def label(value):
        try:
            return LABEL_BIJECTION[value]
        except KeyError as exc:
            raise A1ScientificCrosswalkRejected(
                "A1 proposal uses a label outside the declared bijection") from exc

    def keyed(values, arity):
        result = {}
        for key, value in values.items():
            parts = key.split("|")
            if len(parts) != arity:
                raise A1ScientificCrosswalkRejected(
                    "A1 scalar coordinate key has the wrong arity")
            mapped = "|".join(label(part) for part in parts)
            if mapped in result:
                raise A1ScientificCrosswalkRejected(
                    "A1 label bijection merged two exact coordinates")
            result[mapped] = CI.loads_exact_json(CI.canonical_json(value))
        return result

    result = CI.loads_exact_json(CI.canonical_json(spec))
    result["labels"] = [label(value) for value in spec["labels"]]
    result["unit"] = label(spec["unit"])
    result["N"] = [
        [label(a), label(b), label(c), value]
        for a, b, c, value in spec["N"]]
    result["F"] = keyed(spec["F"], 6)
    result["R"] = keyed(spec["R"], 3)
    db_schema.validate_spec_v3(result)
    return result


def validate_crosswalk_result(
        result, projection, current_proposal, current_receipt_id):
    required = {
        "schema", "label_bijection", "legacy_claim_ids",
        "legacy_artifact_ids", "current_proposal", "current_receipt_id",
        "common_propositions", "legacy_only_semantics_not_claimed_by_current_receipt",
        "exact_nfr_artifact_agreement", "current_local_verification_proved",
        "total_semantic_equivalence_claimed",
        "category_census_completeness_claimed", "independent_implementation",
        "independent_evidence", "scientific_authority",
        "category_identity_authority", "equivalence_authority",
        "admission_authority", "writer_authority", "product_authority",
    }
    if (
            not isinstance(result, dict) or set(result) != required or
            not isinstance(projection, LegacyA1Projection) or
            result.get("schema") != CROSSWALK_SCHEMA or
            result.get("label_bijection") != [
                {"current": current, "legacy": LABEL_BIJECTION[current]}
                for current in sorted(LABEL_BIJECTION)] or
            result.get("legacy_claim_ids") != projection.claim_ids or
            result.get("legacy_artifact_ids") != {
                level: projection.artifact(level)["id"]
                for level in ("N", "F", "R")} or
            result.get("current_proposal") != current_proposal or
            result.get("current_receipt_id") != current_receipt_id or
            result.get("common_propositions") != [
                "complete_exact_fusion_tensor_under_declared_label_bijection",
                "exact_fusion_category_coherence_for_one_presentation",
                "exact_braided_fusion_category_coherence_for_one_presentation",
            ] or
            result.get(
                "legacy_only_semantics_not_claimed_by_current_receipt") != [
                    "based_ring_canonicalization_and_resolved_subject",
                    "support_assurance_and_admission",
                    "successor_claim_dependency_admission",
                    "baseline_state_and_common_assembly",
                ] or
            result.get("exact_nfr_artifact_agreement") is not True or
            result.get("current_local_verification_proved") is not True or
            any(result.get(field) is not False for field in (
                "total_semantic_equivalence_claimed",
                "category_census_completeness_claimed",
                "independent_implementation", "independent_evidence",
                "scientific_authority", "category_identity_authority",
                "equivalence_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise A1ScientificCrosswalkRejected(
            "A1 crosswalk result changed its exact scoped conclusion")
    CI.canonical_bytes(result)
    return result


def validate_scoped_crosswalk(projection, symmetry_batch, symmetry_execution):
    if not isinstance(projection, LegacyA1Projection):
        raise A1ScientificCrosswalkRejected(
            "A1 crosswalk requires a validated old-oracle projection")
    proposals = symmetry_batch.bundle["body"]["proposals"]
    if len(proposals) != 1:
        raise A1ScientificCrosswalkRejected(
            "current A1 batch does not contain exactly one proposal")
    proposal_reference = proposals[0]["proposal_artifact"]
    proposal_raw = symmetry_batch.artifact_bytes(
        proposal_reference["artifact_id"])
    try:
        spec = CI.loads_exact_json(proposal_raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise A1ScientificCrosswalkRejected(
            "current A1 proposal bytes are not exact JSON") from exc
    if (
            CI.canonical_bytes(spec) != proposal_raw or
            proposal_reference["artifact_schema"] !=
                "complete-exact-nfr-presentation@v1"):
        raise A1ScientificCrosswalkRejected(
            "current A1 proposal changed its exact presentation profile")
    relabeled = relabel_current_a1_spec_for_legacy(spec)

    old_n = projection.artifact("N")
    old_f = projection.artifact("F")
    old_r = projection.artifact("R")
    if N_ARTIFACT._sparse_rows(old_n["payload"]) != relabeled["N"]:
        raise A1ScientificCrosswalkRejected(
            "old and current A1 fusion tensors differ after exact relabeling")
    derived_f_document = F_ARTIFACT.blob_document_from_spec_v3(
        relabeled, old_n)
    derived_f = F_ARTIFACT.decode_f_blob(
        CI.canonical_bytes(derived_f_document))["logical_presentation"]
    _same_identity(derived_f, old_f, "A1 F logical presentation")
    derived_r_document = R_ARTIFACT.blob_document_from_spec_v3(
        relabeled, old_f)
    derived_r = R_ARTIFACT.decode_r_blob(
        CI.canonical_bytes(derived_r_document))["logical_presentation"]
    _same_identity(derived_r, old_r, "A1 R logical presentation")

    receipt = symmetry_execution.receipt
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (TypeError, ValueError) as exc:
        raise A1ScientificCrosswalkRejected(
            "current A1 receipt failed its exact contract") from exc
    body = receipt["body"]
    expected_plan = [
        ("contract", "C0_contract_bytes"),
        ("fusion_coherence", "C4_global_coherence"),
        ("braided_coherence", "C5_child_profile"),
    ]
    actual_plan = [
        (row["predicate_id"], row["cost_class"])
        for row in body["predicate_plan"]]
    trace = {
        row["predicate_id"]: row["outcome"]
        for row in body["execution_trace"]}
    if (
            body["subject"] != proposal_reference or
            body["outcome"] != "PROVED" or
            body["solver_invoked"] is not False or
            body["verification_scope"] != "one_closed_presentation" or
            body["proposition_profile"] !=
                "braided-fusion-category-validity@v1" or
            actual_plan != expected_plan or
            trace != {
                "contract": "PROVED",
                "fusion_coherence": "PROVED",
                "braided_coherence": "PROVED",
            } or
            any(body[field] is not False for field in (
                "search_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise A1ScientificCrosswalkRejected(
            "current A1 receipt does not prove the exact common predicate surface")

    result = {
        "schema": CROSSWALK_SCHEMA,
        "label_bijection": [
            {"current": current, "legacy": LABEL_BIJECTION[current]}
            for current in sorted(LABEL_BIJECTION)],
        "legacy_claim_ids": projection.claim_ids,
        "legacy_artifact_ids": {
            level: projection.artifact(level)["id"]
            for level in ("N", "F", "R")
        },
        "current_proposal": proposal_reference,
        "current_receipt_id": receipt["receipt_id"],
        "common_propositions": [
            "complete_exact_fusion_tensor_under_declared_label_bijection",
            "exact_fusion_category_coherence_for_one_presentation",
            "exact_braided_fusion_category_coherence_for_one_presentation",
        ],
        "legacy_only_semantics_not_claimed_by_current_receipt": [
            "based_ring_canonicalization_and_resolved_subject",
            "support_assurance_and_admission",
            "successor_claim_dependency_admission",
            "baseline_state_and_common_assembly",
        ],
        "exact_nfr_artifact_agreement": True,
        "current_local_verification_proved": True,
        "total_semantic_equivalence_claimed": False,
        "category_census_completeness_claimed": False,
        "independent_implementation": False,
        "independent_evidence": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    validate_crosswalk_result(
        result, projection, proposal_reference, receipt["receipt_id"])
    return result
