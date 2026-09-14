#!/usr/bin/env python3
"""Focused positive and adversarial controls for direct normal-return replay."""

from autotqft.completion import contract as COMPLETION
import copy

from autotqft.evidence import exact_json as CI
import solver_verifier_contract as CONTRACT
import solver_verifier_normal_return_batch_archive_candidate as REPLAY
import solver_verifier_proposal_adapters as ADAPTER
import solver_verifier_proposal_bundle_v2 as BUNDLE_V2
from autotqft.completion import quantum_group as A1


def reject(action):
    try:
        action()
    except (TypeError, ValueError, KeyError):
        return
    raise AssertionError("invalid normal-return replay was accepted")


def unsupported(action):
    try:
        action()
    except REPLAY.NormalReturnReplayUnsupported:
        return
    except (TypeError, ValueError, KeyError) as exc:
        raise AssertionError(
            "unsupported invocation was not classified explicitly") from exc
    raise AssertionError("unsupported invocation was accepted")


def artifact_reference(name, profile, document):
    raw = document if isinstance(document, bytes) else CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(name, profile, raw), raw


def category_output(mode, rows, detail="focused direct return"):
    return {
        "schema": REPLAY.CATEGORY_OUTPUT_SCHEMA,
        "authority": REPLAY.CATEGORY_OUTPUT_AUTHORITY,
        "mode": mode,
        "execution_outcome": "COMPLETED",
        "detail": detail,
        "raw_engine_candidates_seen": len(rows),
        "complete_presentations": copy.deepcopy(rows),
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "empty_locus_authority": False,
        "exact_equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def n_parent():
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "NORMAL_RETURN_REPLAY_VEC_Z2",
        "cat": "normal-return-replay-parent",
        "labels": ["1", "x"],
        "unit": "1",
        "N": [
            ["1", "1", "1", 1],
            ["1", "x", "x", 1],
            ["x", "1", "x", 1],
            ["x", "x", "1", 1],
        ],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def fusion_child(parent, sign):
    child = copy.deepcopy(parent)
    child["F"] = {"x|x|x|x|1|1": {"rat": [sign, 1]}}
    return child


def braided_child(parent, sign=1):
    child = copy.deepcopy(parent)
    child["R"] = {"x|x|1": {"rat": [sign, 1]}}
    return child


def a1_primary_level_one():
    spec = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "A1-level-1-fusion-ring",
        "cat": "A1-level-1-positive-q6j-gauge",
        "labels": ["0", "1"],
        "unit": "0",
        "N": [
            ["0", "0", "0", 1],
            ["0", "1", "1", 1],
            ["1", "0", "1", 1],
            ["1", "1", "0", 1],
        ],
        "F": {"1|1|1|1|0|0": {"rat": [-1, 1]}},
        "R": {
            "1|1|0": {
                "coeffs": [1, 0, 1],
                "root_order": "real_imag_lex_exact@v1",
                "root_index": 2,
            },
        },
        "unrecognised": [],
        "multiplicity_free": True,
    }
    primary = {
        "schema": A1.PRIMARY_SCHEMA,
        "level": 1,
        "standard_zeta": {
            "coeffs": [1, 0, 0, 0, -1, 0, 0, 0, 1],
            "root_order": "real_imag_lex_exact@v1",
            "root_index": 8,
        },
        "qfactorial_index_max": 3,
        "spec": spec,
        "coverage": {
            "fusion_nonzero_row_count": 4,
            "required_all_nonunit_F_key_count": 1,
            "emitted_all_nonunit_F_key_count": 1,
            "required_all_nonunit_R_key_count": 1,
            "emitted_all_nonunit_R_key_count": 1,
        },
        "producer_checks": copy.deepcopy(A1.PRODUCER_CHECKS),
    }
    A1.validate_primary_output(primary, expected_level=1)
    return primary


def observed_assignments(proposals):
    return [
        {
            "origin_id": origin_id,
            "proposal_artifact": copy.deepcopy(
                proposal["proposal_artifact"]),
        }
        for proposal in proposals
        for origin_id in proposal["origin_ids"]
    ]


def make_case(
        request, rows, output, output_reference, output_raw, *, lane,
        retained_input_bytes, raw_candidate_accounting):
    resolved = COMPLETION.materialize_batch(
        request,
        rows,
        output["execution_outcome"] if output is not None else "COMPLETED",
        len(rows),
        "focused direct normal-return case",
        lane=lane,
        route=request["body"]["solver_route_profile"],
        source_mode=request["body"]["source_mode"],
        presentation_profile=request["body"]["presentation_profile"],
        input_artifacts=request["body"]["input_artifacts"],
        retained_input_bytes=retained_input_bytes,
        producer_artifacts=[output_reference],
        retained_producer_bytes=[(output_reference, output_raw)])
    proposals = resolved.bundle["body"]["proposals"]
    invocation = BUNDLE_V2.build_invocation(
        request, 1, BUNDLE_V2.NORMAL_RETURN,
        observed_assignments(proposals), [output_reference])
    bundle = BUNDLE_V2.build_solver_proposal_bundle(
        request,
        output["execution_outcome"] if output is not None else "COMPLETED",
        proposals, [], [], [invocation], raw_candidate_accounting)
    artifacts = {
        artifact_id: resolved.artifact_bytes(artifact_id)
        for artifact_id in resolved.artifact_ids
    }
    artifacts[request["request_id"]] = CI.canonical_bytes(request)
    artifacts[bundle["bundle_id"]] = CI.canonical_bytes(bundle)
    return {
        "request": request,
        "bundle": bundle,
        "artifacts": artifacts,
        "return_reference": output_reference,
        "return_raw": output_raw,
    }


def current_artifacts(case, request=None, bundle=None):
    request = case["request"] if request is None else request
    bundle = case["bundle"] if bundle is None else bundle
    artifacts = dict(case["artifacts"])
    artifacts[request["request_id"]] = CI.canonical_bytes(request)
    artifacts[bundle["bundle_id"]] = CI.canonical_bytes(bundle)
    return artifacts


def remint_invocation(invocation):
    invocation["invocation_id"] = BUNDLE_V2._invocation_id({
        key: value for key, value in invocation.items()
        if key != "invocation_id"
    })


def remint_bundle(bundle):
    bundle["bundle_id"] = BUNDLE_V2._bundle_id(bundle["body"])


def build_cases():
    parent = n_parent()
    parent_reference, parent_raw = artifact_reference(
        "normal-return-replay-n-parent",
        "complete-exact-n-presentation@v1", parent)
    fusion_request = COMPLETION.build_request(
        query_kind="find_one_presentation",
        target_profile="fusion-category-validity@v1",
        presentation_profile=REPLAY.FUSION_PRESENTATION_PROFILE,
        input_artifacts=[parent_reference],
        exact_coordinate_domain=parent_reference,
        solver_route_profile=REPLAY.FUSION_ROUTE,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode="synthetic_regression")
    minus = fusion_child(parent, -1)
    plus = fusion_child(parent, 1)
    fusion_rows = [
        {"origin_id": "fusion/return-1", "spec": minus},
        {"origin_id": "fusion/return-2", "spec": minus},
        {"origin_id": "fusion/return-3", "spec": plus},
    ]
    fusion_output = category_output("fusion", fusion_rows)
    ADAPTER.validate_category_output(fusion_output, "fusion", parent)
    fusion_output_raw = CI.canonical_bytes(fusion_output)
    fusion_output_reference = CONTRACT.artifact_reference(
        "category-producer-output-sha256-" +
        REPLAY._sha256(fusion_output_raw),
        REPLAY.CATEGORY_OUTPUT_SCHEMA, fusion_output_raw)
    fusion = make_case(
        fusion_request, fusion_rows, fusion_output,
        fusion_output_reference, fusion_output_raw,
        lane="category_coordinates",
        retained_input_bytes=[(parent_reference, parent_raw)],
        raw_candidate_accounting=BUNDLE_V2.raw_candidates_not_exposed())

    f_parent = minus
    f_reference, f_raw = artifact_reference(
        "normal-return-replay-f-parent",
        REPLAY.FUSION_PRESENTATION_PROFILE, f_parent)
    parent_receipt = {"fixture": "positive exact F parent receipt"}
    parent_receipt_reference, parent_receipt_raw = artifact_reference(
        "normal-return-replay-f-parent-receipt",
        CONTRACT.RECEIPT_SCHEMA, parent_receipt)
    braiding_request = COMPLETION.build_request(
        query_kind="complete_partial_presentation",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile=REPLAY.BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[f_reference, parent_receipt_reference],
        exact_coordinate_domain=f_reference,
        solver_route_profile=REPLAY.BRAIDING_ROUTE,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode="synthetic_regression")
    nfr = braided_child(f_parent)
    braiding_rows = [{"origin_id": "braiding/return-1", "spec": nfr}]
    braiding_output = category_output("braiding", braiding_rows)
    ADAPTER.validate_category_output(
        braiding_output, "braiding", f_parent)
    braiding_output_raw = CI.canonical_bytes(braiding_output)
    braiding_output_reference = CONTRACT.artifact_reference(
        "category-producer-output-sha256-" +
        REPLAY._sha256(braiding_output_raw),
        REPLAY.CATEGORY_OUTPUT_SCHEMA, braiding_output_raw)
    braiding = make_case(
        braiding_request, braiding_rows, braiding_output,
        braiding_output_reference, braiding_output_raw,
        lane="category_coordinates",
        retained_input_bytes=[
            (f_reference, f_raw),
            (parent_receipt_reference, parent_receipt_raw),
        ],
        raw_candidate_accounting=BUNDLE_V2.raw_candidates_not_exposed())

    (
        _parameter, parameter_raw, parameter_reference,
        _ruleset, ruleset_raw, ruleset_reference,
    ) = ADAPTER._symmetry_parameter_documents(1)
    a1_request = COMPLETION.build_request(
        query_kind="complete_partial_presentation",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile=REPLAY.BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[parameter_reference, ruleset_reference],
        exact_coordinate_domain=parameter_reference,
        solver_route_profile=REPLAY.A1_ROUTE,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode="synthetic_regression")
    primary = a1_primary_level_one()
    primary_raw = CI.canonical_bytes(primary)
    primary_reference = CONTRACT.artifact_reference(
        "a1-primary-output-sha256-" + REPLAY._sha256(primary_raw),
        A1.PRIMARY_SCHEMA, primary_raw)
    a1_rows = [{
        "origin_id": "a1-wzw-q6j-fr/level-0001",
        "spec": primary["spec"],
    }]
    a1 = make_case(
        a1_request, a1_rows, None, primary_reference, primary_raw,
        lane="symmetry_coordinates",
        retained_input_bytes=[
            (parameter_reference, parameter_raw),
            (ruleset_reference, ruleset_raw),
        ],
        raw_candidate_accounting=(
            BUNDLE_V2.raw_candidates_not_applicable_constructor(
                a1_request, [parameter_reference], [ruleset_reference])))
    return fusion, braiding, a1


def positive_controls(fusion, braiding, a1):
    fusion_receipt = REPLAY.replay_normal_return(
        fusion["request"], fusion["bundle"], fusion["artifacts"])
    REPLAY.validate_normal_return_replay_receipt(
        fusion_receipt, fusion["request"], fusion["bundle"], fusion["artifacts"])
    fusion_body = fusion_receipt["body"]
    assert fusion_body["route_replay"]["kind"] == (
        "DIRECT_SCALAR_FUSION_NORMAL_RETURN")
    assert fusion_body["authenticated_normal_return_presentation_count"] == 3
    assert fusion_body["distinct_proposal_count"] == 2
    assert fusion_body["byte_duplicate_materialization_count"] == 1

    braiding_receipt = REPLAY.replay_normal_return(
        braiding["request"], braiding["bundle"], braiding["artifacts"])
    assert braiding_receipt["body"]["route_replay"]["kind"] == (
        "DIRECT_SCALAR_BRAIDING_NORMAL_RETURN")
    assert braiding_receipt["body"][
        "authenticated_normal_return_presentation_count"] == 1

    a1_receipt = REPLAY.replay_normal_return(
        a1["request"], a1["bundle"], a1["artifacts"])
    a1_route = a1_receipt["body"]["route_replay"]
    assert a1_route["kind"] == (
        "A1_SINGLE_PARAMETERIZED_CONSTRUCTOR_NORMAL_RETURN")
    assert a1_route["level"] == 1
    assert a1_route[
        "single_parameterized_constructor_return_authenticated"] is True
    assert a1_route["constructor_semantics_authentication_authority"] is False
    assert a1_route["family_exhaustion_authority"] is False

    for receipt in (fusion_receipt, braiding_receipt, a1_receipt):
        body = receipt["body"]
        assert body["adapter_normal_return_batch_authenticated"] is True
        assert body[
            "adapter_normal_return_batch_retention_authenticated"] is True
        for field in (
                "arbitrary_interruption_losslessness_authority",
                "raw_cas_candidate_accounting_authority",
                "raw_candidate_disposition_authority", "coverage_authority",
                "c8_set_claim_authority", "search_exhaustion_authority",
                "family_exhaustion_authority",
                "constructor_semantics_authentication_authority",
                "equivalence_authority", "object_validity_authority",
                "verdict_authority", "identity_authority",
                "category_identity_authority", "admission_authority",
                "release_authority", "writer_authority",
                "product_authority"):
            assert body[field] is False
        assert body["scientific_verdict"] == "NONE"

    # The schema must reject every attempted authority escalation even when
    # the attacker remints the content identity.
    for field in (
            "coverage_authority", "c8_set_claim_authority",
            "family_exhaustion_authority",
            "constructor_semantics_authentication_authority",
            "verdict_authority", "object_validity_authority",
            "identity_authority", "category_identity_authority",
            "admission_authority", "release_authority",
            "writer_authority", "product_authority"):
        escalated = copy.deepcopy(fusion_receipt)
        escalated["body"][field] = True
        escalated["receipt_id"] = REPLAY._receipt_id(escalated["body"])
        reject(lambda escalated=escalated: (
            REPLAY.validate_normal_return_replay_receipt(
                escalated, fusion["request"], fusion["bundle"], fusion["artifacts"])))


def invocation_controls(fusion, braiding):
    # Removing the only invocation is invalid even under a reminted bundle.
    broken = copy.deepcopy(fusion["bundle"])
    broken["body"]["proposal_accounting"]["invocations"] = []
    remint_bundle(broken)
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], broken, current_artifacts(fusion, bundle=broken)))

    # Exchanging a byte-valid invocation from another exact request cannot be
    # repaired by reminting only the outer bundle.
    exchanged = copy.deepcopy(fusion["bundle"])
    exchanged["body"]["proposal_accounting"]["invocations"] = [
        copy.deepcopy(braiding["bundle"]["body"][
            "proposal_accounting"]["invocations"][0])]
    remint_bundle(exchanged)
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], exchanged,
        current_artifacts(fusion, bundle=exchanged)))

    # A second empty invocation is structurally representable by generic v2,
    # but this candidate explicitly refuses to flatten it.
    extra_raw = CI.canonical_bytes({"extra": "normal return"})
    extra_reference = CONTRACT.artifact_reference(
        "extra-return-artifact", "solver-return-batch@v1", extra_raw)
    multi = copy.deepcopy(fusion["bundle"])
    multi["body"]["proposal_accounting"]["invocations"].append(
        BUNDLE_V2.build_invocation(
            fusion["request"], 2, BUNDLE_V2.NORMAL_RETURN, [],
            [extra_reference]))
    remint_bundle(multi)
    BUNDLE_V2.validate_solver_proposal_bundle(multi, fusion["request"])
    artifacts = current_artifacts(fusion, bundle=multi)
    artifacts[extra_reference["artifact_id"]] = extra_raw
    unsupported(lambda: REPLAY.replay_normal_return(
        fusion["request"], multi, artifacts))

    # Splitting one returned batch's origin assignments across two invocation
    # rows is likewise representable in generic v2 and explicitly unsupported.
    assignments = observed_assignments(fusion["bundle"]["body"]["proposals"])
    split_invocations = [
        BUNDLE_V2.build_invocation(
            fusion["request"], 1, BUNDLE_V2.NORMAL_RETURN,
            assignments[:1], [fusion["return_reference"]]),
        BUNDLE_V2.build_invocation(
            fusion["request"], 2, BUNDLE_V2.NORMAL_RETURN,
            assignments[1:], [fusion["return_reference"]]),
    ]
    split = BUNDLE_V2.build_solver_proposal_bundle(
        fusion["request"], "COMPLETED",
        fusion["bundle"]["body"]["proposals"], [], [], split_invocations,
        BUNDLE_V2.raw_candidates_not_exposed())
    artifacts = current_artifacts(fusion, bundle=split)
    unsupported(lambda: REPLAY.replay_normal_return(
        fusion["request"], split, artifacts))

    # The first-positive nested shape is not one of the direct routes and may
    # not be collapsed to a synthetic single invocation.
    request = COMPLETION.build_request(
        query_kind="find_one_presentation",
        target_profile="fusion-category-validity@v1",
        presentation_profile=REPLAY.FUSION_PRESENTATION_PROFILE,
        input_artifacts=fusion["request"]["body"]["input_artifacts"],
        exact_coordinate_domain=fusion["request"]["body"][
            "exact_coordinate_domain"],
        solver_route_profile=(
            "first-positive-scalar-pentagon-with-full-ideal-fallback@v1"),
        equivalence_profile="no-equivalence-claim@v1",
        source_mode="synthetic_regression")
    return_one, raw_one = artifact_reference(
        "first-positive-pentagon-return", "solver-return-batch@v1",
        {"stage": "pentagon"})
    return_two, raw_two = artifact_reference(
        "first-positive-hexagon-return", "solver-return-batch@v1",
        {"stage": "hexagon", "selected_parent": "not-expressible-here"})
    first_positive = BUNDLE_V2.build_solver_proposal_bundle(
        request, "COMPLETED", [], [], [], [
            BUNDLE_V2.build_invocation(
                request, 1, BUNDLE_V2.NORMAL_RETURN, [], [return_one]),
            BUNDLE_V2.build_invocation(
                request, 2, BUNDLE_V2.NORMAL_RETURN, [], [return_two]),
        ], BUNDLE_V2.raw_candidates_not_exposed())
    artifacts = dict(fusion["artifacts"])
    artifacts[request["request_id"]] = CI.canonical_bytes(request)
    artifacts[first_positive["bundle_id"]] = CI.canonical_bytes(first_positive)
    artifacts[return_one["artifact_id"]] = raw_one
    artifacts[return_two["artifact_id"]] = raw_two
    unsupported(lambda: REPLAY.replay_normal_return(
        request, first_positive, artifacts))


def return_artifact_controls(fusion, braiding):
    missing = current_artifacts(fusion)
    del missing[fusion["return_reference"]["artifact_id"]]
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], fusion["bundle"], missing))

    # Two identities for one byte string cannot duplicate the direct return.
    alias = CONTRACT.artifact_reference(
        "aliased-category-return", REPLAY.CATEGORY_OUTPUT_SCHEMA,
        fusion["return_raw"])
    invocation = BUNDLE_V2.build_invocation(
        fusion["request"], 1, BUNDLE_V2.NORMAL_RETURN,
        observed_assignments(fusion["bundle"]["body"]["proposals"]),
        [fusion["return_reference"], alias])
    duplicate = BUNDLE_V2.build_solver_proposal_bundle(
        fusion["request"], "COMPLETED",
        fusion["bundle"]["body"]["proposals"], [], [], [invocation],
        BUNDLE_V2.raw_candidates_not_exposed())
    artifacts = current_artifacts(fusion, bundle=duplicate)
    artifacts[alias["artifact_id"]] = fusion["return_raw"]
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], duplicate, artifacts))

    # A caller cannot split a direct producer document into several purported
    # return artifacts.
    midpoint = len(fusion["return_raw"]) // 2
    left = CONTRACT.artifact_reference(
        "split-category-return-left", REPLAY.CATEGORY_OUTPUT_SCHEMA,
        fusion["return_raw"][:midpoint])
    right = CONTRACT.artifact_reference(
        "split-category-return-right", REPLAY.CATEGORY_OUTPUT_SCHEMA,
        fusion["return_raw"][midpoint:])
    invocation = BUNDLE_V2.build_invocation(
        fusion["request"], 1, BUNDLE_V2.NORMAL_RETURN,
        observed_assignments(fusion["bundle"]["body"]["proposals"]),
        [left, right])
    split = BUNDLE_V2.build_solver_proposal_bundle(
        fusion["request"], "COMPLETED",
        fusion["bundle"]["body"]["proposals"], [], [], [invocation],
        BUNDLE_V2.raw_candidates_not_exposed())
    artifacts = current_artifacts(fusion, bundle=split)
    artifacts[left["artifact_id"]] = fusion["return_raw"][:midpoint]
    artifacts[right["artifact_id"]] = fusion["return_raw"][midpoint:]
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], split, artifacts))

    # A byte-valid braiding producer return cannot be exchanged for the fusion
    # invocation's return artifact.
    swapped_invocation = BUNDLE_V2.build_invocation(
        fusion["request"], 1, BUNDLE_V2.NORMAL_RETURN,
        observed_assignments(fusion["bundle"]["body"]["proposals"]),
        [braiding["return_reference"]])
    swapped = BUNDLE_V2.build_solver_proposal_bundle(
        fusion["request"], "COMPLETED",
        fusion["bundle"]["body"]["proposals"], [], [],
        [swapped_invocation], BUNDLE_V2.raw_candidates_not_exposed())
    artifacts = current_artifacts(fusion, bundle=swapped)
    artifacts[braiding["return_reference"]["artifact_id"]] = (
        braiding["return_raw"])
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], swapped, artifacts))


def origin_and_proposal_controls(fusion):
    proposals = fusion["bundle"]["body"]["proposals"]
    origin_ids = [
        origin_id for proposal in proposals
        for origin_id in proposal["origin_ids"]]
    proposal_ids = [
        proposal["proposal_artifact"]["artifact_id"]
        for proposal in proposals]

    missing_origin = current_artifacts(fusion)
    del missing_origin[origin_ids[0]]
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], fusion["bundle"], missing_origin))

    missing_proposal = current_artifacts(fusion)
    del missing_proposal[proposal_ids[0]]
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], fusion["bundle"], missing_proposal))

    mutated_proposal = current_artifacts(fusion)
    mutated_proposal[proposal_ids[0]] += b" "
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], fusion["bundle"], mutated_proposal))

    exchanged = current_artifacts(fusion)
    exchanged[proposal_ids[0]], exchanged[proposal_ids[1]] = (
        exchanged[proposal_ids[1]], exchanged[proposal_ids[0]])
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], fusion["bundle"], exchanged))

    # Swap two origin-to-proposal assignments while preserving a completely
    # self-consistent generic-v2 union.  Producer replay must still recover the
    # original assignment from exact return bytes and reject the exchange.
    swapped = copy.deepcopy(fusion["bundle"])
    swapped_proposals = swapped["body"]["proposals"]
    first_origin = swapped_proposals[0]["origin_ids"][0]
    second_origin = swapped_proposals[1]["origin_ids"][0]
    swapped_proposals[0]["origin_ids"][0] = second_origin
    swapped_proposals[1]["origin_ids"][0] = first_origin
    for proposal in swapped_proposals:
        proposal["origin_ids"].sort()
    swapped["body"]["proposal_accounting"]["invocations"][0][
        "observed_presentations"] = sorted(
            observed_assignments(swapped_proposals),
            key=lambda row: (
                row["origin_id"], row["proposal_artifact"]["artifact_id"]))
    remint_invocation(
        swapped["body"]["proposal_accounting"]["invocations"][0])
    remint_bundle(swapped)
    BUNDLE_V2.validate_solver_proposal_bundle(swapped, fusion["request"])
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], swapped,
        current_artifacts(fusion, bundle=swapped)))

    # Generic v2 itself must reject splitting one byte-identical proposal into
    # two purportedly distinct proposal identities.
    split = copy.deepcopy(fusion["bundle"])
    source = split["body"]["proposals"][0]
    split_origin = source["origin_ids"].pop()
    alias_reference = copy.deepcopy(source["proposal_artifact"])
    alias_reference["artifact_id"] = "split-proposal-alias"
    alias_proposal = copy.deepcopy(source)
    alias_proposal["proposal_artifact"] = alias_reference
    alias_proposal["origin_ids"] = [split_origin]
    split["body"]["proposals"].append(alias_proposal)
    split["body"]["proposals"].sort(
        key=lambda row: row["proposal_artifact"]["artifact_id"])
    accounting = split["body"]["proposal_accounting"]
    accounting["distinct_complete_presentations"] += 1
    accounting["emitted_distinct_proposals"] += 1
    accounting["byte_duplicate_materializations"] -= 1
    accounting["invocations"][0]["observed_presentations"] = sorted(
        observed_assignments(split["body"]["proposals"]),
        key=lambda row: (
            row["origin_id"], row["proposal_artifact"]["artifact_id"]))
    remint_invocation(accounting["invocations"][0])
    remint_bundle(split)
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], split,
        current_artifacts(fusion, bundle=split)))

    # Duplicate one origin assignment; generic v2 validation must fail before
    # producer-specific authentication can be considered.
    duplicate = copy.deepcopy(fusion["bundle"])
    observed = duplicate["body"]["proposal_accounting"]["invocations"][0][
        "observed_presentations"]
    observed.append(copy.deepcopy(observed[0]))
    observed.sort(key=lambda row: (
        row["origin_id"], row["proposal_artifact"]["artifact_id"]))
    remint_invocation(
        duplicate["body"]["proposal_accounting"]["invocations"][0])
    remint_bundle(duplicate)
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], duplicate,
        current_artifacts(fusion, bundle=duplicate)))


def cross_request_control(fusion):
    original_input = fusion["request"]["body"]["input_artifacts"][0]
    input_raw = fusion["artifacts"][original_input["artifact_id"]]
    aliased_input = CONTRACT.artifact_reference(
        "cross-request-aliased-n-parent",
        original_input["artifact_schema"], input_raw)
    request = COMPLETION.build_request(
        query_kind="find_one_presentation",
        target_profile="fusion-category-validity@v1",
        presentation_profile=REPLAY.FUSION_PRESENTATION_PROFILE,
        input_artifacts=[aliased_input],
        exact_coordinate_domain=aliased_input,
        solver_route_profile=REPLAY.FUSION_ROUTE,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode="synthetic_regression")
    proposals = fusion["bundle"]["body"]["proposals"]
    invocation = BUNDLE_V2.build_invocation(
        request, 1, BUNDLE_V2.NORMAL_RETURN,
        observed_assignments(proposals), [fusion["return_reference"]])
    bundle = BUNDLE_V2.build_solver_proposal_bundle(
        request, "COMPLETED", proposals, [], [], [invocation],
        BUNDLE_V2.raw_candidates_not_exposed())
    artifacts = current_artifacts(fusion, request=request, bundle=bundle)
    artifacts[aliased_input["artifact_id"]] = input_raw
    BUNDLE_V2.validate_solver_proposal_bundle(bundle, request)
    reject(lambda: REPLAY.replay_normal_return(request, bundle, artifacts))


def a1_controls(a1):
    # Generic v2 permits an empty declared A1 return projection.  The
    # producer-specific route knows that one parameter returns exactly one
    # primary output and therefore rejects the omitted proposal.
    empty = BUNDLE_V2.build_solver_proposal_bundle(
        a1["request"], "COMPLETED", [], [], [], [
            BUNDLE_V2.build_invocation(
                a1["request"], 1, BUNDLE_V2.NORMAL_RETURN, [],
                [a1["return_reference"]]),
        ], a1["bundle"]["body"]["proposal_accounting"][
            "raw_candidate_accounting"])
    reject(lambda: REPLAY.replay_normal_return(
        a1["request"], empty, current_artifacts(a1, bundle=empty)))

    # Bind a different exact parameter to the same level-one primary output.
    parameter_reference, ruleset_reference = a1["request"]["body"][
        "input_artifacts"]
    parameter = CI.loads_exact_json(
        a1["artifacts"][parameter_reference["artifact_id"]].decode("utf-8"))
    parameter["coordinates"]["level"] = 2
    parameter_raw = CI.canonical_bytes(parameter)
    wrong_parameter_reference = CONTRACT.artifact_reference(
        "symmetry-parameter-sha256-" + REPLAY._sha256(parameter_raw),
        parameter_reference["artifact_schema"], parameter_raw)
    request = COMPLETION.build_request(
        query_kind="complete_partial_presentation",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile=REPLAY.BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[wrong_parameter_reference, ruleset_reference],
        exact_coordinate_domain=wrong_parameter_reference,
        solver_route_profile=REPLAY.A1_ROUTE,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode="synthetic_regression")
    proposals = a1["bundle"]["body"]["proposals"]
    invocation = BUNDLE_V2.build_invocation(
        request, 1, BUNDLE_V2.NORMAL_RETURN,
        observed_assignments(proposals), [a1["return_reference"]])
    bundle = BUNDLE_V2.build_solver_proposal_bundle(
        request, "COMPLETED", proposals, [], [], [invocation],
        BUNDLE_V2.raw_candidates_not_applicable_constructor(
            request, [wrong_parameter_reference], [ruleset_reference]))
    artifacts = current_artifacts(a1, request=request, bundle=bundle)
    artifacts[wrong_parameter_reference["artifact_id"]] = parameter_raw
    reject(lambda: REPLAY.replay_normal_return(request, bundle, artifacts))

    # A fully rehashed but parameter-inconsistent primary document is not an
    # authenticated A1 return.
    primary = CI.loads_exact_json(a1["return_raw"].decode("utf-8"))
    primary["level"] = 2
    primary["qfactorial_index_max"] = 5
    wrong_raw = CI.canonical_bytes(primary)
    wrong_reference = CONTRACT.artifact_reference(
        "a1-primary-output-sha256-" + REPLAY._sha256(wrong_raw),
        A1.PRIMARY_SCHEMA, wrong_raw)
    invocation = BUNDLE_V2.build_invocation(
        a1["request"], 1, BUNDLE_V2.NORMAL_RETURN,
        observed_assignments(proposals), [wrong_reference])
    bundle = BUNDLE_V2.build_solver_proposal_bundle(
        a1["request"], "COMPLETED", proposals, [], [], [invocation],
        a1["bundle"]["body"]["proposal_accounting"][
            "raw_candidate_accounting"])
    artifacts = current_artifacts(a1, bundle=bundle)
    artifacts[wrong_reference["artifact_id"]] = wrong_raw
    reject(lambda: REPLAY.replay_normal_return(
        a1["request"], bundle, artifacts))


def operational_failure_controls(fusion):
    class ExhaustedResolver:
        def __getitem__(self, _artifact_id):
            raise MemoryError("injected resolver exhaustion")

    try:
        REPLAY.replay_normal_return(
            fusion["request"], fusion["bundle"], ExhaustedResolver())
    except MemoryError:
        pass
    except Exception as exc:  # noqa: BLE001
        raise AssertionError(
            "resolver MemoryError was converted into scientific rejection") from exc
    else:
        raise AssertionError("resolver MemoryError did not propagate")


def main():
    fusion, braiding, a1 = build_cases()
    positive_controls(fusion, braiding, a1)
    invocation_controls(fusion, braiding)
    return_artifact_controls(fusion, braiding)
    origin_and_proposal_controls(fusion)
    cross_request_control(fusion)
    a1_controls(a1)
    operational_failure_controls(fusion)
    print(
        "solver_verifier_normal_return_replay_candidate_test: "
        "all controls pass")


if __name__ == "__main__":
    main()
