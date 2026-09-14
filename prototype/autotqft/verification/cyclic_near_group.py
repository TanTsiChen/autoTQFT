"""Fresh complete source/Cuntz/F/positive-proof/metric correspondence.

This selected normal-form check does not accept a saved generation Boolean
as mathematics. It reuses a resolved positive parent, reconstructs the whole
source/F correspondence, and checks a complete supplied identity-Gram witness.
A returned report is not a serialized category-pair proof or release authority.
"""

import hashlib
from itertools import product
from math import prod
import os
from pathlib import Path
import subprocess

from autotqft.backends.julia_process import JuliaProcessRuntime, staged_julia_inputs
from autotqft.completion.cyclic_near_group import SOURCE_SCHEMA
from autotqft.evidence import exact_json as CI, reference as REFERENCE
from autotqft.verification import closed_object as CLOSED, receipt as RECEIPT
from autotqft.verification.environment import scrub_source_blind


PROFILE = "cyclic-cuntz-source-parent-and-identity-metric@v1"
_PROTOTYPE = Path(__file__).resolve().parents[2]


def check_cyclic_fusion_structure(spec_raw, subject, data, noninvertible_label):
    """Check every N coefficient for supplied cyclic factors of an n'=n group.

    Coordinates are supplied, not inferred from object names or a family tag.
    This cheap N-only check is independent of F, basis, arithmetic and the
    constructor. On a verified fusion category it identifies its invertible
    objects, not a microscopic symmetry, grading or tensor-category action.
    """
    REFERENCE.validate(subject)
    if (subject["artifact_schema"] != "spec@v3" or
            REFERENCE.build(subject["artifact_id"], "spec@v3", spec_raw) != subject):
        raise ValueError("cyclic fusion structure has the wrong subject")
    spec = CI.loads_canonical_document(spec_raw)
    labels, unit, rows = spec["labels"], spec["unit"], spec["N"]
    if (spec["schema"] != "spec@v3" or type(labels) is not list or
            any(type(a) is not str or not a for a in labels) or
            len(set(labels)) != len(labels) or unit not in labels or
            type(noninvertible_label) is not str or noninvertible_label == unit or
            type(data) is not dict or set(data) != {"cyclic_orders", "label_coordinates"}):
        raise ValueError("cyclic fusion structure needs explicit labels and coordinates")
    orders, coordinates = data["cyclic_orders"], data["label_coordinates"]
    if (type(orders) is not list or not orders or
            any(type(q) is not int or q < (1 if len(orders) == 1 else 2) for q in orders) or
            type(coordinates) is not dict):
        raise ValueError("cyclic group order is invalid")
    n = prod(orders)
    if (len(coordinates) != n or noninvertible_label in coordinates or
            set(coordinates) | {noninvertible_label} != set(labels) or
            coordinates.get(unit) != [0] * len(orders)):
        raise ValueError("cyclic group does not have the claimed fusion-label domain")
    for coordinate in coordinates.values():
        if (type(coordinate) is not list or len(coordinate) != len(orders) or
                any(type(x) is not int or not 0 <= x < q for x, q in zip(coordinate, orders))):
            raise ValueError("cyclic coordinate is outside its exact range")
    by_coordinate = {tuple(value): label for label, value in coordinates.items()}
    if len(by_coordinate) != n:
        raise ValueError("cyclic coordinates are not bijective")
    rho = noninvertible_label
    expected = {(a, b, by_coordinate[tuple((u + v) % q for u, v, q in zip(x, y, orders))]): 1
                for a, x in coordinates.items() for b, y in coordinates.items()}
    for a in coordinates:
        expected.update({(a, rho, rho): 1, (rho, a, rho): 1, (rho, rho, a): 1})
    expected[rho, rho, rho] = n
    if type(rows) is not list or len(rows) != len(expected):
        raise ValueError("cyclic fusion rule has missing or extra nonzero rows")
    observed = {}
    for row in rows:
        if (type(row) is not list or len(row) != 4 or
                any(type(a) is not str or a not in labels for a in row[:3]) or
                type(row[3]) is not int or row[3] < 1 or tuple(row[:3]) in observed):
            raise ValueError("cyclic fusion row is invalid or repeated")
        observed[tuple(row[:3])] = row[3]
    if observed != expected:
        raise ValueError("complete N differs from the cyclic near-group rule")
    cyclic = len(orders) == 1
    return dict(predicate="complete_N_equals_cyclic_near_group_n_equals_order" if cyclic else
            "complete_N_equals_abelian_near_group_n_equals_order",
        status="passed", subject=REFERENCE.copy_exact(subject), data=REFERENCE.copy_exact(data),
        noninvertible_label=rho, noninvertible_self_multiplicity=n,
        checked_products=(n + 1) ** 2, checked_nonzero_rows=len(expected),
        scope=("Complete N only: cyclic invertible objects and one noninvertible object; " if cyclic else
               "Complete N only: finite abelian invertible objects and one noninvertible object; ") +
              "no F/R, grading, tensor action, metric or microscopic symmetry claim.")


def _bound_parent(source_raw, execution):
    source = CI.loads_canonical_document(source_raw)
    if source.get("schema") != SOURCE_SCHEMA:
        raise ValueError("source/parent: unsupported source profile")
    if not isinstance(execution, CLOSED.ClosedObjectExecution):
        raise ValueError("source/parent: complete resolved parent evidence is required")
    execution = CLOSED.resolve_recorded_execution(CI.canonical_bytes(execution.receipt),
        lambda ref: execution.artifact_bytes(ref["artifact_id"]))
    receipt = execution.receipt
    body = receipt["body"]
    if body["outcome"] != "PROVED" or body["proposition_profile"] != "fusion-category-validity@v1":
        raise ValueError("source/parent: a positive fusion parent is required")
    subject = body["subject"]
    parent_raw = execution.artifact_bytes(subject["artifact_id"])
    parent = CI.loads_canonical_document(parent_raw)
    if (parent.get("schema") != "spec@v3" or parent.get("indexing") != "multiplicity@v2"
            or parent.get("R") != {}):
        raise ValueError("source/parent: expected a complete fusion-only matrix parent")
    fusion = {(a,b,c): n for a,b,c,n in parent["N"]}
    labels = parent["labels"]
    associators = sum(any(fusion.get((a,b,e), 0) * fusion.get((e,c,d), 0)
                         for e in labels) for a,b,c,d in product(labels, repeat=4))
    check = dict(profile=PROFILE, source_sha256=hashlib.sha256(source_raw).hexdigest(),
        source_byte_count=len(source_raw), subject_sha256=hashlib.sha256(parent_raw).hexdigest(),
        subject_byte_count=len(parent_raw), N_count=len(parent["N"]), F_count=len(parent["F"]),
        R_count=0, metric_blocks_checked=len(parent["N"]), associator_blocks_checked=associators,
        complete_constructed_bytes_equal=True, compatible_unitarity=True,
        parent_verification_repeated=False, category_pair_decided=False)
    report = dict(check=check,
        source=REFERENCE.build(source["artifact_id"], SOURCE_SCHEMA, source_raw),
        subject=subject, positive_parent_receipt=RECEIPT.document_reference(receipt))
    return parent_raw, report


def validate_recorded_source_parent(source_raw, execution, report):
    """Read recorded correspondence and positive-parent bindings, without algebra.

    This checks a retained execution's contents, not its authenticity or the
    source equations again. Fresh theorem decisions must call replay_source_parent;
    a caller-supplied saved report is not a substitute for that execution.
    """
    _, expected = _bound_parent(source_raw, execution)
    if CI.canonical_bytes(report) != CI.canonical_bytes(expected):
        raise ValueError("source/parent: recorded inputs, denominator or scope changed")
    return expected


def replay_source_parent(source_raw, execution, *, environment=None):
    """Check fresh mathematics for the exact resolved positive parent only.

    Failure rejects this join or supplied metric, not existence of a category.
    Original inputs and completed proofs remain untouched; no partial state or
    saved report can bypass execution. The general parent verifier is not rerun.
    """
    parent_raw, report = _bound_parent(source_raw, execution)
    env = scrub_source_blind(os.environ if environment is None else environment)
    runtime = JuliaProcessRuntime.from_environment(env)
    with staged_julia_inputs({"source.json": source_raw, "parent.json": parent_raw},
            prefix="cyclic-source-parent-") as root:
        result = subprocess.run(runtime.command(
            _PROTOTYPE / "jl" / "cyclic_near_group_source_parent_check.jl",
            Path(root) / "source.json", Path(root) / "parent.json"),
            cwd=_PROTOTYPE.parent, env=env, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=None, check=False)
    if result.returncode != 0:
        raise RuntimeError("source/parent replay did not return; no pair or nonexistence verdict follows")
    native = CI.loads_exact_json(result.stdout.decode("utf-8"))
    if CI.canonical_bytes(native) != CI.canonical_bytes(report["check"]):
        raise ValueError("source/parent: replay changed its exact inputs, denominator or scope")
    return report
