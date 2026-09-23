"""Focused adversarial tests for the AnyonWiki native-claim lane."""

from copy import deepcopy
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


def _payload(item):
    return item["assertion"]["assertion_payload"]


def _independent(candidate, universe, root, artifact_root, registry, semantic):
    return REPLAY.replay(
        candidate, universe=universe, root=root, artifact_root=artifact_root,
        source_registry=registry, semantic_profile_path=semantic)


def _change(record, path, value):
    """Alter one interpreted datum without rebuilding an artifact graph."""
    changed = deepcopy(record)
    target = changed
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    return changed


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
        assert standalone == ring

        ring_summary = _independent(
            ring, universe, root, artifact_root, registry, semantic)
        assert ring_summary["semantic_scope"] == (
            "ring_status_and_exact_fusion_tensor_detail_science_pending")
        assert ring_summary["assertion_item_count"] == 5
        assert ring_summary["non_assertion_item_count"] == 1
        assert ring_summary["raw_field_count"] == 5
        ring_items = {
            item["native_item_key"]: item
            for item in ring["items"]}
        fusion_payload = _payload(ring_items["based-ring:fusion-tensor"])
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

        _must_fail(lambda: replay_session.replay(_change(
            ring, ["items", 0, "assertion", "assertion_payload", "coefficients"],
            [["1", "1", "1", 2]])))
        fusion_field = next(index for index, field in enumerate(ring["raw_fields"])
                            if field["source_field_occurrence_key"] == "based-ring/fusion-tensor")
        _must_fail(lambda: replay_session.replay(_change(
            ring, ["raw_fields", fusion_field, "raw"], b"1,1,1,2\\n")))
        expected_tokens = {
            "ring-categorifiability-status:fc": "T",
            "ring-categorifiability-status:bfc": "T",
        }
        for key, token in expected_tokens.items():
            payload = _payload(ring_items[key])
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
            assert len(negative["raw_field_keys"]) == 1
            payload = _payload(negative)
            assert payload["source_boolean"] is False
            assert payload["source_token"] == "F"
            assert payload["source_polarity"] == (
                "SOURCE_NEGATIVE_BOOLEAN_ASSERTION_NO_THEOREM_AUTHORITY")
            assert payload["source_correctness_authority_asserted"] is False
            assert payload["source_nonexistence_asserted"] is True
            assert payload["nonexistence_theorem_authority_asserted"] is False
            assert payload["same_witness_as_other_columns_asserted"] is False
            raw_field = next(
                field for field in ring["raw_fields"]
                if field["source_field_occurrence_key"] == negative["raw_field_keys"][0])
            assert raw_field["raw"] == b"F"
        blank = ring_items["ring-categorifiability-status:ufc"]
        assert blank["item_kind"] == "SOURCE_FIELD_ABSENT"
        assert blank["raw_field_keys"] == []

        category_summary = replay_session.replay(
            category)
        assert category_summary["semantic_scope"] == (
            "listed_category_existence_and_positive_properties_only")
        assert category_summary["assertion_item_count"] == 4
        assert category_summary["non_assertion_item_count"] == 2
        category_items = {
            item["native_item_key"]: item
            for item in category["items"]}
        for name in ("braided", "spherical", "modular"):
            item = category_items["listed-category:property:" + name]
            assert item["item_kind"] == "SCIENTIFIC_ASSERTION"
            assert _payload(item)["source_boolean"] is True
        for name in ("unitary", "ribbon"):
            item = category_items["listed-category:property:" + name]
            assert item["item_kind"] == "SOURCE_FIELD_ABSENT"
            assert item["raw_field_keys"] == []

        aggregate_summary = replay_session.replay(
            aggregate)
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
            for item in aggregate["items"]}
        aggregate_fields = {
            field["source_field_occurrence_key"]: field
            for field in aggregate["raw_fields"]}
        assert aggregate_fields["aggregate-category/existence"]["raw"] == b"FusionCategories/FR_1_1_0_1/cat_1_1_1"
        assert aggregate_fields["aggregate-category/fusion-support"]["raw"] == b"1 1 1\n"
        assert aggregate_fields["aggregate-category/f-symbol"]["raw"] == b"1 1 1 1 1 1 1.0 0.0\n"
        assert aggregate_fields["aggregate-category/pivotal-symbol"]["raw"] == b"1 1.0 0.0\n"
        assert aggregate_fields["aggregate-category/r-symbol"]["raw"] == b"1 1 1 1.0 0.0\n"
        assert aggregate_fields["aggregate-category/individual-zip"]["raw"] == b"nested-zip-fixture"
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
            payload = _payload(item)
            assert payload["finite_decimal_lexemes_preserved_exactly"] is True
            assert payload["source_exact_algebraic_values_asserted"] is False
            assert payload["source_correctness_authority_asserted"] is False
            assert payload["listed_occurrence_inherited"] is False
            assert payload["category_identity_asserted"] is False

        no_r_summary = replay_session.replay(
            aggregate_no_r)
        assert no_r_summary["assertion_item_count"] == 4
        assert no_r_summary["non_assertion_item_count"] == 2
        assert no_r_summary["raw_field_count"] == 5
        no_r_items = {
            item["native_item_key"]: item
            for item in aggregate_no_r["items"]}
        absent_r = no_r_items["aggregate-category:r-symbol"]
        assert absent_r["item_kind"] == "SOURCE_FIELD_ABSENT"
        assert absent_r["raw_field_keys"] == []
        assert absent_r["non_assertion"]["detail_profile"] == (
            "anyonwiki-aggregate-optional-r-source-field-absent-not-false-"
            "not-nonexistence@v1-candidate")

        # One changed decimal lexeme is not an equivalent source datum.
        f_field = next(index for index, field in enumerate(aggregate["raw_fields"])
                       if field["source_field_occurrence_key"] == "aggregate-category/f-symbol")
        _must_fail(lambda: replay_session.replay(_change(
            aggregate, ["raw_fields", f_field, "raw"], b"1 1 1 1 1 1 2.0 0.0\\n")))
        omitted = deepcopy(aggregate)
        omitted["items"] = [item for item in omitted["items"]
                            if item["native_item_key"] != "aggregate-category:f-symbol"]
        omitted["raw_fields"] = [field for field in omitted["raw_fields"]
                                 if field["source_field_occurrence_key"] != "aggregate-category/f-symbol"]
        _must_fail(lambda: replay_session.replay(omitted))

        # Missing optional R cannot be promoted to a nonexistence assertion.
        forged_r = deepcopy(aggregate_no_r)
        forged_r["items"] = [deepcopy(aggregate_items["aggregate-category:r-symbol"])
                              if item["native_item_key"] == "aggregate-category:r-symbol" else item
                              for item in forged_r["items"]]
        item = next(item for item in forged_r["items"]
                    if item["native_item_key"] == "aggregate-category:r-symbol")
        item["assertion"]["assertion_payload"] = {
            "schema": PRIMARY.ASSERTION_PAYLOAD_SCHEMA,
            "claim_kind": "forged_absent_r_negative_assertion",
            "source_boolean": False, "source_nonexistence_asserted": True,
        }
        forged_field = deepcopy(aggregate_fields["aggregate-category/r-symbol"])
        forged_field["raw"] = b"F"
        forged_r["raw_fields"].append(forged_field)
        forged_r["raw_fields"].sort(key=lambda row: row["source_field_occurrence_key"])
        _must_fail(lambda: replay_session.replay(forged_r))

        _must_fail(lambda: PRIMARY._numeric_solution_summary(
            b"1 1 1 1 1 1 algebraic 0.0\n", 1, 6,
            "malformed F fixture"))
        _must_fail(lambda: REPLAY._independent_numeric_summary(
            b"1 1 1 1 1 1 algebraic 0.0\n", 1, 6,
            "malformed F fixture"))

        modular_summary = replay_session.replay(
            modular)
        assert modular_summary["semantic_scope"] == (
            "fusion_ring_associated_s_t_row_only")
        assert modular_summary["assertion_item_count"] == 2
        assert modular_summary["non_assertion_item_count"] == 0
        for item in modular["items"]:
            assert item["assertion"]["subject"]["subject_level"] == (
                "fusion-ring-associated-s-t-row@v1-candidate")
            payload = _payload(item)
            assert payload["category_existence_asserted"] is False
            assert payload["category_identity_asserted"] is False
        assert modular["authority"] == NATIVE.AUTHORITY
        assert modular_summary["category_reference_role_granted"] is False
        assert modular_summary["novelty_role_granted"] is False

        # Current producer source is not an input or a read-time version lock.
        with patch.object(PRIMARY, "_read", side_effect=without_current_producer):
            rebuilt = PRIMARY.build_record_profile(
                universe, MODULAR_ID, root=root, artifact_root=artifact_root,
                source_registry=registry, semantic_profile_path=semantic)
        assert rebuilt == modular
        assert replay_session.replay(rebuilt) == modular_summary
        _must_fail(lambda: session.build_many([RING_ID, RING_ID]))

        # No source item may be omitted, duplicated or promoted in subject.
        omitted = deepcopy(modular)
        omitted["items"] = omitted["items"][:1]
        raw_key = omitted["items"][0]["raw_field_keys"][0]
        omitted["raw_fields"] = [field for field in omitted["raw_fields"]
                                 if field["source_field_occurrence_key"] == raw_key]
        _must_fail(lambda: replay_session.replay(omitted))
        forged = deepcopy(modular)
        forged["items"][0]["assertion"]["assertion_payload"] = {
            "schema": PRIMARY.ASSERTION_PAYLOAD_SCHEMA,
            "claim_kind": "forged_category_existence_from_s_t_row",
            "source_boolean": True,
        }
        _must_fail(lambda: replay_session.replay(forged))
        duplicate = deepcopy(modular)
        duplicate["items"].append(deepcopy(duplicate["items"][0]))
        duplicate["items"][-1]["native_item_key"] = "renamed-duplicate"
        _must_fail(lambda: replay_session.replay(duplicate))

        # Compare all fields with exact types, including payloads, original
        # binary bytes and context. Python False == 0 must not pass.
        def leaf_paths(value, prefix=()):
            if type(value) is dict:
                for key, child in value.items():
                    yield from leaf_paths(child, (*prefix, key))
            elif type(value) is list:
                for key, child in enumerate(value):
                    yield from leaf_paths(child, (*prefix, key))
            else:
                yield prefix, value

        mutation_count = 0
        for original in bulk.values():
            for path, value in leaf_paths(original):
                replacements = [None, 0.5]
                if type(value) is bytes:
                    replacements += [value + b"changed", bytearray(value)]
                elif type(value) is str:
                    replacements += [value + "changed"]
                elif type(value) is bool:
                    replacements += [not value, int(value)]
                elif type(value) is int:
                    replacements += [value + 1, float(value)]
                for replacement in replacements:
                    if type(replacement) is type(value) and replacement == value:
                        continue
                    _must_raise(REPLAY.AnyonWikiNativeClaimIndependentRejected,
                                lambda: replay_session.replay(_change(original, path, replacement)))
                    mutation_count += 1
            for key in original:
                changed = deepcopy(original)
                del changed[key]
                _must_raise(REPLAY.AnyonWikiNativeClaimIndependentRejected,
                            lambda: replay_session.replay(changed))
            _must_fail(lambda: replay_session.replay({**original, "extra": b"unaccounted"}))
            # Mutating a returned record cannot corrupt subsequent reads or
            # the already initialized independent source context.
            changed = session.build(original["record"]["record_id"])
            changed["snapshot"].clear()
            changed["record"].clear()
            changed["projection"].clear()
            changed["items"].clear()
            changed["raw_fields"].clear()
            assert session.build(original["record"]["record_id"]) == original
            replay_session.replay(original)
        assert mutation_count > 2000
        for malformed in (None, [], b'{"a":1,"a":2}', b'{"a":0.1}', b'{"a":NaN}'):
            _must_raise(REPLAY.AnyonWikiNativeClaimIndependentRejected,
                        lambda: replay_session.replay(malformed))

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

    print("exact source value mutations:", mutation_count)
    print(
        "external_record_native_claim_profile_anyonwiki_test=PASS "
        "T positive existential semantics, history-bound F source-negative "
        "Boolean semantics without theorem/source-correctness authority, "
        "exact integer fusion-tensor reconstruction, "
        "blank-not-false, listed-occurrence-only "
        "properties, aggregate support/F/pivotal/optional-R exact raw "
        "preservation without algebraic/source-truth promotion, absent-R "
        "not-negative polarity, packaged-copy metadata, ring-level S/T "
        "boundary, all-channel scope, exact-bound bulk session, source-local "
        "keys without producer copies, independent completeness replay, and adversarial "
        "one-fault fail-closure")


if __name__ == "__main__":
    main()
