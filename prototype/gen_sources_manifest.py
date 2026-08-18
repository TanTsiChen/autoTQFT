"""Build or check the hash-pinned three-external-database source manifest.

The corpora stay local and are never redistributed. The manifest records which
local snapshots are configured; it does not promote local presence to online
authenticity, complete source-row inventory, or object-level entity resolution.

Every invocation requires an explicit non-mutating or mutating action:

  python3 gen_sources_manifest.py --dry-run
  python3 gen_sources_manifest.py --check
  python3 gen_sources_manifest.py --write

Environment: ANYONWIKI_DIR, GANNONHOEHN_DIR, KAC_ARCHIVE, KAC_BIN,
KAC_SOURCE_CAPTURE, KAC_VALIDATION_DERIVED.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import tempfile
import unicodedata
import zipfile

import ghy_online_capture as GHY_CAPTURE

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
OUT = os.path.join(_REPO, "sources", "manifest.json")
KAC_QUERY_MANIFEST = os.path.join(
    _REPO, "sources", "kac_query_manifest_v2.json")
KAC_SOURCE_CAPTURE = os.path.join(
    _HERE, "fixtures", "kac_source_capture.json")
KAC_VALIDATION_DERIVED = os.path.join(
    _HERE, "fixtures", "kac_validation_derived.json")
KAC_LEGACY_REFERENCE = os.path.join(
    _HERE, "fixtures", "kac_reference.json")
KAC_GENERATOR = os.path.join(_HERE, "gen_kac_reference.py")
KAC_BACKEND = os.path.join(_HERE, "kac_backend.py")
KAC_UNIVERSE_REPLAYER = os.path.join(
    _HERE, "source_universe_kac.py")
KAC_INDEPENDENT_UNIVERSE_REPLAYER = os.path.join(
    _HERE, "source_universe_kac_independent.py")
GHY_CAPTURE_IMPLEMENTATION = os.path.join(_HERE, "ghy_online_capture.py")
GHY_UNIVERSE_REPLAYER = os.path.join(
    _HERE, "source_universe_ghy_online.py")
GHY_INDEPENDENT_UNIVERSE_REPLAYER = os.path.join(
    _HERE, "source_universe_ghy_independent.py")
ANYONWIKI_UNIVERSE_CONTRACT = os.path.join(
    _REPO, "sources", "anyonwiki_universe_manifest_v1.json")
ANYONWIKI_UNIVERSE_REPLAYER = os.path.join(
    _HERE, "source_universe_anyonwiki.py")
ANYONWIKI_INDEPENDENT_UNIVERSE_REPLAYER = os.path.join(
    _HERE, "source_universe_anyonwiki_independent.py")
ANYONWIKI_ONLINE_AUTHENTICATION = os.path.join(
    _REPO, "sources", "anyonwiki_online_authentication_v1.json")


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _tree_sha(root):
    """Hash portable directory structure and file bytes, never host paths."""
    entries = []
    relative_kinds = {}
    suffix_counts = {}

    def portable_relative(path):
        relative = os.path.relpath(path, root)
        if os.sep != "/":
            relative = relative.replace(os.sep, "/")
        if os.altsep:
            relative = relative.replace(os.altsep, "/")
        return unicodedata.normalize("NFC", relative)

    def add_entry(kind, relative, file_digest=None):
        if relative in relative_kinds:
            raise RuntimeError(
                "external source tree has colliding portable paths")
        relative_kinds[relative] = kind
        entries.append((relative, kind, file_digest))

    file_count = 0
    for dp, dns, fns in os.walk(root, topdown=True, followlinks=False):
        dns.sort()
        for dn in dns:
            directory = os.path.join(dp, dn)
            if os.path.islink(directory):
                raise RuntimeError(
                    "external source trees may not contain symbolic links")
            add_entry("D", portable_relative(directory))
        for fn in sorted(fns):
            p = os.path.join(dp, fn)
            if os.path.islink(p):
                raise RuntimeError(
                    "external source trees may not contain symbolic links")
            if not os.path.isfile(p):
                raise RuntimeError(
                    "external source trees may contain only directories and "
                    "regular files")
            add_entry("F", portable_relative(p), _sha(p))
            file_count += 1
            suffix = os.path.splitext(fn)[1].lower() or "<none>"
            suffix_counts[suffix] = suffix_counts.get(suffix, 0) + 1
    tree_digest = hashlib.sha256()
    for relative, kind, file_digest in sorted(entries):
        tree_digest.update(kind.encode("ascii"))
        tree_digest.update(b"\0")
        tree_digest.update(relative.encode("utf-8"))
        if kind == "F":
            tree_digest.update(b"\0")
            tree_digest.update(file_digest.encode("ascii"))
        tree_digest.update(b"\n")
    return (
        tree_digest.hexdigest(),
        file_count,
        dict(sorted(suffix_counts.items())),
    )


def portable_tree_identity(root):
    """Public source-local tree identity used by governed validation campaigns."""
    return _tree_sha(root)


def _zip_member_sha(archive, member):
    with zipfile.ZipFile(archive) as handle:
        names = [
            name for name in handle.namelist()
            if name == member and not name.endswith("/")
        ]
        if names != [member]:
            raise RuntimeError(
                "KAC_ARCHIVE must contain exactly one %s member" % member)
        digest = hashlib.sha256()
        with handle.open(member) as source:
            for block in iter(lambda: source.read(1 << 20), b""):
                digest.update(block)
        return digest.hexdigest()


def _json_identity(path, expected_schemas):
    if not os.path.isfile(path):
        raise RuntimeError("required repository source contract is missing")
    with open(path) as handle:
        document = json.load(handle)
    if isinstance(expected_schemas, str):
        expected_schemas = {expected_schemas}
    if document.get("schema") not in set(expected_schemas):
        raise RuntimeError(
            "repository source contract has unexpected schema: %s" % path)
    return document


def _resolve_anyonwiki(configured):
    for candidate in (
            configured,
            os.path.join(configured or "", "anyonwiki.github.io")):
        if os.path.isdir(os.path.join(candidate, "data", "FusionRings")):
            return candidate
    raise RuntimeError(
        "ANYONWIKI_DIR does not locate data/FusionRings")


def _git_head(root):
    proc = subprocess.run(
        ["git", "-C", root, "rev-parse", "HEAD"],
        capture_output=True, text=True, timeout=30, check=True)
    head = proc.stdout.strip()
    if not re.fullmatch(r"[0-9a-fA-F]{40,64}", head):
        raise RuntimeError("AnyonWiki git HEAD is not a commit hash")
    return head.lower()


def _anyonwiki_public_snapshot(root, contract, git_head):
    """Bind data, ring-detail pages, and both public membership pages."""
    data_root = os.path.join(
        root, contract["snapshot_membership"]["complete_tree"])
    tree_sha, file_count, suffixes = _tree_sha(data_root)
    record_page_root = os.path.join(
        root, contract["snapshot_membership"]["complete_record_page_tree"])
    page_tree_sha, page_file_count, page_suffixes = _tree_sha(
        record_page_root)
    membership_files = []
    for relative in contract["snapshot_membership"]["membership_files"]:
        path = os.path.join(root, relative)
        if not os.path.isfile(path) or os.path.islink(path):
            raise RuntimeError(
                "AnyonWiki membership file is absent or non-regular")
        membership_files.append({
            "path": relative,
            "byte_length": os.path.getsize(path),
            "sha256": _sha(path),
        })
    components = {
        "identity_algorithm": (
            contract["snapshot_membership"]["snapshot_identity"]),
        "git_head": git_head,
        "data_tree": {
            "root": contract["snapshot_membership"]["complete_tree"],
            "tree_sha256": tree_sha,
            "n_files": file_count,
            "file_suffix_counts": suffixes,
        },
        "record_page_tree": {
            "root": contract["snapshot_membership"][
                "complete_record_page_tree"],
            "tree_sha256": page_tree_sha,
            "n_files": page_file_count,
            "file_suffix_counts": page_suffixes,
        },
        "membership_files": membership_files,
    }
    digest = hashlib.sha256(json.dumps(
        components, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")).hexdigest()
    return components, digest


def _validate_anyonwiki_online_authentication(document, local_head):
    if (
            document.get("artifact_layer") !=
            "external_source_authentication" or
            document.get("source") != {
                "url": (
                    "https://github.com/AnyonWiki/anyonwiki.github.io.git"),
                "branch": "main",
            }
    ):
        raise RuntimeError("AnyonWiki online authentication source is stale")
    observation = document.get("observation", {})
    lines = observation.get("raw_response_lines")
    if not isinstance(lines, list) or not all(
            isinstance(line, str) and line for line in lines):
        raise RuntimeError("AnyonWiki online authentication response is absent")
    raw = ("\n".join(lines) + "\n").encode("utf-8")
    if (
            observation.get("method") !=
            "git-ls-remote-symref-over-https" or
            observation.get("raw_response_byte_length_with_terminal_lf") !=
            len(raw) or
            observation.get("raw_response_sha256_with_terminal_lf") !=
            hashlib.sha256(raw).hexdigest()
    ):
        raise RuntimeError("AnyonWiki online authentication bytes are stale")
    result = document.get("result", {})
    head = result.get("remote_head_oid")
    main = result.get("remote_main_oid")
    if (
            result.get("remote_head_symref") != "refs/heads/main" or
            not re.fullmatch(r"[0-9a-f]{40}", head or "") or
            lines != [
                "ref: refs/heads/main\tHEAD",
                "%s\tHEAD" % head,
                "%s\trefs/heads/main" % main,
            ] or
            head != main or head != local_head or
            result.get("local_snapshot_head_oid") != local_head or
            result.get("exact_oid_match") is not True or
            result.get("authentication_terminal_for_frozen_snapshot")
            is not True
    ):
        raise RuntimeError(
            "AnyonWiki local and official online commit identities differ")
    return True


def _build_manifest(
        aw, gh, kac, kac_archive, git_head_reader=None,
        query_manifest_path=KAC_QUERY_MANIFEST,
        kac_source_capture_path=KAC_SOURCE_CAPTURE,
        kac_validation_derived_path=KAC_VALIDATION_DERIVED,
        kac_legacy_reference_path=KAC_LEGACY_REFERENCE,
        kac_generator_path=KAC_GENERATOR,
        kac_backend_path=KAC_BACKEND,
        kac_universe_replayer_path=KAC_UNIVERSE_REPLAYER,
        kac_independent_universe_replayer_path=(
            KAC_INDEPENDENT_UNIVERSE_REPLAYER),
        ghy_capture_implementation_path=GHY_CAPTURE_IMPLEMENTATION,
        ghy_universe_replayer_path=GHY_UNIVERSE_REPLAYER,
        ghy_independent_universe_replayer_path=(
            GHY_INDEPENDENT_UNIVERSE_REPLAYER),
        anyonwiki_universe_contract_path=ANYONWIKI_UNIVERSE_CONTRACT,
        anyonwiki_universe_replayer_path=ANYONWIKI_UNIVERSE_REPLAYER,
        anyonwiki_independent_universe_replayer_path=(
            ANYONWIKI_INDEPENDENT_UNIVERSE_REPLAYER),
        anyonwiki_online_authentication_path=(
            ANYONWIKI_ONLINE_AUTHENTICATION)):
    """Build a complete local snapshot pin without writing it."""
    git_head_reader = _git_head if git_head_reader is None else git_head_reader
    aw = _resolve_anyonwiki(aw)
    if not gh or not os.path.isdir(gh):
        raise RuntimeError("GANNONHOEHN_DIR is not a directory")
    if not kac or not os.path.isfile(kac):
        raise RuntimeError("KAC_BIN is not a file")
    if not kac_archive or not os.path.isfile(kac_archive):
        raise RuntimeError("KAC_ARCHIVE is not a file")

    aw_contract = _json_identity(
        anyonwiki_universe_contract_path,
        "anyonwiki-source-universe-manifest@v1")
    if aw_contract.get("id") != "anyonwiki-public-record-universe-v1":
        raise RuntimeError("AnyonWiki source-universe contract ID is stale")
    if not os.path.isfile(anyonwiki_universe_replayer_path):
        raise RuntimeError("AnyonWiki source-universe replayer is missing")
    if not os.path.isfile(anyonwiki_independent_universe_replayer_path):
        raise RuntimeError(
            "AnyonWiki independent source-universe replayer is missing")
    aw_head = git_head_reader(aw)
    aw_online_authentication = _json_identity(
        anyonwiki_online_authentication_path,
        "anyonwiki-online-authentication@v1")
    _validate_anyonwiki_online_authentication(
        aw_online_authentication, aw_head)
    aw_components, aw_public_sha = _anyonwiki_public_snapshot(
        aw, aw_contract, aw_head)
    aw_data = os.path.join(aw, "data")
    aw_hash, aw_files, aw_suffixes = _tree_sha(aw_data)
    n_aw_rings = sum(
        name.startswith("FR_") and
        os.path.isdir(os.path.join(aw_data, "FusionRings", name))
        for name in os.listdir(os.path.join(aw_data, "FusionRings")))
    if not aw_files or not n_aw_rings:
        raise RuntimeError("AnyonWiki source tree is structurally empty")

    gh_hash, gh_files, gh_suffixes = _tree_sha(gh)
    if not gh_files:
        raise RuntimeError("Gannon-Hoehn source tree is structurally empty")
    try:
        ghy_capture = GHY_CAPTURE.validate_capture(gh)
    except (OSError, ValueError) as exc:
        raise RuntimeError(
            "GANNONHOEHN_DIR is not a complete replayed online capture") from exc
    if not os.path.isfile(ghy_capture_implementation_path):
        raise RuntimeError("GHY online capture implementation is missing")
    if not os.path.isfile(ghy_universe_replayer_path):
        raise RuntimeError("GHY source-universe replayer is missing")
    if not os.path.isfile(ghy_independent_universe_replayer_path):
        raise RuntimeError("GHY independent source-universe replayer is missing")
    ghy_summary = ghy_capture["body"]["enumeration"]

    archive_member = "Kac8"
    archive_member_sha = _zip_member_sha(kac_archive, archive_member)
    pristine_binary_sha = _sha(kac)
    if pristine_binary_sha != archive_member_sha:
        raise RuntimeError(
            "KAC_BIN bytes differ from the Kac8 member in KAC_ARCHIVE")
    query_manifest = _json_identity(
        query_manifest_path, "kac-query-manifest@v2")
    kac_source_capture = _json_identity(
        kac_source_capture_path, "KacSourceCapture@v1")
    if kac_source_capture.get("artifact_layer") != "external_source_capture":
        raise RuntimeError("Kac source capture has the wrong artifact layer")
    kac_validation_derived = _json_identity(
        kac_validation_derived_path, "KacValidationDerived@v1")
    if kac_validation_derived.get("artifact_layer") != "validation_derived":
        raise RuntimeError("Kac validation artifact has the wrong artifact layer")
    source_document_sha = hashlib.sha256(json.dumps(
        kac_source_capture, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")).hexdigest()
    if kac_validation_derived.get("source_capture") != {
            "schema": "KacSourceCapture@v1",
            "document_sha256": source_document_sha,
    }:
        raise RuntimeError(
            "Kac validation-derived artifact does not bind the source capture")
    if kac_validation_derived.get(
            "derivation_summary", {}).get("product_database_input") is not False:
        raise RuntimeError("Kac validation artifact is marked as product input")
    kac_legacy_reference = _json_identity(
        kac_legacy_reference_path, "KacReference@v0")
    if not os.path.isfile(kac_generator_path):
        raise RuntimeError("Kac database generator is missing")
    if not os.path.isfile(kac_backend_path):
        raise RuntimeError("Kac capture backend is missing")
    if not os.path.isfile(kac_universe_replayer_path):
        raise RuntimeError("Kac source-universe replayer is missing")
    if not os.path.isfile(kac_independent_universe_replayer_path):
        raise RuntimeError("Kac independent source-universe replayer is missing")
    expected_query_points = [
        (point["algebra_type"], point["lie_rank"], point["level"])
        for point in query_manifest["query_points"]]
    captured_query_points = [
        (
            record.get("query", {}).get("algebra_type"),
            record.get("query", {}).get("lie_rank"),
            record.get("query", {}).get("level"),
        )
        for record in kac_source_capture.get("records", [])]
    query_contract = kac_source_capture.get("query_contract", {})
    capture_summary = kac_source_capture.get("capture_summary", {})
    if (
            query_contract != {
                "id": query_manifest["id"],
                "schema": query_manifest["schema"],
                "manifest_sha256": _sha(query_manifest_path),
                "path": "sources/kac_query_manifest_v2.json",
                "capability_boundary": False,
                "source_membership_boundary": False,
            } or
            captured_query_points != expected_query_points or
            capture_summary.get("n_query_points") !=
            len(expected_query_points) or
            capture_summary.get("n_records") != len(expected_query_points) or
            capture_summary.get("query_projection_complete") is not True or
            capture_summary.get("capture_terminal") is not True
    ):
        raise RuntimeError(
            "Kac source capture does not close the v2 query projection")
    if (
            kac_validation_derived.get(
                "derivation_summary", {}).get("n_source_records") !=
            len(expected_query_points) or
            kac_validation_derived.get(
                "derivation_summary", {}).get("n_derived_entries") +
            kac_validation_derived.get(
                "derivation_summary", {}).get(
                    "n_unresolved_source_records") !=
            len(expected_query_points)
    ):
        raise RuntimeError(
            "Kac validation-derived records do not close the v2 query")

    return {
        "schema": "sources-manifest@v3",
        "content_hash_contract": {
            "file_identity": "SHA-256 of exact file bytes",
            "tree_identity_algorithm": "autotqft-tree-sha256-nul@v1",
            "tree_identity": (
                "SHA-256 over records sorted by (NFC-normalized POSIX-relative "
                "path, type). A directory record is ASCII D, NUL, UTF-8(path), "
                "LF. A file record is ASCII F, NUL, UTF-8(path), NUL, "
                "lowercase ASCII file-SHA-256, LF. Final LF is included, so "
                "empty directories are identified. Absolute paths, mtimes, "
                "permissions and host metadata are excluded; symbolic links "
                "and special files are rejected. Each tree source names its "
                "own stable tree_root_contract; paths are never relative to "
                "the autoTQFT repository"),
            "migration_rule": (
                "Copy the same snapshot bytes and change only machine-local "
                "environment paths. Never rewrite expected hashes to fit a "
                "different local snapshot."),
        },
        "role": (
            "Hash-pinned snapshots for external validation only. The product "
            "database carries no external data; local paths are intentionally "
            "not persisted."),
        "local_snapshot_presence_complete": True,
        "external_union_inventory_status": (
            "INCOMPLETE: source-local universe enumeration is replayed, but "
            "GHY mapping/adjudication residuals, source correctness, exact "
            "cross-source entity resolution, and blind-product comparison "
            "remain open"),
        "source_roles": {
            "external_database_membership_sources": [
                "anyonwiki",
                "gannon_hoehn",
                "kac",
            ],
            "online_external_databases": [
                "anyonwiki",
                "gannon_hoehn",
            ],
            "local_generated_external_databases": [
                "kac",
            ],
            "union_semantics": (
                "All three source-local record sets enter the versioned "
                "three-source record union without deduplication. Exact "
                "category mappings, not source-record membership, determine "
                "any separately claimed object-level resolution; common-mode "
                "provenance changes corroboration independence, not "
                "membership."),
        },
        "artifact_layer_contract": {
            "external_source_capture": (
                "Pinned source-local bytes/tokens, field absence and parse "
                "state only; no autoTQFT backfill."),
            "validation_derived": (
                "autoTQFT exactification, completion and checks linked to "
                "immutable source-record IDs; never source fields."),
            "product_database": (
                "union-blind autoTQFT output with no external bytes, source "
                "tags or answer-key scheduling."),
        },
        "sources": {
            "anyonwiki": {
                "kind": "online external database; local git snapshot",
                "url": "https://github.com/anyonwiki/anyonwiki.github.io",
                "git_head": aw_head,
                "tree_sha256": aw_hash,
                "tree_root_contract": {
                    "id": "anyonwiki-data-root@v1",
                    "resolution": (
                        "Resolve ANYONWIKI_DIR as either the checkout root or "
                        "a parent containing anyonwiki.github.io, then hash "
                        "exactly the resolved external AnyonWiki checkout's "
                        "own data directory; no autoTQFT-repo data directory "
                        "is involved."),
                },
                "n_hashed_files": aw_files,
                "file_suffix_counts": aw_suffixes,
                "n_fusion_ring_directories": n_aw_rings,
                "public_membership_snapshot": {
                    "identity": aw_contract["snapshot_membership"][
                        "snapshot_identity"],
                    "sha256": aw_public_sha,
                    "components": aw_components,
                },
                "online_authentication": {
                    "schema": aw_online_authentication["schema"],
                    "path": (
                        "sources/anyonwiki_online_authentication_v1.json"),
                    "sha256": _sha(anyonwiki_online_authentication_path),
                    "observed_at_utc": aw_online_authentication[
                        "observation"]["observed_at_utc"],
                    "method": aw_online_authentication[
                        "observation"]["method"],
                    "remote_head_symref": aw_online_authentication[
                        "result"]["remote_head_symref"],
                    "remote_head_oid": aw_online_authentication[
                        "result"]["remote_head_oid"],
                    "remote_main_oid": aw_online_authentication[
                        "result"]["remote_main_oid"],
                    "local_snapshot_head_oid": aw_online_authentication[
                        "result"]["local_snapshot_head_oid"],
                    "exact_oid_match": True,
                    "authentication_terminal_for_frozen_snapshot": True,
                    "claim_scope": aw_online_authentication["claim_scope"],
                },
                "source_universe_contract": {
                    "path": "sources/anyonwiki_universe_manifest_v1.json",
                    "schema": aw_contract["schema"],
                    "id": aw_contract["id"],
                    "sha256": _sha(anyonwiki_universe_contract_path),
                },
                "capture_implementation": {
                    "source_universe_replayer": {
                        "path": "prototype/source_universe_anyonwiki.py",
                        "sha256": _sha(anyonwiki_universe_replayer_path),
                    },
                    "independent_source_universe_replayer": {
                        "path": (
                            "prototype/source_universe_anyonwiki_independent.py"),
                        "sha256": _sha(
                            anyonwiki_independent_universe_replayer_path),
                    },
                    "role": (
                        "Independent implementations replay the public list, "
                        "data-tree, ring-detail pages, per-record archive, "
                        "and aggregate-archive "
                        "occurrence channels without pre-resolution deduplication."),
                },
                "env": "ANYONWIKI_DIR",
                "note": (
                    "The public-membership snapshot binds every regular file "
                    "below data, every ring-detail page, and both public "
                    "record-list pages. The data-"
                    "tree hash remains separately exposed for compatibility. "
                    "Expanded/individual and aggregate category occurrences "
                    "remain distinct until exact entity resolution."),
            },
            "gannon_hoehn": {
                "kind": (
                    "online external database; versioned exact HTTPS response "
                    "capture of its official listing-defined universe"),
                "url": "https://www.math.ksu.edu/~gerald/voas/mtc/",
                "tree_sha256": gh_hash,
                "tree_root_contract": {
                    "id": "gannon-hoehn-online-capture-root@v1",
                    "resolution": (
                        "Hash exactly the directory named by "
                        "GANNONHOEHN_DIR after ghy-online-capture@v1 replay; "
                        "the configured parent path itself does not enter "
                        "identity."),
                },
                "n_files": gh_files,
                "file_suffix_counts": gh_suffixes,
                "env": "GANNONHOEHN_DIR",
                "online_capture_snapshot": {
                    "schema": ghy_capture["schema"],
                    "artifact_layer": ghy_capture["body"]["artifact_layer"],
                    "capture_id": ghy_capture["capture_id"],
                    "capture_document_sha256": _sha(os.path.join(
                        gh, GHY_CAPTURE.CAPTURE_FILENAME)),
                    "query_manifest": ghy_capture["body"]["query_manifest"],
                    "capture_interval": ghy_capture["body"]["capture_interval"],
                    "n_listing_pages": ghy_summary["listing_count"],
                    "n_source_records": ghy_summary["source_record_count"],
                    "n_responses": ghy_summary["response_count"],
                    "http_status_counts": ghy_summary["http_status_counts"],
                    "capture_terminal": all([
                        ghy_summary["every_listing_captured"],
                        ghy_summary["every_listed_record_retained"],
                        ghy_summary["every_configured_endpoint_captured"],
                    ]),
                },
                "capture_implementation": {
                    "capture": {
                        "path": "prototype/ghy_online_capture.py",
                        "sha256": _sha(ghy_capture_implementation_path),
                    },
                    "source_universe_replayer": {
                        "path": "prototype/source_universe_ghy_online.py",
                        "sha256": _sha(ghy_universe_replayer_path),
                    },
                    "independent_source_universe_replayer": {
                        "path": (
                            "prototype/source_universe_ghy_independent.py"),
                        "sha256": _sha(
                            ghy_independent_universe_replayer_path),
                    },
                    "role": (
                        "Repository implementations that capture every "
                        "listing-defined endpoint and independently replay its "
                        "typed source-local universe and exact mappings."),
                },
                "note": (
                    "Every official listing assertion and every configured "
                    "record endpoint response, including HTTP 404 bodies, is "
                    "retained and hashed. Missing or inconsistent source "
                    "fields remain source states and are never repaired. km* "
                    "rows share a generation mode with Kac, which changes "
                    "corroboration independence but not union membership."),
            },
            "kac": {
                "kind": (
                    "local external database generated from pinned official "
                    "software and a finite query manifest"),
                "url": "https://www.nikhef.nl/~t58/Kac8.zip",
                "archive_sha256": _sha(kac_archive),
                "archive_member": archive_member,
                "archive_member_sha256": archive_member_sha,
                "pristine_binary_sha256": pristine_binary_sha,
                "env": {
                    "archive": "KAC_ARCHIVE",
                    "binary": "KAC_BIN",
                    "source_capture": "KAC_SOURCE_CAPTURE",
                    "validation_derived": "KAC_VALIDATION_DERIVED",
                },
                "query_manifest": {
                    "id": query_manifest["id"],
                    "schema": query_manifest["schema"],
                    "sha256": _sha(query_manifest_path),
                },
                "capture_implementation": {
                    "generator": {
                        "path": "prototype/gen_kac_reference.py",
                        "sha256": _sha(kac_generator_path),
                    },
                    "backend": {
                        "path": "prototype/kac_backend.py",
                        "sha256": _sha(kac_backend_path),
                    },
                    "source_universe_replayer": {
                        "path": "prototype/source_universe_kac.py",
                        "sha256": _sha(kac_universe_replayer_path),
                    },
                    "independent_source_universe_replayer": {
                        "path": (
                            "prototype/source_universe_kac_independent.py"),
                        "sha256": _sha(
                            kac_independent_universe_replayer_path),
                    },
                    "role": (
                        "Repository implementation used to execute, parse, "
                        "normalize and retain the pinned Kac query capture."),
                },
                "source_capture_snapshot": {
                    "schema": kac_source_capture["schema"],
                    "artifact_layer": kac_source_capture["artifact_layer"],
                    "sha256": _sha(kac_source_capture_path),
                    "document_sha256": source_document_sha,
                    "n_query_points": kac_source_capture.get(
                        "capture_summary", {}).get("n_query_points"),
                    "n_records": kac_source_capture.get(
                        "capture_summary", {}).get("n_records"),
                    "query_projection_complete": kac_source_capture.get(
                        "capture_summary", {}).get(
                            "query_projection_complete"),
                    "capture_terminal": kac_source_capture.get(
                        "capture_summary", {}).get("capture_terminal"),
                },
                "validation_derived_snapshot": {
                    "schema": kac_validation_derived["schema"],
                    "artifact_layer": kac_validation_derived["artifact_layer"],
                    "sha256": _sha(kac_validation_derived_path),
                    "source_document_sha256": source_document_sha,
                    "n_derived_entries": kac_validation_derived.get(
                        "derivation_summary", {}).get("n_derived_entries"),
                    "n_unresolved_source_records": kac_validation_derived.get(
                        "derivation_summary", {}).get(
                            "n_unresolved_source_records"),
                    "exact_s_reconstruction_complete": kac_validation_derived.get(
                        "derivation_summary", {}).get(
                            "exact_s_reconstruction_complete"),
                    "product_database_input": False,
                },
                "historical_mixed_layer_reference": {
                    "schema": kac_legacy_reference["schema"],
                    "sha256": _sha(kac_legacy_reference_path),
                    "status": (
                        "AUDIT_HISTORY_ONLY_NOT_EXTERNAL_SOURCE_CAPTURE"),
                },
                "note": (
                    "KAC_BIN must equal the pristine archive member. Runtime "
                    "signing or quarantine changes occur only on an ephemeral "
                    "copy. Generative replay requires a host or virtual "
                    "environment capable of executing that exact member; a "
                    "different-platform Kac binary is a distinct replay/source "
                    "identity, never a replacement obtained by rebasing this "
                    "hash. The finite query manifest is not Kac's capability "
                    "boundary. Source capture, validation derivation and the "
                    "blind product DB are non-interchangeable layers."),
            },
        },
    }


def _configured_manifest():
    gh = os.environ.get("GANNONHOEHN_DIR")
    manifest = _build_manifest(
        os.environ.get("ANYONWIKI_DIR"),
        gh,
        os.environ.get("KAC_BIN"),
        os.environ.get("KAC_ARCHIVE"),
        kac_source_capture_path=os.environ.get(
            "KAC_SOURCE_CAPTURE", KAC_SOURCE_CAPTURE),
        kac_validation_derived_path=os.environ.get(
            "KAC_VALIDATION_DERIVED", KAC_VALIDATION_DERIVED))
    manifest = _attach_anyonwiki_source_universe_replay(
        manifest, os.environ.get("ANYONWIKI_DIR"))
    manifest = _attach_ghy_source_universe_replay(manifest, gh)
    return _attach_kac_source_universe_replay(
        manifest,
        os.environ.get("KAC_SOURCE_CAPTURE", KAC_SOURCE_CAPTURE),
        os.environ.get("KAC_VALIDATION_DERIVED", KAC_VALIDATION_DERIVED))


def _attach_anyonwiki_source_universe_replay(manifest, source_root):
    """Regenerate and independently replay the pinned AnyonWiki universe."""
    import source_universe_anyonwiki as ANYONWIKI_UNIVERSE
    import source_universe_anyonwiki_independent as ANYONWIKI_INDEPENDENT

    with tempfile.TemporaryDirectory() as artifact_root:
        universe = ANYONWIKI_UNIVERSE.generate(
            source_root, artifact_root, manifest)
        universe_path = os.path.join(artifact_root, "source_universe.json")
        with open(universe_path, "w", encoding="utf-8") as handle:
            json.dump(universe, handle, indent=1, sort_keys=True)
            handle.write("\n")
        independent = ANYONWIKI_INDEPENDENT.replay(
            universe_path, root=source_root, artifact_root=artifact_root,
            source_registry=manifest)
        replay_tree_sha, replay_files, replay_suffixes = _tree_sha(
            artifact_root)
    enumeration = universe["body"]["enumeration"]
    manifest["sources"]["anyonwiki"]["source_universe_replay"] = {
        "schema": universe["schema"],
        "universe_id": universe["universe_id"],
        "universe_definition_id": universe["body"][
            "universe_definition_id"],
        "source_item_count": enumeration["source_item_count"],
        "source_record_count": enumeration["source_record_count"],
        "based_ring_record_count": independent[
            "based_ring_record_count"],
        "modular_data_record_count": independent[
            "modular_data_record_count"],
        "listed_categorification_record_count": independent[
            "listed_categorification_record_count"],
        "aggregate_categorification_record_count": independent[
            "aggregate_categorification_record_count"],
        "shared_categorification_locator_count": independent[
            "shared_categorification_locator_count"],
        "listed_only_categorification_locator_count": independent[
            "listed_only_categorification_locator_count"],
        "aggregate_only_categorification_locator_count": independent[
            "aggregate_only_categorification_locator_count"],
        "unresolved_source_record_count": enumeration[
            "unresolved_source_record_count"],
        "universe_enumeration_complete": True,
        "independent_replay_complete": True,
        "mapping_closure_terminal": (
            enumeration["unresolved_source_record_count"] == 0),
        "mapping_profile": "exact_rank_and_integer_fusion_tensor_only",
        "categorification_occurrence_namespaces_deduplicated": False,
        "finite_decimal_topological_data_promoted_to_source_exact": False,
        "source_correctness_adjudication_complete": False,
        "validation_derived_tree_sha256": replay_tree_sha,
        "validation_derived_n_files": replay_files,
        "validation_derived_file_suffix_counts": replay_suffixes,
        "authority": (
            "replayed_public_membership_and_exact_N_mapping_no_equivalence_"
            "no_external_error_no_product_authority"),
    }
    return manifest


def _attach_ghy_source_universe_replay(manifest, capture_root):
    """Regenerate and independently replay the pinned GHY typed universe."""
    # Deferred imports avoid making the generic tree-identity helper depend on
    # the source-universe layer. The GHY adapters import this module only for
    # that helper, so importing them while executing the CLI remains acyclic.
    import source_universe_ghy_independent as GHY_INDEPENDENT
    import source_universe_ghy_online as GHY_UNIVERSE

    with tempfile.TemporaryDirectory() as artifact_root:
        universe = GHY_UNIVERSE.generate(
            capture_root, artifact_root, manifest)
        universe_path = os.path.join(artifact_root, "source_universe.json")
        with open(universe_path, "w", encoding="utf-8") as handle:
            json.dump(universe, handle, indent=1, sort_keys=True)
            handle.write("\n")
        independent = GHY_INDEPENDENT.replay(
            universe_path, capture_root=capture_root,
            artifact_root=artifact_root, source_registry=manifest)
        replay_tree_sha, replay_files, replay_suffixes = _tree_sha(
            artifact_root)
    enumeration = universe["body"]["enumeration"]
    unresolved = enumeration["unresolved_source_record_count"]
    manifest["sources"]["gannon_hoehn"]["source_universe_replay"] = {
        "schema": universe["schema"],
        "universe_id": universe["universe_id"],
        "universe_definition_id": universe["body"]["universe_definition_id"],
        "source_item_count": enumeration["source_item_count"],
        "source_record_count": enumeration["source_record_count"],
        "parsed_record_count": independent["parsed_record_count"],
        "field_absent_record_count": independent[
            "field_absent_record_count"],
        "parse_unresolved_record_count": independent[
            "parse_unresolved_record_count"],
        "unresolved_source_record_count": unresolved,
        "universe_enumeration_complete": True,
        "independent_replay_complete": True,
        "mapping_closure_terminal": unresolved == 0,
        "source_correctness_adjudication_complete": False,
        "validation_derived_tree_sha256": replay_tree_sha,
        "validation_derived_n_files": replay_files,
        "validation_derived_file_suffix_counts": replay_suffixes,
        "authority": (
            "replayed_inventory_and_mapping_state_no_equivalence_no_external_"
            "error_no_product_authority"),
    }
    return manifest


def _attach_kac_source_universe_replay(
        manifest, capture_path, validation_path):
    """Regenerate and independently replay the pinned typed Kac universe."""
    import source_universe_kac as KAC_UNIVERSE
    import source_universe_kac_independent as KAC_INDEPENDENT

    with tempfile.TemporaryDirectory() as artifact_root:
        universe = KAC_UNIVERSE.generate(
            capture_path, validation_path, artifact_root, manifest)
        universe_path = os.path.join(artifact_root, "source_universe.json")
        with open(universe_path, "w", encoding="utf-8") as handle:
            json.dump(universe, handle, indent=1, sort_keys=True)
            handle.write("\n")
        independent = KAC_INDEPENDENT.replay(
            universe_path, capture_path=capture_path,
            artifact_root=artifact_root, source_registry=manifest,
            query_manifest_path=KAC_QUERY_MANIFEST)
        replay_tree_sha, replay_files, replay_suffixes = _tree_sha(
            artifact_root)
    enumeration = universe["body"]["enumeration"]
    unresolved = enumeration["unresolved_source_record_count"]
    manifest["sources"]["kac"]["source_universe_replay"] = {
        "schema": universe["schema"],
        "universe_id": universe["universe_id"],
        "universe_definition_id": universe["body"]["universe_definition_id"],
        "source_item_count": enumeration["source_item_count"],
        "source_record_count": enumeration["source_record_count"],
        "parsed_record_count": independent["parsed_record_count"],
        "full_fusion_record_count": independent["full_fusion_record_count"],
        "metadata_only_record_count": independent[
            "metadata_only_record_count"],
        "unresolved_source_record_count": unresolved,
        "universe_enumeration_complete": True,
        "independent_replay_complete": True,
        "mapping_closure_terminal": unresolved == 0,
        "full_data_depth_is_kac_capability_boundary": False,
        "source_correctness_adjudication_complete": False,
        "validation_derived_tree_sha256": replay_tree_sha,
        "validation_derived_n_files": replay_files,
        "validation_derived_file_suffix_counts": replay_suffixes,
        "authority": (
            "replayed_query_inventory_and_mapping_state_no_equivalence_no_"
            "external_error_no_product_authority"),
    }
    return manifest


def _write_atomic(path, document):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    fd, tmp = tempfile.mkstemp(
        prefix=".sources_manifest.", suffix=".json",
        dir=os.path.dirname(os.path.abspath(path)))
    try:
        with os.fdopen(fd, "w") as fh:
            os.fchmod(fh.fileno(), 0o644)
            json.dump(document, fh, indent=1, sort_keys=True)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def _manifest_differences(expected, configured, pointer=""):
    """Yield complete path-local differences without exposing configured paths."""
    if isinstance(expected, dict) and isinstance(configured, dict):
        for key in sorted(set(expected) | set(configured)):
            child = pointer + "/" + str(key).replace("~", "~0").replace("/", "~1")
            if key not in expected:
                yield {"path": child, "state": "missing_from_committed_pin"}
            elif key not in configured:
                yield {"path": child, "state": "missing_from_configured_snapshot"}
            else:
                yield from _manifest_differences(
                    expected[key], configured[key], child)
        return
    if expected != configured:
        yield {
            "path": pointer or "/",
            "state": "value_mismatch",
            "committed": expected,
            "configured": configured,
        }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="build or check the three-external-database source pin")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument(
        "--dry-run", action="store_true",
        help="print the candidate manifest without writing")
    action.add_argument(
        "--check", action="store_true",
        help="compare the candidate manifest with --output without writing")
    action.add_argument(
        "--write", action="store_true",
        help="atomically replace --output with the candidate manifest")
    parser.add_argument("--output", default=OUT)
    args = parser.parse_args(argv)

    manifest = _configured_manifest()
    if args.dry_run:
        print(json.dumps(manifest, indent=1, sort_keys=True))
        return 0
    if args.check:
        try:
            with open(args.output) as handle:
                current = json.load(handle)
        except (OSError, ValueError):
            print("source manifest is missing or unreadable")
            return 1
        if current != manifest:
            print("source manifest differs from configured source snapshots")
            for difference in _manifest_differences(current, manifest):
                print(" ", json.dumps(
                    difference, sort_keys=True, ensure_ascii=False))
            return 1
        print("source manifest matches configured source snapshots")
        return 0

    _write_atomic(args.output, manifest)
    output_real = os.path.realpath(args.output)
    if os.path.commonpath([_REPO, output_real]) == os.path.realpath(_REPO):
        display = os.path.relpath(output_real, _REPO)
    else:
        display = os.path.join("<external-output>", os.path.basename(output_real))
    print("wrote", display)
    for key, value in manifest["sources"].items():
        pin = (
            value.get("git_head") or value.get("tree_sha256") or
            value.get("archive_sha256"))
        print("  %-14s %s" % (key, (pin or "?")[:16]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
