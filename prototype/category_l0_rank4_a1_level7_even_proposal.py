"""Source-blind A1 level-7 even-subcategory proposal for ``R4_005``.

The released category-coordinate rank-four cohort and the source-blind A1
constructor are joined only by exact based-ring structure.  The generic full
fusion-subcategory proposer exhausts the parent subrings and both exact
isomorphism implementations; this adapter then places the unique transported
``N/F/R`` presentation on the common solver-proposal boundary.

No external database or prior product row participates.  Construction and
transport remain untrusted proposal work until the ordinary exact closed-
object verifier separately proves the returned presentation.
"""

from __future__ import annotations

import jsonschema

import canonical_identity as CI
import causal_discovery_bounded_multi_n_runner_core as COHORT
import scalar_fusion_subcategory_proposal as SUBCATEGORY
import solver_verifier_contract as CONTRACT
from autotqft.verification import closed_object as OBJECT
import solver_verifier_proposal_adapters as PROPOSAL
import symmetry_a1_s1 as A1

RANK4 = COHORT.BoundedCohortRunner(4)


LEVEL = 7
RING_ID = "R4_005"
COHORT_ORDINAL = 5
ROUTE = "scalar-full-fusion-subcategory-transport@v1"
EXPECTED_SOURCE_TO_TARGET = [
    {"source_label": "0", "target_label": "1"},
    {"source_label": "2", "target_label": "4"},
    {"source_label": "4", "target_label": "3"},
    {"source_label": "6", "target_label": "2"},
]


class Rank4A1Level7EvenProposalRejected(ValueError):
    """The frozen R4 target, A1 parent, route, or exact proposal changed."""


class Rank4A1Level7EvenProposalUnavailable(RuntimeError):
    """The configured exact A1 materializer or verifier is unavailable."""


def _reject(message):
    raise Rank4A1Level7EvenProposalRejected(message)


def _batch_reference_map(batch, label):
    request = batch.request
    bundle = batch.bundle
    request_raw = CI.canonical_bytes(request)
    bundle_raw = CI.canonical_bytes(bundle)
    references = {
        CONTRACT.document_reference(request)["artifact_id"]:
            CONTRACT.document_reference(request),
        bundle["bundle_id"]: CONTRACT.artifact_reference(
            bundle["bundle_id"], CONTRACT.BUNDLE_SCHEMA, bundle_raw),
    }

    def add(reference):
        prior = references.get(reference["artifact_id"])
        if prior is not None and prior != reference:
            _reject(label + " closure repeats an unequal artifact reference")
        references[reference["artifact_id"]] = reference

    for row in bundle["body"]["proposals"]:
        add(row["proposal_artifact"])
        for origin_id in row["origin_ids"]:
            raw = batch.artifact_bytes(origin_id)
            add(CONTRACT.artifact_reference(
                origin_id, PROPOSAL.ORIGIN_SCHEMA, raw))
            try:
                origin = CI.loads_exact_json(raw.decode("utf-8"))
            except (UnicodeDecodeError, TypeError, ValueError) as exc:
                raise Rank4A1Level7EvenProposalRejected(
                    label + " origin is not exact JSON") from exc
            for reference in (
                    origin["body"]["input_artifacts"] +
                    origin["body"]["producer_artifacts"]):
                add(reference)
    if set(references) != set(batch.artifact_ids):
        _reject(label + " proposal closure is incomplete")
    for artifact_id, reference in references.items():
        raw = batch.artifact_bytes(artifact_id)
        try:
            PROPOSAL._artifact_bytes_match(
                reference, raw, label + " proposal closure")
        except (TypeError, ValueError, KeyError) as exc:
            raise Rank4A1Level7EvenProposalRejected(
                label + " proposal closure bytes differ") from exc
    return references


def _parent_batch_from_primary(primary, primary_raw, *, source_mode):
    """Rebuild the pure proposal envelope around retained A1 output bytes."""
    try:
        A1.validate_primary_output(primary, expected_level=LEVEL)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise Rank4A1Level7EvenProposalRejected(
            "retained A1 level-7 primary output is invalid") from exc
    if CI.canonical_bytes(primary) != primary_raw:
        _reject("retained A1 level-7 primary bytes are not canonical")
    (
        _parameter, parameter_raw, parameter_reference,
        _ruleset, ruleset_raw, ruleset_reference,
    ) = PROPOSAL._symmetry_parameter_documents(LEVEL)
    request = CONTRACT.build_solver_request(
        query_kind="complete_partial_presentation",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile=PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[parameter_reference, ruleset_reference],
        exact_coordinate_domain=parameter_reference,
        solver_route_profile="a1-wzw-q6j-fr-constructor@v1",
        equivalence_profile="no-equivalence-claim@v1",
        source_mode=source_mode)
    primary_reference = CONTRACT.artifact_reference(
        "a1-primary-output-sha256-" + PROPOSAL._sha256(primary_raw),
        A1.PRIMARY_SCHEMA, primary_raw)
    return PROPOSAL._resolved_batch(
        request,
        [{
            "origin_id": "a1-wzw-q6j-fr/level-%04d" % LEVEL,
            "spec": primary["spec"],
        }],
        "COMPLETED", 1,
        "the A1 formula constructor materialized one complete unverified "
        "N/F/R presentation",
        lane="symmetry_coordinates",
        route="a1-wzw-q6j-fr-constructor@v1",
        source_mode=source_mode,
        presentation_profile=PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[parameter_reference, ruleset_reference],
        retained_input_bytes=[
            (parameter_reference, parameter_raw),
            (ruleset_reference, ruleset_raw),
        ],
        producer_artifacts=[primary_reference],
        retained_producer_bytes=[(primary_reference, primary_raw)])


def _target():
    try:
        cohort = RANK4.load_cohort()
    except (TypeError, ValueError, RuntimeError) as exc:
        raise Rank4A1Level7EvenProposalRejected(
            "released rank-four cohort did not replay") from exc
    matches = [
        row for row in cohort["rings"]
        if row["cohort_ordinal"] == COHORT_ORDINAL]
    if (
            len(matches) != 1 or
            matches[0]["ring_id"] != RING_ID or
            cohort["ring_count"] != 10):
        _reject("released rank-four R4_005 target changed")
    row = matches[0]
    raw = CI.canonical_bytes(row["input_spec"])
    try:
        PROPOSAL._artifact_bytes_match(
            row["input_reference"], raw, "R4_005 N-only target")
    except (TypeError, ValueError, KeyError) as exc:
        raise Rank4A1Level7EvenProposalRejected(
            "R4_005 target bytes differ from their frozen reference") from exc
    return cohort, row, raw


def _check_exact_route(output):
    try:
        proposals = output["proposals"]
    except (TypeError, KeyError) as exc:
        raise Rank4A1Level7EvenProposalRejected(
            "R4_005 subcategory output is malformed") from exc
    if (
            output["target_rank"] != 4 or
            output["rank_matched_subring_count"] != 1 or
            output["accounting"]["raw_embedding_count"] != 1 or
            output["accounting"]["complete_presentations_materialized"] != 1 or
            len(proposals) != 1 or
            proposals[0]["source_subset"] != ["0", "2", "4", "6"] or
            proposals[0]["source_to_target"] != EXPECTED_SOURCE_TO_TARGET or
            proposals[0]["coordinate_counts"] != {
                "N": 30, "F": 335, "R": 23} or
            proposals[0]["spec"]["ring"] != RING_ID or
            proposals[0]["spec"]["labels"] != ["1", "2", "3", "4"] or
            proposals[0]["spec"]["unit"] != "1" or
            output["scientific_verdict"] != "NONE" or
            any(output["authorities"].values())):
        _reject("A1 level-7 even-subcategory to R4_005 route changed")
    return proposals[0]


def _assemble(parent_batch, cohort, target_row, target_raw, *, source_mode):
    """Join one validated parent proposal to the frozen R4 target."""
    parent_rows = parent_batch.bundle["body"]["proposals"]
    if len(parent_rows) != 1:
        _reject("A1 level-7 parent did not return exactly one presentation")
    parent_reference = parent_rows[0]["proposal_artifact"]
    parent_reference, parent_raw = parent_batch.proposal(
        parent_reference["artifact_id"])
    try:
        parent = CI.loads_exact_json(parent_raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise Rank4A1Level7EvenProposalRejected(
            "A1 level-7 parent presentation is not exact JSON") from exc
    if (
            parent["ring"] != "A1-level-7-fusion-ring" or
            parent["labels"] != [str(index) for index in range(8)] or
            parent["unit"] != "0"):
        _reject("A1 level-7 parent presentation changed")

    target = target_row["input_spec"]
    try:
        output = SUBCATEGORY.enumerate_proposals(parent, target)
        SUBCATEGORY.validate_output(output, parent, target)
    except SUBCATEGORY.ScalarFusionSubcategoryProposalRejected as exc:
        raise Rank4A1Level7EvenProposalRejected(
            "R4_005 full-subcategory proposal derivation failed") from exc
    proposal_row = _check_exact_route(output)
    output_raw = CI.canonical_bytes(output)
    output_reference = CONTRACT.artifact_reference(
        "scalar-full-subcategory-output-sha256-" +
        PROPOSAL._sha256(output_raw),
        SUBCATEGORY.SCHEMA, output_raw)

    target_reference = target_row["input_reference"]
    input_references = [target_reference, parent_reference]
    request = CONTRACT.build_solver_request(
        query_kind="complete_partial_presentation",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile=PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=input_references,
        exact_coordinate_domain=target_reference,
        solver_route_profile=ROUTE,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode=source_mode)

    parent_references = _batch_reference_map(parent_batch, "A1 parent")
    parent_producers = [
        reference for artifact_id, reference in parent_references.items()
        if artifact_id != parent_reference["artifact_id"]]
    parent_producer_bytes = [
        (reference, parent_batch.artifact_bytes(reference["artifact_id"]))
        for reference in parent_producers]
    result_batch = PROPOSAL._resolved_batch(
        request,
        [{
            "origin_id": proposal_row["origin_id"],
            "spec": proposal_row["spec"],
        }],
        "COMPLETED", 1,
        "the unique exact A1 level-7 even full subcategory materialized one "
        "complete unverified R4_005 N/F/R presentation",
        lane="symmetry_coordinates",
        route=ROUTE,
        source_mode=source_mode,
        presentation_profile=PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=input_references,
        retained_input_bytes=[
            (target_reference, target_raw),
            (parent_reference, parent_raw),
        ],
        producer_artifacts=[output_reference, *parent_producers],
        retained_producer_bytes=[
            (output_reference, output_raw), *parent_producer_bytes],
    )
    return {
        "rank4_manifest_id": cohort["rank4_manifest_id"],
        "parent_batch": parent_batch,
        "subcategory_output": output,
        "proposal_batch": result_batch,
    }


def propose(
        *, environment=None, source_mode="source_blind_discovery"):
    """Return one losslessly accounted unverified R4_005 N/F/R proposal."""
    try:
        parent_batch = PROPOSAL.propose_a1_symmetry_category(
            LEVEL, environment=environment, source_mode=source_mode)
    except PROPOSAL.ProposalAdapterUnavailable as exc:
        raise Rank4A1Level7EvenProposalUnavailable(str(exc)) from exc
    except (TypeError, ValueError, RuntimeError, jsonschema.ValidationError) as exc:
        raise Rank4A1Level7EvenProposalRejected(
            "A1 level-7 parent proposal did not materialize") from exc
    cohort, target_row, target_raw = _target()
    return _assemble(
        parent_batch, cohort, target_row, target_raw,
        source_mode=source_mode)


def proposal_artifact_state(result):
    """Return the exact public reference/byte closure of one route result."""
    if not isinstance(result, dict) or set(result) != {
            "rank4_manifest_id", "parent_batch", "subcategory_output",
            "proposal_batch"}:
        _reject("R4_005 proposal result has the wrong process-local shape")
    batch = result["proposal_batch"]
    if not isinstance(batch, PROPOSAL.ResolvedProposalBatch):
        _reject("R4_005 proposal batch is not process-local and resolved")
    references = _batch_reference_map(batch, "R4_005 route")
    return (
        tuple(references[artifact_id] for artifact_id in sorted(references)),
        {artifact_id: batch.artifact_bytes(artifact_id)
         for artifact_id in sorted(references)},
    )


def replay_artifact_closure(references, artifact_bytes):
    """Rebuild this route from retained bytes without invoking Julia."""
    if (
            not isinstance(references, (list, tuple)) or not references or
            not isinstance(artifact_bytes, dict)):
        _reject("R4_005 retained proposal closure has the wrong shape")
    supplied = {}
    for reference in references:
        try:
            artifact_id = reference["artifact_id"]
            if artifact_id in supplied:
                _reject("R4_005 retained proposal references repeat an id")
            raw = artifact_bytes[artifact_id]
            PROPOSAL._artifact_bytes_match(
                reference, raw, "R4_005 retained proposal artifact")
        except (KeyError, TypeError, ValueError) as exc:
            if isinstance(exc, Rank4A1Level7EvenProposalRejected):
                raise
            raise Rank4A1Level7EvenProposalRejected(
                "R4_005 retained proposal artifact is invalid") from exc
        supplied[artifact_id] = reference
    if set(supplied) != set(artifact_bytes):
        _reject("R4_005 retained proposal references and bytes differ")

    outer_requests = []
    primary_rows = []
    for reference in supplied.values():
        raw = artifact_bytes[reference["artifact_id"]]
        if reference["artifact_schema"] == CONTRACT.REQUEST_SCHEMA:
            try:
                request = CONTRACT.loads_exact_document(raw)
            except (TypeError, ValueError) as exc:
                raise Rank4A1Level7EvenProposalRejected(
                    "R4_005 retained solver request is invalid") from exc
            if request["body"]["solver_route_profile"] == ROUTE:
                outer_requests.append(request)
        if reference["artifact_schema"] == A1.PRIMARY_SCHEMA:
            primary_rows.append(raw)
    if len(outer_requests) != 1 or len(primary_rows) != 1:
        _reject("R4_005 retained proposal closure changed its route roots")
    outer_request = outer_requests[0]
    source_mode = outer_request["body"]["source_mode"]
    if source_mode != "source_blind_discovery":
        _reject("R4_005 durable route is not source-blind")
    primary_raw = primary_rows[0]
    try:
        primary = CI.loads_exact_json(primary_raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise Rank4A1Level7EvenProposalRejected(
            "retained A1 level-7 primary is not exact JSON") from exc
    parent_batch = _parent_batch_from_primary(
        primary, primary_raw, source_mode=source_mode)
    cohort, target_row, target_raw = _target()
    rebuilt = _assemble(
        parent_batch, cohort, target_row, target_raw,
        source_mode=source_mode)
    expected_references, expected_bytes = proposal_artifact_state(rebuilt)
    expected = {
        reference["artifact_id"]: reference
        for reference in expected_references}
    if expected != supplied or expected_bytes != artifact_bytes:
        _reject("R4_005 retained proposal closure differs on exact replay")
    return rebuilt


def verify_one(result, *, environment=None):
    """Run the ordinary exact closed-object verifier on the sole proposal."""
    if not isinstance(result, dict) or set(result) != {
            "rank4_manifest_id", "parent_batch", "subcategory_output",
            "proposal_batch"}:
        _reject("R4_005 proposal result has the wrong process-local shape")
    batch = result["proposal_batch"]
    if not isinstance(batch, PROPOSAL.ResolvedProposalBatch):
        _reject("R4_005 proposal batch is not process-local and resolved")
    request = batch.request
    CONTRACT.validate_solver_proposal_bundle(batch.bundle, request)
    if (
            request["body"]["solver_route_profile"] != ROUTE or
            request["body"]["target_profile"] !=
                "braided-fusion-category-validity@v1" or
            request["body"]["presentation_profile"] !=
                PROPOSAL.BRAIDED_PRESENTATION_PROFILE or
            len(batch.proposal_ids) != 1):
        _reject("R4_005 proposal verifier dispatch changed")
    reference, raw = batch.proposal(batch.proposal_ids[0])
    try:
        return OBJECT.execute_closed_presentation(
            reference, raw, "braided_fusion_category",
            environment=environment)
    except OBJECT.ClosedObjectUnavailable as exc:
        raise Rank4A1Level7EvenProposalUnavailable(str(exc)) from exc
    except (TypeError, ValueError, RuntimeError) as exc:
        raise Rank4A1Level7EvenProposalRejected(
            "ordinary R4_005 exact verifier rejected the execution contract") \
            from exc
