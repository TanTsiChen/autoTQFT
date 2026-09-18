"""Reference-role and complete input controls; --external replays all three sources."""

import base64
from collections import Counter
import copy
import hashlib
import json
import os
import tempfile
import sys
import time
import zlib
from unittest.mock import patch

import jsonschema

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


def _full_source_integration():
    """Check actual source builders/replayers and the current complete query.

    These counts describe the pinned capture, not search or capability limits.
    Generated mapping artifacts are disposable; original sources are read-only.
    No selection envelope, category verdict or product artifact is minted here.
    """
    import source_universe_anyonwiki as AW
    import source_universe_anyonwiki_independent as AW_INDEPENDENT
    import source_universe_ghy_online as GHY
    import source_universe_ghy_independent as GHY_INDEPENDENT
    import source_universe_kac as KAC
    import source_universe_kac_independent as KAC_INDEPENDENT

    source = POLICY.SOURCE
    started = time.monotonic()
    inputs = {}
    for name in ("ANYONWIKI_DIR", "GANNONHOEHN_DIR", "KAC_SOURCE_CAPTURE",
                 "KAC_VALIDATION_DERIVED"):
        value = os.environ.get(name)
        if not value or not os.path.exists(value):
            raise ValueError(name + " must name a present external input")
        inputs[name] = os.path.realpath(value)
    with open(source.SOURCE_REGISTRY_PATH, encoding="utf-8") as handle:
        registry = json.load(handle)
    expected_replays = {
        "anyonwiki": {"source_item_count": 5393, "source_record_count": 2745,
            "based_ring_record_count": 353, "modular_data_record_count": 410,
            "listed_categorification_record_count": 989,
            "aggregate_categorification_record_count": 993,
            "shared_categorification_locator_count": 723,
            "listed_only_categorification_locator_count": 266,
            "aggregate_only_categorification_locator_count": 270},
        "gannon_hoehn": {"source_item_count": 2038, "source_record_count": 677,
            "parsed_record_count": 655, "field_absent_record_count": 21,
            "parse_unresolved_record_count": 1},
        "kac": {"query_point_count": 426, "parsed_record_count": 426,
            "full_fusion_record_count": 130, "metadata_only_record_count": 296},
    }
    with tempfile.TemporaryDirectory(prefix="autotqft-reference-inputs-") as temporary:
        roots = {name: os.path.join(temporary, name) for name in POLICY._SOURCE_ORDER}
        for root in roots.values():
            os.makedirs(root)
        generators = (
            (AW.generate, (inputs["ANYONWIKI_DIR"],)),
            (GHY.generate, (inputs["GANNONHOEHN_DIR"],)),
            (KAC.generate, (inputs["KAC_SOURCE_CAPTURE"], inputs["KAC_VALIDATION_DERIVED"])),
        )
        universes, paths = {}, {}
        for name, (generate, arguments) in zip(POLICY._SOURCE_ORDER, generators):
            print("BEGIN_REFERENCE_SOURCE", name, flush=True)
            document = generate(*arguments, roots[name], registry)
            universes[name] = document
            body = document["body"]
            enumeration = body["enumeration"]
            replay = registry["sources"][name]["source_universe_replay"]
            assert enumeration["entire_pinned_snapshot"] is True
            assert enumeration["source_item_accounting_complete"] is True
            assert enumeration["source_local_record_identity_preserved"] is True
            assert enumeration["deduplicated_before_accounting"] is False
            assert document["universe_id"] == replay["universe_id"]
            for field in ("source_item_count", "source_record_count"):
                assert enumeration[field] == replay[field]
            paths[name] = os.path.join(roots[name], "source_universe.json")
            with open(paths[name], "xb") as handle:
                handle.write(POLICY.CI.canonical_bytes(document))
        replayers = (
            ("anyonwiki", AW_INDEPENDENT.replay, {"root": inputs["ANYONWIKI_DIR"]}),
            ("gannon_hoehn", GHY_INDEPENDENT.replay,
             {"capture_root": inputs["GANNONHOEHN_DIR"]}),
            ("kac", KAC_INDEPENDENT.replay, {"capture_path": inputs["KAC_SOURCE_CAPTURE"],
             "query_manifest_path": os.path.join(source.REPO, "sources", "kac_query_manifest_v2.json")}),
        )
        for name, replay, arguments in replayers:
            print("BEGIN_REFERENCE_INDEPENDENT", name, flush=True)
            actual = replay(paths[name], artifact_root=roots[name],
                            source_registry=registry, **arguments)
            assert actual == expected_replays[name]
        print("BEGIN_COMPLETE_REFERENCE_QUERY", flush=True)
        selected = list(paths.values())
        with patch("subprocess.Popen", side_effect=AssertionError("reference query launched a process")):
            result = POLICY.prepare_reference_inputs(selected, range(1, 10))
            expected_ids = [(name, record["record_id"]) for name in POLICY._SOURCE_ORDER
                            for record in universes[name]["body"]["records"]]
            assert [(row["source_id"], row["record_id"]) for row in result["rows"]] == expected_ids
            assert len(set(expected_ids)) == result["occurrence_count"] == 3848
            for buckets in result["actions_by_rank"].values():
                assert sorted(i for bucket in buckets.values() for i in bucket) == list(range(3848))
            assert POLICY.prepare_reference_inputs(reversed(selected), range(1, 10)) == result

            def reject(requested):
                try:
                    POLICY.prepare_reference_inputs(requested, [3, 8])
                except (ValueError, TypeError, jsonschema.ValidationError):
                    return
                raise AssertionError("invalid source selection entered the complete reference query")

            reject(selected[:2])
            reject([selected[0], selected[0], selected[2]])
            annex = os.path.join(temporary, "annex.json")
            with open(annex, "w") as handle:
                json.dump({"schema": "ghy-current-support-adapter-contract@v1-candidate",
                           "source_id": "gannon_hoehn", "annex_role": "VALIDATION_SUPPORT_ANNEX",
                           "claim_boundaries": {"external_union_membership_authority": False}}, handle)
            reject([selected[0], annex, selected[2]])
            # Alter only fresh test copies, never the source capture.
            # A coherently reminted replacement universe is still not the pinned one.
            original = universes["gannon_hoehn"]
            for mutation in ("definition", "duplicate", "omission", "replacement"):
                changed = copy.deepcopy(original)
                body = changed["body"]
                if mutation == "definition":
                    body["universe_definition_id"] += "-replacement"
                elif mutation == "duplicate":
                    body["records"].append(copy.deepcopy(body["records"][0]))
                elif mutation == "omission":
                    body["records"].pop()
                else:
                    body["records"][0]["record_id"] += "-replacement"
                body["enumeration"]["source_record_count"] = len(body["records"])
                changed["universe_id"] = source._hash_id(source.UNIVERSE_SCHEMA, body)
                with open(paths["gannon_hoehn"], "wb") as handle:
                    handle.write(POLICY.CI.canonical_bytes(changed))
                reject(selected)
            with open(paths["gannon_hoehn"], "wb") as handle:
                handle.write(POLICY.CI.canonical_bytes(original))
            assert POLICY.prepare_reference_inputs(selected, range(1, 10)) == result
    print("COMPLETE_REFERENCE_INPUT_INTEGRATION_PASS", result["occurrence_count"],
          "seconds", time.monotonic() - started, flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--external"]:
        _full_source_integration()
    elif not sys.argv[1:]:
        main()
    else:
        raise SystemExit("usage: three_database_category_reference_policy_test.py [--external]")
