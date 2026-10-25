"""Read complete products and expose their file IO independently of research.

New category records do not load an old executor or manufacture a receipt.
Original receipt/compact archives keep their selected reader; a damaged selected
product never falls back to another format. These call-local views add no stored
protocol, verifier or proof authority. Legacy receipt persistence remains for
original-format qualification; fresh verification uses the independent record.
"""

import os
from pathlib import Path
import stat

from autotqft.evidence import construction as CONSTRUCTION
from autotqft.evidence import exact_json as CI, files as FILES, reference as REFERENCE
from autotqft.evidence import category_record as RECORD


def _resolve(receipt_raw, read_artifact):
    """Resolve one supported complete proof and collect its checked closure.

    The two mathematical readers keep their distinct scopes. Collect the
    references they actually consume, including the full NF parent; do not
    introduce a proof graph or treat a child receipt alone as a complete proof.
    """
    from autotqft.verification import closed_object as CLOSED, receipt as RECEIPT
    document = CI.loads_canonical_document(receipt_raw, "complete category proof")
    body = document.get("body")
    role = body.get("verifier_role") if isinstance(body, dict) else None
    if role == "primary_exact":
        resolve = CLOSED.resolve_recorded_execution
    elif role == "dependent_exact":
        resolve = CLOSED.resolve_recorded_braided_child
    else:
        raise CLOSED.ClosedObjectRejected("unsupported complete category proof")
    references = {}

    def read(reference):
        key = reference["artifact_id"]
        if key in references and references[key] != reference:
            raise CLOSED.ClosedObjectRejected("proof closure assigns unequal references to one identity")
        references[key] = reference
        return read_artifact(reference)

    execution = resolve(receipt_raw, read)
    root = REFERENCE.build(execution.receipt["receipt_id"], RECEIPT.SCHEMA, receipt_raw)
    if root["artifact_id"] in references:
        raise CLOSED.ClosedObjectRejected("proof closure refers to its own root")
    references[root["artifact_id"]] = root
    return execution, references


def persist(execution, output_root):
    """Retain a complete recorded proof, including negative/operational outcomes.

    Store its full original closure and publish the root last. This creates no
    category claim, resume checkpoint, new evidence format or re-verification.
    """
    from autotqft.verification import closed_object as CLOSED
    receipt_id = execution.receipt["receipt_id"]
    receipt_raw = execution.artifact_bytes(receipt_id)
    resolved, references = _resolve(receipt_raw,
        lambda ref: execution.artifact_bytes(ref["artifact_id"]))
    if resolved.artifact_ids != execution.artifact_ids:
        raise CLOSED.ClosedObjectRejected("execution contains unbound extra artifacts")
    _, path = FILES.resolve_output_path(output_root, Path(__file__).resolve().parents[3],
                                        "complete category evidence")
    root = Path(path)
    root.mkdir(parents=False, exist_ok=False)
    for key, ref in references.items():
        if key == receipt_id:
            continue
        target = root / (ref["sha256"] + ".bin")
        raw = resolved.artifact_bytes(key)
        if target.exists():
            if target.read_bytes() != raw:
                raise CLOSED.ClosedObjectRejected("retained content digest collision")
        else:
            FILES.write_bytes_new(target, raw)
    FILES.fsync_directory(root)
    FILES.write_bytes_new(root / "RECEIPT.json", receipt_raw)
    FILES.fsync_directory(root)
    FILES.fsync_directory(root.parent)
    retained = reopen_receipt_archive(root)
    if retained.receipt != resolved.receipt:
        raise CLOSED.ClosedObjectRejected("retained receipt changed during publication")
    return retained


def _read_proof(output_root):
    from autotqft.verification import closed_object as CLOSED
    root = Path(output_root)
    if root.is_symlink() or not root.is_dir():
        raise CLOSED.ClosedObjectRejected("retained root is not one directory")

    def read_leaf(name):
        path = root / name
        before = path.lstat()
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
            raise CLOSED.ClosedObjectRejected("retained evidence is not one regular leaf")
        raw = path.read_bytes()
        after = path.lstat()
        if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
                after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns):
            raise CLOSED.ClosedObjectRejected("retained leaf changed during read")
        return raw

    return _resolve(read_leaf("RECEIPT.json"),
                    lambda ref: read_leaf(ref["sha256"] + ".bin"))


def reopen_receipt_archive(output_root):
    """Read an original RECEIPT.json proof, including recorded nonresults.

    Use read() for a positive category of any supported retained format, or
    category_record.reopen() for a current CATEGORY.json of any outcome.
    """
    return _read_proof(output_root)[0]


def marker(root):
    """Select a recorded format, not its validity; malformed markers still count."""
    for name in (RECORD.FILE, "RECEIPT.json", "RESULT.json"):
        if os.path.lexists(Path(root) / name):
            return name
    return None


def _with_construction(inspected, root, include_construction):
    """Enrich an independent proof without making optional context a premise."""
    if not include_construction:
        return inspected
    try:
        recorded = CONSTRUCTION.read(root, inspected["complete_presentation_reference"])
    except (OSError, ValueError) as error:
        inspected["construction_artifacts"] = {
            "availability": "unavailable", "references": {}, "error_type": type(error).__name__}
        return inspected
    if recorded is not None:
        information, reference, raw = recorded
        inspected["construction"] = information["information"]
        inspected["construction_artifacts"] = {"availability": "retained", "references": {"construction": reference}}
        inspected["artifact_bytes"][reference["artifact_id"]] = raw
        inspected["members"]["construction"] = reference
    return inspected


def _read_record(root, include_construction):
    if Path(root).is_symlink() or not Path(root).is_dir():
        raise ValueError("retained root is not one directory")
    record = RECORD.reopen(Path(root) / RECORD.FILE)
    if record.outcome != "PROVED":
        raise ValueError("A category input requires a complete positive proof of N/F or N/F/R.")
    # References bind original published bytes, not current source versions or
    # descriptions. The compact view does not copy the embedded source bundle
    # or base64 input into every task; the original record remains readable.
    raw = record.input_bytes
    subject = RECORD.input_reference(record)
    reference = RECORD.reference(record)
    inspected = {
        "record": record,
        "proposition_profile": "braided-fusion-category-validity@v1" if record.scope == "NFR" else "fusion-category-validity@v1",
        "result": {"format": RECORD.FORMAT, "scope": record.scope, "outcome": record.outcome},
        "result_reference": reference, "complete_presentation_reference": subject,
        "complete_spec_raw": raw,
        "construction_artifacts": {"availability": "not_recorded_by_complete_verification", "references": {}},
        "artifact_references": {ref["artifact_id"]: ref for ref in (subject, reference)},
        "artifact_bytes": {subject["artifact_id"]: raw, reference["artifact_id"]: record.raw},
        "members": {"complete_presentation": subject, "verification_record": reference},
    }
    return _with_construction(inspected, root, include_construction)


def read(root, *, include_construction=True):
    """Check one original complete NF/NFR product without executing its producer.

    The returned bytes and references belong to this checked read, not a cache.
    Optional construction claims have their own binding. Unreadable or unbound
    optional context is reported as unavailable, not supplied as mathematics or
    made a premise of the complete proof. Callers needing only proof may omit
    this read. Required proof witnesses remain strict. Old summaries never
    supply a missing proof closure.
    """
    selected = marker(root)
    if selected == RECORD.FILE:
        return _read_record(root, include_construction)
    if selected == "RESULT.json":
        from autotqft.evidence.finite_symmetry import inspect_retained_result
        original = inspect_retained_result(root)
        # Historical packaging ends here. Current consumers receive the same
        # mathematical information, not the old construction document nesting.
        inspected = {key: original[key] for key in (
            "result", "result_reference", "complete_presentation_reference",
            "complete_spec_raw", "construction_artifacts", "artifact_bytes", "proof_inputs")}
        inspected.update(execution=None, provenance={
            "candidate_raw": original["source_candidate_raw"],
            "parameter_raw": original["source_parameter_raw"], "mode": original["source_mode"]})
        if include_construction and "construction_data" in original:
            inspected["construction"] = original["construction_data"]["construction"]["body"]
        inspected["proposition_profile"] = {
            "complete-exact-nf-presentation@v1": "fusion-category-validity@v1",
            "complete-exact-nfr-presentation@v1": "braided-fusion-category-validity@v1",
        }[inspected["complete_presentation_reference"]["artifact_schema"]]
        inspected["members"] = {**inspected["result"]["body"]["artifacts"],
                                "result": inspected["result_reference"]}
        return inspected
    if selected is None:
        raise ValueError("No retained category proof or original compact archive.")
    execution, references = _read_proof(root)
    receipt = execution.receipt
    body = receipt["body"]
    if (body["outcome"] != "PROVED" or body["proposition_profile"] not in {
            "fusion-category-validity@v1", "braided-fusion-category-validity@v1"}):
        raise ValueError("A category input requires a complete positive proof of N/F or N/F/R.")
    inspected = {
        "execution": execution, "proposition_profile": body["proposition_profile"],
        "result": receipt, "result_reference": references[receipt["receipt_id"]],
        "complete_presentation_reference": body["subject"],
        "complete_spec_raw": execution.artifact_bytes(body["subject"]["artifact_id"]),
        "construction_artifacts": {"availability": "not_recorded_by_complete_verification", "references": {}},
        "artifact_references": references,
        "artifact_bytes": {key: execution.artifact_bytes(key) for key in execution.artifact_ids},
    }
    inspected["members"] = {"complete_presentation": body["subject"],
                            "verification_receipt": inspected["result_reference"]}
    return _with_construction(inspected, root, include_construction)


def source_coordinates(source):
    """Decode original near-group source packaging to its five math fields.

    This is input conversion, not source validity or a new evidence artifact.
    New sources already carry the full pairing; old cyclic sources store its
    exact character parameter. Their original bytes remain unchanged.
    """
    names = ("group_orders", "pairing", "a", "b", "c")
    if all(name in source for name in names):
        return {name: source[name] for name in names}
    body = source["body"]
    n = body["order"]
    if "group_orders" in body:
        orders, pairing = body["group_orders"], body["pairing"]
    else:
        from autotqft.backends import exact_algebraic as EXACT
        import sympy
        orders = [n] if n > 1 else []
        p = body["pairing_parameter"]
        values = [EXACT.serialize(sympy.exp(2*sympy.pi*sympy.I*sympy.Rational(p*i, n)))
                  for i in range(n)]
        pairing = [[values[x*y % n] for y in range(n)] for x in range(n)]
    return dict(group_orders=orders, pairing=pairing, a=body["a"], b=body["b"], c=body["c"])


def near_group_source(parent):
    """Select the qualified source witness from an already read complete proof.

    The product reader checked original evidence and positive category scope.
    Only its source/F theorem route supplies the normal-form and C*-premises;
    an unrelated pentagon proof plus a proposed source is not enough. Neither
    format conversion nor this selection reconstructs or re-verifies N/F.
    """
    if parent["proposition_profile"] != "fusion-category-validity@v1":
        raise ValueError("source operations require complete positive NF source-theorem parents")
    record = parent.get("record")
    if record is not None:
        witnesses = record.witnesses
        if record.scope != "NF" or record.outcome != "PROVED" or "near_group_source" not in witnesses:
            raise ValueError("source operations require complete positive NF source-theorem parents")
        return source_coordinates(CI.loads_source_json(witnesses["near_group_source"], allow_float=True))
    body = parent["result"]["body"]
    if (parent.get("execution") is None or body["verifier_role"] != "primary_exact" or
            body["outcome"] != "PROVED"):
        raise ValueError("source operations require an original source-theorem proof")
    sources = [ref for ref in body["execution_trace"][0]["evidence_artifacts"]
               if ref["artifact_schema"] in {
                   "cyclic-near-group-exact-invariants@v1-candidate",
                   "abelian-near-group-exact-invariants@v1-candidate"}]
    spec = CI.loads_source_json(parent["complete_spec_raw"])
    if len(sources) != 1 or spec["indexing"] != "multiplicity@v2" or spec.get("R"):
        raise ValueError("source operations require a complete normal-gauge source-theorem proof")
    return source_coordinates(CI.loads_source_json(parent["artifact_bytes"][sources[0]["artifact_id"]]))


def read_artifacts(root, references):
    """Read advertised original members in order, preserving duplicate requests."""
    if marker(root) == "RESULT.json":
        from autotqft.evidence.finite_symmetry import read_retained_artifacts
        return read_retained_artifacts(root, references)
    inspected = read(root)
    known = inspected["artifact_references"]
    for reference in inspected["construction_artifacts"]["references"].values():
        known[reference["artifact_id"]] = reference
    rows = []
    for reference in references:
        if known.get(reference["artifact_id"]) != reference:
            raise ValueError("Requested category member differs from the original proof closure.")
        rows.append(inspected["artifact_bytes"][reference["artifact_id"]])
    return rows


def mathematical_inputs(inspected):
    """Recover original inputs from one already checked complete product.

    Proof-envelope decoding stops here. Witnesses keep their original input
    form and annotations, including archived source documents. Mathematical
    operations select their coordinates separately; this is not an executor
    or a second validity check.
    """
    if "record" in inspected:
        inputs = dict(spec=CI.loads_source_json(inspected["complete_spec_raw"]))
        for name, raw in inspected["record"].witnesses.items():
            try:
                # Native witnesses validate their mathematical fields. Opaque
                # annotations are not exact coefficients or evidence authority.
                value = CI.loads_source_json(raw, allow_float=True)
            except ValueError:
                if name != "splitting_basis":
                    raise
                continue  # Generic pentagons can supersede a bad splitting proposal.
            if isinstance(value, dict):
                # This is an original-input join, not a mathematical
                # projection. Source operations select their five coordinates
                # separately; annotations must survive receiving and reuse.
                inputs[name] = value
        return inputs
    if inspected.get("execution") is not None:
        from autotqft.verification.closed_object import read_presentation_inputs
        inputs = read_presentation_inputs(inspected["execution"])
    else:
        inputs = dict(spec=CI.loads_source_json(inspected["complete_spec_raw"]), **inspected["proof_inputs"])
    return inputs


def main(argv=None):
    """File adapter for exact verification and read-only original-record access."""
    import argparse
    import math
    import sys
    import time

    parser = argparse.ArgumentParser(description="Verify complete exact N/F(/R) or read its original record")
    commands = parser.add_subparsers(dest="command", required=True)
    verify = commands.add_parser("verify")
    verify.add_argument("input", type=Path)
    verify.add_argument("output", type=Path, help="Fresh proof directory with an existing parent")
    verify.add_argument("--scope", choices=("NF", "NFR"), required=True)
    verify.add_argument("--fusion-parent", type=Path, help="Existing positive NF record directory; verify R over these same N/F")
    verify.add_argument("--splitting-basis", type=Path, help="Proposed complete binary splittings; check premises or use generic pentagons")
    verify.add_argument("--coefficient-coordinates", type=Path, help="Proposed exact field/coordinate data, not saved verifier state")
    verify.add_argument("--near-group-source", type=Path, help="Exact group_orders/pairing/a/b/c; check the theorem and complete F binding")
    verify.add_argument("--seconds", type=float, help="Optional verification wall budget; exhaustion is not a category refutation")
    read = commands.add_parser("reopen")
    read.add_argument("output", type=Path, help="Original CATEGORY.json directory; no computation")
    args = parser.parse_args(argv)
    if args.command == "verify":
        if args.seconds is not None and (not math.isfinite(args.seconds) or args.seconds <= 0):
            parser.error("--seconds must be positive and finite")
        if args.fusion_parent is not None and args.scope != "NFR":
            parser.error("--fusion-parent requires --scope NFR")
        direct, _resolved = FILES.resolve_output_path(
            args.output, Path(__file__).resolve().parents[3], "complete category output")
        target = Path(direct)
        if os.path.lexists(target) or target.parent.is_symlink() or not target.parent.is_dir():
            raise ValueError("complete category output must be one fresh path")
        raw = FILES.read_regular(args.input, "complete category input")
        witnesses = {name: FILES.read_regular(path, name) for name in (
            "splitting_basis", "coefficient_coordinates", "near_group_source")
            if (path := getattr(args, name)) is not None}
        parent = None if args.fusion_parent is None else RECORD.reopen(args.fusion_parent / RECORD.FILE)

        def progress(line):
            sys.stderr.write(line.decode("utf-8", errors="replace"))
            sys.stderr.flush()

        # The read-only branch never imports an executor or current verifier.
        from autotqft.backends.category_execution import verify_record
        # This file adapter is a foreground command. Its external owner must
        # be able to stop the entire calculation through the same job group.
        # Python callers choose process ownership at verify_record directly.
        record = verify_record(raw, braided=args.scope == "NFR", fusion_parent=parent,
            deadline=None if args.seconds is None else time.monotonic() + args.seconds,
            progress=progress, new_session=False, **witnesses)
        target.mkdir()
        RECORD.retain(record, target / RECORD.FILE)
    else:
        record = RECORD.reopen(args.output / RECORD.FILE)
    # Diagnostics are opaque text, not canonical mathematical identity values.
    print(CI.source_bytes({"category_record": RECORD.FILE,
                            "verification_outcome": record.outcome, "scope": record.scope,
                            "checks": record.checks}).decode("ascii"))
    return 0 if record.outcome == "PROVED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
