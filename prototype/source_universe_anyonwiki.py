"""Lossless source-local universe for the pinned AnyonWiki public snapshot.

The source publishes four distinct record channels: listed based rings,
modular-data rows carried by those ring payloads, individually listed numeric
categorifications, and categorifications carried by the separately linked
aggregate archive.  The two categorification channels are retained as
different source-local occurrences because their bytes and memberships are
not identical.  Entity resolution happens later and may not delete either
occurrence.

Only integer fusion tensors and their ranks enter exact comparison profiles.
Finite-decimal S/T/F/R/pivotal data remain source tokens and never become
source-exact algebraic assertions here.  The adapter neither repairs source
payloads nor proves equivalence, source correctness, or any product claim.
"""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
import posixpath
import re
import subprocess
import tempfile
import unicodedata
import zipfile

import jsonschema

import db_anyonwiki as ANYONWIKI
import source_universe as SOURCE
from autotqft.evidence import exact_json as CI
from autotqft.evidence import files as FILES


UNIVERSE_DEFINITION_ID = "anyonwiki-public-record-universe-v1"
CONTRACT_PATH = os.path.join(
    SOURCE.REPO, "sources", "anyonwiki_universe_manifest_v1.json")
CONTRACT_SCHEMA_PATH = os.path.join(
    os.path.dirname(__file__), "schemas",
    "anyonwiki_source_universe_manifest_v1.schema.json")

_RING_LINK = re.compile(
    r"\{%\s*link\s+pages/FRPages/(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)"
    r"\.md\s*%\}")
_CATEGORY_LINK = re.compile(
    r"\{%\s*link\s+(data/NumericCategories/"
    r"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)/"
    r"data_([0-9]+_[0-9]+_[0-9]+)\.zip)\s*%\}")
_AGGREGATE_LINK = re.compile(
    r"\{%\s*link\s+data/NumericCategories\.zip\s*%\}")
_PORTABLE_MEMBER = re.compile(r"^[^\\\x00]+$")


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _read(path):
    with open(path, "rb") as handle:
        return handle.read()


def _load_contract(path=CONTRACT_PATH):
    raw = _read(path)
    contract = CI.loads_source_json(
        raw, "AnyonWiki source-universe manifest", allow_float=False)
    with open(CONTRACT_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator(schema).validate(contract)
    return contract, raw


def _resolve_root(configured):
    for candidate in (
            configured,
            os.path.join(configured or "", "anyonwiki.github.io")):
        if os.path.isdir(os.path.join(candidate, "data", "FusionRings")):
            return os.path.realpath(candidate)
    raise ValueError("AnyonWiki root does not contain data/FusionRings")


def _git_head(root):
    process = subprocess.run(
        ["git", "-C", root, "rev-parse", "HEAD"],
        capture_output=True, text=True, timeout=30, check=True)
    head = process.stdout.strip().lower()
    if not re.fullmatch(r"[0-9a-f]{40,64}", head):
        raise ValueError("AnyonWiki HEAD is not a commit identity")
    return head


def _snapshot_components(root, contract, *, git_head_reader=_git_head):
    data_root = os.path.join(
        root, contract["snapshot_membership"]["complete_tree"])
    tree_sha, file_count, suffixes = FILES.portable_tree_identity(
        data_root)
    record_page_root = os.path.join(
        root, contract["snapshot_membership"]["complete_record_page_tree"])
    page_tree_sha, page_file_count, page_suffixes = (
        FILES.portable_tree_identity(record_page_root))
    membership_files = []
    for relative in contract["snapshot_membership"]["membership_files"]:
        path = os.path.join(root, relative)
        if os.path.islink(path) or not os.path.isfile(path):
            raise ValueError("AnyonWiki membership file is absent or non-regular")
        raw = _read(path)
        membership_files.append({
            "path": relative,
            "byte_length": len(raw),
            "sha256": _sha256(raw),
        })
    body = {
        "identity_algorithm": (
            contract["snapshot_membership"]["snapshot_identity"]),
        "git_head": git_head_reader(root),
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
    return body, _sha256(_canonical_bytes(body))


def _portable_path(relative):
    if (
            not relative or "\\" in relative or os.path.isabs(relative) or
            unicodedata.normalize("NFC", relative) != relative or
            posixpath.normpath(relative) != relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        raise ValueError("non-portable AnyonWiki source path")
    return relative


def _source_paths(root, contract):
    data_relative = contract["snapshot_membership"]["complete_tree"]
    paths = []
    tree_relatives = [data_relative, contract["snapshot_membership"][
        "complete_record_page_tree"]]
    for tree_relative in tree_relatives:
        tree_root = os.path.join(root, tree_relative)
        for directory, dirnames, filenames in os.walk(
                tree_root, topdown=True, followlinks=False):
            dirnames.sort()
            for dirname in dirnames:
                if os.path.islink(os.path.join(directory, dirname)):
                    raise ValueError(
                        "AnyonWiki source tree contains a symlink")
            for filename in sorted(filenames):
                path = os.path.join(directory, filename)
                if os.path.islink(path) or not os.path.isfile(path):
                    raise ValueError(
                        "AnyonWiki source tree contains a non-regular file")
                relative = os.path.relpath(path, root).replace(os.sep, "/")
                paths.append(_portable_path(relative))
    paths.extend(contract["snapshot_membership"]["membership_files"])
    if len(paths) != len(set(paths)):
        raise ValueError("AnyonWiki snapshot membership contains duplicates")
    return sorted(paths)


def _item_id(relative):
    return "anyonwiki:item-sha256:" + _sha256(
        b"autoTQFT\0anyonwiki-source-item@v1\0" +
        relative.encode("utf-8"))


def _ring_record_id(ring):
    return "anyonwiki:based-ring:%s" % ring


def _modular_record_id(ring, block, row):
    return "anyonwiki:modular-data:%s:block-%d:row-%d" % (
        ring, block, row)


def _listed_record_id(ring, category):
    return "anyonwiki:listed-categorification:%s:%s" % (ring, category)


def _archive_record_id(ring, category):
    return "anyonwiki:aggregate-categorification:%s:%s" % (
        ring, category)


def _rows(raw):
    return [line.split() for line in raw.decode("utf-8").splitlines()
            if line.strip()]


def _fusion_from_structconst(raw, label):
    counts = Counter()
    labels = set()
    for row_index, row in enumerate(_rows(raw), 1):
        if len(row) != 3:
            raise ValueError(
                "%s row %d does not contain three labels" % (
                    label, row_index))
        try:
            a, b, c = (int(token) for token in row)
        except ValueError as exc:
            raise ValueError("%s contains a noninteger label" % label) from exc
        if min(a, b, c) < 1:
            raise ValueError("%s contains a nonpositive label" % label)
        triple = (a, b, c)
        if triple in counts:
            raise ValueError(
                "%s repeats multiplicity-free support triple %s "
                "(source-shape/integrity residual)" % (label, triple))
        # AnyonWiki NumericCategories structconst rows list the nonzero
        # support of a multiplicity-free fusion tensor; row repetition is not
        # a serialization of a higher fusion multiplicity.
        counts[triple] = 1
        labels.update((a, b, c))
    if not counts:
        raise ValueError("%s contains no fusion coefficients" % label)
    rank = max(labels)
    if labels != set(range(1, rank + 1)):
        raise ValueError("%s labels are not contiguous from one" % label)
    return rank, counts


def _fusion_from_ring(record):
    return record["rank"], Counter({
        (a + 1, b + 1, c + 1): value
        for (a, b, c), value in record["N"].items()
    })


def _fusion_document(rank, coefficients):
    labels = [str(index) for index in range(1, rank + 1)]
    return {
        "labels": labels,
        "unit": "1",
        "coefficients": [
            [str(a), str(b), str(c), value]
            for (a, b, c), value in sorted(coefficients.items())
            if value
        ],
        "zero_coefficients_implicit": True,
    }


def _mapping_filename(record_id):
    return "mappings/anyonwiki/%s.invariants.json" % _sha256(
        record_id.encode("utf-8"))


def _write_json(path, document):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)
        handle.write("\n")


def _artifact_binding(artifact_root, relative):
    raw = _read(os.path.join(artifact_root, relative))
    return {
        "file": relative,
        "byte_length": len(raw),
        "sha256": _sha256(raw),
        "schema": SOURCE.INVARIANT_SCHEMA,
        "artifact_layer": "validation_derived",
        "source_assertion": False,
    }


def _comparison_mappings(record_id, rank, coefficients, artifact_root):
    mapping_id = "%s:exact-invariants@v1" % record_id
    invariants = {
        "rank": rank,
        "fusion_tensor": _fusion_document(rank, coefficients),
        "exact_comparison_fields": ["rank", "fusion_tensor"],
        "field_provenance": [
            {"field": "rank", "basis": "SOURCE_EXACT_FIELD"},
            {"field": "fusion_tensor", "basis": "SOURCE_EXACT_FIELD"},
        ],
    }
    profile = SOURCE.seal_exact_reference_invariants({
        "authority": SOURCE.INVARIANT_AUTHORITY,
        "source_id": "anyonwiki",
        "source_record_id": record_id,
        "mapping_id": mapping_id,
        "invariants": invariants,
        "comparison_authority": (
            "necessary_invariants_may_prove_distinctness_but_never_"
            "equivalence"),
    })
    relative = _mapping_filename(record_id)
    _write_json(os.path.join(artifact_root, relative), profile)
    return sorted([
        {
            "mapping_id": mapping_id,
            "mapping_kind": "exact_necessary_invariants",
            "state": "AVAILABLE",
            "artifact": _artifact_binding(artifact_root, relative),
        },
        {
            "mapping_id": "%s:exact-presentation@v1" % record_id,
            "mapping_kind": "exact_presentation",
            "state": "UNAVAILABLE",
            "reason": "EXACT_RECONSTRUCTION_UNAVAILABLE",
        },
    ], key=lambda value: value["mapping_id"])


def _assertions(raw_path, values):
    raw_item_id = _item_id(raw_path)
    return [
        {"raw_item_id": raw_item_id, "field": field, "value": value}
        for field, value in sorted(values.items())
    ]


def _diagnostic(code, raw_paths):
    return {
        "code": code,
        "raw_item_ids": sorted(_item_id(path) for path in raw_paths),
    }


def _record(
        *, record_id, record_kind, source_locator, raw_paths, assertions,
        diagnostics, parent_record_ids, rank, coefficients, artifact_root):
    return {
        "record_id": record_id,
        "record_kind": record_kind,
        "source_locator": source_locator,
        "raw_item_ids": sorted(_item_id(path) for path in set(raw_paths)),
        "source_identity_assertions": sorted(
            assertions,
            key=lambda value: (
                value["raw_item_id"], value["field"], value["value"])),
        "source_diagnostics": sorted(
            diagnostics,
            key=lambda value: (
                value["code"], tuple(value["raw_item_ids"]))),
        "parent_record_ids": sorted(parent_record_ids),
        "parse_state": "SOURCE_PRESENT_PARSED",
        "comparison_mappings": _comparison_mappings(
            record_id, rank, coefficients, artifact_root),
    }


def _page_membership(root, contract):
    ring_page = contract["record_channels"]["based_rings"][
        "membership_file"]
    category_page = contract["record_channels"]["listed_categorifications"][
        "membership_file"]
    ring_text = _read(os.path.join(root, ring_page)).decode("utf-8")
    category_text = _read(os.path.join(root, category_page)).decode("utf-8")
    rings = _RING_LINK.findall(ring_text)
    listed = _CATEGORY_LINK.findall(category_text)
    if len(rings) != len(set(rings)) or not rings:
        raise ValueError("AnyonWiki ring list is empty or repeats a ring link")
    listed_keys = [(ring, category) for _path, ring, category in listed]
    if len(listed_keys) != len(set(listed_keys)) or not listed_keys:
        raise ValueError(
            "AnyonWiki category list is empty or repeats a data link")
    if len(_AGGREGATE_LINK.findall(category_text)) != 1:
        raise ValueError(
            "AnyonWiki category page must link the aggregate archive once")
    return ring_page, category_page, sorted(rings), sorted(listed)


def _safe_zip_members(archive):
    infos = archive.infolist()
    names = [info.filename for info in infos]
    if len(names) != len(set(names)):
        raise ValueError("AnyonWiki archive contains duplicate member names")
    files = {}
    for info in infos:
        name = info.filename
        if not _PORTABLE_MEMBER.fullmatch(name):
            raise ValueError("AnyonWiki archive member name is not portable")
        normalized = posixpath.normpath(name)
        if (
                normalized != name.rstrip("/") or name.startswith("/") or
                any(part in ("", ".", "..") for part in
                    normalized.split("/"))):
            raise ValueError("AnyonWiki archive member escapes its root")
        if info.is_dir():
            continue
        files[name] = archive.read(info)
    return files


def _listed_category_payload(root, ring, category, zip_relative):
    ring_root = "data/NumericCategories/%s" % ring
    struct_relative = "%s/%s_structconst.txt" % (ring_root, ring)
    cat_root = "%s/cat_%s" % (ring_root, category)
    prefix = "%s_" % category
    cat_paths = sorted(
        "%s/%s" % (cat_root, name)
        for name in os.listdir(os.path.join(root, cat_root))
        if os.path.isfile(os.path.join(root, cat_root, name)))
    expected = {os.path.basename(struct_relative): struct_relative}
    expected.update({os.path.basename(path): path for path in cat_paths})
    with zipfile.ZipFile(os.path.join(root, zip_relative)) as archive:
        members = _safe_zip_members(archive)
    diagnostics = []
    if set(members) != set(expected):
        diagnostics.append(_diagnostic(
            "INDIVIDUAL_ZIP_MEMBER_SET_DIFFERS_FROM_EXPANDED_PAYLOAD",
            [zip_relative] + cat_paths + [struct_relative]))
    for name in sorted(set(members).intersection(expected)):
        expanded = _read(os.path.join(root, expected[name]))
        if members[name] != expanded:
            diagnostics.append(_diagnostic(
                "INDIVIDUAL_ZIP_MEMBER_BYTES_DIFFER_FROM_EXPANDED_PAYLOAD",
                [zip_relative, expected[name]]))
    payload_paths = [struct_relative, zip_relative] + cat_paths
    decimal_paths = [
        path for path in cat_paths
        if path.endswith(("_pentsol.txt", "_pivsol.txt", "_hexsol.txt"))]
    diagnostics.append(_diagnostic(
        "FINITE_DECIMAL_F_R_PIVOTAL_DATA_NOT_SOURCE_EXACT",
        decimal_paths or [zip_relative]))
    if not any(path.endswith("_hexsol.txt") for path in cat_paths):
        diagnostics.append(_diagnostic(
            "SOURCE_HEXAGON_PAYLOAD_ABSENT", [zip_relative]))
    conflict_paths = [
        path for path in cat_paths
        if any(marker in _read(os.path.join(root, path)) for marker in (
            b"<<<<<<<", b"=======", b">>>>>>>"))]
    for path in conflict_paths:
        diagnostics.append(_diagnostic(
            "SOURCE_PAYLOAD_CONTAINS_GIT_CONFLICT_MARKERS", [path]))
    rank, coefficients = _fusion_from_structconst(
        _read(os.path.join(root, struct_relative)), struct_relative)
    return payload_paths, diagnostics, rank, coefficients


def _archive_projection(root, archive_relative, archive_root):
    archive_path = os.path.join(root, archive_relative)
    with zipfile.ZipFile(archive_path) as archive:
        members = _safe_zip_members(archive)
    prefix = archive_root.rstrip("/") + "/"
    if any(not name.startswith(prefix) for name in members):
        raise ValueError("aggregate archive contains a file outside its root")
    categories = defaultdict(set)
    ring_struct = {}
    for name in members:
        tail = name[len(prefix):]
        parts = tail.split("/")
        if len(parts) == 2 and parts[1] == "%s_structconst.txt" % parts[0]:
            ring_struct[parts[0]] = name
        elif len(parts) == 3 and parts[1].startswith("cat_"):
            categories[(parts[0], parts[1][4:])].add(name)
    if not categories:
        raise ValueError("aggregate archive contains no category directories")
    result = []
    for (ring, category), cat_members in sorted(categories.items()):
        struct_member = ring_struct.get(ring)
        if struct_member is None:
            raise ValueError("aggregate category has no structconst member")
        individual_member = "%s%s/data_%s.zip" % (
            prefix, ring, category)
        if individual_member not in members:
            raise ValueError("aggregate category has no individual zip member")
        expected_base = "%s_" % category
        pentsol = [
            name for name in cat_members
            if name.endswith(expected_base + "pentsol.txt")]
        pivsol = [
            name for name in cat_members
            if name.endswith(expected_base + "pivsol.txt")]
        hexsol = [
            name for name in cat_members
            if name.endswith(expected_base + "hexsol.txt")]
        if len(pentsol) != 1 or len(pivsol) != 1 or len(hexsol) > 1:
            raise ValueError("aggregate category payload shape is ambiguous")
        rank, coefficients = _fusion_from_structconst(
            members[struct_member], struct_member)
        diagnostics = [_diagnostic(
            "FINITE_DECIMAL_F_R_PIVOTAL_DATA_NOT_SOURCE_EXACT",
            [archive_relative])]
        if not hexsol:
            diagnostics.append(_diagnostic(
                "SOURCE_HEXAGON_PAYLOAD_ABSENT", [archive_relative]))
        assertions = {
            "archive.category_path": "%s%s/cat_%s" % (
                prefix, ring, category),
            "archive.structconst_member_sha256": _sha256(
                members[struct_member]),
            "archive.individual_zip_member_sha256": _sha256(
                members[individual_member]),
        }
        for name in sorted(cat_members):
            assertions["archive.member_sha256:%s" % posixpath.basename(name)] = (
                _sha256(members[name]))
        result.append({
            "ring": ring,
            "category": category,
            "rank": rank,
            "coefficients": coefficients,
            "diagnostics": diagnostics,
            "assertions": assertions,
        })
    return result


def check_snapshot(root, source_registry, contract_path=CONTRACT_PATH):
    """Authenticate the source bytes and contract, without generating records."""
    root = _resolve_root(root)
    contract, contract_raw = _load_contract(contract_path)
    expected_snapshot = SOURCE.source_snapshot_from_registry(
        "anyonwiki", source_registry)
    components, actual_sha = _snapshot_components(root, contract)
    source_pin = source_registry["sources"]["anyonwiki"]
    if source_pin.get("public_membership_snapshot") != {
            "identity": contract["snapshot_membership"]["snapshot_identity"],
            "sha256": actual_sha,
            "components": components,
    }:
        raise ValueError("AnyonWiki public membership snapshot is not pinned")
    if expected_snapshot != {
            "identity_kind": "external_tree_sha256",
            "identity": contract["snapshot_membership"]["snapshot_identity"],
            "sha256": actual_sha,
    }:
        raise ValueError("AnyonWiki source-universe snapshot is stale")
    contract_pin = source_pin.get("source_universe_contract", {})
    if contract_pin != {
            "path": "sources/anyonwiki_universe_manifest_v1.json",
            "schema": contract["schema"],
            "id": contract["id"],
            "sha256": _sha256(contract_raw),
    }:
        raise ValueError("AnyonWiki source-universe contract is not pinned")
    return root, contract, expected_snapshot


def generate(root, artifact_root, source_registry, contract_path=CONTRACT_PATH):
    """Generate and validate the complete typed AnyonWiki source universe."""
    root, contract, expected_snapshot = check_snapshot(
        root, source_registry, contract_path)
    artifact_root = os.path.realpath(artifact_root)

    source_paths = _source_paths(root, contract)
    source_path_set = set(source_paths)
    ring_page, category_page, listed_rings, listed_categories = (
        _page_membership(root, contract))
    record_page_root = os.path.join(
        root, contract["snapshot_membership"]["complete_record_page_tree"])
    record_page_names = []
    for name in sorted(os.listdir(record_page_root)):
        path = os.path.join(record_page_root, name)
        match = re.fullmatch(
            r"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)\.md", name)
        if not match or not os.path.isfile(path) or os.path.islink(path):
            raise ValueError(
                "AnyonWiki ring-detail tree contains an untyped entry")
        record_page_names.append(match.group(1))
    if record_page_names != listed_rings:
        raise ValueError(
            "AnyonWiki ring-detail pages differ from listed rings")

    parsed_rings = {}
    errors = []
    for parsed in ANYONWIKI.iter_corpus(root, source_only=True):
        if "error" in parsed:
            errors.append((parsed["id"], parsed["error"]))
        else:
            parsed_rings[parsed["id"]] = parsed
    if errors:
        raise ValueError("AnyonWiki ring parser has unresolved records")
    if set(parsed_rings) != set(listed_rings):
        raise ValueError("AnyonWiki listed rings differ from payload rings")

    attachments = {path: set() for path in source_paths}
    records = []

    def append_record(record, raw_paths):
        for path in raw_paths:
            if path not in source_path_set:
                raise ValueError("record references a file outside the snapshot")
            attachments[path].add(record["record_id"])
        records.append(record)

    for ring in listed_rings:
        parsed = parsed_rings[ring]
        ring_root = "data/FusionRings/%s" % ring
        core_paths = [
            "%s/%s" % (ring_root, name)
            for name in ("chars.csv", "multtab.csv", "qdims.csv")]
        ring_detail_page = "pages/FRPages/%s.md" % ring
        rank, coefficients = _fusion_from_ring(parsed)
        assertions = _assertions(ring_page, {
            "listed.ring_id": ring,
            "listed.ring_page": "pages/FRPages/%s.md" % ring,
        })
        ring_record = _record(
            record_id=_ring_record_id(ring),
            record_kind="based_ring_record",
            source_locator="%s#%s" % (ring_page, ring),
            raw_paths=[ring_page, ring_detail_page] + core_paths,
            assertions=assertions,
            diagnostics=[], parent_record_ids=[], rank=rank,
            coefficients=coefficients, artifact_root=artifact_root)
        append_record(
            ring_record, [ring_page, ring_detail_page] + core_paths)

        multtab_path = "%s/multtab.csv" % ring_root
        for block_index, block_id in enumerate(parsed["modular_block_ids"]):
            smat_path = "%s/smat_%d.csv" % (ring_root, block_id)
            twist_path = "%s/twistfactors_%d.csv" % (ring_root, block_id)
            token_rows = parsed["twist_token_blocks"][block_index]
            for row_index, token_row in enumerate(token_rows, 1):
                record_id = _modular_record_id(ring, block_id, row_index)
                raw_paths = [ring_page, multtab_path, smat_path, twist_path]
                assertions = _assertions(twist_path, {
                    "modular.block": str(block_id),
                    "modular.ring_id": ring,
                    "modular.row": str(row_index),
                    "modular.twist_tokens": ",".join(token_row),
                })
                modular_record = _record(
                    record_id=record_id,
                    record_kind="modular_data_record",
                    source_locator="%s#row=%d" % (twist_path, row_index),
                    raw_paths=raw_paths,
                    assertions=assertions,
                    diagnostics=[_diagnostic(
                        "FINITE_DECIMAL_S_T_DATA_NOT_SOURCE_EXACT",
                        [smat_path, twist_path])],
                    parent_record_ids=[_ring_record_id(ring)],
                    rank=rank, coefficients=coefficients,
                    artifact_root=artifact_root)
                append_record(modular_record, raw_paths)

    archive_relative = contract["record_channels"][
        "aggregate_archive_categorifications"]["archive"]
    archive_root = contract["record_channels"][
        "aggregate_archive_categorifications"]["archive_root"]
    archive_projection = _archive_projection(
        root, archive_relative, archive_root)
    archive_keys = {
        (entry["ring"], entry["category"])
        for entry in archive_projection
    }

    listed_keys = set()
    for zip_relative, ring, category in listed_categories:
        listed_keys.add((ring, category))
        if ring not in parsed_rings:
            raise ValueError("listed category names an unlisted ring")
        payload_paths, diagnostics, rank, coefficients = (
            _listed_category_payload(
                root, ring, category, zip_relative))
        parent_rank, parent_coefficients = _fusion_from_ring(
            parsed_rings[ring])
        if (rank, coefficients) != (parent_rank, parent_coefficients):
            parent_multtab = "data/FusionRings/%s/multtab.csv" % ring
            payload_paths.append(parent_multtab)
            diagnostics.append(_diagnostic(
                "CATEGORY_STRUCTCONST_DIFFERS_FROM_LISTED_RING",
                [payload_paths[0], parent_multtab]))
        if (ring, category) not in archive_keys:
            payload_paths.append(archive_relative)
            diagnostics.append(_diagnostic(
                "LISTED_OCCURRENCE_NOT_IN_AGGREGATE_ARCHIVE",
                [zip_relative, archive_relative]))
        record_id = _listed_record_id(ring, category)
        raw_paths = [category_page] + payload_paths
        assertions = _assertions(category_page, {
            "listed.category_id": category,
            "listed.data_link": zip_relative,
            "listed.ring_id": ring,
        })
        listed_record = _record(
            record_id=record_id,
            record_kind="categorification_record",
            source_locator=zip_relative,
            raw_paths=raw_paths,
            assertions=assertions,
            diagnostics=diagnostics,
            parent_record_ids=[_ring_record_id(ring)],
            rank=rank, coefficients=coefficients,
            artifact_root=artifact_root)
        append_record(listed_record, raw_paths)

    for entry in archive_projection:
        ring = entry["ring"]
        category = entry["category"]
        if ring not in parsed_rings:
            raise ValueError("aggregate category names an unlisted ring")
        diagnostics = list(entry["diagnostics"])
        parent_rank, parent_coefficients = _fusion_from_ring(
            parsed_rings[ring])
        if (entry["rank"], entry["coefficients"]) != (
                parent_rank, parent_coefficients):
            parent_multtab = "data/FusionRings/%s/multtab.csv" % ring
            diagnostics.append(_diagnostic(
                "AGGREGATE_STRUCTCONST_DIFFERS_FROM_LISTED_RING",
                [archive_relative, parent_multtab]))
        if (ring, category) not in listed_keys:
            diagnostics.append(_diagnostic(
                "AGGREGATE_OCCURRENCE_NOT_IN_INDIVIDUAL_CATEGORY_TABLE",
                [archive_relative, category_page]))
        record_id = _archive_record_id(ring, category)
        raw_paths = [archive_relative, category_page]
        if any(
                diagnostic["code"] ==
                "AGGREGATE_STRUCTCONST_DIFFERS_FROM_LISTED_RING"
                for diagnostic in diagnostics):
            raw_paths.append(parent_multtab)
        assertions = _assertions(archive_relative, entry["assertions"])
        archive_record = _record(
            record_id=record_id,
            record_kind="categorification_record",
            source_locator="%s!%s/%s/cat_%s" % (
                archive_relative, archive_root, ring, category),
            raw_paths=raw_paths,
            assertions=assertions,
            diagnostics=diagnostics,
            parent_record_ids=[_ring_record_id(ring)],
            rank=entry["rank"], coefficients=entry["coefficients"],
            artifact_root=artifact_root)
        append_record(archive_record, raw_paths)

    # Structconst files for rings with no listed category are still source
    # payloads. Bind them to their listed ring instead of dropping them.
    for path, attached in attachments.items():
        if not attached and path.endswith("_structconst.txt"):
            ring = path.split("/")[2]
            if ring in parsed_rings:
                record_id = _ring_record_id(ring)
                attached.add(record_id)
                ring_record = next(
                    record for record in records
                    if record["record_id"] == record_id)
                ring_record["raw_item_ids"] = sorted(
                    ring_record["raw_item_ids"] + [_item_id(path)])

    records.sort(key=lambda value: value["record_id"])
    record_ids = {record["record_id"] for record in records}
    source_items = []
    for relative in source_paths:
        raw = _read(os.path.join(root, relative))
        attached = sorted(attachments[relative])
        if not set(attached).issubset(record_ids):
            raise ValueError("source item attachment names an unknown record")
        name = os.path.basename(relative)
        if name == "NumericCategories.zip" or (
                name.startswith("data_") and name.endswith(".zip")):
            classification = "packaged_copy"
        elif (
                relative in (ring_page, category_page) or
                relative.startswith("pages/FRPages/") or
                name.endswith("_structconst.txt") or
                name.startswith("smat_") or
                name.startswith("twistfactors_")):
            classification = "shared_record_support"
        elif attached:
            classification = "record_payload"
        else:
            classification = "source_auxiliary"
        source_items.append({
            "item_id": _item_id(relative),
            "relative_path": relative,
            "byte_length": len(raw),
            "sha256": _sha256(raw),
            "classification": classification,
            "record_ids": attached,
        })

    body = {
        "authority": SOURCE.UNIVERSE_AUTHORITY,
        "source_id": "anyonwiki",
        "universe_role": "external_source",
        "snapshot": expected_snapshot,
        "universe_definition_id": contract["id"],
        "enumeration": {
            "entire_pinned_snapshot": True,
            "source_item_accounting_complete": True,
            "source_local_record_identity_preserved": True,
            "deduplicated_before_accounting": False,
            "source_item_count": len(source_items),
            "source_record_count": len(records),
            "unresolved_source_item_count": 0,
            "unresolved_source_record_count": 0,
        },
        "source_items": source_items,
        "records": records,
    }
    return SOURCE.seal_source_universe(
        body, artifact_root=artifact_root, source_registry=source_registry)


def replay(document, *, root, artifact_root, source_registry,
           contract_path=CONTRACT_PATH):
    SOURCE.validate_source_universe(
        document, artifact_root=artifact_root,
        source_registry=source_registry)
    with tempfile.TemporaryDirectory() as fresh_root:
        reconstructed = generate(
            root, fresh_root, source_registry, contract_path=contract_path)
    return reconstructed == document


def _main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--artifact-root", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--contract", default=CONTRACT_PATH)
    parser.add_argument(
        "--source-registry", default=SOURCE.SOURCE_REGISTRY_PATH)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    source_registry = json.load(open(
        args.source_registry, encoding="utf-8"))
    if args.replay:
        document, _comparisons = SOURCE.load_source_universe(
            args.output, artifact_root=args.artifact_root,
            source_registry=source_registry)
        if not replay(
                document, root=args.root, artifact_root=args.artifact_root,
                source_registry=source_registry,
                contract_path=args.contract):
            raise SystemExit("source_universe_anyonwiki=FAIL replay mismatch")
    else:
        document = generate(
            args.root, args.artifact_root, source_registry,
            contract_path=args.contract)
        _write_json(args.output, document)
    kinds = Counter(
        record["record_kind"] for record in document["body"]["records"])
    print(
        "source_universe_anyonwiki=PASS records=%d rings=%d modular=%d "
        "categories=%d items=%d" % (
            len(document["body"]["records"]),
            kinds["based_ring_record"], kinds["modular_data_record"],
            kinds["categorification_record"],
            len(document["body"]["source_items"])))


if __name__ == "__main__":
    _main()
