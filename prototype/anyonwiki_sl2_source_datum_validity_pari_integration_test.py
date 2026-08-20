#!/usr/bin/env python3
"""Exact FR_6_1_0_14 PARI-primary / Julia-Nemo cross-check.

This is a targeted scientific integration, not a development pre-push gate.
It freezes the current pinned source occurrence and exact failure witnesses
that originally exposed the generic SymPy compositum bottleneck.  The record
is not a rank, runtime, memory, or capability boundary, and a passing result is
not an external-error or record-disposition decision.
"""

from __future__ import annotations

from itertools import zip_longest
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
RECORD_ID = "anyonwiki:based-ring:FR_6_1_0_14"
EXPECTED_FAILURE_COUNTS = [
    0, 0, 0, 16, 6, 16, 16, 124, 0, 0, 0, 36, 36, 0]
_MISSING = object()


def main() -> None:
    root = os.environ.get("ANYONWIKI_DIR")
    if not root:
        raise RuntimeError("ANYONWIKI_DIR is required")
    if PRIMARY.PARI_EXACT.runtime_capability()["available"] is not True:
        raise RuntimeError("the targeted PARI/GP exact accelerator is required")
    registry = CI.loads_exact_json(
        (REPOSITORY_ROOT / "sources" / "manifest.json").read_text())
    started = time.monotonic()
    pari_calls = 0
    independent_calls = 0
    original_pari = PRIMARY.PARI_EXACT.evaluate_if_supported
    original_context = PRIMARY._construct_exact_field_context
    original_independent = INDEPENDENT._run

    def counted_pari(fp_document, block):
        nonlocal pari_calls
        pari_calls += 1
        return original_pari(fp_document, block)

    def forbidden_sympy_context(*_args, **_kwargs):
        raise AssertionError("FR6 reconstructed the superseded SymPy compositum")

    def counted_independent(request):
        nonlocal independent_calls
        independent_calls += 1
        return original_independent(request)

    rows = []
    with tempfile.TemporaryDirectory() as artifact_root:
        universe = UNIVERSE.generate(root, artifact_root, registry)
        primary = PRIMARY.AnyonWikiSL2SourceDatumValiditySession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry)
        independent = INDEPENDENT.AnyonWikiSL2IndependentValiditySession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry)
        PRIMARY.PARI_EXACT.evaluate_if_supported = counted_pari
        PRIMARY._construct_exact_field_context = forbidden_sympy_context
        INDEPENDENT._run = counted_independent
        try:
            for primary_candidate, independent_candidate in zip_longest(
                    primary.iter_record(RECORD_ID),
                    independent.iter_record(RECORD_ID),
                    fillvalue=_MISSING):
                if (
                        primary_candidate is _MISSING or
                        independent_candidate is _MISSING):
                    raise AssertionError("FR6 exact pair cardinalities differ")
                result = JOIN.join_built_candidates(
                    primary_candidate, independent_candidate)
                summary = result["summary"]
                failures = [
                    row["failure_count"]
                    for row in result["equation_results"]]
                if (
                        summary["state"] !=
                            "REFUTED_SOURCE_DATUM_SELF_CONSISTENCY_CANDIDATE" or
                        failures != EXPECTED_FAILURE_COUNTS or
                        result[
                            "primary_independent_exact_projection_agreement"]
                            is not True or
                        any(value is not False for key, value in result.items()
                            if key.endswith("_authority"))):
                    raise AssertionError(
                        "FR6 exact cross-check changed its scientific boundary")
                rows.append({
                    "pair_ordinal": result["pair_identity"][
                        "pair_ordinal_within_block"],
                    "failure_counts": failures,
                    "state": summary["state"],
                })
                del result, primary_candidate, independent_candidate
        finally:
            PRIMARY.PARI_EXACT.evaluate_if_supported = original_pari
            PRIMARY._construct_exact_field_context = original_context
            INDEPENDENT._run = original_independent

    if (
            [row["pair_ordinal"] for row in rows] != [1, 2, 3, 4] or
            pari_calls != 1 or independent_calls != 1):
        raise AssertionError("FR6 duplicated or omitted one exact backend run")
    print(CI.canonical_json({
        "test": "anyonwiki_sl2_source_datum_validity_pari_integration",
        "state": "PASS",
        "source_record_id": RECORD_ID,
        "physical_pair_results": rows,
        "one_pari_block_execution": True,
        "one_independent_julia_record_execution": True,
        "all_fourteen_equations_retained_per_pair": True,
        "first_error_stop_used": False,
        "source_correctness_authority": False,
        "categorifiability_authority": False,
        "external_error_authority": False,
        "record_disposition_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "union_authority": False,
        "timeout_or_ram_cap_applied": False,
        "wall_milliseconds_observed": int(round(
            (time.monotonic() - started) * 1000)),
    }))


if __name__ == "__main__":
    main()
