"""Focused adversarial controls for the ADR 0039 candidate contracts."""

from autotqft.completion import contract as COMPLETION
import copy
import hashlib
import json
import os
import pickle
from pathlib import Path
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
from autotqft.verification.receipt import ReceiptEvidence
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import receipt as RECEIPT
from autotqft.verification import closed_object as CLOSED
from autotqft.verification import environment as ENVIRONMENT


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


def _proposal(name, origins):
    return {
        "proposal_artifact": _reference(
            name, "complete-exact-nfr-presentation@v1"),
        "origin_ids": origins,
    }


def _certificate(kind, name):
    return {
        "certificate_kind": kind,
        "artifact": _reference(name, "exact-certificate-candidate@v1"),
    }


def mint_document_body(schema, body):
    """Adversarial data; only retained proof receipts have an inner identity."""
    exact = CI.loads_exact_json(CI.canonical_json(body))
    if schema in (COMPLETION.REQUEST_SCHEMA, COMPLETION.BUNDLE_SCHEMA):
        return {"schema": schema, **exact}
    field, prefix = {
        RECEIPT.SCHEMA: ("receipt_id", "verification-receipt-sha256-"),
    }[schema]
    digest = hashlib.sha256(CI.canonical_bytes([
        "autotqft-scientific-execution-contract@v1", schema, exact])).hexdigest()
    return {"schema": schema, "canonicalizer": CI.CANONICALIZER,
            "digest_algorithm": CI.DIGEST_ALGORITHM,
            field: prefix + digest, "body": exact}


def _remint(document, mutation):
    body = copy.deepcopy(document if document["schema"] in (
        COMPLETION.REQUEST_SCHEMA, COMPLETION.BUNDLE_SCHEMA) else document["body"])
    mutation(body)
    return mint_document_body(document["schema"], body)


def _reject_changes(document, validator, changes, *dependencies):
    """Run each named semantic mutation against the real validator."""
    for label, mutation in changes:
        rejects(lambda: validator(_remint(document, mutation), *dependencies), label)


def _predicate_chain(rows):
    return [{"predicate_id": name, "cost_class": cost,
             "depends_on": [] if index == 0 else [rows[index - 1][0]],
             "proposition": proposition}
            for index, (name, cost, proposition) in enumerate(rows)]


def _positive_trace(plan, prefix, schema="exact-certificate-evidence@v1"):
    return [{"predicate_id": row["predicate_id"], "outcome": "PROVED",
             "evidence_artifacts": [_reference(prefix + row["predicate_id"], schema)]}
            for row in plan]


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
    changed = _remint(receipt, change)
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
    plan = _predicate_chain([
        ("contract", "C0_contract_bytes", "exact-contract-and-indexing@v1"),
        ("based_ring", "C1_based_ring", "exact-based-ring-validity@v1"),
        ("local_blocks", "C3_local_blocks", "exact-local-f-block-validity@v1"),
        ("pentagon", "C4_global_coherence", "exact-pentagon-validity@v1"),
    ])
    trace = _positive_trace(plan, "evidence-", "exact-predicate-evidence@v1")
    return subject, runtime, implementation, components, plan, trace


def _primary_receipt():
    subject, runtime, implementation, components, plan, trace = (
        _receipt_inputs())
    # Schema-only input for adversarial reader controls; no category proof.
    return RECEIPT._build(
        verifier_role="primary_exact", verification_scope="one_closed_presentation",
        parent_receipt_ids=[], subject=subject,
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
        inputs = [parent]  # Completion takes mathematical data, not a verifier proof.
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


def environment_controls():
    forbidden = (ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT |
                 ENVIRONMENT.PRIOR_PRODUCT_ENVIRONMENT |
                 ENVIRONMENT.THEORY_CONTROL_ENVIRONMENT)
    supplied = dict.fromkeys(forbidden, "must-not-reach-verifier")
    retained = {"PATH": "runtime-path", "JULIA_BIN": "runtime-julia",
                "JULIA_VERIFY_PROJECT": "runtime-project", "JULIA_NUM_THREADS": "1",
                "AUTOTQFT_REPLAY_DEBUG": "1", "AUTOTQFT_IDENTITY_WALL_SECONDS": "17",
                "AUTOTQFT_EXECUTION_THREADS": "1"}
    supplied.update(retained)
    original = supplied.copy()
    with patch("builtins.open", side_effect=AssertionError("environment isolation opened a file")), \
            patch.object(Path, "read_bytes", side_effect=AssertionError("environment isolation read bytes")):
        assert ENVIRONMENT.scrub_source_blind(supplied) == retained
        with patch.dict(os.environ, supplied, clear=True):
            assert ENVIRONMENT.scrub_source_blind() == retained
            assert dict(os.environ) == supplied
        # Concrete regressions independent of the list used to make the input.
        assert ENVIRONMENT.scrub_source_blind({
            "KB_DIR": "prior-result", "ANYONWIKI_DIR": "external-input",
            "AUTOTQFT_C4_CANDIDATE_WINDOW": "1", "AUTOTQFT_PENTAGON_ENGINE": "proposer",
            "AUTOTQFT_PRESOLVE_UNITS": "1", "AUTOTQFT_REPLAY_DEBUG": "1",
        }) == {"AUTOTQFT_REPLAY_DEBUG": "1"}
    assert supplied == original
    print("environment controls: source/prior-product/search inputs isolated; runtime and diagnostics retained")


def main():
    environment_controls()
    direct_request_controls()
    # Every query kind carries a distinct, mechanically checked quantifier.
    for query_kind in COMPLETION.QUERY_SCOPE:
        request = _request(query_kind)
        assert request["query_kind"] == query_kind
        assert not {"body", "request_id", "scientific_scope", "verdict_authority", "product_authority"} & request.keys()
        assert request["operational_controls"][
            "diagnostic_wall_time_stop_seconds"] is None
        assert request["operational_controls"][
            "diagnostic_process_tree_memory_stop_bytes"] is None
        with patch.object(hashlib, "sha256", side_effect=AssertionError("request validation computed a hash")):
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
    duration = exact_float_request["operational_controls"][
        "diagnostic_wall_time_stop_seconds"]
    assert duration["numerator_seconds"] / duration["denominator"] == 0.1
    assert set(exact_float_request["operational_controls"]) == {
        "diagnostic_wall_time_stop_seconds", "diagnostic_process_tree_memory_stop_bytes", "worker_count"}

    request = _request()
    _reject_changes(request, COMPLETION.validate_request, [
        ("query/scope substitution", lambda body: body.__setitem__(
            "scientific_scope", "declared_finite_solution_domain_exhaustion")),
        ("solver verdict authority", lambda body: body.__setitem__("verdict_authority", True)),
        ("solver product authority", lambda body: body.__setitem__("product_authority", True)),
        ("resource-selected scientific scope", lambda body: body["operational_controls"].__setitem__(
            "scientific_scope_effect", "truncate_domain")),
        ("path-bearing artifact reference", lambda body: body["input_artifacts"][0].__setitem__(
            "path", "machine-local/output.json")),
    ])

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
    complete_bundle_arguments = {
        "request": request, "execution_outcome": "COMPLETED",
        "proposals": [], "certificate_candidates": [], "resume_frontiers": [],
        "raw_engine_candidates_seen": 0, "complete_presentations_materialized": 0,
        "all_raw_candidate_dispositions_accounted": True,
    }
    resource_bundle = COMPLETION.build_bundle(**{
        **complete_bundle_arguments, "execution_outcome": "RESOURCE_STOPPED",
        "proposals": proposals, "raw_engine_candidates_seen": 5,
        "complete_presentations_materialized": 3,
        "all_raw_candidate_dispositions_accounted": False,
        "resume_frontiers": [_reference("frontier-a", "resumable-solver-frontier@v1")],
    })
    accounting = resource_bundle["materialization_accounting"]
    assert accounting["complete_presentations_materialized"] == 3
    assert accounting["distinct_complete_presentations"] == 2
    assert accounting["byte_duplicate_materializations"] == 1
    assert not {"body", "bundle_id", "scientific_verdict", "search_exhaustion_authority"} & resource_bundle.keys()
    assert set(resource_bundle["proposals"][0]) == {"proposal_artifact", "origin_ids"}
    COMPLETION.validate_bundle(resource_bundle, request)

    _reject_changes(resource_bundle, COMPLETION.validate_bundle, [
        ("lost materialized sibling", lambda body: body["proposals"].pop()),
        ("duplicate complete proposal identity", lambda body: body["proposals"][1].__setitem__(
            "proposal_artifact", copy.deepcopy(body["proposals"][0]["proposal_artifact"]))),
        ("one materialization origin assigned twice", lambda body:
            body["proposals"][1]["origin_ids"].__setitem__(0, "run-0001")),
        ("solver bundle acquired a verdict", lambda body: body.__setitem__("scientific_verdict", "PROVED")),
    ], request)

    enumeration_request = _request(
        "enumerate_declared_finite_solution_domain")
    coverage_bundle = COMPLETION.build_bundle(**{
        **complete_bundle_arguments, "request": enumeration_request,
        "certificate_candidates": [_certificate("solution_family_coverage", "coverage-certificate")],
    })
    assert "search_exhaustion_authority" not in coverage_bundle
    rejects(
        lambda: COMPLETION.validate_bundle(_remint(
            coverage_bundle,
            lambda body: body["materialization_accounting"].__setitem__(
                "all_raw_candidate_dispositions_accounted", False)),
            enumeration_request),
        "coverage candidate without complete raw accounting")
    rejects(
        lambda: COMPLETION.build_bundle(**{
            **complete_bundle_arguments,
            "certificate_candidates": [_certificate(
                "solution_family_coverage", "wrong-query-coverage")],
        }),
        "coverage candidate on find-one query")
    rejects(
        lambda: COMPLETION.build_bundle(**{
            **complete_bundle_arguments,
            "certificate_candidates": [_certificate(
                "equivalence_quotient", "wrong-query-quotient")],
        }),
        "quotient candidate on find-one query")

    empty_request = _request("propose_empty_domain_certificate")
    empty_bundle = COMPLETION.build_bundle(**{
        **complete_bundle_arguments, "request": empty_request,
        "certificate_candidates": [_certificate("empty_locus", "empty-locus-certificate")],
    })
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
        primary, lambda body: body.__setitem__("fresh_process", True))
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

    _reject_changes(primary, RECEIPT.validate_scoped, [
        ("single-object verifier invoked a solver", lambda body: body.__setitem__("solver_invoked", True)),
        ("expensive predicate before cheaper prerequisites", lambda body: body["predicate_plan"].__setitem__(1, {
            "predicate_id": "global_first", "cost_class": "C4_global_coherence",
            "depends_on": ["contract"], "proposition": "exact-pentagon-validity@v1",
        })),
        ("positive receipt with a partial execution trace", lambda body: body["execution_trace"].pop()),
        ("trace skipped a cheap exact predicate", lambda body: body["execution_trace"][1].__setitem__(
            "predicate_id", "pentagon")),
        ("single-object verifier crossed into equivalence", lambda body: body["predicate_plan"].append({
            "predicate_id": "quotient", "cost_class": "C7_identity_equivalence",
            "depends_on": ["pentagon"], "proposition": "exact-category-equivalence@v1",
        })),
        ("receipt persisted a locator", lambda body: body["subject"].__setitem__(
            "path", "machine-local/presentation.json")),
        ("hash address promoted to exact byte equality", lambda body: body.__setitem__(
            "reuse_collision_policy", "sha256_address_is_equality")),
    ])

    # A closed child may consume an already proved lower-rung parent and run
    # only its additional exact predicate.  This dependency is explicit and
    # is never presented as either a new primary proof or an independent
    # implementation.
    child_plan = _predicate_chain([
        ("parent_binding", "C0_contract_bytes", "exact-child-to-parent-coordinate-binding@v1"),
        ("hexagon", "C5_child_profile", "exact-braided-child-validity@v1"),
    ])
    child_trace = _positive_trace(child_plan, "child-", "exact-child-evidence@v1")
    child_arguments = {
        "subject": _reference(
            "presentation-a-r-child",
            "complete-exact-nfr-presentation@v1"),
        "proposition_profile": "braided-fusion-category-validity@v1",
        "verification_route_profile": "exact-parent-dependent-hexagon@v1",
        "runtime_contract": primary["body"]["runtime_contract"],
        "implementation": _reference(
            "verifier-dependent-child-v1", "validator-implementation@v1"),
        "component_closure": primary["body"]["component_closure"],
        "parent_receipt_ids": [primary["receipt_id"]],
        "predicate_plan": child_plan,
        "execution_trace": child_trace,
        "outcome": "PROVED",
    }
    child = RECEIPT._build(verifier_role="dependent_exact", verification_scope="one_closed_presentation",
                           **child_arguments, fresh_process=True)
    RECEIPT.validate_scoped(child)
    assert child["body"]["verifier_role"] == "dependent_exact"
    assert child["body"]["parent_receipt_ids"] == [primary["receipt_id"]]
    assert child["body"]["independent_from_parent"] is False
    assert child["body"]["parent_implementation_ids"] == []
    rejects(
        lambda: RECEIPT._build(verifier_role="dependent_exact", verification_scope="one_closed_presentation", **{
            **child_arguments,
            "parent_receipt_ids": [],
        }),
        "dependent child without a parent receipt")
    rejects(
        lambda: RECEIPT.validate_scoped(_remint(
            child,
            lambda body: body.__setitem__(
                "independent_from_parent", True))),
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
            ])))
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
                }])))
        RECEIPT.validate_scoped(input_disposition)

    # Receipt metadata cannot stand in for an independent mathematical proof.
    # The actual C6/C7 kernels have their own qualified evidence contracts.
    for field, value in (("independent_from_parent", True),
            ("parent_implementation_ids", ["different-implementation"])):
        rejects(lambda: RECEIPT.validate_scoped(_remint(primary,
            lambda body: body.__setitem__(field, value))),
            "ordinary receipt asserted independent assurance")
    _, runtime, _, components, _, _ = _receipt_inputs()

    # Set and equivalence certifiers are separate entrypoints.  A family
    # coverage proof does not acquire pairwise-equivalence authority, while a
    # global quotient must contain both the C7 relation replay and the C8
    # whole-family closure.

    family_plan = _predicate_chain([
        ("contract", "C0_contract_bytes", "exact-frozen-family-contract@v1"),
        ("family_coverage", "C8_set_claims", "exact-declared-family-coverage@v1"),
    ])
    family_arguments = {
        "verification_scope": "declared_solution_family",
        "subject": _reference("frozen-family", "exact-family-manifest@v1"),
        "proposition_profile": "declared-family-coverage@v1",
        "verification_route_profile": "exact-family-replay@v1",
        "runtime_contract": runtime,
        "implementation": _reference(
            "family-certifier-v1", "validator-implementation@v1"),
        "component_closure": components,
        "parent_receipt_ids": [primary["receipt_id"]],
        "predicate_plan": family_plan,
        "execution_trace": _positive_trace(family_plan, "family-"),
        "outcome": "PROVED",
    }
    family = RECEIPT.build_set_certificate_receipt(**family_arguments)
    RECEIPT.validate_scoped(family)
    # Envelope validation cannot demand old object receipts: coverage owners
    # separately require complete CategoryRecords and their exact denominator.
    RECEIPT.validate_scoped(RECEIPT.build_set_certificate_receipt(
        **dict(family_arguments, parent_receipt_ids=[])))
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
    dependent = CLOSED.BraidedChildExecution(CI.canonical_bytes(child), child_store)
    child_store["binary"] = b"changed"
    assert dependent.artifact_bytes("binary") == b"child"
    rejects(lambda: CLOSED.BraidedChildExecution(primary_raw, {}),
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
        with patch.object(RECEIPT.json, "loads", side_effect=AssertionError("display decoded evidence")):
            shown = repr(container)
            assert len(shown) < 256
            assert type(container).__name__ in shown
            assert f"artifacts={len(container.artifact_ids)}" in shown
            assert str(container) == shown
            assert len(repr({"evidence": container})) < 300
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
        lambda: RECEIPT.build_set_certificate_receipt(**{
            **family_arguments,
            "verification_scope": "global_presentation_quotient",
            "subject": _reference("wrong-set-subject"),
            "proposition_profile": "wrong-set-scope@v1",
            "verification_route_profile": "wrong-set-route@v1",
            "implementation": _reference("wrong-set-implementation"),
            "parent_receipt_ids": [primary["receipt_id"]],
            "execution_trace": _positive_trace(family_plan, "wrong-set-"),
        }),
        "set entrypoint accepted an equivalence scope")

    quotient_plan = _predicate_chain([
        ("contract", "C0_contract_bytes", "exact-quotient-contract@v1"),
        ("equivalence", "C7_identity_equivalence", "exact-presentation-equivalence@v1"),
        ("global_quotient", "C8_set_claims", "exact-global-presentation-quotient@v1"),
    ])
    quotient_arguments = {
        "verification_scope": "global_presentation_quotient",
        "subject": _reference("frozen-quotient-family", "exact-family-manifest@v1"),
        "proposition_profile": "global-presentation-quotient@v1",
        "verification_route_profile": "exact-global-quotient-replay@v1",
        "runtime_contract": runtime,
        "implementation": _reference(
            "quotient-certifier-v1", "validator-implementation@v1"),
        "component_closure": components,
        "parent_receipt_ids": sorted([primary["receipt_id"], family["receipt_id"]]),
        "predicate_plan": quotient_plan,
        "execution_trace": _positive_trace(quotient_plan, "quotient-"),
        "outcome": "PROVED",
    }
    quotient = RECEIPT.build_equivalence_certificate_receipt(**quotient_arguments)
    RECEIPT.validate_scoped(quotient)
    rejects(
        lambda: RECEIPT.build_equivalence_certificate_receipt(**{
            **quotient_arguments,
            "verification_scope": "global_presentation_quotient",
            "subject": _reference(
                "quotient-without-relation", "exact-family-manifest@v1"),
            "proposition_profile": "global-presentation-quotient@v1",
            "verification_route_profile": "invalid-global-quotient@v1",
            "implementation": _reference("invalid-quotient-certifier"),
            "predicate_plan": family_plan,
            "execution_trace": _positive_trace(family_plan, "no-relation-"),
        }),
        "global quotient omitted C7 exact equivalence replay")
    rejects(
        lambda: RECEIPT.build_equivalence_certificate_receipt(**{
            **quotient_arguments,
            "verification_scope": "declared_solution_family",
            "subject": _reference("wrong-equivalence-subject"),
            "proposition_profile": "wrong-equivalence-scope@v1",
            "verification_route_profile": "wrong-equivalence-route@v1",
            "implementation": _reference("wrong-equivalence-implementation"),
            "parent_receipt_ids": [primary["receipt_id"]],
            "predicate_plan": family_plan,
            "execution_trace": _positive_trace(family_plan, "wrong-equivalence-"),
        }),
        "equivalence entrypoint accepted a set scope")

    assert "reuse_key" not in primary["body"]

    print(
        "solver_verifier_contract_test: four explicit solver quantifiers, "
        "lossless complete-presentation accounting, path-free no-authority "
        "proposal bundles, separate closed-object/set/equivalence entrypoints, "
        "C7-before-C8 global quotient closure, cheap-exact scoped refutation, "
        "no unused reuse keys or metadata-only independence passed")


if __name__ == "__main__":
    main()
