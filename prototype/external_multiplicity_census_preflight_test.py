#!/usr/bin/env python3
"""Hermetic contract tests; synthetic records carry no external evidence."""

import copy
import unittest

import external_multiplicity_census_preflight as PREFLIGHT


def _record(record_id):
    return {
        "record_id": record_id,
        "record_kind": "test_record",
        "parse_state": "SOURCE_PRESENT_PARSED",
    }


def _classify(record_id, invariants, *, source="anyonwiki", rank_bound=6):
    return PREFLIGHT.classify_record(
        source_id=source,
        record=_record(record_id),
        invariants=invariants,
        invariant_profile_id=("profile:" + record_id if invariants else None),
        mapping_reason=(None if invariants else "EXACT_INVARIANT_MAPPING_UNAVAILABLE"),
        invariant_mapping_ids=["mapping:" + record_id],
        categorical_rank_max_inclusive=rank_bound,
    )


class ExternalMultiplicityCensusPreflightTest(unittest.TestCase):
    def test_exact_n_has_no_implicit_multiplicity_two_cap(self):
        item = _classify("higher-multiplicity", {
            "rank": 2,
            "fusion_tensor": {
                "labels": ["0", "1"],
                "unit": "0",
                "zero_coefficients_implicit": True,
                "coefficients": [
                    ["0", "0", "0", 1],
                    ["0", "1", "1", 1],
                    ["1", "0", "1", 1],
                    ["1", "1", "0", 1],
                    ["1", "1", "1", 3],
                ],
            },
        })
        self.assertEqual(item["record_disposition"], "EXACT_SOURCE_N_SINGLETON")
        self.assertEqual(item["n_fibre_cardinality"], 1)
        self.assertEqual(item["fusion_multiplicity"], 3)

    def test_rank_in_window_without_n_is_unresolved_fibre(self):
        item = _classify("rank-only", {"rank": 4})
        self.assertEqual(
            item["record_disposition"],
            "COMPATIBLE_EXACT_N_FIBRE_UNRESOLVED")
        self.assertIsNone(item["fusion_multiplicity"])
        self.assertIsNone(item["n_fibre_cardinality"])

    def test_unresolved_rank_is_not_silently_excluded(self):
        item = _classify("no-rank", None)
        self.assertEqual(
            item["record_disposition"],
            "RANK_WINDOW_MEMBERSHIP_UNRESOLVED")
        self.assertEqual(item["rank_window_state"], "UNRESOLVED")

    def test_outside_rank_window_does_not_request_n_fibre(self):
        item = _classify("rank-seven", {"rank": 7})
        self.assertEqual(
            item["record_disposition"], "OUTSIDE_DECLARED_RANK_WINDOW")
        self.assertEqual(
            item["n_fibre_state"], "NOT_REQUESTED_OUTSIDE_RANK_WINDOW")

    def test_unresolved_fibre_prevents_external_window_max(self):
        dispositions = [
            _classify("exact", {
                "rank": 2,
                "fusion_tensor": {
                    "labels": ["0", "1"],
                    "unit": "0",
                    "zero_coefficients_implicit": True,
                    "coefficients": [["0", "0", "0", 1], ["1", "1", "1", 4]],
                },
            }),
            _classify("unknown", {"rank": 3}),
        ]
        sources = [
            {"source_id": "anyonwiki", "source_record_count": 2},
            {"source_id": "gannon_hoehn", "source_record_count": 0},
            {"source_id": "kac", "source_record_count": 0},
        ]
        summary = PREFLIGHT._summary(dispositions, sources)
        self.assertEqual(summary["exact_n_subset_fusion_multiplicity_max"], 4)
        self.assertIsNone(summary["external_rank_window_fusion_multiplicity_max"])
        self.assertEqual(summary["census_outcome"], "UNRESOLVED")

    def test_equal_n_profiles_do_not_deduplicate_source_records(self):
        invariants = {
            "rank": 1,
            "fusion_tensor": {
                "labels": ["0"],
                "unit": "0",
                "zero_coefficients_implicit": True,
                "coefficients": [["0", "0", "0", 1]],
            },
        }
        dispositions = [
            _classify("first-occurrence", invariants),
            _classify("second-occurrence", invariants),
        ]
        sources = [
            {"source_id": "anyonwiki", "source_record_count": 2},
            {"source_id": "gannon_hoehn", "source_record_count": 0},
            {"source_id": "kac", "source_record_count": 0},
        ]
        summary = PREFLIGHT._summary(dispositions, sources)
        self.assertEqual(summary["source_local_record_count"], 2)
        self.assertEqual(
            summary["record_disposition_counts"]["EXACT_SOURCE_N_SINGLETON"],
            2)

    def test_validator_rejects_collapsed_unresolved_fibre(self):
        dispositions = [
            _classify("a", {"rank": 3}),
            _classify("g", {"rank": 7}, source="gannon_hoehn"),
            _classify("k", {"rank": 7}, source="kac"),
        ]
        dispositions.sort(key=lambda item: (item["source_id"], item["source_record_id"]))
        sources = [
            {"source_id": "anyonwiki", "source_record_count": 1},
            {"source_id": "gannon_hoehn", "source_record_count": 1},
            {"source_id": "kac", "source_record_count": 1},
        ]
        body = {
            "authority": PREFLIGHT.AUTHORITY,
            "rank_window": {
                "categorical_rank_max_inclusive": 6,
                "semantic_type": "declared_finite_external_record_census_window",
                "permanent_project_boundary": False,
            },
            "n_fibre_contract": dict(PREFLIGHT.N_FIBRE_CONTRACT),
            "source_universes": sources,
            "record_dispositions": dispositions,
            "summary": PREFLIGHT._summary(dispositions, sources),
        }
        document = {
            "schema": PREFLIGHT.SCHEMA,
            "preflight_id": PREFLIGHT._identity(body),
            "body": body,
        }
        PREFLIGHT.validate_preflight(document)

        bad = copy.deepcopy(document)
        bad["body"]["summary"][
            "external_rank_window_fusion_multiplicity_max"] = 2
        bad["preflight_id"] = PREFLIGHT._identity(bad["body"])
        with self.assertRaisesRegex(ValueError, "summary is stale"):
            PREFLIGHT.validate_preflight(bad)


if __name__ == "__main__":
    unittest.main()
