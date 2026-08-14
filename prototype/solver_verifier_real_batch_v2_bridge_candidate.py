"""Additive bridge from retained v1 batch-shaped bytes to candidate v2 replay.

The existing proposal adapters use the process-local ``ResolvedProposalBatch``
shape after a scalar-F solver, scalar-R solver, or A1 constructor returns.  Its
constructor is not factory-bound, so this module establishes no causal claim
that such a producer actually ran.  It authenticates only a byte-consistent,
producer-shaped normal-return closure.  A v1 diagnostic bundle whose declared
execution outcome is ``UNSUPPORTED`` or ``IMPLEMENTATION_FAILURE`` is not a
normal solver return and fails closed; a successful process exit cannot change
that taxonomy.  The bridge does not invoke any producer again: one candidate-v2
declaration is derived from the retained exact v1 request/bundle and
producer-return, proposal, and origin bytes, then checked by the
producer-specific normal-return replayer.

Only the four direct, single-invocation routes are supported.  A collection
of batches, an unknown route, extra retained artifacts, or a shape that would
need more than one invocation fails closed.  The result is process-local and
has no durability, arbitrary-interruption, scientific-verdict, identity,
admission, release, writer, or product authority.  In particular, successful
normal-return replay does not close the solver-return-to-durable-transaction
gap.
"""

import hashlib

import canonical_identity as CI
import solver_verifier_contract as CONTRACT
import solver_verifier_normal_return_replay_candidate as REPLAY
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER
import solver_verifier_proposal_bundle_v2 as BUNDLE_V2
import symmetry_a1_s1 as A1


SCHEMA = "scientific-real-resolved-proposal-batch-v2-bridge@v1-candidate"
AUTHORITY = (
    "process_local_exact_v1_to_v2_normal_return_bridge_no_durability_no_"
    "causal_provenance_no_scientific_verdict_no_identity_no_admission_no_"
    "release_no_writer_no_product")


class RealBatchV2BridgeRejected(ValueError):
    """The retained real batch or its exact v1/v2 projection is inconsistent."""


class RealBatchV2BridgeUnsupported(RealBatchV2BridgeRejected):
    """The input would require an unsupported route or invocation topology."""


class RealBatchV2BridgeNoNormalReturn(RealBatchV2BridgeRejected):
    """The retained producer boundary explicitly did not return normally."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _artifact_bytes_match(reference, raw, label):
    if not isinstance(raw, bytes):
        raise RealBatchV2BridgeRejected(label + " is not immutable bytes")
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (TypeError, ValueError, KeyError) as exc:
        raise RealBatchV2BridgeRejected(
            label + " has an invalid exact artifact reference") from exc
    if expected != reference:
        raise RealBatchV2BridgeRejected(
            label + " bytes differ from their exact artifact reference")


def _canonical_document(raw, label):
    if not isinstance(raw, bytes):
        raise RealBatchV2BridgeRejected(label + " is not immutable bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise RealBatchV2BridgeRejected(
            label + " is not exact UTF-8 JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise RealBatchV2BridgeRejected(
            label + " is not canonical exact JSON")
    return document


def _put_exact(artifacts, reference, raw, label):
    _artifact_bytes_match(reference, raw, label)
    artifact_id = reference["artifact_id"]
    prior = artifacts.get(artifact_id)
    if prior is not None and prior != raw:
        raise RealBatchV2BridgeRejected(
            "real-batch bridge artifact address collided")
    artifacts[artifact_id] = raw


def _source_snapshot(batch):
    if isinstance(batch, (tuple, list)):
        raise RealBatchV2BridgeUnsupported(
            "one bridge result represents exactly one direct invocation; "
            "multi-batch or multi-invocation projection is unsupported")
    if not isinstance(batch, ADAPTER.ResolvedProposalBatch):
        raise RealBatchV2BridgeRejected(
            "real-batch v2 bridge requires ResolvedProposalBatch")
    try:
        request = batch.request
        v1_bundle = batch.bundle
        CONTRACT.validate_solver_request(request)
        CONTRACT.validate_solver_proposal_bundle(v1_bundle, request)
        artifact_ids_before = batch.artifact_ids
        artifacts = {
            artifact_id: batch.artifact_bytes(artifact_id)
            for artifact_id in artifact_ids_before
        }
        if batch.artifact_ids != artifact_ids_before:
            raise RealBatchV2BridgeRejected(
                "resolved proposal batch changed during exact snapshot")
        request_raw = CI.canonical_bytes(request)
        v1_bundle_raw = CI.canonical_bytes(v1_bundle)
        request_reference = CONTRACT.document_reference(request)
        v1_bundle_reference = ADAPTER._bundle_reference(v1_bundle)
        retained_request_raw = artifacts.get(
            request_reference["artifact_id"])
        retained_v1_bundle_raw = artifacts.get(
            v1_bundle_reference["artifact_id"])
        _artifact_bytes_match(
            request_reference, retained_request_raw,
            "retained exact solver request")
        _artifact_bytes_match(
            v1_bundle_reference, retained_v1_bundle_raw,
            "retained exact v1 proposal bundle")
        if retained_request_raw != request_raw:
            raise RealBatchV2BridgeRejected(
                "resolved batch did not retain its exact request bytes")
        if retained_v1_bundle_raw != v1_bundle_raw:
            raise RealBatchV2BridgeRejected(
                "resolved batch did not retain its exact v1 bundle bytes")
    except RealBatchV2BridgeRejected:
        raise
    except (TypeError, ValueError, KeyError) as exc:
        raise RealBatchV2BridgeRejected(
            "resolved proposal batch does not reopen as exact v1 bytes") from exc
    return {
        "request": request,
        "request_raw": request_raw,
        "request_reference": request_reference,
        "v1_bundle": v1_bundle,
        "v1_bundle_raw": v1_bundle_raw,
        "v1_bundle_reference": v1_bundle_reference,
        "artifacts": artifacts,
    }


def _producer_profile(route):
    if route in {
            REPLAY.FUSION_ROUTE, REPLAY.BRAIDING_ROUTE,
            REPLAY.BRAIDING_ENUMERATION_ROUTE}:
        return (
            REPLAY.CATEGORY_OUTPUT_SCHEMA,
            "category-producer-output-sha256-")
    if route == REPLAY.FUSION_ATLAS_ROUTE:
        return (
            REPLAY.CATEGORY_ATLAS_OUTPUT_SCHEMA,
            "category-atlas-producer-output-sha256-")
    if route == REPLAY.A1_ROUTE:
        return A1.PRIMARY_SCHEMA, "a1-primary-output-sha256-"
    raise RealBatchV2BridgeUnsupported(
        "resolved proposal batch route has no direct real-batch v2 bridge")


def _find_return_artifact(route, artifacts):
    schema, prefix = _producer_profile(route)
    candidates = []
    stale_candidates = []
    for artifact_id, raw in sorted(artifacts.items()):
        try:
            document = _canonical_document(
                raw, "retained artifact " + artifact_id)
        except RealBatchV2BridgeRejected:
            # Only artifacts in a required role are interpreted below.  A
            # malformed required proposal/origin/input is still rejected when
            # that role is reopened; this scan must not guess its schema.
            continue
        if not isinstance(document, dict) or document.get("schema") != schema:
            continue
        expected_id = prefix + _sha256(raw)
        if artifact_id != expected_id:
            stale_candidates.append(artifact_id)
            continue
        reference = CONTRACT.artifact_reference(artifact_id, schema, raw)
        candidates.append((reference, raw))
    if stale_candidates:
        raise RealBatchV2BridgeRejected(
            "retained producer return has a stale content identity")
    if len(candidates) != 1:
        raise RealBatchV2BridgeRejected(
            "direct real batch does not contain exactly one producer return")
    return candidates[0]


def _expected_lane(route):
    return (
        "symmetry_coordinates"
        if route == REPLAY.A1_ROUTE else "category_coordinates")


def _validate_retained_roles(snapshot, return_reference):
    request = snapshot["request"]
    bundle = snapshot["v1_bundle"]
    artifacts = snapshot["artifacts"]
    route = request["body"]["solver_route_profile"]
    lane = _expected_lane(route)
    expected_ids = {
        snapshot["request_reference"]["artifact_id"],
        snapshot["v1_bundle_reference"]["artifact_id"],
        return_reference["artifact_id"],
    }
    for reference in request["body"]["input_artifacts"]:
        try:
            raw = artifacts[reference["artifact_id"]]
        except KeyError as exc:
            raise RealBatchV2BridgeRejected(
                "resolved batch omitted an exact request input") from exc
        _artifact_bytes_match(reference, raw, "retained solver input")
        expected_ids.add(reference["artifact_id"])

    assignments = []
    for proposal in bundle["body"]["proposals"]:
        proposal_reference = proposal["proposal_artifact"]
        try:
            proposal_raw = artifacts[proposal_reference["artifact_id"]]
        except KeyError as exc:
            raise RealBatchV2BridgeRejected(
                "resolved batch omitted a retained proposal") from exc
        _artifact_bytes_match(
            proposal_reference, proposal_raw, "retained proposal")
        _canonical_document(proposal_raw, "retained proposal")
        expected_ids.add(proposal_reference["artifact_id"])
        for origin_id in proposal["origin_ids"]:
            try:
                origin_raw = artifacts[origin_id]
            except KeyError as exc:
                raise RealBatchV2BridgeRejected(
                    "resolved batch omitted a retained proposal origin") from exc
            origin = _canonical_document(origin_raw, "retained proposal origin")
            try:
                origin_body = origin["body"]
                expected_origin = REPLAY._origin_document(
                    lane, route, request["body"]["source_mode"],
                    request["body"]["input_artifacts"], return_reference,
                    origin_body["raw_origin_id"],
                    origin_body["solver_index"], proposal_reference)
            except (TypeError, ValueError, KeyError) as exc:
                raise RealBatchV2BridgeRejected(
                    "retained proposal origin is malformed") from exc
            if origin != expected_origin or origin.get("origin_id") != origin_id:
                raise RealBatchV2BridgeRejected(
                    "retained proposal origin changed its exact route assignment")
            origin_reference = CONTRACT.artifact_reference(
                origin_id, ADAPTER.ORIGIN_SCHEMA, origin_raw)
            _artifact_bytes_match(
                origin_reference, origin_raw, "retained proposal origin")
            expected_ids.add(origin_id)
            assignments.append({
                "origin_id": origin_id,
                "proposal_artifact": _copy_exact(proposal_reference),
            })
    for candidate in bundle["body"]["certificate_candidates"]:
        reference = candidate["artifact"]
        try:
            raw = artifacts[reference["artifact_id"]]
        except KeyError as exc:
            raise RealBatchV2BridgeRejected(
                "resolved batch omitted a retained certificate candidate") \
                from exc
        _artifact_bytes_match(
            reference, raw, "retained certificate candidate")
        _canonical_document(raw, "retained certificate candidate")
        expected_ids.add(reference["artifact_id"])
        if (
                route != REPLAY.FUSION_ATLAS_ROUTE or
                candidate["certificate_kind"] !=
                    "solution_family_coverage" or
                candidate["scientific_authority"] is not False):
            raise RealBatchV2BridgeUnsupported(
                "set certificate is outside the supported full-atlas route")
        certificate = REPLAY.F_COVERAGE.loads_exact_scalar_fusion_coverage_candidate(
            raw)
        for witness in certificate["body"]["witness_artifacts"]:
            witness_reference = witness["artifact"]
            try:
                witness_raw = artifacts[witness_reference["artifact_id"]]
            except KeyError as exc:
                raise RealBatchV2BridgeRejected(
                    "resolved atlas batch omitted a retained witness") from exc
            _artifact_bytes_match(
                witness_reference, witness_raw, "retained atlas witness")
            _canonical_document(witness_raw, "retained atlas witness")
            expected_ids.add(witness_reference["artifact_id"])
    if route == REPLAY.FUSION_ATLAS_ROUTE:
        output = _canonical_document(
            artifacts[return_reference["artifact_id"]],
            "retained full-atlas producer return")
        try:
            witness_manifest = REPLAY.F_COVERAGE._witness_reference_rows(
                output["coverage_candidate_payload"])
        except (KeyError, TypeError, ValueError) as exc:
            raise RealBatchV2BridgeRejected(
                "retained full-atlas output has an invalid witness manifest") \
                from exc
        for logical_name, _kind, digest in witness_manifest:
            artifact_id = REPLAY.F_COVERAGE._witness_artifact_id(
                logical_name, digest)
            try:
                witness_raw = artifacts[artifact_id]
            except KeyError as exc:
                raise RealBatchV2BridgeRejected(
                    "retained full-atlas output omitted a witness") from exc
            reference = CONTRACT.artifact_reference(
                artifact_id, "exact-polynomial-witness@v1", witness_raw)
            if reference["sha256"] != digest:
                raise RealBatchV2BridgeRejected(
                    "retained full-atlas witness differs from its manifest")
            _canonical_document(witness_raw, "retained full-atlas witness")
            expected_ids.add(artifact_id)
    if set(artifacts) != expected_ids:
        raise RealBatchV2BridgeUnsupported(
            "resolved batch contains artifacts outside one direct invocation; "
            "the bridge will not infer or flatten an invocation topology")
    assignments.sort(key=lambda row: (
        row["origin_id"], row["proposal_artifact"]["artifact_id"]))
    return assignments


def _raw_candidate_accounting(request):
    route = request["body"]["solver_route_profile"]
    if route in {
            REPLAY.FUSION_ROUTE, REPLAY.BRAIDING_ROUTE,
            REPLAY.BRAIDING_ENUMERATION_ROUTE}:
        return BUNDLE_V2.raw_candidates_not_exposed()
    if route == REPLAY.FUSION_ATLAS_ROUTE:
        raise RealBatchV2BridgeRejected(
            "full-atlas raw accounting requires its exact certificate manifest")
    if route == REPLAY.A1_ROUTE:
        parameter, ruleset = request["body"]["input_artifacts"]
        return BUNDLE_V2.raw_candidates_not_applicable_constructor(
            request, [parameter], [ruleset])
    raise RealBatchV2BridgeUnsupported(
        "resolved proposal batch route has no raw-accounting bridge")


def _bridge_id(body):
    return "real-batch-v2-bridge-sha256-" + _sha256(CI.canonical_bytes([
        "autotqft-real-resolved-proposal-batch-v2-bridge@v1",
        SCHEMA,
        body,
    ]))


def _build_envelope(snapshot, v2_bundle, replay_receipt):
    v2_raw = CI.canonical_bytes(v2_bundle)
    receipt_raw = CI.canonical_bytes(replay_receipt)
    v2_reference = REPLAY._bundle_reference(v2_bundle)
    receipt_reference = CONTRACT.artifact_reference(
        replay_receipt["receipt_id"], REPLAY.SCHEMA, receipt_raw)
    body = {
        "authority": AUTHORITY,
        "request_reference": _copy_exact(snapshot["request_reference"]),
        "v1_proposal_bundle_reference": _copy_exact(
            snapshot["v1_bundle_reference"]),
        "v2_proposal_bundle_reference": _copy_exact(v2_reference),
        "normal_return_replay_receipt_reference": _copy_exact(
            receipt_reference),
        "solver_route_profile": snapshot["request"]["body"][
            "solver_route_profile"],
        "bridged_declared_invocation_count": 1,
        "v1_bundle_identity_preserved": True,
        "v2_bundle_identity_preserved": True,
        "normal_return_replay_completed": True,
        "producer_or_solver_reinvoked": False,
        "category_verifier_replayed": False,
        "source_adapter_factory_authenticated": False,
        "producer_normal_return_causally_established": False,
        "causal_invocation_provenance_authority": False,
        "process_local_only": True,
        "durable_handoff_authority": False,
        "arbitrary_interruption_losslessness_authority": False,
        "raw_candidate_disposition_authority": False,
        "coverage_authority": False,
        "equivalence_authority": False,
        "scientific_verdict": "NONE",
        "verdict_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    envelope = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "bridge_id": _bridge_id(body),
        "body": body,
    }
    return envelope, v2_reference, receipt_reference, v2_raw, receipt_raw


class ResolvedProposalBatchV2Bridge:
    """Immutable-access, process-local result of one additive v1/v2 bridge."""

    __slots__ = (
        "_request_raw", "_v1_bundle_raw", "_v2_bundle_raw",
        "_replay_receipt_raw", "_envelope_raw", "_artifacts", "_sealed")

    def __init__(
            self, request_raw, v1_bundle_raw, v2_bundle_raw,
            replay_receipt_raw, envelope_raw, artifacts, *, _factory_token=None):
        if _factory_token is not _FACTORY_TOKEN:
            raise RealBatchV2BridgeRejected(
                "real-batch bridge result lacks its exact factory")
        object.__setattr__(self, "_request_raw", request_raw)
        object.__setattr__(self, "_v1_bundle_raw", v1_bundle_raw)
        object.__setattr__(self, "_v2_bundle_raw", v2_bundle_raw)
        object.__setattr__(self, "_replay_receipt_raw", replay_receipt_raw)
        object.__setattr__(self, "_envelope_raw", envelope_raw)
        object.__setattr__(self, "_artifacts", tuple(
            (artifact_id, artifacts[artifact_id])
            for artifact_id in sorted(artifacts)))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("real-batch v2 bridge results are immutable")

    def __reduce__(self):
        raise TypeError("real-batch v2 bridge results are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("real-batch v2 bridge results are process-local")

    def __copy__(self):
        raise TypeError("real-batch v2 bridge results cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("real-batch v2 bridge results cannot be copied")

    @property
    def request(self):
        return CONTRACT.loads_exact_document(self._request_raw)

    @property
    def v1_bundle(self):
        return CONTRACT.loads_exact_document(
            self._v1_bundle_raw, linked_request=self.request)

    @property
    def v2_bundle(self):
        document = _canonical_document(
            self._v2_bundle_raw, "bridged v2 proposal bundle")
        BUNDLE_V2.validate_solver_proposal_bundle(document, self.request)
        return document

    @property
    def normal_return_replay_receipt(self):
        document = _canonical_document(
            self._replay_receipt_raw, "normal-return replay receipt")
        REPLAY.validate_normal_return_replay_receipt(
            document, self.request, self.v2_bundle)
        return document

    @property
    def envelope(self):
        return _canonical_document(
            self._envelope_raw, "real-batch v2 bridge envelope")

    @property
    def artifact_ids(self):
        return tuple(artifact_id for artifact_id, _raw in self._artifacts)

    def artifact_bytes(self, artifact_id):
        for candidate_id, raw in self._artifacts:
            if candidate_id == artifact_id:
                return raw
        raise RealBatchV2BridgeRejected(
            "artifact is outside this real-batch v2 bridge")

    @property
    def scientific_authority(self):
        return False

    @property
    def durable_handoff_authority(self):
        return False

    @property
    def arbitrary_interruption_losslessness_authority(self):
        return False

    @property
    def producer_invocations_during_bridge(self):
        return 0

    @property
    def category_verifier_evaluations_during_bridge(self):
        return 0


_FACTORY_TOKEN = object()


def bridge_resolved_proposal_batch(batch):
    """Build candidate v2 over one exact producer-shaped v1 byte closure."""
    snapshot = _source_snapshot(batch)
    request = snapshot["request"]
    v1_bundle = snapshot["v1_bundle"]
    route = request["body"]["solver_route_profile"]
    if route not in REPLAY.SUPPORTED_ROUTES:
        raise RealBatchV2BridgeUnsupported(
            "resolved proposal batch route has no direct real-batch replay")
    if v1_bundle["body"]["resume_frontiers"] or (
            route != REPLAY.FUSION_ATLAS_ROUTE and
            v1_bundle["body"]["certificate_candidates"]):
        raise RealBatchV2BridgeRejected(
            "direct real-batch bridge cannot project set certificates or frontiers")
    execution_outcome = v1_bundle["body"]["execution_outcome"]
    if execution_outcome != "COMPLETED":
        raise RealBatchV2BridgeNoNormalReturn(
            "v1 producer boundary declared " + execution_outcome +
            "; process return is not a solver NORMAL_RETURN")
    return_reference, return_raw = _find_return_artifact(
        route, snapshot["artifacts"])
    assignments = _validate_retained_roles(snapshot, return_reference)
    try:
        invocation = BUNDLE_V2.build_invocation(
            request, 1, BUNDLE_V2.NORMAL_RETURN,
            assignments, [return_reference])
        certificates = v1_bundle["body"]["certificate_candidates"]
        if route == REPLAY.FUSION_ATLAS_ROUTE:
            raw_accounting = (
                BUNDLE_V2.raw_candidate_disposition_manifest_bound(
                    return_reference))
        else:
            raw_accounting = _raw_candidate_accounting(request)
        v2_bundle = BUNDLE_V2.build_solver_proposal_bundle(
            request, execution_outcome,
            v1_bundle["body"]["proposals"],
            certificates, [], [invocation], raw_accounting)
        resolver = dict(snapshot["artifacts"])
        v2_raw = CI.canonical_bytes(v2_bundle)
        v2_reference = REPLAY._bundle_reference(v2_bundle)
        _put_exact(
            resolver, v2_reference, v2_raw,
            "candidate v2 proposal bundle")
        resolver_before_replay = dict(resolver)
        replay_receipt = REPLAY.replay_normal_return(
            request, v2_bundle, resolver)
        if resolver != resolver_before_replay:
            raise RealBatchV2BridgeRejected(
                "normal-return replay changed the exact artifact closure")
        (
            envelope, v2_reference, receipt_reference,
            v2_raw, receipt_raw,
        ) = _build_envelope(snapshot, v2_bundle, replay_receipt)
        _put_exact(
            resolver, receipt_reference, receipt_raw,
            "normal-return replay receipt")
        envelope_raw = CI.canonical_bytes(envelope)
        envelope_reference = CONTRACT.artifact_reference(
            envelope["bridge_id"], SCHEMA, envelope_raw)
        _put_exact(
            resolver, envelope_reference, envelope_raw,
            "real-batch v2 bridge envelope")
        # Reopen the producer through the post-replay resolver as a focused
        # postcondition in addition to the whole-closure equality above.
        _artifact_bytes_match(
            return_reference,
            resolver[return_reference["artifact_id"]],
            "retained producer return")
        if resolver[return_reference["artifact_id"]] != return_raw:
            raise RealBatchV2BridgeRejected(
                "retained producer return changed during replay")
    except RealBatchV2BridgeRejected:
        raise
    except REPLAY.NormalReturnReplayUnsupported as exc:
        raise RealBatchV2BridgeUnsupported(
            "producer-specific replay refused the invocation topology") from exc
    except (TypeError, ValueError, KeyError) as exc:
        raise RealBatchV2BridgeRejected(
            "real-batch v1-to-v2 exact projection failed closed") from exc
    return ResolvedProposalBatchV2Bridge(
        snapshot["request_raw"], snapshot["v1_bundle_raw"], v2_raw,
        receipt_raw, envelope_raw, resolver, _factory_token=_FACTORY_TOKEN)
