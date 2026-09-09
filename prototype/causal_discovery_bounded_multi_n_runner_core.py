#!/usr/bin/env python3
"""One executor for the frozen rank-one/two, rank-three and rank-four cohorts.

The phase functions preserve complete ordered F/R verification and one atomic
occurrence-preserving SP2 batch. BoundedCohortRunner selects only the existing
three-, four- or ten-record cohort and its existing data contract; it adds no new
scheduler, search cap, backend, checkpoint format, or scientific authority.
Persisted results reopen their exact archives and Python identity evidence.
This claim-scoped executor does not own the live finite-symmetry search route.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import os
from pathlib import Path, PurePosixPath
import shutil
import sys
from typing import Any, Callable

import jsonschema

import canonical_identity as CI
import category_l0_canon as L0_CANON
import causal_discovery_braided_identity as IDENTITY_JOIN
import causal_discovery_braided_positive as BRAIDED
import db_schema as DBS
import discovery_campaign as DISCOVERY_CAMPAIGN
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_proposal_campaign as PROPOSER_CAMPAIGN
import solver_verifier_causal_survivor_identity as SURVIVOR
import solver_verifier_local_verification_campaign as LOCAL_CAMPAIGN
import solver_verifier_proposal_adapters as PROPOSAL_ADAPTER
import causal_discovery_bounded_scientific_projection as PROJECTION
import solver_verifier_contract as CONTRACT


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


ATTEMPT_DIRECTORY = BRAIDED.ATTEMPT_DIRECTORY
EXTERNAL_DATABASE_IDS = ("ANYONWIKI", "GANNON_HOEHN_YAMAUCHI", "FINITE_KAC_V2")
_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
_FROZEN_REPOSITORY_ROOT = os.path.realpath(REPO)

_FALSE_AUTHORITIES = (
    "solution_family_exhaustion_authority",
    "candidate_search_completeness_authority",
    "global_equivalence_quotient_authority",
    "own_canon_reference_authority",
    "three_database_comparison_authority",
    "novelty_authority", "admission_authority", "release_authority",
    "current_view_authority", "writer_authority", "product_authority",
    "census_authority", "genesis_authority",
)
_IMMEDIATE_VALIDATION_TOKEN = object()
_NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN = object()

# These are captured once from the imported production modules.  Public
# ``run`` checks both the owning-module attributes and the internal successor
# callpoints before it creates an output directory.  Tests that need fakes use
# the separately named, token-gated nonproduction phase seams below.
_PRODUCTION_PROPOSER_SESSION = (
    PROPOSER_CAMPAIGN.CausalProposalCampaignSession)
_PRODUCTION_VERIFIER_SESSION = (
    LOCAL_CAMPAIGN.LocalVerificationCampaignSession)
_PRODUCTION_SUPERVISE_FUSION = ATTEMPT.supervise_scalar_fusion
_PRODUCTION_SUPERVISE_BRAIDING = ATTEMPT.supervise_scalar_braiding
_PRODUCTION_ATTEMPT_SUMMARY = ATTEMPT.summarize_verified_attempt
_PRODUCTION_RESOLVE_IDENTITY_BATCH = (
    SURVIVOR.resolve_braided_survivor_identity_batch)
_PRODUCTION_VALIDATE_IMMEDIATE_IDENTITY_BATCH = (
    SURVIVOR.validate_immediate_batch_result)
_G2_DEVELOPMENT_RESOLVE_SINGLETON_IDENTITY = (
    SURVIVOR.resolve_braided_survivor_identity)
_G2_DEVELOPMENT_VALIDATE_IMMEDIATE_SINGLETON_IDENTITY = (
    SURVIVOR.validate_immediate_result)
_PRODUCTION_VALIDATE_ATTEMPT_SUMMARY = BRAIDED._validate_attempt_summary
_PRODUCTION_VALIDATE_PARENT_JOIN = BRAIDED._validate_parent_join
_PRODUCTION_REOPEN_ATTEMPT_SUMMARY = ATTEMPT.reopen_recorded_verifications
_PRODUCTION_EXPECTED_ARCHIVE_BINDING = (
    IDENTITY_JOIN._expected_archive_binding)
_PRODUCTION_VALIDATE_IDENTITY_DOCUMENT = SURVIVOR._validate_document
_PRODUCTION_GUARD_OUTPUT_DIRECTORY = BRAIDED._guard_output_directory
_PRODUCTION_LOAD_L0_CANON = L0_CANON.load_canon
_PRODUCTION_SCRUB_ENVIRONMENT = PROPOSAL_ADAPTER._scrubbed_environment
_PRODUCTION_VALIDATE_SCALAR_SPEC = DBS.validate_scalar_spec


class BoundedCohortRejected(ValueError):
    """The frozen cohort, execution, join, or authority is malformed."""


class BoundedCohortUnavailable(RuntimeError):
    """A required exact producer, verifier, archive, or identity is absent."""


class BoundedCohortDisagreement(RuntimeError):
    """Completed exact identity components disagree."""


class BoundedCohortTopologyUnavailable(BoundedCohortUnavailable):
    """An operational mismatch has no scientific verdict authority."""

    def __init__(self, diagnostic):
        self._diagnostic = _copy_exact(diagnostic)
        super().__init__("bounded cohort topology mismatch")

    @property
    def diagnostic(self):
        return _copy_exact(self._diagnostic)


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()

def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise BoundedCohortRejected(
            "bounded cohort value is not exact JSON") from exc

def _canonical_bytes(value: Any) -> bytes:
    return CI.canonical_bytes(value)


class BoundedCohortRunner:
    """Execute one of the three existing complete frozen cohort contracts."""

    def __init__(self, rank):
        if type(rank) is not int or rank not in (2, 3, 4):
            raise BoundedCohortRejected("only frozen low-rank, rank-three and rank-four cohorts are supported")
        self.rank = rank
        if rank == 2:
            self.cohort_ids = ("R1_001", "R2_001", "R2_002")
            self.validity_schema = "causal-discovery-bounded-rank2-pilot-validity-freeze@v1-candidate"
            self.result_schema = "causal-discovery-bounded-rank2-pilot-result@v1-candidate"
            self.validity_file = "causal_discovery_bounded_rank2_pilot_validity_freeze.json"
            self.result_file = "causal_discovery_bounded_rank2_pilot_result.json"
            self.schema_path = os.path.join(_HERE, "schemas",
                "causal_discovery_bounded_rank2_pilot_v1_candidate.schema.json")
            self.validity_authority = (
                "released_l0_rank1_rank2_source_blind_exact_f_r_occurrence_validity_"
                "freeze_no_identity_no_reference_no_admission")
            self.result_authority = (
                "post_freeze_exact_sp2_identity_occurrences_no_reference_comparison_"
                "no_admission_no_release_no_product")
            return
        self.record_count, self.n_row_count, manifest_digest = {
            3: (4, 44, "26b0d2d9b99d3586fc93259fe6b480547bd25fa8f297b8d831249d8a19d72b03"),
            4: (10, 214, "7b8b685e402f64052d47c025fe2b6a222e84681cf8df124b0824ee1b57d3d2b2"),
        }[rank]
        self.cohort_ids = tuple(f"R{rank}_{ordinal:03d}"
                                for ordinal in range(1, self.record_count + 1))
        self.manifest_schema = f"causal-discovery-bounded-rank{rank}-manifest@v1-candidate"
        self.manifest_prefix = f"causal-discovery-bounded-rank{rank}-manifest-sha256:"
        self.frozen_manifest_id = self.manifest_prefix + manifest_digest
        self.manifest_path = Path(_HERE, "campaigns",
            f"causal_discovery_bounded_rank{rank}_manifest_v1.json")
        self.manifest_schema_path = Path(_HERE, "schemas",
            f"causal_discovery_bounded_rank{rank}_manifest_v1_candidate.schema.json")
        self.validity_schema = (
            f"causal-discovery-bounded-rank{rank}-validity-freeze@v1-candidate")
        self.result_schema = f"causal-discovery-bounded-rank{rank}-result@v1-candidate"
        self.validity_file = f"causal_discovery_bounded_rank{rank}_validity_freeze.json"
        self.result_file = f"causal_discovery_bounded_rank{rank}_result.json"
        self.schema_path = os.path.join(
            _HERE, "schemas", f"causal_discovery_bounded_rank{rank}_runner_v1_candidate.schema.json")
        self.validity_authority = (
            f"complete_released_l0_rank{rank}_source_blind_exact_f_r_occurrence_validity_"
            "freeze_no_identity_reference_novelty_or_admission")
        self.result_authority = (
            f"rank{rank}_post_freeze_atomic_batch_sp2_identity_occurrences_no_own_canon_"
            "three_database_novelty_admission_release_or_product")

    def _require_repository(self, repo=REPO, _expected_root=_FROZEN_REPOSITORY_ROOT):
        """Bind imported code, the selected contract, and all inputs to one root."""
        try:
            root = os.path.realpath(os.fspath(repo))
            prototype = os.path.join(_expected_root, "prototype")
            actual = tuple(os.path.realpath(path) for path in (
                __file__, PROJECTION.__file__, self.schema_path))
            expected = tuple(os.path.join(prototype, path) for path in (
                "causal_discovery_bounded_multi_n_runner_core.py",
                "causal_discovery_bounded_scientific_projection.py",
                "schemas/causal_discovery_bounded_rank2_pilot_v1_candidate.schema.json"
                if self.rank == 2 else
                f"schemas/causal_discovery_bounded_rank{self.rank}_runner_v1_candidate.schema.json"))
        except (AttributeError, TypeError, ValueError) as exc:
            raise BoundedCohortRejected("bounded cohort repository binding is malformed") from exc
        if (root != _expected_root or
                os.path.realpath(REPO) != _expected_root or
                actual != expected or os.path.realpath(_HERE) != prototype):
            raise BoundedCohortRejected("bounded cohort modules do not share the repository")
        return root

    def _require_production_callpoints(self):
        _check_callpoints(self)

    def _require_julia_project(self, environment, repo: str) -> str:
        """Bind the Julia executable/project before creating an output root."""
        root = self._require_repository(repo)
        expected = os.path.realpath(os.path.join(root, "prototype", "jl"))
        try:
            configured_julia = environment["JULIA_BIN"].strip()
            configured = environment["JULIA_VERIFY_PROJECT"]
            actual = os.path.realpath(os.fspath(configured))
            resolved_julia = shutil.which(
                configured_julia, path=environment.get("PATH"))
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} Julia runtime is absent or malformed") from exc
        if (
                not configured_julia or resolved_julia is None or
                not os.access(resolved_julia, os.X_OK) or
                actual != expected or not os.path.isdir(expected)):
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} Julia runtime is not executable or does not use "
                "the repository project")
        return expected

    def _schema_validator(self) -> jsonschema.Draft202012Validator:
        self._require_repository(REPO)
        try:
            with open(self.schema_path, "rb") as handle:
                schema = CI.loads_exact_json(handle.read().decode("utf-8"))
            jsonschema.Draft202012Validator.check_schema(schema)
        except (OSError, UnicodeError, TypeError, ValueError,
                jsonschema.SchemaError) as exc:
            raise BoundedCohortUnavailable(
                f"bounded rank-{self.rank} runner schema is unavailable") from exc
        return jsonschema.Draft202012Validator(schema)

    def _artifact_file_reference(self, repo: str, relative: str, schema: str):
        root = self._require_repository(repo)
        path = os.path.realpath(os.path.join(root, *relative.split("/")))
        if os.path.commonpath([root, path]) != root:
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} source path escapes the repository")
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise BoundedCohortUnavailable(
                f"bounded rank-{self.rank} source binding is unavailable") from exc
        prefix = "bounded-rank2-pilot-source-sha256-" if self.rank == 2 else (
            f"bounded-rank{self.rank}-source-sha256-")
        return CONTRACT.artifact_reference(prefix + _sha256(raw), schema, raw), raw

    def _ring_spec(self, ring_id, record, categorical_rank=None):
        categorical_rank = self.rank if categorical_rank is None else categorical_rank
        rows = [
            [str(left), str(right), str(output), int(multiplicity)]
            for left, right, output, multiplicity in record["N"]
        ]
        labels = sorted({label for row in rows for label in row[:3]}, key=int)
        document = {
            "schema": DBS.SPEC_V3,
            "indexing": "scalar@v1",
            "ring": ring_id,
            "cat": "",
            "labels": labels,
            "unit": "1",
            "N": rows,
            "F": {},
            "R": {},
            "unrecognised": [],
            "multiplicity_free": all(row[3] <= 1 for row in rows),
        }
        try:
            _PRODUCTION_VALIDATE_SCALAR_SPEC(document)
        except jsonschema.ValidationError as exc:
            raise BoundedCohortRejected(
                "released L0 record does not form a scalar N input") from exc
        if len(labels) != categorical_rank or not document["multiplicity_free"]:
            raise BoundedCohortRejected(
                "released L0 pilot record changed its declared scope")
        return document

    def _manifest_identity(self, body):
        return self.manifest_prefix + _sha256(_canonical_bytes(body))

    def _manifest_json(self, path):
        try:
            return CI.loads_exact_json(Path(path).read_bytes().decode("utf-8"))
        except (OSError, UnicodeError, TypeError, ValueError) as exc:
            raise BoundedCohortRejected("frozen manifest input is not exact JSON") from exc

    def _manifest_source_binding(self, repo, relative, schema):
        path = repo.joinpath(*relative.split("/")).resolve()
        if not path.is_relative_to(repo):
            raise BoundedCohortRejected("frozen manifest source escapes the repository")
        document = self._manifest_json(path)
        raw = path.read_bytes()
        if _canonical_bytes(document) != raw or document.get("schema") != schema:
            raise BoundedCohortRejected("frozen manifest source bytes or schema changed")
        return dict(file=relative, schema=schema, sha256=_sha256(raw), byte_count=len(raw))

    def _load_manifest_records(self, path=None, *, repo=REPO):
        """Reopen one unchanged frozen contract against every released N row.

        The two existing immutable manifests own their different execution
        contracts. Do not regenerate those literals in per-rank Python owners.
        This reader still derives every selected source record, ordinal, total
        and source binding; a frozen document alone cannot authorize a cohort.
        """
        frozen = self._manifest_json(self.manifest_path)
        document = frozen if path is None else self._manifest_json(path)
        try:
            schema = self._manifest_json(self.manifest_schema_path)
            jsonschema.Draft202012Validator.check_schema(schema)
            jsonschema.Draft202012Validator(schema).validate(document)
            if (document["schema"] != self.manifest_schema or
                    document["manifest_id"] != self._manifest_identity(document["body"]) or
                    document["manifest_id"] != self.frozen_manifest_id or
                    document != frozen):
                raise BoundedCohortRejected("manifest is not the complete frozen selection")
            root = Path(repo).resolve()
            canon, documents = L0_CANON.load_canon(str(root))
            rank_file = L0_CANON.RANK_FILE_TEMPLATE % self.rank
            rank_rows = [row for row in canon["rank_files"]
                         if row["categorical_rank"] == self.rank]
            rank_document = documents[self.rank]
            records = rank_document["replay"]["rings"]
            if (len(rank_rows) != 1 or rank_rows[0]["file"] != rank_file or
                    rank_document["schema"] != L0_CANON.RANK_SCHEMA or
                    rank_document["rank"] != self.rank or
                    rank_document["count"] != self.record_count or
                    rank_document["fusion_multiplicity_window_max"] != 1 or
                    not isinstance(records, list) or len(records) != self.record_count):
                raise BoundedCohortRejected("released source denominator changed")
            expected_rows = []
            for ordinal, record in enumerate(records, 1):
                if (record["schema"] != "l0-accepted-ring@v1" or
                        record["rank"] != self.rank or not isinstance(record["N"], list) or
                        not record["N"] or any(
                            not isinstance(row, list) or len(row) != 4 or
                            type(row[3]) is not int or row[3] < 1 for row in record["N"])):
                    raise BoundedCohortRejected("released source record shape changed")
                expected_rows.append(dict(
                    cohort_ordinal=ordinal, ring_id=self.cohort_ids[ordinal - 1],
                    categorical_rank=self.rank, canon_position=ordinal,
                    source_record_schema="l0-accepted-ring@v1",
                    source_record_sha256=_sha256(_canonical_bytes(record)),
                    nonzero_n_row_count=len(record["N"]),
                    n_multiplicity_sum=sum(row[3] for row in record["N"]),
                    maximum_fusion_multiplicity=max(row[3] for row in record["N"])))
            expected_totals = dict(record_count=len(records),
                nonzero_n_row_count=sum(row["nonzero_n_row_count"] for row in expected_rows),
                n_multiplicity_sum=sum(row["n_multiplicity_sum"] for row in expected_rows),
                maximum_fusion_multiplicity=max(
                    row["maximum_fusion_multiplicity"] for row in expected_rows))
            if (expected_totals != dict(record_count=self.record_count,
                    nonzero_n_row_count=self.n_row_count, n_multiplicity_sum=self.n_row_count,
                    maximum_fusion_multiplicity=1) or
                    document["body"]["cohort"]["records"] != expected_rows or
                    document["body"]["cohort"]["totals"] != expected_totals or
                    len({row["source_record_sha256"] for row in expected_rows}) != self.record_count):
                raise BoundedCohortRejected("complete source-record accounting changed")
            release = rank_document["release_binding"]
            source_binding = dict(
                coordinate_system="category_coordinates", categorical_rank=self.rank,
                fusion_multiplicity_window_max=1,
                release_claim_grade=release.get("claim_grade"),
                release_plan_id=release.get("plan_id"),
                release_plan_sha256=release.get("plan_sha256"),
                accepted_ring_list_sha256=release.get("accepted_ring_list_sha256"),
                based_ring_identity_list_sha256=release.get("based_ring_identity_list_sha256"))
            for key, relative, selected_schema in (
                    ("released_window", L0_CANON.RELEASE_RELATIVE,
                     "category-coordinate-window-release@v1"),
                    ("canon_manifest", L0_CANON.MANIFEST_RELATIVE, L0_CANON.CANON_SCHEMA),
                    ("rank_file", rank_file, L0_CANON.RANK_SCHEMA)):
                source_binding[key] = self._manifest_source_binding(root, relative, selected_schema)
            if document["body"]["source_binding"] != source_binding:
                raise BoundedCohortRejected("complete released-source binding changed")
        except (KeyError, OSError, TypeError, jsonschema.SchemaError,
                jsonschema.ValidationError) as exc:
            raise BoundedCohortRejected("frozen manifest or released sources rejected") from exc
        return {"manifest": _copy_exact(document), "records": [
            dict(cohort_ordinal=index, ring_id=self.cohort_ids[index - 1],
                 source_record=_copy_exact(record)) for index, record in enumerate(records, 1)]}

    def load_manifest(self, path=None, *, repo=REPO):
        """Return the complete frozen input contract, without a subset API."""
        if self.rank == 2:
            raise BoundedCohortRejected("the low-rank cohort is derived directly from released L0")
        return self._load_manifest_records(path, repo=repo)["manifest"]

    def _load_low_rank_cohort(self, repo=REPO):
        """Load the exact released rank<=2 L0 cohort without prior-product data."""
        repo = os.path.realpath(repo)
        try:
            manifest, documents = _PRODUCTION_LOAD_L0_CANON(repo)
        except (KeyError, OSError, TypeError, ValueError) as exc:
            raise BoundedCohortRejected(
                "released L0 canonical cohort did not validate") from exc
        rows_by_rank = {
            row["categorical_rank"]: row for row in manifest["rank_files"]}
        if set(documents) != set(rows_by_rank):
            raise BoundedCohortRejected(
                "released L0 manifest and rank documents differ")

        release_reference, _release_raw = self._artifact_file_reference(
            repo, L0_CANON.RELEASE_RELATIVE, L0_CANON.RELEASE.RELEASE_SCHEMA)
        manifest_reference, _manifest_raw = self._artifact_file_reference(
            repo, L0_CANON.MANIFEST_RELATIVE, L0_CANON.CANON_SCHEMA)
        rings = []
        expected = []
        for categorical_rank in (1, 2):
            canon = documents.get(categorical_rank)
            canon_row = rows_by_rank.get(categorical_rank)
            if canon is None or canon_row is None:
                raise BoundedCohortRejected(
                    "released L0 rank-one/two cohort is incomplete")
            relative = L0_CANON.RANK_FILE_TEMPLATE % categorical_rank
            rank_reference, rank_raw = self._artifact_file_reference(
                repo, relative, L0_CANON.RANK_SCHEMA)
            if (
                    rank_reference["sha256"] != canon_row["sha256"] or
                    _canonical_bytes(canon) != rank_raw or
                    canon["count"] != len(canon["replay"]["rings"])):
                raise BoundedCohortRejected(
                    "released L0 rank binding changed")
            for position, record in enumerate(canon["replay"]["rings"], 1):
                ring_id = "R%d_%03d" % (categorical_rank, position)
                expected.append(ring_id)
                spec = self._ring_spec(ring_id, record, categorical_rank)
                spec_raw = _canonical_bytes(spec)
                record_raw = _canonical_bytes(record)
                rings.append({
                    "cohort_ordinal": len(rings) + 1,
                    "ring_id": ring_id,
                    "categorical_rank": categorical_rank,
                    "canon_position": position,
                    "rank_file": relative,
                    "rank_file_reference": _copy_exact(rank_reference),
                    "source_record_reference": CONTRACT.artifact_reference(
                        "bounded-rank2-pilot-l0-record-sha256-" +
                        _sha256(record_raw), "l0-accepted-ring@v1", record_raw),
                    "input_spec": spec,
                    "input_reference": CONTRACT.artifact_reference(
                        "bounded-rank2-pilot-input-sha256-" + _sha256(spec_raw),
                        "complete-exact-n-presentation@v1", spec_raw),
                })
        if tuple(expected) != self.cohort_ids:
            raise BoundedCohortRejected(
                "released L0 rank-one/two cohort identity changed")
        return {
            "profile": "complete-released-l0-canonical-ranks-1-and-2@v1",
            "selection_semantics": (
                "all_released_l0_canonical_records_at_categorical_rank_1_or_2"),
            "release_reference": release_reference,
            "canon_manifest_reference": manifest_reference,
            "ring_count": len(rings),
            "rings": rings,
        }

    def _execute_singleton_identity_phase(self,
            frozen_validity, live_survivors, *, environment, resolve,
            validate_immediate, validate_join):
        locators = frozen_validity["body"]["survivor_locators"]
        if [row[0] for row in live_survivors] != locators:
            raise BoundedCohortRejected(
                "live survivor capabilities differ from the frozen occurrences")
        identities = []
        for locator, fusion, braided in live_survivors:
            try:
                handle = resolve(fusion, braided, environment=environment)
                identity = validate_immediate(handle)
            except SURVIVOR.CausalSurvivorIdentityUnavailable as exc:
                raise BoundedCohortUnavailable(
                    "bounded-rank2 SP2 identity runtime is unavailable") from exc
            except SURVIVOR.CausalSurvivorIdentityDisagreement as exc:
                raise BoundedCohortDisagreement(
                    "bounded-rank2 exact SP2 components disagree") from exc
            except SURVIVOR.CausalSurvivorIdentityRejected as exc:
                raise BoundedCohortRejected(
                    "bounded-rank2 survivor cannot enter SP2") from exc
            validate_join(
                identity, locator, frozen_validity["body"]["cohort"],
                frozen_validity["body"]["ring_runs"])
            identities.append(identity)
        return identities

    def _g2_development_singleton_identity_phase(self,
            frozen_validity, live_survivors, *, environment):
        """Development-only singleton oracle for the claim-scoped G2 differential."""
        return self._execute_singleton_identity_phase(
            frozen_validity, live_survivors, environment=environment,
            resolve=_G2_DEVELOPMENT_RESOLVE_SINGLETON_IDENTITY,
            validate_immediate=(
                _G2_DEVELOPMENT_VALIDATE_IMMEDIATE_SINGLETON_IDENTITY),
            validate_join=self._identity_archive_join)

    def load_cohort(self, repo: str = REPO) -> dict[str, Any]:
        """Load the complete source-derived cohort in frozen order."""
        root = self._require_repository(repo)
        if self.rank == 2:
            return self._load_low_rank_cohort(root)
        try:
            loaded = self._load_manifest_records(repo=root)
        except ValueError as exc:
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} input manifest did not replay") from exc
        manifest = loaded["manifest"]
        manifest_reference, _manifest_raw = self._artifact_file_reference(
            root,
            f"prototype/campaigns/causal_discovery_bounded_rank{self.rank}_manifest_v1.json",
            self.manifest_schema)
        release_reference, _release_raw = self._artifact_file_reference(
            root, manifest["body"]["source_binding"]["released_window"]["file"],
            "category-coordinate-window-release@v1")
        canon_reference, _canon_raw = self._artifact_file_reference(
            root, manifest["body"]["source_binding"]["canon_manifest"]["file"],
            L0_CANON.CANON_SCHEMA)
        rank_relative = manifest["body"]["source_binding"]["rank_file"]["file"]
        rank_reference, _rank_raw = self._artifact_file_reference(
            root, rank_relative, L0_CANON.RANK_SCHEMA)
        manifest_rows = manifest["body"]["cohort"]["records"]
        rings = []
        for row, source in zip(manifest_rows, loaded["records"]):
            if (
                    source["cohort_ordinal"] != row["cohort_ordinal"] or
                    source["ring_id"] != row["ring_id"]):
                raise BoundedCohortRejected(
                    f"rank-{self.rank} manifest/source record join changed")
            record = source["source_record"]
            record_raw = _canonical_bytes(record)
            if _sha256(record_raw) != row["source_record_sha256"]:
                raise BoundedCohortRejected(
                    f"rank-{self.rank} source record digest changed")
            spec = self._ring_spec(row["ring_id"], record)
            spec_raw = _canonical_bytes(spec)
            rings.append({
                "cohort_ordinal": row["cohort_ordinal"],
                "ring_id": row["ring_id"],
                "categorical_rank": self.rank,
                "canon_position": row["canon_position"],
                "rank_file": rank_relative,
                "rank_file_reference": _copy_exact(rank_reference),
                "source_record_reference": CONTRACT.artifact_reference(
                    f"bounded-rank{self.rank}-l0-record-sha256-" + _sha256(record_raw),
                    row["source_record_schema"], record_raw),
                "input_spec": spec,
                "input_reference": CONTRACT.artifact_reference(
                    f"bounded-rank{self.rank}-input-sha256-" + _sha256(spec_raw),
                    "complete-exact-n-presentation@v1", spec_raw),
            })
        if (
                tuple(row["ring_id"] for row in rings) != self.cohort_ids or
                [row["cohort_ordinal"] for row in rings] != list(range(1, len(self.cohort_ids) + 1))):
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} cohort is incomplete or reordered")
        return {
            "profile": f"complete-released-l0-canonical-rank-{self.rank}@v1",
            "selection_semantics": (
                f"all_released_l0_canonical_records_at_categorical_rank_{self.rank}"),
            f"rank{self.rank}_manifest_reference": manifest_reference,
            f"rank{self.rank}_manifest_id": manifest["manifest_id"],
            "release_reference": release_reference,
            "canon_manifest_reference": canon_reference,
            "ring_count": len(rings),
            "rings": rings,
        }

    def _source_blind_environment(self, environment=None):
        base = os.environ if environment is None else environment
        clean = _PRODUCTION_SCRUB_ENVIRONMENT(base)
        forbidden = set(DISCOVERY_CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | {
            "KB_DIR"}
        present = sorted(key for key in forbidden if key in clean)
        if present:
            raise BoundedCohortRejected(
                "source-blind pilot retained forbidden source inputs")
        return clean

    def _session_binding(self, proposer):
        try:
            return CONTRACT.artifact_reference(
                proposer.session_id, PROPOSER_CAMPAIGN.SNAPSHOT_SCHEMA,
                proposer.snapshot_manifest_raw)
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            raise BoundedCohortRejected(
                "persistent proposer lacks an exact session binding") from exc

    def _execute_search_phase(
            self, cohort, *, base_directory, environment, proposer, verifier,
            supervise_fusion, supervise_braiding, summarize):
        try:
            return execute_search_phase(
                cohort, base_directory=base_directory, environment=environment,
                proposer=proposer, verifier=verifier,
                supervise_fusion=supervise_fusion,
                supervise_braiding=supervise_braiding, summarize=summarize,
                attempt_namespace=("rank2-pilot" if self.rank == 2 else f"rank{self.rank}-bounded"),
                canonical_bytes=_canonical_bytes, sha256=_sha256,
                copy_exact=_copy_exact, survivor_locator=self._survivor_locator,
                nonterminal_exception_types=(
                    ATTEMPT.CausalCategoryAttemptNonterminal,),
                unavailable_fusion_message=(
                    "fusion producer did not complete a normal-return archive"),
                unavailable_braiding_message=(
                    "dependent R producer did not complete a normal-return "
                    "archive"))
        except BoundedMultiNCoreUnavailable as exc:
            raise BoundedCohortUnavailable(str(exc)) from exc
        except BoundedMultiNCoreRejected as exc:
            raise BoundedCohortRejected(str(exc)) from exc

    def _search_phase(
            self, cohort, *, base_directory, environment, proposer, verifier):
        if (
                type(proposer) is not _PRODUCTION_PROPOSER_SESSION or
                type(verifier) is not _PRODUCTION_VERIFIER_SESSION):
            raise BoundedCohortRejected(
                f"production rank-{self.rank} search lacks its persistent sessions")
        return self._execute_search_phase(
            cohort, base_directory=base_directory, environment=environment,
            proposer=proposer, verifier=verifier,
            supervise_fusion=_PRODUCTION_SUPERVISE_FUSION,
            supervise_braiding=_PRODUCTION_SUPERVISE_BRAIDING,
            summarize=_PRODUCTION_ATTEMPT_SUMMARY)

    def _nonproduction_injected_search_phase(
            self, cohort, *, base_directory, environment, proposer, verifier,
            supervise_fusion, supervise_braiding, summarize, _token=None):
        if _token is not _NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN:
            raise BoundedCohortRejected(
                f"nonproduction rank-{self.rank} search lacks its private capability")
        return self._execute_search_phase(
            cohort, base_directory=base_directory, environment=environment,
            proposer=proposer, verifier=verifier,
            supervise_fusion=supervise_fusion,
            supervise_braiding=supervise_braiding, summarize=summarize)

    def _topology_observation(self, proposer_telemetry, verifier_telemetry, ring_runs):
        try:
            observation = topology_observation(
                proposer_telemetry, verifier_telemetry, ring_runs,
                diagnostic_schema=(
                    f"causal-discovery-bounded-rank{self.rank}-topology-mismatch@v1-"
                    "diagnostic"))
        except BoundedMultiNCoreTopologyUnavailable as exc:
            raise BoundedCohortTopologyUnavailable(exc.diagnostic) from exc
        except BoundedMultiNCoreUnavailable as exc:
            raise BoundedCohortUnavailable(
                f"rank-{self.rank} persistent campaign topology telemetry is incomplete") \
                from exc
        if self.rank == 2:
            # The unchanged rank<=2 storage contract predates empty transports.
            if (observation["primary_empty_verification_invocation_count"] or
                    observation["braided_child_empty_verification_invocation_count"]):
                raise BoundedCohortUnavailable("low-rank topology requires nonempty selected batches")
            observation = {key: value for key, value in observation.items()
                           if not key.endswith("_invocation_count")}
        return observation

    def _implementation_binding(self, repo: str = REPO) -> dict[str, Any]:
        root = self._require_repository(repo)
        files = (
            "prototype/causal_discovery_bounded_multi_n_runner_core.py",
            os.path.relpath(self.schema_path, root),
            "prototype/causal_discovery_bounded_scientific_projection.py",
            "prototype/category_l0_canon.py",
        )
        if self.rank != 2:
            files += (f"prototype/schemas/causal_discovery_bounded_rank{self.rank}_manifest_v1_candidate.schema.json",)
        rows = []
        for relative in files:
            reference, raw = self._artifact_file_reference(
                root, relative, "bounded-runner-implementation-source@v1")
            rows.append({
                "relative_path": relative,
                "byte_count": len(raw),
                "sha256": reference["sha256"],
            })
        return {
            "profile": "causal-discovery-bounded-rank2-pilot@candidate-v1" if self.rank == 2 else (
                f"causal-discovery-bounded-rank{self.rank}-runner@candidate-v1"),
            "files": rows,
            "complete_transitive_component_closure_claimed": False,
        }

    def _validity_id(self, body: dict[str, Any]) -> str:
        return f"causal-discovery-bounded-rank{self.rank}-validity-sha256-" + _sha256(
            f"autoTQFT\0bounded-rank{self.rank}-validity@v1\0".encode("ascii") + _canonical_bytes(body))

    def _result_id(self, body: dict[str, Any]) -> str:
        return f"causal-discovery-bounded-rank{self.rank}-result-sha256-" + _sha256(
            f"autoTQFT\0bounded-rank{self.rank}-result@v1\0".encode("ascii") + _canonical_bytes(body))

    def _validity_document(
            self, cohort, session_binding, ring_runs, live_survivors, topology,
            repo=REPO):
        root = self._require_repository(repo)
        body = {
            "authority": self.validity_authority,
            "implementation": self._implementation_binding(root),
            "source_mode": "source_blind_discovery",
            "cohort": _copy_exact(cohort),
            "operational_scope": {
                "operational_rank_cap_applied": False,
                "operational_count_cap_applied": False,
                "diagnostic_wall_time_stop_seconds": None,
                "diagnostic_process_tree_memory_stop_bytes": None,
                "worker_count": 1,
                "time_for_space_substitution": False,
            },
            "proposer_session_binding": _copy_exact(session_binding),
            "ring_runs": _copy_exact(ring_runs),
            "survivor_locators": [
                _copy_exact(row[0]) for row in live_survivors],
            "all_proved_f_parents_opened": True,
            "all_normal_return_batches_locally_verified_in_full": True,
            "all_proved_r_occurrences_retained": True,
            "identity_phase_started": False,
            "execution_topology_observation": _copy_exact(topology),
            "full_worker_telemetry_persisted": False,
            "execution_topology_observation_persisted": True,
            "telemetry_verdict_authority": False,
            "persistent_artifact_emitted": True,
            "standalone_durable_validity_authority": False,
            **{field: False for field in _FALSE_AUTHORITIES},
        }
        return {
            "schema": self.validity_schema,
            "canonicalizer": "autotqft-exact-json@v1",
            "digest_algorithm": "sha256",
            "validity_freeze_id": self._validity_id(body),
            "body": body,
        }

    def _reference_matches(self, reference, raw: bytes, label: str) -> None:
        try:
            expected = CONTRACT.artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"])
        except (KeyError, TypeError, ValueError) as exc:
            raise BoundedCohortRejected(label + " reference is invalid") \
                from exc
        if expected != reference:
            raise BoundedCohortRejected(label + " bytes changed")

    def _validate_archive_state(self,
            summary, role, base_directory, expected_ordinal, session_binding,
            expected_inputs=None):
        state, _raws = _PRODUCTION_REOPEN_ATTEMPT_SUMMARY(
            summary, base_directory, role)
        body = state["intent"]["body"]
        if (
                body["invocation_ordinal"] != expected_ordinal or
                body["source_mode"] != "source_blind_discovery" or
                body["producer_session_binding"] != session_binding or
                body["operational_controls"] !=
                    CONTRACT.default_operational_controls() or
                (expected_inputs is not None and
                 body["input_artifacts"] != expected_inputs)):
            raise BoundedCohortRejected(
                "freshly reopened attempt changed its source, session, request, "
                "or operational controls")
        return state

    def _survivor_locator(self,
            ring, parent_ordinal, braiding_ordinal, child_ordinal,
            parent_row, child_row, survivor_ordinal):
        return {
            "survivor_ordinal": survivor_ordinal,
            "cohort_ordinal": ring["cohort_ordinal"],
            "ring_id": ring["ring_id"],
            "parent_verification_ordinal": parent_ordinal,
            "braiding_attempt_ordinal": braiding_ordinal,
            "child_verification_ordinal": child_ordinal,
            "parent_receipt_id": parent_row["receipt"]["receipt_id"],
            "child_receipt_id": child_row["receipt"]["receipt_id"],
        }

    def validate_validity_freeze(
            self, document, *, result_root, repo=REPO, full_archive_reopen=True):
        """Check recorded provenance and complete archives, not today's code hashes.

        This is a completed-evidence read, not attempt resume or fresh algebra.
        Source metadata is content-bound provenance, not verifier authority.
        """
        root = self._require_repository(repo)
        try:
            self._schema_validator().validate(document)
        except jsonschema.ValidationError as exc:
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} validity schema rejected the document") from exc
        if document.get("schema") != self.validity_schema:
            raise BoundedCohortRejected(
                f"document is not a rank-{self.rank} validity freeze")
        body = document["body"]
        paths = [row["relative_path"] for row in body["implementation"]["files"]]
        if len(paths) != len(set(paths)) or any(
                "\\" in name or PurePosixPath(name).is_absolute() or
                PurePosixPath(name).as_posix() != name or
                any(part in (".", "..") for part in name.split("/"))
                for name in paths):
            raise BoundedCohortRejected("recorded implementation paths are not canonical and unique")
        if (
                document["validity_freeze_id"] != self._validity_id(body) or
                body["authority"] != self.validity_authority or
                body["source_mode"] != "source_blind_discovery" or
                body["identity_phase_started"] is not False or
                body["full_worker_telemetry_persisted"] is not False or
                body["execution_topology_observation_persisted"] is not True or
                body["telemetry_verdict_authority"] is not False or
                body["persistent_artifact_emitted"] is not True or
                body["standalone_durable_validity_authority"] is not False or
                any(body[field] is not False for field in _FALSE_AUTHORITIES)):
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} validity crossed an authority boundary")
        cohort = self.load_cohort(root)
        if body["cohort"] != cohort:
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} validity changed its frozen cohort")
        if body["operational_scope"] != {
                "operational_rank_cap_applied": False,
                "operational_count_cap_applied": False,
                "diagnostic_wall_time_stop_seconds": None,
                "diagnostic_process_tree_memory_stop_bytes": None,
                "worker_count": 1,
                "time_for_space_substitution": False,
        }:
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} validity acquired an operational cap")

        ring_runs = body["ring_runs"]
        if [row["ring_id"] for row in ring_runs] != list(self.cohort_ids):
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} validity omitted or reordered a ring")
        ordinals = []
        proved_parent_count = 0
        attempt_ids = []
        terminal_locators = []
        expected_survivors = []
        base_directory = os.path.join(
            os.path.realpath(result_root), ATTEMPT_DIRECTORY)
        session_binding = body["proposer_session_binding"]
        for ring, ring_run in zip(cohort["rings"], ring_runs):
            if (
                    ring_run["cohort_ordinal"] != ring["cohort_ordinal"] or
                    ring_run["ring_id"] != ring["ring_id"]):
                raise BoundedCohortRejected(
                    f"rank-{self.rank} ring run changed its exact cohort join")
            try:
                fusion_rows = _PRODUCTION_VALIDATE_ATTEMPT_SUMMARY(
                    ring_run["fusion_attempt"], "fusion")
            except (KeyError, TypeError, ValueError) as exc:
                raise BoundedCohortRejected(
                    f"rank-{self.rank} F attempt summary is invalid") from exc
            attempt_ids.append(ring_run["fusion_attempt"]["attempt_id"])
            terminal_locators.append((
                ring_run["fusion_attempt"]["attempt_id"],
                ring_run["fusion_attempt"]["terminal_manifest_id"]))
            proved = [
                ordinal for ordinal, row in enumerate(fusion_rows, 1)
                if row["receipt"]["body"]["outcome"] == "PROVED"]
            if [row["parent_verification_ordinal"]
                    for row in ring_run["braiding_attempts"]] != proved:
                raise BoundedCohortRejected(
                    f"rank-{self.rank} validity did not open every proved F parent")
            proved_parent_count += len(proved)
            ordinals.append(ring_run["fusion_request_ordinal"])
            if full_archive_reopen:
                self._validate_archive_state(
                    ring_run["fusion_attempt"], "fusion", base_directory,
                    ring_run["fusion_request_ordinal"], session_binding,
                    [ring["input_reference"]])
            for braiding_ordinal, row in enumerate(
                    ring_run["braiding_attempts"], 1):
                if (
                        row["status"] != "COMPLETED" or
                        row["nonterminal_attempt"] is not None):
                    raise BoundedCohortRejected(
                        f"rank-{self.rank} validity retained a non-normal R return")
                try:
                    parent = _PRODUCTION_VALIDATE_PARENT_JOIN(
                        row, ring_run["fusion_attempt"], fusion_rows)
                except (KeyError, TypeError, ValueError) as exc:
                    raise BoundedCohortRejected(
                        f"rank-{self.rank} R attempt changed its F parent") from exc
                attempt_ids.append(row["attempt"]["attempt_id"])
                terminal_locators.append((
                    row["attempt"]["attempt_id"],
                    row["attempt"]["terminal_manifest_id"]))
                ordinals.append(row["request_ordinal"])
                if full_archive_reopen:
                    state = self._validate_archive_state(
                        row["attempt"], "braiding", base_directory,
                        row["request_ordinal"], session_binding)
                    expected_inputs = [
                        row["parent_proposal_reference"],
                        CONTRACT.document_reference(parent["receipt"]),
                    ]
                    if state["intent"]["body"]["input_artifacts"] != expected_inputs:
                        raise BoundedCohortRejected(
                            f"fresh rank-{self.rank} R archive changed its exact F request")
                try:
                    child_rows = _PRODUCTION_VALIDATE_ATTEMPT_SUMMARY(
                        row["attempt"], "braiding")
                except (KeyError, TypeError, ValueError) as exc:
                    raise BoundedCohortRejected(
                        f"rank-{self.rank} R attempt summary is invalid") from exc
                for child_ordinal, child in enumerate(child_rows, 1):
                    if child["receipt"]["body"]["outcome"] == "PROVED":
                        expected_survivors.append(self._survivor_locator(
                            ring, row["parent_verification_ordinal"],
                            braiding_ordinal, child_ordinal, parent, child,
                            len(expected_survivors) + 1))
        if ordinals != list(range(1, len(ordinals) + 1)):
            raise BoundedCohortRejected(
                f"rank-{self.rank} request ordinals are not one global sequence")
        if (
                len(attempt_ids) != len(set(attempt_ids)) or
                len(terminal_locators) != len(set(terminal_locators))):
            raise BoundedCohortRejected(
                f"rank-{self.rank} validity repeats an attempt locator")
        if full_archive_reopen:
            expected_entries = {
                "attempt-" + _sha256(attempt_id.encode("ascii"))
                for attempt_id in attempt_ids
            }
            try:
                actual_entries = set(os.listdir(base_directory))
            except OSError as exc:
                raise BoundedCohortRejected(
                    f"rank-{self.rank} attempt directory is unavailable") from exc
            if actual_entries != expected_entries or any(
                    not os.path.isdir(os.path.join(base_directory, entry)) or
                    os.path.islink(os.path.join(base_directory, entry))
                    for entry in actual_entries):
                raise BoundedCohortRejected(
                    f"rank-{self.rank} attempt archive omitted or added roots")
        if body["survivor_locators"] != expected_survivors:
            raise BoundedCohortRejected(
                f"rank-{self.rank} validity omitted or reordered a proved R occurrence")
        expected_topology = {
            "persistent_proposer_session_count": 1,
            "persistent_verifier_session_count": 1,
            "proposer_worker_process_started_count": 1,
            "proposer_worker_restart_count": 0,
            "proposer_worker_poison_count": 0,
            "global_request_count": len(ordinals),
            "fusion_request_count": len(ring_runs),
            "braiding_request_count": proved_parent_count,
            "verifier_worker_process_started_count": 1,
            "verifier_worker_restart_count": 0,
            "verifier_worker_poison_count": 0,
            "primary_verification_batch_count": (
                len(ring_runs) - sum(
                    not ring_run["fusion_attempt"]["proposal_ids"]
                    for ring_run in ring_runs)),
            "braided_child_verification_batch_count": (
                proved_parent_count - sum(
                    not row["attempt"]["proposal_ids"]
                    for ring_run in ring_runs
                    for row in ring_run["braiding_attempts"])),
            "primary_verification_invocation_count": len(ring_runs),
            "braided_child_verification_invocation_count": proved_parent_count,
            "primary_empty_verification_invocation_count": sum(
                not ring_run["fusion_attempt"]["proposal_ids"]
                for ring_run in ring_runs),
            "braided_child_empty_verification_invocation_count": sum(
                not row["attempt"]["proposal_ids"]
                for ring_run in ring_runs for row in ring_run["braiding_attempts"]),
        }
        if self.rank == 2:
            expected_topology = {key: value for key, value in expected_topology.items()
                                 if not key.endswith("_invocation_count")}
            expected_topology["primary_verification_batch_count"] = len(ring_runs)
            expected_topology["braided_child_verification_batch_count"] = proved_parent_count
        if body["execution_topology_observation"] != expected_topology:
            raise BoundedCohortRejected(
                f"rank-{self.rank} persisted topology is inconsistent")
        return document

    def _validity_reference(self, document):
        raw = _canonical_bytes(document)
        return CONTRACT.artifact_reference(
            document["validity_freeze_id"], self.validity_schema, raw)

    def _validate_identity_document(self, document):
        """Replay the complete Python exact identity validator, but not Julia SP2."""
        try:
            return _PRODUCTION_VALIDATE_IDENTITY_DOCUMENT(document)
        except SURVIVOR.CausalSurvivorIdentityUnavailable as exc:
            raise BoundedCohortUnavailable(
                "stored survivor identity implementation is unavailable") from exc
        except SURVIVOR.CausalSurvivorIdentityDisagreement as exc:
            raise BoundedCohortDisagreement(
                "stored survivor identity components disagree") from exc
        except (
                SURVIVOR.CausalSurvivorIdentityRejected,
                KeyError, TypeError, ValueError) as exc:
            raise BoundedCohortRejected(
                "stored survivor identity evidence is invalid") from exc

    def _identity_archive_join(self, document, locator, cohort, ring_runs):
        run = ring_runs[locator["cohort_ordinal"] - 1]
        fusion_summary = run["fusion_attempt"]
        parent_row = fusion_summary["verification_rows"][
            locator["parent_verification_ordinal"] - 1]
        braiding_row = run["braiding_attempts"][
            locator["braiding_attempt_ordinal"] - 1]
        braided_summary = braiding_row["attempt"]
        child_row = braided_summary["verification_rows"][
            locator["child_verification_ordinal"] - 1]
        identity_body = document["body"]
        if (
                run["ring_id"] != locator["ring_id"] or
                parent_row["receipt"]["receipt_id"] !=
                    locator["parent_receipt_id"] or
                child_row["receipt"]["receipt_id"] !=
                    locator["child_receipt_id"] or
                identity_body["fusion_archive_binding"] !=
                    _PRODUCTION_EXPECTED_ARCHIVE_BINDING(
                        fusion_summary, parent_row) or
                identity_body["braided_archive_binding"] !=
                    _PRODUCTION_EXPECTED_ARCHIVE_BINDING(
                        braided_summary, child_row) or
                identity_body["equivalence_ruleset"] !=
                    "equivalence@v1-joint-fr-gauge@2"):
            raise BoundedCohortRejected(
                "survivor identity crossed its frozen archive occurrence")

    def _identity_join(self, document, locator, cohort, ring_runs):
        self._validate_identity_document(document)
        self._identity_archive_join(
            document, locator, cohort, ring_runs)

    def _execute_identity_batch_phase(
            self, frozen_validity, live_survivors, *, environment, resolve_batch,
            validate_immediate_batch, validate_join):
        try:
            return execute_identity_batch_phase(
                frozen_validity, live_survivors, environment=environment,
                resolve_batch=resolve_batch,
                validate_immediate_batch=validate_immediate_batch,
                validate_join=validate_join,
                occurrence_id_prefix=f"bounded-rank{self.rank}-survivor-",
                copy_exact=_copy_exact,
                unavailable_exception_types=(
                    SURVIVOR.CausalSurvivorIdentityUnavailable,),
                disagreement_exception_types=(
                    SURVIVOR.CausalSurvivorIdentityDisagreement,
                    CI.IdentityCollisionError),
                rejected_exception_types=(
                    SURVIVOR.CausalSurvivorIdentityRejected,))
        except BoundedMultiNCoreUnavailable as exc:
            raise BoundedCohortUnavailable(str(exc)) from exc
        except BoundedMultiNCoreDisagreement as exc:
            raise BoundedCohortDisagreement(str(exc)) from exc
        except BoundedMultiNCoreRejected as exc:
            raise BoundedCohortRejected(str(exc)) from exc

    def _identity_phase(self, frozen_validity, live_survivors, *, environment):
        """Run one atomic SP2 batch after the complete validity reopen."""
        return self._execute_identity_batch_phase(
            frozen_validity, live_survivors, environment=environment,
            resolve_batch=_PRODUCTION_RESOLVE_IDENTITY_BATCH,
            validate_immediate_batch=(
                _PRODUCTION_VALIDATE_IMMEDIATE_IDENTITY_BATCH),
            validate_join=self._identity_archive_join)

    def _nonproduction_injected_identity_phase(
            self, frozen_validity, live_survivors, *, environment, resolve_batch,
            validate_immediate_batch, validate_join, _token=None):
        if _token is not _NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN:
            raise BoundedCohortRejected(
                f"nonproduction rank-{self.rank} identity lacks its private capability")
        return self._execute_identity_batch_phase(
            frozen_validity, live_survivors, environment=environment,
            resolve_batch=resolve_batch,
            validate_immediate_batch=validate_immediate_batch,
            validate_join=validate_join)

    def _result_document(self, validity, identities, repo=REPO):
        root = self._require_repository(repo)
        locators = validity["body"]["survivor_locators"]
        if len(identities) != len(locators):
            raise BoundedCohortRejected(
                f"rank-{self.rank} identity count differs from survivor occurrence count")
        occurrences = [
            {
                "survivor_locator": _copy_exact(locator),
                "survivor_identity_result": _copy_exact(identity),
                "own_canon_status": "PENDING_NOT_EVALUATED",
            }
            for locator, identity in zip(locators, identities)
        ]
        body = {
            "authority": self.result_authority,
            "implementation": self._implementation_binding(root),
            "validity_freeze": self._validity_reference(validity),
            "outcome": (
                "EXACT_IDENTITY_OCCURRENCES_ESTABLISHED" if occurrences else
                "NO_PROVED_R_OCCURRENCE_RETAINED"),
            "identity_occurrences": occurrences,
            "identity_kernel_execution_count": len(occurrences),
            "all_exact_valid_identity_occurrences_retained": True,
            "first_positive_short_circuit_used": False,
            "local_category_algebra_recomputed_post_freeze": False,
            "persisted_validator_replays_python_identity_validation": True,
            "persisted_validator_reruns_sp2_kernel": False,
            "own_canon": {
                "status": "PENDING_NOT_EVALUATED",
                "lookup_performed": False,
                "match_count": None,
                "empty_lookup_interpreted_as_new_identity": False,
            },
            "external_databases": [
                {"database_id": database_id, "status": "NOT_EVALUATED"}
                for database_id in EXTERNAL_DATABASE_IDS
            ],
            "persistent_artifact_emitted": True,
            "standalone_durable_identity_authority": False,
            **{field: False for field in _FALSE_AUTHORITIES},
        }
        return {
            "schema": self.result_schema,
            "canonicalizer": "autotqft-exact-json@v1",
            "digest_algorithm": "sha256",
            "result_id": self._result_id(body),
            "body": body,
        }

    def _load_exact(self, path, label):
        if os.path.islink(path) or not os.path.isfile(path):
            raise BoundedCohortRejected(
                label + " is not a real regular file")
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (OSError, UnicodeDecodeError, TypeError, ValueError) as exc:
            raise BoundedCohortRejected(label + " could not be reopened") from exc
        if _canonical_bytes(document) != raw:
            raise BoundedCohortRejected(label + " is not canonical exact JSON")
        return document, raw

    def _validate_result_schema(self, document):
        try:
            self._schema_validator().validate(document)
        except jsonschema.ValidationError as exc:
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} result schema rejected the document") from exc
        if document.get("schema") != self.result_schema:
            raise BoundedCohortRejected(
                f"document is not a bounded rank-{self.rank} result")

    def _validate_result_envelope(self, document, validity, validity_raw, repo):
        self._require_repository(repo)
        body = document["body"]
        self._reference_matches(
            body["validity_freeze"], validity_raw,
            f"bounded rank-{self.rank} validity freeze")
        if (
                body["validity_freeze"] != self._validity_reference(validity) or
                document["result_id"] != self._result_id(body) or
                body["authority"] != self.result_authority or
                body["implementation"] != validity["body"]["implementation"] or
                body["identity_kernel_execution_count"] !=
                    len(body["identity_occurrences"]) or
                body["all_exact_valid_identity_occurrences_retained"] is not
                    True or
                body["first_positive_short_circuit_used"] is not False or
                body["local_category_algebra_recomputed_post_freeze"] is not
                    False or
                body["persisted_validator_replays_python_identity_validation"]
                    is not True or
                body["persisted_validator_reruns_sp2_kernel"] is not False or
                body["persistent_artifact_emitted"] is not True or
                body["standalone_durable_identity_authority"] is not False or
                any(body[field] is not False for field in _FALSE_AUTHORITIES)):
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} result crossed an authority boundary")
        locators = validity["body"]["survivor_locators"]
        if [row["survivor_locator"]
                for row in body["identity_occurrences"]] != locators:
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} result omitted or reordered an occurrence")
        expected_outcome = (
            "EXACT_IDENTITY_OCCURRENCES_ESTABLISHED" if locators else
            "NO_PROVED_R_OCCURRENCE_RETAINED")
        if (
                body["identity_kernel_execution_count"] != len(locators) or
                body["outcome"] != expected_outcome):
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} result changed its complete occurrence outcome")
        expected_own_canon = {
            "status": "PENDING_NOT_EVALUATED",
            "lookup_performed": False,
            "match_count": None,
            "empty_lookup_interpreted_as_new_identity": False,
        }
        if (
                body["own_canon"] != expected_own_canon or
                any(row["own_canon_status"] != "PENDING_NOT_EVALUATED"
                    for row in body["identity_occurrences"]) or
                body["external_databases"] != [
                    {"database_id": database_id, "status": "NOT_EVALUATED"}
                    for database_id in EXTERNAL_DATABASE_IDS]):
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} result invented reference or novelty status")
        return body

    def _validate_result_identity_joins(self, body, validity):
        for row in body["identity_occurrences"]:
            self._identity_join(
                row["survivor_identity_result"], row["survivor_locator"],
                validity["body"]["cohort"], validity["body"]["ring_runs"])

    def validate_immediate_result(
            self, document, frozen_validity, *, result_root, repo=REPO, _token=None):
        root = self._require_repository(repo)
        if _token is not _IMMEDIATE_VALIDATION_TOKEN:
            raise BoundedCohortRejected(
                f"rank-{self.rank} immediate validation lacks its live-self.run capability")
        self._validate_result_schema(document)
        if document["body"]["implementation"] != self._implementation_binding(root):
            raise BoundedCohortRejected("fresh execution changed its current implementation binding")
        self.validate_validity_freeze(
            frozen_validity, result_root=result_root, repo=root,
            full_archive_reopen=False)
        body = self._validate_result_envelope(
            document, frozen_validity, _canonical_bytes(frozen_validity), root)
        self._validate_result_identity_joins(body, frozen_validity)
        return document

    def validate_result(self, document, *, result_root, repo=REPO):
        """Reopen archives and Python identity evidence; never C4/C5/Julia SP2."""
        root = self._require_repository(repo)
        self._validate_result_schema(document)
        validity, validity_raw = self._load_exact(
            os.path.join(os.path.realpath(result_root), self.validity_file),
            f"bounded rank-{self.rank} validity freeze")
        body = self._validate_result_envelope(
            document, validity, validity_raw, root)
        self.validate_validity_freeze(
            validity, result_root=result_root, repo=root,
            full_archive_reopen=True)
        self._validate_result_identity_joins(body, validity)
        return document

    def scientific_projection(self, document, validity):
        """Project a validated result without granting an additional authority."""
        self._require_repository(REPO)
        return PROJECTION.scientific_projection(document, validity)

    def _write_new(self, path, document):
        try:
            with open(path, "xb") as handle:
                handle.write(_canonical_bytes(document))
        except OSError as exc:
            raise BoundedCohortUnavailable(
                "bounded-rank2 pilot result could not be written") from exc

    def _guard_output(self, output_dir, repo):
        root = self._require_repository(repo)
        try:
            resolved = _PRODUCTION_GUARD_OUTPUT_DIRECTORY(output_dir, root)
        except BRAIDED.CausalDiscoveryBraidedPositiveRejected as exc:
            raise BoundedCohortRejected(str(exc)) from exc
        for name in (self.validity_file, self.result_file):
            if os.path.lexists(os.path.join(resolved, name)):
                raise BoundedCohortRejected(
                    f"bounded rank-{self.rank} output already exists")
        return resolved

    def _close_sessions(self, verifier, proposer):
        first_error = None
        for session in (verifier, proposer):
            if session is None:
                continue
            try:
                session.close()
            except (LOCAL_CAMPAIGN.LocalVerificationCampaignUnavailable,
                    PROPOSER_CAMPAIGN.CausalProposalCampaignUnavailable,
                    OSError) as exc:
                if first_error is None:
                    first_error = exc
        return first_error

    def run(self, *, output_dir, repo=REPO, environment=None):
        """Run the complete selected frozen cohort."""
        _check_callpoints(self)
        root = self._require_repository(repo)
        clean_environment = self._source_blind_environment(environment)
        self._require_julia_project(clean_environment, root)
        output_dir = self._guard_output(output_dir, root)
        cohort = self.load_cohort(root)
        base_directory = os.path.join(output_dir, ATTEMPT_DIRECTORY)
        proposer = None
        verifier = None
        try:
            cohort_digest = _sha256(_canonical_bytes(cohort))[:24]
            proposer = _PRODUCTION_PROPOSER_SESSION(
                session_nonce=("bounded-rank2-pilot-" if self.rank == 2 else
                    f"bounded-rank{self.rank}-runner-") + cohort_digest,
                environment=clean_environment)
            session_binding = self._session_binding(proposer)
            verifier = _PRODUCTION_VERIFIER_SESSION(
                environment=clean_environment)
            ring_runs, live_survivors = self._search_phase(
                cohort, base_directory=base_directory,
                environment=clean_environment, proposer=proposer,
                verifier=verifier)
            topology = self._topology_observation(
                proposer.telemetry, verifier.telemetry, ring_runs)
        except (PROPOSER_CAMPAIGN.CausalProposalCampaignUnavailable,
                LOCAL_CAMPAIGN.LocalVerificationCampaignUnavailable,
                OSError) as exc:
            raise BoundedCohortUnavailable(
                f"rank-{self.rank} persistent campaign is unavailable") from exc
        except (ATTEMPT.CausalCategoryAttemptRejected,
                BRAIDED.CausalDiscoveryBraidedPositiveRejected,
                PROPOSER_CAMPAIGN.CausalProposalCampaignRejected,
                LOCAL_CAMPAIGN.LocalVerificationCampaignRejected) as exc:
            raise BoundedCohortRejected(
                f"rank-{self.rank} exact proposal/archive pipeline rejected") from exc
        finally:
            active_error = sys.exc_info()[0] is not None
            close_error = self._close_sessions(verifier, proposer)
            if close_error is not None and not active_error:
                raise BoundedCohortUnavailable(
                    f"rank-{self.rank} persistent campaign did not close cleanly") \
                    from close_error

        validity = self._validity_document(
            cohort, session_binding, ring_runs, live_survivors, topology, root)
        validity_path = os.path.join(output_dir, self.validity_file)
        self._write_new(validity_path, validity)
        frozen_validity, frozen_raw = self._load_exact(
            validity_path, f"bounded rank-{self.rank} validity freeze")
        if (
                frozen_raw != _canonical_bytes(validity) or
                frozen_validity != validity):
            raise BoundedCohortRejected(
                f"rank-{self.rank} validity changed at persistence")
        self.validate_validity_freeze(
            frozen_validity, result_root=output_dir, repo=root,
            full_archive_reopen=True)

        identities = self._identity_phase(
            frozen_validity, live_survivors, environment=clean_environment)
        result = self._result_document(frozen_validity, identities, root)
        result_path = os.path.join(output_dir, self.result_file)
        self._write_new(result_path, result)
        reopened_result, result_raw = self._load_exact(
            result_path, f"bounded rank-{self.rank} result")
        if result_raw != _canonical_bytes(result) or reopened_result != result:
            raise BoundedCohortRejected(
                f"rank-{self.rank} result changed at persistence")
        self.validate_immediate_result(
            reopened_result, frozen_validity, result_root=output_dir, repo=root,
            _token=_IMMEDIATE_VALIDATION_TOKEN)
        return reopened_result


def _check_callpoints(
        runner, _runner_type=BoundedCohortRunner,
        _bindings=tuple(
            (owner, name, owner[name])
            for owner, names in (
                (vars(PROPOSER_CAMPAIGN), ("CausalProposalCampaignSession",)),
                (vars(LOCAL_CAMPAIGN), ("LocalVerificationCampaignSession",)),
                (vars(ATTEMPT), ("supervise_scalar_fusion", "supervise_scalar_braiding",
                    "summarize_verified_attempt", "reopen_recorded_verifications")),
                (vars(BRAIDED), ("_validate_attempt_summary",
                    "_validate_parent_join", "_guard_output_directory")),
                (vars(SURVIVOR), ("resolve_braided_survivor_identity_batch",
                    "validate_immediate_batch_result", "_validate_document")),
                (vars(IDENTITY_JOIN), ("_expected_archive_binding",)),
                (vars(L0_CANON), ("load_canon",)),
                (vars(PROPOSAL_ADAPTER), ("_scrubbed_environment",)),
                (vars(DBS), ("validate_scalar_spec",)),
                (vars(PROJECTION), ("scientific_projection",)),
                (globals(), tuple(name for name in globals() if name.startswith("_PRODUCTION_")) +
                    ("execute_search_phase", "verification_invocation_profile",
                    "topology_observation", "identity_occurrence_ids", "execute_identity_batch_phase")),
                (vars(BoundedCohortRunner), tuple(
                    name for name, value in vars(BoundedCohortRunner).items() if callable(value))),
            )
            for name in names)):
    """Reject substituted execution before creating outputs or entering a worker."""
    if (type(runner) is not _runner_type or
            any(owner.get(name) is not expected for owner, name, expected in _bindings) or
            vars(runner) != vars(_runner_type(runner.rank))):
        raise BoundedCohortRejected("bounded cohort production callpoint binding changed")


def main(argv=None):
    parser = argparse.ArgumentParser(description="run or validate one frozen bounded cohort")
    parser.add_argument("--rank", required=True, type=int, choices=(2, 3, 4))
    commands = parser.add_subparsers(dest="command", required=True)
    run_parser = commands.add_parser("run")
    run_parser.add_argument("--output-dir", required=True)
    run_parser.add_argument("--repo", default=REPO)
    validate_parser = commands.add_parser("validate")
    validate_parser.add_argument("result")
    validate_parser.add_argument("--repo", default=REPO)
    arguments = parser.parse_args(argv)
    runner = BoundedCohortRunner(arguments.rank)
    _check_callpoints(runner)
    root = runner._require_repository(arguments.repo)
    if arguments.command == "run":
        document = runner.run(output_dir=arguments.output_dir, repo=root)
    else:
        path = os.path.realpath(arguments.result)
        document, _raw = runner._load_exact(path, "bounded cohort result")
        runner.validate_result(document, result_root=os.path.dirname(path), repo=root)
    print("bounded rank-%s runner: %s (%s)" % (
        runner.rank, document["result_id"], document["body"]["outcome"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
