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
    def __init__(self, name, *, braided):
        self.name, self.braided = name, braided
        self.FAMILY = "untrusted-presented-%s-presentation@v1" % name
        self.PRESENTATION_PROFILE = "complete-exact-%s-presentation@v1" % ("nfr" if braided else "nf")
        self.PARAMETER_SCHEMA = "symmetry-presented-%s-parameter@v1-candidate" % name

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
            CONTRACT.complete_input({"spec": spec, **{
                name: body[name] for name in ("splitting_basis", "coefficient_coordinates", "near_group_source")
                if body.get(name) is not None}}, braided=self.braided)
        except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
            raise ParameterRejected("invalid presented parameter: " + str(exc)) from exc
        return document

FUSION = _Presented("fusion", braided=False)
BRAIDED = _Presented("braided", braided=True)
