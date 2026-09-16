"""Complete exact unit/dual-preserving based-ring isomorphism fibre.

The primary path uses minimum-domain constraint backtracking. The separate
``solver_verifier_complete_based_ring_isomorphism_independent`` implementation
uses fixed-order backtracking, necessary partial-assignment constraints and a
complete tensor check at surviving leaves. Both compute the entire fibre;
neither materializes every colour-block bijection. Exact agreement is required,
but this is distinct implementation evidence, not an unpruned second algorithm.
Neither modular-data agreement nor a based-ring isomorphism is promoted to
category equivalence.
"""

from __future__ import annotations

from collections import Counter
from copy import deepcopy
import math
from typing import Any, Callable

from autotqft.evidence import exact_json as CI
import solver_verifier_complete_based_ring_isomorphism_independent as INDEPENDENT


SCHEMA = INDEPENDENT.SCHEMA
PROFILE = INDEPENDENT.PROFILE
_PRIMARY_PROGRESS_CHUNK = 1 << 14


class CompleteBasedRingIsomorphismRejected(ValueError):
    """One exact subject or the two-path complete fibre is malformed."""


def _reject(message: str) -> None:
    raise CompleteBasedRingIsomorphismRejected(message)


def _colour(parsed: dict[str, Any], label: str) -> tuple[Any, ...]:
    labels = parsed["labels"]
    n = parsed["tensor"]
    left = [[n.get((label, b, c), 0) for c in labels] for b in labels]
    right = [[n.get((b, label, c), 0) for c in labels] for b in labels]
    return (
        label == parsed["unit"], parsed["dual"][label] == label,
        tuple(sorted(value for row in left for value in row)),
        tuple(sorted(value for row in right for value in row)),
        tuple(sorted(sum(row) for row in left)),
        tuple(sorted(sum(row) for row in right)),
    )


def _complete_primary(
        source: dict[str, Any], product: dict[str, Any], *,
        progress: Callable[[dict[str, Any]], Any] | None = None,
        ) -> dict[str, Any]:
    """Primary search on the two inputs checked by the public fibre boundary."""
    source_labels = source["labels"]
    product_labels = product["labels"]
    solutions: list[dict[str, str]] = []
    candidate_count = 0
    search_nodes = 0
    candidate_denominator = 0
    if len(source_labels) == len(product_labels):
        source_colour = {a: _colour(source, a) for a in source_labels}
        product_colour = {b: _colour(product, b) for b in product_labels}
        candidates = {
            a: [b for b in product_labels
                if source_colour[a] == product_colour[b]]
            for a in source_labels}
        source_colours = Counter(source_colour.values())
        product_colours = Counter(product_colour.values())
        if source_colours == product_colours:
            candidate_denominator = math.prod(
                math.factorial(size) for size in source_colours.values())
        mapping: dict[str, str] = {}
        used: set[str] = set()

        INDEPENDENT._observe(
            progress, phase="PRIMARY_CONSTRAINT_BACKTRACK",
            state="STARTED", metrics={
                "search_nodes_visited": 0,
                "complete_candidates_checked": 0,
                "colour_preserving_candidate_bijection_count":
                    candidate_denominator,
            })

        def compatible(a: str, target: str) -> bool:
            if (a == source["unit"]) != (target == product["unit"]):
                return False
            trial = dict(mapping)
            trial[a] = target
            for x, tx in trial.items():
                dual = source["dual"][x]
                if dual in trial and trial[dual] != product["dual"][tx]:
                    return False
            # Previous prefix triples were checked when their last label was
            # inserted. Only triples containing the new a can change. Keep
            # all three positions: the based ring need not be commutative.
            left, right = source["tensor"], product["tensor"]
            return all(
                left.get((a, x, y), 0) == right.get((target, tx, ty), 0) and
                left.get((x, a, y), 0) == right.get((tx, target, ty), 0) and
                left.get((x, y, a), 0) == right.get((tx, ty, target), 0)
                for x, tx in trial.items() for y, ty in trial.items())

        def search() -> None:
            nonlocal candidate_count, search_nodes
            if len(mapping) == len(source_labels):
                candidate_count += 1
                if all(
                        source["tensor"].get((a, b, c), 0) ==
                        product["tensor"].get(
                            (mapping[a], mapping[b], mapping[c]), 0)
                        for a in source_labels for b in source_labels
                        for c in source_labels):
                    solutions.append(dict(mapping))
                return
            remaining = [a for a in source_labels if a not in mapping]
            a = min(remaining, key=lambda row: (
                sum(target not in used for target in candidates[row]),
                source_labels.index(row)))
            for target in candidates[a]:
                search_nodes += 1
                if (
                        progress is not None and
                        search_nodes % _PRIMARY_PROGRESS_CHUNK == 0):
                    INDEPENDENT._observe(
                        progress, phase="PRIMARY_CONSTRAINT_BACKTRACK",
                        state="OBSERVED", metrics={
                            "search_nodes_visited": search_nodes,
                            "complete_candidates_checked": candidate_count,
                            "colour_preserving_candidate_bijection_count":
                                candidate_denominator,
                        })
                if target in used or not compatible(a, target):
                    continue
                mapping[a] = target
                used.add(target)
                search()
                used.remove(target)
                del mapping[a]

        if all(candidates[a] for a in source_labels):
            search()
        INDEPENDENT._observe(
            progress, phase="PRIMARY_CONSTRAINT_BACKTRACK",
            state="RETURNED", metrics={
                "search_nodes_visited": search_nodes,
                "complete_candidates_checked": candidate_count,
                "colour_preserving_candidate_bijection_count":
                    candidate_denominator,
            })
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
        "enumerated_candidate_bijection_count": candidate_count,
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
    primary_projection = dict(primary)
    independent_projection = dict(independent)
    primary_projection.pop("enumerated_candidate_bijection_count")
    independent_projection.pop("enumerated_candidate_bijection_count")
    if CI.canonical_bytes(primary_projection) != CI.canonical_bytes(
            independent_projection):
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
    """Freshly recompute the complete fibre before accepting stored bytes."""
    result = validate_result(value)
    replayed = enumerate_complete_fibre(source_subject, product_subject)
    if CI.canonical_bytes(result) != CI.canonical_bytes(replayed):
        _reject("stored complete fibre differs from fresh two-path replay")
    return result
