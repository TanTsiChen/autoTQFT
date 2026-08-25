#!/usr/bin/env python3
"""Focused controls for factorized structured-ansatz exactification."""

import copy
import os
import tempfile

import jsonschema

import canonical_identity as CI
import db_schema as DBS
import theory_candidate as CANDIDATE
import theory_structured_ansatz_exactification_observation as OBSERVATION


def _reject(action, label):
    try:
        action()
    except (ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("exactification observation accepted " + label)


def _z3_ansatz():
    labels = ["1", "a", "b"]
    product = {
        ("1", "1"): "1", ("1", "a"): "a", ("1", "b"): "b",
        ("a", "1"): "a", ("a", "a"): "b", ("a", "b"): "1",
        ("b", "1"): "b", ("b", "a"): "1", ("b", "b"): "a",
    }
    return {
        "schema": "structured-based-ring-ansatz@v1-candidate",
        "ansatz_key": "z3-factorized-proposal-control",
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


def _source(root, ansatz, name="source"):
    relative = "payloads/" + name + ".json"
    with open(os.path.join(root, relative), "wb") as handle:
        handle.write(CI.canonical_bytes(ansatz))
    return CANDIDATE.build_envelope(
        root, relative, "structured_ansatz", "application/json",
        "structured-based-ring-ansatz@v1-candidate",
        "category_coordinate", "main_agent",
        "factorized-structured-ansatz-proposal@v1", "scalar@v1",
        "fusion_category", ["object_existence"])


def main():
    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-ansatz-") as root:
        os.makedirs(os.path.join(root, "payloads"))
        os.makedirs(os.path.join(root, "derived"))
        source = _source(root, _z3_ansatz())
        successor, observation = OBSERVATION.exactify_with_observation(
            source, root=root, output_file="derived/n-only.json",
            observation_file="derived/exactification.json")

        OBSERVATION.validate_observation(
            observation, source, successor, root=root)
        observation_path = os.path.join(
            root, "derived", "exactification.json")
        raw = open(observation_path, "rb").read()
        assert CI.canonical_bytes(observation) == raw
        body = observation["body"]
        assert body["stage"] == "BASED_RING_EXACTIFICATION_RETURNED"
        assert body["source_payload"]["kind"] == "structured_ansatz"
        assert body["exactified_payload"]["kind"] == (
            "partial_exact_constraints")
        assert body["exactification"] == {
            "ruleset": "structured-based-ring-ansatz-exactifier@v1",
            "based_ring_axioms_exactly_checked": True,
            "multiplicity_free_exactly_checked": True,
            "output_profile": "complete-exact-n-presentation@v1",
            "rank": 3,
            "nonzero_n_row_count": 9,
            "f_coordinate_count": 0,
            "r_coordinate_count": 0,
        }
        assert body["execution_accounting"] == {
            "ansatz_exactifier_invocation_count": 1,
            "category_coordinate_solver_invocation_count": 0,
            "category_verifier_invocation_count": 0,
            "independent_replay_invocation_count": 0,
            "f_symbols_solved": False,
            "r_symbols_solved": False,
            "category_validity_evaluated": False,
        }
        assert not any(body["authority_boundaries"].values())

        spec = CI.loads_exact_json(open(
            os.path.join(root, "derived", "n-only.json"),
            encoding="utf-8").read())
        DBS.validate_spec_v3(spec)
        assert spec["N"] == _z3_ansatz()["fusion_tensor"]["coefficients"]
        assert spec["F"] == {} and spec["R"] == {}

        changed = copy.deepcopy(observation)
        changed["body"]["execution_accounting"][
            "category_coordinate_solver_invocation_count"] = 1
        changed["observation_id"] = OBSERVATION._observation_id(
            changed["body"])
        _reject(
            lambda: OBSERVATION.validate_observation(
                changed, source, successor, root=root),
            "a forged solver invocation")

        escalated = copy.deepcopy(observation)
        escalated["body"]["authority_boundaries"][
            "category_validity_authority"] = True
        escalated["observation_id"] = OBSERVATION._observation_id(
            escalated["body"])
        _reject(
            lambda: OBSERVATION.validate_observation(
                escalated, source, successor, root=root),
            "category-validity authority")

        bool_rank = copy.deepcopy(observation)
        bool_rank["body"]["exactification"]["rank"] = True
        bool_rank["observation_id"] = OBSERVATION._observation_id(
            bool_rank["body"])
        _reject(
            lambda: OBSERVATION.validate_observation(
                bool_rank, source, successor, root=root),
            "a bool-as-integer rank")

        _reject(
            lambda: OBSERVATION.exactify_with_observation(
                source, root=root,
                output_file="derived/second-n-only.json",
                observation_file="derived/exactification.json"),
            "an observation overwrite")
        assert os.path.isfile(os.path.join(
            root, "derived", "second-n-only.json"))

        nonassociative = _z3_ansatz()
        nonassociative["fusion_tensor"]["coefficients"][-1][2] = "b"
        bad = _source(root, nonassociative, name="nonassociative")
        _reject(
            lambda: OBSERVATION.exactify_with_observation(
                bad, root=root, output_file="derived/bad-n-only.json",
                observation_file="derived/bad-exactification.json"),
            "a nonassociative based ring")
        assert not os.path.lexists(os.path.join(
            root, "derived", "bad-n-only.json"))
        assert not os.path.lexists(os.path.join(
            root, "derived", "bad-exactification.json"))

        direct_path = os.path.join(root, "payloads", "direct.json")
        with open(direct_path, "wb") as handle:
            handle.write(CI.canonical_bytes(spec))
        direct = CANDIDATE.build_envelope(
            root, "payloads/direct.json", "claimed_exact_presentation",
            "application/json", DBS.SPEC_V3, "category_coordinate",
            "main_agent", "factorized-direct-control@v1", "scalar@v1",
            "fusion_category", ["object_existence"])
        _reject(
            lambda: OBSERVATION.exactify_with_observation(
                direct, root=root, output_file="derived/direct-n-only.json",
                observation_file="derived/direct-exactification.json"),
            "a direct-data candidate")

    source_text = open(OBSERVATION.__file__, encoding="utf-8").read()
    for forbidden in (
            "causal_discovery_positive", "first_positive", "subprocess",
            "JULIA_BIN", "execute_closed_presentation"):
        assert forbidden not in source_text
    print(
        "theory_structured_ansatz_exactification_observation_test=PASS "
        "factorized_stage=true exact_n=true solver=0 verifier=0 "
        "authority=false")


if __name__ == "__main__":
    main()
