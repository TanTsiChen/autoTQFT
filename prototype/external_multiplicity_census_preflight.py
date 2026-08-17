#!/usr/bin/env python3
"""Lossless, non-authoritative preflight for an external multiplicity census.

The preflight partitions every source-local record in the pinned AnyonWiki,
Gannon--Hoehn--Yamauchi, and finite-Kac universes.  It computes a fusion
multiplicity only when an authenticated exact invariant profile contains the
complete fusion tensor.  A rank-in-window record without that tensor retains
an unresolved compatible-exact-N fibre; a record without an authenticated
exact rank retains unresolved rank-window membership.

This module deliberately performs no category deduplication or identity
inference.  Equal ranks, tensors, modular data, names, and fingerprints cannot
merge source records or close a category-equivalence claim.
"""

import argparse
import hashlib
import json
import os
import tempfile

import source_universe as SOURCE
import theory_candidate as CANDIDATE


SCHEMA = "external-multiplicity-census-preflight@v1"
AUTHORITY = (
    "non_authoritative_external_record_accounting_no_category_identity_"
    "no_external_error_no_product_or_release_authority")
EXPECTED_SOURCE_IDS = ("anyonwiki", "gannon_hoehn", "kac")
UNIVERSE_FILENAME = "source_universe.json"
N_FIBRE_CONTRACT = {
    "source_exact_complete_n": (
        "one exact source-coordinate N tensor gives a singleton "
        "N-level fibre for this source occurrence only"),
    "source_n_absent": (
        "the complete compatible exact N fibre must be exhaustively "
        "derived under a separately reviewed exact contract or the "
        "record remains unresolved"),
    "identity_separation": (
        "N-level fibres and equal invariants neither identify nor "
        "deduplicate categories or source records"),
}


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _identity(body):
    digest = hashlib.sha256(
        b"autoTQFT\0external-multiplicity-census-preflight@v1\0" +
        _canonical_bytes(body)).hexdigest()
    return "external-multiplicity-census-preflight-sha256:" + digest


def _read_bound_invariants(mapping, artifact_root):
    """Recheck and read one already universe-validated mapping artifact."""
    binding = mapping["artifact"]
    relative = binding["file"]
    root = os.path.realpath(artifact_root)
    direct = os.path.abspath(os.path.join(root, relative))
    resolved = os.path.realpath(direct)
    if (
            os.path.commonpath([root, resolved]) != root or
            direct != resolved or not os.path.isfile(resolved)):
        raise ValueError("exact-invariant mapping escapes its artifact root")
    raw = open(resolved, "rb").read()
    if len(raw) != binding["byte_length"]:
        raise ValueError("exact-invariant mapping byte length changed")
    if hashlib.sha256(raw).hexdigest() != binding["sha256"]:
        raise ValueError("exact-invariant mapping bytes changed")
    document = CANDIDATE._load_json_bytes(
        raw, "external exact-invariant mapping", allow_float=False)
    SOURCE.validate_exact_reference_invariants(document)
    if document["schema"] != binding["schema"]:
        raise ValueError("exact-invariant mapping schema changed")
    return document


def _mapping_state(record, artifact_root):
    mappings = [
        mapping for mapping in record["comparison_mappings"]
        if mapping["mapping_kind"] == "exact_necessary_invariants"
    ]
    available = [mapping for mapping in mappings if mapping["state"] == "AVAILABLE"]
    if len(available) == 0:
        return None, None, "EXACT_INVARIANT_MAPPING_UNAVAILABLE", [
            mapping["mapping_id"] for mapping in mappings]
    if len(available) != 1:
        return None, None, "EXACT_INVARIANT_MAPPING_AMBIGUOUS", [
            mapping["mapping_id"] for mapping in mappings]
    mapping = available[0]
    document = _read_bound_invariants(mapping, artifact_root)
    return (
        document["body"]["invariants"],
        document["profile_id"],
        None,
        [mapping["mapping_id"]],
    )


def classify_record(
        *, source_id, record, invariants, invariant_profile_id,
        mapping_reason, invariant_mapping_ids,
        categorical_rank_max_inclusive):
    """Classify one source occurrence without resolving category identity."""
    base = {
        "source_id": source_id,
        "source_record_id": record["record_id"],
        "source_record_kind": record["record_kind"],
        "source_parse_state": record["parse_state"],
        "exact_invariant_mapping_ids": sorted(invariant_mapping_ids),
        "exact_invariant_profile_id": invariant_profile_id,
        "categorical_rank": None,
        "rank_window_state": "UNRESOLVED",
        "n_fibre_state": "UNRESOLVED",
        "n_fibre_cardinality": None,
        "fusion_multiplicity": None,
        "reason": mapping_reason,
    }
    if invariants is None or "rank" not in invariants:
        base["record_disposition"] = "RANK_WINDOW_MEMBERSHIP_UNRESOLVED"
        if base["reason"] is None:
            base["reason"] = "AUTHENTICATED_EXACT_RANK_UNAVAILABLE"
        return base

    rank = invariants["rank"]
    base["categorical_rank"] = rank
    if rank > categorical_rank_max_inclusive:
        base.update({
            "record_disposition": "OUTSIDE_DECLARED_RANK_WINDOW",
            "rank_window_state": "OUTSIDE",
            "n_fibre_state": "NOT_REQUESTED_OUTSIDE_RANK_WINDOW",
            "reason": None,
        })
        return base

    base["rank_window_state"] = "INSIDE"
    fusion = invariants.get("fusion_tensor")
    if fusion is None:
        base.update({
            "record_disposition": "COMPATIBLE_EXACT_N_FIBRE_UNRESOLVED",
            "n_fibre_state": "UNRESOLVED",
            "reason": (
                "COMPLETE_EXACT_FUSION_TENSOR_OR_EXHAUSTIVE_COMPATIBLE_"
                "N_FIBRE_UNAVAILABLE"),
        })
        return base

    coefficients = [coordinate[3] for coordinate in fusion["coefficients"]]
    if not coefficients:
        raise ValueError("complete exact fusion tensor has no nonzero coordinates")
    if any(
            isinstance(value, bool) or not isinstance(value, int) or value <= 0
            for value in coefficients):
        raise ValueError("fusion tensor has a non-positive nonzero coefficient")
    base.update({
        "record_disposition": "EXACT_SOURCE_N_SINGLETON",
        "n_fibre_state": "EXACT_SINGLETON",
        "n_fibre_cardinality": 1,
        "fusion_multiplicity": max(coefficients),
        "reason": None,
    })
    return base


def _summary(dispositions, sources):
    by_disposition = {}
    by_source = {}
    exact_multiplicities = []
    for item in dispositions:
        disposition = item["record_disposition"]
        by_disposition[disposition] = by_disposition.get(disposition, 0) + 1
        source = item["source_id"]
        source_summary = by_source.setdefault(source, {
            "source_record_count": 0,
            "outside_declared_rank_window_count": 0,
            "rank_window_membership_unresolved_count": 0,
            "in_window_exact_n_singleton_count": 0,
            "in_window_n_fibre_unresolved_count": 0,
            "exact_n_record_fusion_multiplicity_counts": {},
        })
        source_summary["source_record_count"] += 1
        if disposition == "OUTSIDE_DECLARED_RANK_WINDOW":
            source_summary["outside_declared_rank_window_count"] += 1
        elif disposition == "RANK_WINDOW_MEMBERSHIP_UNRESOLVED":
            source_summary["rank_window_membership_unresolved_count"] += 1
        elif disposition == "EXACT_SOURCE_N_SINGLETON":
            source_summary["in_window_exact_n_singleton_count"] += 1
            multiplicity = item["fusion_multiplicity"]
            exact_multiplicities.append(multiplicity)
            key = str(multiplicity)
            histogram = source_summary[
                "exact_n_record_fusion_multiplicity_counts"]
            histogram[key] = histogram.get(key, 0) + 1
        elif disposition == "COMPATIBLE_EXACT_N_FIBRE_UNRESOLVED":
            source_summary["in_window_n_fibre_unresolved_count"] += 1
        else:
            raise ValueError("unknown external census record disposition")

    membership_unresolved = by_disposition.get(
        "RANK_WINDOW_MEMBERSHIP_UNRESOLVED", 0)
    fibre_unresolved = by_disposition.get(
        "COMPATIBLE_EXACT_N_FIBRE_UNRESOLVED", 0)
    terminal = membership_unresolved == 0 and fibre_unresolved == 0
    exact_subset_max = max(exact_multiplicities) if exact_multiplicities else None
    exact_histogram = {}
    for multiplicity in exact_multiplicities:
        key = str(multiplicity)
        exact_histogram[key] = exact_histogram.get(key, 0) + 1
    declared_counts = {
        source["source_id"]: source["source_record_count"]
        for source in sources
    }
    per_source_complete = (
        set(by_source) == set(declared_counts) and
        all(
            by_source[source_id]["source_record_count"] == declared_count
            for source_id, declared_count in declared_counts.items()))
    return {
        "complete_source_local_record_accounting": (
            per_source_complete and
            len(dispositions) == sum(declared_counts.values())),
        "source_local_record_count": len(dispositions),
        "record_disposition_counts": {
            key: by_disposition[key] for key in sorted(by_disposition)
        },
        "source_counts": {
            key: by_source[key] for key in sorted(by_source)
        },
        "rank_window_membership_unresolved_count": membership_unresolved,
        "in_window_n_fibre_unresolved_count": fibre_unresolved,
        "exact_n_record_fusion_multiplicity_counts": exact_histogram,
        "exact_n_subset_fusion_multiplicity_max": exact_subset_max,
        "external_rank_window_fusion_multiplicity_max": (
            exact_subset_max if terminal else None),
        "census_outcome": "COMPLETE" if terminal else "UNRESOLVED",
    }


def _validate_disposition(item, categorical_rank_max_inclusive):
    required = {
        "source_id", "source_record_id", "source_record_kind",
        "source_parse_state", "exact_invariant_mapping_ids",
        "exact_invariant_profile_id", "categorical_rank",
        "rank_window_state", "n_fibre_state", "n_fibre_cardinality",
        "fusion_multiplicity", "reason", "record_disposition",
    }
    if set(item) != required:
        raise ValueError("external multiplicity record disposition is malformed")
    mapping_ids = item["exact_invariant_mapping_ids"]
    if (
            not isinstance(mapping_ids, list) or mapping_ids != sorted(mapping_ids) or
            len(mapping_ids) != len(set(mapping_ids))):
        raise ValueError("external exact-invariant mapping IDs are malformed")
    rank = item["categorical_rank"]
    if rank is not None and (
            isinstance(rank, bool) or not isinstance(rank, int) or rank < 1):
        raise ValueError("external categorical rank is malformed")
    disposition = item["record_disposition"]
    if disposition == "RANK_WINDOW_MEMBERSHIP_UNRESOLVED":
        expected = {
            "categorical_rank": None,
            "rank_window_state": "UNRESOLVED",
            "n_fibre_state": "UNRESOLVED",
            "n_fibre_cardinality": None,
            "fusion_multiplicity": None,
            "exact_invariant_profile_id": None,
        }
        if any(item[key] != value for key, value in expected.items()):
            raise ValueError("unresolved rank-window disposition is inconsistent")
        if not isinstance(item["reason"], str) or not item["reason"]:
            raise ValueError("unresolved rank-window disposition lacks a reason")
        return
    if item["exact_invariant_profile_id"] is None or rank is None:
        raise ValueError("rank-resolved disposition lacks exact invariant evidence")
    if disposition == "OUTSIDE_DECLARED_RANK_WINDOW":
        expected = {
            "rank_window_state": "OUTSIDE",
            "n_fibre_state": "NOT_REQUESTED_OUTSIDE_RANK_WINDOW",
            "n_fibre_cardinality": None,
            "fusion_multiplicity": None,
            "reason": None,
        }
        if rank <= categorical_rank_max_inclusive or any(
                item[key] != value for key, value in expected.items()):
            raise ValueError("outside-rank-window disposition is inconsistent")
        return
    if rank > categorical_rank_max_inclusive:
        raise ValueError("in-window disposition lies outside its rank window")
    if disposition == "COMPATIBLE_EXACT_N_FIBRE_UNRESOLVED":
        expected = {
            "rank_window_state": "INSIDE",
            "n_fibre_state": "UNRESOLVED",
            "n_fibre_cardinality": None,
            "fusion_multiplicity": None,
            "reason": (
                "COMPLETE_EXACT_FUSION_TENSOR_OR_EXHAUSTIVE_COMPATIBLE_"
                "N_FIBRE_UNAVAILABLE"),
        }
        if any(item[key] != value for key, value in expected.items()):
            raise ValueError("unresolved N-fibre disposition is inconsistent")
        return
    if disposition == "EXACT_SOURCE_N_SINGLETON":
        multiplicity = item["fusion_multiplicity"]
        expected = {
            "rank_window_state": "INSIDE",
            "n_fibre_state": "EXACT_SINGLETON",
            "n_fibre_cardinality": 1,
            "reason": None,
        }
        if any(item[key] != value for key, value in expected.items()):
            raise ValueError("exact singleton N-fibre disposition is inconsistent")
        if (
                isinstance(multiplicity, bool) or
                not isinstance(multiplicity, int) or multiplicity < 1):
            raise ValueError("exact singleton fusion multiplicity is malformed")
        return
    raise ValueError("unknown external census record disposition")


def validate_preflight(document):
    """Validate content identity, exact record partition, and fail-closed max."""
    CANDIDATE._reject_floats(document)
    if set(document) != {"schema", "preflight_id", "body"}:
        raise ValueError("external multiplicity preflight envelope is malformed")
    if document["schema"] != SCHEMA:
        raise ValueError("external multiplicity preflight schema is stale")
    body = document["body"]
    if body.get("authority") != AUTHORITY:
        raise ValueError("external multiplicity preflight authority is stale")
    if document["preflight_id"] != _identity(body):
        raise ValueError("external multiplicity preflight identity is stale")
    rank_window = body.get("rank_window", {})
    bound = rank_window.get("categorical_rank_max_inclusive")
    if (
            isinstance(bound, bool) or not isinstance(bound, int) or bound < 1 or
            rank_window.get("semantic_type") !=
            "declared_finite_external_record_census_window"):
        raise ValueError("external multiplicity rank window is malformed")
    if rank_window.get("permanent_project_boundary") is not False:
        raise ValueError("external multiplicity rank window became permanent")
    if body.get("n_fibre_contract") != N_FIBRE_CONTRACT:
        raise ValueError("external multiplicity N-fibre contract is stale")
    sources = body.get("source_universes")
    if not isinstance(sources, list):
        raise ValueError("external multiplicity source universe list is absent")
    source_ids = [source["source_id"] for source in sources]
    if source_ids != list(EXPECTED_SOURCE_IDS):
        raise ValueError("external multiplicity preflight does not bind three sources")
    dispositions = body.get("record_dispositions")
    if not isinstance(dispositions, list):
        raise ValueError("external multiplicity record dispositions are absent")
    keys = [
        (item["source_id"], item["source_record_id"])
        for item in dispositions
    ]
    if keys != sorted(keys) or len(keys) != len(set(keys)):
        raise ValueError("external source records are dropped, duplicated, or unordered")
    if any(item["source_id"] not in EXPECTED_SOURCE_IDS for item in dispositions):
        raise ValueError("external multiplicity disposition names another source")
    for item in dispositions:
        _validate_disposition(item, bound)
    expected_summary = _summary(dispositions, sources)
    if body.get("summary") != expected_summary:
        raise ValueError("external multiplicity preflight summary is stale")
    if not expected_summary["complete_source_local_record_accounting"]:
        raise ValueError("external source-local record accounting is incomplete")
    if (
            expected_summary["census_outcome"] == "UNRESOLVED" and
            expected_summary["external_rank_window_fusion_multiplicity_max"]
            is not None):
        raise ValueError("unresolved N fibre was collapsed into a multiplicity max")
    return document


def build_preflight(
        universe_roots, *, categorical_rank_max_inclusive,
        source_registry):
    if (
            isinstance(categorical_rank_max_inclusive, bool) or
            not isinstance(categorical_rank_max_inclusive, int) or
            categorical_rank_max_inclusive < 1):
        raise ValueError("categorical rank bound must be a positive integer")
    sources = []
    dispositions = []
    seen_sources = set()
    for artifact_root in universe_roots:
        artifact_root = os.path.realpath(artifact_root)
        universe_path = os.path.join(artifact_root, UNIVERSE_FILENAME)
        universe = SOURCE.load_source_universe(
            universe_path, artifact_root=artifact_root,
            source_registry=source_registry)
        body = universe["body"]
        source_id = body["source_id"]
        if source_id not in EXPECTED_SOURCE_IDS or source_id in seen_sources:
            raise ValueError("source universe set is duplicated or unsupported")
        seen_sources.add(source_id)
        enumeration = body["enumeration"]
        if not all((
                enumeration["entire_pinned_snapshot"],
                enumeration["source_item_accounting_complete"],
                enumeration["source_local_record_identity_preserved"],
                not enumeration["deduplicated_before_accounting"],
        )):
            raise ValueError("source universe is not a lossless complete denominator")
        if enumeration["unresolved_source_item_count"] != 0:
            raise ValueError("source universe has unresolved raw-item accounting")
        sources.append({
            "source_id": source_id,
            "universe_id": universe["universe_id"],
            "universe_definition_id": body["universe_definition_id"],
            "source_item_count": enumeration["source_item_count"],
            "source_record_count": enumeration["source_record_count"],
            "unresolved_source_item_count": (
                enumeration["unresolved_source_item_count"]),
            "unresolved_source_record_count": (
                enumeration["unresolved_source_record_count"]),
        })
        for record in body["records"]:
            invariants, profile_id, reason, mapping_ids = _mapping_state(
                record, artifact_root)
            dispositions.append(classify_record(
                source_id=source_id,
                record=record,
                invariants=invariants,
                invariant_profile_id=profile_id,
                mapping_reason=reason,
                invariant_mapping_ids=mapping_ids,
                categorical_rank_max_inclusive=(
                    categorical_rank_max_inclusive),
            ))
    if seen_sources != set(EXPECTED_SOURCE_IDS):
        raise ValueError("preflight requires all three external source universes")
    sources.sort(key=lambda value: value["source_id"])
    dispositions.sort(
        key=lambda value: (value["source_id"], value["source_record_id"]))
    body = {
        "authority": AUTHORITY,
        "rank_window": {
            "categorical_rank_max_inclusive": categorical_rank_max_inclusive,
            "semantic_type": "declared_finite_external_record_census_window",
            "permanent_project_boundary": False,
        },
        "n_fibre_contract": dict(N_FIBRE_CONTRACT),
        "source_universes": sources,
        "record_dispositions": dispositions,
    }
    body["summary"] = _summary(dispositions, sources)
    document = {
        "schema": SCHEMA,
        "preflight_id": _identity(body),
        "body": body,
    }
    return validate_preflight(document)


def _write_new(path, document):
    path = os.path.abspath(path)
    if os.path.exists(path):
        raise ValueError("output already exists")
    parent = os.path.dirname(path)
    os.makedirs(parent, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=".external-census-", dir=parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(document, handle, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--source-universe-root", action="append", required=True,
        help=(
            "external derived root containing source_universe.json and its "
            "mapping artifacts; repeat exactly three times"))
    parser.add_argument(
        "--categorical-rank-max-inclusive", required=True, type=int)
    parser.add_argument("--output")
    parser.add_argument(
        "--print-summary-json", action="store_true",
        help="print the complete derived count summary after the status line")
    parser.add_argument(
        "--source-registry", default=SOURCE.SOURCE_REGISTRY_PATH)
    args = parser.parse_args()
    source_registry = json.load(open(args.source_registry, encoding="utf-8"))
    document = build_preflight(
        args.source_universe_root,
        categorical_rank_max_inclusive=args.categorical_rank_max_inclusive,
        source_registry=source_registry,
    )
    if args.output:
        _write_new(args.output, document)
    summary = document["body"]["summary"]
    print(
        "external_multiplicity_census_preflight=%s records=%d "
        "membership_unresolved=%d n_fibre_unresolved=%d "
        "exact_n_subset_fusion_multiplicity_max=%s "
        "external_rank_window_fusion_multiplicity_max=%s" % (
            summary["census_outcome"],
            summary["source_local_record_count"],
            summary["rank_window_membership_unresolved_count"],
            summary["in_window_n_fibre_unresolved_count"],
            summary["exact_n_subset_fusion_multiplicity_max"],
            summary["external_rank_window_fusion_multiplicity_max"],
        ))
    if args.print_summary_json:
        print(json.dumps(summary, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    _main()
