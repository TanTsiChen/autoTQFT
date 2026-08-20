#!/usr/bin/env python3
"""Exact primary/independent join for one AnyonWiki ``S+h`` pairing.

The raw-receipt route freshly replays the Python/SymPy/PARI primary result.  The
same-process campaign route consumes immutable factory candidates and avoids
recomputing mathematics that those factories have just executed.  Both routes
validate the bound Julia/Nemo record execution and require exact mathematical
agreement.  The result is a process-local candidate assurance, not a
persistent release or database record and not source/categorifiability/
reproduction/disposition authority.
"""

from __future__ import annotations

import copy
from typing import Any

import anyonwiki_sl2_exact_source_parse_contract as PARSE_CONTRACT
import anyonwiki_sl2_source_datum_validity_independent as INDEPENDENT
import anyonwiki_sl2_source_datum_validity_primary as PRIMARY
import canonical_identity as CI


class AnyonWikiSL2SourceDatumValidityDisagreement(RuntimeError):
    """The exact primary and independent mathematical projections disagree."""


def _artifact(
        reference: dict[str, Any], artifacts: dict[str, bytes], label: str,
) -> dict[str, Any]:
    try:
        raw = artifacts[reference["artifact_id"]]
    except KeyError as exc:
        raise INDEPENDENT.AnyonWikiSL2IndependentValidityOperationalUnavailable(
            label + " is unavailable") from exc
    try:
        value = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise INDEPENDENT.AnyonWikiSL2IndependentValidityRejected(
            label + " is not exact JSON") from exc
    if not isinstance(value, dict):
        raise INDEPENDENT.AnyonWikiSL2IndependentValidityRejected(
            label + " is not an object")
    return value


def _join_validated(
        primary_receipt: dict[str, Any],
        primary_artifacts: dict[str, bytes],
        independent_receipt: dict[str, Any],
        independent_artifacts: dict[str, bytes],
        *, primary_fresh_replay: bool,
) -> dict[str, Any]:
    primary_body = primary_receipt["body"]
    independent_body = independent_receipt["body"]
    subject_fields = (
        "proposition_id", "source_id", "source_record_id",
        "ring_source_key", "rank", "pair_identity")
    if any(primary_body[key] != independent_body[key]
           for key in subject_fields):
        raise AnyonWikiSL2SourceDatumValidityDisagreement(
            "primary and independent validity subjects differ")
    if (
            primary_body["bindings"]["exact_based_ring_fp_derivation"] !=
                independent_body["bindings"][
                    "exact_based_ring_fp_derivation"] or
            primary_body["bindings"]["semantic_profile"] !=
                independent_body["bindings"]["semantic_profile"]):
        raise AnyonWikiSL2SourceDatumValidityDisagreement(
            "primary and independent validity inputs differ")
    primary_parse = _artifact(
        primary_body["bindings"]["primary_parse_receipt"],
        primary_artifacts, "primary exact-parse receipt")
    independent_parse = _artifact(
        independent_body["bindings"]["independent_parse_receipt"],
        independent_artifacts, "independent exact-parse receipt")
    try:
        parse_join = PARSE_CONTRACT.validate_primary_independent_pair(
            primary_parse, independent_parse)
    except PARSE_CONTRACT.AnyonWikiSL2ExactParseDisagreement as exc:
        raise AnyonWikiSL2SourceDatumValidityDisagreement(
            "primary and independent exact source parses differ") from exc
    if (
            primary_body["equation_results"] !=
                independent_body["equation_results"] or
            primary_body["summary"] != independent_body["summary"]):
        raise AnyonWikiSL2SourceDatumValidityDisagreement(
            "primary and independent exact equation results differ")
    if (
            primary_body["bindings"]["checker_component"] ==
                independent_body["bindings"]["checker_component"] or
            primary_body["bindings"]["runtime_manifest"] ==
                independent_body["bindings"]["runtime_manifest"]):
        raise AnyonWikiSL2SourceDatumValidityDisagreement(
            "primary and independent implementations are not distinct")
    return {
        "result_kind": (
            "PROCESS_LOCAL_EXACT_ANYONWIKI_S_H_SOURCE_DATUM_VALIDITY_JOIN"),
        "proposition_id": primary_body["proposition_id"],
        "source_id": primary_body["source_id"],
        "source_record_id": primary_body["source_record_id"],
        "ring_source_key": primary_body["ring_source_key"],
        "rank": primary_body["rank"],
        "pair_identity": copy.deepcopy(primary_body["pair_identity"]),
        "primary_receipt_id": primary_receipt["receipt_id"],
        "independent_receipt_id": independent_receipt["receipt_id"],
        "source_parse_projection_sha256": parse_join["projection_sha256"],
        "equation_results": copy.deepcopy(primary_body["equation_results"]),
        "summary": copy.deepcopy(primary_body["summary"]),
        "all_fourteen_equations_retained": True,
        "primary_independent_exact_projection_agreement": True,
        "primary_mathematics_freshly_replayed_by_join": primary_fresh_replay,
        "primary_factory_evaluation_bound": True,
        "independent_record_execution_bound_and_validated": True,
        "persistent_assurance_artifact_created": False,
        "source_value_truth_authority": False,
        "source_correctness_authority": False,
        "categorifiability_authority": False,
        "category_identity_authority": False,
        "blind_product_reproduction_authority": False,
        "category_mapping_authority": False,
        "category_equivalence_authority": False,
        "compatible_mapping_fibre_authority": False,
        "external_error_authority": False,
        "record_disposition_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "novelty_authority": False,
        "census_authority": False,
        "genesis_authority": False,
        "union_authority": False,
    }


def validate_primary_independent_pair(
        primary_receipt: dict[str, Any],
        primary_artifacts: dict[str, bytes],
        independent_receipt: dict[str, Any],
        independent_artifacts: dict[str, bytes],
) -> dict[str, Any]:
    """Freshly replay a stored primary result before the exact join."""
    PRIMARY.validate_with_artifacts(primary_receipt, primary_artifacts)
    INDEPENDENT.validate_with_artifacts(
        independent_receipt, independent_artifacts)
    return _join_validated(
        primary_receipt, primary_artifacts,
        independent_receipt, independent_artifacts,
        primary_fresh_replay=True)


def join_built_candidates(
        primary_candidate: PRIMARY.AnyonWikiSL2SourceDatumValidityCandidate,
        independent_candidate:
            INDEPENDENT.AnyonWikiSL2IndependentValidityCandidate,
) -> dict[str, Any]:
    """Join exact same-process factory outputs without recomputing algebra.

    Both constructors have already executed their complete mathematics,
    validated the record-wide independent execution, and sealed exact
    receipt/closure bytes.  This live-campaign route checks the immutable
    per-pair envelopes and every exact cross-path join, but deliberately does
    not revalidate the same record-wide execution once per physical pair or
    run primary algebra a second time.  Persisted/raw inputs must use
    :func:`validate_primary_independent_pair` instead.
    """
    if type(primary_candidate) is not (
            PRIMARY.AnyonWikiSL2SourceDatumValidityCandidate):
        raise INDEPENDENT.AnyonWikiSL2IndependentValidityRejected(
            "live join requires a primary factory candidate")
    if type(independent_candidate) is not (
            INDEPENDENT.AnyonWikiSL2IndependentValidityCandidate):
        raise INDEPENDENT.AnyonWikiSL2IndependentValidityRejected(
            "live join requires an independent factory candidate")
    primary_receipt = primary_candidate.receipt
    primary_artifacts = primary_candidate.artifact_closure()
    independent_receipt = independent_candidate.receipt
    independent_artifacts = independent_candidate.artifact_closure()
    PRIMARY.validate_receipt(primary_receipt)
    PRIMARY._recursive_closure(primary_receipt, primary_artifacts)
    INDEPENDENT.validate_receipt(independent_receipt)
    return _join_validated(
        primary_receipt, primary_artifacts,
        independent_receipt, independent_artifacts,
        primary_fresh_replay=False)


def science_result_projection(result: dict[str, Any]) -> dict[str, Any]:
    """Return the implementation-independent exact mathematical projection.

    Receipt and component identities deliberately do not enter this
    projection: legitimate checker-byte changes must not change the identity
    of an otherwise identical source subject and fourteen-equation result.
    The implementation-bound campaign digest separately retains those IDs.
    """
    if (
            result.get("result_kind") !=
                "PROCESS_LOCAL_EXACT_ANYONWIKI_S_H_SOURCE_DATUM_VALIDITY_JOIN" or
            result.get("primary_independent_exact_projection_agreement") is
                not True or
            result.get("all_fourteen_equations_retained") is not True or
            any(value is not False for key, value in result.items()
                if key.endswith("_authority"))):
        raise AnyonWikiSL2SourceDatumValidityDisagreement(
            "science projection requires an exact no-authority join")
    return copy.deepcopy({
        "proposition_id": result["proposition_id"],
        "source_id": result["source_id"],
        "source_record_id": result["source_record_id"],
        "ring_source_key": result["ring_source_key"],
        "rank": result["rank"],
        "pair_identity": result["pair_identity"],
        "source_parse_projection_sha256": result[
            "source_parse_projection_sha256"],
        "equation_results": result["equation_results"],
        "summary": result["summary"],
    })


def implementation_result_projection(result: dict[str, Any]) -> dict[str, Any]:
    """Return the science projection plus exact checker receipt identities."""
    projection = science_result_projection(result)
    projection["primary_receipt_id"] = result["primary_receipt_id"]
    projection["independent_receipt_id"] = result["independent_receipt_id"]
    return projection
