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

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
OUT = os.path.join(_REPO, "sources", "manifest.json")
KAC_QUERY_MANIFEST = os.path.join(
    _REPO, "sources", "kac_query_manifest_v1.json")
KAC_SOURCE_CAPTURE = os.path.join(
    _HERE, "fixtures", "kac_source_capture.json")
KAC_VALIDATION_DERIVED = os.path.join(
    _HERE, "fixtures", "kac_validation_derived.json")
KAC_LEGACY_REFERENCE = os.path.join(
    _HERE, "fixtures", "kac_reference.json")
KAC_GENERATOR = os.path.join(_HERE, "gen_kac_reference.py")
KAC_BACKEND = os.path.join(_HERE, "kac_backend.py")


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


def _build_manifest(
        aw, gh, kac, kac_archive, git_head_reader=None,
        query_manifest_path=KAC_QUERY_MANIFEST,
        kac_source_capture_path=KAC_SOURCE_CAPTURE,
        kac_validation_derived_path=KAC_VALIDATION_DERIVED,
        kac_legacy_reference_path=KAC_LEGACY_REFERENCE,
        kac_generator_path=KAC_GENERATOR,
        kac_backend_path=KAC_BACKEND):
    """Build a complete local snapshot pin without writing it."""
    git_head_reader = _git_head if git_head_reader is None else git_head_reader
    aw = _resolve_anyonwiki(aw)
    if not gh or not os.path.isdir(gh):
        raise RuntimeError("GANNONHOEHN_DIR is not a directory")
    if not kac or not os.path.isfile(kac):
        raise RuntimeError("KAC_BIN is not a file")
    if not kac_archive or not os.path.isfile(kac_archive):
        raise RuntimeError("KAC_ARCHIVE is not a file")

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

    archive_member = "Kac8"
    archive_member_sha = _zip_member_sha(kac_archive, archive_member)
    pristine_binary_sha = _sha(kac)
    if pristine_binary_sha != archive_member_sha:
        raise RuntimeError(
            "KAC_BIN bytes differ from the Kac8 member in KAC_ARCHIVE")
    query_manifest = _json_identity(
        query_manifest_path, "kac-query-manifest@v1")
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
            "INCOMPLETE: source-local inventories, online authenticity records, "
            "and exact entity resolution must close separately"),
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
                "object-level union. Exact entity resolution determines "
                "duplicates; common-mode provenance changes corroboration "
                "independence, not membership."),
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
                "git_head": git_head_reader(aw),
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
                "env": "ANYONWIKI_DIR",
                "note": (
                    "The content hash covers every regular file below data, "
                    "including packaged copies. This local pin does not by "
                    "itself certify online identity."),
            },
            "gannon_hoehn": {
                "kind": "online external database; local file snapshot",
                "url": "https://www.math.ksu.edu/~gerald/voas/mtc/",
                "tree_sha256": gh_hash,
                "tree_root_contract": {
                    "id": "gannon-hoehn-snapshot-root@v1",
                    "resolution": (
                        "Hash exactly the directory named by "
                        "GANNONHOEHN_DIR; the configured parent path itself "
                        "does not enter identity."),
                },
                "n_files": gh_files,
                "file_suffix_counts": gh_suffixes,
                "env": "GANNONHOEHN_DIR",
                "note": (
                    "Every regular local mirror file is hashed, including "
                    "miss logs. Online link and byte reconciliation remains a "
                    "separate incomplete obligation; km* rows share a "
                    "generation mode with Kac."),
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
    return _build_manifest(
        os.environ.get("ANYONWIKI_DIR"),
        os.environ.get("GANNONHOEHN_DIR"),
        os.environ.get("KAC_BIN"),
        os.environ.get("KAC_ARCHIVE"),
        kac_source_capture_path=os.environ.get(
            "KAC_SOURCE_CAPTURE", KAC_SOURCE_CAPTURE),
        kac_validation_derived_path=os.environ.get(
            "KAC_VALIDATION_DERIVED", KAC_VALIDATION_DERIVED))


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
