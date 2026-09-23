"""Representation-based proposal domains sharing complete construction accounting.

The dihedral window retains its original ten parameters and symmetric-braiding
scope. Selected untwisted and cyclic-inflation S3/A4 doubles use the same
graded-module construction, including A4's matrix channels; neither is an enumeration of doubles or a
physical TQFT/symmetry-action qualification.
The S4-ring pair selects ordinary representations or a coherent three-fermion
equivariantization; the latter changes tensor products and F, not only R.
The existing mathematical constructors, ordinary verifier and identity remain
separate; no family name or proposed parameter supplies validity authority.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from autotqft.completion import representations as REP
from autotqft.evidence import exact_json as CI, reference as REFERENCE

_REPO = Path(__file__).resolve().parents[3]
_MISSING = object()


class RepresentationConstructor:
    """Explicit complete construction domains, not a constructor plugin API."""

    ROTATION_ORDERS = tuple(range(3, 13))
    S4_CONSTRUCTIONS = ("representation", "three-fermion-equivariantization")

    def __init__(self, key):
        if key not in ("dihedral-representation", "s3-drinfeld-double", "a4-drinfeld-double", "s4-tensor-constructions",
                       "s3-cyclic-twisted-double", "a4-cyclic-twisted-double"):
            raise ValueError("unsupported representation proposal domain")
        self.key = key
        self._dihedral = key == "dihedral-representation"
        self._s4 = key == "s4-tensor-constructions"
        self._twisted = key.endswith("-cyclic-twisted-double")
        self._double_group = "A4" if key.startswith("a4-") else "S3"
        self.INDEXING = "multiplicity@v2" if self._double_group == "A4" else "scalar@v1"
        self._quotient_order = 3 if self._double_group == "A4" else 2
        self._prefix = "symmetry-" + key + "-"
        self.FAMILY = ("dihedral-representation-rotation-orders-3-through-12@v1"
                       if self._dihedral else
                       "s4-ring-representation-and-three-fermion-equivariantization@v1"
                       if self._s4 else self._double_group.lower()+"-cyclic-inflation-twisted-double@v1"
                       if self._twisted else self._double_group.lower()+"-untwisted-drinfeld-double@v1")
        self.CONSTRUCTOR_ROUTE = "exact-" + key + "-constructor@v1"
        self.INPUT_KEYS = (("rotation_order",) if self._dihedral else
                           ("construction",) if self._s4 else ("cyclic_cocycle",) if self._twisted else ())
        for kind in ("parameter", "stratum", "ruleset", "construction"):
            setattr(self, kind.upper() + "_SCHEMA", self._prefix + kind + "@v1-candidate")

    def _document(self, kind, body):
        schema = getattr(self, kind.upper() + "_SCHEMA")
        digest = hashlib.sha256(CI.canonical_bytes([schema, body])).hexdigest()
        return {"schema": schema, kind + "_id": self._prefix + kind + "-sha256-" + digest,
                "body": body}

    @staticmethod
    def _reference(document, kind):
        raw = CI.canonical_bytes(document)
        return REFERENCE.build(document[kind + "_id"], document["schema"], raw), raw

    def stratum_document(self):
        rows = ([{"ordinal": i, "rotation_order": n, "group_order": 2*n}
                 for i,n in enumerate(self.ROTATION_ORDERS,1)] if self._dihedral else
                [{"ordinal": i, "construction": name}
                 for i, name in enumerate(self.S4_CONSTRUCTIONS, 1)] if self._s4 else
                [{"ordinal": p, "cyclic_cocycle": p, "cyclic_quotient_order": self._quotient_order}
                 for p in range(1, self._quotient_order)] if self._twisted else
                [{"ordinal": 1}])
        return self._document("stratum", {
            "family": self.FAMILY, "constructor_route": self.CONSTRUCTOR_ROUTE,
            "parameter_points": rows, "parameter_count": len(rows),
            "selection_scope": ("ten selected rotation orders, not distinct-category or finite-group coverage"
                                if self._dihedral else
                                "two specified S4-ring tensor constructions, not a category or finite-group census"
                                if self._s4 else
                                "nonzero powers of one selected cyclic quotient cocycle; not all H3, distinct categories or general gauging"
                                if self._twisted else
                                "one fixed untwisted %s double, not finite-group or twisted-double coverage" % self._double_group),
            "output_scope": ("complete symmetric braided N/F/R; not modular or a physical symmetry action"
                             if self._dihedral else
                             "complete braided N/F/R; ribbon, physical TQFT and symmetry actions are not qualified"),
            "scientific_verdict": "NONE",
        })

    def build_parameter(self, rotation_order=_MISSING, *, construction=_MISSING, cyclic_cocycle=_MISSING):
        if not self._s4 and construction is not _MISSING:
            raise ValueError("this representation domain has no tensor-construction parameter")
        if not self._twisted and cyclic_cocycle is not _MISSING:
            raise ValueError("this domain has no cyclic-cocycle parameter")
        if self._dihedral:
            if type(rotation_order) is not int or rotation_order not in self.ROTATION_ORDERS:
                raise ValueError("rotation_order must be one of the declared integers 3 through 12")
            selected = {"rotation_order": rotation_order,
                        "point_ordinal": self.ROTATION_ORDERS.index(rotation_order) + 1}
        elif self._s4:
            if (rotation_order is not _MISSING or type(construction) is not str or
                    construction not in self.S4_CONSTRUCTIONS):
                raise ValueError("select one declared S4-ring tensor construction")
            selected = {"construction": construction,
                        "point_ordinal": self.S4_CONSTRUCTIONS.index(construction) + 1}
        elif self._twisted:
            if (rotation_order is not _MISSING or type(cyclic_cocycle) is not int or
                    not 1 <= cyclic_cocycle < self._quotient_order):
                raise ValueError("select a nonzero cyclic_cocycle power below the declared quotient order")
            selected = {"cyclic_cocycle": cyclic_cocycle, "point_ordinal": cyclic_cocycle}
        else:
            if rotation_order is not _MISSING:
                raise ValueError("the %s double has one fixed parameter; no alternative coordinates" % self._double_group)
            selected = {"point_ordinal": 1}
        return self._document("parameter", {
            "family": self.FAMILY, "stratum_id": self.stratum_document()["stratum_id"],
            **selected, "requested_output": "complete-exact-nfr-presentation@v1",
            "scientific_verdict": "NONE",
        })

    def validate_parameter(self, document):
        try:
            expected = self.build_parameter(**{k: document["body"][k] for k in self.INPUT_KEYS})
            if CI.canonical_bytes(document) != CI.canonical_bytes(expected):
                raise ValueError("representation parameter differs from its exact proposal contract")
            return expected
        except (KeyError, TypeError) as exc:
            raise ValueError("invalid representation parameter") from exc

    def all_parameters(self):
        return tuple(self.build_parameter(**{k: row[k] for k in self.INPUT_KEYS})
                     for row in self.stratum_document()["body"]["parameter_points"])

    def parameter_reference(self, parameter):
        return self._reference(self.validate_parameter(parameter), "parameter")

    def stratum_reference(self):
        return self._reference(self.stratum_document(), "stratum")

    def ruleset_reference(self):
        components = []
        for relative in (
                "prototype/autotqft/search/representation.py",
                "prototype/autotqft/completion/representations.py",
                "prototype/autotqft/backends/exact_algebraic.py",
                "prototype/autotqft/evidence/category_contract.py",
                "prototype/autotqft/verification/scalar_spec.py"):
            raw = (_REPO / relative).read_bytes()
            component = REFERENCE.build(
                ("dihedral" if self._dihedral else "s4-tensor" if self._s4 else self._double_group.lower()+"-double") + "-source-sha256-" +
                hashlib.sha256(raw).hexdigest(), "python-source@v1", raw, media_type="text/plain")
            components.append({"logical_name": relative, "artifact": component})
        return self._reference(self._document("ruleset", {
            "family": self.FAMILY, "constructor_route": self.CONSTRUCTOR_ROUTE,
            "parameter_schema": self.PARAMETER_SCHEMA,
            "rule": ("complete rational rotation-charge/reflection intertwiner bases in the retained row-major gauge"
                     if self._dihedral else
                     "complete ordinary S4 representations or coherent three-fermion equivariantization, including the changed tensor action and associator"
                     if self._s4 else
                     "DPR double twisted by the declared cyclic inflation; projective action, tensor action and inverse-cocycle injection-tree associator all participate; no ordinary representation/metric export"
                     if self._twisted else
                     "complete graded A4 modules and all grading-compatible Reynolds images, with exact positive matrix fusion metrics in the original gauge"
                     if self._double_group == "A4" else
                     "complete graded S3 modules and grading-compatible Reynolds images, with positive scalar fusion metrics normalized to identity"),
            "scope": ("one unverified complete symmetric braided presentation; no census or modular claim"
                      if self._dihedral else
                      "one unverified complete braided presentation; no census, ribbon or physical claim"),
            "components": components, "scientific_verdict": "NONE",
        }), "ruleset")

    def construct(self, parameter):
        parameter = self.validate_parameter(parameter)
        if self._dihedral:
            n = parameter["body"]["rotation_order"]
            spec, data = REP.dihedral(n, with_construction_data=True)
            checks = {"rotation_order": n, "group_order": 2*n,
                      "rank": len(spec["labels"]), "symmetric_braiding": True}
        elif self._s4:
            mode = parameter["body"]["construction"]
            spec, data = REP.symmetric_four(construction=mode, with_construction_data=True)
            checks = {"construction": mode, "rank": len(spec["labels"])}
        elif self._twisted:
            power = parameter["body"]["cyclic_cocycle"]
            spec = REP.quantum_double(group=self._double_group, cyclic_cocycle=power)
            data = None  # Projective modules are not ordinary representation-data witnesses.
            checks = {"construction": "cyclic-inflation-twisted-double", "group": self._double_group,
                      "group_order": 12 if self._double_group == "A4" else 6,
                      "cyclic_quotient_order": self._quotient_order, "cyclic_cocycle": power,
                      "quotient_character": "0:1p" if self._double_group == "A4" else "sign",
                      "cocycle_formula": "exp(2*pi*i*p*a*floor((b+c)/n)/n)",
                      "associator_convention": "inverse-cocycle-on-injection-tree",
                      "rank": len(spec["labels"])}
        else:
            spec, data = REP.quantum_double(group=self._double_group, with_construction_data=True,
                                          orthonormal=self._double_group == "S3")
            checks = {"construction": "Rep(D(%s))" % self._double_group, "group_order": data["group"]["order"],
                      "rank": len(spec["labels"])}
        return self._document("construction", {
            "authority": "deterministic_complete_coordinate_materialization_no_verdict",
            "parameter": self.parameter_reference(parameter)[0], "stratum": self.stratum_reference()[0],
            "ruleset": self.ruleset_reference()[0], "constructor_route": self.CONSTRUCTOR_ROUTE,
            "structural_checks": checks, "spec": spec,
            **({"representation_data": data} if data is not None else {}),
            "coordinate_closure": "complete-exact-nfr-materialized-unverified",
            "scientific_verdict": "NONE",
        })


DIHEDRAL = RepresentationConstructor("dihedral-representation")
S3_DOUBLE = RepresentationConstructor("s3-drinfeld-double")
A4_DOUBLE = RepresentationConstructor("a4-drinfeld-double")
S3_TWISTED_DOUBLE = RepresentationConstructor("s3-cyclic-twisted-double")
A4_TWISTED_DOUBLE = RepresentationConstructor("a4-cyclic-twisted-double")
S4 = RepresentationConstructor("s4-tensor-constructions")
