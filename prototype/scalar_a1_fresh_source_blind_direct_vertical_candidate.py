"""Compose the historical finite set, fresh producer, and direct vertical.

The historical post-freeze transport remains evidence about the previously
computed complete two-F/four-joint-FR finite set; it is never reinterpreted as
a proposal run.  A fresh N-only category campaign independently produces and
verifies the same exact finite set before A1 construction.  All fresh sibling
receipts are retained in one five-root CR-1 closure, while only the unique
scalar/A1 intersection is supplied to the existing direct downstream.

When an archive directory is supplied, the five-root campaign and both
selected one-root routes are durably published before the expensive direct
downstream starts.  That exact checkpoint can resume the downstream after an
interruption without rerunning the solver.  The terminal closure is published
to the same shared object archive only after the downstream succeeds.

This candidate establishes neither a general category census nor release,
writer, product, or scientific authority.  Complete execution influence,
portable runtime/source closure, and a fresh terminal independent replay
remain separate obligations.
"""

import argparse

import scalar_a1_fresh_source_blind_campaign_closure as CAMPAIGN_CLOSURE
import scalar_a1_fresh_source_blind_proposal_campaign as CAMPAIGN
import scalar_a1_postfreeze_transport_verification_closure as TRANSPORT
import scalar_a1_source_blind_postfreeze_bridge as BRIDGE


class ScalarA1FreshSourceBlindDirectVerticalRejected(ValueError):
    """The fresh-producer/direct-downstream composition failed closed."""


_DOWNSTREAM_FALSE_FIELDS = (
    "scientific_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "producer_solver_rerun_complete",
    "complete_execution_influence_closure",
    "exact_source_byte_closure",
    "fresh_release_replay_complete",
)


def _same_resolved(left, right, label):
    if (
            left.manifest != right.manifest or
            left.root_ids != right.root_ids or
            left.artifact_ids != right.artifact_ids):
        raise ScalarA1FreshSourceBlindDirectVerticalRejected(
            label + " changed its exact closure")
    for artifact_id in left.artifact_ids:
        if (
                left.artifact_reference(artifact_id) !=
                    right.artifact_reference(artifact_id) or
                left.artifact_bytes(artifact_id) !=
                    right.artifact_bytes(artifact_id)):
            raise ScalarA1FreshSourceBlindDirectVerticalRejected(
                label + " changed one exact artifact")


def _validate_campaign_retention(campaign, closed_campaign):
    resolved = closed_campaign.fresh_resolve()
    selected = (
        campaign["scalar_closure"],
        campaign["a1_closure"],
    )
    selected_roots = {
        closure.assembly["assembly_id"] for closure in selected}
    if (
            not selected_roots.issubset(set(resolved.root_ids)) or
            len(resolved.root_ids) != CAMPAIGN_CLOSURE.ROOT_COUNT):
        raise ScalarA1FreshSourceBlindDirectVerticalRejected(
            "five-root closure omitted a selected scalar/A1 route")

    selected_resolved = []
    for closure in selected:
        route = closure.fresh_resolve()
        selected_resolved.append(route)
        if not set(route.artifact_ids).issubset(set(resolved.artifact_ids)):
            raise ScalarA1FreshSourceBlindDirectVerticalRejected(
                "five-root closure omitted a selected route artifact")
        for artifact_id in route.artifact_ids:
            if (
                    route.artifact_reference(artifact_id) !=
                        resolved.artifact_reference(artifact_id) or
                    route.artifact_bytes(artifact_id) !=
                        resolved.artifact_bytes(artifact_id)):
                raise ScalarA1FreshSourceBlindDirectVerticalRejected(
                    "five-root closure changed a selected route artifact")

    braided_receipt_ids = {
        execution.receipt["receipt_id"]
        for execution in campaign["braiding_executions"].values()}
    if (
            len(braided_receipt_ids) != CAMPAIGN.JOINT_FR_COUNT or
            not braided_receipt_ids.issubset(set(resolved.artifact_ids))):
        raise ScalarA1FreshSourceBlindDirectVerticalRejected(
            "five-root closure omitted a fresh joint F/R receipt")
    return resolved, selected_resolved[0], selected_resolved[1]


def _validate_downstream_routes(
        scalar_closed_route, symmetry_closed_route, downstream):
    try:
        scalar_consumed = downstream["scalar"]["cr1_resolved"]
        symmetry_consumed = downstream["symmetry"]["cr1_resolved"]
        if any(downstream[field] is not False
               for field in _DOWNSTREAM_FALSE_FIELDS):
            raise ValueError("downstream authority changed")
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarA1FreshSourceBlindDirectVerticalRejected(
            "direct downstream changed its reviewed no-authority result") \
            from exc
    _same_resolved(
        scalar_closed_route.fresh_resolve(), scalar_consumed,
        "direct scalar input")
    _same_resolved(
        symmetry_closed_route.fresh_resolve(), symmetry_consumed,
        "direct A1 input")


def _archive_terminal(downstream, archive_directory):
    import capture_scalar_a1_release_current_downstream_occurrence_observation \
        as TERMINAL_CAPTURE

    resolved, independent_replays = TERMINAL_CAPTURE._selected_terminal(
        downstream)
    result = TERMINAL_CAPTURE._archive_terminal(
        resolved, archive_directory)
    return {
        "resolved": resolved,
        "independent_origin_replays": independent_replays,
        "archive_result": result,
    }


def _publish_milestone_package(
        checkpoint, campaign_resolved, scalar_resolved, a1_resolved,
        terminal, archive_directory):
    import scalar_a1_fresh_current_milestone_package as PACKAGE

    result = PACKAGE.publish_package(
        checkpoint, campaign_resolved, scalar_resolved, a1_resolved,
        terminal["resolved"], terminal["archive_result"],
        archive_directory)
    print(
        "scalar_a1_fresh_source_blind_direct_vertical_candidate: "
        "self-contained current package " + result["package_id"],
        flush=True)
    return result


def _run_direct(scalar_closed_route, symmetry_closed_route):
    # The large downstream stack is deliberately loaded only after every
    # cheaper exact producer-set, retention, and optional durable-checkpoint
    # operation has passed.
    import scalar_a1_release_direct_validation_vertical_candidate as direct

    downstream = direct.run_with_routes(
        scalar_closed_route, symmetry_closed_route)
    _validate_downstream_routes(
        scalar_closed_route, symmetry_closed_route, downstream)
    return downstream


def _prepare_archive_directory(archive_directory):
    """Reject an unusable durable target before the expensive producer run."""
    import closed_artifact_archive as ARCHIVE

    try:
        return ARCHIVE._ensure_directory(archive_directory)
    except (OSError, ARCHIVE.DurableArchiveRejected) as exc:
        raise ScalarA1FreshSourceBlindDirectVerticalRejected(
            "fresh campaign archive target is unavailable before execution") \
            from exc


def resume_from_checkpoint(
        archive_directory, checkpoint_id, *, archive_terminal=True):
    """Resume only the expensive downstream from one exact phase-3 root."""
    import scalar_a1_fresh_campaign_durable_checkpoint as CHECKPOINT

    loaded = CHECKPOINT.load_checkpoint(archive_directory, checkpoint_id)
    print(
        "scalar_a1_fresh_source_blind_direct_vertical_candidate: resumed "
        "exact phase-3 checkpoint " + checkpoint_id,
        flush=True)
    downstream = _run_direct(
        loaded["scalar_route"], loaded["a1_route"])
    terminal = (
        _archive_terminal(downstream, archive_directory)
        if archive_terminal else None)
    package = (
        _publish_milestone_package(
            loaded, loaded["campaign_resolved"],
            loaded["scalar_resolved"], loaded["a1_resolved"],
            terminal, archive_directory)
        if terminal is not None else None)
    return {
        "fresh_campaign_checkpoint": loaded,
        "direct_downstream": downstream,
        "terminal_archive": terminal,
        "milestone_package": package,
        "fresh_selected_routes_consumed_by_direct_downstream": True,
        "producer_solver_rerun_during_resume": False,
        "category_algebra_rerun_during_checkpoint_load": False,
        "fresh_c8_solution_family_coverage": False,
        "fresh_global_joint_fr_quotient": False,
        "scientific_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def main(*, archive_directory=None):
    if archive_directory is not None:
        archive_directory = _prepare_archive_directory(archive_directory)
    print(
        "scalar_a1_fresh_source_blind_direct_vertical_candidate: phase 1/4 "
        "historical typed transport closure",
        flush=True)
    frozen = BRIDGE.freeze_promoted_postfreeze_handoff()
    verified = BRIDGE.verify_postfreeze_handoff(
        frozen["raw"], tuple(frozen["assignments"]))
    transport_closure = TRANSPORT.close_verified_transport_handoff(
        frozen, verified)

    print(
        "scalar_a1_fresh_source_blind_direct_vertical_candidate: phase 2/4 "
        "fresh N-only complete finite proposal campaign and exact set "
        "comparison",
        flush=True)
    campaign = CAMPAIGN.build_fresh_source_blind_campaign(
        transport_closure=transport_closure)
    if (
            campaign["historical_transport_exact_set_equality"] is not True or
            campaign["fresh_producer_causality_observed"] is not True or
            campaign["fresh_c8_solution_family_coverage"] is not False or
            campaign["fresh_global_joint_fr_quotient"] is not False or
            campaign["historical_transport_reinterpreted_as_producer"] is
                not False):
        raise ScalarA1FreshSourceBlindDirectVerticalRejected(
            "historical/fresh producer boundary was not established")

    print(
        "scalar_a1_fresh_source_blind_direct_vertical_candidate: phase 3/4 "
        "all-sibling five-root CR-1 retention",
        flush=True)
    closed_campaign = CAMPAIGN_CLOSURE.close_fresh_source_blind_campaign(
        campaign)
    (campaign_resolved, selected_scalar_resolved,
     selected_a1_resolved) = _validate_campaign_retention(
        campaign, closed_campaign)
    checkpoint = None
    if archive_directory is not None:
        import scalar_a1_fresh_campaign_durable_checkpoint as CHECKPOINT

        checkpoint = CHECKPOINT.archive_checkpoint(
            campaign_resolved, selected_scalar_resolved,
            selected_a1_resolved, archive_directory)
        print(
            "scalar_a1_fresh_source_blind_direct_vertical_candidate: "
            "durable phase-3 checkpoint " + checkpoint["checkpoint_id"],
            flush=True)
    print(
        "scalar_a1_fresh_source_blind_direct_vertical_candidate: phase 4/4 "
        "fresh selected routes through direct downstream",
        flush=True)
    downstream = _run_direct(
        campaign["scalar_closure"], campaign["a1_closure"])
    terminal = (
        _archive_terminal(downstream, archive_directory)
        if archive_directory is not None else None)
    package = (
        _publish_milestone_package(
            checkpoint, campaign_resolved, selected_scalar_resolved,
            selected_a1_resolved, terminal, archive_directory)
        if terminal is not None else None)

    print(
        "scalar_a1_fresh_source_blind_direct_vertical_candidate: historical "
        "and fresh two-F/four-joint-FR sets are exactly equal, all fresh "
        "siblings survive one five-root CR-1 closure, and the unique fresh "
        "scalar/A1 intersection completed the direct downstream; no general "
        "census or release authority is claimed",
        flush=True)
    return {
        "historical_transport_closure": transport_closure,
        "fresh_campaign": campaign,
        "fresh_campaign_closure": closed_campaign,
        "fresh_campaign_resolved": campaign_resolved,
        "selected_scalar_resolved": selected_scalar_resolved,
        "selected_a1_resolved": selected_a1_resolved,
        "fresh_campaign_checkpoint": checkpoint,
        "direct_downstream": downstream,
        "terminal_archive": terminal,
        "milestone_package": package,
        "historical_transport_exact_set_equality": True,
        "fresh_normal_return_campaign_producer_rerun_observed": True,
        "complete_fresh_sibling_receipt_closure": True,
        "fresh_selected_routes_consumed_by_direct_downstream": True,
        "fresh_c8_solution_family_coverage": False,
        "fresh_global_joint_fr_quotient": False,
        "all_fresh_siblings_downstream_processed": False,
        "all_unique_categories_admitted": False,
        "durable_producer_attempt_topology_complete": False,
        "producer_causality_authority": False,
        "general_category_census_complete": False,
        "complete_execution_influence_closure": False,
        "exact_source_byte_closure": False,
        "fresh_release_replay_complete": False,
        "scientific_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=(
            "run or resume the fresh N-only scalar/A1 direct vertical with "
            "an optional durable phase-3 checkpoint"))
    parser.add_argument("--archive-directory")
    parser.add_argument("--resume-checkpoint")
    arguments = parser.parse_args()
    if arguments.resume_checkpoint:
        if not arguments.archive_directory:
            parser.error("--resume-checkpoint requires --archive-directory")
        resume_from_checkpoint(
            arguments.archive_directory, arguments.resume_checkpoint)
    else:
        main(archive_directory=arguments.archive_directory)
