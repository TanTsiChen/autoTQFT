"""Retain one complete scalar return, without a second proposal protocol.

The bundle records ordered occurrences and references each complete spec once.
Input, presentation and witness bytes precede the root. Reopening checks those
recorded values directly; it never runs today's producer or remints the return.
Retention is not validity, coverage or identity. No solver or verifier runs here.
"""

import hashlib
import os
from pathlib import Path
import tempfile

from autotqft.completion import contract as COMPLETION, scalar as SCALAR
from autotqft.evidence import exact_json as CI, files as FILES, reference as REFERENCE
from autotqft.verification import receipt as RECEIPT
from autotqft.verification.scalar_coverage import FUSION


class ScalarBatchRejected(ValueError):
    """The complete recorded scalar return cannot be reconstructed exactly."""


_MODES = {
    "scalar-pentagon-normal-return-batch@v1": "fusion",
    "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1": "fusion_atlas",
    "scalar-pentagon-main-slice-normal-return-batch@v1": "fusion_main_slice",
    "scalar-hexagon-normal-return-batch@v1": "braiding",
    "scalar-hexagon-enumeration-normal-return-batch@v1": "braiding",
}
def load_bundle_snapshot(raw):
    """Read a canonical snapshot; its enclosing join must bind its request."""
    value = CI.loads_canonical_document(raw, "scalar proposal bundle snapshot")
    if value.get("schema") != COMPLETION.BUNDLE_SCHEMA:
        raise ScalarBatchRejected("scalar snapshot is not a completion bundle")
    return value


def reconstruct(assignments):
    """Read one current complete return, including duplicates and empty batches."""
    try:
        references, raw_by_id = {}, {}
        for reference, raw in assignments:
            key = reference["artifact_id"]
            if key in raw_by_id or reference["media_type"] != "application/json":
                raise ScalarBatchRejected("scalar return repeats an artifact or changes its JSON type")
            COMPLETION.validate_artifact_bytes(reference, raw, "retained scalar artifact")
            references[key], raw_by_id[key] = reference, raw

        def unique(schema):
            keys = [key for key, ref in references.items() if ref["artifact_schema"] == schema]
            if len(keys) != 1:
                raise ScalarBatchRejected("scalar return lacks one unique " + schema)
            key = keys[0]
            if key != schema + ":" + references[key]["sha256"]:
                raise ScalarBatchRejected("scalar return root has a different immutable address")
            return references[key], CI.loads_canonical_document(raw_by_id[key], "scalar return")

        request_reference, request = unique(COMPLETION.REQUEST_SCHEMA)
        COMPLETION.validate_request(request)
        COMPLETION.validate_direct_request(request)
        body = request
        mode = _MODES[body["solver_route_profile"]]
        bundle_reference, bundle = unique(COMPLETION.BUNDLE_SCHEMA)
        COMPLETION.validate_bundle(bundle, request)
        returned = bundle
        if returned["execution_outcome"] != "COMPLETED" or returned["resume_frontiers"]:
            raise ScalarBatchRejected("nonterminal return is not a completed batch")
        materializations = returned["materializations"]
        accounting = returned["materialization_accounting"]
        if (accounting["raw_engine_candidates_seen"] != len(materializations) or
                accounting["all_raw_candidate_dispositions_accounted"] is not True):
            raise ScalarBatchRejected("scalar return omitted a raw disposition")
        inputs = [(ref, raw_by_id[ref["artifact_id"]]) for ref in body["input_artifacts"]]
        parent = SCALAR.exact_scalar_input(inputs[0][1], "retained scalar parent")
        if (parent["indexing"] != "scalar@v1" or parent["R"] or
                (mode != "braiding" and parent["F"])):
            raise ScalarBatchRejected("scalar return changed its N-only or N/F parent")
        if mode == "braiding":
            receipt = CI.loads_canonical_document(inputs[1][1], "retained F receipt")
            RECEIPT.validate_scoped(receipt)
            proof = receipt["body"]
            if (receipt["receipt_id"] != inputs[1][0]["artifact_id"] or
                    inputs[1][0]["artifact_schema"] != RECEIPT.SCHEMA or
                    proof["subject"] != inputs[0][0] or proof["outcome"] != "PROVED" or
                    proof["verifier_role"] != "primary_exact" or
                    proof["verification_scope"] != "one_closed_presentation" or
                    proof["proposition_profile"] != "fusion-category-validity@v1"):
                raise ScalarBatchRejected("R return changed its positive exact F receipt")
        expected = [request_reference, bundle_reference, *body["input_artifacts"],
                    *(row["proposal_artifact"] for row in returned["proposals"]),
                    *(row["artifact"] for row in returned["certificate_candidates"]),
                    *returned["auxiliary_artifacts"]]
        declared = {}
        for ref in expected:
            key = ref["artifact_id"]
            if key in declared and declared[key] != ref:
                raise ScalarBatchRejected("scalar return repeats an unequal reference")
            declared[key] = ref
        if declared != references:
            raise ScalarBatchRejected("scalar return differs from its complete retained inventory")
        seen = set()
        for row in returned["proposals"]:
            ref = row["proposal_artifact"]
            raw = raw_by_id[ref["artifact_id"]]
            if ref["artifact_schema"] != body["presentation_profile"] or raw in seen:
                raise ScalarBatchRejected("scalar return changes its profile or counts one spec twice")
            SCALAR.validate_presentation(CI.loads_canonical_document(raw, "retained proposal"), mode, parent)
            seen.add(raw)

        certificates = returned["certificate_candidates"]
        auxiliary = returned["auxiliary_artifacts"]
        if mode in SCALAR.COVERAGE_MODES:
            coverage = returned["coverage"]
            witness_rows = [] if coverage is None else FUSION.witness_reference_rows(coverage)
            witnesses = {
                         name: raw_by_id[FUSION.witness_artifact_id(name, digest)]
                         for name, _, digest in witness_rows}
            SCALAR.validate_family_witnesses(mode, coverage, witnesses)
            witness_refs = [REFERENCE.build(FUSION.witness_artifact_id(name, digest),
                "exact-polynomial-witness@v1", witnesses[name])
                for name, _, digest in witness_rows]
            if sorted(auxiliary, key=lambda ref: ref["artifact_id"]) != sorted(
                    witness_refs, key=lambda ref: ref["artifact_id"]):
                raise ScalarBatchRejected("scalar return changed its complete witness inventory")
            if coverage is not None and materializations:
                if len(certificates) != 1 or certificates[0]["certificate_kind"] != "solution_family_coverage":
                    raise ScalarBatchRejected("scalar return omitted its coverage candidate")
                ref = certificates[0]["artifact"]
                candidate = FUSION.loads_candidate(raw_by_id[ref["artifact_id"]])
                claim = candidate["body"]
                if (ref["artifact_schema"] != FUSION.CANDIDATE_SCHEMA or
                        ref["artifact_id"] != candidate["candidate_id"] or
                        claim["coverage"] != coverage or
                        claim["solver_request"] != request_reference or
                        claim["presentation_profile"] != body["presentation_profile"] or
                        claim["member_proposition_profile"] != body["target_profile"] or
                        claim["solver_route_profile"] != body["solver_route_profile"] or
                        claim["exact_coordinate_domain"] != body["exact_coordinate_domain"] or
                        sorted((row["artifact"] for row in claim["witness_artifacts"]),
                               key=lambda ref: ref["artifact_id"]) != auxiliary or
                        [row["proposal_artifact"] for row in claim["proposal_bindings"]] !=
                        [row["proposal_artifact"] for row in materializations]):
                    raise ScalarBatchRejected("coverage candidate changes the recorded domain or solver order")
            elif certificates:
                raise ScalarBatchRejected("scalar return has an undeclared coverage candidate")
        elif certificates or auxiliary or returned["coverage"] is not None:
            raise ScalarBatchRejected("ordinary scalar return has undeclared set evidence")
        return COMPLETION.MaterializedProposalBatch(raw_by_id[request_reference["artifact_id"]],
            raw_by_id[bundle_reference["artifact_id"]], raw_by_id, references)
    except ScalarBatchRejected:
        raise
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise ScalarBatchRejected("invalid complete scalar return") from exc


def _state(batch, manifest_id):
    return {"batch": batch, "manifest_id": manifest_id,
            "root_reference": batch.bundle_reference}


def _directory(path, *, create=False):
    path = Path(path)
    if create:
        path.mkdir(parents=True, exist_ok=True)
    if path.is_symlink() or not path.is_dir():
        raise ScalarBatchRejected("scalar batch needs an ordinary archive directory")
    return path


def _path(directory, identity, suffix):
    if type(identity) is not str or not identity:
        raise ScalarBatchRejected("scalar archive locator is not an exact identity")
    return directory / (hashlib.sha256(identity.encode("utf-8")).hexdigest() + suffix)


def load_archive_state(directory, manifest_id):
    """Read all original bytes afresh; the locator is the original bundle ID."""
    directory = _directory(directory)
    objects, roots = (_directory(directory / name) for name in ("objects", "roots"))
    raw = FILES.read_regular(_path(roots, manifest_id, ".json"))
    references = CI.loads_exact_json(raw.decode("utf-8"))
    if type(references) is not list or CI.canonical_bytes(references) != raw:
        raise ScalarBatchRejected("scalar archive root is not a canonical reference list")
    batch = reconstruct((ref, FILES.read_regular(_path(objects, ref["artifact_id"], ".bin")))
                        for ref in references)
    if (batch.bundle_reference["artifact_id"] != manifest_id or
            references != [batch.artifact_reference(key) for key in batch.artifact_ids]):
        raise ScalarBatchRejected("scalar archive root differs from its complete original bundle")
    return _state(batch, manifest_id)


def _publish(path, raw, quarantine):
    """Link one whole immutable file; never overwrite an equal address."""
    if path.exists() or path.is_symlink():
        existing = FILES.read_regular(path)
        if existing != raw:
            FILES.raise_identity_collision(quarantine, path.name,
                "scalar archive address has unequal bytes", [("existing", existing), ("incoming", raw)])
        return
    with tempfile.TemporaryDirectory(prefix=".scalar-stage-", dir=path.parent) as temporary:
        staged = Path(temporary) / "bytes"
        FILES.write_bytes_new(staged, raw)
        try:
            os.link(staged, path)
        except FileExistsError:
            existing = FILES.read_regular(path)
            if existing != raw:
                FILES.raise_identity_collision(quarantine, path.name,
                    "concurrent scalar archive address has unequal bytes",
                    [("existing", existing), ("incoming", raw)])


def _observe(assignments, objects):
    for ref, raw in assignments:
        if FILES.read_regular(_path(objects, ref["artifact_id"], ".bin")) != raw:
            raise ScalarBatchRejected("persisted scalar bytes changed during publication")


def archive_batch(batch, directory, quarantine_directory=None):
    """Publish one fully reconstructed return, all payloads first and root last.

    Exact retries reuse bytes, but a completed root with missing or changed
    evidence is corruption, never a repair/resume opportunity. Physical reads
    within this transaction compare to its checked immutable inputs; a later
    public read independently reconstructs the entire batch again.
    """
    if type(batch) is not COMPLETION.MaterializedProposalBatch:
        raise ScalarBatchRejected("archive requires one materialized proposal batch")
    assignments = [(batch.artifact_reference(key), batch.artifact_bytes(key))
                   for key in batch.artifact_ids]
    checked = reconstruct(assignments)
    # The process-local request/bundle must agree with the retained inventory.
    if checked.request != batch.request or checked.bundle != batch.bundle:
        raise ScalarBatchRejected("batch handle differs from its retained documents")
    directory = _directory(directory, create=True)
    objects, roots = (_directory(directory / name, create=True) for name in ("objects", "roots"))
    quarantine = (Path(quarantine_directory) if quarantine_directory is not None else
                  directory.with_name(directory.name + "-quarantine"))
    manifest_id = checked.bundle_reference["artifact_id"]
    root = _path(roots, manifest_id, ".json")
    root_raw = CI.canonical_bytes([ref for ref, _ in assignments])
    existing_root = root.exists() or root.is_symlink()
    if existing_root:
        prior = FILES.read_regular(root)
        if prior != root_raw:
            FILES.raise_identity_collision(quarantine, manifest_id,
                "published scalar root has unequal bytes", [("existing", prior), ("incoming", root_raw)])
    # Inspect every equal address before writing anything. A failed retry
    # under an existing root cannot fill missing evidence or replace bytes.
    for ref, raw in assignments:
        path = _path(objects, ref["artifact_id"], ".bin")
        if path.exists() or path.is_symlink():
            prior = FILES.read_regular(path)
            if prior != raw:
                FILES.raise_identity_collision(quarantine, ref["artifact_id"],
                    "scalar artifact address has unequal bytes", [("existing", prior), ("incoming", raw)])
        elif existing_root:
            FILES.raise_identity_collision(quarantine, ref["artifact_id"],
                "published scalar root has missing evidence",
                [("published-root", root_raw), ("expected-artifact", raw)])
    for ref, raw in assignments:
        _publish(_path(objects, ref["artifact_id"], ".bin"), raw, quarantine)
    FILES.fsync_directory(objects)
    _observe(assignments, objects)
    _publish(root, root_raw, quarantine)
    FILES.fsync_directory(roots)
    FILES.fsync_directory(directory)
    FILES.fsync_directory(directory.parent)
    if FILES.read_regular(root) != root_raw:
        raise ScalarBatchRejected("scalar root changed during publication")
    _observe(assignments, objects)
    return _state(checked, manifest_id)


def selection_ids(proposal_ids):
    """Reject malformed caller selection before any physical archive read."""
    if proposal_ids is None:
        return None
    if (not isinstance(proposal_ids, (list, tuple)) or any(
            not isinstance(key, str) or not key for key in proposal_ids) or
            len(set(proposal_ids)) != len(proposal_ids)):
        raise ScalarBatchRejected("selection is not a list of distinct proposal identities")
    return tuple(sorted(proposal_ids))


def select(batch, proposal_ids=None):
    """Select complete original rows; a subset has no coverage authority."""
    chosen = selection_ids(proposal_ids)
    rows = {row["proposal_artifact"]["artifact_id"]: row
            for row in batch.bundle["proposals"]}
    if chosen is None:
        return tuple(rows.values())
    if not set(chosen).issubset(rows):
        raise ScalarBatchRejected("selection is not a distinct subset of the complete return")
    return tuple(rows[key] for key in chosen)
