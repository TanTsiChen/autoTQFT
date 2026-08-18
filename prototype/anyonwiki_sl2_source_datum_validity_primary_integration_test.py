#!/usr/bin/env python3
"""Real pinned sentinels for the primary exact AnyonWiki S+h checker.

The selected record IDs cover a non-self-dual exact datum and each currently
known typed source residual class.  They are regression sentinels, not a rank,
record-count, or capability boundary.  The complete supported campaign belongs
to the later frozen primary+independent milestone.
"""

from __future__ import annotations

import copy
import os
from pathlib import Path
import tempfile
import time

import anyonwiki_sl2_source_datum_validity_primary as VALIDITY
import canonical_identity as CI
import source_universe_anyonwiki as UNIVERSE


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent


def _must_reject(callable_, label: str) -> None:
    try:
        callable_()
    except VALIDITY.AnyonWikiSL2SourceDatumValidityRejected:
        return
    raise AssertionError(label + " did not fail closed")


def _must_be_operational(callable_, label: str) -> None:
    try:
        callable_()
    except VALIDITY.AnyonWikiSL2SourceDatumValidityOperationalUnavailable:
        return
    raise AssertionError(label + " collapsed operational absence")


def main() -> None:
    root = os.environ.get("ANYONWIKI_DIR")
    if not root:
        raise RuntimeError("ANYONWIKI_DIR is required")
    registry = CI.loads_exact_json(
        (REPOSITORY_ROOT / "sources" / "manifest.json").read_text())
    cases = (
        (
            "anyonwiki:based-ring:FR_3_1_2_1", 1, 1,
            "PROVED_SOURCE_DATUM_SELF_CONSISTENCY_CANDIDATE"),
        (
            "anyonwiki:based-ring:FR_5_1_0_10", 1, 1,
            "TYPED_UNRESOLVED_SOURCE_DATUM"),
        (
            "anyonwiki:based-ring:FR_6_1_0_6", 1, 1,
            "TYPED_UNRESOLVED_SOURCE_DATUM"),
        (
            "anyonwiki:based-ring:FR_6_1_4_5", 1, 1,
            "TYPED_UNRESOLVED_SOURCE_DATUM"),
    )
    started = time.monotonic()
    with tempfile.TemporaryDirectory() as artifact_root:
        universe = UNIVERSE.generate(root, artifact_root, registry)
        session = VALIDITY.AnyonWikiSL2SourceDatumValiditySession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry)
        supported = set(session.supported_record_ids())
        if any(record_id not in supported for record_id, *_rest in cases):
            raise AssertionError("one real validity sentinel left the source domain")

        results = []
        retained_candidate = None
        for record_id, block_ordinal, pair_ordinal, expected_state in cases:
            candidate = session.build_pair(
                record_id, block_ordinal=block_ordinal,
                pair_ordinal_within_block=pair_ordinal)
            receipt = candidate.receipt
            body = receipt["body"]
            if (
                    body["source_record_id"] != record_id or
                    body["pair_identity"]["block_ordinal"] != block_ordinal or
                    body["pair_identity"]["pair_ordinal_within_block"] !=
                        pair_ordinal or
                    body["summary"]["state"] != expected_state or
                    tuple(row["equation"] for row in body[
                        "equation_results"]) != VALIDITY.EQUATIONS or
                    any(value is not False for value in body[
                        "authority_boundaries"].values())):
                raise AssertionError("real source-datum sentinel changed boundary")
            if expected_state.startswith("PROVED"):
                if body["summary"]["proved_equation_count"] != 14:
                    raise AssertionError("exact sentinel omitted a proved equation")
            else:
                if (
                        body["summary"]["failure_count"] != 0 or
                        body["summary"]["quantifier_unresolved"] == 0):
                    raise AssertionError(
                        "typed source residual became a mathematical refutation")
            VALIDITY.validate_with_artifacts(
                receipt, candidate.artifact_closure())
            results.append({
                "source_record_id": record_id,
                "state": body["summary"]["state"],
                "failure_count": body["summary"]["failure_count"],
                "quantifier_unresolved": body["summary"][
                    "quantifier_unresolved"],
            })
            if retained_candidate is None:
                retained_candidate = candidate
            else:
                del candidate

        assert retained_candidate is not None
        changed = retained_candidate.receipt
        changed["body"]["equation_results"][11]["state"] = "DISPROVED"
        changed["receipt_id"] = VALIDITY.receipt_id(changed["body"])
        _must_reject(
            lambda: VALIDITY.validate_with_artifacts(
                changed, retained_candidate.artifact_closure()),
            "stored equation mutation")

        missing = retained_candidate.artifact_closure()
        checker_id = retained_candidate.receipt["body"]["bindings"][
            "checker_component"]["artifact_id"]
        del missing[checker_id]
        _must_be_operational(
            lambda: VALIDITY.validate_with_artifacts(
                retained_candidate.receipt, missing),
            "missing exact checker bytes")

    print(CI.canonical_json({
        "test": "anyonwiki_sl2_source_datum_validity_primary_integration",
        "state": "PASS",
        "real_sentinels": results,
        "nonselfdual_dual_first_source_datum_proved": True,
        "known_source_residuals_remain_typed_unresolved": True,
        "all_fourteen_equations_retained": True,
        "source_correctness_authority": False,
        "categorifiability_authority": False,
        "external_error_authority": False,
        "record_disposition_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "timeout_or_ram_cap_applied": False,
        "wall_milliseconds_observed": int(round(
            (time.monotonic() - started) * 1000)),
    }))


if __name__ == "__main__":
    main()
