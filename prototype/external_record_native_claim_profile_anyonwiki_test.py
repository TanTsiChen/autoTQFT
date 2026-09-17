"""Focused adversarial tests for the AnyonWiki native-claim lane."""

import hashlib
import json
import os
import subprocess
import tempfile
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
import external_record_native_claim_profile as NATIVE
import external_record_native_claim_profile_anyonwiki as PRIMARY
import external_record_native_claim_profile_anyonwiki_independent as REPLAY
import source_universe_anyonwiki as ANYONWIKI
import source_universe_anyonwiki_test as FIXTURE


RING = "FR_1_1_0_1"
CATEGORY = "1_1_1"
RING_ID = "anyonwiki:based-ring:%s" % RING
CATEGORY_ID = "anyonwiki:listed-categorification:%s:%s" % (
    RING, CATEGORY)
MODULAR_ID = "anyonwiki:modular-data:%s:block-1:row-1" % RING
AGGREGATE_ID = "anyonwiki:aggregate-categorification:%s:%s" % (
    RING, CATEGORY)
AGGREGATE_NO_R_ID = "anyonwiki:aggregate-categorification:%s:2_0_1" % RING


def _commit(root, message, body=None):
    subprocess.run(["git", "-C", root, "add", "."], check=True)
    arguments = [
        "git", "-C", root,
        "-c", "user.name=Fixture",
        "-c", "user.email=fixture@example.invalid",
        "commit", "-q", "-m", message,
    ]
    if body is not None:
        arguments.extend(["-m", body])
    subprocess.run(
        arguments, check=True)


def _git(root, *arguments):
    return subprocess.check_output(["git", "-C", root, *arguments])


def _git_oid(root, expression="HEAD"):
    return _git(root, "rev-parse", expression).decode("ascii").strip()


def _identity(raw, oid):
    return {
        "oid": oid,
        "byte_count": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def _transition_binding(root, role, commit_oid, transformation):
    path = "pages/Lists/losmffr.md"
    parent_oid = _git_oid(root, commit_oid + "^")
    commit_raw = _git(root, "cat-file", "commit", commit_oid)
    before_oid = _git_oid(root, parent_oid + ":" + path)
    after_oid = _git_oid(root, commit_oid + ":" + path)
    before = _git(root, "cat-file", "blob", before_oid)
    after = _git(root, "cat-file", "blob", after_oid)
    diff = _git(
        root, "-c", "core.abbrev=40", "-c", "color.ui=false", "diff",
        "--no-ext-diff", "--no-textconv", "--binary", "--full-index",
        "--no-renames", parent_oid, commit_oid, "--", path)
    message = commit_raw.split(b"\n\n", 1)[1][:-1].decode("utf-8")
    return {
        "role": role,
        "commit_oid": commit_oid,
        "parent_oid": parent_oid,
        "commit_object": _identity(commit_raw, commit_oid),
        "commit_message": message,
        "before_blob": _identity(before, before_oid),
        "after_blob": _identity(after, after_oid),
        "diff": {
            "byte_count": len(diff),
            "sha256": hashlib.sha256(diff).hexdigest(),
        },
        "only_changed_path": True,
        "current_source_ancestor_required": True,
        "transformation": transformation,
    }


def _history_fixture(root):
    """Create analogous, non-linear official-history evidence hermetically."""
    path = os.path.join(root, "pages", "Lists", "losmffr.md")
    boolean_tokens = ["True", "False", "True", "?", "False"]
    FIXTURE._write(
        path,
        "| Name | Rank | FPdim | FC | PFC | UFC | BFC | MFC |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
        "| [ring]({%% link pages/FRPages/%s.md %%}) | 1 | 1 | %s |\n" % (
            RING, " | ".join(boolean_tokens)))
    _commit(root, "Boolean status baseline")
    baseline_oid = _git_oid(root)

    before = open(path, "rb").read()
    after = before.replace(b" | ? | ", b" | False | ")
    assert after != before
    FIXTURE._write(path, after)
    _commit(
        root, "Set BFC for Pseudo SO(5)_2 to False",
        "This has been checked using Mathematica.")
    explicit_oid = _git_oid(root)
    explicit_change = {
        "kind": "single_ring_status_cell_replacement",
        "target_row_marker": "pages/FRPages/%s.md" % RING,
        "column": "BFC",
        "before_token": "?",
        "after_token": "False",
        "other_lines_byte_identical": True,
        "other_target_cells_byte_identical": True,
        "token_counts_before": [
            {"token": token, "count": before.count(token.encode("utf-8"))}
            for token in ("True", "False", "?")],
        "token_counts_after": [
            {"token": token, "count": after.count(token.encode("utf-8"))}
            for token in ("True", "False", "?")],
    }

    subprocess.run(
        ["git", "-C", root, "switch", "-q", "-c", "token-lineage",
         baseline_oid], check=True)
    before = open(path, "rb").read()
    after = before.replace(b"True", "✓".encode("utf-8")).replace(
        b"False", "✗".encode("utf-8"))
    FIXTURE._write(path, after)
    _commit(root, "Replaced True|False")
    symbols_oid = _git_oid(root)
    symbols_change = {
        "kind": "whole_blob_token_substitution",
        "whole_blob_exact_after_required": True,
        "replacements": [
            {"before": "True", "after": "✓", "count": before.count(b"True")},
            {"before": "False", "after": "✗", "count": before.count(b"False")},
        ],
    }

    before = open(path, "rb").read()
    after = before.replace("✓".encode("utf-8"), b"T").replace(
        "✗".encode("utf-8"), b"F")
    FIXTURE._write(path, after)
    _commit(root, "Update losmffr.md")
    current_tokens_oid = _git_oid(root)
    current_change = {
        "kind": "whole_blob_token_substitution",
        "whole_blob_exact_after_required": True,
        "replacements": [
            {"before": "✓", "after": "T", "count": before.count("✓".encode("utf-8"))},
            {"before": "✗", "after": "F", "count": before.count("✗".encode("utf-8"))},
        ],
    }

    subprocess.run(
        ["git", "-C", root,
         "-c", "user.name=Fixture",
         "-c", "user.email=fixture@example.invalid",
         "merge", "-q", "-s", "ours", "-m",
         "Merge explicit Boolean evidence", explicit_oid], check=True)
    return {
        "authority": (
            "source_token_semantics_only_no_nonexistence_theorem_authority_"
            "no_source_correctness_authority"),
        "path": "pages/Lists/losmffr.md",
        "diff_protocol": (
            "git-diff-no-ext-no-textconv-binary-full-index-no-renames@v1"),
        "transitions": [
            _transition_binding(
                root, "explicit_false_assignment", explicit_oid,
                explicit_change),
            _transition_binding(
                root, "true_false_to_symbols", symbols_oid,
                symbols_change),
            _transition_binding(
                root, "symbols_to_current_t_f", current_tokens_oid,
                current_change),
        ],
        "required_transition_ancestry": [{
            "ancestor_role": "true_false_to_symbols",
            "descendant_role": "symbols_to_current_t_f",
        }],
    }


def _icon(name):
    return (
        '{::nomarkdown} <img src="/images/%s.png" '
        'style="width:auto;height:40px;"> {:/}' % name)


def _semantic_pages(root, *, ring_tokens=None, category_cells=None):
    if ring_tokens is None:
        ring_tokens = ["T", "F", "", "T", "F"]
    if category_cells is None:
        category_cells = [
            _icon("Braided"), "", _icon("Spherical"), "",
            _icon("Modular")]
    FIXTURE._write(
        os.path.join(root, "pages", "Lists", "losmffr.md"),
        "Here categorifiability is over the complex field. T means that at "
        "least one category with the respective structure exists; columns "
        "are independent and may have disjoint witnesses.\n\n"
        "| Name | Rank | FPdim | FC | PFC | UFC | BFC | MFC |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
        "| [ring \\| escaped]({%% link pages/FRPages/%s.md %%}) | 1 | 1 | "
        "%s |\n" % (RING, " | ".join(ring_tokens)))
    FIXTURE._write(
        os.path.join(root, "pages", "Lists", "losmffc.md"),
        "All numeric solutions of the pentagon and hexagon equations for all "
        "multiplicity free fusion categories up to and including rank 7 are "
        "available here. The numeric solutions are organized as follows. "
        "For each fusion ring there is a folder corresponding to one of its "
        "categories where files can be found for the pentagon, hexagon, and "
        "pivotal structures. The pentsol files contain rows of tab-separated "
        "numbers of which the first 6 correspond to the object labels and "
        "the last two to the real and imaginary parts of the corresponding "
        "F-symbol. A similar convention is used for the solutions to the "
        "hexagon and pivotal equations.\n\n"
        "* [Numeric solutions]({%% link data/NumericCategories.zip%%})\n\n"
        "| Name | Ring | Rank | FPdim | data | braided | unitary | "
        "spherical | ribbon | modular |\n"
        "| category \\| escaped | ring | 1 | 1 | "
        "[data]({%% link data/NumericCategories/%s/data_%s.zip %%}) | "
        "%s |\n" % (RING, CATEGORY, " | ".join(category_cells)))
    FIXTURE._write(
        os.path.join(root, "pages", "Concepts", "S-Matrix.md"),
        "The existence of an S-matrix for a fusion ring does not guarantee "
        "that the ring is categorifiable into a modular fusion category. "
        "This does not imply that all S-matrices are category modular data.\n")


def _semantic_profile(root, path, history):
    document = json.load(open(
        PRIMARY.DEFAULT_SEMANTIC_PROFILE_PATH, encoding="utf-8"))
    document["source_commit_oid"] = subprocess.check_output(
        ["git", "-C", root, "rev-parse", "HEAD"], text=True).strip()
    document["ring_status_history_evidence"] = history
    for role, binding in document["source_documents"].items():
        raw = open(
            os.path.join(root, *binding["path"].split("/")), "rb").read()
        binding["byte_count"] = len(raw)
        binding["sha256"] = hashlib.sha256(raw).hexdigest()
    FIXTURE._save(path, document)


def _environment(base, *, ring_tokens=None, category_cells=None):
    root = os.path.join(base, "source")
    os.makedirs(root)
    FIXTURE._fixture(root)
    history = _history_fixture(root)
    _semantic_pages(
        root, ring_tokens=ring_tokens, category_cells=category_cells)
    _commit(root, "source semantics fixture")
    semantic_path = os.path.join(base, "semantic.json")
    _semantic_profile(root, semantic_path, history)
    registry = FIXTURE._registry(root)
    artifact_root = os.path.join(base, "artifacts")
    os.makedirs(artifact_root)
    universe = ANYONWIKI.generate(root, artifact_root, registry)
    return root, semantic_path, registry, artifact_root, universe


def _must_fail(action):
    try:
        action()
    except (KeyError, OSError, TypeError, ValueError):
        return
    raise AssertionError("invalid AnyonWiki native-claim projection was accepted")


def _must_raise(exception_type, action):
    try:
        action()
    except exception_type:
        return
    raise AssertionError(
        "AnyonWiki native-claim projection raised no expected exception")


def _payload(candidate, item):
    reference = item["assertion"]["assertion_payload"]
    return CI.loads_exact_json(
        candidate.artifact_bytes(reference["artifact_id"]).decode("utf-8"))


def _raw_bytes(candidate, field):
    reference = field["raw_field_artifact"]
    return candidate.artifact_bytes(reference["artifact_id"])


def _independent(candidate, universe, root, artifact_root, registry, semantic):
    return REPLAY.replay(
        candidate.profile_raw, candidate.artifact_closure(),
        universe=universe, root=root, artifact_root=artifact_root,
        source_registry=registry, semantic_profile_path=semantic)


def _profile_from_subset(profile, raw_fields, items, *, bindings=None):
    body = profile["body"]
    if bindings is None:
        bindings = body["bindings"]
    return NATIVE.build_profile(
        source_occurrence=body["source_occurrence"],
        bindings=bindings, raw_fields=raw_fields, items=items,
        adapter_declared_native_item_keys=sorted(
            item["native_item_key"] for item in items),
        adapter_declared_raw_field_occurrence_keys=sorted(
            field["source_field_occurrence_key"] for field in raw_fields),
        adapter_declared_source_field_occurrence_keys=sorted({
            key for item in items
            for key in item["source_field_occurrence_keys"]}))


def _closure_for(profile, available):
    return {
        reference["artifact_id"]: available[reference["artifact_id"]]
        for reference in NATIVE._artifact_references(profile)
    }


def _rebind_profile(profile, bindings):
    """Rebuild every binding-derived ID around adversarial binding bytes."""
    body = profile["body"]
    occurrence = body["source_occurrence"]
    raw_fields = []
    raw_id_map = {}
    for prior in body["raw_fields"]:
        rebuilt = NATIVE.build_raw_field(
            occurrence, bindings, prior["source_field_occurrence_key"],
            prior["raw_item_id"], prior["field_locator"],
            prior["raw_field_artifact"])
        raw_fields.append(rebuilt)
        raw_id_map[prior["raw_field_id"]] = rebuilt["raw_field_id"]
    items = []
    for prior in body["items"]:
        raw_ids = [raw_id_map[value] for value in prior["raw_field_ids"]]
        if prior["item_kind"] == "SCIENTIFIC_ASSERTION":
            assertion = prior["assertion"]
            items.append(NATIVE.build_assertion_item(
                occurrence, bindings, prior["native_item_key"],
                prior["source_field_occurrence_keys"], raw_ids,
                assertion_profile=assertion["assertion_profile"],
                assertion_payload=assertion["assertion_payload"],
                subject_level=assertion["subject"]["subject_level"],
                source_subject_key=assertion["subject"]["source_subject_key"],
                epistemic_qualifier=assertion["epistemic_qualifier"],
                conventions=assertion["conventions"], units=assertion["units"],
                coordinate_ordering=assertion["coordinate_ordering"],
                comparison_mode=assertion["comparison_mode"]))
        else:
            non_assertion = prior["non_assertion"]
            items.append(NATIVE.build_non_assertion_item(
                occurrence, bindings, prior["native_item_key"],
                prior["item_kind"], prior["source_field_occurrence_keys"],
                raw_ids, detail_profile=non_assertion["detail_profile"],
                evidence_artifacts=non_assertion["evidence_artifacts"]))
    return _profile_from_subset(
        profile, raw_fields, items, bindings=bindings)


def _replace_raw_field(candidate, field_key, replacement):
    """Build a generically exact one-field forgery for replay controls."""
    profile = candidate.profile
    body = profile["body"]
    prior = next(
        row for row in body["raw_fields"]
        if row["source_field_occurrence_key"] == field_key)
    reference = NATIVE.artifact_reference(
        prior["raw_field_artifact"]["artifact_schema"], replacement,
        media_type=prior["raw_field_artifact"]["media_type"])
    rebuilt = NATIVE.build_raw_field(
        body["source_occurrence"], body["bindings"], field_key,
        prior["raw_item_id"], prior["field_locator"], reference)
    raw_fields = [
        rebuilt if row["raw_field_id"] == prior["raw_field_id"] else row
        for row in body["raw_fields"]]
    items = []
    for item in body["items"]:
        if prior["raw_field_id"] not in item["raw_field_ids"]:
            items.append(item)
            continue
        raw_ids = [
            rebuilt["raw_field_id"]
            if value == prior["raw_field_id"] else value
            for value in item["raw_field_ids"]]
        if item["item_kind"] == "SCIENTIFIC_ASSERTION":
            assertion = item["assertion"]
            items.append(NATIVE.build_assertion_item(
                body["source_occurrence"], body["bindings"],
                item["native_item_key"],
                item["source_field_occurrence_keys"], raw_ids,
                assertion_profile=assertion["assertion_profile"],
                assertion_payload=assertion["assertion_payload"],
                subject_level=assertion["subject"]["subject_level"],
                source_subject_key=assertion["subject"][
                    "source_subject_key"],
                epistemic_qualifier=assertion["epistemic_qualifier"],
                conventions=assertion["conventions"],
                units=assertion["units"],
                coordinate_ordering=assertion["coordinate_ordering"],
                comparison_mode=assertion["comparison_mode"]))
        else:
            non_assertion = item["non_assertion"]
            items.append(NATIVE.build_non_assertion_item(
                body["source_occurrence"], body["bindings"],
                item["native_item_key"], item["item_kind"],
                item["source_field_occurrence_keys"], raw_ids,
                detail_profile=non_assertion["detail_profile"],
                evidence_artifacts=non_assertion["evidence_artifacts"]))
    forged = _profile_from_subset(profile, raw_fields, items)
    available = candidate.artifact_closure()
    available[reference["artifact_id"]] = replacement
    closure = _closure_for(forged, available)
    NATIVE.validate_artifact_closure(forged, closure)
    return forged, closure


def main():
    with tempfile.TemporaryDirectory() as base:
        root, semantic, registry, artifact_root, universe = _environment(base)
        session = PRIMARY.AnyonWikiNativeClaimSession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry, semantic_profile_path=semantic)
        assert session.supported_record_ids() == (
            AGGREGATE_ID, AGGREGATE_NO_R_ID, RING_ID, CATEGORY_ID, MODULAR_ID)
        bulk = session.build_many([
            MODULAR_ID, RING_ID, CATEGORY_ID, AGGREGATE_ID,
            AGGREGATE_NO_R_ID])
        aggregate = bulk[AGGREGATE_ID]
        aggregate_no_r = bulk[AGGREGATE_NO_R_ID]
        ring = bulk[RING_ID]
        category = bulk[CATEGORY_ID]
        modular = bulk[MODULAR_ID]
        read_source = REPLAY._read
        def without_current_producer(path):
            if os.path.realpath(path) == os.path.realpath(PRIMARY.__file__):
                raise AssertionError("recorded replay opened today's producer")
            return read_source(path)
        with patch.object(REPLAY, "_read", side_effect=without_current_producer):
            replay_session = REPLAY.AnyonWikiNativeClaimReplaySession(
                universe, root=root, artifact_root=artifact_root,
                source_registry=registry, semantic_profile_path=semantic)

        standalone = PRIMARY.build_record_profile(
            universe, RING_ID, root=root, artifact_root=artifact_root,
            source_registry=registry, semantic_profile_path=semantic)
        assert standalone.profile_raw == ring.profile_raw
        assert standalone.artifact_closure() == ring.artifact_closure()

        ring_summary = _independent(
            ring, universe, root, artifact_root, registry, semantic)
        assert ring_summary["semantic_scope"] == (
            "ring_status_and_exact_fusion_tensor_detail_science_pending")
        assert ring_summary["assertion_item_count"] == 5
        assert ring_summary["non_assertion_item_count"] == 1
        assert ring_summary["raw_field_count"] == 5
        ring_items = {
            item["native_item_key"]: item
            for item in ring.profile["body"]["items"]}
        fusion_payload = _payload(
            ring, ring_items["based-ring:fusion-tensor"])
        assert fusion_payload == {
            "schema": PRIMARY.ASSERTION_PAYLOAD_SCHEMA,
            "claim_kind": "exact_integer_fusion_tensor",
            "based_ring_source_key": RING,
            "rank": 1,
            "labels": ["1"],
            "unit_label": "1",
            "coefficients": [["1", "1", "1", 1]],
            "zero_coefficients_implicit": True,
            "source_integer_tokens_exact": True,
            "based_ring_axioms_verified_by_this_source_projection": False,
            "detail_page_scientific_fields_complete": False,
        }
        fusion_assertion = ring_items[
            "based-ring:fusion-tensor"]["assertion"]
        assert fusion_assertion["comparison_mode"] == (
            "EXACT_EQUALITY_REQUIRED")
        assert fusion_assertion["coordinate_ordering"] == (
            NATIVE.explicit_profiles("DECLARED", [
                "anyonwiki-multtab-canonical-lexicographic@v1-candidate"]))

        forged_fusion_raw = CI.canonical_bytes({
            **fusion_payload,
            "coefficients": [["1", "1", "1", 2]],
        })
        forged_fusion_reference = NATIVE.artifact_reference(
            PRIMARY.ASSERTION_PAYLOAD_SCHEMA, forged_fusion_raw)
        prior_fusion_item = ring_items["based-ring:fusion-tensor"]
        forged_fusion_item = NATIVE.build_assertion_item(
            ring.profile["body"]["source_occurrence"],
            ring.profile["body"]["bindings"],
            prior_fusion_item["native_item_key"],
            prior_fusion_item["source_field_occurrence_keys"],
            prior_fusion_item["raw_field_ids"],
            assertion_profile=fusion_assertion["assertion_profile"],
            assertion_payload=forged_fusion_reference,
            subject_level=fusion_assertion["subject"]["subject_level"],
            source_subject_key=fusion_assertion["subject"][
                "source_subject_key"],
            epistemic_qualifier=fusion_assertion["epistemic_qualifier"],
            conventions=fusion_assertion["conventions"],
            units=fusion_assertion["units"],
            coordinate_ordering=fusion_assertion["coordinate_ordering"],
            comparison_mode=fusion_assertion["comparison_mode"])
        forged_fusion_profile = _profile_from_subset(
            ring.profile, ring.profile["body"]["raw_fields"], [
                forged_fusion_item
                if item["native_item_key"] == "based-ring:fusion-tensor"
                else item for item in ring.profile["body"]["items"]])
        forged_fusion_available = ring.artifact_closure()
        forged_fusion_available[forged_fusion_reference["artifact_id"]] = (
            forged_fusion_raw)
        forged_fusion_closure = _closure_for(
            forged_fusion_profile, forged_fusion_available)
        NATIVE.validate_artifact_closure(
            forged_fusion_profile, forged_fusion_closure)
        _must_fail(lambda: replay_session.replay(
            forged_fusion_profile, forged_fusion_closure))

        forged_multtab_profile, forged_multtab_closure = _replace_raw_field(
            ring, "based-ring/fusion-tensor", b"1,1,1,2\n")
        _must_fail(lambda: replay_session.replay(
            forged_multtab_profile, forged_multtab_closure))
        expected_tokens = {
            "ring-categorifiability-status:fc": "T",
            "ring-categorifiability-status:bfc": "T",
        }
        for key, token in expected_tokens.items():
            payload = _payload(ring, ring_items[key])
            assert payload["claim_kind"] == (
                "independent_structure_positive_existence_over_complex")
            assert payload["source_token"] == token
            assert payload["source_boolean"] is True
            assert payload["source_polarity"] == (
                "SOURCE_POSITIVE_EXISTENTIAL_AT_LEAST_ONE")
            assert payload["same_witness_as_other_columns_asserted"] is False
        for key in (
                "ring-categorifiability-status:pfc",
                "ring-categorifiability-status:mfc"):
            negative = ring_items[key]
            assert negative["item_kind"] == "SCIENTIFIC_ASSERTION"
            assert len(negative["raw_field_ids"]) == 1
            payload = _payload(ring, negative)
            assert payload["source_boolean"] is False
            assert payload["source_token"] == "F"
            assert payload["source_polarity"] == (
                "SOURCE_NEGATIVE_BOOLEAN_ASSERTION_NO_THEOREM_AUTHORITY")
            assert payload["source_correctness_authority_asserted"] is False
            assert payload["source_nonexistence_asserted"] is True
            assert payload["nonexistence_theorem_authority_asserted"] is False
            assert payload["same_witness_as_other_columns_asserted"] is False
            raw_field = next(
                field for field in ring.profile["body"]["raw_fields"]
                if field["raw_field_id"] == negative["raw_field_ids"][0])
            raw_reference = raw_field["raw_field_artifact"]
            assert ring.artifact_bytes(raw_reference["artifact_id"]) == b"F"
        blank = ring_items["ring-categorifiability-status:ufc"]
        assert blank["item_kind"] == "SOURCE_FIELD_ABSENT"
        assert blank["raw_field_ids"] == []

        category_summary = replay_session.replay(
            category.profile_raw, category.artifact_closure())
        assert category_summary["semantic_scope"] == (
            "listed_category_existence_and_positive_properties_only")
        assert category_summary["assertion_item_count"] == 4
        assert category_summary["non_assertion_item_count"] == 2
        category_items = {
            item["native_item_key"]: item
            for item in category.profile["body"]["items"]}
        for name in ("braided", "spherical", "modular"):
            item = category_items["listed-category:property:" + name]
            assert item["item_kind"] == "SCIENTIFIC_ASSERTION"
            assert _payload(category, item)["source_boolean"] is True
        for name in ("unitary", "ribbon"):
            item = category_items["listed-category:property:" + name]
            assert item["item_kind"] == "SOURCE_FIELD_ABSENT"
            assert item["raw_field_ids"] == []

        aggregate_summary = replay_session.replay(
            aggregate.profile_raw, aggregate.artifact_closure())
        assert aggregate_summary == {
            "source_id": "anyonwiki",
            "source_local_occurrence_id": AGGREGATE_ID,
            "semantic_scope": (
                "aggregate_category_numeric_solution_occurrence"),
            "assertion_item_count": 5,
            "non_assertion_item_count": 1,
            "raw_field_count": 6,
            "category_reference_role_granted": False,
            "novelty_role_granted": False,
            "writer_authority_granted": False,
            "product_authority_granted": False,
        }
        aggregate_items = {
            item["native_item_key"]: item
            for item in aggregate.profile["body"]["items"]}
        aggregate_fields = {
            field["source_field_occurrence_key"]: field
            for field in aggregate.profile["body"]["raw_fields"]}
        assert _raw_bytes(
            aggregate, aggregate_fields["aggregate-category/existence"]
        ) == b"FusionCategories/FR_1_1_0_1/cat_1_1_1"
        assert _raw_bytes(
            aggregate, aggregate_fields["aggregate-category/fusion-support"]
        ) == b"1 1 1\n"
        assert _raw_bytes(
            aggregate, aggregate_fields["aggregate-category/f-symbol"]
        ) == b"1 1 1 1 1 1 1.0 0.0\n"
        assert _raw_bytes(
            aggregate, aggregate_fields["aggregate-category/pivotal-symbol"]
        ) == b"1 1.0 0.0\n"
        assert _raw_bytes(
            aggregate, aggregate_fields["aggregate-category/r-symbol"]
        ) == b"1 1 1 1.0 0.0\n"
        assert _raw_bytes(
            aggregate, aggregate_fields["aggregate-category/individual-zip"]
        ) == b"nested-zip-fixture"
        assert aggregate_items[
            "aggregate-category:individual-zip"]["item_kind"] == (
                "SOURCE_METADATA_NONASSERTION")
        for key in (
                "aggregate-category:f-symbol",
                "aggregate-category:pivotal-symbol",
                "aggregate-category:r-symbol"):
            item = aggregate_items[key]
            assert item["assertion"]["comparison_mode"] == (
                "PRECISION_CERTIFIED_AGREEMENT_REQUIRED")
            payload = _payload(aggregate, item)
            assert payload["finite_decimal_lexemes_preserved_exactly"] is True
            assert payload["source_exact_algebraic_values_asserted"] is False
            assert payload["source_correctness_authority_asserted"] is False
            assert payload["listed_occurrence_inherited"] is False
            assert payload["category_identity_asserted"] is False

        no_r_summary = replay_session.replay(
            aggregate_no_r.profile_raw, aggregate_no_r.artifact_closure())
        assert no_r_summary["assertion_item_count"] == 4
        assert no_r_summary["non_assertion_item_count"] == 2
        assert no_r_summary["raw_field_count"] == 5
        no_r_items = {
            item["native_item_key"]: item
            for item in aggregate_no_r.profile["body"]["items"]}
        absent_r = no_r_items["aggregate-category:r-symbol"]
        assert absent_r["item_kind"] == "SOURCE_FIELD_ABSENT"
        assert absent_r["raw_field_ids"] == []
        assert absent_r["non_assertion"]["detail_profile"] == (
            "anyonwiki-aggregate-optional-r-source-field-absent-not-false-"
            "not-nonexistence@v1-candidate")

        # Exact generic closure is insufficient: one changed F-token stream
        # must fail the independently reconstructed source projection.
        forged_f, forged_f_artifacts = _replace_raw_field(
            aggregate, "aggregate-category/f-symbol",
            b"1 1 1 1 1 1 2.0 0.0\n")
        _must_fail(lambda: replay_session.replay(
            forged_f, forged_f_artifacts))

        # Omitting one complete raw field/item pair remains structurally valid
        # in the generic layer, but source-native completeness replay rejects
        # the lost aggregate occurrence field.
        aggregate_body = aggregate.profile["body"]
        omitted_f_item = next(
            item for item in aggregate_body["items"]
            if item["native_item_key"] == "aggregate-category:f-symbol")
        omitted_f_raw_id = omitted_f_item["raw_field_ids"][0]
        aggregate_omitted = _profile_from_subset(
            aggregate.profile,
            [field for field in aggregate_body["raw_fields"]
             if field["raw_field_id"] != omitted_f_raw_id],
            [item for item in aggregate_body["items"]
             if item["native_item_key"] != "aggregate-category:f-symbol"])
        aggregate_omitted_artifacts = _closure_for(
            aggregate_omitted, aggregate.artifact_closure())
        NATIVE.validate_artifact_closure(
            aggregate_omitted, aggregate_omitted_artifacts)
        _must_fail(lambda: replay_session.replay(
            aggregate_omitted, aggregate_omitted_artifacts))

        # A missing optional R member cannot be rewritten as a negative
        # scientific assertion, even when every generic ID is rebuilt.
        no_r_body = aggregate_no_r.profile["body"]
        archive_item_id = no_r_body["raw_fields"][0]["raw_item_id"]
        forged_r_raw = b"F"
        forged_r_reference = NATIVE.artifact_reference(
            "anyonwiki-source-raw-field@v1-candidate", forged_r_raw,
            media_type="text/plain")
        forged_r_field = NATIVE.build_raw_field(
            no_r_body["source_occurrence"], no_r_body["bindings"],
            "aggregate-category/r-symbol", archive_item_id,
            NATIVE.build_field_locator(
                "source-specific-logical-key@v1",
                "FusionCategories/FR_1_1_0_1/cat_2_0_1/2_0_1_hexsol.txt"),
            forged_r_reference)
        forged_r_payload_raw = CI.canonical_bytes({
            "schema": PRIMARY.ASSERTION_PAYLOAD_SCHEMA,
            "claim_kind": "forged_absent_r_negative_assertion",
            "source_boolean": False,
            "source_nonexistence_asserted": True,
        })
        forged_r_payload = NATIVE.artifact_reference(
            PRIMARY.ASSERTION_PAYLOAD_SCHEMA, forged_r_payload_raw)
        forged_r_item = NATIVE.build_assertion_item(
            no_r_body["source_occurrence"], no_r_body["bindings"],
            "aggregate-category:r-symbol",
            ["aggregate-category/r-symbol"],
            [forged_r_field["raw_field_id"]],
            assertion_profile=(
                "aggregate-fusion-category-r-symbol-numeric-token-"
                "assertion@v1-candidate"),
            assertion_payload=forged_r_payload,
            subject_level=(
                "aggregate-fusion-category-source-occurrence@v1-candidate"),
            source_subject_key=AGGREGATE_NO_R_ID,
            epistemic_qualifier="source-explicit-assertion@v1-candidate",
            conventions=NATIVE.explicit_profiles(
                "DECLARED", ["anyonwiki-forged-r-negative@v1-candidate"]),
            units=NATIVE.explicit_profiles("NOT_APPLICABLE"),
            coordinate_ordering=NATIVE.explicit_profiles("NOT_APPLICABLE"),
            comparison_mode="EXACT_EQUALITY_REQUIRED")
        forged_r_profile = _profile_from_subset(
            aggregate_no_r.profile,
            no_r_body["raw_fields"] + [forged_r_field],
            [forged_r_item if item["native_item_key"] ==
             "aggregate-category:r-symbol" else item
             for item in no_r_body["items"]])
        forged_r_available = aggregate_no_r.artifact_closure()
        forged_r_available[forged_r_reference["artifact_id"]] = forged_r_raw
        forged_r_available[forged_r_payload["artifact_id"]] = (
            forged_r_payload_raw)
        forged_r_artifacts = _closure_for(
            forged_r_profile, forged_r_available)
        NATIVE.validate_artifact_closure(
            forged_r_profile, forged_r_artifacts)
        _must_fail(lambda: replay_session.replay(
            forged_r_profile, forged_r_artifacts))

        _must_fail(lambda: PRIMARY._numeric_solution_summary(
            b"1 1 1 1 1 1 algebraic 0.0\n", 1, 6,
            "malformed F fixture"))
        _must_fail(lambda: REPLAY._independent_numeric_summary(
            b"1 1 1 1 1 1 algebraic 0.0\n", 1, 6,
            "malformed F fixture"))

        modular_summary = replay_session.replay(
            modular.profile_raw, modular.artifact_closure())
        assert modular_summary["semantic_scope"] == (
            "fusion_ring_associated_s_t_row_only")
        assert modular_summary["assertion_item_count"] == 2
        assert modular_summary["non_assertion_item_count"] == 0
        for item in modular.profile["body"]["items"]:
            assert item["assertion"]["subject"]["subject_level"] == (
                "fusion-ring-associated-s-t-row@v1-candidate")
            payload = _payload(modular, item)
            assert payload["category_existence_asserted"] is False
            assert payload["category_identity_asserted"] is False
        assert all(
            value is False
            for value in modular.profile["body"]["claim_boundaries"].values())
        assert modular_summary["category_reference_role_granted"] is False
        assert modular_summary["novelty_role_granted"] is False

        # A different, explicitly bound producer does not invalidate correctly
        # reconstructed source items. This is no claim that that program ran.
        # The recorded bytes remain required and cannot silently be replaced.
        forged_adapter_raw = b"# arbitrary nonempty adapter replacement\n"
        forged_adapter_reference = NATIVE.artifact_reference(
            "anyonwiki-native-claim-adapter-source@v1-candidate",
            forged_adapter_raw, media_type="text/plain")
        forged_bindings = dict(modular.profile["body"]["bindings"])
        forged_bindings["source_adapter"] = forged_adapter_reference
        forged_adapter_profile = _rebind_profile(
            modular.profile, forged_bindings)
        forged_adapter_available = modular.artifact_closure()
        forged_adapter_available[
            forged_adapter_reference["artifact_id"]] = forged_adapter_raw
        forged_adapter_artifacts = _closure_for(
            forged_adapter_profile, forged_adapter_available)
        NATIVE.validate_artifact_closure(
            forged_adapter_profile, forged_adapter_artifacts)
        assert replay_session.replay(
            forged_adapter_profile, forged_adapter_artifacts) == modular_summary
        tampered_adapter = dict(forged_adapter_artifacts)
        tampered_adapter[forged_adapter_reference["artifact_id"]] += b"changed"
        _must_fail(lambda: replay_session.replay(
            forged_adapter_profile, tampered_adapter))
        del tampered_adapter[forged_adapter_reference["artifact_id"]]
        _must_fail(lambda: replay_session.replay(
            forged_adapter_profile, tampered_adapter))

        _must_fail(lambda: session.build_many([RING_ID, RING_ID]))

        # The generic layer can encode an internally exact but source-incomplete
        # subset.  Independent source replay, not version compatibility, closes
        # that scientific gap.
        modular_body = modular.profile["body"]
        first_item = modular_body["items"][0]
        first_raw_id = first_item["raw_field_ids"][0]
        first_raw = next(
            field for field in modular_body["raw_fields"]
            if field["raw_field_id"] == first_raw_id)
        omitted = _profile_from_subset(
            modular.profile, [first_raw], [first_item])
        omitted_artifacts = _closure_for(
            omitted, modular.artifact_closure())
        NATIVE.validate_artifact_closure(omitted, omitted_artifacts)
        _must_fail(lambda: replay_session.replay(
            omitted, omitted_artifacts))

        # A structurally valid extra category-existence assertion on an S/T row
        # must not be promoted by this ring-level channel.
        forged_artifacts = modular.artifact_closure()
        forged_payload_raw = CI.canonical_bytes({
            "schema": PRIMARY.ASSERTION_PAYLOAD_SCHEMA,
            "claim_kind": "forged_category_existence_from_s_t_row",
            "source_boolean": True,
        })
        forged_payload = NATIVE.artifact_reference(
            PRIMARY.ASSERTION_PAYLOAD_SCHEMA, forged_payload_raw)
        forged_artifacts[forged_payload["artifact_id"]] = forged_payload_raw
        field = modular_body["raw_fields"][0]
        forged_item = NATIVE.build_assertion_item(
            modular_body["source_occurrence"], modular_body["bindings"],
            "forged:category-existence",
            [field["source_field_occurrence_key"]], [field["raw_field_id"]],
            assertion_profile="fusion-category-existence-assertion@v1-candidate",
            assertion_payload=forged_payload,
            subject_level=(
                "listed-fusion-category-source-occurrence@v1-candidate"),
            source_subject_key=MODULAR_ID,
            epistemic_qualifier="source-explicit-assertion@v1-candidate",
            conventions=NATIVE.explicit_profiles(
                "DECLARED", ["anyonwiki-forged-s-t-promotion@v1-candidate"]),
            units=NATIVE.explicit_profiles("NOT_APPLICABLE"),
            coordinate_ordering=NATIVE.explicit_profiles("NOT_APPLICABLE"),
            comparison_mode="EXACT_EQUALITY_REQUIRED")
        forged = _profile_from_subset(
            modular.profile, modular_body["raw_fields"],
            modular_body["items"] + [forged_item])
        NATIVE.validate_artifact_closure(forged, forged_artifacts)
        _must_fail(lambda: replay_session.replay(
            forged, forged_artifacts))

        first_assertion = first_item["assertion"]
        duplicate = NATIVE.build_assertion_item(
            modular_body["source_occurrence"], modular_body["bindings"],
            "renamed-duplicate", first_item["source_field_occurrence_keys"],
            first_item["raw_field_ids"],
            assertion_profile=first_assertion["assertion_profile"],
            assertion_payload=first_assertion["assertion_payload"],
            subject_level=first_assertion["subject"]["subject_level"],
            source_subject_key=first_assertion["subject"][
                "source_subject_key"],
            epistemic_qualifier=first_assertion["epistemic_qualifier"],
            conventions=first_assertion["conventions"],
            units=first_assertion["units"],
            coordinate_ordering=first_assertion["coordinate_ordering"],
            comparison_mode=first_assertion["comparison_mode"])
        _must_fail(lambda: _profile_from_subset(
            modular.profile, modular_body["raw_fields"],
            modular_body["items"] + [duplicate]))

        concept_path = os.path.join(root, "pages", "Concepts", "S-Matrix.md")
        original_concept = open(concept_path, "rb").read()
        FIXTURE._write(concept_path, original_concept + b"changed\n")
        _must_fail(lambda: PRIMARY.build_record_profile(
            universe, RING_ID, root=root, artifact_root=artifact_root,
            source_registry=registry, semantic_profile_path=semantic))
        FIXTURE._write(concept_path, original_concept)

        # A missing configured source tree and missing history objects are
        # operationally unavailable, never source-integrity or source-error
        # verdicts.  A forged digest is instead rejected as changed evidence.
        absent_root = os.path.join(base, "absent-source-root")
        _must_raise(
            PRIMARY.AnyonWikiNativeClaimOperationalUnavailable,
            lambda: PRIMARY._resolve_root(absent_root))
        _must_raise(
            REPLAY.AnyonWikiNativeClaimIndependentOperationalUnavailable,
            lambda: REPLAY._resolve_root(absent_root))
        semantic_document = json.load(open(semantic, encoding="utf-8"))
        missing_history = json.loads(json.dumps(semantic_document))
        missing_history["ring_status_history_evidence"]["transitions"][0][
            "commit_oid"] = "f" * 40
        missing_history["ring_status_history_evidence"]["transitions"][0][
            "commit_object"]["oid"] = "f" * 40
        missing_path = os.path.join(base, "missing-history.json")
        FIXTURE._save(missing_path, missing_history)
        _must_raise(
            PRIMARY.AnyonWikiNativeClaimOperationalUnavailable,
            lambda: PRIMARY.AnyonWikiNativeClaimSession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry, semantic_profile_path=missing_path))
        _must_raise(
            REPLAY.AnyonWikiNativeClaimIndependentOperationalUnavailable,
            lambda: REPLAY.AnyonWikiNativeClaimReplaySession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry, semantic_profile_path=missing_path))

        forged_hash = json.loads(json.dumps(semantic_document))
        forged_hash["ring_status_history_evidence"]["transitions"][1][
            "diff"]["sha256"] = "0" * 64
        forged_hash_path = os.path.join(base, "forged-history-hash.json")
        FIXTURE._save(forged_hash_path, forged_hash)
        _must_fail(lambda: PRIMARY.AnyonWikiNativeClaimSession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry, semantic_profile_path=forged_hash_path))
        _must_fail(lambda: REPLAY.AnyonWikiNativeClaimReplaySession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry,
            semantic_profile_path=forged_hash_path))

        forged_transition = json.loads(json.dumps(semantic_document))
        forged_transition["ring_status_history_evidence"]["transitions"][2][
            "transformation"]["replacements"][1]["after"] = "X"
        forged_transition_path = os.path.join(
            base, "forged-history-transition.json")
        FIXTURE._save(forged_transition_path, forged_transition)
        _must_fail(lambda: PRIMARY.AnyonWikiNativeClaimSession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry,
            semantic_profile_path=forged_transition_path))
        _must_fail(lambda: REPLAY.AnyonWikiNativeClaimReplaySession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry,
            semantic_profile_path=forged_transition_path))

    with tempfile.TemporaryDirectory() as base:
        root, semantic, registry, artifact_root, universe = _environment(
            base, ring_tokens=["T", "X", "", "T", "F"],
            category_cells=[
                _icon("Unknown"), "", _icon("Spherical"), "",
                _icon("Modular")])
        invalid = PRIMARY.AnyonWikiNativeClaimSession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry, semantic_profile_path=semantic)
        _must_fail(lambda: invalid.build(RING_ID))
        _must_fail(lambda: invalid.build(CATEGORY_ID))

    print(
        "external_record_native_claim_profile_anyonwiki_test=PASS "
        "T positive existential semantics, history-bound F source-negative "
        "Boolean semantics without theorem/source-correctness authority, "
        "exact integer fusion-tensor reconstruction, "
        "blank-not-false, listed-occurrence-only "
        "properties, aggregate support/F/pivotal/optional-R exact raw "
        "preservation without algebraic/source-truth promotion, absent-R "
        "not-negative polarity, packaged-copy metadata, ring-level S/T "
        "boundary, all-channel scope, exact-bound bulk session, recorded adapter "
        "bytes without current-code locks, independent completeness replay, and adversarial "
        "one-fault fail-closure")


if __name__ == "__main__":
    main()
