"""Durable-before-selection boundary for one replayed normal-return batch.

The input is one ``ResolvedProposalBatch`` returned by a proposal adapter.
This owner projects and replays its complete v1/v2 byte closure directly, then
delegates objects-first/root-last persistence to ``closed_artifact_archive``.
The historical bridge envelope remains an unchanged wire artifact, not a
second process-local wrapper or an authority token.  The public session returns a process-local
handle after a fresh physical reload, but neither the handle nor its private
constructor token is evidence.  A single-selection call reopens the public
archive path and manifest physically.  The transaction-scoped multi-selection
call performs that same complete physical load exactly once, retains the whole
validated batch in memory, builds one root-bound proposal/owner index, and
derives every requested complete owner set from that one immutable snapshot;
callers cannot supply, trim, or rewrite origins.

This candidate does not authenticate that a producer was causally invoked,
does not cover interruption before the batch reached this boundary, and does
not invoke a solver, category verifier, C7, equivalence engine, release path,
or writer.  Neither the archive root nor a selection qualification has
scientific-verdict, object-validity, identity, admission, release, current-
view, writer, product, census, or genesis authority.
"""

from autotqft.completion import contract as COMPLETION
import functools
import hashlib
import os

import jsonschema

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_normal_return_replay_candidate as REPLAY
import solver_verifier_proposal_adapters as ADAPTER
import solver_verifier_proposal_bundle_v2 as BUNDLE_V2
import solver_verifier_scalar_fusion_coverage as F_COVERAGE
import symmetry_a1_s1 as A1


BRIDGE_SCHEMA = "scientific-real-resolved-proposal-batch-v2-bridge@v1-candidate"
BRIDGE_AUTHORITY = (
    "process_local_exact_v1_to_v2_normal_return_bridge_no_durability_no_"
    "causal_provenance_no_scientific_verdict_no_identity_no_admission_no_"
    "release_no_writer_no_product")

ROOT_SCHEMA = (
    "scientific-solver-normal-return-batch-archive-root@v1-candidate")
SELECTION_SCHEMA = (
    "scientific-archived-proposal-selection-qualification@v1-candidate")

ROOT_AUTHORITY = (
    "proposal_only_exact_replayed_normal_return_bridge_archive_root_no_"
    "causal_provenance_no_scientific_verdict_no_identity_no_admission_no_"
    "release_no_writer_no_product")
SELECTION_AUTHORITY = (
    "archived_proposal_and_complete_v2_owner_projection_only_no_scientific_"
    "verdict_no_identity_no_admission_no_release_no_writer_no_product")

_ROOT_PREFIX = "normal-return-batch-archive-root-sha256-"
_SELECTION_PREFIX = "archived-proposal-selection-sha256-"
_ROOT_TAG = "autotqft-normal-return-batch-archive-root@v1"
_SELECTION_TAG = "autotqft-archived-proposal-selection@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCHEMA_PATHS = {
    ROOT_SCHEMA: os.path.join(
        _HERE, "schemas",
        "scientific_solver_normal_return_batch_archive_root_v1_candidate."
        "schema.json"),
    SELECTION_SCHEMA: os.path.join(
        _HERE, "schemas",
        "scientific_archived_proposal_selection_qualification_v1_candidate."
        "schema.json"),
}

# These are exactly the artifact profiles used by the supported direct
# normal-return routes.  An unknown profile is an explicit unsupported residual, never an
# invitation to omit bytes or infer a profile from payload shape.
_BRIDGE_ARTIFACT_SCHEMAS = tuple(sorted({
    CONTRACT.REQUEST_SCHEMA,
    CONTRACT.BUNDLE_SCHEMA,
    CONTRACT.RECEIPT_SCHEMA,
    BUNDLE_V2.SCHEMA,
    REPLAY.SCHEMA,
    BRIDGE_SCHEMA,
    ADAPTER.ORIGIN_SCHEMA,
    ADAPTER.CATEGORY_OUTPUT_SCHEMA,
    ADAPTER.CATEGORY_ATLAS_OUTPUT_SCHEMA,
    F_COVERAGE.CANDIDATE_SCHEMA,
    "exact-polynomial-witness@v1",
    A1.PRIMARY_SCHEMA,
    "complete-exact-n-presentation@v1",
    ADAPTER.FUSION_PRESENTATION_PROFILE,
    ADAPTER.BRAIDED_PRESENTATION_PROFILE,
    "symmetry-constructor-parameter@v1-candidate",
    "symmetry-construction-ruleset@v1-candidate",
}))

_FALSE_AUTHORITY_FIELDS = (
    "archive_persistence_authority",
    "archive_observation_authority",
    "causal_invocation_provenance_authority",
    "arbitrary_interruption_losslessness_authority",
    "raw_candidate_disposition_authority",
    "coverage_authority",
    "c8_set_claim_authority",
    "search_exhaustion_authority",
    "family_exhaustion_authority",
    "constructor_semantics_authentication_authority",
    "equivalence_authority",
    "scientific_authority",
    "verdict_authority",
    "object_validity_authority",
    "identity_authority",
    "category_identity_authority",
    "admission_authority",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "genesis_authority",
)


class NormalReturnBatchArchiveRejected(ValueError):
    """The exact bridge/archive/selection boundary failed closed."""


class NormalReturnBatchArchiveUnsupported(NormalReturnBatchArchiveRejected):
    """The batch route, invocation topology or retained profile is unsupported."""


class NormalReturnBatchNoNormalReturn(NormalReturnBatchArchiveRejected):
    """The producer diagnostic is not a completed normal return."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _document_id(prefix, tag, schema, body):
    return prefix + _sha256(CI.canonical_bytes([tag, schema, body]))


@functools.lru_cache(maxsize=2)
def _schema_validator(schema):
    try:
        with open(_SCHEMA_PATHS[schema], encoding="utf-8") as handle:
            document = CI.loads_exact_json(handle.read())
        jsonschema.Draft202012Validator.check_schema(document)
    except (OSError, TypeError, ValueError, jsonschema.SchemaError) as exc:
        raise NormalReturnBatchArchiveRejected(
            "normal-return archive schema is unavailable or invalid") from exc
    return jsonschema.Draft202012Validator(document)


def _schema_validate(document, schema):
    try:
        CI.canonical_bytes(document)
        _schema_validator(schema).validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise NormalReturnBatchArchiveRejected(
            schema + " structural contract rejected the document") from exc


def _parse_canonical(raw, label):
    if not isinstance(raw, bytes):
        raise NormalReturnBatchArchiveRejected(label + " is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise NormalReturnBatchArchiveRejected(
            label + " is not exact UTF-8 JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise NormalReturnBatchArchiveRejected(
            label + " is not canonical exact JSON")
    return document


def _validate_reference(reference, label):
    try:
        CONTRACT.validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise NormalReturnBatchArchiveRejected(
            label + " is not an exact artifact reference") from exc
    return reference


def _reference_matches_raw(reference, raw, label):
    _validate_reference(reference, label)
    if not isinstance(raw, bytes):
        raise NormalReturnBatchArchiveRejected(label + " is not exact bytes")
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise NormalReturnBatchArchiveRejected(
            label + " reference cannot be reopened") from exc
    if expected != reference:
        raise NormalReturnBatchArchiveRejected(
            label + " bytes differ from their exact reference")


def _reference_digest(tag, value):
    return _sha256(CI.canonical_bytes([tag, value]))


def _validate_no_authority(body):
    if body.get("scientific_verdict") != "NONE":
        raise NormalReturnBatchArchiveRejected(
            "archive boundary acquired a scientific verdict")
    for field in _FALSE_AUTHORITY_FIELDS:
        if body.get(field) is not False:
            raise NormalReturnBatchArchiveRejected(
                "archive boundary crossed authority field " + field)
    for field, value in body.items():
        if field.endswith("_authority") and value is not False:
            raise NormalReturnBatchArchiveRejected(
                "archive boundary acquired nonzero authority field " + field)


def validate_archive_root(document):
    _schema_validate(document, ROOT_SCHEMA)
    expected_id = _document_id(
        _ROOT_PREFIX, _ROOT_TAG, ROOT_SCHEMA, document["body"])
    if document["root_id"] != expected_id:
        raise NormalReturnBatchArchiveRejected(
            "normal-return archive root identity is stale")
    body = document["body"]
    _validate_no_authority(body)
    index = body["artifact_index"]
    for reference in index:
        _validate_reference(reference, "archive-root artifact")
    if index != sorted(index, key=lambda row: row["artifact_id"]):
        raise NormalReturnBatchArchiveRejected(
            "archive-root artifact index is not canonical")
    index_by_id = {row["artifact_id"]: row for row in index}
    if len(index_by_id) != len(index):
        raise NormalReturnBatchArchiveRejected(
            "archive-root artifact index repeats an identity")
    named = (
        "request_reference", "v1_proposal_bundle_reference",
        "v2_proposal_bundle_reference", "producer_return_reference",
        "normal_return_replay_receipt_reference",
        "bridge_envelope_reference",
    )
    for field in named:
        reference = body[field]
        _validate_reference(reference, field)
        if index_by_id.get(reference["artifact_id"]) != reference:
            raise NormalReturnBatchArchiveRejected(
                field + " is not exactly present in the full artifact index")
    for field in ("proposal_artifacts", "origin_artifacts"):
        values = body[field]
        for reference in values:
            _validate_reference(reference, field)
            if index_by_id.get(reference["artifact_id"]) != reference:
                raise NormalReturnBatchArchiveRejected(
                    field + " contains an unindexed reference")
        if values != sorted(values, key=lambda row: row["artifact_id"]):
            raise NormalReturnBatchArchiveRejected(
                field + " is not in canonical order")
        if len(values) != len({row["artifact_id"] for row in values}):
            raise NormalReturnBatchArchiveRejected(
                field + " repeats an artifact")
    if (
            body["artifact_count"] != len(index) or
            body["origin_count"] != len(body["origin_artifacts"]) or
            body["distinct_proposal_count"] !=
                len(body["proposal_artifacts"]) or
            body["authenticated_normal_return_presentation_count"] !=
                body["origin_count"] or
            body["byte_duplicate_materialization_count"] !=
                body["origin_count"] - body["distinct_proposal_count"] or
            body["origin_count"] < body["distinct_proposal_count"]):
        raise NormalReturnBatchArchiveRejected(
            "normal-return archive accounting counts are inconsistent")
    if body["artifact_index_sha256"] != _reference_digest(
            "autotqft-normal-return-archive-artifact-index@v1", index):
        raise NormalReturnBatchArchiveRejected(
            "archive artifact-index digest is stale")
    return document


def loads_archive_root(raw):
    return validate_archive_root(_parse_canonical(raw, "archive root"))


def archive_root_reference(document):
    validate_archive_root(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["root_id"], ROOT_SCHEMA, raw)


def validate_selection_qualification(document):
    _schema_validate(document, SELECTION_SCHEMA)
    expected_id = _document_id(
        _SELECTION_PREFIX, _SELECTION_TAG, SELECTION_SCHEMA,
        document["body"])
    if document["qualification_id"] != expected_id:
        raise NormalReturnBatchArchiveRejected(
            "archived proposal selection identity is stale")
    body = document["body"]
    _validate_no_authority(body)
    if body["archive_persistence_authority"] is not False:
        raise NormalReturnBatchArchiveRejected(
            "selection document acquired archive-persistence authority")
    for field in (
            "batch_archive_root", "request_reference",
            "v1_proposal_bundle_reference", "v2_proposal_bundle_reference",
            "producer_return_reference",
            "normal_return_replay_receipt_reference",
            "bridge_envelope_reference", "selected_proposal"):
        _validate_reference(body[field], field)
    origins = body["selected_origin_artifacts"]
    for reference in origins:
        _validate_reference(reference, "selected proposal origin")
    if origins != sorted(origins, key=lambda row: row["artifact_id"]):
        raise NormalReturnBatchArchiveRejected(
            "selected proposal origins are not canonical")
    if len(origins) != len({row["artifact_id"] for row in origins}):
        raise NormalReturnBatchArchiveRejected(
            "selected proposal origins repeat an identity")
    if body["selected_origin_count"] != len(origins):
        raise NormalReturnBatchArchiveRejected(
            "selected proposal origin count is inconsistent")
    if body["selected_origin_accounting_sha256"] != _reference_digest(
            "autotqft-archived-selected-proposal-origins@v1", origins):
        raise NormalReturnBatchArchiveRejected(
            "selected proposal origin accounting digest is stale")
    return document


def loads_selection_qualification(raw):
    return validate_selection_qualification(
        _parse_canonical(raw, "archived proposal selection qualification"))


def _generic_exact_json_loader(schema, raw):
    document = _parse_canonical(raw, "archived " + schema)
    # Some retained input references are intentionally opaque carrier
    # profiles (for example a parent receipt fixture).  Content identity and
    # the producer-specific replay, not payload-shape guessing, authenticate
    # these bytes at this boundary.
    return document


def _root_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="archived_artifact",
            occurrence="artifact-%08d" % index,
            reference=reference)
        for index, reference in enumerate(document["body"]["artifact_index"])
    )


def _profile(schema, rules, loader, extractor, identity_profile):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=identity_profile,
        dependency_extraction_profile=(
            "complete-normal-return-archive-index@v1" if rules else
            "no-dependencies@v1"),
        dependency_rules=rules,
        validator=loader,
        dependency_extractor=extractor)


@functools.lru_cache(maxsize=1)
def compile_normal_return_batch_archive_profile_registry_candidate():
    root_profile = _profile(
        ROOT_SCHEMA,
        (("archived_artifact", _BRIDGE_ARTIFACT_SCHEMAS),),
        loads_archive_root,
        _root_occurrences,
        "normal-return-batch-archive-root-content-address@candidate-v1")
    child_profiles = tuple(
        _profile(
            schema, (),
            functools.partial(_generic_exact_json_loader, schema),
            lambda _document: (),
            "exact-bridge-artifact-content-address@candidate-v1")
        for schema in _BRIDGE_ARTIFACT_SCHEMAS)
    return CLOSURE.compile_candidate_profile_registry(
        (root_profile, *child_profiles))


def _bridge_reference_inventory(
        request, v1_bundle, v2_bundle, replay_receipt, envelope):
    invocation = v2_bundle["body"]["proposal_accounting"]["invocations"][0]
    references = {}

    def put(reference, label):
        _validate_reference(reference, label)
        artifact_id = reference["artifact_id"]
        prior = references.get(artifact_id)
        if prior is not None and prior != reference:
            raise NormalReturnBatchArchiveRejected(
                "bridge roles collide at one unequal artifact identity")
        references[artifact_id] = _copy_exact(reference)

    put(CONTRACT.document_reference(request), "solver request")
    put(COMPLETION.bundle_reference(v1_bundle, request), "v1 proposal bundle")
    put(REPLAY._bundle_reference(v2_bundle), "v2 proposal bundle")
    replay_raw = CI.canonical_bytes(replay_receipt)
    put(CONTRACT.artifact_reference(
        replay_receipt["receipt_id"], REPLAY.SCHEMA, replay_raw),
        "normal-return replay receipt")
    envelope_raw = CI.canonical_bytes(envelope)
    put(CONTRACT.artifact_reference(
        envelope["bridge_id"], BRIDGE_SCHEMA, envelope_raw),
        "real-batch bridge envelope")
    for reference in request["body"]["input_artifacts"]:
        put(reference, "solver input")
    if len(invocation["return_batch_artifacts"]) != 1:
        raise NormalReturnBatchArchiveRejected(
            "direct normal-return archive requires one producer return")
    put(invocation["return_batch_artifacts"][0], "producer return")
    for proposal in v2_bundle["body"]["proposals"]:
        put(proposal["proposal_artifact"], "proposal")
    for row in replay_receipt["body"]["reconstructed_presentations"]:
        put(row["origin_artifact"], "proposal origin")
    route_replay = replay_receipt["body"]["route_replay"]
    if route_replay["kind"] == (
            "DIRECT_SCALAR_FUSION_ATLAS_NORMAL_RETURN"):
        candidate = route_replay["coverage_candidate_artifact"]
        if candidate is not None:
            put(candidate, "full-atlas coverage candidate")
        for row in route_replay["witness_artifacts"]:
            put(row["artifact"], "full-atlas witness")
    return references


def _put_exact(resolver, reference, raw):
    _reference_matches_raw(reference, raw, "derived normal-return artifact")
    artifact_id = reference["artifact_id"]
    if artifact_id in resolver and resolver[artifact_id] != raw:
        raise NormalReturnBatchArchiveRejected(
            "derived artifact conflicts with retained exact bytes")
    resolver[artifact_id] = raw


def _find_return_artifact(route, artifacts):
    if route in {
            REPLAY.FUSION_ROUTE, REPLAY.BRAIDING_ROUTE,
            REPLAY.BRAIDING_ENUMERATION_ROUTE}:
        schema, prefix = (
            ADAPTER.CATEGORY_OUTPUT_SCHEMA, "category-producer-output-sha256-")
    elif route == REPLAY.FUSION_ATLAS_ROUTE:
        schema, prefix = (
            ADAPTER.CATEGORY_ATLAS_OUTPUT_SCHEMA,
            "category-atlas-producer-output-sha256-")
    elif route == REPLAY.A1_ROUTE:
        schema, prefix = A1.PRIMARY_SCHEMA, "a1-primary-output-sha256-"
    else:
        raise NormalReturnBatchArchiveUnsupported(
            "batch route has no direct normal-return replay")
    candidates = []
    for artifact_id, raw in sorted(artifacts.items()):
        try:
            document = _parse_canonical(raw, "retained producer candidate")
        except NormalReturnBatchArchiveRejected:
            # Required inputs, proposals and origins are checked by replay;
            # this scan does not infer their roles from malformed payloads.
            continue
        if not isinstance(document, dict) or document.get("schema") != schema:
            continue
        if artifact_id != prefix + _sha256(raw):
            raise NormalReturnBatchArchiveRejected(
                "retained producer return has a stale content identity")
        candidates.append(CONTRACT.artifact_reference(artifact_id, schema, raw))
    if len(candidates) != 1:
        raise NormalReturnBatchArchiveRejected(
            "direct batch must retain exactly one producer return")
    return candidates[0]


def _state_from_batch(batch):
    """Project the retained v1 batch, then replay once before publication."""
    if isinstance(batch, (tuple, list)):
        raise NormalReturnBatchArchiveUnsupported(
            "one archive represents one direct invocation, not multiple batches")
    if not isinstance(batch, COMPLETION.MaterializedProposalBatch):
        raise NormalReturnBatchArchiveRejected(
            "archive input must be ResolvedProposalBatch")
    try:
        request, v1_bundle = batch.request, batch.bundle
        COMPLETION.validate_bundle(v1_bundle, request)
        artifact_ids = batch.artifact_ids
        resolver = {key: batch.artifact_bytes(key) for key in artifact_ids}
        if batch.artifact_ids != artifact_ids:
            raise NormalReturnBatchArchiveRejected(
                "batch artifact inventory changed during snapshot")
        for document, reference in (
                (request, CONTRACT.document_reference(request)),
                (v1_bundle, COMPLETION.bundle_reference(v1_bundle, request))):
            raw = resolver[reference["artifact_id"]]
            _reference_matches_raw(reference, raw, "retained request/v1 bundle")
            if raw != CI.canonical_bytes(document):
                raise NormalReturnBatchArchiveRejected(
                    "batch did not retain its exact request/v1 bundle")
        outcome = v1_bundle["body"]["execution_outcome"]
        if outcome != "COMPLETED":
            raise NormalReturnBatchNoNormalReturn(
                "producer declared " + outcome + "; not a NORMAL_RETURN")
        route = request["body"]["solver_route_profile"]
        return_reference = _find_return_artifact(route, resolver)
        assignments = sorted((
            {"origin_id": origin_id, "proposal_artifact": row["proposal_artifact"]}
            for row in v1_bundle["body"]["proposals"]
            for origin_id in row["origin_ids"]),
            key=lambda row: (
                row["origin_id"], row["proposal_artifact"]["artifact_id"]))
        invocation = BUNDLE_V2.build_invocation(
            request, 1, BUNDLE_V2.NORMAL_RETURN, assignments, [return_reference])
        if route == REPLAY.FUSION_ATLAS_ROUTE:
            raw_accounting = BUNDLE_V2.raw_candidate_disposition_manifest_bound(
                return_reference)
        elif route == REPLAY.A1_ROUTE:
            parameter, ruleset = request["body"]["input_artifacts"]
            raw_accounting = BUNDLE_V2.raw_candidates_not_applicable_constructor(
                request, [parameter], [ruleset])
        else:
            raw_accounting = BUNDLE_V2.raw_candidates_not_exposed()
        v2_bundle = BUNDLE_V2.build_solver_proposal_bundle(
            request, outcome, v1_bundle["body"]["proposals"],
            v1_bundle["body"]["certificate_candidates"],
            v1_bundle["body"]["resume_frontiers"], [invocation], raw_accounting)
        _put_exact(resolver, REPLAY._bundle_reference(v2_bundle),
                   CI.canonical_bytes(v2_bundle))
        state = _derive_state(request, v1_bundle, v2_bundle, resolver)
        derived_ids = {
            state["v2_bundle"]["bundle_id"],
            state["replay_receipt"]["receipt_id"],
            state["envelope"]["bridge_id"],
        }
        if set(artifact_ids) != set(state["references"]) - derived_ids:
            raise NormalReturnBatchArchiveUnsupported(
                "v1 source batch contains derived or extraneous artifacts")
        return state
    except NormalReturnBatchArchiveRejected:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise NormalReturnBatchArchiveRejected(
            "retained batch did not form an exact normal-return closure") from exc


def _bridge_id(body):
    return "real-batch-v2-bridge-sha256-" + _sha256(CI.canonical_bytes([
        "autotqft-real-resolved-proposal-batch-v2-bridge@v1",
        BRIDGE_SCHEMA,
        body,
    ]))


def _build_envelope(request, v1_bundle, v2_bundle, replay_receipt):
    receipt_raw = CI.canonical_bytes(replay_receipt)
    v2_reference = REPLAY._bundle_reference(v2_bundle)
    receipt_reference = CONTRACT.artifact_reference(
        replay_receipt["receipt_id"], REPLAY.SCHEMA, receipt_raw)
    body = {
        "authority": BRIDGE_AUTHORITY,
        "request_reference": CONTRACT.document_reference(request),
        "v1_proposal_bundle_reference": COMPLETION.bundle_reference(v1_bundle, request),
        "v2_proposal_bundle_reference": _copy_exact(v2_reference),
        "normal_return_replay_receipt_reference": _copy_exact(
            receipt_reference),
        "solver_route_profile": request["body"]["solver_route_profile"],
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
        "schema": BRIDGE_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "bridge_id": _bridge_id(body),
        "body": body,
    }
    return envelope


def _derive_state(request, v1_bundle, v2_bundle, resolver):
    try:
        COMPLETION.validate_request(request)
        COMPLETION.validate_bundle(v1_bundle, request)
        BUNDLE_V2.validate_solver_proposal_bundle(v2_bundle, request)
    except (KeyError, TypeError, ValueError) as exc:
        raise NormalReturnBatchArchiveRejected(
            "archived v1/v2 normal-return documents failed validation") from exc
    if not isinstance(resolver, dict) or any(
            not isinstance(key, str) or not isinstance(raw, bytes)
            for key, raw in resolver.items()):
        raise NormalReturnBatchArchiveRejected(
            "bridge artifact resolver is not an exact byte map")
    accounting = v2_bundle["body"]["proposal_accounting"]
    invocations = accounting["invocations"]
    if len(invocations) != 1 or invocations[0]["boundary_outcome"] != (
            BUNDLE_V2.NORMAL_RETURN):
        raise NormalReturnBatchArchiveRejected(
            "archive candidate is not one direct normal-return invocation")
    invocation = invocations[0]
    if any(v1_bundle["body"][key] != v2_bundle["body"][key] for key in (
            "execution_outcome", "proposals", "certificate_candidates",
            "resume_frontiers")):
        raise NormalReturnBatchArchiveRejected(
            "v1 and v2 outcome/proposal/certificate/frontier projections differ")
    try:
        before_replay = dict(resolver)
        replay_receipt = REPLAY.replay_normal_return(request, v2_bundle, resolver)
        if resolver != before_replay:
            raise NormalReturnBatchArchiveRejected(
                "normal-return replay mutated the retained artifact closure")
    except REPLAY.NormalReturnReplayUnsupported as exc:
        raise NormalReturnBatchArchiveUnsupported(
            "producer-specific replay refused the invocation topology") from exc
    except (KeyError, TypeError, ValueError) as exc:
        raise NormalReturnBatchArchiveRejected(
            "archived producer-specific normal-return replay failed") from exc
    envelope = _build_envelope(request, v1_bundle, v2_bundle, replay_receipt)
    for document, key in ((replay_receipt, "receipt_id"), (envelope, "bridge_id")):
        raw = CI.canonical_bytes(document)
        _put_exact(resolver, CONTRACT.artifact_reference(
            document[key], document["schema"], raw), raw)

    references = _bridge_reference_inventory(
        request, v1_bundle, v2_bundle, replay_receipt, envelope)
    if set(resolver) - set(references):
        raise NormalReturnBatchArchiveUnsupported(
            "batch retains artifacts outside one direct invocation")
    if set(references) != set(resolver):
        raise NormalReturnBatchArchiveRejected(
            "bridge artifact inventory is missing required bytes or has extras")
    for artifact_id, reference in references.items():
        _reference_matches_raw(
            reference, resolver[artifact_id],
            "complete bridge artifact " + artifact_id)

    proposals = tuple(
        _copy_exact(row["proposal_artifact"])
        for row in v2_bundle["body"]["proposals"])
    origin_rows = replay_receipt["body"]["reconstructed_presentations"]
    origins = tuple(sorted(
        (_copy_exact(row["origin_artifact"]) for row in origin_rows),
        key=lambda row: row["artifact_id"]))
    all_bundle_origins = sorted(
        origin_id
        for proposal in v2_bundle["body"]["proposals"]
        for origin_id in proposal["origin_ids"])
    if all_bundle_origins != [row["artifact_id"] for row in origins]:
        raise NormalReturnBatchArchiveRejected(
            "v2 proposal owner union differs from replayed origin artifacts")
    return {
        "request": _copy_exact(request),
        "v1_bundle": _copy_exact(v1_bundle),
        "v2_bundle": _copy_exact(v2_bundle),
        "replay_receipt": _copy_exact(replay_receipt),
        "envelope": _copy_exact(envelope),
        "resolver": dict(resolver),
        "references": references,
        "invocation": _copy_exact(invocation),
        "proposal_artifacts": proposals,
        "origin_artifacts": origins,
    }


def _build_archive_root(state):
    references = sorted(
        (_copy_exact(reference) for reference in state["references"].values()),
        key=lambda row: row["artifact_id"])
    proposals = sorted(
        (_copy_exact(row) for row in state["proposal_artifacts"]),
        key=lambda row: row["artifact_id"])
    origins = sorted(
        (_copy_exact(row) for row in state["origin_artifacts"]),
        key=lambda row: row["artifact_id"])
    receipt_body = state["replay_receipt"]["body"]
    body = {
        "activation": "proposal-only",
        "authority": ROOT_AUTHORITY,
        "request_reference": CONTRACT.document_reference(state["request"]),
        "v1_proposal_bundle_reference": COMPLETION.bundle_reference(
            state["v1_bundle"], state["request"]),
        "v2_proposal_bundle_reference": REPLAY._bundle_reference(
            state["v2_bundle"]),
        "producer_return_reference": _copy_exact(
            state["invocation"]["return_batch_artifacts"][0]),
        "normal_return_replay_receipt_reference": CONTRACT.artifact_reference(
            state["replay_receipt"]["receipt_id"], REPLAY.SCHEMA,
            CI.canonical_bytes(state["replay_receipt"])),
        "bridge_envelope_reference": CONTRACT.artifact_reference(
            state["envelope"]["bridge_id"], BRIDGE_SCHEMA,
            CI.canonical_bytes(state["envelope"])),
        "solver_route_profile": state["request"]["body"][
            "solver_route_profile"],
        "invocation_id": state["invocation"]["invocation_id"],
        "proposal_artifacts": proposals,
        "origin_artifacts": origins,
        "artifact_index": references,
        "authenticated_normal_return_presentation_count": receipt_body[
            "authenticated_normal_return_presentation_count"],
        "distinct_proposal_count": receipt_body["distinct_proposal_count"],
        "byte_duplicate_materialization_count": receipt_body[
            "byte_duplicate_materialization_count"],
        "origin_count": len(origins),
        "artifact_count": len(references),
        "artifact_index_sha256": _reference_digest(
            "autotqft-normal-return-archive-artifact-index@v1", references),
        "proposal_owner_accounting_sha256": _reference_digest(
            "autotqft-normal-return-proposal-owner-accounting@v1",
            state["v2_bundle"]["body"]["proposals"]),
        "complete_bridge_artifact_inventory_bound": True,
        "complete_replayed_normal_return_projection_bound": True,
        "durable_archive_publication_required_before_selection": True,
        "producer_or_solver_reinvoked": False,
        "category_verifier_replayed": False,
        "producer_normal_return_causally_established": False,
        "durable_archive_established_by_this_document": False,
        "scientific_verdict": "NONE",
    }
    body.update({field: False for field in _FALSE_AUTHORITY_FIELDS})
    document = {
        "schema": ROOT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "root_id": _document_id(
            _ROOT_PREFIX, _ROOT_TAG, ROOT_SCHEMA, body),
        "body": body,
    }
    return validate_archive_root(document)


def _resolved_artifact(resolved, reference, label):
    try:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise NormalReturnBatchArchiveRejected(
                label + " reference differs from the loaded closure")
        raw = resolved.artifact_bytes(reference["artifact_id"])
        _reference_matches_raw(reference, raw, label)
        return raw
    except NormalReturnBatchArchiveRejected:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise NormalReturnBatchArchiveRejected(
            label + " is absent from the loaded closure") from exc


def _state_from_loaded_closure(resolved):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise NormalReturnBatchArchiveRejected(
            "fresh archive load did not return a resolved closure")
    if len(resolved.root_ids) != 1:
        raise NormalReturnBatchArchiveRejected(
            "normal-return archive closure must have exactly one root")
    root_id = resolved.root_ids[0]
    root_reference = resolved.artifact_reference(root_id)
    if root_reference["artifact_schema"] != ROOT_SCHEMA:
        raise NormalReturnBatchArchiveRejected(
            "loaded closure root has the wrong artifact schema")
    root = loads_archive_root(_resolved_artifact(
        resolved, root_reference, "normal-return archive root"))
    body = root["body"]
    resolver = {}
    for reference in body["artifact_index"]:
        resolver[reference["artifact_id"]] = _resolved_artifact(
            resolved, reference, "archived bridge artifact")

    request = CONTRACT.loads_exact_document(
        resolver[body["request_reference"]["artifact_id"]])
    v1_bundle = CONTRACT.loads_exact_document(
        resolver[body["v1_proposal_bundle_reference"]["artifact_id"]],
        linked_request=request)
    v2_bundle = _parse_canonical(
        resolver[body["v2_proposal_bundle_reference"]["artifact_id"]],
        "archived v2 proposal bundle")
    replay_receipt = _parse_canonical(
        resolver[body["normal_return_replay_receipt_reference"][
            "artifact_id"]],
        "archived normal-return replay receipt")
    envelope = _parse_canonical(
        resolver[body["bridge_envelope_reference"]["artifact_id"]],
        "archived real-batch bridge envelope")
    state = _derive_state(request, v1_bundle, v2_bundle, resolver)
    if (state["replay_receipt"] != replay_receipt or
            state["envelope"] != envelope):
        raise NormalReturnBatchArchiveRejected(
            "archived receipt/envelope differs from complete normal-return replay")
    rebuilt_root = _build_archive_root(state)
    if rebuilt_root != root:
        raise NormalReturnBatchArchiveRejected(
            "loaded archive root differs from a fresh exact reconstruction")
    state["root"] = root
    state["root_reference"] = root_reference
    state["manifest_id"] = resolved.manifest_id
    return state


class FreshLoadedNormalReturnBatch:
    """Zero-authority handle whose use always repeats physical archive load."""

    __slots__ = (
        "_archive_session", "_archive_directory", "_root_id",
        "_manifest_id", "_proposal_ids", "_sealed")

    def __init__(
            self, archive_session, archive_directory, state, *,
            _factory_token=None):
        if _factory_token is not _CAPABILITY_TOKEN:
            raise NormalReturnBatchArchiveRejected(
                "fresh-loaded capability lacks its archive factory")
        if not isinstance(archive_directory, str) or not archive_directory:
            raise NormalReturnBatchArchiveRejected(
                "fresh-loaded handle lacks a physical archive path")
        object.__setattr__(self, "_archive_session", archive_session)
        object.__setattr__(
            self, "_archive_directory", os.path.abspath(archive_directory))
        object.__setattr__(self, "_root_id", state["root"]["root_id"])
        object.__setattr__(self, "_manifest_id", state["manifest_id"])
        object.__setattr__(self, "_proposal_ids", tuple(
            row["proposal_artifact"]["artifact_id"]
            for row in state["v2_bundle"]["body"]["proposals"]))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("fresh-loaded archive capabilities are immutable")

    def __reduce__(self):
        raise TypeError("fresh-loaded archive capabilities are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("fresh-loaded archive capabilities are process-local")

    def __copy__(self):
        raise TypeError("fresh-loaded archive capabilities cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("fresh-loaded archive capabilities cannot be copied")

    @property
    def manifest_id(self):
        return self._manifest_id

    @property
    def root_id(self):
        return self._root_id

    @property
    def proposal_ids(self):
        return self._proposal_ids

    @property
    def archive_persistence_authority(self):
        return False

    @property
    def archive_observation_authority(self):
        return False

    @property
    def arbitrary_interruption_losslessness_authority(self):
        return False

    @property
    def scientific_authority(self):
        return False

    @property
    def release_authority(self):
        return False

    @property
    def writer_authority(self):
        return False

    def qualify(self, proposal_id):
        return qualify_archived_proposal(self, proposal_id)

    def qualify_many(self, proposal_ids=None):
        return qualify_archived_proposals(self, proposal_ids)


_CAPABILITY_TOKEN = object()


def _capability_state(capability):
    if not isinstance(capability, FreshLoadedNormalReturnBatch):
        raise NormalReturnBatchArchiveRejected(
            "proposal selection requires a fresh-loaded archive capability")
    archive_session_type = globals().get("NormalReturnBatchArchiveSession")
    if (
            archive_session_type is None or
            not isinstance(capability._archive_session,
                           archive_session_type)):
        raise NormalReturnBatchArchiveRejected(
            "proposal-selection handle lacks its archive session")
    try:
        # The handle and its token are deliberately non-authoritative.  This
        # read is repeated for every qualification, so an in-memory resolved
        # closure or a stale/deleted/corrupt path cannot mint an observation.
        loaded = capability._archive_session._archive.load(
            capability._archive_directory, capability._manifest_id)
        state = _state_from_loaded_closure(loaded)
    except NormalReturnBatchArchiveRejected:
        raise
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise NormalReturnBatchArchiveRejected(
            "proposal selection could not freshly reopen its physical archive") \
            from exc
    if (
            state["root"]["root_id"] != capability._root_id or
            state["manifest_id"] != capability._manifest_id):
        raise NormalReturnBatchArchiveRejected(
            "fresh-loaded capability changed its archive root")
    return state


def _selection_indexes(state):
    """Build the immutable proposal/owner lookup once for one loaded batch."""
    try:
        root_id = state["root"]["root_id"]
        proposal_rows = state["v2_bundle"]["body"]["proposals"]
        origin_rows = state["origin_artifacts"]
    except (KeyError, TypeError) as exc:
        raise NormalReturnBatchArchiveRejected(
            "archived selection state lacks its proposal/owner inventory") \
            from exc
    proposals = {
        row["proposal_artifact"]["artifact_id"]: row
        for row in proposal_rows}
    origin_references = {
        reference["artifact_id"]: reference for reference in origin_rows}
    if (
            len(proposals) != len(proposal_rows) or
            len(origin_references) != len(origin_rows)):
        raise NormalReturnBatchArchiveRejected(
            "archived selection state repeats a proposal or owner identity")
    return root_id, proposals, origin_references


def _qualification_from_state(
        state, proposal_id, *, selection_indexes=None):
    """Derive one owner-complete selection from one fully validated snapshot."""
    if not isinstance(proposal_id, str) or not proposal_id:
        raise NormalReturnBatchArchiveRejected(
            "archived proposal selection requires one proposal identity")
    if selection_indexes is None:
        indexed_root_id, proposals, origin_references = (
            _selection_indexes(state))
    else:
        try:
            indexed_root_id, proposals, origin_references = selection_indexes
        except (TypeError, ValueError) as exc:
            raise NormalReturnBatchArchiveRejected(
                "archived selection indexes are malformed") from exc
    if indexed_root_id != state["root"]["root_id"]:
        raise NormalReturnBatchArchiveRejected(
            "archived selection indexes belong to another batch root")
    try:
        selected = proposals[proposal_id]
    except KeyError as exc:
        raise NormalReturnBatchArchiveRejected(
            "selected proposal is outside the archived v2 bundle") from exc
    try:
        selected_origins = sorted(
            (_copy_exact(origin_references[origin_id])
             for origin_id in selected["origin_ids"]),
            key=lambda row: row["artifact_id"])
    except KeyError as exc:
        raise NormalReturnBatchArchiveRejected(
            "selected v2 owner is absent from the archived origin set") from exc

    for origin_reference in selected_origins:
        origin = _parse_canonical(
            state["resolver"][origin_reference["artifact_id"]],
            "selected archived proposal origin")
        if origin.get("body", {}).get("proposal_artifact") != (
                selected["proposal_artifact"]):
            raise NormalReturnBatchArchiveRejected(
                "archived proposal origin changed its selected owner")

    root_body = state["root"]["body"]
    body = {
        "authority": SELECTION_AUTHORITY,
        "archive_manifest_id": state["manifest_id"],
        "batch_archive_root": _copy_exact(state["root_reference"]),
        "request_reference": _copy_exact(root_body["request_reference"]),
        "v1_proposal_bundle_reference": _copy_exact(
            root_body["v1_proposal_bundle_reference"]),
        "v2_proposal_bundle_reference": _copy_exact(
            root_body["v2_proposal_bundle_reference"]),
        "producer_return_reference": _copy_exact(
            root_body["producer_return_reference"]),
        "normal_return_replay_receipt_reference": _copy_exact(
            root_body["normal_return_replay_receipt_reference"]),
        "bridge_envelope_reference": _copy_exact(
            root_body["bridge_envelope_reference"]),
        "solver_route_profile": root_body["solver_route_profile"],
        "invocation_id": root_body["invocation_id"],
        "selected_proposal": _copy_exact(selected["proposal_artifact"]),
        "selected_origin_artifacts": selected_origins,
        "selected_origin_count": len(selected_origins),
        "selected_origin_accounting_sha256": _reference_digest(
            "autotqft-archived-selected-proposal-origins@v1",
            selected_origins),
        "proposal_owner_accounting_sha256": root_body[
            "proposal_owner_accounting_sha256"],
        "selection_input_surface": "fresh_loaded_capability_and_proposal_id_only",
        "complete_selected_owner_set_derived_from_archived_v2_bundle": True,
        "all_selected_origins_reopened_from_archive": True,
        "physical_archive_reload_required_for_qualification": True,
        "fresh_archive_reload_observed": True,
        "archive_session_load_path_exercised": True,
        "standalone_document_establishes_physical_archive": False,
        "archive_aware_revalidation_required": True,
        "archive_persistence_authority": False,
        "archive_observation_authority": False,
        "producer_normal_return_causally_established": False,
        "scientific_verdict": "NONE",
    }
    body.update({field: False for field in _FALSE_AUTHORITY_FIELDS})
    document = {
        "schema": SELECTION_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "qualification_id": _document_id(
            _SELECTION_PREFIX, _SELECTION_TAG, SELECTION_SCHEMA, body),
        "body": body,
    }
    validate_selection_qualification(document)
    # Exact recomputation, including owner derivation, is the capability-bound
    # validator.  The standalone validator above checks only the immutable
    # document's structural/content-addressed contract.
    if body["batch_archive_root"] != state["root_reference"]:
        raise NormalReturnBatchArchiveRejected(
            "selection qualification changed its loaded archive root")
    return document


def qualify_archived_proposal(capability, proposal_id):
    """Select one archived proposal after one complete physical archive load."""
    return _qualification_from_state(
        _capability_state(capability), proposal_id)


def qualify_archived_proposals(capability, proposal_ids=None):
    """Select many proposals from one complete fresh-loaded batch snapshot.

    ``None`` means the complete proposal set.  An explicit subset carries no
    coverage or completeness authority; it only avoids reloading the identical
    immutable archive once per selected proposal.
    """
    return _qualifications_from_state(_capability_state(capability), proposal_ids)


def _qualifications_from_state(state, proposal_ids=None):
    """Derive the selected owner-complete documents within one read transaction."""
    all_ids = tuple(sorted(
        row["proposal_artifact"]["artifact_id"]
        for row in state["v2_bundle"]["body"]["proposals"]))
    if proposal_ids is None:
        selected_ids = all_ids
    else:
        if not isinstance(proposal_ids, (tuple, list)):
            raise NormalReturnBatchArchiveRejected(
                "multi-selection proposal identities are not an exact list")
        selected_ids = tuple(proposal_ids)
        if (
                any(not isinstance(value, str) or not value
                    for value in selected_ids) or
                len(selected_ids) != len(set(selected_ids))):
            raise NormalReturnBatchArchiveRejected(
                "multi-selection proposal identities are invalid or repeated")
        selected_ids = tuple(sorted(selected_ids))
    if not set(selected_ids).issubset(all_ids):
        raise NormalReturnBatchArchiveRejected(
            "multi-selection contains a proposal outside the archived batch")
    selection_indexes = _selection_indexes(state)
    return tuple(
        _qualification_from_state(
            state, proposal_id, selection_indexes=selection_indexes)
        for proposal_id in selected_ids)


def validate_selection_qualification_with_archive(document, capability):
    """Recompute one qualification from the fresh-loaded archived v2 bytes."""
    validate_selection_qualification(document)
    try:
        proposal_id = document["body"]["selected_proposal"]["artifact_id"]
        expected = qualify_archived_proposal(capability, proposal_id)
    except NormalReturnBatchArchiveRejected:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise NormalReturnBatchArchiveRejected(
            "selection qualification does not resolve against its archive") \
            from exc
    if document != expected:
        raise NormalReturnBatchArchiveRejected(
            "selection qualification differs from archived v2 owner derivation")
    return document


def validate_selection_qualifications_with_archive(documents, capability):
    """Recompute many qualifications after one complete physical reload."""
    if not isinstance(documents, (tuple, list)):
        raise NormalReturnBatchArchiveRejected(
            "archive-aware multi-validation requires an exact document list")
    exact_documents = tuple(documents)
    proposal_ids = []
    for document in exact_documents:
        validate_selection_qualification(document)
        try:
            proposal_ids.append(
                document["body"]["selected_proposal"]["artifact_id"])
        except (KeyError, TypeError) as exc:
            raise NormalReturnBatchArchiveRejected(
                "multi-validation document lacks its selected proposal") from exc
    if len(proposal_ids) != len(set(proposal_ids)):
        raise NormalReturnBatchArchiveRejected(
            "archive-aware multi-validation repeats one proposal")
    state = _capability_state(capability)
    selection_indexes = _selection_indexes(state)
    expected = tuple(
        _qualification_from_state(
            state, proposal_id, selection_indexes=selection_indexes)
        for proposal_id in sorted(proposal_ids))
    ordered_documents = tuple(sorted(
        exact_documents,
        key=lambda document: document["body"]["selected_proposal"][
            "artifact_id"]))
    if ordered_documents != expected:
        raise NormalReturnBatchArchiveRejected(
            "multi-selection qualifications differ from archived v2 owners")
    return ordered_documents


class NormalReturnBatchArchiveSession:
    """Process-local archive session for the fixed direct-route profiles."""

    __slots__ = ("_registry", "_archive", "_sealed")

    def __init__(self, registry):
        if not isinstance(registry, CLOSURE.CompiledProfileRegistry):
            raise NormalReturnBatchArchiveRejected(
                "normal-return archive requires a compiled profile registry")
        object.__setattr__(self, "_registry", registry)
        object.__setattr__(self, "_archive", ARCHIVE.open_archive_session(
            registry))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("normal-return archive sessions are immutable")

    def __reduce__(self):
        raise TypeError("normal-return archive sessions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("normal-return archive sessions are process-local")

    @property
    def scientific_authority(self):
        return False

    @property
    def writer_authority(self):
        return False

    def _fresh_capability(self, resolved, archive_directory):
        state = _state_from_loaded_closure(resolved)
        return FreshLoadedNormalReturnBatch(
            self, archive_directory, state, _factory_token=_CAPABILITY_TOKEN)

    def archive_batch(
            self, batch, archive_directory, quarantine_directory=None):
        state = _state_from_batch(batch)
        unsupported = {
            reference["artifact_schema"]
            for reference in state["references"].values()
            if reference["artifact_schema"] not in
                _BRIDGE_ARTIFACT_SCHEMAS}
        if unsupported:
            raise NormalReturnBatchArchiveUnsupported(
                "bridge uses unsupported artifact profiles: " +
                ", ".join(sorted(unsupported)))
        root = _build_archive_root(state)
        root_raw = CI.canonical_bytes(root)
        root_reference = archive_root_reference(root)
        assignments = [
            (reference, state["resolver"][artifact_id])
            for artifact_id, reference in sorted(state["references"].items())]
        assignments.append((root_reference, root_raw))
        try:
            resolved, _canonical_assignments = (
                CLOSURE.build_and_resolve_closure(
                    [root_reference], assignments, self._registry))
            result = self._archive.archive(
                resolved, archive_directory, quarantine_directory)
            # Never hand the in-memory pre-publication resolution to the
            # selector.  The only capability source is a fresh physical load.
            loaded = self._archive.load(
                archive_directory, result["manifest_id"])
        except NormalReturnBatchArchiveRejected:
            raise
        except (KeyError, TypeError, ValueError) as exc:
            raise NormalReturnBatchArchiveRejected(
                "normal-return durable archive transaction failed closed") \
                from exc
        return self._fresh_capability(loaded, archive_directory)

    def load(self, archive_directory, manifest_id):
        try:
            loaded = self._archive.load(archive_directory, manifest_id)
        except NormalReturnBatchArchiveRejected:
            raise
        except (KeyError, TypeError, ValueError) as exc:
            raise NormalReturnBatchArchiveRejected(
                "normal-return durable archive could not be freshly loaded") \
                from exc
        return self._fresh_capability(loaded, archive_directory)


def open_normal_return_batch_archive_session():
    return NormalReturnBatchArchiveSession(
        compile_normal_return_batch_archive_profile_registry_candidate())
