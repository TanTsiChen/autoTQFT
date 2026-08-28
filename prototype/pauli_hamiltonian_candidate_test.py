#!/usr/bin/env python3
"""Focused exact-Hamiltonian controls for the candidate Pauli model family."""

from __future__ import annotations

import copy
from pathlib import Path

import jsonschema

import canonical_identity as CI
import pauli_hamiltonian_candidate as H


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "prototype" / "schemas" / "exact_pauli_hamiltonian_v1_candidate.schema.json"


def _validator():
    schema = CI.loads_exact_json(SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _expect_rejected(callback) -> None:
    try:
        callback()
    except H.PauliHamiltonianRejected:
        return
    raise AssertionError("malformed Hamiltonian input was accepted")


def _pauli_algebra_test() -> None:
    assert H.multiply_pauli_words("X", "Y") == ((0, 1), "Z")
    assert H.multiply_pauli_words("Y", "X") == ((0, -1), "Z")
    assert H.multiply_pauli_words("XYZ", "XYZ") == ((1, 0), "III")
    assert H.multiply_pauli_words("XI", "IZ") == ((1, 0), "XZ")
    assert H.multiply_pauli_words("IZ", "XI") == ((1, 0), "XZ")


def _canonicalization_test(validator) -> None:
    first = H.make_hamiltonian(
        ["a", "b"], [(1, "XX"), ("1/2", "ZZ"), (-1, "XX"), (2, "YY")],
        family="canonical-control", geometry={"kind": "explicit", "ordinal": 1},
        boundary="custom-finite", parameters={"g": "2/3"})
    second = H.make_hamiltonian(
        ["a", "b"], [(2, "YY"), ("1/2", "ZZ")],
        family="different-annotation", geometry={"kind": "other"},
        boundary="open", parameters={"g": 7})
    validator.validate(first)
    validator.validate(second)
    assert first["hamiltonian_id"] == second["hamiltonian_id"]
    assert first["body"]["subject"] == second["body"]["subject"]
    assert [term["pauli_word"] for term in first["body"]["subject"]["terms"]] == ["YY", "ZZ"]
    assert CI.canonical_bytes(first) == CI.canonical_bytes(
        CI.loads_exact_json(CI.canonical_json(first)))


def _common_models_test(validator) -> None:
    models = {
        "heisenberg": (H.heisenberg_chain(4), 9),
        "heisenberg-square": (H.heisenberg_square(2, 2), 12),
        "j1-j2": (H.j1_j2_chain(4), 15),
        "j1-j2-square": (H.j1_j2_square(2, 2), 18),
        "tfim": (H.transverse_field_ising_chain(4), 7),
        "xy": (H.xy_chain(4), 6),
        "xxz": (H.xxz_chain(4), 9),
        "kitaev": (H.kitaev_honeycomb(2, 2), 12),
        "toric": (H.toric_code(2, 2), 8),
        "cluster": (H.cluster_chain(5), 3),
    }
    for name, (model, term_count) in models.items():
        H.validate_hamiltonian(model)
        validator.validate(model)
        assert len(model["body"]["subject"]["terms"]) == term_count, name
        assert all(value is False for value in model["body"]["authorities"].values())
    periodic = H.j1_j2_chain(5, boundary="periodic")
    assert len(periodic["body"]["subject"]["terms"]) == 30
    custom = H.stabilizer_hamiltonian(["0", "1"], ["XX", "ZZ"], weights=[1, "3/2"])
    validator.validate(custom)


def _negative_test(validator) -> None:
    _expect_rejected(lambda: H.heisenberg_chain(3, coupling=0.1))
    _expect_rejected(lambda: H.heisenberg_chain(2, boundary="periodic"))
    _expect_rejected(lambda: H.j1_j2_chain(4, boundary="periodic"))
    _expect_rejected(lambda: H.toric_code(1, 2))
    _expect_rejected(lambda: H.stabilizer_hamiltonian(["0"], ["X", "Z"]))
    _expect_rejected(lambda: H.make_hamiltonian(
        ["0"], [(0, "X")], family="zero", geometry={},
        boundary="open", parameters={"x": 1}))
    assert H.profile_support(H.ALGEBRA_PROFILE)["status"] == "SUPPORTED"
    for profile in ("qudit@v2", "fermion@v1", "orbital@v1", "unknown@v1"):
        assert H.profile_support(profile)["status"] == "UNSUPPORTED_PROFILE"

    base = H.transverse_field_ising_chain(3)
    changed = copy.deepcopy(base)
    changed["body"]["authorities"]["rv1_authority"] = True
    assert not validator.is_valid(changed)
    _expect_rejected(lambda: H.validate_hamiltonian(changed))
    changed = copy.deepcopy(base)
    changed["body"]["subject"]["terms"][0]["coefficient"] = {
        "numerator": 2, "denominator": 2}
    assert validator.is_valid(changed)
    _expect_rejected(lambda: H.validate_hamiltonian(changed))


def main() -> None:
    validator = _validator()
    _pauli_algebra_test()
    _canonicalization_test(validator)
    _common_models_test(validator)
    _negative_test(validator)
    print(
        "pauli_hamiltonian_candidate_test: PASS models=10 exact_rational=true "
        "canonical_subject=true unsupported_profiles=explicit authorities=false")


if __name__ == "__main__":
    main()
