"""Adversarial controls for the supplied-family/solution-domain boundary."""

import copy
import pickle

from autotqft.evidence import exact_json as CI
import solver_verifier_contract as CONTRACT
from autotqft.verification import receipt as RECEIPT
import solver_verifier_frozen_family as FAMILY


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("frozen parent-family contract accepted " + label)


def _reference(identity, raw, schema="complete-exact-nfr-presentation@v1"):
    return CONTRACT.artifact_reference(identity, schema, raw)


def _receipt(subject, suffix, outcome="PROVED"):
    runtime = _reference(
        "runtime-" + suffix, b"runtime:" + suffix.encode("ascii"),
        "runtime-contract@v1")
    implementation = _reference(
        "implementation-" + suffix,
        b"implementation:" + suffix.encode("ascii"),
        "validator-implementation@v1")
    component = _reference(
        "component-" + suffix, b"component:" + suffix.encode("ascii"),
        "validator-component@v1")
    evidence = _reference(
        "evidence-" + suffix, b"evidence:" + suffix.encode("ascii"),
        "exact-predicate-evidence@v1")
    plan = [
        {
            "predicate_id": "contract",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": "exact-contract-and-indexing@v1",
        },
        {
            "predicate_id": "closed_object",
            "cost_class": "C4_global_coherence",
            "depends_on": ["contract"],
            "proposition": "exact-fusion-category-validity@v1",
        },
    ]
    trace = [{
        "predicate_id": item["predicate_id"],
        "outcome": "PROVED" if outcome == "PROVED" else outcome,
        "evidence_artifacts": [evidence],
    } for item in plan]
    if outcome != "PROVED":
        trace = [trace[0]]
        trace[0]["outcome"] = outcome
    return RECEIPT.build_primary(
        subject=subject,
        proposition_profile="braided-fusion-category-validity@v1",
        verification_route_profile="exact-scalar-closed-object@v1",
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
        "schema": FAMILY.SCHEMA,
        "canonicalizer": FAMILY.CANONICALIZER,
        "digest_algorithm": FAMILY.DIGEST_ALGORITHM,
        "manifest_id": FAMILY._manifest_id(body),
        "body": body,
    }


def main():
    raw_a = b'{"object":"a"}'
    raw_b = b'{"object":"b"}'
    subject_a = _reference("presentation-a", raw_a)
    subject_b = _reference("presentation-b", raw_b)
    receipt_a = _receipt(subject_a, "a")
    receipt_b = _receipt(subject_b, "b")
    profile = "braided-fusion-category-validity@v1"
    family = FAMILY.build_frozen_parent_family(profile, [
        {"subject_reference": subject_b, "subject_bytes": raw_b,
         "receipt": receipt_b},
        {"subject_reference": subject_a, "subject_bytes": raw_a,
         "receipt": receipt_a},
    ])
    FAMILY.validate_frozen_parent_family(family)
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
    resolved = FAMILY.resolve_frozen_parent_family(
        family, subject_bytes_by_id=subject_bytes,
        receipt_bytes_by_id=receipt_bytes)
    assert resolved.member_ids == ("presentation-a", "presentation-b")
    assert resolved.manifest_id == family["manifest_id"]
    assert resolved.member_proposition_profile == profile
    assert resolved.manifest_document() == family
    assert resolved.manifest_reference() == CONTRACT.artifact_reference(
        family["manifest_id"], FAMILY.SCHEMA, CI.canonical_bytes(family))
    pair = resolved.pair("presentation-a", "presentation-b")
    assert pair[0][1] == raw_a and pair[1][1] == raw_b
    assert pair[0][2]["receipt_id"] == receipt_a["receipt_id"]
    rejects(lambda: pickle.dumps(resolved), "a serializable process capability")
    rejects(lambda: copy.copy(resolved), "a copyable process capability")
    rejects(
        lambda: resolved.pair("presentation-a", "presentation-a"),
        "a self-pair")

    persisted = CI.canonical_bytes(family)
    assert FAMILY.loads_exact_frozen_parent_family(persisted) == family
    rejects(
        lambda: FAMILY.loads_exact_frozen_parent_family(persisted + b"\n"),
        "noncanonical persisted bytes")
    rejects(
        lambda: FAMILY.build_frozen_parent_family(profile, [
            {"subject_reference": subject_a, "subject_bytes": raw_a,
             "receipt": receipt_a},
            {"subject_reference": _reference("presentation-a-copy", raw_a),
             "subject_bytes": raw_a,
             "receipt": _receipt(
                 _reference("presentation-a-copy", raw_a), "a-copy")},
        ]),
        "byte-identical subjects as separate members")
    rejects(
        lambda: FAMILY.build_frozen_parent_family(profile, [{
            "subject_reference": subject_a,
            "subject_bytes": raw_b,
            "receipt": receipt_a,
        }]),
        "subject bytes outside their reference")
    rejects(
        lambda: FAMILY.build_frozen_parent_family(profile, [{
            "subject_reference": subject_a,
            "subject_bytes": raw_a,
            "receipt": _receipt(subject_a, "unresolved", "UNRESOLVED"),
        }]),
        "a non-positive parent receipt")
    rejects(
        lambda: FAMILY.build_frozen_parent_family(
            "fusion-category-validity@v1", [{
                "subject_reference": subject_a,
                "subject_bytes": raw_a,
                "receipt": receipt_a,
            }]),
        "a receipt for another proposition")
    rejects(
        lambda: FAMILY.resolve_frozen_parent_family(
            family,
            subject_bytes_by_id={"presentation-a": raw_a},
            receipt_bytes_by_id=receipt_bytes),
        "an incomplete subject resolver")
    rejects(
        lambda: FAMILY.resolve_frozen_parent_family(
            family,
            subject_bytes_by_id={**subject_bytes, "ambient": b"ambient"},
            receipt_bytes_by_id=receipt_bytes),
        "ambient subject authority")
    changed_receipts = dict(receipt_bytes)
    changed_receipts[receipt_a["receipt_id"]] += b"\n"
    rejects(
        lambda: FAMILY.resolve_frozen_parent_family(
            family, subject_bytes_by_id=subject_bytes,
            receipt_bytes_by_id=changed_receipts),
        "changed parent receipt bytes")
    rejects(
        lambda: FAMILY.validate_frozen_parent_family(_remint(
            family,
            lambda body: body.__setitem__(
                "solution_family_exhaustion_authority", True))),
        "solution-family authority")
    rejects(
        lambda: FAMILY.validate_frozen_parent_family(_remint(
            family,
            lambda body: body["members"].reverse())),
        "noncanonical member order")

    print(
        "solver_verifier_frozen_family_test: exact subject/receipt bytes, "
        "positive closed-parent binding, canonical supplied membership, "
        "collision/ambient/tamper rejection, process-local resolution, and "
        "no completeness/equivalence/identity/writer authority passed")


if __name__ == "__main__":
    main()
