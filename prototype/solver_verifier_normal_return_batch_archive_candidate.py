"""Durable-before-selection boundary for one replayed normal-return batch.

The input is one ``ResolvedProposalBatch`` returned by a proposal adapter.
This owner interprets the complete returned scalar/atlas/A1 batch, rebuilds its
proposal/origin and v1/v2 wire projection, then
delegates objects-first/root-last persistence to ``closed_artifact_closure``.
The historical bridge envelope remains an unchanged wire artifact, not a
second process-local wrapper or an authority token. The v2 wire projection is
rebuilt here for one complete direct return; no generic multi-invocation
proposal protocol is needed by completion or archive readers. Public archive/load calls
return the complete state after physical byte confirmation. Publication reuses
its already checked reconstruction. A new standalone selection or validation
opens the supplied archive path and manifest once, builds one root-bound owner
index and derives every requested complete owner set. No locator class, cached
proof, caller-supplied origin list or completed-data migration is involved.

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

from autotqft.evidence import exact_json as CI
import closed_artifact_closure as CLOSURE
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import reference as REFERENCE
import solver_verifier_proposal_adapters as ADAPTER
from autotqft.verification.scalar_coverage import FUSION as F_COVERAGE
from autotqft.completion import quantum_group as A1


REPLAY_SCHEMA = "scientific-solver-normal-return-replay-receipt@v1-candidate"
REPLAY_AUTHORITY = (
    "producer_specific_exact_adapter_normal_return_batch_and_retention_only_"
    "no_scientific_verdict_no_identity_no_admission_no_release_no_writer_"
    "no_product")
AUTHENTICATED_PROPOSITION = (
    "one_direct_adapter_invocation_exact_normal_return_batch_and_retained_"
    "proposal_origin_projection")

CATEGORY_OUTPUT_SCHEMA = (
    "scientific-scalar-category-proposal-output@v1-candidate")
CATEGORY_OUTPUT_AUTHORITY = (
    "untrusted_coordinate_solver_output_no_verdict_no_coverage_no_identity_"
    "no_writer")
CATEGORY_ATLAS_OUTPUT_SCHEMA = (
    "scientific-scalar-fusion-atlas-proposal-output@v1-candidate")
CATEGORY_ATLAS_OUTPUT_AUTHORITY = (
    "untrusted_full_ideal_atlas_output_no_verdict_no_coverage_no_identity_"
    "no_writer")
ORIGIN_SCHEMA = "scientific-proposal-origin@v1-candidate"

FUSION_ROUTE = "scalar-pentagon-normal-return-batch@v1"
FUSION_ATLAS_ROUTE = (
    "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1")
BRAIDING_ROUTE = "scalar-hexagon-normal-return-batch@v1"
BRAIDING_ENUMERATION_ROUTE = (
    "scalar-hexagon-enumeration-normal-return-batch@v1")
A1_ROUTE = "a1-wzw-q6j-fr-constructor@v1"
SUPPORTED_ROUTES = {
    FUSION_ROUTE, FUSION_ATLAS_ROUTE, BRAIDING_ROUTE,
    BRAIDING_ENUMERATION_ROUTE, A1_ROUTE}

FUSION_PRESENTATION_PROFILE = "complete-exact-nf-presentation@v1"
BRAIDED_PRESENTATION_PROFILE = "complete-exact-nfr-presentation@v1"
BUNDLE_V2_SCHEMA = "scientific-solver-proposal-bundle@v2-candidate"
NORMAL_RETURN = "NORMAL_RETURN"
RAW_NOT_EXPOSED = "NOT_EXPOSED"
RAW_NOT_APPLICABLE_CONSTRUCTOR = "NOT_APPLICABLE_NON_ENUMERATIVE_CONSTRUCTOR"
RAW_DISPOSITION_MANIFEST_BOUND = "DISPOSITION_MANIFEST_BOUND"

class NormalReturnReplayRejected(ValueError):
    """The exact direct-route replay or retained projection is inconsistent."""


class NormalReturnReplayUnsupported(NormalReturnReplayRejected):
    """The v2 invocation shape cannot express the requested route safely."""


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
    BUNDLE_V2_SCHEMA: os.path.join(
        _HERE, "schemas", "scientific_solver_proposal_bundle_v2_candidate.schema.json"),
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
    COMPLETION.REQUEST_SCHEMA,
    COMPLETION.BUNDLE_SCHEMA,
    RECEIPT.SCHEMA,
    BUNDLE_V2_SCHEMA,
    REPLAY_SCHEMA,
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


@functools.lru_cache(maxsize=3)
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
        REFERENCE.validate(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise NormalReturnBatchArchiveRejected(
            label + " is not an exact artifact reference") from exc
    return reference


def _reference_matches_raw(reference, raw, label):
    _validate_reference(reference, label)
    if not isinstance(raw, bytes):
        raise NormalReturnBatchArchiveRejected(label + " is not exact bytes")
    try:
        expected = REFERENCE.build(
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
    return REFERENCE.build(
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

    put(COMPLETION.document_reference(request), "solver request")
    put(COMPLETION.bundle_reference(v1_bundle, request), "v1 proposal bundle")
    put(_bundle_reference(v2_bundle), "v2 proposal bundle")
    replay_raw = CI.canonical_bytes(replay_receipt)
    put(REFERENCE.build(
        replay_receipt["receipt_id"], REPLAY_SCHEMA, replay_raw),
        "normal-return replay receipt")
    envelope_raw = CI.canonical_bytes(envelope)
    put(REFERENCE.build(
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


def _receipt_id(body):
    return "solver-normal-return-replay-receipt-sha256-" + _sha256(
        CI.canonical_bytes([
            "autotqft-producer-specific-normal-return-replay@v1",
            REPLAY_SCHEMA,
            body,
        ]))


def _bundle_reference(bundle):
    raw = CI.canonical_bytes(bundle)
    return REFERENCE.build(
        bundle["bundle_id"], BUNDLE_V2_SCHEMA, raw)


class _ExactResolver:
    """Resolve every artifact identity once and retain the exact bytes."""

    def __init__(self, resolver):
        if not callable(resolver) and not hasattr(resolver, "__getitem__"):
            raise NormalReturnReplayRejected(
                "artifact resolver is neither callable nor an identity map")
        self._resolver = resolver
        self._cache = {}

    def get(self, reference, label):
        try:
            REFERENCE.validate(reference)
            artifact_id = reference["artifact_id"]
        except (TypeError, ValueError, KeyError) as exc:
            raise NormalReturnReplayRejected(
                label + " reference is malformed") from exc
        raw = self.get_by_content_address(artifact_id, label)
        COMPLETION.validate_artifact_bytes(reference, raw, label)
        return raw

    def get_by_content_address(self, artifact_id, label):
        """Resolve bytes whose full reference must be rebuilt from a manifest."""
        if not isinstance(artifact_id, str) or not artifact_id:
            raise NormalReturnReplayRejected(
                label + " content address is malformed")
        if artifact_id not in self._cache:
            try:
                raw = (
                    self._resolver(artifact_id)
                    if callable(self._resolver) else
                    self._resolver[artifact_id])
            except MemoryError:
                # Operational exhaustion is not absence or scientific rejection.
                raise
            except Exception as exc:
                raise NormalReturnReplayRejected(
                    label + " is absent from the exact artifact resolver") from exc
            if not isinstance(raw, bytes):
                raise NormalReturnReplayRejected(
                    label + " resolver value is not immutable bytes")
            self._cache[artifact_id] = raw
        return self._cache[artifact_id]


def _validate_return_request(request, route):
    # The route fixes its quantifier, input arity and completeness profile.
    query, target, profile, equivalence, arity = {
        FUSION_ROUTE: ("find_one_presentation", "fusion", "nf", "no", 1),
        FUSION_ATLAS_ROUTE: (
            "enumerate_declared_finite_solution_domain", "fusion", "nf",
            "fusion", 1),
        BRAIDING_ROUTE: (
            "complete_partial_presentation", "braided-fusion", "nfr", "no", 2),
        BRAIDING_ENUMERATION_ROUTE: (
            "enumerate_declared_finite_solution_domain", "braided-fusion",
            "nfr", "joint-fr", 2),
        A1_ROUTE: (
            "complete_partial_presentation", "braided-fusion", "nfr", "no", 2),
    }[route]
    body = request["body"]
    inputs = body["input_artifacts"]
    if (body["query_kind"] != query or
            body["target_profile"] != target + "-category-validity@v1" or
            body["presentation_profile"] !=
                "complete-exact-" + profile + "-presentation@v1" or
            body["equivalence_profile"] != (
                "no-equivalence-claim@v1" if equivalence == "no" else
                equivalence + "-equivalence@v1") or
            len(inputs) != arity or body["exact_coordinate_domain"] != inputs[0]):
        raise NormalReturnReplayRejected(
            "normal-return request changed its route quantifier or parent")


def _a1_parameter_documents(level):
    """Reconstruct the recorded A1 wire contract without running a constructor."""
    if isinstance(level, bool) or not isinstance(level, int) or level <= 0:
        raise NormalReturnReplayRejected("A1 symmetry level must be a positive integer")
    ruleset = {
        "schema": "symmetry-construction-ruleset@v1-candidate",
        "ruleset": A1.RULESET,
        "data_profile": A1.DATA_PROFILE,
        "formula_contract": _copy_exact(A1.FORMULA_CONTRACT),
        "scientific_verdict": "NONE",
        "verifier_authority": False,
        "coverage_authority": False,
        "writer_authority": False,
    }
    ruleset_raw = CI.canonical_bytes(ruleset)
    ruleset_reference = REFERENCE.build(
        "symmetry-ruleset-sha256-" + _sha256(ruleset_raw),
        ruleset["schema"], ruleset_raw)
    parameter = {
        "schema": "symmetry-constructor-parameter@v1-candidate",
        "ruleset": ruleset_reference,
        "coordinates": {"level": level},
        "coordinate_semantics": "a1-positive-integral-level",
        "requested_output": "complete-exact-nfr-presentation@v1",
        "scientific_verdict": "NONE",
        "family_exhaustion_authority": False,
        "category_identity_authority": False,
        "writer_authority": False,
    }
    parameter_raw = CI.canonical_bytes(parameter)
    parameter_reference = REFERENCE.build(
        "symmetry-parameter-sha256-" + _sha256(parameter_raw),
        parameter["schema"], parameter_raw)
    return (
        parameter, parameter_raw, parameter_reference,
        ruleset, ruleset_raw, ruleset_reference)


def _a1_parameter_binding(parameter, parameter_reference,
                          ruleset, ruleset_reference):
    # Reuse the literal formula/parameter contract, not the constructor,
    # current source/runtime or a historical S1 wrapper.
    try:
        level = parameter["coordinates"]["level"]
        expected, _, expected_ref, expected_rules, _, expected_rules_ref = (
            _a1_parameter_documents(level))
        if (CI.canonical_bytes(parameter) != CI.canonical_bytes(expected) or
                CI.canonical_bytes(ruleset) != CI.canonical_bytes(expected_rules) or
                parameter_reference != expected_ref or
                ruleset_reference != expected_rules_ref):
            raise NormalReturnReplayRejected(
                "A1 parameter/ruleset differs from its formula contract")
    except (KeyError, TypeError, ValueError) as exc:
        raise NormalReturnReplayRejected(
            "invalid A1 normal-return parameter/ruleset") from exc
    return level


def _return_bundle(request, proposals, return_reference, *,
                   execution_outcome="COMPLETED", certificate_candidates=()):
    """Encode the recorded wire format for one direct return.

    This is a projection, not authentication. Replay reconstructs every proposal
    and origin from the original producer bytes, then compares this entire
    projection, including request, invocation, counts and nonclaims.
    """
    assignments = sorted(
        ({"origin_id": origin_id, "proposal_artifact": row["proposal_artifact"]}
         for row in proposals for origin_id in row["origin_ids"]),
        key=lambda row: (row["origin_id"], row["proposal_artifact"]["artifact_id"]))
    route = request["body"]["solver_route_profile"]
    request_reference = COMPLETION.document_reference(request)
    invocation = {
        "invocation_ordinal": 1,
        "request_reference": request_reference,
        "solver_route_profile": route,
        "input_artifacts": request["body"]["input_artifacts"],
        "boundary_outcome": NORMAL_RETURN,
        "return_batch_artifacts": [return_reference],
        "observed_presentations": assignments,
        "observation_state": "ADAPTER_DECLARED_PENDING_RETURN_ARTIFACT_REPLAY",
        "observation_authentication_authority": False,
    }
    invocation["invocation_id"] = "solver-invocation-sha256-" + _sha256(
        CI.canonical_bytes(["autotqft-solver-normal-return-boundary@v2", invocation]))
    raw_accounting = {
        "state": RAW_NOT_EXPOSED,
        "raw_candidate_disposition_authority": False,
        "c8_set_claim_authority": False,
    }
    if route == FUSION_ATLAS_ROUTE:
        raw_accounting.update(
            state=RAW_DISPOSITION_MANIFEST_BOUND,
            disposition_manifest=return_reference, manifest_validation_authority=False)
    elif route == A1_ROUTE:
        parameter, ruleset = request["body"]["input_artifacts"]
        raw_accounting.update(
            state=RAW_NOT_APPLICABLE_CONSTRUCTOR, constructor_profile=route,
            constructor_parameter_artifacts=[parameter],
            construction_ruleset_artifacts=[ruleset],
            family_exhaustion_authority=False, census_authority=False,
            constructor_semantics_authentication_authority=False)
    body = {
        "authority": (
            "untrusted_solver_proposals_adapter_declared_normal_return_"
            "pending_return_artifact_replay_no_verdict_no_identity_no_admission_"
            "no_writer"),
        "request_reference": request_reference,
        "query_kind": request["body"]["query_kind"],
        "source_mode": request["body"]["source_mode"],
        "execution_outcome": execution_outcome,
        "proposals": proposals,
        "certificate_candidates": list(certificate_candidates),
        "resume_frontiers": [],
        "proposal_accounting": {
            "invocations": [invocation],
            "adapter_declared_normal_return_presentations_observed": len(assignments),
            "complete_presentations_retained": len(assignments),
            "distinct_complete_presentations": len(proposals),
            "byte_duplicate_materializations": len(assignments) - len(proposals),
            "emitted_distinct_proposals": len(proposals),
            "all_adapter_declared_normal_return_presentations_retained": True,
            "normal_return_observation_authentication_authority": False,
            "d5_lossless_accounting_authority": False,
            "raw_candidate_accounting": raw_accounting,
        },
        "scientific_verdict": "NONE",
        "search_exhaustion_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    return {
        "schema": BUNDLE_V2_SCHEMA,
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": CI.DIGEST_ALGORITHM,
        "bundle_id": _document_id(
            "solver-proposal-bundle-v2-sha256-",
            "autotqft-scientific-execution-contract@v2", BUNDLE_V2_SCHEMA, body),
        "body": _copy_exact(body),
    }


def _reopen_projection(reconstruction, resolver):
    for artifact_id, (reference, expected_raw) in sorted(
            reconstruction["proposal_bytes"].items()):
        if resolver.get(reference, "retained proposal " + artifact_id) != expected_raw:
            raise NormalReturnReplayRejected(
                "retained proposal bytes differ from the producer return")
    for artifact_id, (reference, expected_raw) in sorted(
            reconstruction["origin_bytes"].items()):
        if resolver.get(reference, "retained origin " + artifact_id) != expected_raw:
            raise NormalReturnReplayRejected(
                "retained origin bytes differ from the reconstructed assignment")


def _reject_role_collisions(request_reference, bundle_reference, invocation,
                            reconstruction):
    groups = [
        ("request", [request_reference]),
        ("bundle", [bundle_reference]),
        ("input", invocation["input_artifacts"]),
        ("return", invocation["return_batch_artifacts"]),
        ("proposal", [
            row["proposal_artifact"]
            for row in reconstruction["proposals"]]),
        ("origin", [
            row["origin_artifact"]
            for row in reconstruction["reconstructed_presentations"]]),
    ]
    route_replay = reconstruction.get("route_replay_artifacts", ())
    if route_replay:
        groups.append(("route_evidence", list(route_replay)))
    owners = {}
    for role, references in groups:
        for reference in references:
            artifact_id = reference["artifact_id"]
            prior = owners.get(artifact_id)
            if prior is not None and prior != role:
                raise NormalReturnReplayRejected(
                    "one artifact identity was reused across %s and %s roles" %
                    (prior, role))
            owners[artifact_id] = role


def _common_context(request, bundle, artifact_resolver):
    try:
        COMPLETION.validate_request(request)
        _schema_validate(bundle, BUNDLE_V2_SCHEMA)
    except (TypeError, ValueError, KeyError) as exc:
        raise NormalReturnReplayRejected(
            "normal-return replay requires an exact request and v2 bundle") from exc
    invocations = bundle["body"]["proposal_accounting"]["invocations"]
    if len(invocations) != 1:
        raise NormalReturnReplayUnsupported(
            "producer-specific replay supports exactly one direct invocation; "
            "multi-invocation first-positive/subroute execution is not "
            "expressible by this candidate")
    invocation = invocations[0]
    route = request["body"]["solver_route_profile"]
    if route not in SUPPORTED_ROUTES:
        raise NormalReturnReplayUnsupported(
            "solver route has no producer-specific single-invocation replay")
    _validate_return_request(request, route)
    if (
            invocation["invocation_ordinal"] != 1 or
            invocation["boundary_outcome"] != NORMAL_RETURN):
        raise NormalReturnReplayRejected(
            "direct replay requires one completed NORMAL_RETURN invocation")
    if len(invocation["return_batch_artifacts"]) != 1:
        raise NormalReturnReplayRejected(
            "direct producer replay requires exactly one unsplit return artifact")
    certificates = bundle["body"]["certificate_candidates"]
    frontiers = bundle["body"]["resume_frontiers"]
    if route == FUSION_ATLAS_ROUTE:
        if frontiers or len(certificates) > 1 or (
                certificates and (
                    certificates[0]["certificate_kind"] !=
                        "solution_family_coverage" or
                    certificates[0]["scientific_authority"] is not False)):
            raise NormalReturnReplayRejected(
                "full-atlas return has an invalid coverage-candidate/frontier "
                "shape")
    elif certificates or frontiers:
        raise NormalReturnReplayRejected(
            "direct proposal adapter replay cannot consume set certificates or frontiers")
    resolver = _ExactResolver(artifact_resolver)
    request_reference = COMPLETION.document_reference(request)
    bundle_reference = _bundle_reference(bundle)
    resolver.get(request_reference, "exact solver request")
    resolver.get(bundle_reference, "exact v2 proposal bundle")
    for reference in invocation["input_artifacts"]:
        resolver.get(reference, "exact solver input " + reference["artifact_id"])
    return {
        "request_reference": request_reference,
        "bundle_reference": bundle_reference,
        "invocation": invocation,
        "return_reference": invocation["return_batch_artifacts"][0],
        "resolver": resolver,
        "route": route,
    }


def _category_reconstruction(request, bundle, context):
    route, resolver = context["route"], context["resolver"]
    atlas = route == FUSION_ATLAS_ROUTE
    fusion = route in {FUSION_ROUTE, FUSION_ATLAS_ROUTE}
    mode = "fusion_atlas" if atlas else "fusion" if fusion else "braiding"
    reference = context["return_reference"]
    raw = resolver.get(reference, "complete scalar producer return")
    schema = CATEGORY_ATLAS_OUTPUT_SCHEMA if atlas else CATEGORY_OUTPUT_SCHEMA
    prefix = ("category-atlas-producer-output-sha256-" if atlas else
              "category-producer-output-sha256-")
    if reference != REFERENCE.build(
            prefix + _sha256(raw), schema, raw):
        raise NormalReturnReplayRejected(
            "scalar producer return changed its schema or content identity")
    output = _parse_canonical(raw, "complete scalar producer return")
    parent_ref = request["body"]["exact_coordinate_domain"]
    parent = ADAPTER._exact_spec(
        resolver.get(parent_ref, "scalar coordinate parent"), "scalar parent")
    if (parent["indexing"] != "scalar@v1" or parent["R"] or
            (fusion and parent["F"])):
        raise NormalReturnReplayRejected(
            "scalar return requires its exact N-only or N/F parent")
    accounting = bundle["body"]["proposal_accounting"]["raw_candidate_accounting"]
    if output["execution_outcome"] != bundle["body"]["execution_outcome"]:
        raise NormalReturnReplayRejected("scalar return and bundle outcomes differ")
    if atlas:
        if (output["execution_outcome"] != "COMPLETED" or
                accounting["state"] != RAW_DISPOSITION_MANIFEST_BOUND or
                accounting["disposition_manifest"] != reference or
                accounting["manifest_validation_authority"] is not False):
            raise NormalReturnReplayRejected(
                "atlas return changed its outcome or complete raw accounting")
        witnesses = {
            name: resolver.get_by_content_address(
                F_COVERAGE.witness_artifact_id(name, digest),
                "atlas witness " + name)
            for name, _, digest in F_COVERAGE.witness_reference_rows(
                output["coverage_candidate_payload"])}
        certificates, retained, witness_rows = ADAPTER.atlas_evidence(
            request, output, parent, witnesses)
        if bundle["body"]["certificate_candidates"] != certificates:
            raise NormalReturnReplayRejected(
                "atlas candidate differs from its complete return and witnesses")
        for candidate_ref, expected_raw in retained:
            if resolver.get(candidate_ref, "atlas coverage candidate") != expected_raw:
                raise NormalReturnReplayRejected(
                    "retained atlas candidate differs from its reconstructed bytes")
        route_replay = {
            "kind": "DIRECT_SCALAR_FUSION_ATLAS_NORMAL_RETURN",
            "producer_mode": mode,
            "coverage_candidate_artifact": (
                certificates[0]["artifact"] if certificates else None),
            "witness_artifacts": witness_rows,
            "all_materialized_presentations_and_witnesses_reopened": True,
            "coverage_candidate_validated_structurally": True,
            "coverage_replayed": False, "c8_set_claim_authority": False,
        }
    else:
        if accounting["state"] != RAW_NOT_EXPOSED:
            raise NormalReturnReplayRejected(
                "scalar normal return does not expose internal CAS candidates")
        ADAPTER.validate_category_output(output, mode, parent)
        enumeration = route == BRAIDING_ENUMERATION_ROUTE
        route_replay = {
            "kind": ("DIRECT_SCALAR_BRAIDING_ENUMERATION_NORMAL_RETURN"
                     if enumeration else
                     "DIRECT_SCALAR_" + mode.upper() + "_NORMAL_RETURN"),
            "producer_mode": mode,
            "legacy_output_count_interpretation":
                "normal_return_complete_presentation_rows_only_no_raw_cas_claim",
            "raw_cas_candidates_exposed": False,
        }
        if enumeration:
            route_replay.update(
                declared_family_quantifier=(
                    "complete_return_batch_for_declared_finite_r_domain_"
                    "pending_independent_c8"),
                coverage_replayed=False, c8_set_claim_authority=False)
    reconstruction = COMPLETION.project_materializations(
        request, output["complete_presentations"], lane="category_coordinates",
        producer_artifacts=[reference])
    if atlas:
        reconstruction["route_replay_artifacts"] = tuple(
            [row["artifact"] for row in certificates] +
            [row["artifact"] for row in witness_rows])
    return reconstruction, route_replay


def _a1_reconstruction(request, bundle, context):
    if bundle["body"]["execution_outcome"] != "COMPLETED":
        raise NormalReturnReplayRejected(
            "A1 constructor normal return must be completed")
    accounting = bundle["body"]["proposal_accounting"]
    raw_accounting = accounting["raw_candidate_accounting"]
    if raw_accounting["state"] != (
            RAW_NOT_APPLICABLE_CONSTRUCTOR):
        raise NormalReturnReplayRejected(
            "A1 return lacks non-enumerative constructor accounting")
    parameter_reference, ruleset_reference = request["body"]["input_artifacts"]
    if (
            parameter_reference["artifact_schema"] !=
                "symmetry-constructor-parameter@v1-candidate" or
            ruleset_reference["artifact_schema"] !=
                "symmetry-construction-ruleset@v1-candidate" or
            raw_accounting["constructor_parameter_artifacts"] !=
                [parameter_reference] or
            raw_accounting["construction_ruleset_artifacts"] !=
                [ruleset_reference]):
        raise NormalReturnReplayRejected(
            "A1 constructor accounting changed parameter/ruleset ownership")
    parameter_raw = context["resolver"].get(
        parameter_reference, "A1 constructor parameter")
    ruleset_raw = context["resolver"].get(
        ruleset_reference, "A1 construction ruleset")
    parameter = _parse_canonical(
        parameter_raw, "A1 constructor parameter")
    ruleset = _parse_canonical(
        ruleset_raw, "A1 construction ruleset")
    level = _a1_parameter_binding(
        parameter, parameter_reference, ruleset, ruleset_reference)

    return_reference = context["return_reference"]
    primary_raw = context["resolver"].get(
        return_reference, "A1 primary constructor return")
    if (
            return_reference["artifact_schema"] != A1.PRIMARY_SCHEMA or
            return_reference["media_type"] != "application/json" or
            return_reference["artifact_id"] !=
                "a1-primary-output-sha256-" + _sha256(primary_raw)):
        raise NormalReturnReplayRejected(
            "A1 return artifact is not the direct primary-output identity")
    primary = _parse_canonical(
        primary_raw, "A1 primary constructor return")
    try:
        A1.validate_primary_output(primary, expected_level=level)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise NormalReturnReplayRejected(
            "A1 primary output differs from its parameterized return contract") from exc
    rows = [{
        "origin_id": "a1-wzw-q6j-fr/level-%04d" % level,
        "spec": primary["spec"],
    }]
    reconstruction = COMPLETION.project_materializations(
        request, rows, lane="symmetry_coordinates",
        producer_artifacts=[return_reference])
    if len(reconstruction["proposals"]) != 1:
        raise NormalReturnReplayRejected(
            "one A1 parameter did not reconstruct exactly one return proposal")
    route_replay = {
        "kind": "A1_SINGLE_PARAMETERIZED_CONSTRUCTOR_NORMAL_RETURN",
        "constructor_parameter_artifact": parameter_reference,
        "construction_ruleset_artifact": ruleset_reference,
        "level": level,
        "single_parameterized_constructor_return_authenticated": True,
        "constructor_semantics_authentication_authority": False,
        "family_exhaustion_authority": False,
    }
    return reconstruction, route_replay


def _build_receipt(request, bundle, context, reconstruction, route_replay):
    invocation = context["invocation"]
    presentations = reconstruction["reconstructed_presentations"]
    proposal_artifacts = [
        row["proposal_artifact"] for row in reconstruction["proposals"]]
    body = {
        "authority": REPLAY_AUTHORITY,
        "authenticated_proposition": AUTHENTICATED_PROPOSITION,
        "request_reference": context["request_reference"],
        "proposal_bundle_reference": context["bundle_reference"],
        "invocation_id": invocation["invocation_id"],
        "invocation_ordinal": invocation["invocation_ordinal"],
        "solver_route_profile": context["route"],
        "input_artifacts": _copy_exact(invocation["input_artifacts"]),
        "return_batch_artifact": _copy_exact(context["return_reference"]),
        "route_replay": _copy_exact(route_replay),
        "reconstructed_presentations": _copy_exact(presentations),
        "proposal_artifacts": _copy_exact(proposal_artifacts),
        "authenticated_normal_return_presentation_count": len(presentations),
        "distinct_proposal_count": len(proposal_artifacts),
        "byte_duplicate_materialization_count": (
            len(presentations) - len(proposal_artifacts)),
        "adapter_normal_return_batch_authenticated": True,
        "adapter_normal_return_batch_retention_authenticated": True,
        "retention_scope": (
            "all_reconstructed_artifacts_reopened_as_exact_bytes_in_this_"
            "resolver_no_durability_or_interruption_claim"),
        "arbitrary_interruption_losslessness_authority": False,
        "raw_cas_candidate_accounting_authority": False,
        "raw_candidate_disposition_authority": False,
        "coverage_authority": False,
        "c8_set_claim_authority": False,
        "search_exhaustion_authority": False,
        "family_exhaustion_authority": False,
        "constructor_semantics_authentication_authority": False,
        "equivalence_authority": False,
        "scientific_verdict": "NONE",
        "verdict_authority": False,
        "object_validity_authority": False,
        "identity_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    receipt = {
        "schema": REPLAY_SCHEMA,
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": CI.DIGEST_ALGORITHM,
        "receipt_id": _receipt_id(body),
        "body": body,
    }
    return receipt


def replay_normal_return(request, bundle, artifact_resolver):
    """Reconstruct one whole recorded return; no solver or verifier is invoked."""
    context = _common_context(request, bundle, artifact_resolver)
    try:
        reconstruction, route_replay = (
            _a1_reconstruction(request, bundle, context)
            if context["route"] == A1_ROUTE else
            _category_reconstruction(request, bundle, context))
        expected_bundle = _return_bundle(
            request, reconstruction["proposals"], context["return_reference"],
            execution_outcome=bundle["body"]["execution_outcome"],
            certificate_candidates=bundle["body"]["certificate_candidates"])
        if CI.canonical_bytes(bundle) != CI.canonical_bytes(expected_bundle):
            raise NormalReturnReplayRejected(
                "v2 bundle differs from the complete direct-return reconstruction")
        _reject_role_collisions(
            context["request_reference"], context["bundle_reference"],
            context["invocation"], reconstruction)
        _reopen_projection(reconstruction, context["resolver"])
    except (KeyError, TypeError, ValueError) as exc:
        raise NormalReturnReplayRejected(
            "recorded normal-return projection is invalid") from exc
    return _build_receipt(
        request, bundle, context, reconstruction, route_replay)


def validate_normal_return_replay_receipt(
        receipt, request, bundle, artifact_resolver):
    """Check a stored receipt against the entire original return, not its seal."""
    expected = replay_normal_return(request, bundle, artifact_resolver)
    if CI.canonical_bytes(receipt) != CI.canonical_bytes(expected):
        raise NormalReturnReplayRejected(
            "stored receipt differs from the complete reconstructed return")
    return receipt


def _find_return_artifact(route, artifacts):
    if route in {
            FUSION_ROUTE, BRAIDING_ROUTE,
            BRAIDING_ENUMERATION_ROUTE}:
        schema, prefix = (
            ADAPTER.CATEGORY_OUTPUT_SCHEMA, "category-producer-output-sha256-")
    elif route == FUSION_ATLAS_ROUTE:
        schema, prefix = (
            ADAPTER.CATEGORY_ATLAS_OUTPUT_SCHEMA,
            "category-atlas-producer-output-sha256-")
    elif route == A1_ROUTE:
        schema, prefix = A1.PRIMARY_SCHEMA, "a1-primary-output-sha256-"
    else:
        raise NormalReturnBatchArchiveUnsupported(
            "batch route has no direct normal-return replay")
    # The direct adapter fixes the return's namespace. Do not parse every
    # complete F/R presentation merely to locate its enclosing return. The
    # whole replay below still opens every required input/proposal/origin and
    # rejects all extra artifacts, including returns under another identity.
    candidates = []
    for artifact_id, raw in artifacts.items():
        if not isinstance(artifact_id, str) or not artifact_id.startswith(prefix):
            continue
        try:
            document = _parse_canonical(raw, "retained producer candidate")
        except NormalReturnBatchArchiveRejected:
            continue  # Required inputs are still checked by the full replay.
        # Caller-chosen input names may share this prefix. The schema, not
        # the name alone, distinguishes an actual producer return.
        if not isinstance(document, dict) or document.get("schema") != schema:
            continue
        if artifact_id != prefix + _sha256(raw):
            raise NormalReturnBatchArchiveRejected(
                "retained producer return has a stale content identity")
        candidates.append(REFERENCE.build(artifact_id, schema, raw))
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
        for document, address in ((request, "request_id"), (v1_bundle, "bundle_id")):
            # The complete request/bundle was validated above. Compare its
            # retained bytes directly, without rebuilding/rechecking a digest.
            if resolver[document[address]] != CI.canonical_bytes(document):
                raise NormalReturnBatchArchiveRejected(
                    "batch did not retain its exact request/v1 bundle")
        outcome = v1_bundle["body"]["execution_outcome"]
        if outcome != "COMPLETED":
            raise NormalReturnBatchNoNormalReturn(
                "producer declared " + outcome + "; not a NORMAL_RETURN")
        route = request["body"]["solver_route_profile"]
        return_reference = _find_return_artifact(route, resolver)
        v2_bundle = _return_bundle(
            request, v1_bundle["body"]["proposals"], return_reference,
            execution_outcome=outcome,
            certificate_candidates=v1_bundle["body"]["certificate_candidates"])
        _put_exact(resolver, _bundle_reference(v2_bundle),
                   CI.canonical_bytes(v2_bundle))
        state = _derive_state(request, v1_bundle, v2_bundle, resolver)
        if set(artifact_ids) != set(source_artifact_bytes(state)):
            raise NormalReturnBatchArchiveUnsupported(
                "v1 source batch contains derived or extraneous artifacts")
        return state
    except NormalReturnBatchArchiveRejected:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise NormalReturnBatchArchiveRejected(
            "retained batch did not form an exact normal-return closure") from exc


def source_artifact_bytes(state):
    """Project original v1 bytes from a fully checked normal-return state.

    The writer and completed-attempt reader use the same inverse projection.
    Call only after this owner's complete derivation or physical archive load
    in the current transaction; this pure projection grants no authority.
    """
    derived_ids = {
        state["v2_bundle"]["bundle_id"],
        state["replay_receipt"]["receipt_id"],
        state["envelope"]["bridge_id"],
    }
    return {key: raw for key, raw in state["resolver"].items()
            if key not in derived_ids}


def _bridge_id(body):
    return "real-batch-v2-bridge-sha256-" + _sha256(CI.canonical_bytes([
        "autotqft-real-resolved-proposal-batch-v2-bridge@v1",
        BRIDGE_SCHEMA,
        body,
    ]))


def _build_envelope(request, v1_bundle, v2_bundle, replay_receipt):
    receipt_raw = CI.canonical_bytes(replay_receipt)
    v2_reference = _bundle_reference(v2_bundle)
    receipt_reference = REFERENCE.build(
        replay_receipt["receipt_id"], REPLAY_SCHEMA, receipt_raw)
    body = {
        "authority": BRIDGE_AUTHORITY,
        "request_reference": COMPLETION.document_reference(request),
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
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": CI.DIGEST_ALGORITHM,
        "bridge_id": _bridge_id(body),
        "body": body,
    }
    return envelope


def _derive_state(request, v1_bundle, v2_bundle, resolver):
    # Both owning entry paths validate the complete request/v1 pair before
    # calling here. Reconstruct the distinct v2 return accounting once.
    if not isinstance(resolver, dict) or any(
            not isinstance(key, str) or not isinstance(raw, bytes)
            for key, raw in resolver.items()):
        raise NormalReturnBatchArchiveRejected(
            "bridge artifact resolver is not an exact byte map")
    try:
        replay_receipt = replay_normal_return(request, v2_bundle, resolver)
    except NormalReturnReplayUnsupported as exc:
        raise NormalReturnBatchArchiveUnsupported(
            "producer-specific replay refused the invocation topology") from exc
    except (KeyError, TypeError, ValueError) as exc:
        raise NormalReturnBatchArchiveRejected(
            "archived producer-specific normal-return replay failed") from exc
    invocation = v2_bundle["body"]["proposal_accounting"]["invocations"][0]
    if any(v1_bundle["body"][key] != v2_bundle["body"][key] for key in (
            "execution_outcome", "proposals", "certificate_candidates",
            "resume_frontiers")):
        raise NormalReturnBatchArchiveRejected(
            "v1 and v2 outcome/proposal/certificate/frontier projections differ")
    envelope = _build_envelope(request, v1_bundle, v2_bundle, replay_receipt)
    for document, key in ((replay_receipt, "receipt_id"), (envelope, "bridge_id")):
        raw = CI.canonical_bytes(document)
        _put_exact(resolver, REFERENCE.build(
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
        "request_reference": COMPLETION.document_reference(state["request"]),
        "v1_proposal_bundle_reference": COMPLETION.bundle_reference(
            state["v1_bundle"], state["request"]),
        "v2_proposal_bundle_reference": _bundle_reference(
            state["v2_bundle"]),
        "producer_return_reference": _copy_exact(
            state["invocation"]["return_batch_artifacts"][0]),
        "normal_return_replay_receipt_reference": REFERENCE.build(
            state["replay_receipt"]["receipt_id"], REPLAY_SCHEMA,
            CI.canonical_bytes(state["replay_receipt"])),
        "bridge_envelope_reference": REFERENCE.build(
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
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": CI.DIGEST_ALGORITHM,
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

    request = COMPLETION.loads_exact_document(
        resolver[body["request_reference"]["artifact_id"]])
    v1_bundle = COMPLETION.loads_exact_document(
        resolver[body["v1_proposal_bundle_reference"]["artifact_id"]],
        request=request)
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
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": CI.DIGEST_ALGORITHM,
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


def qualify_archived_proposals(archive_directory, manifest_id, proposal_ids=None):
    """Select many proposals from one complete fresh-loaded batch snapshot.

    ``None`` means the complete proposal set.  An explicit subset carries no
    coverage or completeness authority; it only avoids reloading the identical
    immutable archive once per selected proposal.
    """
    return selection_qualifications_from_state(
        load_archive_state(archive_directory, manifest_id), proposal_ids)


def normalized_proposal_selection(proposal_ids):
    """Check a caller's selection shape before any expensive archive read."""
    if proposal_ids is None:
        return None
    if not isinstance(proposal_ids, (tuple, list)):
        raise NormalReturnBatchArchiveRejected(
            "multi-selection proposal identities are not an exact list")
    selected_ids = tuple(proposal_ids)
    if (any(not isinstance(value, str) or not value for value in selected_ids) or
            len(selected_ids) != len(set(selected_ids))):
        raise NormalReturnBatchArchiveRejected(
            "multi-selection proposal identities are invalid or repeated")
    return tuple(sorted(selected_ids))


def selection_qualifications_from_state(state, proposal_ids=None):
    """Derive owner-complete selections from this transaction's checked state.

    The caller must already have completed ``load_archive_state``; selection
    does not reopen, authenticate, or establish persistence on its own.
    """
    all_ids = tuple(sorted(
        row["proposal_artifact"]["artifact_id"]
        for row in state["v2_bundle"]["body"]["proposals"]))
    selected_ids = normalized_proposal_selection(proposal_ids)
    if selected_ids is None:
        selected_ids = all_ids
    if not set(selected_ids).issubset(all_ids):
        raise NormalReturnBatchArchiveRejected(
            "multi-selection contains a proposal outside the archived batch")
    selection_indexes = _selection_indexes(state)
    return tuple(
        _qualification_from_state(
            state, proposal_id, selection_indexes=selection_indexes)
        for proposal_id in selected_ids)


def validate_selection_qualifications_with_archive(documents, archive_directory, manifest_id):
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
    state = load_archive_state(archive_directory, manifest_id)
    expected = selection_qualifications_from_state(state, proposal_ids)
    ordered_documents = tuple(sorted(
        exact_documents,
        key=lambda document: document["body"]["selected_proposal"][
            "artifact_id"]))
    if ordered_documents != expected:
        raise NormalReturnBatchArchiveRejected(
            "multi-selection qualifications differ from archived v2 owners")
    return ordered_documents


def load_archive_state(archive_directory, manifest_id):
    """One whole physical read and producer-specific reconstruction."""
    try:
        return _state_from_loaded_closure(
            CLOSURE.load_archive(archive_directory, manifest_id,
                compile_normal_return_batch_archive_profile_registry_candidate()))
    except NormalReturnBatchArchiveRejected:
        raise
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise NormalReturnBatchArchiveRejected(
            "normal-return archive could not be freshly reopened") from exc


def archive_batch(batch, archive_directory, quarantine_directory=None):
    """Publish checked return semantics with complete physical-byte confirmation."""
    state = _state_from_batch(batch)
    unsupported = {reference["artifact_schema"]
        for reference in state["references"].values()
        if reference["artifact_schema"] not in _BRIDGE_ARTIFACT_SCHEMAS}
    if unsupported:
        raise NormalReturnBatchArchiveUnsupported(
            "bridge uses unsupported artifact profiles: " + ", ".join(sorted(unsupported)))
    root = _build_archive_root(state)
    root_raw = CI.canonical_bytes(root)
    root_reference = archive_root_reference(root)
    assignments = [(reference, state["resolver"][artifact_id])
        for artifact_id, reference in sorted(state["references"].items())]
    assignments.append((root_reference, root_raw))
    registry = compile_normal_return_batch_archive_profile_registry_candidate()
    try:
        _result, loaded = CLOSURE.publish_archive(
            [root_reference], assignments, registry,
            archive_directory, quarantine_directory)
    except NormalReturnBatchArchiveRejected:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise NormalReturnBatchArchiveRejected(
            "normal-return archive transaction failed closed") from exc
    # The publisher has compared every physical byte with these inputs, before
    # and after root publication. Do not repeat the same producer reconstruction.
    # A later public load still reopens and reconstructs the entire return.
    state.update(root=root, root_reference=root_reference, manifest_id=loaded.manifest_id)
    return state
