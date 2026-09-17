"""Two representation-based proposal domains sharing complete construction accounting.

The dihedral window retains its original ten parameters and symmetric-braiding
scope. The untwisted S3 double is one fixed non-pointed construction, not an
enumeration of doubles or a physical TQFT/symmetry-action qualification.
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
    """The two explicit representation domains, not a constructor plugin API."""

    ROTATION_ORDERS = tuple(range(3, 13))

    def __init__(self, key):
        if key not in ("dihedral-representation", "s3-drinfeld-double"):
            raise ValueError("unsupported representation proposal domain")
        self.key = key
        self._dihedral = key == "dihedral-representation"
        self._prefix = "symmetry-" + key + "-"
        self.FAMILY = ("dihedral-representation-rotation-orders-3-through-12@v1"
                       if self._dihedral else "s3-untwisted-drinfeld-double@v1")
        self.CONSTRUCTOR_ROUTE = "exact-" + key + "-constructor@v1"
        self.INPUT_KEYS = ("rotation_order",) if self._dihedral else ()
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
                [{"ordinal": 1}])
        return self._document("stratum", {
            "family": self.FAMILY, "constructor_route": self.CONSTRUCTOR_ROUTE,
            "parameter_points": rows, "parameter_count": len(rows),
            "selection_scope": ("ten selected rotation orders, not distinct-category or finite-group coverage"
                                if self._dihedral else
                                "one fixed untwisted S3 double, not finite-group or twisted-double coverage"),
            "output_scope": ("complete symmetric braided N/F/R; not modular or a physical symmetry action"
                             if self._dihedral else
                             "complete braided N/F/R; ribbon, physical TQFT and symmetry actions are not qualified"),
            "scientific_verdict": "NONE",
        })

    def build_parameter(self, rotation_order=_MISSING):
        if self._dihedral:
            if type(rotation_order) is not int or rotation_order not in self.ROTATION_ORDERS:
                raise ValueError("rotation_order must be one of the declared integers 3 through 12")
            selected = {"rotation_order": rotation_order,
                        "point_ordinal": self.ROTATION_ORDERS.index(rotation_order) + 1}
        else:
            if rotation_order is not _MISSING:
                raise ValueError("the S3 double has one fixed parameter; no alternative coordinates")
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
                "prototype/autotqft/verification/scalar_spec.py"):
            raw = (_REPO / relative).read_bytes()
            component = REFERENCE.build(
                ("dihedral" if self._dihedral else "s3-double") + "-source-sha256-" +
                hashlib.sha256(raw).hexdigest(), "python-source@v1", raw, media_type="text/plain")
            components.append({"logical_name": relative, "artifact": component})
        return self._reference(self._document("ruleset", {
            "family": self.FAMILY, "constructor_route": self.CONSTRUCTOR_ROUTE,
            "parameter_schema": self.PARAMETER_SCHEMA,
            "rule": ("complete rational rotation-charge/reflection intertwiner bases in the retained row-major gauge"
                     if self._dihedral else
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
        else:
            spec, data = REP.double_s3(with_construction_data=True, orthonormal=True)
            checks = {"construction": "Rep(D(S3))", "group_order": 6,
                      "rank": len(spec["labels"])}
        return self._document("construction", {
            "authority": "deterministic_complete_coordinate_materialization_no_verdict",
            "parameter": self.parameter_reference(parameter)[0], "stratum": self.stratum_reference()[0],
            "ruleset": self.ruleset_reference()[0], "constructor_route": self.CONSTRUCTOR_ROUTE,
            "structural_checks": checks, "spec": spec,
            "representation_data": data,
            "coordinate_closure": "complete-exact-nfr-materialized-unverified",
            "scientific_verdict": "NONE",
        })


DIHEDRAL = RepresentationConstructor("dihedral-representation")
S3_DOUBLE = RepresentationConstructor("s3-drinfeld-double")
