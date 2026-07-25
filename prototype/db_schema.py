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
import re

import jsonschema

_HERE = os.path.dirname(os.path.abspath(__file__))
SPEC_V1 = "spec@v1"
SPEC_V2 = "spec@v2"
VERDICTS_V1 = "verdicts@v1"
RING_RESULT_V1 = "ring_result@v1"
RING_RESULT_V2 = "ring_result@v2"
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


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


def validate_ring_result_v1(doc):
    """Read a historical ring_result@v1 artifact.  V1 is evidence-readable but is never a
    current production/ingest contract: its EMPTY status predates C4 proof admission."""
    jsonschema.validate(doc, schema("ring_result.schema.json"))
    return doc


def validate_ring_result(doc):
    """Validate the current ring_result@v2 contract (ring_runner -> ring_pipeline)."""
    jsonschema.validate(doc, schema("ring_result_v2.schema.json"))
    status = doc["pipeline_status"]
    pent = doc.get("pentagon", {})
    if status in ("OK", "EMPTY") and doc["gate"]["outcome"] != "PROVED":
        raise jsonschema.ValidationError("%s requires a PROVED based-ring gate" % status)
    if status == "EMPTY":
        proof = pent["proof"]
        strata = proof["strata"]
        if strata["pivots"] != strata["m1_pivots"] + strata["strata_pivots"]:
            raise jsonschema.ValidationError("NOCAT proof pivot partition is not exhaustive")
        if strata["m1_pivots"] != len(strata["m1"]):
            raise jsonschema.ValidationError("NOCAT proof M1 pivot count does not match its manifest")
        if strata["strata_pivots"] != len(strata["strata"]):
            raise jsonschema.ValidationError("NOCAT proof stratum count does not match its manifest")
        m1 = strata["m1"]
        explicit = [r["pivot"] for r in strata["strata"]]
        if len(m1) != len(set(m1)) or len(explicit) != len(set(explicit)):
            raise jsonschema.ValidationError("NOCAT proof pivot manifests contain duplicates")
        if set(m1) & set(explicit):
            raise jsonschema.ValidationError("NOCAT proof M1 and explicit strata overlap")
        refs = [proof["slice"]["witness"]["file"]]
        refs += [r["witness"]["file"] for r in strata["strata"]]
        if len(refs) != len(set(refs)):
            raise jsonschema.ValidationError("NOCAT proof witness paths are not unique")
        replays = [proof["slice"]["replay"]] + [r["replay"] for r in strata["strata"]]
        if any(any(v is False for v in replay["checks"].values()) for replay in replays):
            raise jsonschema.ValidationError("NOCAT proof replay contains a failed check")
    if status == "OK" and pent["status"] == "SOLVED":
        nsol = pent.get("n_solutions", 0)
        ncert = pent.get("n_certified", 0)
        if nsol < 1 or ncert < 1:
            raise jsonschema.ValidationError("SOLVED/OK requires at least one certified F-table")
        if len(doc["f_classes"]) != nsol:
            raise jsonschema.ValidationError("SOLVED n_solutions does not match f_classes manifest")
        if sum(1 for r in doc["f_classes"] if r.get("verdict") == "PROVED") != ncert:
            raise jsonschema.ValidationError("SOLVED n_certified does not match checker verdicts")
    if status == "OK" and pent["status"] == "F_PRESENT" and pent.get("n_certified") != 1:
        raise jsonschema.ValidationError("F_PRESENT/OK requires the supplied F-table to be certified")
    if status == "OK" and pent["status"] == "FULL_DATA":
        operational = {"INPUT_INCOMPLETE", "UNRESOLVED", "UNSUPPORTED", "ERROR", "DISPROVED"}
        if not doc["braidings"] or any(r.get("verdict") in operational for r in doc["braidings"]):
            raise jsonschema.ValidationError("FULL_DATA/OK requires a terminal classifier verdict")
    if status == "UNRESOLVED" and pent.get("status") == "PROVED_EMPTY":
        raise jsonschema.ValidationError("a replayed global EMPTY cannot be routed as UNRESOLVED")
    return doc


def validate_nocat_grade(grade):
    """Validate the compact KB-side C4 proof grade.

    The ring-result schema validates the rich proof artifact; this validator preserves the
    admission-critical partition and witness bindings after ingestion has compacted it.
    """
    required = {
        "scope", "route", "replayed", "pivots", "m1_pivots", "strata_pivots",
        "m1", "strata", "slice_witness", "strata_witnesses",
    }
    if not isinstance(grade, dict) or not required.issubset(grade):
        raise jsonschema.ValidationError("NOCAT grade is missing C4 admission fields")
    if (grade["scope"] != "all_categorifications" or grade["replayed"] is not True or
            grade["route"] not in ("ungauged_localized", "gauge_slice_plus_strata")):
        raise jsonschema.ValidationError("NOCAT grade is not globally proof-admitted")
    m1 = grade["m1"]
    strata = grade["strata"]
    if not isinstance(m1, list) or not isinstance(strata, list):
        raise jsonschema.ValidationError("NOCAT pivot manifests must be arrays")
    if (grade["pivots"] != grade["m1_pivots"] + grade["strata_pivots"] or
            grade["m1_pivots"] != len(m1) or
            grade["strata_pivots"] != len(strata)):
        raise jsonschema.ValidationError("NOCAT grade pivot partition is not exhaustive")
    if len(m1) != len(set(m1)) or len(strata) != len(set(strata)) or set(m1) & set(strata):
        raise jsonschema.ValidationError("NOCAT grade pivot manifests are not disjoint sets")
    refs = [grade["slice_witness"]] + list(grade["strata_witnesses"])
    if len(grade["strata_witnesses"]) != grade["strata_pivots"]:
        raise jsonschema.ValidationError("NOCAT grade witness count does not cover all strata")
    paths = []
    for ref in refs:
        if not isinstance(ref, dict):
            raise jsonschema.ValidationError("NOCAT witness reference is not an object")
        path = ref.get("file")
        if (not isinstance(path, str) or not path or path.startswith("/") or
                ".." in path.split("/") or "\0" in path):
            raise jsonschema.ValidationError("NOCAT witness path is unsafe")
        if (ref.get("kind") != "empty" or ref.get("replayed") is not True or
                not _SHA256_RE.fullmatch(str(ref.get("sha256", "")))):
            raise jsonschema.ValidationError("NOCAT witness reference is not replay-bound")
        paths.append(path)
    if len(paths) != len(set(paths)):
        raise jsonschema.ValidationError("NOCAT witness paths are not unique")
    return grade


def load_verdicts(path):
    """Read + validate a verdicts@v1 file, returning its `results` map (the per-cat records)."""
    doc = validate_verdicts(json.load(open(path)))
    return doc["results"]
