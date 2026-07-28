"""Adversarial controls for source-local-universe@v1."""

import copy
import hashlib
import json
import os
import shutil
import tempfile

import jsonschema

import source_universe as SOURCE


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _write_json(path, document):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)
        handle.write("\n")


def _binding(root, relative, schema, layer="validation_derived"):
    raw = open(os.path.join(root, relative), "rb").read()
    return {
        "file": relative,
        "byte_length": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "schema": schema,
        "artifact_layer": layer,
        "source_assertion": False,
    }


def _must_fail(action, errors=(ValueError, jsonschema.ValidationError)):
    try:
        action()
    except errors:
        return
    raise AssertionError("invalid source-universe evidence was accepted")


def _invariant_body(record_id="anyonwiki:ring:FR_control"):
    return {
        "authority": SOURCE.INVARIANT_AUTHORITY,
        "source_id": "anyonwiki",
        "source_record_id": record_id,
        "mapping_id": "aw:ring:invariants",
        "invariants": {
            "rank": 3,
            "fusion_tensor": {
                "labels": ["1", "a", "b"],
                "unit": "1",
                "coefficients": [
                    ["1", "1", "1", 1],
                    ["1", "a", "a", 1],
                    ["1", "b", "b", 1],
                    ["a", "1", "a", 1],
                    ["a", "a", "b", 1],
                    ["a", "b", "1", 1],
                    ["b", "1", "b", 1],
                    ["b", "a", "1", 1],
                    ["b", "b", "a", 1],
                ],
                "zero_coefficients_implicit": True,
            },
            "twist_exponents_mod_1_multiset": ["0/1", "1/3", "2/3"],
            "central_charge_mod_8": "0/1",
            "exact_comparison_fields": [
                "rank", "fusion_tensor", "twist_exponents_mod_1_multiset",
                "central_charge_mod_8",
            ],
            "field_provenance": [
                {"field": "rank", "basis": "SOURCE_EXACT_FIELD"},
                {"field": "fusion_tensor", "basis": "SOURCE_EXACT_FIELD"},
                {
                    "field": "twist_exponents_mod_1_multiset",
                    "basis": "EXACT_TRANSFORM_OF_SOURCE_EXACT_FIELD",
                },
                {
                    "field": "central_charge_mod_8",
                    "basis": "EXACT_TRANSFORM_OF_SOURCE_EXACT_FIELD",
                },
            ],
        },
        "comparison_authority": (
            "necessary_invariants_may_prove_distinctness_but_never_equivalence"),
    }


def _body(root, registry):
    invariant = SOURCE.seal_exact_reference_invariants(_invariant_body())
    invariant_file = "mappings/aw-ring.invariants.json"
    _write_json(os.path.join(root, invariant_file), invariant)

    spec_file = "mappings/aw-category.spec.json"
    os.makedirs(os.path.dirname(os.path.join(root, spec_file)), exist_ok=True)
    shutil.copyfile(
        os.path.join(HERE, "fixtures", "scalar_refinement_z3_parent.spec.json"),
        os.path.join(root, spec_file))

    ring_id = "anyonwiki:ring:FR_control"
    cat_id = "anyonwiki:category:FR_control/cat_1"
    return {
        "authority": SOURCE.UNIVERSE_AUTHORITY,
        "source_id": "anyonwiki",
        "universe_role": "external_source",
        "snapshot": SOURCE.source_snapshot_from_registry(
            "anyonwiki", registry),
        "universe_definition_id": "anyonwiki-source-record-model@test",
        "enumeration": {
            "entire_pinned_snapshot": True,
            "source_item_accounting_complete": True,
            "source_local_record_identity_preserved": True,
            "deduplicated_before_accounting": False,
            "source_item_count": 3,
            "source_record_count": 2,
            "unresolved_source_item_count": 0,
            "unresolved_source_record_count": 0,
        },
        "source_items": [
            {
                "item_id": "aw:item:ring-multtab",
                "relative_path": "data/FusionRings/FR_control/multtab.csv",
                "byte_length": 13,
                "sha256": "2" * 64,
                "classification": "shared_record_support",
                "record_ids": [cat_id, ring_id],
            },
            {
                "item_id": "aw:item:cat-pentsol",
                "relative_path": (
                    "data/NumericCategories/FR_control/cat_1/1_pentsol.txt"),
                "byte_length": 11,
                "sha256": "1" * 64,
                "classification": "record_payload",
                "record_ids": [cat_id],
            },
            {
                "item_id": "aw:item:site-aux",
                "relative_path": "data/site-note.txt",
                "byte_length": 0,
                "sha256": hashlib.sha256(b"").hexdigest(),
                "classification": "source_auxiliary",
                "record_ids": [],
            },
        ],
        "records": [
            {
                "record_id": cat_id,
                "record_kind": "categorification_record",
                "source_locator": "FR_control/cat_1",
                "raw_item_ids": [
                    "aw:item:cat-pentsol", "aw:item:ring-multtab"],
                "source_identity_assertions": [],
                "source_diagnostics": [],
                "parent_record_ids": [ring_id],
                "parse_state": "SOURCE_PRESENT_PARSED",
                "comparison_mappings": [{
                    "mapping_id": "aw:category:presentation",
                    "mapping_kind": "exact_presentation",
                    "state": "AVAILABLE",
                    "artifact": _binding(root, spec_file, "spec@v3"),
                }],
            },
            {
                "record_id": ring_id,
                "record_kind": "based_ring_record",
                "source_locator": "FR_control",
                "raw_item_ids": ["aw:item:ring-multtab"],
                "source_identity_assertions": [{
                    "raw_item_id": "aw:item:ring-multtab",
                    "field": "fusion_ring_directory",
                    "value": "FR_control",
                }],
                "source_diagnostics": [],
                "parent_record_ids": [],
                "parse_state": "SOURCE_PRESENT_PARSED",
                "comparison_mappings": [
                    {
                        "mapping_id": "aw:ring:invariants",
                        "mapping_kind": "exact_necessary_invariants",
                        "state": "AVAILABLE",
                        "artifact": _binding(
                            root, invariant_file,
                            "exact-reference-invariants@v1"),
                    },
                    {
                        "mapping_id": "aw:ring:presentation",
                        "mapping_kind": "exact_presentation",
                        "state": "UNAVAILABLE",
                        "reason": "SOURCE_FIELD_ABSENT",
                    },
                ],
            },
        ],
    }


def main():
    registry = json.load(open(
        os.path.join(REPO, "sources", "manifest.json"), encoding="utf-8"))
    with tempfile.TemporaryDirectory() as root:
        body = _body(root, registry)
        universe = SOURCE.seal_source_universe(
            body, artifact_root=root, source_registry=registry)
        SOURCE.validate_source_universe(
            universe, artifact_root=root, source_registry=registry)

        def bad_body(change):
            candidate = copy.deepcopy(body)
            change(candidate)
            return lambda: SOURCE.seal_source_universe(
                candidate, artifact_root=root, source_registry=registry)

        _must_fail(bad_body(
            lambda b: b["enumeration"].update({"source_record_count": 3})))
        _must_fail(bad_body(
            lambda b: b["source_items"][0].update({"relative_path": "../x"})))
        _must_fail(bad_body(
            lambda b: b["source_items"][1].update({
                "relative_path": b["source_items"][0]["relative_path"]})))
        _must_fail(bad_body(
            lambda b: b["source_items"][2].update({
                "record_ids": [b["records"][0]["record_id"]]})))
        _must_fail(bad_body(
            lambda b: b["records"][0]["raw_item_ids"].append("missing-item")))
        _must_fail(bad_body(
            lambda b: b["records"][1]["source_identity_assertions"][0].update({
                "raw_item_id": "aw:item:site-aux"})))
        _must_fail(bad_body(
            lambda b: b["records"][1].update({
                "parse_state": "SOURCE_PARSE_UNRESOLVED"})))
        _must_fail(bad_body(
            lambda b: b["source_items"][0].update({"record_ids": []})))
        _must_fail(bad_body(
            lambda b: b["records"][1]["parent_record_ids"].append(
                b["records"][0]["record_id"])))
        _must_fail(bad_body(
            lambda b: b["records"][0]["comparison_mappings"][0].update({
                "mapping_kind": "exact_necessary_invariants"})))
        _must_fail(bad_body(
            lambda b: b["snapshot"].update({"sha256": "f" * 64})))

        malformed = _invariant_body()
        malformed["invariants"]["twist_exponents_mod_1_multiset"][1] = "2/6"
        _must_fail(lambda: SOURCE.seal_exact_reference_invariants(malformed))
        malformed = _invariant_body()
        malformed["invariants"]["twist_exponents_mod_1_multiset"].pop()
        _must_fail(lambda: SOURCE.seal_exact_reference_invariants(malformed))
        malformed = _invariant_body()
        malformed["invariants"]["exact_comparison_fields"].remove(
            "fusion_tensor")
        _must_fail(lambda: SOURCE.seal_exact_reference_invariants(malformed))
        malformed = _invariant_body()
        malformed["invariants"]["field_provenance"].pop()
        _must_fail(lambda: SOURCE.seal_exact_reference_invariants(malformed))
        malformed = _invariant_body()
        malformed["invariants"]["fusion_tensor"]["coefficients"].reverse()
        _must_fail(lambda: SOURCE.seal_exact_reference_invariants(malformed))
        malformed = _invariant_body()
        malformed["invariants"]["rank"] = 3.0
        _must_fail(lambda: SOURCE.seal_exact_reference_invariants(malformed))

        invariant_path = os.path.join(root, "mappings", "aw-ring.invariants.json")
        original = open(invariant_path, "rb").read()
        with open(invariant_path, "ab") as handle:
            handle.write(b" ")
        _must_fail(lambda: SOURCE.validate_source_universe(
            universe, artifact_root=root, source_registry=registry))
        with open(invariant_path, "wb") as handle:
            handle.write(original)

        universe_file = os.path.join(root, "universe.json")
        _write_json(universe_file, universe)
        SOURCE.load_source_universe(
            universe_file, artifact_root=root, source_registry=registry)
        duplicate = open(universe_file, encoding="utf-8").read().replace(
            '{\n "body":',
            '{\n "schema": "source-local-universe@v1",\n "body":', 1)
        with open(universe_file, "w", encoding="utf-8") as handle:
            handle.write(duplicate)
        _must_fail(lambda: SOURCE.load_source_universe(
            universe_file, artifact_root=root, source_registry=registry))

    print(
        "source_universe_test=PASS lossless typed items/records, exact "
        "necessary-invariant authority boundaries, snapshot-relative raw bindings, "
        "artifact provenance, parent DAG, and strict JSON fail-closure")


if __name__ == "__main__":
    main()
