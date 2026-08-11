"""Real scalar/A1 exact-presentation intersection with no release authority.

This focused fixture runs both genuine proposal routes over A1 level one.  It
retains each complete normal-return batch before selecting the unique proposal
whose exact bytes agree with the independently constructed A1 presentation.
It then verifies only those selected presentations and transports their real
receipts through CR-1.  Nothing here establishes category identity,
equivalence, release qualification, admission, or database-writer authority.
"""

import hashlib
import os

import canonical_identity as CI
import discovery_campaign as CAMPAIGN
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_cr1_runtime_adapter as CR1_RUNTIME
import solver_verifier_cr1_successor_adapter as SUCCESSOR
import solver_verifier_proposal_adapters as PROPOSAL


SOURCE_MODE = "source_blind_discovery"
A1_LEVEL = 1
A1_NF_BYTE_COUNT = 298
A1_NF_SHA256 = (
    "95e9feea5897bfad5b4b2747e07fc4a54d0a416415f1413029bc0ceb8d6d4d68")
A1_NFR_BYTE_COUNT = 377
A1_NFR_SHA256 = (
    "4464753ded9727e900a0cd098aac5cf6e60b9f9d7926719a88dd0bd538662e00")

def _no_authority_boundary():
    """Return a fresh scope statement; it is not evidence or a capability."""
    return {
        "schema": "scalar-a1-exact-intersection-scope@v1-candidate",
        "scope": "one_real_two_route_exact_presentation_intersection",
        "exact_byte_intersection_observed": True,
        "c6_independent_replay_completed": False,
        "c7_equivalence_completed": False,
        "adr0042_blocker_closed": False,
        "heavy_vertical_replaced": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "admission_authority": False,
        "current_view_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


class ExactIntersectionRejected(ValueError):
    """The focused exact-intersection proposition failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def source_firewall_environment(environment=None):
    """Return a hostile external-source environment for firewall controls."""
    result = dict(os.environ if environment is None else environment)
    for name in set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | {"KB_DIR"}:
        result[name] = "forbidden-external-source-sentinel::" + name
    return result


def _exact_spec(raw, label):
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (AttributeError, UnicodeDecodeError, ValueError) as exc:
        raise ExactIntersectionRejected(label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise ExactIntersectionRejected(label + " is not canonical exact JSON")
    return document


def _proposal_owner_map(bundle):
    owners = {}
    for proposal in bundle["body"]["proposals"]:
        reference = proposal["proposal_artifact"]
        for origin_id in proposal["origin_ids"]:
            if origin_id in owners:
                raise ExactIntersectionRejected(
                    "one proposal origin has multiple exact owners")
            owners[origin_id] = reference
    return owners


def validate_complete_batch(
        batch, *, expected_count, expected_lane, expected_route,
        expected_profile):
    """Validate and freeze the complete batch before any exact-byte choice."""
    try:
        request = batch.request
        bundle = batch.bundle
        CONTRACT.validate_solver_request(request)
        CONTRACT.validate_solver_proposal_bundle(bundle, request)
        archive = CR1._collect_batch(batch)
    except (AttributeError, KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise ExactIntersectionRejected(
            "proposal batch failed its complete exact archive contract") from exc

    request_body = request["body"]
    bundle_body = bundle["body"]
    proposals = bundle_body["proposals"]
    accounting = bundle_body["materialization_accounting"]
    if (
            request_body["source_mode"] != SOURCE_MODE or
            bundle_body["source_mode"] != SOURCE_MODE or
            request_body["solver_route_profile"] != expected_route or
            request_body["presentation_profile"] != expected_profile or
            bundle_body["execution_outcome"] != "COMPLETED" or
            len(proposals) != expected_count or
            accounting["raw_engine_candidates_seen"] != expected_count or
            accounting["complete_presentations_materialized"] !=
                expected_count or
            accounting["distinct_complete_presentations"] != expected_count or
            accounting["byte_duplicate_materializations"] != 0 or
            accounting["emitted_distinct_proposals"] != expected_count or
            accounting["all_materialized_complete_presentations_accounted"]
                is not True or
            accounting["all_raw_candidate_dispositions_accounted"] is not True):
        raise ExactIntersectionRejected(
            "proposal batch changed its fixed complete-retention proposition")

    owners = _proposal_owner_map(bundle)
    origin_ids = {row["origin_id"] for row in archive["origins"]}
    if origin_ids != set(owners):
        raise ExactIntersectionRejected(
            "proposal origins differ from their complete bundle owners")
    for origin in archive["origins"]:
        try:
            CR1._validate_origin(origin)
        except (KeyError, TypeError, ValueError, RuntimeError) as exc:
            raise ExactIntersectionRejected(
                "proposal origin failed its exact contract") from exc
        body = origin["body"]
        if (
                body["proposal_artifact"] != owners[origin["origin_id"]] or
                body["lane"] != expected_lane or
                body["route"] != expected_route or
                body["source_mode"] != SOURCE_MODE or
                body["input_artifacts"] != request_body["input_artifacts"]):
            raise ExactIntersectionRejected(
                "proposal origin crossed its route or exact-owner boundary")

    references = []
    raws = []
    for proposal in proposals:
        reference = proposal["proposal_artifact"]
        try:
            raw = batch.artifact_bytes(reference["artifact_id"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ExactIntersectionRejected(
                "complete proposal bytes were not retained") from exc
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
        if expected != reference:
            raise ExactIntersectionRejected(
                "retained proposal bytes differ from their typed reference")
        references.append(reference)
        raws.append(raw)
    if set(batch.proposal_ids) != {
            reference["artifact_id"] for reference in references}:
        raise ExactIntersectionRejected(
            "resolved proposal index differs from the complete bundle")
    return {
        "archive": archive,
        "request": request,
        "bundle": bundle,
        "proposal_references": tuple(references),
        "proposal_raws": tuple(raws),
        "origin_ids": tuple(sorted(origin_ids)),
    }


def select_unique_exact(
        batch, expected_raw, *, expected_count, expected_lane,
        expected_route, expected_profile):
    """Select one exact-byte match only after validating the whole batch."""
    snapshot = validate_complete_batch(
        batch, expected_count=expected_count, expected_lane=expected_lane,
        expected_route=expected_route, expected_profile=expected_profile)
    matches = [
        (reference, raw)
        for reference, raw in zip(
            snapshot["proposal_references"], snapshot["proposal_raws"])
        if raw == expected_raw
    ]
    if len(matches) != 1:
        raise ExactIntersectionRejected(
            "complete proposal batch lacks one unique exact-byte match")
    selected_reference, selected_raw = matches[0]
    siblings = tuple(
        (reference, raw)
        for reference, raw in zip(
            snapshot["proposal_references"], snapshot["proposal_raws"])
        if reference["artifact_id"] != selected_reference["artifact_id"])
    snapshot.update({
        "selected_reference": selected_reference,
        "selected_raw": selected_raw,
        "siblings": siblings,
    })
    return snapshot


def _require_snapshot_selected_proposal(selection, proposal_id):
    """Check an internal snapshot; this is not a qualification capability."""
    if proposal_id != selection["selected_reference"]["artifact_id"]:
        raise ExactIntersectionRejected(
            "chosen proposal is not the unique exact A1 presentation match")
    return selection["selected_reference"], selection["selected_raw"]


def _assert_hash(raw, byte_count, digest, label):
    if len(raw) != byte_count or _sha256(raw) != digest:
        raise ExactIntersectionRejected(label + " exact bytes changed")


def _record_payload(record):
    return record["canonical_identity"]["payload"]


def _compare_route_records(scalar_records, a1_records):
    if len(scalar_records) != 2 or len(a1_records) != 2:
        raise ExactIntersectionRejected("CR-1 adapter omitted F or R")
    if (
            [_record_payload(row)["route"] for row in scalar_records] !=
                [SUCCESSOR.SCALAR_ROUTE, SUCCESSOR.SCALAR_ROUTE] or
            [_record_payload(row)["route"] for row in a1_records] !=
                [SUCCESSOR.A1_ROUTE, SUCCESSOR.A1_ROUTE]):
        raise ExactIntersectionRejected("CR-1 adapter routes were conflated")
    for scalar, symmetry in zip(scalar_records, a1_records):
        scalar_logical = _record_payload(scalar)["logical_coordinates"]
        a1_logical = _record_payload(symmetry)["logical_coordinates"]
        for coordinate in (
                "n_logical_presentation", "f_logical_presentation",
                "r_logical_presentation"):
            if scalar_logical[coordinate] != a1_logical[coordinate]:
                raise ExactIntersectionRejected(
                    "scalar and A1 CR-1 logical typed references differ")


def _compare_logical_identity_bytes(nf_raw, nfr_raw):
    nf = _exact_spec(nf_raw, "selected scalar NF presentation")
    nfr = _exact_spec(nfr_raw, "selected scalar/A1 NFR presentation")
    scalar_f = SUCCESSOR._logical_coordinates(nf, include_r=False)
    scalar_r = SUCCESSOR._logical_coordinates(nfr, include_r=True)
    a1_f = SUCCESSOR._logical_coordinates(nfr, include_r=False)
    a1_r = SUCCESSOR._logical_coordinates(nfr, include_r=True)
    exact_bytes = {}
    for level in ("N", "F"):
        scalar_raw = CI.canonical_bytes(scalar_f[level])
        a1_raw = CI.canonical_bytes(a1_f[level])
        if scalar_raw != a1_raw:
            raise ExactIntersectionRejected(
                "scalar and A1 logical identity bytes differ at " + level)
        exact_bytes["F/" + level] = scalar_raw
    for level in ("N", "F", "R"):
        scalar_raw = CI.canonical_bytes(scalar_r[level])
        a1_raw = CI.canonical_bytes(a1_r[level])
        if scalar_raw != a1_raw:
            raise ExactIntersectionRejected(
                "scalar and A1 logical identity bytes differ at " + level)
        exact_bytes["R/" + level] = scalar_raw
    return exact_bytes


def build_real_exact_intersection(environment=None):
    """Run the real A1 and scalar routes and close their exact intersection."""
    hostile_environment = source_firewall_environment(environment)
    clean_environment = PROPOSAL._scrubbed_environment(hostile_environment)
    forbidden_names = set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | {"KB_DIR"}
    if forbidden_names & set(clean_environment):
        raise ExactIntersectionRejected(
            "external-source environment crossed the source firewall")

    # Omit source_mode deliberately: the production default itself must be
    # source_blind_discovery, rather than a test-only override.
    a1_batch = PROPOSAL.propose_a1_symmetry_category(
        A1_LEVEL, environment=hostile_environment)
    a1_snapshot = validate_complete_batch(
        a1_batch, expected_count=1, expected_lane="symmetry_coordinates",
        expected_route="a1-wzw-q6j-fr-constructor@v1",
        expected_profile=PROPOSAL.BRAIDED_PRESENTATION_PROFILE)
    a1_reference = a1_snapshot["proposal_references"][0]
    a1_raw = a1_snapshot["proposal_raws"][0]
    _assert_hash(
        a1_raw, A1_NFR_BYTE_COUNT, A1_NFR_SHA256,
        "A1 level-one N/F/R presentation")

    nf_spec = _exact_spec(a1_raw, "A1 level-one N/F/R presentation")
    nf_spec["R"] = {}
    nf_raw = CI.canonical_bytes(nf_spec)
    _assert_hash(
        nf_raw, A1_NF_BYTE_COUNT, A1_NF_SHA256,
        "A1 level-one N/F presentation")
    n_spec = _exact_spec(nf_raw, "A1 level-one N/F presentation")
    n_spec["F"] = {}
    n_raw = CI.canonical_bytes(n_spec)
    n_reference = CONTRACT.artifact_reference(
        "scalar-a1-exact-intersection-a1-l1-n",
        "complete-exact-n-presentation@v1", n_raw)

    fusion_batch = PROPOSAL.propose_scalar_fusion_children(
        n_reference, n_raw, environment=hostile_environment)
    fusion_selection = select_unique_exact(
        fusion_batch, nf_raw, expected_count=2,
        expected_lane="category_coordinates",
        expected_route="scalar-pentagon-normal-return-batch@v1",
        expected_profile=PROPOSAL.FUSION_PRESENTATION_PROFILE)
    fusion_reference, _ = _require_snapshot_selected_proposal(
        fusion_selection,
        fusion_selection["selected_reference"]["artifact_id"])
    fusion_execution = PROPOSAL.verify_one_proposal(
        fusion_batch, fusion_reference["artifact_id"],
        environment=clean_environment)
    if fusion_execution.receipt["body"]["outcome"] != "PROVED":
        raise ExactIntersectionRejected("selected scalar F did not verify")

    braiding_batch = PROPOSAL.propose_scalar_braiding_children(
        fusion_execution, environment=hostile_environment)
    braiding_selection = select_unique_exact(
        braiding_batch, a1_raw, expected_count=2,
        expected_lane="category_coordinates",
        expected_route="scalar-hexagon-normal-return-batch@v1",
        expected_profile=PROPOSAL.BRAIDED_PRESENTATION_PROFILE)
    braided_reference, braided_raw = _require_snapshot_selected_proposal(
        braiding_selection,
        braiding_selection["selected_reference"]["artifact_id"])
    if braided_raw != a1_raw or braided_reference != a1_reference:
        raise ExactIntersectionRejected(
            "scalar and A1 selected N/F/R exact typed artifacts differ")
    braided_execution = PROPOSAL.verify_one_proposal(
        braiding_batch, braided_reference["artifact_id"],
        parent_execution=fusion_execution, environment=clean_environment)
    if braided_execution.receipt["body"]["outcome"] != "PROVED":
        raise ExactIntersectionRejected("selected scalar R did not verify")

    a1_execution = PROPOSAL.verify_one_proposal(
        a1_batch, a1_reference["artifact_id"], environment=clean_environment)
    if a1_execution.receipt["body"]["outcome"] != "PROVED":
        raise ExactIntersectionRejected("selected A1 N/F/R did not verify")

    scalar_closure = CR1_RUNTIME.close_scalar_category_receipt_chain(
        fusion_batch, fusion_execution, braiding_batch, braided_execution)
    a1_closure = CR1_RUNTIME.close_a1_symmetry_receipt(
        a1_batch, a1_execution)
    scalar_resolved = scalar_closure.fresh_resolve()
    a1_resolved = a1_closure.fresh_resolve()
    session = SUCCESSOR.open_adapter_session()
    scalar_records = session.build_adapter_records(scalar_resolved)
    a1_records = session.build_adapter_records(a1_resolved)
    session.validate_adapter_records(scalar_records, scalar_resolved)
    session.validate_adapter_records(a1_records, a1_resolved)
    _compare_route_records(scalar_records, a1_records)
    logical_identity_bytes = _compare_logical_identity_bytes(nf_raw, a1_raw)

    scalar_root_id = scalar_closure.root["root_id"]
    a1_root_id = a1_closure.root["root_id"]
    scalar_origin_ids = tuple(sorted(
        set(fusion_selection["origin_ids"]) |
        set(braiding_selection["origin_ids"])))
    a1_origin_ids = a1_snapshot["origin_ids"]
    if (
            scalar_root_id == a1_root_id or
            set(scalar_origin_ids) & set(a1_origin_ids)):
        raise ExactIntersectionRejected(
            "independent scalar and A1 route roots/origins were conflated")

    sentinel = b"forbidden-external-source-sentinel::"
    for batch in (a1_batch, fusion_batch, braiding_batch):
        if any(sentinel in batch.artifact_bytes(artifact_id)
               for artifact_id in batch.artifact_ids):
            raise ExactIntersectionRejected(
                "external-source sentinel leaked into proposal artifacts")

    return {
        "authority_boundary": _no_authority_boundary(),
        "a1_raw": a1_raw,
        "nf_raw": nf_raw,
        "n_raw": n_raw,
        "a1_batch": a1_batch,
        "a1_snapshot": a1_snapshot,
        "a1_execution": a1_execution,
        "fusion_batch": fusion_batch,
        "fusion_selection": fusion_selection,
        "fusion_execution": fusion_execution,
        "braiding_batch": braiding_batch,
        "braiding_selection": braiding_selection,
        "braided_execution": braided_execution,
        "scalar_closure": scalar_closure,
        "a1_closure": a1_closure,
        "scalar_records": scalar_records,
        "a1_records": a1_records,
        "logical_identity_bytes": logical_identity_bytes,
        "scalar_root_id": scalar_root_id,
        "a1_root_id": a1_root_id,
        "scalar_origin_ids": scalar_origin_ids,
        "a1_origin_ids": a1_origin_ids,
        "clean_environment": clean_environment,
    }
