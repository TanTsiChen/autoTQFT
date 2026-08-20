#!/usr/bin/env python3
"""Stream the complete current primary exact AnyonWiki S+h parse domain.

The numerical counts are pinned-snapshot regression sentinels, never parser,
rank, time, or memory limits.  This harness grants no source-value truth,
source-datum validity, reproduction, mapping, error, disposition, release,
writer, product, census, or union authority.
"""

from __future__ import annotations

from collections import Counter
import hashlib
import os
from pathlib import Path
import resource
import tempfile
import time

import anyonwiki_sl2_exact_source_parse_primary_profile as PRIMARY
import canonical_identity as CI
import source_universe_anyonwiki as UNIVERSE


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent


def _extend_unique(seen: set[str], values, label: str) -> None:
    selected = list(values)
    if len(selected) != len(set(selected)) or not seen.isdisjoint(selected):
        raise AssertionError(label + " is reused across source records")
    seen.update(selected)


def main() -> None:
    root = os.environ.get("ANYONWIKI_DIR")
    if not root:
        raise RuntimeError("ANYONWIKI_DIR is required")
    registry = CI.loads_exact_json(
        (REPOSITORY_ROOT / "sources" / "manifest.json").read_text())
    started = time.monotonic()
    with tempfile.TemporaryDirectory() as artifact_root:
        universe = UNIVERSE.generate(root, artifact_root, registry)
        session = PRIMARY.AnyonWikiSL2PrimaryParseSession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry)
        selected = session.supported_record_ids()
        if len(selected) != 46:
            raise AssertionError(
                "current pinned supported-record sentinel changed: " +
                str(len(selected)))

        totals = Counter()
        residuals = Counter()
        block_states = Counter()
        receipt_ids: set[str] = set()
        predecessor_keys: set[str] = set()
        ordered_digest = hashlib.sha256()
        shared_artifacts = Counter()
        for record_id in selected:
            candidate = session.build(record_id)
            receipt = candidate.receipt
            body = receipt["body"]
            if body["source_record_id"] != record_id:
                raise AssertionError("primary receipt changed selected record")
            _extend_unique(receipt_ids, [receipt["receipt_id"]], "receipt identity")
            ordered_digest.update(
                len(receipt["receipt_id"].encode("ascii")).to_bytes(8, "big"))
            ordered_digest.update(receipt["receipt_id"].encode("ascii"))
            shared_artifacts.update(candidate.artifact_closure().keys())
            if not all(
                    value is False
                    for value in body["authority_boundaries"].values()):
                raise AssertionError("primary receipt escalated authority")
            totals.update(body["counts"])
            for block in body["blocks"]:
                block_states[block["block_state"]] += 1
                residuals.update(row["code"] for row in block["residuals"])
                _extend_unique(predecessor_keys, [
                    block["global_prefactor"]["predecessor_occurrence_key"]],
                    "prefactor occurrence key")
                for coordinate in block["s_coordinates"]:
                    _extend_unique(predecessor_keys, [
                        coordinate["predecessor_occurrence_key"]],
                        "S occurrence key")
                    residuals.update(
                        row["code"]
                        for row in coordinate.get("s_residuals", []))
                for vector in block["h_vectors"]:
                    for coordinate in vector["coordinates"]:
                        _extend_unique(predecessor_keys, [
                            coordinate["predecessor_occurrence_key"]],
                            "h occurrence key")
            del receipt
            del candidate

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
        if totals != expected_totals:
            raise AssertionError(
                "current pinned primary parse census changed: " + str(totals))
        if residuals != {
                "UNRESOLVED_SOURCE_ROOT_ORDER": 360,
                "UNDEFINED_FP_ALIAS": 1,
                "DECLARED_PHYSICAL_SHAPE_MISMATCH": 1,
                "UNSUPPORTED_SOURCE_TOKEN": 1}:
            raise AssertionError(
                "current pinned typed-residual census changed: " +
                str(residuals))
        if len(receipt_ids) != len(selected):
            raise AssertionError("primary receipt identity census is incomplete")
        if not any(count > 1 for count in shared_artifacts.values()):
            raise AssertionError(
                "content-addressed shared artifacts were incorrectly uniquified")

    elapsed = time.monotonic() - started
    maximum_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(CI.canonical_json({
        "test": "anyonwiki_sl2_exact_source_parse_primary_profile_integration",
        "state": "PASS",
        "current_pinned_record_count": len(selected),
        "totals": dict(totals),
        "block_states": dict(sorted(block_states.items())),
        "typed_residuals": dict(sorted(residuals.items())),
        "ordered_receipt_digest_sha256": ordered_digest.hexdigest(),
        "exact_expression_cache_entries_observed": len(
            session._parse_cache),
        "exact_h_cache_entries_observed": len(session._h_cache),
        "cache_eviction_or_size_cap_applied": False,
        "wall_milliseconds_observed": int(round(elapsed * 1000)),
        "max_rss_platform_units_observed": maximum_rss,
        "timeout_or_ram_cap_applied": False,
        "source_value_truth_authority": False,
        "source_datum_validity_result_authority": False,
        "blind_product_reproduction_authority": False,
        "record_disposition_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "union_authority": False,
    }))


if __name__ == "__main__":
    main()
