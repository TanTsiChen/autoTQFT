"""Full fusion-subcategory proposals from complete scalar or matrix parents.

Selection is closed under the unit, duals and every tensor-product summand.
All child N/F(/R) coordinates are retained in the parent's basis. Construction
does not prove either category: the ordinary exact verifier checks the whole
child. The parent reference records provenance, never verification authority.
See EGNO, Tensor Categories, Definition 4.11.1 (full tensor subcategory).
# scientific-ref: EGNO_full_fusion_subcategory@tensor_categories_2015_section_4_11
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import jsonschema

from autotqft.backends.algebraic_products import ExactProductRequiresNative
from autotqft.evidence import exact_json as CI, reference as REFERENCE
from autotqft.evidence import category_contract as CONTRACT
from autotqft.verification import scalar_spec as SPEC
from autotqft.identity import spine as SPINE

def subcategory_structure(parent, *, braided=True):
    """Complete embedded-subcategory selection floor, conditional on validity.

    The existing closure algorithm accounts for every unit/dual/tensor-closed
    simple set. One ambient monodromy computation supplies all centralizers;
    the center of D is D intersect D', not necessarily the ambient center.
    Unsupported optional arithmetic leaves the full fusion list available,
    with braiding_transparency explicitly not_computed and no center claims.
    EGNO Corollary 8.20.10 identifies trivial center with non-degeneracy.
    No child is constructed, verified, identified or assigned ribbon data here.
    """
    # scientific-ref:EGNO_centralizer@tensor_categories_2015_section_8_20
    if type(braided) is not bool:
        raise ValueError("subcategory structure needs an explicit braided boolean")
    subsets = SPINE.full_fusion_subcategories(parent)
    result = {"subcategories": [{"simple_labels": labels, "rank": len(labels)} for labels in subsets],
              "total_subcategory_count": len(subsets),
              "scope": "all embedded full fusion subcategories of this separately verified N/F parent; conditional N structure, not child verification, identity, braiding, physical symmetry or ambient category coverage"}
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
            "scope": "all embedded full fusion subcategories of this separately verified braided parent; conditional exact N/R structure, not child verification, identity quotient, ribbon/modular TQFT, physical symmetry or ambient category coverage"}


def _validate_complete(parent, braided):
    try:
        if parent.get("indexing") == "scalar@v1":
            (SPEC.validate_complete if braided else SPEC.validate_complete_fusion)(parent)
        else:
            CONTRACT.validate_complete_spec_v3(parent, braided=braided)
    except jsonschema.ValidationError as exc:
        raise ValueError("subcategory requires complete exact coordinates of its declared profile") from exc


def _selected_labels(parent, simple_labels, braided):
    _validate_complete(parent, braided)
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


def restrict_spec(parent, simple_labels, *, label_map=None, braided=True):
    """Materialize a full child, optionally in a specified bijective simple basis.

    Relabelling transports every N/F/R index and the unit. It supplies no
    equivalence to another input, validity or coverage by itself.
    """
    return _restrict_complete_spec(parent, _selected_labels(parent, simple_labels, braided), label_map, braided)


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
    spec = CI.copy_exact(spec)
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
        spec[name] = "full-subcategory(" + spec[name] + ")"
    _validate_complete(spec, braided)
    return spec


def _reference(document, kind):
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(document[kind + "_id"], document["schema"], raw), raw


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
            expected = {(a, b, c): n for a, b, c, n in parent["N"] if n}
            matrix = basis["indexing"] == "multiplicity@v2"
            if (basis["indexing"] not in ("scalar@v1", "multiplicity@v2") or
                    (not matrix and any(n != 1 for n in expected.values())) or
                    len(keys) != len(set(keys)) or set(keys) != set(expected) or
                    set(basis["object_gram_matrices"]) != set(parent["labels"])):
                raise ValueError("supplied fusion basis omits or repeats parent coordinates")
            def shape(matrix, rows, columns):
                return (type(matrix) is list and len(matrix) == rows and
                        all(type(row) is list and len(row) == columns for row in matrix))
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


class _Subcategory:
    """One restriction algorithm with explicit retained scalar and NF/NFR contracts."""

    def __init__(self, name, *, braided):
        self.name, self.braided = name, braided
        self.FAMILY = "full-fusion-subcategory-of-%s-presentation@v1" % (
            "scalar-braided" if name == "scalar" else name)
        self.CONSTRUCTOR_ROUTE = name + "-full-fusion-subcategory-constructor@v1"
        self.PRESENTATION_PROFILE = "complete-exact-%s-presentation@v1" % ("nfr" if braided else "nf")
        for kind in ("parameter", "stratum", "ruleset", "construction"):
            setattr(self, kind.upper() + "_SCHEMA", "symmetry-" + name + "-subcategory-" + kind + "@v1-candidate")

    def _document(self, kind, body):
        schema = getattr(self, kind.upper() + "_SCHEMA")
        digest = hashlib.sha256(CI.canonical_bytes([schema, body])).hexdigest()
        return {"schema": schema, kind + "_id": "symmetry-" + self.name + "-subcategory-" + kind + "-sha256-" + digest,
                "body": body}

    def stratum_document(self):
        return self._document("stratum", {
            "family": self.FAMILY, "constructor_route": self.CONSTRUCTOR_ROUTE,
            "parameter_rule": ("complete scalar braided parent and a unit/dual/tensor-closed set of its simples"
                               if self.name == "scalar" else
                               "complete scalar or matrix " + ("braided" if self.braided else "fusion") +
                               " parent and a unit/dual/tensor-closed set of its simples"),
            "finite": False, "scientific_verdict": "NONE",
            "scope": "one complete full fusion subcategory; no ambient or global search coverage",
        })

    def build_parameter(self, parent_id, parent, simple_labels, *, representation_data=None):
        if type(parent_id) is not str or not parent_id or len(parent_id) > 256:
            raise ValueError("subcategory parent needs a retained provenance identifier")
        if self.name == "scalar" and parent.get("indexing") != "scalar@v1":
            raise ValueError("scalar subcategory contract requires scalar@v1")
        labels = _selected_labels(parent, simple_labels, self.braided)
        body = {
            "family": self.FAMILY, "stratum_id": self.stratum_document()["stratum_id"],
            "parent": {"retained_root_id": parent_id, "spec": CI.copy_exact(parent)},
            "simple_labels": labels, "requested_output": self.PRESENTATION_PROFILE,
            "scientific_verdict": "NONE",
        }
        if representation_data is not None:
            # Retain the whole optional witness as proposal data. Its narrower
            # restriction checks belong to construction enrichment, not the
            # independent complete N/F(/R) parameter's admissibility.
            body["parent"]["representation_data"] = CI.copy_exact(representation_data)
        return self._document("parameter", body)

    def validate_parameter(self, document):
        try:
            body = document["body"]
            expected = self.build_parameter(body["parent"]["retained_root_id"],
                                           body["parent"]["spec"], body["simple_labels"],
                                           representation_data=body["parent"].get("representation_data"))
            if CI.canonical_bytes(document) != CI.canonical_bytes(expected):
                raise ValueError("subcategory parameter changed its exact contract")
            return expected
        except (KeyError, TypeError) as exc:
            raise ValueError("invalid full-subcategory parameter") from exc

    def parameter_reference(self, parameter):
        return _reference(self.validate_parameter(parameter), "parameter")

    def check_presentation(self, parameter, spec):
        """Check recorded child membership without reconstructing a category.

        This binds proposal provenance, not parent validity. Complete positive
        child verification is required independently by the evidence reader.
        """
        body = parameter["body"]
        parent, labels = body["parent"]["spec"], body["simple_labels"]
        if _selected_labels(parent, labels, self.braided) != labels:
            raise ValueError("recorded selection is not in the parent simple order")
        selected = set(labels)
        if (spec.get("labels") != labels or any(spec.get(key) != parent[key] for key in (
                "schema", "indexing", "unit", "multiplicity_free", "unrecognised")) or
                any(spec.get(key) != "full-subcategory(" + parent[key] + ")" for key in ("ring", "cat")) or
                spec.get("N") != [row for row in parent["N"] if set(row[:3]) <= selected]):
            raise ValueError("recorded child differs from the selected parent coordinates")
        for name, arity in (("F", 6), ("R", 3)):
            count = 0
            for key, value in parent[name].items():
                if set(key.split("|")[:arity]) <= selected:
                    count += 1
                    if spec[name].get(key) != value:
                        raise ValueError("recorded child changed a parent coordinate")
            if len(spec[name]) != count:
                raise ValueError("recorded child contains nonselected coordinates")

    def stratum_reference(self):
        return _reference(self.stratum_document(), "stratum")

    def ruleset_reference(self):
        raw = Path(__file__).read_bytes()
        component = REFERENCE.build("subcategory-source-sha256-" + hashlib.sha256(raw).hexdigest(),
                                    "python-source@v1", raw, media_type="text/plain")
        return _reference(self._document("ruleset", {
            "family": self.FAMILY, "constructor_route": self.CONSTRUCTOR_ROUTE,
            "parameter_schema": self.PARAMETER_SCHEMA,
            "rule": "retain every N/F(/R) coordinate and multiplicity index on the closed simple set in the parent basis; check complete child coordinates",
            "scope": "full fusion subcategory, not ambient-category coverage or a physical symmetry action",
            "components": [{"logical_name": "prototype/autotqft/search/subcategory.py", "artifact": component}],
            "scientific_verdict": "NONE",
        }), "ruleset")

    def construct(self, parameter):
        parameter = self.validate_parameter(parameter)
        selected = parameter["body"]["simple_labels"]
        parent = parameter["body"]["parent"]["spec"]
        spec = _restrict_complete_spec(parent, selected, braided=self.braided)
        body = {
            "authority": "deterministic_complete_coordinate_materialization_no_verdict",
            "parameter": _reference(parameter, "parameter")[0], "stratum": self.stratum_reference()[0],
            "ruleset": self.ruleset_reference()[0], "constructor_route": self.CONSTRUCTOR_ROUTE,
            "structural_checks": {"parent_rank": len(parent["labels"]), "child_rank": len(selected),
                                  "complete_spec_validated": True},
            "spec": spec, "coordinate_closure": "complete-exact-%s-materialized-unverified" % ("nfr" if self.braided else "nf"),
            "scientific_verdict": "NONE",
        }
        data = parameter["body"]["parent"].get("representation_data")
        if data is not None:
            try:
                body["representation_data"] = _representation_subset(parent, selected, data)
            except ValueError as exc:
                body["representation_data_unavailable"] = {
                    "reason": str(exc),
                    "scope": "Supplied parent metadata cannot support a restricted module/basis view. Original data remains in the parameter; complete child N/F(/R) still requires its own verification."}
        return self._document("construction", body)


SCALAR = _Subcategory("scalar", braided=True)
FUSION = _Subcategory("fusion", braided=False)
BRAIDED = _Subcategory("braided", braided=True)
