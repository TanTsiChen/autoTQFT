"""Worker verbs for the stacking program."""

from __future__ import annotations

from autotqft.identity import spine as FUSION

import os
import resource
import time
from itertools import combinations_with_replacement, islice

from autotqft.backends.algebraic_products import ExactProductRequiresNative
from autotqft.evidence import exact_json as CI
from autotqft.search import candidate as CANDIDATE
from autotqft.search import deligne as CONSTRUCTOR
from autotqft.search import presented as PRESENTED
from autotqft.search import subcategory as SUBCATEGORY
from autotqft.search.programs import AUTHORITY, parameters
from autotqft.search.programs import retained as RETAINED

MAX_SLOTS = 16
DETERMINISTIC_RULESET = "deterministic-retained-pair-enumeration@v1"
MODEL_RULESET = "dsh-tools-on-retained-pair-selection@v1"


def _product_parameter(left, right, simple_pairs=None):
    """Use one product algorithm and the existing complete-data proof boundary.

    General products are explicit complete-data proposals, not a new retained
    construction certificate. Their origin is deterministic, not an LLM method.
    The old scalar parameter contract and default pair selection stay intact.
    """
    braided = all(row.get("categorical_profile", "braided-fusion-category-validity@v1") ==
                  "braided-fusion-category-validity@v1" for row in (left, right))
    if braided and all(row["spec"]["indexing"] == "scalar@v1" for row in (left, right)):
        return CONSTRUCTOR, CONSTRUCTOR.build_parameter(
            left["result_id"], left["spec"], right["result_id"], right["spec"], simple_pairs=simple_pairs)
    spec = CONSTRUCTOR.product_spec(left["spec"], right["spec"],
                                    simple_pairs=simple_pairs, braided=braided)
    method = {"method_id": "deterministic-deligne-product@v1",
              "origin": "deterministic-construction"}
    parameters = {"left_id": left["result_id"], "right_id": right["result_id"]}
    if simple_pairs is not None:
        parameters["simple_pairs"] = simple_pairs
    constructor = PRESENTED.BRAIDED if braided else PRESENTED.FUSION
    return constructor, constructor.build_parameter(method, parameters, spec)


def _refuse(cls, reason):
    from autotqft.dshworker import WorkerRefused
    raise WorkerRefused(cls, reason)


@parameters({"type": "object", "properties": {}})
def describe(params, worker, program):
    """Describe complete products and full subcategories of proved parents."""
    del params, worker
    m = program.manifest
    return {"authority": AUTHORITY, "program": m["name"], "coordinate": m["coordinate"],
            "denominator": m["denominator"], "output_profile": m["output_profile"],
            "theorem_dependencies": m["theorem_dependencies"], "constructor_state": m["constructor_state"],
            "family": CONSTRUCTOR.FAMILY, "constructor_route": CONSTRUCTOR.CONSTRUCTOR_ROUTE,
            "operations": ["whole_deligne_product", "full_fusion_subcategory", "tensor_closed_product_subcategory"],
            "profiles": "Products and full subcategories accept complete scalar or matrix N/F and N/F/R parents. An explicit pair containing an NF factor produces NF, forgetting any other factor's braiding; two braided factors produce NFR. Matrix Hom indices use the lexicographic tensor-product basis. Default pairs remain scalar braided, so no larger matrix product is silently launched. A proof-only parent is named by its receipt_id in result_id; it has no asserted category identity.",
            "product_subcategory_selection": "Use product_subcategories with left_id, right_id and explicit simple_pairs. Unit, dual and every positive tensor summand must stay inside the selection. Construct and verify the child's complete N/F or N/F/R directly; do not first validate a larger ambient product or infer its validity from the child. General products materialize during propose and use the existing complete-data proposal/proof boundary; proposal_cost records local construction and artifact cost, separate from validation and model cost.",
            "subcategory_selection": "list_subcategories(parent_id) pages every embedded full fusion subcategory, with its ambient centralizer and internal transparent center when computable. Unsupported optional arithmetic keeps the full fusion list and marks braiding_transparency.status=not_computed; omitted centralizers, centers and nondegeneracy are unknown, not negative. Use the full count and next_ordinal; no identity quotient or child validity follows from this conditional exact selection floor.",
            "how": "Call list_retained (include_structure=true for exact N, invertible fusion group, adjoint/universal grading, self-braiding and transparency/centralizers), then propose with slots and one of pairs, subcategories or product_subcategories. invertible_fusion_group.simple_labels selects the maximal pointed full subcategory. fusion_grading.adjoint_simple_labels selects the adjoint full subcategory; the neutral grading degree is 1, and nonneutral components need not be fusion subcategories. Grading and invertible groups are distinct and neither supplies a physical symmetry action or identifies the constructor group. Intersect centralizing_simple_objects rows to select a full subcategory's centralizer, not necessarily the ambient transparent center. Omit all selection options for deterministic pairs. Validation owns complete child construction, exact checking, identity and retention; no ambient coverage follows."}


@parameters({"type": "object", "properties": {
    "include_structure": {"type": "boolean", "description": "Include labels, unit, full N, invertible group, adjoint/universal grading, stored self-braiding, transparency and centralizers; not full F/R or a physical symmetry certificate. Scalar products may use the configured exact backend. Matrix diagnostics outside the selected local exact fields have braiding_transparency.status=not_computed; the retained category and other structure remain available."}}})
def list_retained(params, worker, program):
    """List own retained roots, optionally exact fusion and braiding diagnostics for selection."""
    del program
    include_structure = params.get("include_structure", False)
    if type(include_structure) is not bool:
        _refuse("invalid_request", "include_structure must be boolean")
    unavailable = []
    rows = RETAINED.retained_roots(worker, unavailable=unavailable)
    output = []
    for row in rows:
        view = RETAINED.public_view(row)
        if include_structure:
            spec = row["spec"]
            braided = row.get("categorical_profile", "braided-fusion-category-validity@v1") == "braided-fusion-category-validity@v1"
            view["structure"] = {
                "labels": spec["labels"], "unit": spec["unit"], "N": spec["N"],
                "zero_N_implicit": True,
                "invertible_fusion_group": FUSION.invertible_fusion_group(spec),
                "fusion_grading": FUSION.fusion_grading(spec),
                "scope": "exact fusion structure in the retained basis; no inferred braiding or physical symmetry action",
            }
            if braided:
                view["structure"]["stored_self_braiding"] = {
                    key: value for key, value in spec["R"].items()
                    if key.split("|")[0] == key.split("|")[1]}
                try:
                    view["structure"]["braiding_transparency"] = FUSION.braiding_transparency(spec)
                except ExactProductRequiresNative as exc:
                    view["structure"]["braiding_transparency"] = {"status": "not_computed", "reason": str(exc)}
                view["structure"]["unit_braiding_implicit_one" if spec["indexing"] == "scalar@v1"
                                  else "unit_braiding_implicit_identity"] = True
        output.append(view)
    output.sort(key=RETAINED.order_key)
    return {"authority": AUTHORITY, "retained": output, "unavailable_inputs": unavailable,
            "scope": "Observed completed-root markers only; unreadable inputs are not absent categories or negative verdicts."}


@parameters({"type": "object", "properties": {
    "parent_id": {"type": "string", "description": "One permitted complete retained root from list_retained."},
    "start_ordinal": {"type": "integer", "minimum": 1},
    "limit": {"type": "integer", "minimum": 1, "maximum": 32}}, "required": ["parent_id"]})
def list_subcategories(params, worker, program):
    """Page every embedded subcategory, with centralizers only when computable."""
    del program
    parent_id = params.get("parent_id")
    start, limit = params.get("start_ordinal", 1), params.get("limit", 16)
    if (type(parent_id) is not str or not parent_id or type(start) is not int or start < 1 or
            type(limit) is not int or not 1 <= limit <= 32):
        _refuse("invalid_request", "select one retained parent and positive start/limit, at most 32 rows per page")
    unavailable = []
    parents = {row["result_id"]: row for row in RETAINED.retained_roots(
        worker, result_ids={parent_id}, unavailable=unavailable)}
    if parent_id not in parents:
        if unavailable:
            _refuse("unavailable", "a retained input could not be reopened; no subcategory conclusion")
        _refuse("invalid_request", "subcategory selection requires an allowed complete retained parent")
    parent = parents[parent_id]
    view = SUBCATEGORY.subcategory_structure(parent["spec"], braided=(
        parent.get("categorical_profile", "braided-fusion-category-validity@v1") == "braided-fusion-category-validity@v1"))
    rows = view.pop("subcategories")
    selected = rows[start - 1:start - 1 + limit]
    return {"authority": AUTHORITY, "parent_id": parent_id, **view,
            "subcategories": [{"ordinal": start + i, **row} for i, row in enumerate(selected)],
            "start_ordinal": start, "returned_count": len(selected),
            "next_ordinal": start + len(selected) if start + len(selected) <= len(rows) else None,
            "complete_list": start == 1 and len(selected) == len(rows)}


@parameters({
    "type": "object",
    "properties": {
        "slots": {"type": "integer", "minimum": 1, "maximum": MAX_SLOTS, "description": "How many pairs to propose."},
        "pairs": {"type": "array", "items": {"type": "array", "items": {"type": "string"}}, "description": "Optional [left_result_id, right_result_id] pairs from list_retained; omit for deterministic enumeration."},
        "product_subcategories": {"type": "array", "description": "Instead of pairs or subcategories, select complete full tensor subcategories directly from two permitted retained factors, without constructing the ambient F/R tables.",
                                  "items": {"type": "object", "properties": {
                                      "left_id": {"type": "string"}, "right_id": {"type": "string"},
                                      "simple_pairs": {"type": "array", "items": {"type": "array", "minItems": 2, "maxItems": 2, "items": {"type": "string"}}}},
                                      "required": ["left_id", "right_id", "simple_pairs"], "additionalProperties": False}},
        "subcategories": {"type": "array", "description": "Instead of pairs, one complete full fusion subcategory per slot. Labels must contain the unit and be dual/tensor closed; no automatic closure or partial output.",
                          "items": {"type": "object", "properties": {
                              "parent_id": {"type": "string"},
                              "simple_labels": {"type": "array", "items": {"type": "string"}}},
                              "required": ["parent_id", "simple_labels"], "additionalProperties": False}},
    },
    "required": ["slots"],
})
def propose(params, worker, program):
    """Propose complete products or tensor-closed children, never partial ambient categories."""
    program_name = program.manifest["name"]
    slots = params.get("slots")
    if type(slots) is not int or not 1 <= slots <= MAX_SLOTS:
        _refuse("invalid_request", "slots must be an integer between 1 and %d" % MAX_SLOTS)
    pairs = params.get("pairs")
    subcategories = params.get("subcategories")
    product_subcategories = params.get("product_subcategories")
    if any(key in params and type(params[key]) is not list
           for key in ("pairs", "subcategories", "product_subcategories")):
        _refuse("invalid_request", "selection fields must be explicit lists; omit them for deterministic pairs")
    if sum(key in params for key in ("pairs", "subcategories", "product_subcategories")) > 1:
        _refuse("invalid_request", "choose only one of pairs, subcategories or product_subcategories")
    selected_ids = None
    if product_subcategories is not None:
        if (type(product_subcategories) is not list or len(product_subcategories) != slots or
                any(type(item) is not dict or set(item) != {"left_id", "right_id", "simple_pairs"} or
                    type(item["left_id"]) is not str or type(item["right_id"]) is not str
                    for item in product_subcategories)):
            _refuse("invalid_request", "product_subcategories must name two factors and simple pairs for every slot")
        ruleset, kind = "dsh-tools-on-retained-tensor-closed-product-selection@v1", "untrusted_worker"
        selected_ids = {item[key] for item in product_subcategories for key in ("left_id", "right_id")}
    elif subcategories is not None:
        if ("pairs" in params or type(subcategories) is not list or len(subcategories) != slots or
                any(type(item) is not dict or set(item) != {"parent_id", "simple_labels"} or
                    type(item["parent_id"]) is not str for item in subcategories)):
            _refuse("invalid_request", "subcategories must name one parent and simple-label set per slot, without pairs")
        ruleset, kind = "dsh-tools-on-retained-full-subcategory-selection@v1", "untrusted_worker"
        selected_ids = {item["parent_id"] for item in subcategories}
    elif pairs is None or pairs == []:  # an omitted or empty list is deterministic enumeration
        ruleset, kind = DETERMINISTIC_RULESET, "deterministic_enumerator"
    else:
        ruleset, kind = MODEL_RULESET, "untrusted_worker"
        if not isinstance(pairs, list) or len(pairs) != slots or any(not isinstance(p, list) or len(p) != 2 for p in pairs):
            _refuse("invalid_request", "pairs must list exactly one [left_id, right_id] per slot")
        selected_ids = {identifier for pair in pairs for identifier in pair if isinstance(identifier, str)}
    unavailable = []
    deterministic = subcategories is None and product_subcategories is None and (pairs is None or pairs == [])
    rows = {}
    for row in RETAINED.retained_roots(
        worker, result_ids=selected_ids, unavailable=unavailable,
        include_representation=subcategories is not None):
        if deterministic and (row["spec"]["indexing"] != "scalar@v1" or
                row.get("categorical_profile", "braided-fusion-category-validity@v1") != "braided-fusion-category-validity@v1"):
            continue
        rows[row["result_id"]] = row
        if deterministic and len(rows) > slots:
            # The first k lexicographic pairs use at most the first k parents.
            # Scan every root, preserving errors and last-copy selection, but
            # do not retain an entire category pool for a bounded proposal.
            del rows[max(rows, key=lambda key: RETAINED.order_key(rows[key]))]
    if deterministic:
        scalar_ids = sorted(rows, key=lambda key: RETAINED.order_key(rows[key]))
        pairs = [list(pair) for pair in islice(combinations_with_replacement(scalar_ids, 2), slots)]
        if len(pairs) < slots:
            if unavailable:
                _refuse("unavailable", "unreadable retained inputs prevent the requested pair allocation")
            _refuse("unsupported", "only %d compatible retained roots available; %d pairs enumerable" % (len(rows), len(pairs)))
    if worker.run_root is None:
        _refuse("invalid_request", "no run root; this session cannot write candidates")
    root = worker.run_root / "candidates"
    root.mkdir(parents=True, exist_ok=True)
    ordinal = len(worker.ledger["candidates"])
    out = []
    constructor = CONSTRUCTOR
    selections = (product_subcategories if product_subcategories is not None else
                  subcategories if subcategories is not None else pairs)
    for selection in selections:
        ordinal += 1
        subject = ({"product_subcategory": selection} if product_subcategories is not None else
                   {"subcategory": selection} if subcategories is not None else {"pair": selection})
        record = {"ordinal": ordinal, "program": program_name, **subject,
                  "ruleset": ruleset, "producer_kind": kind}
        started, cpu = time.monotonic(), time.process_time()
        children = resource.getrusage(resource.RUSAGE_CHILDREN)
        children_cpu = children.ru_utime + children.ru_stime
        try:
            if product_subcategories is not None:
                if selection["simple_pairs"] is None:
                    raise ValueError("a product subcategory requires explicit simple pairs")
                left_id, right_id = selection["left_id"], selection["right_id"]
                constructor, parameter = _product_parameter(rows[left_id], rows[right_id], selection["simple_pairs"])
            elif subcategories is not None:
                parent = rows[selection["parent_id"]]
                braided = parent.get("categorical_profile", "braided-fusion-category-validity@v1") == "braided-fusion-category-validity@v1"
                constructor = (SUBCATEGORY.FUSION if not braided else
                               SUBCATEGORY.SCALAR if parent["spec"]["indexing"] == "scalar@v1"
                               else SUBCATEGORY.BRAIDED)
                parameter = constructor.build_parameter(
                    selection["parent_id"], parent["spec"], selection["simple_labels"],
                    representation_data=parent.get("representation_data"))
            else:
                left_id, right_id = selection
                constructor, parameter = _product_parameter(rows[left_id], rows[right_id])
        except (CONSTRUCTOR.DeligneProductUnavailable, OSError, MemoryError) as exc:
            record.update(outcome="unresolved", reason="complete product construction unavailable: " + type(exc).__name__)
        except (KeyError, TypeError, ValueError) as exc:
            unreadable = isinstance(exc, KeyError) and bool(unavailable)
            record.update(outcome="unresolved" if unreadable else "malformed_or_off_stratum",
                          reason="retained input unavailable" if unreadable else
                                 "unknown retained root" if isinstance(exc, KeyError) else str(exc))
        else:
            stem = "%04d" % ordinal
            payload_file = stem + "-parameter.json"
            (root / payload_file).write_bytes(CI.canonical_bytes(parameter))
            envelope = CANDIDATE.build_parameter_candidate(os.fspath(root), payload_file, constructor.PARAMETER_SCHEMA, "symmetry_coordinate", kind, ruleset)
            (root / (stem + "-candidate.json")).write_bytes(CI.canonical_bytes(envelope))
            record.update(candidate_record_id=envelope["candidate_record_id"],
                          artifact="candidates/" + stem + "-candidate.json", outcome="proposed")
        children = resource.getrusage(resource.RUSAGE_CHILDREN)
        record["proposal_cost"] = {"wall_seconds": time.monotonic() - started,
                                   "python_cpu_seconds": time.process_time() - cpu,
                                   "child_cpu_seconds": children.ru_utime + children.ru_stime - children_cpu}
        worker.ledger["candidates"].append(dict(record)); out.append(record)
    return {"authority": AUTHORITY, "ruleset": ruleset, "candidates": out,
            "unavailable_inputs": unavailable}
