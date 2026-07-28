"""Synthetic and mutation controls for the online GHY universe replayer."""

import os
import tempfile

import gen_sources_manifest as SOURCE_MANIFEST
import ghy_online_capture as CAPTURE
import source_universe_ghy_independent as INDEPENDENT
import source_universe_ghy_online as GHY


BASE = "https://www.math.ksu.edu/~gerald/voas/mtc/"


def _listing(*locators):
    return ("<html>%s</html>\n" % "".join(
        '<a href="%s.html">%s</a>' % (locator, locator)
        for locator in locators)).encode("ascii")


def _std(record_id, rank, weights, central_charge):
    return ("""%%id
%s
%%central_charge
%s
%%simple
%%%%number
%s
%%%%weights
%s
%%source
synthetic control
""" % (record_id, central_charge, rank, weights)).encode("ascii")


def _m(record_id, rank, weights, central_charge):
    return (
        'voaM = "mtc"["id"["%s"], "central_charge"["%s"], '
        '"simple"["number"["%s"], "weights"["%s"]]]\n'
        % (record_id, central_charge, rank, weights)).encode("ascii")


def _html(record_id, rank, weights, central_charge):
    return (
        "<html><LI><B>mtc</B><UL><LI><B>id</B>"
        "<UL><LI><A href=x>%s</A></UL>"
        "<LI><B>central_charge</B><UL><LI>%s</UL>"
        "<LI><B>simple</B><UL><LI><B>number</B><UL><LI>%s</UL>"
        "<LI><B>weights</B><UL><LI>%s</UL></UL>"
        "</UL></html>\n" % (
            record_id, central_charge, rank, weights)
    ).encode("ascii")


def _table():
    locators = ("alias", "conflict", "good", "missing", "rankbad")
    table = {}
    for name in (
            "index.html", "mtc-bycc.html", "mtc-bydisc.html",
            "mtc-bylevel.html", "mtc-byrank.html"):
        table[BASE + name] = (200, BASE + name, _listing(*locators))
    table[BASE + "glossary.txt"] = (
        200, BASE + "glossary.txt", b"synthetic glossary\n")

    records = {
        "good": (
            _html("good", 2, "0, 1/2", "1/2"),
            _m("good", 2, "0, 1/2", "1/2"),
            _std("good", 2, "0, 1/2", "1/2")),
        "alias": (
            _html("declared-id", 3, "0, 1/3, 2/3", "2"),
            _m("declared-id", 3, "0, 1/3, 2/3", "2"),
            _std("declared-id", 3, "0, 1/3, 2/3", "2")),
        "conflict": (
            _html("conflict", 2, "0, 1/2, 1/2", "1"),
            _m("conflict", 2, "0, 1/2", "1"),
            _std("conflict", 2, "0, 1/2", "2")),
        "rankbad": (
            _html("rankbad", 2, "0, 1/2, 1/2", "1"),
            _m("rankbad", 2, "0, 1/2, 1/2", "1"),
            _std("rankbad", 2, "0, 1/2, 1/2", "1")),
    }
    suffixes = (".html", ".m", ".std")
    for locator, bodies in records.items():
        for suffix, body in zip(suffixes, bodies):
            url = BASE + locator + suffix
            table[url] = (200, url, body)
    for suffix in suffixes:
        url = BASE + "missing" + suffix
        table[url] = (404, url, b"not found\n")
    return table


def _fetch(url, **_kwargs):
    return _table()[url]


def _clock():
    values = iter(("2026-07-28T13:00:00Z", "2026-07-28T13:00:01Z"))
    return lambda: next(values)


def _registry(root):
    digest, count, suffixes = SOURCE_MANIFEST.portable_tree_identity(root)
    return {
        "schema": "sources-manifest@v3",
        "sources": {
            "gannon_hoehn": {
                "tree_root_contract": {
                    "id": "gannon-hoehn-online-capture-root@test"},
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
    raise AssertionError("invalid online GHY source universe was accepted")


def main():
    orbit_m = GHY._parse_m_bytes(
        b'voaM="mtc"["id"["orbit", "alias"], "simpleorbits"['
        b'"orbit"["number"["2"], "weights"["0"]], '
        b'"orbit"["number"["1"], "weights"["1/2"]]]]\n')
    assert orbit_m["ids"] == ["orbit", "alias"]
    assert orbit_m["rank"] == 3 and "c" not in orbit_m
    orbit_std = GHY._parse_std_bytes(b"""%id
orbit
%simpleorbits
%%orbit
%%%number
2
%%%weights
0
%%orbit
%%%number
1
%%%weights
1/2
""")
    assert orbit_std["rank"] == 3 and orbit_std["weights"] == (
        orbit_m["weights"])

    with tempfile.TemporaryDirectory() as parent:
        capture_root = os.path.join(parent, "capture")
        CAPTURE.capture(
            capture_root, fetcher=_fetch, clock=_clock(),
            transport_parallelism=2)
        registry = _registry(capture_root)
        with tempfile.TemporaryDirectory() as artifact_root:
            universe = GHY.generate(capture_root, artifact_root, registry)
            universe_path = os.path.join(artifact_root, "universe.json")
            GHY._write_json(universe_path, universe)
            assert GHY.replay(
                universe, capture_root=capture_root,
                artifact_root=artifact_root, source_registry=registry)
            assert INDEPENDENT.replay(
                universe_path, capture_root=capture_root,
                artifact_root=artifact_root, source_registry=registry) == {
                    "source_item_count": 22,
                    "source_record_count": 5,
                    "parsed_record_count": 2,
                    "field_absent_record_count": 1,
                    "parse_unresolved_record_count": 2,
                }
            assert universe["body"]["enumeration"] == {
                "entire_pinned_snapshot": True,
                "source_item_accounting_complete": True,
                "source_local_record_identity_preserved": True,
                "deduplicated_before_accounting": False,
                "source_item_count": 22,
                "source_record_count": 5,
                "unresolved_source_item_count": 0,
                "unresolved_source_record_count": 3,
            }
            by_locator = {
                record["source_locator"]: record
                for record in universe["body"]["records"]
            }
            assert by_locator["good"]["parse_state"] == "SOURCE_PRESENT_PARSED"
            assert by_locator["alias"]["record_id"].endswith(":alias")
            assert {
                assertion["value"]
                for assertion in by_locator["alias"][
                    "source_identity_assertions"]
            } == {"declared-id"}
            assert by_locator["missing"]["parse_state"] == "SOURCE_FIELD_ABSENT"
            assert by_locator["conflict"]["parse_state"] == (
                "SOURCE_PARSE_UNRESOLVED")
            assert by_locator["rankbad"]["parse_state"] == (
                "SOURCE_PARSE_UNRESOLVED")
            assert all(
                mapping["state"] == "UNAVAILABLE"
                for mapping in by_locator["missing"]["comparison_mappings"])
            assert any(
                diagnostic["code"] == "MACHINE_EXACT_FIELDS_DISAGREE"
                for diagnostic in by_locator["conflict"]["source_diagnostics"])

            first_artifact = next(
                mapping["artifact"]["file"]
                for record in universe["body"]["records"]
                for mapping in record["comparison_mappings"]
                if mapping["state"] == "AVAILABLE")
            with open(os.path.join(artifact_root, first_artifact), "ab") as handle:
                handle.write(b" ")
            _must_fail(lambda: GHY.replay(
                universe, capture_root=capture_root,
                artifact_root=artifact_root, source_registry=registry))

        with open(os.path.join(capture_root, "extra"), "wb") as handle:
            handle.write(b"extra")
        changed_registry = _registry(capture_root)
        _must_fail(lambda: GHY.generate(
            capture_root, tempfile.mkdtemp(dir=parent), changed_registry))

    print(
        "source_universe_ghy_online_test=PASS listing-derived identity, all "
        "response accounting, exact mapping replay, alias preservation, "
        "missing-record retention, and machine-conflict fail-closure")


if __name__ == "__main__":
    main()
