"""Retain one complete scalar return, without a second proposal protocol.

The existing completion bundle and all its exact input, output, origin and
witness bytes are roots of the existing objects-first closure publisher.
Reopening reconstructs the batch with the same completion boundary and compares
the complete inventory. This establishes retention, not mathematical validity,
coverage, causal provenance or identity. No solver or verifier runs here.
"""

import functools

import closed_artifact_closure as CLOSURE
from autotqft.completion import contract as COMPLETION, scalar as SCALAR
from autotqft.evidence import exact_json as CI
from autotqft.verification import receipt as RECEIPT
from autotqft.verification.scalar_coverage import FUSION


class ScalarBatchRejected(ValueError):
    """The complete recorded scalar return cannot be reconstructed exactly."""


_MODES = {
    "scalar-pentagon-normal-return-batch@v1": "fusion",
    "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1": "fusion_atlas",
    "scalar-hexagon-normal-return-batch@v1": "braiding",
    "scalar-hexagon-enumeration-normal-return-batch@v1": "braiding",
}
_SCHEMAS = (
    COMPLETION.REQUEST_SCHEMA, COMPLETION.BUNDLE_SCHEMA, SCALAR.ORIGIN_SCHEMA,
    SCALAR.CATEGORY_OUTPUT_SCHEMA, SCALAR.CATEGORY_ATLAS_OUTPUT_SCHEMA,
    RECEIPT.SCHEMA, FUSION.CANDIDATE_SCHEMA, "exact-polynomial-witness@v1",
    "complete-exact-n-presentation@v1", SCALAR.FUSION_PRESENTATION_PROFILE,
    SCALAR.BRAIDED_PRESENTATION_PROFILE,
)


def load_bundle_snapshot(raw):
    """Read a canonical snapshot; its enclosing join must bind its request."""
    value = CI.loads_canonical_document(raw, "scalar proposal bundle snapshot")
    if value.get("schema") != COMPLETION.BUNDLE_SCHEMA:
        raise ScalarBatchRejected("scalar snapshot is not a completion bundle")
    return value


@functools.lru_cache(maxsize=1)
def registry():
    # Every artifact is an explicit root. Semantic completeness is established
    # by reconstruction below, not by another index/envelope schema.
    return CLOSURE.compile_candidate_profile_registry([
        CLOSURE.ArtifactProfile(
            artifact_schema=schema, media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile="scalar-return-reconstruction@v1",
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=functools.partial(CI.loads_canonical_document,
                                        label="scalar batch artifact"),
            dependency_extractor=lambda _document: ())
        for schema in _SCHEMAS])


def reconstruct(assignments):
    """Check one full return with the shared assembler, including empty batches."""
    try:
        references, raw_by_id = {}, {}
        for reference, raw in assignments:
            key = reference["artifact_id"]
            if key in raw_by_id:
                raise ScalarBatchRejected("scalar return repeats an artifact")
            COMPLETION.validate_artifact_bytes(reference, raw, "retained scalar artifact")
            references[key], raw_by_id[key] = reference, raw

        def unique(schema):
            keys = [key for key, ref in references.items() if ref["artifact_schema"] == schema]
            if len(keys) != 1:
                raise ScalarBatchRejected("scalar return lacks one unique " + schema)
            return CI.loads_canonical_document(raw_by_id[keys[0]], "scalar return")

        request = unique(COMPLETION.REQUEST_SCHEMA)
        COMPLETION.validate_request(request)
        COMPLETION.validate_direct_request(request)
        body = request["body"]
        mode = _MODES[body["solver_route_profile"]]
        bundle = unique(COMPLETION.BUNDLE_SCHEMA)
        COMPLETION.validate_bundle(bundle, request)
        if bundle["body"]["execution_outcome"] != "COMPLETED":
            raise ScalarBatchRejected("nonterminal return is not a completed batch")
        inputs = [(ref, raw_by_id[ref["artifact_id"]]) for ref in body["input_artifacts"]]
        parent = SCALAR.exact_scalar_input(inputs[0][1], "retained scalar parent")
        if (parent["indexing"] != "scalar@v1" or parent["R"] or
                (mode != "braiding" and parent["F"])):
            raise ScalarBatchRejected("scalar return changed its N-only or N/F parent")
        if mode == "braiding":
            receipt = CI.loads_canonical_document(inputs[1][1], "retained F receipt")
            RECEIPT.validate_scoped(receipt)
            proof = receipt["body"]
            if (RECEIPT.document_reference(receipt) != inputs[1][0] or
                    proof["subject"] != inputs[0][0] or proof["outcome"] != "PROVED" or
                    proof["verifier_role"] != "primary_exact" or
                    proof["verification_scope"] != "one_closed_presentation" or
                    proof["proposition_profile"] != "fusion-category-validity@v1"):
                raise ScalarBatchRejected("R return changed its positive exact F receipt")
        output = unique(SCALAR.CATEGORY_ATLAS_OUTPUT_SCHEMA if mode == "fusion_atlas"
                        else SCALAR.CATEGORY_OUTPUT_SCHEMA)
        witnesses = None
        if mode == "fusion_atlas":
            witnesses = {name: raw_by_id[FUSION.witness_artifact_id(name, digest)]
                         for name, _, digest in FUSION.witness_reference_rows(
                             output["coverage_candidate_payload"])}
        batch = SCALAR.complete_scalar_return({
            "mode": mode, "request": request, "input_document": parent,
            "driver_input_raw": inputs[0][1], "environment": {},
            "retained_input_bytes": inputs,
        }, output, witnesses)
        if (set(raw_by_id) != set(batch.artifact_ids) or any(
                raw_by_id[key] != batch.artifact_bytes(key) or
                references[key] != batch.artifact_reference(key)
                for key in batch.artifact_ids)):
            raise ScalarBatchRejected("retained scalar return differs from its complete reconstruction")
        return batch
    except ScalarBatchRejected:
        raise
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise ScalarBatchRejected("invalid complete scalar return") from exc


def _state(batch, manifest_id):
    return {"batch": batch, "manifest_id": manifest_id,
            "root_reference": batch.artifact_reference(batch.bundle["bundle_id"])}


def state_from_closure(loaded):
    """Reconstruct all explicit roots; reject aliases, additions and omissions."""
    batch = reconstruct((loaded.artifact_reference(key), loaded.artifact_bytes(key))
                        for key in loaded.root_ids)
    expected = {*batch.artifact_ids, registry().reference["artifact_id"]}
    if set(loaded.artifact_ids) != expected:
        raise ScalarBatchRejected("scalar archive contains unaccounted artifacts")
    return _state(batch, loaded.manifest_id)


def load_archive_state(directory, manifest_id):
    return state_from_closure(CLOSURE.load_archive(directory, manifest_id, registry()))


def archive_batch(batch, directory, quarantine_directory=None):
    if type(batch) is not COMPLETION.MaterializedProposalBatch:
        raise ScalarBatchRejected("archive requires one materialized proposal batch")
    assignments = [(batch.artifact_reference(key), batch.artifact_bytes(key))
                   for key in batch.artifact_ids]
    checked = reconstruct(assignments)
    # The process-local request/bundle must agree with the retained inventory.
    if checked.request != batch.request or checked.bundle != batch.bundle:
        raise ScalarBatchRejected("batch handle differs from its retained documents")
    result, _loaded = CLOSURE.publish_archive(
        [ref for ref, _ in assignments], assignments, registry(), directory,
        quarantine_directory=quarantine_directory)
    return _state(checked, result["manifest_id"])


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
            for row in batch.bundle["body"]["proposals"]}
    if chosen is None:
        return tuple(rows.values())
    if not set(chosen).issubset(rows):
        raise ScalarBatchRejected("selection is not a distinct subset of the complete return")
    return tuple(rows[key] for key in chosen)
