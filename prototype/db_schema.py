"""The Python<->Julia data contracts (ADR 0012 D3), validated against ONE canonical schema file.

Two versioned structures cross the single narrow boundary between the Python glue/recognition layer and
the Julia/Oscar exact core:

  spec@v1      Python recognition -> Julia exact verify   (schemas/spec.schema.json)
  verdicts@v1  Julia verify/classify -> Python            (schemas/verdicts.schema.json)

Per ADR 0012, each contract is AUTHORITATIVELY validated on the Python side (which has `jsonschema`):
the spec is validated by its PRODUCER (`export_spec`) before it is written; the verdicts are validated
by their CONSUMER (`db_roundtrip_julia` / `db_verify_julia`) as they are read.  The Julia side does a
defensive version + shape check against the same schema file (see `jl/verify_batch.jl`).  The schema
files are the single source of truth for both stacks.
"""
import functools
import json
import os

import jsonschema

_HERE = os.path.dirname(os.path.abspath(__file__))
SPEC_V1 = "spec@v1"
SPEC_V2 = "spec@v2"
VERDICTS_V1 = "verdicts@v1"
RING_RESULT_V1 = "ring_result@v1"


@functools.lru_cache(maxsize=None)
def schema(filename):
    with open(os.path.join(_HERE, "schemas", filename)) as fh:
        return json.load(fh)


def validate_spec(doc):
    """Validate a spec@v1 document; raise jsonschema.ValidationError on violation.  Returns the doc."""
    jsonschema.validate(doc, schema("spec.schema.json"))
    return doc


def _v2_index_bounds(doc):
    """The AUTHORITATIVE half of the spec@v2 contract the JSON schema cannot express:
    multiplicity-index bounds against N, under THE index convention (D3.1,
    docs/design/multiplicity.md): F key a|b|c|d|e|f|alpha|beta|gamma|delta addresses
    [F^{abc}_d]_{(e,alpha,beta),(f,gamma,delta)} with alpha<=N^{ab}_e, beta<=N^{ec}_d,
    gamma<=N^{bc}_f, delta<=N^{af}_d; R key a|b|c|alpha|beta has both indices <=N^{ab}_c."""
    labels = set(doc["labels"])
    N = {}
    for a, b, c, n in doc["N"]:
        N[(a, b, c)] = n
    def die(key, msg):
        raise jsonschema.ValidationError("spec@v2 %r: %s" % (key, msg))
    def idx(key, s):
        try:
            v = int(s)
        except ValueError:
            die(key, "non-integer multiplicity index %r" % s)
        v >= 1 or die(key, "multiplicity index %r < 1" % s)
        return v
    def bound(key, v, trip, what):
        n = N.get(trip, 0)
        v <= n or die(key, "%s index %d exceeds N%s = %d" % (what, v, trip, n))
    for key in doc["F"]:
        p = key.split("|")
        a, b, c, d, e, f = p[:6]
        for x in (a, b, c, d, e, f):
            x in labels or die(key, "unknown label %r" % x)
        al, be, ga, de = (idx(key, s) for s in p[6:])
        bound(key, al, (a, b, e), "alpha")
        bound(key, be, (e, c, d), "beta")
        bound(key, ga, (b, c, f), "gamma")
        bound(key, de, (a, f, d), "delta")
    for key in doc["R"]:
        p = key.split("|")
        a, b, c = p[:3]
        for x in (a, b, c):
            x in labels or die(key, "unknown label %r" % x)
        for s, what in zip(p[3:], ("alpha", "beta")):
            bound(key, idx(key, s), (a, b, c), what)
    return doc


def validate_spec_v2(doc):
    """Validate a spec@v2 document (schema shape + the code-authoritative multiplicity
    index bounds); raise jsonschema.ValidationError on violation.  Returns the doc."""
    jsonschema.validate(doc, schema("spec_v2.schema.json"))
    return _v2_index_bounds(doc)


def spec_to_v2(doc):
    """Embed: a spec@v1 document becomes the all-indices-1 slice of spec@v2 (no artifact
    migration -- v1 stays valid v1; this reader lifts on demand).  v2 passes through."""
    if doc.get("schema") == SPEC_V2:
        return validate_spec_v2(doc)
    validate_spec(doc)
    out = dict(doc)
    out["schema"] = SPEC_V2
    out["F"] = {k + "|1|1|1|1": v for k, v in doc["F"].items()}
    out["R"] = {k + "|1|1": v for k, v in doc["R"].items()}
    return validate_spec_v2(out)


def validate_verdicts(doc):
    """Validate a verdicts@v1 document; raise jsonschema.ValidationError on violation.  Returns the doc."""
    jsonschema.validate(doc, schema("verdicts.schema.json"))
    return doc


def validate_ring_result(doc):
    """Validate a ring_result@v1 document (ring_runner.jl -> ring_pipeline.py); raise
    jsonschema.ValidationError on violation.  Returns the doc."""
    jsonschema.validate(doc, schema("ring_result.schema.json"))
    return doc


def load_verdicts(path):
    """Read + validate a verdicts@v1 file, returning its `results` map (the per-cat records)."""
    doc = validate_verdicts(json.load(open(path)))
    return doc["results"]
