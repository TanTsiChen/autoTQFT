"""Proposal-only all-root migration-universe manifest for ADR 0023.

The current repository scan is one development instance, not the final
migration universe.  This module defines the stronger portable mechanism:

* a content-bound registry enumerates every required semantic surface type,
  every admitted root-scanner profile, and every admitted format-validator
  profile;
* a manifest names logical roots, never machine paths;
* each root is bound by a portable complete-tree digest;
* a versioned format-aware scanner classifies every regular file exactly once;
* every semantic occurrence receives a domain-separated content identity;
* the manifest embeds each complete scan identity and the complete aggregate
  item-set digest; and
* a consumer resolves the logical roots, recomputes the snapshots, reruns the
  scanners, and byte-compares the resulting identities.

Digests are integrity addresses, not evidence.  The indexed-bundle scanner
therefore dispatches a registered format validator for every data file.  That
validator must return the complete exact semantic item list, not a success
flag.  Missing roots, changed bytes, extra or omitted files, unknown formats,
unknown surfaces, incomplete required-surface coverage, changed scanner
results, and incomplete item accounting all fail closed.

The committed registries remain ``proposal-only``.  This module does not
release a migration universe, assign a disposition, remint an identity, or
write the product database.
"""

import hashlib
import os
import re
import unicodedata
from collections import Counter
from collections.abc import Mapping
from types import MappingProxyType

import canonical_identity as CI
import identity_domain_registry as IDR
import kb_identity_v2 as K2


SURFACE_REGISTRY_BODY_SCHEMA = "migration-surface-registry-body@v1"
SURFACE_INDEX_SCHEMA = "migration-surface-index@v1"
FORMAT_SCAN_RESULT_SCHEMA = "migration-format-scan-result@v1"
UNIVERSE_ITEM_BODY_SCHEMA = "migration-universe-item-body@v1"
ROOT_SCAN_SCHEMA = "migration-root-scan@v1"
ROOT_SCAN_BODY_SCHEMA = "migration-root-scan-body@v1"
MANIFEST_SCHEMA = "migration-universe-manifest@v1"
MANIFEST_BODY_SCHEMA = "migration-universe-manifest-body@v1"

TREE_ALGORITHM = "autotqft-tree-sha256-nul@v1"
ROOT_KIND = "directory_tree"
INDEXED_SCANNER_PROFILE = "indexed-exact-surface-bundle@v1"
INDEX_PATH = "surface-index.json"

IDENTITY_DOMAIN_REGISTRY_SHA256 = (
    "59630fd7729056299c6cf48e0031178b"
    "5c5a1212344720b841e708db63d67439")
SURFACE_REGISTRY_SHA256 = (
    "01c77947a4bd2d150b2615b84dac1f52a"
    "ee413f2d69711f04b3a36837d27cf65")

_HERE = os.path.dirname(os.path.abspath(__file__))
_SURFACE_REGISTRY_PATH = os.path.join(
    _HERE, "migration_surface_registry_proposal.json")
_IDENTITY_DOMAIN_REGISTRY = IDR.load_registry(
    IDR.proposal_registry_path(),
    expected_sha256=IDENTITY_DOMAIN_REGISTRY_SHA256,
    require_released=False)

_ROOT_ID = re.compile(r"^[a-z][a-z0-9._-]*$")
_NAME = re.compile(r"^[a-z][a-z0-9._@/-]*$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_SAFE_PATH = re.compile(
    r"^(?!/)(?!.*//)(?!.*(?:^|/)\.{1,2}(?:/|$))"
    r"(?!.*\\)(?!.*\/$)(?!.*[\x00-\x1f\x7f]).+$")

ROOT_ROLES = frozenset({
    "authoritative_canon",
    "authoritative_reference",
    "historical_archive",
    "diagnostic_scope",
})
RELEASE_ROLES = frozenset({
    "canonical_scientific_record",
    "canonical_scientific_reference",
    "campaign_scientific_reference",
    "historical_record",
    "diagnostic_reference",
    "test_fixture",
})


def _profile(object_kind, identity_profile, equivalence_ruleset):
    return MappingProxyType({
        "object_kind": object_kind,
        "identity_profile": identity_profile,
        "equivalence_ruleset": equivalence_ruleset,
    })


_SURFACE_REGISTRY_PROFILE = _profile(
    "migration_surface_registry",
    SURFACE_REGISTRY_BODY_SCHEMA,
    "exact-surface-and-scanner-registry@v1")
_ROOT_SCAN_PROFILE = _profile(
    "migration_root_scan",
    ROOT_SCAN_BODY_SCHEMA,
    "complete-file-classification-and-exact-item-scan@v1")
_ITEM_PROFILE = _profile(
    "migration_universe_item",
    UNIVERSE_ITEM_BODY_SCHEMA,
    "exact-scanner-item-content@v1")
_MANIFEST_PROFILE = _profile(
    "migration_universe_manifest",
    MANIFEST_BODY_SCHEMA,
    "all-root-exact-snapshot-and-scan@v1")


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _mint_registered(profile, payload):
    return IDR.mint_registered_identity(
        _IDENTITY_DOMAIN_REGISTRY,
        profile,
        payload,
        expected_registry_sha256=IDENTITY_DOMAIN_REGISTRY_SHA256)


def _validate_registered(profile, identity):
    return IDR.validate_registered_identity(
        _IDENTITY_DOMAIN_REGISTRY,
        profile,
        identity,
        expected_registry_sha256=IDENTITY_DOMAIN_REGISTRY_SHA256)


def _require_name(value, label):
    if not isinstance(value, str) or not _NAME.fullmatch(value):
        raise ValueError("%s is invalid" % label)
    return value


def _require_root_id(value):
    if not isinstance(value, str) or not _ROOT_ID.fullmatch(value):
        raise ValueError("migration root ID is invalid")
    return value


def _require_safe_path(value):
    if not isinstance(value, str) or not _SAFE_PATH.fullmatch(value):
        raise ValueError("migration surface path is not portable")
    return value


def _canonical_name_set(values, label, *, allow_empty=False):
    if not isinstance(values, (list, tuple)):
        raise ValueError("%s must be an array" % label)
    result = []
    for value in values:
        result.append(_require_name(value, label))
    result = sorted(result)
    if (not allow_empty and not result) or len(result) != len(set(result)):
        raise ValueError("%s is empty or duplicated" % label)
    return result


def _validate_canonical_name_set(values, label, *, allow_empty=False):
    canonical = _canonical_name_set(
        values, label, allow_empty=allow_empty)
    if canonical != values:
        raise ValueError("%s is not canonically ordered" % label)
    return values


def validate_surface_registry_payload(
        payload, *, require_released=False):
    required = {
        "activation", "format_profiles", "registry_version",
        "scanner_profiles", "schema", "surface_types",
    }
    if (
            not isinstance(payload, dict) or
            set(payload) != required or
            payload.get("schema") != SURFACE_REGISTRY_BODY_SCHEMA or
            payload.get("activation") not in {
                "proposal-only", "released"} or
            not isinstance(payload.get("registry_version"), str) or
            not re.fullmatch(
                r"autotqft-migration-surfaces@[a-z0-9.-]+",
                payload["registry_version"]) or
            not isinstance(payload.get("surface_types"), list) or
            not payload["surface_types"] or
            not isinstance(payload.get("format_profiles"), list) or
            not payload["format_profiles"] or
            not isinstance(payload.get("scanner_profiles"), list) or
            not payload["scanner_profiles"]):
        raise ValueError(
            "invalid migration surface-registry payload")
    if require_released and payload["activation"] != "released":
        raise ValueError(
            "proposal migration surface registry has no product authority")

    surface_names = []
    required_names = []
    for entry in payload["surface_types"]:
        if (
                not isinstance(entry, dict) or
                set(entry) != {
                    "required_at_genesis", "surface_type"} or
                not isinstance(entry.get("required_at_genesis"), bool)):
            raise ValueError("invalid migration surface-type entry")
        name = _require_name(
            entry.get("surface_type"), "migration surface type")
        surface_names.append(name)
        if entry["required_at_genesis"]:
            required_names.append(name)
    if (
            surface_names != sorted(surface_names) or
            len(surface_names) != len(set(surface_names))):
        raise ValueError(
            "migration surface types are duplicated or unordered")

    profile_names = []
    admitted_union = set()
    for entry in payload["scanner_profiles"]:
        if (
                not isinstance(entry, dict) or
                set(entry) != {
                    "admitted_surface_types", "index_schema",
                    "profile"} or
                entry.get("index_schema") != SURFACE_INDEX_SCHEMA):
            raise ValueError(
                "invalid migration scanner-profile entry")
        profile = _require_name(
            entry.get("profile"), "migration scanner profile")
        admitted = _validate_canonical_name_set(
            entry.get("admitted_surface_types"),
            "admitted migration surface types")
        if not set(admitted) <= set(surface_names):
            raise ValueError(
                "scanner admits an unregistered migration surface")
        profile_names.append(profile)
        admitted_union.update(admitted)
    if (
            profile_names != sorted(profile_names) or
            len(profile_names) != len(set(profile_names))):
        raise ValueError(
            "migration scanner profiles are duplicated or unordered")
    if admitted_union != set(surface_names):
        raise ValueError(
            "migration surface registry leaves a surface unscannable")

    format_names = []
    format_union = set()
    for entry in payload["format_profiles"]:
        if (
                not isinstance(entry, dict) or
                set(entry) != {
                    "admitted_surface_types", "profile",
                    "result_schema"} or
                entry.get("result_schema") != FORMAT_SCAN_RESULT_SCHEMA):
            raise ValueError(
                "invalid migration format-profile entry")
        profile = _require_name(
            entry.get("profile"), "migration format profile")
        admitted = _validate_canonical_name_set(
            entry.get("admitted_surface_types"),
            "format-admitted migration surface types")
        if not set(admitted) <= set(surface_names):
            raise ValueError(
                "format profile admits an unregistered migration surface")
        format_names.append(profile)
        format_union.update(admitted)
    if (
            format_names != sorted(format_names) or
            len(format_names) != len(set(format_names))):
        raise ValueError(
            "migration format profiles are duplicated or unordered")
    if format_union != set(surface_names):
        raise ValueError(
            "migration surface registry leaves a surface without "
            "an admitted format")
    if not required_names:
        raise ValueError(
            "migration surface registry has no required genesis surface")
    CI.canonical_bytes(payload)
    return payload


def _surface_registry_file_bytes(payload):
    validate_surface_registry_payload(payload)
    return CI.canonical_bytes(payload) + b"\n"


def load_surface_registry(
        path=_SURFACE_REGISTRY_PATH, *,
        expected_sha256=SURFACE_REGISTRY_SHA256,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        payload = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError(
            "migration surface registry is not UTF-8") from exc
    validate_surface_registry_payload(
        payload, require_released=require_released)
    if raw != _surface_registry_file_bytes(payload):
        raise ValueError(
            "migration surface registry is not canonical exact JSON line")
    if (
            not isinstance(expected_sha256, str) or
            not _SHA256.fullmatch(expected_sha256) or
            hashlib.sha256(raw).hexdigest() != expected_sha256):
        raise ValueError(
            "migration surface registry differs from its bound digest")
    return payload


_SURFACE_REGISTRY = load_surface_registry()


def surface_registry_identity(
        registry=_SURFACE_REGISTRY, *, require_released=False):
    validate_surface_registry_payload(
        registry, require_released=require_released)
    if _surface_registry_file_bytes(registry) != open(
            _SURFACE_REGISTRY_PATH, "rb").read():
        raise ValueError(
            "in-memory migration surface registry differs from "
            "the bound proposal")
    return _mint_registered(
        _SURFACE_REGISTRY_PROFILE, _copy_exact(registry))


def _surface_registry_maps(registry):
    validate_surface_registry_payload(registry)
    all_surfaces = {
        entry["surface_type"]
        for entry in registry["surface_types"]
    }
    required = {
        entry["surface_type"]
        for entry in registry["surface_types"]
        if entry["required_at_genesis"]
    }
    scanners = {
        entry["profile"]: set(entry["admitted_surface_types"])
        for entry in registry["scanner_profiles"]
    }
    formats = {
        entry["profile"]: set(entry["admitted_surface_types"])
        for entry in registry["format_profiles"]
    }
    return all_surfaces, required, scanners, formats


def _file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def directory_snapshot(root):
    """Return the portable complete-tree identity and exact regular-file map."""
    root = os.path.realpath(os.path.abspath(root))
    if not os.path.isdir(root):
        raise ValueError(
            "migration root is missing or is not a directory")
    entries = []
    path_kinds = {}
    files = {}

    def portable(path):
        relative = os.path.relpath(path, root)
        if os.sep != "/":
            relative = relative.replace(os.sep, "/")
        if os.altsep:
            relative = relative.replace(os.altsep, "/")
        relative = unicodedata.normalize("NFC", relative)
        _require_safe_path(relative)
        return relative

    def add(kind, relative, digest=None):
        if relative in path_kinds:
            raise ValueError(
                "migration root has colliding portable paths")
        path_kinds[relative] = kind
        entries.append((relative, kind, digest))

    for directory, names, filenames in os.walk(
            root, topdown=True, followlinks=False):
        names.sort()
        for name in names:
            path = os.path.join(directory, name)
            if os.path.islink(path):
                raise ValueError(
                    "migration roots may not contain symbolic links")
            if not os.path.isdir(path):
                raise ValueError(
                    "migration root contains a non-directory entry")
            add("D", portable(path))
        for name in sorted(filenames):
            path = os.path.join(directory, name)
            if os.path.islink(path):
                raise ValueError(
                    "migration roots may not contain symbolic links")
            if not os.path.isfile(path):
                raise ValueError(
                    "migration roots may contain only regular files")
            relative = portable(path)
            digest = _file_sha256(path)
            add("F", relative, digest)
            files[relative] = {
                "absolute_path": path,
                "sha256": digest,
            }
    if not files:
        raise ValueError("migration root is structurally empty")
    tree = hashlib.sha256()
    for relative, kind, digest in sorted(entries):
        tree.update(kind.encode("ascii"))
        tree.update(b"\0")
        tree.update(relative.encode("utf-8"))
        if kind == "F":
            tree.update(b"\0")
            tree.update(digest.encode("ascii"))
        tree.update(b"\n")
    snapshot = {
        "kind": ROOT_KIND,
        "algorithm": TREE_ALGORITHM,
        "file_count": len(files),
        "sha256": tree.hexdigest(),
    }
    return snapshot, files


def _validate_snapshot(snapshot):
    if (
            not isinstance(snapshot, dict) or
            set(snapshot) != {
                "algorithm", "file_count", "kind", "sha256"} or
            snapshot.get("kind") != ROOT_KIND or
            snapshot.get("algorithm") != TREE_ALGORITHM or
            not isinstance(snapshot.get("file_count"), int) or
            isinstance(snapshot.get("file_count"), bool) or
            snapshot["file_count"] <= 0 or
            not isinstance(snapshot.get("sha256"), str) or
            not _SHA256.fullmatch(snapshot["sha256"])):
        raise ValueError("invalid migration-root snapshot")
    return snapshot


def mint_universe_item(
        *, root_id, path, locator, surface_type,
        claim_profile, release_role, source_claim):
    _require_root_id(root_id)
    _require_safe_path(path)
    _require_name(surface_type, "migration item surface type")
    _require_name(claim_profile, "migration item claim profile")
    if (
            not isinstance(locator, str) or
            not locator.startswith("/") or
            "\x00" in locator or
            release_role not in RELEASE_ROLES):
        raise ValueError("invalid migration-universe item coordinates")
    body = {
        "schema": UNIVERSE_ITEM_BODY_SCHEMA,
        "root_id": root_id,
        "path": path,
        "locator": locator,
        "surface_type": surface_type,
        "claim_profile": claim_profile,
        "release_role": release_role,
        "source_claim": _copy_exact(source_claim),
    }
    identity = _mint_registered(_ITEM_PROFILE, body)
    validate_universe_item(identity)
    return identity


def validate_universe_item(identity):
    _validate_registered(_ITEM_PROFILE, identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "root_id", "path", "locator",
                "surface_type", "claim_profile", "release_role",
                "source_claim"} or
            body.get("schema") != UNIVERSE_ITEM_BODY_SCHEMA):
        raise ValueError("invalid migration-universe item body")
    _require_root_id(body["root_id"])
    _require_safe_path(body["path"])
    _require_name(
        body["surface_type"], "migration item surface type")
    _require_name(
        body["claim_profile"], "migration item claim profile")
    if (
            not isinstance(body["locator"], str) or
            not body["locator"].startswith("/") or
            "\x00" in body["locator"] or
            body["release_role"] not in RELEASE_ROLES):
        raise ValueError("invalid migration-universe item coordinates")
    CI.canonical_bytes(body["source_claim"])
    return identity


def _validate_item_spec(spec, surface_types):
    if (
            not isinstance(spec, dict) or
            set(spec) != {
                "claim_profile", "locator", "release_role",
                "source_claim", "surface_type"} or
            spec.get("surface_type") not in surface_types or
            spec.get("release_role") not in RELEASE_ROLES or
            not isinstance(spec.get("locator"), str) or
            not spec["locator"].startswith("/") or
            "\x00" in spec["locator"]):
        raise ValueError(
            "invalid indexed migration semantic item")
    _require_name(
        spec["claim_profile"], "indexed claim profile")
    CI.canonical_bytes(spec["source_claim"])
    return spec


def _scan_document(identity):
    return {
        "schema": ROOT_SCAN_SCHEMA,
        "scan_id": identity["id"],
        "canonical_identity": identity,
    }


def _validate_classification(classification):
    if (
            not isinstance(classification, dict) or
            set(classification) != {
                "format_profile", "item_ids", "path",
                "sha256", "surface_types"}):
        raise ValueError(
            "invalid migration file classification")
    _require_safe_path(classification["path"])
    _require_name(
        classification["format_profile"],
        "migration format profile")
    if (
            not isinstance(classification["sha256"], str) or
            not _SHA256.fullmatch(classification["sha256"])):
        raise ValueError(
            "migration file classification has an invalid digest")
    _validate_canonical_name_set(
        classification["surface_types"],
        "classification surface types",
        allow_empty=True)
    item_ids = classification["item_ids"]
    if (
            not isinstance(item_ids, list) or
            item_ids != sorted(item_ids) or
            len(item_ids) != len(set(item_ids)) or
            any(
                not isinstance(item_id, str) or
                not re.fullmatch(
                    r"MUI2-sha256-[0-9a-f]{64}", item_id)
                for item_id in item_ids)):
        raise ValueError(
            "classification item IDs are invalid or unordered")
    return classification


def validate_root_scan(
        document, surface_registry=_SURFACE_REGISTRY, *,
        expected_root_id=None, expected_scanner_profile=None,
        expected_snapshot=None, expected_surface_types=None,
        actual_files=None):
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "scan_id", "canonical_identity"} or
            document.get("schema") != ROOT_SCAN_SCHEMA):
        raise ValueError("invalid migration root-scan document")
    identity = document["canonical_identity"]
    _validate_registered(_ROOT_SCAN_PROFILE, identity)
    if document["scan_id"] != identity["id"]:
        raise ValueError(
            "migration root-scan address/preimage mismatch")
    body = identity["payload"]
    required = {
        "schema", "root_id", "scanner_profile", "snapshot",
        "surface_types", "classifications", "items",
        "item_counts",
    }
    if (
            not isinstance(body, dict) or
            set(body) != required or
            body.get("schema") != ROOT_SCAN_BODY_SCHEMA):
        raise ValueError("invalid migration root-scan body")
    _require_root_id(body["root_id"])
    _require_name(
        body["scanner_profile"], "migration scanner profile")
    _validate_snapshot(body["snapshot"])
    _validate_canonical_name_set(
        body["surface_types"], "root-scan surface types")

    all_surfaces, _required, scanner_profiles, format_profiles = (
        _surface_registry_maps(surface_registry))
    admitted = scanner_profiles.get(body["scanner_profile"])
    if admitted is None:
        raise ValueError(
            "migration root scan uses an unregistered scanner profile")
    if not set(body["surface_types"]) <= admitted:
        raise ValueError(
            "migration root scan claims a surface outside its profile")
    if not set(body["surface_types"]) <= all_surfaces:
        raise ValueError(
            "migration root scan claims an unknown surface")

    classifications = body["classifications"]
    if not isinstance(classifications, list) or not classifications:
        raise ValueError(
            "migration root scan has no file classifications")
    for classification in classifications:
        _validate_classification(classification)
        if classification["path"] == INDEX_PATH:
            if (
                    classification["format_profile"] !=
                        SURFACE_INDEX_SCHEMA or
                    classification["surface_types"] or
                    classification["item_ids"]):
                raise ValueError(
                    "migration surface-index classification is not exact")
        else:
            if not classification["surface_types"]:
                raise ValueError(
                    "migration data-file classification has no surface")
            admitted_format_surfaces = format_profiles.get(
                classification["format_profile"])
            if admitted_format_surfaces is None:
                raise ValueError(
                    "migration root scan uses an unregistered "
                    "format profile")
            if not set(classification["surface_types"]) <= (
                    admitted_format_surfaces):
                raise ValueError(
                    "migration root-scan format does not admit "
                    "its surfaces")
    if sum(
            row["path"] == INDEX_PATH
            for row in classifications) != 1:
        raise ValueError(
            "migration root scan must classify one exact surface index")
    if classifications != sorted(
            classifications, key=lambda row: row["path"]):
        raise ValueError(
            "migration file classifications are unordered")
    by_path = {
        row["path"]: row for row in classifications
    }
    if len(by_path) != len(classifications):
        raise ValueError(
            "migration file is classified more than once")
    observed_surfaces = set().union(*(
        set(row["surface_types"]) for row in classifications))
    if observed_surfaces != set(body["surface_types"]):
        raise ValueError(
            "root-scan declared surfaces differ from file classifications")

    items = body["items"]
    if not isinstance(items, list):
        raise ValueError("migration root-scan items must be an array")
    item_by_id = {}
    item_ids_by_path = {}
    counts = Counter()
    for item in items:
        validate_universe_item(item)
        item_body = item["payload"]
        if (
                item_body["root_id"] != body["root_id"] or
                item_body["path"] not in by_path or
                item_body["surface_type"] not in
                    by_path[item_body["path"]]["surface_types"]):
            raise ValueError(
                "migration item is outside its root classification")
        if item["id"] in item_by_id:
            raise ValueError(
                "migration root scan contains duplicate items")
        item_by_id[item["id"]] = item
        item_ids_by_path.setdefault(
            item_body["path"], []).append(item["id"])
        counts[item_body["surface_type"]] += 1
    if items != sorted(
            items, key=lambda item: item["id"]):
        raise ValueError("migration root-scan items are unordered")
    for path, classification in by_path.items():
        expected_ids = sorted(item_ids_by_path.get(path, []))
        if classification["item_ids"] != expected_ids:
            raise ValueError(
                "file classification does not bind its exact items")
    expected_counts = {
        surface_type: counts.get(surface_type, 0)
        for surface_type in body["surface_types"]
    }
    if body["item_counts"] != expected_counts:
        raise ValueError(
            "migration root-scan item counts are inconsistent")

    if actual_files is not None:
        if set(by_path) != set(actual_files):
            raise ValueError(
                "migration root scan does not classify every file exactly once")
        for path, actual in actual_files.items():
            if by_path[path]["sha256"] != actual["sha256"]:
                raise ValueError(
                    "migration root file changed after classification")
    if expected_root_id is not None and body["root_id"] != expected_root_id:
        raise ValueError("migration root-scan root ID mismatch")
    if (
            expected_scanner_profile is not None and
            body["scanner_profile"] != expected_scanner_profile):
        raise ValueError(
            "migration root-scan profile mismatch")
    if (
            expected_snapshot is not None and
            body["snapshot"] != expected_snapshot):
        raise ValueError(
            "migration root-scan snapshot mismatch")
    if (
            expected_surface_types is not None and
            body["surface_types"] != list(expected_surface_types)):
        raise ValueError(
            "migration root-scan surface-set mismatch")
    return document


def indexed_surface_bundle_scanner(format_validators):
    """Build the registered complete-file scanner for indexed root bundles."""
    if not isinstance(format_validators, Mapping):
        raise ValueError(
            "format validator registry must be a mapping")

    def scan(
            *, root_id, root_path, snapshot,
            declared_surface_types, surface_registry):
        _require_root_id(root_id)
        _validate_snapshot(snapshot)
        declared_surface_types = _canonical_name_set(
            declared_surface_types,
            "declared migration surfaces")
        _all, _required, _scanners, format_profiles = (
            _surface_registry_maps(surface_registry))
        _snapshot, files = directory_snapshot(root_path)
        if _snapshot != snapshot:
            raise ValueError(
                "migration root changed before scanner execution")
        index_file = files.get(INDEX_PATH)
        if index_file is None:
            raise ValueError(
                "indexed migration root lacks surface-index.json")
        raw_index = open(index_file["absolute_path"], "rb").read()
        if hashlib.sha256(raw_index).hexdigest() != index_file["sha256"]:
            raise ValueError(
                "migration surface index changed after root snapshot")
        try:
            index = CI.loads_exact_json(raw_index.decode("utf-8"))
        except UnicodeDecodeError as exc:
            raise ValueError(
                "migration surface index is not UTF-8") from exc
        if CI.canonical_bytes(index) != raw_index:
            raise ValueError(
                "migration surface index is not canonical exact JSON")
        if (
                not isinstance(index, dict) or
                set(index) != {"files", "schema"} or
                index.get("schema") != SURFACE_INDEX_SCHEMA or
                not isinstance(index.get("files"), list)):
            raise ValueError(
                "invalid migration surface-index document")
        rows = index["files"]
        if rows != sorted(rows, key=lambda row: row.get("path", "")):
            raise ValueError(
                "migration surface-index files are unordered")
        indexed_paths = []
        classifications = [{
            "path": INDEX_PATH,
            "sha256": index_file["sha256"],
            "format_profile": SURFACE_INDEX_SCHEMA,
            "surface_types": [],
            "item_ids": [],
        }]
        items = []
        for row in rows:
            if (
                    not isinstance(row, dict) or
                    set(row) != {
                        "format_profile", "items", "path",
                        "surface_types"}):
                raise ValueError(
                    "invalid migration surface-index file row")
            path = _require_safe_path(row["path"])
            if path == INDEX_PATH:
                raise ValueError(
                    "surface index cannot classify itself")
            surface_types = _validate_canonical_name_set(
                row["surface_types"],
                "indexed file surface types")
            if not set(surface_types) <= set(
                    declared_surface_types):
                raise ValueError(
                    "indexed file claims an undeclared surface")
            format_profile = _require_name(
                row["format_profile"],
                "indexed format profile")
            admitted_format_surfaces = format_profiles.get(
                format_profile)
            if admitted_format_surfaces is None:
                raise ValueError(
                    "indexed file uses an unregistered format profile")
            if not set(surface_types) <= admitted_format_surfaces:
                raise ValueError(
                    "indexed format profile does not admit its surfaces")
            if not isinstance(row["items"], list):
                raise ValueError(
                    "indexed semantic items must be an array")
            if row["items"] != sorted(
                    row["items"], key=CI.canonical_json):
                raise ValueError(
                    "indexed semantic items are not canonically ordered")
            for spec in row["items"]:
                _validate_item_spec(spec, surface_types)
            file_entry = files.get(path)
            if file_entry is None:
                raise ValueError(
                    "surface index names a missing root file")
            validator = format_validators.get(format_profile)
            if not callable(validator):
                raise ValueError(
                    "indexed surface format has no registered implementation")
            raw = open(file_entry["absolute_path"], "rb").read()
            if hashlib.sha256(raw).hexdigest() != file_entry["sha256"]:
                raise ValueError(
                    "migration surface file changed after root snapshot")
            result = validator(
                raw,
                path=path,
                surface_types=_copy_exact(surface_types),
                expected_items=_copy_exact(row["items"]))
            expected = {
                "schema": FORMAT_SCAN_RESULT_SCHEMA,
                "format_profile": format_profile,
                "surface_types": surface_types,
                "items": row["items"],
                "complete": True,
            }
            if result != expected:
                raise ValueError(
                    "format validator did not return the complete "
                    "exact semantic item set")
            file_items = [
                mint_universe_item(
                    root_id=root_id,
                    path=path,
                    locator=spec["locator"],
                    surface_type=spec["surface_type"],
                    claim_profile=spec["claim_profile"],
                    release_role=spec["release_role"],
                    source_claim=spec["source_claim"])
                for spec in row["items"]
            ]
            items.extend(file_items)
            classifications.append({
                "path": path,
                "sha256": file_entry["sha256"],
                "format_profile": format_profile,
                "surface_types": surface_types,
                "item_ids": sorted(
                    item["id"] for item in file_items),
            })
            indexed_paths.append(path)
        final_snapshot, final_files = directory_snapshot(root_path)
        if (
                final_snapshot != snapshot or
                {
                    path: entry["sha256"]
                    for path, entry in final_files.items()
                } != {
                    path: entry["sha256"]
                    for path, entry in files.items()
                }):
            raise ValueError(
                "migration root changed during scanner execution")
        if (
                len(indexed_paths) != len(set(indexed_paths)) or
                set(indexed_paths) != set(files) - {INDEX_PATH}):
            raise ValueError(
                "migration surface index does not classify every root file")

        classifications.sort(key=lambda row: row["path"])
        items.sort(key=lambda item: item["id"])
        observed_surfaces = sorted(set().union(*(
            set(row["surface_types"])
            for row in classifications)))
        if observed_surfaces != declared_surface_types:
            raise ValueError(
                "declared migration surfaces are not all represented")
        counts = Counter(
            item["payload"]["surface_type"] for item in items)
        body = {
            "schema": ROOT_SCAN_BODY_SCHEMA,
            "root_id": root_id,
            "scanner_profile": INDEXED_SCANNER_PROFILE,
            "snapshot": snapshot,
            "surface_types": declared_surface_types,
            "classifications": classifications,
            "items": items,
            "item_counts": {
                surface_type: counts.get(surface_type, 0)
                for surface_type in declared_surface_types
            },
        }
        identity = _mint_registered(_ROOT_SCAN_PROFILE, body)
        document = _scan_document(identity)
        validate_root_scan(
            document,
            surface_registry,
            expected_root_id=root_id,
            expected_scanner_profile=INDEXED_SCANNER_PROFILE,
            expected_snapshot=snapshot,
            expected_surface_types=declared_surface_types,
            actual_files=files)
        return document

    return scan


def _resolve_root(root_id, root_resolver):
    if root_resolver is None:
        raise ValueError(
            "migration universe requires a logical-root resolver")
    try:
        value = (
            root_resolver(root_id)
            if callable(root_resolver)
            else root_resolver[root_id])
    except (KeyError, TypeError) as exc:
        raise ValueError(
            "migration universe root is absent") from exc
    if not isinstance(value, (str, os.PathLike)):
        raise ValueError(
            "migration root resolver returned an invalid path")
    path = os.path.realpath(os.path.abspath(os.fspath(value)))
    if not os.path.isdir(path):
        raise ValueError(
            "migration universe root is absent")
    return path


def _scanner_callable(profile, scanner_registry):
    scanner = (
        scanner_registry.get(profile)
        if isinstance(scanner_registry, Mapping)
        else None)
    if not callable(scanner):
        raise ValueError(
            "migration root scanner profile has no registered implementation")
    return scanner


def _validate_root_declaration(
        declaration, surface_registry):
    if (
            not isinstance(declaration, dict) or
            set(declaration) != {
                "root_id", "root_kind", "root_role",
                "scanner_profile", "surface_types"} or
            declaration.get("root_kind") != ROOT_KIND or
            declaration.get("root_role") not in ROOT_ROLES):
        raise ValueError(
            "invalid migration root declaration")
    _require_root_id(declaration["root_id"])
    profile = _require_name(
        declaration["scanner_profile"],
        "migration scanner profile")
    surfaces = _canonical_name_set(
        declaration["surface_types"],
        "declared migration root surfaces")
    _all, _required, scanners, _formats = _surface_registry_maps(
        surface_registry)
    admitted = scanners.get(profile)
    if admitted is None:
        raise ValueError(
            "migration root uses an unregistered scanner profile")
    if not set(surfaces) <= admitted:
        raise ValueError(
            "migration root declares a surface outside its scanner profile")
    result = dict(declaration)
    result["surface_types"] = surfaces
    return result


def _manifest_document(identity):
    return {
        "schema": MANIFEST_SCHEMA,
        "manifest_id": identity["id"],
        "canonical_identity": identity,
    }


def _manifest_items_from_roots(roots):
    items = []
    for root in roots:
        items.extend(
            root["scan"]["canonical_identity"]["payload"]["items"])
    if len({item["id"] for item in items}) != len(items):
        raise ValueError(
            "migration universe contains duplicate item identities")
    return sorted(items, key=lambda item: item["id"])


def _item_set_digest(items):
    return hashlib.sha256(
        CI.canonical_bytes(items)).hexdigest()


def _surface_root_counts(roots, all_surfaces):
    counts = Counter(
        surface
        for root in roots
        for surface in root["surface_types"])
    return {
        surface: counts.get(surface, 0)
        for surface in sorted(all_surfaces)
    }


def build_manifest(
        declarations, *, root_resolver, scanner_registry,
        surface_registry=_SURFACE_REGISTRY,
        activation="proposal-only"):
    """Build one immutable all-root proposal after complete scans."""
    validate_surface_registry_payload(surface_registry)
    if (
            activation not in {"proposal-only", "released"} or
            activation == "released" and
            surface_registry["activation"] != "released"):
        raise ValueError(
            "proposal registry cannot build a released migration manifest")
    if not isinstance(declarations, (list, tuple)) or not declarations:
        raise ValueError(
            "migration universe requires nonempty root declarations")
    canonical_declarations = [
        _validate_root_declaration(
            declaration, surface_registry)
        for declaration in declarations
    ]
    canonical_declarations.sort(key=lambda row: row["root_id"])
    root_ids = [row["root_id"] for row in canonical_declarations]
    if len(root_ids) != len(set(root_ids)):
        raise ValueError("migration root IDs are duplicated")

    roots = []
    resolved_paths = set()
    for declaration in canonical_declarations:
        root_id = declaration["root_id"]
        root_path = _resolve_root(root_id, root_resolver)
        if root_path in resolved_paths:
            raise ValueError(
                "two logical migration roots resolve to one directory")
        resolved_paths.add(root_path)
        snapshot, files = directory_snapshot(root_path)
        scanner = _scanner_callable(
            declaration["scanner_profile"], scanner_registry)
        scan = scanner(
            root_id=root_id,
            root_path=root_path,
            snapshot=snapshot,
            declared_surface_types=declaration["surface_types"],
            surface_registry=surface_registry)
        validate_root_scan(
            scan,
            surface_registry,
            expected_root_id=root_id,
            expected_scanner_profile=
                declaration["scanner_profile"],
            expected_snapshot=snapshot,
            expected_surface_types=
                declaration["surface_types"],
            actual_files=files)
        roots.append({
            **declaration,
            "snapshot": snapshot,
            "scan": _copy_exact(scan),
        })

    all_surfaces, required_surfaces, _scanners, _formats = (
        _surface_registry_maps(surface_registry))
    observed = set().union(*(
        set(root["surface_types"]) for root in roots))
    missing = required_surfaces - observed
    if missing:
        raise ValueError(
            "migration universe omits required surface types: "
            + ", ".join(sorted(missing)))
    items = _manifest_items_from_roots(roots)
    body = {
        "schema": MANIFEST_BODY_SCHEMA,
        "activation": activation,
        "surface_registry":
            K2.canonical_identity_reference(
                surface_registry_identity(surface_registry)),
        "roots": roots,
        "surface_root_counts":
            _surface_root_counts(roots, all_surfaces),
        "n_items": len(items),
        "item_set_sha256": _item_set_digest(items),
    }
    identity = _mint_registered(_MANIFEST_PROFILE, body)
    document = _manifest_document(identity)
    validate_manifest(
        document,
        root_resolver=root_resolver,
        scanner_registry=scanner_registry,
        surface_registry=surface_registry)
    return document


def _validate_manifest_root_static(root, surface_registry):
    declaration = _validate_root_declaration(
        {
            key: root[key]
            for key in (
                "root_id", "root_kind", "root_role",
                "scanner_profile", "surface_types")
        },
        surface_registry)
    if set(root) != {
            "root_id", "root_kind", "root_role", "scanner_profile",
            "surface_types", "snapshot", "scan"}:
        raise ValueError("invalid migration manifest root entry")
    if declaration != {
            key: root[key] for key in declaration}:
        raise ValueError(
            "migration manifest root surfaces are not canonical")
    _validate_snapshot(root["snapshot"])
    validate_root_scan(
        root["scan"],
        surface_registry,
        expected_root_id=root["root_id"],
        expected_scanner_profile=root["scanner_profile"],
        expected_snapshot=root["snapshot"],
        expected_surface_types=root["surface_types"])
    return root


def validate_manifest(
        document, *, root_resolver=None, scanner_registry=None,
        surface_registry=_SURFACE_REGISTRY,
        require_released=False):
    """Validate static manifest closure and optionally replay every root."""
    validate_surface_registry_payload(surface_registry)
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "manifest_id", "canonical_identity"} or
            document.get("schema") != MANIFEST_SCHEMA):
        raise ValueError(
            "invalid migration-universe manifest document")
    identity = document["canonical_identity"]
    _validate_registered(_MANIFEST_PROFILE, identity)
    if document["manifest_id"] != identity["id"]:
        raise ValueError(
            "migration-universe manifest address/preimage mismatch")
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "surface_registry",
                "roots", "surface_root_counts", "n_items",
                "item_set_sha256"} or
            body.get("schema") != MANIFEST_BODY_SCHEMA or
            body.get("activation") not in {
                "proposal-only", "released"} or
            not isinstance(body.get("roots"), list) or
            not body["roots"] or
            not isinstance(body.get("n_items"), int) or
            isinstance(body.get("n_items"), bool) or
            body["n_items"] < 0 or
            not isinstance(body.get("item_set_sha256"), str) or
            not _SHA256.fullmatch(body["item_set_sha256"])):
        raise ValueError(
            "invalid migration-universe manifest body")
    if require_released and body["activation"] != "released":
        raise ValueError(
            "proposal migration universe has no genesis authority")
    if require_released and (
            root_resolver is None or scanner_registry is None):
        raise ValueError(
            "released migration-universe validation requires full "
            "root and scanner replay")

    expected_registry_identity = surface_registry_identity(
        surface_registry,
        require_released=require_released)
    K2.validate_identity_reference(
        body["surface_registry"],
        resolver={
            expected_registry_identity["id"]:
                expected_registry_identity})
    if not CI.compare_identity_for_write(
            expected_registry_identity,
            body["surface_registry"]["canonical_identity"]):
        raise ValueError(
            "manifest binds a different migration surface registry")

    for root in body["roots"]:
        _validate_manifest_root_static(root, surface_registry)
    if body["roots"] != sorted(
            body["roots"], key=lambda root: root["root_id"]):
        raise ValueError("migration manifest roots are unordered")
    root_ids = [root["root_id"] for root in body["roots"]]
    if len(root_ids) != len(set(root_ids)):
        raise ValueError("migration manifest root IDs are duplicated")
    all_surfaces, required_surfaces, _scanners, _formats = (
        _surface_registry_maps(surface_registry))
    observed = set().union(*(
        set(root["surface_types"]) for root in body["roots"]))
    missing = required_surfaces - observed
    if missing:
        raise ValueError(
            "migration universe omits required surface types: "
            + ", ".join(sorted(missing)))
    expected_counts = _surface_root_counts(
        body["roots"], all_surfaces)
    if body["surface_root_counts"] != expected_counts:
        raise ValueError(
            "migration manifest surface-root counts are inconsistent")
    items = _manifest_items_from_roots(body["roots"])
    if (
            body["n_items"] != len(items) or
            body["item_set_sha256"] != _item_set_digest(items)):
        raise ValueError(
            "migration manifest aggregate item binding is inconsistent")

    replay_requested = (
        root_resolver is not None or scanner_registry is not None)
    if replay_requested and (
            root_resolver is None or scanner_registry is None):
        raise ValueError(
            "migration-universe replay requires both root and "
            "scanner registries")
    if replay_requested:
        resolved_paths = set()
        for root in body["roots"]:
            root_path = _resolve_root(
                root["root_id"], root_resolver)
            if root_path in resolved_paths:
                raise ValueError(
                    "two logical migration roots resolve to one directory")
            resolved_paths.add(root_path)
            snapshot, files = directory_snapshot(root_path)
            if snapshot != root["snapshot"]:
                raise ValueError(
                    "migration universe root snapshot changed")
            scanner = _scanner_callable(
                root["scanner_profile"], scanner_registry)
            replay = scanner(
                root_id=root["root_id"],
                root_path=root_path,
                snapshot=snapshot,
                declared_surface_types=root["surface_types"],
                surface_registry=surface_registry)
            validate_root_scan(
                replay,
                surface_registry,
                expected_root_id=root["root_id"],
                expected_scanner_profile=
                    root["scanner_profile"],
                expected_snapshot=snapshot,
                expected_surface_types=root["surface_types"],
                actual_files=files)
            if not CI.compare_identity_for_write(
                    root["scan"]["canonical_identity"],
                    replay["canonical_identity"]):
                raise ValueError(
                    "migration root scanner replay changed exact output")
    return document


def universe_items(manifest):
    validate_manifest(manifest)
    return _copy_exact(_manifest_items_from_roots(
        manifest["canonical_identity"]["payload"]["roots"]))


def validate_item_accounting(manifest, accounted_item_ids):
    """Require an external disposition/remint layer to name every item once."""
    items = universe_items(manifest)
    expected = sorted(item["id"] for item in items)
    if (
            not isinstance(accounted_item_ids, list) or
            any(not isinstance(item_id, str) for item_id in
                accounted_item_ids) or
            accounted_item_ids != sorted(accounted_item_ids) or
            len(accounted_item_ids) != len(set(accounted_item_ids))):
        raise ValueError(
            "migration-universe item accounting is not a canonical set")
    if accounted_item_ids != expected:
        missing = len(set(expected) - set(accounted_item_ids))
        extra = len(set(accounted_item_ids) - set(expected))
        raise ValueError(
            "migration-universe item accounting differs from the "
            "manifest (%d missing, %d extra)" % (missing, extra))
    return accounted_item_ids
