#!/usr/bin/env python3
"""Full streamed current-snapshot exact AnyonWiki S+h validity campaign.

The current 46 records, 97 physical S blocks, and 410 S+h pairings are pinned
snapshot sentinels, not rank, record, runtime, memory, or capability limits.
Every pairing executes the complete fourteen-condition primary calculation and
is joined exactly to one independently parsed Julia/Nemo record execution.

This harness creates no persistent scientific or release artifact.  A passing
run proves only complete process-local coverage and exact two-path agreement
for the current supported source slice.  Source truth, categorifiability,
database reproduction, mapping, external error, disposition, admission,
release, writer, product, novelty, census, genesis, and union authority remain
false.
"""

from __future__ import annotations

from collections import Counter
import hashlib
from itertools import zip_longest
import os
from pathlib import Path
import sys
import tempfile
import time

import anyonwiki_sl2_source_datum_validity_independent as INDEPENDENT
import anyonwiki_sl2_source_datum_validity_join as JOIN
import anyonwiki_sl2_source_datum_validity_primary as PRIMARY
import canonical_identity as CI
import source_universe_anyonwiki as UNIVERSE


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
_MISSING = object()


def _progress(event: str, **fields: object) -> None:
    """Emit one low-frequency operational observation, never scientific state."""
    print(CI.canonical_json({
        "event": event,
        "elapsed_milliseconds_observed": int(round(
            (time.monotonic() - fields.pop("started")) * 1000)),
        **fields,
    }), file=sys.stderr, flush=True)


def main() -> None:
    root = os.environ.get("ANYONWIKI_DIR")
    if not root:
        raise RuntimeError("ANYONWIKI_DIR is required")
    registry = CI.loads_exact_json(
        (REPOSITORY_ROOT / "sources" / "manifest.json").read_text())
    state_census = Counter()
    equation_state_census = Counter()
    failure_kind_census = Counter()
    unresolved_reason_census = Counter()
    block_identities = set()
    required_field_context_identities = set()
    pari_eligible_block_identities = set()
    pari_gauss_eligible_block_identities = set()
    pair_identities = set()
    primary_receipt_ids = set()
    independent_receipt_ids = set()
    independent_execution_ids = set()
    science_digest = hashlib.sha256()
    science_digest.update(
        b"autoTQFT\0anyonwiki-s-h-validity-science-projection@v1\0")
    implementation_digest = hashlib.sha256()
    implementation_digest.update(
        b"autoTQFT\0anyonwiki-s-h-validity-implementation-projection@v1\0")
    total_quantifiers = 0
    checked_quantifiers = 0
    unresolved_quantifiers = 0
    primary_evaluation_count = 0
    primary_static_s_evaluation_count = 0
    primary_field_context_construction_count = 0
    pari_attempted_blocks = set()
    pari_supported_blocks = set()
    pari_gauss_attempted_blocks = set()
    pari_gauss_supported_blocks = set()
    sympy_context_keys = set()
    independent_execution_count = 0
    source_parse_join_count = 0
    independent_cyclotomic_block_count = 0
    independent_cyclotomic_gauss_only_block_count = 0
    independent_qqbar_fallback_block_count = 0
    independent_live_worker_start_count = 0
    started = time.monotonic()
    stage_timings: dict[str, int] = {}

    original_primary_evaluate = PRIMARY._evaluate_pair
    original_primary_static = PRIMARY._evaluate_exact_s_conditions
    original_primary_field_context = PRIMARY._construct_exact_field_context
    original_pari_evaluate = PRIMARY.PARI_EXACT.evaluate_if_supported
    original_pari_gauss_evaluate = (
        PRIMARY.PARI_EXACT.evaluate_gauss_if_supported)
    original_live_worker_init = INDEPENDENT._LiveJuliaWorker.__init__
    original_live_worker_execute = INDEPENDENT._LiveJuliaWorker.execute
    original_source_parse_join = (
        JOIN.PARSE_CONTRACT.validate_primary_independent_pair)

    def counted_primary(*args, **kwargs):
        nonlocal primary_evaluation_count
        primary_evaluation_count += 1
        return original_primary_evaluate(*args, **kwargs)

    def counted_primary_static(*args, **kwargs):
        nonlocal primary_static_s_evaluation_count
        primary_static_s_evaluation_count += 1
        return original_primary_static(*args, **kwargs)

    def counted_primary_field_context(*args, **kwargs):
        nonlocal primary_field_context_construction_count
        primary_field_context_construction_count += 1
        fp_document, block, conductor = args[:3]
        key = (
            fp_document["body"]["source_record_id"],
            block["source_block_id"], block["block_ordinal"], conductor)
        if key in sympy_context_keys:
            raise AssertionError("one SymPy field context was reconstructed")
        sympy_context_keys.add(key)
        return original_primary_field_context(*args, **kwargs)

    def counted_pari(fp_document, block):
        key = (
            fp_document["body"]["source_record_id"],
            block["source_block_id"], block["block_ordinal"])
        if key in pari_attempted_blocks:
            raise AssertionError("one PARI block projection was recomputed")
        pari_attempted_blocks.add(key)
        result = original_pari_evaluate(fp_document, block)
        if result is not None:
            pari_supported_blocks.add(key)
        return result

    def counted_pari_gauss(fp_document, block):
        key = (
            fp_document["body"]["source_record_id"],
            block["source_block_id"], block["block_ordinal"])
        if key in pari_gauss_attempted_blocks:
            raise AssertionError("one PARI h-only block projection was recomputed")
        pari_gauss_attempted_blocks.add(key)
        result = original_pari_gauss_evaluate(fp_document, block)
        if result is not None:
            pari_gauss_supported_blocks.add(key)
        return result

    def counted_live_worker_init(worker):
        nonlocal independent_live_worker_start_count
        independent_live_worker_start_count += 1
        return original_live_worker_init(worker)

    def counted_independent(worker, request):
        nonlocal independent_execution_count
        independent_execution_count += 1
        return original_live_worker_execute(worker, request)

    def counted_source_parse_join(*args, **kwargs):
        nonlocal source_parse_join_count
        source_parse_join_count += 1
        return original_source_parse_join(*args, **kwargs)

    with tempfile.TemporaryDirectory() as artifact_root:
        stage_started = time.monotonic()
        _progress("source_universe_start", started=started)
        universe = UNIVERSE.generate(root, artifact_root, registry)
        stage_timings["source_universe"] = int(round(
            (time.monotonic() - stage_started) * 1000))
        _progress("source_universe_complete", started=started)
        stage_started = time.monotonic()
        primary = PRIMARY.AnyonWikiSL2SourceDatumValiditySession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry)
        independent = INDEPENDENT.AnyonWikiSL2IndependentValiditySession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry)
        primary_ids = primary.supported_record_ids()
        independent_ids = independent.supported_record_ids()
        if primary_ids != independent_ids:
            raise AssertionError("primary and independent source domains differ")
        if len(primary_ids) != 46:
            raise AssertionError(
                "current pinned supported-record sentinel changed")
        stage_timings["session_construction"] = int(round(
            (time.monotonic() - stage_started) * 1000))
        _progress(
            "session_construction_complete", started=started,
            supported_record_count=len(primary_ids))

        PRIMARY._evaluate_pair = counted_primary
        PRIMARY._evaluate_exact_s_conditions = counted_primary_static
        PRIMARY._construct_exact_field_context = counted_primary_field_context
        PRIMARY.PARI_EXACT.evaluate_if_supported = counted_pari
        PRIMARY.PARI_EXACT.evaluate_gauss_if_supported = counted_pari_gauss
        INDEPENDENT._LiveJuliaWorker.__init__ = counted_live_worker_init
        INDEPENDENT._LiveJuliaWorker.execute = counted_independent
        JOIN.PARSE_CONTRACT.validate_primary_independent_pair = (
            counted_source_parse_join)
        stage_started = time.monotonic()
        try:
            with independent.live_record_stream():
                for record_ordinal, record_id in enumerate(
                        primary_ids, start=1):
                    record_started = time.monotonic()
                    _progress(
                        "record_start", started=started,
                        record_ordinal=record_ordinal,
                        supported_record_count=len(primary_ids),
                        source_record_id=record_id)
                    record_execution_ids = set()
                    record_pair_count = 0
                    record_join = None
                    primary_stream = primary.iter_record(record_id)
                    independent_stream = independent.iter_record(record_id)
                    for primary_candidate, independent_candidate in zip_longest(
                            primary_stream, independent_stream,
                            fillvalue=_MISSING):
                        if (
                                primary_candidate is _MISSING or
                                independent_candidate is _MISSING):
                            raise AssertionError(
                                "primary and independent pair cardinalities differ")
                        if record_join is None:
                            record_join = JOIN.AnyonWikiSL2LiveRecordJoinContext(
                                primary_candidate, independent_candidate)
                        result = record_join.join(
                            primary_candidate, independent_candidate)
                        if result[
                                "primary_mathematics_freshly_replayed_by_join"] is not False:
                            raise AssertionError(
                                "live join recomputed primary mathematics")
                        if result[
                                "primary_independent_exact_projection_agreement"] is not True:
                            raise AssertionError("one exact pair did not agree")
                        if any(value is not False for key, value in result.items()
                               if key.endswith("_authority")):
                            raise AssertionError("full stream escalated authority")
                        body = independent_candidate.receipt["body"]
                        execution_reference = body["bindings"][
                            "independent_execution"]
                        execution_id = execution_reference["artifact_id"]
                        if execution_id not in record_execution_ids:
                            if execution_id in independent_execution_ids:
                                raise AssertionError(
                                    "one independent execution crossed records")
                            independent_execution_ids.add(execution_id)
                            closure = independent_candidate.artifact_closure()
                            execution = CI.loads_exact_json(
                                closure[execution_id].decode("utf-8"))
                            observations = execution[
                                "implementation_observations"]
                            independent_cyclotomic_block_count += observations[
                                "exact_cyclotomic_block_count"]
                            independent_cyclotomic_gauss_only_block_count += (
                                observations[
                                    "exact_cyclotomic_gauss_only_block_count"])
                            independent_qqbar_fallback_block_count += observations[
                                "complete_qqbar_fallback_block_count"]
                            del closure, execution, observations
                        record_execution_ids.add(execution_id)
                        pair = result["pair_identity"]
                        pair_key = (
                            record_id, pair["source_block_id"],
                            pair["block_ordinal"],
                            pair["pair_ordinal_within_block"])
                        if pair_key in pair_identities:
                            raise AssertionError("one physical pairing was reused")
                        pair_identities.add(pair_key)
                        block_identities.add((
                            record_id, pair["source_block_id"],
                            pair["block_ordinal"]))
                        if result["equation_results"][1]["state"] == "PROVED":
                            required_field_context_identities.add((
                                record_id, pair["source_block_id"],
                                pair["block_ordinal"], result["summary"][
                                    "derived"]["common_theta_order"]))
                            if result["equation_results"][8]["state"] == "PROVED":
                                pari_eligible_block_identities.add((
                                    record_id, pair["source_block_id"],
                                    pair["block_ordinal"]))
                        elif result["equation_results"][8]["state"] == "PROVED":
                            pari_gauss_eligible_block_identities.add((
                                record_id, pair["source_block_id"],
                                pair["block_ordinal"]))
                        primary_id = primary_candidate.receipt["receipt_id"]
                        independent_id = independent_candidate.receipt["receipt_id"]
                        if primary_id in primary_receipt_ids:
                            raise AssertionError(
                                "one primary result identity was reused")
                        if independent_id in independent_receipt_ids:
                            raise AssertionError(
                                "one independent result identity was reused")
                        primary_receipt_ids.add(primary_id)
                        independent_receipt_ids.add(independent_id)
                        summary = result["summary"]
                        state_census[summary["state"]] += 1
                        total_quantifiers += summary["quantifier_total"]
                        checked_quantifiers += summary["quantifier_checked"]
                        unresolved_quantifiers += summary["quantifier_unresolved"]
                        for equation in result["equation_results"]:
                            equation_state_census[
                                equation["equation"] + ":" +
                                equation["state"]] += 1
                            for failure in equation["failures"]:
                                failure_kind_census[failure["kind"]] += 1
                            for reason in equation["unresolved_reasons"]:
                                unresolved_reason_census[reason] += 1
                        science_digest.update(CI.canonical_bytes(
                            JOIN.science_result_projection(result)))
                        implementation_digest.update(CI.canonical_bytes(
                            JOIN.implementation_result_projection(result)))
                        record_pair_count += 1
                        del result, primary_candidate, independent_candidate
                    if record_pair_count == 0 or len(record_execution_ids) != 1:
                        raise AssertionError(
                            "one source record lacked exactly one independent execution")
                    _progress(
                        "record_complete", started=started,
                        record_ordinal=record_ordinal,
                        supported_record_count=len(primary_ids),
                        source_record_id=record_id,
                        physical_pair_count=record_pair_count,
                        record_wall_milliseconds_observed=int(round(
                            (time.monotonic() - record_started) * 1000)))
        finally:
            PRIMARY._evaluate_pair = original_primary_evaluate
            PRIMARY._evaluate_exact_s_conditions = original_primary_static
            PRIMARY._construct_exact_field_context = (
                original_primary_field_context)
            PRIMARY.PARI_EXACT.evaluate_if_supported = original_pari_evaluate
            PRIMARY.PARI_EXACT.evaluate_gauss_if_supported = (
                original_pari_gauss_evaluate)
            INDEPENDENT._LiveJuliaWorker.__init__ = (
                original_live_worker_init)
            INDEPENDENT._LiveJuliaWorker.execute = (
                original_live_worker_execute)
            JOIN.PARSE_CONTRACT.validate_primary_independent_pair = (
                original_source_parse_join)
        stage_timings["primary_independent_stream"] = int(round(
            (time.monotonic() - stage_started) * 1000))

    if (
            len(block_identities) != 97 or len(pair_identities) != 410 or
            len(primary_receipt_ids) != 410 or
            len(independent_receipt_ids) != 410):
        raise AssertionError("current pinned physical coverage sentinel changed")
    expected_sympy_context_keys = {
        key for key in required_field_context_identities
        if key[:3] not in pari_supported_blocks}
    required_primary_blocks = {
        key[:3] for key in required_field_context_identities}
    sympy_context_blocks = {key[:3] for key in sympy_context_keys}
    if (
            primary_evaluation_count != len(pair_identities) or
            primary_static_s_evaluation_count != len(sympy_context_keys) or
            primary_field_context_construction_count != len(
                sympy_context_keys) or
            sympy_context_keys != expected_sympy_context_keys or
            pari_attempted_blocks != pari_eligible_block_identities or
            pari_gauss_attempted_blocks !=
                pari_gauss_eligible_block_identities or
            required_primary_blocks !=
                pari_supported_blocks | sympy_context_blocks or
            not pari_supported_blocks <= pari_attempted_blocks or
            not pari_attempted_blocks <= block_identities or
            any(key[:3] in pari_supported_blocks for key in sympy_context_keys) or
            independent_execution_count != len(primary_ids) or
            independent_live_worker_start_count != 1 or
            len(independent_execution_ids) != len(primary_ids) or
            source_parse_join_count != len(primary_ids) or
            independent_cyclotomic_block_count +
                independent_cyclotomic_gauss_only_block_count +
                independent_qqbar_fallback_block_count !=
                len(block_identities)):
        raise AssertionError("full stream duplicated or omitted mathematics")
    if (
            total_quantifiers != checked_quantifiers + unresolved_quantifiers or
            sum(state_census.values()) != len(pair_identities)):
        raise AssertionError("full stream quantifier accounting is incomplete")

    print(CI.canonical_json({
        "test": "anyonwiki_sl2_source_datum_validity_full_integration",
        "state": "PASS",
        "current_pinned_snapshot_sentinels": {
            "supported_record_count": len(primary_ids),
            "physical_s_block_count": len(block_identities),
            "physical_s_h_pair_count": len(pair_identities),
        },
        "sentinels_are_capability_limits": False,
        "state_census": dict(sorted(state_census.items())),
        "equation_state_census": dict(sorted(equation_state_census.items())),
        "failure_kind_census": dict(sorted(failure_kind_census.items())),
        "unresolved_reason_census": dict(sorted(
            unresolved_reason_census.items())),
        "quantifier_accounting": {
            "total": total_quantifiers,
            "checked": checked_quantifiers,
            "unresolved": unresolved_quantifiers,
        },
        "primary_evaluation_count": primary_evaluation_count,
        "primary_static_s_evaluation_count": (
            primary_static_s_evaluation_count),
        "primary_field_context_construction_count": (
            primary_field_context_construction_count),
        "primary_pari_attempted_block_count": len(pari_attempted_blocks),
        "primary_pari_eligible_block_count": len(
            pari_eligible_block_identities),
        "primary_pari_supported_block_count": len(pari_supported_blocks),
        "primary_pari_gauss_attempted_block_count": len(
            pari_gauss_attempted_blocks),
        "primary_pari_gauss_supported_block_count": len(
            pari_gauss_supported_blocks),
        "primary_sympy_context_count": len(sympy_context_keys),
        "primary_exact_algebra_context_count": len(
            required_field_context_identities),
        "independent_record_execution_count": independent_execution_count,
        "independent_live_worker_start_count": (
            independent_live_worker_start_count),
        "independent_exact_cyclotomic_block_count": (
            independent_cyclotomic_block_count),
        "independent_exact_cyclotomic_gauss_only_block_count": (
            independent_cyclotomic_gauss_only_block_count),
        "independent_complete_qqbar_fallback_block_count": (
            independent_qqbar_fallback_block_count),
        "ordered_science_projection_digest_sha256": science_digest.hexdigest(),
        "ordered_implementation_projection_digest_sha256": (
            implementation_digest.hexdigest()),
        "science_projection_excludes_checker_receipt_identity": True,
        "stage_wall_milliseconds_observed": stage_timings,
        "one_primary_evaluation_per_pair": True,
        "one_complete_primary_backend_route_per_physical_block": True,
        "pari_unsupported_blocks_use_complete_exact_sympy_fallback": True,
        "one_independent_julia_execution_per_record": True,
        "one_live_independent_julia_process_for_ordered_record_stream": True,
        "all_fourteen_equations_retained_per_pair": True,
        "first_error_stop_used": False,
        "persistent_assurance_artifact_created": False,
        "source_correctness_authority": False,
        "categorifiability_authority": False,
        "external_error_authority": False,
        "record_disposition_authority": False,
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
