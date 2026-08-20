#!/usr/bin/env python3
"""Stream the complete current primary/independent exact AnyonWiki S+h join.

The numerical counts are pinned-snapshot regression sentinels, never parser,
rank, time, memory, or scientific capability limits.  This process-local test
persists no candidate or join artifact and grants no source-value truth,
source-datum validity, reproduction, mapping, error, disposition, admission,
release, writer, product, census, novelty, genesis, or union authority.
"""

from __future__ import annotations

from collections import Counter
import hashlib
import os
from pathlib import Path
import resource
import tempfile
import time

import anyonwiki_sl2_exact_source_parse_contract as CONTRACT
import anyonwiki_sl2_exact_source_parse_independent_profile as INDEPENDENT
import anyonwiki_sl2_exact_source_parse_primary_profile as PRIMARY
import canonical_identity as CI
import source_universe_anyonwiki as UNIVERSE


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent


def _extend_unique(seen: set[str], values, label: str) -> None:
    selected = list(values)
    if len(selected) != len(set(selected)) or not seen.isdisjoint(selected):
        raise AssertionError(label + " is reused across source records")
    seen.update(selected)


def _residual_census(body: dict) -> Counter:
    result = Counter()
    for block in body["blocks"]:
        result.update(row["code"] for row in block["residuals"])
        for coordinate in block["s_coordinates"]:
            result.update(
                row["code"] for row in coordinate.get("s_residuals", []))
    return result


def _occurrence_keys(body: dict):
    for block in body["blocks"]:
        yield block["global_prefactor"]["predecessor_occurrence_key"]
        for coordinate in block["s_coordinates"]:
            yield coordinate["predecessor_occurrence_key"]
        for vector in block["h_vectors"]:
            for coordinate in vector["coordinates"]:
                yield coordinate["predecessor_occurrence_key"]


def main() -> None:
    root = os.environ.get("ANYONWIKI_DIR")
    if not root:
        raise RuntimeError("ANYONWIKI_DIR is required")
    registry = CI.loads_exact_json(
        (REPOSITORY_ROOT / "sources" / "manifest.json").read_text())
    started = time.monotonic()
    with tempfile.TemporaryDirectory() as artifact_root:
        universe = UNIVERSE.generate(root, artifact_root, registry)
        primary = PRIMARY.AnyonWikiSL2PrimaryParseSession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry)
        independent = INDEPENDENT.AnyonWikiSL2IndependentParseSession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry)
        selected = primary.supported_record_ids()
        if selected != independent.supported_record_ids():
            raise AssertionError(
                "primary and independent supported source domains differ")
        if len(selected) != 46:
            raise AssertionError(
                "current pinned supported-record sentinel changed: " +
                str(len(selected)))

        totals = Counter()
        residuals = Counter()
        block_states = Counter()
        primary_receipt_ids: set[str] = set()
        independent_receipt_ids: set[str] = set()
        occurrence_keys: set[str] = set()
        ordered_join_digest = hashlib.sha256()
        primary_shared_artifacts = Counter()
        independent_shared_artifacts = Counter()
        joined_count = 0

        for record_id in selected:
            primary_candidate = primary.build(record_id)
            independent_candidate = independent.build(record_id)
            primary_receipt = primary_candidate.receipt
            independent_receipt = independent_candidate.receipt
            if (
                primary_receipt["body"]["source_record_id"] != record_id or
                independent_receipt["body"]["source_record_id"] != record_id
            ):
                raise AssertionError("exact parse changed the selected record")
            join = CONTRACT.validate_primary_independent_pair(
                primary_receipt, independent_receipt)
            if (
                join["source_record_id"] != record_id or
                join["primary_independent_exact_projection_agreement"] is not True
            ):
                raise AssertionError("exact parse join changed its source subject")
            if any(
                    value is not False for key, value in join.items()
                    if key.endswith("_authority")):
                raise AssertionError("process-local join escalated authority")
            if primary_receipt["body"]["counts"] != independent_receipt[
                    "body"]["counts"]:
                raise AssertionError("primary and independent counts differ")
            primary_residuals = _residual_census(primary_receipt["body"])
            independent_residuals = _residual_census(
                independent_receipt["body"])
            if primary_residuals != independent_residuals:
                raise AssertionError(
                    "primary and independent residual classifications differ")

            _extend_unique(
                primary_receipt_ids, [primary_receipt["receipt_id"]],
                "primary receipt identity")
            _extend_unique(
                independent_receipt_ids, [independent_receipt["receipt_id"]],
                "independent receipt identity")
            _extend_unique(
                occurrence_keys, _occurrence_keys(primary_receipt["body"]),
                "source mathematical occurrence key")
            totals.update(primary_receipt["body"]["counts"])
            residuals.update(primary_residuals)
            block_states.update(
                block["block_state"] for block in
                primary_receipt["body"]["blocks"])
            primary_shared_artifacts.update(
                primary_candidate.artifact_closure().keys())
            independent_shared_artifacts.update(
                independent_candidate.artifact_closure().keys())
            framed = CI.canonical_bytes({
                "source_record_id": record_id,
                "primary_receipt_id": primary_receipt["receipt_id"],
                "independent_receipt_id": independent_receipt["receipt_id"],
                "projection_sha256": join["projection_sha256"],
            })
            ordered_join_digest.update(len(framed).to_bytes(8, "big"))
            ordered_join_digest.update(framed)
            joined_count += 1
            del join
            del primary_receipt
            del independent_receipt
            del primary_candidate
            del independent_candidate

        expected_totals = {
            "block_count": 97,
            "s_coordinate_count": 5298,
            "h_vector_count": 410,
            "h_coordinate_count": 3048,
            "parsed_exact_coordinate_count": 7985,
            "typed_unresolved_coordinate_count": 361,
            "parsed_exact_s_cell_count": 4937,
            "typed_unresolved_s_cell_count": 361,
            "parsed_exact_global_prefactor_count": 97,
            "typed_unresolved_global_prefactor_count": 0,
        }
        expected_residuals = {
            "UNRESOLVED_SOURCE_ROOT_ORDER": 360,
            "UNDEFINED_FP_ALIAS": 1,
            "DECLARED_PHYSICAL_SHAPE_MISMATCH": 1,
            "UNSUPPORTED_SOURCE_TOKEN": 1,
        }
        if totals != expected_totals:
            raise AssertionError(
                "current pinned exact-join census changed: " + str(totals))
        if residuals != expected_residuals:
            raise AssertionError(
                "current pinned exact-join residual census changed: " +
                str(residuals))
        if block_states != {"PARSED_EXACT": 84, "TYPED_UNRESOLVED": 13}:
            raise AssertionError(
                "current pinned whole-block census changed: " +
                str(block_states))
        if joined_count != len(selected):
            raise AssertionError("exact-join stream stopped before exhaustion")
        expected_occurrence_count = (
            totals["block_count"] + totals["s_coordinate_count"] +
            totals["h_coordinate_count"])
        if len(occurrence_keys) != expected_occurrence_count:
            raise AssertionError(
                "mathematical source-occurrence accounting is incomplete")
        if not any(count > 1 for count in primary_shared_artifacts.values()):
            raise AssertionError("primary shared content was incorrectly uniquified")
        if not any(count > 1 for count in independent_shared_artifacts.values()):
            raise AssertionError(
                "independent shared content was incorrectly uniquified")

    elapsed = time.monotonic() - started
    maximum_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(CI.canonical_json({
        "test": (
            "anyonwiki_sl2_exact_source_parse_independent_profile_integration"),
        "state": "PASS",
        "current_pinned_record_count": len(selected),
        "primary_independent_join_count": joined_count,
        "totals": dict(totals),
        "block_states": dict(sorted(block_states.items())),
        "typed_residuals": dict(sorted(residuals.items())),
        "ordered_join_digest_sha256": ordered_join_digest.hexdigest(),
        "one_primary_build_per_selected_record": True,
        "one_independent_build_per_selected_record": True,
        "candidate_batch_retained": False,
        "persistent_candidate_or_join_artifact_written": False,
        "wall_milliseconds_observed": int(round(elapsed * 1000)),
        "max_rss_platform_units_observed": maximum_rss,
        "timeout_or_ram_cap_applied": False,
        "source_value_truth_authority": False,
        "source_datum_validity_result_authority": False,
        "blind_product_reproduction_authority": False,
        "mapping_or_equivalence_authority": False,
        "external_error_authority": False,
        "record_disposition_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "census_novelty_or_genesis_authority": False,
        "union_authority": False,
    }))


if __name__ == "__main__":
    main()
