"""Complete scalar/matrix Deligne products in an explicit tensor-product basis.

Two complete factor presentations supply the inputs. The constructor materializes complete
exact N/F or N/F/R of a Deligne product: objects are label pairs, fusion
multiplicities multiply, and every associator and braiding coordinate is the
product of the factor coordinates (unit-input blocks use the strict identity).
Rational and canonically indexed algebraic coordinates use exact products.
Construction is complete coordinate materialization, never validity. Matrix
fusion bases use (left_index - 1) * right_multiplicity + right_index.
The output is mathematical data for the complete verifier, not a research
parameter or a category-validity claim. Direct callers and research methods
use this same operation without registering a construction family.
An explicit tensor-closed set of simple pairs selects a complete full
subcategory directly. Omitting that selection continues to mean the whole
product.
# scientific-ref: EGNO_reverse_braiding_deligne_product@tensor_categories_2015
"""

from __future__ import annotations

from copy import deepcopy
from itertools import product
import json

import jsonschema

from autotqft.evidence import category_contract as CONTRACT
from autotqft.backends import algebraic_products as PRODUCTS
from autotqft.verification import scalar_spec as SPEC

class DeligneProductRejected(ValueError):
    """The parameter, a factor or the selected set is outside the input domain."""


class DeligneProductUnavailable(RuntimeError):
    """Product materialization failed after input checks; no category verdict."""


def _reject(message):
    raise DeligneProductRejected(message)


def _factor_spec(spec, where, *, braided=True):
    try:
        if not isinstance(spec, dict):
            raise ValueError("factor must be a complete presentation object")
        exact = deepcopy(spec)
        if not braided:
            # Forget a supplied braiding explicitly when selecting the NF profile.
            exact["R"] = {}
        if exact.get("indexing") == "scalar@v1":
            (SPEC.validate_complete if braided else SPEC.validate_complete_fusion)(exact)
        else:
            CONTRACT.validate_complete_spec_v3(exact, braided=braided)
        for table in ("F", "R"):
            # Lookup supplies strict-unit identities, so supplied unit values
            # must agree before they can be left implicit in the factor view.
            exact[table] = CONTRACT.symbol_coordinates(exact, table)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise DeligneProductRejected("Deligne factor spec is not complete (%s)" % where) from exc
    return exact


def _product_structure(left, right, simple_pairs):
    """Complete fusion of the selection, without materializing ambient N."""
    positions = [{a: i for i, a in enumerate(spec["labels"])} for spec in (left, right)]
    unit_pair = (left["unit"], right["unit"])
    if simple_pairs is None:
        selected = list(product(left["labels"], right["labels"]))
    else:
        if (not isinstance(simple_pairs, (list, tuple)) or not simple_pairs or
                any(not isinstance(pair, (list, tuple)) or len(pair) != 2 or
                    any(type(a) is not str for a in pair) for pair in simple_pairs)):
            _reject("selected simples must be a nonempty list of label pairs")
        selected = {tuple(pair) for pair in simple_pairs}
        if len(selected) != len(simple_pairs) or any(
                a not in positions[0] or b not in positions[1] for a, b in selected):
            _reject("selected simple pairs repeat or name an unknown factor label")
        if unit_pair not in selected:
            _reject("selected simple pairs omit the unit")
        selected = sorted(selected, key=lambda pair: (positions[0][pair[0]], positions[1][pair[1]]))
    # Preserve factor order and the injective nested-product encoding. Only
    # selected simples need names; names are never parsed back into pairs.
    nested = any("*" in a for spec in (left, right) for a in spec["labels"])
    pairs = {pair: json.dumps(list(pair), ensure_ascii=False, separators=(",", ":"))
             if nested else "*".join(pair) for pair in selected}
    components = {label: pair for pair, label in pairs.items()}
    if len(components) != len(pairs):
        _reject("product label encoding is not injective")
    fusion = []
    for spec in (left, right):
        table = {}
        for a, b, c, m in spec["N"]:
            if m > 0:
                table.setdefault((a, b), []).append((c, m))
        fusion.append(table)
    n, duals = [], dict.fromkeys(selected, 0)
    for a, b in product(selected, repeat=2):
        # Every factor summand participates. An output outside the selection
        # rejects closure; it is never filtered out to manufacture a category.
        for (c1, m1), (c2, m2) in product(
                fusion[0].get((a[0], b[0]), ()), fusion[1].get((a[1], b[1]), ())):
            c = (c1, c2)
            if c not in pairs:
                _reject("selected simple pairs are not tensor closed")
            n.append([pairs[a], pairs[b], pairs[c], m1*m2])
            if c == unit_pair:
                duals[a] += m1*m2
    if simple_pairs is not None and any(value != 1 for value in duals.values()):
        _reject("selected simple pairs are not dual closed")
    return (list(components), pairs[unit_pair], sorted(n), components,
            len(selected) != len(left["labels"])*len(right["labels"]))


def product_spec(left, right, *, simple_pairs=None, braided=True):
    """Materialize the complete product or selected full tensor subcategory.

    Only the selected category's complete F/R universe is constructed. This
    is not a clipped ambient verification; every child equation is still owed.
    """
    if type(braided) is not bool:
        _reject("Deligne product needs an explicit braided boolean")
    left = _factor_spec(left, "left", braided=braided)
    right = _factor_spec(right, "right", braided=braided)
    return _product_complete_specs(left, right, simple_pairs, braided=braided)


def _product_complete_specs(left, right, simple_pairs=None, *, braided=True):
    """Construct and check a whole output from already checked complete factors."""
    labels, unit, n, components, restricted = _product_structure(left, right, simple_pairs)
    # Input selection is checked above; everything below is materialization.
    try:
        matrix = any(factor["indexing"] != "scalar@v1" for factor in (left, right))
        multiplicities = {(a, b, c): m for a, b, c, m in n}
        right_multiplicities = {(a, b, c): m for a, b, c, m in right["N"]}
        fusion = {}
        for a, b, c, m in n:
            fusion.setdefault((a, b), []).append(c)

        def split(indices, channels):
            widths = [right_multiplicities[tuple(components[a][1] for a in channel)]
                      for channel in channels]
            return ([(i - 1) // width + 1 for i, width in zip(indices, widths)],
                    [(i - 1) % width + 1 for i, width in zip(indices, widths)])

        def lookup(factor, kind, parts, indices):
            # Only unit *inputs* trivialize a factor coordinate; unit outputs do not.
            unit, scalar = factor["unit"], factor["indexing"] == "scalar@v1"
            if any(part == unit for part in parts[:3 if kind == "F" else 2]):
                if scalar:
                    fixed = 1
                elif kind == "R":
                    fixed = int(indices[0] == indices[1])
                else:
                    a, b, c, d, e, f = parts
                    alpha, beta, gamma, delta = indices
                    fixed = int((e == b and f == d and beta == gamma) if a == unit else
                                (e == a and f == c and beta == delta) if b == unit else
                                (e == d and f == b and alpha == delta))
                return {"rat": [fixed, 1]}
            key = "|".join(parts + ([] if scalar else [str(i) for i in indices]))
            value = factor[kind].get(key)
            if value is None:
                _reject("Deligne factor coordinate is absent: " + key)
            return value
        nonunit = [x for x in labels if x != unit]
        f = {}
        for a in nonunit:
            for b in nonunit:
                for c in nonunit:
                    for e in fusion.get((a, b), []):
                        for g in fusion.get((b, c), []):
                            for d in fusion.get((e, c), []):
                                if d not in fusion.get((a, g), []):
                                    continue
                                parts = [components[x] for x in (a, b, c, d, e, g)]
                                channels = ((a, b, e), (e, c, d), (b, c, g), (a, g, d))
                                for indices in (product(*(range(1, multiplicities[ch] + 1) for ch in channels))
                                                if matrix else [(1, 1, 1, 1)]):
                                    li, ri = split(indices, channels) if matrix else (indices, indices)
                                    key = "|".join((a, b, c, d, e, g) +
                                                   (tuple(map(str, indices)) if matrix else ()))
                                    f[key] = [lookup(left, "F", [p[0] for p in parts], li),
                                              lookup(right, "F", [p[1] for p in parts], ri)]
        r = {}
        for a in nonunit if braided else []:
            for b in nonunit:
                for c in fusion.get((a, b), []):
                    parts = [components[x] for x in (a, b, c)]
                    channels = ((a, b, c), (b, a, c))
                    for indices in (product(*(range(1, multiplicities.get(ch, 0) + 1) for ch in channels))
                                    if matrix else [(1, 1)]):
                        li, ri = split(indices, channels) if matrix else (indices, indices)
                        key = "|".join((a, b, c) + (tuple(map(str, indices)) if matrix else ()))
                        r[key] = [lookup(left, "R", [p[0] for p in parts], li),
                                  lookup(right, "R", [p[1] for p in parts], ri)]
        values = iter(PRODUCTS.multiply(list(f.values()) + list(r.values()),
            coefficient_fields=(left.get("coefficient_field"), right.get("coefficient_field"))))
        f = {key: next(values) for key in f}
        r = {key: next(values) for key in r}
        spec = {
            "schema": "spec@v3", "indexing": "multiplicity@v2" if matrix else "scalar@v1",
            "labels": labels, "unit": unit, "N": n, "F": f, "R": r,
            "unrecognised": [], "multiplicity_free": all(m <= 1 for a, b, c, m in n),
        }
        for field in ("ring", "cat"):
            if field in left and field in right:
                spec[field] = "stacked(" + left[field] + "," + right[field] + ")"
                if restricted:
                    spec[field] = "tensor-closed(" + spec[field] + ")"
        if not matrix:
            (SPEC.validate_complete if braided else SPEC.validate_complete_fusion)(spec)
        else:
            CONTRACT.validate_complete_spec_v3(spec, braided=braided)
    except Exception as exc:
        raise DeligneProductUnavailable("Deligne product construction did not complete") from exc
    return spec
