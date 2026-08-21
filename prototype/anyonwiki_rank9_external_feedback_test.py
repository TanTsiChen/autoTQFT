#!/usr/bin/env python3
"""Cheap structural and adversarial checks for the rank-nine scaffold."""

from __future__ import annotations

from contextlib import contextmanager
import copy
import inspect
import json
from pathlib import Path
import tempfile

import anyonwiki_rank9_external_feedback as FEEDBACK


class _Candidate:
    def __init__(self, receipt):
        self._receipt = receipt

    @property
    def receipt(self):
        return copy.deepcopy(self._receipt)


def _block_sizes(block_count, assertion_count):
    quotient, remainder = divmod(assertion_count, block_count)
    return [quotient + (ordinal < remainder) for ordinal in range(block_count)]


def _receipt(role, record, assertion_delta=0):
    assertion_count = record["source_assertion_count"] + assertion_delta
    sizes = _block_sizes(record["physical_s_block_count"], assertion_count)
    blocks = [
        {
            "source_block_id": ordinal,
            "block_ordinal": ordinal,
            "h_vectors": [
                {"pair_ordinal_within_block": pair}
                for pair in range(1, size + 1)
            ],
        }
        for ordinal, size in enumerate(sizes, start=1)
    ]
    return {
        "receipt_id": role + "-receipt:" + record["record_id"],
        "body": {
            "source_id": "anyonwiki",
            "source_record_id": record["record_id"],
            "rank": 9,
            "blocks": blocks,
            "counts": {
                "block_count": len(blocks),
                "h_vector_count": assertion_count,
            },
        },
    }


class _PrimarySession(FEEDBACK.SOURCE_P.AnyonWikiSL2PrimaryParseSession):
    def __init__(self, records, domain=None, bad_record=None):
        self.records = records
        self.domain = tuple(records) if domain is None else tuple(domain)
        self.bad_record = bad_record

    def supported_record_ids(self):
        return self.domain

    def build(self, record_id):
        delta = 1 if record_id == self.bad_record else 0
        return _Candidate(_receipt("primary", self.records[record_id], delta))


class _IndependentSession(
        FEEDBACK.SOURCE_I.AnyonWikiSL2IndependentParseSession):
    def __init__(self, records, domain=None, bad_record=None):
        self.records = records
        self.domain = tuple(records) if domain is None else tuple(domain)
        self.bad_record = bad_record
        self.stream_events = []

    def supported_record_ids(self):
        return self.domain

    @contextmanager
    def live_record_stream(self):
        self.stream_events.append("started")
        try:
            yield self
        except BaseException:
            self.stream_events.append("aborted")
            raise
        else:
            self.stream_events.append("closed")

    def build(self, record_id):
        delta = 1 if record_id == self.bad_record else 0
        return _Candidate(_receipt(
            "independent", self.records[record_id], delta))


class _Probe:
    def __init__(self, offset=0):
        self.tick = offset

    def snapshot(self):
        self.tick += 1
        return self.tick * 100, self.tick * 10, 1000 + self.tick


def _runner(*, assertion_delta=0, preparation_override=None):
    def execute(
            _resolved_package, _product_domain_rows, _product_executions,
            primary, independent):
        assertions = []
        ordinal = 0
        physical_block_count = 0
        with independent.live_record_stream():
            for record_id in primary.supported_record_ids():
                p_candidate = primary.build(record_id)
                i_candidate = independent.build(record_id)
                p_receipt = p_candidate.receipt
                i_receipt = i_candidate.receipt
                physical_block_count += len(p_receipt["body"]["blocks"])
                for block in p_receipt["body"]["blocks"]:
                    for vector in block["h_vectors"]:
                        ordinal += 1
                        assertions.append({
                            "assertion_ordinal": ordinal,
                            "source_record_id": record_id,
                            "source_block_id": block["source_block_id"],
                            "source_block_ordinal": block["block_ordinal"],
                            "source_pair_ordinal": vector[
                                "pair_ordinal_within_block"],
                            "source_primary_receipt_id": p_receipt["receipt_id"],
                            "source_independent_receipt_id": i_receipt[
                                "receipt_id"],
                            "source_state": "EXACT_SOURCE_DATUM",
                            "source_datum_sha256": "a" * 64,
                            "comparisons": [{
                                "product_ordinal": 1,
                                "product_projection_id": "projection-1",
                                "product_assurance_id": "assurance-1",
                                "comparison_id": "comparison-%d" % ordinal,
                                "outcome": "BASED_RING_NONISOMORPHIC",
                                "based_ring_mapping_count": 0,
                                "compatible_mapping_count": 0,
                            }],
                            "coverage_state": (
                                "NO_ISOMORPHIC_BASED_RING_IN_CURRENT_"
                                "PRODUCT_DENOMINATOR"),
                        })
        if assertion_delta < 0:
            assertions = assertions[:assertion_delta]
            for new_ordinal, row in enumerate(assertions, start=1):
                row["assertion_ordinal"] = new_ordinal
        preparations = (
            physical_block_count if preparation_override is None
            else preparation_override)
        result = {
            "result_kind": FEEDBACK.CAMPAIGN.RESULT_KIND,
            "authority": FEEDBACK.CAMPAIGN.AUTHORITY,
            "product_denominator": {
                "release_package_id": "release-package-1",
                "eligible_r_assurance_count": 1,
                "exact_modular_projection_count": 1,
                "typed_inapplicable_count": 0,
                "rows": [{
                    "assurance_id": "assurance-1",
                    "state": "EXACT_MODULAR_PROJECTION",
                    "projection_id": "projection-1",
                }],
            },
            "source_denominator": {
                "record_ids": list(primary.supported_record_ids()),
                "record_count": len(primary.supported_record_ids()),
                "assertion_count": len(assertions),
            },
            "assertion_results": assertions,
            "outcome_counts": {
                "NO_ISOMORPHIC_BASED_RING_IN_CURRENT_PRODUCT_DENOMINATOR":
                    len(assertions),
            },
            "exact_comparison_count": len(assertions),
            "complete_fibre_preparation_count": preparations,
            **{field: True for field in FEEDBACK.CAMPAIGN._TRUE_FIELDS},
            **{field: False for field in FEEDBACK.CAMPAIGN._FALSE_FIELDS},
        }
        return FEEDBACK.CAMPAIGN._validate_result(result)

    return execute


def _must_fail(action, label):
    try:
        action()
    except (ValueError, RuntimeError, TypeError):
        return
    raise AssertionError("rank-nine feedback accepted " + label)


def _run(scope_id, records, **kwargs):
    primary = kwargs.pop("primary", _PrimarySession(records))
    independent = kwargs.pop("independent", _IndependentSession(records))
    return FEEDBACK._run_scope_for_test(
        scope_id,
        resolved_package=object(),
        product_domain_rows=(),
        product_executions=(),
        primary_session=primary,
        independent_session=independent,
        campaign_runner=kwargs.pop("campaign_runner", _runner()),
        telemetry_probe=kwargs.pop("telemetry_probe", _Probe()),
        **kwargs)


def _write_reminted(document):
    document["manifest_id"] = FEEDBACK.manifest_identity(document["body"])
    temporary = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", suffix=".json", delete=False)
    try:
        json.dump(document, temporary, sort_keys=True, separators=(",", ":"))
        temporary.close()
        return Path(temporary.name)
    except BaseException:
        temporary.close()
        Path(temporary.name).unlink(missing_ok=True)
        raise


def main():
    assert "campaign_runner" not in inspect.signature(
        FEEDBACK.run_scope).parameters
    manifest = FEEDBACK.load_manifest()
    records = {
        row["record_id"]: row
        for row in manifest["body"]["cohort"]["records"]
    }
    assert len(records) == 9
    assert manifest["body"]["cohort"]["totals"] == {
        "record_count": 9,
        "physical_s_block_count": 31,
        "source_assertion_count": 151,
    }
    _registry, source_snapshot = FEEDBACK._source_registry_binding(manifest)
    assert source_snapshot == {
        "identity_kind": "external_tree_sha256",
        "identity": "anyonwiki-public-membership-snapshot@v1",
        "sha256": (
            "02f277a88244fb6759c71fcaefa3eba29c62d53f47454926a4be3bffe6913ee3"),
    }
    assert manifest["body"]["cohort"]["selection_scope"][
        "source_universe_completeness_authority"] is False

    pilot = _run("PROFILE_TRIO_PILOT", records)
    pbody = pilot["body"]
    assert pbody["execution_provenance"] == (
        "process_local_live_route_not_independently_replayable")
    assert pbody["source_pin_join_evidence_persisted"] is False
    assert "execution_route" not in pbody
    assert "source_pin_join" not in pbody
    assert pbody["selected_denominator"]["record_count"] == 3
    assert pbody["selected_denominator"]["physical_s_block_count"] == 18
    assert pbody["selected_denominator"]["source_assertion_count"] == 111
    assert pbody["scope_execution"] == {
        "selected_scope_exactly_accounted": True,
        "pilot_only": True,
        "full_frozen_nine_record_selection_executed": False,
        "scientific_benchmark_completion_authority": False,
    }
    assert pbody["counters"]["complete_fibre_preparation_count"] == 18
    assert pbody["counters"]["fibre_cache_miss_count"] == 18
    assert pbody["counters"]["fibre_cache_hit_count"] == 93
    assert all(value is False for value in pbody["authority_boundaries"].values())

    second_pilot = _run(
        "PROFILE_TRIO_PILOT", records, telemetry_probe=_Probe(offset=1000))
    assert pilot["run_id"] != second_pilot["run_id"]
    assert FEEDBACK.scientific_projection(pilot) == (
        FEEDBACK.scientific_projection(second_pilot))

    full = _run("FULL_FROZEN_NINE_RECORD_SELECTION", records)
    fbody = full["body"]
    assert fbody["selected_denominator"]["record_count"] == 9
    assert fbody["selected_denominator"]["physical_s_block_count"] == 31
    assert fbody["selected_denominator"]["source_assertion_count"] == 151
    assert fbody["scope_execution"][
        "full_frozen_nine_record_selection_executed"] is True
    assert fbody["scope_execution"][
        "scientific_benchmark_completion_authority"] is False

    _must_fail(
        lambda: _run("FR_9_1_8_2_ONLY", records),
        "an arbitrary one-record subset")

    _must_fail(
        lambda: FEEDBACK.run_scope(
            "PROFILE_TRIO_PILOT",
            resolved_package=object(),
            product_domain_rows=(),
            product_executions=(),
            primary_session=_PrimarySession(records),
            independent_session=_IndependentSession(records),
            telemetry_probe=_Probe()),
        "fake parser subclasses on the production route")

    production_runner = (
        FEEDBACK.CAMPAIGN.run_campaign_with_live_independent_worker)
    forged_runner_entered = []

    def forged_production_runner(*_arguments, **_keywords):
        forged_runner_entered.append(True)
        raise AssertionError("forged production campaign runner executed")

    FEEDBACK.CAMPAIGN.run_campaign_with_live_independent_worker = (
        forged_production_runner)
    try:
        _must_fail(
            lambda: FEEDBACK.run_scope(
                "PROFILE_TRIO_PILOT",
                resolved_package=object(),
                product_domain_rows=(),
                product_executions=(),
                primary_session=_PrimarySession(records),
                independent_session=_IndependentSession(records),
                telemetry_probe=_Probe()),
            "a replaced production campaign runner")
    finally:
        FEEDBACK.CAMPAIGN.run_campaign_with_live_independent_worker = (
            production_runner)
    assert forged_runner_entered == []

    missing_domain = tuple(records)[:-1]
    _must_fail(
        lambda: _run(
            "PROFILE_TRIO_PILOT", records,
            primary=_PrimarySession(records, missing_domain),
            independent=_IndependentSession(records, missing_domain)),
        "a live domain missing part of the nine-record cohort")

    reversed_domain = tuple(reversed(tuple(records)))
    _must_fail(
        lambda: _run(
            "PROFILE_TRIO_PILOT", records,
            primary=_PrimarySession(records),
            independent=_IndependentSession(records, reversed_domain)),
        "different primary and independent live domains")

    pilot_ids = manifest["body"]["execution_scopes"][0]["record_ids"]
    _must_fail(
        lambda: _run(
            "PROFILE_TRIO_PILOT", records,
            primary=_PrimarySession(records, bad_record=pilot_ids[0])),
        "a source candidate that enlarges one assertion denominator")

    _must_fail(
        lambda: _run(
            "PROFILE_TRIO_PILOT", records,
            campaign_runner=_runner(assertion_delta=-1)),
        "a truncated assertion denominator")

    _must_fail(
        lambda: _run(
            "PROFILE_TRIO_PILOT", records,
            campaign_runner=_runner(preparation_override=112)),
        "an impossible fibre-cache count")

    reordered = copy.deepcopy(manifest)
    reordered["body"]["cohort"]["records"].reverse()
    reordered_path = _write_reminted(reordered)
    try:
        _must_fail(
            lambda: FEEDBACK.load_manifest(reordered_path),
            "a reminted reordered v1 cohort")
    finally:
        reordered_path.unlink(missing_ok=True)

    capped = copy.deepcopy(manifest)
    capped["body"]["execution_contract"][
        "timeout_or_ram_scientific_cap_applied"] = True
    capped_path = _write_reminted(capped)
    try:
        _must_fail(
            lambda: FEEDBACK.load_manifest(capped_path),
            "a reminted timeout/RAM-capped cohort")
    finally:
        capped_path.unlink(missing_ok=True)

    tampered = copy.deepcopy(pilot)
    tampered["body"]["scope_execution"][
        "full_frozen_nine_record_selection_executed"] = True
    tampered["run_id"] = FEEDBACK._run_identity(tampered["body"])
    _must_fail(
        lambda: FEEDBACK.validate_run_result(tampered),
        "a pilot represented as full-cohort execution")

    reported_production_upgrade = copy.deepcopy(pilot)
    reported_production_upgrade["body"]["execution_provenance"] = (
        "EXACT_EXISTING_CAUSAL_CAMPAIGN")
    reported_production_upgrade["run_id"] = FEEDBACK._run_identity(
        reported_production_upgrade["body"])
    _must_fail(
        lambda: FEEDBACK.validate_run_result(reported_production_upgrade),
        "a reminted test-seam result upgraded to a production route")

    forged_universe_claim = copy.deepcopy(pilot)
    forged_universe_claim["body"]["source_universe_id"] = "FORGED"
    forged_universe_claim["run_id"] = FEEDBACK._run_identity(
        forged_universe_claim["body"])
    _must_fail(
        lambda: FEEDBACK.validate_run_result(forged_universe_claim),
        "a reminted arbitrary source-universe self-claim")

    forged_outcome = copy.deepcopy(pilot)
    forged_outcome["body"]["campaign_summary"]["outcome_counts"] = {
        "FORGED": 999}
    forged_outcome["run_id"] = FEEDBACK._run_identity(
        forged_outcome["body"])
    _must_fail(
        lambda: FEEDBACK.validate_run_result(forged_outcome),
        "a reminted compact outcome mutation")

    forged_hash = copy.deepcopy(pilot)
    forged_hash["body"]["campaign_result_sha256"] = "0" * 64
    forged_hash["run_id"] = FEEDBACK._run_identity(forged_hash["body"])
    _must_fail(
        lambda: FEEDBACK.validate_run_result(forged_hash),
        "a reminted campaign hash mutation")

    forged_assertion = copy.deepcopy(pilot)
    forged_assertion["body"]["campaign_result"]["assertion_results"][0][
        "source_datum_sha256"] = "b" * 64
    forged_assertion["run_id"] = FEEDBACK._run_identity(
        forged_assertion["body"])
    _must_fail(
        lambda: FEEDBACK.validate_run_result(forged_assertion),
        "a reminted embedded assertion-row mutation")

    print("anyonwiki rank-nine external feedback scaffold: PASS")


if __name__ == "__main__":
    main()
