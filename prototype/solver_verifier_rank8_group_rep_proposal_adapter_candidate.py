"""Ordinary scalar proposal batches for exact rank-eight group constructions.

This thin adapter deliberately reuses the existing scalar N -> F -> R proposal
and verification protocol.  It replaces only the expensive unknown-coordinate
producer with the source-blind finite-group transport; proposal batches,
artifact origins, parent receipts, C4/C5 verification, and downstream CR-1
closure retain their existing implementations.
"""

from __future__ import annotations

import canonical_identity as CI
import category_l0_rank8_group_rep_proposals_candidate as GROUP
import solver_verifier_contract as CONTRACT
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER


SOURCE_MODE = "source_blind_discovery"
ORIGIN_PREFIX = "rank8-group-representation-transport"
class Rank8GroupRepProposalAdapterRejected(ValueError):
    """The source-blind proposal or ordinary N/F/R parent chain changed."""


def _reject(message):
    raise Rank8GroupRepProposalAdapterRejected(message)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _output(mode, spec, proposal_document):
    body = proposal_document["body"]
    family = body["source_fixture"]["category_family"]
    proposal_id = proposal_document["proposal_id"]
    return {
        "schema": ADAPTER.CATEGORY_OUTPUT_SCHEMA,
        "authority": ADAPTER._OUTPUT_AUTHORITY,
        "mode": mode,
        "execution_outcome": "COMPLETED",
        "detail": (
            "one exact finite-group representation transport returned "
            "an unverified %s presentation; proposal_id=%s" %
            (mode, proposal_id)),
        "raw_engine_candidates_seen": 1,
        "complete_presentations": [{
            "origin_id": "%s/%s/%s/%s" % (
                ORIGIN_PREFIX, family, mode, proposal_id),
            "spec": _copy_exact(spec),
        }],
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "empty_locus_authority": False,
        "exact_equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def _full_proposal(n_raw):
    proposal_document = GROUP.build_proposal(n_raw)
    GROUP.validate_proposal(proposal_document, input_raw=n_raw)
    spec = proposal_document["body"]["proposal"]["spec"]
    if not spec["F"] or not spec["R"]:
        _reject("group representation transport did not return complete F/R")
    return proposal_document, spec


def propose_scalar_fusion(
        n_reference, n_raw, *, environment=None, source_mode=SOURCE_MODE):
    """Return one ordinary, unverified scalar F proposal batch."""
    if source_mode != SOURCE_MODE:
        _reject("rank-eight group proposal source mode changed")
    try:
        prepared = ADAPTER._prepare_scalar_fusion_children(
            n_reference, n_raw, environment=environment,
            source_mode=source_mode)
        proposal_document, full_spec = _full_proposal(n_raw)
        fusion_spec = _copy_exact(full_spec)
        fusion_spec["R"] = {}
        output = _output("fusion", fusion_spec, proposal_document)
        return ADAPTER._complete_scalar_category_children(prepared, output)
    except (TypeError, ValueError, KeyError) as exc:
        if isinstance(exc, Rank8GroupRepProposalAdapterRejected):
            raise
        raise Rank8GroupRepProposalAdapterRejected(
            "rank-eight group fusion proposal could not be adapted") from exc


def propose_scalar_braiding(
        parent_execution, *, environment=None, source_mode=SOURCE_MODE):
    """Return one ordinary, parent-bound unverified scalar R proposal batch."""
    if source_mode != SOURCE_MODE:
        _reject("rank-eight group proposal source mode changed")
    try:
        prepared = ADAPTER._prepare_scalar_braiding_children(
            parent_execution, environment=environment,
            source_mode=source_mode)
        parent = prepared["input_document"]
        n_only = _copy_exact(parent)
        n_only["F"] = {}
        n_only["R"] = {}
        n_raw = CI.canonical_bytes(n_only)
        proposal_document, full_spec = _full_proposal(n_raw)
        if (
                full_spec["N"] != parent["N"] or
                full_spec["F"] != parent["F"] or
                full_spec["ring"] != parent["ring"] or
                full_spec["cat"] != parent["cat"]):
            _reject("group representation R proposal changed its proved F parent")
        output = _output("braiding", full_spec, proposal_document)
        return ADAPTER._complete_scalar_category_children(prepared, output)
    except (TypeError, ValueError, KeyError) as exc:
        if isinstance(exc, Rank8GroupRepProposalAdapterRejected):
            raise
        raise Rank8GroupRepProposalAdapterRejected(
            "rank-eight group braiding proposal could not be adapted") from exc


def proposal_reference(batch):
    """Return the single exact proposal reference from an ordinary batch."""
    if not isinstance(batch, ADAPTER.ResolvedProposalBatch):
        _reject("rank-eight group adapter did not receive a resolved batch")
    if len(batch.proposal_ids) != 1:
        _reject("rank-eight group adapter batch is not a singleton")
    proposal_id = batch.proposal_ids[0]
    reference, raw = batch.proposal(proposal_id)
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if reference != expected:
        _reject("rank-eight group adapter proposal reference changed")
    return proposal_id, reference, raw
