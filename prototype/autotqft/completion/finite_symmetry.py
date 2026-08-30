"""Deterministically complete finite-symmetry parameters to exact N/F/R.

Inputs remain untrusted, method-labelled theory-candidate envelopes.  This
module materializes complete exact presentations and content-bound proposal
artifacts but grants no verifier, identity, coverage, admission, or writer
authority.
"""

from __future__ import annotations

import hashlib

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.completion import contract as CONTRACT
from autotqft.evidence import reference as REFERENCE
from autotqft.search import braided_ty_v4 as BRAIDED_TY_V4
from autotqft.search import candidate as CANDIDATE
from autotqft.search import pointed_bicharacter as POINTED_BICHARACTER
from autotqft.search import pointed_quadratic_v4 as POINTED_QUADRATIC_V4
from autotqft.verification import scalar_spec as SPEC


ORIGIN_SCHEMA = "scientific-proposal-origin@v1-candidate"
BRAIDED_PRESENTATION_PROFILE = "complete-exact-nfr-presentation@v1"


class FiniteSymmetryCompletionRejected(ValueError):
    """The proposal input, output, or exact origin accounting is invalid."""


class FiniteSymmetryCompletionUnavailable(RuntimeError):
    """The configured exact constructor/solver runtime is unavailable."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _artifact_bytes_match(reference, raw, label):
    if not isinstance(raw, bytes):
        raise FiniteSymmetryCompletionRejected(label + " bytes are not frozen")
    try:
        expected = REFERENCE.build(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (TypeError, ValueError, KeyError) as exc:
        raise FiniteSymmetryCompletionRejected(
            label + " artifact reference is invalid") from exc
    if expected != reference:
        raise FiniteSymmetryCompletionRejected(
            label + " bytes differ from their artifact reference")


def _origin_document(lane, route, source_mode, input_references,
                     producer_artifacts, raw_origin_id, solver_index,
                     proposal_reference):
    body = {
        "authority": "untrusted_proposal_origin_no_verdict_no_identity_no_writer",
        "lane": lane,
        "route": route,
        "source_mode": source_mode,
        "input_artifacts": _copy_exact(input_references),
        "producer_artifacts": _copy_exact(producer_artifacts),
        "raw_origin_id": raw_origin_id,
        "solver_index": solver_index,
        "proposal_artifact": _copy_exact(proposal_reference),
        "scientific_verdict": "NONE",
        "coverage_authority": False,
        "equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    origin_id = "proposal-origin-sha256-" + _sha256(CI.canonical_bytes([
        "autotqft-scientific-proposal-origin@v1", body]))
    return {
        "schema": ORIGIN_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "origin_id": origin_id,
        "body": body,
    }


def bundle_reference(bundle, request):
    return CONTRACT.bundle_reference(bundle, request)


class MaterializedProposalBatch:
    """Process-local request, bundle, proposals, and content-bound origins."""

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
        raise TypeError("resolved proposal batches are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("resolved proposal batches are process-local")

    def __copy__(self):
        raise TypeError("resolved proposal batches cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("resolved proposal batches cannot be copied")

    @property
    def request(self):
        return CONTRACT.loads_exact_document(self._request_raw)

    @property
    def bundle(self):
        request = self.request
        return CONTRACT.loads_exact_document(
            self._bundle_raw, request=request)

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
            raise FiniteSymmetryCompletionRejected(
                "artifact is outside this resolved proposal batch") from exc

    def proposal(self, proposal_id):
        """Resolve one exact proposal without changing its archive state."""
        try:
            row = CI.loads_exact_json(
                self._proposal_rows[proposal_id].decode("utf-8"))
        except (KeyError, TypeError, UnicodeDecodeError, ValueError) as exc:
            raise FiniteSymmetryCompletionRejected(
                "proposal is outside this resolved proposal batch") from exc
        reference = row["proposal_artifact"]
        return reference, self.artifact_bytes(reference["artifact_id"])


def _resolved_batch(
        request, materialized_rows, execution_outcome, raw_count, detail,
        *, lane, route, source_mode, presentation_profile,
        input_artifacts, retained_input_bytes, producer_artifacts,
        retained_producer_bytes):
    if not isinstance(materialized_rows, list):
        raise FiniteSymmetryCompletionRejected("materialized proposal rows are not a list")
    exact_inputs = _copy_exact(input_artifacts)
    exact_producers = sorted(
        _copy_exact(producer_artifacts),
        key=lambda reference: reference["artifact_id"])
    try:
        if (
                request["body"]["input_artifacts"] != exact_inputs or
                request["body"]["solver_route_profile"] != route or
                request["body"]["presentation_profile"] !=
                    presentation_profile or
                request["body"]["source_mode"] != source_mode):
            raise FiniteSymmetryCompletionRejected(
                "proposal adapter and exact solver request differ")
        for reference in exact_inputs + exact_producers:
            REFERENCE.validate(reference)
    except (TypeError, ValueError, KeyError) as exc:
        if isinstance(exc, FiniteSymmetryCompletionRejected):
            raise
        raise FiniteSymmetryCompletionRejected(
            "proposal adapter artifact closure is invalid") from exc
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
        raise FiniteSymmetryCompletionRejected(
            "proposal adapter retained-artifact closure is incomplete")
    origins_by_key = {}
    references_by_key = {}
    raw_by_key = {}
    origin_documents = []
    for solver_index, row in enumerate(materialized_rows, 1):
        spec_raw = CI.canonical_bytes(row["spec"])
        key = (len(spec_raw), _sha256(spec_raw))
        prior = raw_by_key.get(key)
        if prior is not None and prior != spec_raw:
            raise FiniteSymmetryCompletionRejected(
                "proposal digest collision has unequal exact bytes")
        raw_by_key[key] = spec_raw
        proposal_reference = references_by_key.get(key)
        if proposal_reference is None:
            typed_digest = _sha256(CI.canonical_bytes([
                "autotqft-solver-proposal-artifact@v1",
                presentation_profile,
                len(spec_raw),
                key[1],
            ]))
            proposal_reference = REFERENCE.build(
                "solver-proposal-sha256-" + typed_digest,
                presentation_profile, spec_raw)
            references_by_key[key] = proposal_reference
            origins_by_key[key] = []
        origin = _origin_document(
            lane, route, source_mode, exact_inputs, exact_producers,
            row["origin_id"], solver_index, proposal_reference)
        origin_documents.append(origin)
        origins_by_key[key].append(origin["origin_id"])
    proposals = []
    for key, reference in references_by_key.items():
        proposals.append({
            "proposal_artifact": reference,
            "origin_ids": sorted(origins_by_key[key]),
            "coordinate_closure": "solver_asserted_complete_unverified",
            "verification_state": "NOT_YET_VERIFIED",
            "source_mode": source_mode,
        })
    proposals.sort(key=lambda row: row["proposal_artifact"]["artifact_id"])
    bundle = CONTRACT.build_bundle(
        request=request,
        execution_outcome=execution_outcome,
        proposals=proposals,
        raw_engine_candidates_seen=raw_count,
        complete_presentations_materialized=len(materialized_rows),
        all_raw_candidate_dispositions_accounted=True)
    request_raw = CI.canonical_bytes(request)
    bundle_raw = CI.canonical_bytes(bundle)
    artifacts = {}

    def put(reference, raw):
        prior = artifacts.get(reference["artifact_id"])
        if prior is not None and prior != raw:
            raise FiniteSymmetryCompletionRejected(
                "proposal batch artifact collision has unequal bytes")
        artifacts[reference["artifact_id"]] = raw

    put(CONTRACT.document_reference(request), request_raw)
    put(bundle_reference(bundle, request), bundle_raw)
    for reference, raw in retained_input_bytes:
        _artifact_bytes_match(reference, raw, "proposal input")
        put(reference, raw)
    for reference, raw in retained_producer_bytes:
        _artifact_bytes_match(reference, raw, "proposal producer output")
        put(reference, raw)
    for key, reference in references_by_key.items():
        put(reference, raw_by_key[key])
    for origin in origin_documents:
        raw = CI.canonical_bytes(origin)
        reference = REFERENCE.build(
            origin["origin_id"], ORIGIN_SCHEMA, raw)
        put(reference, raw)
    expected_origins = {
        origin_id
        for row in bundle["body"]["proposals"]
        for origin_id in row["origin_ids"]}
    if expected_origins != {origin["origin_id"] for origin in origin_documents}:
        raise FiniteSymmetryCompletionRejected(
            "proposal bundle and content-bound origin closure differ")
    return MaterializedProposalBatch(
        request_raw, bundle_raw, artifacts, detail)


def _symmetry_parameter_candidate(
        candidate_raw, root, *, constructor, label):
    if not isinstance(candidate_raw, bytes):
        raise FiniteSymmetryCompletionRejected(
            label + " proposal envelope bytes are not frozen")
    try:
        candidate = CI.loads_exact_json(candidate_raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise FiniteSymmetryCompletionRejected(
            label + " proposal envelope is not exact JSON") from exc
    if CI.canonical_bytes(candidate) != candidate_raw:
        raise FiniteSymmetryCompletionRejected(
            label + " proposal envelope is not canonical")
    try:
        CANDIDATE.validate_parameter_candidate(candidate, root=root)
    except (OSError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise FiniteSymmetryCompletionRejected(
            label + " proposal envelope is invalid") from exc
    body = candidate["body"]
    payload = body["payload"]
    if (
            body["origin"]["coordinate_lane"] != "symmetry_coordinate" or
            payload["kind"] != "structured_ansatz" or
            payload["media_type"] != "application/json" or
            payload["payload_schema"] != constructor.PARAMETER_SCHEMA or
            body["requested_claim"] != {
                "presentation_profile": "scalar@v1",
                "blocking_profile": "braided_fusion_category",
                "blocking_claims": ["object_existence"],
                "optional_enrichment_profiles": [],
            }):
        raise FiniteSymmetryCompletionRejected(
            label + " proposal changed its symmetry task")
    try:
        payload_path = CANDIDATE.resolve_file(root, payload["file"])
        with open(payload_path, "rb") as handle:
            parameter_raw = handle.read()
        if (
                len(parameter_raw) != payload["byte_length"] or
                _sha256(parameter_raw) != payload["sha256"]):
            raise ValueError("parameter bytes changed after candidate validation")
        parameter = CI.loads_exact_json(parameter_raw.decode("utf-8"))
        if CI.canonical_bytes(parameter) != parameter_raw:
            raise ValueError("parameter bytes are not canonical")
        constructor.validate_parameter(parameter)
    except (
            OSError, TypeError, UnicodeDecodeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise FiniteSymmetryCompletionRejected(
            label + " parameter is invalid") from exc
    candidate_reference = REFERENCE.build(
        candidate["candidate_record_id"], CANDIDATE.SCHEMA, candidate_raw)
    parameter_reference, expected_parameter_raw = (
        constructor.parameter_reference(parameter))
    if expected_parameter_raw != parameter_raw:
        raise FiniteSymmetryCompletionRejected(
            label + " parameter bytes changed during validation")
    return (
        candidate, candidate_reference, candidate_raw,
        parameter, parameter_reference, parameter_raw)


def load_pointed_bicharacter_candidate(candidate_raw, root):
    """Retain the existing method-experiment boundary through the shared path."""
    return _symmetry_parameter_candidate(
        candidate_raw, root, constructor=POINTED_BICHARACTER,
        label="pointed bicharacter")


def _complete_finite_symmetry_parameter_category(
        candidate_raw, *, root, source_mode, constructor, label,
        origin_suffix, completion_detail):
    (
        candidate, candidate_reference, frozen_candidate_raw,
        parameter, parameter_reference, parameter_raw,
    ) = _symmetry_parameter_candidate(
        candidate_raw, root, constructor=constructor, label=label)
    stratum_reference, stratum_raw = constructor.stratum_reference()
    ruleset_reference, ruleset_raw = constructor.ruleset_reference()
    request = CONTRACT.build_request(
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile=BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[
            candidate_reference, parameter_reference,
            stratum_reference, ruleset_reference,
        ],
        exact_coordinate_domain=parameter_reference,
        solver_route_profile=constructor.CONSTRUCTOR_ROUTE,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode=source_mode)
    try:
        construction = constructor.construct(parameter)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise FiniteSymmetryCompletionUnavailable(
            label + " constructor did not materialize a proposal") from exc
    construction_reference, construction_raw = (
        constructor.construction_reference(construction, parameter=parameter))
    spec = construction["body"]["spec"]
    try:
        SPEC.validate_complete(spec)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise FiniteSymmetryCompletionRejected(
            label + " constructor emitted invalid exact N/F/R") from exc
    rows = [{
        "origin_id": (
            candidate["candidate_record_id"] + "/" +
            origin_suffix(parameter)),
        "spec": spec,
    }]
    return _resolved_batch(
        request, rows, "COMPLETED", 1,
        completion_detail,
        lane="symmetry_coordinates",
        route=constructor.CONSTRUCTOR_ROUTE,
        source_mode=source_mode,
        presentation_profile=BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[
            candidate_reference, parameter_reference,
            stratum_reference, ruleset_reference,
        ],
        retained_input_bytes=[
            (candidate_reference, frozen_candidate_raw),
            (parameter_reference, parameter_raw),
            (stratum_reference, stratum_raw),
            (ruleset_reference, ruleset_raw),
        ],
        producer_artifacts=[construction_reference],
        retained_producer_bytes=[
            (construction_reference, construction_raw)])


def complete_pointed_bicharacter(
        candidate_raw, *, root, source_mode="source_blind_discovery"):
    """Compile one method-neutral V4 parameter into complete unverified N/F/R.

    ``producer_kind`` remains only in the retained theory-candidate origin.
    Parameter-identical deterministic, main-agent, worker, and human proposals
    therefore reach byte-identical constructor output and verifier subjects.
    """
    return _complete_finite_symmetry_parameter_category(
        candidate_raw, root=root, source_mode=source_mode,
        constructor=POINTED_BICHARACTER, label="pointed bicharacter",
        origin_suffix=lambda parameter: parameter["body"]["matrix_code"],
        completion_detail=(
            "one frozen V4 symmetry parameter materialized one complete "
            "unverified exact N/F/R presentation"))


def complete_braided_ty_v4(
        candidate_raw, *, root, source_mode="source_blind_discovery"):
    """Compile one braided-TY V4 normal-form parameter into complete N/F/R."""
    return _complete_finite_symmetry_parameter_category(
        candidate_raw, root=root, source_mode=source_mode,
        constructor=BRAIDED_TY_V4, label="braided TY V4",
        origin_suffix=lambda parameter: "point-%04d" % parameter["body"][
            "point_ordinal"],
        completion_detail=(
            "one frozen braided TY V4 normal-form parameter materialized one "
            "complete unverified exact N/F/R presentation"))


def complete_pointed_quadratic_v4(
        candidate_raw, *, root, source_mode="source_blind_discovery"):
    """Compile one labelled V4 quadratic-form parameter into complete N/F/R."""
    return _complete_finite_symmetry_parameter_category(
        candidate_raw, root=root, source_mode=source_mode,
        constructor=POINTED_QUADRATIC_V4,
        label="pointed quadratic-form V4",
        origin_suffix=lambda parameter: parameter["body"]["parameter_code"],
        completion_detail=(
            "one frozen V4 quadratic-form parameter materialized one "
            "complete unverified exact N/F/R presentation"))
