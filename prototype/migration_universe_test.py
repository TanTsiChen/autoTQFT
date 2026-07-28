"""Zero-omission controls for the ADR 0023 all-root migration universe."""

import copy
import hashlib
import json
import os
import shutil
import tempfile

import jsonschema

import canonical_identity as CI
import migration_universe as U


HERE = os.path.dirname(os.path.abspath(__file__))
FORMAT_PROFILE = "exact-claim-list-control@v1"
DATA_SCHEMA = "migration-surface-control@v1"


def rejects(function, label, contains=None):
    try:
        function()
    except (ValueError, CI.IdentityCollisionError) as exc:
        if contains is not None:
            assert contains in str(exc), (label, exc)
        return
    raise AssertionError(
        "invalid migration universe accepted: " + label)


def _spec(surface_type):
    role = {
        "campaign_exclusion_registry":
            "campaign_scientific_reference",
        "diagnostic_and_test_fixture": "test_fixture",
        "entry_membership": "canonical_scientific_reference",
        "evidence_event_log": "canonical_scientific_record",
        "external_validation_annex": "canonical_scientific_reference",
        "historical_audit_history": "historical_record",
        "normalized_record_history": "canonical_scientific_record",
        "realization_canon": "canonical_scientific_record",
        "realization_correspondence":
            "canonical_scientific_reference",
        "spine_parent_and_relation":
            "canonical_scientific_reference",
        "theory_canon": "canonical_scientific_record",
    }[surface_type]
    return {
        "surface_type": surface_type,
        "claim_profile": surface_type + "@control-v1",
        "locator": "/claims/0",
        "release_role": role,
        "source_claim": {
            "schema": "migration-source-claim-control@v1",
            "surface_type": surface_type,
            "token": "exact-" + surface_type,
        },
    }


def _write(path, raw):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(raw)


def _build_bundle(root, surfaces):
    rows = []
    for surface_type in sorted(surfaces):
        path = surface_type + ".json"
        spec = _spec(surface_type)
        document = {
            "schema": DATA_SCHEMA,
            "claims": [spec],
        }
        _write(
            os.path.join(root, path),
            CI.canonical_bytes(document))
        rows.append({
            "path": path,
            "format_profile": FORMAT_PROFILE,
            "surface_types": [surface_type],
            "items": [spec],
        })
    index = {
        "schema": U.SURFACE_INDEX_SCHEMA,
        "files": rows,
    }
    _write(
        os.path.join(root, U.INDEX_PATH),
        CI.canonical_bytes(index))
    return index


def _exact_claim_validator(
        raw, *, path, surface_types, expected_items):
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("control surface is not UTF-8") from exc
    if (
            CI.canonical_bytes(document) != raw or
            not isinstance(document, dict) or
            set(document) != {"schema", "claims"} or
            document.get("schema") != DATA_SCHEMA or
            document.get("claims") != expected_items or
            sorted({
                item["surface_type"]
                for item in document["claims"]}) != surface_types or
            not path.endswith(".json")):
        raise ValueError(
            "format control did not exhaust the exact claim list")
    return {
        "schema": U.FORMAT_SCAN_RESULT_SCHEMA,
        "format_profile": FORMAT_PROFILE,
        "surface_types": surface_types,
        "items": expected_items,
        "complete": True,
    }


def _declaration(root_id, role, surfaces):
    return {
        "root_id": root_id,
        "root_kind": U.ROOT_KIND,
        "root_role": role,
        "scanner_profile": U.INDEXED_SCANNER_PROFILE,
        "surface_types": sorted(surfaces),
    }


def _remint_changed_scan(document):
    body = copy.deepcopy(
        document["canonical_identity"]["payload"])
    old_item = body["items"][0]
    old_body = old_item["payload"]
    changed_claim = copy.deepcopy(old_body["source_claim"])
    changed_claim["scanner_mutation_control"] = True
    body["items"][0] = U.mint_universe_item(
        root_id=old_body["root_id"],
        path=old_body["path"],
        locator=old_body["locator"],
        surface_type=old_body["surface_type"],
        claim_profile=old_body["claim_profile"],
        release_role=old_body["release_role"],
        source_claim=changed_claim)
    body["items"].sort(key=lambda item: item["id"])
    for classification in body["classifications"]:
        classification["item_ids"] = sorted(
            item["id"]
            for item in body["items"]
            if item["payload"]["path"] == classification["path"])
    identity = U._mint_registered(U._ROOT_SCAN_PROFILE, body)
    changed = U._scan_document(identity)
    U.validate_root_scan(changed)
    return changed


def main():
    schema = json.load(open(os.path.join(
        HERE,
        "schemas",
        "migration_universe_v1_proposal.schema.json")))
    jsonschema.Draft202012Validator.check_schema(schema)
    registry = U.load_surface_registry()
    U.validate_surface_registry_payload(registry)
    jsonschema.validate(registry, schema)
    assert [
        entry["profile"]
        for entry in registry["format_profiles"]
    ] == [FORMAT_PROFILE]
    assert hashlib.sha256(open(
        os.path.join(
            HERE,
            "migration_surface_registry_proposal.json"),
        "rb").read()).hexdigest() == U.SURFACE_REGISTRY_SHA256
    assert U.surface_registry_identity()["namespace"] == "MSR"

    all_surfaces = [
        entry["surface_type"]
        for entry in registry["surface_types"]
    ]
    first_surfaces = all_surfaces[:6]
    second_surfaces = all_surfaces[6:]
    format_validators = {
        FORMAT_PROFILE: _exact_claim_validator,
    }
    base_scanner = U.indexed_surface_bundle_scanner(
        format_validators)
    scanners = {
        U.INDEXED_SCANNER_PROFILE: base_scanner,
    }

    with tempfile.TemporaryDirectory() as temporary:
        first_root = os.path.join(temporary, "root-a")
        second_root = os.path.join(temporary, "root-b")
        os.makedirs(first_root)
        os.makedirs(second_root)
        first_index = _build_bundle(first_root, first_surfaces)
        second_index = _build_bundle(second_root, second_surfaces)
        declarations = [
            _declaration(
                "realization-and-record-roots",
                "authoritative_canon",
                second_surfaces),
            _declaration(
                "theory-and-history-roots",
                "authoritative_reference",
                first_surfaces),
        ]
        roots = {
            "theory-and-history-roots": first_root,
            "realization-and-record-roots": second_root,
        }
        manifest = U.build_manifest(
            declarations,
            root_resolver=roots,
            scanner_registry=scanners)
        U.validate_manifest(
            manifest,
            root_resolver=roots,
            scanner_registry=scanners)
        jsonschema.validate(manifest, schema)
        payload = manifest["canonical_identity"]["payload"]
        assert payload["activation"] == "proposal-only"
        assert payload["n_items"] == len(all_surfaces)
        assert set(payload["surface_root_counts"]) == set(
            all_surfaces)
        assert all(
            payload["surface_root_counts"][surface] == 1
            for surface in all_surfaces)
        for root in payload["roots"]:
            jsonschema.validate(root["scan"], schema)
        items = U.universe_items(manifest)
        assert len(items) == len(all_surfaces)
        assert {
            item["payload"]["surface_type"]
            for item in items} == set(all_surfaces)
        item_ids = sorted(item["id"] for item in items)
        assert U.validate_item_accounting(
            manifest, item_ids) == item_ids
        assert temporary not in CI.canonical_json(manifest)

        static_unknown_body = copy.deepcopy(
            payload["roots"][0]["scan"][
                "canonical_identity"]["payload"])
        next(
            row for row in static_unknown_body["classifications"]
            if row["path"] != U.INDEX_PATH
        )["format_profile"] = "unregistered-static-format@v1"
        static_unknown_scan = U._scan_document(
            U._mint_registered(
                U._ROOT_SCAN_PROFILE, static_unknown_body))
        rejects(
            lambda: U.validate_root_scan(static_unknown_scan),
            "self-consistent scan envelope uses unknown format",
            "unregistered format profile")

        # A byte-identical bundle may move to another machine path without
        # changing any manifest or item identity.
        moved_parent = os.path.join(temporary, "moved")
        os.makedirs(moved_parent)
        moved_first = os.path.join(moved_parent, "a")
        moved_second = os.path.join(moved_parent, "b")
        shutil.copytree(first_root, moved_first)
        shutil.copytree(second_root, moved_second)
        moved_roots = {
            "theory-and-history-roots": moved_first,
            "realization-and-record-roots": moved_second,
        }
        U.validate_manifest(
            manifest,
            root_resolver=moved_roots,
            scanner_registry=scanners)
        moved_manifest = U.build_manifest(
            list(reversed(declarations)),
            root_resolver=moved_roots,
            scanner_registry=scanners)
        assert moved_manifest == manifest

        rejects(
            lambda: U.validate_manifest(
                manifest, require_released=True),
            "proposal manifest used for genesis",
            "no genesis authority")
        rejects(
            lambda: U.load_surface_registry(
                expected_sha256="0" * 64),
            "changed surface-registry binding",
            "bound digest")
        rejects(
            lambda: U.load_surface_registry(
                require_released=True),
            "proposal surface registry used as released",
            "no product authority")

        missing_roots = dict(roots)
        missing_roots.pop("realization-and-record-roots")
        rejects(
            lambda: U.validate_manifest(
                manifest,
                root_resolver=missing_roots,
                scanner_registry=scanners),
            "missing authoritative root",
            "root is absent")

        changed_path = os.path.join(
            first_root, first_surfaces[0] + ".json")
        original = open(changed_path, "rb").read()
        _write(changed_path, b"{}")
        rejects(
            lambda: U.validate_manifest(
                manifest,
                root_resolver=roots,
                scanner_registry=scanners),
            "changed authoritative root bytes",
            "snapshot changed")
        _write(changed_path, original)

        extra_path = os.path.join(first_root, "unclassified.json")
        _write(extra_path, CI.canonical_bytes({
            "schema": DATA_SCHEMA,
            "claims": [],
        }))
        rejects(
            lambda: U.build_manifest(
                declarations,
                root_resolver=roots,
                scanner_registry=scanners),
            "new unclassified root file",
            "does not classify every root file")
        os.unlink(extra_path)

        omitted_declarations = [declarations[1]]
        rejects(
            lambda: U.build_manifest(
                omitted_declarations,
                root_resolver=roots,
                scanner_registry=scanners),
            "required surface-root omission",
            "omits required surface types")

        unknown_declaration = copy.deepcopy(declarations)
        unknown_declaration[0]["scanner_profile"] = (
            "unknown-root-scanner@v1")
        rejects(
            lambda: U.build_manifest(
                unknown_declaration,
                root_resolver=roots,
                scanner_registry=scanners),
            "unknown root scanner profile",
            "unregistered scanner profile")

        rejects(
            lambda: U.build_manifest(
                declarations,
                root_resolver={
                    "theory-and-history-roots": second_root,
                    "realization-and-record-roots": second_root,
                },
                scanner_registry=scanners),
            "two logical roots resolve to one directory",
            "resolve to one directory")

        duplicate_snapshot_root = os.path.join(
            temporary, "same-content-distinct-provenance")
        shutil.copytree(first_root, duplicate_snapshot_root)
        duplicate_declarations = [
            declarations[1],
            _declaration(
                "duplicate-theory-root",
                "diagnostic_scope",
                first_surfaces),
            declarations[0],
        ]
        duplicate_roots = {
            **roots,
            "duplicate-theory-root": duplicate_snapshot_root,
        }
        duplicate_manifest = U.build_manifest(
            duplicate_declarations,
            root_resolver=duplicate_roots,
            scanner_registry=scanners)
        U.validate_manifest(
            duplicate_manifest,
            root_resolver=duplicate_roots,
            scanner_registry=scanners)
        duplicate_payload = duplicate_manifest[
            "canonical_identity"]["payload"]
        assert len(duplicate_payload["roots"]) == 3
        assert (
            duplicate_payload["n_items"] ==
            len(all_surfaces) + len(first_surfaces))
        assert all(
            duplicate_payload["surface_root_counts"][surface] == 2
            for surface in first_surfaces)

        no_format_scanner = U.indexed_surface_bundle_scanner({})
        rejects(
            lambda: U.build_manifest(
                declarations,
                root_resolver=roots,
                scanner_registry={
                    U.INDEXED_SCANNER_PROFILE:
                        no_format_scanner,
                }),
            "unregistered surface format",
            "no registered implementation")

        caller_selected_format = copy.deepcopy(first_index)
        caller_selected_format["files"][0]["format_profile"] = (
            "caller-selected-format@v1")
        _write(
            os.path.join(first_root, U.INDEX_PATH),
            CI.canonical_bytes(caller_selected_format))
        rejects(
            lambda: U.build_manifest(
                declarations,
                root_resolver=roots,
                scanner_registry={
                    U.INDEXED_SCANNER_PROFILE:
                        U.indexed_surface_bundle_scanner({
                            FORMAT_PROFILE: _exact_claim_validator,
                            "caller-selected-format@v1":
                                _exact_claim_validator,
                        }),
                }),
            "caller supplies an unregistered format implementation",
            "unregistered format profile")
        _write(
            os.path.join(first_root, U.INDEX_PATH),
            CI.canonical_bytes(first_index))

        rejects(
            lambda: U.mint_universe_item(
                root_id="bad-path-control",
                path="ambiguous\nrecord.json",
                locator="/claims/0",
                surface_type=all_surfaces[0],
                claim_profile="path-control@v1",
                release_role="test_fixture",
                source_claim={"schema": "path-control@v1"}),
            "tree serialization delimiter in a portable path",
            "not portable")

        mutation_path = os.path.join(
            first_root, first_surfaces[0] + ".json")
        mutation_original = open(mutation_path, "rb").read()
        mutated = [False]

        def mutating_validator(
                raw, *, path, surface_types, expected_items):
            result = _exact_claim_validator(
                raw,
                path=path,
                surface_types=surface_types,
                expected_items=expected_items)
            if (
                    not mutated[0] and
                    path == first_surfaces[0] + ".json"):
                mutated[0] = True
                _write(mutation_path, raw + b"\n")
            return result

        rejects(
            lambda: U.build_manifest(
                declarations,
                root_resolver=roots,
                scanner_registry={
                    U.INDEXED_SCANNER_PROFILE:
                        U.indexed_surface_bundle_scanner({
                            FORMAT_PROFILE: mutating_validator,
                        }),
                }),
            "root bytes mutate during exact scan",
            "changed during scanner execution")
        _write(mutation_path, mutation_original)

        def incomplete_validator(
                raw, *, path, surface_types, expected_items):
            _exact_claim_validator(
                raw,
                path=path,
                surface_types=surface_types,
                expected_items=expected_items)
            return {
                "schema": U.FORMAT_SCAN_RESULT_SCHEMA,
                "format_profile": FORMAT_PROFILE,
                "surface_types": surface_types,
                "items": [],
                "complete": True,
            }

        rejects(
            lambda: U.build_manifest(
                declarations,
                root_resolver=roots,
                scanner_registry={
                    U.INDEXED_SCANNER_PROFILE:
                        U.indexed_surface_bundle_scanner({
                            FORMAT_PROFILE:
                                incomplete_validator,
                        }),
                }),
            "format validator omits a semantic item",
            "complete exact semantic item set")

        # The root scanner itself is content-bound: an otherwise structurally
        # valid alternate result is not interchangeable with the manifest scan.
        def changed_scanner(**kwargs):
            return _remint_changed_scan(
                base_scanner(**kwargs))

        rejects(
            lambda: U.validate_manifest(
                manifest,
                root_resolver=roots,
                scanner_registry={
                    U.INDEXED_SCANNER_PROFILE:
                        changed_scanner,
                }),
            "scanner output changes under the same profile",
            "scanner replay changed exact output")

        rejects(
            lambda: U.validate_item_accounting(
                manifest, item_ids[:-1]),
            "one universe item omitted from dispositions",
            "1 missing")
        rejects(
            lambda: U.validate_item_accounting(
                manifest,
                sorted(item_ids + [
                    "MUI2-sha256-" + "0" * 64])),
            "extra disposition outside universe",
            "1 extra")
        rejects(
            lambda: U.validate_item_accounting(
                manifest, list(reversed(item_ids))),
            "noncanonical item accounting order",
            "not a canonical set")

        # Removing an item only from the index is caught by the format parser,
        # even though the index remains valid canonical JSON and gets rehashed.
        changed_index = copy.deepcopy(first_index)
        changed_index["files"][0]["items"] = []
        _write(
            os.path.join(first_root, U.INDEX_PATH),
            CI.canonical_bytes(changed_index))
        rejects(
            lambda: U.build_manifest(
                declarations,
                root_resolver=roots,
                scanner_registry=scanners),
            "index omits a claim still present in source bytes",
            "did not exhaust the exact claim list")
        _write(
            os.path.join(first_root, U.INDEX_PATH),
            CI.canonical_bytes(first_index))

        # A root index cannot invent an unregistered semantic surface.
        invented = copy.deepcopy(second_index)
        invented["files"][0]["surface_types"] = [
            "invented_surface"]
        invented["files"][0]["items"][0][
            "surface_type"] = "invented_surface"
        _write(
            os.path.join(second_root, U.INDEX_PATH),
            CI.canonical_bytes(invented))
        rejects(
            lambda: U.build_manifest(
                declarations,
                root_resolver=roots,
                scanner_registry=scanners),
            "index invents an undeclared surface",
            "undeclared surface")
        _write(
            os.path.join(second_root, U.INDEX_PATH),
            CI.canonical_bytes(second_index))

    print(
        "migration_universe_test: all required roots and surfaces, "
        "portable complete snapshots, exact format scans, scanner replay, "
        "and zero-omission item accounting pass")


if __name__ == "__main__":
    main()
