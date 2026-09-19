"""Adversarial controls for source-local-universe@v1."""

import copy
import hashlib
import json
import os
import shutil
import tempfile
from unittest.mock import patch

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


def rank_window_controls(registry):
    """Complete input-to-query controls, not validation of a self-sealed report."""
    with tempfile.TemporaryDirectory() as root:
        paths, bodies = [], []
        for source_id in ("anyonwiki", "gannon_hoehn", "kac"):
            directory = os.path.join(root, source_id)
            body = _body(directory, registry)
            body.update(source_id=source_id,
                        snapshot=SOURCE.source_snapshot_from_registry(source_id, registry))
            paths.append(os.path.join(directory, "source_universe.json"))
            bodies.append(body)

        def write_inputs(modes=None):
            modes = modes or {}
            for path, body in zip(paths, bodies):
                directory = os.path.dirname(path)
                for index, record in enumerate(body["records"]):
                    mode = modes.get((body["source_id"], index), "complete")
                    record["comparison_mappings"] = []
                    if mode == "absent":
                        record["comparison_mappings"].append({
                            "mapping_id": record["record_id"] + ":invariant:absent",
                            "mapping_kind": "exact_necessary_invariants",
                            "state": "UNAVAILABLE", "reason": "SOURCE_FIELD_ABSENT",
                        })
                        continue
                    for ordinal in range(2 if mode == "ambiguous" else 1):
                        invariant = _invariant_body(record["record_id"])
                        invariant.update(source_id=body["source_id"],
                                         mapping_id=f"{record['record_id']}:invariant:{ordinal}")
                        values = invariant["invariants"]
                        if mode == "rank-only":
                            del values["fusion_tensor"]
                            values["exact_comparison_fields"].remove("fusion_tensor")
                            values["field_provenance"] = [row for row in values["field_provenance"]
                                                          if row["field"] != "fusion_tensor"]
                        else:
                            # This is a source-coordinate tensor, not a verified
                            # based ring/category. No multiplicity-two cap applies.
                            values["fusion_tensor"]["coefficients"][-1][-1] = 3
                        profile = SOURCE.seal_exact_reference_invariants(invariant)
                        relative = f"mappings/window-{index}-{ordinal}.json"
                        _write_json(os.path.join(directory, relative), profile)
                        record["comparison_mappings"].append({
                            "mapping_id": invariant["mapping_id"],
                            "mapping_kind": "exact_necessary_invariants",
                            "state": "AVAILABLE",
                            "artifact": _binding(directory, relative, SOURCE.INVARIANT_SCHEMA),
                        })
                _write_json(path, SOURCE.seal_source_universe(body,
                    artifact_root=directory, source_registry=registry))

        def query(bound=3, selected=None):
            return SOURCE.rank_window(paths if selected is None else selected,
                categorical_rank_max_inclusive=bound, source_registry=registry)

        write_inputs()
        with patch.object(SOURCE, "read_bound_artifact", wraps=SOURCE.read_bound_artifact) as read:
            report = query()
            assert read.call_count == 6  # one checked value, not two filesystem reads
        assert report["summary"]["source_local_record_count"] == 6
        assert report["summary"]["record_disposition_counts"] == {"EXACT_SOURCE_N_SINGLETON": 6}
        assert report["summary"]["external_rank_window_fusion_multiplicity_max"] == 3
        assert report["rank_window"]["permanent_project_boundary"] is False
        # Equal N within each source and across sources does not deduplicate.
        assert len(report["record_dispositions"]) == 6
        smaller = query(2)
        assert smaller["summary"]["record_disposition_counts"] == {"OUTSIDE_DECLARED_RANK_WINDOW": 6}
        assert [(r["source_id"], r["source_record_id"]) for r in smaller["record_dispositions"]] == [
            (r["source_id"], r["source_record_id"]) for r in report["record_dispositions"]]
        assert all(row["n_fibre_state"] == "NOT_REQUESTED_OUTSIDE_RANK_WINDOW"
                   for row in smaller["record_dispositions"])
        assert smaller["summary"]["external_rank_window_fusion_multiplicity_max"] is None

        write_inputs({("anyonwiki", 0): "rank-only", ("gannon_hoehn", 0): "absent",
                      ("kac", 0): "ambiguous"})
        summary = query()["summary"]
        assert summary["complete_source_local_record_accounting"] is True
        assert summary["rank_window_membership_unresolved_count"] == 2
        assert summary["in_window_n_fibre_unresolved_count"] == 1
        assert summary["exact_n_subset_fusion_multiplicity_max"] == 3
        assert summary["census_outcome"] == "UNRESOLVED"
        assert summary["external_rank_window_fusion_multiplicity_max"] is None
        assert query(2)["summary"]["rank_window_membership_unresolved_count"] == 2
        for bound in (True, 0, -1, 3.0):
            _must_fail(lambda bound=bound: query(bound))
        _must_fail(lambda: query(selected=paths[:2]))
        _must_fail(lambda: query(selected=[paths[0], paths[0], paths[2]]))
        with patch.object(SOURCE, "read_bound_artifact", side_effect=MemoryError):
            _must_fail(query, errors=(MemoryError,))

        # Query inputs really reopen: a valid prior result does not permit
        # altered comparison bytes, a resealed count gap or unaccounted items.
        invariant_path = os.path.join(root, "anyonwiki", "mappings/window-0-0.json")
        with open(invariant_path, "ab") as stream:
            stream.write(b" ")
        _must_fail(query)
        write_inputs()
        original = open(paths[0], "rb").read()
        document = json.loads(original)
        document["body"]["enumeration"]["source_record_count"] += 1
        _write_json(paths[0], SOURCE._seal(SOURCE.UNIVERSE_SCHEMA, document["body"]))
        _must_fail(query)
        write_inputs()
        bodies[0]["enumeration"]["entire_pinned_snapshot"] = False
        _must_fail(lambda: (write_inputs(), query()))


def main():
    registry = json.load(open(
        os.path.join(REPO, "sources", "manifest.json"), encoding="utf-8"))
    rank_window_controls(registry)
    with tempfile.TemporaryDirectory() as root:
        body = _body(root, registry)
        universe = SOURCE.seal_source_universe(
            body, artifact_root=root, source_registry=registry)
        checked, comparisons = SOURCE.validate_source_universe(
            universe, artifact_root=root, source_registry=registry)
        assert checked == universe
        assert set(comparisons) == {mapping["mapping_id"]
            for record in body["records"] for mapping in record["comparison_mappings"]
            if mapping["state"] == "AVAILABLE"}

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
