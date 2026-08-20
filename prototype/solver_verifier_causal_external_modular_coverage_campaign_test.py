#!/usr/bin/env python3
"""Focused denominator, streaming, and exact-fibre reuse controls."""

from __future__ import annotations

from contextlib import contextmanager
import copy

import solver_verifier_causal_external_modular_coverage_campaign as CAMPAIGN


class _FakePackage:
    document = {"package_id": "release-package-1"}


class _FakeExecution:
    def __init__(self, name):
        self.name = name


class _FakeJoined:
    def __init__(self, result):
        self.result = result


class _PrimarySession(CAMPAIGN.SOURCE_P.AnyonWikiSL2PrimaryParseSession):
    builds = []

    def __init__(self):
        pass

    def supported_record_ids(self):
        return ("record-a", "record-b")

    def build(self, record_id):
        self.builds.append(record_id)
        return "primary:" + record_id


class _IndependentSession(
        CAMPAIGN.SOURCE_I.AnyonWikiSL2IndependentParseSession):
    builds = []
    stream_events = []

    def __init__(self):
        pass

    def supported_record_ids(self):
        return ("record-a", "record-b")

    def build(self, record_id):
        self.builds.append(record_id)
        return "independent:" + record_id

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


def _must_fail(action, label):
    try:
        action()
    except (ValueError, RuntimeError, TypeError):
        return
    raise AssertionError("coverage campaign accepted " + label)


def _predecessor(primary, independent):
    record_id = primary.split(":", 1)[1]
    assert independent == "independent:" + record_id
    pair_count = 2 if record_id == "record-a" else 1
    return {
        "record_id": record_id,
        "primary_receipt_id": "primary-receipt:" + record_id,
        "independent_receipt_id": "independent-receipt:" + record_id,
        "projection_sha256": "a" * 64,
        "exact_fp_derivation_id": "fp:" + record_id,
        "blocks": [{
            "source_block_id": 1 if record_id == "record-a" else 2,
            "block_ordinal": 1,
            "h_vectors": [
                {"pair_ordinal_within_block": ordinal}
                for ordinal in range(1, pair_count + 1)],
        }],
        "labels": ["1"],
        "unit": "1",
        "subject": {
            "labels": ["1"], "unit": "1", "N": [["1", "1", "1", 1]],
            "zero_coefficients_implicit": True},
    }


def _source_pair(predecessor, block_ordinal, pair_ordinal):
    if predecessor["record_id"] == "record-b":
        raise CAMPAIGN.JOIN.CausalExternalModularComparisonInapplicable(
            "typed source parse residual")
    return {
        "record_id": predecessor["record_id"],
        "primary_receipt_id": predecessor["primary_receipt_id"],
        "independent_receipt_id": predecessor["independent_receipt_id"],
        "projection_sha256": predecessor["projection_sha256"],
        "exact_fp_derivation_id": predecessor["exact_fp_derivation_id"],
        "source_block_id": 1,
        "block_ordinal": block_ordinal,
        "pair_ordinal": pair_ordinal,
        "subject": copy.deepcopy(predecessor["subject"]),
        "datum": {"pair": pair_ordinal},
    }


def main():
    originals = {
        "eligible": CAMPAIGN.PRODUCT.eligible_r_assurance_ids,
        "product": CAMPAIGN.JOIN._product_context,
        "predecessor": CAMPAIGN.JOIN._source_predecessor_context,
        "pair": CAMPAIGN.JOIN._source_pair_context,
        "prepare": CAMPAIGN.JOIN.COMPARISON.prepare_complete_fibre,
        "execute": CAMPAIGN.JOIN._execute_from_contexts,
    }
    product_calls = []
    preparation_calls = []
    execution_calls = []

    def product_context(execution):
        product_calls.append(execution.name)
        return {
            "projection_id": "projection:" + execution.name,
            "release_package_id": "release-package-1",
            "selected_assurance_id": "assurance-1",
            "specification_id": "spec-1",
            "primary_projection_id": "primary-projection-1",
            "independent_projection_id": "independent-projection-1",
            "subject": {
                "labels": ["1"], "unit": "1",
                "N": [["1", "1", "1", 1]],
                "zero_coefficients_implicit": True},
            "datum": {"product": execution.name},
        }

    def prepare(source_subject, product_subject):
        preparation_calls.append((source_subject, product_subject))
        return ("prepared", len(preparation_calls))

    def execute(product, source, **kwargs):
        execution_calls.append((
            product["projection_id"], source["record_id"],
            source["pair_ordinal"], kwargs["prepared_fibre"]))
        outcome = (
            "COMPATIBLE_FIBRE" if source["pair_ordinal"] == 1
            else "EXACT_ASSERTION_NONMATCH")
        comparison_id = "comparison:" + str(source["pair_ordinal"])
        return _FakeJoined({
            "comparison_id": comparison_id,
            "body": {"comparison": {
                "outcome": outcome,
                "based_ring_mapping_count": 1,
                "compatible_mapping_count": 1 if outcome ==
                "COMPATIBLE_FIBRE" else 0,
            }},
        })

    CAMPAIGN.PRODUCT.eligible_r_assurance_ids = lambda _package: (
        "assurance-1", "assurance-2")
    CAMPAIGN.JOIN._product_context = product_context
    CAMPAIGN.JOIN._source_predecessor_context = _predecessor
    CAMPAIGN.JOIN._source_pair_context = _source_pair
    CAMPAIGN.JOIN.COMPARISON.prepare_complete_fibre = prepare
    CAMPAIGN.JOIN._execute_from_contexts = execute
    domain = (
        {"assurance_id": "assurance-1",
         "state": "EXACT_MODULAR_PROJECTION",
         "projection_id": "projection:one"},
        {"assurance_id": "assurance-2",
         "state": "TYPED_INAPPLICABLE", "projection_id": None},
    )
    try:
        _PrimarySession.builds = []
        _IndependentSession.builds = []
        _IndependentSession.stream_events = []
        result = CAMPAIGN.run_campaign_with_live_independent_worker(
            _FakePackage(), domain, (_FakeExecution("one"),),
            _PrimarySession(), _IndependentSession())
        assert product_calls == ["one"]
        assert _PrimarySession.builds == ["record-a", "record-b"]
        assert _IndependentSession.builds == ["record-a", "record-b"]
        assert _IndependentSession.stream_events == ["started", "closed"]
        assert len(preparation_calls) == 1
        assert len(execution_calls) == 2
        assert result["product_denominator"] == {
            "release_package_id": "release-package-1",
            "eligible_r_assurance_count": 2,
            "exact_modular_projection_count": 1,
            "typed_inapplicable_count": 1,
            "rows": list(domain),
        }
        assert result["source_denominator"] == {
            "record_ids": ["record-a", "record-b"],
            "record_count": 2,
            "assertion_count": 3,
        }
        assert result["outcome_counts"] == {
            "COVERED_BY_CURRENT_PRODUCT_DENOMINATOR": 1,
            "EXACT_NONMATCH_TO_CURRENT_PRODUCT_DENOMINATOR": 1,
            "SOURCE_EXACT_DATUM_UNAVAILABLE": 1,
        }
        assert result["exact_comparison_count"] == 2
        assert result["complete_fibre_preparation_count"] == 1
        assert all(result[field] is True for field in CAMPAIGN._TRUE_FIELDS)
        assert all(result[field] is False for field in CAMPAIGN._FALSE_FIELDS)
        assert result["assertion_results"][2]["comparisons"] == []
        ordinary = CAMPAIGN.run_campaign(
            _FakePackage(), domain, (_FakeExecution("one"),),
            _PrimarySession(), _IndependentSession())
        assert ordinary == result

        reordered = tuple(reversed(domain))
        _IndependentSession.stream_events = []
        _must_fail(
            lambda: CAMPAIGN.run_campaign_with_live_independent_worker(
                _FakePackage(), reordered, (_FakeExecution("one"),),
                _PrimarySession(), _IndependentSession()),
            "a reordered product denominator")
        assert _IndependentSession.stream_events == []

        original_independent_build = _IndependentSession.build

        def fail_midstream(session, record_id):
            if record_id == "record-b":
                raise CAMPAIGN.SOURCE_I.AnyonWikiSL2IndependentProfileOperationalUnavailable(
                    "injected source replay failure")
            return original_independent_build(session, record_id)

        _IndependentSession.build = fail_midstream
        _IndependentSession.stream_events = []
        try:
            _must_fail(
                lambda: CAMPAIGN.run_campaign_with_live_independent_worker(
                    _FakePackage(), domain, (_FakeExecution("one"),),
                    _PrimarySession(), _IndependentSession()),
                "a partial source denominator after operational failure")
        finally:
            _IndependentSession.build = original_independent_build
        assert _IndependentSession.stream_events == ["started", "aborted"]
        duplicate_projection = copy.deepcopy(result)
        duplicate_projection["assertion_results"][1]["comparisons"] = (
            copy.deepcopy(duplicate_projection[
                "assertion_results"][0]["comparisons"]))
        duplicate_projection["assertion_results"][1][
            "coverage_state"] = "COVERED_BY_CURRENT_PRODUCT_DENOMINATOR"
        _must_fail(
            lambda: CAMPAIGN._validate_result(duplicate_projection),
            "a self-consistent substituted comparison row")
        omitted = copy.deepcopy(result)
        omitted["assertion_results"].pop(1)
        omitted["source_denominator"]["assertion_count"] -= 1
        _must_fail(
            lambda: CAMPAIGN._validate_result(omitted),
            "a middle source assertion omission")
        escalated = copy.deepcopy(result)
        escalated["product_authority"] = True
        _must_fail(
            lambda: CAMPAIGN._validate_result(escalated),
            "product authority")
    finally:
        CAMPAIGN.PRODUCT.eligible_r_assurance_ids = originals["eligible"]
        CAMPAIGN.JOIN._product_context = originals["product"]
        CAMPAIGN.JOIN._source_predecessor_context = originals["predecessor"]
        CAMPAIGN.JOIN._source_pair_context = originals["pair"]
        CAMPAIGN.JOIN.COMPARISON.prepare_complete_fibre = originals["prepare"]
        CAMPAIGN.JOIN._execute_from_contexts = originals["execute"]

    print(
        "solver_verifier_causal_external_modular_coverage_campaign_test="
        "PASS exact product/source denominators; one fibre preparation; "
        "covered/nonmatch/unavailable partition; no authority")


if __name__ == "__main__":
    main()
