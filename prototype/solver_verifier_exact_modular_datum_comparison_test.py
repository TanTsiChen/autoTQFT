#!/usr/bin/env python3
"""Focused complete-fibre controls for exact modular-data comparison."""

import copy
from pathlib import Path
import functools
from unittest.mock import patch

import sympy

from autotqft.evidence import exact_json as CI
import solver_verifier_causal_product_modular_projection_independent as PRODUCT
import solver_verifier_exact_modular_datum_comparison as COMPARISON


HERE = Path(__file__).resolve().parent


def _subject(spec):
    labels = spec["labels"]
    return {
        "labels": list(labels),
        "unit": spec["unit"],
        "N": [list(row) for row in spec["N"]],
        "zero_coefficients_implicit": True,
    }


def _source(kernel, relabel):
    source_labels = [relabel[label] for label in kernel["labels"]]
    inverse = {value: key for key, value in relabel.items()}
    product_s = {
        (row["row_label"], row["column_label"]): row["exact_value"]
        for row in kernel["anyonwiki_convention_s"]}
    return {
        "schema": "exact-labelled-source-modular-datum@v1-candidate",
        "labels": source_labels,
        "unit_label": relabel[kernel["unit_label"]],
        "anyonwiki_convention_s": [
            {
                "row_label": a,
                "column_label": b,
                "exact_value": copy.deepcopy(product_s[
                    (inverse[a], inverse[b])]),
            }
            for a in source_labels for b in source_labels],
        "twist_phases_mod_1": {
            relabel[label]: copy.deepcopy(value)
            for label, value in kernel["twist_phases_mod_1"].items()},
    }


def _relabel_subject(subject, relabel):
    labels = [relabel[label] for label in subject["labels"]]
    return {
        "labels": labels,
        "unit": relabel[subject["unit"]],
        "N": [[relabel[a], relabel[b], relabel[c], value]
              for a, b, c, value in subject["N"]],
        "zero_coefficients_implicit": True,
    }


def _rejects(action):
    try:
        action()
    except (ValueError, RuntimeError):
        return
    raise AssertionError("malformed exact modular comparison was accepted")


def _isolating_reference(polynomial):
    """The generic complete root-order path, independent of explicit formulas."""
    exact = PRODUCT.EXACT
    roots = exact._exact_root_objects(polynomial)
    if all(root.is_real is True for root in roots):
        return sorted(roots)
    projection = exact._realpart_polynomial(
        tuple(map(int, reversed(polynomial.all_coeffs()))))
    ordinals = {root: exact._realpart_ordinal(projection, root) for root in roots}
    return sorted(roots, key=functools.cmp_to_key(
        lambda a, b: exact._compare_roots(a, b, ordinals)))


def check_generic_root_order():
    """Exact known roots qualify ordering, including real/imaginary ties."""
    exact, x = PRODUCT.EXACT, PRODUCT.EXACT._X
    a = sympy.real_root(2, 3)
    b, c = sympy.sqrt((5+sympy.sqrt(5))/2), sympy.sqrt((5-sympy.sqrt(5))/2)
    for expression, expected in (
            (x**3-2, [-a/2-sympy.I*a*sympy.sqrt(3)/2,
                       -a/2+sympy.I*a*sympy.sqrt(3)/2, a]),
            (x**4+5*x*x+5, [-sympy.I*b, -sympy.I*c, sympy.I*c, sympy.I*b]),
            (x**4-5*x*x+5, [-b, -c, c, b]),
            (x**4-x*x-1, [-sympy.sqrt(sympy.GoldenRatio),
                          -sympy.I/sympy.sqrt(sympy.GoldenRatio),
                          sympy.I/sympy.sqrt(sympy.GoldenRatio),
                          sympy.sqrt(sympy.GoldenRatio)])):
        polynomial = sympy.Poly(expression, x)
        with patch.object(exact, "_quadratic_tower_roots", return_value=None):
            actual = exact.canonical_exact_roots(polynomial)
        assert len(actual) == len(expected)
        assert all(polynomial.same_root(a, b) for a, b in zip(actual, expected))
    with patch.object(sympy, "resultant", side_effect=NotImplementedError("no elimination")):
        try:
            exact._realpart_polynomial.__wrapped__((-2, 0, 0, 1))
        except exact.ProductExactAlgebraicOperationalUnavailable:
            pass
        else:
            raise AssertionError("missing exact projection acquired a root order")
    print("GENERIC_EXACT_ROOT_ORDER_PASS real_complex=true imaginary_ties=true failure_unresolved=true", flush=True)


def check_original_modular_consumers():
    """Old R3 examples now consume the complete two-path S/T comparison.

    Complete-category validity precedes projection. Matching modular data is
    still only an invariant match, never a category-equivalence certificate.
    """
    import metamorphic_test as META

    specs, kernels = {}, {}
    for name in ("fibonacci", "ising", "toric_code", "semion", "anti_semion"):
        fixture = "semion" if name == "anti_semion" else name
        original = CI.loads_source_json((HERE / "fixtures/braided" / (fixture + ".json")).read_bytes())
        if name == "anti_semion":
            original["r_symbols"] = {"s|s|1": "-I"}
        specs[name] = META.canonical_spec(original)
        kernels[name] = PRODUCT.project(specs[name])
        # Independent coordinate sums retain the old S-unitarity and complete
        # Verlinde qualification without a second production modular checker.
        labels = specs[name]["labels"]
        values = {(row["row_label"], row["column_label"]): PRODUCT.EXACT.decode(row["exact_value"])
                  for row in kernels[name]["anyonwiki_convention_s"]}
        field = PRODUCT.EXACT.Field(list(values.values()))
        s = {key: field(value) for key, value in values.items()}
        conjugates = {key: field(sympy.conjugate(value)) for key, value in values.items()}
        fusion = {tuple(row[:3]): row[3] for row in specs[name]["N"]}
        for a in labels:
            for b in labels:
                assert sum((s[a,x]*conjugates[b,x] for x in labels), field.zero) == field(int(a == b))
                for c in labels:
                    assert sum((s[a,x]*s[b,x]*conjugates[c,x]/s[specs[name]["unit"],x]
                                for x in labels), field.zero) == field(fusion.get((a,b,c), 0))
    results = []
    for a, b, count, outcome in (
            ("fibonacci", "fibonacci", 1, "COMPATIBLE_FIBRE"),
            ("ising", "ising", 1, "COMPATIBLE_FIBRE"),
            ("toric_code", "toric_code", 2, "COMPATIBLE_FIBRE"),
            ("fibonacci", "ising", 0, "BASED_RING_NONISOMORPHIC"),
            ("semion", "fibonacci", 0, "BASED_RING_NONISOMORPHIC"),
            ("semion", "anti_semion", 0, "EXACT_ASSERTION_NONMATCH")):
        source = _source(kernels[a], {x: x for x in specs[a]["labels"]})
        result = COMPARISON.compare(_subject(specs[a]), source, _subject(specs[b]), kernels[b])
        assert result["outcome"] == outcome and result["compatible_mapping_count"] == count
        assert not result["category_equivalence_authority"]
        if a == b == "toric_code":
            assert result["based_ring_mapping_count"] == 6
        results.append({"left": a, "right": b, "result": result})
        print("ORIGINAL_MODULAR_PASS", a, b, outcome, flush=True)
    # An unavailable exact comparison cannot yield a negative decision.
    with patch.object(PRODUCT.EXACT, "serialize", side_effect=
                      PRODUCT.EXACT.ProductExactAlgebraicOperationalUnavailable("controlled undecidability")):
        _rejects(lambda: COMPARISON.compare(
            _subject(specs[a]), source, _subject(specs[b]), kernels[b]))

    # Search statistics do not belong to the modular mathematical claim.
    # Actually rerun both complete searches, changing only their telemetry;
    # positive, empty-fibre and exact-mismatch results must replay unchanged.
    primary = COMPARISON.FIBRE._complete_primary
    independent = COMPARISON.FIBRE.INDEPENDENT._reconstruct

    def counted(search):
        def execute(*args, **kwargs):
            result = search(*args, **kwargs)
            result["enumerated_candidate_bijection_count"] += 7
            return result
        return execute

    originals = CI.canonical_bytes([specs, kernels, results])
    with patch.object(COMPARISON.FIBRE, "_complete_primary", side_effect=counted(primary)), \
            patch.object(COMPARISON.FIBRE.INDEPENDENT, "_reconstruct", side_effect=counted(independent)):
        for row in results:
            a, b = row["left"], row["right"]
            source = _source(kernels[a], {x: x for x in specs[a]["labels"]})
            assert COMPARISON.replay_result(
                row["result"], _subject(specs[a]), source,
                _subject(specs[b]), kernels[b]) == row["result"]
    assert CI.canonical_bytes([specs, kernels, results]) == originals
    return results


def main():
    check_generic_root_order()
    check_original_modular_consumers()
    labels = ("a", "b")
    values = {(a, b): sympy.sqrt(2) if a == b else -sympy.sqrt(2)
              for a in labels for b in labels}
    with patch.object(PRODUCT.EXACT, "serialize", wraps=PRODUCT.EXACT.serialize) as serialized:
        rows = PRODUCT._matrix_rows(labels, values)
    assert serialized.call_count == 2 and len(rows) == 4
    assert [(row["row_label"], row["column_label"]) for row in rows] == [
        (a, b) for a in labels for b in labels]
    original_last = copy.deepcopy(rows[-1]["exact_value"])
    rows[0]["exact_value"]["coeffs"][0] += 1
    assert rows[-1]["exact_value"] == original_last
    # Compare every primitive root with the generic isolating-root
    # algorithm, not numerical phase sorting. All roots in each selected
    # polynomial are included, with both conjugates and equal real parts.
    exact = PRODUCT.EXACT
    # Preserve embedded coordinates, including proper subfields, rational
    # elements and both signs. No approximate conjugate selector is involved.
    theta = sympy.sqrt(2) + sympy.sqrt(3)
    original_cancel = sympy.cancel

    def reject_coordinate_expansion(value, *args, **kwargs):
        assert not getattr(value, "is_AlgebraicNumber", False)
        return original_cancel(value, *args, **kwargs)

    for coefficients in ([1, 0], [-1, 0], [1, 0, 0], [0], [2, 1]):
        embedded = sympy.AlgebraicNumber(theta, coefficients)
        expected = exact.serialize(embedded.as_expr())
        with patch.object(sympy, "cancel", side_effect=reject_coordinate_expansion):
            assert exact.serialize(embedded) == expected
    unresolved = sympy.AlgebraicNumber(theta, [1, 1])
    for failure in (False, NotImplementedError("missing exact root comparison")):
        options = ({"side_effect": failure} if isinstance(failure, Exception)
                   else {"return_value": failure})
        with patch.object(sympy.Poly, "same_root", **options):
            try:
                exact.serialize(unresolved)
            except exact.ProductExactAlgebraicOperationalUnavailable:
                pass
            else:
                raise AssertionError("missing exact root identity acquired an index")

    for order in (3, 4, 5, 6, 8, 10, 12, 16, 20, 24):
        polynomial = sympy.Poly(sympy.cyclotomic_poly(order, exact._X), exact._X)
        coefficients = tuple(int(v) for v in reversed(polynomial.all_coeffs()))
        reference = _isolating_reference(polynomial)
        actual = exact.canonical_exact_roots(polynomial)
        assert len(actual) == len(reference) == polynomial.degree()
        for index, (a, b) in enumerate(zip(actual, reference), 1):
            assert polynomial.same_root(a, b)
            literal = {"coeffs": list(coefficients), "root_index": index,
                       "root_order": exact.ROOT_ORDER}
            assert exact.serialize(a) == literal
            assert exact.decode(literal) == a

    # Complete bounded coefficient grid, not selected favourable roots. The
    # reference uses the exact isolation/order algorithm, not either the
    # cyclotomic/binomial or quadratic-tower formula. Keep full roundtrips.
    x = exact._X
    roundtrips = {
        tuple(sympy.Poly(expression, x).all_coeffs()) for expression in (
            x*x-x-1, x*x+x-1, 2*x*x+3*x+4, 2*x*x+3*x-4, x*x+2,
            x**4+3*x*x+1, x**4-5*x*x+5, x**4+x*x-1,
            2*x**4+3*x*x-1, 2*x**4+7*x*x+2,
            16*x**4+12*x*x+9, 4*x**4+2*x*x+1,
            4*x**4-2*x*x+1, 81*x**4+18*x*x+4, 9*x**4+3*x*x+1,
            x**4+x+1, x**4+x*x+2, 16*x**8+1, 256*x**8+1,
            2*x**8+3)}
    polynomials = set(roundtrips)
    for degree in (2, 4):
        for a in (1, 2, 3):
            for b in range(-4, 5):
                for c in range(-4, 5):
                    polynomial = sympy.Poly(
                        a*x**degree+b*x**(degree//2)+c, x,
                        domain=sympy.ZZ).primitive()[1]
                    if not polynomial.is_irreducible:
                        continue
                    polynomials.add(tuple(polynomial.all_coeffs()))
    root_count = 0
    print("EXACT_ROOT_ORDER_START", len(polynomials), "complete polynomials", flush=True)
    for coefficients in sorted(polynomials, key=lambda row: (len(row), row)):
        polynomial = sympy.Poly.from_list(coefficients, x, domain=sympy.ZZ)
        if polynomial.degree() > 4:
            print("SCALED_CYCLOTOMIC_ROOTS_START", coefficients, flush=True)
        reference = _isolating_reference(polynomial)
        actual = exact.canonical_exact_roots(polynomial)
        assert len(actual) == len(reference) == polynomial.degree()
        for index, (old, new) in enumerate(zip(reference, actual), 1):
            assert polynomial.same_root(old, new)
            root_count += 1
            if coefficients in roundtrips:
                literal = {"coeffs": list(map(int, reversed(coefficients))),
                           "root_order": exact.ROOT_ORDER, "root_index": index}
                assert exact.serialize(new) == literal
                assert polynomial.same_root(exact.decode(literal), old)
    print("EXACT_ROOT_ORDER_PASS", len(polynomials), root_count, flush=True)
    polynomial = sympy.Poly(x**4+3*x*x+1, x, domain=sympy.ZZ)
    with patch.object(exact, "_quadratic_tower_roots", return_value=None):
        reference = exact.canonical_exact_roots(polynomial)
    with patch.object(PRODUCT.NF, "exact_sign", return_value=None):
        assert exact._quadratic_tower_roots(polynomial) is None
        assert exact.canonical_exact_roots(polynomial) == reference

    # S/T is not a substitute for the category axioms. This malformed semion
    # leaves all derived modular identities unchanged but fails a hexagon.
    a1 = CI.loads_exact_json((HERE.parent / "symmetry" /
        "a1_s1_levels_1_4_release_v1/members/level-0001/artifact.json"
    ).read_text(encoding="utf-8"))
    a1_spec = a1["construction_replay_identity"]["payload"]["candidate"]["spec"]
    PRODUCT.project(a1_spec)
    # A backend's missing certificate must stay operationally unresolved,
    # never become a mathematical profile exclusion or a false-category result.
    def unavailable(action, detail):
        try:
            action()
        except PRODUCT.IndependentProductModularProjectionOperationalUnavailable as error:
            assert detail in str(error)
        else:
            raise AssertionError("missing exact certificate acquired a mathematical verdict")

    with patch.object(PRODUCT.NF, "exact_sign", return_value=None):
        unavailable(lambda: PRODUCT._perron_dimensions(("u",), "u", {("u", "u", "u"): 1}),
                    "Perron-root sign")
    with patch.object(sympy, "real_roots", return_value=[]):
        unavailable(lambda: PRODUCT._perron_dimensions(("u",), "u", {("u", "u", "u"): 1}),
                    "returned no real root")
    # Preserve the two actual Perron sign results; fail at the first norm.
    with patch.object(PRODUCT.NF, "exact_sign", side_effect=[1] * len(a1_spec["labels"]) + [None]):
        unavailable(lambda: PRODUCT.project(a1_spec), "squared-norm sign")
    with patch.object(PRODUCT.NF, "root_of_unity_data", return_value=None):
        unavailable(lambda: PRODUCT.project(a1_spec), "twist torsion")
    original_torsion = PRODUCT.NF.root_of_unity_data
    calls = []

    def no_gauss_certificate(value):
        calls.append(value)
        return None if len(calls) == len(a1_spec["labels"]) + 1 else original_torsion(value)

    with patch.object(PRODUCT.NF, "root_of_unity_data", side_effect=no_gauss_certificate):
        unavailable(lambda: PRODUCT.project(a1_spec), "Gauss torsion")
    assert len(calls) == len(a1_spec["labels"]) + 1
    wrong_associator = copy.deepcopy(a1_spec)
    assert len(wrong_associator["F"]) == 1
    wrong_associator["F"][next(iter(wrong_associator["F"]))] = {"rat": [1, 1]}
    try:
        PRODUCT.project(wrong_associator)
    except PRODUCT.IndependentProductModularProjectionRejected as error:
        assert "hex" in str(error)
    else:
        raise AssertionError("modular identities admitted a false braided category")
    original_replay = PRODUCT.SCALAR.check_braided
    PRODUCT.SCALAR.check_braided = lambda _spec: {"outcome": "UNRESOLVED", "predicate": "number_field"}
    try:
        try:
            PRODUCT.project(a1_spec)
        except PRODUCT.IndependentProductModularProjectionOperationalUnavailable:
            pass
        else:
            raise AssertionError("unresolved category replay became a modular proof")
    finally:
        PRODUCT.SCALAR.check_braided = original_replay

    spec = CI.loads_exact_json((
        HERE / "fixtures" / "scalar_refinement_z3_parent.spec.json"
    ).read_text(encoding="utf-8"))
    product_subject = _subject(spec)
    original_spec = copy.deepcopy(spec)
    expected_tables = {
        table: {key: PRODUCT.EXACT.decode(value)
                for key, value in spec[table].items()} for table in ("F", "R")}
    atom_count = len({CI.canonical_json(value)
                      for table in ("F", "R") for value in spec[table].values()})
    assert atom_count < sum(len(spec[table]) for table in ("F", "R"))

    def full_replay(document):
        assert decoded.call_count == atom_count
        assert document["f_symbols"] == expected_tables["F"]
        assert document["r_symbols"] == expected_tables["R"]
        return original_replay(document)

    # Reuse exact atoms within this call, never the complete-category verdict.
    for _ in range(2):
        with patch.object(PRODUCT.EXACT, "decode", wraps=PRODUCT.EXACT.decode) as decoded:
            with patch.object(PRODUCT.SCALAR, "check_braided", side_effect=full_replay) as replayed:
                product = PRODUCT.project(spec)
        assert replayed.call_count == 1 and spec == original_spec
    # Explicit zero N rows and implicit zeros describe the same tensor; the
    # legacy positive-row checker must receive the same mathematical data.
    dense = copy.deepcopy(spec)
    coefficients = {(a,b,c): n for a,b,c,n in spec["N"]}
    dense["N"] = [[a,b,c,coefficients.get((a,b,c),0)]
                  for a in spec["labels"] for b in spec["labels"] for c in spec["labels"]]
    assert PRODUCT.project(dense) == product
    relabel = {"1": "u", "a": "x", "b": "y"}
    source_subject = _relabel_subject(product_subject, relabel)
    source = _source(product, relabel)
    validation_counts = {"source": 0, "product": 0}
    original_source_validator = COMPARISON.INDEPENDENT.validate_source_datum
    original_product_validator = COMPARISON.PRODUCT.validate_kernel

    def counted_source(value):
        validation_counts["source"] += 1
        return original_source_validator(value)

    def counted_product(value):
        validation_counts["product"] += 1
        return original_product_validator(value)

    COMPARISON.INDEPENDENT.validate_source_datum = counted_source
    COMPARISON.PRODUCT.validate_kernel = counted_product
    try:
        result = COMPARISON.compare(
            source_subject, source, product_subject, product)
    finally:
        COMPARISON.INDEPENDENT.validate_source_datum = original_source_validator
        COMPARISON.PRODUCT.validate_kernel = original_product_validator
    assert validation_counts == {"source": 1, "product": 1}
    # Z3 inversion is a nontrivial based-ring automorphism and this datum is
    # invariant under it.  Both compatible maps must remain in the fibre.
    assert result["based_ring_mapping_count"] == 2
    assert result["compatible_mapping_count"] == 2
    assert result["outcome"] == "COMPATIBLE_FIBRE"
    assert all(row["state"] == "EXACT_MATCH"
               for row in result["mapping_results"])
    assert all(result[key] is False for key in result
               if key.endswith("_authority"))

    with patch.object(COMPARISON.FIBRE.INDEPENDENT, "_subject",
                      wraps=COMPARISON.FIBRE.INDEPENDENT._subject) as parse:
        prepared = COMPARISON.prepare_complete_fibre(source_subject, product_subject)
    assert parse.call_count == 2
    prepared_source = COMPARISON.prepare_source_datum(source)
    prepared_product = COMPARISON.prepare_product_datum(product)
    original_enumerator = COMPARISON.FIBRE.enumerate_complete_fibre
    original_parser = COMPARISON.FIBRE.INDEPENDENT._subject
    original_fibre_validator = COMPARISON.FIBRE.validate_result

    def no_reenumeration(*_args, **_kwargs):
        raise AssertionError("prepared comparison repeated ring mathematics")

    COMPARISON.FIBRE.enumerate_complete_fibre = no_reenumeration
    COMPARISON.FIBRE.INDEPENDENT._subject = no_reenumeration
    COMPARISON.FIBRE.validate_result = no_reenumeration
    COMPARISON.INDEPENDENT.validate_source_datum = no_reenumeration
    COMPARISON.PRODUCT.validate_kernel = no_reenumeration
    try:
        assert CI.canonical_bytes(COMPARISON.compare_prepared(
            source_subject, source, product_subject, product,
            prepared, prepared_source_datum=prepared_source,
            prepared_product_datum=prepared_product)) == CI.canonical_bytes(result)
    finally:
        COMPARISON.FIBRE.enumerate_complete_fibre = original_enumerator
        COMPARISON.FIBRE.INDEPENDENT._subject = original_parser
        COMPARISON.FIBRE.validate_result = original_fibre_validator
        COMPARISON.INDEPENDENT.validate_source_datum = original_source_validator
        COMPARISON.PRODUCT.validate_kernel = original_product_validator
    try:
        prepared._fibre_raw = b"changed"
    except AttributeError:
        pass
    else:
        raise AssertionError("prepared complete fibre was mutable")

    one_s_mismatch = copy.deepcopy(source)
    one_s_mismatch["anyonwiki_convention_s"][1]["exact_value"] = {"rat": [0, 1]}
    mismatch = COMPARISON.compare(
        source_subject, one_s_mismatch, product_subject, product)
    assert mismatch["compatible_mapping_count"] == 0
    assert mismatch["outcome"] == "EXACT_ASSERTION_NONMATCH"
    assert sum(row["s_mismatch_count"] for row in mismatch[
        "mapping_results"]) >= 2
    assert CI.canonical_bytes(COMPARISON.compare_prepared(
        source_subject, one_s_mismatch, product_subject, product,
        prepared)) == CI.canonical_bytes(mismatch)
    detached_subject = copy.deepcopy(source_subject)
    detached_subject["labels"] = list(reversed(detached_subject["labels"]))
    _rejects(lambda: COMPARISON.compare_prepared(
        detached_subject, source, product_subject, product, prepared))
    detached_source_datum = copy.deepcopy(source)
    detached_source_datum["twist_phases_mod_1"]["x"] = [1, 7]
    _rejects(lambda: COMPARISON.compare_prepared(
        source_subject, detached_source_datum, product_subject, product,
        prepared, prepared_source_datum=prepared_source,
        prepared_product_datum=prepared_product))

    stale = copy.deepcopy(result)
    stale["compatible_mapping_fibre"].pop()
    stale["compatible_mapping_count"] -= 1
    _rejects(lambda: COMPARISON.replay_result(
        stale, source_subject, source, product_subject, product))
    escalated = copy.deepcopy(result)
    escalated["category_equivalence_authority"] = True
    _rejects(lambda: COMPARISON.replay_result(
        escalated, source_subject, source, product_subject, product))
    malformed_h = copy.deepcopy(source)
    malformed_h["twist_phases_mod_1"]["x"] = [True, 1]
    _rejects(lambda: COMPARISON.compare(
        source_subject, malformed_h, product_subject, product))
    detached_dual = copy.deepcopy(product)
    detached_dual["dual_labels"] = {"1": "1", "a": "a", "b": "b"}
    _rejects(lambda: COMPARISON.compare(
        source_subject, source, product_subject, detached_dual))

    print(
        "solver_verifier_exact_modular_datum_comparison_test=PASS "
        "z3_complete_ring_maps=2 compatible_maps=2 exact-mismatch-control "
        f"quadratic_tower_polynomials={len(polynomials)} ordered_roots={root_count}")


if __name__ == "__main__":
    main()
