#!/usr/bin/env python3
"""Focused controls for the structured based-ring ansatz exactifier."""

import copy
import json
import os
import tempfile

import jsonschema

import canonical_identity as CI
import causal_discovery_positive as POSITIVE
import db_schema as DBS
import theory_based_ring_ansatz_exactifier as EXACTIFIER
import theory_candidate as CANDIDATE


def _reject(action, label):
    try:
        action()
    except (ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("based-ring ansatz exactifier accepted " + label)


def _z3_ansatz():
    labels = ["1", "a", "b"]
    product = {
        ("1", "1"): "1", ("1", "a"): "a", ("1", "b"): "b",
        ("a", "1"): "a", ("a", "a"): "b", ("a", "b"): "1",
        ("b", "1"): "b", ("b", "a"): "1", ("b", "b"): "a",
    }
    return {
        "schema": EXACTIFIER.ANSATZ_SCHEMA,
        "ansatz_key": "z3-pointed-control",
        "coefficient_ring": "Z",
        "fusion_tensor": {
            "rank": 3,
            "labels": labels,
            "unit_label": "1",
            "coefficients": [
                [left, right, product[left, right], 1]
                for left in labels for right in labels
            ],
            "zero_coefficients_implicit": True,
        },
    }


def _source(root, ansatz, *, profile="fusion_category", name="ansatz"):
    relative = "payloads/" + name + ".json"
    with open(os.path.join(root, relative), "wb") as handle:
        handle.write(CI.canonical_bytes(ansatz))
    return CANDIDATE.build_envelope(
        root, relative, "structured_ansatz", "application/json",
        EXACTIFIER.ANSATZ_SCHEMA, "category_coordinate", "main_agent",
        "bounded-structured-based-ring-proposal@v1", "scalar@v1", profile,
        ["object_existence"])


def main():
    with tempfile.TemporaryDirectory(
            prefix="autotqft-based-ring-ansatz-") as root:
        os.makedirs(os.path.join(root, "payloads"))
        source = _source(root, _z3_ansatz())
        successor = EXACTIFIER.exactify_to_n_only_candidate(
            source, root=root, output_file="payloads/z3-n-only.json")
        CANDIDATE.validate_envelope(successor, root=root)
        body = successor["body"]
        assert body["payload"]["kind"] == "partial_exact_constraints"
        assert body["payload"]["object_coordinate_closure_assertion"] == (
            "not_claimed")
        assert body["origin"]["producer_kind"] == "deterministic_constructor"
        assert body["origin"]["producer_ruleset"] == (
            EXACTIFIER._SOURCE_RULESET_PREFIX + source["candidate_record_id"])
        spec = CI.loads_exact_json(open(
            os.path.join(root, body["payload"]["file"]),
            encoding="utf-8").read())
        DBS.validate_spec_v3(spec)
        assert spec == {
            "schema": "spec@v3",
            "indexing": "scalar@v1",
            "ring": "Z",
            "cat": "z3-pointed-control",
            "labels": ["1", "a", "b"],
            "unit": "1",
            "N": _z3_ansatz()["fusion_tensor"]["coefficients"],
            "F": {},
            "R": {},
            "unrecognised": [],
            "multiplicity_free": True,
        }
        assert POSITIVE._supported({
            "input_document": spec,
            "bindings": {
                "candidate": {"payload_kind": "partial_exact_constraints"},
            },
            "request": {
                "presentation_profile": "scalar@v1",
                "blocking_profile": "fusion_category",
            },
        })

        _reject(
            lambda: EXACTIFIER.exactify_to_n_only_candidate(
                source, root=root, output_file="payloads/z3-n-only.json"),
            "an output overwrite")

        multiplicity = _z3_ansatz()
        multiplicity["fusion_tensor"]["coefficients"][0][3] = 2
        multiplicity_source = _source(
            root, multiplicity, name="multiplicity")
        _reject(
            lambda: EXACTIFIER.exactify_to_n_only_candidate(
                multiplicity_source, root=root,
                output_file="payloads/multiplicity-n-only.json"),
            "a non-multiplicity-free tensor")

        nonassociative = _z3_ansatz()
        nonassociative["fusion_tensor"]["coefficients"][-1][2] = "b"
        nonassociative_source = _source(
            root, nonassociative, name="nonassociative")
        _reject(
            lambda: EXACTIFIER.exactify_to_n_only_candidate(
                nonassociative_source, root=root,
                output_file="payloads/nonassociative-n-only.json"),
            "a tensor failing exact based-ring axioms")

        unsupported = _source(
            root, _z3_ansatz(), profile="pivotal_fusion_category",
            name="unsupported")
        _reject(
            lambda: EXACTIFIER.exactify_to_n_only_candidate(
                unsupported, root=root,
                output_file="payloads/unsupported-n-only.json"),
            "an unsupported blocking profile")

        malformed = _z3_ansatz()
        malformed["fusion_tensor"]["rank"] = True
        malformed_path = os.path.join(root, "payloads", "malformed.json")
        with open(malformed_path, "wb") as handle:
            handle.write(CI.canonical_bytes(malformed))
        malformed_source = CANDIDATE.build_envelope(
            root, "payloads/malformed.json", "structured_ansatz",
            "application/json", EXACTIFIER.ANSATZ_SCHEMA,
            "category_coordinate", "main_agent",
            "bounded-structured-based-ring-proposal@v1", "scalar@v1",
            "fusion_category", ["object_existence"])
        _reject(
            lambda: EXACTIFIER.exactify_to_n_only_candidate(
                malformed_source, root=root,
                output_file="payloads/malformed-n-only.json"),
            "a bool-as-integer rank")

        noncanonical_path = os.path.join(
            root, "payloads", "noncanonical.json")
        with open(noncanonical_path, "w", encoding="utf-8") as handle:
            json.dump(_z3_ansatz(), handle, indent=2)
        noncanonical_source = CANDIDATE.build_envelope(
            root, "payloads/noncanonical.json", "structured_ansatz",
            "application/json", EXACTIFIER.ANSATZ_SCHEMA,
            "category_coordinate", "main_agent",
            "bounded-structured-based-ring-proposal@v1", "scalar@v1",
            "fusion_category", ["object_existence"])
        _reject(
            lambda: EXACTIFIER.exactify_to_n_only_candidate(
                noncanonical_source, root=root,
                output_file="payloads/noncanonical-n-only.json"),
            "a noncanonical ansatz payload")

    print(
        "theory_based_ring_ansatz_exactifier_test=PASS "
        "exact_based_ring=true scalar_n_only=true causal_handoff=true "
        "no_fr_construction=true no_authority=true")


if __name__ == "__main__":
    main()
