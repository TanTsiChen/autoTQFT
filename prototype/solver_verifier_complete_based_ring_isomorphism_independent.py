"""Independent exhaustive based-ring-isomorphism fibre reconstruction.

This module intentionally does not import the primary implementation.  It
partitions the bases by exact relabelling invariants and exhaustively searches
the resulting bijections in fixed source order.  A partial bijection is
discarded only after it already violates injectivity, unit/dual preservation,
or a fusion coefficient whose three labels have all been assigned.  Thus no
exact based-ring isomorphism can be pruned, while factorial colour blocks do
not have to be materialized or checked to completion.  There is no rank,
map-count, time, or memory acceptance limit.
"""

from __future__ import annotations

import hashlib
import math
from typing import Any, Callable

from autotqft.evidence import exact_json as CI


SCHEMA = "complete-based-ring-isomorphism-fibre@v1-candidate"
PROFILE = "unit-dual-preserving-complete-exact-N-isomorphism@v1"
_PROGRESS_CHUNK = 1 << 10


class CompleteBasedRingIndependentRejected(ValueError):
    """One exact subject or reconstructed fibre is malformed."""


def _reject(message: str) -> None:
    raise CompleteBasedRingIndependentRejected(message)


def _observe(
        progress: Callable[[dict[str, Any]], Any] | None, *, phase: str,
        state: str, metrics: dict[str, int]) -> None:
    """Best-effort operational observation with no mathematical control role."""
    try:
        if progress is None or not callable(progress):
            return
        event = {"phase": phase, "state": state}
        event.update(metrics)
        progress(event)
    except Exception:
        return


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise CompleteBasedRingIndependentRejected(
            "based-ring subject is not exact JSON") from exc


def _subject(value: Any) -> dict[str, Any]:
    subject = _copy_exact(value)
    if not isinstance(subject, dict) or set(subject) != {
            "labels", "unit", "N", "zero_coefficients_implicit"}:
        _reject("based-ring subject has an unknown field set")
    labels = subject["labels"]
    unit = subject["unit"]
    rows = subject["N"]
    if (
            not isinstance(labels, list) or not labels or
            any(not isinstance(label, str) or not label for label in labels) or
            len(labels) != len(set(labels)) or unit not in labels or
            subject["zero_coefficients_implicit"] is not True or
            not isinstance(rows, list)):
        _reject("based-ring basis or zero convention is malformed")
    tensor: dict[tuple[str, str, str], int] = {}
    for row in rows:
        if (
                not isinstance(row, list) or len(row) != 4 or
                any(label not in labels for label in row[:3]) or
                type(row[3]) is not int or row[3] <= 0):
            _reject("based-ring fusion row is malformed")
        key = tuple(row[:3])
        if key in tensor:
            _reject("based-ring fusion row is repeated")
        tensor[key] = row[3]
    canonical_rows = [
        [a, b, c, tensor[(a, b, c)]]
        for a in labels for b in labels for c in labels
        if tensor.get((a, b, c), 0)]
    if rows != canonical_rows:
        _reject("based-ring fusion rows are not complete canonical nonzero order")

    def n(a: str, b: str, c: str) -> int:
        return tensor.get((a, b, c), 0)

    for a in labels:
        for c in labels:
            expected = 1 if a == c else 0
            if n(unit, a, c) != expected or n(a, unit, c) != expected:
                _reject("based-ring tensor violates the two-sided unit law")
    dual: dict[str, str] = {}
    for a in labels:
        partners = [b for b in labels if n(a, b, unit) == 1]
        if (
                len(partners) != 1 or
                any(n(a, b, unit) != (1 if b == partners[0] else 0)
                    for b in labels)):
            _reject("based-ring tensor does not determine one exact simple dual")
        dual[a] = partners[0]
    if any(dual[dual[a]] != a for a in labels):
        _reject("based-ring simple duality is not involutive")
    for a in labels:
        for b in labels:
            for c in labels:
                for d in labels:
                    left = sum(n(a, b, x) * n(x, c, d) for x in labels)
                    right = sum(n(b, c, x) * n(a, x, d) for x in labels)
                    if left != right:
                        _reject("based-ring tensor is not associative")
    for a in labels:
        for b in labels:
            for c in labels:
                value = n(a, b, c)
                if value != n(dual[b], dual[a], dual[c]):
                    _reject("based-ring dual is not an anti-involution")
                if value != n(dual[a], c, b) or value != n(c, dual[b], a):
                    _reject("based-ring tensor violates Frobenius reciprocity")
    return {
        "document": subject,
        "labels": tuple(labels),
        "unit": unit,
        "tensor": tensor,
        "dual": dual,
    }


def _colour(parsed: dict[str, Any], label: str) -> tuple[Any, ...]:
    labels = parsed["labels"]
    tensor = parsed["tensor"]
    matrix = [
        tensor.get((label, b, c), 0) for b in labels for c in labels]
    right_matrix = [
        tensor.get((b, label, c), 0) for b in labels for c in labels]
    return (
        label == parsed["unit"],
        parsed["dual"][label] == label,
        tuple(sorted(matrix)),
        tuple(sorted(right_matrix)),
        tuple(sorted(sum(
            tensor.get((label, b, c), 0) for c in labels) for b in labels)),
        tuple(sorted(sum(
            tensor.get((b, label, c), 0) for c in labels) for b in labels)),
    )


def _mapping_row(source_labels: tuple[str, ...], mapping: dict[str, str]) -> dict:
    return {"images": [
        {"source_label": label, "product_label": mapping[label]}
        for label in source_labels]}


def _subject_digest(document: dict[str, Any]) -> str:
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def reconstruct(
        source_value: Any, product_value: Any, *,
        progress: Callable[[dict[str, Any]], Any] | None = None,
        ) -> dict[str, Any]:
    """Check arbitrary inputs and run the independent fixed-order search."""
    return _reconstruct(_subject(source_value), _subject(product_value), progress=progress)


def _reconstruct(
        source: dict[str, Any], product: dict[str, Any], *,
        progress: Callable[[dict[str, Any]], Any] | None = None,
        ) -> dict[str, Any]:
    """Independent search on inputs checked within this fibre operation."""
    source_labels = source["labels"]
    product_labels = product["labels"]
    mappings: list[dict] = []
    candidate_count = 0
    candidate_denominator = 0
    if len(source_labels) == len(product_labels):
        source_blocks: dict[tuple[Any, ...], list[str]] = {}
        product_blocks: dict[tuple[Any, ...], list[str]] = {}
        for label in source_labels:
            source_blocks.setdefault(_colour(source, label), []).append(label)
        for label in product_labels:
            product_blocks.setdefault(_colour(product, label), []).append(label)
        if (
                set(source_blocks) == set(product_blocks) and
                all(len(source_blocks[key]) == len(product_blocks[key])
                    for key in source_blocks)):
            ordered_colours = sorted(source_blocks, key=CI.canonical_json)
            candidate_denominator = math.prod(
                math.factorial(len(source_blocks[colour]))
                for colour in ordered_colours)
            _observe(
                progress,
                phase="INDEPENDENT_FIXED_ORDER_CONSTRAINT_BACKTRACK",
                state="STARTED", metrics={
                    "search_nodes_visited": 0,
                    "complete_candidates_checked": 0,
                    "colour_preserving_candidate_bijection_count":
                        candidate_denominator,
                })
            candidates = {
                label: tuple(product_blocks[_colour(source, label)])
                for label in source_labels}
            mapping: dict[str, str] = {}
            used: set[str] = set()
            search_nodes = 0

            def consistent_extension(extension: dict[str, str]) -> bool:
                trial = dict(mapping)
                trial.update(extension)
                if len(set(trial.values())) != len(trial):
                    return False
                if any(
                        (label == source["unit"]) !=
                        (target == product["unit"])
                        for label, target in trial.items()):
                    return False
                if any(
                        trial[source["dual"][label]] !=
                        product["dual"][target]
                        for label, target in trial.items()
                        if source["dual"][label] in trial):
                    return False
                domain = tuple(trial)
                return all(
                    source["tensor"].get((a, b, c), 0) ==
                    product["tensor"].get(
                        (trial[a], trial[b], trial[c]), 0)
                    for a in domain for b in domain for c in domain)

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
                        mappings.append(
                            _mapping_row(source_labels, mapping))
                    return
                label = next(
                    candidate for candidate in source_labels
                    if candidate not in mapping)
                for target in candidates[label]:
                    search_nodes += 1
                    if (
                            progress is not None and
                            search_nodes % _PROGRESS_CHUNK == 0):
                        _observe(
                            progress,
                            phase=(
                                "INDEPENDENT_FIXED_ORDER_"
                                "CONSTRAINT_BACKTRACK"),
                            state="OBSERVED", metrics={
                                "search_nodes_visited": search_nodes,
                                "complete_candidates_checked":
                                    candidate_count,
                                "colour_preserving_candidate_bijection_count":
                                    candidate_denominator,
                            })
                    if target in used:
                        continue
                    extension = {label: target}
                    source_dual = source["dual"][label]
                    product_dual = product["dual"][target]
                    if source_dual in mapping:
                        if mapping[source_dual] != product_dual:
                            continue
                    elif source_dual != label:
                        if (
                                product_dual in used or
                                product_dual not in candidates[source_dual]):
                            continue
                        extension[source_dual] = product_dual
                    elif product_dual != target:
                        continue
                    if not consistent_extension(extension):
                        continue
                    mapping.update(extension)
                    used.update(extension.values())
                    search()
                    for source_label in extension:
                        used.remove(mapping.pop(source_label))

            search()
            _observe(
                progress,
                phase="INDEPENDENT_FIXED_ORDER_CONSTRAINT_BACKTRACK",
                state="RETURNED", metrics={
                    "search_nodes_visited": search_nodes,
                    "complete_candidates_checked": candidate_count,
                    "colour_preserving_candidate_bijection_count":
                        candidate_denominator,
                })
    positions = {label: index for index, label in enumerate(product_labels)}
    mappings.sort(key=lambda row: tuple(
        positions[item["product_label"]] for item in row["images"]))
    return validate_result({
        "schema": SCHEMA,
        "profile": PROFILE,
        "source_subject_sha256": _subject_digest(source["document"]),
        "product_subject_sha256": _subject_digest(product["document"]),
        "source_labels": list(source_labels),
        "product_labels": list(product_labels),
        "source_unit": source["unit"],
        "product_unit": product["unit"],
        "complete_mapping_fibre": mappings,
        "mapping_count": len(mappings),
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
    })


def validate_result(value: Any) -> dict[str, Any]:
    result = _copy_exact(value)
    required = {
        "schema", "profile", "source_subject_sha256",
        "product_subject_sha256", "source_labels", "product_labels",
        "source_unit", "product_unit", "complete_mapping_fibre",
        "mapping_count", "enumerated_candidate_bijection_count",
        "all_unit_constraints_checked", "all_dual_constraints_checked",
        "all_fusion_coefficients_checked", "complete_fibre_enumerated",
        "external_source_values_used", "category_equivalence_authority",
        "external_mapping_authority", "record_disposition_authority",
        "release_authority", "writer_authority", "product_authority",
    }
    if (
            not isinstance(result, dict) or set(result) != required or
            result["schema"] != SCHEMA or result["profile"] != PROFILE or
            any(result[key] is not True for key in (
                "all_unit_constraints_checked", "all_dual_constraints_checked",
                "all_fusion_coefficients_checked", "complete_fibre_enumerated")) or
            any(result[key] is not False for key in required if
                key.endswith("_authority") or key.endswith("_used")) or
            type(result["mapping_count"]) is not int or
            result["mapping_count"] < 0 or
            type(result["enumerated_candidate_bijection_count"]) is not int or
            result["enumerated_candidate_bijection_count"] < result[
                "mapping_count"] or
            result["mapping_count"] != len(result["complete_mapping_fibre"])):
        _reject("independent complete-fibre result changed its exact boundary")
    source_labels = result["source_labels"]
    product_labels = result["product_labels"]
    if (
            not isinstance(source_labels, list) or
            not isinstance(product_labels, list) or
            len(source_labels) != len(set(source_labels)) or
            len(product_labels) != len(set(product_labels)) or
            result["source_unit"] not in source_labels or
            result["product_unit"] not in product_labels):
        _reject("independent complete-fibre result changed its bases")
    expected_sources = source_labels
    rows = result["complete_mapping_fibre"]
    if rows != sorted(rows, key=lambda row: tuple(
            product_labels.index(item["product_label"])
            for item in row.get("images", []))):
        _reject("independent complete fibre is not canonically ordered")
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"images"}:
            _reject("independent mapping row changed shape")
        images = row["images"]
        if (
                not isinstance(images, list) or
                [item.get("source_label") for item in images] != expected_sources or
                any(not isinstance(item, dict) or set(item) != {
                    "source_label", "product_label"} for item in images) or
                set(item["product_label"] for item in images) !=
                    set(product_labels)):
            _reject("independent mapping is not one complete bijection")
        key = tuple(item["product_label"] for item in images)
        if key in seen:
            _reject("independent complete fibre repeats a mapping")
        seen.add(key)
    for key in ("source_subject_sha256", "product_subject_sha256"):
        value = result[key]
        if not isinstance(value, str) or len(value) != 64 or any(
                character not in "0123456789abcdef" for character in value):
            _reject("independent subject digest is malformed")
    return result
