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

import sys

import jsonschema

from autotqft.completion import representations as REP
from autotqft.evidence import category_contract as CONTRACT, exact_json as CI

from autotqft.search.candidate import ParameterRejected, parameter_body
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
        for kind in ("parameter", "stratum", "construction"):
            setattr(self, kind.upper() + "_SCHEMA", self._prefix + kind + "@v1-candidate")

    def _document(self, kind, body):
        return {"schema": getattr(self, kind.upper() + "_SCHEMA"), "body": body,
                **({"stratum_id": self.FAMILY} if kind == "stratum" else {})}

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
            "family": self.FAMILY,
            **selected, "requested_output": "complete-exact-nfr-presentation@v1",
        })

    def validate_parameter(self, document):
        body = parameter_body(document, self.PARAMETER_SCHEMA, self.FAMILY)
        try:
            expected = self.build_parameter(**{k: body[k] for k in self.INPUT_KEYS})["body"]
            if any(type(body.get(k)) is not type(v) or body[k] != v for k, v in expected.items()):
                raise ValueError("representation parameter differs from its mathematical domain")
        except (KeyError, TypeError, ValueError) as exc:
            raise ParameterRejected("invalid representation parameter") from exc
        return document

    def all_parameters(self):
        return tuple(self.build_parameter(**{k: row[k] for k in self.INPUT_KEYS})
                     for row in self.stratum_document()["body"]["parameter_points"])

    def construct(self, parameter):
        parameter = self.validate_parameter(parameter)
        if self._dihedral:
            n = parameter["body"]["rotation_order"]
            spec, data = REP.group_representation("dihedral", n, with_construction_data=True)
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
            "constructor_route": self.CONSTRUCTOR_ROUTE,
            "structural_checks": checks, "spec": spec,
            **({"representation_data": data} if data is not None else {}),
            "scientific_verdict": "NONE",
        })


DIHEDRAL = RepresentationConstructor("dihedral-representation")
S3_DOUBLE = RepresentationConstructor("s3-drinfeld-double")
A4_DOUBLE = RepresentationConstructor("a4-drinfeld-double")
S3_TWISTED_DOUBLE = RepresentationConstructor("s3-cyclic-twisted-double")
A4_TWISTED_DOUBLE = RepresentationConstructor("a4-cyclic-twisted-double")
S4 = RepresentationConstructor("s4-tensor-constructions")


class _A4QuotientGauging:
    """One parent-bound operation, not a general finite-group gauging menu."""

    FAMILY = "untwisted-a4-in-s4-quotient-gauging@v1"
    PARAMETER_SCHEMA = "symmetry-a4-quotient-gauging-parameter@v1-candidate"
    CONSTRUCTION_SCHEMA = "symmetry-a4-quotient-gauging-construction@v1-candidate"
    CONSTRUCTOR_ROUTE = "exact-a4-quotient-gauging-constructor@v1"
    PRESENTATION_PROFILE = "complete-exact-nfr-presentation@v1"

    def build_parameter(self, parent_id, parent, section, *, cyclic_cocycle=0):
        document = {"schema": self.PARAMETER_SCHEMA, "body": {
            "family": self.FAMILY, "requested_output": self.PRESENTATION_PROFILE,
            "parent": {"retained_root_id": parent_id, "spec": parent}, "section": section,
            **({"cyclic_cocycle":cyclic_cocycle} if cyclic_cocycle != 0 or type(cyclic_cocycle) is not int else {})}}
        return CI.copy_exact(self.validate_parameter(document))

    def validate_parameter(self, document):
        body = parameter_body(document,self.PARAMETER_SCHEMA,self.FAMILY)
        try:
            required = {"family","requested_output","parent","section"}
            if not required <= set(body) <= required | {"cyclic_cocycle"}:
                raise ValueError("this operation derives its action; arbitrary actions or cocycles are unsupported")
            power = body.get("cyclic_cocycle",0)
            if type(power) is not int or power not in (0,1):
                raise ValueError("select the untwisted or qualified power-one parent operation")
            parent = body["parent"]
            if (type(parent) is not dict or set(parent) != {"retained_root_id","spec"} or
                    type(parent["retained_root_id"]) is not str or not parent["retained_root_id"]):
                raise ValueError("a complete retained parent and its provenance identifier are required")
            REP.a4_quotient_action(body["section"])
            CONTRACT.validate_complete_spec_v3(parent["spec"],braided=True)
        except (KeyError,TypeError,ValueError,jsonschema.ValidationError) as exc:
            raise ParameterRejected("invalid scoped A4 quotient-gauging input") from exc
        return document

    def construct(self, parameter):
        body = self.validate_parameter(parameter)["body"]
        spec,data,lineage = REP.a4_quotient_gauging(
            body["parent"]["spec"],body["section"],
            cyclic_cocycle=body.get("cyclic_cocycle",0),
            stage_observer=lambda phase,done,total: print("gauging",phase,done,total,file=sys.stderr,flush=True))
        return {"schema": self.CONSTRUCTION_SCHEMA, "body": {
            "constructor_route": self.CONSTRUCTOR_ROUTE, "spec": spec,
            ("splitting_basis" if body.get("cyclic_cocycle",0) else "representation_data"): data,
            "structural_checks": lineage,
            "scientific_verdict": "NONE"}}


A4_QUOTIENT_GAUGING = _A4QuotientGauging()
