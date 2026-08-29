"""Proposal-only Atlas edge claim from one validated A1 binding receipt.

The CR-1 A1 binding deliberately stops at a process-local credential and a
passive MC-5 projection.  This module is the next, separate ontology layer.  It
requires that live credential at issuance, reopens every artifact reference in
the binding receipt, and uses the common :mod:`atlas_edge_record` and
:mod:`atlas_claim_record` contracts to mint one positive
``internal_category_construction@v1`` claim record.

The retained package can later replay exact bytes without serializing the live
credential or rerunning category algebra.  That durable replay proves only
that the proposal claim is the exact output of the already validated binding
transaction.  It grants no category identity, admission, release, current
view, writer, product, genesis, or scientific authority.
"""

from __future__ import annotations

import hashlib
import os
from collections.abc import Mapping
from functools import lru_cache

import jsonschema

import atlas_claim_record as CLAIMS
import atlas_edge_record as EDGES
import canonical_identity as CI
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_a1_construction_binding as BINDING


SCHEMA = "scientific-cr1-a1-construction-edge-claim@v1-candidate"
BODY_SCHEMA = "scientific-cr1-a1-construction-edge-claim-body@v1"
PROOF_SCHEMA = "scientific-cr1-a1-construction-edge-proof-package@v1"
AUTHORITY = (
    "proposal_only_exact_a1_construction_edge_claim_no_admission_no_release")

PACKAGE_PREFIX = "cr1-a1-construction-edge-claim-sha256-"
PACKAGE_TAG = "autotqft-cr1-a1-construction-edge-claim@v1"
PROOF_PREFIX = "cr1-a1-construction-edge-proof-sha256-"
PROJECTION_PREFIX = "cr1-a1-construction-edge-projection-sha256-"

METHOD_DOMAIN = "autotqft.atlas.a1-construction-edge-method@binding-v1"
METHOD_NAMESPACE = "EM"
SUPPORT_DOMAIN = "autotqft.atlas.a1-construction-edge-support@binding-v1"
SUPPORT_NAMESPACE = "ES"

LOCATOR_PROFILE = "a1-construction-edge-package-artifact@v1"
PARSER_PROFILE = "a1-construction-edge-proof-parser@v1"
REPLAY_PROFILE = "a1-construction-edge-proof-replay@v1"

_FALSE_AUTHORITY_FIELDS = (
    "category_identity_authority",
    "equivalence_authority",
    "admission_authority",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "genesis_authority",
    "scientific_authority",
)

_FACTORY_TOKEN = object()

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_cr1_a1_construction_edge_claim_v1_candidate.schema.json")


class A1ConstructionEdgeClaimRejected(ValueError):
    """The binding, edge claim, or exact retained closure changed."""


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise A1ConstructionEdgeClaimRejected(
            "construction-edge value is not exact JSON") from exc


def _sha256(raw):
    if not isinstance(raw, bytes):
        raw = CI.canonical_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


@lru_cache(maxsize=1)
def _schema_validator():
    try:
        with open(_SCHEMA_PATH, encoding="utf-8") as handle:
            schema = CI.loads_exact_json(handle.read())
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, ValueError, jsonschema.SchemaError) as exc:
        raise A1ConstructionEdgeClaimRejected(
            "construction-edge package schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _schema_validate(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise A1ConstructionEdgeClaimRejected(
            "construction-edge package schema rejected the document") from exc


def _artifact_reference(artifact_id, schema, raw):
    return CONTRACT.artifact_reference(artifact_id, schema, raw)


def _document_reference(document, id_field, schema):
    raw = CI.canonical_bytes(document)
    return _artifact_reference(document[id_field], schema, raw)


def _reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeClaimRejected(
            label + " is not an exact artifact reference") from exc
    if schema is not None and reference["artifact_schema"] != schema:
        raise A1ConstructionEdgeClaimRejected(label + " changed schema")
    return reference


def _reference_matches_raw(reference, raw, label):
    _reference(reference, None, label)
    if not isinstance(raw, bytes):
        raise A1ConstructionEdgeClaimRejected(label + " is not exact bytes")
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise A1ConstructionEdgeClaimRejected(
            label + " bytes differ from their reference")
    return raw


def _same_identity(left, right, label):
    try:
        same = (
            left["id"] == right["id"] and
            CI.compare_identity_for_write(left, right))
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeClaimRejected(
            label + " is not an exact identity") from exc
    if not same:
        raise A1ConstructionEdgeClaimRejected(label + " identity changed")
    return left


def _binding_evidence_references(receipt):
    evidence = BINDING.validate_receipt(receipt)["body"]["evidence"]
    fields = (
        "source_closure_manifest",
        "source_receipt_assembly",
        "source_receipt_root",
        "source_proposal_origin",
        "source_materialization",
        "source_presentation",
        "family_release_replay",
        "construction_replay_identity",
        "category_membership_manifest",
        "independent_closure_manifest",
        "independent_c7_manifest",
        "membership_runtime",
        "independent_c7_runtime",
        "effective_component_registry",
    )
    references = [_copy_exact(evidence[field]) for field in fields]
    for field in (
            "source_adapter_records", "category_membership_receipts",
            "independent_c7_replays"):
        references.extend(_copy_exact(row["artifact"]) for row in evidence[field])
    by_id = {}
    for reference in references:
        _reference(reference, None, "binding evidence")
        prior = by_id.get(reference["artifact_id"])
        if prior is not None and prior != reference:
            raise A1ConstructionEdgeClaimRejected(
                "one binding evidence ID names unequal references")
        by_id[reference["artifact_id"]] = reference
    return [by_id[key] for key in sorted(by_id)]


def _exact_binding_artifacts(receipt, artifacts):
    if not isinstance(artifacts, Mapping) or any(
            not isinstance(key, str) or not isinstance(raw, bytes)
            for key, raw in artifacts.items()):
        raise A1ConstructionEdgeClaimRejected(
            "binding evidence artifacts are not an exact byte map")
    references = _binding_evidence_references(receipt)
    exact = {}
    for reference in references:
        try:
            raw = artifacts[reference["artifact_id"]]
        except KeyError as exc:
            raise A1ConstructionEdgeClaimRejected(
                "binding evidence closure is incomplete") from exc
        _reference_matches_raw(reference, raw, "binding evidence")
        exact[reference["artifact_id"]] = bytes(raw)
    return references, exact


def _put_raw(assignments, artifact_id, raw):
    if not isinstance(artifact_id, str) or not isinstance(raw, bytes):
        raise A1ConstructionEdgeClaimRejected(
            "construction-edge assignment is malformed")
    prior = assignments.get(artifact_id)
    if prior is not None and prior != raw:
        raise A1ConstructionEdgeClaimRejected(
            "one construction-edge artifact ID names unequal bytes")
    assignments[artifact_id] = bytes(raw)


def _put_reference(assignments, reference, raw, label):
    _reference_matches_raw(reference, raw, label)
    _put_raw(assignments, reference["artifact_id"], raw)


def _binding_reference(receipt):
    return _document_reference(receipt, "receipt_id", BINDING.RECEIPT_SCHEMA)


def _level(receipt):
    try:
        member = receipt["body"]["construction_presentation"][
            "canonical_identity"]["payload"]["family_member"][
                "canonical_identity"]["payload"]
        level = member["coordinates"]["level"]
    except (KeyError, TypeError) as exc:
        raise A1ConstructionEdgeClaimRejected(
            "construction binding does not expose one A1 level") from exc
    if not isinstance(level, int) or isinstance(level, bool) or level <= 0:
        raise A1ConstructionEdgeClaimRejected(
            "construction binding has an invalid A1 level")
    return level


def _method_identity(receipt, binding_reference):
    evidence = receipt["body"]["evidence"]
    payload = {
        "schema": "a1-construction-edge-method-binding@v1",
        "edge_profile": BINDING.EDGE_PROFILE,
        "route": BINDING.ROUTE,
        "binding_receipt": _copy_exact(binding_reference),
        "construction_replay_identity": _copy_exact(
            evidence["construction_replay_identity"]),
        "fresh_replay_credential_required_at_issuance": True,
        "scientific_authority": False,
    }
    return CI.mint_identity(METHOD_DOMAIN, METHOD_NAMESPACE, payload)


def _support_identity(receipt, binding_reference, evidence_references):
    body = receipt["body"]
    payload = {
        "schema": "a1-construction-edge-support-binding@v1",
        "edge_profile": BINDING.EDGE_PROFILE,
        "binding_receipt": _copy_exact(binding_reference),
        "construction_presentation": _copy_exact(
            body["construction_presentation"]),
        "category_output": _copy_exact(body["category_output"]),
        "fusion_parent_support": _copy_exact(body["fusion_parent_support"]),
        "binding_evidence_artifacts": _copy_exact(evidence_references),
        "binding_evidence_artifact_count": len(evidence_references),
        "complete_exact_layers": ["N", "F", "R"],
        "live_credential_serialized": False,
        "durable_replay_reruns_category_algebra": False,
        "scientific_authority": False,
    }
    return CI.mint_identity(SUPPORT_DOMAIN, SUPPORT_NAMESPACE, payload)


def _edge_controls(binding_reference):
    return {
        "schema": "a1-construction-edge-validation-controls@v1",
        "binding_receipt": _copy_exact(binding_reference),
        "complete_exact_layers": ["N", "F", "R"],
        "fresh_replay_credential_required_at_issuance": True,
        "binding_evidence_reference_accounting_complete": True,
        "ordinary_identity_resolution_replayed": True,
        "external_source_input_used": False,
        "durable_replay_reruns_category_algebra": False,
    }


def _replay_passive_projection(receipt):
    """Reuse the selected binding projection without widening its API.

    The binding module is part of a reviewed current-runtime dependency
    closure.  This additive proposal adapter therefore consumes its existing
    deterministic implementation internally instead of changing that selected
    surface merely to expose a durable helper.  The result remains a passive,
    no-authority MC-5 input and cannot replace the live issuance credential.
    """
    return BINDING._passive_projection_document(receipt)


def _edge_parts(receipt, passive, evidence_references):
    receipt = BINDING.validate_receipt(_copy_exact(receipt))
    expected_passive = _replay_passive_projection(receipt)
    if passive != expected_passive:
        raise A1ConstructionEdgeClaimRejected(
            "passive construction projection differs from its binding receipt")
    binding_reference = _binding_reference(receipt)
    method = _method_identity(receipt, binding_reference)
    support = _support_identity(
        receipt, binding_reference, evidence_references)
    construction = receipt["body"]["construction_presentation"][
        "canonical_identity"]
    category = receipt["body"]["category_output"]["canonical_identity"]
    endpoints = {
        construction["id"]: construction,
        category["id"]: category,
    }
    dependencies = {value["id"]: value for value in (method, support)}

    def endpoint_validator(identity, *, endpoint_profile, subject_kind):
        if endpoint_profile == "construction_presentation":
            expected = construction
        elif endpoint_profile == "braided_parent":
            expected = category
            K2.validate_spine_identity(identity, expected_level="R")
        else:
            raise ValueError("A1 construction edge uses another endpoint")
        _same_identity(identity, expected, "A1 construction edge endpoint")
        return {
            "schema": EDGES.EDGE_ENDPOINT_VERDICT_SCHEMA,
            "endpoint_profile": endpoint_profile,
            "subject_kind": subject_kind,
            "outcome": "VALID",
            "validated_identity": identity,
        }

    def dependency_validator(identity, *, role):
        if role == "edge_method":
            expected = method
        elif role == "edge_supporting_artifact":
            expected = support
        else:
            raise ValueError("A1 construction edge uses another dependency role")
        _same_identity(identity, expected, "A1 construction edge dependency")
        return {
            "schema": EDGES.EDGE_DEPENDENCY_VERDICT_SCHEMA,
            "role": role,
            "outcome": "VALID",
            "validated_identity": identity,
        }

    controls = _edge_controls(binding_reference)

    def witness_validator(identity, *, edge_profile, evidence_policy):
        body = identity["payload"]
        if (
                edge_profile["id"] != BINDING.EDGE_PROFILE or
                body["validation_controls"] != controls or
                body["method"] != K2.canonical_identity_reference(method) or
                body["supporting_artifacts"] != [
                    K2.canonical_identity_reference(support)]):
            raise ValueError("A1 construction edge witness changed its binding")
        return {
            "schema": EDGES.EDGE_WITNESS_VERDICT_SCHEMA,
            "edge_profile": edge_profile["id"],
            "evidence_policy": evidence_policy,
            "outcome": "VALID",
            "validated_witness_identity": identity,
            "validated_edge_key": body["edge_key"],
            "validated_edge_result": body["edge_result"],
            "validated_method": body["method"],
            "validated_supporting_artifacts": body["supporting_artifacts"],
            "validation_controls": body["validation_controls"],
        }

    edge_context = EDGES.EdgeValidationContext(
        endpoint_resolver=endpoints,
        endpoint_validators={
            "construction_presentation": endpoint_validator,
            "braided_parent": endpoint_validator,
        },
        dependency_resolver=dependencies,
        dependency_validators={
            METHOD_DOMAIN: dependency_validator,
            SUPPORT_DOMAIN: dependency_validator,
        },
        witness_validators={
            BINDING.EDGE_PROFILE: witness_validator,
        },
    )
    construction_payload = construction["payload"]
    key = EDGES.mint_edge_key(
        BINDING.EDGE_PROFILE,
        [EDGES.edge_endpoint(
            "construction_presentation", "construction_presentation",
            construction)],
        equivalence_profile=receipt["body"]["output_equivalence_ruleset"],
        parameters=[{
            "schema": "a1-wzw-construction-parameter@v1",
            "level": _level(receipt),
        }],
        conventions=[{
            "schema": "a1-wzw-formula-contract@v1",
            "contract": _copy_exact(construction_payload["formula_contract"]),
        }],
        context=edge_context)
    result = EDGES.edge_result(
        key,
        [EDGES.edge_endpoint(
            "category_output", "braided_parent", category)],
        assertion_payload={}, context=edge_context)
    witness = EDGES.mint_edge_witness(
        key, result, method_identity=method,
        supporting_artifacts=[support], validation_controls=controls,
        context=edge_context)
    return {
        "binding_reference": binding_reference,
        "method": method,
        "support": support,
        "key": key,
        "result": result,
        "witness": witness,
        "edge_context": edge_context,
    }


def _proof_document(parts, passive, assertion):
    return {
        "schema": PROOF_SCHEMA,
        "binding_receipt": _copy_exact(parts["binding_reference"]),
        "passive_binding_projection": _copy_exact(passive),
        "edge_key": K2.canonical_identity_reference(parts["key"]),
        "edge_result": _copy_exact(parts["result"]),
        "edge_witness": K2.canonical_identity_reference(parts["witness"]),
        "edge_method": K2.canonical_identity_reference(parts["method"]),
        "edge_support": K2.canonical_identity_reference(parts["support"]),
        "asserted_outcome": "PROVED_EXACT_VALUE",
        "replay_target": CLAIMS.evidence_replay_target(assertion),
        "live_credential_serialized": False,
        "category_algebra_recomputed": False,
        "scientific_authority": False,
    }


def _claim_context(parts, proof_by_path, expected_proof):
    key = parts["key"]
    method = parts["method"]
    support = parts["support"]
    witness = parts["witness"]

    def claim_dependency_validator(identity, *, role):
        if role != "method":
            raise ValueError("A1 edge claim uses another dependency role")
        _same_identity(identity, method, "A1 edge claim method")
        return {
            "schema": CLAIMS.DEPENDENCY_VERDICT_SCHEMA,
            "role": role,
            "outcome": "VALID",
            "validated_identity": identity,
        }

    def proof_loader(path):
        try:
            return proof_by_path[path]
        except KeyError as exc:
            raise OSError("A1 construction-edge proof is absent") from exc

    def proof_parser(raw, *, artifact_profile):
        if artifact_profile != PROOF_SCHEMA:
            raise ValueError("A1 construction-edge proof changed profile")
        return CI.loads_exact_json(raw.decode("utf-8"))

    def proof_replayer(parsed):
        wanted = expected_proof.get("document")
        if wanted is None or parsed != wanted:
            raise ValueError("A1 construction-edge proof package changed")
        return {
            "schema": CLAIMS.EVIDENCE_REPLAY_VERDICT_SCHEMA,
            "locator_profile": LOCATOR_PROFILE,
            "artifact_profile": PROOF_SCHEMA,
            "parser_profile": PARSER_PROFILE,
            "replay_validator_profile": REPLAY_PROFILE,
            "asserted_outcome": "PROVED_EXACT_VALUE",
            "replay_target": _copy_exact(parsed["replay_target"]),
        }

    return CLAIMS.ValidationContext(
        subject_resolver={key["id"]: key},
        subject_validators={
            EDGES.EDGE_SUBJECT_KIND:
                EDGES.claim_subject_validator(parts["edge_context"]),
        },
        dependency_resolver={
            method["id"]: method,
            support["id"]: support,
            witness["id"]: witness,
        },
        dependency_validators={
            METHOD_DOMAIN: claim_dependency_validator,
        },
        artifact_loaders={LOCATOR_PROFILE: proof_loader},
        artifact_parsers={PARSER_PROFILE: proof_parser},
        evidence_replayers={REPLAY_PROFILE: proof_replayer},
        proposition_validators={
            (EDGES.EDGE_PROPOSITION_SECTION, EDGES.EDGE_PROPOSITION_ID):
                EDGES.claim_proposition_validator(parts["edge_context"]),
        },
        assessment_validators={},
        primary_artifact_validators={
            EDGES.EDGE_ARTIFACT_PROFILE:
                EDGES.claim_primary_artifact_validator(
                    parts["edge_context"]),
        },
        claim_resolver={},
        attempt_resolver={},
        assessment_resolver={},
    )


def _claim_documents(parts, passive):
    proof_by_path = {}
    expected_proof = {"document": None}
    context = _claim_context(parts, proof_by_path, expected_proof)
    claim_key = EDGES.mint_edge_claim_key(
        parts["key"], claim_context=context,
        edge_context=parts["edge_context"])
    assertion = EDGES.prepare_edge_claim_assertion(
        claim_key, parts["result"], method_identity=parts["method"],
        edge_witnesses=[parts["witness"]], claim_context=context,
        edge_context=parts["edge_context"])
    proof = _proof_document(parts, passive, assertion)
    proof_raw = CI.canonical_bytes(proof)
    proof_id = PROOF_PREFIX + _sha256(proof_raw)
    proof_path = "a1-construction-edge/" + proof_id + ".json"
    proof_reference = _artifact_reference(proof_id, PROOF_SCHEMA, proof_raw)
    proof_by_path[proof_path] = proof_raw
    expected_proof["document"] = proof
    evidence_reference = CLAIMS.canonical_evidence_reference(
        proof_path, proof_raw,
        locator_profile=LOCATOR_PROFILE,
        artifact_profile=PROOF_SCHEMA,
        parser_profile=PARSER_PROFILE,
        replay_validator_profile=REPLAY_PROFILE,
        asserted_outcome="PROVED_EXACT_VALUE")
    assurance = CLAIMS.mint_assurance_bundle(
        assertion, [evidence_reference], context=context)
    claim = CLAIMS.mint_claim_record(assertion, assurance, context=context)
    projection = EDGES.project_edge_claim(
        claim, claim_context=context, edge_context=parts["edge_context"])
    return {
        "claim": claim,
        "projection": projection,
        "proof": proof,
        "proof_raw": proof_raw,
        "proof_path": proof_path,
        "proof_reference": proof_reference,
        "context": context,
    }


def _projection_reference(projection):
    raw = CI.canonical_bytes(projection)
    artifact_id = PROJECTION_PREFIX + _sha256(raw)
    return _artifact_reference(
        artifact_id, EDGES.EDGE_RECORD_PROJECTION_SCHEMA, raw)


def _package_body(
        receipt, evidence_references, claim, projection, proof_reference,
        proof_path):
    claim_reference = _document_reference(
        claim, "claim_id", CLAIMS.CLAIM_SCHEMA)
    projection_reference = _projection_reference(projection)
    body = receipt["body"]
    return {
        "schema": BODY_SCHEMA,
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "edge_profile": BINDING.EDGE_PROFILE,
        "level": _level(receipt),
        "construction_presentation": _copy_exact(
            body["construction_presentation"]),
        "category_output": _copy_exact(body["category_output"]),
        "fusion_parent_support": _copy_exact(body["fusion_parent_support"]),
        "binding_receipt": _binding_reference(receipt),
        "binding_evidence_artifacts": _copy_exact(evidence_references),
        "edge_claim": claim_reference,
        "edge_projection": projection_reference,
        "edge_proof_package": _copy_exact(proof_reference),
        "edge_proof_path": proof_path,
        "binding_evidence_artifact_count": len(evidence_references),
        "binding_evidence_reference_accounting_complete": True,
        "binding_evidence_bytes_reopened": True,
        "live_binding_credential_required_at_issuance": True,
        "live_binding_credential_serialized": False,
        "issuance_history_authenticated": False,
        "durable_validation_replays_structure_only": True,
        "category_algebra_recomputed": False,
        "proposal_edge_claim_record_established": True,
        "independent_construction_replay_completed": False,
        "scientific_edge_admission_established": False,
        "product_edge_adequacy_established": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }


def validate_package(document):
    try:
        exact = _copy_exact(document)
        _schema_validate(exact)
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, A1ConstructionEdgeClaimRejected):
            raise
        raise A1ConstructionEdgeClaimRejected(
            "invalid A1 construction-edge package") from exc
    body = exact["body"]
    if (
            exact["schema"] != SCHEMA or
            body["schema"] != BODY_SCHEMA or
            body["authority"] != AUTHORITY or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS) or
            exact["edge_claim_package_id"] != _content_id(
                PACKAGE_PREFIX, PACKAGE_TAG, body)):
        raise A1ConstructionEdgeClaimRejected(
            "construction-edge package crossed its authority or address")
    return exact


def package_reference(document):
    """Return the exact typed reference used by downstream additive layers."""
    return _document_reference(
        validate_package(document), "edge_claim_package_id", SCHEMA)


def _reopen_package_with_artifacts(document, artifacts):
    """Replay one package and retain its process-local Atlas contexts."""
    exact = validate_package(document)
    if not isinstance(artifacts, Mapping) or any(
            not isinstance(key, str) or not isinstance(raw, bytes)
            for key, raw in artifacts.items()):
        raise A1ConstructionEdgeClaimRejected(
            "construction-edge artifacts are not an exact byte map")
    package_raw = artifacts.get(exact["edge_claim_package_id"])
    if package_raw != CI.canonical_bytes(exact):
        raise A1ConstructionEdgeClaimRejected(
            "construction-edge package bytes are absent or changed")
    body = exact["body"]

    def load(reference, schema, label):
        _reference(reference, schema, label)
        try:
            raw = artifacts[reference["artifact_id"]]
        except KeyError as exc:
            raise A1ConstructionEdgeClaimRejected(label + " is absent") from exc
        _reference_matches_raw(reference, raw, label)
        try:
            return CI.loads_exact_json(raw.decode("utf-8")), raw
        except (TypeError, UnicodeError, ValueError) as exc:
            raise A1ConstructionEdgeClaimRejected(
                label + " is not exact JSON") from exc

    receipt, _receipt_raw = load(
        body["binding_receipt"], BINDING.RECEIPT_SCHEMA, "binding receipt")
    receipt = BINDING.validate_receipt(receipt)
    evidence_references, _evidence_raw = _exact_binding_artifacts(
        receipt, artifacts)
    if evidence_references != body["binding_evidence_artifacts"]:
        raise A1ConstructionEdgeClaimRejected(
            "binding evidence reference accounting changed")
    passive = _replay_passive_projection(receipt)
    parts = _edge_parts(receipt, passive, evidence_references)

    claim, _claim_raw = load(
        body["edge_claim"], CLAIMS.CLAIM_SCHEMA, "edge claim")
    projection, _projection_raw = load(
        body["edge_projection"], EDGES.EDGE_RECORD_PROJECTION_SCHEMA,
        "edge projection")
    proof, proof_raw = load(
        body["edge_proof_package"], PROOF_SCHEMA, "edge proof package")
    try:
        assertion = claim["canonical_identity"]["payload"]["assertion"]
    except (KeyError, TypeError) as exc:
        raise A1ConstructionEdgeClaimRejected(
            "edge claim lacks its exact assertion") from exc
    expected_proof_document = _proof_document(parts, passive, assertion)
    if proof != expected_proof_document:
        raise A1ConstructionEdgeClaimRejected(
            "edge proof package differs from the exact binding")
    expected_proof = {"document": expected_proof_document}
    proof_by_path = {body["edge_proof_path"]: proof_raw}
    context = _claim_context(parts, proof_by_path, expected_proof)
    try:
        CLAIMS.validate_claim_record(claim, context)
        wanted_projection = EDGES.project_edge_claim(
            claim, claim_context=context, edge_context=parts["edge_context"])
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeClaimRejected(
            "edge claim failed exact Atlas replay") from exc
    if projection != wanted_projection:
        raise A1ConstructionEdgeClaimRejected(
            "edge projection differs from its exact claim record")
    wanted_body = _package_body(
        receipt, evidence_references, claim, projection,
        body["edge_proof_package"], body["edge_proof_path"])
    if body != wanted_body:
        raise A1ConstructionEdgeClaimRejected(
            "construction-edge package differs from its exact closure")
    expected_artifact_ids = {
        exact["edge_claim_package_id"],
        body["binding_receipt"]["artifact_id"],
        body["edge_claim"]["artifact_id"],
        body["edge_projection"]["artifact_id"],
        body["edge_proof_package"]["artifact_id"],
        *(reference["artifact_id"]
          for reference in body["binding_evidence_artifacts"]),
    }
    if set(artifacts) != expected_artifact_ids:
        raise A1ConstructionEdgeClaimRejected(
            "construction-edge retained artifact closure is not exact")
    return {
        "package": exact,
        "claim": claim,
        "projection": projection,
        "claim_context": context,
        "edge_context": parts["edge_context"],
    }


def validate_package_with_artifacts(document, artifacts):
    """Replay exact retained structure, never live issuance or mathematics."""
    return _reopen_package_with_artifacts(document, artifacts)["package"]


def issue_after_validated_binding(
        receipt, *, credential_capability, binding_evidence_artifacts):
    """Issue one proposal claim after reopening the live binding gate."""
    try:
        validated = BINDING.validate_operational_receipt(
            receipt, credential_capability=credential_capability)
        passive = BINDING.project_internal_category_construction(
            validated, credential_capability=credential_capability)
    except (KeyError, TypeError, ValueError) as exc:
        raise A1ConstructionEdgeClaimRejected(
            "construction edge requires a live validated A1 binding") from exc
    evidence_references, evidence_artifacts = _exact_binding_artifacts(
        validated, binding_evidence_artifacts)
    parts = _edge_parts(validated, passive, evidence_references)
    claim_parts = _claim_documents(parts, passive)
    body = _package_body(
        validated, evidence_references, claim_parts["claim"],
        claim_parts["projection"], claim_parts["proof_reference"],
        claim_parts["proof_path"])
    package = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "edge_claim_package_id": _content_id(
            PACKAGE_PREFIX, PACKAGE_TAG, body),
        "body": body,
    }
    package = validate_package(package)
    assignments = dict(evidence_artifacts)
    receipt_raw = CI.canonical_bytes(validated)
    _put_reference(
        assignments, body["binding_receipt"], receipt_raw,
        "binding receipt")
    _put_reference(
        assignments, body["edge_claim"],
        CI.canonical_bytes(claim_parts["claim"]), "edge claim")
    _put_reference(
        assignments, body["edge_projection"],
        CI.canonical_bytes(claim_parts["projection"]), "edge projection")
    _put_reference(
        assignments, body["edge_proof_package"],
        claim_parts["proof_raw"], "edge proof package")
    _put_raw(
        assignments, package["edge_claim_package_id"],
        CI.canonical_bytes(package))
    return ResolvedA1ConstructionEdgeClaim(
        package, assignments, _factory_token=_FACTORY_TOKEN)


class ResolvedA1ConstructionEdgeClaim:
    """Immutable process-local package plus its exact replay byte map."""

    __slots__ = ("_document_raw", "_artifacts", "_sealed")

    def __init__(self, document, artifacts, *, _factory_token=None):
        if _factory_token is not _FACTORY_TOKEN:
            raise A1ConstructionEdgeClaimRejected(
                "construction-edge resolved packages require the live issuer")
        exact = validate_package_with_artifacts(document, artifacts)
        object.__setattr__(self, "_document_raw", CI.canonical_bytes(exact))
        object.__setattr__(self, "_artifacts", dict(artifacts))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("construction-edge packages are immutable")

    def __reduce__(self):
        raise TypeError("construction-edge packages are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("construction-edge packages are process-local")

    @property
    def document(self):
        return validate_package(
            CI.loads_exact_json(self._document_raw.decode("utf-8")))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifacts))

    def artifact_bytes(self, artifact_id):
        try:
            return bytes(self._artifacts[artifact_id])
        except KeyError as exc:
            raise A1ConstructionEdgeClaimRejected(
                "construction-edge artifact is absent") from exc


def reopen_resolved_atlas_claim(resolved):
    """Reopen the exact MC-4 claim and its runtime-only validation contexts.

    The contexts are derived again from retained bytes.  They grant no
    admission or persistence authority and exist only for a downstream
    process-local selected-scope adapter.
    """
    if type(resolved) is not ResolvedA1ConstructionEdgeClaim:
        raise A1ConstructionEdgeClaimRejected(
            "Atlas claim reopen requires an exact resolved edge package")
    artifacts = {
        artifact_id: resolved.artifact_bytes(artifact_id)
        for artifact_id in resolved.artifact_ids
    }
    return _reopen_package_with_artifacts(resolved.document, artifacts)
