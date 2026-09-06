#!/usr/bin/env python3
"""Focused exact-Hamiltonian controls for the candidate Pauli model family (v2 subject)."""

from __future__ import annotations

import copy
from fractions import Fraction as F
from pathlib import Path

import jsonschema

import canonical_identity as CI
import exact_real_field_candidate as RF
import pauli_hamiltonian_candidate as H


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "prototype" / "schemas" / "exact_pauli_hamiltonian_v2_candidate.schema.json"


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
    Q = H.RATIONAL_FIELD
    one, zero = Q.one(), Q.zero()
    x = {"XI": (one, zero)}
    y = {"YI": (one, zero)}
    product = H.pauli_sum_product(x, y, Q)
    assert product == {"ZI": (zero, one)}                        # X Y = i Z
    assert H.pauli_sum_commutator(x, y, Q) == {"ZI": (zero, one * 2)}  # [X, Y] = 2i Z
    assert H.pauli_sum_commutator(x, {"IZ": (one, zero)}, Q) == {}
    # (X + iY)/2 times (X - iY)/2 = (I - Z)/2: the occupation projector.
    lower = {"X": (one / 2, zero), "Y": (zero, one / 2)}
    raise_ = {"X": (one / 2, zero), "Y": (zero, -one / 2)}
    assert H.pauli_sum_product(raise_, lower, Q) == {"I": (one / 2, zero), "Z": (-one / 2, zero)}


def _complex_sum_matrix_control() -> None:
    """Exact 4x4 tensor matrices qualify sparse complex multiplication."""
    from itertools import product
    for field in (H.RATIONAL_FIELD, RF.pentagonal_trigonometric_field()):
        z, o = field.zero(), field.one()
        def add(a, b): return a[0]+b[0], a[1]+b[1]
        def mul(a, b): return a[0]*b[0]-a[1]*b[1], a[0]*b[1]+a[1]*b[0]
        local = {"I": [[(o,z),(z,z)],[(z,z),(o,z)]],
                 "X": [[(z,z),(o,z)],[(o,z),(z,z)]],
                 "Y": [[(z,z),(z,-o)],[(z,o),(z,z)]],
                 "Z": [[(o,z),(z,z)],[(z,z),(-o,z)]]}
        tensors = {a+b: [[mul(local[a][i//2][j//2],local[b][i%2][j%2])
                          for j in range(4)] for i in range(4)]
                   for a,b in product("IXYZ",repeat=2)}
        def matrix(terms):
            out=[[(z,z) for _ in range(4)] for _ in range(4)]
            for w,c in terms.items():
                for i in range(4):
                    for j in range(4): out[i][j]=add(out[i][j],mul(c,tensors[w][i][j]))
            return out
        def matmul(a,b):
            return [[tuple(sum((mul(a[i][k],b[k][j])[part] for k in range(4)),z)
                           for part in range(2)) for j in range(4)] for i in range(4)]
        r=field.sqrt_of_radicand(2) if field.depth else o
        values=[(z,z),(o,z),(z,-r),(r/o,r+o),(-r,o/3)]
        left={w:values[k%len(values)] for k,w in enumerate(tensors)}
        right={w:values[(3*k+2)%len(values)] for k,w in enumerate(tensors)}
        a,b=matrix(left),matrix(right)
        ab,ba=matmul(a,b),matmul(b,a)
        assert matrix(H.pauli_sum_product(left,right,field))==ab
        difference=[[tuple(ab[i][j][k]-ba[i][j][k] for k in range(2))
                     for j in range(4)] for i in range(4)]
        assert matrix(H.pauli_sum_commutator(left,right,field))==difference
        assert H.pauli_sum_commutator(left,left,field)=={}
    # Even an exactly zero coefficient must retain its declared field check.
    q=H.RATIONAL_FIELD; other=RF.quadratic_field(2)
    for operation in (H.pauli_sum_product,H.pauli_sum_commutator):
        try: operation({"I":(q.one(),other.zero())},{"I":(q.one(),q.zero())},q)
        except RF.ExactRealFieldRejected: pass
        else: raise AssertionError("zero quadrature concealed a different field")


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
    assert first["body"]["subject"]["coefficient_field"] == {"kind": "QQ"}
    assert "energy_scope" not in first["body"]["subject"]
    assert [term["pauli_word"] for term in first["body"]["subject"]["terms"]] == ["YY", "ZZ"]
    assert CI.canonical_bytes(first) == CI.canonical_bytes(
        CI.loads_exact_json(CI.canonical_json(first)))
    # Site labels are identity-bearing: a relabelled or reordered site set is
    # a different subject even when the operator is the same.
    relabeled = H.make_hamiltonian(
        ["b", "a"], [(2, "YY"), ("1/2", "ZZ")], family="different-annotation",
        geometry={"kind": "other"}, boundary="open", parameters={"g": 7})
    assert relabeled["hamiltonian_id"] != second["hamiltonian_id"]
    # Decimal strings are exact rationals; binary floats are not accepted.
    decimal = H.make_hamiltonian(
        ["a"], [("0.1", "X")], family="decimal", geometry={}, boundary="open",
        parameters={})
    assert decimal["body"]["subject"]["terms"][0]["coefficient"] == {
        "numerator": 1, "denominator": 10}
    # The declared coefficient field is identity-bearing even for rational values.
    in_sqrt2 = H.make_hamiltonian(
        ["a", "b"], [(2, "YY"), ("1/2", "ZZ")], family="embedded", geometry={},
        boundary="open", parameters={}, coefficient_field=RF.quadratic_field(2))
    assert in_sqrt2["hamiltonian_id"] != second["hamiltonian_id"]
    validator.validate(in_sqrt2)
    assert in_sqrt2["body"]["subject"]["terms"][0]["coefficient"] == {
        "a": {"numerator": 2, "denominator": 1}, "b": {"numerator": 0, "denominator": 1}}
    # A model binding is provenance outside the identity.
    bound = H.make_hamiltonian(
        ["a", "b"], [(2, "YY"), ("1/2", "ZZ")], family="bound", geometry={},
        boundary="open", parameters={}, model_binding={
            "source_kind": "builtin", "model_id": "toric_code", "source_uri": None,
            "model_snapshot_sha256": "0" * 64, "model_parameters": {"J_e": 1, "J_m": "1"}})
    validator.validate(bound)
    assert bound["hamiltonian_id"] == second["hamiltonian_id"]


def _field_hamiltonian_test(validator) -> None:
    K = RF.quadratic_field(2)
    r2 = K.sqrt_of_radicand(1)
    # Checkerboard-style parameters: t' = 1/(2 + sqrt 2) and a pi/4 hopping phase.
    t_prime = 1 / (2 + r2)
    model = H.make_hamiltonian(
        ["0", "1"], [(-t_prime * (r2 / 2), "XX"), (-t_prime * (r2 / 2), "YY"), ("1/3", "ZZ")],
        family="sqrt2-hopping", geometry={"kind": "pair"}, boundary="open",
        parameters={"t_prime": t_prime, "cos_phi": r2 / 2}, coefficient_field=K)
    validator.validate(model)
    H.validate_hamiltonian(model)
    field = H.hamiltonian_field(model)
    assert field == K
    coefficients = {t["pauli_word"]: H.parse_scalar(t["coefficient"], field)
                    for t in model["body"]["subject"]["terms"]}
    assert coefficients["XX"] == -(2 - r2) / 2 * (r2 / 2) and coefficients["ZZ"] == F(1, 3)
    # Golden-ratio and pentagonal fields (Fibonacci and phi = 0.4 pi parameters).
    G = RF.golden_ratio_field()
    phi = (1 + G.sqrt_of_radicand(1)) / 2
    fib = H.make_hamiltonian(["0"], [(-1 / (1 + phi * phi), "Z")], family="fib-scale",
                             geometry={}, boundary="open", parameters={"D2": 1 + phi * phi},
                             coefficient_field=G)
    validator.validate(fib)
    T = RF.pentagonal_trigonometric_field()
    sin72 = T.sqrt_of_radicand(2) / 4
    cos72 = (T.sqrt_of_radicand(1) - 1) / 4
    haldane = H.make_hamiltonian(
        ["0", "1"], [(-cos72 / 2, "XX"), (-cos72 / 2, "YY"), (-sin72 / 2, "XY"), (sin72 / 2, "YX")],
        family="phase-0.4pi-hopping", geometry={}, boundary="open",
        parameters={"phi_over_pi": "2/5"}, coefficient_field=T)
    validator.validate(haldane)
    assert len(haldane["body"]["subject"]["terms"]) == 4
    # Mixed-field input and irrational parameters in a QQ Hamiltonian are rejected.
    _expect_rejected(lambda: H.make_hamiltonian(
        ["0"], [(r2, "Z")], family="mixed", geometry={}, boundary="open", parameters={}))
    _expect_rejected(lambda: H.make_hamiltonian(
        ["0"], [(1, "Z")], family="mixed", geometry={}, boundary="open",
        parameters={"t": r2}))
    _expect_rejected(lambda: H.make_hamiltonian(
        ["0"], [(1, "Z")], family="bad-field", geometry={}, boundary="open",
        parameters={}, coefficient_field={"kind": "real-quadratic-tower", "radicands": [4]}))
    # Rational helpers stay QQ-only.
    assert H.as_fraction("2/4") == F(1, 2)
    _expect_rejected(lambda: H.as_fraction(r2))
    _expect_rejected(lambda: H.as_fraction(0.5))
    # Element JSON at the wrong depth is a typed contract violation.
    changed = copy.deepcopy(model)
    changed["body"]["subject"]["terms"][0]["coefficient"] = {"numerator": 1, "denominator": 1}
    _expect_rejected(lambda: H.validate_hamiltonian(changed))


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
        assert model["body"]["model_binding"] is None
        assert all(value is False for value in model["body"]["authorities"].values())
    periodic = H.j1_j2_chain(5, boundary="periodic")
    assert len(periodic["body"]["subject"]["terms"]) == 30
    periodic_kitaev = H.kitaev_honeycomb(2, 2, boundary="periodic")
    assert periodic_kitaev["body"]["model_profile"]["geometry"]["bond_counts"] == {
        "x": 4, "y": 4, "z": 4}
    assert len(periodic_kitaev["body"]["subject"]["terms"]) == 12
    assert len(H.kitaev_honeycomb(1, 2, boundary="open")["body"]["subject"]["terms"]) == 3
    custom = H.stabilizer_hamiltonian(["0", "1"], ["XX", "ZZ"], weights=[1, "3/2"])
    validator.validate(custom)


def _model_binding_test(validator) -> None:
    good = {"source_kind": "repository", "model_id": None,
            "source_uri": "repo://lattice_numerics/models/toric_code/model.md",
            "model_snapshot_sha256": None, "model_parameters": {}}
    H.validate_model_binding(good)
    H.validate_model_binding({"source_kind": "external", "model_id": None, "source_uri": None,
                              "model_snapshot_sha256": "a" * 64, "model_parameters": {"Lx": 4}})
    # Exact field-element JSON (nested {a, b} of equal depth over canonical rationals) is accepted.
    half, quarter = {"numerator": 1, "denominator": 2}, {"numerator": -1, "denominator": 4}
    H.validate_model_binding({"source_kind": "builtin", "model_id": "honeycomb_hardcore_boson", "source_uri": None,
                              "model_snapshot_sha256": "a" * 64,
                              "model_parameters": {"t": half, "t_prime": {"a": half, "b": quarter},
                                                   "t_double_prime": {"a": {"a": half, "b": quarter}, "b": {"a": quarter, "b": half}},
                                                   "phi_over_pi": "2/5"}})
    bad_bindings = [
        {"source_kind": "external", "model_id": None, "source_uri": None,
         "model_snapshot_sha256": None, "model_parameters": {"t": {"a": "garbage", "b": "garbage"}}},   # unparsed tower parts
        {"source_kind": "external", "model_id": None, "source_uri": None,
         "model_snapshot_sha256": None, "model_parameters": {"t": {"a": half, "b": {"a": half, "b": quarter}}}},   # unequal depth
        {"source_kind": "external", "model_id": None, "source_uri": None,
         "model_snapshot_sha256": None, "model_parameters": {"t": {"a": half, "b": 0.25}}},   # float leaf
        {"source_kind": "external", "model_id": None, "source_uri": None,
         "model_snapshot_sha256": None, "model_parameters": {"t": True}},                    # Boolean
        {"source_kind": "external", "model_id": None, "source_uri": None,
         "model_snapshot_sha256": None, "model_parameters": {"t": [1, 2]}},                  # list
        {"source_kind": "builtin", "model_id": None, "source_uri": None,
         "model_snapshot_sha256": None, "model_parameters": {}},                   # builtin needs id
        {"source_kind": "builtin", "model_id": "toric_code", "source_uri": "repo://x",
         "model_snapshot_sha256": None, "model_parameters": {}},                   # builtin has no uri
        {"source_kind": "repository", "model_id": None, "source_uri": None,
         "model_snapshot_sha256": None, "model_parameters": {}},                   # repository needs uri
        {"source_kind": "external", "model_id": None, "source_uri": "repo://x",
         "model_snapshot_sha256": None, "model_parameters": {}},                   # external never has uri
        {"source_kind": "external", "model_id": None, "source_uri": None,
         "model_snapshot_sha256": None, "model_parameters": {"t": 0.5}},           # float parameter
        {"source_kind": "external", "model_id": None, "source_uri": None,
         "model_snapshot_sha256": "external-drive/model.md", "model_parameters": {}},   # a path, not a hash
        {"source_kind": "builtin", "model_id": "Toric Code", "source_uri": None,
         "model_snapshot_sha256": None, "model_parameters": {}},                   # bad identifier
        {"source_kind": "builtin", "model_id": "toric_code", "model_parameters": {}},  # missing fields
    ]
    for binding in bad_bindings:
        _expect_rejected(lambda binding=binding: H.validate_model_binding(binding))
        _expect_rejected(lambda binding=binding: H.make_hamiltonian(
            ["0"], [(1, "Z")], family="b", geometry={}, boundary="open", parameters={},
            model_binding=binding))


def _negative_test(validator) -> None:
    _expect_rejected(lambda: H.heisenberg_chain(3, coupling=0.1))
    _expect_rejected(lambda: H.heisenberg_chain(2, boundary="periodic"))
    _expect_rejected(lambda: H.j1_j2_chain(4, boundary="periodic"))
    _expect_rejected(lambda: H.toric_code(1, 2))
    _expect_rejected(lambda: H.stabilizer_hamiltonian(["0"], ["X", "Z"]))
    _expect_rejected(lambda: H.stabilizer_hamiltonian(["0", "1"], ["XX", "XX"]))
    _expect_rejected(lambda: H.stabilizer_hamiltonian(["0", "1"], ["II", "ZZ"]))
    _expect_rejected(lambda: H.stabilizer_hamiltonian(["0", "1"], ["X", "Z"]))
    _expect_rejected(lambda: H.kitaev_honeycomb(1, 2, boundary="periodic"))
    _expect_rejected(lambda: H.kitaev_honeycomb(2, 1, boundary="periodic"))
    _expect_rejected(lambda: H.heisenberg_square(2, 2, boundary="periodic"))
    _expect_rejected(lambda: H.cluster_chain(2))
    _expect_rejected(lambda: H.exchange_graph(["0", "1"], [[0, 0]], jx=1, jy=1, jz=1))
    _expect_rejected(lambda: H.exchange_graph(["0", "1"], [[0, 1], [1, 0]], jx=1, jy=1, jz=1))
    _expect_rejected(lambda: H.make_hamiltonian(
        ["0"], [("1/0", "X")], family="bad", geometry={}, boundary="open", parameters={}))
    _expect_rejected(lambda: H.make_hamiltonian(
        ["0"], [(1, "X")], family="bad", geometry={"g": 0.5}, boundary="open",
        parameters={}))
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
    changed = copy.deepcopy(base)
    changed["body"]["subject"]["energy_scope"] = {"kind": "global-ground-energy"}
    assert not validator.is_valid(changed)
    _expect_rejected(lambda: H.validate_hamiltonian(changed))
    changed = copy.deepcopy(base)
    changed["body"]["subject"]["coefficient_field"] = {"kind": "real-quadratic-tower", "radicands": [2]}
    _expect_rejected(lambda: H.validate_hamiltonian(changed))   # identity and coefficient depth mismatch
    changed = copy.deepcopy(base)
    changed["body"]["checks"]["coefficients_exact_rational"] = True
    assert not validator.is_valid(changed)
    _expect_rejected(lambda: H.validate_hamiltonian(changed))
    changed = copy.deepcopy(base)
    changed["body"]["model_profile"]["family"] = "renamed-without-reminting"
    H.validate_hamiltonian(changed)
    assert changed["hamiltonian_id"] == base["hamiltonian_id"]
    changed = copy.deepcopy(base)
    changed["body"]["subject"]["terms"].reverse()
    _expect_rejected(lambda: H.validate_hamiltonian(changed))


def main() -> None:
    validator = _validator()
    _pauli_algebra_test()
    _complex_sum_matrix_control()
    _canonicalization_test(validator)
    _field_hamiltonian_test(validator)
    _common_models_test(validator)
    _model_binding_test(validator)
    _negative_test(validator)
    print(
        "pauli_hamiltonian_candidate_test: PASS models=10 subject=v2 exact_real_field=true "
        "canonical_subject=true label_sensitive_identity=true field_sensitive_identity=true "
        "model_binding_outside_identity=true degenerate_constructors_rejected=true "
        "unsupported_profiles=explicit authorities=false")


if __name__ == "__main__":
    main()
