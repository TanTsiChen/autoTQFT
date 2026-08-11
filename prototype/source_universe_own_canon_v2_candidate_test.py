"""Hermetic adversarial controls for the isolated own-canon v2 candidate."""

import copy
import hashlib
import json
import os
import tempfile

import jsonschema

import source_universe as SOURCE
import source_universe_own_canon_v2_candidate as PRIMARY
import source_universe_own_canon_v2_independent as INDEPENDENT


FUTURE_TAG = "FUTURE_CATEGORYISH_ASSERTION"


def _save(path, document):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)
        handle.write("\n")


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _rank_one_object():
    return {
        "rank": 1,
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "F": {"1|1|1|1|1|1": {"rat": [1, 1]}},
        "R": {},
    }


def _v1(entry_id, class_type):
    return {
        "schema": "kb-entry@v1",
        "id": entry_id,
        "phase": "debug",
        "object": _rank_one_object(),
        "classification": {"type": class_type},
        "grades": {},
        "provenance": {"f_r_origin": "solver"},
    }


def _payload(obj):
    payload = {"object_schema": "umtc-v1", "object": obj}
    return payload, _sha(json.dumps(payload, sort_keys=True).encode("utf-8"))


def _nocat():
    payload, digest = _payload(_rank_one_object())
    return {
        "schema": "kb-entry@v2",
        "id": "NOCAT:R1_v2_routing_fixture",
        "phase": "debug",
        "spine_id": None,
        "classification": {
            "type": "no_categorification",
            "profile": "fusion_cat@v1",
        },
        "grades": {},
        "window": {
            "ruleset": "autotqft-rules@0.1",
            "reach": {
                "rung": "fusion_cat",
                "completeness": "engine",
                "budget_s": None,
                "outcome": "full",
            },
            "engine": {"stack": "fixture", "pin": "fixture"},
            "scope_caveats": ["fixture-only"],
        },
        "provenance": {"f_r_origin": "none"},
        "payload": payload,
        "payload_sha256": digest,
    }


def _witness():
    obj = _rank_one_object()
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "R1_v2_routing_fixture",
        "cat": "counterexample",
        "labels": obj["labels"],
        "unit": obj["unit"],
        "N": obj["N"],
        "F": obj["F"],
        "R": obj["R"],
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _event(nocat, evidence_path, evidence_sha):
    event = {
        "schema": "kb-evidence-validity-event@v1",
        "seq": 1,
        "subject_id": nocat["id"],
        "subject_payload_sha256": nocat["payload_sha256"],
        "evidence_validity": "INVALIDATED",
        "reason_code": "exact_fusion_category_counterexample",
        "evidence": [{
            "path": evidence_path,
            "sha256": evidence_sha,
            "profile": "fusion_category@v1",
            "outcome": "PROVED",
        }],
    }
    event["event_id"] = "EV-" + _sha(json.dumps(
        event, sort_keys=True, separators=(",", ":")).encode("utf-8"))[:24]
    return event


def _fixture(repo):
    manifest = json.load(open(PRIMARY.CONTRACT_PATH, encoding="utf-8"))
    contract_path = os.path.join(
        repo, "sources",
        "own_canon_universe_manifest_v2_candidate.json")
    _save(contract_path, manifest)
    _save(os.path.join(repo, "kb", "registry", "profiles.json"), {
        "schema": "fixture-profiles@v1"})
    os.makedirs(os.path.join(repo, "kb"), exist_ok=True)
    open(os.path.join(repo, "kb", "events.jsonl"), "wb").close()

    expected_by_path = {}
    category_types = sorted(INDEPENDENT.CATEGORY_ASSERTION_TYPES)
    for index, class_type in enumerate(category_types):
        asserted_id = (
            "DUPLICATE:asserted-id" if index < 2 else
            "CATEGORY:%02d" % index)
        relative = "kb/objects/category_%02d.json" % index
        _save(os.path.join(repo, *relative.split("/")),
              _v1(asserted_id, class_type))
        expected_by_path[relative] = class_type

    disproved_path = "kb/objects/negative_disproved.json"
    _save(os.path.join(repo, *disproved_path.split("/")),
          _v1("NEGATIVE:disproved", "DISPROVED"))
    expected_by_path[disproved_path] = "DISPROVED"

    nocat = _nocat()
    nocat_path = "kb/objects/negative_nocat.json"
    _save(os.path.join(repo, *nocat_path.split("/")), nocat)
    expected_by_path[nocat_path] = "no_categorification"

    for index, class_type in enumerate(
            sorted(INDEPENDENT.KNOWN_QUARANTINE_TYPES)):
        relative = "kb/objects/quarantine_%02d.json" % index
        _save(os.path.join(repo, *relative.split("/")),
              _v1("QUARANTINE:%02d" % index, class_type))
        expected_by_path[relative] = class_type

    future_path = "kb/objects/future_tag.json"
    _save(os.path.join(repo, *future_path.split("/")),
          _v1("FUTURE:fixture", FUTURE_TAG))
    expected_by_path[future_path] = FUTURE_TAG

    evidence_path = "evidence/rank_one_v2_candidate.spec.json"
    _save(os.path.join(repo, evidence_path), _witness())
    evidence_sha = _sha(_read(os.path.join(repo, evidence_path)))
    event = _event(nocat, evidence_path, evidence_sha)
    with open(os.path.join(repo, "kb", "validity_events.jsonl"),
              "w", encoding="utf-8") as handle:
        handle.write(json.dumps(event, sort_keys=True) + "\n")
    return contract_path, expected_by_path, future_path


def _read(path):
    with open(path, "rb") as handle:
        return handle.read()


def _assertion(record, field):
    values = [
        row["value"] for row in record["source_identity_assertions"]
        if row["field"] == field]
    assert len(values) == 1
    return values[0]


def _record_for_tag(universe, class_type):
    matches = [
        record for record in universe["body"]["records"]
        if any(
            assertion["field"] == "kb.classification_type" and
            assertion["value"] == class_type
            for assertion in record["source_identity_assertions"])]
    assert len(matches) == 1
    return matches[0]


def _save_resealed(path, universe, artifacts):
    resealed = SOURCE.seal_source_universe(
        universe["body"], artifact_root=artifacts)
    _save(path, resealed)


def _must_fail(action):
    try:
        action()
    except (KeyError, OSError, ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid own-canon v2 candidate was accepted")


def _promote_route(universe, class_type):
    changed = copy.deepcopy(universe)
    record = _record_for_tag(changed, class_type)
    record["record_kind"] = "categorification_record"
    for assertion in record["source_identity_assertions"]:
        if assertion["field"] == "own_canon.v2_routing_channel":
            assertion["value"] = INDEPENDENT.ROUTE_CATEGORY
    route_codes = {
        INDEPENDENT.DIAGNOSTIC_NEGATIVE,
        INDEPENDENT.DIAGNOSTIC_KNOWN,
        INDEPENDENT.DIAGNOSTIC_UNKNOWN,
    }
    record["source_diagnostics"] = [
        diagnostic for diagnostic in record["source_diagnostics"]
        if diagnostic["code"] not in route_codes]
    record["source_diagnostics"].append({
        "code": INDEPENDENT.DIAGNOSTIC_CATEGORY,
        "raw_item_ids": list(record["raw_item_ids"]),
    })
    record["source_diagnostics"].sort(
        key=lambda row: (row["code"], tuple(row["raw_item_ids"])))
    return changed


def main():
    with tempfile.TemporaryDirectory() as repo, \
            tempfile.TemporaryDirectory() as artifacts:
        contract_path, expected_by_path, future_path = _fixture(repo)
        universe, summary = PRIMARY.generate(
            repo, artifacts, contract_path=contract_path)
        expected_summary = {
            "source_item_count": len(expected_by_path) + 5,
            "source_record_count": len(expected_by_path) + 1,
            "category_assertion_reference_records": len(
                INDEPENDENT.CATEGORY_ASSERTION_TYPES),
            "negative_assertion_metadata_records": len(
                INDEPENDENT.NEGATIVE_ASSERTION_TYPES),
            "known_quarantine_metadata_records": len(
                INDEPENDENT.KNOWN_QUARANTINE_TYPES),
            "unknown_quarantine_metadata_records": 1,
            "positive_validity_witness_reference_records": 1,
        }
        assert summary == expected_summary
        universe_path = os.path.join(artifacts, "own_canon_v2.json")
        _save(universe_path, universe)
        assert INDEPENDENT.replay(
            universe_path, repo=repo, artifact_root=artifacts,
            contract_path=contract_path) == expected_summary

        records_by_path = {
            record["source_locator"]: record
            for record in universe["body"]["records"]
            if record["source_locator"] in expected_by_path}
        assert set(records_by_path) == set(expected_by_path)
        for relative, class_type in expected_by_path.items():
            record = records_by_path[relative]
            assert _assertion(record, "kb.classification_type") == class_type
            channel, kind, diagnostic = INDEPENDENT._route(class_type)
            assert record["record_kind"] == kind
            assert _assertion(
                record, "own_canon.v2_routing_channel") == channel
            assert diagnostic in {
                row["code"] for row in record["source_diagnostics"]}

        duplicate_occurrences = [
            record for record in universe["body"]["records"]
            if any(
                assertion["field"] == "kb.entry_id" and
                assertion["value"] == "DUPLICATE:asserted-id"
                for assertion in record["source_identity_assertions"])]
        assert len(duplicate_occurrences) == 2
        assert len({row["record_id"] for row in duplicate_occurrences}) == 2
        assert len({row["source_locator"] for row in duplicate_occurrences}) == 2

        for class_type in [
                "DISPROVED", "no_categorification", FUTURE_TAG,
                *sorted(INDEPENDENT.KNOWN_QUARANTINE_TYPES)]:
            assert _record_for_tag(
                universe, class_type)["record_kind"] == "source_metadata_record"
        future = _record_for_tag(universe, FUTURE_TAG)
        assert INDEPENDENT.DIAGNOSTIC_UNKNOWN in {
            row["code"] for row in future["source_diagnostics"]}
        contract_document = json.load(open(contract_path, encoding="utf-8"))
        policy = contract_document["scientific_policy"]
        assert policy["classification_routing_grants_category_validity"] is False
        assert policy["classification_routing_grants_equivalence"] is False
        assert policy["classification_routing_grants_product_authority"] is False
        routing = contract_document["classification_routing"]
        upstream = routing["upstream_braided_terminal_contract"]
        runtime_types = set(upstream["current_braided_terminal_verdicts"])
        category_types = set(routing["category_assertion_types"])
        negative_types = set(routing["negative_assertion_types"])
        quarantine_types = set(routing["quarantined_assessment_types"])
        assert upstream["contract_id"] == \
            PRIMARY.DBS.BRAIDED_TERMINAL_ROUTING_CONTRACT_ID
        assert runtime_types == \
            PRIMARY.DBS.CURRENT_BRAIDED_TERMINAL_VERDICTS
        assert runtime_types <= category_types
        assert not category_types & negative_types
        assert not category_types & quarantine_types
        assert not negative_types & quarantine_types

        for class_type in [FUTURE_TAG, "DISPROVED", "no_categorification"]:
            promoted = _promote_route(universe, class_type)
            promoted_path = os.path.join(
                artifacts, "promoted_%s.json" % class_type.replace("/", "_"))
            _save_resealed(promoted_path, promoted, artifacts)
            _must_fail(lambda path=promoted_path: INDEPENDENT.replay(
                path, repo=repo, artifact_root=artifacts,
                contract_path=contract_path))

        missing_diagnostic = copy.deepcopy(universe)
        future_record = _record_for_tag(missing_diagnostic, FUTURE_TAG)
        future_record["source_diagnostics"] = [
            row for row in future_record["source_diagnostics"]
            if row["code"] != INDEPENDENT.DIAGNOSTIC_UNKNOWN]
        missing_path = os.path.join(artifacts, "missing_unknown_diagnostic.json")
        _save_resealed(missing_path, missing_diagnostic, artifacts)
        _must_fail(lambda: INDEPENDENT.replay(
            missing_path, repo=repo, artifact_root=artifacts,
            contract_path=contract_path))

        changed_contract = copy.deepcopy(
            json.load(open(contract_path, encoding="utf-8")))
        changed_contract["classification_routing"][
            "category_assertion_types"].append(FUTURE_TAG)
        changed_contract["classification_routing"][
            "category_assertion_types"].sort()
        changed_contract_path = os.path.join(repo, "changed_contract.json")
        _save(changed_contract_path, changed_contract)
        with tempfile.TemporaryDirectory() as alternate_artifacts:
            _must_fail(lambda: PRIMARY.generate(
                repo, alternate_artifacts,
                contract_path=changed_contract_path))
        _must_fail(lambda: INDEPENDENT.replay(
            universe_path, repo=repo, artifact_root=artifacts,
            contract_path=changed_contract_path))

        contract_mutations = []
        stale_id = copy.deepcopy(contract_document)
        stale_id["classification_routing"][
            "upstream_braided_terminal_contract"]["contract_id"] = (
                "ring-result-v2-braided-terminal-routing@v0")
        contract_mutations.append(stale_id)
        changed_runtime_set = copy.deepcopy(contract_document)
        changed_runtime_set["classification_routing"][
            "upstream_braided_terminal_contract"][
                "current_braided_terminal_verdicts"].append(FUTURE_TAG)
        changed_runtime_set["classification_routing"][
            "upstream_braided_terminal_contract"][
                "current_braided_terminal_verdicts"].sort()
        contract_mutations.append(changed_runtime_set)
        overlapping_partition = copy.deepcopy(contract_document)
        overlapping_partition["classification_routing"][
            "category_assertion_types"].append("ERROR")
        overlapping_partition["classification_routing"][
            "category_assertion_types"].sort()
        contract_mutations.append(overlapping_partition)
        for index, mutated_contract in enumerate(contract_mutations):
            mutated_path = os.path.join(
                repo, "mutated_routing_contract_%d.json" % index)
            _save(mutated_path, mutated_contract)
            with tempfile.TemporaryDirectory() as alternate_artifacts:
                _must_fail(lambda path=mutated_path, root=alternate_artifacts:
                           PRIMARY.generate(
                               repo, root, contract_path=path))
            _must_fail(lambda path=mutated_path: INDEPENDENT.replay(
                universe_path, repo=repo, artifact_root=artifacts,
                contract_path=path))

        future_object_path = os.path.join(repo, *future_path.split("/"))
        original = _read(future_object_path)
        changed = _v1("FUTURE:fixture", FUTURE_TAG)
        changed["grades"] = {"notes": ["post-snapshot mutation"]}
        _save(future_object_path, changed)
        _must_fail(lambda: INDEPENDENT.replay(
            universe_path, repo=repo, artifact_root=artifacts,
            contract_path=contract_path))
        with open(future_object_path, "wb") as handle:
            handle.write(original)

    print(
        "source_universe_own_canon_v2_candidate_test=PASS finite "
        "category-reference allowlist, versioned runtime subset, occurrence "
        "preservation, negative/unknown fail-closed routing, exact-N replay, "
        "and adversarial controls")


if __name__ == "__main__":
    main()
