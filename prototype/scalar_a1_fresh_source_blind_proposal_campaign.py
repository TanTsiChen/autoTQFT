"""Fresh causal all-sibling scalar/A1 proposal campaign.

The category lane starts from the released N-only based ring, retains the
entire two-F normal-return batch, verifies both F presentations, then retains
and verifies both normally returned R children above each F parent.  Only
after all two F and four joint F/R proposal bytes and receipts are frozen does
the A1 constructor run.  The unique exact intersection is then closed through
the ordinary proposal-origin CR-1 route.

When supplied the historical post-freeze transport closure, this campaign
also proves exact set equality between the fresh causal proposal bytes and the
complete transported 2F/4FR bytes.  Historical transport provenance and fresh
producer provenance remain distinct.  No result grants scientific,
equivalence, admission, release, writer, or product authority.

This direct ``find_one``/completion campaign accounts for its whole returned
batch but does not itself prove finite-domain C8 coverage or the global joint
F/R quotient.  Those stronger set claims belong to the causal full-atlas lane.
"""

import hashlib

import canonical_identity as CI
import scalar_a1_postfreeze_transport_verification_closure as TRANSPORT_CLOSURE
import scalar_a1_source_blind_postfreeze_bridge as BRIDGE
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_runtime_adapter as CR1_RUNTIME
import solver_verifier_cr1_successor_adapter as SUCCESSOR
import solver_verifier_proposal_adapters as PROPOSAL
import solver_verifier_scalar_a1_exact_intersection_fixture as FIXTURE
import symmetry_a1_s1_crosspath as CROSSPATH


FUSION_COUNT = 2
BRAIDING_COUNT_PER_F = 2
JOINT_FR_COUNT = 4
A1_LEVEL = 1


class ScalarA1FreshSourceBlindProposalCampaignRejected(ValueError):
    """The fresh all-sibling proposal campaign failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _fresh_n_input(repo):
    manifest, _manifest_raw = CROSSPATH._manifest(repo)
    _origin, spec = CROSSPATH._category_origin(repo, manifest)
    if (
            spec["schema"] != "spec@v3" or
            spec["indexing"] != "scalar@v1" or
            spec["F"] or spec["R"] or spec["cat"] != ""):
        raise ScalarA1FreshSourceBlindProposalCampaignRejected(
            "released category input is not the exact N-only target")
    raw = CI.canonical_bytes(spec)
    reference = CONTRACT.artifact_reference(
        "scalar-a1-fresh-source-blind-n-sha256-" + _sha256(raw),
        "complete-exact-n-presentation@v1", raw)
    return reference, raw


def _proved(execution, label):
    try:
        receipt = execution.receipt
        CONTRACT.validate_verification_receipt(receipt)
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise ScalarA1FreshSourceBlindProposalCampaignRejected(
            label + " lacks one exact receipt") from exc
    if (
            receipt["body"]["outcome"] != "PROVED" or
            receipt["body"]["solver_invoked"] is not False or
            any(receipt["body"][field] is not False for field in (
                "search_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise ScalarA1FreshSourceBlindProposalCampaignRejected(
            label + " crossed its one-presentation verifier scope")
    return receipt


def _snapshot_by_id(snapshot):
    return {
        reference["artifact_id"]: (reference, raw)
        for reference, raw in zip(
            snapshot["proposal_references"], snapshot["proposal_raws"])}


def _historical_transport_projection(transport_closure):
    if not isinstance(
            transport_closure,
            TRANSPORT_CLOSURE.
            ScalarA1PostfreezeTransportVerificationClosure):
        raise ScalarA1FreshSourceBlindProposalCampaignRejected(
            "historical comparison requires the typed transport closure")
    resolved = transport_closure.fresh_resolve()
    summary = transport_closure.root
    handoff_reference = summary["body"]["handoff"]
    try:
        handoff = BRIDGE.loads_postfreeze_handoff(
            resolved.artifact_bytes(handoff_reference["artifact_id"]))
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarA1FreshSourceBlindProposalCampaignRejected(
            "historical transport handoff failed exact replay") from exc
    body = handoff["body"]
    f_raws = tuple(
        resolved.artifact_bytes(row["transport_artifact"]["artifact_id"])
        for row in body["fusion_presentations"])
    r_raws = tuple(
        resolved.artifact_bytes(row["transport_artifact"]["artifact_id"])
        for row in body["braided_presentations"])
    selected = body["selected_intersection"]
    selected_raw = resolved.artifact_bytes(
        selected["category_presentation"]["artifact_id"])
    if (
            len(f_raws) != FUSION_COUNT or
            len(r_raws) != JOINT_FR_COUNT or
            len(set(f_raws)) != FUSION_COUNT or
            len(set(r_raws)) != JOINT_FR_COUNT):
        raise ScalarA1FreshSourceBlindProposalCampaignRejected(
            "historical transport closure changed its complete finite scope")
    return {
        "f_raws": f_raws,
        "r_raws": r_raws,
        "selected_raw": selected_raw,
        "selected_pair_ordinal": selected["pair_ordinal"],
    }


def _proposal_artifact_firewall(batches):
    sentinel = b"forbidden-external-source-sentinel::"
    for batch in batches:
        if any(sentinel in batch.artifact_bytes(artifact_id)
               for artifact_id in batch.artifact_ids):
            raise ScalarA1FreshSourceBlindProposalCampaignRejected(
                "external-source sentinel leaked into proposal artifacts")


def _validate_distinct_route_records(scalar_records, a1_records):
    if len(scalar_records) != 2 or len(a1_records) != 2:
        raise ScalarA1FreshSourceBlindProposalCampaignRejected(
            "fresh CR-1 route omitted F or R presentation evidence")
    scalar_payloads = [
        row["canonical_identity"]["payload"] for row in scalar_records]
    a1_payloads = [
        row["canonical_identity"]["payload"] for row in a1_records]
    if (
            [row["route"] for row in scalar_payloads] !=
                [SUCCESSOR.SCALAR_ROUTE, SUCCESSOR.SCALAR_ROUTE] or
            [row["route"] for row in a1_payloads] !=
                [SUCCESSOR.A1_ROUTE, SUCCESSOR.A1_ROUTE] or
            scalar_payloads[0]["logical_coordinates"][
                "n_logical_presentation"] != scalar_payloads[1][
                    "logical_coordinates"]["n_logical_presentation"] or
            scalar_payloads[0]["logical_coordinates"][
                "f_logical_presentation"] != scalar_payloads[1][
                    "logical_coordinates"]["f_logical_presentation"] or
            a1_payloads[0]["logical_coordinates"][
                "n_logical_presentation"] != a1_payloads[1][
                    "logical_coordinates"]["n_logical_presentation"] or
            a1_payloads[0]["logical_coordinates"][
                "f_logical_presentation"] != a1_payloads[1][
                    "logical_coordinates"]["f_logical_presentation"]):
        raise ScalarA1FreshSourceBlindProposalCampaignRejected(
            "fresh CR-1 route changed its internal N-to-F-to-R joins")
    if scalar_records == a1_records:
        raise ScalarA1FreshSourceBlindProposalCampaignRejected(
            "distinct scalar and A1 evidence routes collapsed")


def build_fresh_source_blind_campaign(
        *, environment=None, repo=CROSSPATH.REPO, transport_closure=None):
    """Run and retain the entire fresh normal-return scalar/A1 graph."""
    hostile_environment = FIXTURE.source_firewall_environment(environment)
    clean_environment = PROPOSAL._scrubbed_environment(hostile_environment)
    forbidden_names = set(FIXTURE.CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | {
        "KB_DIR"}
    if forbidden_names & set(clean_environment):
        raise ScalarA1FreshSourceBlindProposalCampaignRejected(
            "external-source environment crossed the source firewall")
    n_reference, n_raw = _fresh_n_input(repo)

    # Category phase: no A1 proposal or A1 presentation has been constructed.
    fusion_batch = PROPOSAL.propose_scalar_fusion_children(
        n_reference, n_raw, environment=hostile_environment)
    fusion_snapshot = FIXTURE.validate_complete_batch(
        fusion_batch, expected_count=FUSION_COUNT,
        expected_lane="category_coordinates",
        expected_route="scalar-pentagon-normal-return-batch@v1",
        expected_profile=PROPOSAL.FUSION_PRESENTATION_PROFILE)
    fusion_by_id = _snapshot_by_id(fusion_snapshot)
    fusion_executions = {}
    braiding_batches = {}
    braiding_snapshots = {}
    braiding_executions = {}
    braiding_parent = {}
    for fusion_reference in fusion_snapshot["proposal_references"]:
        f_id = fusion_reference["artifact_id"]
        fusion_execution = PROPOSAL.verify_one_proposal(
            fusion_batch, f_id, environment=clean_environment)
        _proved(fusion_execution, "fresh F sibling")
        fusion_executions[f_id] = fusion_execution
        braiding_batch = PROPOSAL.propose_scalar_braiding_children(
            fusion_execution, environment=hostile_environment)
        braiding_snapshot = FIXTURE.validate_complete_batch(
            braiding_batch, expected_count=BRAIDING_COUNT_PER_F,
            expected_lane="category_coordinates",
            expected_route="scalar-hexagon-normal-return-batch@v1",
            expected_profile=PROPOSAL.BRAIDED_PRESENTATION_PROFILE)
        braiding_batches[f_id] = braiding_batch
        braiding_snapshots[f_id] = braiding_snapshot
        for braided_reference in braiding_snapshot["proposal_references"]:
            r_id = braided_reference["artifact_id"]
            if r_id in braiding_executions:
                raise ScalarA1FreshSourceBlindProposalCampaignRejected(
                    "fresh category phase repeated one joint F/R presentation")
            execution = PROPOSAL.verify_one_proposal(
                braiding_batch, r_id, parent_execution=fusion_execution,
                environment=clean_environment)
            receipt = _proved(execution, "fresh F/R sibling")
            if receipt["body"]["parent_receipt_ids"] != [
                    fusion_execution.receipt["receipt_id"]]:
                raise ScalarA1FreshSourceBlindProposalCampaignRejected(
                    "fresh F/R sibling changed its exact F receipt parent")
            braiding_executions[r_id] = execution
            braiding_parent[r_id] = f_id
    if (
            len(fusion_executions) != FUSION_COUNT or
            len(braiding_executions) != JOINT_FR_COUNT):
        raise ScalarA1FreshSourceBlindProposalCampaignRejected(
            "fresh category phase omitted a declared sibling")

    # Symmetry phase starts only after every category proposal and receipt is
    # retained above.  The default source mode itself remains source blind.
    a1_batch = PROPOSAL.propose_a1_symmetry_category(
        A1_LEVEL, environment=hostile_environment)
    a1_snapshot = FIXTURE.validate_complete_batch(
        a1_batch, expected_count=1, expected_lane="symmetry_coordinates",
        expected_route="a1-wzw-q6j-fr-constructor@v1",
        expected_profile=PROPOSAL.BRAIDED_PRESENTATION_PROFILE)
    a1_reference = a1_snapshot["proposal_references"][0]
    a1_raw = a1_snapshot["proposal_raws"][0]
    a1_execution = PROPOSAL.verify_one_proposal(
        a1_batch, a1_reference["artifact_id"], environment=clean_environment)
    _proved(a1_execution, "fresh A1 proposal")

    # Consume the symmetry identity map only after the complete category
    # proposal/receipt universe above is frozen.  The shared proposal module
    # imports the constructor implementation at process initialization, so
    # this is a data/control-flow separation claim, not an import-closure
    # claim.  ``cat`` is route metadata: the two exact presentations remain
    # distinct while their complete mathematical N/F/R identities agree.
    import symmetry_a1_s1 as A1

    a1_spec = CI.loads_exact_json(a1_raw.decode("utf-8"))
    a1_spine = A1.ordinary_spine_integration(a1_spec)
    r_rows = {
        reference["artifact_id"]: (reference, raw)
        for snapshot in braiding_snapshots.values()
        for reference, raw in zip(
            snapshot["proposal_references"], snapshot["proposal_raws"])}
    selected_rows = []
    for r_id, (reference, raw) in r_rows.items():
        spec = CI.loads_exact_json(raw.decode("utf-8"))
        spine = A1.ordinary_spine_integration(spec)
        f_match = CI.compare_identity_for_write(
            spine["f_spine_identity"], a1_spine["f_spine_identity"])
        r_match = CI.compare_identity_for_write(
            spine["r_spine_identity"], a1_spine["r_spine_identity"])
        if r_match and not f_match:
            raise ScalarA1FreshSourceBlindProposalCampaignRejected(
                "fresh joint F/R identity matched without its F parent")
        if f_match and r_match:
            selected_rows.append((r_id, reference, raw))
    if len(selected_rows) != 1:
        raise ScalarA1FreshSourceBlindProposalCampaignRejected(
            "fresh complete category phase lacks one unique A1 intersection")
    selected_r_id, selected_r_reference, selected_r_raw = selected_rows[0]
    selected_f_id = braiding_parent[selected_r_id]
    selected_f_reference, selected_f_raw = fusion_by_id[selected_f_id]
    if (
            selected_r_reference == a1_reference or
            selected_r_raw == a1_raw):
        raise ScalarA1FreshSourceBlindProposalCampaignRejected(
            "distinct scalar and A1 presentations collapsed before identity")

    scalar_closure = CR1_RUNTIME.close_scalar_category_receipt_chain(
        fusion_batch, fusion_executions[selected_f_id],
        braiding_batches[selected_f_id], braiding_executions[selected_r_id])
    a1_closure = CR1_RUNTIME.close_a1_symmetry_receipt(
        a1_batch, a1_execution)
    scalar_resolved = scalar_closure.fresh_resolve()
    a1_resolved = a1_closure.fresh_resolve()
    session = SUCCESSOR.open_adapter_session()
    scalar_records = session.build_adapter_records(scalar_resolved)
    a1_records = session.build_adapter_records(a1_resolved)
    session.validate_adapter_records(scalar_records, scalar_resolved)
    session.validate_adapter_records(a1_records, a1_resolved)
    _validate_distinct_route_records(scalar_records, a1_records)

    f_raws = tuple(
        fusion_by_id[reference["artifact_id"]][1]
        for reference in fusion_snapshot["proposal_references"])
    r_raws = tuple(raw for _reference, raw in r_rows.values())
    historical_equal = False
    historical_pair_ordinal = None
    if transport_closure is not None:
        historical = _historical_transport_projection(transport_closure)
        if (
                sorted(f_raws) != sorted(historical["f_raws"]) or
                sorted(r_raws) != sorted(historical["r_raws"]) or
                selected_r_raw != historical["selected_raw"]):
            raise ScalarA1FreshSourceBlindProposalCampaignRejected(
                "fresh causal and historical transport sibling sets differ")
        historical_equal = True
        historical_pair_ordinal = historical["selected_pair_ordinal"]

    _proposal_artifact_firewall((
        fusion_batch, *braiding_batches.values(), a1_batch))
    return {
        "n_reference": n_reference,
        "n_raw": n_raw,
        "fusion_batch": fusion_batch,
        "fusion_snapshot": fusion_snapshot,
        "fusion_executions": fusion_executions,
        "braiding_batches": braiding_batches,
        "braiding_snapshots": braiding_snapshots,
        "braiding_executions": braiding_executions,
        "braiding_parent": braiding_parent,
        "a1_batch": a1_batch,
        "a1_snapshot": a1_snapshot,
        "a1_execution": a1_execution,
        "scalar_closure": scalar_closure,
        "a1_closure": a1_closure,
        "scalar_records": scalar_records,
        "a1_records": a1_records,
        "selected_f_id": selected_f_id,
        "selected_r_id": selected_r_id,
        "selected_f_reference": selected_f_reference,
        "selected_f_raw": selected_f_raw,
        "selected_r_reference": selected_r_reference,
        "selected_r_raw": selected_r_raw,
        "category_results_frozen_before_a1_constructor": True,
        "all_f_sibling_receipts_proved": True,
        "all_joint_fr_sibling_receipts_proved": True,
        "fresh_normal_return_batches_retained_in_process": True,
        "durable_campaign_closure_established": False,
        "historical_transport_exact_set_equality": historical_equal,
        "historical_selected_pair_ordinal": historical_pair_ordinal,
        "fresh_producer_causality_observed": True,
        "producer_causality_authority": False,
        "fresh_c8_solution_family_coverage": False,
        "fresh_global_joint_fr_quotient": False,
        "historical_transport_reinterpreted_as_producer": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "admission_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
