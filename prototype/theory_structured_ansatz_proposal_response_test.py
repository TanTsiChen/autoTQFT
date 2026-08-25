#!/usr/bin/env python3
"""Focused controls for the untrusted structured-proposal response contract."""

from __future__ import annotations

import copy

import jsonschema

import theory_structured_ansatz_proposal_response as RESPONSE


def _cyclic(order, key):
    labels = [str(value) for value in range(order)]
    return {
        "schema": RESPONSE.ANSATZ_SCHEMA,
        "ansatz_key": key,
        "coefficient_ring": "Z",
        "fusion_tensor": {
            "rank": order,
            "labels": labels,
            "unit_label": "0",
            "coefficients": [
                [left, right, str((int(left) + int(right)) % order), 1]
                for left in labels for right in labels
            ],
            "zero_coefficients_implicit": True,
        },
    }


def _reject(document, message):
    try:
        RESPONSE.validate(
            document, experiment_key="heldout-rank4-rank5-v1",
            arm="context_free", producer_ruleset="focused@v1")
    except RESPONSE.StructuredAnsatzProposalResponseRejected:
        return
    raise AssertionError(message)


def main():
    proposals = [
        _cyclic(4, "focused-rank4"),
        _cyclic(5, "focused-rank5"),
    ]
    response = RESPONSE.build(
        experiment_key="heldout-rank4-rank5-v1",
        arm="context_free", producer_ruleset="focused@v1",
        proposals=proposals)
    assert RESPONSE.validate(
        response, experiment_key="heldout-rank4-rank5-v1",
        arm="context_free", producer_ruleset="focused@v1") == response
    assert all(value is False for value in response["authority_boundaries"].values())

    wrong_rank = copy.deepcopy(response)
    wrong_rank["proposals"].reverse()
    _reject(wrong_rank, "response accepted swapped finite rank targets")

    duplicate = copy.deepcopy(response)
    duplicate["proposals"][1] = copy.deepcopy(duplicate["proposals"][0])
    duplicate["proposals"][1]["fusion_tensor"]["rank"] = 5
    duplicate["proposals"][1]["fusion_tensor"]["labels"].append("4")
    _reject(duplicate, "response accepted a malformed duplicate")

    multiplicity = copy.deepcopy(response)
    multiplicity["proposals"][0]["fusion_tensor"]["coefficients"][0][3] = 2
    _reject(multiplicity, "response accepted a non-scalar coefficient")

    unknown_label = copy.deepcopy(response)
    unknown_label["proposals"][0]["fusion_tensor"]["coefficients"][0][2] = "x"
    _reject(unknown_label, "response accepted an undeclared label")

    authority = copy.deepcopy(response)
    authority["authority_boundaries"]["scientific_authority"] = True
    _reject(authority, "response accepted scientific authority")

    boolean_rank = copy.deepcopy(response)
    boolean_rank["proposals"][0]["fusion_tensor"]["rank"] = True
    _reject(boolean_rank, "response schema accepted bool as integer")

    extra = copy.deepcopy(response)
    extra["proposals"][0]["F"] = {}
    _reject(extra, "response accepted F data outside the ansatz contract")

    try:
        RESPONSE._schema_validator().validate(response)
    except jsonschema.ValidationError as exc:
        raise AssertionError("strict schema rejected the valid response") from exc
    print(
        "theory_structured_ansatz_proposal_response_test: PASS "
        "proposals=2 ranks=4,5 untrusted=true authority=false")


if __name__ == "__main__":
    main()
