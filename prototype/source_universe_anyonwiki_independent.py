"""Independent replay of the AnyonWiki source-local universe.

This implementation intentionally imports neither the primary AnyonWiki
universe adapter nor either historical AnyonWiki parser.  It independently
reconstructs public-list membership, archive membership, raw-item accounting,
integer fusion tensors, record-parent relations, and every exact comparison
profile from the pinned source bytes.
"""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
import posixpath
import re
import subprocess
import unicodedata
import zipfile

import source_universe as SOURCE
from autotqft.evidence import exact_json as CI


DEFAULT_CONTRACT = os.path.join(
    SOURCE.REPO, "sources", "anyonwiki_universe_manifest_v1.json")
_RING_REFERENCE = re.compile(
    r"pages/FRPages/(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)\.md")
_DATA_REFERENCE = re.compile(
    r"data/NumericCategories/"
    r"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)/"
    r"data_([0-9]+_[0-9]+_[0-9]+)\.zip")


def _digest(raw):
    return hashlib.sha256(raw).hexdigest()


def _read(path):
    with open(path, "rb") as handle:
        return handle.read()


def _canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _root(configured):
    candidates = [configured]
    if configured:
        candidates.append(os.path.join(configured, "anyonwiki.github.io"))
    for candidate in candidates:
        if candidate and os.path.isdir(
                os.path.join(candidate, "data", "FusionRings")):
            return os.path.realpath(candidate)
    raise ValueError("independent replay cannot resolve AnyonWiki root")


def _head(root):
    process = subprocess.run(
        ["git", "-C", root, "rev-parse", "HEAD"],
        capture_output=True, text=True, check=True, timeout=30)
    value = process.stdout.strip().lower()
    if not re.fullmatch(r"[0-9a-f]{40,64}", value):
        raise ValueError("independent replay found an invalid git HEAD")
    return value


def _relative(root, path):
    value = os.path.relpath(path, root).replace(os.sep, "/")
    value = unicodedata.normalize("NFC", value)
    if (
            value != posixpath.normpath(value) or value.startswith("/") or
            "\\" in value or
            any(part in ("", ".", "..") for part in value.split("/"))):
        raise ValueError("independent replay found a nonportable path")
    return value


def _tree(root):
    entries = []
    seen = set()
    file_count = 0
    suffixes = Counter()
    for directory, dirnames, filenames in os.walk(
            root, topdown=True, followlinks=False):
        dirnames.sort()
        for dirname in dirnames:
            path = os.path.join(directory, dirname)
            if os.path.islink(path):
                raise ValueError("independent replay found a source symlink")
            relative = _relative(root, path)
            if relative in seen:
                raise ValueError("independent tree has a path collision")
            seen.add(relative)
            entries.append((relative, "D", None))
        for filename in sorted(filenames):
            path = os.path.join(directory, filename)
            if os.path.islink(path) or not os.path.isfile(path):
                raise ValueError("independent replay found a nonregular file")
            relative = _relative(root, path)
            if relative in seen:
                raise ValueError("independent tree has a path collision")
            seen.add(relative)
            entries.append((relative, "F", _digest(_read(path))))
            file_count += 1
            suffixes[os.path.splitext(filename)[1].lower() or "<none>"] += 1
    digest = hashlib.sha256()
    for relative, kind, file_hash in sorted(entries):
        digest.update(kind.encode("ascii") + b"\0" + relative.encode("utf-8"))
        if kind == "F":
            digest.update(b"\0" + file_hash.encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest(), file_count, dict(sorted(suffixes.items()))


def _contract(path):
    raw = _read(path)
    value = CI.loads_source_json(
        raw, "independent AnyonWiki contract", allow_float=False)
    required = {
        "schema": "anyonwiki-source-universe-manifest@v1",
        "id": "anyonwiki-public-record-universe-v1",
        "source_id": "anyonwiki",
    }
    if any(value.get(key) != expected for key, expected in required.items()):
        raise ValueError("independent AnyonWiki contract identity is stale")
    snapshot = value.get("snapshot_membership", {})
    if snapshot != {
            "complete_tree": "data",
            "complete_record_page_tree": "pages/FRPages",
            "membership_files": [
                "pages/Lists/losmffc.md",
                "pages/Lists/losmffr.md"],
            "snapshot_identity": "anyonwiki-public-membership-snapshot@v1",
    }:
        raise ValueError("independent AnyonWiki snapshot contract is stale")
    policy = value.get("scientific_policy", {})
    if not (
            policy.get("preserve_source_membership_before_entity_resolution")
            is True and
            policy.get("deduplicate_occurrence_namespaces") is False and
            policy.get("finite_decimal_topological_data_is_source_exact")
            is False and
            policy.get("source_payload_disagreement_is_silently_repaired")
            is False and
            policy.get("rank_or_multiplicity_bound") is None):
        raise ValueError("independent AnyonWiki scientific policy is stale")
    return value, raw


def _snapshot(root, contract):
    data_tree = _tree(os.path.join(root, "data"))
    record_page_tree = _tree(os.path.join(root, "pages", "FRPages"))
    pages = []
    for relative in contract["snapshot_membership"]["membership_files"]:
        raw = _read(os.path.join(root, relative))
        pages.append({
            "path": relative,
            "byte_length": len(raw),
            "sha256": _digest(raw),
        })
    components = {
        "identity_algorithm": "anyonwiki-public-membership-snapshot@v1",
        "git_head": _head(root),
        "data_tree": {
            "root": "data",
            "tree_sha256": data_tree[0],
            "n_files": data_tree[1],
            "file_suffix_counts": data_tree[2],
        },
        "record_page_tree": {
            "root": "pages/FRPages",
            "tree_sha256": record_page_tree[0],
            "n_files": record_page_tree[1],
            "file_suffix_counts": record_page_tree[2],
        },
        "membership_files": pages,
    }
    return components, _digest(_canonical(components))


def _paths(root):
    values = []
    for tree in (os.path.join(root, "data"),
                 os.path.join(root, "pages", "FRPages")):
        for directory, dirnames, filenames in os.walk(
                tree, topdown=True, followlinks=False):
            dirnames.sort()
            for filename in sorted(filenames):
                path = os.path.join(directory, filename)
                if os.path.islink(path) or not os.path.isfile(path):
                    raise ValueError(
                        "independent snapshot has a nonregular item")
                values.append(_relative(root, path))
    values.extend([
        "pages/Lists/losmffc.md",
        "pages/Lists/losmffr.md",
    ])
    if len(values) != len(set(values)):
        raise ValueError("independent snapshot has duplicate item paths")
    return sorted(values)


def _item(relative):
    return "anyonwiki:item-sha256:" + _digest(
        b"autoTQFT\0anyonwiki-source-item@v1\0" +
        relative.encode("utf-8"))


def _ring_id(ring):
    return "anyonwiki:based-ring:%s" % ring


def _modular_id(ring, block, row):
    return "anyonwiki:modular-data:%s:block-%d:row-%d" % (
        ring, block, row)


def _listed_id(ring, category):
    return "anyonwiki:listed-categorification:%s:%s" % (ring, category)


def _archive_id(ring, category):
    return "anyonwiki:aggregate-categorification:%s:%s" % (ring, category)


def _diag(code, paths):
    return {
        "code": code,
        "raw_item_ids": sorted(_item(path) for path in paths),
    }


def _assertions(path, values):
    return sorted([
        {"raw_item_id": _item(path), "field": key, "value": value}
        for key, value in values.items()
    ], key=lambda row: (row["raw_item_id"], row["field"], row["value"]))


def _exact_multtab(raw, rank, label):
    coefficients = Counter()
    for row_index, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not line.strip():
            continue
        tokens = [token.strip() for token in line.split(",")]
        if len(tokens) != 4:
            raise ValueError("%s row %d is malformed" % (label, row_index))
        try:
            a, b, c, value = (int(token) for token in tokens)
        except ValueError as exc:
            raise ValueError("%s has a noninteger token" % label) from exc
        if not (1 <= a <= rank and 1 <= b <= rank and 1 <= c <= rank):
            raise ValueError("%s has a label outside its rank" % label)
        if value < 1 or (a, b, c) in coefficients:
            raise ValueError("%s has an invalid or duplicate coefficient" % label)
        coefficients[(a, b, c)] = value
    if not coefficients:
        raise ValueError("%s is empty" % label)
    return coefficients


def _exact_struct(raw, label):
    coefficients = {}
    labels = set()
    for row_index, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not line.strip():
            continue
        tokens = line.split()
        if len(tokens) != 3:
            raise ValueError("%s row %d is malformed" % (label, row_index))
        try:
            triple = tuple(int(token) for token in tokens)
        except ValueError as exc:
            raise ValueError("%s contains a noninteger" % label) from exc
        if min(triple) < 1:
            raise ValueError("%s contains a nonpositive label" % label)
        if triple in coefficients:
            raise ValueError(
                "%s has a duplicate multiplicity-free support triple "
                "(source-shape/integrity residual)" % label)
        # Independently reconstruct the official support-list encoding:
        # every present triple denotes exactly one nonzero coefficient.
        coefficients[triple] = 1
        labels.update(triple)
    rank = max(labels) if labels else 0
    if rank < 1 or labels != set(range(1, rank + 1)):
        raise ValueError("%s has a noncontiguous label universe" % label)
    return rank, coefficients


def _ring_fusion(root, ring):
    qdims = _read(os.path.join(
        root, "data", "FusionRings", ring, "qdims.csv")).decode("utf-8")
    rows = [line for line in qdims.splitlines() if line.strip()]
    if len(rows) != 1:
        raise ValueError("independent qdims parser found an invalid row count")
    rank = len([token for token in rows[0].split(",")]) - 1
    if rank < 1:
        raise ValueError("independent qdims parser found rank zero")
    relative = "data/FusionRings/%s/multtab.csv" % ring
    return rank, _exact_multtab(
        _read(os.path.join(root, relative)), rank, relative)


def _zip_files(path):
    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
        names = [info.filename for info in infos]
        if len(names) != len(set(names)):
            raise ValueError("independent replay found duplicate zip members")
        values = {}
        for info in infos:
            name = info.filename
            normalized = posixpath.normpath(name)
            if (
                    "\\" in name or "\x00" in name or name.startswith("/") or
                    normalized != name.rstrip("/") or
                    any(part in ("", ".", "..")
                        for part in normalized.split("/"))):
                raise ValueError("independent replay found unsafe zip member")
            if not info.is_dir():
                values[name] = archive.read(info)
        return values


def _expected_profile(rank, coefficients):
    return {
        "rank": rank,
        "fusion_tensor": {
            "labels": [str(index) for index in range(1, rank + 1)],
            "unit": "1",
            "coefficients": [
                [str(a), str(b), str(c), value]
                for (a, b, c), value in sorted(coefficients.items())],
            "zero_coefficients_implicit": True,
        },
        "exact_comparison_fields": ["rank", "fusion_tensor"],
        "field_provenance": [
            {"field": "rank", "basis": "SOURCE_EXACT_FIELD"},
            {"field": "fusion_tensor", "basis": "SOURCE_EXACT_FIELD"},
        ],
    }


def _record_projection(
        *, record_id, kind, locator, paths, assertions, diagnostics, parents,
        rank, coefficients):
    return {
        "record_id": record_id,
        "record_kind": kind,
        "source_locator": locator,
        "raw_paths": sorted(set(paths)),
        "source_identity_assertions": assertions,
        "source_diagnostics": sorted(
            diagnostics,
            key=lambda row: (row["code"], tuple(row["raw_item_ids"]))),
        "parent_record_ids": sorted(parents),
        "rank": rank,
        "coefficients": coefficients,
    }


def _listed_payload(root, ring, category, zip_relative):
    base = "data/NumericCategories/%s" % ring
    struct_path = "%s/%s_structconst.txt" % (base, ring)
    category_root = "%s/cat_%s" % (base, category)
    category_paths = sorted(
        "%s/%s" % (category_root, name)
        for name in os.listdir(os.path.join(root, category_root))
        if os.path.isfile(os.path.join(root, category_root, name)))
    expanded = {os.path.basename(struct_path): struct_path}
    expanded.update({os.path.basename(path): path for path in category_paths})
    members = _zip_files(os.path.join(root, zip_relative))
    diagnostics = []
    if set(members) != set(expanded):
        diagnostics.append(_diag(
            "INDIVIDUAL_ZIP_MEMBER_SET_DIFFERS_FROM_EXPANDED_PAYLOAD",
            [zip_relative, struct_path] + category_paths))
    for name in sorted(set(members).intersection(expanded)):
        if members[name] != _read(os.path.join(root, expanded[name])):
            diagnostics.append(_diag(
                "INDIVIDUAL_ZIP_MEMBER_BYTES_DIFFER_FROM_EXPANDED_PAYLOAD",
                [zip_relative, expanded[name]]))
    numeric = [
        path for path in category_paths
        if path.endswith(("_pentsol.txt", "_pivsol.txt", "_hexsol.txt"))]
    diagnostics.append(_diag(
        "FINITE_DECIMAL_F_R_PIVOTAL_DATA_NOT_SOURCE_EXACT",
        numeric or [zip_relative]))
    if not any(path.endswith("_hexsol.txt") for path in category_paths):
        diagnostics.append(_diag(
            "SOURCE_HEXAGON_PAYLOAD_ABSENT", [zip_relative]))
    for path in category_paths:
        raw = _read(os.path.join(root, path))
        if any(marker in raw for marker in (b"<<<<<<<", b"=======", b">>>>>>>")):
            diagnostics.append(_diag(
                "SOURCE_PAYLOAD_CONTAINS_GIT_CONFLICT_MARKERS", [path]))
    rank, coefficients = _exact_struct(
        _read(os.path.join(root, struct_path)), struct_path)
    return [struct_path, zip_relative] + category_paths, diagnostics, rank, coefficients


def _archive_entries(root):
    relative = "data/NumericCategories.zip"
    members = _zip_files(os.path.join(root, relative))
    prefix = "FusionCategories/"
    if any(not name.startswith(prefix) for name in members):
        raise ValueError("independent aggregate member escapes archive root")
    structs = {}
    category_files = defaultdict(set)
    for name in members:
        parts = name[len(prefix):].split("/")
        if len(parts) == 2 and parts[1] == "%s_structconst.txt" % parts[0]:
            structs[parts[0]] = name
        elif len(parts) == 3 and parts[1].startswith("cat_"):
            category_files[(parts[0], parts[1][4:])].add(name)
    result = []
    for (ring, category), files in sorted(category_files.items()):
        struct = structs.get(ring)
        individual = "%s%s/data_%s.zip" % (prefix, ring, category)
        if struct is None or individual not in members:
            raise ValueError("independent aggregate projection is incomplete")
        pentsol = [name for name in files if name.endswith(
            "%s_pentsol.txt" % category)]
        pivsol = [name for name in files if name.endswith(
            "%s_pivsol.txt" % category)]
        hexsol = [name for name in files if name.endswith(
            "%s_hexsol.txt" % category)]
        if len(pentsol) != 1 or len(pivsol) != 1 or len(hexsol) > 1:
            raise ValueError("independent aggregate category shape is invalid")
        rank, coefficients = _exact_struct(members[struct], struct)
        assertions = {
            "archive.category_path": "%s%s/cat_%s" % (
                prefix, ring, category),
            "archive.structconst_member_sha256": _digest(members[struct]),
            "archive.individual_zip_member_sha256": _digest(
                members[individual]),
        }
        for name in sorted(files):
            assertions["archive.member_sha256:%s" % posixpath.basename(name)] = (
                _digest(members[name]))
        diagnostics = [_diag(
            "FINITE_DECIMAL_F_R_PIVOTAL_DATA_NOT_SOURCE_EXACT", [relative])]
        if not hexsol:
            diagnostics.append(_diag(
                "SOURCE_HEXAGON_PAYLOAD_ABSENT", [relative]))
        result.append((
            ring, category, rank, coefficients, assertions, diagnostics))
    if not result:
        raise ValueError("independent aggregate projection is empty")
    return result


def _expected_records(root):
    ring_page = "pages/Lists/losmffr.md"
    category_page = "pages/Lists/losmffc.md"
    ring_text = _read(os.path.join(root, ring_page)).decode("utf-8")
    category_text = _read(os.path.join(root, category_page)).decode("utf-8")
    rings = _RING_REFERENCE.findall(ring_text)
    if not rings or len(rings) != len(set(rings)):
        raise ValueError("independent ring membership is empty or duplicated")
    listed = _DATA_REFERENCE.findall(category_text)
    if not listed or len(listed) != len(set(listed)):
        raise ValueError("independent category membership is empty or duplicated")
    if category_text.count("data/NumericCategories.zip") != 1:
        raise ValueError("independent aggregate link count is not one")

    page_root = os.path.join(root, "pages", "FRPages")
    page_rings = []
    for name in sorted(os.listdir(page_root)):
        path = os.path.join(page_root, name)
        match = re.fullmatch(
            r"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)\.md", name)
        if not match or not os.path.isfile(path) or os.path.islink(path):
            raise ValueError(
                "independent ring-detail tree contains an untyped entry")
        page_rings.append(match.group(1))
    if page_rings != sorted(rings):
        raise ValueError(
            "independent ring-detail pages and membership differ")

    payload_rings = {
        name for name in os.listdir(os.path.join(root, "data", "FusionRings"))
        if name.startswith("FR_") and os.path.isdir(os.path.join(
            root, "data", "FusionRings", name))}
    if payload_rings != set(rings):
        raise ValueError("independent ring list and payload directories differ")

    fusion = {ring: _ring_fusion(root, ring) for ring in rings}
    expected = {}
    for ring in sorted(rings):
        rank, coefficients = fusion[ring]
        base = "data/FusionRings/%s" % ring
        paths = [
            ring_page,
            "pages/FRPages/%s.md" % ring,
            "%s/chars.csv" % base,
            "%s/multtab.csv" % base,
            "%s/qdims.csv" % base,
        ]
        record_id = _ring_id(ring)
        expected[record_id] = _record_projection(
            record_id=record_id, kind="based_ring_record",
            locator="%s#%s" % (ring_page, ring), paths=paths,
            assertions=_assertions(ring_page, {
                "listed.ring_id": ring,
                "listed.ring_page": "pages/FRPages/%s.md" % ring,
            }), diagnostics=[], parents=[], rank=rank,
            coefficients=coefficients)

        directory = os.path.join(root, base)
        smat = {}
        twist = {}
        for name in os.listdir(directory):
            match = re.fullmatch(r"smat_([0-9]+)\.csv", name)
            if match:
                smat[int(match.group(1))] = "%s/%s" % (base, name)
            match = re.fullmatch(r"twistfactors_([0-9]+)\.csv", name)
            if match:
                twist[int(match.group(1))] = "%s/%s" % (base, name)
        if set(smat) != set(twist):
            raise ValueError("independent S/T block sets differ")
        for block in sorted(smat):
            rows = []
            for line in _read(os.path.join(root, twist[block])).decode(
                    "utf-8").splitlines():
                if line.strip():
                    tokens = [token.strip() for token in line.split(",")]
                    if len(tokens) != rank:
                        raise ValueError("independent twist row has wrong rank")
                    rows.append(tokens)
            for row_index, tokens in enumerate(rows, 1):
                record_id = _modular_id(ring, block, row_index)
                paths = [ring_page, "%s/multtab.csv" % base,
                         smat[block], twist[block]]
                expected[record_id] = _record_projection(
                    record_id=record_id, kind="modular_data_record",
                    locator="%s#row=%d" % (twist[block], row_index),
                    paths=paths,
                    assertions=_assertions(twist[block], {
                        "modular.block": str(block),
                        "modular.ring_id": ring,
                        "modular.row": str(row_index),
                        "modular.twist_tokens": ",".join(tokens),
                    }),
                    diagnostics=[_diag(
                        "FINITE_DECIMAL_S_T_DATA_NOT_SOURCE_EXACT",
                        [smat[block], twist[block]])],
                    parents=[_ring_id(ring)], rank=rank,
                    coefficients=coefficients)

    archive_entries = _archive_entries(root)
    archive_keys = {
        (ring, category)
        for ring, category, _rank, _coefficients, _assertions, _diagnostics
        in archive_entries
    }
    listed_keys = set(listed)
    for ring, category in sorted(listed):
        if ring not in fusion:
            raise ValueError("independent listed category has unknown parent")
        zip_relative = (
            "data/NumericCategories/%s/data_%s.zip" % (ring, category))
        paths, diagnostics, rank, coefficients = _listed_payload(
            root, ring, category, zip_relative)
        parent_rank, parent_coefficients = fusion[ring]
        if (rank, coefficients) != (parent_rank, parent_coefficients):
            parent_multtab = "data/FusionRings/%s/multtab.csv" % ring
            paths.append(parent_multtab)
            diagnostics.append(_diag(
                "CATEGORY_STRUCTCONST_DIFFERS_FROM_LISTED_RING",
                [paths[0], parent_multtab]))
        if (ring, category) not in archive_keys:
            paths.append("data/NumericCategories.zip")
            diagnostics.append(_diag(
                "LISTED_OCCURRENCE_NOT_IN_AGGREGATE_ARCHIVE",
                [zip_relative, "data/NumericCategories.zip"]))
        record_id = _listed_id(ring, category)
        expected[record_id] = _record_projection(
            record_id=record_id, kind="categorification_record",
            locator=zip_relative, paths=[category_page] + paths,
            assertions=_assertions(category_page, {
                "listed.category_id": category,
                "listed.data_link": zip_relative,
                "listed.ring_id": ring,
            }), diagnostics=diagnostics, parents=[_ring_id(ring)],
            rank=rank, coefficients=coefficients)

    for ring, category, rank, coefficients, assertions, diagnostics in (
            archive_entries):
        if ring not in fusion:
            raise ValueError("independent aggregate category has unknown parent")
        paths = ["data/NumericCategories.zip", category_page]
        parent_rank, parent_coefficients = fusion[ring]
        if (rank, coefficients) != (parent_rank, parent_coefficients):
            parent_multtab = "data/FusionRings/%s/multtab.csv" % ring
            paths.append(parent_multtab)
            diagnostics.append(_diag(
                "AGGREGATE_STRUCTCONST_DIFFERS_FROM_LISTED_RING",
                ["data/NumericCategories.zip", parent_multtab]))
        if (ring, category) not in listed_keys:
            diagnostics.append(_diag(
                "AGGREGATE_OCCURRENCE_NOT_IN_INDIVIDUAL_CATEGORY_TABLE",
                ["data/NumericCategories.zip", category_page]))
        record_id = _archive_id(ring, category)
        expected[record_id] = _record_projection(
            record_id=record_id, kind="categorification_record",
            locator="data/NumericCategories.zip!FusionCategories/%s/cat_%s" % (
                ring, category), paths=paths,
            assertions=_assertions("data/NumericCategories.zip", assertions),
            diagnostics=diagnostics, parents=[_ring_id(ring)], rank=rank,
            coefficients=coefficients)

    # Expanded structconst-only directories are still occurrences supporting
    # the corresponding ring record.
    all_paths = _paths(root)
    referenced = {
        path for projection in expected.values()
        for path in projection["raw_paths"]}
    for path in all_paths:
        if path.endswith("_structconst.txt") and path not in referenced:
            ring = path.split("/")[2]
            expected[_ring_id(ring)]["raw_paths"].append(path)
            expected[_ring_id(ring)]["raw_paths"].sort()
    return expected


def _validate_record(record, expected, artifact_root):
    direct = {
        "record_id": record["record_id"],
        "record_kind": record["record_kind"],
        "source_locator": record["source_locator"],
        "raw_paths": sorted(
            expected["raw_paths"]),
        "source_identity_assertions": record["source_identity_assertions"],
        "source_diagnostics": record["source_diagnostics"],
        "parent_record_ids": record["parent_record_ids"],
    }
    wanted = {key: expected[key] for key in direct}
    if direct != wanted or record["raw_item_ids"] != sorted(
            _item(path) for path in expected["raw_paths"]):
        raise ValueError("independent AnyonWiki record projection differs")
    if record["parse_state"] != "SOURCE_PRESENT_PARSED":
        raise ValueError("independent AnyonWiki exact-N record is unresolved")
    available = [
        mapping for mapping in record["comparison_mappings"]
        if mapping["mapping_kind"] == "exact_necessary_invariants"]
    presentations = [
        mapping for mapping in record["comparison_mappings"]
        if mapping["mapping_kind"] == "exact_presentation"]
    if (
            len(available) != 1 or available[0]["state"] != "AVAILABLE" or
            len(presentations) != 1 or
            presentations[0] != {
                "mapping_id": "%s:exact-presentation@v1" % record["record_id"],
                "mapping_kind": "exact_presentation",
                "state": "UNAVAILABLE",
                "reason": "EXACT_RECONSTRUCTION_UNAVAILABLE",
            }):
        raise ValueError("independent AnyonWiki mapping shape differs")
    mapping = available[0]
    if mapping["mapping_id"] != "%s:exact-invariants@v1" % record["record_id"]:
        raise ValueError("independent AnyonWiki mapping identity differs")
    relative = mapping["artifact"]["file"]
    profile = CI.loads_source_json(
        _read(os.path.join(artifact_root, relative)),
        "independent AnyonWiki exact profile", allow_float=False)
    SOURCE.validate_exact_reference_invariants(profile)
    body = profile["body"]
    if (
            body["source_id"] != "anyonwiki" or
            body["source_record_id"] != record["record_id"] or
            body["mapping_id"] != mapping["mapping_id"] or
            body["invariants"] != _expected_profile(
                expected["rank"], expected["coefficients"])):
        raise ValueError("independent AnyonWiki exact profile differs")


def replay(
        universe_path, *, root, artifact_root, source_registry,
        contract_path=DEFAULT_CONTRACT):
    root = _root(root)
    contract, contract_raw = _contract(contract_path)
    document, _comparisons = SOURCE.load_source_universe(
        universe_path, artifact_root=artifact_root,
        source_registry=source_registry)
    components, snapshot_sha = _snapshot(root, contract)
    pin = source_registry["sources"]["anyonwiki"]
    if pin.get("public_membership_snapshot") != {
            "identity": "anyonwiki-public-membership-snapshot@v1",
            "sha256": snapshot_sha,
            "components": components,
    }:
        raise ValueError("independent AnyonWiki snapshot differs from pin")
    if pin.get("source_universe_contract") != {
            "path": "sources/anyonwiki_universe_manifest_v1.json",
            "schema": contract["schema"],
            "id": contract["id"],
            "sha256": _digest(contract_raw),
    }:
        raise ValueError("independent AnyonWiki contract differs from pin")

    expected_records = _expected_records(root)
    actual_records = {
        record["record_id"]: record for record in document["body"]["records"]}
    if set(actual_records) != set(expected_records):
        raise ValueError("independent AnyonWiki record membership differs")
    for record_id in sorted(expected_records):
        _validate_record(
            actual_records[record_id], expected_records[record_id],
            artifact_root)

    expected_paths = _paths(root)
    attachments = {path: set() for path in expected_paths}
    for record_id, projection in expected_records.items():
        for path in projection["raw_paths"]:
            attachments[path].add(record_id)
    expected_items = []
    for path in expected_paths:
        raw = _read(os.path.join(root, path))
        name = os.path.basename(path)
        attached = sorted(attachments[path])
        if name == "NumericCategories.zip" or (
                name.startswith("data_") and name.endswith(".zip")):
            classification = "packaged_copy"
        elif (
                path in {
                    "pages/Lists/losmffc.md", "pages/Lists/losmffr.md"} or
                path.startswith("pages/FRPages/") or
                name.endswith("_structconst.txt") or
                name.startswith("smat_") or
                name.startswith("twistfactors_")):
            classification = "shared_record_support"
        elif attached:
            classification = "record_payload"
        else:
            classification = "source_auxiliary"
        expected_items.append({
            "item_id": _item(path),
            "relative_path": path,
            "byte_length": len(raw),
            "sha256": _digest(raw),
            "classification": classification,
            "record_ids": attached,
        })
    if document["body"]["source_items"] != expected_items:
        raise ValueError("independent AnyonWiki source-item accounting differs")
    enumeration = document["body"]["enumeration"]
    if enumeration != {
            "entire_pinned_snapshot": True,
            "source_item_accounting_complete": True,
            "source_local_record_identity_preserved": True,
            "deduplicated_before_accounting": False,
            "source_item_count": len(expected_items),
            "source_record_count": len(expected_records),
            "unresolved_source_item_count": 0,
            "unresolved_source_record_count": 0,
    }:
        raise ValueError("independent AnyonWiki enumeration summary differs")
    counts = Counter(
        record["record_kind"] for record in actual_records.values())
    listed_count = sum(
        record_id.startswith("anyonwiki:listed-categorification:")
        for record_id in actual_records)
    archive_count = sum(
        record_id.startswith("anyonwiki:aggregate-categorification:")
        for record_id in actual_records)
    listed_keys = {
        record_id.removeprefix("anyonwiki:listed-categorification:")
        for record_id in actual_records
        if record_id.startswith("anyonwiki:listed-categorification:")}
    archive_keys = {
        record_id.removeprefix("anyonwiki:aggregate-categorification:")
        for record_id in actual_records
        if record_id.startswith("anyonwiki:aggregate-categorification:")}
    return {
        "source_item_count": len(expected_items),
        "source_record_count": len(expected_records),
        "based_ring_record_count": counts["based_ring_record"],
        "modular_data_record_count": counts["modular_data_record"],
        "listed_categorification_record_count": listed_count,
        "aggregate_categorification_record_count": archive_count,
        "shared_categorification_locator_count": len(
            listed_keys.intersection(archive_keys)),
        "listed_only_categorification_locator_count": len(
            listed_keys - archive_keys),
        "aggregate_only_categorification_locator_count": len(
            archive_keys - listed_keys),
    }


def _main():
    parser = argparse.ArgumentParser()
    parser.add_argument("universe")
    parser.add_argument("--root", required=True)
    parser.add_argument("--artifact-root", required=True)
    parser.add_argument("--contract", default=DEFAULT_CONTRACT)
    parser.add_argument(
        "--source-registry", default=SOURCE.SOURCE_REGISTRY_PATH)
    args = parser.parse_args()
    registry = json.load(open(args.source_registry, encoding="utf-8"))
    result = replay(
        args.universe, root=args.root, artifact_root=args.artifact_root,
        source_registry=registry, contract_path=args.contract)
    print(
        "source_universe_anyonwiki_independent=PASS records=%d items=%d" % (
            result["source_record_count"], result["source_item_count"]))


if __name__ == "__main__":
    _main()
