#!/usr/bin/env python3
"""Focused/adversarial checks for the source-blind A1 level-14 A0."""

from __future__ import annotations

import ast
import copy
import json
from pathlib import Path
import tempfile

import jsonschema

import canonical_identity as CI
import symmetry_a1_level14_performance_manifest as MANIFEST


def _rejected(document, label):
    try:
        MANIFEST.validate_document(document)
    except MANIFEST.A1Level14PerformanceManifestRejected:
        return
    raise AssertionError(label + " was accepted")


def _static_source_blindness():
    source = Path(MANIFEST.__file__).read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported = {
        alias.name.split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    } | {
        (node.module or "").split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom)
    }
    forbidden = {
        "external_record_union_selector",
        "source_universe_anyonwiki",
        "source_universe_ghy",
        "source_universe_kac",
        "three_database_category_reference_policy",
        "solver_verifier_three_database_reference_scope",
        "kb_ingest",
    }
    assert not imported.intersection(forbidden)
    for name in (
            "ANYONWIKI_DIR", "GANNONHOEHN_DIR", "KAC_ARCHIVE", "KAC_BIN",
            "KAC_SOURCE_CAPTURE", "KAC_VALIDATION_DERIVED", "KB_DIR"):
        assert name not in source


def _callpoint_one_faults():
    pairs = (
        ("_fusion_outputs", "_PRODUCTION_FUSION_OUTPUTS"),
        ("_copy_exact", "_PRODUCTION_COPY_EXACT"),
        ("_derive_key_counts", "_PRODUCTION_DERIVE_KEY_COUNTS"),
        ("_repo_file", "_PRODUCTION_REPO_FILE"),
        ("_file_binding", "_PRODUCTION_FILE_BINDING"),
        ("_body", "_PRODUCTION_BODY"),
        ("_manifest_id", "_PRODUCTION_MANIFEST_ID"),
        ("_schema_validator", "_PRODUCTION_SCHEMA_VALIDATOR"),
        ("_validate_document_core", "_PRODUCTION_VALIDATE_DOCUMENT_CORE"),
        ("_load_exact_json", "_PRODUCTION_LOAD_EXACT_JSON"),
    )
    for direct_name, alias_name in pairs:
        direct = getattr(MANIFEST, direct_name)
        alias = getattr(MANIFEST, alias_name)
        for names in ((direct_name,), (alias_name,), (direct_name, alias_name)):
            entered = []

            def forged(*_args, **_kwargs):
                entered.append(True)
                raise AssertionError("forged callpoint entered")

            try:
                for name in names:
                    setattr(MANIFEST, name, forged)
                try:
                    MANIFEST.load_manifest()
                except MANIFEST.A1Level14PerformanceManifestRejected:
                    pass
                else:
                    raise AssertionError(
                        direct_name + "/" + alias_name + " replacement accepted")
                assert entered == []
            finally:
                setattr(MANIFEST, direct_name, direct)
                setattr(MANIFEST, alias_name, alias)

    guard = MANIFEST._require_production_callpoints
    entered = []

    def forged_guard(*_args, **_kwargs):
        entered.append(True)

    try:
        MANIFEST._require_production_callpoints = forged_guard
        try:
            MANIFEST.main(["--check"])
        except MANIFEST.A1Level14PerformanceManifestRejected:
            pass
        else:
            raise AssertionError("forged public guard was accepted")
        assert entered == []
    finally:
        MANIFEST._require_production_callpoints = guard

    load = MANIFEST.load_manifest
    entered = []

    def forged_load(*_args, **_kwargs):
        entered.append(True)
        return MANIFEST.expected_document()

    try:
        MANIFEST.load_manifest = forged_load
        try:
            MANIFEST.main(["--check"])
        except MANIFEST.A1Level14PerformanceManifestRejected:
            pass
        else:
            raise AssertionError("forged CLI loader was accepted")
        assert entered == []
    finally:
        MANIFEST.load_manifest = load


def main():
    schema = CI.loads_exact_json(
        MANIFEST.SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    document = MANIFEST.load_manifest()
    assert document == MANIFEST.expected_document()
    body = document["body"]
    assert body["selection_contract"]["coordinate_lane"] == \
        "symmetry_coordinates"
    assert body["selection_contract"]["parameter_points"] == [{"level": 14}]
    assert body["exact_denominator"] == {
        "level": 14,
        "categorical_rank": 15,
        "label_count": 15,
        "fusion_multiplicity": 1,
        "primitive_root_order": 128,
        "qfactorial_index_max": 29,
        "fusion_nonzero_row_count": 680,
        "all_nonunit_f_key_count": 94836,
        "all_nonunit_r_key_count": 651,
        "counts_derived_from_complete_channel_enumeration": True,
        "ambient_six_dimensional_scan_used": False,
        "subset_or_key_cap_applied": False,
        "resource_stop_changes_denominator": False,
    }
    assert MANIFEST._derive_key_counts(14) == {
        "fusion_nonzero_row_count": 680,
        "all_nonunit_f_key_count": 94836,
        "all_nonunit_r_key_count": 651,
    }
    assert all(value is False for value in body["authority_boundaries"].values())
    assert body["future_execution_contract"] == {
        "explicit_opt_in_required": True,
        "fresh_external_output_required": True,
        "clean_exact_commit_required": True,
        "source_blind_environment_required": True,
        "primary_full_materialization_count": 1,
        "independent_full_formula_reconstruction_count": 1,
        "general_pentagon_and_both_hexagons_required": True,
        "complete_key_order_and_bytes_required": True,
        "atomic_result_publication_required": True,
        "failure_or_resource_stop_disposition": "INCOMPLETE_OPERATIONAL",
        "partial_artifact_scientific_authority": False,
        "external_comparison_before_internal_freeze_permitted": False,
    }
    _static_source_blindness()
    _callpoint_one_faults()

    mutations = []
    wrong = copy.deepcopy(document)
    wrong["body"]["selection_contract"]["parameter_points"] = [{"level": 13}]
    mutations.append((wrong, "wrong level"))
    wrong = copy.deepcopy(document)
    wrong["body"]["exact_denominator"]["all_nonunit_f_key_count"] -= 1
    mutations.append((wrong, "truncated F denominator"))
    wrong = copy.deepcopy(document)
    wrong["body"]["exact_denominator"]["all_nonunit_r_key_count"] = True
    mutations.append((wrong, "bool-as-int R count"))
    wrong = copy.deepcopy(document)
    wrong["body"]["selection_contract"][
        "external_database_used_for_selection"] = True
    mutations.append((wrong, "external answer selection"))
    wrong = copy.deepcopy(document)
    wrong["body"]["selection_contract"]["prior_product_used_for_selection"] = True
    mutations.append((wrong, "prior product selection"))
    wrong = copy.deepcopy(document)
    wrong["body"]["future_execution_contract"][
        "external_comparison_before_internal_freeze_permitted"] = True
    mutations.append((wrong, "pre-freeze external comparison"))
    wrong = copy.deepcopy(document)
    wrong["body"]["authority_boundaries"]["category_identity_authority"] = True
    mutations.append((wrong, "category authority"))
    wrong = copy.deepcopy(document)
    wrong["body"]["implementation_bindings"][0]["sha256"] = "0" * 64
    mutations.append((wrong, "implementation drift"))
    for wrong, label in mutations:
        wrong["manifest_id"] = MANIFEST._manifest_id(wrong["body"])
        _rejected(wrong, label)

    with tempfile.TemporaryDirectory() as temporary:
        path = Path(temporary, "manifest.json")
        path.write_text(json.dumps(document), encoding="utf-8")
        try:
            MANIFEST.load_manifest(path)
        except MANIFEST.A1Level14PerformanceManifestRejected:
            pass
        else:
            raise AssertionError("noncanonical manifest bytes were accepted")

    print(
        "symmetry_a1_level14_performance_manifest_test=PASS "
        "level=14 rank=15 N=680 F=94836 R=651 "
        "source_blind=true real_construction=not_run authorities=false")


if __name__ == "__main__":
    main()
