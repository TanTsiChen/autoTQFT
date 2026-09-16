"""Adversarial controls for the supplied-family versus C8-domain boundary."""

from autotqft.completion import contract as COMPLETION
import copy

from autotqft.evidence import exact_json as CI
import solver_verifier_contract as CONTRACT
from autotqft.verification import receipt as RECEIPT
import solver_verifier_solution_domain as DOMAIN


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("solution-domain C8 input accepted " + label)


def _receipt(subject, suffix, outcome="PROVED", *, braided=False):
    predicate = "closed_object" if braided else "fusion"
    runtime = CONTRACT.artifact_reference(
        "runtime-" + suffix, "runtime-contract@v1",
        b"runtime:" + suffix.encode("ascii"))
    implementation = CONTRACT.artifact_reference(
        "implementation-" + suffix, "validator-implementation@v1",
        b"implementation:" + suffix.encode("ascii"))
    component = CONTRACT.artifact_reference(
        "component-" + suffix, "validator-component@v1",
        b"component:" + suffix.encode("ascii"))
    evidence = CONTRACT.artifact_reference(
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
            "predicate_id": predicate,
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
        "predicate_id": predicate,
        "outcome": outcome,
        "evidence_artifacts": [evidence],
    }]
    if braided and outcome != "PROVED":
        trace = [{**trace[0], "outcome": outcome}]
    return RECEIPT.build_primary(
        subject=subject,
        proposition_profile=(
            "braided-fusion-category-validity@v1" if braided else
            "fusion-category-validity@v1"),
        verification_route_profile=(
            "exact-scalar-closed-object@v1" if braided else
            "exact-synthetic-domain-control@v1"),
        runtime_contract=runtime,
        implementation=implementation,
        component_closure=[component],
        predicate_plan=plan,
        execution_trace=trace,
        outcome=outcome)


def _remint(document, mutation):
    changed = copy.deepcopy(document)
    mutation(changed["body"])
    family = changed["schema"] == DOMAIN.FAMILY_SCHEMA
    changed["manifest_id" if family else "input_id"] = (
        DOMAIN._family_id if family else DOMAIN._input_id)(changed["body"])
    return changed


def supplied_family_controls():
    raw_a = b'{"object":"a"}'
    raw_b = b'{"object":"b"}'
    subject_a = CONTRACT.artifact_reference(
        "presentation-a", "complete-exact-nfr-presentation@v1", raw_a)
    subject_b = CONTRACT.artifact_reference(
        "presentation-b", "complete-exact-nfr-presentation@v1", raw_b)
    receipt_a = _receipt(subject_a, "a", braided=True)
    receipt_b = _receipt(subject_b, "b", braided=True)
    profile = "braided-fusion-category-validity@v1"
    family = DOMAIN.build_frozen_parent_family(profile, [
        {"subject_reference": subject_b, "subject_bytes": raw_b,
         "receipt": receipt_b},
        {"subject_reference": subject_a, "subject_bytes": raw_a,
         "receipt": receipt_a},
    ])
    DOMAIN.validate_frozen_parent_family(family)
    assert [row["subject"]["artifact_id"] for row in family["body"][
        "members"]] == ["presentation-a", "presentation-b"]
    assert family["body"]["member_set_semantics"] == (
        "exactly_the_supplied_frozen_members_no_solution_domain_claim")
    for field in (
            "solution_family_exhaustion_authority",
            "exact_equivalence_authority", "global_quotient_authority",
            "category_identity_authority", "admission_authority",
            "writer_authority", "product_authority"):
        assert family["body"][field] is False

    subject_bytes = {
        "presentation-a": raw_a,
        "presentation-b": raw_b,
    }
    receipt_bytes = {
        receipt_a["receipt_id"]: CI.canonical_bytes(receipt_a),
        receipt_b["receipt_id"]: CI.canonical_bytes(receipt_b),
    }
    resolved = DOMAIN.resolve_frozen_parent_family(
        family, subject_bytes_by_id=subject_bytes,
        receipt_bytes_by_id=receipt_bytes)
    assert resolved.member_ids == ("presentation-a", "presentation-b")
    assert resolved.manifest_id == family["manifest_id"]
    assert resolved.member_proposition_profile == profile
    assert resolved.manifest_document() == family
    assert resolved.manifest_reference() == CONTRACT.artifact_reference(
        family["manifest_id"], DOMAIN.FAMILY_SCHEMA, CI.canonical_bytes(family))
    pair = resolved.pair("presentation-a", "presentation-b")
    assert pair[0][1] == raw_a and pair[1][1] == raw_b
    assert pair[0][2]["receipt_id"] == receipt_a["receipt_id"]
    assert copy.copy(resolved).manifest_document() == family
    assert copy.deepcopy(resolved).pair(*resolved.member_ids) == pair
    detached = resolved.manifest_document()
    detached["body"]["members"].clear()
    assert resolved.manifest_document() == family
    rejects(
        lambda: resolved.pair("presentation-a", "presentation-a"),
        "a self-pair")

    persisted = CI.canonical_bytes(family)
    assert DOMAIN.loads_exact_frozen_parent_family(persisted) == family
    rejects(
        lambda: DOMAIN.loads_exact_frozen_parent_family(persisted + b"\n"),
        "noncanonical persisted bytes")
    rejects(
        lambda: DOMAIN.build_frozen_parent_family(profile, [
            {"subject_reference": subject_a, "subject_bytes": raw_a,
             "receipt": receipt_a},
            {"subject_reference": CONTRACT.artifact_reference(
                 "presentation-a-copy", "complete-exact-nfr-presentation@v1", raw_a),
             "subject_bytes": raw_a,
             "receipt": _receipt(
                 CONTRACT.artifact_reference(
                     "presentation-a-copy", "complete-exact-nfr-presentation@v1",
                     raw_a), "a-copy", braided=True)},
        ]),
        "byte-identical subjects as separate members")
    rejects(
        lambda: DOMAIN.build_frozen_parent_family(profile, [{
            "subject_reference": subject_a,
            "subject_bytes": raw_b,
            "receipt": receipt_a,
        }]),
        "subject bytes outside their reference")
    rejects(
        lambda: DOMAIN.build_frozen_parent_family(profile, [{
            "subject_reference": subject_a,
            "subject_bytes": raw_a,
            "receipt": _receipt(
                subject_a, "unresolved", "UNRESOLVED", braided=True),
        }]),
        "a non-positive parent receipt")
    rejects(
        lambda: DOMAIN.build_frozen_parent_family(
            "fusion-category-validity@v1", [{
                "subject_reference": subject_a,
                "subject_bytes": raw_a,
                "receipt": receipt_a,
            }]),
        "a receipt for another proposition")
    rejects(
        lambda: DOMAIN.resolve_frozen_parent_family(
            family,
            subject_bytes_by_id={"presentation-a": raw_a},
            receipt_bytes_by_id=receipt_bytes),
        "an incomplete subject resolver")
    rejects(
        lambda: DOMAIN.resolve_frozen_parent_family(
            family,
            subject_bytes_by_id={**subject_bytes, "ambient": b"ambient"},
            receipt_bytes_by_id=receipt_bytes),
        "ambient subject authority")
    changed_receipts = dict(receipt_bytes)
    changed_receipts[receipt_a["receipt_id"]] += b"\n"
    rejects(
        lambda: DOMAIN.resolve_frozen_parent_family(
            family, subject_bytes_by_id=subject_bytes,
            receipt_bytes_by_id=changed_receipts),
        "changed parent receipt bytes")
    rejects(
        lambda: DOMAIN.validate_frozen_parent_family(_remint(
            family,
            lambda body: body.__setitem__(
                "solution_family_exhaustion_authority", True))),
        "solution-family authority")
    rejects(
        lambda: DOMAIN.validate_frozen_parent_family(_remint(
            family,
            lambda body: body["members"].reverse())),
        "noncanonical member order")

    print(
        "supplied_parent_family_controls: exact subject/receipt bytes, "
        "positive closed-parent binding, canonical supplied membership, "
        "collision/ambient/tamper rejection, checked-state resolution, and "
        "no completeness/equivalence/identity/writer authority passed")


def declared_domain_controls():
    presentation_schema = "complete-exact-nf-presentation@v1"
    raw_a = b'{"presentation":"a"}'
    raw_b = b'{"presentation":"b"}'
    proposal_a = CONTRACT.artifact_reference("domain-proposal-a", presentation_schema, raw_a)
    proposal_b = CONTRACT.artifact_reference("domain-proposal-b", presentation_schema, raw_b)
    coordinate_domain_raw = b'{"finite_domain":"control"}'
    input_ring_raw = b'{"based_ring":"control"}'
    request = COMPLETION.build_request(
        query_kind="enumerate_declared_finite_solution_domain",
        target_profile="fusion-category-validity@v1",
        presentation_profile=presentation_schema,
        input_artifacts=[CONTRACT.artifact_reference(
            "domain-input-ring", "exact-based-ring@v1", input_ring_raw)],
        exact_coordinate_domain=CONTRACT.artifact_reference(
            "declared-coordinate-domain", "exact-coordinate-domain@v1",
            coordinate_domain_raw),
        solver_route_profile="exact-domain-enumerator@v1",
        equivalence_profile="fusion-equivalence@v1",
        source_mode="synthetic_regression")
    coverage_raw = b'{"coverage_candidate":"untrusted"}'
    coverage_reference = CONTRACT.artifact_reference(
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
    family = DOMAIN.build_frozen_parent_family(
        "fusion-category-validity@v1", [{
            "subject_reference": proposal_a,
            "subject_bytes": raw_a,
            "receipt": receipt_a,
        }])
    resolved_family = DOMAIN.resolve_frozen_parent_family(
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
    assert copy.copy(resolved).document == c8_input
    assert copy.deepcopy(resolved).artifact_ids == resolved.artifact_ids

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


def main():
    supplied_family_controls()
    declared_domain_controls()


if __name__ == "__main__":
    main()
