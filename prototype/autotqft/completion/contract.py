"""Exact completion requests, origins and both retained proposal-accounting formats.

Legacy v1 counts remain opaque. V2 binds declared normal returns separately
from raw candidates; neither format proves validity, coverage or provenance.
"""

from __future__ import annotations

import functools
import hashlib
import math
from pathlib import Path

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE


REQUEST_SCHEMA = "scientific-solver-request@v1-candidate"
BUNDLE_SCHEMA = "scientific-solver-proposal-bundle@v1-candidate"
ORIGIN_SCHEMA = "scientific-proposal-origin@v1-candidate"
CANONICALIZER = "autotqft-exact-json@v1"
DIGEST_ALGORITHM = "sha256"
_REQUEST_AUTHORITY = (
    "untrusted_solver_request_no_verdict_no_identity_no_admission_no_writer")
_BUNDLE_AUTHORITY = (
    "untrusted_solver_proposals_no_verdict_no_identity_no_admission_no_writer")
QUERY_SCOPE = {
    "find_one_presentation": "one_presentation_existence_search_no_family_claim",
    "complete_partial_presentation": "declared_partial_coordinate_completion_no_family_claim",
    "enumerate_declared_finite_solution_domain": "declared_finite_solution_domain_exhaustion",
    "propose_empty_domain_certificate": "declared_finite_solution_domain_emptiness",
}
SOURCE_MODES = {
    "source_blind_discovery", "source_blind_production",
    "external_validation_no_ingest", "synthetic_regression",
}
EXECUTION_OUTCOMES = {
    "COMPLETED", "RESOURCE_STOPPED", "INTERRUPTED", "UNSUPPORTED",
    "IMPLEMENTATION_FAILURE",
}
BUNDLE_V2_SCHEMA = "scientific-solver-proposal-bundle@v2-candidate"

_BUNDLE_V2_AUTHORITY = (
    "untrusted_solver_proposals_adapter_declared_normal_return_"
    "pending_return_artifact_replay_no_verdict_no_identity_no_admission_"
    "no_writer")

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

_PROTOTYPE = Path(__file__).resolve().parents[2]
_SCHEMA_PATHS = {
    REQUEST_SCHEMA: (
        _PROTOTYPE / "schemas" /
        "scientific_solver_request_v1_candidate.schema.json"),
    BUNDLE_SCHEMA: (
        _PROTOTYPE / "schemas" /
        "scientific_solver_proposal_bundle_v1_candidate.schema.json"),
    BUNDLE_V2_SCHEMA: (_PROTOTYPE / "schemas" /
                       "scientific_solver_proposal_bundle_v2_candidate.schema.json"),
}
_ID_FIELDS = {
    REQUEST_SCHEMA: ("request_id", "solver-request-sha256-"),
    BUNDLE_SCHEMA: ("bundle_id", "solver-proposal-bundle-sha256-"),
    BUNDLE_V2_SCHEMA: ("bundle_id", "solver-proposal-bundle-v2-sha256-"),
}


class CompletionContractRejected(ValueError):
    """A request or complete-proposal accounting contract failed."""


@functools.lru_cache(maxsize=3)
def _validator(schema_name):
    schema = CI.loads_exact_json(
        _SCHEMA_PATHS[schema_name].read_text(encoding="utf-8"))
    if schema_name == BUNDLE_V2_SCHEMA:
        jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _digest(schema_name, body):
    version = 2 if schema_name == BUNDLE_V2_SCHEMA else 1
    return hashlib.sha256(CI.canonical_bytes([
        f"autotqft-scientific-execution-contract@v{version}",
        schema_name,
        body,
    ])).hexdigest()


def _mint(schema_name, body):
    field, prefix = _ID_FIELDS[schema_name]
    exact = REFERENCE.copy_exact(body)
    return {
        "schema": schema_name,
        "canonicalizer": CANONICALIZER,
        "digest_algorithm": DIGEST_ALGORITHM,
        field: prefix + _digest(schema_name, exact),
        "body": exact,
    }


def _validate_shape_and_id(document, schema_name):
    try:
        CI.canonical_bytes(document)
        _validator(schema_name).validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise CompletionContractRejected(
            schema_name + " structural contract failed") from exc
    field, prefix = _ID_FIELDS[schema_name]
    if document[field] != prefix + _digest(schema_name, document["body"]):
        raise CompletionContractRejected(
            schema_name + " identifier does not bind its complete body")


def _artifact_ids(references, label):
    for reference in references:
        REFERENCE.validate(reference)
    identifiers = [reference["artifact_id"] for reference in references]
    if len(set(identifiers)) != len(identifiers):
        raise CompletionContractRejected(label + " repeats an artifact identity")
    return identifiers


def _require_sorted(values, key, label):
    if values != sorted(values, key=key):
        raise CompletionContractRejected(label + " is not in canonical order")


def default_operational_controls():
    """Operational defaults impose no wall-time or memory stop."""
    return {
        "diagnostic_wall_time_stop_seconds": None,
        "diagnostic_process_tree_memory_stop_bytes": None,
        "worker_count": 1,
        "on_operational_stop": (
            "retain_materialized_proposals_and_report_no_verdict"),
        "scientific_scope_effect": "none",
        "time_for_space_substitution": False,
    }


def operational_controls(
        wall_time_stop_seconds=None, process_tree_memory_stop_bytes=None,
        worker_count=1):
    """Bind exact operational controls without giving them scientific effect."""
    wall_time = wall_time_stop_seconds
    if isinstance(wall_time, float):
        if not math.isfinite(wall_time) or wall_time <= 0:
            raise CompletionContractRejected(
                "operational wall-time stop must be positive or absent")
        numerator, denominator = wall_time.as_integer_ratio()
        wall_time = {
            "schema": "exact-rational-duration-seconds@v1",
            "numerator_seconds": numerator, "denominator": denominator,
        }
    controls = default_operational_controls()
    controls["diagnostic_wall_time_stop_seconds"] = wall_time
    controls["diagnostic_process_tree_memory_stop_bytes"] = process_tree_memory_stop_bytes
    controls["worker_count"] = worker_count
    if (isinstance(wall_time, bool) or
            (wall_time is not None and not isinstance(wall_time, (int, dict)))):
        raise CompletionContractRejected(
            "operational wall-time stop has no exact representation")
    return controls


def build_request(
        target_profile, presentation_profile, input_artifacts,
        exact_coordinate_domain, solver_route_profile, equivalence_profile,
        source_mode, *, query_kind="complete_partial_presentation",
        operational_controls=None):
    if query_kind not in QUERY_SCOPE:
        raise CompletionContractRejected("unknown solver query kind")
    body = {
        "authority": _REQUEST_AUTHORITY,
        "query_kind": query_kind,
        "scientific_scope": QUERY_SCOPE[query_kind],
        "target_profile": target_profile,
        "presentation_profile": presentation_profile,
        "input_artifacts": REFERENCE.copy_exact(input_artifacts),
        "exact_coordinate_domain": REFERENCE.copy_exact(
            exact_coordinate_domain),
        "solver_route_profile": solver_route_profile,
        "equivalence_profile": equivalence_profile,
        "source_mode": source_mode,
        "output_retention": (
            "all_materialized_complete_presentations_accounted"),
        "operational_controls": REFERENCE.copy_exact(
            default_operational_controls()
            if operational_controls is None else operational_controls),
        "verdict_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = _mint(REQUEST_SCHEMA, body)
    return validate_request(document)


def validate_request(document):
    _validate_shape_and_id(document, REQUEST_SCHEMA)
    body = document["body"]
    if (
            body["authority"] != _REQUEST_AUTHORITY or
            body["scientific_scope"] != QUERY_SCOPE[body["query_kind"]] or
            body["source_mode"] not in SOURCE_MODES or
            body["operational_controls"]["scientific_scope_effect"] != "none"):
        raise CompletionContractRejected("completion request changed")
    _artifact_ids(body["input_artifacts"], "completion input artifacts")
    REFERENCE.validate(body["exact_coordinate_domain"])
    return document


def document_reference(document):
    if document.get("schema") == REQUEST_SCHEMA:
        validate_request(document)
        field = "request_id"
    elif document.get("schema") == BUNDLE_SCHEMA:
        raise CompletionContractRejected(
            "bundle reference requires its exact request")
    else:
        raise CompletionContractRejected("unknown completion contract")
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(document[field], document["schema"], raw)


def bundle_reference(document, request):
    validate_bundle(document, request)
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(document["bundle_id"], BUNDLE_SCHEMA, raw)


def build_bundle(
        request, execution_outcome, proposals, raw_engine_candidates_seen,
        complete_presentations_materialized,
        all_raw_candidate_dispositions_accounted, *, certificate_candidates=(),
        resume_frontiers=()):
    validate_request(request)
    exact_proposals = REFERENCE.copy_exact(proposals)
    distinct = len(exact_proposals)
    body = {
        "authority": _BUNDLE_AUTHORITY,
        "request_reference": document_reference(request),
        "query_kind": request["body"]["query_kind"],
        "source_mode": request["body"]["source_mode"],
        "execution_outcome": execution_outcome,
        "proposals": exact_proposals,
        "certificate_candidates": REFERENCE.copy_exact(certificate_candidates),
        "resume_frontiers": REFERENCE.copy_exact(resume_frontiers),
        "materialization_accounting": {
            "raw_engine_candidates_seen": raw_engine_candidates_seen,
            "complete_presentations_materialized": (
                complete_presentations_materialized),
            "distinct_complete_presentations": distinct,
            "byte_duplicate_materializations": (
                complete_presentations_materialized - distinct),
            "emitted_distinct_proposals": distinct,
            "all_materialized_complete_presentations_accounted": True,
            "all_raw_candidate_dispositions_accounted": (
                all_raw_candidate_dispositions_accounted),
        },
        "scientific_verdict": "NONE",
        "search_exhaustion_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = _mint(BUNDLE_SCHEMA, body)
    return validate_bundle(document, request)


def _bundle_context(document, request, schema):
    validate_request(request)
    _validate_shape_and_id(document, schema)
    body = document["body"]
    authority = _BUNDLE_AUTHORITY if schema == BUNDLE_SCHEMA else _BUNDLE_V2_AUTHORITY
    request_reference = REFERENCE.build(
        request["request_id"], REQUEST_SCHEMA, CI.canonical_bytes(request))
    if (body["authority"] != authority or
            body["request_reference"] != request_reference or
            body["query_kind"] != request["body"]["query_kind"] or
            body["source_mode"] != request["body"]["source_mode"] or
            body["execution_outcome"] not in EXECUTION_OUTCOMES):
        raise CompletionContractRejected(
            "completion bundle changed its exact request or scope")
    return body


def _proposal_ownership(body):
    proposals = body["proposals"]
    _require_sorted(proposals,
                    lambda row: row["proposal_artifact"]["artifact_id"],
                    "completion proposals")
    _artifact_ids([row["proposal_artifact"] for row in proposals],
                  "completion proposals")
    origin_ids = []
    for proposal in proposals:
        if proposal["source_mode"] != body["source_mode"]:
            raise CompletionContractRejected("proposal source mode differs from its request")
        _require_sorted(proposal["origin_ids"], lambda value: value, "proposal origins")
        origin_ids.extend(proposal["origin_ids"])
    if len(set(origin_ids)) != len(origin_ids):
        raise CompletionContractRejected(
            "one materialization origin was assigned more than once")
    return origin_ids


def _certificate_scope(body):
    certificates = body["certificate_candidates"]
    _require_sorted(certificates,
                    lambda item: (item["certificate_kind"], item["artifact"]["artifact_id"]),
                    "certificate candidates")
    _artifact_ids([item["artifact"] for item in certificates], "certificate candidates")
    kinds = {item["certificate_kind"] for item in certificates}
    query_kind = body["query_kind"]
    if ("solution_family_coverage" in kinds and
            query_kind != "enumerate_declared_finite_solution_domain"):
        raise CompletionContractRejected(
            "coverage candidate belongs to the wrong solver query")
    if ("empty_locus" in kinds and
            (query_kind != "propose_empty_domain_certificate" or body["proposals"])):
        raise CompletionContractRejected(
            "empty-locus candidate conflicts with its query or proposals")
    if ("equivalence_quotient" in kinds and
            query_kind != "enumerate_declared_finite_solution_domain"):
        raise CompletionContractRejected(
            "quotient candidate belongs to the wrong solver query")
    _require_sorted(body["resume_frontiers"], lambda ref: ref["artifact_id"], "resume frontiers")
    _artifact_ids(body["resume_frontiers"], "resume frontiers")
    return kinds


def validate_bundle(document, request):
    body = _bundle_context(document, request, BUNDLE_SCHEMA)
    proposals = body["proposals"]
    origin_ids = _proposal_ownership(body)
    accounting = body["materialization_accounting"]
    materialized = accounting["complete_presentations_materialized"]
    distinct = accounting["distinct_complete_presentations"]
    duplicates = accounting["byte_duplicate_materializations"]
    if (materialized != len(origin_ids) or distinct != len(proposals) or
            accounting["emitted_distinct_proposals"] != len(proposals) or
            duplicates != materialized - distinct or duplicates < 0 or
            accounting["raw_engine_candidates_seen"] < materialized):
        raise CompletionContractRejected("complete proposal accounting is inconsistent")
    kinds = _certificate_scope(body)
    if kinds & {"solution_family_coverage", "empty_locus"} and (
            body["execution_outcome"] != "COMPLETED" or
            accounting["all_raw_candidate_dispositions_accounted"] is not True):
        raise CompletionContractRejected("set-level certificate candidate lacks completed raw accounting")
    return document


def loads_exact_document(raw, request=None):
    if not isinstance(raw, bytes):
        raise CompletionContractRejected("completion contract requires bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, ValueError) as exc:
        raise CompletionContractRejected(
            "completion contract is not exact UTF-8 JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CompletionContractRejected(
            "completion contract bytes are not canonical exact JSON")
    if document.get("schema") == REQUEST_SCHEMA:
        return validate_request(document)
    if document.get("schema") == BUNDLE_SCHEMA and request is not None:
        return validate_bundle(document, request)
    raise CompletionContractRejected("unknown or unbound completion contract")


def validate_artifact_bytes(reference, raw, label):
    """Require one reference to bind the supplied immutable bytes exactly."""
    if not isinstance(raw, bytes):
        raise CompletionContractRejected(label + " bytes are not frozen")
    try:
        expected = REFERENCE.build(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CompletionContractRejected(
            label + " artifact reference is invalid") from exc
    if expected != reference:
        raise CompletionContractRejected(
            label + " bytes differ from their artifact reference")


def build_origin(
        lane, route, source_mode, input_references, producer_artifacts,
        raw_origin_id, solver_index, proposal_reference):
    """Bind recorded origin fields; this does not replay a constructor."""
    body = {
        "authority": (
            "untrusted_proposal_origin_no_verdict_no_identity_no_writer"),
        "lane": lane,
        "route": route,
        "source_mode": source_mode,
        "input_artifacts": REFERENCE.copy_exact(input_references),
        "producer_artifacts": REFERENCE.copy_exact(producer_artifacts),
        "raw_origin_id": raw_origin_id,
        "solver_index": solver_index,
        "proposal_artifact": REFERENCE.copy_exact(proposal_reference),
        "scientific_verdict": "NONE",
        "coverage_authority": False,
        "equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    origin_id = "proposal-origin-sha256-" + hashlib.sha256(
        CI.canonical_bytes([
            "autotqft-scientific-proposal-origin@v1", body])).hexdigest()
    return {
        "schema": ORIGIN_SCHEMA,
        "canonicalizer": CANONICALIZER,
        "digest_algorithm": DIGEST_ALGORITHM,
        "origin_id": origin_id,
        "body": body,
    }


def presentation_reference(raw, presentation_profile):
    """The same typed complete-presentation identity on materialize and read."""
    digest = hashlib.sha256(CI.canonical_bytes([
        "autotqft-solver-proposal-artifact@v1", presentation_profile,
        len(raw), hashlib.sha256(raw).hexdigest(),
    ])).hexdigest()
    return REFERENCE.build(
        "solver-proposal-sha256-" + digest, presentation_profile, raw)


def project_materializations(request, rows, *, lane, producer_artifacts):
    """Project every returned row to exact proposals and content-bound origins.

    Materialization and recorded-return replay use this same pure operation;
    it is not an independent mathematical check or a persistence boundary.
    The caller validates the request and producer references. Byte duplicates
    share a proposal, never an origin or a solver-order observation.
    """
    if not isinstance(rows, list):
        raise CompletionContractRejected("materialized proposal rows are not a list")
    body = request["body"]
    references_by_key, bytes_by_key, origins_by_key = {}, {}, {}
    reconstructed, origin_documents = [], {}
    for solver_index, row in enumerate(rows, 1):
        try:
            raw_origin_id = row["origin_id"]
            spec_raw = CI.canonical_bytes(row["spec"])
        except (KeyError, TypeError, ValueError) as exc:
            raise CompletionContractRejected(
                "materialized proposal row is malformed") from exc
        if not isinstance(raw_origin_id, str) or not raw_origin_id:
            raise CompletionContractRejected("materialized proposal origin is absent")
        key = (len(spec_raw), hashlib.sha256(spec_raw).hexdigest())
        prior = bytes_by_key.get(key)
        if prior is not None and prior != spec_raw:
            raise CompletionContractRejected(
                "proposal digest collision has unequal exact bytes")
        bytes_by_key[key] = spec_raw
        reference = references_by_key.get(key)
        if reference is None:
            reference = presentation_reference(spec_raw, body["presentation_profile"])
            references_by_key[key] = reference
            origins_by_key[key] = []
        origin = build_origin(
            lane, body["solver_route_profile"], body["source_mode"],
            body["input_artifacts"], producer_artifacts,
            raw_origin_id, solver_index, reference)
        origin_raw = CI.canonical_bytes(origin)
        origin_reference = REFERENCE.build(
            origin["origin_id"], ORIGIN_SCHEMA, origin_raw)
        if origin["origin_id"] in origin_documents:
            raise CompletionContractRejected("two returned rows minted one origin identity")
        origin_documents[origin["origin_id"]] = (origin_reference, origin_raw)
        origins_by_key[key].append(origin["origin_id"])
        reconstructed.append({
            "solver_index": solver_index, "raw_origin_id": raw_origin_id,
            "origin_artifact": origin_reference, "proposal_artifact": reference})
    proposals = [{
        "proposal_artifact": reference,
        "origin_ids": sorted(origins_by_key[key]),
        "coordinate_closure": "solver_asserted_complete_unverified",
        "verification_state": "NOT_YET_VERIFIED",
        "source_mode": body["source_mode"],
    } for key, reference in references_by_key.items()]
    proposals.sort(key=lambda row: row["proposal_artifact"]["artifact_id"])
    return {
        "proposals": proposals,
        "proposal_bytes": {reference["artifact_id"]: (reference, bytes_by_key[key])
                           for key, reference in references_by_key.items()},
        "origin_bytes": origin_documents,
        "reconstructed_presentations": reconstructed,
    }


class MaterializedProposalBatch:
    """Process-local exact completion request, proposals, and origins."""

    __slots__ = (
        "_request_raw", "_bundle_raw", "_artifact_bytes", "_detail",
        "_proposal_rows")

    def __init__(self, request_raw, bundle_raw, artifact_bytes, detail):
        self._request_raw = request_raw
        self._bundle_raw = bundle_raw
        self._artifact_bytes = artifact_bytes
        self._detail = detail
        bundle = CI.loads_exact_json(bundle_raw.decode("utf-8"))
        self._proposal_rows = {
            row["proposal_artifact"]["artifact_id"]:
                CI.canonical_bytes(row)
            for row in bundle["body"]["proposals"]
        }

    def __reduce__(self):
        raise TypeError("materialized proposal batches are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("materialized proposal batches are process-local")

    def __copy__(self):
        raise TypeError("materialized proposal batches cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("materialized proposal batches cannot be copied")

    @property
    def request(self):
        return loads_exact_document(self._request_raw)

    @property
    def bundle(self):
        return loads_exact_document(self._bundle_raw, request=self.request)

    @property
    def detail(self):
        return self._detail

    @property
    def proposal_ids(self):
        return tuple(sorted(self._proposal_rows))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise CompletionContractRejected(
                "artifact is outside this materialized proposal batch") \
                from exc

    def proposal(self, proposal_id):
        """Resolve one exact proposal without changing its archive state."""
        try:
            row = CI.loads_exact_json(
                self._proposal_rows[proposal_id].decode("utf-8"))
        except (KeyError, TypeError, UnicodeDecodeError, ValueError) as exc:
            raise CompletionContractRejected(
                "proposal is outside this materialized proposal batch") \
                from exc
        reference = row["proposal_artifact"]
        return reference, self.artifact_bytes(reference["artifact_id"])


def materialize_batch(
        request, materialized_rows, execution_outcome, raw_count, detail, *,
        lane, route, source_mode, presentation_profile, input_artifacts,
        retained_input_bytes, producer_artifacts, retained_producer_bytes,
        certificate_candidates=None, retained_certificate_bytes=(),
        retained_auxiliary_bytes=()):
    """Bind one untrusted normal-return batch without adding a verdict."""
    exact_inputs = REFERENCE.copy_exact(input_artifacts)
    exact_producers = sorted(
        REFERENCE.copy_exact(producer_artifacts),
        key=lambda reference: reference["artifact_id"])
    try:
        if (
                request["body"]["input_artifacts"] != exact_inputs or
                request["body"]["solver_route_profile"] != route or
                request["body"]["presentation_profile"] !=
                    presentation_profile or
                request["body"]["source_mode"] != source_mode):
            raise CompletionContractRejected(
                "completion request and materialized batch differ")
        for reference in exact_inputs + exact_producers:
            REFERENCE.validate(reference)
    except CompletionContractRejected:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise CompletionContractRejected(
            "completion artifact closure is invalid") from exc
    input_ids = [reference["artifact_id"] for reference in exact_inputs]
    producer_ids = [
        reference["artifact_id"] for reference in exact_producers]
    if (
            len(input_ids) != len(set(input_ids)) or
            len(producer_ids) != len(set(producer_ids)) or
            not producer_ids or
            set(input_ids) != {
                reference["artifact_id"]
                for reference, _raw in retained_input_bytes} or
            set(producer_ids) != {
                reference["artifact_id"]
                for reference, _raw in retained_producer_bytes}):
        raise CompletionContractRejected(
            "retained completion artifact closure is incomplete")
    projection = project_materializations(
        request, materialized_rows, lane=lane, producer_artifacts=exact_producers)
    exact_certificates = sorted(
        REFERENCE.copy_exact([] if certificate_candidates is None else certificate_candidates),
        key=lambda row: (row["certificate_kind"], row["artifact"]["artifact_id"]))
    bundle = build_bundle(
        request=request,
        execution_outcome=execution_outcome,
        proposals=projection["proposals"],
        certificate_candidates=exact_certificates,
        raw_engine_candidates_seen=raw_count,
        complete_presentations_materialized=len(materialized_rows),
        all_raw_candidate_dispositions_accounted=True)
    request_raw = CI.canonical_bytes(request)
    bundle_raw = CI.canonical_bytes(bundle)
    artifacts = {}

    def put(reference, raw):
        prior = artifacts.get(reference["artifact_id"])
        if prior is not None and prior != raw:
            raise CompletionContractRejected(
                "completion artifact collision has unequal bytes")
        artifacts[reference["artifact_id"]] = raw

    put(document_reference(request), request_raw)
    put(bundle_reference(bundle, request), bundle_raw)
    for reference, raw in retained_input_bytes:
        validate_artifact_bytes(reference, raw, "completion input")
        put(reference, raw)
    for reference, raw in retained_producer_bytes:
        validate_artifact_bytes(
            reference, raw, "completion producer output")
        put(reference, raw)
    expected_certificate_ids = {row["artifact"]["artifact_id"] for row in exact_certificates}
    if expected_certificate_ids != {ref["artifact_id"] for ref, _ in retained_certificate_bytes}:
        raise CompletionContractRejected("proposal batch certificate byte closure is incomplete")
    for reference, raw in retained_certificate_bytes:
        validate_artifact_bytes(reference, raw, "completion certificate candidate")
        put(reference, raw)
    for reference, raw in retained_auxiliary_bytes:
        validate_artifact_bytes(reference, raw, "completion auxiliary evidence")
        put(reference, raw)
    for name in ("proposal_bytes", "origin_bytes"):
        for reference, raw in projection[name].values():
            put(reference, raw)
    expected_origins = {
        origin_id
        for row in bundle["body"]["proposals"]
        for origin_id in row["origin_ids"]}
    if expected_origins != set(projection["origin_bytes"]):
        raise CompletionContractRejected(
            "proposal bundle and content-bound origin closure differ")
    return MaterializedProposalBatch(
        request_raw, bundle_raw, artifacts, detail)


def _invocation_id(body):
    return "solver-invocation-sha256-" + hashlib.sha256(CI.canonical_bytes([
        "autotqft-solver-normal-return-boundary@v2", body])).hexdigest()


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
        validate_request(request)
    except (TypeError, ValueError, KeyError) as exc:
        raise CompletionContractRejected(
            "invocation requires an exact solver request") from exc
    exact_observed = sorted(
        REFERENCE.copy_exact(observed_presentations),
        key=lambda row: (
            row["origin_id"], row["proposal_artifact"]["artifact_id"]))
    exact_return_artifacts = sorted(
        REFERENCE.copy_exact(return_batch_artifacts),
        key=lambda reference: reference["artifact_id"])
    body = {
        "invocation_ordinal": invocation_ordinal,
        "request_reference": document_reference(request),
        "solver_route_profile": request["body"]["solver_route_profile"],
        "input_artifacts": REFERENCE.copy_exact(request["body"]["input_artifacts"]),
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
        "constructor_parameter_artifacts": REFERENCE.copy_exact(
            constructor_parameter_artifacts),
        "construction_ruleset_artifacts": REFERENCE.copy_exact(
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
        "disposition_manifest": REFERENCE.copy_exact(manifest_reference),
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
        raise CompletionContractRejected("invocation fields changed")
    if (isinstance(row["invocation_ordinal"], bool) or
            not isinstance(row["invocation_ordinal"], int) or
            row["invocation_ordinal"] <= 0):
        raise CompletionContractRejected("invocation ordinal is invalid")
    if row["request_reference"] != document_reference(request):
        raise CompletionContractRejected(
            "invocation does not bind the exact solver request")
    if row["solver_route_profile"] != request["body"]["solver_route_profile"]:
        raise CompletionContractRejected("invocation changed the solver route")
    _artifact_ids(row["input_artifacts"], "invocation inputs")
    if row["input_artifacts"] != request["body"]["input_artifacts"]:
        raise CompletionContractRejected(
            "invocation inputs differ from the exact solver request")
    if row["boundary_outcome"] not in BOUNDARY_OUTCOMES:
        raise CompletionContractRejected("unknown invocation boundary outcome")
    if (
            row["observation_state"] != INVOCATION_DECLARATION_STATE or
            row["observation_authentication_authority"] is not False):
        raise CompletionContractRejected(
            "invocation observation acquired authentication authority")
    return_ids = _artifact_ids(
        row["return_batch_artifacts"], "normal-return batch artifacts")
    if row["return_batch_artifacts"] != sorted(
            row["return_batch_artifacts"],
            key=lambda reference: reference["artifact_id"]):
        raise CompletionContractRejected(
            "normal-return batch artifacts are not sorted")
    observed = row["observed_presentations"]
    if not isinstance(observed, list) or observed != sorted(
            observed,
            key=lambda assignment: (
                assignment["origin_id"],
                assignment["proposal_artifact"]["artifact_id"])):
        raise CompletionContractRejected(
            "observed presentation assignments are not sorted")
    origin_ids = []
    for assignment in observed:
        if (
                not isinstance(assignment, dict) or
                set(assignment) != {"origin_id", "proposal_artifact"} or
                not isinstance(assignment["origin_id"], str) or
                not assignment["origin_id"]):
            raise CompletionContractRejected(
                "observed presentation assignment is malformed")
        try:
            REFERENCE.validate(assignment["proposal_artifact"])
        except (TypeError, ValueError, KeyError) as exc:
            raise CompletionContractRejected(
                "observed proposal artifact reference is invalid") from exc
        origin_ids.append(assignment["origin_id"])
    if len(origin_ids) != len(set(origin_ids)):
        raise CompletionContractRejected(
            "one origin appears twice in an invocation")
    if row["boundary_outcome"] == NORMAL_RETURN:
        if not return_ids:
            raise CompletionContractRejected(
                "a normal return lacks exact returned-batch evidence")
    elif observed or return_ids:
        raise CompletionContractRejected(
            "a no-normal-return boundary cannot assert rows or return bytes")
    body = {key: value for key, value in row.items()
            if key != "invocation_id"}
    if row["invocation_id"] != _invocation_id(body):
        raise CompletionContractRejected("invocation identity is stale")
    return row


def _validate_raw_candidate_accounting(accounting, request):
    if not isinstance(accounting, dict):
        raise CompletionContractRejected(
            "raw-candidate accounting is not an object")
    state = accounting.get("state")
    if state not in RAW_ACCOUNTING_STATES:
        raise CompletionContractRejected(
            "unknown raw-candidate accounting state")
    if any(accounting.get(field) is not False for field in (
            "raw_candidate_disposition_authority",
            "c8_set_claim_authority")):
        raise CompletionContractRejected(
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
            raise CompletionContractRejected(
                "raw disposition manifest acquired validation authority")
        try:
            REFERENCE.validate(accounting["disposition_manifest"])
        except (TypeError, ValueError, KeyError) as exc:
            raise CompletionContractRejected(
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
            raise CompletionContractRejected(
                "non-enumerative constructor accounting is outside its route")
        parameter_ids = _artifact_ids(
            accounting.get("constructor_parameter_artifacts"),
            "constructor parameter artifacts")
        ruleset_ids = _artifact_ids(
            accounting.get("construction_ruleset_artifacts"),
            "construction ruleset artifacts")
        if not parameter_ids or not ruleset_ids or set(parameter_ids) & set(ruleset_ids):
            raise CompletionContractRejected(
                "constructor parameter/ruleset closure is incomplete")
        parameters = accounting["constructor_parameter_artifacts"]
        rulesets = accounting["construction_ruleset_artifacts"]
        if (
                parameters != sorted(
                    parameters, key=lambda reference: reference["artifact_id"]) or
                rulesets != sorted(
                    rulesets, key=lambda reference: reference["artifact_id"])):
            raise CompletionContractRejected(
                "constructor artifact references are not sorted")
        if any(reference["artifact_schema"] !=
               "symmetry-constructor-parameter@v1-candidate"
               for reference in parameters):
            raise CompletionContractRejected(
                "constructor parameter artifact profile changed")
        if any(reference["artifact_schema"] !=
               "symmetry-construction-ruleset@v1-candidate"
               for reference in rulesets):
            raise CompletionContractRejected(
                "constructor ruleset artifact profile changed")
        declared_inputs = sorted(
            parameters + rulesets,
            key=lambda reference: CI.canonical_bytes(reference))
        request_inputs = sorted(
            request["body"]["input_artifacts"],
            key=lambda reference: CI.canonical_bytes(reference))
        if declared_inputs != request_inputs:
            raise CompletionContractRejected(
                "constructor accounting differs from the request inputs")
    if set(accounting) != expected:
        raise CompletionContractRejected(
            "raw-candidate accounting fields changed")
    return accounting


def build_bundle_v2(
        request, execution_outcome, proposals, certificate_candidates,
        resume_frontiers, invocations, raw_candidate_accounting):
    """Build an untrusted v2 proposal bundle with explicit batch boundaries."""
    try:
        validate_request(request)
    except (TypeError, ValueError, KeyError) as exc:
        raise CompletionContractRejected(
            "v2 bundle requires an exact solver request") from exc
    origins = [assignment["origin_id"] for row in invocations
               for assignment in row["observed_presentations"]]
    distinct = len(proposals)
    body = {
        "authority": _BUNDLE_V2_AUTHORITY,
        "request_reference": document_reference(request),
        "query_kind": request["body"]["query_kind"],
        "source_mode": request["body"]["source_mode"],
        "execution_outcome": execution_outcome,
        "proposals": proposals,
        "certificate_candidates": certificate_candidates,
        "resume_frontiers": resume_frontiers,
        "proposal_accounting": {
            "invocations": invocations,
            "adapter_declared_normal_return_presentations_observed": len(origins),
            "complete_presentations_retained": len(origins),
            "distinct_complete_presentations": distinct,
            "byte_duplicate_materializations": len(origins) - distinct,
            "emitted_distinct_proposals": distinct,
            "all_adapter_declared_normal_return_presentations_retained": True,
            "normal_return_observation_authentication_authority": False,
            "d5_lossless_accounting_authority": False,
            "raw_candidate_accounting": raw_candidate_accounting,
        },
        "scientific_verdict": "NONE",
        "search_exhaustion_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = _mint(BUNDLE_V2_SCHEMA, body)
    return validate_bundle_v2(document, request)


def validate_bundle_v2(document, request):
    """Validate v2 structure and every decidable accounting equality."""
    body = _bundle_context(document, request, BUNDLE_V2_SCHEMA)
    proposals = body["proposals"]
    _proposal_ownership(body)
    signatures, expected_assignments = [], []
    for proposal in proposals:
        reference = proposal["proposal_artifact"]
        if (reference["artifact_schema"] !=
                request["body"]["presentation_profile"] or
                reference["media_type"] != "application/json"):
            raise CompletionContractRejected(
                "proposal artifact type differs from the exact request")
        signatures.append(tuple(reference[key] for key in
                                ("artifact_schema", "media_type", "byte_count", "sha256")))
        expected_assignments.extend(
            {"origin_id": origin_id, "proposal_artifact": reference}
            for origin_id in proposal["origin_ids"])
    if len(signatures) != len(set(signatures)):
        raise CompletionContractRejected(
            "byte-identical complete presentations were not coalesced")

    accounting = body["proposal_accounting"]
    invocations = accounting["invocations"]
    if not invocations:
        raise CompletionContractRejected(
            "an invoked solver bundle lacks an invocation boundary")
    invocation_assignments = []
    no_return_ordinals = []
    invocation_ids = []
    for expected_ordinal, row in enumerate(invocations, 1):
        _validate_invocation(row, request)
        if row["invocation_ordinal"] != expected_ordinal:
            raise CompletionContractRejected(
                "invocation ordinals are not continuous")
        invocation_ids.append(row["invocation_id"])
        invocation_assignments.extend(row["observed_presentations"])
        if row["boundary_outcome"] == NO_NORMAL_RETURN:
            no_return_ordinals.append(expected_ordinal)
    if len(invocation_ids) != len(set(invocation_ids)):
        raise CompletionContractRejected("invocation identity was reused")
    invocation_origins = [
        assignment["origin_id"] for assignment in invocation_assignments]
    if len(invocation_origins) != len(set(invocation_origins)):
        raise CompletionContractRejected(
            "one origin appears in more than one invocation")
    if no_return_ordinals and no_return_ordinals != [len(invocations)]:
        raise CompletionContractRejected(
            "a no-normal-return boundary must be unique and final")
    if body["execution_outcome"] == "COMPLETED" and no_return_ordinals:
        raise CompletionContractRejected(
            "a completed solver cannot retain a no-normal-return boundary")
    assignment_key = lambda assignment: (
        assignment["origin_id"],
        CI.canonical_bytes(assignment["proposal_artifact"]))
    if sorted(invocation_assignments, key=assignment_key) != sorted(
            expected_assignments, key=assignment_key):
        raise CompletionContractRejected(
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
            raise CompletionContractRejected(
                "proposal-accounting count is inconsistent: " + field)
    if observed < distinct:
        raise CompletionContractRejected(
            "distinct proposals exceed observed complete presentations")
    if accounting[
            "all_adapter_declared_normal_return_presentations_retained"] is not True:
        raise CompletionContractRejected(
            "adapter-declared normal-return proposal retention is not closed")
    if (
            accounting["normal_return_observation_authentication_authority"]
                is not False or
            accounting["d5_lossless_accounting_authority"] is not False):
        raise CompletionContractRejected(
            "generic proposal accounting acquired D5 authority")
    _validate_raw_candidate_accounting(
        accounting["raw_candidate_accounting"], request)

    kinds = _certificate_scope(body)
    if (kinds & {"solution_family_coverage", "empty_locus"} and
            body["execution_outcome"] != "COMPLETED"):
        raise CompletionContractRejected(
            "set-level candidate requires a completed solver execution")
    return document


def normalized_proposal_accounting(document, request):
    """Read both recorded formats without upgrading legacy opaque counts."""
    schema = document.get("schema") if isinstance(document, dict) else None
    if schema == BUNDLE_V2_SCHEMA:
        validate_bundle_v2(document, request)
        accounting = document["body"]["proposal_accounting"]
        boundary = "ADAPTER_DECLARED_V2_PENDING_RETURN_ARTIFACT_REPLAY"
        raw_state = accounting["raw_candidate_accounting"]["state"]
        observed = accounting["adapter_declared_normal_return_presentations_observed"]
        legacy = None
    elif schema == BUNDLE_SCHEMA:
        validate_bundle(document, request)
        accounting = document["body"]["materialization_accounting"]
        boundary = "NOT_EXPRESSED_IN_V1"
        raw_state = (LEGACY_V1_OPAQUE_TRUE
                     if accounting["all_raw_candidate_dispositions_accounted"]
                     else LEGACY_V1_OPAQUE_FALSE)
        observed, legacy = None, accounting["complete_presentations_materialized"]
    else:
        raise CompletionContractRejected("unsupported proposal-bundle schema")
    return {
        "schema": "scientific-proposal-accounting-normalized@v1",
        "source_bundle_schema": schema,
        "batch_boundary_state": boundary,
        "raw_candidate_accounting_state": raw_state,
        "adapter_declared_normal_return_presentations_observed": observed,
        "legacy_complete_presentations_materialized": legacy,
        "distinct_complete_presentations": accounting["distinct_complete_presentations"],
        "normal_return_observation_authentication_authority": False,
        "d5_lossless_accounting_authority": False,
        "raw_candidate_disposition_authority": False,
        "c8_set_claim_authority": False,
    }
