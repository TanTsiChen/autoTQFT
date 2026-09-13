"""Exact outcome and fail-closed controls for candidate-equivalence@v1."""

import copy
import json
import os
import tempfile
from unittest import mock

import jsonschema

import candidate_equivalence as EQ


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _write(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)
        handle.write("\n")


def _must_fail(action):
    try:
        action()
    except (TypeError, ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("off-contract candidate equivalence was accepted")


def _renamed(document):
    rename = {"1": "u", "a": "x", "b": "y"}
    result = copy.deepcopy(document)
    result["labels"] = [rename[label] for label in document["labels"]]
    result["unit"] = rename[document["unit"]]
    result["N"] = [
        [rename[a], rename[b], rename[c], multiplicity]
        for a, b, c, multiplicity in document["N"]
    ]
    result["F"] = {
        "|".join(rename[value] for value in key.split("|")): value
        for key, value in document["F"].items()
    }
    result["R"] = {
        "|".join(rename[value] for value in key.split("|")): value
        for key, value in document["R"].items()
    }
    result["ring"] = "renamed-z3-control"
    result["cat"] = "renamed-z3-control"
    return result


def _opposite_braiding(document):
    result = copy.deepcopy(document)
    for value in result["R"].values():
        value["root_index"] = 3 - value["root_index"]
    result["cat"] = "opposite-braiding-control"
    return result


def _matrix_indexed(document):
    result = copy.deepcopy(document)
    result["indexing"] = "multiplicity@v2"
    result["F"] = {
        key + "|1|1|1|1": value for key, value in result["F"].items()
    }
    result["R"] = {
        key + "|1|1": value for key, value in result["R"].items()
    }
    return result


def _n_only_nonisomorphic():
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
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
        "ring": "incomplete-z2-control",
        "cat": "not-a-proved-category-control",
        "multiplicity_free": True,
        "unrecognised": [],
    }


def main():
    _must_fail(lambda: EQ._new_output_path(
        REPO, "kb/off-contract-candidate-equivalence.json"))
    _must_fail(lambda: EQ._new_output_path(
        os.path.join(REPO, "prototype"),
        "fixtures/off-contract-candidate-equivalence.json"))

    fixture = os.path.join(
        HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
    candidate = json.load(open(fixture, encoding="utf-8"))
    with tempfile.TemporaryDirectory(
            prefix="autotqft-candidate-equivalence-control-") as root:
        os.makedirs(os.path.join(root, "references"))
        _write(os.path.join(root, "candidate.json"), candidate)

        incomplete = copy.deepcopy(candidate)
        incomplete["R"] = {}
        n_only = _n_only_nonisomorphic()
        invalid_ring = copy.deepcopy(n_only)
        invalid_ring["N"] = invalid_ring["N"][:-1]
        invalid_ring["ring"] = "invalid-based-ring-control"
        references = {
            "equivalent": _renamed(candidate),
            "distinct": _opposite_braiding(candidate),
            "incomplete": incomplete,
            "matrix": _matrix_indexed(candidate),
            "n_only_nonisomorphic": n_only,
            "invalid_based_ring": invalid_ring,
        }
        expected = {
            "equivalent": "EQUIVALENT",
            "distinct": "DISTINCT",
            "incomplete": "INDETERMINATE",
            "matrix": "UNSUPPORTED",
            "n_only_nonisomorphic": "DISTINCT",
            "invalid_based_ring": "INPUT_INVALID",
        }
        results = {}
        for name, reference in references.items():
            relative = "references/%s.json" % name
            _write(os.path.join(root, relative), reference)
            with (
                mock.patch.object(EQ, "_spec_binding", wraps=EQ._spec_binding) as inputs,
                mock.patch.object(EQ, "_implementation_snapshot", wraps=EQ._implementation_snapshot) as source,
            ):
                result = EQ.build_result(
                    root, "candidate.json", relative,
                    "braided_fusion_category")
                assert inputs.call_count == 2
                assert source.call_count == 1
            assert EQ.terminal_outcome(result) == expected[name]
            results[name] = result

        # An unchanged old result remains usable after source edits. A changed
        # source digest cannot replace the complete fresh mathematical replay.
        changed_binding, snapshot = EQ._implementation_snapshot()
        changed_binding["files"][0]["sha256"] = "0" * 64
        with (
            mock.patch.object(EQ, "_implementation_snapshot", return_value=(changed_binding, snapshot)),
            mock.patch.object(EQ, "_run_kernel", wraps=EQ._run_kernel) as replay,
        ):
            for name in ("equivalent", "distinct", "n_only_nonisomorphic"):
                assert EQ.validate_result(results[name], root=root) is True
            assert replay.call_count == 3
        with mock.patch.object(EQ, "_implementation_snapshot", side_effect=
                               AssertionError("nonterminal read needs no current source")):
            for name in ("incomplete", "matrix", "invalid_based_ring"):
                assert EQ.validate_result(results[name], root=root) is True
        assert results["n_only_nonisomorphic"]["body"]["kernel"][
            "proof_kind"] == (
                "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION")

        mismatched_runtime = copy.deepcopy(
            results["equivalent"]["body"]["runtime_attestation"])
        mismatched_runtime["body"]["thread_environment"][
            "julia_threads"] += 1
        _binding, snapshot = EQ._implementation_snapshot()
        mismatch = EQ._run_kernel(
            EQ._canonical_bytes(candidate),
            EQ._canonical_bytes(references["equivalent"]),
            "braided_fusion_category", mismatched_runtime,
            implementation_snapshot=snapshot,
            environment=EQ._scrubbed_environment(snapshot))
        assert mismatch["outcome"] == "INDETERMINATE"
        assert mismatch["proof_kind"] == "IMPLEMENTATION_FAILURE"

        forged = copy.deepcopy(results["incomplete"])
        forged["body"]["kernel"].update({
            "outcome": "DISTINCT",
            "proof_kind": "EXACT_COMPLETE_CHARACTER_LATTICE_ORBIT_SEPARATION",
            "detail": "forged terminal string without exact replay",
            "evidence": {"based_ring_isomorphism_search_exhausted": True},
        })
        forged["equivalence_record_id"] = EQ._record_id(forged["body"])
        _must_fail(lambda: EQ.validate_result(forged, root=root))

        equivalent_path = os.path.join(root, "references", "equivalent.json")
        original = open(equivalent_path, "rb").read()
        try:
            _write(equivalent_path, references["distinct"])
            _must_fail(lambda: EQ.validate_result(
                results["equivalent"], root=root))
        finally:
            with open(equivalent_path, "wb") as handle:
                handle.write(original)

    print(
        "candidate_equivalence_test: exact equivalent/distinct/N-only, "
        "incomplete/matrix/invalid, runtime, forgery, original evidence after "
        "source changes, single input capture, and binding controls "
        "PASS")


if __name__ == "__main__":
    main()
