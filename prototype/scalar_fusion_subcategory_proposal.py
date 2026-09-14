"""Proposal-only restriction to exact scalar full fusion subcategories.

Given one complete scalar ``N/F/R`` presentation and one scalar ``N``-only
target, this module exhausts every parent fusion subring of the target rank,
computes the complete unit/dual-preserving based-ring isomorphism fibre by the
repository's primary and independent implementations, and transports every
retained scalar coordinate along every exact map.

The result is deliberately only a proposal.  It does not trust the parent as
a category, check the transported pentagon or hexagons, identify a category,
or grant search coverage, admission, release, writer, or product authority.
Each returned complete presentation must still pass the ordinary exact
verifier.  Keeping that boundary explicit lets symmetry constructions propose
full subcategories without creating a second verification lane.
"""

from __future__ import annotations

import copy
import hashlib
from typing import Any

import jsonschema

import based_ring_exact_structure as STRUCTURE
import based_ring_exact_structure_independent as STRUCTURE_INDEPENDENT
from autotqft.evidence import exact_json as CI
import db_schema as DBS
import solver_verifier_complete_based_ring_isomorphism as FIBRE
from autotqft.verification import scalar_spec as SPEC


SCHEMA = "scalar-full-fusion-subcategory-proposal-output@v1-candidate"
PROFILE = "complete-parent-subring-census-and-exact-nfr-transport@v1"
AUTHORITY = (
    "untrusted_full_fusion_subcategory_proposals_no_category_verdict_"
    "identity_coverage_admission_or_writer")

_FALSE_AUTHORITIES = {
    "parent_category_validity_authority": False,
    "proposal_category_validity_authority": False,
    "parent_family_coverage_authority": False,
    "target_search_exhaustion_authority": False,
    "category_identity_authority": False,
    "equivalence_authority": False,
    "novelty_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
}


class ScalarFusionSubcategoryProposalRejected(ValueError):
    """The parent, target, exhaustive fibre, or transported proposal changed."""


def _reject(message: str) -> None:
    raise ScalarFusionSubcategoryProposalRejected(message)


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise ScalarFusionSubcategoryProposalRejected(
            "fusion-subcategory value is not exact JSON") from exc


def _sha256(value: Any) -> str:
    return hashlib.sha256(CI.canonical_bytes(value)).hexdigest()


def _validate_spec(value: Any, label: str, *, target: bool) -> dict[str, Any]:
    document = _copy_exact(value)
    try:
        DBS.validate_spec_v3(document)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ScalarFusionSubcategoryProposalRejected(
            label + " is not an exact spec@v3") from exc
    if (
            document["indexing"] != "scalar@v1" or
            document["multiplicity_free"] is not True or
            document["unrecognised"] != [] or
            any(type(row[3]) is not int or row[3] <= 0
                for row in document["N"])):
        _reject(label + " is not a positive-row scalar presentation")
    if target and (document["F"] or document["R"]):
        _reject("fusion-subcategory target must be N-only")
    if not target:
        try:
            SPEC.validate_complete(document)
        except ValueError as exc:
            raise ScalarFusionSubcategoryProposalRejected(
                "fusion-subcategory parent lacks complete exact scalar N/F/R") from exc
    return document


def _structure_tensor(spec: dict[str, Any]) -> dict[str, Any]:
    return {
        "rank": len(spec["labels"]),
        "labels": list(spec["labels"]),
        "unit_label": spec["unit"],
        "coefficients": copy.deepcopy(spec["N"]),
        "zero_coefficients_implicit": True,
    }


def _fibre_subject(
        labels: list[str], unit: str, rows: list[list[Any]],
        ) -> dict[str, Any]:
    position = {label: index for index, label in enumerate(labels)}
    ordered = sorted(
        copy.deepcopy(rows),
        key=lambda row: (
            position[row[0]], position[row[1]], position[row[2]]))
    return {
        "labels": list(labels),
        "unit": unit,
        "N": ordered,
        "zero_coefficients_implicit": True,
    }


def _mapping(row: dict[str, Any]) -> dict[str, str]:
    if not isinstance(row, dict) or set(row) != {"images"}:
        _reject("complete based-ring fibre emitted a malformed mapping")
    result = {}
    for item in row["images"]:
        if (
                not isinstance(item, dict) or
                set(item) != {"source_label", "product_label"} or
                item["source_label"] in result):
            _reject("complete based-ring fibre emitted a malformed image row")
        result[item["source_label"]] = item["product_label"]
    return result


def _proposal(
        parent: dict[str, Any], target: dict[str, Any], subset: list[str],
        mapping: dict[str, str], ordinal: int,
        coordinate_rows: dict[str, Any], input_digests: dict[str, str],
        ) -> dict[str, Any]:
    child = copy.deepcopy(target)
    child["cat"] = "%s::full-subcategory[%s]" % (
        parent["cat"], ",".join(subset))
    # Restriction is fixed by the subring, independent of its isomorphism to
    # the target. Complete parent keys and a bijective fibre map ensure that
    # this relabelling cannot collide; every child is still checked in full.
    for name, rows in coordinate_rows.items():
        child[name] = {"|".join(mapping[a] for a in parts): copy.deepcopy(value)
                       for parts, value in rows}
    try:
        SPEC.validate_complete(child)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ScalarFusionSubcategoryProposalRejected(
            "transported fusion-subcategory proposal is not exact spec@v3") \
            from exc
    identity_payload = {
        "profile": PROFILE,
        **input_digests,
        "source_subset": subset,
        "source_to_target": [
            [label, mapping[label]] for label in subset],
        "transported_spec_sha256": _sha256(child),
    }
    return {
        "proposal_ordinal": ordinal,
        "origin_id": (
            "scalar-full-subcategory-origin-sha256-" +
            _sha256(identity_payload)),
        "source_subset": list(subset),
        "source_to_target": [
            {"source_label": label, "target_label": mapping[label]}
            for label in subset],
        "coordinate_counts": {
            "N": len(child["N"]),
            "F": len(child["F"]),
            "R": len(child["R"]),
        },
        "spec": child,
        "scientific_verdict": "NONE",
    }


def enumerate_proposals(
        parent_spec: dict[str, Any], target_spec: dict[str, Any],
        ) -> dict[str, Any]:
    """Exhaust the parent subrings that can supply the exact target ``N``.

    Equal proposal bytes are intentionally not deduplicated here: distinct
    subring embeddings remain distinct materialization origins.  The common
    solver-proposal bundle layer may content-deduplicate them while retaining
    every origin.
    """
    parent = _validate_spec(parent_spec, "fusion-subcategory parent", target=False)
    target = _validate_spec(target_spec, "fusion-subcategory target", target=True)
    # Both documents are now local exact copies. Bind them once for all origins,
    # not once per transported coordinate presentation; no persistent cache.
    input_digests = {"parent_spec_sha256": _sha256(parent),
                     "target_spec_sha256": _sha256(target)}
    coordinates = {name: [(key.split("|"), value) for key, value in sorted(parent[name].items())]
                   for name in ("F", "R")}
    parent_tensor = _structure_tensor(parent)
    try:
        structure = STRUCTURE.derive(parent_tensor)
        STRUCTURE_INDEPENDENT.replay(parent_tensor, structure)
    except (
            STRUCTURE.BasedRingExactStructureRejected,
            STRUCTURE_INDEPENDENT.BasedRingExactStructureIndependentRejected,
            ) as exc:
        raise ScalarFusionSubcategoryProposalRejected(
            "fusion-subcategory parent structure failed primary/independent "
            "exact agreement") from exc
    target_subject = _fibre_subject(
        target["labels"], target["unit"], target["N"])
    target_rank = len(target["labels"])
    rank_matched = [
        subset for subset in structure["fusion_subrings"]
        if len(subset) == target_rank]
    subring_rows = []
    proposals = []
    for subset in rank_matched:
        induced = STRUCTURE.induced_fusion_tensor(parent_tensor, subset)
        source_subject = _fibre_subject(
            induced["labels"], induced["unit_label"],
            induced["coefficients"])
        try:
            fibre = FIBRE.enumerate_complete_fibre(
                source_subject, target_subject)
        except FIBRE.CompleteBasedRingIsomorphismRejected as exc:
            raise ScalarFusionSubcategoryProposalRejected(
                "complete subring-to-target based-ring fibre failed") from exc
        subring_rows.append({
            "source_subset": list(subset),
            "complete_isomorphism_fibre": fibre,
            "mapping_count": fibre["mapping_count"],
        })
        selected = set(subset)
        restricted = {name: [(parts, value) for parts, value in rows
                             if all(a in selected for a in parts)]
                      for name, rows in coordinates.items()} if fibre["mapping_count"] else {}
        for mapping_row in fibre["complete_mapping_fibre"]:
            mapping = _mapping(mapping_row)
            proposals.append(_proposal(
                parent, target, list(subset), mapping,
                len(proposals) + 1, restricted, input_digests))
    result = {
        "schema": SCHEMA,
        "profile": PROFILE,
        "authority": AUTHORITY,
        **input_digests,
        "parent_structure_profile": structure["profile"],
        "parent_structure_primary_independent_equal": True,
        "target_rank": target_rank,
        "parent_fusion_subring_count": len(structure["fusion_subrings"]),
        "rank_matched_subring_count": len(rank_matched),
        "subrings": subring_rows,
        "proposals": proposals,
        "accounting": {
            "every_parent_fusion_subring_enumerated": True,
            "every_target_rank_subring_classified_by_complete_fibre": True,
            "raw_embedding_count": sum(
                row["mapping_count"] for row in subring_rows),
            "complete_presentations_materialized": len(proposals),
        },
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    if result["accounting"]["raw_embedding_count"] != len(proposals):
        raise AssertionError("fusion-subcategory embedding accounting differs")
    CI.canonical_bytes(result)
    return result


def validate_output(
        output: dict[str, Any], parent_spec: dict[str, Any],
        target_spec: dict[str, Any],
        ) -> dict[str, Any]:
    """Freshly replay the complete finite proposal derivation."""
    result = _copy_exact(output)
    expected = enumerate_proposals(parent_spec, target_spec)
    if CI.canonical_bytes(result) != CI.canonical_bytes(expected):
        _reject("stored fusion-subcategory proposal output differs on replay")
    return result
