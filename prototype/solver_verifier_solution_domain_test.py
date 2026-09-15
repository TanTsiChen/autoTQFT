"""Adversarial controls for the supplied-family versus C8-domain boundary."""

from autotqft.completion import contract as COMPLETION
import copy
import pickle

from autotqft.evidence import exact_json as CI
import solver_verifier_contract as CONTRACT
from autotqft.verification import receipt as RECEIPT
import solver_verifier_frozen_family as FAMILY
import solver_verifier_solution_domain as DOMAIN


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("solution-domain C8 input accepted " + label)


def _reference(identity, schema, raw):
    return CONTRACT.artifact_reference(identity, schema, raw)


def _receipt(subject, suffix, outcome):
    runtime = _reference(
        "runtime-" + suffix, "runtime-contract@v1",
        b"runtime:" + suffix.encode("ascii"))
    implementation = _reference(
        "implementation-" + suffix, "validator-implementation@v1",
        b"implementation:" + suffix.encode("ascii"))
    component = _reference(
        "component-" + suffix, "validator-component@v1",
        b"component:" + suffix.encode("ascii"))
    evidence = _reference(
        "evidence-" + suffix, "exact-predicate-evidence@v1",
        b"evidence:" + suffix.encode("ascii"))
    plan = [
        {
            "predicate_id": "contract",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": "exact-contract-and-indexing@v1",
        },
        {
            "predicate_id": "fusion",
            "cost_class": "C4_global_coherence",
            "depends_on": ["contract"],
            "proposition": "exact-fusion-category-validity@v1",
        },
    ]
    trace = [{
        "predicate_id": "contract",
        "outcome": "PROVED",
        "evidence_artifacts": [evidence],
    }, {
        "predicate_id": "fusion",
        "outcome": outcome,
        "evidence_artifacts": [evidence],
    }]
    return RECEIPT.build_primary(
        subject=subject,
        proposition_profile="fusion-category-validity@v1",
        verification_route_profile="exact-synthetic-domain-control@v1",
        runtime_contract=runtime,
        implementation=implementation,
        component_closure=[component],
        predicate_plan=plan,
        execution_trace=trace,
        outcome=outcome)


def _remint(document, mutation):
    body = copy.deepcopy(document["body"])
    mutation(body)
    return {
        "schema": DOMAIN.SCHEMA,
        "canonicalizer": DOMAIN.CANONICALIZER,
        "digest_algorithm": DOMAIN.DIGEST_ALGORITHM,
        "input_id": DOMAIN._input_id(body),
        "body": body,
    }


def main():
    presentation_schema = "complete-exact-nf-presentation@v1"
    raw_a = b'{"presentation":"a"}'
    raw_b = b'{"presentation":"b"}'
    proposal_a = _reference("domain-proposal-a", presentation_schema, raw_a)
    proposal_b = _reference("domain-proposal-b", presentation_schema, raw_b)
    coordinate_domain_raw = b'{"finite_domain":"control"}'
    input_ring_raw = b'{"based_ring":"control"}'
    request = COMPLETION.build_request(
        query_kind="enumerate_declared_finite_solution_domain",
        target_profile="fusion-category-validity@v1",
        presentation_profile=presentation_schema,
        input_artifacts=[_reference(
            "domain-input-ring", "exact-based-ring@v1", input_ring_raw)],
        exact_coordinate_domain=_reference(
            "declared-coordinate-domain", "exact-coordinate-domain@v1",
            coordinate_domain_raw),
        solver_route_profile="exact-domain-enumerator@v1",
        equivalence_profile="fusion-equivalence@v1",
        source_mode="synthetic_regression")
    coverage_raw = b'{"coverage_candidate":"untrusted"}'
    coverage_reference = _reference(
        "domain-coverage-candidate", "exact-coverage-candidate@v1",
        coverage_raw)
    proposals = [
        {
            "proposal_artifact": proposal_a,
            "origin_ids": ["solver-origin-a"],
            "coordinate_closure": "solver_asserted_complete_unverified",
            "verification_state": "NOT_YET_VERIFIED",
            "source_mode": "synthetic_regression",
        },
        {
            "proposal_artifact": proposal_b,
            "origin_ids": ["solver-origin-b"],
            "coordinate_closure": "solver_asserted_complete_unverified",
            "verification_state": "NOT_YET_VERIFIED",
            "source_mode": "synthetic_regression",
        },
    ]
    bundle = COMPLETION.build_bundle(
        request=request,
        execution_outcome="COMPLETED",
        proposals=proposals,
        certificate_candidates=[{
            "certificate_kind": "solution_family_coverage",
            "artifact": coverage_reference,
            "scientific_authority": False,
        }],
        resume_frontiers=[],
        raw_engine_candidates_seen=2,
        complete_presentations_materialized=2,
        all_raw_candidate_dispositions_accounted=True)
    receipt_a = _receipt(proposal_a, "a", "PROVED")
    receipt_b = _receipt(proposal_b, "b", "DISPROVED")
    family = FAMILY.build_frozen_parent_family(
        "fusion-category-validity@v1", [{
            "subject_reference": proposal_a,
            "subject_bytes": raw_a,
            "receipt": receipt_a,
        }])
    resolved_family = FAMILY.resolve_frozen_parent_family(
        family,
        subject_bytes_by_id={proposal_a["artifact_id"]: raw_a},
        receipt_bytes_by_id={
            receipt_a["receipt_id"]: CI.canonical_bytes(receipt_a)})

    c8_input = DOMAIN.build_solution_domain_family_input(
        request, bundle, resolved_family,
        coverage_candidate_bytes=coverage_raw,
        disposition_receipts_by_proposal_id={
            proposal_a["artifact_id"]: receipt_a,
            proposal_b["artifact_id"]: receipt_b,
        })
    DOMAIN.validate_solution_domain_family_input(c8_input)
    assert c8_input["body"]["c8_replay_readiness"] == DOMAIN.READY
    assert c8_input["body"]["coverage_candidate_binding"] == (
        DOMAIN.EMBEDDED_CANDIDATE)
    assert c8_input["body"]["positive_subject_ids"] == [
        proposal_a["artifact_id"]]
    assert c8_input["body"]["scientific_verdict"] == "NONE"
    for field in (
            "solution_family_exhaustion_authority",
            "exact_equivalence_authority", "global_quotient_authority",
            "category_identity_authority", "admission_authority",
            "writer_authority", "product_authority"):
        assert c8_input["body"][field] is False
    raw_input = CI.canonical_bytes(c8_input)
    assert DOMAIN.loads_exact_solution_domain_family_input(
        raw_input) == c8_input

    resolved = DOMAIN.resolve_solution_domain_family_input(
        c8_input,
        request_bytes=CI.canonical_bytes(request),
        bundle_bytes=CI.canonical_bytes(bundle),
        resolved_positive_family=resolved_family,
        coverage_candidate_bytes=coverage_raw,
        proposal_bytes_by_id={
            proposal_a["artifact_id"]: raw_a,
            proposal_b["artifact_id"]: raw_b,
        },
        receipt_bytes_by_id={
            receipt_a["receipt_id"]: CI.canonical_bytes(receipt_a),
            receipt_b["receipt_id"]: CI.canonical_bytes(receipt_b),
        },
        request_domain_bytes_by_id={
            "domain-input-ring": input_ring_raw,
            "declared-coordinate-domain": coordinate_domain_raw,
        })
    assert resolved.c8_replay_readiness == DOMAIN.READY
    assert resolved.document == c8_input
    assert resolved.artifact_bytes(proposal_b["artifact_id"]) == raw_b
    rejects(lambda: DOMAIN.loads_exact_empty_solution_domain_input(raw_input),
            "a nonempty-family document as an empty-domain input")
    rejects(lambda: DOMAIN.validate_empty_solution_domain_input(resolved.document),
            "a nonempty resolved capability as an empty-domain input")
    detached = resolved.document
    detached["body"]["scientific_verdict"] = "PROVED"
    assert resolved.document == c8_input
    rejects(lambda: pickle.dumps(resolved), "a serializable capability")
    rejects(lambda: copy.copy(resolved), "a copyable capability")

    rejects(
        lambda: DOMAIN.loads_exact_solution_domain_family_input(
            raw_input + b"\n"),
        "noncanonical persisted bytes")
    rejects(
        lambda: DOMAIN.build_solution_domain_family_input(
            request, bundle, resolved_family,
            coverage_candidate_bytes=coverage_raw + b"\n",
            disposition_receipts_by_proposal_id={
                proposal_a["artifact_id"]: receipt_a,
                proposal_b["artifact_id"]: receipt_b,
            }),
        "coverage bytes outside the solver bundle")

    external_bundle = COMPLETION.build_bundle(
        request=request,
        execution_outcome="COMPLETED",
        proposals=proposals,
        certificate_candidates=[],
        resume_frontiers=[],
        raw_engine_candidates_seen=2,
        complete_presentations_materialized=2,
        all_raw_candidate_dispositions_accounted=True)
    external_input = DOMAIN.build_solution_domain_family_input(
        request, external_bundle, resolved_family,
        coverage_candidate_bytes=coverage_raw,
        coverage_candidate_reference=coverage_reference,
        coverage_candidate_binding=DOMAIN.POST_ARCHIVE_CANDIDATE,
        disposition_receipts_by_proposal_id={
            proposal_a["artifact_id"]: receipt_a,
            proposal_b["artifact_id"]: receipt_b,
        })
    assert external_input["body"]["coverage_candidate_binding"] == (
        DOMAIN.POST_ARCHIVE_CANDIDATE)
    external_resolved = DOMAIN.resolve_solution_domain_family_input(
        external_input,
        request_bytes=CI.canonical_bytes(request),
        bundle_bytes=CI.canonical_bytes(external_bundle),
        resolved_positive_family=resolved_family,
        coverage_candidate_bytes=coverage_raw,
        proposal_bytes_by_id={
            proposal_a["artifact_id"]: raw_a,
            proposal_b["artifact_id"]: raw_b,
        },
        receipt_bytes_by_id={
            receipt_a["receipt_id"]: CI.canonical_bytes(receipt_a),
            receipt_b["receipt_id"]: CI.canonical_bytes(receipt_b),
        },
        request_domain_bytes_by_id={
            "domain-input-ring": input_ring_raw,
            "declared-coordinate-domain": coordinate_domain_raw,
        })
    assert external_resolved.document == external_input
    rejects(
        lambda: DOMAIN.build_solution_domain_family_input(
            request, bundle, resolved_family,
            coverage_candidate_bytes=coverage_raw,
            coverage_candidate_reference=coverage_reference,
            coverage_candidate_binding=DOMAIN.POST_ARCHIVE_CANDIDATE,
            disposition_receipts_by_proposal_id={
                proposal_a["artifact_id"]: receipt_a,
                proposal_b["artifact_id"]: receipt_b,
            }),
        "a post-archive candidate duplicated inside the solver bundle")
    rejects(
        lambda: DOMAIN.build_solution_domain_family_input(
            request, bundle, resolved_family,
            coverage_candidate_bytes=coverage_raw,
            disposition_receipts_by_proposal_id={
                proposal_a["artifact_id"]: receipt_a,
            }),
        "a proposal without an object disposition")
    rejects(
        lambda: DOMAIN.validate_solution_domain_family_input(_remint(
            c8_input,
            lambda body: body.__setitem__(
                "solution_family_exhaustion_authority", True))),
        "coverage authority")
    rejects(
        lambda: DOMAIN.validate_solution_domain_family_input(_remint(
            c8_input,
            lambda body: body["positive_subject_ids"].append(
                proposal_b["artifact_id"]))),
        "a refuted proposal in the positive family")
    rejects(
        lambda: DOMAIN.resolve_solution_domain_family_input(
            c8_input,
            request_bytes=CI.canonical_bytes(request),
            bundle_bytes=CI.canonical_bytes(bundle),
            resolved_positive_family=resolved_family,
            coverage_candidate_bytes=coverage_raw,
            proposal_bytes_by_id={
                proposal_a["artifact_id"]: raw_a,
                proposal_b["artifact_id"]: raw_b,
                "ambient": b"ambient",
            },
            receipt_bytes_by_id={
                receipt_a["receipt_id"]: CI.canonical_bytes(receipt_a),
                receipt_b["receipt_id"]: CI.canonical_bytes(receipt_b),
            },
            request_domain_bytes_by_id={
                "domain-input-ring": input_ring_raw,
                "declared-coordinate-domain": coordinate_domain_raw,
            }),
        "ambient proposal bytes")
    rejects(
        lambda: DOMAIN.resolve_solution_domain_family_input(
            c8_input,
            request_bytes=CI.canonical_bytes(request),
            bundle_bytes=CI.canonical_bytes(bundle),
            resolved_positive_family=resolved_family,
            coverage_candidate_bytes=coverage_raw,
            proposal_bytes_by_id={
                proposal_a["artifact_id"]: raw_a,
                proposal_b["artifact_id"]: raw_b,
            },
            receipt_bytes_by_id={
                receipt_a["receipt_id"]: CI.canonical_bytes(receipt_a),
                receipt_b["receipt_id"]: CI.canonical_bytes(receipt_b),
            },
            request_domain_bytes_by_id={
                "domain-input-ring": input_ring_raw,
            }),
        "a missing exact coordinate-domain artifact")
    rejects(
        lambda: DOMAIN.resolve_solution_domain_family_input(
            c8_input,
            request_bytes=CI.canonical_bytes(request),
            bundle_bytes=CI.canonical_bytes(bundle),
            resolved_positive_family=resolved_family,
            coverage_candidate_bytes=coverage_raw,
            proposal_bytes_by_id={
                proposal_a["artifact_id"]: raw_a,
                proposal_b["artifact_id"]: raw_b,
            },
            receipt_bytes_by_id={
                receipt_a["receipt_id"]: CI.canonical_bytes(receipt_a),
                receipt_b["receipt_id"]: CI.canonical_bytes(receipt_b),
            },
            request_domain_bytes_by_id={
                "domain-input-ring": input_ring_raw,
                "declared-coordinate-domain": coordinate_domain_raw + b"x",
            }),
        "tampered exact coordinate-domain bytes")

    unresolved_b = _receipt(proposal_b, "b-unresolved", "UNRESOLVED")
    nonterminal_input = DOMAIN.build_solution_domain_family_input(
        request, bundle, resolved_family,
        coverage_candidate_bytes=coverage_raw,
        disposition_receipts_by_proposal_id={
            proposal_a["artifact_id"]: receipt_a,
            proposal_b["artifact_id"]: unresolved_b,
        })
    assert nonterminal_input["body"]["c8_replay_readiness"] == (
        DOMAIN.NONTERMINAL)
    assert nonterminal_input["body"][
        "solution_family_exhaustion_authority"] is False

    print(
        "solver_verifier_solution_domain_test: exact request/bundle/domain/"
        "coverage-candidate binding, every-proposal receipt accounting, "
        "proved-family equality, nonterminal barrier, ambient/tamper "
        "rejection, and no C8/quotient/identity/writer authority passed")


if __name__ == "__main__":
    main()
