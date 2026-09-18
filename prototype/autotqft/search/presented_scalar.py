"""Presented scalar N/F/R from an untrusted generated method, bound verbatim.

A generated method (model-written Python executed in the confined worker
backend) emits one complete scalar braided presentation.  This family binds
that presentation verbatim as an untrusted symmetry parameter together with
the method's provenance (method and version identifiers, source digest and
the exact input the method received), so the unchanged completion accounting,
qualified exact verifier, SP2 identity and retained evidence decide it.

The constructor copies; it proves nothing.  A presented spec is never trusted
because a method produced it: every candidate crosses the same exact chain as
a constructor family, and a verifier receipt that says ``DISPROVED`` is a
mathematical counterexample to the method on that input.  Structural
invalidity (not a complete canonical ``spec@v3``) and a rank above the
declared experimental ceiling are refused here before any candidate exists;
neither is a statement about a category.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import re

from autotqft.evidence import exact_json as CI, reference as REFERENCE
from autotqft.verification import scalar_spec as SPEC

FAMILY = "untrusted-presented-scalar-braided-presentation@v1"
CONSTRUCTOR_ROUTE = "presented-scalar-passthrough-constructor@v1"
PARAMETER_SCHEMA = "symmetry-presented-scalar-parameter@v1-candidate"
STRATUM_SCHEMA = "symmetry-presented-scalar-stratum@v1-candidate"
RULESET_SCHEMA = "symmetry-presented-scalar-ruleset@v1-candidate"
CONSTRUCTION_SCHEMA = "symmetry-presented-scalar-construction@v1-candidate"

# Declared experimental domain ceiling of this family version: the rank of a
# presented scalar presentation. Larger presentations are refused as
# unsupported before construction; the ceiling is an operational scope, not a
# mathematical statement.
MAX_RANK = 16
MAX_RANK_CAP = 32
_RANK_LIMIT = "AUTOTQFT_PRESENTED_MAX_RANK"


def max_rank():
    """The presented-rank ceiling of this run: the default, or a launch-declared larger scope.

    The ceiling is an operational scope and never a mathematical statement: the
    closed-presentation verifier itself bounds no rank, and refusing a larger
    presentation here only keeps coordinate enumeration and exact-literal
    algebra off inputs a launch has not budgeted for. A launch that has budgeted
    for them declares the larger scope, which every describe surface reports and
    which is capped so an untrusted presentation stays bounded.
    """
    raw = os.environ.get(_RANK_LIMIT, "").strip()
    if not raw:
        return MAX_RANK
    if not re.fullmatch(r"[1-9][0-9]*", raw) or int(raw) > MAX_RANK_CAP:
        raise ValueError("%s must be a positive integer up to %d" % (_RANK_LIMIT, MAX_RANK_CAP))
    return int(raw)
_METHOD_KEYS = ("method_id", "version_id", "source_sha256", "statement_sha256", "origin")
_ORIGINS = ("generated-method", "reused-generated-method")
_MAX_INPUT_BYTES = 16384


def _document(kind, body):
    schema = "symmetry-presented-scalar-" + kind + "@v1-candidate"
    digest = hashlib.sha256(CI.canonical_bytes([schema, body])).hexdigest()
    return {"schema": schema, kind + "_id": "symmetry-presented-scalar-" + kind + "-sha256-" + digest,
            "body": body}


def _reference(document, kind):
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(document[kind + "_id"], document["schema"], raw), raw


def stratum_document():
    return _document("stratum", {
        "family": FAMILY, "constructor_route": CONSTRUCTOR_ROUTE,
        "parameter_rule": "one complete canonical scalar braided spec@v3 emitted by an untrusted generated method, with the method provenance and the exact method input",
        "finite": False, "scientific_verdict": "NONE",
        "max_rank": max_rank(),
        "scope": "one presented complete presentation; no method correctness, family coverage or novelty claim",
    })


def _method(method):
    if type(method) is not dict or set(method) != set(_METHOD_KEYS):
        raise ValueError("presented scalar method provenance needs exactly " + ", ".join(_METHOD_KEYS))
    for key in _METHOD_KEYS:
        value = method[key]
        if type(value) is not str or not value or len(value) > 256:
            raise ValueError("presented scalar method provenance field %s is not a short string" % key)
    for key in ("source_sha256", "statement_sha256"):
        if len(method[key]) != 64 or any(c not in "0123456789abcdef" for c in method[key]):
            raise ValueError("presented scalar method %s is not a sha256 hex digest" % key)
    if method["origin"] not in _ORIGINS:
        raise ValueError("presented scalar method origin is unsupported")
    return {key: method[key] for key in _METHOD_KEYS}


def _input(input_parameters):
    if type(input_parameters) is not dict:
        raise ValueError("presented scalar method input must be a JSON object")
    raw = CI.canonical_bytes(input_parameters)
    if len(raw) > _MAX_INPUT_BYTES:
        raise ValueError("presented scalar method input exceeds %d bytes" % _MAX_INPUT_BYTES)
    return CI.loads_canonical_document(raw)


def _spec(spec):
    if type(spec) is not dict:
        raise ValueError("presented scalar presentation must be a JSON object")
    # The rank ceiling is checked before the complete structural validation so
    # that no coordinate enumeration or exact-literal algebra runs on an
    # oversized presentation.
    labels = spec.get("labels")
    if type(labels) is not list:
        raise ValueError("presented scalar presentation is not one complete canonical spec@v3: labels must be a list")
    ceiling = max_rank()
    if len(labels) > ceiling:
        raise ValueError("presented scalar rank %d is unsupported; the declared experimental ceiling is %d"
                         % (len(labels), ceiling))
    try:
        SPEC.validate_complete(spec)
    except SPEC.CompleteScalarSpecRejected as exc:
        raise ValueError("presented scalar presentation is not one complete canonical spec@v3: " + str(exc)) from exc
    return CI.loads_canonical_document(CI.canonical_bytes(spec))


def build_parameter(method, input_parameters, spec):
    """Bind one presented complete presentation with its method provenance and exact input."""
    return _document("parameter", {
        "family": FAMILY, "stratum_id": stratum_document()["stratum_id"],
        "method": _method(method), "input_parameters": _input(input_parameters),
        "spec": _spec(spec), "requested_output": "complete-exact-nfr-presentation@v1",
        "scientific_verdict": "NONE",
    })


def validate_parameter(document):
    try:
        body = document["body"]
        expected = build_parameter(body["method"], body["input_parameters"], body["spec"])
        if CI.canonical_bytes(document) != CI.canonical_bytes(expected):
            raise ValueError("presented scalar parameter changed its exact contract")
        return expected
    except (KeyError, TypeError) as exc:
        raise ValueError("invalid presented scalar parameter") from exc


def parameter_reference(parameter):
    return _reference(validate_parameter(parameter), "parameter")


def stratum_reference():
    return _reference(stratum_document(), "stratum")


def ruleset_reference():
    raw = Path(__file__).read_bytes()
    component = REFERENCE.build("presented-scalar-source-sha256-" + hashlib.sha256(raw).hexdigest(),
                                "python-source@v1", raw, media_type="text/plain")
    return _reference(_document("ruleset", {
        "family": FAMILY, "constructor_route": CONSTRUCTOR_ROUTE,
        "parameter_schema": PARAMETER_SCHEMA,
        "rule": "copy the presented complete spec@v3 unchanged; check that it is one complete canonical scalar braided presentation of rank at most the declared ceiling; bind the method provenance and exact input",
        "scope": "passthrough of an untrusted generated method's output; no method correctness, coverage, novelty or physical claim",
        "components": [{"logical_name": "prototype/autotqft/search/presented_scalar.py", "artifact": component}],
        "scientific_verdict": "NONE",
    }), "ruleset")


def construct(parameter):
    parameter = validate_parameter(parameter)
    spec = CI.loads_canonical_document(CI.canonical_bytes(parameter["body"]["spec"]))
    return _document("construction", {
        "authority": "deterministic_complete_coordinate_materialization_no_verdict",
        "parameter": parameter_reference(parameter)[0], "stratum": stratum_reference()[0],
        "ruleset": ruleset_reference()[0], "constructor_route": CONSTRUCTOR_ROUTE,
        "structural_checks": {"rank": len(spec["labels"]), "complete_spec_validated": True,
                              "passthrough": True, "method_version_id": parameter["body"]["method"]["version_id"]},
        "spec": spec, "coordinate_closure": "complete-exact-nfr-materialized-unverified",
        "scientific_verdict": "NONE",
    })
