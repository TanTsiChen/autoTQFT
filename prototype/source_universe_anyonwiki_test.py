"""Hermetic mutation controls for the AnyonWiki source universe."""

import copy
import hashlib
import json
import os
import subprocess
import tempfile
import zipfile
from unittest.mock import patch

import source_universe_anyonwiki as ANYONWIKI
import source_universe_anyonwiki_independent as INDEPENDENT


def _write(path, raw):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    mode = "wb" if isinstance(raw, bytes) else "w"
    kwargs = {} if mode == "wb" else {"encoding": "utf-8"}
    with open(path, mode, **kwargs) as handle:
        handle.write(raw)


def _zip(path, members):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, "w") as archive:
        for name, raw in members.items():
            archive.writestr(name, raw)


def _fixture(root):
    ring = "FR_1_1_0_1"
    fusion_root = os.path.join(root, "data", "FusionRings", ring)
    _write(os.path.join(fusion_root, "qdims.csv"), "1,1\n")
    _write(os.path.join(fusion_root, "multtab.csv"), "1,1,1,1\n")
    _write(os.path.join(fusion_root, "chars.csv"), "1\n")
    _write(os.path.join(fusion_root, "smat_1.csv"), "1\n")
    _write(os.path.join(fusion_root, "twistfactors_1.csv"), "0\n")

    numeric_root = os.path.join(root, "data", "NumericCategories", ring)
    struct = b"1 1 1\n"
    _write(os.path.join(numeric_root, ring + "_structconst.txt"), struct)
    category = "1_1_1"
    cat_root = os.path.join(numeric_root, "cat_" + category)
    payload = {
        category + "_pentsol.txt": b"1 1 1 1 1 1 1.0 0.0\n",
        category + "_pivsol.txt": b"1 1.0 0.0\n",
        category + "_hexsol.txt": b"1 1 1 1.0 0.0\n",
    }
    for name, raw in payload.items():
        _write(os.path.join(cat_root, name), raw)
    _zip(os.path.join(numeric_root, "data_" + category + ".zip"), {
        ring + "_structconst.txt": struct,
        **payload,
    })

    aggregate = {
        "FusionCategories/%s/%s_structconst.txt" % (ring, ring): struct,
    }
    for archive_category, with_hex in (("1_1_1", True), ("2_0_1", False)):
        prefix = "FusionCategories/%s/cat_%s/" % (ring, archive_category)
        aggregate[prefix + archive_category + "_pentsol.txt"] = (
            b"1 1 1 1 1 1 1.0 0.0\n")
        aggregate[prefix + archive_category + "_pivsol.txt"] = b"1 1.0 0.0\n"
        if with_hex:
            aggregate[prefix + archive_category + "_hexsol.txt"] = (
                b"1 1 1 1.0 0.0\n")
        aggregate[
            "FusionCategories/%s/data_%s.zip" % (ring, archive_category)] = (
                b"nested-zip-fixture")
    _zip(os.path.join(root, "data", "NumericCategories.zip"), aggregate)

    _write(os.path.join(root, "pages", "Lists", "losmffr.md"), (
        "| [ring]({%% link pages/FRPages/%s.md %%}) |\n" % ring))
    _write(os.path.join(root, "pages", "FRPages", "%s.md" % ring), (
        "---\ntitle: fixture\nlayout: default\nkeywords: Fusion Ring\n---\n"
        "# fixture\n\n# Fusion Rules\n\nfixture\n"))
    _write(os.path.join(root, "pages", "Lists", "losmffc.md"), (
        "* [Numeric solutions]({%% link data/NumericCategories.zip%%})\n"
        "| [data]({%% link data/NumericCategories/%s/data_%s.zip %%}) |\n"
        % (ring, category)))
    subprocess.run(["git", "init", "-q", "-b", "main", root], check=True)
    subprocess.run(["git", "-C", root, "add", "."], check=True)
    environment = dict(os.environ)
    environment.update({
        "GIT_AUTHOR_NAME": "Fixture",
        "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
        "GIT_COMMITTER_NAME": "Fixture",
        "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
    })
    subprocess.run(
        ["git", "-C", root, "commit", "-q", "-m", "fixture"],
        check=True, env=environment)


def _registry(root):
    contract, raw = ANYONWIKI._load_contract()
    components, digest = ANYONWIKI._snapshot_components(root, contract)
    return {
        "schema": "sources-manifest@v3",
        "sources": {
            "anyonwiki": {
                "public_membership_snapshot": {
                    "identity": "anyonwiki-public-membership-snapshot@v1",
                    "sha256": digest,
                    "components": components,
                },
                "source_universe_contract": {
                    "path": "sources/anyonwiki_universe_manifest_v1.json",
                    "schema": contract["schema"],
                    "id": contract["id"],
                    "sha256": hashlib.sha256(raw).hexdigest(),
                },
            },
        },
    }


def _save(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)
        handle.write("\n")


def _must_fail(action):
    try:
        action()
    except (KeyError, OSError, ValueError):
        return
    raise AssertionError("invalid AnyonWiki replay was accepted")


def _must_fail_integrity(action):
    try:
        action()
    except ValueError as exc:
        assert "source-shape/integrity residual" in str(exc)
        return
    raise AssertionError("duplicate structconst support was accepted")


def _replace_aggregate_struct_with_duplicate(root):
    archive_path = os.path.join(root, "data", "NumericCategories.zip")
    with zipfile.ZipFile(archive_path) as archive:
        members = {
            info.filename: archive.read(info)
            for info in archive.infolist() if not info.is_dir()
        }
    struct = (
        "FusionCategories/FR_1_1_0_1/"
        "FR_1_1_0_1_structconst.txt")
    members[struct] = b"1 1 1\n1 1 1\n"
    _zip(archive_path, members)


def main():
    support = b"1 1 1\n"
    duplicate_support = b"1 1 1\n1 1 1\n"
    assert ANYONWIKI._fusion_from_structconst(
        support, "primary support fixture") == (1, {(1, 1, 1): 1})
    assert INDEPENDENT._exact_struct(
        support, "independent support fixture") == (1, {(1, 1, 1): 1})
    _must_fail_integrity(lambda: ANYONWIKI._fusion_from_structconst(
        duplicate_support, "primary duplicate fixture"))
    _must_fail_integrity(lambda: INDEPENDENT._exact_struct(
        duplicate_support, "independent duplicate fixture"))

    with tempfile.TemporaryDirectory() as root:
        _fixture(root)
        registry = _registry(root)
        artifact_root = os.path.join(root, "artifacts-outside-snapshot")
        os.makedirs(artifact_root)
        # Occurrence/exact-N intake must not invoke numeric candidate methods.
        with patch.object(ANYONWIKI.ANYONWIKI, "_parse_complex", side_effect=AssertionError("numeric S read")), \
                patch.object(ANYONWIKI.ANYONWIKI, "_candidate_block", side_effect=AssertionError("rational recognition")):
            universe = ANYONWIKI.generate(root, artifact_root, registry)
        universe_path = os.path.join(artifact_root, "source_universe.json")
        _save(universe_path, universe)
        assert ANYONWIKI.replay(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry)
        summary = INDEPENDENT.replay(
            universe_path, root=root, artifact_root=artifact_root,
            source_registry=registry)
        assert summary == {
            "source_item_count": 14,
            "source_record_count": 5,
            "based_ring_record_count": 1,
            "modular_data_record_count": 1,
            "listed_categorification_record_count": 1,
            "aggregate_categorification_record_count": 2,
            "shared_categorification_locator_count": 1,
            "listed_only_categorification_locator_count": 0,
            "aggregate_only_categorification_locator_count": 1,
        }
        records = {record["record_id"]: record
                   for record in universe["body"]["records"]}
        assert "anyonwiki:listed-categorification:FR_1_1_0_1:1_1_1" in records
        archive_only = records[
            "anyonwiki:aggregate-categorification:FR_1_1_0_1:2_0_1"]
        assert any(
            diagnostic["code"] ==
            "AGGREGATE_OCCURRENCE_NOT_IN_INDIVIDUAL_CATEGORY_TABLE"
            for diagnostic in archive_only["source_diagnostics"])
        assert any(
            diagnostic["code"] == "SOURCE_HEXAGON_PAYLOAD_ABSENT"
            for diagnostic in archive_only["source_diagnostics"])

        mapping_path = next(
            mapping["artifact"]["file"]
            for mapping in archive_only["comparison_mappings"]
            if mapping["state"] == "AVAILABLE")
        with open(os.path.join(artifact_root, mapping_path), "ab") as handle:
            handle.write(b" ")
        _must_fail(lambda: INDEPENDENT.replay(
            universe_path, root=root, artifact_root=artifact_root,
            source_registry=registry))

        changed_registry = copy.deepcopy(registry)
        changed_registry["sources"]["anyonwiki"][
            "public_membership_snapshot"]["sha256"] = "f" * 64
        with tempfile.TemporaryDirectory() as rejected:
            _must_fail(lambda: ANYONWIKI.generate(
                root, rejected, changed_registry))

    # Unsupported numeric tokens and a mathematically invalid N remain source
    # occurrences. Intake is neither numeric recognition nor category validity;
    # the default numeric reader still refuses each of these inputs.
    for filename, raw in (("qdims.csv", "unrecognized,1\n"),
                          ("smat_1.csv", "unrecognized\n"),
                          ("multtab.csv", "1,1,1,2\n")):
        with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as artifacts:
            _fixture(root)
            ring = os.path.join(root, "data", "FusionRings", "FR_1_1_0_1")
            _write(os.path.join(ring, filename), raw)
            registry = _registry(root)
            universe = ANYONWIKI.generate(root, artifacts, registry)
            location = os.path.join(artifacts, "source_universe.json")
            _save(location, universe)
            replay = INDEPENDENT.replay(location, root=root,
                artifact_root=artifacts, source_registry=registry)
            assert replay["source_record_count"] == 5
            based, = [record for record in universe["body"]["records"]
                      if record["record_kind"] == "based_ring_record"]
            mapping, = [row for row in based["comparison_mappings"] if row["state"] == "AVAILABLE"]
            with open(os.path.join(artifacts, mapping["artifact"]["file"])) as stream:
                coefficients = json.load(stream)["body"]["invariants"]["fusion_tensor"]["coefficients"]
            assert coefficients == [["1", "1", "1", 2 if filename == "multtab.csv" else 1]]
            _must_fail(lambda: ANYONWIKI.ANYONWIKI.parse_ring(ring))

    # An expanded NumericCategories duplicate is a source-integrity residual,
    # not a fusion coefficient of multiplicity two.  Exercise both complete
    # source-universe reconstructions rather than only the scalar parsers.
    with tempfile.TemporaryDirectory() as root:
        _fixture(root)
        struct_path = os.path.join(
            root, "data", "NumericCategories", "FR_1_1_0_1",
            "FR_1_1_0_1_structconst.txt")
        _write(struct_path, duplicate_support)
        duplicate_registry = _registry(root)
        with tempfile.TemporaryDirectory() as rejected:
            _must_fail_integrity(lambda: ANYONWIKI.generate(
                root, rejected, duplicate_registry))
        _must_fail_integrity(lambda: INDEPENDENT._expected_records(root))

    # The separately preserved aggregate occurrence channel has the same
    # support-list semantics and must fail closed independently.
    with tempfile.TemporaryDirectory() as root:
        _fixture(root)
        _replace_aggregate_struct_with_duplicate(root)
        duplicate_registry = _registry(root)
        with tempfile.TemporaryDirectory() as rejected:
            _must_fail_integrity(lambda: ANYONWIKI.generate(
                root, rejected, duplicate_registry))
        _must_fail_integrity(lambda: INDEPENDENT._expected_records(root))

    # A complete record-page tree is not a bag of optional rendering files:
    # every page must correspond to exactly one listed based-ring record.
    with tempfile.TemporaryDirectory() as root:
        _fixture(root)
        _write(os.path.join(
            root, "pages", "FRPages", "FR_2_1_0_1.md"), b"# orphan\n")
        orphan_registry = _registry(root)
        with tempfile.TemporaryDirectory() as rejected:
            _must_fail(lambda: ANYONWIKI.generate(
                root, rejected, orphan_registry))
        _must_fail(lambda: INDEPENDENT._expected_records(root))

    print(
        "source_universe_anyonwiki_test=PASS public-list and aggregate "
        "occurrence preservation, exact-N mappings, complete item accounting, "
        "exact ring-page membership, independent replay, duplicate-support "
        "fail-closure, and mutation fail-closure")


if __name__ == "__main__":
    main()
