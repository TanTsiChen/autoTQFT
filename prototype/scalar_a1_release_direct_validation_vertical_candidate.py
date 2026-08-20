"""Direct scalar/A1 validation-through-origin-support vertical candidate.

This module reuses the reviewed upstream mathematical controls but never loads
the historical Runtime-v10/v11/v12 category-release line.  It selects the
direct current 83/86/88 profile projections and all three direct adapters
explicitly.
``run_with_routes`` accepts ordinary runtime-bound scalar and A1 CR-1 inputs;
``main`` retains the fixed fixtures as a regression entrypoint.  Neither path
alone proves a producer rerun, complete producer-sibling retention, complete
execution/source closure, release, or any other scientific authority.
"""

import os

import atlas_fr_receipt_backed_subject_test as CORE
import canonical_identity as CI
import scalar_a1_release_current_control_runtime as CURRENT_CONTROL
import scalar_a1_release_direct_profile_subregistries as PROFILES
import scalar_a1_release_direct_release_profile_projection as RELEASE_PROFILES
import scalar_a1_release_runtime_contract as RELEASE_RUNTIME
import solver_verifier_category_v2_release_origin_support_direct_adapter \
    as ORIGIN_ADAPTER
import solver_verifier_category_v2_release_qualification_direct_adapter \
    as QUALIFICATION_ADAPTER
import solver_verifier_category_v2_release_qualification_direct_runtime \
    as QUALIFICATION_RUNTIME
import solver_verifier_category_v2_release_scalar_a1_direct_adapter \
    as RELEASE_ADAPTER
import solver_verifier_cr1_runtime_adapter as CR1_RUNTIME


class ScalarA1ReleaseDirectValidationVerticalRejected(ValueError):
    """The direct candidate vertical crossed its reviewed boundary."""


def _adapt_direct_release_basis(
        category_membership, independent_c7, independent_registry,
        release_registry, historical_runtime_capability,
        direct_runtime_capability, route_label):
    """Adapt one assured route under only the direct release Runtime."""
    if historical_runtime_capability is not None:
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "direct vertical received a historical release capability")

    def forbidden_algebra(*_args, **_kwargs):
        raise AssertionError(
            "direct release-basis adaptation reran category algebra")

    controls = CORE._category_v2_algebra_controls()
    originals = [(owner, name, getattr(owner, name))
                 for owner, name in controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden_algebra)
        adapted = RELEASE_ADAPTER.adapt_membership_chain(
            category_membership["manifest"], independent_c7["manifest"],
            independent_c7["resolved"],
            runtime_capability=direct_runtime_capability)
        resolved, assignments = CORE._resolve_category_release_basis(
            adapted, independent_c7, independent_registry, release_registry,
            release_adapter=RELEASE_ADAPTER)
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)

    if (
            adapted["route"] != category_membership["route"] or
            adapted["levels"] != ("F", "R") or
            any(adapted[field] is not False for field in (
                "released_authority", "current_view_authority",
                "writer_authority", "product_authority"))):
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "direct release adaptation changed its no-authority route")
    adapted["resolved"] = resolved
    adapted["assignments"] = assignments
    print(
        "scalar_a1_release_direct_validation_vertical_candidate: " +
        route_label +
        " direct " + str(CORE._profile_count(release_registry)) +
        "-profile release basis closed with category algebra fatal",
        flush=True)
    return adapted


def _qualify_direct_partition(
        release_pair, release_scope, release_partition,
        release_partition_resolved, scalar_release_r, symmetry_release_r):
    """Cover the exact retained pair and partition under the direct Runtime."""
    pair_before = CI.canonical_bytes(release_pair)
    partition_before = CI.canonical_bytes(release_partition)
    memberships_before = tuple(
        CI.canonical_bytes(value["membership"])
        for value in (scalar_release_r, symmetry_release_r))

    runtime_document, _runtime_raw = QUALIFICATION_RUNTIME.load_registry()
    if any(runtime_document["body"][field] is not False for field in (
            "released_assurance_qualified_pair_partition_established",
            "fresh_release_assurance_established", "released_authority",
            "scientific_authority", "writer_authority",
            "product_authority")):
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "direct qualification Runtime acquired authority")
    runtime_capability = (
        QUALIFICATION_RUNTIME.
        open_category_release_qualification_runtime())
    session = QUALIFICATION_ADAPTER.open_qualification_session(
        runtime_capability)

    def forbidden_algebra(*_args, **_kwargs):
        raise AssertionError("direct assurance qualification reran algebra")

    controls = CORE._category_v2_algebra_controls()
    originals = [(owner, name, getattr(owner, name))
                 for owner, name in controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden_algebra)
        qualified = QUALIFICATION_ADAPTER.qualify_partition_candidate(
            session, release_partition, release_scope,
            (scalar_release_r["assurance"],
             symmetry_release_r["assurance"]),
            source_resolved=release_partition_resolved)
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)

    if len(qualified["pair_qualifications"]) != 1:
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "direct qualification did not retain exactly one pair proof")
    pair_qualification = qualified["pair_qualifications"][0]
    pair_body = pair_qualification["canonical_identity"]["payload"]
    if (
            pair_body["pair_claim"] !=
                CORE.CATEGORY_RELEASE.pair_disposition_reference(
                    release_pair) or
            pair_body["membership_count"] != 2 or
            pair_body["assurance_count"] != 2):
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "direct pair qualification changed exact coverage")
    partition_qualification = qualified["partition_qualification"]
    partition_body = partition_qualification[
        "canonical_identity"]["payload"]
    if (
            partition_body["partition_claim"] !=
                CORE.CATEGORY_RELEASE.partition_reference(
                    release_partition) or
            partition_body["scope_member_count"] != 2 or
            partition_body["assurance_count"] != 2 or
            partition_body["pair_proof_count"] != 1 or
            partition_body[
                "every_scope_membership_assurance_covered_candidate"]
                is not True or
            partition_body[
                "every_partition_pair_proof_qualified_candidate"]
                is not True or
            any(partition_body[field] is not False for field in (
                "released_partition_qualification_established",
                "current_scope_established", "domain_cover_established",
                "census_established"))):
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "direct partition qualification changed exact coverage")
    if qualified["resolved"].root_ids != (
            CORE.CATEGORY_RELEASE_QUALIFICATION.
            partition_qualification_reference(partition_qualification)[
                "artifact_id"],):
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "direct qualification closed under another root")
    if (
            qualified["resolved"].manifest["body"]["profile_registry"][
                "artifact_id"] != PROFILES.QUALIFICATION_REGISTRY_ID or
            qualified["fresh_resolved"].artifact_ids !=
                qualified["resolved"].artifact_ids or
            any(qualified[field] is not False for field in (
                "released_authority", "current_view_authority",
                "writer_authority", "product_authority",
                "scientific_authority"))):
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "direct qualification crossed its 86-profile boundary")
    if (
            CI.canonical_bytes(release_pair) != pair_before or
            CI.canonical_bytes(release_partition) != partition_before or
            tuple(
                CI.canonical_bytes(value["membership"])
                for value in (scalar_release_r, symmetry_release_r)) !=
                memberships_before):
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "direct qualification mutated an upstream scientific record")
    return runtime_capability, qualified


def _required_environment():
    values = {
        "cadical": os.environ.get(
            "AUTOTQFT_CADICAL_LRAT_PRODUCER_BIN", "").strip(),
        "reference": os.environ.get(
            "AUTOTQFT_LRAT_REFERENCE_CHECKER_BIN", "").strip(),
        "julia": os.environ.get("JULIA_BIN", "").strip(),
        "julia_project": os.environ.get(
            "JULIA_VERIFY_PROJECT", "").strip(),
    }
    if not all(values.values()):
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "direct validation vertical requires the configured exact "
            "toolchain")
    return values


def run_with_routes(scalar_closed_route, symmetry_closed_route):
    """Run the reviewed direct downstream over two supplied CR-1 routes.

    Supplying routes changes only the immutable proposal-origin input.  This
    downstream function does not infer that the producer was rerun, that all
    producer siblings were retained, or that any release authority exists.
    Those are separate upstream and terminal claims.
    """
    if (
            not isinstance(
                scalar_closed_route,
                CR1_RUNTIME.RuntimeBoundCategoryReceiptChain) or
            not isinstance(
                symmetry_closed_route,
                CR1_RUNTIME.RuntimeBoundSymmetryReceipt)):
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "direct vertical requires one scalar and one A1 runtime-bound "
            "proposal-origin CR-1 route")
    CORE._assert_reusable_import_boundary()
    environment = _required_environment()
    print(
        "scalar_a1_release_direct_validation_vertical_candidate: direct "
        "scalar/A1 "
        "validation-through-origin-support candidate",
        flush=True)

    control = CURRENT_CONTROL.open_current_control_runtime_stack()
    successor_runtime = control.document("successor")
    successor_runtime_assignments = control.assignments_through("successor")
    successor_registry = control.registry("successor")
    c6_runtime = control.document("c6")
    c6_runtime_assignments = control.assignments_through("c6")
    c6_registry = control.registry("c6")
    assurance_runtime = control.document("assurance")
    assurance_runtime_capability = control.capability("assurance")
    assurance_runtime_assignments = control.assignments_through("assurance")
    assurance_registry = control.registry("assurance")
    native_runtime = control.document("native")
    native_runtime_capability = control.capability("native")
    native_runtime_assignments = control.assignments_through("native")
    native_registry = control.registry("native")
    admission_runtime = control.document("admission")
    admission_runtime_capability = control.capability("admission")
    admission_runtime_assignments = control.assignments_through("admission")
    admission_registry = control.registry("admission")
    membership_runtime = control.document("membership")
    membership_runtime_capability = control.capability("membership")
    membership_runtime_assignments = control.assignments_through("membership")
    membership_registry = control.registry("membership")
    independent_runtime = control.document("independent_c7")
    independent_runtime_capability = control.capability("independent_c7")
    independent_runtime_assignments = control.assignments_through(
        "independent_c7")
    independent_registry = control.registry("independent_c7")
    current_predecessors = tuple(
        (CORE._profile_count(registry), registry)
        for registry in (
            successor_registry, c6_registry, assurance_registry,
            native_registry, admission_registry))
    release_registry = (
        RELEASE_PROFILES.compile_direct_release_profile_registry_candidate())
    release_runtime_capability = RELEASE_RUNTIME.open_runtime()

    runtime = CORE.RUNTIME.open_default_current_runtime_contract()
    runtime_identity = runtime.identity
    locator = runtime.resolve_component(
        "artifact_locator", scope="based_ring_canonical_evidence_package")
    parser = runtime.resolve_component(
        "artifact_parser", scope="based_ring_canonical_evidence_package")
    replayer = runtime.resolve_component(
        "evidence_replayer", scope="based_ring_canonicalization_e3")
    e3_binding = runtime.component_binding(
        "evidence_replayer", scope="based_ring_canonicalization_e3")

    old_resolver = runtime.resolve_component(
        "subject_and_parent_validator", scope=CORE.OLD_CONTEXT.F_SCOPE)
    if old_resolver is not CORE.OLD_CONTEXT.resolve_subject:
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "reviewed old-C7 differential entrypoint changed")
    old_f_component = runtime.component_binding(
        "subject_and_parent_validator", scope=CORE.OLD_CONTEXT.F_SCOPE)
    old_r_component = runtime.component_binding(
        "subject_and_parent_validator", scope=CORE.OLD_CONTEXT.R_SCOPE)

    routes = (
        (scalar_closed_route, "scalar-two-receipt"),
        (symmetry_closed_route, "A1-shared-receipt"),
    )
    assurance_results = []
    for closed_route, route_label in routes:
        assurance_results.append(CORE._run_closed_route(
            closed_route, route_label,
            runtime_identity=runtime_identity,
            locator=locator, parser=parser, replayer=replayer,
            e3_binding=e3_binding, old_resolver=old_resolver,
            old_f_component=old_f_component,
            old_r_component=old_r_component,
            cadical=environment["cadical"],
            reference=environment["reference"],
            julia=environment["julia"],
            julia_project=environment["julia_project"],
            successor_runtime=successor_runtime,
            successor_runtime_capability_factory=(
                control.fresh_successor_capability),
            successor_runtime_assignments=successor_runtime_assignments,
            successor_registry=successor_registry,
            c6_runtime=c6_runtime,
            c6_runtime_assignments=c6_runtime_assignments,
            c6_registry=c6_registry,
            assurance_runtime=assurance_runtime,
            assurance_runtime_capability=assurance_runtime_capability,
            assurance_runtime_assignments=assurance_runtime_assignments,
            assurance_registry=assurance_registry,
            native_runtime=native_runtime,
            native_runtime_capability=native_runtime_capability,
            native_runtime_assignments=native_runtime_assignments,
            native_registry=native_registry,
            admission_runtime=admission_runtime,
            admission_runtime_capability=admission_runtime_capability,
            admission_runtime_assignments=admission_runtime_assignments,
            admission_registry=admission_registry,
            membership_runtime=membership_runtime,
            membership_runtime_capability=membership_runtime_capability,
            membership_runtime_assignments=membership_runtime_assignments,
            membership_registry=membership_registry,
            independent_runtime=independent_runtime,
            independent_runtime_capability=independent_runtime_capability,
            independent_runtime_assignments=independent_runtime_assignments,
            independent_registry=independent_registry,
            category_v2_registry=None, release_registry=release_registry,
            release_runtime_capability=None,
            direct_release_runtime_capability=release_runtime_capability,
            release_basis_adapter=_adapt_direct_release_basis,
            include_common_category_v2=False,
            candidate_predecessor_registries=current_predecessors[:-1],
            membership_predecessor_registries=current_predecessors))

    scalar_assurance, symmetry_assurance = assurance_results
    if (
            scalar_assurance["route"] != CORE.ADAPTER.SCALAR_ROUTE or
            symmetry_assurance["route"] != CORE.ADAPTER.A1_ROUTE or
            "category_v2" in scalar_assurance or
            "category_v2" in symmetry_assurance):
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "direct routes entered the unselected common category-v2 lane")

    (release_pair, release_scope, release_partition,
     release_partition_resolved) = (
        CORE._compare_partition_and_resolve_category_release_basis(
            scalar_assurance["category_release"],
            symmetry_assurance["category_release"], release_registry))
    if release_pair is None:
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "direct scalar/A1 routes did not produce their exact pair proof")
    pair_body = release_pair["canonical_identity"]["payload"]
    if (
            pair_body["disposition"] != "EQUIVALENT" or
            pair_body["decision_basis"] !=
                "equal_complete_mathematical_category_identity" or
            pair_body[
                "membership_or_evidence_inequality_used_as_obstruction"]
                is not False):
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "direct pair proof changed its exact mathematical basis")

    scalar_release_r = scalar_assurance[
        "category_release"]["memberships"]["R"]
    symmetry_release_r = symmetry_assurance[
        "category_release"]["memberships"]["R"]
    if scalar_release_r["membership"] == symmetry_release_r["membership"]:
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "two distinct exact presentations collapsed before equivalence")
    if CORE.CATEGORY_RELEASE.assurance_reference(
            scalar_release_r["assurance"]) == (
                CORE.CATEGORY_RELEASE.assurance_reference(
                    symmetry_release_r["assurance"])):
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "two distinct route assurances collapsed")

    runtime_capability, qualified = _qualify_direct_partition(
        release_pair, release_scope, release_partition,
        release_partition_resolved, scalar_release_r, symmetry_release_r)
    origin_support = CORE._exercise_release_origin_support(
        qualified, scalar_assurance, symmetry_assurance, runtime_capability,
        julia=environment["julia"],
        julia_project=environment["julia_project"],
        origin_support_adapter=ORIGIN_ADAPTER,
        origin_support_registry_id=PROFILES.ORIGIN_SUPPORT_REGISTRY_ID)
    if len(origin_support["independent_replays"]) != 4:
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "direct origin support lacks four independent Julia projections")

    # Layer B remains strictly after the complete Layer-A result.
    symmetry_binding = CORE._exercise_a1_construction_binding(
        symmetry_assurance["cr1_resolved"],
        symmetry_assurance["independent_c7"],
        symmetry_assurance["candidate_admission"]["route"],
        "A1-shared-receipt")
    if symmetry_binding["receipt"]["body"]["route"] != CORE.ADAPTER.A1_ROUTE:
        raise ScalarA1ReleaseDirectValidationVerticalRejected(
            "A1 construction binding crossed its exact route")
    symmetry_assurance["construction_binding"] = symmetry_binding

    print(
        "scalar_a1_release_direct_validation_vertical_candidate: direct "
        "83/86/88-profile "
        "validation-through-origin-support completed; Runtime-v10/v11/v12, "
        "matrix candidate, producer rerun, release, writer, product, and "
        "scientific authority remain absent",
        flush=True)
    return {
        "scalar": scalar_assurance,
        "symmetry": symmetry_assurance,
        "pair": release_pair,
        "scope": release_scope,
        "partition": release_partition,
        "qualification": qualified,
        "origin_support": origin_support,
        "scientific_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "producer_solver_rerun_complete": False,
        "complete_execution_influence_closure": False,
        "exact_source_byte_closure": False,
        "fresh_release_replay_complete": False,
    }


def main():
    """Run the downstream regression with the fixed historical fixtures."""
    return run_with_routes(
        CORE.ADAPTER_FIX._closed_r2_001_pair4_scalar_route(),
        CORE.ADAPTER_FIX._closed_a1_route())


if __name__ == "__main__":
    main()
