"""Untrusted method research: source -> confined experiment -> exact validation.

Versions retain source, helper inputs, assumptions and experiment history.
An authorized later run can copy a method and experiment again; no method
qualification or source fingerprint substitutes for verifying each category.
"""

from __future__ import annotations

import ast
from contextlib import contextmanager
from importlib.resources import files as resource_files
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time
from urllib.parse import quote

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import category_contract as CONTRACT
from autotqft.evidence import files as EVIDENCE_FILES
from autotqft.backends import confined as CONFINED
from autotqft.backends import julia_process as JULIA
from autotqft.search import candidate as CANDIDATE
from autotqft.search.presented import FUSION, BRAIDED
from autotqft.search.programs import AUTHORITY, parameters
from autotqft.search.programs.retained import retained_roots
from autotqft.search.programs import validate as VALIDATE
from autotqft.search.programs.method_development import candidate_outcome, PRIOR_REPORT_SELECTION
from autotqft.verification import closed_object as CLOSED
from autotqft.verification import receipt as RECEIPT

PROGRAM_NAME = "method-development"
ROOT_DIRECTORY = "method-experiments"
RULESET_GENERATED = "dsh-generated-method@v1"
RULESET_REUSED = "dsh-reused-generated-method@v1"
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
# Freeze the shared pure mathematics in the existing helper, without granting
# the confined process access to a checkout or today's implementation on reuse.
_KIT_SOURCE = (
    "_EXACT_ALGEBRAIC_SOURCE = %r\n\n" % resource_files("autotqft.backends").joinpath("exact_algebraic.py").read_text(encoding="utf-8")
    + "_TENSOR_BASIS_SOURCE = %r\n\n" % resource_files("autotqft.completion").joinpath("tensor_basis.py").read_text(encoding="utf-8")
    + Path(__file__).with_name("kit.py").read_text(encoding="utf-8"))
_JULIA_HELPERS = ("SpecIO.jl", "Exact.jl", "CoefficientFields.jl",
                  "CyclicNearGroupCuntzCategory.jl", "SparsePoly.jl",
                  "CyclicNearGroupInvariantTarget.jl", "CyclicNearGroupInvariantArtifact.jl")
_JULIA_SOURCE = Path(__file__).resolve().parents[4] / "jl" / "src"
_PRESENTATIONS = {FUSION.PRESENTATION_PROFILE: FUSION,
                  BRAIDED.PRESENTATION_PROFILE: BRAIDED}
REPORT_PROFILE = "untrusted-research-report"
_INPUT_FILES_SCHEMA = {
    "type": "object", "additionalProperties": {"oneOf": [
        {"type": "string", "minLength": 1}, PRIOR_REPORT_SELECTION,
        {"type": "object", "additionalProperties": False, "required": ["result_id", "component"],
         "properties": {"result_id": {"type": "string", "minLength": 1},
                        "component": {"const": "representation_data"}}}]},
    "description": "Optional flat JSON filename -> retained result/receipt ID, this run's research-report experiment path, or {method_root, report_path} for an authorized prior report. A retained input is {spec, optional splitting_basis/coefficient_coordinates/near_group_source}; a report keeps its original JSON shape and bytes. To read recorded group/module/fusion-basis data separately, use {result_id: ID, component: 'representation_data'}. Missing data are not reconstructed. Auxiliary and construction inputs are untrusted, not inherited proof. Files are copied read-only into confinement, shared by this call's slots; no arbitrary host path is accepted.",
}

# Experiment classifications written by run_method / apply_method. Only
# `candidate_written` produces a candidate; the others are typed nonresults of
# the experiment and never statements about a category. `ingestion_failure`
# is the worker's own failure to prepare or ingest an attempt. Neither failure
# nor success certifies an entire method.
EXPERIMENT_CLASSES = ("candidate_written", "research_report", "unsupported_input", "execution_unavailable", "resource_stop",
                      "implementation_failure", "invalid_output", "unsupported_output", "ingestion_failure")
# Outcome classes feedback derives for a candidate from the shared validation
# ledger. `mathematical_counterexample` is reserved for a verifier receipt that
# says DISPROVED; `contract_rejection` is every other typed exact rejection
# (completion refusal, INPUT_INVALID, integrity failure) and is a nonresult.
OUTCOME_CLASSES = ("terminal_complete_verified_identity", "complete_verified_identity_unresolved",
                   "mathematical_counterexample", "contract_rejection",
                   "unsupported", "unresolved", "not_validated")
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
    "reynolds_basis": "The existing tensor_basis() module exposes reynolds_basis(target, source, inverses, dimension, projections=..., inner=None, seeds=None, inverse_actions=None). target/source are ordered square DomainMatrix action lists over one exact field; returned T has shape (target dimension, source dimension) and must satisfy target[g]*T == T*source[g]. Establish the complete positive Hom dimension separately, for example by an exact character trace; it is not a search cap. inverses[g] indexes the inverse group element. For projective actions, supply actual inverse target matrices in inverse_actions; ordinary inverse-element lookup need not invert those matrices. seeds optionally lists all permitted (row,column) matrix units, including the required grading condition. projections selects target-covector versus source-vector evaluation: the helper checks cyclicity and otherwise uses full matrices. inner is an optional exact Hermitian product, linear in its first argument, for normalization; the default fixes the first nonzero entry. Callers check action laws, full reconstructed intertwining, grading and complete tensor decomposition. These are candidate maps, not independent proof or category acceptance. Original method reuse retains the recorded helper; adapt explicitly to use newly exposed mathematics.",
    "native_near_group_construction": "Julia methods may reuse the frozen finite-abelian G+|G| constructor instead of copying its F formulas. Include SpecIO.jl, CoefficientFields.jl, CyclicNearGroupCuntzCategory.jl, CyclicNearGroupInvariantTarget.jl and CyclicNearGroupInvariantArtifact.jl in that order. The last module supplies encode_exact_invariant_artifact(invariants; source/provenance options) and construct_category_from_exact_invariant_artifact(document; coefficient_arithmetic=:relative_field, proposed_coefficient_home=home, progress=callback). The latter checks all source equations and returns document, invariants and category; it gives no category verdict. Build an optional home with CoefficientFields.coefficient_home_from_coordinates(coordinates; decode_scalar=SpecIO.rebuild_exact). Build the complete spec with SpecIO.matrix_spec(category.labels, category.unit, category.fusion, category.F; ring=category.ring, cat=category.category). Return spec with near_group_source=document and any coefficient_coordinates, then validate normally. The construction covers positive-dimension cyclic or explicit finite-abelian multiplicity-equals-order input, not arbitrary N, R, identity or novelty. All helpers are pure mathematics/IO, not Verify.jl, and execute under the same confinement and resource grant; malformed source or runtime failure is not a category refutation. Original methods reuse their actual recorded helpers, not the current bundle.",
    "exact_algebraic": "Python methods may call autotqft_method_kit.exact_algebraic() for the version's frozen shared SymPy exact mathematics, without repository access. decode(literal) returns the exact selected embedding; serialize(expression) returns a canonical exact literal, and serialize(element, field=K) preserves coordinates in a SymPy exact domain. Field(generators) constructs a common number field; use f(expression) for its elements and f.K as K. This supports tensor_basis.recouple(..., field=K, encode=lambda value: algebra.serialize(value, field=K)) and exact matrix-witness calculations without writing a root codec. Preserve complete zeros, root embeddings and coordinates; no decimal approximation selects roots. Invalid literals and unavailable exact algebra are errors, never category verdicts. Load once per method invocation; cache repeated literal calculations within the finite research workload if useful. Reuse keeps recorded helper source. These shared tools generate data, not independent verification evidence; ordinary full verification or exact comparison remains required.",
    "tensor_basis": "Python methods may call autotqft_method_kit.tensor_basis() to load the version's frozen shared exact recoupling module (SymPy, no repository access). recouple(labels, dimensions, maps, fusion, field, encode=..., braid=None, projections=False, associator=None, cyclic_evaluation=False, observe=None) returns complete nonunit (F,R) tables including zeros. labels[0] is the strict unit; maps[(a,b,c)] contains ordered DomainMatrix injections V_c -> V_a tensor V_b (or reverse projections); fusion[(a,b,c)] is N_ab^c. All matrices use one exact field, left tensor index first. braid(a,b) is the full V_a tensor V_b -> V_b tensor V_a operator; omit it for NF. associator(a,b,c) is the ambient associator, not its inverse. encode converts a field value to a canonical exact literal. Full vector equations are the default; cyclic_evaluation requires separately checked intertwining/cyclicity premises and is not a verifier shortcut. observe(phase, completed, total) can emit internal progress. basis_change(right,left), kronecker(a,b) and column(matrix) are also available. Supplied representations, bases and these calculations are untrusted: assemble a complete spec and use ordinary fresh verification.",
    "input_files": "Keep parameters small. run_method/apply_method input_files maps names such as parent.json and algebra.json to a retained result/receipt ID from the authorized canon, this run's research-report experiment path, or {method_root, report_path} for an authorized prior report listed by read_method. A retained input has spec plus recorded splitting_basis, coefficient_coordinates and near_group_source, using the same shape as a complete method output. Full results also supply an existing construction splitting basis when the original proof supplied neither basis nor near-group source; no modules or missing basis are reconstructed. Proof-only roots expose only their recorded inputs. Read value['spec'] for category data; return the whole value only if its mathematical inputs still apply. Auxiliary values are untrusted, not certified facts: a basis may never have been checked or may have led to generic verification. The original proof and its input selection remain unchanged. Reports keep their own JSON shape and remain untrusted. Every new category output is verified afresh, including all auxiliary premises; neither a parent proof nor a report certifies a method. IDs and report selections remain provenance, not source locks. Files are scoped copies, not host filesystem permission. Do not supply externally informed material to a source-blind run.",
    "representation_data": "To use a retained construction's group, simple modules and fusion bases, select input_files={'modules.json': {'result_id': ID, 'component': 'representation_data'}}. The separate file contains that recorded object unchanged, including exact action/grading/metric coordinates where present. The ordinary ID selector still returns only spec and proof auxiliary inputs. This never reconstructs missing data or infers an ordinary representation for a twisted construction or proof-only root. Recorded modules are untrusted research inputs: they do not establish a categorical symmetry action, compatible unitarity, physical qualification or a new output's validity. Check the construction's conventions and scope, and return complete spec with only the applicable verifier auxiliary inputs, not representation_data, for fresh exact validation.",
    "research_scope": (
        "Retained roots, reports and helpers remain subject to the study's declared information boundary. "
        "Tool access and successful verification do not certify source-blindness; do not expose held-out answers through authorized inputs. "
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
    "research_report": "Declare output_profile=untrusted-research-report and omit max_rank for a calculation returning a diagnostic JSON object, not a category. Use the same construct(parameters) function and confined execution grant. Finite JSON numbers are allowed; all assertions, errors, timings and conclusions remain untrusted. No candidate, category verdict, distinctness or experimental category-method certification is granted. run_method returns report metadata; feedback with report_reference=<experiment reference> reads one bounded report. Revision and further in-run calculations use the existing verbs. Do not fabricate a category to carry analysis.",
    "near_group_source": "A complete matrix proposal may also return near_group_source: an existing cyclic-near-group-exact-invariants@v1-candidate or abelian-near-group-exact-invariants@v1-candidate object. This explicitly selects the qualified finite-abelian positive-source theorem, with multiplicity equal to group order. Every source equation, complete N/F domain, normalized unit, rigidity and normal-gauge F coordinate is checked; complete binary-basis coherence then proves all pentagons. Different labels/gauge or invalid source give a nonresult, never refutation or automatic generic fallback. Do not combine with splitting_basis. Optional coefficient_coordinates must cover source values/conjugates; separately requested R uses ordinary full checks. Keep complete N/F or N/F/R in spec; the source is not a category by itself. Byte/literal grants apply to the combined output. No identity, novelty or physical claim follows.",
    "splitting_basis": "For a complete matrix N/F or N/F/R, construct(parameters) may return {spec: <the unchanged complete spec@v3>, splitting_basis: <an untrusted JSON object>} instead of the spec alone. This is still one output under the same combined byte grant. The basis object supplies simple_modules rows (label, positive integer vector_space_dimension) and fusion_basis (indexing=multiplicity@v2, channels with labels=[a,b,c] and injections, one (d_a*d_b)-by-d_c exact matrix per multiplicity). Tensor rows have left index first/right index fastest, with J_ab^c: V_c -> V_a tensor V_b and left_tree_i=sum_j right_tree_j*F[i,j]. An optional graded_associator member supplies multiplication_table (finite group, zero-based indices), unit, object_grades (each label maps to one index per vector coordinate), and values[g][h][k] (the actual ambient associator, not its inverse). The verifier checks all group laws, normalized nonzero cocycle values, grade-preserving injections and the triple equality with this associator multiplying the left tree. Without that member the ambient associator is identity. Every binary basis and triple equality is checked; false/missing premises use generic pentagons. Full input, rigidity, F invertibility and both requested hexagons remain. This neither proves module/metric/UMTC claims nor supplies missing F or R. A scalar presentation cannot use this optional input.",
    "presentation": "Complete spec@v3 with scalar@v1 or multiplicity@v2 indexing: labels (distinct strings without '|'), unit, N as rows [a,b,c,n] for every nonzero fusion multiplicity, F and R tables, ring and cat strings, unrecognised []. Declare complete-exact-nf-presentation@v1 (R empty, no braiding claim) or complete-exact-nfr-presentation@v1. Both profiles accept scalar@v1 or multiplicity@v2 under the declared method and launch bounds. A complete matrix proof with unsupported identity is usable category evidence, not a distinct search terminal or a theorem about the method.",
    "F_key": "a|b|c|d|e|f is the scalar F^{abc}_d from ((a b) c) with the intermediate e in a*b to (a (b c)) with the intermediate f in b*c; d must lie in e*c and in a*f. Every allowed nonunit coordinate must be listed, including zero. Unit legs may be implicit normalized identities; explicit admissible unit coordinates are preserved for exact verification.",
    "R_key": "a|b|c is the eigenvalue of the braiding a*b -> b*a in the channel c for nonunit a and b; unit legs may be implicit 1. Explicit admissible unit values are preserved for exact verification.",
    "matrix_keys": "F: a|b|c|d|e|f|alpha|beta|gamma|delta, source row (e,alpha,beta) and target column (f,gamma,delta), bounded by N_ab^e,N_ec^d,N_bc^f,N_af^d. R: a|b|c|alpha|beta, source row alpha<=N_ab^c, target column beta<=N_ba^c. Indices are canonical 1-based positive decimal integers; include zero entries. Normalized unit F/R blocks are Kronecker identities, not all-ones blocks. They may be implicit or supplied explicitly for exact checking. Matrix pentagons/hexagons contract every intermediate object and multiplicity index; the scalar equations below are not matrix formulas. Return the exact dict directly or use the optional kit with indexing='multiplicity@v2'. Its fkey takes four additional indices, rkey two; coordinate_universe enumerates nonunit keys. Set braided=False for N/F keys and pass R=None to presentation for N/F-only output. The helper preserves supplied tables without enumerating or checking completeness again; shared intake returns missing-coordinate diagnostics. No helper grants proof.",
    "pentagon": "for all a,b,c,d,e; f in a*b; g in f*c with N(g,d,e); k with N(a,k,e); l in c*d with N(b,l,k): F(f,c,d,e,g,l)*F(a,b,l,e,f,k) = sum over h in b*c with N(a,h,g) and N(h,d,k) of F(a,b,c,g,f,h)*F(a,h,d,e,g,k)*F(b,c,d,k,h,l).",
    "hexagons": "for all a,b,c,d; e in c*a with N(e,b,d); g in c*b with N(a,g,d): R(c,a,e)*F(a,c,b,d,e,g)*R(c,b,g) = sum over f in a*b of F(c,a,b,d,e,f)*F(a,b,c,d,f,g)*R(c,f,d), and the same equation with every R replaced by its inverse and the braiding arguments swapped (R(a,c,e), R(b,c,g), R(f,c,d)).",
    "exact_literals": "{\"rat\": [p, q]} with q > 0 and gcd(p, q) = 1, or {\"coeffs\": [c0, ..., cn], \"root_order\": \"real_imag_lex_exact@v1\", \"root_index\": k} for an irreducible primitive integer polynomial with positive leading coefficient (ascending coefficients, degree >= 2) and the 1-based index of the selected root in the order of increasing real part then increasing imaginary part. autotqft_method_kit.root_of_unity(order, exponent) and rational(p, q) produce these. describe.limits gives this launch's max_literal_degree and max_literal_bits; defaults are %d and %d, not mathematical capability limits. Labels have at most %d characters, ring and cat at most %d." % (MAX_LITERAL_DEGREE, MAX_LITERAL_BITS, MAX_LABEL_CHARS, MAX_NAME_CHARS),
    "coefficient_coordinates": "For a complete matrix N/F or N/F/R, the same output object may contain spec and optional coefficient_coordinates, independently of splitting_basis. Coordinates are untrusted arithmetic inputs, not a proof or saved verifier state. The object has fields and values arrays. Each field, base-first, has root (an exact literal) and polynomial (ascending, monic coefficients in the preceding field). Each values entry is [exact_literal, coordinate]. Coordinates use complete power-basis arrays recursively through the field tower, ending in canonical p/q strings over Q. Ordinary verification needs all nonrational F/R values and their conjugates; near_group_source fusion proof instead needs source values/conjugates, while any requested R still uses ordinary F/R arithmetic. Rational values need no separate coordinates and are embedded canonically. The verifier checks fields, embeddings and every actual value image, then the selected complete proof predicates; missing/incorrect coordinates cannot refute a category. A loader failure is IMPLEMENTATION_FAILURE, not a category verdict: read validate.reason or feedback for the cause, then correct the coordinates or omit them when supported default arithmetic covers the values. The same combined byte and exact-literal limits apply, including each field polynomial. Scalar presentations cannot use this input.",
    "source_contract": "The Python source must define construct(parameters) returning the declared complete spec@v3, a spec object with optional splitting_basis/coefficient_coordinates/near_group_source objects, or untrusted research-report JSON object. It is compiled as its own module (so a leading from __future__ import is allowed) and runs under python -I in a confined process with copied inputs, the interpreter's installed packages (sympy, numpy) readable, no network, no child processes, a wall-clock limit and a memory ceiling. It may import autotqft_method_kit: rational(p, q=1), integer(n), root_of_unity(order, exponent), fkey(a, b, c, d, e, f, *indices), rkey(a, b, c, *indices), coordinate_universe(labels, unit, fusion, indexing='scalar@v1', braided=True), presentation(labels, unit, fusion, F, R=None, ring='generated', cat='generated', indexing='scalar@v1'). Fusion lists [a,b,c,n] rows; indexing='multiplicity@v2' enables matrix coordinates. R=None selects N/F only; supplied R selects N/F/R. F/R map all allowed nonunit keys, including zeros, to exact literals. These helpers do not solve missing coordinates or test coherence.",
    "input_schema": "input_domain.parameter_schema is a bounded JSON Schema subset: keywords type, properties, required, additionalProperties (boolean), enum, const, minimum, maximum, exclusiveMinimum, exclusiveMaximum, multipleOf, items, minItems, maxItems, minLength, maxLength, description, title; root type object; at most %d nodes and depth %d; no $ref, $defs, pattern or composition keywords." % (_SCHEMA_MAX_NODES, _SCHEMA_MAX_DEPTH),
}


def _refuse(cls, reason):
    from autotqft.dshworker import WorkerRefused
    raise WorkerRefused(cls, reason)


def _write_json(path, document):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, sort_keys=True, indent=1) + "\n", encoding="utf-8")


def _read_json(path):
    document = json.loads(path.read_text(encoding="utf-8"))
    if type(document) is not dict:
        raise ValueError("method statement or ledger must be an object")
    return document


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
        "conclusions": [], "reuses": []})


def _root(worker):
    if worker.run_root is None:
        _refuse("invalid_request", "no run root; this session cannot develop methods")
    return worker.run_root / ROOT_DIRECTORY


def _grant(worker):
    """Freeze the launch owner's grant once; no model tool can enlarge it."""
    if not hasattr(worker, "method_execution_grant"):
        value = {"backends": ["python"], "seconds": MAX_SECONDS,
                 "memory_bytes": 2*1024**3, "output_bytes": MAX_SPEC_BYTES}
        raw = os.environ.get("AUTOTQFT_METHOD_EXECUTION")
        if raw is not None:
            try:
                value = json.loads(raw)
                required = {"backends", "seconds", "memory_bytes", "output_bytes"}
                literal_limits = {"max_literal_degree", "max_literal_bits"}
                if (type(value) is not dict or not required <= set(value) or
                        set(value) - required - literal_limits):
                    raise ValueError("needs backends, seconds, memory_bytes, output_bytes and optional max_literal_degree/max_literal_bits")
                backends = value["backends"]
                if (type(backends) is not list or not backends or
                        any(b not in ("python", "julia") for b in backends) or len(set(backends)) != len(backends)):
                    raise ValueError("backends must select distinct python and/or julia")
                CONFINED.positive_limits(**{k: value[k] for k in required - {"backends"}})
                if any(type(value[k]) is not int or value[k] < 1 for k in literal_limits & set(value)):
                    raise ValueError("exact-literal limits must be positive integers")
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
            "worker tool results returned in this session", "the proposer's own prior knowledge",
            "explicitly selected allowed retained presentations and local or authorized prior untrusted research reports"],
        "route": os.environ.get("AUTOTQFT_DSH_ROUTE"), "model": os.environ.get("AUTOTQFT_DSH_MODEL"),
        "reasoning_effort": os.environ.get("AUTOTQFT_DSH_EFFORT"),
        "note": "firewall_class describes tool access, not the provenance of the prompt, source or selected inputs. It does not establish a source-blind study. The run manifest records the effective route and model; a null value here means the worker environment did not carry it",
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


def _version_record(ledger, name, version):
    for record in (ledger.get("method_development") or {}).get("versions", []):
        if record["name"] == name and record["version"] == version:
            return record
    _refuse("invalid_request", "unknown version %s of method %s" % (version, name))


def _select_version(worker, method, params):
    version = params.get("version", method["latest_version"])
    if type(version) is not int or version < 1 or version > method["latest_version"]:
        _refuse("invalid_request", "version must be an integer from 1 to %d" % method["latest_version"])
    return _version_record(worker.ledger, method["name"], version)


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
    return CI.copy_exact(statement)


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
    if not required and (value is None or value == ""):
        return None
    if type(value) is not str or not value.strip():
        _refuse("invalid_request", key + " must be a non-empty string" +
                ("; omit it or use an empty string for no selection" if not required else ""))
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


@contextmanager
def _new_method_directory(directory):
    """Publish complete method inputs together; a failed write leaves no version."""
    if directory.exists():
        _refuse("invalid_request", "method directory already exists: %s" % directory.name)
    directory.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".method-", dir=directory.parent) as temporary:
        staged = Path(temporary)
        yield staged
        staged.rename(directory)


def _write_version(worker, method, version, statement, source_raw, rationale, predecessor, addresses, language):
    name = method["name"]
    directory = _root(worker) / name / ("v%04d" % version)
    extension = "py" if language == "python" else "jl"
    kit_raw = _KIT_SOURCE.encode() if language == "python" else b""
    record = {
        "name": name, "version": version, "language": language,
        "predecessor": predecessor, "addresses": list(addresses),
        "path": "%s/%s/v%04d" % (ROOT_DIRECTORY, name, version),
        "created_ordinal": len(_state(worker)["versions"]) + 1,
    }
    with _new_method_directory(directory) as staged:
        (staged / ("method." + extension + ".txt")).write_bytes(source_raw)
        if language == "python":
            (staged / "kit.py.txt").write_bytes(kit_raw)
        else:
            for filename in _JULIA_HELPERS:
                (staged / filename).write_bytes((_JULIA_SOURCE / filename).read_bytes())
        (staged / "RATIONALE.md").write_text(rationale, encoding="utf-8")
        _write_json(staged / "STATEMENT.json", statement)
    _state(worker)["versions"].append(record)
    method["latest_version"] = version
    method["statement"] = statement
    return record


def _concluded(method):
    if method["concluded"] is not None:
        _refuse("invalid_request", "method %s was concluded as %s; propose a new method instead"
                % (method["name"], method["concluded"]["outcome"]))


# ---- describe -------------------------------------------------------------

@parameters({"type": "object", "properties": {}})
def describe(params, worker, program):
    """Describe the method-development loop: statement, confined execution, exact validation, feedback, revision and authorized reuse."""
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
                 "feedback", "revise_method or conclude_method", "run_method again",
                 "later session: list_methods, read_method; apply or adapt selected source; validate every category"],
        "execution": capability,
        "execution_grant": CI.copy_exact(grant),
        "limits": {"max_slots_per_run_call": MAX_SLOTS, "max_seconds_per_execution": grant["seconds"],
                   "max_source_bytes": MAX_SOURCE_BYTES, "max_rank": "each method's declared max_rank",
                   "output_profiles": [*_PRESENTATIONS, REPORT_PROFILE],
                   "max_input_bytes": MAX_INPUT_BYTES, "max_output_bytes": grant["output_bytes"],
                   "max_literal_degree": grant.get("max_literal_degree", MAX_LITERAL_DEGREE),
                   "max_literal_bits": grant.get("max_literal_bits", MAX_LITERAL_BITS),
                   "charging": "every admitted experiment (each parameters object of run_method or apply_method, whatever its class) is one proposal slot of this run"},
        "conventions": CONVENTIONS,
        "native_source_contract": "When the launch explicitly grants julia, supply julia_source instead of python_source. Define construct(parameters) returning the declared JSON output: complete category data or an untrusted research report. JSON and installed packages in the selected exact environment are readable, with no host checkout, credentials, package installation, child process or network access. include(\"SpecIO.jl\") loads the existing exact JSON codec and its Exact.jl dependency. The version also retains shared coefficient-field and finite-abelian near-group construction mathematics; see conventions.native_near_group_construction. These provide arithmetic, assembly and construction, not a verifier or validity authority. Generated parsing and top-level code run only in confinement. Backend absence is not permission to execute elsewhere. Emit JSON lines on stderr for meaningful internal phases; observations have no scientific authority.",
        "statement_template": {
            "subject": "the mathematical object the method constructs",
            "assumptions": ["each mathematical assumption the implementation relies on"],
            "theorem_dependencies": ["the theorem or classification each construction step depends on"],
            "input_domain": {"description": "which inputs the method claims to handle",
                             "parameter_schema": {"type": "object", "properties": {}, "required": []}},
            "output_profile": BRAIDED.PRESENTATION_PROFILE,
            "intended_benefit": "the scientific construction or proof question this method addresses; known controls and unresolved identity remain useful",
            "max_rank": 8,
        },
"selected_equivalence": "compare_matrix selects two presentation_ids: complete positive matrix candidate_record_ids from this run (including different programs), or original verification receipt_ids from permitted retained proof roots (complete_proof_only=true in list_retained). A RESULT summary cannot replace missing proof dependencies. Select an explicit categorical_profile (fusion_category for NF or braided_fusion_category for NFR), and a total seconds budget. Fresh validation remains with each producer; comparison reads original complete proofs in place, never copies or reverifies parents, decides one C7 pair and checks its certificate. Optional supplied_witness is the complete object, a local research-report experiment path, or {method_root, report_path} for an authorized prior report containing that object; use generated reports to avoid transcribing large exact matrices. The object names target_presentation_id, a complete target_to_source_labels bijection and every invertible target_basis_gauge block including unit channels, with exact literals. This route checks all F/R equations without map enumeration or gauge solving; a failed witness is unresolved, never DISTINCT. Select the same original proof twice for a tensor autoequivalence: its supplied witness is fully checked, not accepted by parent equality. Without a witness, identical complete subjects need no algebra; otherwise the existing bounded exact search applies. EQUIVALENT/DISTINCT concerns only the selected profile and pair, not permanent category identity, global partition or novelty. Every attempt and total cost stays in matrix_comparisons; method feedback includes comparisons touching that method's candidates.",
        "selected_partition": "feedback optionally accepts selected_partition with distinct candidate_record_ids from the reported method/version and an explicit categorical_profile. It reads every selected original complete matrix proof and terminal scoped comparison, then returns COMPLETE or PAIR_REQUIRED with next_pair. Equivalence paths and identical complete presentations avoid unnecessary pair solves. Optional identity_method=near_group_source is fusion-only: distinct representatives must carry canonical source/F theorem proofs on the same finite abelian group; finite full source orbits then supply theorem facts without reconstruction or a C7 solve. It is not a fallback for missing premises; automorphism costs depend on the group. Only the explicit finite selection is partitioned; all experiment outcomes and pair costs remain visible. No global identity, family coverage or novelty follows.",
        "authorized_method_roots": list(_method_roots(worker)),
        "how": "Read the skill. Use list_retained for authorized parent result/receipt IDs, optionally include_structure=true for exact selection diagnostics; full data reach the method through input_files. Propose one method with a complete statement and source, run it on in-domain inputs, validate every written candidate, read feedback, revise with a reasoned rationale or conclude, or reuse an authorized method as untrusted source. Verify each category output; historical outcomes are feedback, not method certification. Unresolved identity stays explicit. Never self-approve validity, novelty or release.",
    }


# ---- proposal and revision ------------------------------------------------

@parameters({
    "type": "object",
    "properties": {
        "name": {"type": "string", "description": "Method name: lowercase words joined by hyphens, new in this run."},
        "statement": {"type": "object", "description": "The method statement (see describe): subject, assumptions, theorem_dependencies, input_domain{description, parameter_schema}, output_profile and intended_benefit. Complete N/F or N/F/R requires max_rank; untrusted-research-report omits it."},
        "python_source": {"type": "string", "description": "Python source defining construct(parameters) returning the declared JSON output: complete spec@v3 with optional mathematical inputs, or an untrusted research report. May import autotqft_method_kit."},
        "julia_source": {"type": "string", "description": "Instead of python_source, when the launch grants julia: source defining construct(parameters) returning the declared complete category or research-report JSON output. See describe.native_source_contract."},
        "rationale": {"type": "string", "description": "The scientific question, how the assumptions justify the calculation, and what this method changes or learns from prior research."},
        "predecessor": {"type": "object", "additionalProperties": False,
            "properties": {"method_root": {"type": "string"}, "name": {"type": "string"},
                           "version": {"type": "integer", "minimum": 1}},
            "required": ["method_root", "name", "version"],
            "description": "Optional authorized prior-run method inspected with read_method. Supply the new source and statement explicitly and explain the change in rationale. This records lineage, not inherited validity, outcomes, helpers or execution grants."},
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
    statement = _statement(params.get("statement"))
    language, source_raw = _source_selection(params, worker)
    rationale = _text(params, "rationale", required=True)
    predecessor = params.get("predecessor")
    if predecessor is not None:
        if type(predecessor) is not dict or set(predecessor) != {"method_root", "name", "version"}:
            _refuse("invalid_request", "predecessor needs method_root, name and version")
        root = _authorized_method_root(worker, predecessor)
        try:
            ledger = _read_json(Path(CANDIDATE.resolve_file(root, "worker/ledger.json")))
            _version_record(ledger, predecessor["name"], predecessor["version"])
        except (OSError, ValueError, TypeError, KeyError) as exc:
            _refuse("invalid_request", "predecessor input unavailable: " + type(exc).__name__)
        predecessor = CI.copy_exact(predecessor)
    method = {"name": name, "latest_version": 0, "statement": statement,
              "origin": _origin(), "concluded": None,
              "created_ordinal": len(state["methods"]) + 1}
    record = _write_version(worker, method, 1, statement, source_raw, rationale, predecessor, [], language)
    state["methods"].append(method)
    return {"authority": AUTHORITY, "name": name, "version": 1, "path": record["path"],
            "predecessor": predecessor,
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
    """Retain changed source or assumptions; repeated experiments need no revision."""
    del program
    method = _method(worker, params.get("name"))
    _concluded(method)
    latest = _version_record(worker.ledger, method["name"], method["latest_version"])
    rationale = _text(params, "rationale", required=True)
    directory = _version_directory(worker, latest)
    previous_language = latest.get("language", "python")
    extension = "py" if previous_language == "python" else "jl"
    language, source_raw = _source_selection(params, worker,
        (previous_language, (directory / ("method." + extension + ".txt")).read_bytes()))
    statement = (_statement(params["statement"]) if params.get("statement") is not None
                 else method["statement"])
    if (language == previous_language and source_raw == (directory / ("method." + extension + ".txt")).read_bytes()
            and statement == method["statement"]):
        _refuse("invalid_request", "revision changes neither the source nor the statement")
    addresses = params.get("addresses", [])
    known = {e["reference"] for e in _state(worker)["experiments"] if e["name"] == method["name"] and e.get("reuse_of") is None}
    if type(addresses) is not list or any(type(a) is not str for a in addresses) or not set(addresses) <= known:
        _refuse("invalid_request", "addresses must list experiment references of this method, e.g. v0001/0001")
    record = _write_version(worker, method, method["latest_version"] + 1, statement, source_raw, rationale,
                            latest["version"], addresses, language)
    return {"authority": AUTHORITY, "name": method["name"], "version": record["version"],
            "predecessor": record["predecessor"], "addresses": addresses,
            "executed": False, "validated": False}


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


def _bounded_int(value, max_bits=MAX_LITERAL_BITS):
    return type(value) is int and value.bit_length() <= max_bits


def _literal_bounds(spec, splitting_basis=None, coefficient_coordinates=None, near_group_source=None, *,
                    max_literal_degree=MAX_LITERAL_DEGREE, max_literal_bits=MAX_LITERAL_BITS):
    """The first exact literal, label or name outside the declared bounds, or None.

    These are launch-owned intake limits, not mathematical validity or a
    wall-time guarantee for exact algebra. All complete data and auxiliary
    inputs share them; the canonical literal and category checks still apply.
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
            if not (type(rat) is list and len(rat) == 2 and all(_bounded_int(v, max_literal_bits) for v in rat)):
                return "%s: rational literal outside %d-bit intake bounds" % (where, max_literal_bits)
        if "coeffs" in literal:
            coeffs = literal["coeffs"]
            if not (type(coeffs) is list and len(coeffs) <= max_literal_degree + 1 and all(_bounded_int(v, max_literal_bits) for v in coeffs)):
                return "%s: polynomial literal outside degree %d or %d-bit intake bounds" % (where, max_literal_degree, max_literal_bits)
            if not _bounded_int(literal.get("root_index", 0), max_literal_bits):
                return "%s: root index is not a bounded integer" % where
        return None
    for table in ("F", "R"):
        entries = spec.get(table)
        if not isinstance(entries, dict):
            continue
        for key, literal in entries.items():
            index_space = 4 * (max_literal_bits + 1) if spec.get("indexing") == "multiplicity@v2" else 0
            if len(key) > 6 * (MAX_LABEL_CHARS + 1) + index_space:
                return "an %s key exceeds the label bounds" % table
            problem = literal_problem(literal, "%s[%s]" % (table, key))
            if problem is not None:
                return problem
    pending = [(splitting_basis, "splitting_basis"), (coefficient_coordinates, "coefficient_coordinates"),
               (near_group_source, "near_group_source")]
    while pending:
        value, where = pending.pop()
        problem = literal_problem(value, where)
        if problem is not None:
            return problem
        if type(value) is dict:
            if "polynomial" in value and type(value["polynomial"]) is list and len(value["polynomial"]) > max_literal_degree + 1:
                return "%s: field polynomial exceeds degree %d" % (where, max_literal_degree)
            pending.extend((item, where) for item in value.values())
        elif type(value) is list:
            pending.extend((item, where) for item in value)
        elif type(value) is int and not _bounded_int(value, max_literal_bits):
            return "%s: integer exceeds %d bits" % (where, max_literal_bits)
        elif where == "coefficient_coordinates" and type(value) is str:
            if len(value) > 2 * (max_literal_bits + 1):
                return "coefficient_coordinates: rational coordinate exceeds the literal bounds"
            if "/" in value:
                try:
                    if not all(_bounded_int(int(part), max_literal_bits) for part in value.split("/")):
                        return "coefficient_coordinates: rational coordinate exceeds %d bits" % max_literal_bits
                except ValueError:
                    return "coefficient_coordinates: invalid rational coordinate"
    return None


def _output_bounds(spec, statement, splitting_basis=None, coefficient_coordinates=None, near_group_source=None, *,
                   max_literal_degree=MAX_LITERAL_DEGREE, max_literal_bits=MAX_LITERAL_BITS):
    """Cheap declared resource bounds before complete validation.

    The complete output envelope has already passed the intake privacy check.
    Cheap bounds (rank, table sizes, literal sizes) come first
    so that neither the coordinate enumeration nor the exact-literal algebra
    runs on an oversized output.
    """
    labels = spec.get("labels")
    if (type(labels) is not list or not labels or any(type(label) is not str for label in labels) or
            len(set(labels)) != len(labels)):
        return "invalid_output", "labels must be a non-empty list of distinct strings"
    rank = len(labels)
    if rank > statement["max_rank"]:
        return "unsupported_output", "rank %d exceeds the method's declared max_rank %d" % (rank, statement["max_rank"])
    bounds = (("N", rank ** 3),)
    if spec.get("indexing") == "scalar@v1":
        bounds += (("F", rank ** 6), ("R", rank ** 3))
    for name, bound in bounds:
        table = spec.get(name)
        size = len(table) if isinstance(table, (list, dict)) else 0
        if size > bound:
            return "invalid_output", "%s has %d entries; a rank-%d presentation has at most %d" % (name, size, rank, bound)
    exceeded = _literal_bounds(spec, splitting_basis, coefficient_coordinates, near_group_source,
                               max_literal_degree=max_literal_degree, max_literal_bits=max_literal_bits)
    if exceeded is not None:
        return "invalid_output", "presentation exceeds the exact-literal bounds: " + exceeded
    return None, None


def _seconds(params, worker):
    if set(params) - {"name", "version", "slots", "parameters", "seconds", "method_root", "input_files"}:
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


def read_report(root, record):
    """Read one selected experiment's untrusted report, never a proof or program."""
    path = Path(CANDIDATE.resolve_file(root, record["path"] + "/report.json"))
    if path.stat().st_size > record["report_bytes"]:
        raise ValueError("report exceeds its recorded size")
    raw = EVIDENCE_FILES.read_regular(path)
    payload, problem = _decode_output(raw, record["report_bytes"])
    if problem is not None or _mentions_home(payload):
        raise ValueError("report is unreadable or carries private data")
    json.dumps(payload, allow_nan=False)
    return raw, payload


def read_selected_report(worker, selection):
    """Resolve a local or authorized prior report for method and witness inputs."""
    root, ledger = worker.run_root, worker.ledger
    try:
        if type(selection) is dict:
            if (set(selection) != {"method_root", "report_path"} or
                    any(type(value) is not str or not value for value in selection.values())):
                raise ValueError("select method_root and report_path")
            root = _selected_method_root(worker, selection["method_root"])
            ledger = _read_json(Path(CANDIDATE.resolve_file(root, "worker/ledger.json")))
            selection = selection["report_path"]
        if type(selection) is not str or not selection:
            raise ValueError("select a recorded research-report experiment path")
        reports = [row for row in ledger["method_development"]["experiments"]
                   if row["path"] == selection and row["classification"] == "research_report"]
        if len(reports) != 1:
            raise ValueError("selection must name exactly one recorded research report")
        return read_report(root, reports[0])
    except (OSError, TypeError, ValueError, KeyError, RecursionError) as exc:
        _refuse("invalid_request", "selected report unavailable: " + type(exc).__name__)


def _input_files(worker, selection):
    """Resolve explicit data selections through existing owners, never host paths."""
    if (type(selection) is not dict or any(
            type(name) is not str or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*\.json", name) or
            name.casefold() == "parameters.json" for name in selection)):
        _refuse("invalid_request", "input_files needs nonreserved flat JSON filenames")
    if len({name.casefold() for name in selection}) != len(selection):
        _refuse("invalid_request", "input_files names must be distinct on case-insensitive filesystems")
    reports = {row["path"] for row in (worker.ledger.get("method_development") or {}).get("experiments", [])
               if row["classification"] == "research_report"}
    requested, files = {}, {}
    for name, value in selection.items():
        if (type(value) is str and value in reports) or (type(value) is dict and "method_root" in value):
            files[name] = read_selected_report(worker, value)[0]
        elif type(value) is str and value:
            requested[name] = (value, None)
        elif (type(value) is dict and set(value) == {"result_id", "component"} and
              type(value["result_id"]) is str and value["result_id"] and
              value["component"] == "representation_data"):
            requested[name] = (value["result_id"], "representation_data")
        else:
            _refuse("invalid_request", "select a retained ID, a local/prior report, or {result_id, component: 'representation_data'}")
    result_ids = {key for key, _component in requested.values()}
    parents = {row["result_id"]: row for row in retained_roots(
        worker, result_ids=result_ids,
        include_mathematical_inputs=any(not component for _, component in requested.values()),
        include_representation=any(component for _, component in requested.values()))} if result_ids else {}
    if result_ids - parents.keys():
        _refuse("invalid_request", "input_files selects unavailable complete evidence or an unselected report")
    if any(component and component not in parents[key] for key, component in requested.values()):
        _refuse("invalid_request", "selected result has no recorded representation_data; no construction is inferred")
    try:
        for name, (key, component) in requested.items():
            if component:
                files[name] = CI.canonical_bytes(parents[key][component])
            else:
                files[name] = CI.canonical_bytes({"spec": parents[key]["spec"], **parents[key]["mathematical_inputs"]})
    except (OSError, TypeError, ValueError, RecursionError) as exc:
        _refuse("invalid_request", "selected mathematical input unavailable: " + type(exc).__name__)
    return files


def _next_ordinal(experiments_dir):
    """Experiment identifiers come from the directory, never from the count of appended records."""
    highest = 0
    if experiments_dir.is_dir():
        for child in experiments_dir.iterdir():
            if re.fullmatch(r"[0-9]{4,}", child.name):
                highest = max(highest, int(child.name))
    return highest + 1


def _method_provenance(name, version, origin, method_root=None):
    result = {"method_id": name, "version": version, "origin": origin}
    if method_root is not None:
        result["method_root"] = method_root
    return result


def _version_program(directory, language):
    extension = "py" if language == "python" else "jl"
    source = (directory / ("method." + extension + ".txt")).read_bytes()
    kit = (directory / "kit.py.txt").read_text(encoding="utf-8") if language == "python" else ""
    return _program_text(source, kit_source=kit, language=language)


def _julia_helpers(directory, *, read=None):
    """Read this version's actual flat helper sources, not today's bundle.

    Historical methods keep their original mathematics; absence of a later
    helper is not missing evidence. All native methods retain the exact codec.
    """
    paths = {p.name: p for p in directory.glob("*.jl")}
    if not {"SpecIO.jl", "Exact.jl"} <= paths.keys():
        raise ValueError("native method's recorded exact codec is incomplete")
    helpers = {name: read(name) if read is not None else EVIDENCE_FILES.read_regular(path)
               for name, path in sorted(paths.items())}
    for raw in helpers.values():
        raw.decode("utf-8")
    return helpers


def _ingest(worker, record, files, statement, provenance, ruleset, candidates_root, experiment_dir, written):
    """Turn the confined execution's output file into a candidate or a typed class."""
    spec, problem = _decode_output(files["output-spec.json"], _grant(worker)["output_bytes"])
    if problem is not None:
        record.update(classification=problem[0], reason=problem[1])
        return
    if _mentions_home(spec):  # nothing personal is retained, not even as a rejected output
        record.update(classification="invalid_output",
                      reason="presentation carries a local filesystem path; nothing personal enters a candidate or the run root")
        return
    try:
        if statement["output_profile"] == REPORT_PROFILE:
            try:
                json.dumps(spec, allow_nan=False)
            except ValueError:
                record.update(classification="invalid_output", reason="a research report must contain finite JSON numbers")
                return
            (experiment_dir / "report.json").write_bytes(files["output-spec.json"])
            record.update(classification="research_report", reason="Untrusted analysis, not a category proof or method certification.",
                          report_bytes=len(files["output-spec.json"]))
            return
        auxiliary = {}
        if "spec" in spec:
            auxiliary = {key: value for key, value in spec.items() if key != "spec"}
            spec = spec["spec"]
            if (set(auxiliary) - {"splitting_basis", "coefficient_coordinates", "near_group_source"} or
                    type(spec) is not dict or any(type(value) is not dict for value in auxiliary.values())):
                record.update(classification="invalid_output", reason="a matrix proposal needs spec and optional splitting_basis/coefficient_coordinates/near_group_source objects")
                return
        grant = _grant(worker)
        cls, reason = _output_bounds(spec, statement, **auxiliary,
            max_literal_degree=grant.get("max_literal_degree", MAX_LITERAL_DEGREE),
            max_literal_bits=grant.get("max_literal_bits", MAX_LITERAL_BITS))
        if cls is not None:
            record.update(classification=cls, reason=reason)
            return
        constructor = _PRESENTATIONS[statement["output_profile"]]
        try:
            parameter = constructor.build_parameter(provenance, record["input"], spec, **auxiliary)
        except ValueError as exc:
            record.update(classification="invalid_output", reason=str(exc)[:500])
            if isinstance(exc.__cause__, CONTRACT.IncompletePresentation):
                record["coordinate_diagnostics"] = exc.__cause__.coordinate_diagnostics
            return
        candidate_ordinal = len(worker.ledger["candidates"]) + 1
        stem = "%04d" % candidate_ordinal
        candidates_root.mkdir(parents=True, exist_ok=True)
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
        record.update(classification="candidate_written", reason=None,
                      candidate_record_id=envelope["candidate_record_id"], artifact=candidate["artifact"],
                      rank=len(spec["labels"]))
    finally:
        # One disposition for the whole decoded, bounded, privacy-checked
        # output, including failures before category/report dispatch. Accepted
        # data live in the candidate or report; failed bytes are diagnostics,
        # never a category or a reusable report. Do not rewrite those bytes.
        if record.get("classification") not in {"candidate_written", "research_report"}:
            (experiment_dir / "spec.json").write_bytes(files["output-spec.json"])


def _execute(worker, *, name, version, provenance, statement, program_raw, directory, inputs, seconds,
             ruleset, reuse, language, input_files, copied_inputs):
    """Run one frozen version's exact program bytes on each input; retain every attempt with one class."""
    state = _state(worker)
    grant = _grant(worker)
    if language not in grant["backends"]:
        _refuse("invalid_request", "The launch grants no " + language + " method execution.")
    reuse_of = reuse["reuse_of"] if reuse is not None else None
    if input_files:
        provenance = {**provenance, "input_files": CI.copy_exact(input_files)}
    candidates_root = worker.run_root / "candidates"
    experiments, written = [], []
    # A recorded preparation failure may have no directory. Conversely, an
    # interrupted older attempt may have a directory but no ledger entry.
    first = max(_next_ordinal(directory / "experiments"), 1 + max((
        row["experiment"] for row in state["experiments"]
        if (row["name"], row["version"], row["reuse_of"]) == (name, version, reuse_of)), default=0))
    for ordinal, parameters_ in enumerate(inputs, first):
        experiment_dir = directory / "experiments" / ("%04d" % ordinal)
        reference = "v%04d/%04d" % (version, ordinal)
        record = {"name": name, "version": version, "experiment": ordinal, "reference": reference,
                  "input": CI.loads_canonical_document(CI.canonical_bytes(parameters_)), "language": language,
                  "classification": None, "reason": None, "seconds": 0.0, "exit_code": None,
                  "peak_sampled_rss": None, "candidate_record_id": None, "artifact": None,
                  "path": os.fspath(experiment_dir.relative_to(worker.run_root)), "reuse_of": reuse_of}
        if input_files:
            record["input_files"] = CI.copy_exact(input_files)
        try:
            experiment_dir.mkdir(parents=True)
            if language == "julia" and "SpecIO.jl" not in copied_inputs:
                copied_inputs.update(_julia_helpers(directory))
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
                    {**copied_inputs, "parameters.json": CI.canonical_bytes(record["input"])}, ["spec.json"], **options)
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
                                  reason=(result.get("reason") or "resource limit reported; specific cause unavailable")[:STDERR_TAIL])
                elif status != "completed" or "output-spec.json" not in files:
                    record.update(classification="implementation_failure",
                                  reason="execution %s (exit %s); backend: %s; stderr tail: %s" % (
                                      status, result.get("exit_code"),
                                      (result.get("reason") or "no diagnostic")[:STDERR_TAIL],
                                      _tail(files.get("stderr.txt", b""))))
                else:
                    _ingest(worker, record, files, statement, provenance, ruleset, candidates_root, experiment_dir, written)
        except Exception as exc:  # Preparation/ingestion failure is a nonresult, not missing history.
            record.update(classification="ingestion_failure",
                          reason="the worker could not prepare or ingest this attempt: %s: %s" % (type(exc).__name__, _scrub(str(exc))[:200]))
        if record["classification"] not in EXPERIMENT_CLASSES:
            record.update(classification="ingestion_failure", reason="the attempt ended without a typed class")
        # The ledger owns input, outcome and accounting together. Do not write
        # a second input/result metadata copy beside the actual method outputs.
        state["experiments"].append(record)
        experiments.append(record)
        if reuse is not None:
            if reuse["inputs"] == 0:
                state["reuses"].append(reuse)
            reuse["inputs"] += 1
        # Publish each whole attempt, with its output and reuse accounting,
        # before starting another potentially long input. Interrupted work is
        # not resumed or promoted to a result; earlier completed work stays
        # readable through the existing ledger and evidence owners.
        worker.checkpoint()
    return experiments, written


def _public_experiment(record):
    keys = ("reference", "input", "classification", "reason", "seconds", "exit_code", "peak_sampled_rss",
            "execution_status", "execution", "language", "candidate_record_id", "artifact", "rank", "coordinate_diagnostics", "reuse_of", "path", "report_bytes", "input_files")
    return {key: record[key] for key in keys if key in record}


@parameters({
    "type": "object",
    "properties": {
        "name": {"type": "string", "description": "A method of this run."},
        "version": {"type": "integer", "minimum": 1, "description": "Version to execute; default the latest."},
        "slots": {"type": "integer", "minimum": 1, "maximum": MAX_SLOTS, "description": "How many inputs to run; every admitted input is one proposal slot whatever its outcome."},
        "parameters": {"type": "array", "items": {"type": "object"}, "description": "One input object per slot, inside the method's declared input domain."},
        "input_files": _INPUT_FILES_SCHEMA,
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
    directory = _version_directory(worker, version)
    statement = _statement(_read_json(directory / "STATEMENT.json"))
    ruleset = "%s:%s@v%d" % (RULESET_GENERATED, method["name"], version["version"])
    language = version.get("language", "python")
    input_files = params.get("input_files", {})
    copied_inputs = _input_files(worker, input_files)
    experiments, written = _execute(
        worker, name=method["name"], version=version["version"],
        provenance=_method_provenance(method["name"], version["version"], "generated-method"),
        statement=statement, program_raw=_version_program(directory, language),
        directory=directory, inputs=inputs, seconds=seconds, ruleset=ruleset, reuse=None, language=language,
        input_files=input_files, copied_inputs=copied_inputs)
    return {"authority": AUTHORITY, "name": method["name"], "version": version["version"],
            "ruleset": ruleset, "slots_charged": len(experiments),
            "experiments": [_public_experiment(e) for e in experiments], "candidates": written,
            "validated": False,
            "next": "read a research report with feedback.report_reference; validate each actual candidate_record_id before claiming complete validity, separately from identity and experimental method availability"}


# ---- outcome classes -----------------------------------------------------

def _validations_by_candidate(validations):
    grouped = {}
    for row in validations:
        grouped.setdefault(row.get("candidate_record_id"), []).append(row)
    return grouped


def _experiment_feedback(record, validations):
    """One recorded outcome view, shared by current feedback and prior research reads."""
    row = _public_experiment(record)
    validation = None
    if record["classification"] == "candidate_written":
        outcome, validation = candidate_outcome(validations.get(record["candidate_record_id"], []))
        row["outcome_class"] = outcome
        if validation is not None:
            row["validation"] = {key: validation.get(key) for key in (
                "ordinal", "outcome", "stage", "reason", "verification_proved", "verification_outcome",
                "verification_receipt_id", "complete_verification_root", "identity",
                "identity_comparison", "retained_root", "seconds", "verifier_cpu_seconds")}
    else:
        row["outcome_class"] = record["classification"]
    return row, validation


_PAGE_PROPERTIES = {
    "start": {"type": "integer", "minimum": 1,
              "description": "First row of each listed collection, inclusive; default 1. Each collection returns its own total_count and next_start."},
    "limit": {"type": "integer", "minimum": 1, "maximum": 32,
              "description": "Rows per listed collection; default 16. This bounds the view, never experiments, complete counts or a selected partition."},
}


def _page_request(params):
    start, limit = params.get("start", 1), params.get("limit", 16)
    if type(start) is not int or start < 1 or type(limit) is not int or not 1 <= limit <= 32:
        _refuse("invalid_request", "start must be a positive integer and limit an integer from 1 to 32")
    return start, limit


def _page(rows, start, limit):
    selected = rows[start - 1:start - 1 + limit]
    following = start + len(selected)
    return selected, {"start": start, "returned_count": len(selected), "total_count": len(rows),
                      "next_start": following if following <= len(rows) else None}


def _history(ledger, root, *, name, version, reuse_of, start, limit, report_reference):
    """One scoped history: complete counts/membership, selected rows and report only."""
    grouped = _validations_by_candidate(ledger.get("validations", []))
    entries, counts, candidate_ids = [], {}, set()
    for record in (ledger.get("method_development") or {}).get("experiments", []):
        if (record["name"], record["version"], record.get("reuse_of")) != (name, version, reuse_of):
            continue
        row, validation = _experiment_feedback(record, grouped)
        entries.append((record, row, validation))
        counts[row["outcome_class"]] = counts.get(row["outcome_class"], 0) + 1
        if record.get("candidate_record_id") is not None:
            candidate_ids.add(record["candidate_record_id"])
    if report_reference is not None:
        position = next((i for i, (record, _, _) in enumerate(entries)
                         if record["reference"] == report_reference and record["classification"] == "research_report"), None)
        if position is None:
            _refuse("invalid_request", "report_reference does not select a research report of this method/version; omit it for no report body")
        # A direct report request selects that one experiment, even off-page;
        # the full history and its counts still have the same denominator.
        start, limit = position + 1, 1
    selected, page = _page(entries, start, limit)
    if report_reference is not None:
        record, row, _ = selected[0]
        try:
            _raw, payload = read_report(root, record)
            row["report"] = {"status": "available", "untrusted": True, "data": payload}
        except (OSError, TypeError, ValueError, RecursionError) as exc:
            row["report"] = {"status": "unavailable", "untrusted": True, "reason": type(exc).__name__}
    return selected, counts, candidate_ids, page


# ---- feedback -------------------------------------------------------------

def _recorded_diagnosis(diagnoses, record, validation):
    return next((row for row in diagnoses
        if row["reference"] == record["reference"] and row["name"] == record["name"]
        and row.get("reuse_of") == record.get("reuse_of")
        and row.get("validation_ordinal") == validation["ordinal"]
        and row.get("verification_receipt_id") == validation["verification_receipt_id"]), None)


def _diagnose(worker, record, validation):
    """Read this attempt's original exact failure; the summary is not a new proof."""
    state = _state(worker)
    recorded = _recorded_diagnosis(state["diagnoses"], record, validation)
    if recorded is not None:
        return recorded
    row = {"name": record["name"], "reference": record["reference"], "reuse_of": record.get("reuse_of"),
           "verification_receipt_id": validation["verification_receipt_id"],
           "validation_ordinal": validation["ordinal"],
           "complete_verification_root": validation["complete_verification_root"],
           "diagnostic_only": True, "evidence": False, "cpu_seconds": 0.0}
    cpu0 = time.process_time()
    try:
        # Validation binds the candidate to this receipt. Reopening owns the
        # original subject; an extra experiment copy adds no proof authority.
        if row["complete_verification_root"] != "verification/%04d" % validation["ordinal"]:
            raise ValueError("verification root differs from the selected attempt")
        execution = CLOSED.reopen_closed_execution(worker.run_root / row["complete_verification_root"])
        receipt = execution.receipt
        body = receipt["body"]
        profile = {CLOSED.PROPOSITION_PROFILES["fusion_category"]: FUSION.PRESENTATION_PROFILE,
                   CLOSED.PROPOSITION_PROFILES["braided_fusion_category"]: BRAIDED.PRESENTATION_PROFILE}.get(body["proposition_profile"])
        reference = body["subject"]
        if (receipt["receipt_id"] != row["verification_receipt_id"] or reference["artifact_schema"] != profile or
                profile not in (FUSION.PRESENTATION_PROFILE, BRAIDED.PRESENTATION_PROFILE) or
                body["outcome"] == "PROVED" or body["outcome"] != validation["verification_outcome"]):
            raise ValueError("original verification diagnostic differs from this attempt")
        kernel = RECEIPT.recorded_kernel(receipt, execution.artifact_bytes, schema=CLOSED.KERNEL_SCHEMA)
        row.update(status="diagnosed", outcome=kernel.get("outcome"),
                   contract=kernel.get("contract"), fusion=kernel.get("fusion"), braided=kernel.get("braided"),
                   first_failure=kernel.get("detail"))
    except Exception as exc:  # diagnostic unavailability is never a verdict
        row.update(status="unavailable", reason=type(exc).__name__)
    row["cpu_seconds"] = round(time.process_time() - cpu0, 3)
    state["diagnoses"].append(row)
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
        **_PAGE_PROPERTIES,
        "name": {"type": "string", "description": "A method of this run, or a reused method when method_root is given."},
        "version": {"type": "integer", "minimum": 1, "description": "Version to report; default the latest (required with method_root)."},
        "method_root": {"type": "string", "description": "Only for a reused method: the authorized method root it was applied from (with its version). Omit or use an empty string for a method of this run."},
        "diagnose": {"type": "boolean", "description": "Read original retained failures/nonresults for the returned experiment page only (default true). No algebra rerun or reclassification."},
        "report_reference": {"type": "string", "description": "Select just this research-report experiment instead of the experiment page; comparisons still use start/limit. Its data remain untrusted. Omit or use an empty string for no report body."},
        "selected_partition": {"type": "object", "additionalProperties": False,
            "properties": {
                "candidate_record_ids": {"type": "array", "uniqueItems": True, "items": {"type": "string"}},
                "categorical_profile": {"type": "string", "enum": ["fusion_category", "braided_fusion_category"]},
                "identity_method": {"type": "string", "enum": ["recorded_comparisons", "near_group_source"],
                    "description": "Default recorded_comparisons uses original C7 and identical subjects. Explicit near_group_source requires fusion-only canonical source-theorem parents on the same finite abelian group; no generic solve or inferred physical/novelty claim."}},
            "required": ["candidate_record_ids", "categorical_profile"],
            "description": "Optional finite selection from this method/version: complete matrix proofs and all terminal scoped comparisons are checked before reporting classes or the next missing pair. Omit or supply an empty candidate_record_ids list for no partition request. No new category solve, global identity or coverage claim."},
    },
    "required": ["name"],
})
def feedback(params, worker, program):
    """Page typed experiments and matrix comparisons, with complete outcome counts and selected failure details."""
    del program
    start, limit = _page_request(params)
    diagnose = params.get("diagnose", True)
    if type(diagnose) is not bool:
        _refuse("invalid_request", "diagnose must be boolean")
    report_reference = _text(params, "report_reference", required=False)
    name = params.get("name")
    if type(name) is not str or not _NAME.match(name):
        _refuse("invalid_request", "name must match ^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
    root_name = _text(params, "method_root", required=False)
    if root_name is not None:
        if type(root_name) is not str or type(params.get("version")) is not int:
            _refuse("invalid_request", "method_root names an authorized method root of a reused method and needs its integer version; omit it for a method of this run")
        reuse = _reuse_row(worker, root_name, name, params["version"])
        reuse_of, version_number = reuse["reuse_of"], reuse["version"]
        concluded = None
    else:
        method = _method(worker, name)
        version = _select_version(worker, method, params)
        reuse_of, version_number = None, version["version"]
        concluded = method["concluded"]
    entries, counts, selected_ids, experiment_page = _history(worker.ledger, worker.run_root,
        name=name, version=version_number, reuse_of=reuse_of, start=start, limit=limit,
        report_reference=report_reference)
    rows = []
    for record, row, validation in entries:
        if (diagnose and validation is not None and validation.get("complete_verification_root")
                and validation.get("verification_outcome") not in (None, "PROVED")):
            row["diagnosis"] = _diagnose(worker, record, validation)
        rows.append(row)
    selection = params.get("selected_partition")
    if selection is not None:
        if (type(selection) is not dict or set(selection) - {"candidate_record_ids", "categorical_profile", "identity_method"} or
                not {"candidate_record_ids", "categorical_profile"} <= set(selection) or
                type(selection["candidate_record_ids"]) is not list or
                selection["categorical_profile"] not in ("fusion_category", "braided_fusion_category") or
                selection.get("identity_method", "recorded_comparisons") not in ("recorded_comparisons", "near_group_source") or
                any(type(key) is not str or key not in selected_ids for key in selection["candidate_record_ids"])):
            _refuse("invalid_request", "selected_partition must select candidate ids of this method/version and an NF/NFR profile; omit it for no partition request")
        if not selection["candidate_record_ids"]:
            selection = None
    worker.checkpoint()
    partition = None
    if selection is not None:
        try:
            partition = VALIDATE.read_matrix_partition(worker.run_root, **selection)
        except (ValueError, KeyError, TypeError, OSError) as exc:
            _refuse("invalid_request", "selected partition lacks matching complete evidence: " + type(exc).__name__)
    comparisons, comparison_page = _page([pair for pair in worker.ledger.get("matrix_comparisons", [])
        if any(endpoint.get("candidate_record_id") in selected_ids for endpoint in pair["endpoints"])], start, limit)
    return {"authority": AUTHORITY, "name": name, "version": version_number, "reuse_of": reuse_of,
            "concluded": concluded,
            "counts": counts, "experiments": rows, "experiments_page": experiment_page,
            "selected_partition": partition,
            "matrix_comparisons": [VALIDATE.matrix_comparison_view(pair) for pair in comparisons],
            "matrix_comparisons_page": comparison_page,
            "classes": {"experiment": EXPERIMENT_CLASSES, "outcome": OUTCOME_CLASSES},
            "note": "mathematical_counterexample means the qualified exact verifier's receipt says DISPROVED for the emitted presentation on that input; contract_rejection, unsupported, unresolved, resource_stop, implementation_failure, invalid_output and ingestion_failure are typed nonresults, not statements about any category"}


# ---- explicit conclusion -------------------------------------------------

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
    record = {"name": method["name"], "outcome": outcome, "at_version": method["latest_version"]}
    (_root(worker) / method["name"] / "CONCLUSION.md").write_text(rationale, encoding="utf-8")
    method["concluded"] = record
    _state(worker)["conclusions"].append(record)
    worker.checkpoint()
    return {"authority": AUTHORITY, **record, "note": "a conclusion is an operational stop, not a mathematical statement"}


# ---- scoped reuse ---------------------------------------------------------

def _method_roots(worker, *, own=False):
    """Map advertised shortest unique suffixes to authorized roots, excluding self.

    Selectors name entries in this launch's grant; they are not filesystem
    paths supplied by the agent. Compute them before excluding self so the
    same grant has the same names in every reader. own=True lists exclusions.
    """
    roots = dict.fromkeys(Path(entry).resolve() for entry in
                          os.environ.get("AUTOTQFT_METHOD_ROOTS", "").split(os.pathsep) if entry)
    parts = {root: root.parts[1:] for root in roots}
    if any(not pieces for pieces in parts.values()):
        _refuse("invalid_request", "method roots must name run directories, not a filesystem root")
    current = worker.run_root.resolve() if worker.run_root is not None else None
    depth = max((len(pieces) for pieces in parts.values()), default=0)
    selected = {}
    for root, pieces in parts.items():
        for size in range(1, depth + 1):
            suffix = pieces[-size:]
            if sum(other[-size:] == suffix for other in parts.values()) == 1:
                break
        else:
            _refuse("invalid_request", "authorized method roots need distinguishable directory suffixes")
        if (root == current) == own:
            selected["/".join(suffix)] = root
    return selected


def _selected_method_root(worker, selector):
    root = _method_roots(worker).get(selector)
    if root is None:
        _refuse("invalid_request", "method_root must select one advertised authorized different run")
    return root


def _authorized_method_root(worker, selection):
    root_name, name, version = (selection.get(key) for key in ("method_root", "name", "version"))
    if (type(root_name) is not str or type(name) is not str or not _NAME.fullmatch(name)
            or type(version) is not int or version < 1):
        _refuse("invalid_request", "method_root, name and positive integer version are required")
    return _selected_method_root(worker, root_name)


def _read_method(root, record, *, include_source=True):
    """Read recorded inputs; current execution admission belongs to the caller."""
    relative = "%s/%s/v%04d/" % (ROOT_DIRECTORY, record["name"], record["version"])

    def read(filename):
        return EVIDENCE_FILES.read_regular(Path(CANDIDATE.resolve_file(root, relative + filename)))

    language = record.get("language", "python")
    if language not in ("python", "julia"):
        raise ValueError("unsupported method language")
    extension = "py" if language == "python" else "jl"
    statement = json.loads(read("STATEMENT.json"))
    result = {"language": language, "statement": statement,
              "predecessor": record.get("predecessor"), "addresses": record.get("addresses", [])}
    if include_source:
        result.update(source_raw=read("method." + extension + ".txt"),
            kit_raw=read("kit.py.txt") if language == "python" else b"",
            codecs=_julia_helpers(root / relative, read=read) if language == "julia" else {})
    return result


@parameters({
    "type": "object", "properties": {
        **_PAGE_PROPERTIES,
        "name": {"type": "string", "description": "Method to inspect, including explicitly withdrawn research."},
        "version": {"type": "integer", "minimum": 1, "description": "Required for a prior run; defaults to latest for this run."},
        "method_root": {"type": "string", "description": "Authorized prior root from list_methods; omit or use an empty string for this run."},
        "include_source": {"type": "boolean", "description": "Read and return the recorded source and helpers. Defaults to false when selecting a report, true otherwise. False also allows history inspection without loading code; it does not change execution admission."},
        "report_reference": {"type": "string", "description": "Select just this report experiment instead of the experiment page; its contents remain untrusted. Omit or use an empty string for no report body."}},
    "required": ["name"],
})
def read_method(params, worker, program):
    """Read recorded outcomes/rationale and optionally source, without execution or proof replay."""
    del program
    start, limit = _page_request(params)
    name = params.get("name")
    root_name = _text(params, "method_root", required=False)
    report_reference = _text(params, "report_reference", required=False)
    include_source = params.get("include_source", report_reference is None)
    if type(include_source) is not bool:
        _refuse("invalid_request", "include_source must be boolean")
    if root_name is not None:
        root = _authorized_method_root(worker, params)
        version, ledger = params["version"], None
    else:
        method = _method(worker, name)
        version = _select_version(worker, method, params)["version"]
        root, ledger = worker.run_root, worker.ledger
    try:
        if ledger is None:
            ledger = _read_json(Path(CANDIDATE.resolve_file(root, "worker/ledger.json")))
        method = _read_method(root, _version_record(ledger, name, version), include_source=include_source)
        source = {}
        if include_source:
            source = {"source": method["source_raw"].decode("utf-8"),
                "helpers": ({"kit.py": method["kit_raw"].decode("utf-8")} if method["language"] == "python"
                            else {key: raw.decode("utf-8") for key, raw in method["codecs"].items()})}
    except (OSError, ValueError, TypeError, KeyError) as exc:
        _refuse("invalid_request", "method input unavailable: " + type(exc).__name__)
    state = ledger.get("method_development") or {}
    original = next((m for m in state.get("methods", []) if m.get("name") == name), {})
    notes = {}
    for key, path in (
            ("rationale", "%s/%s/v%04d/RATIONALE.md" % (ROOT_DIRECTORY, name, version)),
            ("conclusion_rationale", "%s/%s/CONCLUSION.md" % (ROOT_DIRECTORY, name)
             if original.get("concluded") else None)):
        notes[key] = notes[key + "_unavailable"] = None
        if path is not None:
            try:
                notes[key] = EVIDENCE_FILES.read_regular(Path(CANDIDATE.resolve_file(root, path))).decode("utf-8")
            except (OSError, ValueError) as exc:
                notes[key + "_unavailable"] = type(exc).__name__
    entries, counts, _, experiment_page = _history(ledger, root,
        name=name, version=version, reuse_of=None, start=start, limit=limit, report_reference=report_reference)
    experiments = []
    for experiment, row, validation in entries:
        if validation is not None:
            diagnosis = _recorded_diagnosis(state.get("diagnoses", []), experiment, validation)
            if diagnosis is not None:
                row["diagnosis"] = diagnosis
        experiments.append(row)
    return {"authority": AUTHORITY, "untrusted": True, "name": name, "version": version,
            "method_root": root_name,
            **{key: method[key] for key in ("language", "statement", "predecessor", "addresses")},
            **notes,
            "concluded": original.get("concluded"), "historical_outcomes": counts, "experiments": experiments,
            "experiments_page": experiment_page,
            "source_included": include_source, **source,
            "note": "Recorded research, not rechecked proof or method certification. Missing recorded diagnostics are not recomputed. "
                    "Use propose_method with predecessor and explicit source/statement to start a local method; "
                    "it uses the current helper kit and launch grant and inherits no outcomes or authority."}


@parameters({"type": "object", "properties": _PAGE_PROPERTIES})
def list_methods(params, worker, program):
    """Page local methods and authorized prior versions from existing indexes; inspect one version with read_method."""
    del program
    start, limit = _page_request(params)
    own = [{"name": m["name"], "latest_version": m["latest_version"],
            "concluded": m["concluded"], "subject": m["statement"]["subject"]}
           for m in _state(worker)["methods"]]
    available = []
    roots = _method_roots(worker)
    for selector, root in roots.items():
        try:
            ledger = _read_json(Path(CANDIDATE.resolve_file(root, "worker/ledger.json")))
        except (OSError, ValueError) as exc:
            _refuse("invalid_request", "method index unavailable: " + type(exc).__name__)
        state = ledger.get("method_development") or {}
        methods = {m["name"]: m for m in state.get("methods", [])}
        for version in state.get("versions", []):
            method = methods[version["name"]]
            conclusion = method.get("concluded")
            available.append({"method_root": selector, "name": version["name"], "version": version["version"],
                              "language": version["language"], "concluded": conclusion,
                              "available": (conclusion or {}).get("outcome") != "withdrawn"})
    own, own_page = _page(own, start, limit)
    available, available_page = _page(available, start, limit)
    return {"authority": AUTHORITY, "this_run": own, "this_run_page": own_page,
            "authorized_method_roots": list(roots),
            "excluded_method_roots": [{"method_root": name, "reason": "use run_method in its own run"}
                                     for name in _method_roots(worker, own=True)],
            "methods": available, "methods_page": available_page,
            "note": "Use the advertised method_root selector, including its parent suffix when basenames repeat; it is not a host path. "
                    "Index only: available means not explicitly withdrawn, not checked source or a certified method. "
                    "read_method inspects selected inputs and outcomes. Every category output requires ordinary exact validation."}


@parameters({
    "type": "object",
    "properties": {
        "method_root": {"type": "string", "description": "The authorized method root name from list_methods."},
        "name": {"type": "string", "description": "The untrusted method name."},
        "version": {"type": "integer", "minimum": 1, "description": "The recorded version."},
        "slots": {"type": "integer", "minimum": 1, "maximum": MAX_SLOTS, "description": "How many inputs to run, including deliberate repetitions; every input uses one proposal slot."},
        "parameters": {"type": "array", "items": {"type": "object"}, "description": "One input object per slot, inside the declared domain."},
        "input_files": _INPUT_FILES_SCHEMA,
        "seconds": {"type": "integer", "minimum": 1, "description": "Wall-clock limit per execution within this launch's grant, not inherited from the earlier method root."},
    },
    "required": ["method_root", "name", "version", "slots", "parameters"],
})
def apply_method(params, worker, program):
    """Copy authorized untrusted source once, then execute under this run's grant."""
    del program
    root_name, name, version = params.get("method_root"), params.get("name"), params.get("version")
    root = _authorized_method_root(worker, params)
    slots, inputs = _inputs(params)
    seconds = _seconds(params, worker)
    reuse_of = "%s:%s@v%d" % (root_name, name, version)
    state = _state(worker)
    # Keep the advertised selector distinct from the one-component local copy
    # name; a qualified selector must not create nested reuse namespaces.
    directory = _root(worker) / "reused" / quote(root_name, safe="") / name / ("v%04d" % version)
    reuse = next((r for r in state["reuses"] if r["reuse_of"] == reuse_of), None)
    # Honor explicit withdrawal even when this run already copied the source.
    try:
        ledger = _read_json(Path(CANDIDATE.resolve_file(root, "worker/ledger.json")))
        method = next((m for m in (ledger.get("method_development") or {}).get("methods", [])
                       if m.get("name") == name), {})
        if (method.get("concluded") or {}).get("outcome") == "withdrawn":
            _refuse("invalid_request", "method explicitly withdrawn")
        if reuse is None:
            method = _read_method(root, _version_record(ledger, name, version))
            language, statement = method["language"], _statement(method["statement"])
            source = _source(method["source_raw"].decode("utf-8"), language)
            program_raw = _program_text(source,
                kit_source=method["kit_raw"].decode("utf-8"), language=language)
        else:
            language = reuse["language"]
            statement = _statement(_read_json(directory / "STATEMENT.json"))
            program_raw = _version_program(directory, language)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        _refuse("invalid_request", "method input unavailable: " + type(exc).__name__)
    if language not in _grant(worker)["backends"]:
        _refuse("invalid_request", "The launch grants no " + language + " method execution.")
    input_files = params.get("input_files", {})
    copied_inputs = _input_files(worker, input_files)
    if reuse is None:
        # All selected inputs are readable and the program is assembled before
        # this run retains a copy or records a reuse. Execute those same bytes.
        extension = "py" if language == "python" else "jl"
        with _new_method_directory(directory) as staged:
            (staged / ("method." + extension + ".txt")).write_bytes(method["source_raw"])
            if language == "python":
                (staged / "kit.py.txt").write_bytes(method["kit_raw"])
            for filename, raw in method["codecs"].items():
                (staged / filename).write_bytes(raw)
            _write_json(staged / "STATEMENT.json", statement)
        reuse = {"reuse_of": reuse_of, "method_root": root_name, "name": name,
                 "version": version, "language": language, "inputs": 0}
    ruleset = "%s:%s@v%d" % (RULESET_REUSED, name, version)
    experiments, written = _execute(
        worker, name=name, version=version,
        provenance=_method_provenance(name, version, "reused-generated-method", root_name),
        statement=statement, program_raw=program_raw, directory=directory, inputs=inputs,
        seconds=seconds, ruleset=ruleset, reuse=reuse, language=language,
        input_files=input_files, copied_inputs=copied_inputs)
    return {"authority": AUTHORITY, **reuse, "ruleset": ruleset,
            "slots_charged": len(experiments),
            "experiments": [_public_experiment(e) for e in experiments], "candidates": written,
            "validated": False,
            "next": "validate each candidate_record_id; feedback with method_root reports this run's outcomes"}
