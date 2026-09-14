"""Hermetic mutation controls for the pre-genesis own-reference universe."""

import copy
import hashlib
import json
import os
import tempfile
from unittest import mock

import source_universe_own_canon as OWN
import source_universe_own_canon_independent as INDEPENDENT
import source_universe_own_canon_release as RELEASE


def _save(path, document):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)
        handle.write("\n")


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _payload(obj):
    value = {"object_schema": "umtc-v1", "object": obj}
    digest = hashlib.sha256(json.dumps(
        value, sort_keys=True).encode()).hexdigest()
    return value, digest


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


def _nocat():
    payload, digest = _payload(_rank_one_object())
    return {
        "schema": "kb-entry@v2",
        "id": "NOCAT:R1_fixture",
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
            "scope_caveats": ["multiplicity-free", "skeletal"],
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
        "ring": "R1_fixture",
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
    body = {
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
    body["event_id"] = "EV-" + hashlib.sha256(json.dumps(
        body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:24]
    return body


def _fixture(repo):
    positive = _v1("SOLVED:R1_fixture/1", "pentagon_PROVED")
    nonterminal = _v1("AW:R1_fixture/incomplete", "INPUT_INCOMPLETE")
    nocat = _nocat()
    _save(os.path.join(repo, "kb", "objects", "positive.json"), positive)
    _save(os.path.join(repo, "kb", "objects", "nonterminal.json"), nonterminal)
    _save(os.path.join(repo, "kb", "objects", "nocat.json"), nocat)
    _save(os.path.join(repo, "kb", "registry", "profiles.json"), {
        "schema": "fixture-profiles@v1"})
    os.makedirs(os.path.join(repo, "kb"), exist_ok=True)
    open(os.path.join(repo, "kb", "events.jsonl"), "wb").close()

    evidence_path = "evidence/rank_one.spec.json"
    _save(os.path.join(repo, evidence_path), _witness())
    evidence_sha = _sha(open(os.path.join(repo, evidence_path), "rb").read())
    event = _event(nocat, evidence_path, evidence_sha)
    with open(os.path.join(repo, "kb", "validity_events.jsonl"),
              "w", encoding="utf-8") as handle:
        handle.write(json.dumps(event, sort_keys=True) + "\n")


def _must_fail(action):
    try:
        action()
    except (KeyError, OSError, ValueError):
        return
    raise AssertionError("invalid own-canon replay was accepted")


def main():
    with tempfile.TemporaryDirectory() as repo, tempfile.TemporaryDirectory() as artifacts:
        _fixture(repo)
        universe, summary = OWN.generate(repo, artifacts)
        assert summary == {
            "category_assertion_records": 1,
            "nonterminal_assertion_records": 1,
            "positive_validity_witness_records": 1,
        }
        universe_path = os.path.join(artifacts, "source_universe.json")
        _save(universe_path, universe)
        independent = INDEPENDENT.replay(
            universe_path, repo=repo, artifact_root=artifacts)
        assert independent == {
            "source_item_count": 7,
            "source_record_count": 3,
            "category_assertion_record_count": 1,
            "nonterminal_assertion_record_count": 1,
            "positive_validity_witness_record_count": 1,
            "negative_assertion_item_count": 1,
        }

        records = universe["body"]["records"]
        assert not any(
            row["source_locator"].endswith("nocat.json") for row in records)
        assert any(
            row["record_kind"] == "source_metadata_record" for row in records)
        assert any(
            row["record_id"].startswith("own_canon:validity-witness:")
            for row in records)

        tree_sha, file_count, _suffixes = (
            RELEASE.SOURCE_MANIFEST.portable_tree_identity(artifacts))
        release = {
            "schema": "own-canon-source-universe-release@v1",
            "id": "autotqft-pre-genesis-own-reference-universe-release-v1",
            "release_scope": (
                "pre_genesis_novelty_reference_only_not_product_canon"),
            "definition": {
                "path": "sources/own_canon_universe_manifest_v1.json",
                "schema": "own-canon-source-universe-manifest@v1",
                "id": OWN.UNIVERSE_DEFINITION_ID,
                "sha256": _sha(open(OWN.CONTRACT_PATH, "rb").read()),
            },
            "snapshot": universe["body"]["snapshot"],
            "universe": {
                "schema": universe["schema"],
                "universe_id": universe["universe_id"],
                "source_item_count": 7,
                "source_record_count": 3,
                "unresolved_source_item_count": 0,
                "unresolved_source_record_count": 0,
                "category_assertion_record_count": 1,
                "nonterminal_assertion_record_count": 1,
                "positive_validity_witness_record_count": 1,
                "negative_assertion_item_count": 1,
            },
            "replay_implementations": {
                "primary": {
                    "path": "prototype/source_universe_own_canon.py",
                    "sha256": _sha(open(
                        OWN.__file__, "rb").read()),
                },
                "independent": {
                    "path": (
                        "prototype/source_universe_own_canon_independent.py"),
                    "sha256": _sha(open(
                        INDEPENDENT.__file__, "rb").read()),
                },
            },
            "derived_artifact": {
                "root_contract": "AUTOTQFT_DATA",
                "relative_path": (
                    "external/autoTQFT-external-corpora/derived/"
                    "autotqft-pre-genesis-own-reference-universe-v1"),
                "tree_sha256": tree_sha,
                "file_count": file_count,
                "byte_length": RELEASE._tree_size(artifacts),
            },
            "authority_limits": {
                "inventory_or_mapping_replay_proves_category_validity": False,
                "inventory_or_mapping_replay_proves_equivalence": False,
                "debug_kb_is_product_canon": False,
                "negative_assertions_are_known_categories": False,
                "clean_product_successor_required_at_genesis": True,
            },
        }
        release_path = os.path.join(repo, "release.json")
        _save(release_path, release)
        read_repo_file = RELEASE._repo_file
        def data_only(repo, relative):
            assert not relative.endswith(".py"), "completed release must not lock current replay code"
            return read_repo_file(repo, relative)
        with mock.patch.object(RELEASE, "_repo_file", side_effect=data_only):
            RELEASE.validate(
                release_path, repo=OWN.SOURCE.REPO,
                artifact_root=artifacts)
        stale_release = copy.deepcopy(release)
        stale_release["derived_artifact"]["tree_sha256"] = "f" * 64
        _save(release_path, stale_release)
        _must_fail(lambda: RELEASE.validate(
            release_path, repo=OWN.SOURCE.REPO,
            artifact_root=artifacts))
        _save(release_path, release)

        mapping = records[0]["comparison_mappings"][0]["artifact"]["file"]
        mapping_path = os.path.join(artifacts, *mapping.split("/"))
        original_mapping = open(mapping_path, "rb").read()
        with open(mapping_path, "ab") as handle:
            handle.write(b" ")
        _must_fail(lambda: INDEPENDENT.replay(
            universe_path, repo=repo, artifact_root=artifacts))
        with open(mapping_path, "wb") as handle:
            handle.write(original_mapping)

        positive_path = os.path.join(repo, "kb", "objects", "positive.json")
        original_positive = open(positive_path, "rb").read()
        changed = copy.deepcopy(_v1(
            "SOLVED:R1_fixture/1", "pentagon_PROVED"))
        changed["grades"] = {"notes": ["changed after freeze"]}
        _save(positive_path, changed)
        _must_fail(lambda: INDEPENDENT.replay(
            universe_path, repo=repo, artifact_root=artifacts))
        with open(positive_path, "wb") as handle:
            handle.write(original_positive)

        _save(os.path.join(repo, "kb", "objects", "extra.json"),
              _v1("SOLVED:R1_fixture/extra", "pentagon_PROVED"))
        _must_fail(lambda: INDEPENDENT.replay(
            universe_path, repo=repo, artifact_root=artifacts))

    print(
        "source_universe_own_canon_test=PASS complete KB/evidence "
        "membership, negative-claim separation, exact-N mapping, independent "
        "replay, and source/artifact mutation fail-closure")


if __name__ == "__main__":
    main()
