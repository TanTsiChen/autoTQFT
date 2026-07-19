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
