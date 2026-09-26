"""Focused adversarial tests for the AnyonWiki native-claim lane."""

from copy import deepcopy
import hashlib
import json
import os
import subprocess
import tempfile
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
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
    universe, artifacts = ANYONWIKI.generate(root, registry)
    ANYONWIKI.SOURCE.save_source_universe(
        os.path.join(artifact_root, "universe.json"), universe, artifacts,
        artifact_root=artifact_root)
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


def _independent(candidate, universe, root, registry, semantic):
    return REPLAY.replay(
        candidate, universe=universe, root=root,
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
            universe, root=root,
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
            universe, root=root,
                source_registry=registry, semantic_profile_path=semantic)

        standalone = PRIMARY.build_record_profile(
            universe, RING_ID, root=root,
            source_registry=registry, semantic_profile_path=semantic)
        assert standalone == ring

        # Source-only statements have no derived-file dependency. Change a
        # valid derived value, then remove the files; neither changes any of
        # the five native projections or independent reconstructions.
        source = ANYONWIKI.SOURCE
        changed = deepcopy(universe)
        mapping = next(row for row in changed["body"]["records"][0]["comparison_mappings"]
                       if row["state"] == "AVAILABLE")
        profile = json.load(open(os.path.join(artifact_root, mapping["artifact"]["file"])))
        profile["body"]["invariants"]["fusion_tensor"]["coefficients"][-1][-1] += 1
        profile = source.seal_exact_reference_invariants(profile["body"])
        mapping["artifact"] = source.comparison_artifact(mapping["artifact"]["file"], profile, {})
        changed = source._seal(source.UNIVERSE_SCHEMA, changed["body"])
        _must_fail(lambda: source.validate_source_universe(
            changed, artifact_root=artifact_root, source_registry=registry))
        os.rename(os.path.join(artifact_root, "mappings"), os.path.join(base, "held-mappings"))
        try:
            for document in (universe, changed):
                with patch.object(source, "_read_artifact", side_effect=AssertionError("derived read in source-only path")):
                    reconstructed = PRIMARY.AnyonWikiNativeClaimSession(
                        document, root=root, source_registry=registry, semantic_profile_path=semantic)
                    independent = REPLAY.AnyonWikiNativeClaimReplaySession(
                        document, root=root, source_registry=registry, semantic_profile_path=semantic)
                    assert reconstructed.build_many(bulk) == bulk
                    for record_id, candidate in bulk.items():
                        assert independent.replay(candidate) == record_id
            _must_fail(lambda: source.validate_source_universe(
                universe, artifact_root=artifact_root, source_registry=registry))
        finally:
            os.rename(os.path.join(base, "held-mappings"), os.path.join(artifact_root, "mappings"))

        # The two readers separately bind each immutable cached source once.
        # A failed first read is not cached; restored inputs can be retried.
        relative = "data/FusionRings/%s/multtab.csv" % RING
        filename = os.path.join(root, relative)
        original_raw = open(filename, "rb").read()
        for owner in (PRIMARY, REPLAY):
            cache = {}
            def read_bound(record):
                if owner is PRIMARY:
                    return owner._bound_source_item(
                        record, session._items_by_path, root, relative, cache)
                return owner._source_item(
                    replay_session._items_by_path, record, root, relative, cache)
            record = session._records_by_id[RING_ID]
            with patch.object(owner, "_read", wraps=owner._read) as reads, \
                    patch.object(owner, "_sha256", wraps=owner._sha256) as hashes:
                assert read_bound(record)[1] == original_raw
                assert read_bound(record)[1] == original_raw
                assert reads.call_count == hashes.call_count == 1
            alien = deepcopy(record)
            alien["raw_item_ids"] = []
            _must_fail(lambda: read_bound(alien))
            cache.clear()
            FIXTURE._write(filename, original_raw + b"changed")
            try:
                _must_fail(lambda: read_bound(record))
                assert cache == {}
            finally:
                FIXTURE._write(filename, original_raw)
            assert read_bound(record)[1] == original_raw

        assert _independent(ring, universe, root, registry, semantic) == RING_ID
        ring_projection = ring["projection"]
        assert ring_projection["semantic_scope"] == (
            "ring_status_and_exact_fusion_tensor_detail_science_pending")
        assert ring_projection["fusion_tensor"] == {
            "rank": 1, "labels": ["1"], "unit_label": "1",
            "coefficients": [["1", "1", "1", 1]], "zero_coefficients_implicit": True,
        }
        assert ring_projection["multtab_raw"] == b"1,1,1,1\n"
        assert [(field["column"], field["token"], field["source_assertion"])
                for field in ring_projection["fields"]] == [
                    ("FC", "T", True), ("PFC", "F", False), ("UFC", "", None),
                    ("BFC", "T", True), ("MFC", "F", False)]
        # F is the source's negative assertion, not our theorem. Blank is
        # absent, never the same statement as F; all five columns are separate.
        _must_fail(lambda: replay_session.replay(_change(
            ring, ["projection", "fields", 2, "source_assertion"], False)))
        _must_fail(lambda: replay_session.replay(_change(
            ring, ["projection", "fusion_tensor", "coefficients"],
            [["1", "1", "1", 2]])))
        _must_fail(lambda: replay_session.replay(_change(
            ring, ["projection", "multtab_raw"], b"1,1,1,2\n")))

        assert replay_session.replay(category) == CATEGORY_ID
        category_projection = category["projection"]
        assert category_projection["semantic_scope"] == (
            "listed_category_existence_and_positive_properties_only")
        assert {field["property"]: field["source_assertion"]
                for field in category_projection["fields"]} == {
                    "braided": True, "unitary": None, "spherical": True,
                    "ribbon": None, "modular": True}

        assert replay_session.replay(aggregate) == AGGREGATE_ID
        aggregate_projection = aggregate["projection"]
        assert aggregate_projection["semantic_scope"] == (
            "aggregate_category_numeric_solution_occurrence")
        assert {key: aggregate_projection[key] for key in (
                "category_path_raw", "structconst_raw", "pentsol_raw",
                "pivsol_raw", "hexsol_raw", "individual_zip_raw")} == {
            "category_path_raw": b"FusionCategories/FR_1_1_0_1/cat_1_1_1",
            "structconst_raw": b"1 1 1\n",
            "pentsol_raw": b"1 1 1 1 1 1 1.0 0.0\n",
            "pivsol_raw": b"1 1.0 0.0\n",
            "hexsol_raw": b"1 1 1 1.0 0.0\n",
            "individual_zip_raw": b"nested-zip-fixture",
        }
        # These are decimal lexemes, not an exact algebraic presentation.
        # The individual ZIP is packaging; it is not an additional assertion.
        assert aggregate_projection["f_summary"]["coordinate_label_count"] == 6
        assert aggregate_projection["pivotal_summary"]["coordinate_label_count"] == 1
        assert aggregate_projection["r_summary"]["coordinate_label_count"] == 3
        assert replay_session.replay(aggregate_no_r) == AGGREGATE_NO_R_ID
        assert aggregate_no_r["projection"]["hexsol_raw"] is None
        assert aggregate_no_r["projection"]["r_summary"] is None
        _must_fail(lambda: replay_session.replay(_change(
            aggregate_no_r, ["projection", "hexsol_raw"], b"F")))
        _must_fail(lambda: replay_session.replay(_change(
            aggregate_no_r, ["projection", "r_summary"], False)))
        _must_fail(lambda: replay_session.replay(_change(
            aggregate, ["projection", "pentsol_raw"], b"1 1 1 1 1 1 2.0 0.0\n")))
        omitted = deepcopy(aggregate)
        del omitted["projection"]["pentsol_raw"]
        _must_fail(lambda: replay_session.replay(omitted))

        _must_fail(lambda: PRIMARY._numeric_solution_summary(
            b"1 1 1 1 1 1 algebraic 0.0\n", 1, 6, "malformed F fixture"))
        _must_fail(lambda: REPLAY._independent_numeric_summary(
            b"1 1 1 1 1 1 algebraic 0.0\n", 1, 6, "malformed F fixture"))

        assert replay_session.replay(modular) == MODULAR_ID
        assert modular["projection"]["semantic_scope"] == (
            "fusion_ring_associated_s_t_row_only")
        assert modular["authority"] == PRIMARY.AUTHORITY

        # Current producer source is not an input or a read-time version lock.
        with patch.object(PRIMARY, "_read", side_effect=without_current_producer):
            rebuilt = PRIMARY.build_record_profile(
                universe, MODULAR_ID, root=root,
                source_registry=registry, semantic_profile_path=semantic)
        assert rebuilt == modular
        assert replay_session.replay(rebuilt) == MODULAR_ID
        _must_fail(lambda: session.build_many([RING_ID, RING_ID]))

        # Missing fields, promoted scope and duplicate source data are not
        # accepted just because the source occurrence ID still matches.
        omitted = deepcopy(modular)
        del omitted["projection"]["twist_tokens"]
        _must_fail(lambda: replay_session.replay(omitted))
        _must_fail(lambda: replay_session.replay(_change(
            modular, ["projection", "semantic_scope"], "category_existence")))
        duplicate = deepcopy(modular)
        duplicate["projection"]["extra_s_matrix"] = deepcopy(duplicate["projection"]["s_tokens"])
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
            assert session.build(original["record"]["record_id"]) == original
            replay_session.replay(original)
        assert mutation_count > 0  # Every actual leaf is mutated, not a fixed old envelope size.
        for malformed in (None, [], b'{"a":1,"a":2}', b'{"a":0.1}', b'{"a":NaN}'):
            _must_raise(REPLAY.AnyonWikiNativeClaimIndependentRejected,
                        lambda: replay_session.replay(malformed))

        concept_path = os.path.join(root, "pages", "Concepts", "S-Matrix.md")
        original_concept = open(concept_path, "rb").read()
        FIXTURE._write(concept_path, original_concept + b"changed\n")
        _must_fail(lambda: PRIMARY.build_record_profile(
            universe, RING_ID, root=root,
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
            universe, root=root,
            source_registry=registry, semantic_profile_path=missing_path))
        _must_raise(
            REPLAY.AnyonWikiNativeClaimIndependentOperationalUnavailable,
            lambda: REPLAY.AnyonWikiNativeClaimReplaySession(
            universe, root=root,
            source_registry=registry, semantic_profile_path=missing_path))

        forged_hash = json.loads(json.dumps(semantic_document))
        forged_hash["ring_status_history_evidence"]["transitions"][1][
            "diff"]["sha256"] = "0" * 64
        forged_hash_path = os.path.join(base, "forged-history-hash.json")
        FIXTURE._save(forged_hash_path, forged_hash)
        _must_fail(lambda: PRIMARY.AnyonWikiNativeClaimSession(
            universe, root=root,
            source_registry=registry, semantic_profile_path=forged_hash_path))
        _must_fail(lambda: REPLAY.AnyonWikiNativeClaimReplaySession(
            universe, root=root,
            source_registry=registry,
            semantic_profile_path=forged_hash_path))

        forged_transition = json.loads(json.dumps(semantic_document))
        forged_transition["ring_status_history_evidence"]["transitions"][2][
            "transformation"]["replacements"][1]["after"] = "X"
        forged_transition_path = os.path.join(
            base, "forged-history-transition.json")
        FIXTURE._save(forged_transition_path, forged_transition)
        _must_fail(lambda: PRIMARY.AnyonWikiNativeClaimSession(
            universe, root=root,
            source_registry=registry,
            semantic_profile_path=forged_transition_path))
        _must_fail(lambda: REPLAY.AnyonWikiNativeClaimReplaySession(
            universe, root=root,
            source_registry=registry,
            semantic_profile_path=forged_transition_path))

    with tempfile.TemporaryDirectory() as base:
        root, semantic, registry, artifact_root, universe = _environment(
            base, ring_tokens=["T", "X", "", "T", "F"],
            category_cells=[
                _icon("Unknown"), "", _icon("Spherical"), "",
                _icon("Modular")])
        invalid = PRIMARY.AnyonWikiNativeClaimSession(
            universe, root=root,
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
