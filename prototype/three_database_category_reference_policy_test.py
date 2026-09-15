"""Focused replay and one-fault controls for the three-database policy."""

import base64
from collections import Counter
import copy
import hashlib
import json
import os
import tempfile
import zlib
from unittest.mock import patch

import three_database_category_reference_policy as POLICY


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _load():
    with open(POLICY.POLICY_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _remint(document):
    document["policy_id"] = POLICY._policy_id(document["body"])
    return document


def _reject(document, label):
    try:
        POLICY.validate_policy(_remint(document))
    except (TypeError, ValueError):
        return
    raise AssertionError("three-database policy failed open: " + label)


def _ids(package):
    raw = zlib.decompress(base64.b64decode(package["payload"], validate=True))
    return raw.decode("utf-8")[:-1].split("\n")


def _replace_package(package, record_ids):
    raw = ("\n".join(record_ids) + "\n").encode("utf-8")
    compressed = zlib.compress(raw, 9)
    package.update({
        "record_count": len(record_ids),
        "uncompressed_byte_count": len(raw),
        "compressed_byte_count": len(compressed),
        "uncompressed_sha256": hashlib.sha256(raw).hexdigest(),
        "compressed_sha256": hashlib.sha256(compressed).hexdigest(),
        "payload": base64.b64encode(compressed).decode("ascii"),
    })


def _one(assignments, predicate):
    rows = [row for row in assignments if predicate(row)]
    if len(rows) != 1:
        raise AssertionError("focused policy selector did not identify one row")
    return rows[0]


def _reference_input_controls():
    """Exercise the direct consumer; source-envelope validation has its own controls."""
    from source_universe_test import _invariant_body
    source = POLICY.SOURCE
    policy, all_assignments = POLICY.read_policy()
    selected = {}
    for row in all_assignments:
        key = row["channel"], row["reference_role"], row["comparison_capability"]
        selected.setdefault(key, row)
    assignments = list(selected.values())
    assert len(assignments) == 9
    policy = copy.deepcopy(policy)
    bindings = policy["body"]["bindings"]["source_registry"]["projection"]["universes"]
    with tempfile.TemporaryDirectory() as directory:
        paths, documents, artifact_paths = [], {}, []
        for binding in bindings:
            source_id = binding["source_id"]
            root = os.path.join(directory, source_id)
            os.makedirs(root)
            path = os.path.join(root, "source_universe.json")
            paths.append(path)
            records = []
            for row in assignments:
                if row["source_id"] != source_id:
                    continue
                mappings = []
                if row["comparison_capability"] != "NO_EXACT_COMPARISON":
                    body = _invariant_body(row["record_id"])
                    body.update(source_id=source_id, mapping_id=row["record_id"]+":test")
                    inv = body["invariants"]
                    if row["comparison_capability"] == "EXACT_RANK_NECESSARY_ONLY":
                        del inv["fusion_tensor"]
                        inv["exact_comparison_fields"].remove("fusion_tensor")
                        inv["field_provenance"] = [x for x in inv["field_provenance"] if x["field"] != "fusion_tensor"]
                    profile = source.seal_exact_reference_invariants(body)
                    relative = str(len(records))+".json"
                    artifact_path = os.path.join(root,relative)
                    raw = POLICY.CI.canonical_bytes(profile)+b"\n "
                    with open(artifact_path,"wb") as handle:
                        handle.write(raw)
                    artifact_paths.append(artifact_path)
                    mappings.append({"mapping_id":body["mapping_id"], "state":"AVAILABLE",
                        "mapping_kind":"exact_necessary_invariants", "artifact": {
                            "file":relative,"byte_length":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
                            "schema":source.INVARIANT_SCHEMA,"artifact_layer":"validation_derived",
                            "source_assertion":False}})
                records.append({"record_id":row["record_id"], "comparison_mappings":mappings})
            binding.update(source_item_count=0,source_record_count=len(records))
            documents[path] = {"schema":binding["schema"],"universe_id":binding["universe_id"],
                "body":{"source_id":source_id,"records":records,
                    "universe_definition_id":binding["universe_definition_id"],
                    "enumeration":{"source_item_count":0,"source_record_count":len(records)}}}

        # These small envelopes stand for already-checked source inputs, not
        # authentication evidence. Actual artifact bytes use the public reader.
        def load(path, **kwargs):
            assert kwargs["artifact_root"] == os.path.dirname(path)
            assert kwargs["source_registry"]["schema"] == "sources-manifest@v3"
            return copy.deepcopy(documents[path])
        def reject(action):
            try:
                action()
            except (ValueError, TypeError, OSError):
                return
            raise AssertionError("malformed direct reference input was accepted")
        with patch.object(POLICY,"read_policy",return_value=(policy,assignments)) as read_policy, \
             patch.object(source,"load_source_universe",side_effect=load) as read_universe, \
             patch("subprocess.Popen",side_effect=AssertionError("query launched a process")):
            result = POLICY.prepare_reference_inputs(reversed(paths),[2,3,3,4])
            assert read_policy.call_count == 1 and read_universe.call_count == 3
            assert result["occurrence_count"] == 9 and result["artifact_reopen_count"] == 8
            assert list(result["actions_by_rank"]) == [2,3,4]
            assert [row["record_id"] for row in result["rows"]] == [row["record_id"] for row in assignments]
            for rank,buckets in result["actions_by_rank"].items():
                assert sorted(i for bucket in buckets.values() for i in bucket) == list(range(9))
                for row in result["rows"]:
                    if row["source_id"] == "kac":
                        action = 5
                    elif row["novelty_applicability"] == "NOT_APPLICABLE":
                        action = 6
                    elif row["comparison_capability"] == "NO_EXACT_COMPARISON":
                        action = 4
                    elif rank != 3:
                        action = 0
                    else:
                        action = 1 if row["source_id"] == "anyonwiki" else 2
                    assert row["occurrence_ordinal"] in buckets[POLICY.ACTION_KEYS[action]]
                    if row["reference_subject"] is not None:
                        assert row["reference_subject_sha256"] == hashlib.sha256(
                            POLICY.CI.canonical_bytes(row["reference_subject"])).hexdigest()
            assert POLICY.prepare_reference_inputs(paths,[])["actions_by_rank"] == {}
            for value in (None, [True], [3,3.0], [0], [-1], ["3"]):
                reject(lambda: POLICY.prepare_reference_inputs(paths,value))
            for values in (paths[:-1], paths+[paths[0]]):
                reject(lambda: POLICY.prepare_reference_inputs(values,[3]))
            original = copy.deepcopy(documents)
            for mutation in ("universe", "membership", "capability", "ambiguous", "path"):
                doc = documents[paths[0]]
                row = doc["body"]["records"][0]
                if mutation == "universe":
                    doc["universe_id"] += "-different"
                elif mutation == "membership":
                    row["record_id"] += "-different"
                elif mutation == "capability":
                    row["comparison_mappings"] = []
                elif mutation == "ambiguous":
                    row["comparison_mappings"] *= 2
                else:
                    row["comparison_mappings"][0]["artifact"]["file"] = "../escape"
                reject(lambda: POLICY.prepare_reference_inputs(paths,[3]))
                documents = copy.deepcopy(original)
            path = artifact_paths[0]
            with open(path,"ab") as handle:
                handle.write(b" ")
            reject(lambda: POLICY.prepare_reference_inputs(paths,[3]))
        unknown = dict(result["rows"][0],exact_rank=None)
        assert POLICY._comparison_action(unknown,3) == POLICY.ACTION_KEYS[3]


def main():
    _reference_input_controls()
    policy, assignments = POLICY.read_policy()
    original_read = POLICY._read_repo_file
    def data_only(relative):
        if relative.endswith(".py"):
            raise AssertionError("completed policy read today's implementation")
        return original_read(relative)
    with patch.object(POLICY, "_read_repo_file", side_effect=data_only):
        assert POLICY.read_policy() == (policy, assignments)
    # The saved policy is configuration, not a replacement for deriving its
    # exact per-record meaning from source channels and native selector sets.
    with patch.object(POLICY, "_assignment", wraps=POLICY._assignment) as assign:
        assert POLICY.read_policy() == (policy, assignments)
        assert assign.call_count == 3848
    assert len(assignments) == 3848
    assert len({row["record_id"] for row in assignments}) == 3848
    assert hashlib.sha256(POLICY.CI.canonical_bytes(assignments)).hexdigest() == (
        "51b7bbe15cf23f7e8c19c900941c54a261136a18540837ae8bbfa1169b5e62ea")

    expected = policy["body"]["summary"]
    for field in (
            "source_record_counts", "channel_record_counts",
            "reference_role_counts", "novelty_applicability_counts",
            "comparison_capability_counts"):
        key = {
            "source_record_counts": "source_id",
            "channel_record_counts": "channel",
            "reference_role_counts": "reference_role",
            "novelty_applicability_counts": "novelty_applicability",
            "comparison_capability_counts": "comparison_capability",
        }[field]
        assert dict(sorted(Counter(row[key] for row in assignments).items())) == (
            expected[field])

    by_channel = {}
    for row in assignments:
        by_channel.setdefault(row["channel"], []).append(row)
    assert all(
        row["reference_role"] == "CATEGORY_REFERENCE_OCCURRENCE" and
        row["comparison_capability"] ==
            "EXACT_RANK_AND_N_NECESSARY_ONLY"
        for channel in ("listed_categorification", "aggregate_categorification")
        for row in by_channel[channel])
    assert sum(
        row["reference_role"] == "EXISTENTIAL_CATEGORY_REFERENCE_FIBRE"
        for row in by_channel["based_ring"]) == 110
    assert sum(
        row["reference_role"] == "NONCATEGORY_ASSOCIATED_RECORD"
        for row in by_channel["based_ring"]) == 243
    assert all(
        row["reference_role"] == "NONCATEGORY_ASSOCIATED_RECORD" and
        row["novelty_applicability"] == "NOT_APPLICABLE"
        for row in by_channel["modular_data"])

    # A generic upstream record-kind name cannot transfer a role across DBs.
    assert all(
        row["reference_role"] == "CATEGORY_REFERENCE_OCCURRENCE" and
        row["novelty_applicability"] == "REQUIRED"
        for row in by_channel["legacy_listed_mtc"])
    assert sum(
        row["comparison_capability"] == "NO_EXACT_COMPARISON"
        for row in by_channel["legacy_listed_mtc"]) == 22
    assert all(
        row["reference_role"] == "UNRESOLVED_REFERENCE_ROLE" and
        row["novelty_applicability"] == "UNRESOLVED_BLOCKING"
        for row in by_channel["finite_kac_query"])
    assert sum(
        row["comparison_capability"] ==
            "EXACT_RANK_AND_N_NECESSARY_ONLY"
        for row in by_channel["finite_kac_query"]) == 130

    rules = policy["body"]["rules"]
    assert [row["theorem_id"] for row in rules[
        "terminal_exclusion_theorems"]] == [
            "EXACT_RANK_MISMATCH",
            "COMPLETE_UNIT_FIXING_BASED_RING_N_FIBRE_EMPTY",
        ]
    assert rules["verdict_fields"] == {
        "enabled_necessary_fields": ["rank", "fusion_tensor"],
        "disabled_exact_fields": [
            "twist_exponents_mod_1_multiset", "central_charge_mod_8"],
        "exact_positive_reference_count": 0,
        "exact_positive_allowed": False,
    }
    assert policy["body"]["bindings"][
        "ghy_validation_support_annex"] == {
            "path": (
                "sources/ghy_current_support_adapter_contract_v1_candidate.json"),
            "byte_length": 593,
            "sha256": (
                "58e2bd88d19a55c1c605ee173be1436e0e8956161b1632d4ea1c848a8ffdbf85"),
            "schema": "ghy-current-support-adapter-contract@v1-candidate",
            "annex_role": "VALIDATION_SUPPORT_ANNEX",
            "profile_count": 657,
            "external_union_member": False,
        }
    assert not any("current-support" in row["record_id"] for row in assignments)

    # Same-count, syntactically valid record substitution cannot remint scope.
    changed = copy.deepcopy(policy)
    package = changed["body"]["record_id_expansion"]
    record_ids = _ids(package)
    record_ids[0] = (
        "anyonwiki:aggregate-categorification:FR_99_1_0_1:1_1_1")
    record_ids[:2745] = sorted(record_ids[:2745])
    _replace_package(package, record_ids)
    _reject(changed, "same-channel record-ID substitution")

    # Swapping one FC-positive based ring for another based-ring ID preserves
    # count and channel but must not preserve the approved semantic selector.
    changed = copy.deepcopy(policy)
    fc_package = changed["body"]["selector_sets"][
        "anyonwiki_fc_positive_record_ids"]
    fc_ids = _ids(fc_package)
    nonpositive = next(
        row["record_id"] for row in by_channel["based_ring"]
        if row["reference_role"] == "NONCATEGORY_ASSOCIATED_RECORD")
    fc_ids[0] = nonpositive
    fc_ids.sort()
    _replace_package(fc_package, fc_ids)
    _reject(changed, "FC-positive selector substitution")

    changed = copy.deepcopy(policy)
    changed["body"]["rules"]["reference_role_rules"][-1][
        "reference_role"] = "CATEGORY_REFERENCE_OCCURRENCE"
    _reject(changed, "Kac unresolved role promotion")

    changed = copy.deepcopy(policy)
    changed["body"]["rules"]["verdict_fields"][
        "disabled_exact_fields"].remove("central_charge_mod_8")
    _reject(changed, "central-charge verdict enablement")

    changed = copy.deepcopy(policy)
    changed["body"]["rules"]["verdict_fields"][
        "exact_positive_reference_count"] = 1
    changed["body"]["rules"]["verdict_fields"][
        "exact_positive_allowed"] = True
    _reject(changed, "rank-or-N positive match promotion")

    changed = copy.deepcopy(policy)
    changed["body"]["summary"]["reference_role_counts"][
        "CATEGORY_REFERENCE_OCCURRENCE"] += 1
    _reject(changed, "summary remint")

    changed = copy.deepcopy(policy)
    changed["body"]["bindings"]["union_selector"]["sha256"] = "0" * 64
    _reject(changed, "union-selector substitution")

    changed = copy.deepcopy(policy)
    changed["body"]["bindings"]["ghy_validation_support_annex"][
        "external_union_member"] = True
    _reject(changed, "GHY annex admission")

    # Direct source/channel parsing is fail closed; no generic kind fallback.
    try:
        POLICY._channel("gannon_hoehn:modular-data:forged")
    except ValueError:
        pass
    else:
        raise AssertionError("cross-database generic channel was accepted")

    print(
        "three_database_category_reference_policy_test=PASS "
        "records=3848 roles=2659/110/653/426 "
        "capabilities=2875/951/22 exact_positive=0")


if __name__ == "__main__":
    main()
