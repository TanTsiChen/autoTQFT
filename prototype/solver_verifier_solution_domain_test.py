"""Adversarial controls for exact supplied positive families, not C8 exhaustion."""

import copy

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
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
    runtime = REFERENCE.build(
        "runtime-" + suffix, "runtime-contract@v1",
        b"runtime:" + suffix.encode("ascii"))
    implementation = REFERENCE.build(
        "implementation-" + suffix, "validator-implementation@v1",
        b"implementation:" + suffix.encode("ascii"))
    component = REFERENCE.build(
        "component-" + suffix, "validator-component@v1",
        b"component:" + suffix.encode("ascii"))
    evidence = REFERENCE.build(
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
    changed["manifest_id"] = DOMAIN._family_id(changed["body"])
    return changed


def supplied_family_controls():
    raw_a = b'{"object":"a"}'
    raw_b = b'{"object":"b"}'
    subject_a = REFERENCE.build(
        "presentation-a", "complete-exact-nfr-presentation@v1", raw_a)
    subject_b = REFERENCE.build(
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
    assert resolved.manifest_reference() == REFERENCE.build(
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
            {"subject_reference": REFERENCE.build(
                 "presentation-a-copy", "complete-exact-nfr-presentation@v1", raw_a),
             "subject_bytes": raw_a,
             "receipt": _receipt(
                 REFERENCE.build(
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


def main():
    supplied_family_controls()


if __name__ == "__main__":
    main()
