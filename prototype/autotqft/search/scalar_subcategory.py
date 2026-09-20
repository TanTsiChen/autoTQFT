"""Full fusion-subcategory proposals from complete scalar braided parents.

Selection is closed under the unit, duals and every tensor-product summand.
All child N/F/R coordinates are retained in the parent's basis. Construction
does not prove either category: the ordinary exact verifier checks the whole
child. The parent reference records provenance, never verification authority.
See EGNO, Tensor Categories, Definition 4.11.1 (full tensor subcategory).
# scientific-ref: EGNO_full_fusion_subcategory@tensor_categories_2015_section_4_11
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from autotqft.evidence import exact_json as CI, reference as REFERENCE
from autotqft.backends import algebraic_products as PRODUCTS
from autotqft.verification import scalar_spec as SPEC
from autotqft.identity import spine as FUSION

FAMILY = "full-fusion-subcategory-of-scalar-braided-presentation@v1"
CONSTRUCTOR_ROUTE = "scalar-full-fusion-subcategory-constructor@v1"
PARAMETER_SCHEMA = "symmetry-scalar-subcategory-parameter@v1-candidate"
STRATUM_SCHEMA = "symmetry-scalar-subcategory-stratum@v1-candidate"
RULESET_SCHEMA = "symmetry-scalar-subcategory-ruleset@v1-candidate"
CONSTRUCTION_SCHEMA = "symmetry-scalar-subcategory-construction@v1-candidate"


def braiding_transparency(parent, *, allow_native=True):
    # scientific-ref:EGNO_centralizer@tensor_categories_2015_section_8_20
    """Exact scalar double-braiding diagnostics, conditional on category validity.

    EGNO, Tensor Categories, Definition 8.20.1: a simple object is transparent
    iff R(b,a;c) R(a,b;c) = 1 on every supported channel. Scalar multiplication
    permits one unordered (a,b) check to cover both orientations. Strict-unit
    channels are implicitly one. The complete pair relation also selects the
    centralizer of any full fusion subcategory by intersecting its simple-object
    rows (EGNO section 8.20). No pivotal, ribbon or physical data is inferred.
    """
    SPEC.validate_complete(parent)
    labels, unit = parent["labels"], parent["unit"]
    positions = {label: index for index, label in enumerate(labels)}
    channels = [(a, b, c) for a, b, c, n in parent["N"] if n]
    support = set(channels)
    if any((b, a, c) not in support for a, b, c in channels):
        raise ValueError("scalar braiding transparency requires commutative fusion support")
    selected = [(a, b, c) for a, b, c in channels
                if a != unit and b != unit and positions[a] <= positions[b]]
    products = PRODUCTS.multiply([
        [parent["R"]["|".join((a, b, c))], parent["R"]["|".join((b, a, c))]]
        for a, b, c in selected], allow_native=allow_native)
    witnesses = {}
    noncentralizing = {a: set() for a in labels}
    for (a, b, c), value in zip(selected, products, strict=True):
        if value != {"rat": [1, 1]}:
            for subject, partner in ((a, b), (b, a)):
                noncentralizing[subject].add(partner)
                witnesses.setdefault(subject, {"partner": partner, "fusion_channel": c,
                                                "double_braiding": value})
    return {
        "transparent_simple_objects": [a for a in labels if a not in witnesses],
        "centralizing_simple_objects": {
            a: [b for b in labels if b not in noncentralizing[a]] for a in labels},
        "nontransparent_witnesses": {a: witnesses[a] for a in labels if a in witnesses},
        "nonzero_fusion_channel_count": len(channels),
        "implicit_unit_channel_count": sum(a == unit or b == unit for a, b, _ in channels),
        "evaluated_nonunit_channel_products": len(selected),
        "scope": "exact scalar double-braiding diagnostics conditional on a separately verified complete category; no ribbon, modular TQFT or physical symmetry claim",
    }


def subcategory_structure(parent):
    """Complete embedded-subcategory selection floor, conditional on validity.

    The existing closure algorithm accounts for every unit/dual/tensor-closed
    simple set. One ambient monodromy computation supplies all centralizers;
    the center of D is D intersect D', not necessarily the ambient center.
    EGNO Corollary 8.20.10 identifies trivial center with non-degeneracy.
    No child is constructed, verified, identified or assigned ribbon data here.
    """
    # scientific-ref:EGNO_centralizer@tensor_categories_2015_section_8_20
    subsets = FUSION.full_fusion_subcategories(parent)
    view = braiding_transparency(parent)
    relation = {a: set(row) for a, row in view["centralizing_simple_objects"].items()}
    rows = []
    for labels in subsets:
        centralizer = set.intersection(*(relation[a] for a in labels))
        center = [a for a in labels if a in centralizer]
        rows.append({"simple_labels": labels, "rank": len(labels),
                     "centralizer_simple_labels": [a for a in parent["labels"] if a in centralizer],
                     "transparent_simple_labels": center,
                     "nondegenerate": center == [parent["unit"]]})
    return {"subcategories": rows, "total_subcategory_count": len(rows),
            "ambient_transparent_simple_labels": view["transparent_simple_objects"],
            "evaluated_nonunit_channel_products": view["evaluated_nonunit_channel_products"],
            "scope": "all embedded full fusion subcategories of this separately verified scalar braided parent; conditional exact N/R structure, not child verification, identity quotient, ribbon/modular TQFT, physical symmetry or ambient category coverage"}


def _selected_labels(parent, simple_labels):
    SPEC.validate_complete(parent)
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


def restrict_spec(parent, simple_labels, *, label_map=None):
    """Materialize a full child, optionally in a specified bijective simple basis.

    Relabelling transports every N/F/R index and the unit. It supplies no
    equivalence to another input, validity or coverage by itself.
    """
    return _restrict_complete_spec(parent, _selected_labels(parent, simple_labels), label_map)


def _restrict_complete_spec(parent, labels, label_map=None):
    """Project an already checked complete parent onto its checked closed labels."""
    selected = set(labels)
    spec = CI.copy_exact(parent)
    spec["labels"] = labels
    spec["N"] = [row for row in spec["N"] if set(row[:3]) <= selected]
    for name in ("F", "R"):
        spec[name] = {key: value for key, value in spec[name].items()
                      if set(key.split("|")) <= selected}
    if label_map is not None:
        if (type(label_map) is not dict or set(label_map) != selected or
                any(type(a) is not str or not a for a in label_map.values()) or
                len(set(label_map.values())) != len(labels)):
            raise ValueError("full-subcategory label transport requires an exact simple-label bijection")
        spec["labels"] = [label_map[a] for a in labels]
        spec["unit"] = label_map[spec["unit"]]
        spec["N"] = [[label_map[a], label_map[b], label_map[c], n] for a, b, c, n in spec["N"]]
        for name in ("F", "R"):
            spec[name] = {"|".join(label_map[a] for a in key.split("|")): value
                          for key, value in spec[name].items()}
    for name in ("ring", "cat"):
        spec[name] = "full-subcategory(" + spec[name] + ")"
    SPEC.validate_complete(spec)
    return spec


def _document(kind, body):
    schema = "symmetry-scalar-subcategory-" + kind + "@v1-candidate"
    digest = hashlib.sha256(CI.canonical_bytes([schema, body])).hexdigest()
    return {"schema": schema, kind + "_id": "symmetry-scalar-subcategory-" + kind + "-sha256-" + digest,
            "body": body}


def _reference(document, kind):
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(document[kind + "_id"], document["schema"], raw), raw


def stratum_document():
    return _document("stratum", {
        "family": FAMILY, "constructor_route": CONSTRUCTOR_ROUTE,
        "parameter_rule": "complete scalar braided parent and a unit/dual/tensor-closed set of its simples",
        "finite": False, "scientific_verdict": "NONE",
        "scope": "one complete full fusion subcategory; no ambient or global search coverage",
    })


def _representation_subset(parent, labels, data):
    """Restrict supplied original-gauge module/basis data, never reconstruct it.

    Check the complete parent label/channel denominator before selecting. These
    are still untrusted construction witnesses, not representation/isometry
    proofs or an identification of the child with all representations of G.
    """
    try:
        data = CI.loads_canonical_document(CI.canonical_bytes(data))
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
            expected = {(a, b, c) for a, b, c, n in parent["N"] if n}
            if (basis["indexing"] != "scalar@v1" or len(keys) != len(set(keys)) or
                    set(keys) != expected or
                    set(basis["object_gram_matrices"]) != set(parent["labels"])):
                raise ValueError("supplied fusion basis omits or repeats parent coordinates")
            def shape(matrix, rows, columns):
                return (type(matrix) is list and len(matrix) == rows and
                        all(type(row) is list and len(row) == columns for row in matrix))
            if any(not shape(basis["object_gram_matrices"][a], n, n) for a, n in dimensions.items()):
                raise ValueError("object Gram matrix shape differs from its supplied module")
            for row, (a, b, c) in zip(channels, keys, strict=True):
                if (not shape(row["injection"], dimensions[a] * dimensions[b], dimensions[c]) or
                        type(row["coordinate_metric"]) is not dict):
                    raise ValueError("fusion injection/metric shape differs from its supplied channel")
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


def build_parameter(parent_id, parent, simple_labels, *, representation_data=None):
    if type(parent_id) is not str or not parent_id or len(parent_id) > 256:
        raise ValueError("subcategory parent needs a retained provenance identifier")
    labels = _selected_labels(parent, simple_labels)
    body = {
        "family": FAMILY, "stratum_id": stratum_document()["stratum_id"],
        "parent": {"retained_root_id": parent_id,
                   "spec": CI.copy_exact(parent)},
        "simple_labels": labels, "requested_output": "complete-exact-nfr-presentation@v1",
        "scientific_verdict": "NONE",
    }
    if representation_data is not None:
        # Keep the full input witness so parameter validation cannot hide a
        # missing unselected channel. No old parameter/record is enriched.
        _representation_subset(parent, labels, representation_data)
        body["parent"]["representation_data"] = CI.copy_exact(representation_data)
    return _document("parameter", body)


def validate_parameter(document):
    try:
        body = document["body"]
        expected = build_parameter(body["parent"]["retained_root_id"],
                                   body["parent"]["spec"], body["simple_labels"],
                                   representation_data=body["parent"].get("representation_data"))
        if CI.canonical_bytes(document) != CI.canonical_bytes(expected):
            raise ValueError("subcategory parameter changed its exact contract")
        return expected
    except (KeyError, TypeError) as exc:
        raise ValueError("invalid full-subcategory parameter") from exc


def parameter_reference(parameter):
    return _reference(validate_parameter(parameter), "parameter")


def stratum_reference():
    return _reference(stratum_document(), "stratum")


def ruleset_reference():
    raw = Path(__file__).read_bytes()
    component = REFERENCE.build("scalar-subcategory-source-sha256-" + hashlib.sha256(raw).hexdigest(),
                                "python-source@v1", raw, media_type="text/plain")
    return _reference(_document("ruleset", {
        "family": FAMILY, "constructor_route": CONSTRUCTOR_ROUTE,
        "parameter_schema": PARAMETER_SCHEMA,
        "rule": "retain every N/F/R coordinate on the closed simple set in the parent basis; check complete child coordinates",
        "scope": "full fusion subcategory, not ambient-category coverage or a physical symmetry action",
        "components": [{"logical_name": "prototype/autotqft/search/scalar_subcategory.py", "artifact": component}],
        "scientific_verdict": "NONE",
    }), "ruleset")


def construct(parameter):
    parameter = validate_parameter(parameter)
    selected = parameter["body"]["simple_labels"]
    parent = parameter["body"]["parent"]["spec"]
    spec = _restrict_complete_spec(parent, selected)
    body = {
        "authority": "deterministic_complete_coordinate_materialization_no_verdict",
        "parameter": _reference(parameter, "parameter")[0], "stratum": stratum_reference()[0],
        "ruleset": ruleset_reference()[0], "constructor_route": CONSTRUCTOR_ROUTE,
        "structural_checks": {"parent_rank": len(parent["labels"]), "child_rank": len(selected),
                              "complete_spec_validated": True},
        "spec": spec, "coordinate_closure": "complete-exact-nfr-materialized-unverified",
        "scientific_verdict": "NONE",
    }
    data = parameter["body"]["parent"].get("representation_data")
    if data is not None:
        body["representation_data"] = _representation_subset(parent, selected, data)
    return _document("construction", body)
