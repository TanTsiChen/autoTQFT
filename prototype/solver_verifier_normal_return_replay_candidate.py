"""Exact producer-specific replay of four direct v2 normal-return routes.

This additive candidate authenticates one already completed adapter boundary:
the exact returned artifact is parsed, its proposal and content-derived origin
projection is rebuilt, and every rebuilt byte string is reopened through the
supplied artifact resolver.  It supports only direct scalar-F, full-ideal
scalar-F atlas, direct scalar-R, and single-parameter A1 constructor adapters.

The current proposal-bundle v2 invocation row cannot express the nested
pentagon/selected-F-parent/hexagon relation of first-positive execution.
Multi-invocation and unknown routes are therefore explicitly unsupported;
they are never flattened into one invocation and no uncalled solver is
invented.  A successful receipt says only that one adapter normal-return batch
and its retained proposal/origin projection were authenticated.  It says
nothing about solver-internal CAS candidates, interruption before normal
return, coverage, C8, family exhaustion, constructor mathematics, object
validity, equivalence, identity, admission, release, writing, or product state.
"""

import functools
import hashlib
import os

import jsonschema

import canonical_identity as CI
import db_schema
import solver_verifier_contract as CONTRACT
import solver_verifier_proposal_bundle_v2 as BUNDLE_V2
import solver_verifier_scalar_fusion_coverage as F_COVERAGE
import symmetry_a1_s1 as A1


SCHEMA = "scientific-solver-normal-return-replay-receipt@v1-candidate"
AUTHORITY = (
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
ORIGIN_AUTHORITY = (
    "untrusted_proposal_origin_no_verdict_no_identity_no_writer")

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

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_solver_normal_return_replay_receipt_v1_candidate.schema.json")


class NormalReturnReplayRejected(ValueError):
    """The exact direct-route replay or retained projection is inconsistent."""


class NormalReturnReplayUnsupported(NormalReturnReplayRejected):
    """The v2 invocation shape cannot express the requested route safely."""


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


def _receipt_id(body):
    return "solver-normal-return-replay-receipt-sha256-" + _sha256(
        CI.canonical_bytes([
            "autotqft-producer-specific-normal-return-replay@v1",
            SCHEMA,
            body,
        ]))


def _bundle_reference(bundle):
    raw = CI.canonical_bytes(bundle)
    return CONTRACT.artifact_reference(
        bundle["bundle_id"], BUNDLE_V2.SCHEMA, raw)


def _artifact_bytes_match(reference, raw, label):
    if not isinstance(raw, bytes):
        raise NormalReturnReplayRejected(label + " resolver value is not bytes")
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (TypeError, ValueError, KeyError) as exc:
        raise NormalReturnReplayRejected(
            label + " has an invalid artifact reference") from exc
    if expected != reference:
        raise NormalReturnReplayRejected(
            label + " bytes differ from their exact artifact reference")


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
            CONTRACT._validate_artifact_reference(reference)
            artifact_id = reference["artifact_id"]
        except (TypeError, ValueError, KeyError) as exc:
            raise NormalReturnReplayRejected(
                label + " reference is malformed") from exc
        if artifact_id not in self._cache:
            try:
                raw = (
                    self._resolver(artifact_id)
                    if callable(self._resolver) else
                    self._resolver[artifact_id])
            except MemoryError:
                # Resource exhaustion is an operational failure, never
                # evidence that an exact artifact is absent or malformed.
                raise
            except Exception as exc:
                raise NormalReturnReplayRejected(
                    label + " is absent from the exact artifact resolver") from exc
            if not isinstance(raw, bytes):
                raise NormalReturnReplayRejected(
                    label + " resolver value is not immutable bytes")
            self._cache[artifact_id] = raw
        raw = self._cache[artifact_id]
        _artifact_bytes_match(reference, raw, label)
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
                raise
            except Exception as exc:
                raise NormalReturnReplayRejected(
                    label + " is absent from the exact artifact resolver") from exc
            if not isinstance(raw, bytes):
                raise NormalReturnReplayRejected(
                    label + " resolver value is not immutable bytes")
            self._cache[artifact_id] = raw
        return self._cache[artifact_id]


def _canonical_json_bytes(raw, label):
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
        if CI.canonical_bytes(document) != raw:
            raise NormalReturnReplayRejected(
                label + " is not canonical exact JSON")
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        if isinstance(exc, NormalReturnReplayRejected):
            raise
        raise NormalReturnReplayRejected(
            label + " is not canonical exact JSON") from exc
    return document


def _exact_spec(raw, label):
    document = _canonical_json_bytes(raw, label)
    try:
        db_schema.validate_spec_v3(document)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise NormalReturnReplayRejected(
            label + " is not exact spec@v3") from exc
    return document


def _proposal_reference(presentation_profile, spec_raw):
    typed_digest = _sha256(CI.canonical_bytes([
        "autotqft-solver-proposal-artifact@v1",
        presentation_profile,
        len(spec_raw),
        _sha256(spec_raw),
    ]))
    return CONTRACT.artifact_reference(
        "solver-proposal-sha256-" + typed_digest,
        presentation_profile,
        spec_raw)


def _origin_document(
        lane, route, source_mode, input_references, producer_reference,
        raw_origin_id, solver_index, proposal_reference):
    body = {
        "authority": ORIGIN_AUTHORITY,
        "lane": lane,
        "route": route,
        "source_mode": source_mode,
        "input_artifacts": _copy_exact(input_references),
        "producer_artifacts": [_copy_exact(producer_reference)],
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


def _validate_request_shape(request, route):
    body = request["body"]
    expected_equivalence = {
        FUSION_ATLAS_ROUTE: "fusion-equivalence@v1",
        BRAIDING_ENUMERATION_ROUTE: "joint-fr-equivalence@v1",
    }.get(route, "no-equivalence-claim@v1")
    common = (
        body["solver_route_profile"] == route and
        body["equivalence_profile"] == expected_equivalence)
    if not common:
        raise NormalReturnReplayRejected(
            "direct normal-return request changed its route or equivalence scope")
    inputs = body["input_artifacts"]
    if route == FUSION_ROUTE:
        valid = (
            body["query_kind"] == "find_one_presentation" and
            body["target_profile"] == "fusion-category-validity@v1" and
            body["presentation_profile"] == FUSION_PRESENTATION_PROFILE and
            len(inputs) == 1 and
            body["exact_coordinate_domain"] == inputs[0])
    elif route == FUSION_ATLAS_ROUTE:
        valid = (
            body["query_kind"] ==
                "enumerate_declared_finite_solution_domain" and
            body["target_profile"] == "fusion-category-validity@v1" and
            body["presentation_profile"] == FUSION_PRESENTATION_PROFILE and
            len(inputs) == 1 and
            body["exact_coordinate_domain"] == inputs[0])
    elif route in {BRAIDING_ROUTE, BRAIDING_ENUMERATION_ROUTE}:
        valid = (
            body["query_kind"] == (
                "enumerate_declared_finite_solution_domain"
                if route == BRAIDING_ENUMERATION_ROUTE else
                "complete_partial_presentation") and
            body["target_profile"] ==
                "braided-fusion-category-validity@v1" and
            body["presentation_profile"] == BRAIDED_PRESENTATION_PROFILE and
            len(inputs) == 2 and
            body["exact_coordinate_domain"] == inputs[0])
    else:
        valid = (
            body["query_kind"] == "complete_partial_presentation" and
            body["target_profile"] ==
                "braided-fusion-category-validity@v1" and
            body["presentation_profile"] == BRAIDED_PRESENTATION_PROFILE and
            len(inputs) == 2 and
            body["exact_coordinate_domain"] == inputs[0])
    if not valid:
        raise NormalReturnReplayRejected(
            "direct normal-return request shape is outside its producer route")


def _validate_scalar_output(output, mode, input_document, execution_outcome):
    required = {
        "schema", "authority", "mode", "execution_outcome", "detail",
        "raw_engine_candidates_seen", "complete_presentations",
        "scientific_verdict", "solution_family_exhaustion_authority",
        "empty_locus_authority", "exact_equivalence_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority",
    }
    if (
            not isinstance(output, dict) or set(output) != required or
            output.get("schema") != CATEGORY_OUTPUT_SCHEMA or
            output.get("authority") != CATEGORY_OUTPUT_AUTHORITY or
            output.get("mode") != mode or
            output.get("execution_outcome") not in {
                "COMPLETED", "UNSUPPORTED", "IMPLEMENTATION_FAILURE"} or
            output.get("execution_outcome") != execution_outcome or
            not isinstance(output.get("detail"), str) or
            not output["detail"] or
            isinstance(output.get("raw_engine_candidates_seen"), bool) or
            not isinstance(output.get("raw_engine_candidates_seen"), int) or
            output["raw_engine_candidates_seen"] < 0 or
            not isinstance(output.get("complete_presentations"), list) or
            output.get("scientific_verdict") != "NONE" or
            any(output[field] is not False for field in (
                "solution_family_exhaustion_authority",
                "empty_locus_authority", "exact_equivalence_authority",
                "category_identity_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise NormalReturnReplayRejected(
            "scalar producer normal-return contract changed")
    rows = output["complete_presentations"]
    if len(rows) != output["raw_engine_candidates_seen"]:
        raise NormalReturnReplayRejected(
            "legacy scalar output count differs from its returned rows")
    raw_origin_ids = []
    for row in rows:
        if (
                not isinstance(row, dict) or
                set(row) != {"origin_id", "spec"} or
                not isinstance(row["origin_id"], str) or
                not row["origin_id"]):
            raise NormalReturnReplayRejected(
                "scalar producer returned a malformed presentation row")
        try:
            db_schema.validate_spec_v3(row["spec"])
        except (TypeError, ValueError, jsonschema.ValidationError) as exc:
            raise NormalReturnReplayRejected(
                "scalar producer returned a non-spec@v3 presentation") from exc
        spec = row["spec"]
        if (
                spec["schema"] != "spec@v3" or
                spec["indexing"] != "scalar@v1" or
                spec["ring"] != input_document["ring"] or
                spec["cat"] != input_document["cat"] or
                spec["labels"] != input_document["labels"] or
                spec["unit"] != input_document["unit"] or
                spec["N"] != input_document["N"] or
                spec["unrecognised"] != [] or
                spec["multiplicity_free"] is not True):
            raise NormalReturnReplayRejected(
                "scalar producer return changed its exact N parent")
        if mode == "fusion":
            if spec["R"]:
                raise NormalReturnReplayRejected(
                    "scalar fusion return unexpectedly contains R coordinates")
        elif spec["F"] != input_document["F"]:
            raise NormalReturnReplayRejected(
                "scalar braiding return changed its exact F parent")
        raw_origin_ids.append(row["origin_id"])
    if len(raw_origin_ids) != len(set(raw_origin_ids)):
        raise NormalReturnReplayRejected(
            "scalar producer repeated one raw materialization origin")
    if execution_outcome != "COMPLETED" and rows:
        raise NormalReturnReplayRejected(
            "noncompleted scalar return contains positive materializations")
    return rows


def _a1_parameter_binding(parameter, parameter_reference,
                          ruleset, ruleset_reference):
    parameter_required = {
        "schema", "ruleset", "coordinates", "coordinate_semantics",
        "requested_output", "scientific_verdict",
        "family_exhaustion_authority", "category_identity_authority",
        "writer_authority",
    }
    ruleset_required = {
        "schema", "ruleset", "data_profile", "formula_contract",
        "scientific_verdict", "verifier_authority", "coverage_authority",
        "writer_authority",
    }
    coordinates = parameter.get("coordinates") if isinstance(parameter, dict) else None
    level = coordinates.get("level") if isinstance(coordinates, dict) else None
    if (
            not isinstance(parameter, dict) or
            set(parameter) != parameter_required or
            parameter.get("schema") !=
                "symmetry-constructor-parameter@v1-candidate" or
            parameter.get("ruleset") != ruleset_reference or
            not isinstance(coordinates, dict) or
            set(coordinates) != {"level"} or
            isinstance(level, bool) or not isinstance(level, int) or level <= 0 or
            parameter.get("coordinate_semantics") !=
                "a1-positive-integral-level" or
            parameter.get("requested_output") !=
                BRAIDED_PRESENTATION_PROFILE or
            parameter.get("scientific_verdict") != "NONE" or
            parameter.get("family_exhaustion_authority") is not False or
            parameter.get("category_identity_authority") is not False or
            parameter.get("writer_authority") is not False):
        raise NormalReturnReplayRejected(
            "A1 constructor parameter artifact changed")
    if (
            not isinstance(ruleset, dict) or
            set(ruleset) != ruleset_required or
            ruleset.get("schema") !=
                "symmetry-construction-ruleset@v1-candidate" or
            ruleset.get("ruleset") != A1.RULESET or
            ruleset.get("data_profile") != A1.DATA_PROFILE or
            ruleset.get("formula_contract") != A1.FORMULA_CONTRACT or
            ruleset.get("scientific_verdict") != "NONE" or
            ruleset.get("verifier_authority") is not False or
            ruleset.get("coverage_authority") is not False or
            ruleset.get("writer_authority") is not False):
        raise NormalReturnReplayRejected(
            "A1 construction ruleset artifact changed")
    if ruleset_reference["artifact_id"] != (
            "symmetry-ruleset-sha256-" +
            _sha256(CI.canonical_bytes(ruleset))):
        raise NormalReturnReplayRejected(
            "A1 ruleset identity is not the producer identity")
    if parameter_reference["artifact_id"] != (
            "symmetry-parameter-sha256-" +
            _sha256(CI.canonical_bytes(parameter))):
        raise NormalReturnReplayRejected(
            "A1 parameter identity is not the producer identity")
    return level


def _reconstruct_rows(
        rows, request, return_reference, lane, presentation_profile):
    references_by_key = {}
    bytes_by_key = {}
    origins_by_key = {}
    reconstructed = []
    origin_documents = {}
    for solver_index, row in enumerate(rows, 1):
        spec_raw = CI.canonical_bytes(row["spec"])
        key = (len(spec_raw), _sha256(spec_raw))
        prior = bytes_by_key.get(key)
        if prior is not None and prior != spec_raw:
            raise NormalReturnReplayRejected(
                "proposal digest collision has unequal exact bytes")
        bytes_by_key[key] = spec_raw
        proposal_reference = references_by_key.get(key)
        if proposal_reference is None:
            proposal_reference = _proposal_reference(
                presentation_profile, spec_raw)
            references_by_key[key] = proposal_reference
            origins_by_key[key] = []
        origin = _origin_document(
            lane,
            request["body"]["solver_route_profile"],
            request["body"]["source_mode"],
            request["body"]["input_artifacts"],
            return_reference,
            row["origin_id"],
            solver_index,
            proposal_reference)
        origin_raw = CI.canonical_bytes(origin)
        origin_reference = CONTRACT.artifact_reference(
            origin["origin_id"], ORIGIN_SCHEMA, origin_raw)
        if origin_reference["artifact_id"] in origin_documents:
            raise NormalReturnReplayRejected(
                "two returned rows minted one origin identity")
        origin_documents[origin_reference["artifact_id"]] = (
            origin_reference, origin_raw)
        origins_by_key[key].append(origin_reference["artifact_id"])
        reconstructed.append({
            "solver_index": solver_index,
            "raw_origin_id": row["origin_id"],
            "origin_artifact": origin_reference,
            "proposal_artifact": proposal_reference,
        })
    proposals = []
    for key, reference in references_by_key.items():
        proposals.append({
            "proposal_artifact": reference,
            "origin_ids": sorted(origins_by_key[key]),
            "coordinate_closure": "solver_asserted_complete_unverified",
            "verification_state": "NOT_YET_VERIFIED",
            "source_mode": request["body"]["source_mode"],
        })
    proposals.sort(key=lambda row: row["proposal_artifact"]["artifact_id"])
    return {
        "proposals": proposals,
        "proposal_bytes": {
            reference["artifact_id"]: (reference, bytes_by_key[key])
            for key, reference in references_by_key.items()
        },
        "origin_bytes": origin_documents,
        "reconstructed_presentations": reconstructed,
    }


def _compare_projection(bundle, invocation, reconstruction):
    expected_proposals = reconstruction["proposals"]
    if bundle["body"]["proposals"] != expected_proposals:
        raise NormalReturnReplayRejected(
            "v2 proposal projection differs from the exact producer return")
    expected_assignments = sorted(
        [
            {
                "origin_id": origin_id,
                "proposal_artifact": proposal["proposal_artifact"],
            }
            for proposal in expected_proposals
            for origin_id in proposal["origin_ids"]
        ],
        key=lambda row: (
            row["origin_id"], row["proposal_artifact"]["artifact_id"]))
    if invocation["observed_presentations"] != expected_assignments:
        raise NormalReturnReplayRejected(
            "v2 invocation origin assignment differs from the producer return")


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
        CONTRACT.validate_solver_request(request)
        BUNDLE_V2.validate_solver_proposal_bundle(bundle, request)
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
    _validate_request_shape(request, route)
    if (
            invocation["invocation_ordinal"] != 1 or
            invocation["boundary_outcome"] != BUNDLE_V2.NORMAL_RETURN):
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
    request_reference = CONTRACT.document_reference(request)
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


def _scalar_reconstruction(request, bundle, context, mode):
    accounting = bundle["body"]["proposal_accounting"]
    if accounting["raw_candidate_accounting"]["state"] != (
            BUNDLE_V2.RAW_NOT_EXPOSED):
        raise NormalReturnReplayRejected(
            "direct scalar return must not claim exposure of internal candidates")
    return_reference = context["return_reference"]
    return_raw = context["resolver"].get(
        return_reference, "scalar producer return artifact")
    if (
            return_reference["artifact_schema"] != CATEGORY_OUTPUT_SCHEMA or
            return_reference["media_type"] != "application/json" or
            return_reference["artifact_id"] !=
                "category-producer-output-sha256-" + _sha256(return_raw)):
        raise NormalReturnReplayRejected(
            "scalar return artifact is not the direct producer output identity")
    output = _canonical_json_bytes(return_raw, "scalar producer return artifact")
    coordinate_reference = request["body"]["exact_coordinate_domain"]
    coordinate_raw = context["resolver"].get(
        coordinate_reference, "scalar exact coordinate parent")
    input_document = _exact_spec(
        coordinate_raw, "scalar exact coordinate parent")
    if mode == "fusion" and (
            input_document["indexing"] != "scalar@v1" or
            input_document["F"] or input_document["R"]):
        raise NormalReturnReplayRejected(
            "direct scalar fusion replay requires an N-only parent")
    if mode == "braiding" and (
            input_document["indexing"] != "scalar@v1" or
            input_document["R"]):
        raise NormalReturnReplayRejected(
            "direct scalar braiding replay requires an N/F parent without R")
    rows = _validate_scalar_output(
        output, mode, input_document, bundle["body"]["execution_outcome"])
    reconstruction = _reconstruct_rows(
        rows, request, return_reference, "category_coordinates",
        request["body"]["presentation_profile"])
    if context["route"] == BRAIDING_ENUMERATION_ROUTE:
        route_replay = {
            "kind": "DIRECT_SCALAR_BRAIDING_ENUMERATION_NORMAL_RETURN",
            "producer_mode": "braiding",
            "declared_family_quantifier": (
                "complete_return_batch_for_declared_finite_r_domain_"
                "pending_independent_c8"),
            "legacy_output_count_interpretation": (
                "normal_return_complete_presentation_rows_only_no_raw_cas_claim"),
            "raw_cas_candidates_exposed": False,
            "coverage_replayed": False,
            "c8_set_claim_authority": False,
        }
    else:
        route_replay = {
        "kind": (
            "DIRECT_SCALAR_FUSION_NORMAL_RETURN"
            if mode == "fusion" else
            "DIRECT_SCALAR_BRAIDING_NORMAL_RETURN"),
        "producer_mode": mode,
        "legacy_output_count_interpretation": (
            "normal_return_complete_presentation_rows_only_no_raw_cas_claim"),
        "raw_cas_candidates_exposed": False,
        }
    return reconstruction, route_replay


def _atlas_reconstruction(request, bundle, context):
    accounting = bundle["body"]["proposal_accounting"]
    raw_accounting = accounting["raw_candidate_accounting"]
    certificate_rows = bundle["body"]["certificate_candidates"]
    return_reference = context["return_reference"]
    return_raw = context["resolver"].get(
        return_reference, "full-atlas producer return artifact")
    if (
            return_reference["artifact_schema"] !=
                CATEGORY_ATLAS_OUTPUT_SCHEMA or
            return_reference["media_type"] != "application/json" or
            return_reference["artifact_id"] !=
                "category-atlas-producer-output-sha256-" +
                _sha256(return_raw)):
        raise NormalReturnReplayRejected(
            "full-atlas return artifact is not its direct producer identity")
    if (
            raw_accounting["state"] !=
                BUNDLE_V2.RAW_DISPOSITION_MANIFEST_BOUND or
            raw_accounting["disposition_manifest"] != return_reference or
            raw_accounting["manifest_validation_authority"] is not False):
        raise NormalReturnReplayRejected(
            "full-atlas raw accounting does not bind the complete producer return")
    output = _canonical_json_bytes(
        return_raw, "full-atlas producer return artifact")
    coordinate_reference = request["body"]["exact_coordinate_domain"]
    coordinate_raw = context["resolver"].get(
        coordinate_reference, "full-atlas exact coordinate parent")
    input_document = _exact_spec(
        coordinate_raw, "full-atlas exact coordinate parent")
    if (
            input_document["indexing"] != "scalar@v1" or
            input_document["F"] or input_document["R"]):
        raise NormalReturnReplayRejected(
            "full-atlas replay requires an exact N-only parent")
    required = {
        "schema", "authority", "mode", "execution_outcome", "detail",
        "raw_engine_candidates_seen", "complete_presentations",
        "coverage_candidate_payload", "scientific_verdict",
        "solution_family_exhaustion_authority", "empty_locus_authority",
        "exact_equivalence_authority", "category_identity_authority",
        "admission_authority", "writer_authority", "product_authority",
    }
    if (
            set(output) != required or
            output.get("schema") != CATEGORY_ATLAS_OUTPUT_SCHEMA or
            output.get("authority") != CATEGORY_ATLAS_OUTPUT_AUTHORITY or
            output.get("mode") != "fusion_atlas" or
            output.get("execution_outcome") != "COMPLETED" or
            bundle["body"]["execution_outcome"] != "COMPLETED" or
            not isinstance(output.get("detail"), str) or not output["detail"] or
            isinstance(output.get("raw_engine_candidates_seen"), bool) or
            not isinstance(output.get("raw_engine_candidates_seen"), int) or
            output["raw_engine_candidates_seen"] < 0 or
            not isinstance(output.get("complete_presentations"), list) or
            output.get("scientific_verdict") != "NONE" or
            any(output[field] is not False for field in (
                "solution_family_exhaustion_authority",
                "empty_locus_authority", "exact_equivalence_authority",
                "category_identity_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise NormalReturnReplayRejected(
            "full-atlas producer normal-return contract changed")
    rows = output["complete_presentations"]
    if len(rows) != output["raw_engine_candidates_seen"]:
        raise NormalReturnReplayRejected(
            "full-atlas returned-row accounting changed")
    raw_origins = []
    for row in rows:
        if (
                not isinstance(row, dict) or
                set(row) != {"origin_id", "spec"} or
                not isinstance(row["origin_id"], str) or
                not row["origin_id"]):
            raise NormalReturnReplayRejected(
                "full-atlas returned a malformed presentation row")
        spec_raw = CI.canonical_bytes(row["spec"])
        spec = _exact_spec(spec_raw, "full-atlas returned presentation")
        if (
                spec["indexing"] != "scalar@v1" or
                spec["ring"] != input_document["ring"] or
                spec["cat"] != input_document["cat"] or
                spec["labels"] != input_document["labels"] or
                spec["unit"] != input_document["unit"] or
                spec["N"] != input_document["N"] or spec["R"] or
                spec["unrecognised"] != [] or
                spec["multiplicity_free"] is not True):
            raise NormalReturnReplayRejected(
                "full-atlas proposal changed its exact N parent")
        raw_origins.append(row["origin_id"])
    if len(raw_origins) != len(set(raw_origins)):
        raise NormalReturnReplayRejected(
            "full-atlas producer repeated a materialization origin")
    reconstruction = _reconstruct_rows(
        rows, request, return_reference, "category_coordinates",
        FUSION_PRESENTATION_PROFILE)

    proposal_references_in_solver_order = [
        row["proposal_artifact"]
        for row in reconstruction["reconstructed_presentations"]]
    if proposal_references_in_solver_order:
        if len(certificate_rows) != 1:
            raise NormalReturnReplayRejected(
                "nonempty full-atlas return lacks one coverage candidate")
        certificate_reference = certificate_rows[0]["artifact"]
        certificate_raw = context["resolver"].get(
            certificate_reference, "full-atlas coverage candidate")
        try:
            certificate = (
                F_COVERAGE.loads_exact_scalar_fusion_coverage_candidate(
                    certificate_raw))
        except (KeyError, TypeError, ValueError) as exc:
            raise NormalReturnReplayRejected(
                "full-atlas coverage candidate failed exact validation") from exc
        expected_witness_rows = certificate["body"]["witness_artifacts"]
        witness_bytes = {}
        for row in expected_witness_rows:
            witness_bytes[row["logical_name"]] = context["resolver"].get(
                row["artifact"], "full-atlas witness " + row["logical_name"])
        try:
            expected_certificate = (
                F_COVERAGE.build_scalar_fusion_coverage_candidate(
                    request, proposal_references_in_solver_order,
                    output["coverage_candidate_payload"], witness_bytes))
        except (KeyError, TypeError, ValueError) as exc:
            raise NormalReturnReplayRejected(
                "full-atlas candidate cannot be reconstructed from returned "
                "bytes") from exc
        if expected_certificate != certificate:
            raise NormalReturnReplayRejected(
                "full-atlas candidate differs from its return/witnesses")
    else:
        if certificate_rows:
            raise NormalReturnReplayRejected(
                "empty full-atlas return acquired a positive-family candidate")
        certificate_reference = None
        # An empty positive family still has exact elimination witnesses.  It
        # is not yet an empty-locus verdict, but dropping these bytes would
        # make the producer's normal return irreplayable and could conceal a
        # later mismatch in the dedicated empty-domain proof.
        expected_witness_rows = []
        try:
            manifest_rows = F_COVERAGE._witness_reference_rows(
                output["coverage_candidate_payload"])
        except (KeyError, TypeError, ValueError) as exc:
            raise NormalReturnReplayRejected(
                "empty full-atlas return has an invalid witness manifest") \
                from exc
        for logical_name, witness_kind, digest in sorted(manifest_rows):
            artifact_id = F_COVERAGE._witness_artifact_id(
                logical_name, digest)
            witness_raw = context["resolver"].get_by_content_address(
                artifact_id, "empty full-atlas witness " + logical_name)
            reference = CONTRACT.artifact_reference(
                artifact_id, "exact-polynomial-witness@v1", witness_raw)
            if reference["sha256"] != digest:
                raise NormalReturnReplayRejected(
                    "empty full-atlas witness differs from its manifest")
            _canonical_json_bytes(
                witness_raw, "empty full-atlas witness " + logical_name)
            expected_witness_rows.append({
                "logical_name": logical_name,
                "witness_kind": witness_kind,
                "artifact": reference,
            })
    route_replay = {
        "kind": "DIRECT_SCALAR_FUSION_ATLAS_NORMAL_RETURN",
        "producer_mode": "fusion_atlas",
        "coverage_candidate_artifact": (
            None if certificate_reference is None else
            _copy_exact(certificate_reference)),
        "witness_artifacts": _copy_exact(expected_witness_rows),
        "all_materialized_presentations_and_witnesses_reopened": True,
        "coverage_candidate_validated_structurally": True,
        "coverage_replayed": False,
        "c8_set_claim_authority": False,
    }
    return reconstruction, route_replay


def _a1_reconstruction(request, bundle, context):
    if bundle["body"]["execution_outcome"] != "COMPLETED":
        raise NormalReturnReplayRejected(
            "A1 constructor normal return must be completed")
    accounting = bundle["body"]["proposal_accounting"]
    raw_accounting = accounting["raw_candidate_accounting"]
    if raw_accounting["state"] != (
            BUNDLE_V2.RAW_NOT_APPLICABLE_CONSTRUCTOR):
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
    parameter = _canonical_json_bytes(
        parameter_raw, "A1 constructor parameter")
    ruleset = _canonical_json_bytes(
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
    primary = _canonical_json_bytes(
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
    reconstruction = _reconstruct_rows(
        rows, request, return_reference, "symmetry_coordinates",
        BRAIDED_PRESENTATION_PROFILE)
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
        "authority": AUTHORITY,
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
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "receipt_id": _receipt_id(body),
        "body": body,
    }
    validate_normal_return_replay_receipt(receipt, request, bundle)
    return receipt


def validate_normal_return_replay_receipt(receipt, request, bundle):
    """Validate the immutable receipt and its exact request/bundle binding."""
    try:
        CONTRACT.validate_solver_request(request)
        BUNDLE_V2.validate_solver_proposal_bundle(bundle, request)
        CI.canonical_bytes(receipt)
        _schema_validator().validate(receipt)
    except (TypeError, ValueError, KeyError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise NormalReturnReplayRejected(
            "normal-return replay receipt structural contract failed") from exc
    if receipt["receipt_id"] != _receipt_id(receipt["body"]):
        raise NormalReturnReplayRejected(
            "normal-return replay receipt identity is stale")
    body = receipt["body"]
    if (
            body["request_reference"] != CONTRACT.document_reference(request) or
            body["proposal_bundle_reference"] != _bundle_reference(bundle)):
        raise NormalReturnReplayRejected(
            "normal-return replay receipt changed its request or bundle")
    invocations = bundle["body"]["proposal_accounting"]["invocations"]
    if len(invocations) != 1:
        raise NormalReturnReplayUnsupported(
            "receipt validation does not flatten multi-invocation execution")
    invocation = invocations[0]
    if (
            body["invocation_id"] != invocation["invocation_id"] or
            body["invocation_ordinal"] != invocation["invocation_ordinal"] or
            body["solver_route_profile"] !=
                request["body"]["solver_route_profile"] or
            body["input_artifacts"] != invocation["input_artifacts"] or
            len(invocation["return_batch_artifacts"]) != 1 or
            body["return_batch_artifact"] !=
                invocation["return_batch_artifacts"][0]):
        raise NormalReturnReplayRejected(
            "normal-return replay receipt changed its invocation")
    reconstructed = body["reconstructed_presentations"]
    if [row["solver_index"] for row in reconstructed] != list(
            range(1, len(reconstructed) + 1)):
        raise NormalReturnReplayRejected(
            "reconstructed return rows are not in exact solver order")
    proposal_ids = [
        reference["artifact_id"] for reference in body["proposal_artifacts"]]
    if (
            body["proposal_artifacts"] != sorted(
                body["proposal_artifacts"],
                key=lambda reference: reference["artifact_id"]) or
            len(proposal_ids) != len(set(proposal_ids))):
        raise NormalReturnReplayRejected(
            "receipt proposal references are not a canonical distinct list")
    origin_ids = [
        row["origin_artifact"]["artifact_id"] for row in reconstructed]
    if len(origin_ids) != len(set(origin_ids)):
        raise NormalReturnReplayRejected(
            "receipt repeats one reconstructed origin")
    proposal_references = {
        reference["artifact_id"]: reference
        for reference in body["proposal_artifacts"]}
    if any(
            row["proposal_artifact"]["artifact_id"] not in
                proposal_references or
            row["proposal_artifact"] != proposal_references[
                row["proposal_artifact"]["artifact_id"]]
            for row in reconstructed):
        raise NormalReturnReplayRejected(
            "reconstructed origin points outside the receipt proposals")
    bundle_proposal_artifacts = [
        row["proposal_artifact"] for row in bundle["body"]["proposals"]]
    if body["proposal_artifacts"] != bundle_proposal_artifacts:
        raise NormalReturnReplayRejected(
            "receipt proposal references differ from the exact v2 bundle")
    receipt_assignments = sorted(
        [{
            "origin_id": row["origin_artifact"]["artifact_id"],
            "proposal_artifact": row["proposal_artifact"],
        } for row in reconstructed],
        key=lambda row: (
            row["origin_id"], row["proposal_artifact"]["artifact_id"]))
    if receipt_assignments != invocation["observed_presentations"]:
        raise NormalReturnReplayRejected(
            "receipt origin assignment differs from the exact invocation")
    lane = (
        "symmetry_coordinates"
        if body["solver_route_profile"] == A1_ROUTE else
        "category_coordinates")
    for row in reconstructed:
        expected_origin = _origin_document(
            lane, body["solver_route_profile"],
            request["body"]["source_mode"], body["input_artifacts"],
            body["return_batch_artifact"], row["raw_origin_id"],
            row["solver_index"], row["proposal_artifact"])
        expected_origin_raw = CI.canonical_bytes(expected_origin)
        expected_origin_reference = CONTRACT.artifact_reference(
            expected_origin["origin_id"], ORIGIN_SCHEMA,
            expected_origin_raw)
        if row["origin_artifact"] != expected_origin_reference:
            raise NormalReturnReplayRejected(
                "receipt origin reference is not its exact reconstructed origin")
    observed = body["authenticated_normal_return_presentation_count"]
    distinct = body["distinct_proposal_count"]
    if (
            observed != len(reconstructed) or
            distinct != len(proposal_ids) or
            body["byte_duplicate_materialization_count"] !=
                observed - distinct or
            observed < distinct):
        raise NormalReturnReplayRejected(
            "receipt normal-return accounting is inconsistent")
    route_kind = body["route_replay"]["kind"]
    expected_kind = {
        FUSION_ROUTE: "DIRECT_SCALAR_FUSION_NORMAL_RETURN",
        FUSION_ATLAS_ROUTE: "DIRECT_SCALAR_FUSION_ATLAS_NORMAL_RETURN",
        BRAIDING_ROUTE: "DIRECT_SCALAR_BRAIDING_NORMAL_RETURN",
        BRAIDING_ENUMERATION_ROUTE:
            "DIRECT_SCALAR_BRAIDING_ENUMERATION_NORMAL_RETURN",
        A1_ROUTE: "A1_SINGLE_PARAMETERIZED_CONSTRUCTOR_NORMAL_RETURN",
    }.get(body["solver_route_profile"])
    if route_kind != expected_kind:
        raise NormalReturnReplayRejected(
            "receipt route replay differs from the exact solver route")
    if body["solver_route_profile"] == A1_ROUTE:
        route_replay = body["route_replay"]
        if (
                route_replay["constructor_parameter_artifact"] !=
                    request["body"]["input_artifacts"][0] or
                route_replay["construction_ruleset_artifact"] !=
                    request["body"]["input_artifacts"][1] or
                len(reconstructed) != 1 or
                reconstructed[0]["raw_origin_id"] !=
                    "a1-wzw-q6j-fr/level-%04d" % route_replay["level"]):
            raise NormalReturnReplayRejected(
                "A1 receipt changed its one-parameter return binding")
    if body["solver_route_profile"] == FUSION_ATLAS_ROUTE:
        route_replay = body["route_replay"]
        certificates = bundle["body"]["certificate_candidates"]
        candidate = route_replay["coverage_candidate_artifact"]
        if (
                route_replay["producer_mode"] != "fusion_atlas" or
                route_replay[
                    "all_materialized_presentations_and_witnesses_reopened"]
                    is not True or
                route_replay["coverage_candidate_validated_structurally"]
                    is not True or
                route_replay["coverage_replayed"] is not False or
                route_replay["c8_set_claim_authority"] is not False or
                ((candidate is None) != (len(reconstructed) == 0)) or
                (candidate is not None and (
                    certificates != [{
                        "certificate_kind": "solution_family_coverage",
                        "artifact": candidate,
                        "scientific_authority": False,
                    }]))):
            raise NormalReturnReplayRejected(
                "full-atlas receipt changed its retained evidence boundary")
    return receipt


def replay_normal_return(request, bundle, artifact_resolver):
    """Replay one supported direct producer normal-return boundary exactly."""
    context = _common_context(request, bundle, artifact_resolver)
    route = context["route"]
    if route == FUSION_ROUTE:
        reconstruction, route_replay = _scalar_reconstruction(
            request, bundle, context, "fusion")
    elif route == FUSION_ATLAS_ROUTE:
        reconstruction, route_replay = _atlas_reconstruction(
            request, bundle, context)
        extra = []
        candidate = route_replay["coverage_candidate_artifact"]
        if candidate is not None:
            extra.append(candidate)
        extra.extend(
            row["artifact"] for row in route_replay["witness_artifacts"])
        reconstruction["route_replay_artifacts"] = tuple(extra)
    elif route in {BRAIDING_ROUTE, BRAIDING_ENUMERATION_ROUTE}:
        reconstruction, route_replay = _scalar_reconstruction(
            request, bundle, context, "braiding")
    elif route == A1_ROUTE:
        reconstruction, route_replay = _a1_reconstruction(
            request, bundle, context)
    else:  # Defensive: _common_context rejects every other route.
        raise NormalReturnReplayUnsupported(
            "solver route has no producer-specific replay")
    _compare_projection(bundle, context["invocation"], reconstruction)
    _reject_role_collisions(
        context["request_reference"], context["bundle_reference"],
        context["invocation"], reconstruction)
    _reopen_projection(reconstruction, context["resolver"])
    return _build_receipt(
        request, bundle, context, reconstruction, route_replay)
