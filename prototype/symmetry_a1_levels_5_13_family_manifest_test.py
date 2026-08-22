#!/usr/bin/env python3
"""Focused/adversarial checks for the source-blind A1 levels-5-13 A0."""

from __future__ import annotations

import ast
import copy
import json
from pathlib import Path
import tempfile

import jsonschema

import canonical_identity as CI
import symmetry_a1_levels_5_13_family_manifest as MANIFEST


EXPECTED_ROWS = (
    (5, 56, 633, 45),
    (6, 84, 1448, 71),
    (7, 120, 2975, 105),
    (8, 165, 5636, 148),
    (9, 220, 10017, 201),
    (10, 286, 16906, 265),
    (11, 364, 27335, 341),
    (12, 455, 42626, 430),
    (13, 560, 64441, 533),
)


def _rejected(document, label):
    try:
        MANIFEST.validate_document(document)
    except MANIFEST.A1Levels5Through13FamilyManifestRejected:
        return
    raise AssertionError(label + " was accepted")


def _allowed(level, left, right, target):
    return (
        0 <= left <= level and 0 <= right <= level and
        0 <= target <= level and
        abs(left - right) <= target <=
            min(left + right, 2 * level - left - right) and
        (target - abs(left - right)) % 2 == 0)


def _independent_key_sets(level):
    n_keys = {
        (a, b, c)
        for a in range(level + 1)
        for b in range(level + 1)
        for c in range(level + 1)
        if _allowed(level, a, b, c)
    }
    r_keys = {
        (a, b, c)
        for a in range(1, level + 1)
        for b in range(1, level + 1)
        for c in range(level + 1)
        if _allowed(level, a, b, c)
    }
    f_keys = {
        (a, b, c, d, e, f)
        for a in range(1, level + 1)
        for b in range(1, level + 1)
        for c in range(1, level + 1)
        for e in range(level + 1)
        if _allowed(level, a, b, e)
        for f in range(level + 1)
        if _allowed(level, b, c, f)
        for d in range(level + 1)
        if _allowed(level, e, c, d) and _allowed(level, a, f, d)
    }
    return n_keys, f_keys, r_keys


def _static_source_blindness_and_interface():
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
    assert not imported.intersection({
        "external_record_union_selector",
        "source_universe_anyonwiki",
        "source_universe_ghy",
        "source_universe_kac",
        "three_database_category_reference_policy",
        "solver_verifier_three_database_reference_scope",
        "kb_ingest",
        "symmetry_a1_s1_campaign",
        "symmetry_a1_level14_performance_manifest",
    })
    assert "os.environ" not in source
    assert "subprocess" not in imported
    assert "scientific-ref:Bonderson_SU2k_q6j_FR@caltech_thesis_2007" in source

    generator = (MANIFEST.REPO /
                 "prototype/jl/src/A1WZW.jl").read_text(encoding="utf-8")
    materializer = (MANIFEST.REPO /
                    "prototype/jl/symmetry_a1_s1_generate.jl").read_text(
                        encoding="utf-8")
    replay = (MANIFEST.REPO /
              "prototype/jl/symmetry_a1_s1_replay.jl").read_text(
                  encoding="utf-8")
    assert "for a in 1:k, b in 1:k, c in 1:k" in generator
    assert "for e in outputs[(a, b)], d in outputs[(e, c)], f in outputs[(b, c)]" in generator
    assert "admissible(a, f, d) || continue" in generator
    assert "for a in 1:k, b in 1:k, c in outputs[(a, b)]" in generator
    assert '"required_all_nonunit_F_key_count" => length(spec["F"])' in materializer
    assert '"required_all_nonunit_R_key_count" => length(spec["R"])' in materializer
    assert "shared_targets = intersect(outputs[(e, c)], outputs[(a, f)])" in replay
    assert "f_actual == expected.f_values" in replay
    assert "r_actual == expected.r_values" in replay


def _callpoint_one_faults():
    pairs = (
        ("_sha256", "_PRODUCTION_SHA256"),
        ("_copy_exact", "_PRODUCTION_COPY_EXACT"),
        ("_manifest_id", "_PRODUCTION_MANIFEST_ID"),
        ("_repo_file", "_PRODUCTION_REPO_FILE"),
        ("_file_binding", "_PRODUCTION_FILE_BINDING"),
        ("_fusion_outputs", "_PRODUCTION_FUSION_OUTPUTS"),
        ("_derive_key_counts", "_PRODUCTION_DERIVE_KEY_COUNTS"),
        ("_member_denominator", "_PRODUCTION_MEMBER_DENOMINATOR"),
        ("_derive_denominators", "_PRODUCTION_DERIVE_DENOMINATORS"),
        ("_body", "_PRODUCTION_BODY"),
        ("_schema_validator", "_PRODUCTION_SCHEMA_VALIDATOR"),
        ("_validate_document_core", "_PRODUCTION_VALIDATE_DOCUMENT_CORE"),
        ("_load_exact_json", "_PRODUCTION_LOAD_EXACT_JSON"),
        ("CI.loads_exact_json", "_PRODUCTION_CI_LOADS"),
        ("CI.canonical_json", "_PRODUCTION_CI_CANONICAL_JSON"),
        ("CI.canonical_bytes", "_PRODUCTION_CI_CANONICAL_BYTES"),
        ("jsonschema.Draft202012Validator", "_PRODUCTION_JSONSCHEMA_VALIDATOR"),
    )

    def owner_and_name(qualified):
        if "." not in qualified:
            return MANIFEST, qualified
        owner_name, name = qualified.split(".", 1)
        return getattr(MANIFEST, owner_name), name

    for direct_qualified, alias_name in pairs:
        owner, direct_name = owner_and_name(direct_qualified)
        direct = getattr(owner, direct_name)
        alias = getattr(MANIFEST, alias_name)
        for replace_direct, replace_alias in (
                (True, False), (False, True), (True, True)):
            entered = []

            def forged(*_args, **_kwargs):
                entered.append(True)
                raise AssertionError("forged A1 A0 callpoint entered")

            try:
                if replace_direct:
                    setattr(owner, direct_name, forged)
                if replace_alias:
                    setattr(MANIFEST, alias_name, forged)
                try:
                    MANIFEST.load_manifest()
                except MANIFEST.A1Levels5Through13FamilyManifestRejected:
                    pass
                else:
                    raise AssertionError(
                        direct_qualified + "/" + alias_name +
                        " replacement was accepted")
                assert entered == []
            finally:
                setattr(owner, direct_name, direct)
                setattr(MANIFEST, alias_name, alias)

    path_pairs = (
        ("REPO", "_PRODUCTION_REPOSITORY"),
        ("MANIFEST_PATH", "_PRODUCTION_MANIFEST_PATH"),
        ("SCHEMA_PATH", "_PRODUCTION_SCHEMA_PATH"),
    )
    for direct_name, alias_name in path_pairs:
        direct = getattr(MANIFEST, direct_name)
        alias = getattr(MANIFEST, alias_name)
        forged = MANIFEST.REPO / "forged"
        for names in ((direct_name,), (alias_name,), (direct_name, alias_name)):
            try:
                for name in names:
                    setattr(MANIFEST, name, forged)
                try:
                    MANIFEST.load_manifest()
                except MANIFEST.A1Levels5Through13FamilyManifestRejected:
                    pass
                else:
                    raise AssertionError("forged frozen path was accepted")
            finally:
                setattr(MANIFEST, direct_name, direct)
                setattr(MANIFEST, alias_name, alias)

    constant_pairs = (
        ("SCHEMA", "_PRODUCTION_SCHEMA_NAME", "forged"),
        ("MANIFEST_VERSION", "_PRODUCTION_MANIFEST_VERSION", "forged"),
        ("MANIFEST_PREFIX", "_PRODUCTION_MANIFEST_PREFIX", "forged:"),
        ("LEVELS", "_PRODUCTION_LEVELS", (5,)),
        ("AUTHORITY", "_PRODUCTION_AUTHORITY", "forged"),
        ("_EXPECTED_COUNT_ROWS", "_PRODUCTION_EXPECTED_COUNT_ROWS", ()),
        ("_EXPECTED_TOTAL_ROW", "_PRODUCTION_EXPECTED_TOTAL_ROW", ()),
        ("_IMPLEMENTATION_FILES", "_PRODUCTION_IMPLEMENTATION_FILES", ()),
        ("_FALSE_AUTHORITIES", "_PRODUCTION_FALSE_AUTHORITIES", ()),
    )
    for direct_name, alias_name, forged in constant_pairs:
        direct = getattr(MANIFEST, direct_name)
        alias = getattr(MANIFEST, alias_name)
        for names in ((direct_name,), (alias_name,), (direct_name, alias_name)):
            try:
                for name in names:
                    setattr(MANIFEST, name, forged)
                try:
                    MANIFEST.load_manifest()
                except MANIFEST.A1Levels5Through13FamilyManifestRejected:
                    pass
                else:
                    raise AssertionError("forged frozen constant was accepted")
            finally:
                setattr(MANIFEST, direct_name, direct)
                setattr(MANIFEST, alias_name, alias)

    guard = MANIFEST._PUBLIC_GUARD
    production_guard = MANIFEST._PRODUCTION_PUBLIC_GUARD
    entered = []

    def forged_guard(*_args, **_kwargs):
        entered.append(True)

    try:
        MANIFEST._PUBLIC_GUARD = forged_guard
        MANIFEST._PRODUCTION_PUBLIC_GUARD = forged_guard
        try:
            MANIFEST.load_manifest()
        except MANIFEST.A1Levels5Through13FamilyManifestRejected:
            pass
        else:
            raise AssertionError("dual forged public guard was accepted")
        assert entered == []
    finally:
        MANIFEST._PUBLIC_GUARD = guard
        MANIFEST._PRODUCTION_PUBLIC_GUARD = production_guard

    load = MANIFEST.load_manifest
    production_load = MANIFEST._PRODUCTION_LOAD_MANIFEST
    entered = []

    def forged_load(*_args, **_kwargs):
        entered.append(True)
        return {}

    try:
        MANIFEST.load_manifest = forged_load
        MANIFEST._PRODUCTION_LOAD_MANIFEST = forged_load
        try:
            MANIFEST.main(["--check"])
        except MANIFEST.A1Levels5Through13FamilyManifestRejected:
            pass
        else:
            raise AssertionError("forged public CLI loader was accepted")
        assert entered == []
    finally:
        MANIFEST.load_manifest = load
        MANIFEST._PRODUCTION_LOAD_MANIFEST = production_load


def _mutations_reject(document):
    mutations = []
    wrong = copy.deepcopy(document)
    wrong["body"]["selection_contract"]["parameter_points"].pop()
    mutations.append((wrong, "missing family point"))
    wrong = copy.deepcopy(document)
    wrong["body"]["selection_contract"]["parameter_points"][0], \
        wrong["body"]["selection_contract"]["parameter_points"][1] = \
        wrong["body"]["selection_contract"]["parameter_points"][1], \
        wrong["body"]["selection_contract"]["parameter_points"][0]
    mutations.append((wrong, "reordered family points"))
    wrong = copy.deepcopy(document)
    wrong["body"]["exact_denominators"][4]["all_nonunit_f_key_count"] -= 1
    mutations.append((wrong, "truncated F denominator"))
    wrong = copy.deepcopy(document)
    wrong["body"]["exact_denominators"][8]["all_nonunit_r_key_count"] = True
    mutations.append((wrong, "bool-as-int R denominator"))
    wrong = copy.deepcopy(document)
    wrong["body"]["family_aggregate"]["fusion_nonzero_row_count"] -= 1
    mutations.append((wrong, "wrong aggregate"))
    wrong = copy.deepcopy(document)
    wrong["body"]["selection_contract"][
        "external_database_used_for_selection"] = True
    mutations.append((wrong, "external selection"))
    wrong = copy.deepcopy(document)
    wrong["body"]["selection_contract"][
        "historical_solver_outcome_used_for_selection"] = True
    mutations.append((wrong, "historical outcome selection"))
    wrong = copy.deepcopy(document)
    wrong["body"]["selection_contract"][
        "literature_used_for_parameter_selection"] = True
    mutations.append((wrong, "literature parameter selection"))
    wrong = copy.deepcopy(document)
    wrong["body"]["selection_contract"]["model_output_used_for_selection"] = True
    mutations.append((wrong, "model parameter selection"))
    wrong = copy.deepcopy(document)
    wrong["body"]["artifact_role"]["released_family_manifest"] = True
    mutations.append((wrong, "self-release"))
    wrong = copy.deepcopy(document)
    wrong["body"]["execution_status"]["julia_constructor_run"] = True
    mutations.append((wrong, "invented Julia execution"))
    wrong = copy.deepcopy(document)
    wrong["body"]["future_execution_contract"][
        "every_listed_member_required"] = False
    mutations.append((wrong, "partial future family"))
    wrong = copy.deepcopy(document)
    wrong["body"]["authority_boundaries"]["category_identity_authority"] = True
    mutations.append((wrong, "category authority"))
    wrong = copy.deepcopy(document)
    wrong["body"]["implementation_bindings"][0]["sha256"] = "0" * 64
    mutations.append((wrong, "implementation drift"))
    wrong = copy.deepcopy(document)
    wrong["body"]["count_derivation_contract"][
        "every_allowed_compact_key_counted_exactly_once"] = False
    mutations.append((wrong, "incomplete key derivation"))
    wrong = copy.deepcopy(document)
    wrong["body"]["unexpected"] = None
    mutations.append((wrong, "unknown field"))
    for wrong, label in mutations:
        wrong["manifest_id"] = MANIFEST._manifest_id(wrong["body"])
        _rejected(wrong, label)


def main():
    schema = CI.loads_exact_json(
        MANIFEST.SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    document = MANIFEST.load_manifest()
    assert document == MANIFEST.expected_document()
    body = document["body"]
    assert body["selection_contract"]["parameter_points"] == [
        {"level": level} for level in range(5, 14)]
    observed_rows = tuple(
        (row["level"], row["fusion_nonzero_row_count"],
         row["all_nonunit_f_key_count"], row["all_nonunit_r_key_count"])
        for row in body["exact_denominators"])
    assert observed_rows == EXPECTED_ROWS
    assert body["family_aggregate"] == {
        "member_count": 9,
        "fusion_nonzero_row_count": 2310,
        "all_nonunit_f_key_count": 172017,
        "all_nonunit_r_key_count": 2139,
    }
    for level, expected_n, expected_f, expected_r in EXPECTED_ROWS:
        n_keys, f_keys, r_keys = _independent_key_sets(level)
        assert (len(n_keys), len(f_keys), len(r_keys)) == (
            expected_n, expected_f, expected_r)
        assert MANIFEST._derive_key_counts(level) == {
            "fusion_nonzero_row_count": expected_n,
            "all_nonunit_f_key_count": expected_f,
            "all_nonunit_r_key_count": expected_r,
        }
        assert expected_n == (level + 1) * (level + 2) * (level + 3) // 6
        assert expected_r == expected_n - (2 * level + 1)
    assert all(value is False for value in body["execution_status"].values())
    assert all(value is False for value in body["authority_boundaries"].values())
    assert body["artifact_role"] == {
        "a0_parameter_and_denominator_freeze_only": True,
        "construction_result": False,
        "local_validity_result": False,
        "family_coverage_result": False,
        "released_family_manifest": False,
    }
    assert [row["relative_path"] for row in body["implementation_bindings"]] == [
        "prototype/symmetry_a1_s1.py",
        "prototype/jl/src/A1WZW.jl",
        "prototype/jl/symmetry_a1_s1_generate.jl",
        "prototype/jl/symmetry_a1_s1_replay.jl",
    ]

    _static_source_blindness_and_interface()
    _callpoint_one_faults()
    _mutations_reject(document)

    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        noncanonical = root / "noncanonical.json"
        noncanonical.write_text(json.dumps(document), encoding="utf-8")
        try:
            MANIFEST.load_manifest(noncanonical)
        except MANIFEST.A1Levels5Through13FamilyManifestRejected:
            pass
        else:
            raise AssertionError("noncanonical manifest bytes were accepted")
        duplicate = root / "duplicate.json"
        duplicate.write_text('{"x":1,"x":2}\n', encoding="utf-8")
        try:
            MANIFEST.load_manifest(duplicate)
        except MANIFEST.A1Levels5Through13FamilyManifestRejected:
            pass
        else:
            raise AssertionError("duplicate JSON key was accepted")
        symlink = root / "manifest-link.json"
        symlink.symlink_to(MANIFEST.MANIFEST_PATH)
        try:
            MANIFEST.load_manifest(symlink)
        except MANIFEST.A1Levels5Through13FamilyManifestRejected:
            pass
        else:
            raise AssertionError("symlink manifest was accepted")

    print(
        "symmetry_a1_levels_5_13_family_manifest_test=PASS "
        "levels=5-13 members=9 N=2310 F=172017 R=2139 "
        "source_blind=true python_constructor=not_run julia=not_run "
        "external_data=false authorities=false")


if __name__ == "__main__":
    main()
