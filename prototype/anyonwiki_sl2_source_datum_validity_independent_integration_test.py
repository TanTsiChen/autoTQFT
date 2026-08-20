#!/usr/bin/env python3
"""Real pinned sentinels for the exact primary/independent S+h join.

The selected records cover one exact non-self-dual datum and every currently
known typed source-residual class.  They are regression sentinels, not a rank,
record-count, runtime, memory, or capability boundary.
"""

from __future__ import annotations

import os
from pathlib import Path
import tempfile
import time

import anyonwiki_sl2_source_datum_validity_independent as INDEPENDENT
import anyonwiki_sl2_source_datum_validity_join as JOIN
import anyonwiki_sl2_source_datum_validity_primary as PRIMARY
import canonical_identity as CI
import source_universe_anyonwiki as UNIVERSE


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    root = os.environ.get("ANYONWIKI_DIR")
    if not root:
        raise RuntimeError("ANYONWIKI_DIR is required")
    registry = CI.loads_exact_json(
        (REPOSITORY_ROOT / "sources" / "manifest.json").read_text())
    cases = (
        ("anyonwiki:based-ring:FR_3_1_2_1", 1, 1,
         "PROVED_SOURCE_DATUM_SELF_CONSISTENCY_CANDIDATE"),
        ("anyonwiki:based-ring:FR_5_1_0_10", 1, 1,
         "TYPED_UNRESOLVED_SOURCE_DATUM"),
        ("anyonwiki:based-ring:FR_6_1_0_6", 1, 1,
         "TYPED_UNRESOLVED_SOURCE_DATUM"),
        ("anyonwiki:based-ring:FR_6_1_4_5", 1, 1,
         "TYPED_UNRESOLVED_SOURCE_DATUM"),
    )
    started = time.monotonic()
    rows = []
    with tempfile.TemporaryDirectory() as artifact_root:
        universe = UNIVERSE.generate(root, artifact_root, registry)
        primary = PRIMARY.AnyonWikiSL2SourceDatumValiditySession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry)
        independent = INDEPENDENT.AnyonWikiSL2IndependentValiditySession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry)
        if primary.supported_record_ids() != independent.supported_record_ids():
            raise AssertionError("primary and independent source domains differ")
        for record_id, block_ordinal, pair_ordinal, expected_state in cases:
            primary_candidate = primary.build_pair(
                record_id, block_ordinal=block_ordinal,
                pair_ordinal_within_block=pair_ordinal)
            independent_candidate = None
            execution_references = set()
            pair_count = 0
            for candidate in independent.iter_record(record_id):
                pair_count += 1
                execution_references.add(candidate.receipt["body"]["bindings"][
                    "independent_execution"]["artifact_id"])
                pair = candidate.receipt["body"]["pair_identity"]
                if (
                        pair["block_ordinal"] == block_ordinal and
                        pair["pair_ordinal_within_block"] == pair_ordinal):
                    independent_candidate = candidate
                else:
                    del candidate
            if independent_candidate is None:
                raise AssertionError("independent execution omitted selected pair")
            if len(execution_references) != 1:
                raise AssertionError("one record used more than one Julia execution")
            result = JOIN.validate_primary_independent_pair(
                primary_candidate.receipt,
                primary_candidate.artifact_closure(),
                independent_candidate.receipt,
                independent_candidate.artifact_closure())
            INDEPENDENT.replay_with_artifacts(
                independent_candidate.receipt,
                independent_candidate.artifact_closure())
            summary = result["summary"]
            if summary["state"] != expected_state:
                raise AssertionError("real source-datum state changed")
            if expected_state.startswith("PROVED"):
                if summary["proved_equation_count"] != 14:
                    raise AssertionError("proved datum omitted an equation")
            elif (
                    summary["failure_count"] != 0 or
                    summary["quantifier_unresolved"] == 0):
                raise AssertionError(
                    "typed source residual became a mathematical refutation")
            if any(value is not False for key, value in result.items()
                   if key.endswith("_authority")):
                raise AssertionError("exact join escalated authority")
            rows.append({
                "source_record_id": record_id,
                "record_pair_count": pair_count,
                "selected_pair": result["pair_identity"],
                "state": summary["state"],
                "failure_count": summary["failure_count"],
                "quantifier_unresolved": summary["quantifier_unresolved"],
            })

    print(CI.canonical_json({
        "test": (
            "anyonwiki_sl2_source_datum_validity_independent_integration"),
        "state": "PASS",
        "real_sentinels": rows,
        "one_julia_process_per_record": True,
        "independent_record_execution_freshly_replayed": True,
        "all_fourteen_equations_retained": True,
        "nonselfdual_dual_first_source_datum_proved": True,
        "known_source_residuals_remain_typed_unresolved": True,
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

