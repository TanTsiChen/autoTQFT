"""Complete exact unit/dual-preserving based-ring isomorphism fibre.

The primary path uses the exact coloured-tensor graph and complete group coset. The separate
``solver_verifier_complete_based_ring_isomorphism_independent`` implementation
uses fixed-order backtracking, necessary partial-assignment constraints and a
complete tensor check at surviving leaves. Both compute the entire fibre;
neither materializes every colour-block bijection. Exact agreement is required,
but this is distinct implementation evidence, not an unpruned second algorithm.
Neither modular-data agreement nor a based-ring isomorphism is promoted to
category equivalence.
"""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Callable

from autotqft.evidence import exact_json as CI
from autotqft.identity import spine as SPINE
import solver_verifier_complete_based_ring_isomorphism_independent as INDEPENDENT


SCHEMA = INDEPENDENT.SCHEMA
PROFILE = INDEPENDENT.PROFILE


class CompleteBasedRingIsomorphismRejected(ValueError):
    """One exact subject or the two-path complete fibre is malformed."""


def _reject(message: str) -> None:
    raise CompleteBasedRingIsomorphismRejected(message)


def _fibre_claim(result):
    """The checked mathematical result, not an algorithm's search telemetry."""
    return {key: value for key, value in result.items() if key not in {
        "enumerated_candidate_bijection_count",
        "independent_enumerated_candidate_bijection_count"}}


def _complete_primary(
        source: dict[str, Any], product: dict[str, Any], *,
        progress: Callable[[dict[str, Any]], Any] | None = None,
        ) -> dict[str, Any]:
    """Primary search on the two inputs checked by the public fibre boundary."""
    source_labels = source["labels"]
    product_labels = product["labels"]
    tables = [
        [[[parsed["tensor"].get((a,b,c),0) for c in parsed["labels"]]
          for b in parsed["labels"]] for a in parsed["labels"]]
        for parsed in (source, product)]
    images = SPINE.based_ring_isomorphisms(
        *tables, source_labels.index(source["unit"]), product_labels.index(product["unit"]),
        progress=progress)
    solutions = [{label: product_labels[row[i]] for i, label in enumerate(source_labels)}
                 for row in images]
    positions = {label: index for index, label in enumerate(product_labels)}
    solutions.sort(key=lambda mapping: tuple(
        positions[mapping[label]] for label in source_labels))
    body = {
        "schema": SCHEMA,
        "profile": PROFILE,
        "source_subject_sha256": INDEPENDENT._subject_digest(
            source["document"]),
        "product_subject_sha256": INDEPENDENT._subject_digest(
            product["document"]),
        "source_labels": list(source_labels),
        "product_labels": list(product_labels),
        "source_unit": source["unit"],
        "product_unit": product["unit"],
        "complete_mapping_fibre": [
            INDEPENDENT._mapping_row(source_labels, mapping)
            for mapping in solutions],
        "mapping_count": len(solutions),
        "enumerated_candidate_bijection_count": len(solutions),
        "all_unit_constraints_checked": True,
        "all_dual_constraints_checked": True,
        "all_fusion_coefficients_checked": True,
        "complete_fibre_enumerated": True,
        "external_source_values_used": False,
        "category_equivalence_authority": False,
        "external_mapping_authority": False,
        "record_disposition_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    try:
        return INDEPENDENT.validate_result(body)
    except INDEPENDENT.CompleteBasedRingIndependentRejected as exc:
        raise CompleteBasedRingIsomorphismRejected(str(exc)) from exc


def enumerate_complete_fibre(
        source_subject: Any, product_subject: Any, *,
        progress: Callable[[dict[str, Any]], Any] | None = None,
        with_duals: bool = False,
        ) -> dict[str, Any] | tuple[dict[str, Any], dict[str, dict[str, str]]]:
    """Check both inputs once, then require both complete searches to agree.

    The two searches already share the exact N-axiom validator. Reusing its
    checked values inside this call is not independent algorithmic evidence
    or a persistent cache. The searches receive separate mutable copies.
    Optional dual maps come from the original checked inputs;
    ordinary callers still receive the unchanged complete fibre result.
    """
    try:
        source = INDEPENDENT._subject(source_subject)
        product = INDEPENDENT._subject(product_subject)
        duals = {"source": dict(source["dual"]), "product": dict(product["dual"])} if with_duals else None
        primary = _complete_primary(deepcopy(source), deepcopy(product), progress=progress)
        independent = INDEPENDENT._reconstruct(source, product, progress=progress)
    except INDEPENDENT.CompleteBasedRingIndependentRejected as exc:
        raise CompleteBasedRingIsomorphismRejected(str(exc)) from exc
    # Candidate-count telemetry is algorithm-specific; every scientific field
    # must agree exactly.  It is retained separately and grants no authority.
    primary_count = primary["enumerated_candidate_bijection_count"]
    independent_count = independent["enumerated_candidate_bijection_count"]
    if _fibre_claim(primary) != _fibre_claim(independent):
        _reject("primary and independent complete based-ring fibres disagree")
    result = dict(primary)
    result["enumerated_candidate_bijection_count"] = primary_count
    result["independent_enumerated_candidate_bijection_count"] = independent_count
    result["primary_independent_exact_fibre_equal"] = True
    result = validate_result(result)
    if with_duals:
        return result, duals
    return result


def validate_result(value: Any) -> dict[str, Any]:
    try:
        result = CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise CompleteBasedRingIsomorphismRejected(
            "two-path complete fibre is not exact JSON") from exc
    if not {"independent_enumerated_candidate_bijection_count",
            "primary_independent_exact_fibre_equal"}.issubset(result):
        _reject("two-path complete fibre changed its exact field set")
    base = {key: result[key] for key in result if key not in {
        "independent_enumerated_candidate_bijection_count",
        "primary_independent_exact_fibre_equal"}}
    try:
        INDEPENDENT.validate_result(base)
    except INDEPENDENT.CompleteBasedRingIndependentRejected as exc:
        raise CompleteBasedRingIsomorphismRejected(str(exc)) from exc
    count = result["independent_enumerated_candidate_bijection_count"]
    if (
            type(count) is not int or count < result["mapping_count"] or
            result["primary_independent_exact_fibre_equal"] is not True):
        _reject("two-path enumeration accounting changed")
    return result


def replay_result(
        value: Any, source_subject: Any, product_subject: Any) -> dict[str, Any]:
    """Reprove the complete fibre; retain, but do not reprove, search telemetry.

    Both searches still run completely. Their implementation-specific candidate
    counts need not reproduce a prior algorithm's counts. Input bindings, full
    mappings, completeness and every authority boundary must agree exactly.
    """
    result = validate_result(value)
    replayed = enumerate_complete_fibre(source_subject, product_subject)
    if _fibre_claim(result) != _fibre_claim(replayed):
        _reject("stored complete fibre differs from fresh two-path replay")
    return result
