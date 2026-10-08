"""Exact full fusion-subcategory restrictions from complete scalar or matrix parents.

Selection is closed under the unit, duals and every tensor-product summand.
All child N/F(/R) coordinates are retained in the parent's basis. Construction
does not prove either category: the ordinary exact verifier checks the whole
child. The parent reference records provenance, never verification authority.
See EGNO, Tensor Categories, Definition 4.11.1 (full tensor subcategory).
# scientific-ref: EGNO_full_fusion_subcategory@tensor_categories_2015_section_4_11
"""

from __future__ import annotations

from copy import deepcopy

import jsonschema

from autotqft.backends.algebraic_products import ExactProductRequiresNative
from autotqft.evidence import exact_json as CI
from autotqft.evidence import category_contract as CONTRACT
from autotqft.verification import scalar_spec as SPEC
from autotqft.identity import spine as SPINE

def subcategory_structure(parent, *, braided=True, start_ordinal=1, limit=None):
    """On-demand embedded-subcategory selection, conditional on validity.

    The existing closure algorithm accounts for every unit/dual/tensor-closed
    simple set. One ambient monodromy computation supplies all centralizers;
    the center of D is D intersect D', not necessarily the ambient center.
    A finite page visits only its prefix and one lookahead, not the whole
    lattice. Total count is unknown until exhaustion. No saved cursor/cache
    or category identity is created. Omitting limit requests the full suffix.
    Unsupported optional arithmetic leaves the selected fusion list available,
    with braiding_transparency explicitly not_computed and no center claims.
    EGNO Corollary 8.20.10 identifies trivial center with non-degeneracy.
    No child is constructed, verified, identified or assigned ribbon data here.
    """
    # scientific-ref:EGNO_centralizer@tensor_categories_2015_section_8_20
    if type(braided) is not bool:
        raise ValueError("subcategory structure needs an explicit braided boolean")
    if (type(start_ordinal) is not int or start_ordinal < 1 or
            (limit is not None and (type(limit) is not int or limit < 1))):
        raise ValueError("subcategory page needs a positive start and optional positive limit")
    rows, total, next_ordinal = [], 0, None
    for ordinal, labels in enumerate(SPINE.iter_full_fusion_subcategories(parent), 1):
        total = ordinal
        if ordinal < start_ordinal:
            continue
        if limit is not None and len(rows) == limit:
            next_ordinal, total = ordinal, None
            break
        rows.append({"simple_labels": labels, "rank": len(labels)})
    result = {"subcategories": rows, "total_subcategory_count": total,
              "enumeration_order": "lectic_parent_basis", "start_ordinal": start_ordinal,
              "returned_count": len(rows), "next_ordinal": next_ordinal,
              "complete_list": start_ordinal == 1 and next_ordinal is None,
              "scope": "selected embedded full fusion subcategories of this separately verified N/F parent; conditional N structure, not child verification, identity, braiding, physical symmetry or ambient category coverage; total count unknown until exhaustion"}
    if not braided:
        return result
    try:
        view = SPINE.braiding_transparency(parent)
    except ExactProductRequiresNative as exc:
        result["braiding_transparency"] = {"status": "not_computed", "reason": str(exc)}
        result["scope"] += "; transparency, centralizers and nondegeneracy are uncomputed, not negative"
        return result
    relation = {a: set(row) for a, row in view["centralizing_simple_objects"].items()}
    for row in result["subcategories"]:
        labels = row["simple_labels"]
        centralizer = set.intersection(*(relation[a] for a in labels))
        center = [a for a in labels if a in centralizer]
        row.update(centralizer_simple_labels=[a for a in parent["labels"] if a in centralizer],
                   transparent_simple_labels=center, nondegenerate=center == [parent["unit"]])
    return {**result,
            "ambient_transparent_simple_labels": view["transparent_simple_objects"],
            "evaluated_nonunit_channel_products": view["evaluated_nonunit_channel_products"],
            "scope": "selected embedded full fusion subcategories of this separately verified braided parent; conditional exact N/R structure, not child verification, identity quotient, ribbon/modular TQFT, physical symmetry or ambient category coverage; total count unknown until exhaustion"}


def validate_complete(parent, braided):
    try:
        if parent.get("indexing") == "scalar@v1":
            (SPEC.validate_complete if braided else SPEC.validate_complete_fusion)(parent)
        else:
            CONTRACT.validate_complete_spec_v3(parent, braided=braided)
    except jsonschema.ValidationError as exc:
        raise ValueError("subcategory requires complete exact coordinates of its declared profile") from exc


def selected_labels(parent, simple_labels):
    if (type(simple_labels) is not list or not simple_labels or
            any(type(label) is not str for label in simple_labels) or
            len(set(simple_labels)) != len(simple_labels)):
        raise ValueError("subcategory selection must be a nonempty list of distinct labels")
    selected = set(simple_labels)
    if not selected <= set(parent["labels"]) or parent["unit"] not in selected:
        raise ValueError("subcategory selection must contain the parent unit and only parent labels")
    if any(n > 0 and a in selected and b in selected and c not in selected
           for a, b, c, n in parent["N"]):
        raise ValueError("subcategory selection is not tensor closed")
    coefficients = {(a, b, c): n for a, b, c, n in parent["N"]}
    unit = parent["unit"]
    for a in selected:
        left = {b for b in parent["labels"] if coefficients.get((b, a, unit), 0) > 0}
        right = {b for b in parent["labels"] if coefficients.get((a, b, unit), 0) > 0}
        if len(left) != 1 or left != right or not left <= selected:
            raise ValueError("subcategory selection does not retain the unique two-sided dual")
    return [label for label in parent["labels"] if label in selected]


class SubcategoryInputRejected(ValueError):
    """The supplied parent or simple-set selection is not a complete input."""


def validate_selection(parent, simple_labels, *, braided=True):
    try:
        validate_complete(parent, braided)
        return selected_labels(parent, simple_labels)
    except (KeyError, TypeError, ValueError) as exc:
        raise SubcategoryInputRejected(str(exc)) from exc


def restrict_spec(parent, simple_labels, *, label_map=None, braided=True):
    """Materialize a full child, optionally in a specified bijective simple basis.

    Relabelling transports every N/F/R index and the unit. It supplies no
    equivalence to another input, validity or coverage by itself.
    """
    labels = validate_selection(parent, simple_labels, braided=braided)
    return _restrict_complete_spec(parent, labels, label_map, braided)


def check_restriction(parent, simple_labels, spec):
    """Check recorded full-child coordinates, without a current constructor.

    This proves the selection/basis relation, not parent or child validity.
    Their complete proofs remain separate. Presentation names are diagnostic.
    """
    labels = selected_labels(parent, simple_labels)
    selected = set(labels)
    if (spec.get("labels") != labels or any(spec.get(key) != parent[key] for key in (
            "schema", "indexing", "unit")) or
            CONTRACT.fusion_coefficients(labels, spec["N"]) != {
                key: value for key, value in CONTRACT.fusion_coefficients(
                    parent["labels"], parent["N"]).items() if set(key) <= selected}):
        raise ValueError("recorded child differs from the selected parent coordinates")
    for name, arity in (("F", 6), ("R", 3)):
        projected = dict(parent, **{name: {
            key: value for key, value in parent[name].items()
            if set(key.split("|")[:arity]) <= selected}})
        if CONTRACT.symbol_coordinates(spec, name) != CONTRACT.symbol_coordinates(projected, name):
            raise ValueError("recorded child changed a parent coordinate")


def _restrict_complete_spec(parent, labels, label_map=None, braided=True):
    """Project an already checked complete parent onto its checked closed labels."""
    selected = set(labels)
    # Project before detaching: no discarded ambient F/R value is copied.
    # Complete parent accounting and all-summand closure were checked above.
    spec = dict(parent, labels=labels,
                N=[row for row in parent["N"] if set(row[:3]) <= selected])
    for name, arity in (("F", 6), ("R", 3)):
        spec[name] = {key: value for key, value in parent[name].items()
                      if set(key.split("|")[:arity]) <= selected}
    spec = deepcopy(spec)
    if label_map is not None:
        if (type(label_map) is not dict or set(label_map) != selected or
                any(type(a) is not str or not a for a in label_map.values()) or
                len(set(label_map.values())) != len(labels)):
            raise ValueError("full-subcategory label transport requires an exact simple-label bijection")
        spec["labels"] = [label_map[a] for a in labels]
        spec["unit"] = label_map[spec["unit"]]
        spec["N"] = [[label_map[a], label_map[b], label_map[c], n] for a, b, c, n in spec["N"]]
        for name, arity in (("F", 6), ("R", 3)):
            transported = {}
            for key, value in spec[name].items():
                parts = key.split("|")
                transported["|".join([label_map[a] for a in parts[:arity]] + parts[arity:])] = value
            spec[name] = transported
    for name in ("ring", "cat"):
        if name in spec:
            spec[name] = "full-subcategory(" + spec[name] + ")"
    validate_complete(spec, braided)
    return spec


def restrict_representation(parent, labels, data):
    """Restrict supplied original-gauge module/basis data, never reconstruct it.

    Check the complete parent label/channel denominator before selecting. These
    are still untrusted construction witnesses, not representation/isometry
    proofs or an identification of the child with all representations of G.
    """
    try:
        data = deepcopy(data)
        modules = data["simple_modules"]
        by_label = {row["label"]: row for row in modules}
        if (type(data["group"]) is not dict or len(by_label) != len(modules) or
                set(by_label) != set(parent["labels"])):
            raise ValueError("representation data does not contain every parent simple exactly once")
        dimensions = {a: row["vector_space_dimension"] for a, row in by_label.items()}
        if any(type(n) is not int or n < 1 for n in dimensions.values()):
            raise ValueError("module dimensions must be positive integers")
        data["simple_modules"] = [by_label[a] for a in labels]
        if "fusion_basis" in data:
            basis = data["fusion_basis"]
            channels = basis["channels"]
            if any(type(row["labels"]) is not list or len(row["labels"]) != 3 for row in channels):
                raise ValueError("fusion channels must name three simple labels")
            keys = [tuple(row["labels"]) for row in channels]
            expected = {(a, b, c): n for a, b, c, n in parent["N"] if n}
            matrix = basis["indexing"] == "multiplicity@v2"
            if (basis["indexing"] not in ("scalar@v1", "multiplicity@v2") or
                    (not matrix and any(n != 1 for n in expected.values())) or
                    len(keys) != len(set(keys)) or set(keys) != set(expected) or
                    set(basis["object_gram_matrices"]) != set(parent["labels"])):
                raise ValueError("supplied fusion basis omits or repeats parent coordinates")
            def shape(matrix, rows, columns):
                if not (type(matrix) is list and len(matrix) == rows and
                        all(type(row) is list and len(row) == columns for row in matrix)):
                    return False
                # Only actual coefficients are exact literals. Research notes
                # elsewhere in this open record do not select a proof route.
                CI.reject_floats(matrix)
                return True
            if any(not shape(basis["object_gram_matrices"][a], n, n) for a, n in dimensions.items()):
                raise ValueError("object Gram matrix shape differs from its supplied module")
            for row, (a, b, c) in zip(channels, keys, strict=True):
                injections = row["injections"] if matrix else [row["injection"]]
                n = expected[a,b,c]
                if (type(injections) is not list or len(injections) != n or
                        any(not shape(m, dimensions[a]*dimensions[b], dimensions[c]) for m in injections) or
                        (not shape(row["coordinate_metric"],n,n) if matrix else
                         type(row["coordinate_metric"]) is not dict)):
                    raise ValueError("fusion injection/metric shape differs from its supplied channel")
                if not matrix:
                    CI.reject_floats(row["coordinate_metric"])
            selected = set(labels)
            basis["channels"] = [row for row in channels if set(row["labels"]) <= selected]
            basis["object_gram_matrices"] = {a: basis["object_gram_matrices"][a] for a in labels}
        data["scope"] = (
            "Supplied original-gauge modules and optional splitting/metric candidates restricted "
            "to a full fusion subcategory. The original construction group is retained, not "
            "identified with the child's entire representation category or a physical symmetry. "
            "Representation laws, F/R isometry, ribbon and physical qualifications are separate.")
        return data
    except (KeyError, TypeError) as exc:
        raise ValueError("malformed supplied parent representation data") from exc
