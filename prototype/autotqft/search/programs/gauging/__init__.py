"""The scoped parent-bound quotient operation through existing exact owners."""

from autotqft.evidence import exact_json as CI, files as FILES
from autotqft.search import candidate as CANDIDATE
from autotqft.search.representation import A4_QUOTIENT_GAUGING as CONSTRUCTOR
from autotqft.search.programs import AUTHORITY, parameters, retained as RETAINED


@parameters({"type": "object", "properties": {}})
def describe(params, worker, program):
    """Describe the exact parent, split section, derived action and nonclaims."""
    del params,worker
    m = program.manifest
    return {"authority": AUTHORITY, "program": m["name"], "coordinate": m["coordinate"],
            "constructor_state": m["constructor_state"], "output_profile": m["output_profile"],
            "denominator": m["denominator"], "theorem_dependencies": m["theorem_dependencies"],
            "family": CONSTRUCTOR.FAMILY, "description": m["description"],
            "how": "Select a complete retained original-gauge D(A4) parent with list_retained: untwisted (cyclic_cocycle=0, default) or the existing cyclic power-one parent (cyclic_cocycle=1). Propose its parent_id and an explicit transposition section, for example [0,1,3,2]. The neutral section is identity; conjugation and the selected cocycle derive the tensor action. Validate constructs and checks complete rank-21/multiplicity-two N/F/R. It retains exact relative fusion, action, original-parent transport and equivariant-module lineage, not another intermediate tensor database. Other parent gauges and cocycles are unsupported. No family coverage, novelty or physical symmetry claim."}


@parameters({"type": "object", "additionalProperties": False, "properties": {
    "slots": {"type": "integer", "minimum": 1, "maximum": 1,
              "description": "One complete parent-bound operation per call; default 1."},
    "parent_id": {"type": "string", "description": "One complete retained original-gauge D(A4) parent matching the selected cyclic_cocycle."},
    "cyclic_cocycle": {"type": "integer", "enum": [0,1], "description": "0 (default): untwisted parent; 1: the existing cyclic power-one parent and the checked S3-quotient extension. Not arbitrary H3 or gauging."},
    "section": {"type": "array", "minItems": 4, "maxItems": 4,
                "items": {"type": "integer", "minimum": 0, "maximum": 3},
                "description": "A transposition permutation of 0,1,2,3; the nontrivial split C2 section. Its conjugation action is derived, not guessed."}},
    "required": ["parent_id","section"]})
def propose(params, worker, program):
    """Bind one permitted full parent and section; never substitute a group name."""
    from autotqft.dshworker import WorkerRefused
    if (type(params) is not dict or not {"parent_id","section"} <= set(params) <= {"parent_id","section","slots","cyclic_cocycle"} or
            type(params.get("slots",1)) is not int or params.get("slots",1) != 1 or
            type(params["parent_id"]) is not str or not params["parent_id"]):
        raise WorkerRefused("invalid_request","supply exactly parent_id and an explicit split section")
    if worker.run_root is None:
        raise WorkerRefused("invalid_request","no run root for the gauging proposal")
    parent_id = params["parent_id"]
    unavailable = []
    parents = list(RETAINED.retained_roots(worker,result_ids={parent_id},unavailable=unavailable))
    if not parents:
        raise WorkerRefused("unavailable" if unavailable else "invalid_request",
                            "the selected complete retained parent is not available")
    parent = parents[0]
    if parent["categorical_profile"] != "braided-fusion-category-validity@v1":
        raise WorkerRefused("unsupported","this operation requires the full braided D(A4) parent")
    try:
        parameter = CONSTRUCTOR.build_parameter(parent_id,parent["spec"],params["section"],
                                                cyclic_cocycle=params.get("cyclic_cocycle",0))
    except CANDIDATE.ParameterRejected as exc:
        raise WorkerRefused("invalid_request","invalid original parent or split section") from exc
    root = worker.run_root / "candidates"
    root.mkdir(parents=True,exist_ok=True)
    ordinal = len(worker.ledger["candidates"]) + 1
    stem = "%04d" % ordinal
    payload = stem + "-parameter.json"
    FILES.write_bytes_new(root / payload,CI.canonical_bytes(parameter))
    ruleset = "dsh-tools-on-a4-quotient-gauging-selection@v1"
    envelope = CANDIDATE.build_parameter_candidate(
        root,payload,CONSTRUCTOR.PARAMETER_SCHEMA,"symmetry_coordinate","untrusted_worker",ruleset,
        presentation_profile="multiplicity@v2")
    artifact = "candidates/" + stem + "-candidate.json"
    FILES.write_bytes_new(worker.run_root / artifact,CI.canonical_bytes(envelope))
    row = {"ordinal": ordinal, "program": program.manifest["name"], "parent_id": parent_id,
           "ruleset": ruleset, "producer_kind": "untrusted_worker", "outcome": "proposed",
           "candidate_record_id": envelope["candidate_record_id"], "artifact": artifact}
    worker.ledger["candidates"].append(row)
    return {"authority": AUTHORITY, "candidates": [row], "unavailable_inputs": unavailable}
