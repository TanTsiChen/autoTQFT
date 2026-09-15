"""Additive proposal-accounting v2 candidate for ADR 0039.

The v1 proposal bundle conflates complete presentations observed at a solver
adapter's normal-return boundary with solver-internal raw candidates.  This
module leaves v1 bytes and validation unchanged and defines a candidate v2
boundary that records only what the adapter can observe exactly.

The document is proposal-only.  Its invocation rows are adapter declarations
bound to exact return-batch artifacts; a later producer-specific replay must
authenticate those artifacts against the declared rows.  The generic contract
therefore does not claim D5 lossless-accounting authority.  In particular, a
normal return with no complete presentations is not an empty-locus proof, and
none of the accounting states grants coverage, C8, identity, admission,
writer, or product authority.
"""

from autotqft.completion import contract as COMPLETION
import functools
import hashlib
import os

import jsonschema

from autotqft.evidence import exact_json as CI
import solver_verifier_contract as V1


SCHEMA = "scientific-solver-proposal-bundle@v2-candidate"
AUTHORITY = (
    "untrusted_solver_proposals_adapter_declared_normal_return_"
    "pending_return_artifact_replay_no_verdict_no_identity_no_admission_"
    "no_writer")
CANONICALIZER = "autotqft-exact-json@v1"
DIGEST_ALGORITHM = "sha256"

NORMAL_RETURN = "NORMAL_RETURN"
NO_NORMAL_RETURN = "NO_NORMAL_RETURN"
BOUNDARY_OUTCOMES = {NORMAL_RETURN, NO_NORMAL_RETURN}

RAW_NOT_EXPOSED = "NOT_EXPOSED"
RAW_NOT_APPLICABLE_CONSTRUCTOR = (
    "NOT_APPLICABLE_NON_ENUMERATIVE_CONSTRUCTOR")
RAW_DISPOSITION_MANIFEST_BOUND = "DISPOSITION_MANIFEST_BOUND"
RAW_ACCOUNTING_STATES = {
    RAW_NOT_EXPOSED,
    RAW_NOT_APPLICABLE_CONSTRUCTOR,
    RAW_DISPOSITION_MANIFEST_BOUND,
}

LEGACY_V1_OPAQUE_TRUE = "LEGACY_V1_OPAQUE_TRUE"
LEGACY_V1_OPAQUE_FALSE = "LEGACY_V1_OPAQUE_FALSE"

INVOCATION_DECLARATION_STATE = (
    "ADAPTER_DECLARED_PENDING_RETURN_ARTIFACT_REPLAY")

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_solver_proposal_bundle_v2_candidate.schema.json")


class ProposalBundleV2Rejected(ValueError):
    """The v2 proposal bundle or its linked request is inconsistent."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


@functools.lru_cache(maxsize=1)
def _schema_validator():
    with open(_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = CI.loads_exact_json(handle.read())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _bundle_id(body):
    return "solver-proposal-bundle-v2-sha256-" + _sha256(
        CI.canonical_bytes([
            "autotqft-scientific-execution-contract@v2",
            SCHEMA,
            body,
        ]))


def _invocation_id(body):
    return "solver-invocation-sha256-" + _sha256(
        CI.canonical_bytes([
            "autotqft-solver-normal-return-boundary@v2",
            body,
        ]))


def _sorted_unique_strings(values, label, *, allow_empty=True):
    if not isinstance(values, list):
        raise ProposalBundleV2Rejected(label + " is not a list")
    if not allow_empty and not values:
        raise ProposalBundleV2Rejected(label + " is empty")
    if any(not isinstance(value, str) or not value for value in values):
        raise ProposalBundleV2Rejected(label + " contains an invalid identity")
    if values != sorted(values) or len(values) != len(set(values)):
        raise ProposalBundleV2Rejected(
            label + " is not a sorted duplicate-free identity list")
    return values


def _validate_references(references, label):
    if not isinstance(references, list):
        raise ProposalBundleV2Rejected(label + " is not a list")
    try:
        for reference in references:
            V1.validate_artifact_reference(reference)
    except (TypeError, ValueError, KeyError) as exc:
        raise ProposalBundleV2Rejected(
            label + " contains an invalid artifact reference") from exc
    ids = [reference["artifact_id"] for reference in references]
    if len(ids) != len(set(ids)):
        raise ProposalBundleV2Rejected(label + " repeats an artifact identity")
    return ids


def build_invocation(
        request, invocation_ordinal, boundary_outcome,
        observed_presentations, return_batch_artifacts):
    """Build one exact adapter invocation boundary.

    A normal-return row declares origin-to-presentation assignments and binds
    the exact returned-batch artifact(s) from which a route-specific replay can
    authenticate them.  A no-normal-return row is a durable operational
    boundary only and therefore carries neither assignments nor return bytes.
    """
    try:
        COMPLETION.validate_request(request)
    except (TypeError, ValueError, KeyError) as exc:
        raise ProposalBundleV2Rejected(
            "invocation requires an exact solver request") from exc
    exact_observed = sorted(
        _copy_exact(observed_presentations),
        key=lambda row: (
            row["origin_id"], row["proposal_artifact"]["artifact_id"]))
    exact_return_artifacts = sorted(
        _copy_exact(return_batch_artifacts),
        key=lambda reference: reference["artifact_id"])
    body = {
        "invocation_ordinal": invocation_ordinal,
        "request_reference": V1.document_reference(request),
        "solver_route_profile": request["body"]["solver_route_profile"],
        "input_artifacts": _copy_exact(request["body"]["input_artifacts"]),
        "boundary_outcome": boundary_outcome,
        "return_batch_artifacts": exact_return_artifacts,
        "observed_presentations": exact_observed,
        "observation_state": INVOCATION_DECLARATION_STATE,
        "observation_authentication_authority": False,
    }
    row = {"invocation_id": _invocation_id(body), **body}
    _validate_invocation(row, request)
    return row


def raw_candidates_not_exposed():
    return {
        "state": RAW_NOT_EXPOSED,
        "raw_candidate_disposition_authority": False,
        "c8_set_claim_authority": False,
    }


def raw_candidates_not_applicable_constructor(
        request, constructor_parameter_artifacts,
        construction_ruleset_artifacts):
    return {
        "state": RAW_NOT_APPLICABLE_CONSTRUCTOR,
        "constructor_profile": request["body"]["solver_route_profile"],
        "constructor_parameter_artifacts": _copy_exact(
            constructor_parameter_artifacts),
        "construction_ruleset_artifacts": _copy_exact(
            construction_ruleset_artifacts),
        "family_exhaustion_authority": False,
        "census_authority": False,
        "constructor_semantics_authentication_authority": False,
        "raw_candidate_disposition_authority": False,
        "c8_set_claim_authority": False,
    }


def raw_candidate_disposition_manifest_bound(manifest_reference):
    return {
        "state": RAW_DISPOSITION_MANIFEST_BOUND,
        "disposition_manifest": _copy_exact(manifest_reference),
        "manifest_validation_authority": False,
        "raw_candidate_disposition_authority": False,
        "c8_set_claim_authority": False,
    }


def _validate_invocation(row, request):
    required = {
        "invocation_id", "invocation_ordinal", "request_reference",
        "solver_route_profile", "input_artifacts", "boundary_outcome",
        "return_batch_artifacts", "observed_presentations",
        "observation_state", "observation_authentication_authority",
    }
    if not isinstance(row, dict) or set(row) != required:
        raise ProposalBundleV2Rejected("invocation fields changed")
    if (isinstance(row["invocation_ordinal"], bool) or
            not isinstance(row["invocation_ordinal"], int) or
            row["invocation_ordinal"] <= 0):
        raise ProposalBundleV2Rejected("invocation ordinal is invalid")
    if row["request_reference"] != V1.document_reference(request):
        raise ProposalBundleV2Rejected(
            "invocation does not bind the exact solver request")
    if row["solver_route_profile"] != request["body"]["solver_route_profile"]:
        raise ProposalBundleV2Rejected("invocation changed the solver route")
    _validate_references(row["input_artifacts"], "invocation inputs")
    if row["input_artifacts"] != request["body"]["input_artifacts"]:
        raise ProposalBundleV2Rejected(
            "invocation inputs differ from the exact solver request")
    if row["boundary_outcome"] not in BOUNDARY_OUTCOMES:
        raise ProposalBundleV2Rejected("unknown invocation boundary outcome")
    if (
            row["observation_state"] != INVOCATION_DECLARATION_STATE or
            row["observation_authentication_authority"] is not False):
        raise ProposalBundleV2Rejected(
            "invocation observation acquired authentication authority")
    return_ids = _validate_references(
        row["return_batch_artifacts"], "normal-return batch artifacts")
    if row["return_batch_artifacts"] != sorted(
            row["return_batch_artifacts"],
            key=lambda reference: reference["artifact_id"]):
        raise ProposalBundleV2Rejected(
            "normal-return batch artifacts are not sorted")
    observed = row["observed_presentations"]
    if not isinstance(observed, list) or observed != sorted(
            observed,
            key=lambda assignment: (
                assignment["origin_id"],
                assignment["proposal_artifact"]["artifact_id"])):
        raise ProposalBundleV2Rejected(
            "observed presentation assignments are not sorted")
    origin_ids = []
    for assignment in observed:
        if (
                not isinstance(assignment, dict) or
                set(assignment) != {"origin_id", "proposal_artifact"} or
                not isinstance(assignment["origin_id"], str) or
                not assignment["origin_id"]):
            raise ProposalBundleV2Rejected(
                "observed presentation assignment is malformed")
        try:
            V1.validate_artifact_reference(assignment["proposal_artifact"])
        except (TypeError, ValueError, KeyError) as exc:
            raise ProposalBundleV2Rejected(
                "observed proposal artifact reference is invalid") from exc
        origin_ids.append(assignment["origin_id"])
    if len(origin_ids) != len(set(origin_ids)):
        raise ProposalBundleV2Rejected(
            "one origin appears twice in an invocation")
    if row["boundary_outcome"] == NORMAL_RETURN:
        if not return_ids:
            raise ProposalBundleV2Rejected(
                "a normal return lacks exact returned-batch evidence")
    elif observed or return_ids:
        raise ProposalBundleV2Rejected(
            "a no-normal-return boundary cannot assert rows or return bytes")
    body = {key: value for key, value in row.items()
            if key != "invocation_id"}
    if row["invocation_id"] != _invocation_id(body):
        raise ProposalBundleV2Rejected("invocation identity is stale")
    return row


def _validate_raw_candidate_accounting(accounting, request):
    if not isinstance(accounting, dict):
        raise ProposalBundleV2Rejected(
            "raw-candidate accounting is not an object")
    state = accounting.get("state")
    if state not in RAW_ACCOUNTING_STATES:
        raise ProposalBundleV2Rejected(
            "unknown raw-candidate accounting state")
    if any(accounting.get(field) is not False for field in (
            "raw_candidate_disposition_authority",
            "c8_set_claim_authority")):
        raise ProposalBundleV2Rejected(
            "raw-candidate accounting acquired scientific authority")
    if state == RAW_NOT_EXPOSED:
        expected = {
            "state", "raw_candidate_disposition_authority",
            "c8_set_claim_authority",
        }
    elif state == RAW_DISPOSITION_MANIFEST_BOUND:
        expected = {
            "state", "disposition_manifest", "manifest_validation_authority",
            "raw_candidate_disposition_authority", "c8_set_claim_authority",
        }
        if accounting.get("manifest_validation_authority") is not False:
            raise ProposalBundleV2Rejected(
                "raw disposition manifest acquired validation authority")
        try:
            V1.validate_artifact_reference(accounting["disposition_manifest"])
        except (TypeError, ValueError, KeyError) as exc:
            raise ProposalBundleV2Rejected(
                "raw disposition manifest reference is invalid") from exc
    else:
        expected = {
            "state", "constructor_profile",
            "constructor_parameter_artifacts",
            "construction_ruleset_artifacts", "family_exhaustion_authority",
            "census_authority", "constructor_semantics_authentication_authority",
            "raw_candidate_disposition_authority",
            "c8_set_claim_authority",
        }
        if (
                accounting.get("constructor_profile") !=
                    "a1-wzw-q6j-fr-constructor@v1" or
                request["body"]["solver_route_profile"] !=
                    accounting.get("constructor_profile") or
                request["body"]["query_kind"] !=
                    "complete_partial_presentation" or
                accounting.get("family_exhaustion_authority") is not False or
                accounting.get("census_authority") is not False or
                accounting.get(
                    "constructor_semantics_authentication_authority") is not False):
            raise ProposalBundleV2Rejected(
                "non-enumerative constructor accounting is outside its route")
        parameter_ids = _validate_references(
            accounting.get("constructor_parameter_artifacts"),
            "constructor parameter artifacts")
        ruleset_ids = _validate_references(
            accounting.get("construction_ruleset_artifacts"),
            "construction ruleset artifacts")
        if not parameter_ids or not ruleset_ids or set(parameter_ids) & set(ruleset_ids):
            raise ProposalBundleV2Rejected(
                "constructor parameter/ruleset closure is incomplete")
        parameters = accounting["constructor_parameter_artifacts"]
        rulesets = accounting["construction_ruleset_artifacts"]
        if (
                parameters != sorted(
                    parameters, key=lambda reference: reference["artifact_id"]) or
                rulesets != sorted(
                    rulesets, key=lambda reference: reference["artifact_id"])):
            raise ProposalBundleV2Rejected(
                "constructor artifact references are not sorted")
        if any(reference["artifact_schema"] !=
               "symmetry-constructor-parameter@v1-candidate"
               for reference in parameters):
            raise ProposalBundleV2Rejected(
                "constructor parameter artifact profile changed")
        if any(reference["artifact_schema"] !=
               "symmetry-construction-ruleset@v1-candidate"
               for reference in rulesets):
            raise ProposalBundleV2Rejected(
                "constructor ruleset artifact profile changed")
        declared_inputs = sorted(
            parameters + rulesets,
            key=lambda reference: CI.canonical_bytes(reference))
        request_inputs = sorted(
            request["body"]["input_artifacts"],
            key=lambda reference: CI.canonical_bytes(reference))
        if declared_inputs != request_inputs:
            raise ProposalBundleV2Rejected(
                "constructor accounting differs from the request inputs")
    if set(accounting) != expected:
        raise ProposalBundleV2Rejected(
            "raw-candidate accounting fields changed")
    return accounting


def build_solver_proposal_bundle(
        request, execution_outcome, proposals, certificate_candidates,
        resume_frontiers, invocations, raw_candidate_accounting):
    """Build an untrusted v2 proposal bundle with explicit batch boundaries."""
    try:
        COMPLETION.validate_request(request)
    except (TypeError, ValueError, KeyError) as exc:
        raise ProposalBundleV2Rejected(
            "v2 bundle requires an exact solver request") from exc
    exact_proposals = _copy_exact(proposals)
    exact_certificates = _copy_exact(certificate_candidates)
    exact_frontiers = _copy_exact(resume_frontiers)
    exact_invocations = _copy_exact(invocations)
    origins = [
        assignment["origin_id"] for row in exact_invocations
        for assignment in row["observed_presentations"]]
    distinct = len(exact_proposals)
    body = {
        "authority": AUTHORITY,
        "request_reference": V1.document_reference(request),
        "query_kind": request["body"]["query_kind"],
        "source_mode": request["body"]["source_mode"],
        "execution_outcome": execution_outcome,
        "proposals": exact_proposals,
        "certificate_candidates": exact_certificates,
        "resume_frontiers": exact_frontiers,
        "proposal_accounting": {
            "invocations": exact_invocations,
            "adapter_declared_normal_return_presentations_observed": len(origins),
            "complete_presentations_retained": len(origins),
            "distinct_complete_presentations": distinct,
            "byte_duplicate_materializations": len(origins) - distinct,
            "emitted_distinct_proposals": distinct,
            "all_adapter_declared_normal_return_presentations_retained": True,
            "normal_return_observation_authentication_authority": False,
            "d5_lossless_accounting_authority": False,
            "raw_candidate_accounting": _copy_exact(
                raw_candidate_accounting),
        },
        "scientific_verdict": "NONE",
        "search_exhaustion_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": SCHEMA,
        "canonicalizer": CANONICALIZER,
        "digest_algorithm": DIGEST_ALGORITHM,
        "bundle_id": _bundle_id(body),
        "body": body,
    }
    validate_solver_proposal_bundle(document, request)
    return document


def validate_solver_proposal_bundle(document, request):
    """Validate v2 structure and every decidable accounting equality."""
    try:
        COMPLETION.validate_request(request)
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (TypeError, ValueError, KeyError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise ProposalBundleV2Rejected(
            "v2 proposal-bundle structural contract failed") from exc
    if document["bundle_id"] != _bundle_id(document["body"]):
        raise ProposalBundleV2Rejected("v2 proposal-bundle identity is stale")
    body = document["body"]
    if body["request_reference"] != V1.document_reference(request):
        raise ProposalBundleV2Rejected(
            "v2 proposal bundle does not bind the exact request")
    if (
            body["query_kind"] != request["body"]["query_kind"] or
            body["source_mode"] != request["body"]["source_mode"]):
        raise ProposalBundleV2Rejected(
            "v2 proposal bundle changed request semantics")
    if body["execution_outcome"] not in COMPLETION.EXECUTION_OUTCOMES:
        raise ProposalBundleV2Rejected("unknown solver execution outcome")

    proposals = body["proposals"]
    if proposals != sorted(
            proposals, key=lambda row: row["proposal_artifact"]["artifact_id"]):
        raise ProposalBundleV2Rejected("solver proposals are not sorted")
    proposal_ids = []
    proposal_origins = []
    proposal_byte_signatures = []
    expected_assignments = []
    for proposal in proposals:
        try:
            V1.validate_artifact_reference(proposal["proposal_artifact"])
        except (TypeError, ValueError, KeyError) as exc:
            raise ProposalBundleV2Rejected(
                "proposal artifact reference is invalid") from exc
        if (
                proposal["proposal_artifact"]["artifact_schema"] !=
                    request["body"]["presentation_profile"] or
                proposal["proposal_artifact"]["media_type"] !=
                    "application/json"):
            raise ProposalBundleV2Rejected(
                "proposal artifact type differs from the exact request")
        proposal_ids.append(proposal["proposal_artifact"]["artifact_id"])
        proposal_byte_signatures.append((
            proposal["proposal_artifact"]["artifact_schema"],
            proposal["proposal_artifact"]["media_type"],
            proposal["proposal_artifact"]["byte_count"],
            proposal["proposal_artifact"]["sha256"],
        ))
        if proposal["source_mode"] != body["source_mode"]:
            raise ProposalBundleV2Rejected(
                "proposal source mode differs from its request")
        origins = _sorted_unique_strings(
            proposal["origin_ids"], "proposal origins", allow_empty=False)
        proposal_origins.extend(origins)
        expected_assignments.extend({
            "origin_id": origin_id,
            "proposal_artifact": proposal["proposal_artifact"],
        } for origin_id in origins)
    if len(proposal_ids) != len(set(proposal_ids)):
        raise ProposalBundleV2Rejected("duplicate proposal identity")
    if len(proposal_byte_signatures) != len(set(proposal_byte_signatures)):
        raise ProposalBundleV2Rejected(
            "byte-identical complete presentations were not coalesced")
    if len(proposal_origins) != len(set(proposal_origins)):
        raise ProposalBundleV2Rejected(
            "one materialization origin was assigned more than once")

    accounting = body["proposal_accounting"]
    invocations = accounting["invocations"]
    if not invocations:
        raise ProposalBundleV2Rejected(
            "an invoked solver bundle lacks an invocation boundary")
    invocation_assignments = []
    no_return_ordinals = []
    invocation_ids = []
    for expected_ordinal, row in enumerate(invocations, 1):
        _validate_invocation(row, request)
        if row["invocation_ordinal"] != expected_ordinal:
            raise ProposalBundleV2Rejected(
                "invocation ordinals are not continuous")
        invocation_ids.append(row["invocation_id"])
        invocation_assignments.extend(row["observed_presentations"])
        if row["boundary_outcome"] == NO_NORMAL_RETURN:
            no_return_ordinals.append(expected_ordinal)
    if len(invocation_ids) != len(set(invocation_ids)):
        raise ProposalBundleV2Rejected("invocation identity was reused")
    invocation_origins = [
        assignment["origin_id"] for assignment in invocation_assignments]
    if len(invocation_origins) != len(set(invocation_origins)):
        raise ProposalBundleV2Rejected(
            "one origin appears in more than one invocation")
    if no_return_ordinals and no_return_ordinals != [len(invocations)]:
        raise ProposalBundleV2Rejected(
            "a no-normal-return boundary must be unique and final")
    if body["execution_outcome"] == "COMPLETED" and no_return_ordinals:
        raise ProposalBundleV2Rejected(
            "a completed solver cannot retain a no-normal-return boundary")
    assignment_key = lambda assignment: (
        assignment["origin_id"],
        CI.canonical_bytes(assignment["proposal_artifact"]))
    if sorted(invocation_assignments, key=assignment_key) != sorted(
            expected_assignments, key=assignment_key):
        raise ProposalBundleV2Rejected(
            "invocation origin-to-proposal assignments differ from proposals")

    observed = len(invocation_origins)
    distinct = len(proposals)
    expected_counts = {
        "adapter_declared_normal_return_presentations_observed": observed,
        "complete_presentations_retained": observed,
        "distinct_complete_presentations": distinct,
        "byte_duplicate_materializations": observed - distinct,
        "emitted_distinct_proposals": distinct,
    }
    for field, expected in expected_counts.items():
        if accounting[field] != expected:
            raise ProposalBundleV2Rejected(
                "proposal-accounting count is inconsistent: " + field)
    if observed < distinct:
        raise ProposalBundleV2Rejected(
            "distinct proposals exceed observed complete presentations")
    if accounting[
            "all_adapter_declared_normal_return_presentations_retained"] is not True:
        raise ProposalBundleV2Rejected(
            "adapter-declared normal-return proposal retention is not closed")
    if (
            accounting["normal_return_observation_authentication_authority"]
                is not False or
            accounting["d5_lossless_accounting_authority"] is not False):
        raise ProposalBundleV2Rejected(
            "generic proposal accounting acquired D5 authority")
    _validate_raw_candidate_accounting(
        accounting["raw_candidate_accounting"], request)

    certificates = body["certificate_candidates"]
    if certificates != sorted(
            certificates,
            key=lambda row: (
                row["certificate_kind"], row["artifact"]["artifact_id"])):
        raise ProposalBundleV2Rejected(
            "certificate candidates are not sorted")
    certificate_ids = []
    kinds = []
    for candidate in certificates:
        try:
            V1.validate_artifact_reference(candidate["artifact"])
        except (TypeError, ValueError, KeyError) as exc:
            raise ProposalBundleV2Rejected(
                "certificate artifact reference is invalid") from exc
        certificate_ids.append(candidate["artifact"]["artifact_id"])
        kinds.append(candidate["certificate_kind"])
        if candidate["scientific_authority"] is not False:
            raise ProposalBundleV2Rejected(
                "certificate candidate acquired scientific authority")
    if len(certificate_ids) != len(set(certificate_ids)):
        raise ProposalBundleV2Rejected(
            "certificate candidate identity was reused")
    query_kind = body["query_kind"]
    if "solution_family_coverage" in kinds and query_kind != (
            "enumerate_declared_finite_solution_domain"):
        raise ProposalBundleV2Rejected(
            "coverage candidate belongs to the wrong query")
    if "empty_locus" in kinds and (
            query_kind != "propose_empty_domain_certificate" or proposals):
        raise ProposalBundleV2Rejected(
            "empty-locus candidate conflicts with its query or proposals")
    if "equivalence_quotient" in kinds and query_kind != (
            "enumerate_declared_finite_solution_domain"):
        raise ProposalBundleV2Rejected(
            "quotient candidate belongs to the wrong query")
    if any(kind in {"solution_family_coverage", "empty_locus"}
           for kind in kinds) and body["execution_outcome"] != "COMPLETED":
        raise ProposalBundleV2Rejected(
            "set-level candidate requires a completed solver execution")

    _validate_references(body["resume_frontiers"], "resume frontiers")
    if body["resume_frontiers"] != sorted(
            body["resume_frontiers"], key=lambda ref: ref["artifact_id"]):
        raise ProposalBundleV2Rejected("resume frontiers are not sorted")
    return document


def normalized_proposal_accounting(document, request):
    """Return a conservative dual-read view without upgrading v1 meaning."""
    schema = document.get("schema") if isinstance(document, dict) else None
    if schema == SCHEMA:
        validate_solver_proposal_bundle(document, request)
        accounting = document["body"]["proposal_accounting"]
        return {
            "schema": "scientific-proposal-accounting-normalized@v1",
            "source_bundle_schema": SCHEMA,
            "batch_boundary_state": (
                "ADAPTER_DECLARED_V2_PENDING_RETURN_ARTIFACT_REPLAY"),
            "raw_candidate_accounting_state": accounting[
                "raw_candidate_accounting"]["state"],
            "adapter_declared_normal_return_presentations_observed": accounting[
                "adapter_declared_normal_return_presentations_observed"],
            "legacy_complete_presentations_materialized": None,
            "distinct_complete_presentations": accounting[
                "distinct_complete_presentations"],
            "normal_return_observation_authentication_authority": False,
            "d5_lossless_accounting_authority": False,
            "raw_candidate_disposition_authority": False,
            "c8_set_claim_authority": False,
        }
    if schema == V1.BUNDLE_SCHEMA:
        try:
            COMPLETION.validate_bundle(document, request)
        except (TypeError, ValueError, KeyError) as exc:
            raise ProposalBundleV2Rejected(
                "legacy v1 proposal bundle is invalid") from exc
        accounting = document["body"]["materialization_accounting"]
        state = (
            LEGACY_V1_OPAQUE_TRUE
            if accounting["all_raw_candidate_dispositions_accounted"] else
            LEGACY_V1_OPAQUE_FALSE)
        return {
            "schema": "scientific-proposal-accounting-normalized@v1",
            "source_bundle_schema": V1.BUNDLE_SCHEMA,
            "batch_boundary_state": "NOT_EXPRESSED_IN_V1",
            "raw_candidate_accounting_state": state,
            "adapter_declared_normal_return_presentations_observed": None,
            "legacy_complete_presentations_materialized": accounting[
                "complete_presentations_materialized"],
            "distinct_complete_presentations": accounting[
                "distinct_complete_presentations"],
            "normal_return_observation_authentication_authority": False,
            "d5_lossless_accounting_authority": False,
            "raw_candidate_disposition_authority": False,
            "c8_set_claim_authority": False,
        }
    raise ProposalBundleV2Rejected("unsupported proposal-bundle schema")
