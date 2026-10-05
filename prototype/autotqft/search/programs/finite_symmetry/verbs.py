"""Worker verbs for the finite-symmetry program.

Every verb returns record ids, run-root relative paths, and typed outcomes.
Candidate bytes are written under ``<run root>/candidates`` and never returned.
"""

from __future__ import annotations

import os

from autotqft.evidence import exact_json as CI
from autotqft.search import candidate as CANDIDATE
from autotqft.search.pointed_quadratic import BICHARACTER as BICHARACTER
from autotqft.search import pointed_quadratic as QUADRATIC
from autotqft.search import braided_ty as TY
from autotqft.search.representation import DIHEDRAL, S3_DOUBLE, A4_DOUBLE, S3_TWISTED_DOUBLE, A4_TWISTED_DOUBLE, S4, RepresentationConstructor
from autotqft.search import quantum_group as QUANTUM_GROUP
from autotqft.search.programs import AUTHORITY, parameters

PRODUCER_KIND = "untrusted_worker"
PRODUCER_RULESET = "dsh-tools-on-v4-bicharacter-selection@v1"
DETERMINISTIC_RULESET = "deterministic-v4-bicharacter-enumeration@v1"
MAX_SLOTS = 16
FAMILIES = {
    "pointed-bicharacter-v4": BICHARACTER,
    "pointed-quadratic-v4": QUADRATIC.V4,
    "pointed-quadratic-z2-z4": QUADRATIC.Z2_Z4,
    "pointed-quadratic-z3-z3": QUADRATIC.Z3_Z3,
    "braided-ty-v4": TY.V4,
    "braided-ty-e3": TY.E3,
    "dihedral-representation": DIHEDRAL,
    "s3-drinfeld-double": S3_DOUBLE,
    "a4-drinfeld-double": A4_DOUBLE,
    "s3-cyclic-twisted-double": S3_TWISTED_DOUBLE,
    "a4-cyclic-twisted-double": A4_TWISTED_DOUBLE,
    "s4-tensor-constructions": S4,
    "a1-wzw": QUANTUM_GROUP.A1,
    "odd-metaplectic-so5": QUANTUM_GROUP.SO5,
}
_PROGRAM_FAMILIES = {
    "extension": ("pointed-quadratic-z2-z4",),
    "symmetry": ("a1-wzw", "odd-metaplectic-so5"),
}


def _refuse(cls, reason):
    from autotqft.dshworker import WorkerRefused
    raise WorkerRefused(cls, reason)


def _family(params, program):
    program_name = program.manifest["name"]
    extension = program_name == "extension"
    allowed = _PROGRAM_FAMILIES.get(program_name, FAMILIES)
    default = next(iter(allowed))
    name = params.get("family", default)
    if not isinstance(name, str) or name not in allowed:
        _refuse("unsupported", "family is outside this program's constructor domain")
    if program_name == "symmetry" and any(key in params for key in ("sketch", "root_datum", "global_form")):
        _refuse("unsupported", "use the declared A1 level or fixed SO(5)2 parameters; general root data/global forms are not implemented")
    if "extension_group" in params:
        group = params["extension_group"]
        if not extension or not isinstance(group, str) or group.replace(" ", "").lower() != "z2xz4":
            _refuse("unsupported", "only the split abelian extension Z2 x Z4 is implemented")
    return name, FAMILIES[name]


def _candidate_root(worker):
    if worker.run_root is None:
        _refuse("invalid_request", "no run root; this session cannot write candidates")
    root = worker.run_root / "candidates"
    root.mkdir(parents=True, exist_ok=True)
    return root


def _supports_parameter_orbits(constructor):
    return isinstance(constructor, QUADRATIC.PointedQuadraticConstructor) or constructor in (TY.V4, TY.E3)


def _parameter_schema(program, properties=None, *, required=(), orbits=False):
    names = _PROGRAM_FAMILIES.get(program.manifest["name"], FAMILIES)
    if orbits:
        names = [name for name in names if _supports_parameter_orbits(FAMILIES[name])]
    schema = {"type": "object", "properties": {"family": {
        "type": "string", "enum": list(names),
        "description": "Select a constructor-backed family supported by this program and verb."},
        **(properties or {})}}
    if required:
        schema["required"] = list(required)
    return schema


@parameters(_parameter_schema)
def describe(params, worker, program):
    """Describe a supported family and its exact parameter denominator, not a category census."""
    del worker
    name, constructor = _family(params, program)
    m = program.manifest
    stratum = constructor.stratum_document()["body"]
    result = {
        "authority": AUTHORITY,
        "program": m["name"], "coordinate": m["coordinate"],
        "denominator": {"kind": "finite", "count": stratum["parameter_count"]},
        "output_profile": m["output_profile"],
        "theorem_dependencies": m["theorem_dependencies"],
        "constructor_state": m["constructor_state"],
        "family": constructor.FAMILY, "family_key": name,
        "constructor_route": constructor.CONSTRUCTOR_ROUTE,
        "parameter_schema": constructor.PARAMETER_SCHEMA,
        "supported_families": list(_PROGRAM_FAMILIES.get(m["name"], FAMILIES)),
        "how": "Propose compact constructor parameters, or read stratum(family, start, limit) for a bounded page and select point_ordinals. Omit selections for deterministic stratum order. Call validate directly: it constructs complete N/F/R, runs the common exact verifier and retains evidence, without identity. Optional identify(validation_ordinal, seconds) computes scalar braided identity from the original proof; retries do not reconstruct or reverify. Parameter counts are not distinct-category counts.",
    }
    if m["name"] == "extension":
        result["supported_extensions"] = ["Z2 x Z4"]
    if isinstance(constructor, RepresentationConstructor):
        result["output_scope"] = stratum["output_scope"]
    return result


@parameters(lambda program: _parameter_schema(program, {
    "start": {"type": "integer", "minimum": 1, "description": "First source ordinal, inclusive; default 1."},
    "limit": {"type": "integer", "minimum": 1, "maximum": 32, "description": "Maximum rows to return; default 16. This limits the view, never the mathematical domain."},
}))
def stratum(params, worker, program):
    """Return a bounded view of the unchanged full source stratum, not a complete stratum document or a category census."""
    del worker
    name, constructor = _family(params, program)
    document = constructor.stratum_document()
    body = document["body"]
    rows = body["parameter_points"]
    start, limit = params.get("start", 1), params.get("limit", 16)
    if type(start) is not int or not 1 <= start <= len(rows) or type(limit) is not int or not 1 <= limit <= 32:
        _refuse("invalid_request", "start must identify a source ordinal and limit must be an integer from 1 to 32")
    page = rows[start - 1:start - 1 + limit]
    next_start = start + len(page)
    return {"authority": AUTHORITY, "family_key": name, "stratum_view": {
        "source_schema": document["schema"], "source_stratum_id": document["stratum_id"],
        "source_metadata": {key: value for key, value in body.items() if key != "parameter_points"},
        "parameter_points": page, "start": start, "returned_count": len(page),
        "next_start": next_start if next_start <= len(rows) else None,
        "complete_parameter_list_returned": len(page) == len(rows),
    }}


@parameters(lambda program: _parameter_schema(program, required=("family",), orbits=True))
def parameter_orbits(params, worker, program):
    """Read all exact parameter orbits for a supported pointed or TY family.

    Pass representative_point_ordinal values to propose(point_ordinals=...).
    This finite view avoids choosing parameter duplicates; it neither writes
    candidates nor replaces complete verification and SP2 identity.
    """
    del worker
    name, constructor = _family(params, program)
    if not _supports_parameter_orbits(constructor):
        _refuse("unsupported", "parameter orbits require a pointed-quadratic or braided-TY family")
    return {"authority": AUTHORITY, "family_key": name,
            "parameter_orbits": constructor.parameter_orbits()}


@parameters(lambda program: _parameter_schema(program, {
        "slots": {"type": "integer", "minimum": 1, "maximum": MAX_SLOTS, "description": "How many proposal slots to fill."},
        "matrix_codes": {"type": "array", "items": {"type": "string"}, "description": "Matrix codes m00m01m10m11 chosen from the stratum; omit for deterministic enumeration in stratum order."},
        "parameter_codes": {"type": "array", "items": {"type": "string"}, "description": "Quadratic-form codes from the selected stratum."},
        "point_ordinals": {"type": "array", "items": {"type": "integer", "minimum": 1}, "description": "One exact stratum ordinal per slot, including repeats. Do not combine selection fields."},
        "parameters": {"type": "array", "items": {"type": "object"}, "description": "One compact constructor input per slot, instead of catalogue selection. Bicharacter: {matrix} (2x2 binary, nonsingular symmetrization). Quadratic: {p_parameters: [p0,p1], q01_parameter}, in the source ranges. Braided TY: {matrix, tau_sign, generator_delta_signs, epsilon_sign}; matrix symmetric nonsingular binary of size 2 (V4) or 3 (E3), all signs +/-1, one delta sign per generator. No other keys; do not combine selection fields. Dihedral: {rotation_order: n}, integer 3 through 12, group order 2n; symmetric braided output, not modular. Untwisted S3/A4 Drinfeld double: {}, one fixed construction per group. s3-cyclic-twisted-double: {cyclic_cocycle: 1}; a4-cyclic-twisted-double: {cyclic_cocycle: 1} or {cyclic_cocycle: 2}. These inflate the specified cyclic quotient cocycle and change the full tensor construction, not only R; no arbitrary H3 or general gauging. S4-ring: {construction: 'representation'} or {construction: 'three-fermion-equivariantization'}, changing the full tensor construction, not just R. A1/WZW: {level: k}, integer 1 through 4. Fixed SO(5)2: {}. These are public search windows, not physical symmetry actions. Existing exact constructors validate the domain."},
        "extension_group": {"type": "string", "description": "For the extension program only: Z2 x Z4."},
    }, required=("slots",)))
def propose(params, worker, program):
    """Propose selected finite-family parameters through one common, method-labelled candidate writer."""
    family, constructor = _family(params, program)
    program_name = program.manifest["name"]
    slots = params.get("slots")
    if type(slots) is not int or not 1 <= slots <= MAX_SLOTS:
        _refuse("invalid_request", "slots must be an integer between 1 and %d" % MAX_SLOTS)
    selections = [key for key in ("matrix_codes", "parameter_codes", "point_ordinals", "parameters")
                  if key in params]
    if any(type(params[key]) is not list for key in selections):
        _refuse("invalid_request", "parameter selection fields must be explicit lists; omit them for deterministic enumeration")
    selections = [key for key in selections if params[key]]
    if len(selections) > 1:
        _refuse("invalid_request", "supply only one parameter selection field")
    field = selections[0] if selections else "point_ordinals"
    rows = constructor.stratum_document()["body"]["parameter_points"]
    row_key = {"matrix_codes": "matrix_code", "parameter_codes": "parameter_code", "point_ordinals": "ordinal", "parameters": None}[field]
    if (field == "matrix_codes" and constructor is not BICHARACTER) or (row_key and any(row_key not in row for row in rows)):
        _refuse("invalid_request", "selection field does not identify points in this family")
    codes = params[field] if selections else [row["ordinal"] for row in rows[:slots]]
    value_type = dict if field == "parameters" else int if field == "point_ordinals" else str
    if not isinstance(codes, list) or len(codes) != slots or any(type(c) is not value_type for c in codes):
        _refuse("invalid_request", "selection must list exactly one correctly typed value per slot")
    table = {row[row_key]: row for row in rows} if row_key else {}
    input_keys = (constructor.INPUT_KEYS if isinstance(constructor, (QUANTUM_GROUP.QuantumGroupConstructor, RepresentationConstructor)) else
                  ("matrix",) if constructor is BICHARACTER else
                  ("matrix", "tau_sign", "generator_delta_signs", "epsilon_sign") if constructor in (TY.V4, TY.E3) else
                  ("p_parameters", "q01_parameter"))
    ruleset = (PRODUCER_RULESET if constructor is BICHARACTER else
               "dsh-tools-on-z2-z4-quadratic-form-selection@v1" if program_name == "extension" else
               "dsh-tools-on-" + family + "-selection@v1")
    kind = PRODUCER_KIND
    if not selections:
        ruleset = (DETERMINISTIC_RULESET if constructor is BICHARACTER else
                   "deterministic-z2-z4-quadratic-form-enumeration@v1" if program_name == "extension" else
                   "deterministic-" + family + "-stratum-order@v1")
        kind = "deterministic_enumerator"
    root = _candidate_root(worker)
    ordinal = len(worker.ledger["candidates"])
    out = []
    for code in codes:
        ordinal += 1
        row = table.get(code) if row_key else code
        selection = {"point_ordinal" if row_key == "ordinal" else row_key or "parameters": code,
                     "family_key": family}
        record = {"ordinal": ordinal, "program": program_name,
                  "ruleset": ruleset, "producer_kind": kind}
        try:
            if row is None:
                raise ValueError("parameter is outside the stratum")
            parameter = constructor.build_parameter(**(
                row if field == "parameters" else {key: row[key] for key in input_keys}))
            selection.update({key: parameter["body"][key]
                              for key in ("matrix_code", "parameter_code", "point_ordinal") if key in parameter["body"]})
            if constructor is BICHARACTER:
                selection["point_ordinal"] = next(point["ordinal"] for point in rows
                                                  if point["matrix_code"] == parameter["body"]["matrix_code"])
            elif constructor is QUANTUM_GROUP.SO5:
                selection["point_ordinal"] = 1
        except (TypeError, ValueError):
            record["outcome"] = "malformed_or_off_stratum"
        else:
            stem = "%04d" % ordinal
            payload_file = stem + "-parameter.json"
            (root / payload_file).write_bytes(CI.canonical_bytes(parameter))
            envelope = CANDIDATE.build_parameter_candidate(
                os.fspath(root), payload_file, constructor.PARAMETER_SCHEMA,
                "symmetry_coordinate", kind, ruleset,
                presentation_profile=getattr(constructor, "INDEXING", "scalar@v1"))
            candidate_file = stem + "-candidate.json"
            (root / candidate_file).write_bytes(CI.canonical_bytes(envelope))
            record.update(candidate_record_id=envelope["candidate_record_id"],
                          artifact="candidates/" + candidate_file, outcome="proposed")
        record.update(selection)
        worker.ledger["candidates"].append(dict(record))
        out.append(record)
        worker.checkpoint()
    result = {"authority": AUTHORITY, "ruleset": ruleset, "candidates": out}
    if program_name == "extension":
        result["extension_group"] = "Z2 x Z4"
    return result
