#!/usr/bin/env python3
"""Stream one explicit product denominator over the complete AnyonWiki S+h lane.

The product denominator is the exact level-R routing domain derived from one
live causal release package: every eligible assurance is either represented by
one exact modular projection execution or by a typed-inapplicable routing row.
The source denominator is the exact common primary/independent supported-record
domain and every physical S+h pairing within it.

This process-local diagnostic measures current scientific capability.  It does
not persist evidence or grant source truth, reproduction, mapping, category
equivalence, external-error, disposition, admission, release, writer, product,
census, novelty, genesis, or union authority.
"""

from __future__ import annotations

from collections import Counter
import copy
import string
from typing import Any

import anyonwiki_sl2_exact_source_parse_independent_profile as SOURCE_I
import anyonwiki_sl2_exact_source_parse_primary_profile as SOURCE_P
import canonical_identity as CI
import solver_verifier_causal_external_modular_assertion_comparison as JOIN
import solver_verifier_causal_product_modular_projection as PRODUCT


RESULT_KIND = "PROCESS_LOCAL_EXTERNAL_MODULAR_COVERAGE_CAMPAIGN"
AUTHORITY = (
    "explicit_current_product_and_source_denominators_candidate_only_no_"
    "reproduction_no_mapping_no_disposition_no_release_no_product")

_TRUE_FIELDS = (
    "product_route_denominator_accounted",
    "source_primary_independent_domain_equal",
    "every_source_assertion_accounted",
    "every_applicable_source_product_pair_compared",
    "complete_fibre_reused_only_by_exact_subject_identity",
)
_FALSE_FIELDS = (
    "persistent_artifact_claimed",
    "durable_replay_authority",
    "source_value_truth_authority",
    "source_correctness_authority",
    "source_datum_validity_result_authority",
    "blind_product_reproduction_authority",
    "category_mapping_authority",
    "category_equivalence_authority",
    "external_error_authority",
    "record_disposition_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "novelty_authority",
    "scientific_census_authority",
    "genesis_authority",
    "external_union_authority",
)

_PRODUCT_STATES = {
    "EXACT_MODULAR_PROJECTION", "TYPED_INAPPLICABLE"}
_COMPARISON_OUTCOMES = {
    "BASED_RING_NONISOMORPHIC", "COMPATIBLE_FIBRE",
    "EXACT_ASSERTION_NONMATCH"}
_COVERAGE_STATES = {
    "COVERED_BY_CURRENT_PRODUCT_DENOMINATOR",
    "EXACT_NONMATCH_TO_CURRENT_PRODUCT_DENOMINATOR",
    "NO_ISOMORPHIC_BASED_RING_IN_CURRENT_PRODUCT_DENOMINATOR",
    "NO_EXACT_MODULAR_PRODUCT_IN_DENOMINATOR",
    "SOURCE_EXACT_DATUM_UNAVAILABLE",
}


class ExternalModularCoverageCampaignRejected(ValueError):
    """One exact denominator, predecessor, or result is malformed."""


class ExternalModularCoverageCampaignOperationalUnavailable(RuntimeError):
    """One required live process-local input is unavailable."""


def _reject(message: str) -> None:
    raise ExternalModularCoverageCampaignRejected(message)


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise ExternalModularCoverageCampaignRejected(
            "campaign value is not exact JSON") from exc


def _is_sha256(value: Any) -> bool:
    return (
        isinstance(value, str) and len(value) == 64 and
        all(character in string.hexdigits for character in value))


def _product_denominator(
        resolved_package, domain_rows, product_executions):
    try:
        eligible = PRODUCT.eligible_r_assurance_ids(resolved_package)
        package_id = resolved_package.document["package_id"]
    except (ValueError, RuntimeError, KeyError) as exc:
        raise ExternalModularCoverageCampaignRejected(
            "campaign product package is not a loaded exact denominator") from exc
    rows = _copy_exact(list(domain_rows))
    if (
            any(not isinstance(row, dict) or set(row) != {
                "assurance_id", "state", "projection_id"} for row in rows) or
            [row["assurance_id"] for row in rows] != list(eligible) or
            any(row["state"] not in _PRODUCT_STATES for row in rows) or
            any(
                (row["state"] == "EXACT_MODULAR_PROJECTION") !=
                isinstance(row["projection_id"], str)
                for row in rows) or
            any(
                row["state"] == "TYPED_INAPPLICABLE" and
                row["projection_id"] is not None for row in rows)):
        _reject("product route denominator is not the exact eligible partition")

    executions = tuple(product_executions)
    contexts = []
    for execution in executions:
        try:
            context = JOIN._product_context(execution)
        except JOIN.CausalExternalModularComparisonOperationalUnavailable as exc:
            raise ExternalModularCoverageCampaignOperationalUnavailable(
                "product denominator execution is unavailable") from exc
        except JOIN.CausalExternalModularComparisonRejected as exc:
            raise ExternalModularCoverageCampaignRejected(str(exc)) from exc
        if context["release_package_id"] != package_id:
            _reject("product projection belongs to another release package")
        contexts.append((execution, context))
    assurance_ids = [row["selected_assurance_id"] for _, row in contexts]
    projection_ids = [row["projection_id"] for _, row in contexts]
    if (
            len(assurance_ids) != len(set(assurance_ids)) or
            len(projection_ids) != len(set(projection_ids)) or
            assurance_ids != [
                row["assurance_id"] for row in rows
                if row["state"] == "EXACT_MODULAR_PROJECTION"] or
            projection_ids != [
                row["projection_id"] for row in rows
                if row["state"] == "EXACT_MODULAR_PROJECTION"]):
        _reject("product executions do not exactly realize the positive domain")
    summary = {
        "release_package_id": package_id,
        "eligible_r_assurance_count": len(rows),
        "exact_modular_projection_count": len(contexts),
        "typed_inapplicable_count": sum(
            row["state"] == "TYPED_INAPPLICABLE" for row in rows),
        "rows": rows,
    }
    return summary, contexts


def _coverage_state(comparisons: list[dict[str, Any]]) -> str:
    if not comparisons:
        return "NO_EXACT_MODULAR_PRODUCT_IN_DENOMINATOR"
    outcomes = [row["outcome"] for row in comparisons]
    if "COMPATIBLE_FIBRE" in outcomes:
        return "COVERED_BY_CURRENT_PRODUCT_DENOMINATOR"
    if "EXACT_ASSERTION_NONMATCH" in outcomes:
        return "EXACT_NONMATCH_TO_CURRENT_PRODUCT_DENOMINATOR"
    if set(outcomes) == {"BASED_RING_NONISOMORPHIC"}:
        return "NO_ISOMORPHIC_BASED_RING_IN_CURRENT_PRODUCT_DENOMINATOR"
    _reject("source assertion comparisons do not determine one exact state")


def _validate_result(value: Any) -> dict[str, Any]:
    result = _copy_exact(value)
    expected = {
        "result_kind", "authority", "product_denominator",
        "source_denominator", "assertion_results", "outcome_counts",
        "exact_comparison_count", "complete_fibre_preparation_count",
        *_TRUE_FIELDS, *_FALSE_FIELDS}
    if (
            not isinstance(result, dict) or set(result) != expected or
            result["result_kind"] != RESULT_KIND or
            result["authority"] != AUTHORITY or
            any(result[field] is not True for field in _TRUE_FIELDS) or
            any(result[field] is not False for field in _FALSE_FIELDS)):
        _reject("campaign result changed its process-local authority boundary")
    product = result["product_denominator"]
    if (
            not isinstance(product, dict) or set(product) != {
                "release_package_id", "eligible_r_assurance_count",
                "exact_modular_projection_count", "typed_inapplicable_count",
                "rows"} or
            any(type(product[key]) is not int or product[key] < 0 for key in (
                "eligible_r_assurance_count", "exact_modular_projection_count",
                "typed_inapplicable_count")) or
            not isinstance(product["release_package_id"], str) or
            not product["release_package_id"] or
            not isinstance(product["rows"], list) or
            product["eligible_r_assurance_count"] != len(product["rows"]) or
            product["eligible_r_assurance_count"] !=
            product["exact_modular_projection_count"] +
            product["typed_inapplicable_count"]):
        _reject("campaign product denominator accounting changed")
    product_rows = product["rows"]
    if (
            any(not isinstance(row, dict) or set(row) != {
                "assurance_id", "state", "projection_id"} for row in product_rows) or
            any(not isinstance(row["assurance_id"], str) or
                not row["assurance_id"] for row in product_rows) or
            len({row["assurance_id"] for row in product_rows}) !=
            len(product_rows) or
            any(row["state"] not in _PRODUCT_STATES for row in product_rows) or
            any(
                row["state"] == "EXACT_MODULAR_PROJECTION" and
                (not isinstance(row["projection_id"], str) or
                 not row["projection_id"])
                for row in product_rows) or
            any(
                row["state"] == "TYPED_INAPPLICABLE" and
                row["projection_id"] is not None
                for row in product_rows) or
            len({row["projection_id"] for row in product_rows
                 if row["state"] == "EXACT_MODULAR_PROJECTION"}) !=
            product["exact_modular_projection_count"]):
        _reject("campaign product denominator rows changed")
    exact_product_rows = [
        (ordinal, row["projection_id"], row["assurance_id"])
        for ordinal, row in enumerate(
            (row for row in product_rows
             if row["state"] == "EXACT_MODULAR_PROJECTION"), start=1)]
    source = result["source_denominator"]
    assertions = result["assertion_results"]
    if (
            not isinstance(source, dict) or set(source) != {
                "record_ids", "record_count", "assertion_count"} or
            not isinstance(source["record_ids"], list) or
            any(not isinstance(record_id, str) or not record_id
                for record_id in source["record_ids"]) or
            len(source["record_ids"]) != len(set(source["record_ids"])) or
            type(source["record_count"]) is not int or
            type(source["assertion_count"]) is not int or
            source["record_count"] != len(source["record_ids"]) or
            not isinstance(assertions, list) or
            source["assertion_count"] != len(assertions) or
            [row.get("assertion_ordinal") for row in assertions] != list(
                range(1, len(assertions) + 1))):
        _reject("campaign source denominator accounting changed")
    seen = set()
    seen_comparison_ids = set()
    computed_counts = Counter()
    comparison_count = 0
    for row in assertions:
        required = {
            "assertion_ordinal", "source_record_id", "source_block_id",
            "source_block_ordinal", "source_pair_ordinal",
            "source_primary_receipt_id", "source_independent_receipt_id",
            "source_state", "source_datum_sha256", "comparisons",
            "coverage_state"}
        key = (
            row.get("source_record_id"), row.get("source_block_id"),
            row.get("source_block_ordinal"), row.get("source_pair_ordinal"))
        if (
                not isinstance(row, dict) or set(row) != required or
                key in seen or row["source_record_id"] not in source["record_ids"] or
                not isinstance(row["source_primary_receipt_id"], str) or
                not row["source_primary_receipt_id"] or
                not isinstance(row["source_independent_receipt_id"], str) or
                not row["source_independent_receipt_id"] or
                any(type(row[field]) is not int or row[field] < 1 for field in (
                    "assertion_ordinal", "source_block_id",
                    "source_block_ordinal", "source_pair_ordinal")) or
                row["source_state"] not in {
                    "EXACT_SOURCE_DATUM", "SOURCE_EXACT_DATUM_UNAVAILABLE"} or
                row["coverage_state"] not in _COVERAGE_STATES or
                not isinstance(row["comparisons"], list)):
            _reject("one campaign assertion row is malformed or repeated")
        seen.add(key)
        if row["source_state"] == "SOURCE_EXACT_DATUM_UNAVAILABLE":
            if (
                    row["source_datum_sha256"] is not None or
                    row["comparisons"] or
                    row["coverage_state"] != "SOURCE_EXACT_DATUM_UNAVAILABLE"):
                _reject("unavailable source datum was promoted to a comparison")
        else:
            if (
                    not _is_sha256(row["source_datum_sha256"]) or
                    len(row["comparisons"]) != product[
                        "exact_modular_projection_count"] or
                    row["coverage_state"] != _coverage_state(row["comparisons"])):
                _reject("exact source datum has incomplete product accounting")
        observed_product_rows = []
        for comparison in row["comparisons"]:
            if (
                    not isinstance(comparison, dict) or set(comparison) != {
                        "product_ordinal", "product_projection_id",
                        "product_assurance_id", "comparison_id", "outcome",
                        "based_ring_mapping_count", "compatible_mapping_count"} or
                    type(comparison["product_ordinal"]) is not int or
                    comparison["product_ordinal"] < 1 or
                    not isinstance(comparison["product_projection_id"], str) or
                    not comparison["product_projection_id"] or
                    not isinstance(comparison["product_assurance_id"], str) or
                    not comparison["product_assurance_id"] or
                    not isinstance(comparison["comparison_id"], str) or
                    not comparison["comparison_id"] or
                    comparison["comparison_id"] in seen_comparison_ids or
                    comparison["outcome"] not in _COMPARISON_OUTCOMES or
                    any(type(comparison[field]) is not int or
                        comparison[field] < 0 for field in (
                            "based_ring_mapping_count",
                            "compatible_mapping_count"))):
                _reject("one compact source/product comparison is malformed")
            seen_comparison_ids.add(comparison["comparison_id"])
            observed_product_rows.append((
                comparison["product_ordinal"],
                comparison["product_projection_id"],
                comparison["product_assurance_id"]))
            if (
                    (comparison["outcome"] == "BASED_RING_NONISOMORPHIC" and
                     (comparison["based_ring_mapping_count"] != 0 or
                      comparison["compatible_mapping_count"] != 0)) or
                    (comparison["outcome"] == "COMPATIBLE_FIBRE" and
                     (comparison["based_ring_mapping_count"] < 1 or
                      comparison["compatible_mapping_count"] < 1)) or
                    (comparison["outcome"] == "EXACT_ASSERTION_NONMATCH" and
                     (comparison["based_ring_mapping_count"] < 1 or
                      comparison["compatible_mapping_count"] != 0))):
                _reject("one compact comparison contradicts its exact outcome")
        if (
                row["source_state"] == "EXACT_SOURCE_DATUM" and
                observed_product_rows != exact_product_rows):
            _reject("one source assertion changed the exact product denominator")
        comparison_count += len(row["comparisons"])
        computed_counts[row["coverage_state"]] += 1
    if (
            result["outcome_counts"] != dict(sorted(computed_counts.items())) or
            type(result["exact_comparison_count"]) is not int or
            result["exact_comparison_count"] != comparison_count or
            type(result["complete_fibre_preparation_count"]) is not int or
            not 0 <= result["complete_fibre_preparation_count"] <=
            comparison_count):
        _reject("campaign aggregate accounting changed")
    return result


def _campaign_inputs(
        resolved_package, product_domain_rows, product_executions,
        primary_session: SOURCE_P.AnyonWikiSL2PrimaryParseSession,
        independent_session: SOURCE_I.AnyonWikiSL2IndependentParseSession,
        ):
    if (
            not isinstance(primary_session, SOURCE_P.AnyonWikiSL2PrimaryParseSession) or
            not isinstance(
                independent_session,
                SOURCE_I.AnyonWikiSL2IndependentParseSession)):
        _reject("campaign requires live primary and independent source sessions")
    product_summary, products = _product_denominator(
        resolved_package, product_domain_rows, product_executions)
    primary_ids = primary_session.supported_record_ids()
    independent_ids = independent_session.supported_record_ids()
    if primary_ids != independent_ids or len(primary_ids) != len(set(primary_ids)):
        _reject("primary and independent source denominators differ")
    return (
        product_summary, products, primary_ids,
        primary_session, independent_session)


def _execute_campaign(
        product_summary, products, primary_ids, primary_session,
        independent_session) -> dict[str, Any]:
    assertion_results = []
    coverage_counts = Counter()
    exact_comparison_count = 0
    fibre_cache = {}
    assertion_ordinal = 0
    for record_id in primary_ids:
        try:
            primary = primary_session.build(record_id)
            independent = independent_session.build(record_id)
            predecessor = JOIN._source_predecessor_context(primary, independent)
        except (
                SOURCE_P.AnyonWikiSL2PrimaryProfileOperationalUnavailable,
                SOURCE_I.AnyonWikiSL2IndependentProfileOperationalUnavailable,
                JOIN.CausalExternalModularComparisonOperationalUnavailable,
                ) as exc:
            raise ExternalModularCoverageCampaignOperationalUnavailable(
                "source denominator predecessor is unavailable") from exc
        except (ValueError, JOIN.CausalExternalModularComparisonRejected) as exc:
            raise ExternalModularCoverageCampaignRejected(str(exc)) from exc
        if predecessor["record_id"] != record_id:
            _reject("source predecessor changed the selected record")
        for block in predecessor["blocks"]:
            for vector in block["h_vectors"]:
                assertion_ordinal += 1
                block_ordinal = block["block_ordinal"]
                pair_ordinal = vector["pair_ordinal_within_block"]
                base = {
                    "assertion_ordinal": assertion_ordinal,
                    "source_record_id": record_id,
                    "source_block_id": block["source_block_id"],
                    "source_block_ordinal": block_ordinal,
                    "source_pair_ordinal": pair_ordinal,
                    "source_primary_receipt_id": predecessor[
                        "primary_receipt_id"],
                    "source_independent_receipt_id": predecessor[
                        "independent_receipt_id"],
                }
                try:
                    source = JOIN._source_pair_context(
                        predecessor, block_ordinal, pair_ordinal)
                except JOIN.CausalExternalModularComparisonInapplicable:
                    row = {
                        **base,
                        "source_state": "SOURCE_EXACT_DATUM_UNAVAILABLE",
                        "source_datum_sha256": None,
                        "comparisons": [],
                        "coverage_state": "SOURCE_EXACT_DATUM_UNAVAILABLE",
                    }
                    assertion_results.append(row)
                    coverage_counts[row["coverage_state"]] += 1
                    continue
                comparisons = []
                for product_ordinal, (execution, product) in enumerate(
                        products, start=1):
                    cache_key = (
                        JOIN._sha256(source["subject"]),
                        JOIN._sha256(product["subject"]))
                    prepared = fibre_cache.get(cache_key)
                    if prepared is None:
                        prepared = JOIN.COMPARISON.prepare_complete_fibre(
                            source["subject"], product["subject"])
                        fibre_cache[cache_key] = prepared
                    joined = JOIN._execute_from_contexts(
                        product, source, product_execution=execution,
                        source_primary=primary, source_independent=independent,
                        prepared_fibre=prepared)
                    comparison_result = joined.result
                    comparison = comparison_result["body"]["comparison"]
                    comparisons.append({
                        "product_ordinal": product_ordinal,
                        "product_projection_id": product["projection_id"],
                        "product_assurance_id": product[
                            "selected_assurance_id"],
                        "comparison_id": comparison_result["comparison_id"],
                        "outcome": comparison["outcome"],
                        "based_ring_mapping_count": comparison[
                            "based_ring_mapping_count"],
                        "compatible_mapping_count": comparison[
                            "compatible_mapping_count"],
                    })
                    exact_comparison_count += 1
                    del joined
                state = _coverage_state(comparisons)
                row = {
                    **base,
                    "source_state": "EXACT_SOURCE_DATUM",
                    "source_datum_sha256": JOIN._sha256(source["datum"]),
                    "comparisons": comparisons,
                    "coverage_state": state,
                }
                assertion_results.append(row)
                coverage_counts[state] += 1
        del predecessor
        del primary
        del independent

    result = {
        "result_kind": RESULT_KIND,
        "authority": AUTHORITY,
        "product_denominator": product_summary,
        "source_denominator": {
            "record_ids": list(primary_ids),
            "record_count": len(primary_ids),
            "assertion_count": len(assertion_results),
        },
        "assertion_results": assertion_results,
        "outcome_counts": dict(sorted(coverage_counts.items())),
        "exact_comparison_count": exact_comparison_count,
        "complete_fibre_preparation_count": len(fibre_cache),
        **{field: True for field in _TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    return _validate_result(result)


def run_campaign(
        resolved_package, product_domain_rows, product_executions,
        primary_session: SOURCE_P.AnyonWikiSL2PrimaryParseSession,
        independent_session: SOURCE_I.AnyonWikiSL2IndependentParseSession,
        ) -> dict[str, Any]:
    """Execute one complete process-local denominator cross-comparison."""
    return _execute_campaign(*_campaign_inputs(
        resolved_package, product_domain_rows, product_executions,
        primary_session, independent_session))


def run_campaign_with_live_independent_worker(
        resolved_package, product_domain_rows, product_executions,
        primary_session: SOURCE_P.AnyonWikiSL2PrimaryParseSession,
        independent_session: SOURCE_I.AnyonWikiSL2IndependentParseSession,
        ) -> dict[str, Any]:
    """Run the same complete campaign while amortizing Julia startup only."""
    inputs = _campaign_inputs(
        resolved_package, product_domain_rows, product_executions,
        primary_session, independent_session)
    try:
        with independent_session.live_record_stream():
            return _execute_campaign(*inputs)
    except SOURCE_I.AnyonWikiSL2IndependentProfileOperationalUnavailable as exc:
        raise ExternalModularCoverageCampaignOperationalUnavailable(
            "live independent source stream is unavailable") from exc
