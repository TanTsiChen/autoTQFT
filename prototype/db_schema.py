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

Exact constructive realization evidence has a separate Python-side schema.  It
does not cross the Julia boundary and is recomputed by its family-specific
exact verifier before it can affect KB validity.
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
FUSION_CATEGORY_REALIZATION_V1 = "fusion-category-realization@v1"
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


@functools.lru_cache(maxsize=None)
def schema(filename):
    with open(os.path.join(_HERE, "schemas", filename)) as fh:
        return json.load(fh)


def validate_spec(doc):
    """Validate a spec@v1 document; raise jsonschema.ValidationError on violation.  Returns the doc."""
    jsonschema.validate(doc, schema("spec.schema.json"))
    return doc


def validate_fusion_realization(doc):
    """Validate the shape of an exact constructive categorification witness."""
    jsonschema.validate(
        doc, schema("fusion_category_realization.schema.json"))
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


def _validate_pivot_partition(strata, label):
    """Validate an exhaustive M1/explicit gauge-pivot partition."""
    if strata["pivots"] != strata["m1_pivots"] + strata["strata_pivots"]:
        raise jsonschema.ValidationError("%s pivot partition is not exhaustive" % label)
    if strata["m1_pivots"] != len(strata["m1"]):
        raise jsonschema.ValidationError("%s M1 pivot count does not match its manifest" % label)
    if strata["strata_pivots"] != len(strata["strata"]):
        raise jsonschema.ValidationError("%s stratum count does not match its manifest" % label)
    m1 = strata["m1"]
    explicit = [r["pivot"] for r in strata["strata"]]
    if len(m1) != len(set(m1)) or len(explicit) != len(set(explicit)):
        raise jsonschema.ValidationError("%s pivot manifests contain duplicates" % label)
    if set(m1) & set(explicit):
        raise jsonschema.ValidationError("%s M1 and explicit strata overlap" % label)
    return explicit


def _terminal_f_verdicts(rows):
    proved = sum(1 for row in rows if row.get("verdict") == "PROVED")
    disproved = sum(1 for row in rows if row.get("verdict") == "DISPROVED")
    return {
        "total": len(rows),
        "proved": proved,
        "disproved": disproved,
        "unresolved": len(rows) - proved - disproved,
    }


def _validate_partition(groups, expected, label):
    flat = [item for group in groups for item in group]
    if len(flat) != len(set(flat)) or set(flat) != set(expected):
        raise jsonschema.ValidationError("%s is not a disjoint exhaustive partition" % label)


def _validate_ring_automorphisms(rows, labels, unit, nrows):
    expected = set(labels)
    seen = set()
    nv = {(a, b, c): int(n) for a, b, c, n in nrows}
    for row in rows:
        key = tuple(row)
        if len(row) != len(labels) or set(row) != expected or key in seen:
            raise jsonschema.ValidationError("F quotient automorphism manifest is not a unique permutation set")
        seen.add(key)
        sigma = dict(zip(labels, row))
        if sigma[unit] != unit:
            raise jsonschema.ValidationError("F quotient automorphism does not fix the tensor unit")
        for a in labels:
            for b in labels:
                for c in labels:
                    if nv.get((a, b, c), 0) != nv.get((sigma[a], sigma[b], sigma[c]), 0):
                        raise jsonschema.ValidationError(
                            "F quotient automorphism does not preserve the fusion tensor")
    if tuple(labels) not in seen:
        raise jsonschema.ValidationError("F quotient automorphism manifest omits the identity")
    signatures = {
        a: (
            a == unit,
            tuple(sorted(nv.get((a, b, c), 0) for b in labels for c in labels)),
            tuple(sorted(nv.get((b, a, c), 0) for b in labels for c in labels)),
        )
        for a in labels
    }
    exhaustive = set()

    def visit(sigma, remaining):
        if not remaining:
            exhaustive.add(tuple(sigma[a] for a in labels))
            return
        a = remaining[0]
        for target in labels:
            if target in sigma.values() or signatures[a] != signatures[target]:
                continue
            sigma[a] = target
            assigned = tuple(sigma)
            if all(nv.get((x, y, z), 0) ==
                   nv.get((sigma[x], sigma[y], sigma[z]), 0)
                   for x in assigned for y in assigned for z in assigned):
                visit(sigma, remaining[1:])
            del sigma[a]

    visit({unit: unit}, [a for a in labels if a != unit])
    if seen != exhaustive:
        raise jsonschema.ValidationError("F quotient automorphism manifest is not exhaustive")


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
        _validate_pivot_partition(strata, "NOCAT proof")
        refs = [proof["slice"]["witness"]["file"]]
        refs += [r["witness"]["file"] for r in strata["strata"]]
        if len(refs) != len(set(refs)):
            raise jsonschema.ValidationError("NOCAT proof witness paths are not unique")
        replays = [proof["slice"]["replay"]] + [r["replay"] for r in strata["strata"]]
        if any(any(v is False for v in replay["checks"].values()) for replay in replays):
            raise jsonschema.ValidationError("NOCAT proof replay contains a failed check")
    if pent.get("status") == "SOLVED":
        if status not in ("OK", "UNRESOLVED") or doc["gate"]["outcome"] != "PROVED":
            raise jsonschema.ValidationError("SOLVED pentagon output requires a proved ring and a live result lane")
        nsol = pent.get("n_solutions", 0)
        ncert = pent.get("n_certified", 0)
        if nsol < 1 or ncert < 1:
            raise jsonschema.ValidationError("SOLVED pentagon output requires at least one certified F-table")
        if len(doc["f_classes"]) != nsol:
            raise jsonschema.ValidationError("SOLVED n_solutions does not match f_classes manifest")
        if sum(1 for r in doc["f_classes"] if r.get("verdict") == "PROVED") != ncert:
            raise jsonschema.ValidationError("SOLVED n_certified does not match checker verdicts")
        r4 = doc["r4"]
        if r4["extracted"] != nsol:
            raise jsonschema.ValidationError("R4 slice count does not match SOLVED extraction")
        localization = r4.get("localization")
        if localization is not None:
            if localization["reduced_nvars"] > localization["original_nvars"]:
                raise jsonschema.ValidationError(
                    "localized R4 has more reduced variables than original variables")
            expected_anchor = (
                localization["reduced_nvars"] == 0 and
                localization["factor_count"] == 0)
            if localization["zero_dimensional_anchor"] is not expected_anchor:
                raise jsonschema.ValidationError(
                    "localized R4 zero-dimensional anchor is inconsistent")
        if r4["certified"]:
            counted = r4.get("vdim_radical", r4.get("vdim"))
            if r4["dim"] != 0 or counted != nsol or r4["trust"] == "residual":
                raise jsonschema.ValidationError("R4 certified slice has inconsistent count or trust")
        if r4["trust"] == "witnessed":
            if not r4["certified"] or "witness" not in r4 or "replay" not in r4:
                raise jsonschema.ValidationError("witnessed R4 slice lacks its witness or replay")
            if r4["replay"]["checks"]["standard_monomials"] != nsol:
                raise jsonschema.ValidationError("R4 replay count does not match SOLVED extraction")
        fcomp = doc["f_completeness"]
        accounting = _terminal_f_verdicts(doc["f_classes"])
        if fcomp["terminal_verifier"] != accounting:
            raise jsonschema.ValidationError("global F completeness verifier accounting is inconsistent")
        coverage = fcomp["coverage"]
        quotient = fcomp["quotient"]
        if coverage["certified"]:
            if accounting["unresolved"] != 0:
                raise jsonschema.ValidationError("global F coverage has nonterminal verifier rows")
            if coverage["route"] == "trivial":
                if r4["trust"] != "theorem" or nsol != 1:
                    raise jsonschema.ValidationError("trivial global F coverage has nontrivial R4 evidence")
            else:
                if coverage["route"] != "main_slice_plus_empty_pivot_strata":
                    raise jsonschema.ValidationError("global F coverage uses a local-only route")
                if r4["trust"] != "witnessed" or not r4["certified"]:
                    raise jsonschema.ValidationError("global F coverage lacks witnessed slice completeness")
                if "slice" not in coverage or "strata" not in coverage:
                    raise jsonschema.ValidationError("global F coverage lacks slice or cover evidence")
                sl = coverage["slice"]
                if (sl["extracted"] != nsol or sl["witness"] != r4["witness"] or
                        sl["replay"] != r4["replay"]):
                    raise jsonschema.ValidationError("global F coverage slice is not bound to R4")
                _validate_pivot_partition(coverage["strata"], "global F coverage proof")
                refs = [sl["witness"]["file"]]
                refs += [row["witness"]["file"] for row in coverage["strata"]["strata"]]
                if len(refs) != len(set(refs)):
                    raise jsonschema.ValidationError("global F coverage witness paths are not unique")
        if quotient["certified"]:
            if accounting["unresolved"] != 0:
                raise jsonschema.ValidationError("F quotient has nonterminal verifier rows")
            proved_ids = [int(row["k"]) for row in doc["f_classes"]
                          if row.get("verdict") == "PROVED"]
            if quotient["n_gauge_classes"] != len(quotient["gauge_classes"]):
                raise jsonschema.ValidationError("F quotient gauge-class count is inconsistent")
            if quotient["n_orbits"] != len(quotient["orbits"]):
                raise jsonschema.ValidationError("F quotient orbit count is inconsistent")
            _validate_partition(quotient["gauge_classes"], proved_ids, "F gauge classes")
            _validate_partition(quotient["orbits"], proved_ids, "F equivalence orbits")
            orbit_sets = [set(group) for group in quotient["orbits"]]
            if any(not any(set(group) <= orbit for orbit in orbit_sets)
                   for group in quotient["gauge_classes"]):
                raise jsonschema.ValidationError("F equivalence orbit splits a gauge class")
            obj = doc["object"]
            _validate_ring_automorphisms(
                quotient["automorphisms"], obj["labels"], obj["unit"], obj["N"])
            if quotient["route"] == "trivial":
                if (quotient["trust"] != "theorem" or not coverage["certified"] or
                        coverage["route"] != "trivial" or nsol != 1):
                    raise jsonschema.ValidationError("inconsistent trivial F quotient certificate")
            elif (quotient["route"] != "exact_aut_gauge_orbits" or
                  quotient["trust"] != "exact_checker"):
                raise jsonschema.ValidationError("unsupported F quotient certificate route")
        expected_complete = coverage["certified"] and quotient["certified"]
        if fcomp["certified"] is not expected_complete:
            raise jsonschema.ValidationError(
                "overall F completeness does not equal coverage plus quotient completeness")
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
