"""Real pinned 46-page lossless SL2 inventory and independent replay."""

from collections import Counter
import os
import tempfile

import canonical_identity as CI
import anyonwiki_sl2_source_occurrence_inventory as PRIMARY
import anyonwiki_sl2_source_occurrence_inventory_independent as INDEPENDENT
import source_universe_anyonwiki as UNIVERSE


_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)


def _exact_json(path):
    raw = open(path, "rb").read()
    document = CI.loads_exact_json(raw.decode("utf-8"))
    assert CI.loads_exact_json(CI.canonical_json(document)) == document
    return document


def _inventory(candidate):
    reference = candidate.profile["body"]["bindings"]["parse_envelope"]
    raw = candidate.artifact_bytes(reference["artifact_id"])
    assert CI.canonical_bytes(CI.loads_exact_json(raw.decode("utf-8"))) == raw
    return CI.loads_exact_json(raw.decode("utf-8"))


def _extend_global_identity_set(seen, values, label):
    """Reject identity reuse without treating content/raw support as identity."""
    selected = list(values)
    if len(selected) != len(set(selected)) or not seen.isdisjoint(selected):
        raise AssertionError(label + " is reused across source records")
    seen.update(selected)


def _update_shared_artifact_counts(counts, artifact_closure):
    """Count content identities, never interpret artifact bytes as counts."""
    counts.update(artifact_closure.keys())


def main():
    configured = os.environ.get("ANYONWIKI_DIR")
    if not configured:
        raise RuntimeError("ANYONWIKI_DIR is required")
    registry = _exact_json(os.path.join(_REPO, "sources", "manifest.json"))
    with tempfile.TemporaryDirectory() as artifact_root:
        universe = UNIVERSE.generate(configured, artifact_root, registry)
        primary = PRIMARY.AnyonWikiSL2InventorySession(
            universe, root=configured, artifact_root=artifact_root,
            source_registry=registry)
        independent = INDEPENDENT.AnyonWikiSL2InventoryReplaySession(
            universe, root=configured, artifact_root=artifact_root,
            source_registry=registry)
        record_ids = primary.supported_record_ids()
        assert len(record_ids) == 46

        totals = Counter()
        block_pair_counts = Counter()
        block_counts = Counter()
        rank_counts = Counter()
        profile_ids = set()
        source_occurrence_ids = set()
        native_item_ids = set()
        raw_field_ids = set()
        modular_record_ids = set()
        shared_artifact_counts = Counter()
        shared_raw_item_counts = Counter()
        for record_id in record_ids:
            candidate = primary.build(record_id)
            replay = independent.replay(
                candidate.profile_raw, candidate.artifact_closure())
            inventory = _inventory(candidate)
            assert replay["source_local_occurrence_id"] == record_id
            assert inventory["source_record_id"] == record_id
            assert inventory["semantic_boundaries"] == PRIMARY._FALSE_BOUNDARIES
            assert all(
                value is False for key, value in replay.items()
                if key.endswith("authority_granted"))
            assert all(
                value is False for value in
                candidate.profile["body"]["claim_boundaries"].values())
            assert all(
                item["item_kind"] == "SOURCE_SEMANTICS_UNRESOLVED"
                for item in candidate.profile["body"]["items"])

            profile_id = candidate.profile["profile_id"]
            assert profile_id not in profile_ids
            profile_ids.add(profile_id)
            _extend_global_identity_set(source_occurrence_ids, [
                candidate.profile["body"]["source_occurrence"][
                    "source_occurrence_id"]], "source occurrence identity")
            _extend_global_identity_set(native_item_ids, [
                item["item_id"]
                for item in candidate.profile["body"]["items"]],
                "native item identity")
            selected_raw_ids = {
                field["raw_field_id"]
                for field in candidate.profile["body"]["raw_fields"]}
            assert raw_field_ids.isdisjoint(selected_raw_ids)
            raw_field_ids.update(selected_raw_ids)
            _update_shared_artifact_counts(
                shared_artifact_counts, candidate.artifact_closure())
            shared_raw_item_counts.update(
                field["raw_item_id"]
                for field in candidate.profile["body"]["raw_fields"])
            selected_children = set(
                inventory["source_join"]["modular_record_ids"])
            assert modular_record_ids.isdisjoint(selected_children)
            modular_record_ids.update(selected_children)

            rank = inventory["rank"]
            rank_counts[rank] += 1
            block_counts[len(inventory["blocks"])] += 1
            for block in inventory["blocks"]:
                pair_count = len(block["page_h_vectors"])
                block_pair_counts[pair_count] += 1
                assert block["page_s"]["observed_row_count"] == rank
                assert block["page_s"]["observed_column_counts"] == [rank] * rank
                assert all(
                    len(row) == rank
                    for row in block["page_s"]["source_token_rows"])
                assert block["smat_csv"]["row_count"] == rank
                assert block["smat_csv"]["column_count"] == rank
                assert block["twist_csv"]["row_count"] == pair_count
                assert block["twist_csv"]["column_count"] == rank
                assert all(
                    len(vector["coordinate_tokens"]) == rank
                    for vector in block["page_h_vectors"])
                assert block["source_association_role"] == (
                    "SOURCE_PHYSICAL_BLOCK_AND_ROW_ORDINALS_ONLY")
                assert block["mathematical_alignment_claimed"] is False
            for key in (
                    "s_block_count", "s_h_pairing_count",
                    "page_h_coordinate_token_count", "smat_csv_lexeme_count",
                    "twist_csv_lexeme_count"):
                assert replay[key] == inventory["counts"][key]
                totals[key] += replay[key]

        assert rank_counts == {
            1: 1, 2: 2, 3: 3, 4: 5, 5: 3,
            6: 7, 7: 5, 8: 11, 9: 9,
        }
        assert block_counts == {1: 26, 2: 12, 4: 3, 6: 3, 7: 1, 10: 1}
        assert block_pair_counts == {1: 20, 2: 19, 4: 48, 8: 6, 16: 3, 64: 1}
        assert totals == {
            "s_block_count": 97,
            "s_h_pairing_count": 410,
            "page_h_coordinate_token_count": 3048,
            "smat_csv_lexeme_count": 5298,
            "twist_csv_lexeme_count": 3048,
        }
        assert len(profile_ids) == 46
        assert len(source_occurrence_ids) == 46
        assert len(modular_record_ids) == 410
        assert max(shared_artifact_counts.values()) > 1
        assert max(shared_raw_item_counts.values()) > 1
        print(
            "anyonwiki_sl2_source_occurrence_inventory_integration_test=PASS "
            "pages=46 s_blocks=97 s_h_pairings=410 page_h_tokens=3048 "
            "smat_csv_lexemes=5298 twist_csv_lexemes=3048 "
            "primary_independent_exact_replay=true semantics=unresolved "
            "authority=false")


if __name__ == "__main__":
    main()
