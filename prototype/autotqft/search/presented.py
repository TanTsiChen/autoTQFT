"""Untrusted complete scalar/matrix N/F(/R) proposals.

Completeness is coordinate accounting, not coherence, identity or coverage.
No missing data is solved here. Method metadata describes origin, not validity.
"""

from __future__ import annotations

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import category_contract as CONTRACT
from autotqft.search.candidate import ParameterRejected, parameter_body

_ORIGINS = ("generated-method", "reused-generated-method", "deterministic-construction")


class _Presented:
    def __init__(self, name, *, braided, scalar_only=False):
        self.name, self.braided, self.scalar_only = name, braided, scalar_only
        self.MAX_RANK = 16 if scalar_only else None
        self.FAMILY = "untrusted-presented-%s-presentation@v1" % (
            "scalar-braided" if scalar_only else name)
        self.CONSTRUCTOR_ROUTE = "presented-%s-passthrough-constructor@v1" % name
        self.PRESENTATION_PROFILE = "complete-exact-%s-presentation@v1" % ("nfr" if braided else "nf")
        for kind in ("parameter", "stratum", "construction"):
            setattr(self, kind.upper() + "_SCHEMA", "symmetry-presented-%s-%s@v1-candidate" % (name, kind))

    def stratum_document(self):
        return {"schema": self.STRATUM_SCHEMA, "stratum_id": self.FAMILY, "body": {
            "family": self.FAMILY, "constructor_route": self.CONSTRUCTOR_ROUTE,
            "finite": False, "max_rank": self.MAX_RANK,
            "scope": "one complete presented category; no method correctness, coverage or novelty claim",
        }}

    def build_parameter(self, method, input_parameters, spec, *, splitting_basis=None,
                        coefficient_coordinates=None, near_group_source=None):
        document = {"schema": self.PARAMETER_SCHEMA, "body": {
            "family": self.FAMILY, "method": CI.copy_exact(method),
            "input_parameters": CI.copy_exact(input_parameters), "spec": CI.copy_exact(spec),
            "requested_output": self.PRESENTATION_PROFILE,
            **({"splitting_basis": CI.copy_exact(splitting_basis)} if splitting_basis is not None else {}),
            **({"coefficient_coordinates": CI.copy_exact(coefficient_coordinates)} if coefficient_coordinates is not None else {}),
            **({"near_group_source": CI.copy_exact(near_group_source)} if near_group_source is not None else {}),
        }}
        return self.validate_parameter(document)

    def validate_parameter(self, document):
        body = parameter_body(document, self.PARAMETER_SCHEMA, self.FAMILY, self.PRESENTATION_PROFILE)
        try:
            method, spec = body["method"], body["spec"]
            if (not isinstance(method, dict) or method.get("origin") not in _ORIGINS or
                    not isinstance(method.get("method_id"), str) or not method["method_id"]):
                raise ValueError("presented method needs a method_id and a supported origin")
            if not isinstance(body["input_parameters"], dict):
                raise ValueError("presented method input must be a JSON object")
            if not isinstance(spec, dict):
                raise ValueError("presented presentation must be a JSON object")
            if self.MAX_RANK is not None and len(spec.get("labels", [])) > self.MAX_RANK:
                raise ValueError("presented rank is unsupported by the scalar experimental profile")
            if self.scalar_only and spec.get("indexing") != "scalar@v1":
                raise ValueError("presented scalar contract requires scalar@v1")
            try:
                CONTRACT.validate_complete_spec_v3(spec, braided=self.braided)
            except (ValueError, jsonschema.ValidationError) as exc:
                raise ValueError("presentation is not one complete canonical spec@v3: " + str(exc)) from exc
            for name in ("splitting_basis", "coefficient_coordinates", "near_group_source"):
                auxiliary = body.get(name)
                if auxiliary is not None and (not isinstance(auxiliary, dict) or spec["indexing"] != "multiplicity@v2"):
                    raise ValueError("%s requires a matrix presentation and a JSON object" % name)
            if body.get("near_group_source") is not None and body.get("splitting_basis") is not None:
                raise ValueError("select one complete coherence witness")
        except (KeyError, TypeError, ValueError) as exc:
            raise ParameterRejected("invalid presented parameter: " + str(exc)) from exc
        return document

    def construct(self, parameter):
        spec = self.validate_parameter(parameter)["body"]["spec"]
        return {"schema": self.CONSTRUCTION_SCHEMA, "body": {
            "constructor_route": self.CONSTRUCTOR_ROUTE,
            "structural_checks": {"rank": len(spec["labels"]), "passthrough": True},
            "spec": spec,
        }}


SCALAR = _Presented("scalar", braided=True, scalar_only=True)
FUSION = _Presented("fusion", braided=False)
BRAIDED = _Presented("braided", braided=True)
