"""Synthetic and mutation controls for the GHY source-universe replayer."""

import os
import tempfile

import gen_sources_manifest as SOURCE_MANIFEST
import source_universe_ghy as GHY


def _write(path, text):
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def _std(record_id, rank, weights, central_charge):
    return """%id
{record_id}
%central_charge
{central_charge}
%simple
%%number
{rank}
%%weights
{weights}
%source
synthetic control
""".format(
        record_id=record_id, rank=rank, weights=weights,
        central_charge=central_charge)


def _m(record_id, rank, weights, central_charge):
    return (
        'voaM = "mtc"["id"["%s"], "central_charge"["%s"], '
        '"simple"["number"["%s"], "weights"["%s"]]]\n'
        % (record_id, central_charge, rank, weights))


def _html(record_id):
    return (
        "<html><LI><B>mtc</B><UL><LI><B>id</B>"
        "<UL><LI><A href=x>%s</A></UL></UL></html>\n" % record_id)


def _registry(root):
    digest, count, suffixes = SOURCE_MANIFEST.portable_tree_identity(root)
    return {
        "schema": "sources-manifest@v3",
        "sources": {
            "gannon_hoehn": {
                "tree_root_contract": {"id": "synthetic-ghy-tree@test"},
                "tree_sha256": digest,
                "n_files": count,
                "file_suffix_counts": suffixes,
            },
        },
    }


def _must_fail(action):
    try:
        action()
    except ValueError:
        return
    raise AssertionError("invalid GHY source reconstruction was accepted")


def main():
    with tempfile.TemporaryDirectory() as source_root:
        _write(os.path.join(source_root, "alias.std"), _std(
            "declared-id", 2, "0, 1/2", "1/2"))
        _write(os.path.join(source_root, "alias.m"), _m(
            "declared-id", 2, "0, 1/2", "1/2"))
        _write(os.path.join(source_root, "alias.html"), _html("declared-id"))

        _write(os.path.join(source_root, "m-only.m"), _m(
            "m-only", 3, "0, 1/3, 2/3", "2"))
        _write(os.path.join(source_root, "m-only.html"), _html("m-only"))

        _write(os.path.join(source_root, "inconsistent.std"), _std(
            "inconsistent", 2, "0, 1/2, 1/2", "1"))
        _write(os.path.join(source_root, "inconsistent.m"), _m(
            "inconsistent", 2, "0, 1/2, 1/2", "1"))
        _write(
            os.path.join(source_root, "inconsistent.html"),
            _html("inconsistent"))

        _write(os.path.join(source_root, "index.html"), "<html>index</html>\n")
        _write(os.path.join(source_root, "glossary.txt"), "glossary\n")
        registry = _registry(source_root)

        with tempfile.TemporaryDirectory() as artifact_root:
            universe = GHY.generate(source_root, artifact_root, registry)
            assert GHY.replay(
                universe, source_root=source_root,
                artifact_root=artifact_root, source_registry=registry)
            assert universe["body"]["enumeration"] == {
                "entire_pinned_snapshot": True,
                "source_item_accounting_complete": True,
                "source_local_record_identity_preserved": True,
                "deduplicated_before_accounting": False,
                "source_item_count": 10,
                "source_record_count": 3,
                "unresolved_source_item_count": 0,
                "unresolved_source_record_count": 1,
            }
            by_locator = {
                record["source_locator"]: record
                for record in universe["body"]["records"]
            }
            assert by_locator["alias"]["record_id"].endswith("declared-id")
            assert by_locator["m-only"]["parse_state"] == "SOURCE_PRESENT_PARSED"
            assert by_locator["inconsistent"]["parse_state"] == (
                "SOURCE_PARSE_UNRESOLVED")
            assert all(
                mapping["state"] == "UNAVAILABLE"
                for mapping in by_locator["inconsistent"]["comparison_mappings"])

            _write(os.path.join(source_root, "glossary.txt"), "changed\n")
            _must_fail(lambda: GHY.replay(
                universe, source_root=source_root,
                artifact_root=artifact_root, source_registry=registry))
            _write(os.path.join(source_root, "glossary.txt"), "glossary\n")

            _write(os.path.join(source_root, "alias.m"), _m(
                "declared-id", 2, "0, 1/2", "3/2"))
            changed_registry = _registry(source_root)
            changed = GHY.generate(
                source_root, artifact_root, changed_registry)
            changed_alias = next(
                record for record in changed["body"]["records"]
                if record["source_locator"] == "alias")
            assert changed_alias["parse_state"] == "SOURCE_PARSE_UNRESOLVED"

            _write(os.path.join(source_root, "alias.m"), _m(
                "declared-id", 2, "0, 1/2", "1/2"))
            _write(os.path.join(source_root, "alias.html"), _html("other-id"))
            changed_registry = _registry(source_root)
            _must_fail(lambda: GHY.generate(
                source_root, artifact_root, changed_registry))

    print(
        "source_universe_ghy_test=PASS all files accounted, declared-id "
        "preservation, .std/.m agreement, m-only recovery, unresolved source "
        "inconsistency, tree mutation, and HTML-id fail-closure")


if __name__ == "__main__":
    main()
