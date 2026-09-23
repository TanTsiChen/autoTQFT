"""Bind untrusted complete exact scalar/matrix N/F(/R), without a verdict.

One passthrough owner serves the existing scalar method contract and explicit
fusion/braided profiles, with generated/reused methods and explicitly labelled
deterministic constructions. Recorded method origin is accounting, not proof.
Completeness is coordinate accounting, not coherence,
identity, method correctness or coverage. No missing data is solved here.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import jsonschema

from autotqft.evidence import exact_json as CI, reference as REFERENCE
from autotqft.evidence import category_contract as CONTRACT

_METHOD_KEYS = ("method_id", "version_id", "source_sha256", "statement_sha256", "origin")
_ORIGINS = ("generated-method", "reused-generated-method", "deterministic-construction")
_MAX_INPUT_BYTES = 16384


def _reference(document, kind):
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(document[kind + "_id"], document["schema"], raw), raw


def _method(method):
    if type(method) is not dict or set(method) != set(_METHOD_KEYS):
        raise ValueError("presented method provenance needs exactly " + ", ".join(_METHOD_KEYS))
    for key in _METHOD_KEYS:
        value = method[key]
        if type(value) is not str or not value or len(value) > 256:
            raise ValueError("presented method provenance field %s is not a short string" % key)
    for key in ("source_sha256", "statement_sha256"):
        if len(method[key]) != 64 or any(c not in "0123456789abcdef" for c in method[key]):
            raise ValueError("presented method %s is not a sha256 hex digest" % key)
    if method["origin"] not in _ORIGINS:
        raise ValueError("presented method origin is unsupported")
    return {key: method[key] for key in _METHOD_KEYS}


def _input(input_parameters):
    if type(input_parameters) is not dict:
        raise ValueError("presented method input must be a JSON object")
    raw = CI.canonical_bytes(input_parameters)
    if len(raw) > _MAX_INPUT_BYTES:
        raise ValueError("presented method input exceeds %d bytes" % _MAX_INPUT_BYTES)
    return CI.loads_canonical_document(raw)


class _Presented:
    def __init__(self, name, *, braided, scalar_only=False):
        self.name = name
        self.braided = braided
        self.scalar_only = scalar_only
        # Preserve the admitted scalar contract, not a global rank limit.
        # New complete-profile consumers own their declared resource limits.
        self.MAX_RANK = 16 if scalar_only else None
        self.FAMILY = "untrusted-presented-%s-presentation@v1" % (
            "scalar-braided" if scalar_only else name)
        self.CONSTRUCTOR_ROUTE = "presented-%s-passthrough-constructor@v1" % name
        self.PRESENTATION_PROFILE = "complete-exact-%s-presentation@v1" % ("nfr" if braided else "nf")
        for kind in ("parameter", "stratum", "ruleset", "construction"):
            setattr(self, kind.upper() + "_SCHEMA", "symmetry-presented-%s-%s@v1-candidate" % (name, kind))

    def _document(self, kind, body):
        schema = getattr(self, kind.upper() + "_SCHEMA")
        digest = hashlib.sha256(CI.canonical_bytes([schema, body])).hexdigest()
        return {"schema": schema, kind + "_id": "symmetry-presented-%s-%s-sha256-%s" % (self.name, kind, digest),
                "body": body}

    def stratum_document(self):
        description = ("scalar braided" if self.scalar_only else
                       "scalar or matrix " + ("braided" if self.braided else "fusion"))
        return self._document("stratum", {
            "family": self.FAMILY, "constructor_route": self.CONSTRUCTOR_ROUTE,
            "parameter_rule": "one complete canonical " + description + " spec@v3 supplied by an untrusted method, with the method provenance and the exact method input",
            "finite": False, "scientific_verdict": "NONE", "max_rank": self.MAX_RANK,
            "scope": "one presented complete presentation; no method correctness, family coverage or novelty claim",
        })

    def build_parameter(self, method, input_parameters, spec, *, splitting_basis=None):
        return self.validate_parameter(self._document("parameter", {
            "family": self.FAMILY, "stratum_id": self.stratum_document()["stratum_id"],
            "method": CI.copy_exact(method), "input_parameters": CI.copy_exact(input_parameters),
            "spec": CI.copy_exact(spec), "requested_output": self.PRESENTATION_PROFILE,
            **({"splitting_basis": CI.copy_exact(splitting_basis)} if splitting_basis is not None else {}),
            "scientific_verdict": "NONE",
        }))

    def validate_parameter(self, document):
        """Check the supplied input, without reconstructing today's description.

        Parameter/stratum IDs describe the original proposal. Candidate-file
        integrity is checked by its bound reader, not by regenerating input.
        """
        try:
            if type(document) is not dict or document.get("schema") != self.PARAMETER_SCHEMA:
                raise ValueError("unsupported presented parameter schema")
            body = document["body"]
            if (type(body) is not dict or body.get("family") != self.FAMILY or
                    body.get("requested_output") != self.PRESENTATION_PROFILE):
                raise ValueError("presented parameter changed its construction family or output profile")
            # These fields remain required by the currently served method
            # provenance and completion consumers, independently of source text.
            _method(body["method"])
            _input(body["input_parameters"])
            spec = body["spec"]
            if type(spec) is not dict:
                raise ValueError("presented presentation must be a JSON object")
            labels = spec.get("labels")
            if type(labels) is not list:
                raise ValueError("presentation is not one complete canonical spec@v3: labels must be a list")
            if self.MAX_RANK is not None and len(labels) > self.MAX_RANK:
                raise ValueError("presented rank %d is unsupported; the declared experimental ceiling is %d"
                                 % (len(labels), self.MAX_RANK))
            if self.scalar_only and spec.get("indexing") != "scalar@v1":
                raise ValueError("presented scalar contract requires scalar@v1")
            try:
                CONTRACT.validate_complete_spec_v3(spec, braided=self.braided)
            except (ValueError, jsonschema.ValidationError) as exc:
                raise ValueError("presentation is not one complete canonical spec@v3: " + str(exc)) from exc
            basis = body.get("splitting_basis")
            if basis is not None and (type(basis) is not dict or spec["indexing"] != "multiplicity@v2"):
                raise ValueError("a splitting-basis proposal requires a matrix presentation and a JSON object")
        except (KeyError, TypeError) as exc:
            raise ValueError("invalid presented parameter") from exc
        return document

    def parameter_reference(self, parameter):
        return _reference(self.validate_parameter(parameter), "parameter")

    def stratum_reference(self):
        return _reference(self.stratum_document(), "stratum")

    def ruleset_reference(self):
        root = Path(__file__).resolve().parents[3]
        components = []
        for relative in ("prototype/autotqft/search/presented.py",
                         "prototype/autotqft/evidence/category_contract.py",
                         "prototype/schemas/spec_v3.schema.json"):
            raw = (root / relative).read_bytes()
            component = REFERENCE.build("presented-source-sha256-" + hashlib.sha256(raw).hexdigest(),
                                        "source@v1", raw, media_type="text/plain")
            components.append({"logical_name": relative, "artifact": component})
        return _reference(self._document("ruleset", {
            "family": self.FAMILY, "constructor_route": self.CONSTRUCTOR_ROUTE,
            "parameter_schema": self.PARAMETER_SCHEMA,
            "rule": "copy complete strict-unit exact spec@v3 unchanged with its declared N/F or N/F/R profile; bind method provenance and exact input; no category verdict",
            "scope": "passthrough of an untrusted method's output; no method correctness, coverage, novelty or physical claim",
            "components": components, "scientific_verdict": "NONE",
        }), "ruleset")

    def construct(self, parameter):
        parameter = self.validate_parameter(parameter)
        spec = parameter["body"]["spec"]
        return self._document("construction", {
            "authority": "deterministic_complete_coordinate_materialization_no_verdict",
            "parameter": _reference(parameter, "parameter")[0], "stratum": self.stratum_reference()[0],
            "ruleset": self.ruleset_reference()[0], "constructor_route": self.CONSTRUCTOR_ROUTE,
            "structural_checks": {"rank": len(spec["labels"]), "complete_spec_validated": True,
                                  "passthrough": True, "method_version_id": parameter["body"]["method"]["version_id"]},
            "spec": spec, "coordinate_closure": "complete-exact-%s-materialized-unverified" % ("nfr" if self.braided else "nf"),
            "scientific_verdict": "NONE",
        })


SCALAR = _Presented("scalar", braided=True, scalar_only=True)
FUSION = _Presented("fusion", braided=False)
BRAIDED = _Presented("braided", braided=True)
