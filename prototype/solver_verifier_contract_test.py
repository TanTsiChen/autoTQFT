"""Focused adversarial controls for the ADR 0039 candidate contracts."""

from autotqft.completion import contract as COMPLETION
import copy
import hashlib
import json
import pickle
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
from autotqft.verification.receipt import ReceiptEvidence
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import receipt as RECEIPT
from autotqft.verification import closed_object as CLOSED
from autotqft.verification import local_batch as CHILD


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError):
        return
    raise AssertionError("invalid solver/verifier contract accepted: " + label)


def _reference(name, schema="test-artifact@v1"):
    return REFERENCE.build(
        name, schema, ("exact-bytes:" + name).encode("utf-8"))


def _request(query_kind="find_one_presentation",
             source_mode="source_blind_discovery"):
    return COMPLETION.build_request(
        query_kind=query_kind,
        target_profile="multiplicity-free-scalar-fr@v1",
        presentation_profile="complete-exact-nfr-presentation@v1",
        input_artifacts=[_reference("input-based-ring")],
        exact_coordinate_domain=_reference(
            "coordinate-domain", "exact-coordinate-domain@v1"),
        solver_route_profile="exact-polynomial-solver@v1",
        equivalence_profile="scalar-fr-equivalence@v1",
        source_mode=source_mode,
    )


def _proposal(name, origins, source_mode="source_blind_discovery"):
    return {
        "proposal_artifact": _reference(
            name, "complete-exact-nfr-presentation@v1"),
        "origin_ids": origins,
        "coordinate_closure": "solver_asserted_complete_unverified",
        "verification_state": "NOT_YET_VERIFIED",
        "source_mode": source_mode,
    }


def _certificate(kind, name):
    return {
        "certificate_kind": kind,
        "artifact": _reference(name, "exact-certificate-candidate@v1"),
        "scientific_authority": False,
    }


def mint_document_body(schema, body):
    """Hash-consistent adversarial bytes; this helper never validates a claim."""
    exact = CI.loads_exact_json(CI.canonical_json(body))
    field, prefix = {
        COMPLETION.REQUEST_SCHEMA: ("request_id", "solver-request-sha256-"),
        COMPLETION.BUNDLE_SCHEMA: ("bundle_id", "solver-proposal-bundle-sha256-"),
        RECEIPT.SCHEMA: ("receipt_id", "verification-receipt-sha256-"),
    }[schema]
    digest = hashlib.sha256(CI.canonical_bytes([
        "autotqft-scientific-execution-contract@v1", schema, exact])).hexdigest()
    return {"schema": schema, "canonicalizer": CI.CANONICALIZER,
            "digest_algorithm": CI.DIGEST_ALGORITHM,
            field: prefix + digest, "body": exact}


def _remint(document, mutation, refresh_reuse_key=False):
    body = copy.deepcopy(document["body"])
    mutation(body)
    if refresh_reuse_key and document["schema"] == RECEIPT.SCHEMA:
        body["reuse_key"] = RECEIPT.reuse_key(body)
    return mint_document_body(document["schema"], body)


def changed_kernel_evidence(execution, schema, mutation):
    """Adversarial, hash-consistent evidence; never a scientific result."""
    receipt = execution.receipt
    kernel = RECEIPT.recorded_kernel(receipt, execution.artifact_bytes, schema=schema)
    mutation(kernel)
    raw = CI.canonical_bytes(kernel)
    reference = REFERENCE.build(
        "mutated-kernel-sha256-" + hashlib.sha256(raw).hexdigest(), schema, raw)
    def change(body):
        for row in body["execution_trace"]:
            row["evidence_artifacts"] = sorted([
                reference if ref["artifact_schema"] == schema else ref
                for ref in row["evidence_artifacts"]], key=lambda ref: ref["artifact_id"])
    changed = _remint(receipt, change, refresh_reuse_key=True)
    return ReceiptEvidence(changed,
        ((key, execution.artifact_bytes(key)) for key in execution.artifact_ids),
        [(reference["artifact_id"], raw)])


def _receipt_inputs():
    subject = _reference(
        "presentation-a", "complete-exact-nfr-presentation@v1")
    runtime = _reference("runtime-v1", "runtime-contract@v1")
    implementation = _reference(
        "verifier-primary-v1", "validator-implementation@v1")
    components = [
        _reference("component-a", "validator-component@v1"),
        _reference("component-b", "validator-component@v1"),
    ]
    plan = [
        {
            "predicate_id": "contract",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": "exact-contract-and-indexing@v1",
        },
        {
            "predicate_id": "based_ring",
            "cost_class": "C1_based_ring",
            "depends_on": ["contract"],
            "proposition": "exact-based-ring-validity@v1",
        },
        {
            "predicate_id": "local_blocks",
            "cost_class": "C3_local_blocks",
            "depends_on": ["based_ring"],
            "proposition": "exact-local-f-block-validity@v1",
        },
        {
            "predicate_id": "pentagon",
            "cost_class": "C4_global_coherence",
            "depends_on": ["local_blocks"],
            "proposition": "exact-pentagon-validity@v1",
        },
    ]
    trace = [
        {
            "predicate_id": item["predicate_id"],
            "outcome": "PROVED",
            "evidence_artifacts": [_reference(
                "evidence-" + item["predicate_id"],
                "exact-predicate-evidence@v1")],
        }
        for item in plan
    ]
    return subject, runtime, implementation, components, plan, trace


def _primary_receipt():
    subject, runtime, implementation, components, plan, trace = (
        _receipt_inputs())
    return RECEIPT.build_primary(
        subject=subject,
        proposition_profile="fusion-category-pentagon@v1",
        verification_route_profile="python-exact-primary@v1",
        runtime_contract=runtime,
        implementation=implementation,
        component_closure=components,
        predicate_plan=plan,
        execution_trace=trace,
        outcome="PROVED",
    )


def direct_request_controls():
    """Every direct route keeps its quantifier/profile/parent; no dispatch occurs."""
    for route, fields in COMPLETION.DIRECT_REQUEST_FIELDS.items():
        parent = _reference("direct-parent")
        inputs = ([parent] if fields["presentation_profile"] == "complete-exact-nf-presentation@v1"
                  else [parent, _reference("direct-second-input")])
        arguments = dict(fields, solver_route_profile=route, input_artifacts=inputs,
                         exact_coordinate_domain=parent, source_mode="synthetic_regression")
        request = COMPLETION.build_request(**arguments)
        assert COMPLETION.validate_direct_request(request) == request
        mutations = dict(target_profile="other-target@v1", presentation_profile="other-presentation@v1",
                         equivalence_profile="other-equivalence@v1", solver_route_profile="unknown-route@v1",
                         query_kind="complete_partial_presentation" if fields["query_kind"] == "find_one_presentation"
                         else "find_one_presentation", exact_coordinate_domain=_reference("other-parent"),
                         input_artifacts=inputs + [_reference("extra-input")])
        for key, value in mutations.items():
            changed = COMPLETION.build_request(**{**arguments, key: value})
            rejects(lambda: COMPLETION.validate_direct_request(changed), "direct route changed " + key)
    print("direct-request controls: all supported routes and reminted quantifier/profile/parent mutations pass")


def main():
    direct_request_controls()
    # Every query kind carries a distinct, mechanically checked quantifier.
    for query_kind, expected_scope in COMPLETION.QUERY_SCOPE.items():
        request = _request(query_kind)
        assert request["body"]["scientific_scope"] == expected_scope
        assert request["body"]["verdict_authority"] is False
        assert request["body"]["product_authority"] is False
        assert request["body"]["operational_controls"][
            "diagnostic_wall_time_stop_seconds"] is None
        assert request["body"]["operational_controls"][
            "diagnostic_process_tree_memory_stop_bytes"] is None
        COMPLETION.validate_request(request)

    exact_float_controls = COMPLETION.operational_controls(
        wall_time_stop_seconds=0.1)
    exact_float_request = COMPLETION.build_request(
        query_kind="find_one_presentation",
        target_profile="multiplicity-free-scalar-fr@v1",
        presentation_profile="complete-exact-nfr-presentation@v1",
        input_artifacts=[_reference("timed-input")],
        exact_coordinate_domain=_reference("timed-domain"),
        solver_route_profile="exact-polynomial-solver@v1",
        equivalence_profile="scalar-fr-equivalence@v1",
        source_mode="synthetic_regression",
        operational_controls=exact_float_controls)
    duration = exact_float_request["body"]["operational_controls"][
        "diagnostic_wall_time_stop_seconds"]
    assert duration["numerator_seconds"] / duration["denominator"] == 0.1
    assert exact_float_request["body"]["operational_controls"][
        "scientific_scope_effect"] == "none"

    request = _request()
    rejects(
        lambda: COMPLETION.validate_request(_remint(
            request,
            lambda body: body.__setitem__(
                "scientific_scope",
                "declared_finite_solution_domain_exhaustion"))),
        "query/scope substitution")
    rejects(
        lambda: COMPLETION.validate_request(_remint(
            request,
            lambda body: body.__setitem__("verdict_authority", True))),
        "solver verdict authority")
    rejects(
        lambda: COMPLETION.validate_request(_remint(
            request,
            lambda body: body.__setitem__("product_authority", True))),
        "solver product authority")
    rejects(
        lambda: COMPLETION.validate_request(_remint(
            request,
            lambda body: body["operational_controls"].__setitem__(
                "scientific_scope_effect", "truncate_domain"))),
        "resource-selected scientific scope")
    rejects(
        lambda: COMPLETION.validate_request(_remint(
            request,
            lambda body: body["input_artifacts"][0].__setitem__(
                "path", "machine-local/output.json"))),
        "path-bearing artifact reference")

    raw_request = CI.canonical_bytes(request)
    duplicate_key = (
        b'{"schema":"scientific-solver-request@v1-candidate",' +
        raw_request[1:])
    rejects(
        lambda: COMPLETION.loads_exact_document(duplicate_key),
        "duplicate JSON key")
    float_request = raw_request.replace(
        b'"worker_count":1', b'"worker_count":1.0')
    assert float_request != raw_request
    rejects(
        lambda: COMPLETION.loads_exact_document(float_request),
        "floating-point operational value")
    rejects(
        lambda: COMPLETION.loads_exact_document(
            json.dumps(request, indent=2).encode("utf-8")),
        "noncanonical persisted bytes")
    assert COMPLETION.loads_exact_document(raw_request) == request
    for value in (None, [], True, 1, "not a document"):
        rejects(lambda: COMPLETION.document_reference(value), "nonobject request reference")
        rejects(lambda: COMPLETION.loads_exact_document(CI.canonical_bytes(value)),
                "nonobject completion document")

    # Three complete materializations become two proposals plus one exact
    # byte-duplicate origin; all remain visible without category merging.
    proposals = [
        _proposal("proposal-a", ["run-0001", "run-0003"]),
        _proposal("proposal-b", ["run-0002"]),
    ]
    resource_bundle = COMPLETION.build_bundle(
        request=request,
        execution_outcome="RESOURCE_STOPPED",
        proposals=proposals,
        certificate_candidates=[],
        resume_frontiers=[_reference(
            "frontier-a", "resumable-solver-frontier@v1")],
        raw_engine_candidates_seen=5,
        complete_presentations_materialized=3,
        all_raw_candidate_dispositions_accounted=False,
    )
    accounting = resource_bundle["body"]["materialization_accounting"]
    assert accounting["complete_presentations_materialized"] == 3
    assert accounting["distinct_complete_presentations"] == 2
    assert accounting["byte_duplicate_materializations"] == 1
    assert resource_bundle["body"]["scientific_verdict"] == "NONE"
    assert resource_bundle["body"]["proposals"][0][
        "verification_state"] == "NOT_YET_VERIFIED"
    COMPLETION.validate_bundle(resource_bundle, request)

    rejects(
        lambda: COMPLETION.validate_bundle(_remint(
            resource_bundle,
            lambda body: body["proposals"].pop()), request),
        "lost materialized sibling")
    rejects(
        lambda: COMPLETION.validate_bundle(_remint(
            resource_bundle,
            lambda body: body["proposals"][1].__setitem__(
                "proposal_artifact",
                copy.deepcopy(body["proposals"][0]["proposal_artifact"]))),
            request),
        "duplicate complete proposal identity")
    rejects(
        lambda: COMPLETION.validate_bundle(_remint(
            resource_bundle,
            lambda body: body["proposals"][1]["origin_ids"].__setitem__(
                0, "run-0001")), request),
        "one materialization origin assigned twice")
    rejects(
        lambda: COMPLETION.validate_bundle(_remint(
            resource_bundle,
            lambda body: body.__setitem__("scientific_verdict", "PROVED")),
            request),
        "solver bundle acquired a verdict")

    enumeration_request = _request(
        "enumerate_declared_finite_solution_domain")
    coverage_bundle = COMPLETION.build_bundle(
        request=enumeration_request,
        execution_outcome="COMPLETED",
        proposals=[],
        certificate_candidates=[_certificate(
            "solution_family_coverage", "coverage-certificate")],
        resume_frontiers=[],
        raw_engine_candidates_seen=0,
        complete_presentations_materialized=0,
        all_raw_candidate_dispositions_accounted=True,
    )
    assert coverage_bundle["body"]["search_exhaustion_authority"] is False
    rejects(
        lambda: COMPLETION.validate_bundle(_remint(
            coverage_bundle,
            lambda body: body["materialization_accounting"].__setitem__(
                "all_raw_candidate_dispositions_accounted", False)),
            enumeration_request),
        "coverage candidate without complete raw accounting")
    rejects(
        lambda: COMPLETION.build_bundle(
            request=request,
            execution_outcome="COMPLETED",
            proposals=[],
            certificate_candidates=[_certificate(
                "solution_family_coverage", "wrong-query-coverage")],
            resume_frontiers=[],
            raw_engine_candidates_seen=0,
            complete_presentations_materialized=0,
            all_raw_candidate_dispositions_accounted=True),
        "coverage candidate on find-one query")
    rejects(
        lambda: COMPLETION.build_bundle(
            request=request,
            execution_outcome="COMPLETED",
            proposals=[],
            certificate_candidates=[_certificate(
                "equivalence_quotient", "wrong-query-quotient")],
            resume_frontiers=[],
            raw_engine_candidates_seen=0,
            complete_presentations_materialized=0,
            all_raw_candidate_dispositions_accounted=True),
        "quotient candidate on find-one query")

    empty_request = _request("propose_empty_domain_certificate")
    empty_bundle = COMPLETION.build_bundle(
        request=empty_request,
        execution_outcome="COMPLETED",
        proposals=[],
        certificate_candidates=[_certificate(
            "empty_locus", "empty-locus-certificate")],
        resume_frontiers=[],
        raw_engine_candidates_seen=0,
        complete_presentations_materialized=0,
        all_raw_candidate_dispositions_accounted=True,
    )
    COMPLETION.validate_bundle(empty_bundle, empty_request)
    rejects(
        lambda: COMPLETION.validate_bundle(_remint(
            empty_bundle,
            lambda body: body["proposals"].append(_proposal(
                "proposal-c", ["run-0004"]))), empty_request),
        "empty-locus candidate accompanied by a complete proposal")

    # A one-object verifier proves exactly one closed predicate plan. It may
    # stop on an exact counterexample but cannot solve, enumerate, or cross
    # into equivalence/set/state work.
    primary = _primary_receipt()
    RECEIPT.validate_scoped(primary)
    assert not hasattr(RECEIPT, "build_verification_receipt")
    assert not hasattr(RECEIPT, "build_scoped")
    assert RECEIPT.validate(primary) == primary
    fresh_historical = _remint(
        primary, lambda body: body.__setitem__("fresh_process", True), True)
    assert RECEIPT.validate_scoped(fresh_historical) == fresh_historical
    for reader, value in ((RECEIPT.document_reference, fresh_historical),
                          (RECEIPT.loads_exact_document, CI.canonical_bytes(fresh_historical))):
        rejects(lambda: reader(value), "historical scope entered the primary-only default")
        assert reader(value, primary_only=False)
        for invalid in (None, 0, "false"):
            rejects(lambda: reader(value, primary_only=invalid), "nonboolean receipt scope")
    rejects(lambda: RECEIPT.validate(fresh_historical),
            "generic receipt consolidation broadened the primary-only receiver")
    assert primary["body"]["outcome"] == "PROVED"
    assert primary["body"]["solver_invoked"] is False
    assert primary["body"]["product_authority"] is False

    rejects(
        lambda: RECEIPT.validate_scoped(_remint(
            primary,
            lambda body: body.__setitem__("solver_invoked", True))),
        "single-object verifier invoked a solver")
    rejects(
        lambda: RECEIPT.validate_scoped(_remint(
            primary,
            lambda body: body["predicate_plan"].__setitem__(
                1, {
                    "predicate_id": "global_first",
                    "cost_class": "C4_global_coherence",
                    "depends_on": ["contract"],
                    "proposition": "exact-pentagon-validity@v1",
                }))),
        "expensive predicate before cheaper prerequisites")
    rejects(
        lambda: RECEIPT.validate_scoped(_remint(
            primary,
            lambda body: body["execution_trace"].pop())),
        "positive receipt with a partial execution trace")
    rejects(
        lambda: RECEIPT.validate_scoped(_remint(
            primary,
            lambda body: body["execution_trace"][1].__setitem__(
                "predicate_id", "pentagon"))),
        "trace skipped a cheap exact predicate")
    rejects(
        lambda: RECEIPT.validate_scoped(_remint(
            primary,
            lambda body: body["predicate_plan"].append({
                "predicate_id": "quotient",
                "cost_class": "C7_identity_equivalence",
                "depends_on": ["pentagon"],
                "proposition": "exact-category-equivalence@v1",
            }))),
        "single-object verifier crossed into equivalence")
    rejects(
        lambda: RECEIPT.validate_scoped(_remint(
            primary,
            lambda body: body["subject"].__setitem__(
                "path", "machine-local/presentation.json"))),
        "receipt persisted a locator")
    rejects(
        lambda: RECEIPT.validate_scoped(_remint(
            primary,
            lambda body: body.__setitem__(
                "reuse_collision_policy", "sha256_address_is_equality"))),
        "hash address promoted to exact byte equality")

    # A closed child may consume an already proved lower-rung parent and run
    # only its additional exact predicate.  This dependency is explicit and
    # is never presented as either a new primary proof or an independent
    # implementation.
    child_plan = [
        {
            "predicate_id": "parent_binding",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": "exact-child-to-parent-coordinate-binding@v1",
        },
        {
            "predicate_id": "hexagon",
            "cost_class": "C5_child_profile",
            "depends_on": ["parent_binding"],
            "proposition": "exact-braided-child-validity@v1",
        },
    ]
    child_trace = [
        {
            "predicate_id": item["predicate_id"],
            "outcome": "PROVED",
            "evidence_artifacts": [_reference(
                "child-" + item["predicate_id"],
                "exact-child-evidence@v1")],
        }
        for item in child_plan
    ]
    child = RECEIPT.build_dependent_object_receipt(
        subject=_reference(
            "presentation-a-r-child",
            "complete-exact-nfr-presentation@v1"),
        proposition_profile="braided-fusion-category-validity@v1",
        verification_route_profile="exact-parent-dependent-hexagon@v1",
        runtime_contract=primary["body"]["runtime_contract"],
        implementation=_reference(
            "verifier-dependent-child-v1", "validator-implementation@v1"),
        component_closure=primary["body"]["component_closure"],
        parent_receipt_ids=[primary["receipt_id"]],
        predicate_plan=child_plan,
        execution_trace=child_trace,
        outcome="PROVED",
        fresh_process=True)
    RECEIPT.validate_scoped(child)
    assert child["body"]["verifier_role"] == "dependent_exact"
    assert child["body"]["parent_receipt_ids"] == [primary["receipt_id"]]
    assert child["body"]["independent_from_parent"] is False
    assert child["body"]["parent_implementation_ids"] == []
    rejects(
        lambda: RECEIPT.build_dependent_object_receipt(
            subject=child["body"]["subject"],
            proposition_profile=child["body"]["proposition_profile"],
            verification_route_profile=child["body"][
                "verification_route_profile"],
            runtime_contract=child["body"]["runtime_contract"],
            implementation=child["body"]["implementation"],
            component_closure=child["body"]["component_closure"],
            parent_receipt_ids=[],
            predicate_plan=child_plan,
            execution_trace=child_trace,
            outcome="PROVED"),
        "dependent child without a parent receipt")
    rejects(
        lambda: RECEIPT.validate_scoped(_remint(
            child,
            lambda body: body.__setitem__(
                "independent_from_parent", True),
            refresh_reuse_key=True)),
        "dependent child masquerading as independent evidence")

    # A scoped exact counterexample is terminal without running later work.
    disproved = _remint(
        primary,
        lambda body: (
            body.__setitem__("outcome", "DISPROVED"),
            body.__setitem__("execution_trace", [
                copy.deepcopy(body["execution_trace"][0]),
                {
                    "predicate_id": "based_ring",
                    "outcome": "DISPROVED",
                    "evidence_artifacts": [_reference(
                        "based-ring-counterexample",
                        "exact-counterexample@v1")],
                },
            ])),
        refresh_reuse_key=True)
    RECEIPT.validate_scoped(disproved)
    rejects(
        lambda: RECEIPT.validate_scoped(_remint(
            disproved,
            lambda body: body["execution_trace"].append({
                "predicate_id": "local_blocks",
                "outcome": "PROVED",
                "evidence_artifacts": [_reference(
                    "post-refutation-work", "exact-evidence@v1")],
            }))),
        "execution continued after exact refutation")

    # Byte/schema failure and missing coordinates are input dispositions, not
    # theorem-level refutations of the requested categorical proposition and
    # not operationally unresolved work.
    for input_outcome in ("INPUT_INVALID", "INPUT_INCOMPLETE"):
        input_disposition = _remint(
            primary,
            lambda body, terminal=input_outcome: (
                body.__setitem__("outcome", terminal),
                body.__setitem__("execution_trace", [{
                    "predicate_id": "contract",
                    "outcome": terminal,
                    "evidence_artifacts": [_reference(
                        "input-disposition-" + terminal.lower(),
                        "exact-input-disposition@v1")],
                }])),
            refresh_reuse_key=True)
        RECEIPT.validate_scoped(input_disposition)

    # Independent evidence must name a different implementation and a bound
    # primary receipt. A repeated implementation cannot masquerade as E3.
    subject, runtime, primary_impl, components, plan, trace = _receipt_inputs()
    independent_impl = _reference(
        "verifier-independent-v1", "validator-implementation@v1")
    independent = RECEIPT.build_independent_object_receipt(
        subject=subject,
        proposition_profile="fusion-category-pentagon@v1",
        verification_route_profile="julia-exact-independent@v1",
        runtime_contract=runtime,
        implementation=independent_impl,
        component_closure=components,
        primary_receipt_id=primary["receipt_id"],
        primary_implementation_id=primary_impl["artifact_id"],
        predicate_plan=plan,
        execution_trace=trace,
        outcome="PROVED",
    )
    assert independent["body"]["fresh_process"] is True
    RECEIPT.validate_scoped(independent)
    rejects(
        lambda: RECEIPT.validate_scoped(_remint(
            independent,
            lambda body: body.__setitem__("fresh_process", False),
            refresh_reuse_key=True)),
        "independent replay was not fresh-process")
    rejects(
        lambda: RECEIPT.build_independent_object_receipt(
            subject=subject,
            proposition_profile="fusion-category-pentagon@v1",
            verification_route_profile="repeated-python-route@v1",
            runtime_contract=runtime,
            implementation=primary_impl,
            component_closure=components,
            primary_receipt_id=primary["receipt_id"],
            primary_implementation_id=primary_impl["artifact_id"],
            predicate_plan=plan,
            execution_trace=trace,
            outcome="PROVED"),
        "same implementation counted as independent")

    assurance_plan = [
        {
            "predicate_id": "contract",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": "exact-assurance-contract@v1",
        },
        {
            "predicate_id": "independent_agreement",
            "cost_class": "C6_independent_replay",
            "depends_on": ["contract"],
            "proposition": "exact-independent-agreement@v1",
        },
    ]
    assurance_trace = [
        {
            "predicate_id": item["predicate_id"],
            "outcome": "PROVED",
            "evidence_artifacts": [_reference(
                "assurance-" + item["predicate_id"],
                "exact-assurance-evidence@v1")],
        }
        for item in assurance_plan
    ]
    assurance = RECEIPT.build_assurance_composite_receipt(
        subject=subject,
        proposition_profile="fusion-category-pentagon-assurance@v1",
        verification_route_profile="e3-composite@v1",
        runtime_contract=runtime,
        implementation=_reference(
            "assurance-composer-v1", "validator-implementation@v1"),
        component_closure=components,
        parent_receipt_ids=sorted([
            primary["receipt_id"], independent["receipt_id"]]),
        parent_implementation_ids=sorted([
            primary_impl["artifact_id"], independent_impl["artifact_id"]]),
        predicate_plan=assurance_plan,
        execution_trace=assurance_trace,
        outcome="PROVED",
    )
    RECEIPT.validate_scoped(assurance)
    rejects(
        lambda: RECEIPT.build_assurance_composite_receipt(
            subject=subject,
            proposition_profile="fusion-category-pentagon-assurance@v1",
            verification_route_profile="invalid-e3-composite@v1",
            runtime_contract=runtime,
            implementation=_reference(
                "invalid-assurance-composer-v1",
                "validator-implementation@v1"),
            component_closure=components,
            parent_receipt_ids=sorted([
                primary["receipt_id"], independent["receipt_id"]]),
            parent_implementation_ids=sorted([
                primary_impl["artifact_id"],
                independent_impl["artifact_id"]]),
            predicate_plan=[
                assurance_plan[0],
                {
                    "predicate_id": "replayed_pentagon",
                    "cost_class": "C4_global_coherence",
                    "depends_on": ["contract"],
                    "proposition": "exact-pentagon-validity@v1",
                },
                assurance_plan[1],
            ],
            execution_trace=[
                assurance_trace[0],
                {
                    "predicate_id": "replayed_pentagon",
                    "outcome": "PROVED",
                    "evidence_artifacts": [_reference(
                        "invalid-assurance-pentagon",
                        "exact-assurance-evidence@v1")],
                },
                assurance_trace[1],
            ],
            outcome="PROVED"),
        "assurance composer reran category algebra")

    # Set and equivalence certifiers are separate entrypoints.  A family
    # coverage proof does not acquire pairwise-equivalence authority, while a
    # global quotient must contain both the C7 relation replay and the C8
    # whole-family closure.
    def positive_trace(local_plan, prefix):
        return [
            {
                "predicate_id": item["predicate_id"],
                "outcome": "PROVED",
                "evidence_artifacts": [_reference(
                    prefix + "-" + item["predicate_id"],
                    "exact-certificate-evidence@v1")],
            }
            for item in local_plan
        ]

    family_plan = [
        {
            "predicate_id": "contract",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": "exact-frozen-family-contract@v1",
        },
        {
            "predicate_id": "family_coverage",
            "cost_class": "C8_set_claims",
            "depends_on": ["contract"],
            "proposition": "exact-declared-family-coverage@v1",
        },
    ]
    family = RECEIPT.build_set_certificate_receipt(
        verification_scope="declared_solution_family",
        subject=_reference("frozen-family", "exact-family-manifest@v1"),
        proposition_profile="declared-family-coverage@v1",
        verification_route_profile="exact-family-replay@v1",
        runtime_contract=runtime,
        implementation=_reference(
            "family-certifier-v1", "validator-implementation@v1"),
        component_closure=components,
        parent_receipt_ids=[primary["receipt_id"]],
        predicate_plan=family_plan,
        execution_trace=positive_trace(family_plan, "family"),
        outcome="PROVED")
    RECEIPT.validate_scoped(family)
    # One frozen byte container replaces profile-specific copies, not any
    # proposition or proof check. Returned dictionaries are detached; nothing
    # may mutate a stored receipt or hide a collision, even for empty bytes.
    evidence = ReceiptEvidence(family, [("binary", b"\x00\xff")],
        [("binary", b"\x00\xff"), ("empty", b"")])
    assert evidence.receipt == family
    assert evidence.artifact_ids == tuple(sorted([
        family["receipt_id"], "binary", "empty"]))
    assert evidence.artifact_bytes("binary") == b"\x00\xff"
    detached = evidence.receipt
    detached["body"]["outcome"] = "UNRESOLVED"
    assert evidence.receipt == family
    # All container profiles freeze one fully checked receipt. Ordinary reads
    # neither revalidate/hash it nor share a mutable caller dictionary/store.
    primary_raw = CI.canonical_bytes(primary)
    original_store = {"binary": b"original"}
    closed = CLOSED.ClosedObjectExecution(primary_raw, original_store)
    original_store["binary"] = b"changed"
    assert closed.artifact_bytes("binary") == b"original"
    child_store = {"binary": b"child"}
    dependent = CHILD.BraidedChildExecution(CI.canonical_bytes(child), child_store)
    child_store["binary"] = b"changed"
    assert dependent.artifact_bytes("binary") == b"child"
    rejects(lambda: CHILD.BraidedChildExecution(primary_raw, {}),
            "dependent container accepted a primary receipt")
    rejects(lambda: CLOSED.ClosedObjectExecution(CI.canonical_bytes(child), {}),
            "primary container accepted a dependent receipt")
    rejects(lambda: CLOSED.ClosedObjectExecution(CI.canonical_bytes(family), {}),
            "primary container accepted a set receipt")
    rejects(lambda: ReceiptEvidence(primary_raw + b"\n"),
            "container accepted noncanonical stored receipt bytes")
    rejects(lambda: ReceiptEvidence(_remint(primary,
        lambda body: body.__setitem__("solver_invoked", True))),
        "container accepted invalid receipt semantics")
    with patch.object(RECEIPT, "validate_scoped", side_effect=AssertionError("revalidated frozen receipt")), \
            patch.object(RECEIPT, "_document_digest", side_effect=AssertionError("rehashed frozen receipt")):
        for container, expected in ((evidence, family), (closed, primary), (dependent, child)):
            assert container.receipt == expected
            changed = container.receipt
            changed["body"]["outcome"] = "UNRESOLVED"
            assert container.receipt == expected
            assert container.artifact_bytes(expected["receipt_id"]) == CI.canonical_bytes(expected)
    for container in (evidence, closed, dependent):
        for mutate in (
                lambda: setattr(container, "_receipt_raw", b"changed"),
                lambda: container._artifact_bytes.__setitem__("binary", b"changed")):
            try:
                mutate()
            except (AttributeError, TypeError):
                pass
            else:
                raise AssertionError("receipt container retained mutable state")
    for entries in (
            [("empty", b""), ("empty", b"different")],
            [(family["receipt_id"], b"different")],
            [("binary", bytearray(b"mutable"))], [("", b"bytes")]):
        rejects(lambda: ReceiptEvidence(family, entries), "unfrozen or colliding evidence")
    rejects(lambda: evidence.artifact_bytes("absent"), "absent evidence")
    for action in (lambda: copy.copy(evidence), lambda: copy.deepcopy(evidence),
            lambda: pickle.dumps(evidence)):
        try:
            action()
        except TypeError:
            pass
        else:
            raise AssertionError("receipt evidence escaped its process-local boundary")

    kernel_schema = "test-family-kernel@v1"
    kernel = {"schema": kernel_schema, "outcome": "PROVED"}
    raw = CI.canonical_bytes(kernel)
    ref = REFERENCE.build("test-family-kernel", kernel_schema, raw)
    recorded = _remint(family, lambda body:
        body["execution_trace"][-1]["evidence_artifacts"].append(ref))
    joined = ReceiptEvidence(recorded, [(ref["artifact_id"], raw)])
    assert RECEIPT.recorded_kernel(recorded, joined.artifact_bytes, schema=kernel_schema) == kernel
    wrong = changed_kernel_evidence(joined, kernel_schema,
        lambda value: value.update(outcome="UNRESOLVED"))
    rejects(lambda: RECEIPT.recorded_kernel(wrong.receipt, wrong.artifact_bytes,
        schema=kernel_schema), "a positive receipt hiding an unresolved kernel")
    rejects(lambda: RECEIPT.recorded_kernel(family, evidence.artifact_bytes,
        schema=kernel_schema), "missing selected kernel")
    rejects(lambda: RECEIPT.recorded_kernel(recorded, lambda _: b"{}",
        schema=kernel_schema), "changed kernel bytes")
    rejects(
        lambda: RECEIPT.build_set_certificate_receipt(
            verification_scope="exact_presentation_pair",
            subject=_reference("wrong-set-subject"),
            proposition_profile="wrong-set-scope@v1",
            verification_route_profile="wrong-set-route@v1",
            runtime_contract=runtime,
            implementation=_reference("wrong-set-implementation"),
            component_closure=components,
            parent_receipt_ids=sorted([
                primary["receipt_id"], independent["receipt_id"]]),
            predicate_plan=family_plan,
            execution_trace=positive_trace(family_plan, "wrong-set"),
            outcome="PROVED"),
        "set entrypoint accepted an equivalence scope")

    pair_plan = [
        {
            "predicate_id": "contract",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": "exact-pair-contract@v1",
        },
        {
            "predicate_id": "pair_equivalence",
            "cost_class": "C7_identity_equivalence",
            "depends_on": ["contract"],
            "proposition": "exact-presentation-equivalence@v1",
        },
    ]
    pair_parents = sorted([
        primary["receipt_id"], independent["receipt_id"]])
    pair = RECEIPT.build_equivalence_certificate_receipt(
        verification_scope="exact_presentation_pair",
        subject=_reference("frozen-pair", "exact-pair-manifest@v1"),
        proposition_profile="exact-presentation-equivalence@v1",
        verification_route_profile="exact-pair-replay@v1",
        runtime_contract=runtime,
        implementation=_reference(
            "pair-certifier-v1", "validator-implementation@v1"),
        component_closure=components,
        parent_receipt_ids=pair_parents,
        predicate_plan=pair_plan,
        execution_trace=positive_trace(pair_plan, "pair"),
        outcome="PROVED")
    RECEIPT.validate_scoped(pair)
    rejects(
        lambda: RECEIPT.build_equivalence_certificate_receipt(
            verification_scope="exact_presentation_pair",
            subject=_reference("three-member-pair", "exact-pair-manifest@v1"),
            proposition_profile="exact-presentation-equivalence@v1",
            verification_route_profile="exact-pair-replay@v1",
            runtime_contract=runtime,
            implementation=_reference("three-member-pair-certifier"),
            component_closure=components,
            parent_receipt_ids=pair_parents + [family["receipt_id"]],
            predicate_plan=pair_plan,
            execution_trace=positive_trace(pair_plan, "three-pair"),
            outcome="PROVED"),
        "pair equivalence did not bind exactly two parents")

    quotient_plan = pair_plan + [
        {
            "predicate_id": "global_quotient",
            "cost_class": "C8_set_claims",
            "depends_on": ["pair_equivalence"],
            "proposition": "exact-global-presentation-quotient@v1",
        },
    ]
    quotient = RECEIPT.build_equivalence_certificate_receipt(
        verification_scope="global_presentation_quotient",
        subject=_reference(
            "frozen-quotient-family", "exact-family-manifest@v1"),
        proposition_profile="global-presentation-quotient@v1",
        verification_route_profile="exact-global-quotient-replay@v1",
        runtime_contract=runtime,
        implementation=_reference(
            "quotient-certifier-v1", "validator-implementation@v1"),
        component_closure=components,
        parent_receipt_ids=pair_parents,
        predicate_plan=quotient_plan,
        execution_trace=positive_trace(quotient_plan, "quotient"),
        outcome="PROVED")
    RECEIPT.validate_scoped(quotient)
    rejects(
        lambda: RECEIPT.build_equivalence_certificate_receipt(
            verification_scope="global_presentation_quotient",
            subject=_reference(
                "quotient-without-relation", "exact-family-manifest@v1"),
            proposition_profile="global-presentation-quotient@v1",
            verification_route_profile="invalid-global-quotient@v1",
            runtime_contract=runtime,
            implementation=_reference("invalid-quotient-certifier"),
            component_closure=components,
            parent_receipt_ids=pair_parents,
            predicate_plan=family_plan,
            execution_trace=positive_trace(family_plan, "no-relation"),
            outcome="PROVED"),
        "global quotient omitted C7 exact equivalence replay")
    rejects(
        lambda: RECEIPT.build_equivalence_certificate_receipt(
            verification_scope="declared_solution_family",
            subject=_reference("wrong-equivalence-subject"),
            proposition_profile="wrong-equivalence-scope@v1",
            verification_route_profile="wrong-equivalence-route@v1",
            runtime_contract=runtime,
            implementation=_reference("wrong-equivalence-implementation"),
            component_closure=components,
            parent_receipt_ids=[primary["receipt_id"]],
            predicate_plan=family_plan,
            execution_trace=positive_trace(family_plan, "wrong-equivalence"),
            outcome="PROVED"),
        "equivalence entrypoint accepted a set scope")

    state_plan = [
        {
            "predicate_id": "contract",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": "exact-state-contract@v1",
        },
        {
            "predicate_id": "replayed_based_ring",
            "cost_class": "C1_based_ring",
            "depends_on": ["contract"],
            "proposition": "exact-based-ring-validity@v1",
        },
        {
            "predicate_id": "state_accounting",
            "cost_class": "C9_state_release",
            "depends_on": ["replayed_based_ring"],
            "proposition": "exact-receipt-state-accounting@v1",
        },
    ]
    rejects(
        lambda: RECEIPT.build_state_accounting_receipt(
            subject=_reference("receipt-set", "receipt-set@v1"),
            proposition_profile="receipt-state-accounting@v1",
            verification_route_profile="state-fold@v1",
            runtime_contract=runtime,
            implementation=_reference(
                "state-engine-v1", "state-implementation@v1"),
            component_closure=components,
            parent_receipt_ids=[primary["receipt_id"]],
            predicate_plan=state_plan,
            execution_trace=[
                {
                    "predicate_id": item["predicate_id"],
                    "outcome": "PROVED",
                    "evidence_artifacts": [_reference(
                        "state-evidence-" + item["predicate_id"],
                        "exact-state-evidence@v1")],
                }
                for item in state_plan
            ],
            outcome="PROVED"),
        "state layer reran category algebra")

    # Full-binding reuse is stable under exact identity and invalidated by a
    # changed subject, implementation, plan, route, runtime, or assurance path.
    assert RECEIPT.reuse_key(primary["body"]) == primary[
        "body"]["reuse_key"]
    rejects(
        lambda: RECEIPT.validate_scoped(_remint(
            primary,
            lambda body: body.__setitem__(
                "verification_route_profile", "changed-route@v1"))),
        "stale partial-key verification reuse")

    print(
        "solver_verifier_contract_test: four explicit solver quantifiers, "
        "lossless complete-presentation accounting, path-free no-authority "
        "proposal bundles, separate closed-object/set/equivalence entrypoints, "
        "C7-before-C8 global quotient closure, cheap-exact scoped refutation, "
        "full-binding reuse, and fresh true-independent replay controls passed")


if __name__ == "__main__":
    main()
