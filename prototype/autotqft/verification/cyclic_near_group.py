"""Fresh complete source/Cuntz/F/positive-proof/metric correspondence.

This selected normal-form check does not accept a saved generation Boolean
as mathematics. It reuses a resolved positive parent, reconstructs the whole
source/F correspondence, and checks a complete supplied identity-Gram witness.
A returned report is not a serialized category-pair proof or release authority.
"""

import hashlib
from itertools import product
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
