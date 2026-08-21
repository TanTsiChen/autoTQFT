#!/usr/bin/env python3
"""Claim-neutral orchestration for finite source-blind multi-N cohorts.

This module owns no manifest, schema, identity domain, authority, persistence,
or rank.  A rank-specific runner supplies exact proposal/verification
callpoints, canonical copying, survivor locators, exception types, and all
claim-bearing document construction.  The core only preserves the shared
execution invariants:

* one globally ordered F/R request stream over every cohort record;
* every normal-return batch is summarized, every proved F opens R, and every
  proved R occurrence is retained in order;
* topology distinguishes verifier invocations from nonempty transports; and
* after a caller-controlled freeze/reopen, one atomic SP2 batch evaluates
  every retained occurrence without mathematical-identity deduplication.

No source database, reference scope, timeout, memory limit, result cap, or
scientific verdict exists in this layer.
"""

from __future__ import annotations

import copy
from typing import Any, Callable


class BoundedMultiNCoreRejected(ValueError):
    """A shared orchestration invariant or exact batch shape was violated."""


class BoundedMultiNCoreUnavailable(RuntimeError):
    """A required normal-return producer or exact batch runtime was absent."""


class BoundedMultiNCoreDisagreement(RuntimeError):
    """Completed exact identity components disagreed."""


class BoundedMultiNCoreTopologyUnavailable(BoundedMultiNCoreUnavailable):
    """Observed persistent topology differed without creating a verdict."""

    def __init__(self, diagnostic: dict[str, Any]):
        self._diagnostic = copy.deepcopy(diagnostic)
        super().__init__("bounded multi-N persistent topology mismatch")

    @property
    def diagnostic(self) -> dict[str, Any]:
        return copy.deepcopy(self._diagnostic)


def execute_search_phase(
        cohort: dict[str, Any], *, base_directory: str,
        environment: dict[str, str], proposer: Any, verifier: Any,
        supervise_fusion: Callable[..., Any],
        supervise_braiding: Callable[..., Any],
        summarize: Callable[..., Any], attempt_namespace: str,
        canonical_bytes: Callable[[Any], bytes],
        sha256: Callable[[bytes], str], copy_exact: Callable[[Any], Any],
        survivor_locator: Callable[..., dict[str, Any]],
        nonterminal_exception_types: tuple[type[BaseException], ...],
        unavailable_fusion_message: str,
        unavailable_braiding_message: str):
    """Execute one complete ordered F/R pass without owning its claim type."""
    if type(attempt_namespace) is not str or not attempt_namespace:
        raise BoundedMultiNCoreRejected(
            "bounded search attempt namespace is absent")
    if (
            type(nonterminal_exception_types) is not tuple or
            not nonterminal_exception_types or
            any(not isinstance(exc, type) or
                not issubclass(exc, BaseException)
                for exc in nonterminal_exception_types)):
        raise BoundedMultiNCoreRejected(
            "bounded search nonterminal exception profile is malformed")
    try:
        rings = cohort["rings"]
    except (KeyError, TypeError) as exc:
        raise BoundedMultiNCoreRejected(
            "bounded search cohort is malformed") from exc
    if type(rings) is not list:
        raise BoundedMultiNCoreRejected(
            "bounded search cohort ring order is malformed")

    ring_runs = []
    live_survivors = []
    for ring in rings:
        try:
            input_raw = canonical_bytes(ring["input_spec"])
            ordinal = proposer.next_request_ordinal
            nonce_root = sha256(input_raw)[:20]
            ring_id = ring["ring_id"]
            input_reference = ring["input_reference"]
        except (KeyError, TypeError, ValueError) as exc:
            raise BoundedMultiNCoreRejected(
                "bounded search ring input is malformed") from exc
        try:
            fusion = supervise_fusion(
                input_reference, input_raw,
                base_directory=base_directory,
                attempt_nonce=("%s-%s-f-%s" %
                               (attempt_namespace, ring_id.lower(),
                                nonce_root)),
                invocation_ordinal=ordinal, environment=environment,
                source_mode="source_blind_discovery",
                proposal_session=proposer)
        except nonterminal_exception_types as exc:
            raise BoundedMultiNCoreUnavailable(
                unavailable_fusion_message) from exc
        fusion_verifications = tuple(fusion.verify_many(
            environment=environment, verifier_session=verifier))
        _fusion_raws, fusion_summary = summarize(
            fusion, fusion_verifications, "fusion")
        braiding_attempts = []
        for parent_ordinal, parent in enumerate(fusion_verifications, 1):
            try:
                parent_row = fusion_summary["verification_rows"][
                    parent_ordinal - 1]
                outcome = parent.receipt["body"]["outcome"]
            except (AttributeError, KeyError, IndexError, TypeError) as exc:
                raise BoundedMultiNCoreRejected(
                    "bounded search F verification summary is malformed") \
                    from exc
            if outcome != "PROVED":
                continue
            request_ordinal = proposer.next_request_ordinal
            try:
                braided = supervise_braiding(
                    parent, base_directory=base_directory,
                    attempt_nonce=("%s-%s-r-%06d-%s" %
                                   (attempt_namespace, ring_id.lower(),
                                    parent_ordinal, nonce_root)),
                    invocation_ordinal=request_ordinal,
                    environment=environment,
                    source_mode="source_blind_discovery",
                    proposal_session=proposer)
            except nonterminal_exception_types as exc:
                raise BoundedMultiNCoreUnavailable(
                    unavailable_braiding_message) from exc
            braided_verifications = tuple(braided.verify_many(
                parent_verification=parent, environment=environment,
                verifier_session=verifier))
            _child_raws, child_summary = summarize(
                braided, braided_verifications, "braiding")
            try:
                row = {
                    "request_ordinal": request_ordinal,
                    "parent_verification_ordinal": parent_ordinal,
                    "parent_proposal_reference": copy_exact(
                        parent_row["proposal_reference"]),
                    "parent_receipt_id": parent_row["receipt"]["receipt_id"],
                    "status": "COMPLETED",
                    "attempt": child_summary,
                    "nonterminal_attempt": None,
                }
            except (KeyError, TypeError, ValueError) as exc:
                raise BoundedMultiNCoreRejected(
                    "bounded search F parent reference is malformed") from exc
            braiding_attempts.append(row)
            braiding_ordinal = len(braiding_attempts)
            try:
                child_rows = child_summary["verification_rows"]
            except (KeyError, TypeError) as exc:
                raise BoundedMultiNCoreRejected(
                    "bounded search R verification summary is malformed") \
                    from exc
            if len(child_rows) != len(braided_verifications):
                raise BoundedMultiNCoreRejected(
                    "bounded search R verification accounting changed")
            for child_ordinal, (child, child_row) in enumerate(zip(
                    braided_verifications, child_rows), 1):
                try:
                    child_outcome = child_row["receipt"]["body"]["outcome"]
                except (KeyError, TypeError) as exc:
                    raise BoundedMultiNCoreRejected(
                        "bounded search R receipt is malformed") from exc
                if child_outcome != "PROVED":
                    continue
                locator = survivor_locator(
                    ring, parent_ordinal, braiding_ordinal, child_ordinal,
                    parent_row, child_row, len(live_survivors) + 1)
                live_survivors.append((locator, parent, child))
        ring_runs.append({
            "cohort_ordinal": ring["cohort_ordinal"],
            "ring_id": ring_id,
            "fusion_request_ordinal": ordinal,
            "fusion_attempt": fusion_summary,
            "braiding_attempts": braiding_attempts,
        })
    return ring_runs, live_survivors


def verification_invocation_profile(
        ring_runs: list[dict[str, Any]]) -> dict[str, int]:
    """Count every verify invocation separately from worker transports."""
    try:
        fusion_summaries = [run["fusion_attempt"] for run in ring_runs]
        braided_summaries = [
            row["attempt"]
            for run in ring_runs for row in run["braiding_attempts"]]
        for summary in fusion_summaries + braided_summaries:
            proposal_ids = summary["proposal_ids"]
            verification_rows = summary["verification_rows"]
            if (
                    type(proposal_ids) is not list or
                    type(verification_rows) is not list or
                    len(proposal_ids) != len(verification_rows) or
                    summary["all_archived_proposals_locally_verified"]
                    is not True):
                raise BoundedMultiNCoreUnavailable(
                    "verification invocation summary is incomplete")
    except BoundedMultiNCoreUnavailable:
        raise
    except (KeyError, TypeError) as exc:
        raise BoundedMultiNCoreUnavailable(
            "verification invocation summary is incomplete") from exc
    return {
        "primary_verification_invocation_count": len(fusion_summaries),
        "braided_child_verification_invocation_count": len(braided_summaries),
        "primary_empty_verification_invocation_count": sum(
            not summary["proposal_ids"] for summary in fusion_summaries),
        "braided_child_empty_verification_invocation_count": sum(
            not summary["proposal_ids"] for summary in braided_summaries),
    }


def topology_observation(
        proposer_telemetry: dict[str, Any],
        verifier_telemetry: dict[str, Any],
        ring_runs: list[dict[str, Any]], *, diagnostic_schema: str):
    """Require one persistent pair and exact invocation/transport accounting."""
    invocation_profile = verification_invocation_profile(ring_runs)
    try:
        observation = {
            "persistent_proposer_session_count": 1,
            "persistent_verifier_session_count": 1,
            "proposer_worker_process_started_count":
                proposer_telemetry["worker_process_started_count"],
            "proposer_worker_restart_count":
                proposer_telemetry["worker_restart_count"],
            "proposer_worker_poison_count":
                proposer_telemetry["worker_poison_count"],
            "global_request_count": proposer_telemetry["request_count"],
            "fusion_request_count": proposer_telemetry["fusion_request_count"],
            "braiding_request_count":
                proposer_telemetry["braiding_request_count"],
            "verifier_worker_process_started_count":
                verifier_telemetry["worker_process_started_count"],
            "verifier_worker_restart_count":
                verifier_telemetry["worker_restart_count"],
            "verifier_worker_poison_count":
                verifier_telemetry["worker_poison_count"],
            "primary_verification_batch_count":
                verifier_telemetry["primary_batch_count"],
            "braided_child_verification_batch_count":
                verifier_telemetry["braided_child_batch_count"],
            **invocation_profile,
        }
    except (KeyError, TypeError) as exc:
        raise BoundedMultiNCoreUnavailable(
            "persistent campaign topology telemetry is incomplete") from exc
    expected = {
        "persistent_proposer_session_count": 1,
        "persistent_verifier_session_count": 1,
        "proposer_worker_process_started_count": 1,
        "proposer_worker_restart_count": 0,
        "proposer_worker_poison_count": 0,
        "global_request_count": (
            invocation_profile["primary_verification_invocation_count"] +
            invocation_profile["braided_child_verification_invocation_count"]),
        "fusion_request_count":
            invocation_profile["primary_verification_invocation_count"],
        "braiding_request_count":
            invocation_profile["braided_child_verification_invocation_count"],
        "verifier_worker_process_started_count": 1,
        "verifier_worker_restart_count": 0,
        "verifier_worker_poison_count": 0,
        "primary_verification_batch_count": (
            invocation_profile["primary_verification_invocation_count"] -
            invocation_profile["primary_empty_verification_invocation_count"]),
        "braided_child_verification_batch_count": (
            invocation_profile["braided_child_verification_invocation_count"] -
            invocation_profile[
                "braided_child_empty_verification_invocation_count"]),
        **invocation_profile,
    }
    if observation != expected:
        raise BoundedMultiNCoreTopologyUnavailable({
            "schema": diagnostic_schema,
            "actual": observation,
            "expected": expected,
            "scientific_authority": False,
            "verdict_authority": False,
            "persistent_artifact_authority": False,
        })
    return observation


def identity_occurrence_ids(
        locators: list[dict[str, Any]], *,
        occurrence_id_prefix: str) -> list[str]:
    if type(occurrence_id_prefix) is not str or not occurrence_id_prefix:
        raise BoundedMultiNCoreRejected(
            "survivor occurrence-ID prefix is absent")
    try:
        ordinals = [row["survivor_ordinal"] for row in locators]
    except (KeyError, TypeError) as exc:
        raise BoundedMultiNCoreRejected(
            "frozen survivor locators are malformed") from exc
    if ordinals != list(range(1, len(locators) + 1)):
        raise BoundedMultiNCoreRejected(
            "frozen survivor occurrence order or multiplicity changed")
    return [
        "%s%04d" % (occurrence_id_prefix, ordinal) for ordinal in ordinals]


def execute_identity_batch_phase(
        frozen_validity: dict[str, Any], live_survivors: list[tuple[Any, ...]],
        *, environment: dict[str, str], resolve_batch: Callable[..., Any],
        validate_immediate_batch: Callable[[Any], dict[str, Any]],
        validate_join: Callable[..., Any], occurrence_id_prefix: str,
        copy_exact: Callable[[Any], Any],
        unavailable_exception_types: tuple[type[BaseException], ...],
        disagreement_exception_types: tuple[type[BaseException], ...],
        rejected_exception_types: tuple[type[BaseException], ...]):
    """Evaluate all frozen occurrences in one atomic exact SP2 batch."""
    try:
        locators = frozen_validity["body"]["survivor_locators"]
    except (KeyError, TypeError) as exc:
        raise BoundedMultiNCoreRejected(
            "frozen survivor locators are malformed") from exc
    if [row[0] for row in live_survivors] != locators:
        raise BoundedMultiNCoreRejected(
            "live survivor capabilities differ from the frozen occurrences")
    occurrence_ids = identity_occurrence_ids(
        locators, occurrence_id_prefix=occurrence_id_prefix)
    occurrences = [
        {
            "occurrence_id": occurrence_id,
            "fusion_verification": fusion,
            "braided_verification": braided,
        }
        for occurrence_id, (_locator, fusion, braided) in zip(
            occurrence_ids, live_survivors)
    ]
    try:
        handle = resolve_batch(occurrences, environment=environment)
        batch_document = validate_immediate_batch(handle)
    except unavailable_exception_types as exc:
        raise BoundedMultiNCoreUnavailable(
            "SP2 identity batch runtime is unavailable") from exc
    except disagreement_exception_types as exc:
        raise BoundedMultiNCoreDisagreement(
            "exact SP2 batch components disagree") from exc
    except rejected_exception_types as exc:
        raise BoundedMultiNCoreRejected(
            "survivors cannot enter the SP2 batch") from exc

    try:
        body = batch_document["body"]
        rows = body["occurrence_results"]
        if (
                body["occurrence_ids"] != occurrence_ids or
                [row["occurrence_id"] for row in rows] != occurrence_ids or
                body["occurrence_count"] != len(occurrence_ids) or
                len(rows) != len(occurrence_ids) or
                body["kernel_process_launch_count"] !=
                    (1 if occurrence_ids else 0) or
                body["braided_identity_evaluation_count"] !=
                    len(occurrence_ids) or
                body["c4_execution_count"] != 0 or
                body["c5_execution_count"] != 0 or
                body["all_occurrences_reopened_before_kernel_launch"] is not
                    True or
                body["all_occurrences_evaluated"] is not True or
                body["occurrence_order_preserved"] is not True or
                body["mathematical_identity_deduplication_used"] is not False or
                body["atomic_full_batch_result"] is not True):
            raise BoundedMultiNCoreRejected(
                "SP2 batch lost occurrence order, multiplicity, or topology")
        identities = [copy_exact(row["result"]) for row in rows]
    except BoundedMultiNCoreRejected:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise BoundedMultiNCoreRejected(
            "SP2 batch result is malformed") from exc

    for locator, identity in zip(locators, identities):
        validate_join(
            identity, locator, frozen_validity["body"]["cohort"],
            frozen_validity["body"]["ring_runs"])
    return identities
