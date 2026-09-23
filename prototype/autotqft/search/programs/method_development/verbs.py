"""Worker verbs for the method-development program.

The loop this program hosts:

    propose_method (statement + assumptions + authorized Python/Julia source)
      -> run_method: confined, budgeted execution on declared inputs
      -> validate (the shared verb): completion, qualified exact verifier,
         identity disposition, retained evidence through complete presented profiles
      -> feedback: typed diagnostics per experiment and candidate
      -> revise_method / conclude_method: reasoned revision, retry or stop
      -> qualify_method: the worker checks the rule for a declared domain
      -> list_methods / apply_method in a later session: scoped reuse from
         an explicitly authorized method root on fresh inputs.

Every artifact lives under ``<run root>/method-experiments``.  Generated code
runs only inside the confined execution backend with copied inputs and one
declared output file; it cannot reach the checkout, retained roots, the
network or child processes.  Nothing here grants validity: a method's output
is an ordinary untrusted candidate and only the unchanged exact owners decide
it.  Qualification is an operational availability record for an experimental
scope, computed from retained evidence by this worker, never from a claim of
the proposer, and withdrawn again when a later in-domain experiment of the
same exact version blocks the rule.
"""

from __future__ import annotations

import ast
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import files as EVIDENCE_FILES
from autotqft.evidence import finite_symmetry as BRIDGE
from autotqft.completion import contract as COMPLETION
from autotqft.backends import confined as CONFINED
from autotqft.backends import julia_process as JULIA
from autotqft.search import candidate as CANDIDATE
from autotqft.search.presented import SCALAR as PRESENTED, FUSION, BRAIDED
from autotqft.search.programs import AUTHORITY, parameters
from autotqft.search.programs import validate as VALIDATE
from autotqft.search.programs.method_development import candidate_outcome
from autotqft.verification import closed_object as CLOSED
from autotqft.verification import scalar_spec as SPEC

PROGRAM_NAME = "method-development"
ROOT_DIRECTORY = "method-experiments"
RULESET_GENERATED = "dsh-generated-method@v1"
RULESET_REUSED = "dsh-reused-generated-method@v1"
QUALIFICATION_SCHEMA = "autotqft-method-qualification@v1"
MAX_METHODS = 8
MAX_VERSIONS_DEFAULT = 5
MAX_EXPERIMENTS_PER_VERSION = 16
MAX_SLOTS = 16
MAX_SOURCE_BYTES = 65536
MAX_TEXT_BYTES = 16384
MAX_INPUT_BYTES = 4096
MAX_SPEC_BYTES = 1048576
MAX_LITERAL_DEGREE = 64
MAX_LITERAL_BITS = 256
MAX_LABEL_CHARS = 64
MAX_NAME_CHARS = 200
MAX_SECONDS = 60
DEFAULT_SECONDS = 30
STDERR_TAIL = 2000
STREAM_TAIL = 65536
_NAME = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
_KIT_SOURCE = (Path(__file__).with_name("kit.py")).read_text(encoding="utf-8")
_KIT_SHA256 = hashlib.sha256(_KIT_SOURCE.encode("utf-8")).hexdigest()
_TEXT_LIMIT = "AUTOTQFT_METHOD_MAX_VERSIONS"
_PRESENTATIONS = {"scalar-N/F/R": PRESENTED,
                  FUSION.PRESENTATION_PROFILE: FUSION,
                  BRAIDED.PRESENTATION_PROFILE: BRAIDED}
REPORT_PROFILE = "untrusted-research-report"

# Experiment classifications written by run_method / apply_method. Only
# `candidate_written` produces a candidate; the others are typed nonresults of
# the experiment and never statements about a category. `ingestion_failure`
# is the worker's own failure to read an output; it is retained like any other
# attempt and blocks qualification of the version like an invalid output.
EXPERIMENT_CLASSES = ("candidate_written", "research_report", "unsupported_input", "execution_unavailable", "resource_stop",
                      "implementation_failure", "invalid_output", "unsupported_output", "ingestion_failure")
# Outcome classes feedback derives for a candidate from the shared validation
# ledger. `mathematical_counterexample` is reserved for a verifier receipt that
# says DISPROVED; `contract_rejection` is every other typed exact rejection
# (completion refusal, INPUT_INVALID, integrity failure) and is a nonresult.
OUTCOME_CLASSES = ("terminal_complete_verified_identity", "complete_verified_identity_unresolved",
                   "mathematical_counterexample", "contract_rejection",
                   "unsupported", "unresolved", "not_validated")
_BLOCKING_EXPERIMENTS = ("implementation_failure", "invalid_output", "unsupported_output", "ingestion_failure")
_LIMITING_EXPERIMENTS = ("research_report", "unsupported_input", "resource_stop", "execution_unavailable")
_BLOCKING_OUTCOMES = ("mathematical_counterexample", "contract_rejection")

# The bounded JSON Schema subset a statement may use for its input domain:
# no references, no regular expressions, no composition, bounded depth and
# size, so evaluating an input against it costs nothing that the confined
# execution budget does not cover.
_SCHEMA_KEYS = frozenset(("type", "properties", "required", "additionalProperties", "enum", "const",
                          "minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum", "multipleOf",
                          "items", "minItems", "maxItems", "minLength", "maxLength", "description", "title"))
_SCHEMA_TYPES = frozenset(("object", "integer", "number", "boolean", "string", "array"))
_SCHEMA_INTEGER_KEYS = ("minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum", "multipleOf",
                        "minItems", "maxItems", "minLength", "maxLength")
_SCHEMA_MAX_NODES = 64
_SCHEMA_MAX_DEPTH = 4

STATEMENT_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["subject", "assumptions", "theorem_dependencies", "input_domain", "output_profile",
                 "intended_benefit"],
    "properties": {
        "subject": {"type": "string", "minLength": 1, "maxLength": 2000},
        "assumptions": {"type": "array", "minItems": 1, "maxItems": 16,
                        "items": {"type": "string", "minLength": 1, "maxLength": 1000}},
        "theorem_dependencies": {"type": "array", "maxItems": 16,
                                 "items": {"type": "string", "minLength": 1, "maxLength": 500}},
        "input_domain": {"type": "object", "additionalProperties": False,
                         "required": ["description", "parameter_schema"],
                         "properties": {"description": {"type": "string", "minLength": 1, "maxLength": 2000},
                                        "parameter_schema": {"type": "object"}}},
        "output_profile": {"enum": [*_PRESENTATIONS, REPORT_PROFILE]},
        "intended_benefit": {"type": "string", "minLength": 1, "maxLength": 2000},
        "max_rank": {"type": "integer", "minimum": 1},
    },
}

CONVENTIONS = {
    "research_scope": (
        "Separate a search restriction from a theorem excluding categories. "
        "Solvable or weakly group-theoretical does not itself mean completely classified or previously identified. "
        "A family match/miss, matching modular data or a Galois orbit of twists does not prove category equivalence or novelty. "
        "A fusion graph belongs to a specified generator: even an A1 category can have a tensor-generating simple with a branching graph. "
        "Full transparency means symmetric, not necessarily Tannakian. "
        "Complete N/F or N/F/R validity does not alone supply the spherical, ribbon or unitary structure needed by a selected physical interpretation. "
        "Numerical recognition proposes exact coordinates; the ordinary exact verifier must still check the complete presentation. "
        "Failure of one presentation is not nonexistence for its ring; a known construction remains useful evidence, not a new discovery. "
        "State theorem hypotheses and the exact scope of every asserted obstruction. "
        "See docs/design/agentic-theory-control-and-proposal-experiments.md for the scientific boundary."),
    "research_report": "Declare output_profile=untrusted-research-report and omit max_rank for a calculation returning a diagnostic JSON object, not a category. Use the same construct(parameters) function and confined execution grant. Finite JSON numbers are allowed; all assertions, errors, timings and conclusions remain untrusted. No candidate, category verdict, distinctness or experimental category-method qualification is granted. run_method returns report metadata; feedback with report_reference=<experiment reference> reads one bounded report. Revision and further in-run calculations use the existing verbs. Do not fabricate a category to carry analysis.",
    "splitting_basis": "For a complete matrix N/F or N/F/R, construct(parameters) may return {spec: <the unchanged complete spec@v3>, splitting_basis: <an untrusted JSON object>} instead of the spec alone. This is still one output under the same combined byte grant. The basis object supplies simple_modules rows (label, positive integer vector_space_dimension) and fusion_basis (indexing=multiplicity@v2, channels with labels=[a,b,c] and injections, one (d_a*d_b)-by-d_c exact matrix per multiplicity). Tensor rows have left index first/right index fastest, with J_ab^c: V_c -> V_a tensor V_b and left_tree_i=sum_j right_tree_j*F[i,j]. The verifier checks every binary basis and triple equality; false/missing premises use generic pentagons. Full input, rigidity, F invertibility and both requested hexagons remain. This neither proves module/metric/UMTC claims nor supplies missing F or R. A scalar presentation cannot use this optional input.",
    "presentation": "Complete spec@v3 with scalar@v1 or multiplicity@v2 indexing: labels (distinct strings without '|'), unit, N as rows [a,b,c,n] for every nonzero fusion multiplicity, F and R tables, ring and cat strings, unrecognised []. Declare complete-exact-nf-presentation@v1 (R empty, no braiding claim) or complete-exact-nfr-presentation@v1. The retained scalar-N/F/R profile still requires scalar@v1, multiplicity_free true and rank <=16. A complete matrix proof with unsupported identity can support experimental method availability after the worker checks the qualification rule; it is not a distinct search terminal or a theorem about the method.",
    "F_key": "a|b|c|d|e|f is the scalar F^{abc}_d from ((a b) c) with the intermediate e in a*b to (a (b c)) with the intermediate f in b*c; d must lie in e*c and in a*f. Coordinates with the unit in position a, b or c are implicit (Kronecker gauge, value 1) and must not be listed; every other allowed coordinate must be listed.",
    "R_key": "a|b|c is the eigenvalue of the braiding a*b -> b*a in the channel c for nonunit a and b; unit legs are implicit 1 and must not be listed.",
    "matrix_keys": "F: a|b|c|d|e|f|alpha|beta|gamma|delta, source row (e,alpha,beta) and target column (f,gamma,delta), bounded by N_ab^e,N_ec^d,N_bc^f,N_af^d. R: a|b|c|alpha|beta, source row alpha<=N_ab^c, target column beta<=N_ba^c. Indices are canonical 1-based positive decimal integers; include zero entries. Unit F/R blocks are implicit Kronecker identities, not all-ones blocks. Omit them. Matrix pentagons/hexagons contract every intermediate object and multiplicity index; the scalar equations below are not matrix formulas. Return the exact dict directly; kit presentation/fkey/rkey remain scalar helpers.",
    "pentagon": "for all a,b,c,d,e; f in a*b; g in f*c with N(g,d,e); k with N(a,k,e); l in c*d with N(b,l,k): F(f,c,d,e,g,l)*F(a,b,l,e,f,k) = sum over h in b*c with N(a,h,g) and N(h,d,k) of F(a,b,c,g,f,h)*F(a,h,d,e,g,k)*F(b,c,d,k,h,l).",
    "hexagons": "for all a,b,c,d; e in c*a with N(e,b,d); g in c*b with N(a,g,d): R(c,a,e)*F(a,c,b,d,e,g)*R(c,b,g) = sum over f in a*b of F(c,a,b,d,e,f)*F(a,b,c,d,f,g)*R(c,f,d), and the same equation with every R replaced by its inverse and the braiding arguments swapped (R(a,c,e), R(b,c,g), R(f,c,d)).",
    "exact_literals": "{\"rat\": [p, q]} with q > 0 and gcd(p, q) = 1, or {\"coeffs\": [c0, ..., cn], \"root_order\": \"real_imag_lex_exact@v1\", \"root_index\": k} for an irreducible primitive integer polynomial with positive leading coefficient (ascending coefficients, degree >= 2) and the 1-based index of the selected root in the order of increasing real part then increasing imaginary part. autotqft_method_kit.root_of_unity(order, exponent) and rational(p, q) produce these. Bounds: polynomial degree at most %d, every integer at most %d bits; labels at most %d characters, ring and cat at most %d." % (MAX_LITERAL_DEGREE, MAX_LITERAL_BITS, MAX_LABEL_CHARS, MAX_NAME_CHARS),
    "source_contract": "The Python source must define construct(parameters) returning the declared complete spec@v3, optional spec/splitting_basis pair or untrusted research-report JSON object. It is compiled as its own module (so a leading from __future__ import is allowed) and runs under python -I in a confined process with copied inputs, the interpreter's installed packages (sympy, numpy) readable, no network, no child processes, a wall-clock limit and a memory ceiling. It may import autotqft_method_kit: rational(p, q=1), integer(n), root_of_unity(order, exponent), fkey(a, b, c, d, e, f), rkey(a, b, c), coordinate_universe(labels, unit, fusion), presentation(labels, unit, fusion, F, R, ring='generated', cat='generated') where fusion lists [a, b, c, 1] rows and F, R map keys to exact literals.",
    "input_schema": "input_domain.parameter_schema is a bounded JSON Schema subset: keywords type, properties, required, additionalProperties (boolean), enum, const, minimum, maximum, exclusiveMinimum, exclusiveMaximum, multipleOf, items, minItems, maxItems, minLength, maxLength, description, title; root type object; at most %d nodes and depth %d; no $ref, $defs, pattern or composition keywords." % (_SCHEMA_MAX_NODES, _SCHEMA_MAX_DEPTH),
}


def _refuse(cls, reason):
    from autotqft.dshworker import WorkerRefused
    raise WorkerRefused(cls, reason)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _write_json(path, document):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, sort_keys=True, indent=1) + "\n", encoding="utf-8")


def _read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _scrub(value):
    """Remove home paths from operational diagnostics, not scientific inputs."""
    if isinstance(value, dict):
        return {_scrub(key): _scrub(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_scrub(item) for item in value]
    if not isinstance(value, str):
        return value
    for home in {os.path.expanduser("~"), os.path.realpath(os.path.expanduser("~"))}:
        if home and home != "~":
            value = value.replace(home, "~")
    return value


def _state(worker):
    return worker.ledger.setdefault("method_development", {
        "methods": [], "versions": [], "experiments": [], "diagnoses": [],
        "qualifications": [], "revocations": [], "conclusions": [], "reuses": []})


def _root(worker):
    if worker.run_root is None:
        _refuse("invalid_request", "no run root; this session cannot develop methods")
    return worker.run_root / ROOT_DIRECTORY


def _max_versions():
    raw = os.environ.get(_TEXT_LIMIT, "").strip()
    if not raw:
        return MAX_VERSIONS_DEFAULT
    if not re.fullmatch(r"[1-9][0-9]*", raw) or int(raw) > 64:
        _refuse("invalid_request", _TEXT_LIMIT + " must be a positive integer up to 64")
    return int(raw)


def _grant(worker):
    """Freeze the launch owner's grant once; no model tool can enlarge it."""
    if not hasattr(worker, "method_execution_grant"):
        value = {"backends": ["python"], "seconds": MAX_SECONDS,
                 "memory_bytes": 2*1024**3, "output_bytes": MAX_SPEC_BYTES}
        raw = os.environ.get("AUTOTQFT_METHOD_EXECUTION")
        if raw is not None:
            try:
                value = json.loads(raw)
                if type(value) is not dict or set(value) != {"backends", "seconds", "memory_bytes", "output_bytes"}:
                    raise ValueError("needs exactly backends, seconds, memory_bytes, output_bytes")
                backends = value["backends"]
                if (type(backends) is not list or not backends or
                        any(b not in ("python", "julia") for b in backends) or len(set(backends)) != len(backends)):
                    raise ValueError("backends must select distinct python and/or julia")
                CONFINED.positive_limits(**{k: v for k, v in value.items() if k != "backends"})
            except (TypeError, ValueError) as exc:
                _refuse("invalid_request", "AUTOTQFT_METHOD_EXECUTION: " + str(exc))
        worker.method_execution_grant = value
        _state(worker)["execution_grant"] = CI.copy_exact(value)
    return worker.method_execution_grant


def _origin():
    return {
        "proposer_kind": "untrusted_worker", "proposal_method": "model", "firewall_class": "source_blind",
        "allowed_information": [
            "the program-method-development skill", "this program's describe output",
            "worker tool results returned in this session", "the proposer's own prior knowledge"],
        "external_records_supplied": False,
        "route": os.environ.get("AUTOTQFT_DSH_ROUTE"), "model": os.environ.get("AUTOTQFT_DSH_MODEL"),
        "reasoning_effort": os.environ.get("AUTOTQFT_DSH_EFFORT"),
        "note": "the run manifest records the effective route and model; a null value here means the worker environment did not carry it",
    }


def _method(worker, name, *, must_exist=True):
    if type(name) is not str or not _NAME.match(name) or len(name) > 64:
        _refuse("invalid_request", "name must match ^[a-z][a-z0-9]*(-[a-z0-9]+)*$ and be at most 64 characters")
    for record in _state(worker)["methods"]:
        if record["name"] == name:
            return record
    if must_exist:
        _refuse("invalid_request", "unknown method in this run: " + name)
    return None


def _version_record(worker, name, version):
    for record in _state(worker)["versions"]:
        if record["name"] == name and record["version"] == version:
            return record
    _refuse("invalid_request", "unknown version %s of method %s" % (version, name))


def _select_version(worker, method, params):
    version = params.get("version", method["latest_version"])
    if type(version) is not int or version < 1 or version > method["latest_version"]:
        _refuse("invalid_request", "version must be an integer from 1 to %d" % method["latest_version"])
    return _version_record(worker, method["name"], version)


def _version_directory(worker, version):
    return _root(worker) / version["path"].split("/", 1)[1]


# ---- statement and source admission ---------------------------------------

def _is_scalar(value):
    return value is None or type(value) in (bool, int, str)


def _check_schema(schema, depth, counter):
    """Admit only the bounded schema subset; raise ValueError naming the first violation."""
    if type(schema) is not dict:
        raise ValueError("every schema node must be a JSON object")
    counter[0] += 1
    if counter[0] > _SCHEMA_MAX_NODES:
        raise ValueError("more than %d schema nodes" % _SCHEMA_MAX_NODES)
    if depth > _SCHEMA_MAX_DEPTH:
        raise ValueError("schema nesting deeper than %d" % _SCHEMA_MAX_DEPTH)
    unsupported = sorted(key for key in schema if key not in _SCHEMA_KEYS)
    if unsupported:
        raise ValueError("unsupported schema keyword(s) %s; no $ref, $defs, pattern or composition keywords"
                         % ", ".join(str(key)[:40] for key in unsupported))
    if "type" in schema and (type(schema["type"]) is not str or schema["type"] not in _SCHEMA_TYPES):
        raise ValueError("type must be one of " + ", ".join(sorted(_SCHEMA_TYPES)))
    for key in ("description", "title"):
        if key in schema and (type(schema[key]) is not str or len(schema[key]) > 500):
            raise ValueError(key + " must be a string of at most 500 characters")
    if "properties" in schema:
        properties = schema["properties"]
        if (type(properties) is not dict or len(properties) > 32 or
                any(type(key) is not str or not key or len(key) > 64 for key in properties)):
            raise ValueError("properties must map at most 32 short names to schema nodes")
        for child in properties.values():
            _check_schema(child, depth + 1, counter)
    if "required" in schema:
        required = schema["required"]
        if (type(required) is not list or len(required) > 32 or any(type(key) is not str for key in required) or
                len(set(required)) != len(required)):
            raise ValueError("required must list at most 32 distinct property names")
    if "additionalProperties" in schema and type(schema["additionalProperties"]) is not bool:
        raise ValueError("additionalProperties must be a boolean")
    if "items" in schema:
        _check_schema(schema["items"], depth + 1, counter)
    if "enum" in schema:
        values = schema["enum"]
        if type(values) is not list or not 1 <= len(values) <= 64 or not all(_is_scalar(v) for v in values):
            raise ValueError("enum must list between 1 and 64 scalar values")
    if "const" in schema and not _is_scalar(schema["const"]):
        raise ValueError("const must be a scalar value")
    for key in _SCHEMA_INTEGER_KEYS:
        if key in schema and (type(schema[key]) is not int or abs(schema[key]) > 10 ** 12):
            raise ValueError(key + " must be an integer of magnitude at most 10^12")
    if "multipleOf" in schema and schema["multipleOf"] <= 0:
        raise ValueError("multipleOf must be positive")
    return schema


def _statement(statement):
    try:
        jsonschema.Draft202012Validator(STATEMENT_SCHEMA).validate(statement)
    except jsonschema.ValidationError as exc:
        _refuse("invalid_request", "statement is invalid: " + exc.message[:300])
    constructor = _PRESENTATIONS.get(statement["output_profile"])
    if constructor is None:
        if "max_rank" in statement:
            _refuse("invalid_request", "research reports do not declare a category max_rank")
    elif "max_rank" not in statement:
        _refuse("invalid_request", "a category method must declare max_rank")
    elif constructor.MAX_RANK is not None and statement["max_rank"] > constructor.MAX_RANK:
        _refuse("invalid_request", "statement exceeds the scalar profile's rank ceiling")
    schema = statement["input_domain"]["parameter_schema"]
    try:
        _check_schema(schema, 0, [0])
        if schema.get("type") != "object":
            raise ValueError("the root schema must declare type object")
        jsonschema.Draft202012Validator.check_schema(schema)
    except (ValueError, jsonschema.SchemaError) as exc:
        _refuse("invalid_request", "input_domain.parameter_schema is not an admitted bounded JSON Schema: " + str(exc)[:300])
    if len(CI.canonical_bytes(statement)) > MAX_TEXT_BYTES:
        _refuse("invalid_request", "statement exceeds %d bytes" % MAX_TEXT_BYTES)
    return CI.loads_canonical_document(CI.canonical_bytes(statement))


def _source(text, language="python"):
    if type(text) is not str or not text.strip():
        _refuse("invalid_request", language + "_source must be a non-empty string")
    raw = text.encode("utf-8")
    if len(raw) > MAX_SOURCE_BYTES:
        _refuse("invalid_request", language + "_source exceeds %d bytes" % MAX_SOURCE_BYTES)
    if language == "julia":
        return raw  # Parsing and every generated expression run only in confinement.
    try:
        tree = ast.parse(text, filename="method.py")
        compile(text, "method.py", "exec", dont_inherit=True)
    except SyntaxError as exc:
        _refuse("invalid_request", "python_source does not parse: %s (line %s)" % (exc.msg, exc.lineno))
    if not any(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "construct"
               for node in tree.body):
        _refuse("invalid_request", "python_source must define a top-level function construct(parameters)")
    return raw


def _source_selection(params, worker, previous=None):
    chosen = [language for language in ("python", "julia") if language + "_source" in params]
    if not chosen and previous is not None:
        language, raw = previous
    elif len(chosen) == 1:
        language = chosen[0]
        raw = _source(params[language + "_source"], language)
    else:
        _refuse("invalid_request", "Supply exactly one of python_source or julia_source.")
    if language not in _grant(worker)["backends"]:
        _refuse("invalid_request", "The launch grants no " + language + " method execution.")
    return language, raw


def _text(params, key, *, required):
    value = params.get(key)
    if value is None and not required:
        return None
    if type(value) is not str or not value.strip():
        _refuse("invalid_request", key + " must be a non-empty string")
    if len(value.encode("utf-8")) > MAX_TEXT_BYTES:
        _refuse("invalid_request", key + " exceeds %d bytes" % MAX_TEXT_BYTES)
    return value


def _program_text(source_raw, kit_source=_KIT_SOURCE, language="python"):
    """The exact program bytes a version executes: the kit and the generated source as separate modules."""
    if language == "julia":
        # JSON is an installed dependency, not generated or loaded from a checkout.
        return (b"using JSON\n" + source_raw + b'\n'
                b'_parameters = JSON.parsefile("parameters.json")\n'
                b'_spec = construct(_parameters)\n'
                b'open(joinpath(ENV["RESEARCH_OUTPUT"], "spec.json"), "w") do io\n'
                b'    JSON.print(io, _spec)\nend\n')
    driver = (
        "# autotqft method-development driver: the helper kit and the generated\n"
        "# method are compiled as separate modules inside the confined process.\n"
        "import json as _json, os as _os, sys as _sys, types as _types\n"
        "_KIT = %r\n"
        "_METHOD = %r\n"
        "_kit = _types.ModuleType('autotqft_method_kit')\n"
        "exec(compile(_KIT, 'autotqft_method_kit.py', 'exec'), _kit.__dict__)\n"
        "_sys.modules['autotqft_method_kit'] = _kit\n"
        "_method = _types.ModuleType('autotqft_generated_method')\n"
        "_method.__file__ = 'method.py'\n"
        "_sys.modules['autotqft_generated_method'] = _method\n"
        "exec(compile(_METHOD, 'method.py', 'exec'), _method.__dict__)\n"
        "_construct = getattr(_method, 'construct', None)\n"
        "if not callable(_construct):\n"
        "    raise TypeError('the generated method does not define a callable construct')\n"
        "with open('parameters.json', 'rb') as _handle:\n"
        "    _parameters = _json.loads(_handle.read().decode('utf-8'))\n"
        "_spec = _construct(_parameters)\n"
        "with open(_os.path.join(_os.environ['RESEARCH_OUTPUT'], 'spec.json'), 'w', encoding='utf-8') as _handle:\n"
        "    _json.dump(_spec, _handle, sort_keys=True)\n"
    ) % (kit_source, source_raw.decode("utf-8"))
    return driver.encode("utf-8")


def _version_id(name, version, statement, source_raw, kit_sha256, program_sha256, language="python"):
    # Bind the actual frozen executable, not whichever driver is current when
    # a later session reopens the qualified evidence. No current-code lookup.
    material = [name, version, statement, _sha256(source_raw), kit_sha256, program_sha256, language]
    return "method-version-sha256-" + _sha256(CI.canonical_bytes(material))


def _write_version(worker, method, version, statement, source_raw, rationale, predecessor, addresses, language):
    name = method["name"]
    directory = _root(worker) / name / ("v%04d" % version)
    if directory.exists():
        _refuse("invalid_request", "version directory already exists: %s" % directory.name)
    program_raw = _program_text(source_raw, language=language)
    extension = "py" if language == "python" else "jl"
    kit_raw = _KIT_SOURCE.encode() if language == "python" else b""
    kit_sha256 = _sha256(kit_raw)
    program_sha256 = _sha256(program_raw)
    record = {
        "name": name, "version": version, "language": language,
        "version_id": _version_id(name, version, statement, source_raw, kit_sha256, program_sha256, language),
        "source_sha256": _sha256(source_raw), "statement_sha256": _sha256(CI.canonical_bytes(statement)),
        "kit_sha256": kit_sha256, "program_sha256": program_sha256,
        "predecessor": predecessor, "addresses": list(addresses),
        "path": "%s/%s/v%04d" % (ROOT_DIRECTORY, name, version), "experiment_count": 0,
        "qualified": False, "revoked": False, "created_ordinal": len(_state(worker)["versions"]) + 1,
    }
    directory.mkdir(parents=True)
    (directory / ("method." + extension + ".txt")).write_bytes(source_raw)
    if language == "python":
        (directory / "kit.py.txt").write_bytes(kit_raw)
    (directory / ("program." + extension + ".txt")).write_bytes(program_raw)
    (directory / "RATIONALE.md").write_text(rationale, encoding="utf-8")
    _write_json(directory / "STATEMENT.json", statement)
    _write_json(directory / "VERSION.json", {"authority": AUTHORITY, **record})
    _state(worker)["versions"].append(record)
    method["latest_version"] = version
    method["version_count"] = version
    method["statement"] = statement
    return record


def _concluded(method):
    if method["concluded"] is not None:
        _refuse("invalid_request", "method %s was concluded as %s; propose a new method instead"
                % (method["name"], method["concluded"]["outcome"]))


# ---- describe -------------------------------------------------------------

QUALIFICATION_RULE = ("The worker qualifies one exact version for experimental availability in its declared domain when "
                      "at least one candidate of that version has a complete positive N/F or N/F/R proof in this run, "
                      "reopened by the evidence owner and bound to this exact version, input and declared output profile. "
                      "Identity may remain unresolved; this grants no distinct-category or method-theorem claim. "
                      "No in-domain experiment of that version may have "
                      "ended as a mathematical counterexample, contract rejection, invalid output, unsupported output, "
                      "implementation failure or ingestion failure. Resource stops, unavailable execution, "
                      "unsupported inputs and unresolved validations are recorded as limitations. A later in-domain "
                      "experiment of the same version that blocks the rule revokes the qualification. A category proposer's own "
                      "claim never qualifies a method.")


@parameters({"type": "object", "properties": {}})
def describe(params, worker, program):
    """Describe the method-development loop: statement, confined execution, shared validation, typed feedback, revision, qualification and scoped reuse."""
    del params
    m = program.manifest
    grant = _grant(worker)
    capability = CONFINED.execution_capability(max_seconds=grant["seconds"],
        memory_bytes=grant["memory_bytes"], output_bytes=grant["output_bytes"])
    return {
        "authority": AUTHORITY, "program": m["name"], "coordinate": m["coordinate"],
        "denominator": m["denominator"], "output_profile": m["output_profile"],
        "constructor_state": m["constructor_state"], "theorem_dependencies": m["theorem_dependencies"],
        "loop": ["propose_method", "run_method (slots, parameters)", "validate (candidate_record_id)",
                 "feedback", "revise_method or conclude_method", "run_method again", "qualify_method",
                 "later session with an authorized method root: list_methods, apply_method, validate, feedback with method_root"],
        "execution": capability,
        "execution_grant": CI.copy_exact(grant),
        "limits": {"max_methods_per_run": MAX_METHODS, "max_versions_per_method": _max_versions(),
                   "max_experiments_per_version": MAX_EXPERIMENTS_PER_VERSION,
                   "max_slots_per_run_call": MAX_SLOTS, "max_seconds_per_execution": grant["seconds"],
                   "max_source_bytes": MAX_SOURCE_BYTES, "max_rank": "each method's declared max_rank; scalar-N/F/R <=16",
                   "output_profiles": [*_PRESENTATIONS, REPORT_PROFILE],
                   "max_input_bytes": MAX_INPUT_BYTES, "max_output_bytes": grant["output_bytes"],
                   "max_literal_degree": MAX_LITERAL_DEGREE, "max_literal_bits": MAX_LITERAL_BITS,
                   "charging": "every admitted experiment (each parameters object of run_method or apply_method, whatever its class) is one proposal slot of this run"},
        "conventions": CONVENTIONS,
        "native_source_contract": "When the launch explicitly grants julia, supply julia_source instead of python_source. Define construct(parameters) returning the declared JSON output: complete category data or an untrusted research report. JSON and installed packages in the selected exact environment are readable, with no host checkout, credentials, package installation, child process or network access. There is no Julia helper kit. Generated parsing and top-level code run only in confinement. Backend absence is not permission to execute elsewhere. Emit JSON lines on stderr for meaningful internal phases; observations have no scientific authority.",
        "statement_template": {
            "subject": "the mathematical object the method constructs",
            "assumptions": ["each mathematical assumption the implementation relies on"],
            "theorem_dependencies": ["the theorem or classification each construction step depends on"],
            "input_domain": {"description": "which inputs the method claims to handle",
                             "parameter_schema": {"type": "object", "properties": {}, "required": []}},
            "output_profile": "scalar-N/F/R", "intended_benefit": "why this could yield distinct complete verified identities",
            "max_rank": 8,
        },
        "qualification_rule": QUALIFICATION_RULE,
        "selected_equivalence": "compare_matrix selects two complete positive matrix candidates from this program/run, an explicit categorical_profile (fusion_category for NF or braided_fusion_category for NFR), and a total seconds budget. It reuses original proofs, decides one C7 pair and checks its certificate. Optional supplied_witness names target_candidate_record_id, a complete target_to_source_labels bijection and every invertible target_basis_gauge block including unit channels, with exact literals. This route checks all F/R equations without map enumeration or gauge solving; a failed witness is unresolved, never DISTINCT. Without a witness the existing bounded exact search applies. EQUIVALENT/DISTINCT concerns only the selected profile and pair, not permanent category identity, global partition or novelty. Every attempt and total cost stays in matrix_comparisons and method feedback.",
        "selected_partition": "feedback optionally accepts selected_partition with distinct candidate_record_ids from the reported method/version and an explicit categorical_profile. It reads every selected original complete matrix proof and terminal scoped comparison, then returns COMPLETE or PAIR_REQUIRED with next_pair. Equivalence paths and identical complete presentations avoid unnecessary pair solves. Only the explicit finite selection is partitioned; all experiment outcomes and pair costs remain visible. No global identity, family coverage or novelty follows.",
        "authorized_method_roots": [r.name for r in _method_roots(worker)],
        "how": "Read the skill. Propose one method with a complete statement and source, run it on in-domain inputs, validate every written candidate, read feedback, revise with a reasoned rationale or conclude, and request experimental qualification only after a bound complete positive proof. Unresolved identity stays explicit. Never self-approve validity, novelty or release.",
    }


# ---- proposal and revision ------------------------------------------------

@parameters({
    "type": "object",
    "properties": {
        "name": {"type": "string", "description": "Method name: lowercase words joined by hyphens, new in this run."},
        "statement": {"type": "object", "description": "The method statement (see describe): subject, assumptions, theorem_dependencies, input_domain{description, parameter_schema}, explicit complete N/F or N/F/R output_profile, intended_benefit, max_rank."},
        "python_source": {"type": "string", "description": "Python source defining construct(parameters) -> spec@v3 dict; may import autotqft_method_kit."},
        "julia_source": {"type": "string", "description": "Instead of python_source, when the launch grants julia: source defining construct(parameters) -> complete spec@v3 dict. See describe.native_source_contract."},
        "rationale": {"type": "string", "description": "Why this method could yield distinct complete verified identities and how the assumptions justify the construction."},
    },
    "required": ["name", "statement", "rationale"],
})
def propose_method(params, worker, program):
    """Freeze an experimental method's statement and authorized Python/Julia source as version 1."""
    del program
    name = params.get("name")
    if _method(worker, name, must_exist=False) is not None:
        _refuse("invalid_request", "a method named %s already exists in this run" % name)
    if name in worker.registry:
        _refuse("invalid_request", "a repository program is named %s; choose another name" % name)
    state = _state(worker)
    if len(state["methods"]) >= MAX_METHODS:
        _refuse("budget_exhausted", "at most %d methods per run" % MAX_METHODS)
    statement = _statement(params.get("statement"))
    language, source_raw = _source_selection(params, worker)
    rationale = _text(params, "rationale", required=True)
    method = {"name": name, "latest_version": 0, "version_count": 0, "statement": statement,
              "origin": _origin(), "concluded": None, "qualified_versions": [], "revoked_versions": [],
              "created_ordinal": len(state["methods"]) + 1}
    state["methods"].append(method)
    record = _write_version(worker, method, 1, statement, source_raw, rationale, None, [], language)
    return {"authority": AUTHORITY, "name": name, "version": 1, "version_id": record["version_id"],
            "source_sha256": record["source_sha256"], "program_sha256": record["program_sha256"], "path": record["path"],
            "origin": method["origin"], "language": language, "executed": False, "validated": False,
            "next": "run_method with slots and one parameters object per slot inside the declared input domain"}


@parameters({
    "type": "object",
    "properties": {
        "name": {"type": "string", "description": "An existing method of this run."},
        "python_source": {"type": "string", "description": "Revised source; omit to keep the current source."},
        "julia_source": {"type": "string", "description": "Revised Julia source instead of python_source; requires the launch's julia grant."},
        "statement": {"type": "object", "description": "Revised statement; omit to keep the current statement (narrow the domain here when the failure shows an unsupported input)."},
        "rationale": {"type": "string", "description": "What the observed diagnostics showed and why this revision addresses them."},
        "addresses": {"type": "array", "items": {"type": "string"}, "description": "Experiment references from feedback this revision responds to, e.g. ['v0001/0002']."},
    },
    "required": ["name", "rationale"],
})
def revise_method(params, worker, program):
    """Freeze a revised version of a method with the rationale that links it to observed diagnostics; bounded by the version budget."""
    del program
    method = _method(worker, params.get("name"))
    _concluded(method)
    latest = _version_record(worker, method["name"], method["latest_version"])
    if method["latest_version"] >= _max_versions():
        _refuse("budget_exhausted", "method %s exhausted its %d versions; conclude it as unresolved or withdrawn"
                % (method["name"], _max_versions()))
    rationale = _text(params, "rationale", required=True)
    directory = _version_directory(worker, latest)
    previous_language = latest.get("language", "python")
    extension = "py" if previous_language == "python" else "jl"
    language, source_raw = _source_selection(params, worker,
        (previous_language, (directory / ("method." + extension + ".txt")).read_bytes()))
    statement = (_statement(params["statement"]) if params.get("statement") is not None
                 else method["statement"])
    if language == previous_language and _sha256(source_raw) == latest["source_sha256"] and CI.canonical_bytes(statement) == CI.canonical_bytes(method["statement"]):
        _refuse("invalid_request", "revision changes neither the source nor the statement")
    addresses = params.get("addresses", [])
    known = {e["reference"] for e in _state(worker)["experiments"] if e["name"] == method["name"] and e.get("reuse_of") is None}
    if type(addresses) is not list or any(type(a) is not str for a in addresses) or not set(addresses) <= known:
        _refuse("invalid_request", "addresses must list experiment references of this method, e.g. v0001/0001")
    record = _write_version(worker, method, method["latest_version"] + 1, statement, source_raw, rationale,
                            latest["version"], addresses, language)
    return {"authority": AUTHORITY, "name": method["name"], "version": record["version"],
            "version_id": record["version_id"], "source_sha256": record["source_sha256"],
            "program_sha256": record["program_sha256"],
            "predecessor": record["predecessor"], "addresses": addresses,
            "versions_remaining": _max_versions() - record["version"], "executed": False, "validated": False}


# ---- execution ------------------------------------------------------------

def _tail(raw):
    return _scrub(raw.decode("utf-8", "replace"))[-STDERR_TAIL:]


def _in_domain(statement, parameters_):
    try:
        jsonschema.Draft202012Validator(statement["input_domain"]["parameter_schema"]).validate(parameters_)
    except jsonschema.ValidationError as exc:
        return "input is outside the declared domain: " + exc.message[:300]
    return None


def _no_duplicate_keys(pairs):
    document = {}
    for key, value in pairs:
        if key in document:
            raise ValueError("duplicate object key %r" % key[:40])
        document[key] = value
    return document


def _decode_output(raw, output_bytes=MAX_SPEC_BYTES):
    """(spec, None) or (None, (class, reason)) for the bytes the method wrote."""
    if len(raw) > output_bytes:
        return None, ("unsupported_output", "the emitted presentation exceeds %d bytes" % output_bytes)
    try:
        spec = json.loads(raw.decode("utf-8"), object_pairs_hook=_no_duplicate_keys)
    except (UnicodeDecodeError, ValueError) as exc:
        return None, ("invalid_output", "spec.json is not JSON: " + str(exc)[:200])
    except RecursionError:
        return None, ("invalid_output", "spec.json is nested too deeply")
    if type(spec) is not dict:
        return None, ("invalid_output", "the method returned %s, not a spec@v3 object"
                      % ("null" if spec is None else type(spec).__name__))
    return spec, None


_HOME_PATHS = tuple(sorted({p for p in (os.path.expanduser("~"), os.path.realpath(os.path.expanduser("~"))) if p and p != "~"}))


def _mentions_home(value):
    """True when any string in a JSON value carries this machine's home directory."""
    if type(value) is str:
        return any(home in value for home in _HOME_PATHS)
    if type(value) is dict:
        return any(_mentions_home(k) or _mentions_home(v) for k, v in value.items())
    if type(value) is list:
        return any(_mentions_home(v) for v in value)
    return False


def _bounded_int(value):
    return type(value) is int and value.bit_length() <= MAX_LITERAL_BITS


def _literal_bounds(spec, splitting_basis=None):
    """The first exact literal, label or name outside the declared bounds, or None.

    A literal inside the bounds costs the verifier's exact-literal validation
    (including an irreducibility check) a bounded amount; nothing outside is
    admitted to that algebra.
    """
    for label in spec["labels"]:
        if len(label) > MAX_LABEL_CHARS:
            return "a label exceeds %d characters" % MAX_LABEL_CHARS
    for name in ("ring", "cat"):
        if type(spec.get(name)) is str and len(spec[name]) > MAX_NAME_CHARS:
            return "%s exceeds %d characters" % (name, MAX_NAME_CHARS)
    def literal_problem(literal, where):
        if type(literal) is not dict:
            return None
        if "rat" in literal:
            rat = literal["rat"]
            if not (type(rat) is list and len(rat) == 2 and all(_bounded_int(v) for v in rat)):
                return "%s: rational literal exceeds %d bits" % (where, MAX_LITERAL_BITS)
        if "coeffs" in literal:
            coeffs = literal["coeffs"]
            if not (type(coeffs) is list and len(coeffs) <= MAX_LITERAL_DEGREE + 1 and all(_bounded_int(v) for v in coeffs)):
                return "%s: polynomial literal exceeds degree %d or %d bits" % (where, MAX_LITERAL_DEGREE, MAX_LITERAL_BITS)
            if not _bounded_int(literal.get("root_index", 0)):
                return "%s: root index is not a bounded integer" % where
        return None
    for table in ("F", "R"):
        entries = spec.get(table)
        if not isinstance(entries, dict):
            continue
        for key, literal in entries.items():
            index_space = 4 * (MAX_LITERAL_BITS + 1) if spec.get("indexing") == "multiplicity@v2" else 0
            if len(key) > 6 * (MAX_LABEL_CHARS + 1) + index_space:
                return "an %s key exceeds the label bounds" % table
            problem = literal_problem(literal, "%s[%s]" % (table, key))
            if problem is not None:
                return problem
    pending = [splitting_basis]
    while pending:
        value = pending.pop()
        problem = literal_problem(value, "splitting_basis")
        if problem is not None:
            return problem
        if type(value) is dict:
            pending.extend(value.values())
        elif type(value) is list:
            pending.extend(value)
    return None


def _output_bounds(spec, statement, splitting_basis=None):
    """Cheap declared resource and privacy bounds before complete validation.

    Cheap bounds (rank, table sizes, literal sizes, no local paths) come first
    so that neither the coordinate enumeration nor the exact-literal algebra
    runs on an oversized output and no personal path reaches a candidate.
    """
    labels = spec.get("labels")
    if (type(labels) is not list or not labels or any(type(label) is not str for label in labels) or
            len(set(labels)) != len(labels)):
        return "invalid_output", "labels must be a non-empty list of distinct strings", None
    rank = len(labels)
    if rank > statement["max_rank"]:
        return "unsupported_output", "rank %d exceeds the method's declared max_rank %d" % (rank, statement["max_rank"]), None
    constructor = _PRESENTATIONS[statement["output_profile"]]
    if constructor.MAX_RANK is not None and rank > constructor.MAX_RANK:
        return "unsupported_output", "rank %d exceeds the family ceiling %d" % (rank, PRESENTED.MAX_RANK), None
    bounds = (("N", rank ** 3),)
    if spec.get("indexing") == "scalar@v1":
        bounds += (("F", rank ** 6), ("R", rank ** 3))
    for name, bound in bounds:
        table = spec.get(name)
        size = len(table) if isinstance(table, (list, dict)) else 0
        if size > bound:
            return "invalid_output", "%s has %d entries; a rank-%d presentation has at most %d" % (name, size, rank, bound), None
    exceeded = _literal_bounds(spec, splitting_basis)
    if exceeded is not None:
        return "invalid_output", "presentation exceeds the exact-literal bounds: " + exceeded, None
    if _mentions_home(spec):
        return "invalid_output", "presentation carries a local filesystem path; nothing personal enters a candidate", None
    return None, None, None


def _scalar_diagnostics(spec):
    """Missing/extra nonunit examples on a rejected bounded scalar output only."""
    try:
        universe = SPEC.coordinate_universe(spec)
    except SPEC.CompleteScalarSpecRejected:
        return None
    diagnostics = {}
    for name, arity in (("F", 3), ("R", 2)):
        given = {key for key in spec[name] if spec["unit"] not in key.split("|")[:arity]}
        missing = sorted(set(universe[name]) - given)
        extra = sorted(given - set(universe[name]))
        if missing or extra:
            diagnostics[name] = {"missing_count": len(missing), "missing_examples": missing[:8],
                                 "unexpected_count": len(extra), "unexpected_examples": extra[:8]}
    return diagnostics


def _seconds(params, worker):
    if set(params) - {"name", "version", "slots", "parameters", "seconds", "method_root"}:
        _refuse("invalid_request", "Execution takes declared inputs and seconds only; resource/backend grants are launch-owned.")
    maximum = _grant(worker)["seconds"]
    seconds = params.get("seconds", min(DEFAULT_SECONDS, maximum))
    if type(seconds) is not int or not 1 <= seconds <= maximum:
        _refuse("invalid_request", "seconds must be an integer from 1 to %d" % maximum)
    return seconds


def _inputs(params):
    slots = params.get("slots")
    if type(slots) is not int or not 1 <= slots <= MAX_SLOTS:
        _refuse("invalid_request", "slots must be an integer between 1 and %d" % MAX_SLOTS)
    inputs = params.get("parameters")
    if type(inputs) is not list or len(inputs) != slots or any(type(item) is not dict for item in inputs):
        _refuse("invalid_request", "parameters must list exactly one JSON object per slot")
    for item in inputs:
        try:
            raw = CI.canonical_bytes(item)
        except (TypeError, ValueError) as exc:
            _refuse("invalid_request", "each parameters object must be exact JSON (integers, strings, booleans, null, arrays, objects): " + str(exc)[:120])
        if len(raw) > MAX_INPUT_BYTES:
            _refuse("invalid_request", "each parameters object must be at most %d canonical bytes" % MAX_INPUT_BYTES)
    return slots, inputs


def _next_ordinal(experiments_dir):
    """Experiment identifiers come from the directory, never from the count of appended records."""
    highest = 0
    if experiments_dir.is_dir():
        for child in experiments_dir.iterdir():
            if re.fullmatch(r"[0-9]{4}", child.name):
                highest = max(highest, int(child.name))
    return highest + 1


def _method_provenance(name, version_id, source_sha256, statement_sha256, origin):
    return {"method_id": name, "version_id": version_id, "source_sha256": source_sha256,
            "statement_sha256": statement_sha256, "origin": origin}


def _ingest(worker, record, files, statement, provenance, ruleset, candidates_root, experiment_dir, written):
    """Turn the confined execution's output file into a candidate or a typed class."""
    state = _state(worker)
    spec, problem = _decode_output(files["output-spec.json"], _grant(worker)["output_bytes"])
    if problem is not None:
        record.update(classification=problem[0], reason=problem[1])
        return
    if _mentions_home(spec):  # nothing personal is retained, not even as a rejected output
        record.update(classification="invalid_output",
                      reason="presentation carries a local filesystem path; nothing personal enters a candidate or the run root")
        return
    if statement["output_profile"] == REPORT_PROFILE:
        try:
            json.dumps(spec, allow_nan=False)
        except ValueError:
            record.update(classification="invalid_output", reason="a research report must contain finite JSON numbers")
            return
        (experiment_dir / "report.json").write_bytes(files["output-spec.json"])
        record.update(classification="research_report", reason="Untrusted analysis, not a category proof or method qualification.",
                      report_bytes=len(files["output-spec.json"]))
        return
    splitting_basis = None
    if set(spec) == {"spec", "splitting_basis"}:
        spec, splitting_basis = spec["spec"], spec["splitting_basis"]
        if type(spec) is not dict or type(splitting_basis) is not dict:
            record.update(classification="invalid_output", reason="a matrix proposal needs spec and splitting_basis objects")
            return
        # The same bounded output contains both inputs. Preserve their exact
        # values in the existing spec/parameter records; no second collector.
        output_raw = CI.canonical_bytes(spec)
    else:
        output_raw = files["output-spec.json"]
    (experiment_dir / "spec.json").write_bytes(output_raw)
    cls, reason, diagnostics = _output_bounds(spec, statement, splitting_basis)
    if cls is not None:
        record.update(classification=cls, reason=reason)
        if diagnostics:
            record["coordinate_diagnostics"] = diagnostics
        return
    constructor = _PRESENTATIONS[statement["output_profile"]]
    try:
        parameter = constructor.build_parameter(provenance, record["input"], spec, splitting_basis=splitting_basis)
    except ValueError as exc:
        record.update(classification="invalid_output", reason=str(exc)[:500])
        diagnostics = _scalar_diagnostics(spec) if constructor is PRESENTED else None
        if diagnostics:
            record["coordinate_diagnostics"] = diagnostics
        return
    candidate_ordinal = len(worker.ledger["candidates"]) + 1
    stem = "%04d" % candidate_ordinal
    (candidates_root / (stem + "-parameter.json")).write_bytes(CI.canonical_bytes(parameter))
    envelope = CANDIDATE.build_parameter_candidate(
        os.fspath(candidates_root), stem + "-parameter.json", constructor.PARAMETER_SCHEMA,
        "symmetry_coordinate", "untrusted_worker", ruleset,
        presentation_profile=spec["indexing"],
        blocking_profile="braided_fusion_category" if constructor.braided else "fusion_category")
    (candidates_root / (stem + "-candidate.json")).write_bytes(CI.canonical_bytes(envelope))
    candidate = {"ordinal": candidate_ordinal, "program": PROGRAM_NAME,
                 "method": record["name"], "version": record["version"], "experiment": record["reference"],
                 "reuse_of": record["reuse_of"],
                 "candidate_record_id": envelope["candidate_record_id"],
                 "artifact": "candidates/" + stem + "-candidate.json",
                 "outcome": "proposed", "ruleset": ruleset, "producer_kind": "untrusted_worker"}
    worker.ledger["candidates"].append(dict(candidate))
    written.append(candidate)
    del state
    record.update(classification="candidate_written", reason=None,
                  candidate_record_id=envelope["candidate_record_id"], artifact=candidate["artifact"],
                  rank=len(spec["labels"]))


def _execute(worker, *, name, version, provenance, statement, program_raw, directory, inputs, seconds,
             ruleset, reuse_of, language):
    """Run one frozen version's exact program bytes on each input; retain every attempt with one class."""
    state = _state(worker)
    grant = _grant(worker)
    if language not in grant["backends"]:
        _refuse("invalid_request", "The launch grants no " + language + " method execution.")
    candidates_root = worker.run_root / "candidates"
    candidates_root.mkdir(parents=True, exist_ok=True)
    experiments, written = [], []
    for parameters_ in inputs:
        ordinal = _next_ordinal(directory / "experiments")
        experiment_dir = directory / "experiments" / ("%04d" % ordinal)
        experiment_dir.mkdir(parents=True)
        reference = "v%04d/%04d" % (version, ordinal)
        record = {"name": name, "version": version, "experiment": ordinal, "reference": reference,
                  "input": CI.loads_canonical_document(CI.canonical_bytes(parameters_)), "language": language,
                  "classification": None, "reason": None, "seconds": 0.0, "exit_code": None,
                  "peak_sampled_rss": None, "candidate_record_id": None, "artifact": None,
                  "path": os.fspath(experiment_dir.relative_to(worker.run_root)), "reuse_of": reuse_of}
        _write_json(experiment_dir / "input.json", record["input"])
        try:
            problem = _in_domain(statement, parameters_)
            if problem is not None:
                record.update(classification="unsupported_input", reason=problem)
            else:
                started = time.monotonic()
                # Progress is visible during the call; it neither updates a
                # mathematical verdict nor grants access to a parent's state.
                def observe(event):
                    print(json.dumps(_scrub({"method": name, "version": version,
                        "experiment": reference, **event})), file=sys.stderr, flush=True)
                options = dict(seconds=seconds, memory_bytes=grant["memory_bytes"],
                               output_bytes=grant["output_bytes"], observer=observe)
                executor = JULIA.isolated_julia if language == "julia" else CONFINED.isolated_python
                if language == "python":
                    options["max_seconds"] = grant["seconds"]
                result, files = executor(program_raw,
                    {"parameters.json": CI.canonical_bytes(record["input"])}, ["spec.json"], **options)
                record["seconds"] = round(time.monotonic() - started, 3)
                # One diagnostic boundary feeds persistence and every public
                # view. Keep the backend's original result and science bytes intact.
                result = _scrub(result)
                record["execution"] = result
                if language == "julia":
                    # Retain the actual selected dependency description, not a
                    # checkout, package cache or a current-source equality lock.
                    for filename in ("Project.toml", "Manifest.toml"):
                        if filename in files:
                            (experiment_dir / filename).write_bytes(files[filename])
                record["exit_code"] = result.get("exit_code")
                record["peak_sampled_rss"] = result.get("peak_sampled_rss")
                record["execution_status"] = result["status"]
                for stream in ("stdout", "stderr"):
                    if stream + ".txt" in files:
                        (experiment_dir / (stream + ".txt")).write_text(
                            _scrub(files[stream + ".txt"][-STREAM_TAIL:].decode("utf-8", "replace")), encoding="utf-8")
                status = result["status"]
                if status == "unavailable":
                    record.update(classification="execution_unavailable",
                                  reason=(result.get("reason") or "no confined execution backend")[:STDERR_TAIL])
                elif status == "resource_limit":
                    record.update(classification="resource_stop",
                                  reason="the execution exceeded its limits (%d s wall, sampled memory ceiling or output size)" % seconds)
                elif status != "completed" or "output-spec.json" not in files:
                    record.update(classification="implementation_failure",
                                  reason="execution %s (exit %s); backend: %s; stderr tail: %s" % (
                                      status, result.get("exit_code"),
                                      (result.get("reason") or "no diagnostic")[:STDERR_TAIL],
                                      _tail(files.get("stderr.txt", b""))))
                else:
                    _ingest(worker, record, files, statement, provenance, ruleset, candidates_root, experiment_dir, written)
        except Exception as exc:  # the worker's own failure to ingest an attempt is retained, never hidden
            record.update(classification="ingestion_failure",
                          reason="the worker could not ingest this attempt: %s: %s" % (type(exc).__name__, _scrub(str(exc))[:200]))
        if record["classification"] not in EXPERIMENT_CLASSES:
            record.update(classification="ingestion_failure", reason="the attempt ended without a typed class")
        _write_json(experiment_dir / "result.json", {"authority": AUTHORITY, **record})
        state["experiments"].append(record)
        experiments.append(record)
    worker.checkpoint()
    return experiments, written


def _public_experiment(record):
    keys = ("reference", "input", "classification", "reason", "seconds", "exit_code", "peak_sampled_rss",
            "execution_status", "execution", "language", "candidate_record_id", "artifact", "rank", "coordinate_diagnostics", "reuse_of", "path", "report_bytes")
    return {key: record[key] for key in keys if key in record}


@parameters({
    "type": "object",
    "properties": {
        "name": {"type": "string", "description": "A method of this run."},
        "version": {"type": "integer", "minimum": 1, "description": "Version to execute; default the latest."},
        "slots": {"type": "integer", "minimum": 1, "maximum": MAX_SLOTS, "description": "How many inputs to run; every admitted input is one proposal slot whatever its outcome."},
        "parameters": {"type": "array", "items": {"type": "object"}, "description": "One input object per slot, inside the method's declared input domain."},
        "seconds": {"type": "integer", "minimum": 1, "description": "Wall-clock limit per execution within describe.execution_grant (default min(30, grant))."},
    },
    "required": ["name", "slots", "parameters"],
})
def run_method(params, worker, program):
    """Execute one frozen method version inside the confined backend on declared inputs; each complete emitted presentation becomes an untrusted candidate."""
    del program
    method = _method(worker, params.get("name"))
    _concluded(method)
    version = _select_version(worker, method, params)
    slots, inputs = _inputs(params)
    seconds = _seconds(params, worker)
    if version["experiment_count"] + slots > MAX_EXPERIMENTS_PER_VERSION:
        _refuse("budget_exhausted", "version %d of %s has %d of its %d experiments; revise or conclude"
                % (version["version"], method["name"], version["experiment_count"], MAX_EXPERIMENTS_PER_VERSION))
    directory = _version_directory(worker, version)
    ruleset = "%s:%s@v%d" % (RULESET_GENERATED, method["name"], version["version"])
    language = version.get("language", "python")
    extension = "py" if language == "python" else "jl"
    experiments, written = _execute(
        worker, name=method["name"], version=version["version"],
        provenance=_method_provenance(method["name"], version["version_id"], version["source_sha256"],
                                      version["statement_sha256"], "generated-method"),
        statement=_read_json(directory / "STATEMENT.json"), program_raw=(directory / ("program." + extension + ".txt")).read_bytes(),
        directory=directory, inputs=inputs, seconds=seconds, ruleset=ruleset, reuse_of=None, language=language)
    version["experiment_count"] += len(experiments)
    revoked = _reconcile(worker)
    return {"authority": AUTHORITY, "name": method["name"], "version": version["version"],
            "ruleset": ruleset, "slots_charged": len(experiments),
            "experiments": [_public_experiment(e) for e in experiments], "candidates": written,
            "validated": False, "revoked_qualifications": revoked,
            "next": "read a research report with feedback.report_reference; validate each actual candidate_record_id before claiming complete validity, separately from identity and experimental method availability"}


# ---- outcome classes and the qualification rule ---------------------------

def _validations_by_candidate(validations):
    grouped = {}
    for row in validations:
        grouped.setdefault(row.get("candidate_record_id"), []).append(row)
    return grouped


def _reopen_bound(run_root, record, validation, expected_method, constructor):
    """Bind original complete evidence to this experiment, version and profile."""
    ordinal = validation.get("ordinal")
    if (type(ordinal) is not int or ordinal < 1 or
            validation.get("candidate_record_id") != record.get("candidate_record_id")):
        raise ValueError("validation does not bind this experiment's candidate and ordinal")
    relative = "validations/%04d" % ordinal
    if validation.get("retained_root") != relative:
        raise ValueError("retained root does not bind the validation ordinal")
    CANDIDATE.resolve_file(run_root, relative + "/RESULT.json")
    inspected = BRIDGE.inspect_retained_result(run_root / relative)
    result = inspected["result"]
    result_id, expected_id = result["result_id"], validation.get("retained_root_reference")
    candidate = CI.loads_canonical_document(inspected["source_candidate_raw"], "retained source candidate")
    parameter = CI.loads_canonical_document(inspected["source_parameter_raw"], "retained source parameter")
    identity = result["body"]["braided_category_identity"]
    if (result_id != expected_id or candidate["candidate_record_id"] != record["candidate_record_id"] or
            result["body"]["artifacts"]["verification_receipt"]["artifact_id"] != validation.get("verification_receipt_id") or
            bool(identity) != (validation["outcome"] == "verifier_positive_identity_terminal")):
        raise ValueError("retained evidence differs from the recorded candidate or receipt")
    body = parameter["body"]
    if (parameter.get("schema") != constructor.PARAMETER_SCHEMA or
            body.get("requested_output") != constructor.PRESENTATION_PROFILE or
            body.get("method") != expected_method or
            CI.canonical_bytes(body.get("input_parameters")) != CI.canonical_bytes(record["input"])):
        raise ValueError("retained evidence binds a different method version, input or output profile")
    return {"retained_root": relative, "result_id": result_id, "identity_id": identity["id"] if identity else None}


def _rule(experiments, validations_by_candidate, reopen):
    """The qualification rule over the experiments of one exact version (own experiments only).

    ``reopen(experiment, validation)`` returns the reopened summary or
    raises.  Returns (qualified inputs, limitations, blockers).
    """
    qualified_inputs, limitations, blockers = [], [], []
    for record in experiments:
        cls = record.get("classification")
        if cls in _LIMITING_EXPERIMENTS:
            limitations.append({"experiment": record["reference"], "class": cls, "reason": record.get("reason")})
        elif cls in _BLOCKING_EXPERIMENTS:
            blockers.append("%s ended as %s on an in-domain input" % (record["reference"], cls))
        elif cls == "candidate_written":
            outcome, validation = candidate_outcome(validations_by_candidate.get(record.get("candidate_record_id"), []))
            if outcome in {"terminal_complete_verified_identity", "complete_verified_identity_unresolved"}:
                try:
                    reopened = reopen(record, validation)
                except Exception as exc:  # unreadable evidence blocks; it is never a verdict
                    blockers.append("%s retained root could not be reopened as bound evidence (%s)"
                                    % (record["reference"], type(exc).__name__))
                    continue
                qualified_inputs.append({
                    "experiment": record["reference"], "input": record["input"],
                    "candidate_record_id": record["candidate_record_id"], "validation_ordinal": validation.get("ordinal"),
                    **reopened})
                if outcome == "complete_verified_identity_unresolved":
                    limitations.append({"experiment": record["reference"], "class": outcome,
                                        "reason": "Complete validity is proved; identity and distinctness remain unresolved."})
            elif outcome in _BLOCKING_OUTCOMES:
                blockers.append("%s is a %s on an in-domain input" % (record["reference"], outcome.replace("_", " ")))
            else:
                limitations.append({"experiment": record["reference"], "class": outcome,
                                    "reason": validation.get("reason") if validation else "candidate was not validated"})
        else:
            blockers.append("%s has no typed class" % record.get("reference"))
    if not qualified_inputs:
        blockers.append("no candidate of this version has a bound complete positive proof in this run")
    return qualified_inputs, limitations, blockers


def _own_experiments(state, name, version):
    return [e for e in state["experiments"] if e["name"] == name and e["version"] == version and e.get("reuse_of") is None]


def _qualification_rule(worker, method, version):
    expected_method = _method_provenance(method["name"], version["version_id"], version["source_sha256"],
                                         version["statement_sha256"], "generated-method")

    statement = _read_json(_version_directory(worker, version) / "STATEMENT.json")

    def reopen(record, validation):
        return _reopen_bound(worker.run_root, record, validation, expected_method,
                             _PRESENTATIONS[statement["output_profile"]])

    return _rule(_own_experiments(_state(worker), method["name"], version["version"]),
                 _validations_by_candidate(worker.ledger["validations"]), reopen)


def _reconcile(worker):
    """Withdraw every qualification whose version now has a blocking in-run experiment or validation."""
    state = _state(worker)
    revoked = []
    for version in state["versions"]:
        if not version["qualified"]:
            continue
        method = _method(worker, version["name"])
        _qualified, _limitations, blockers = _qualification_rule(worker, method, version)
        if not blockers:
            continue
        directory = _version_directory(worker, version)
        record = _read_json(directory / "QUALIFICATION.json")
        revocation = {"name": version["name"], "version": version["version"], "version_id": version["version_id"],
                      "blockers": blockers, "revocation_ordinal": len(state["revocations"]) + 1}
        record["revoked"] = {"blockers": blockers, "revocation_ordinal": revocation["revocation_ordinal"],
                             "note": "a later in-domain experiment or validation of this exact version blocked the rule; the qualification record is history"}
        _write_json(directory / "QUALIFICATION.json", record)
        version["qualified"] = False
        version["revoked"] = True
        if version["version"] in method["qualified_versions"]:
            method["qualified_versions"].remove(version["version"])
        method["revoked_versions"].append(version["version"])
        state["revocations"].append(revocation)
        revoked.append(revocation)
    if revoked:
        worker.checkpoint()
    return revoked


# ---- validation (the shared verb, then reconciliation) --------------------

@parameters(VALIDATE.validate_candidate.parameters)
def validate(params, worker, program):
    """Run completion, qualified exact verification, identity and retention for one candidate (the shared verb) and report only the typed outcome; a blocking outcome revokes an affected qualification at once."""
    result = VALIDATE.validate_candidate(params, worker, program)
    revoked = _reconcile(worker)
    return {**result, "revoked_qualifications": revoked} if revoked else result


# ---- feedback -------------------------------------------------------------

def _diagnose(worker, record, validation):
    """Read this attempt's original exact failure; the summary is not a new proof."""
    state = _state(worker)
    for row in state["diagnoses"]:
        if (row["reference"] == record["reference"] and row["name"] == record["name"] and
                row.get("reuse_of") == record.get("reuse_of") and
                row.get("validation_ordinal") == validation["ordinal"] and
                row.get("verification_receipt_id") == validation["verification_receipt_id"]):
            return row
    spec_path = worker.run_root / record["path"] / "spec.json"
    row = {"name": record["name"], "reference": record["reference"], "reuse_of": record.get("reuse_of"),
           "verification_receipt_id": validation["verification_receipt_id"],
           "validation_ordinal": validation["ordinal"],
           "complete_verification_root": validation["complete_verification_root"],
           "diagnostic_only": True, "evidence": False, "cpu_seconds": 0.0}
    cpu0 = time.process_time()
    try:
        raw = CI.canonical_bytes(json.loads(spec_path.read_text(encoding="utf-8")))
        if row["complete_verification_root"] != "verification/%04d" % validation["ordinal"]:
            raise ValueError("verification root differs from the selected attempt")
        execution = CLOSED.reopen_closed_execution(worker.run_root / row["complete_verification_root"])
        receipt = execution.receipt
        body = receipt["body"]
        profile = {CLOSED.PROPOSITION_PROFILES["fusion_category"]: FUSION.PRESENTATION_PROFILE,
                   CLOSED.PROPOSITION_PROFILES["braided_fusion_category"]: BRAIDED.PRESENTATION_PROFILE}.get(body["proposition_profile"])
        reference = COMPLETION.presentation_reference(raw, profile)
        if (receipt["receipt_id"] != row["verification_receipt_id"] or body["subject"] != reference or
                profile not in (FUSION.PRESENTATION_PROFILE, BRAIDED.PRESENTATION_PROFILE) or
                body["outcome"] != "DISPROVED"):
            raise ValueError("original negative evidence differs from this candidate")
        kernel_ids = {item["artifact_id"] for trace in body["execution_trace"]
                      for item in trace["evidence_artifacts"] if item["artifact_schema"] == CLOSED.KERNEL_SCHEMA}
        if len(kernel_ids) != 1:
            raise ValueError("original verification does not contain one exact kernel")
        kernel = json.loads(execution.artifact_bytes(next(iter(kernel_ids))))
        row.update(status="diagnosed", outcome=kernel.get("outcome"),
                   contract=kernel.get("contract"), fusion=kernel.get("fusion"), braided=kernel.get("braided"),
                   first_failure=kernel.get("detail"))
    except Exception as exc:  # diagnostic unavailability is never a verdict
        row.update(status="unavailable", reason=type(exc).__name__)
    row["cpu_seconds"] = round(time.process_time() - cpu0, 3)
    state["diagnoses"].append(row)
    _write_json(worker.run_root / record["path"] / "diagnosis.json", {"authority": AUTHORITY, **row})
    return row


def _reuse_row(worker, root_name, name, version):
    reuse_of = "%s:%s@v%d" % (root_name, name, version)
    for row in _state(worker)["reuses"]:
        if row["reuse_of"] == reuse_of:
            return row
    _refuse("invalid_request", "no reuse of %s in this session; omit method_root for a method of this run" % reuse_of)


@parameters({
    "type": "object",
    "properties": {
        "name": {"type": "string", "description": "A method of this run, or a reused method when method_root is given."},
        "version": {"type": "integer", "minimum": 1, "description": "Version to report; default the latest (required with method_root)."},
        "method_root": {"type": "string", "description": "Only for a reused method: the authorized method root it was applied from (with its version). Omit for a method of this run."},
        "diagnose": {"type": "boolean", "description": "Read the original exact rejection to report the first failing equation (default true; diagnostic summary, not a new proof)."},
        "report_reference": {"type": "string", "description": "Read this one research-report experiment of the selected version; its data are untrusted and never a category proof."},
        "selected_partition": {"type": "object", "additionalProperties": False,
            "properties": {
                "candidate_record_ids": {"type": "array", "minItems": 1, "uniqueItems": True, "items": {"type": "string"}},
                "categorical_profile": {"type": "string", "enum": ["fusion_category", "braided_fusion_category"]}},
            "required": ["candidate_record_ids", "categorical_profile"],
            "description": "Optional finite selection from this method/version: complete matrix proofs and all terminal scoped comparisons are checked before reporting classes or the next missing pair. No algebra, global identity or coverage claim."},
    },
    "required": ["name"],
})
def feedback(params, worker, program):
    """Return the typed diagnostics of one version: each experiment's class and reason, each candidate's validation outcome, first failing equation, identity and duplicates."""
    del program
    diagnose = params.get("diagnose", True)
    if type(diagnose) is not bool:
        _refuse("invalid_request", "diagnose must be boolean")
    report_reference = params.get("report_reference")
    if report_reference is not None and (type(report_reference) is not str or not report_reference):
        _refuse("invalid_request", "report_reference must select one research-report experiment")
    name = params.get("name")
    if type(name) is not str or not _NAME.match(name):
        _refuse("invalid_request", "name must match ^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
    root_name = params.get("method_root") or None  # an empty string means a method of this run
    if root_name is not None:
        if type(root_name) is not str or type(params.get("version")) is not int:
            _refuse("invalid_request", "method_root names an authorized method root of a reused method and needs its integer version; omit it for a method of this run")
        reuse = _reuse_row(worker, root_name, name, params["version"])
        reuse_of, version_number, version_id = reuse["reuse_of"], reuse["version"], reuse["version_id"]
        qualified, concluded, remaining = None, None, None
    else:
        method = _method(worker, name)
        version = _select_version(worker, method, params)
        _reconcile(worker)
        reuse_of, version_number, version_id = None, version["version"], version["version_id"]
        qualified = version["qualified"]
        concluded, remaining = method["concluded"], _max_versions() - method["latest_version"]
    grouped = _validations_by_candidate(worker.ledger["validations"])
    rows, counts = [], {}
    for record in _state(worker)["experiments"]:
        if record["name"] != name or record["version"] != version_number or record.get("reuse_of") != reuse_of:
            continue
        row = _public_experiment(record)
        if record["classification"] == "research_report" and record["reference"] == report_reference:
            try:
                path = worker.run_root / record["path"] / "report.json"
                if not path.resolve().is_relative_to(worker.run_root.resolve()) or path.stat().st_size > record["report_bytes"]:
                    raise ValueError("report exceeds its recorded size or is not a regular retained file")
                payload, problem = _decode_output(EVIDENCE_FILES.read_regular(path), record["report_bytes"])
                if problem is not None or _mentions_home(payload):
                    raise ValueError("report is unreadable or carries private data")
                json.dumps(payload, allow_nan=False)
                row["report"] = {"status": "available", "untrusted": True, "data": payload}
            except (OSError, TypeError, ValueError, RecursionError) as exc:
                row["report"] = {"status": "unavailable", "untrusted": True, "reason": type(exc).__name__}
        if record["classification"] == "candidate_written":
            outcome, validation = candidate_outcome(grouped.get(record["candidate_record_id"], []))
            row["outcome_class"] = outcome
            if validation is not None:
                row["validation"] = {key: validation.get(key) for key in (
                    "ordinal", "outcome", "stage", "reason", "verification_proved", "verification_outcome",
                    "verification_receipt_id", "complete_verification_root", "identity",
                    "identity_comparison", "retained_root", "seconds", "verifier_cpu_seconds")}
                if outcome == "mathematical_counterexample" and diagnose:
                    row["diagnosis"] = _diagnose(worker, record, validation)
        else:
            row["outcome_class"] = record["classification"]
        counts[row["outcome_class"]] = counts.get(row["outcome_class"], 0) + 1
        rows.append(row)
    if report_reference is not None and not any("report" in row for row in rows):
        _refuse("invalid_request", "report_reference does not select a research report of this method/version")
    selected_ids = {row.get("candidate_record_id") for row in rows} - {None}
    selection = params.get("selected_partition")
    if selection is not None:
        if (type(selection) is not dict or set(selection) != {"candidate_record_ids", "categorical_profile"} or
                type(selection["candidate_record_ids"]) is not list or
                any(type(key) is not str or key not in selected_ids for key in selection["candidate_record_ids"])):
            _refuse("invalid_request", "selected_partition must explicitly select candidate ids of this method/version and an NF/NFR profile")
    worker.checkpoint()
    partition = None
    if selection is not None:
        try:
            partition = VALIDATE.read_matrix_partition(worker.run_root, **selection)
        except (ValueError, KeyError, TypeError, OSError) as exc:
            _refuse("invalid_request", "selected partition lacks matching complete evidence: " + type(exc).__name__)
    return {"authority": AUTHORITY, "name": name, "version": version_number, "version_id": version_id,
            "reuse_of": reuse_of, "qualified": qualified,
            "revoked": (None if reuse_of else version["revoked"]),
            "concluded": concluded, "versions_remaining": remaining,
            "counts": counts, "experiments": rows,
            "selected_partition": partition,
            "matrix_comparisons": [pair for pair in worker.ledger.get("matrix_comparisons", [])
                if any(endpoint["candidate_record_id"] in selected_ids
                       for endpoint in pair["endpoints"])],
            "classes": {"experiment": EXPERIMENT_CLASSES, "outcome": OUTCOME_CLASSES},
            "note": "mathematical_counterexample means the qualified exact verifier's receipt says DISPROVED for the emitted presentation on that input; contract_rejection, unsupported, unresolved, resource_stop, implementation_failure, invalid_output and ingestion_failure are typed nonresults, not statements about any category"}


# ---- qualification and conclusion ----------------------------------------

@parameters({
    "type": "object",
    "properties": {
        "name": {"type": "string", "description": "A method of this run."},
        "version": {"type": "integer", "minimum": 1, "description": "Version to qualify; default the latest."},
    },
    "required": ["name"],
})
def qualify_method(params, worker, program):
    """Ask the worker to evaluate the qualification rule for one exact version and, if it holds, record experimental availability for the declared domain."""
    del program
    method = _method(worker, params.get("name"))
    _concluded(method)
    version = _select_version(worker, method, params)
    _reconcile(worker)
    if version["qualified"]:
        _refuse("invalid_request", "version %d of %s is already qualified" % (version["version"], method["name"]))
    if version["revoked"]:
        _refuse("invalid_request", "version %d of %s was qualified and then revoked by a later blocking experiment; revise to a new version"
                % (version["version"], method["name"]))
    qualified_inputs, limitations, blockers = _qualification_rule(worker, method, version)
    if blockers:
        _refuse("invalid_request", "qualification rule not met: " + "; ".join(blockers)[:600])
    directory = _version_directory(worker, version)
    statement = _read_json(directory / "STATEMENT.json")
    record = {
        "schema": QUALIFICATION_SCHEMA, "scope": "experimental",
        "name": method["name"], "version": version["version"], "version_id": version["version_id"],
        "language": version.get("language", "python"),
        "source_sha256": version["source_sha256"], "statement_sha256": version["statement_sha256"],
        "kit_sha256": version["kit_sha256"], "program_sha256": version["program_sha256"],
        "domain": {"description": statement["input_domain"]["description"],
                   "parameter_schema": statement["input_domain"]["parameter_schema"],
                   "max_rank": statement["max_rank"], "output_profile": statement["output_profile"]},
        "qualified_inputs": qualified_inputs, "limitations": limitations,
        "experiments_at_qualification": version["experiment_count"],
        "rule": QUALIFICATION_RULE,
        "availability": "automatic only in a later session launched with this run root named in AUTOTQFT_METHOD_ROOTS (--method-roots); the reader recomputes the rule from this root's worker ledger and reopens the bound evidence; every output of a reused method is validated again",
        "not_claimed": ["method correctness beyond the qualified inputs", "family coverage", "novelty",
                        "trusted repository installation", "publication, database release or writer activation"],
        "origin": method["origin"], "qualified_ordinal": len(_state(worker)["qualifications"]) + 1,
    }
    _write_json(directory / "QUALIFICATION.json", {"authority": AUTHORITY, **record})
    version["qualified"] = True
    method["qualified_versions"].append(version["version"])
    _state(worker)["qualifications"].append(record)
    worker.checkpoint()
    return {"authority": AUTHORITY, **record}


@parameters({
    "type": "object",
    "properties": {
        "name": {"type": "string", "description": "A method of this run."},
        "outcome": {"type": "string", "enum": ["withdrawn", "unresolved"], "description": "withdrawn: the approach is abandoned; unresolved: the question stays open within this run's budget."},
        "rationale": {"type": "string", "description": "The reasoned stop: what was observed and why no further revision is attempted here."},
    },
    "required": ["name", "outcome", "rationale"],
})
def conclude_method(params, worker, program):
    """Record an explicit reasoned stop (withdrawn or unresolved) for a method; no further versions or executions in this run."""
    del program
    method = _method(worker, params.get("name"))
    _concluded(method)
    outcome = params.get("outcome")
    if outcome not in ("withdrawn", "unresolved"):
        _refuse("invalid_request", "outcome must be withdrawn or unresolved")
    rationale = _text(params, "rationale", required=True)
    _reconcile(worker)
    record = {"name": method["name"], "outcome": outcome, "at_version": method["latest_version"],
              "qualified_versions": list(method["qualified_versions"]),
              "revoked_versions": list(method["revoked_versions"])}
    method["concluded"] = record
    (_root(worker) / method["name"] / "CONCLUSION.md").write_text(rationale, encoding="utf-8")
    _state(worker)["conclusions"].append(record)
    worker.checkpoint()
    return {"authority": AUTHORITY, **record, "note": "a conclusion is an operational stop, not a mathematical statement"}


# ---- scoped reuse ---------------------------------------------------------

def _method_roots(worker):
    """Authorized method roots other than this run's own root (a run never reuses itself)."""
    roots = []
    own = worker.run_root.resolve() if worker.run_root is not None else None
    for entry in os.environ.get("AUTOTQFT_METHOD_ROOTS", "").split(":"):
        if not entry:
            continue
        root = Path(entry)
        if own is not None and root.resolve() == own:
            continue
        roots.append(root)
    return roots


def _excluded_roots(worker):
    own = worker.run_root.resolve() if worker.run_root is not None else None
    return [Path(e).name for e in os.environ.get("AUTOTQFT_METHOD_ROOTS", "").split(":")
            if e and own is not None and Path(e).resolve() == own]


def _check_root_version(root, method_dir, version_dir):
    """Every check one qualified version must pass before it is listed as available; raises ValueError."""
    qualification_raw = (version_dir / "QUALIFICATION.json").read_bytes()
    record = json.loads(qualification_raw.decode("utf-8"))
    version = _read_json(version_dir / "VERSION.json")
    language = version.get("language", "python")
    if language not in ("python", "julia") or record.get("language", "python") != language:
        raise ValueError("qualified language differs from the frozen version")
    extension = "py" if language == "python" else "jl"
    source_raw = (version_dir / ("method." + extension + ".txt")).read_bytes()
    kit_raw = (version_dir / "kit.py.txt").read_bytes() if language == "python" else b""
    program_raw = (version_dir / ("program." + extension + ".txt")).read_bytes()
    statement = _read_json(version_dir / "STATEMENT.json")
    if record.get("schema") != QUALIFICATION_SCHEMA or record.get("scope") != "experimental":
        raise ValueError("not an experimental qualification record")
    # Source, kit and actual program bytes are all bound by the version in the
    # retained candidate evidence; never reconstruct with today's driver.
    if _sha256(kit_raw) != record.get("kit_sha256"):
        raise ValueError("the frozen kit bytes disagree with the qualified kit digest")
    if "revoked" in record:
        raise ValueError("the qualification was revoked: " + "; ".join(record["revoked"].get("blockers", []))[:300])
    number = record.get("version")
    if (record.get("name") != method_dir.name or type(number) is not int or version_dir.name != "v%04d" % number or
            version.get("version_id") != record.get("version_id") or version.get("kit_sha256") != record.get("kit_sha256") or
            _sha256(source_raw) != record.get("source_sha256") or _sha256(program_raw) != record.get("program_sha256") or
            version.get("program_sha256") != record.get("program_sha256") or
            _sha256(CI.canonical_bytes(statement)) != record.get("statement_sha256")):
        raise ValueError("qualification record, version record, source, program or statement bytes disagree")
    if _version_id(record["name"], number, statement, source_raw, record["kit_sha256"],
                   record["program_sha256"], language) != record["version_id"]:
        raise ValueError("the frozen program is not bound by the qualified version; obsolete experimental availability needs current qualification, not an in-place upgrade")
    expected_domain = {"description": statement["input_domain"]["description"],
                       "parameter_schema": statement["input_domain"]["parameter_schema"],
                       "max_rank": statement["max_rank"], "output_profile": statement["output_profile"]}
    if CI.canonical_bytes(record.get("domain")) != CI.canonical_bytes(expected_domain):
        raise ValueError("the qualified domain differs from the frozen statement")
    if not record.get("qualified_inputs"):
        raise ValueError("qualification lists no qualified input")
    # The rule is recomputed from the root's worker ledger, so an experiment or
    # validation recorded after the qualification counts too.
    ledger = _read_json(root / "worker" / "ledger.json")
    state = ledger.get("method_development") or {}
    if not any(q.get("version_id") == record["version_id"] and "revoked" not in q for q in state.get("qualifications", [])):
        raise ValueError("the worker ledger records no qualification of this version")
    if any(r.get("version_id") == record["version_id"] for r in state.get("revocations", [])):
        raise ValueError("the worker ledger records a revocation of this version")
    expected_method = _method_provenance(record["name"], record["version_id"], record["source_sha256"],
                                         record["statement_sha256"], "generated-method")

    def reopen(experiment, validation):
        return _reopen_bound(root, experiment, validation, expected_method,
                             _PRESENTATIONS[statement["output_profile"]])

    experiments = [e for e in state.get("experiments", [])
                   if e.get("name") == record["name"] and e.get("version") == number and e.get("reuse_of") is None]
    qualified_inputs, limitations, blockers = _rule(
        experiments, _validations_by_candidate(ledger.get("validations", [])), reopen)
    if blockers:
        raise ValueError("the recorded experiments no longer satisfy the rule: " + "; ".join(blockers)[:400])
    recomputed = {(q["experiment"], q["result_id"], q["identity_id"], q["retained_root"]) for q in qualified_inputs}
    for qualified in record["qualified_inputs"]:
        key = (qualified.get("experiment"), qualified.get("result_id"), qualified.get("identity_id"), qualified.get("retained_root"))
        if key not in recomputed:
            raise ValueError("a recorded qualified input is not among the bound complete proofs")
    return {"record": record, "statement": statement, "source_raw": source_raw, "program_raw": program_raw,
            "language": language,
            "qualified_inputs": qualified_inputs, "limitations": limitations,
            "qualification_sha256": _sha256(qualification_raw)}


def _qualified_in_root(root, *, name=None, version=None):
    """Read selected versions completely; listing selects all, applying selects one."""
    rows = []
    base = root / ROOT_DIRECTORY
    if not base.is_dir():
        return rows
    for method_dir in sorted(base.iterdir()):
        if not method_dir.is_dir() or not _NAME.match(method_dir.name):
            continue
        if name is not None and method_dir.name != name:
            continue
        for version_dir in sorted(method_dir.glob("v[0-9][0-9][0-9][0-9]")):
            if version is not None and int(version_dir.name[1:]) != version:
                continue
            if not (version_dir / "QUALIFICATION.json").is_file():
                continue
            row = {"method_root": root.name, "name": method_dir.name, "version": int(version_dir.name[1:]), "available": False}
            try:
                checked = _check_root_version(root, method_dir, version_dir)
            except Exception as exc:  # a failed read makes the version unavailable, never a verdict
                row["reason"] = "evidence or record check failed: %s: %s" % (type(exc).__name__, _scrub(str(exc))[:500])
                rows.append(row)
                continue
            record = checked["record"]
            row.update(available=True, version_id=record["version_id"], source_sha256=record["source_sha256"],
                       program_sha256=record["program_sha256"], domain=record["domain"], statement=checked["statement"],
                       qualified_inputs=[q["input"] for q in checked["qualified_inputs"]],
                       limitations=checked["limitations"], origin=record.get("origin"),
                       evidence_reopened_by_evidence_owner=True, _checked=checked)
            rows.append(row)
    return rows


def _public_rows(rows):
    return [{key: value for key, value in row.items() if not key.startswith("_")} for row in rows]


@parameters({"type": "object", "properties": {}})
def list_methods(params, worker, program):
    """List this run's methods and every qualified method version available from the authorized method roots, each re-checked against its retained evidence."""
    del params, program
    _reconcile(worker)
    state = _state(worker)
    own = [{"name": m["name"], "latest_version": m["latest_version"], "qualified_versions": m["qualified_versions"],
            "revoked_versions": m["revoked_versions"], "concluded": m["concluded"], "subject": m["statement"]["subject"]}
           for m in state["methods"]]
    available = []
    for root in _method_roots(worker):
        available.extend(_qualified_in_root(root))
    return {"authority": AUTHORITY, "this_run": own, "authorized_method_roots": [r.name for r in _method_roots(worker)],
            "excluded_method_roots": [{"method_root": name, "reason": "a run never reuses its own root"} for name in _excluded_roots(worker)],
            "qualified_methods": _public_rows(available),
            "note": "availability is an operational record for the declared experimental domain; every output of a reused method is validated again and nothing here is a validity, novelty or release claim"}


def _reuse_blocked(worker, reuse_of):
    """A reused version that produced a blocking outcome in this session is not applied again here."""
    grouped = _validations_by_candidate(worker.ledger["validations"])
    for record in _state(worker)["experiments"]:
        if record.get("reuse_of") != reuse_of:
            continue
        if record["classification"] in _BLOCKING_EXPERIMENTS:
            return "%s ended as %s in this session" % (record["reference"], record["classification"])
        if record["classification"] == "candidate_written":
            outcome, _validation = candidate_outcome(grouped.get(record["candidate_record_id"], []))
            if outcome in _BLOCKING_OUTCOMES:
                return "%s is a %s in this session" % (record["reference"], outcome.replace("_", " "))
    return None


@parameters({
    "type": "object",
    "properties": {
        "method_root": {"type": "string", "description": "The authorized method root name from list_methods."},
        "name": {"type": "string", "description": "The qualified method name."},
        "version": {"type": "integer", "minimum": 1, "description": "The qualified version."},
        "slots": {"type": "integer", "minimum": 1, "maximum": MAX_SLOTS, "description": "How many fresh inputs to run; every admitted input is one proposal slot whatever its outcome."},
        "parameters": {"type": "array", "items": {"type": "object"}, "description": "One fresh input object per slot, inside the qualified domain and different from every qualified input."},
        "seconds": {"type": "integer", "minimum": 1, "description": "Wall-clock limit per execution within this launch's grant, not inherited from the earlier method root."},
    },
    "required": ["method_root", "name", "version", "slots", "parameters"],
})
def apply_method(params, worker, program):
    """Execute a qualified method version from an authorized method root on fresh inputs, unchanged bytes only; each emitted presentation becomes an untrusted candidate to validate."""
    del program
    root_name, name, version = params.get("method_root"), params.get("name"), params.get("version")
    if type(root_name) is not str or type(name) is not str or not _NAME.match(name or "") or type(version) is not int:
        _refuse("invalid_request", "method_root, name and integer version are required")
    if root_name in _excluded_roots(worker):
        _refuse("invalid_request", "a run never reuses its own root; qualified methods are available only to a later session")
    roots = [r for r in _method_roots(worker) if r.name == root_name]
    if len(roots) != 1:
        _refuse("invalid_request", "method_root must name exactly one authorized method root")
    rows = _qualified_in_root(roots[0], name=name, version=version)
    if not rows:
        _refuse("invalid_request", "no qualification record for %s v%d in %s" % (name, version, root_name))
    row = rows[0]
    if not row["available"]:
        _refuse("invalid_request", "%s v%d is not available: %s" % (name, version, row.get("reason")))
    slots, inputs = _inputs(params)
    seconds = _seconds(params, worker)
    reuse_of = "%s:%s@v%d" % (root_name, name, version)
    blocked = _reuse_blocked(worker, reuse_of)
    if blocked is not None:
        _refuse("invalid_request", "%s is not applied again in this session: %s" % (reuse_of, blocked))
    state = _state(worker)
    prior = [e for e in state["experiments"] if e.get("reuse_of") == reuse_of]
    if len(prior) + slots > MAX_EXPERIMENTS_PER_VERSION:
        _refuse("budget_exhausted", "%s has %d of its %d experiments in this session" % (reuse_of, len(prior), MAX_EXPERIMENTS_PER_VERSION))
    seen = {CI.canonical_bytes(q) for q in row["qualified_inputs"]} | {CI.canonical_bytes(e["input"]) for e in prior}
    for index, item in enumerate(inputs, 1):
        raw = CI.canonical_bytes(item)
        if raw in seen:
            _refuse("invalid_request", "input %d is not fresh: it equals a qualified input of %s or an input already applied in this session" % (index, reuse_of))
        seen.add(raw)
    checked = row["_checked"]
    language = checked["language"]
    if language not in _grant(worker)["backends"]:
        _refuse("invalid_request", "The launch grants no " + language + " method execution.")
    extension = "py" if language == "python" else "jl"
    directory = _root(worker) / "reused" / root_name / name / ("v%04d" % version)
    directory.mkdir(parents=True, exist_ok=True)
    if not (directory / "REUSE.json").is_file():
        _write_json(directory / "REUSE.json", {
            "authority": AUTHORITY, "method_root": root_name, "qualification_sha256": checked["qualification_sha256"],
            "name": name, "version": version, "version_id": row["version_id"], "source_sha256": row["source_sha256"],
            "program_sha256": row["program_sha256"], "qualified_inputs": row["qualified_inputs"], "domain": row["domain"]})
        (directory / ("method." + extension + ".txt")).write_bytes(checked["source_raw"])
        (directory / ("program." + extension + ".txt")).write_bytes(checked["program_raw"])
        _write_json(directory / "STATEMENT.json", checked["statement"])
    reuse = next((r for r in state["reuses"] if r["reuse_of"] == reuse_of), None)
    if reuse is None:
        reuse = {"reuse_of": reuse_of, "method_root": root_name, "qualification_sha256": checked["qualification_sha256"],
                 "name": name, "version": version, "version_id": row["version_id"],
                 "source_sha256": row["source_sha256"], "inputs": 0}
        state["reuses"].append(reuse)
    ruleset = "%s:%s@v%d" % (RULESET_REUSED, name, version)
    experiments, written = _execute(
        worker, name=name, version=version,
        provenance=_method_provenance(name, row["version_id"], row["source_sha256"],
                                      checked["record"]["statement_sha256"], "reused-generated-method"),
        statement=checked["statement"], program_raw=checked["program_raw"], directory=directory, inputs=inputs,
        seconds=seconds, ruleset=ruleset, reuse_of=reuse_of, language=language)
    reuse["inputs"] += len(experiments)
    worker.checkpoint()
    return {"authority": AUTHORITY, **{k: v for k, v in reuse.items() if k != "reuse_of"}, "reuse_of": reuse_of,
            "ruleset": ruleset, "slots_charged": len(experiments),
            "experiments": [_public_experiment(e) for e in experiments], "candidates": written,
            "fresh_inputs": len(experiments), "validated": False,
            "next": "validate each candidate_record_id, then feedback with method_root; reuse grants no validity, the exact owners decide every output again"}
