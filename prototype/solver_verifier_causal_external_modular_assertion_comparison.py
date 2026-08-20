#!/usr/bin/env python3
"""Process-local exact join of one product projection and AnyonWiki S+h row.

Both predecessor executions already own their exact byte/component/runtime
closure. This layer does not copy or persist those closures. It validates the
live objects, derives two normalized complete subjects, and executes the
existing two-path complete-fibre comparator exactly once. An explicit
``replay_execution`` repeats the join for a later admission consumer.
Ordinary result access performs no category algebra.

No result here is category equivalence, source truth, record disposition,
external-error admission, product reproduction, release, or union closure.
"""

from __future__ import annotations

import hashlib
from typing import Any

import anyonwiki_exact_based_ring_fp_derivation as SOURCE_FP
import anyonwiki_exact_based_ring_fp_derivation_independent as SOURCE_FP_I
import anyonwiki_sl2_exact_source_parse_contract as SOURCE_CONTRACT
import anyonwiki_sl2_exact_source_parse_independent_profile as SOURCE_I
import anyonwiki_sl2_exact_source_parse_primary_profile as SOURCE_P
import canonical_identity as CI
import db_schema as DBS
import solver_verifier_causal_product_modular_projection as PRODUCT
import solver_verifier_exact_modular_datum_comparison as COMPARISON
import solver_verifier_exact_modular_datum_comparison_independent as COMPARISON_I


RESULT_KIND = "PROCESS_LOCAL_CAUSAL_EXTERNAL_MODULAR_ASSERTION_COMPARISON"
RESULT_PREFIX = "causal-external-modular-comparison-sha256-"
RESULT_TAG = "autoTQFT-causal-external-modular-comparison@v1"
AUTHORITY = (
    "package_and_source_execution_bound_exact_assertion_candidate_only_no_"
    "category_equivalence_no_record_disposition_no_admission_no_release_no_"
    "writer_no_product_no_union")

_TRUE_FIELDS = (
    "package_bound_product_projection_consumed",
    "source_primary_independent_parse_joined",
    "complete_based_ring_fibre_consumed",
    "all_s_coordinates_compared",
    "all_h_coordinates_compared",
    "comparison_primary_independent_equal",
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


class CausalExternalModularComparisonRejected(ValueError):
    """The exact package/source assertion join is malformed."""


class CausalExternalModularComparisonInapplicable(Exception):
    """The selected source row has no complete exact S+h datum."""


class CausalExternalModularComparisonOperationalUnavailable(RuntimeError):
    """Required live process-local evidence is unavailable."""


def _reject(message: str) -> None:
    raise CausalExternalModularComparisonRejected(message)


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise CausalExternalModularComparisonRejected(
            "comparison value is not exact JSON") from exc


def _sha256(value: Any) -> str:
    return hashlib.sha256(CI.canonical_bytes(value)).hexdigest()


def _content_id(body: dict[str, Any]) -> str:
    return RESULT_PREFIX + hashlib.sha256(
        CI.canonical_bytes([RESULT_TAG, body])).hexdigest()


def _product_context(
        execution: PRODUCT.CausalProductModularProjectionExecution
        ) -> dict[str, Any]:
    if not isinstance(
            execution, PRODUCT.CausalProductModularProjectionExecution):
        _reject("comparison requires a live product-projection execution")
    result = PRODUCT.validate_result(execution.result)
    body = result["body"]
    raw_by_role = {}
    for role in (
            "production_spec_v3", "primary_projection",
            "independent_projection"):
        reference = body[role]
        try:
            raw = execution.artifact_bytes(reference["artifact_id"])
        except PRODUCT.CausalProductModularProjectionRejected as exc:
            raise CausalExternalModularComparisonOperationalUnavailable(
                "product projection direct artifact is unavailable") from exc
        try:
            PRODUCT._reference_matches_raw(
                reference, raw, "product " + role)
        except PRODUCT.CausalProductModularProjectionRejected as exc:
            raise CausalExternalModularComparisonRejected(str(exc)) from exc
        raw_by_role[role] = raw
    try:
        specification = CI.loads_exact_json(
            raw_by_role["production_spec_v3"].decode("utf-8"))
        DBS.validate_spec_v3(specification)
        primary = CI.loads_exact_json(
            raw_by_role["primary_projection"].decode("utf-8"))
        independent = CI.loads_exact_json(
            raw_by_role["independent_projection"].decode("utf-8"))
        product_datum, product_raw = PRODUCT._require_equal_projections(
            primary, independent)
    except (UnicodeDecodeError, ValueError,
            PRODUCT.CausalProductModularProjectionRejected) as exc:
        raise CausalExternalModularComparisonRejected(
            "product projection direct inputs do not exact-join") from exc
    if product_raw != raw_by_role["primary_projection"]:
        _reject("product projection canonical bytes changed")
    try:
        prepared_product_datum = COMPARISON.prepare_product_datum(product_datum)
    except COMPARISON.ExactModularDatumComparisonRejected as exc:
        raise CausalExternalModularComparisonRejected(str(exc)) from exc
    return {
        "projection_id": result["projection_id"],
        "release_package_id": body["release_package"]["artifact_id"],
        "selected_assurance_id": body["selected_assurance"]["artifact_id"],
        "specification_id": body["production_spec_v3"]["artifact_id"],
        "primary_projection_id": body["primary_projection"]["artifact_id"],
        "independent_projection_id": body[
            "independent_projection"]["artifact_id"],
        "subject": {
            "labels": specification["labels"],
            "unit": specification["unit"],
            "N": specification["N"],
            "zero_coefficients_implicit": True,
        },
        "datum": product_datum,
        "prepared_datum": prepared_product_datum,
    }


def _exact_source_datum(
        labels: list[str], unit: str, block: dict[str, Any], vector: dict[str, Any]
        ):
    if (
            block["block_state"] != "PARSED_EXACT" or
            any(row["s_parse_state"] != "PARSED_EXACT"
                for row in block["s_coordinates"]) or
            any(row["parse_state"] != "PARSED_EXACT"
                for row in vector["coordinates"])):
        raise CausalExternalModularComparisonInapplicable(
            "selected source S+h assertion is not exactly parsed")
    datum = {
        "schema": COMPARISON_I.SOURCE_SCHEMA,
        "labels": labels,
        "unit_label": unit,
        "anyonwiki_convention_s": [{
            "row_label": labels[row["row_ordinal"] - 1],
            "column_label": labels[row["column_ordinal"] - 1],
            "exact_value": row["s_exact_value"],
        } for row in block["s_coordinates"]],
        "twist_phases_mod_1": {
            labels[row["coordinate_ordinal"] - 1]: [
                row["exact_value"]["numerator"],
                row["exact_value"]["denominator"],
            ] for row in vector["coordinates"]},
    }
    try:
        prepared = COMPARISON.prepare_source_datum(datum)
        return prepared._value(datum, "SOURCE"), prepared
    except COMPARISON.ExactModularDatumComparisonRejected as exc:
        raise CausalExternalModularComparisonRejected(str(exc)) from exc


def _source_predecessor_context(
        primary: SOURCE_P.AnyonWikiSL2PrimaryParseCandidate,
        independent: SOURCE_I.AnyonWikiSL2IndependentParseCandidate,
        ) -> dict[str, Any]:
    if (
            not isinstance(primary, SOURCE_P.AnyonWikiSL2PrimaryParseCandidate) or
            not isinstance(
                independent, SOURCE_I.AnyonWikiSL2IndependentParseCandidate)):
        _reject("comparison requires live primary and independent source parses")
    primary_receipt = primary.receipt
    independent_receipt = independent.receipt
    primary_artifacts = primary.artifact_closure()
    independent_artifacts = independent.artifact_closure()
    try:
        SOURCE_P._recursive_closure(primary_receipt, primary_artifacts)
        SOURCE_I._recursive_closure(
            independent_receipt, independent_artifacts)
        join = SOURCE_CONTRACT.validate_primary_independent_pair(
            primary_receipt, independent_receipt)
    except (
            SOURCE_P.AnyonWikiSL2PrimaryProfileOperationalUnavailable,
            SOURCE_I.AnyonWikiSL2IndependentProfileOperationalUnavailable,
            SOURCE_CONTRACT.AnyonWikiSL2ExactParseOperationalUnavailable,
            ) as exc:
        raise CausalExternalModularComparisonOperationalUnavailable(
            "source parse predecessor bytes are unavailable") from exc
    except (
            ValueError,
            SOURCE_CONTRACT.AnyonWikiSL2ExactParseDisagreement,
            ) as exc:
        raise CausalExternalModularComparisonRejected(
            "source parse predecessors do not exact-join") from exc
    if any(value is not False for key, value in join.items()
           if key.endswith("_authority")):
        _reject("source parse join escalated authority")

    body = primary_receipt["body"]
    fp_reference = body["bindings"]["exact_based_ring_fp_derivation"]
    try:
        primary_fp_raw = primary_artifacts[fp_reference["artifact_id"]]
        independent_fp_raw = independent_artifacts[fp_reference["artifact_id"]]
    except KeyError as exc:
        raise CausalExternalModularComparisonOperationalUnavailable(
            "source exact N/FP derivation is unavailable") from exc
    if primary_fp_raw != independent_fp_raw:
        _reject("primary and independent source N/FP bytes differ")
    try:
        fp_document = CI.loads_exact_json(primary_fp_raw.decode("utf-8"))
        fp_primary = SOURCE_FP.validate(fp_document)
        fp_independent = SOURCE_FP_I.validate(fp_document)
    except (
            SOURCE_FP.AnyonWikiExactFPDerivationOperationalUnavailable,
            SOURCE_FP_I.AnyonWikiExactFPIndependentOperationalUnavailable,
            ) as exc:
        raise CausalExternalModularComparisonOperationalUnavailable(
            "source exact N/FP validator is unavailable") from exc
    except (UnicodeDecodeError, ValueError) as exc:
        raise CausalExternalModularComparisonRejected(
            "source exact N/FP derivation is invalid") from exc
    if CI.canonical_bytes(fp_primary) != CI.canonical_bytes(fp_independent):
        _reject("source exact N/FP validators disagree")
    fp_body = fp_document["body"]
    return {
        "record_id": body["source_record_id"],
        "primary_receipt_id": primary_receipt["receipt_id"],
        "independent_receipt_id": independent_receipt["receipt_id"],
        "projection_sha256": body["projection_sha256"],
        "exact_fp_derivation_id": fp_reference["artifact_id"],
        "blocks": _copy_exact(body["blocks"]),
        "labels": _copy_exact(fp_body["labels"]),
        "unit": fp_body["unit_label"],
        "subject": {
            "labels": fp_body["labels"],
            "unit": fp_body["unit_label"],
            "N": fp_body["fusion_coefficients"],
            "zero_coefficients_implicit": True,
        },
    }


def _source_pair_context(
        predecessor: dict[str, Any], block_ordinal: int,
        pair_ordinal: int) -> dict[str, Any]:
    if (
            type(block_ordinal) is not int or block_ordinal < 1 or
            type(pair_ordinal) is not int or pair_ordinal < 1):
        _reject("source block and pair ordinals must be positive exact integers")
    blocks = [
        row for row in predecessor["blocks"]
        if row["block_ordinal"] == block_ordinal]
    if len(blocks) != 1:
        _reject("selected source block ordinal is absent or repeated")
    block = blocks[0]
    vectors = [
        row for row in block["h_vectors"]
        if row["pair_ordinal_within_block"] == pair_ordinal]
    if len(vectors) != 1:
        _reject("selected source h-vector ordinal is absent or repeated")
    datum, prepared_datum = _exact_source_datum(
        predecessor["labels"], predecessor["unit"], block, vectors[0])
    return {
        "record_id": predecessor["record_id"],
        "primary_receipt_id": predecessor["primary_receipt_id"],
        "independent_receipt_id": predecessor["independent_receipt_id"],
        "projection_sha256": predecessor["projection_sha256"],
        "exact_fp_derivation_id": predecessor["exact_fp_derivation_id"],
        "source_block_id": block["source_block_id"],
        "block_ordinal": block_ordinal,
        "pair_ordinal": pair_ordinal,
        "subject": _copy_exact(predecessor["subject"]),
        "datum": datum,
        "prepared_datum": prepared_datum,
    }


def _source_context(
        primary: SOURCE_P.AnyonWikiSL2PrimaryParseCandidate,
        independent: SOURCE_I.AnyonWikiSL2IndependentParseCandidate,
        block_ordinal: int, pair_ordinal: int) -> dict[str, Any]:
    predecessor = _source_predecessor_context(primary, independent)
    return _source_pair_context(predecessor, block_ordinal, pair_ordinal)


def _binding(product: dict[str, Any], source: dict[str, Any]) -> dict[str, Any]:
    return {
        "product_projection_id": product["projection_id"],
        "product_release_package_id": product["release_package_id"],
        "product_selected_assurance_id": product["selected_assurance_id"],
        "product_specification_id": product["specification_id"],
        "product_primary_projection_id": product["primary_projection_id"],
        "product_independent_projection_id": product[
            "independent_projection_id"],
        "source_record_id": source["record_id"],
        "source_primary_receipt_id": source["primary_receipt_id"],
        "source_independent_receipt_id": source["independent_receipt_id"],
        "source_projection_sha256": source["projection_sha256"],
        "source_exact_fp_derivation_id": source["exact_fp_derivation_id"],
        "source_block_id": source["source_block_id"],
        "source_block_ordinal": source["block_ordinal"],
        "source_pair_ordinal": source["pair_ordinal"],
        "source_subject_sha256": _sha256(source["subject"]),
        "source_datum_sha256": _sha256(source["datum"]),
        "product_subject_sha256": _sha256(product["subject"]),
        "product_datum_sha256": _sha256(product["datum"]),
    }


def _mint_result(
        binding: dict[str, Any], comparison_value: dict[str, Any]
        ) -> dict[str, Any]:
    try:
        comparison = COMPARISON_I.validate_result(comparison_value)
    except COMPARISON_I.ExactModularDatumIndependentRejected as exc:
        raise CausalExternalModularComparisonRejected(str(exc)) from exc
    if (
            comparison["source_datum_sha256"] != binding[
                "source_datum_sha256"] or
            comparison["product_datum_sha256"] != binding[
                "product_datum_sha256"] or
            comparison["based_ring_fibre_source_subject_sha256"] != binding[
                "source_subject_sha256"] or
            comparison["based_ring_fibre_product_subject_sha256"] != binding[
                "product_subject_sha256"]):
        _reject("exact comparison is detached from its live normalized inputs")
    body = {
        "result_kind": RESULT_KIND,
        "authority": AUTHORITY,
        "binding": _copy_exact(binding),
        "comparison": comparison,
        **{field: True for field in _TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    result = {"comparison_id": _content_id(body), "body": body}
    return validate_result(result)


def validate_result(value: Any) -> dict[str, Any]:
    result = _copy_exact(value)
    if not isinstance(result, dict) or set(result) != {"comparison_id", "body"}:
        _reject("process-local comparison result changed its exact envelope")
    body = result["body"]
    if not isinstance(body, dict) or set(body) != {
            "result_kind", "authority", "binding", "comparison",
            *_TRUE_FIELDS, *_FALSE_FIELDS}:
        _reject("process-local comparison body changed its exact field set")
    if (
            body["result_kind"] != RESULT_KIND or body["authority"] != AUTHORITY or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        _reject("process-local comparison crossed its authority boundary")
    binding = body["binding"]
    expected_binding = {
        "product_projection_id", "product_release_package_id",
        "product_selected_assurance_id", "product_specification_id",
        "product_primary_projection_id", "product_independent_projection_id",
        "source_record_id", "source_primary_receipt_id",
        "source_independent_receipt_id", "source_projection_sha256",
        "source_exact_fp_derivation_id", "source_block_id",
        "source_block_ordinal", "source_pair_ordinal",
        "source_subject_sha256", "source_datum_sha256",
        "product_subject_sha256", "product_datum_sha256",
    }
    integer_keys = {
        "source_block_id", "source_block_ordinal", "source_pair_ordinal"}
    if (
            not isinstance(binding, dict) or set(binding) != expected_binding or
            any(not isinstance(binding[key], str) or not binding[key]
                for key in expected_binding - integer_keys) or
            any(type(binding[key]) is not int or binding[key] < 1
                for key in integer_keys)):
        _reject("process-local comparison binding is malformed")
    for key in (
            "source_projection_sha256", "source_subject_sha256",
            "source_datum_sha256", "product_subject_sha256",
            "product_datum_sha256"):
        digest = binding[key]
        if len(digest) != 64 or any(
                char not in "0123456789abcdef" for char in digest):
            _reject("process-local comparison digest is malformed")
    try:
        comparison = COMPARISON_I.validate_result(body["comparison"])
    except COMPARISON_I.ExactModularDatumIndependentRejected as exc:
        raise CausalExternalModularComparisonRejected(str(exc)) from exc
    if (
            comparison["source_datum_sha256"] != binding[
                "source_datum_sha256"] or
            comparison["product_datum_sha256"] != binding[
                "product_datum_sha256"] or
            comparison["based_ring_fibre_source_subject_sha256"] != binding[
                "source_subject_sha256"] or
            comparison["based_ring_fibre_product_subject_sha256"] != binding[
                "product_subject_sha256"] or
            result["comparison_id"] != _content_id(body)):
        _reject("process-local comparison result is detached from its binding")
    return result


class CausalExternalModularComparisonExecution:
    """Immutable live result retaining the exact predecessor executions."""

    __slots__ = (
        "_result_raw", "_product_execution", "_source_primary",
        "_source_independent")

    def __init__(
            self, result, product_execution, source_primary,
            source_independent, *, _token=None):
        if _token is not _EXECUTION_TOKEN:
            _reject("comparison execution lacks its private factory")
        object.__setattr__(
            self, "_result_raw", CI.canonical_bytes(validate_result(result)))
        object.__setattr__(self, "_product_execution", product_execution)
        object.__setattr__(self, "_source_primary", source_primary)
        object.__setattr__(self, "_source_independent", source_independent)

    def __setattr__(self, _name, _value):
        raise AttributeError("comparison execution is immutable")

    def __reduce__(self):
        raise TypeError("comparison execution is process-local")

    @property
    def result(self):
        return validate_result(CI.loads_exact_json(
            self._result_raw.decode("utf-8")))


_EXECUTION_TOKEN = object()


def _execute_from_contexts(
        product: dict[str, Any], source: dict[str, Any], *,
        product_execution, source_primary, source_independent,
        prepared_fibre=None,
        ) -> CausalExternalModularComparisonExecution:
    try:
        selected_fibre = (
            COMPARISON.prepare_complete_fibre(
                source["subject"], product["subject"])
            if prepared_fibre is None else prepared_fibre)
        comparison = COMPARISON.compare_prepared(
            source["subject"], source["datum"],
            product["subject"], product["datum"], selected_fibre,
            prepared_source_datum=source.get("prepared_datum"),
            prepared_product_datum=product.get("prepared_datum"))
    except COMPARISON.ExactModularDatumComparisonRejected as exc:
        raise CausalExternalModularComparisonRejected(str(exc)) from exc
    result = _mint_result(_binding(product, source), comparison)
    return CausalExternalModularComparisonExecution(
        result, product_execution, source_primary, source_independent,
        _token=_EXECUTION_TOKEN)


def execute_comparison(
        product_execution: PRODUCT.CausalProductModularProjectionExecution,
        source_primary: SOURCE_P.AnyonWikiSL2PrimaryParseCandidate,
        source_independent: SOURCE_I.AnyonWikiSL2IndependentParseCandidate,
        *, source_block_ordinal: int, source_pair_ordinal: int
        ) -> CausalExternalModularComparisonExecution:
    """Execute one package/source comparison without persistence or writing."""
    product = _product_context(product_execution)
    source = _source_context(
        source_primary, source_independent,
        source_block_ordinal, source_pair_ordinal)
    return _execute_from_contexts(
        product, source, product_execution=product_execution,
        source_primary=source_primary, source_independent=source_independent)


def replay_execution(
        execution: CausalExternalModularComparisonExecution
        ) -> dict[str, Any]:
    """Freshly validate both live predecessors and repeat the exact comparison."""
    if not isinstance(execution, CausalExternalModularComparisonExecution):
        _reject("fresh replay requires a live comparison execution")
    previous = execution.result
    binding = previous["body"]["binding"]
    product = _product_context(execution._product_execution)
    source = _source_context(
        execution._source_primary, execution._source_independent,
        binding["source_block_ordinal"], binding["source_pair_ordinal"])
    try:
        comparison = COMPARISON.compare(
            source["subject"], source["datum"],
            product["subject"], product["datum"])
    except COMPARISON.ExactModularDatumComparisonRejected as exc:
        raise CausalExternalModularComparisonRejected(str(exc)) from exc
    replayed = _mint_result(_binding(product, source), comparison)
    if CI.canonical_bytes(replayed) != CI.canonical_bytes(previous):
        _reject("fresh package/source comparison differs from its live result")
    return previous
