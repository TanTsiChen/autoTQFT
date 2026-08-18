"""Full pinned 353-page candidate build and independent source replay."""

from collections import Counter
import os
import tempfile

import canonical_identity as CI
import anyonwiki_based_ring_page_science_profile as PRIMARY
import anyonwiki_based_ring_page_science_profile_independent as INDEPENDENT
import source_universe_anyonwiki as UNIVERSE


_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)


def _exact_json(path):
    raw = open(path, "rb").read()
    document = CI.loads_exact_json(raw.decode("utf-8"))
    if CI.canonical_bytes(document) != CI.canonical_bytes(
            CI.loads_exact_json(CI.canonical_json(document))):
        raise ValueError("source registry exact-JSON replay changed")
    return document


def main():
    configured = os.environ.get("ANYONWIKI_DIR")
    if not configured:
        raise RuntimeError("ANYONWIKI_DIR is required")
    registry = _exact_json(os.path.join(_REPO, "sources", "manifest.json"))
    with tempfile.TemporaryDirectory() as artifact_root:
        universe = UNIVERSE.generate(configured, artifact_root, registry)
        primary = PRIMARY.AnyonWikiPageScienceSession(
            universe, root=configured, artifact_root=artifact_root,
            source_registry=registry)
        independent = INDEPENDENT.AnyonWikiPageScienceReplaySession(
            universe, root=configured, artifact_root=artifact_root,
            source_registry=registry)
        record_ids = primary.supported_record_ids()
        assert len(record_ids) == 353

        branches = Counter()
        raw_item_counts = Counter()
        csv_unresolved_rings = set()
        assertion_count = 0
        nonassertion_count = 0
        identity_sets = {
            "profile_id": set(),
            "source_occurrence_id": set(),
            "raw_field_id": set(),
            "item_id": set(),
        }
        identity_counts = Counter()
        for record_id in record_ids:
            candidate = primary.build(record_id)
            profile = candidate.profile
            summary = independent.replay(
                candidate.profile_raw, candidate.artifact_closure())
            assert summary["source_local_occurrence_id"] == record_id
            assert all(
                value is False for key, value in summary.items()
                if key.endswith("authority_granted"))
            assert all(
                value is False for value in
                profile["body"]["claim_boundaries"].values())
            identities = {
                "profile_id": [profile["profile_id"]],
                "source_occurrence_id": [
                    profile["body"]["source_occurrence"][
                        "source_occurrence_id"]],
                "raw_field_id": [
                    field["raw_field_id"]
                    for field in profile["body"]["raw_fields"]],
                "item_id": [
                    item["item_id"] for item in profile["body"]["items"]],
            }
            for identity_kind, values in identities.items():
                assert len(values) == len(set(values))
                assert identity_sets[identity_kind].isdisjoint(values)
                identity_sets[identity_kind].update(values)
                identity_counts[identity_kind] += len(values)
            ring = record_id.rsplit(":", 1)[1]
            branches[("chars", summary["chars_csv_parse_state"])] += 1
            branches[("sl2z", summary["sl2z_branch"])] += 1
            branches[("categorifications",
                      summary["categorification_branch"])] += 1
            if summary["chars_csv_parse_state"] == "SOURCE_PARSE_UNRESOLVED":
                csv_unresolved_rings.add(ring)
            assertion_count += summary["assertion_item_count"]
            nonassertion_count += summary["non_assertion_item_count"]

            parse_ref = profile["body"]["bindings"]["parse_envelope"]
            envelope = CI.loads_exact_json(candidate.artifact_bytes(
                parse_ref["artifact_id"]).decode("utf-8"))
            raw_item_counts[len(envelope["record_raw_item_occurrences"])] += 1
            assert envelope["complete_record_occurrence_bound"] is True
            assert envelope["page"][
                "ordered_pieces_reconstruct_exact_page"] is True
            keyword_item = next(
                item for item in profile["body"]["items"]
                if item["native_item_key"] ==
                "page-science:keywords-metadata")
            keyword_ref = keyword_item["non_assertion"][
                "evidence_artifacts"][0]
            keyword = CI.loads_exact_json(candidate.artifact_bytes(
                keyword_ref["artifact_id"]).decode("utf-8"))
            assert keyword["state"] == "PRESENT_METADATA"
            assert keyword["scientific_negative"] is False

        assert raw_item_counts == {5: 351, 6: 2}
        assert branches == {
            ("chars", "FINITE_PRECISION_TOKEN_TABLE_PARSED"): 346,
            ("chars", "SOURCE_PARSE_UNRESOLVED"): 7,
            ("sl2z", "SOURCE_DATA_AVAILABILITY_NEGATIVE"): 307,
            ("sl2z", "SOURCE_ASSOCIATED_DATA_PRESENT_VALUES_UNRESOLVED"): 46,
            ("categorifications", "SOURCE_FIELD_ABSENT"): 214,
            ("categorifications", "SOURCE_NEGATIVE_CRITERION_ASSERTION"): 134,
            ("categorifications",
             "POSITIVE_OR_MANUAL_SCIENTIFIC_ASSERTIONS"): 5,
        }
        assert csv_unresolved_rings == {
            "FR_8_1_2_27", "FR_8_1_4_10", "FR_8_1_4_14",
            "FR_8_1_4_15", "FR_9_1_4_7", "FR_9_1_4_25",
            "FR_9_1_4_30",
        }
        assert identity_counts["profile_id"] == len(record_ids)
        assert identity_counts["source_occurrence_id"] == len(record_ids)
        assert all(
            len(identity_sets[identity_kind]) == count
            for identity_kind, count in identity_counts.items())
        print(
            "anyonwiki_based_ring_page_science_profile_integration_test=PASS "
            "pages=353 chars_page_symbolic=353 chars_page_numeric=353 "
            "chars_csv_parsed=346 chars_csv_parse_unresolved=7 "
            "sl2z_availability_negative=307 sl2z_values_unresolved=46 "
            "categorifications_absent=214 criterion_negative=134 "
            "manual_unresolved=5 assertion_items=%d nonassertion_items=%d "
            "complete_record_occurrences=353 authority=false" %
            (assertion_count, nonassertion_count))


if __name__ == "__main__":
    main()
