"""Focused controls for the authority-free L0 obstruction partition."""

import copy
import hashlib
from pathlib import Path
import tempfile

import jsonschema

import canonical_identity as CI
import category_l0_obstruction_partition_candidate as P
import spine_origin as ORIGIN


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def rejects(action, label):
    try:
        action()
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid obstruction partition accepted: " + label)


def candidate_replay(rank):
    released = CI.loads_exact_json(
        (ROOT / "rings" / ("rings_rank%d.json" % rank)).read_text())
    source = released["replay"]
    replay = {
        "schema": P.REPLAY_SCHEMA,
        "plan_id": "L0PC2P-sha256-" + "1" * 64,
        "plan_sha256": "2" * 64,
        "code_snapshot": "3" * 40,
        "enumerator_ruleset": P.REPLAY_RULESET,
        "rank": rank,
        "fusion_multiplicity_window_max": 1,
        "replayed_subtrees": source["replayed_subtrees"],
        "accepted_ring_count": source["accepted_ring_count"],
        "accepted_ring_encoding": P.LEAF_ENCODING,
        "accepted_ring_list_sha256": source["accepted_ring_list_sha256"],
        "checks": dict(P._REPLAY_CHECKS),
        "candidate_replay_complete": True,
        "claim_grade": "NONAUTHORITATIVE_CANDIDATE_REPLAY",
        "authorities": dict(P._FALSE_REPLAY_AUTHORITIES),
        "rings": copy.deepcopy(source["rings"]),
    }
    return replay, CI.canonical_bytes(replay)


def main():
    schema = CI.loads_exact_json(P._SCHEMA_PATH.read_text())
    jsonschema.Draft202012Validator.check_schema(schema)

    replay, replay_raw = candidate_replay(4)
    partition = P.build_partition(
        replay, replay_raw, code_snapshot="4" * 40, target="braided")
    assert P.validate_partition(partition, replay, replay_raw) == partition
    totals = partition["body"]["totals"]
    assert totals == {
        "ring_count": 10,
        "exact_negative_candidate_count": 1,
        "undecided_by_cheap_obstructions_count": 9,
        "unresolved_count": 0,
        "d_number_certificate_replay_count": 1,
    }
    negative = [
        row for row in partition["body"]["rows"]
        if row["partition_class"] == P.EXACT_NEGATIVE]
    assert len(negative) == 1
    assert negative[0]["failed_conditions"] == ["fpdim_is_d_number"]
    assert negative[0]["d_number_certificate_replayed"] is True
    for row in partition["body"]["rows"]:
        raw = row["obstruction_result_json"].encode("utf-8")
        assert CI.canonical_bytes(CI.loads_exact_json(raw.decode())) == raw
        assert len(raw) == row["obstruction_result_byte_count"]
        assert hashlib.sha256(raw).hexdigest() == \
            row["obstruction_result_sha256"]

    vec_s3 = CI.loads_exact_json(
        (HERE / "fixtures" / "vec_s3.json").read_text())
    direct = P._classify_spec(vec_s3, "braided")
    assert direct["partition_class"] == P.EXACT_NEGATIVE
    assert direct["failed_conditions"] == ["commutative_fusion"]
    assert direct["d_number_certificate_replayed"] is False
    fusion = P._classify_spec(vec_s3, "fusion")
    assert fusion["partition_class"] == P.UNDECIDED
    assert fusion["failed_conditions"] == []
    raw_fusion = CI.loads_exact_json(fusion["obstruction_result_json"])
    assert raw_fusion["target"] == "fusion"
    assert raw_fusion["conditions"][0]["passed"] is False
    assert P._classify_spec(vec_s3, "modular")["partition_class"] == P.EXACT_NEGATIVE
    rejects(lambda: P._classify_spec(vec_s3, "unknown"), "unknown target")
    fusion_partition = P.build_partition(
        replay, replay_raw, code_snapshot="4" * 40, target="fusion")
    assert fusion_partition["body"]["totals"] == totals  # d-number applies to both
    assert fusion_partition["partition_id"] != partition["partition_id"]
    changed_scope = copy.deepcopy(partition)
    changed_scope["body"]["target"] = "fusion"
    changed_scope["partition_id"] = P.ID_PREFIX + hashlib.sha256(
        CI.canonical_bytes(changed_scope["body"])).hexdigest()
    rejects(lambda: P.validate_partition(changed_scope, replay, replay_raw),
            "retagged target without scoped replay")
    missing_scope = copy.deepcopy(partition)
    del missing_scope["body"]["target"]
    rejects(lambda: P.validate_partition(missing_scope, replay, replay_raw),
            "scope-less historical document is not current evidence")

    first_spec = ORIGIN.based_ring_spec_from_l0_leaf(replay["rings"][0])
    assert first_spec["schema_version"] == "BasedRingPresentationSpec@v1"
    assert first_spec["unit_label"] == "1"
    bool_dual = copy.deepcopy(replay["rings"][0])
    bool_dual["dual"][0] = True
    rejects(
        lambda: ORIGIN.based_ring_spec_from_l0_leaf(bool_dual),
        "bool L0 dual entry")
    bool_cell = copy.deepcopy(replay["rings"][0])
    bool_cell["canonical_cellvec"][0] = False
    rejects(
        lambda: ORIGIN.based_ring_spec_from_l0_leaf(bool_cell),
        "bool L0 canonical cell")

    changed = copy.deepcopy(partition)
    changed["body"]["rows"][0]["ring_sha256"] = "0" * 64
    rejects(
        lambda: P.validate_partition(changed, replay, replay_raw),
        "changed ring digest")
    changed = copy.deepcopy(partition)
    changed["body"]["rows"][0]["obstruction_result_json"] = "{}"
    rejects(
        lambda: P.validate_partition(changed, replay, replay_raw),
        "changed retained obstruction result")
    changed = copy.deepcopy(partition)
    changed["body"]["rows"][0]["ring_ordinal"] = True
    rejects(
        lambda: P.validate_partition(changed, replay, replay_raw),
        "bool-as-int ordinal")
    changed_replay = copy.deepcopy(replay)
    changed_replay["rings"][0]["aut_order"] += 1
    changed_replay_raw = CI.canonical_bytes(changed_replay)
    rejects(
        lambda: P.validate_partition(
            partition, changed_replay, changed_replay_raw),
        "changed input replay")

    assert all(value is False for value in partition["body"]["authorities"].values())
    assert partition["body"]["boundary"] == {
        "same_implementation_certificate_replay": True,
        "independent_implementation_replay": False,
        "solver_skip_qualified": False,
        "no_obstruction_is_positive_evidence": False,
        "complete_search_partition_claimed": False,
        "released_database_consumed": False,
    }

    with tempfile.TemporaryDirectory() as temporary:
        replay_path = Path(temporary) / "replay.json"
        output = Path(temporary) / "partition.json"
        replay_path.write_bytes(replay_raw)
        P.write_partition(output, partition)
        assert P.load_partition(output, replay_path) == partition
        rejects(
            lambda: P.write_partition(output, partition),
            "existing output")

    print("category L0 obstruction partition candidate: PASS")


if __name__ == "__main__":
    main()
