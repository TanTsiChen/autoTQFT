"""Lossless, non-authoritative AnyonWiki SL2 source-occurrence inventory.

The adapter records exactly what the pinned source displays for one based-ring
record with SL2 data: the physical page S blocks, the physically paired page
``h`` vectors, and the finite source lexemes in the linked ``smat`` and
``twistfactors`` CSV files.  It intentionally does not choose mathematical
semantics for either page column, identify ``h`` with a twist convention,
compare a solver S matrix, or grant any scientific/release authority.

Page rows, data-link rows, CSV blocks, and modular child records are joined by
their source-local physical ordinals only.  That lossless source correlation
is not a theorem that the displayed values are correct or mutually equal.
"""

from collections import Counter, defaultdict
import hashlib
import os
import posixpath
import re
import subprocess
import unicodedata

import jsonschema

import canonical_identity as CI
import external_record_native_claim_profile as NATIVE
import source_universe as SOURCE
import source_universe_anyonwiki as ANYONWIKI_SOURCE


INVENTORY_SCHEMA = (
    "anyonwiki-sl2-source-occurrence-inventory@v1-candidate")
INVENTORY_AUTHORITY = (
    "lossless_source_occurrences_only_sl2_and_h_semantics_unresolved_no_"
    "source_correctness_no_reproduction_no_mapping_no_external_error_no_"
    "disposition_no_admission_no_writer_no_product")
SEMANTIC_SCHEMA = "anyonwiki-sl2-lossless-source-semantics@v1-candidate"
SEMANTIC_AUTHORITY = (
    "source_occurrence_tokens_only_no_mathematical_sl2_or_twist_semantics_"
    "no_source_correctness_no_reproduction_no_external_error_no_disposition_"
    "no_admission_no_writer_no_product")

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "anyonwiki_sl2_source_occurrence_inventory_v1_candidate.schema.json")

_RING = re.compile(r"^FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+$")
_BASE_RECORD = re.compile(
    r"^anyonwiki:based-ring:(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)$")
_MODULAR_RECORD = re.compile(
    r"^anyonwiki:modular-data:"
    r"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+):block-([0-9]+):row-([0-9]+)$")
_RING_LINK = re.compile(
    rb"\{%\s*link\s+pages/FRPages/"
    rb"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)\.md\s*%\}")
_HEADING = re.compile(rb"(?m)^# ([^\r\n]+)\n")
_PAGE_ROW = re.compile(
    rb"(?m)^\| \$\$ (.*?) \$\$ \| \$\$ (.*?) \$\$ \|(?:\n|$)")
_DATA_LINK = re.compile(
    rb"(?m)^\* \[ S-Matrix ([0-9]+) \]"
    rb"\(\{% link (data/FusionRings/"
    rb"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)/smat_([0-9]+)\.csv) %\}\), "
    rb"\[ Twist Factors([0-9]+) \]"
    rb"\(\{% link (data/FusionRings/"
    rb"FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+/twistfactors_([0-9]+)\.csv) %\}\)"
    rb"(?:\n|$)")
_UNSIGNED_DECIMAL = rb"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
_FINITE_LEXEME = re.compile(
    rb"^[+-]?" + _UNSIGNED_DECIMAL +
    rb"(?: I| [+-] " + _UNSIGNED_DECIMAL + rb" I)?$")

_SL2_HEADING = r"Representations of $SL_2(\mathbb{Z})$"
_SEMANTIC_PROFILE = {
    "schema": SEMANTIC_SCHEMA,
    "authority": SEMANTIC_AUTHORITY,
    "source_id": "anyonwiki",
    "inventory_scope": (
        "data_present_based_ring_page_physical_sl2_rows_linked_csv_files_and_"
        "modular_child_record_occurrences"),
    "page_s_role": "EXACT_SOURCE_TOKEN_OCCURRENCE_SEMANTICS_UNRESOLVED",
    "page_h_role": "EXACT_SOURCE_TOKEN_OCCURRENCE_SEMANTICS_UNRESOLVED",
    "csv_role": "FINITE_PRECISION_SOURCE_LEXEME_OCCURRENCE",
    "association_role": "SOURCE_PHYSICAL_BLOCK_AND_ROW_ORDINALS_ONLY",
    "mathematical_alignment_claimed": False,
    "source_correctness_authority": False,
    "source_inventory_release_authority": False,
    "native_profile_reproduction_authority": False,
    "mapping_authority": False,
    "external_error_authority": False,
    "record_disposition_authority": False,
    "admission_authority": False,
    "writer_authority": False,
    "product_authority": False,
}
_FALSE_BOUNDARIES = {
    "page_s_mathematical_semantics_resolved": False,
    "page_h_mathematical_semantics_resolved": False,
    "h_to_twist_convention_selected": False,
    "sl2_representation_claimed": False,
    "projective_normalization_selected": False,
    "gauge_or_basis_order_selected": False,
    "csv_precision_certificate_supplied": False,
    "solver_s_compared": False,
    "source_correctness_authority": False,
    "source_inventory_release_authority": False,
    "native_profile_reproduction_authority": False,
    "mapping_authority": False,
    "external_error_authority": False,
    "record_disposition_authority": False,
    "admission_authority": False,
    "writer_authority": False,
    "product_authority": False,
}


class AnyonWikiSL2InventoryRejected(ValueError):
    """The source projection or candidate closure is malformed."""


class AnyonWikiSL2InventoryOperationalUnavailable(RuntimeError):
    """Pinned bytes are unavailable; no scientific verdict follows."""


def _read(path):
    try:
        with open(path, "rb") as stream:
            return stream.read()
    except OSError as exc:
        raise AnyonWikiSL2InventoryOperationalUnavailable(
            "required pinned source bytes are unavailable") from exc


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _portable_text(raw, label):
    try:
        value = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiSL2InventoryRejected(label + " is not UTF-8") from exc
    if (
            unicodedata.normalize("NFC", value) != value or
            any(ord(character) < 32 and character not in "\n\t"
                for character in value)):
        raise AnyonWikiSL2InventoryRejected(label + " is not portable text")
    return value


def _portable_relative(value, label):
    if (
            not isinstance(value, str) or not value or value.startswith("/") or
            "\\" in value or posixpath.normpath(value) != value or
            any(part in {"", ".", ".."} for part in value.split("/"))):
        raise AnyonWikiSL2InventoryRejected(label + " is not portable")
    return value


def _resolve_root(configured):
    candidates = [configured]
    if configured:
        candidates.append(os.path.join(configured, "anyonwiki.github.io"))
    for candidate in candidates:
        if candidate and os.path.isfile(
                os.path.join(candidate, "pages", "Lists", "losmffr.md")):
            return os.path.realpath(candidate)
    raise AnyonWikiSL2InventoryOperationalUnavailable(
        "cannot resolve the pinned AnyonWiki checkout")


def _snapshot_git_head(root):
    try:
        process = subprocess.run(
            ["git", "-C", root, "rev-parse", "HEAD"],
            capture_output=True, text=True, check=True)
    except (OSError, subprocess.SubprocessError) as exc:
        raise AnyonWikiSL2InventoryOperationalUnavailable(
            "pinned AnyonWiki git identity is unavailable") from exc
    head = process.stdout.strip().lower()
    if re.fullmatch(r"[0-9a-f]{40,64}", head) is None:
        raise AnyonWikiSL2InventoryRejected(
            "AnyonWiki git identity is malformed")
    return head


def _authenticate_pinned_root(root, source_registry):
    """Authenticate the complete configured source tree without mappings."""
    try:
        contract, contract_raw = ANYONWIKI_SOURCE._load_contract()
        source = source_registry["sources"]["anyonwiki"]
        expected_contract = source["source_universe_contract"]
        expected_snapshot = source["public_membership_snapshot"]
    except OSError as exc:
        raise AnyonWikiSL2InventoryOperationalUnavailable(
            "pinned AnyonWiki source contract is unavailable") from exc
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise AnyonWikiSL2InventoryRejected(
            "pinned AnyonWiki source contract or registry is malformed") from exc
    actual_contract = {
        "path": "sources/anyonwiki_universe_manifest_v1.json",
        "schema": contract["schema"],
        "id": contract["id"],
        "sha256": _sha256(contract_raw),
    }
    if expected_contract != actual_contract:
        raise AnyonWikiSL2InventoryRejected(
            "AnyonWiki source-universe contract binding is stale")
    try:
        components, digest = ANYONWIKI_SOURCE._snapshot_components(
            root, contract, git_head_reader=_snapshot_git_head)
    except AnyonWikiSL2InventoryOperationalUnavailable:
        raise
    except OSError as exc:
        raise AnyonWikiSL2InventoryOperationalUnavailable(
            "pinned AnyonWiki snapshot bytes are unavailable") from exc
    except (RuntimeError, ValueError) as exc:
        raise AnyonWikiSL2InventoryRejected(
            "configured AnyonWiki snapshot is not a portable source tree") from exc
    actual_snapshot = {
        "identity": contract["snapshot_membership"]["snapshot_identity"],
        "sha256": digest,
        "components": components,
    }
    if expected_snapshot != actual_snapshot:
        raise AnyonWikiSL2InventoryRejected(
            "configured AnyonWiki root differs from the pinned snapshot")


_SOURCE_RECORD_FIELDS = {
    "record_id", "record_kind", "source_locator", "raw_item_ids",
    "source_identity_assertions", "source_diagnostics", "parent_record_ids",
    "parse_state",
}

_SOURCE_ITEM_ID_DOMAIN = b"autoTQFT\0anyonwiki-source-item@v1\0"
_SOURCE_ITEM_CLASSIFICATIONS = {
    "record_payload", "shared_record_support", "packaged_copy",
    "record_availability_evidence", "source_auxiliary",
    "unresolved_source_item",
}
_SOURCE_PARSE_STATES = {
    "SOURCE_PRESENT_PARSED", "SOURCE_FIELD_ABSENT",
    "SOURCE_PARSE_UNRESOLVED",
}


def _expected_source_item_id(relative_path):
    return "anyonwiki:item-sha256:" + hashlib.sha256(
        _SOURCE_ITEM_ID_DOMAIN + relative_path.encode("utf-8")).hexdigest()


def _source_only_record(record):
    if (
            not isinstance(record, dict) or
            not _SOURCE_RECORD_FIELDS.issubset(record) or
            set(record) - _SOURCE_RECORD_FIELDS - {"comparison_mappings"}):
        raise AnyonWikiSL2InventoryRejected(
            "source record has an unknown source-layer shape")
    return {key: CI.loads_exact_json(CI.canonical_json(record[key]))
            for key in sorted(_SOURCE_RECORD_FIELDS)}


def _source_only_universe(universe, source_registry):
    """Validate only source-layer fields; derived mappings are out of scope."""
    try:
        exact = CI.loads_exact_json(CI.canonical_json(universe))
        body = exact["body"]
    except (KeyError, TypeError, ValueError) as exc:
        raise AnyonWikiSL2InventoryRejected(
            "source universe is not exact source-layer JSON") from exc
    expected_universe_id = "source-local-universe-sha256:" + hashlib.sha256(
        b"autoTQFT\0source-local-universe@v1\0" +
        CI.canonical_bytes(body)).hexdigest()
    if (
            set(exact) != {"schema", "universe_id", "body"} or
            exact["schema"] != SOURCE.UNIVERSE_SCHEMA or
            exact["universe_id"] != expected_universe_id or
            body.get("authority") != SOURCE.UNIVERSE_AUTHORITY or
            body.get("source_id") != "anyonwiki" or
            body.get("universe_role") != "external_source" or
            body.get("snapshot") != SOURCE.source_snapshot_from_registry(
                "anyonwiki", source_registry)):
        raise AnyonWikiSL2InventoryRejected(
            "source universe identity or pinned snapshot is stale")
    records = body.get("records")
    items = body.get("source_items")
    enumeration = body.get("enumeration")
    if not isinstance(records, list) or not isinstance(items, list) or not (
            isinstance(enumeration, dict)):
        raise AnyonWikiSL2InventoryRejected(
            "source universe record/item enumeration is malformed")
    record_ids = [record.get("record_id") if isinstance(record, dict) else None
                  for record in records]
    item_paths = [item.get("relative_path") if isinstance(item, dict) else None
                  for item in items]
    if (
            any(not isinstance(value, str) for value in record_ids) or
            any(not isinstance(value, str) for value in item_paths) or
            record_ids != sorted(record_ids) or item_paths != sorted(item_paths)):
        raise AnyonWikiSL2InventoryRejected(
            "source universe records or items are out of source order")
    record_by_id = {}
    source_records = []
    for record in records:
        projected = _source_only_record(record)
        record_id = projected["record_id"]
        if (
                not isinstance(record_id, str) or not record_id or
                record_id in record_by_id or
                projected["raw_item_ids"] != sorted(
                    projected["raw_item_ids"]) or
                len(projected["raw_item_ids"]) != len(set(
                    projected["raw_item_ids"])) or
                projected["parent_record_ids"] != sorted(
                    projected["parent_record_ids"]) or
                len(projected["parent_record_ids"]) != len(set(
                    projected["parent_record_ids"]))):
            raise AnyonWikiSL2InventoryRejected(
                "source record identities or source references are aliased")
        record_by_id[record_id] = projected
        source_records.append(projected)
    item_by_id = {}
    item_by_path = {}
    required_item_fields = {
        "item_id", "relative_path", "byte_length", "sha256",
        "classification", "record_ids",
    }
    for item in items:
        if not isinstance(item, dict) or set(item) != required_item_fields:
            raise AnyonWikiSL2InventoryRejected(
                "source item shape changed")
        path = _portable_relative(item["relative_path"], "source item path")
        if (
                item["item_id"] != _expected_source_item_id(path) or
                item["item_id"] in item_by_id or path in item_by_path or
                item["classification"] not in _SOURCE_ITEM_CLASSIFICATIONS or
                item["record_ids"] != sorted(item["record_ids"]) or
                len(item["record_ids"]) != len(set(item["record_ids"])) or
                not set(item["record_ids"]).issubset(record_by_id)):
            raise AnyonWikiSL2InventoryRejected(
                "source item identity or reverse attachment is aliased")
        item_by_id[item["item_id"]] = item
        item_by_path[path] = item
    reverse = defaultdict(list)
    for record_id, record in record_by_id.items():
        if (
                not set(record["raw_item_ids"]).issubset(item_by_id) or
                not set(record["parent_record_ids"]).issubset(record_by_id) or
                record_id in record["parent_record_ids"]):
            raise AnyonWikiSL2InventoryRejected(
                "source record references an absent item or parent")
        for item_id in record["raw_item_ids"]:
            reverse[item_id].append(record_id)
    if any(sorted(reverse[item_id]) != item["record_ids"]
           for item_id, item in item_by_id.items()):
        raise AnyonWikiSL2InventoryRejected(
            "source item/record reverse accounting differs")
    unresolved_source_item_count = sum(
        item["classification"] == "unresolved_source_item" for item in items)
    if any(record["parse_state"] not in _SOURCE_PARSE_STATES
           for record in source_records):
        raise AnyonWikiSL2InventoryRejected(
            "source record has a non-external parse state")
    unresolved_source_record_count = sum(
        record["parse_state"] in {
            "SOURCE_FIELD_ABSENT", "SOURCE_PARSE_UNRESOLVED"}
        for record in source_records)
    if (
            enumeration.get("source_item_count") != len(items) or
            enumeration.get("source_record_count") != len(records) or
            enumeration.get("unresolved_source_item_count") !=
            unresolved_source_item_count or
            enumeration.get("unresolved_source_record_count") !=
            unresolved_source_record_count or
            enumeration.get("entire_pinned_snapshot") is not True or
            enumeration.get("source_item_accounting_complete") is not True or
            enumeration.get("source_local_record_identity_preserved") is not True or
            enumeration.get("deduplicated_before_accounting") is not False):
        raise AnyonWikiSL2InventoryRejected(
            "source universe enumeration summary is stale")
    return exact, record_by_id, item_by_path


def _schema_document():
    try:
        return CI.loads_exact_json(_read(SCHEMA_PATH).decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise AnyonWikiSL2InventoryRejected(
            "SL2 source-inventory schema is not exact JSON") from exc


def _span(raw, start, end):
    if (
            isinstance(start, bool) or isinstance(end, bool) or
            not isinstance(start, int) or not isinstance(end, int) or
            start < 0 or end <= start or end > len(raw)):
        raise AnyonWikiSL2InventoryRejected("source occurrence span is invalid")
    piece = raw[start:end]
    return {
        "byte_start": start,
        "byte_end_exclusive": end,
        "byte_count": len(piece),
        "sha256": _sha256(piece),
    }


def _check_span(raw, value, label):
    if not isinstance(value, dict):
        raise AnyonWikiSL2InventoryRejected(label + " span is not an object")
    expected = _span(raw, value.get("byte_start"),
                     value.get("byte_end_exclusive"))
    if value != expected:
        raise AnyonWikiSL2InventoryRejected(label + " span metadata is stale")
    return raw[value["byte_start"]:value["byte_end_exclusive"]]


def _artifact(artifacts, schema, raw, *, media_type="application/json"):
    reference = NATIVE.artifact_reference(
        schema, raw, media_type=media_type)
    prior = artifacts.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise AnyonWikiSL2InventoryRejected(
            "content artifact identity aliases unequal bytes")
    artifacts[reference["artifact_id"]] = bytes(raw)
    return reference


def _source_file(reference, relative_path, item, raw):
    return {
        "relative_path": relative_path,
        "raw_item_id": item["item_id"],
        "artifact_id": reference["artifact_id"],
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }


def _source_item(items, root, relative, *, required_record_ids=()):
    _portable_relative(relative, "AnyonWiki source path")
    try:
        item = items[relative]
    except KeyError as exc:
        raise AnyonWikiSL2InventoryRejected(
            "required source item is absent from the source universe") from exc
    if not set(required_record_ids).issubset(item["record_ids"]):
        raise AnyonWikiSL2InventoryRejected(
            "source item attachment omits its required source record")
    raw = _read(os.path.join(root, *relative.split("/")))
    if (len(raw), _sha256(raw)) != (item["byte_length"], item["sha256"]):
        raise AnyonWikiSL2InventoryRejected(
            "pinned source item bytes differ from the source universe")
    return item, raw


def _listing_occurrence(raw, ring):
    marker = ("pages/FRPages/%s.md" % ring).encode("ascii")
    offset = 0
    found = []
    for line in raw.splitlines(keepends=True):
        if marker in line:
            found.append((offset, offset + len(line), line))
        offset += len(line)
    if (
            offset != len(raw) or len(found) != 1 or
            _RING_LINK.findall(found[0][2]) != [ring.encode("ascii")]):
        raise AnyonWikiSL2InventoryRejected(
            "listing does not contain one exact based-ring row")
    return found[0]


def _sections(page):
    if not page or b"\r" in page:
        raise AnyonWikiSL2InventoryRejected(
            "detail page is empty or has an undeclared newline convention")
    _portable_text(page, "based-ring detail page")
    matches = list(_HEADING.finditer(page))
    result = {}
    for ordinal, match in enumerate(matches):
        name = _portable_text(match.group(1), "page heading")
        if name in result:
            raise AnyonWikiSL2InventoryRejected("detail page repeats a heading")
        end = matches[ordinal + 1].start() if ordinal + 1 < len(matches) \
            else len(page)
        result[name] = (match.start(), end, match.end())
    return result


def _page_s_occurrence(page, absolute_start, raw, rank):
    arrays = list(re.finditer(
        rb"\\begin\{array\}\{([^}]*)\}(.*?)\\end\{array\}", raw, re.S))
    if len(arrays) != 1:
        raise AnyonWikiSL2InventoryRejected(
            "page S source token lacks one array occurrence")
    array = arrays[0]
    rows = [row.strip() for row in array.group(2).split(b"\\\\")
            if row.strip()]
    cells = [[cell.strip() for cell in row.split(b"&")] for row in rows]
    if (
            len(cells) != rank or
            any(len(row) != rank or any(not cell for cell in row)
                for row in cells)):
        raise AnyonWikiSL2InventoryRejected(
            "page S source token is not an observed rank-shaped grid")
    return {
        "span": _span(page, absolute_start, absolute_start + len(raw)),
        "source_token": _portable_text(raw, "page S source token"),
        "declared_array_column_spec": _portable_text(
            array.group(1), "page S array column specification"),
        "source_token_rows": [[
            _portable_text(cell, "page S scalar source token")
            for cell in row] for row in cells],
        "observed_row_count": len(cells),
        "observed_column_counts": [len(row) for row in cells],
    }


def _page_h_occurrences(page, absolute_start, raw, rank):
    array = re.fullmatch(
        rb"\\begin\{array\}\{l\}(.*?)\\end\{array\}", raw, re.S)
    if array is None:
        raise AnyonWikiSL2InventoryRejected(
            "page h source token escaped its array occurrence")
    vector_pattern = (
        re.compile(rb"\\left\((.*?)\\right\)", re.S) if rank > 1 else
        re.compile(rb"\((.*?)\)", re.S))
    vectors = list(vector_pattern.finditer(array.group(1)))
    if not vectors:
        raise AnyonWikiSL2InventoryRejected(
            "page h source token contains no vector occurrence")
    remainder = vector_pattern.sub(b"", array.group(1))
    if remainder.strip(b" \\n\\t\\"):
        raise AnyonWikiSL2InventoryRejected(
            "page h array contains an unaccounted source token")
    inner_start = absolute_start + array.start(1)
    result = []
    for vector in vectors:
        coordinates = [token.strip() for token in vector.group(1).split(b",")]
        if len(coordinates) != rank or any(not token for token in coordinates):
            raise AnyonWikiSL2InventoryRejected(
                "page h vector is not an observed rank-shaped token tuple")
        start = inner_start + vector.start()
        end = inner_start + vector.end()
        result.append({
            "span": _span(page, start, end),
            "source_token": _portable_text(
                page[start:end], "page h vector source token"),
            "coordinate_tokens": [
                _portable_text(token, "page h coordinate source token")
                for token in coordinates],
        })
    return result


def _page_blocks(page, rank):
    sections = _sections(page)
    try:
        start, end, _body = sections[_SL2_HEADING]
    except KeyError as exc:
        raise AnyonWikiSL2InventoryRejected(
            "detail page lacks the SL2 source section") from exc
    section = page[start:end]
    header = b"| $$ S $$-matrix | Twist factors |\n"
    divider = b"| :------ | :------ |\n"
    if section.count(header) != 1 or section.count(divider) != 1:
        raise AnyonWikiSL2InventoryRejected(
            "SL2 source table header is absent or ambiguous")
    row_matches = list(_PAGE_ROW.finditer(section))
    candidate_lines = [
        line for line in section.splitlines(keepends=True)
        if line.startswith(b"| $$ ") and line != header]
    if len(row_matches) != len(candidate_lines) or not row_matches:
        raise AnyonWikiSL2InventoryRejected(
            "SL2 source table rows are incomplete or ambiguous")
    blocks = []
    for ordinal, match in enumerate(row_matches, 1):
        row_start = start + match.start()
        row_end = start + match.end()
        s_start = start + match.start(1)
        h_start = start + match.start(2)
        blocks.append({
            "block_ordinal": ordinal,
            "page_table_row_span": _span(page, row_start, row_end),
            "page_s": _page_s_occurrence(
                page, s_start, match.group(1), rank),
            "page_h_vectors": _page_h_occurrences(
                page, h_start, match.group(2), rank),
        })
    return blocks, _span(page, start, end)


def _data_links(page, ring):
    sections = _sections(page)
    try:
        start, end, _body = sections["Data"]
    except KeyError as exc:
        raise AnyonWikiSL2InventoryRejected(
            "detail page lacks its Data section") from exc
    section = page[start:end]
    matches = list(_DATA_LINK.finditer(section))
    candidate_lines = [line for line in section.splitlines(keepends=True)
                       if b"[ S-Matrix " in line]
    if not matches or len(matches) != len(candidate_lines):
        raise AnyonWikiSL2InventoryRejected(
            "Data section S/twist links are incomplete or ambiguous")
    links = []
    for ordinal, match in enumerate(matches, 1):
        values = [int(match.group(index)) for index in (1, 4, 5, 7)]
        block_id = values[0]
        if len(set(values)) != 1 or match.group(3).decode("ascii") != ring:
            raise AnyonWikiSL2InventoryRejected(
                "Data link row cross-labels its ring or block")
        smat = match.group(2).decode("ascii")
        twist = match.group(6).decode("ascii")
        expected_twist = "data/FusionRings/%s/twistfactors_%d.csv" % (
            ring, block_id)
        if twist != expected_twist:
            raise AnyonWikiSL2InventoryRejected(
                "Data link row names a noncanonical twist path")
        links.append({
            "block_ordinal": ordinal,
            "source_block_id": block_id,
            "span": _span(page, start + match.start(), start + match.end()),
            "smat_relative_path": smat,
            "twist_relative_path": twist,
        })
    ids = [row["source_block_id"] for row in links]
    if len(ids) != len(set(ids)) or ids != sorted(ids):
        raise AnyonWikiSL2InventoryRejected(
            "Data link block IDs are repeated or out of source order")
    return links, _span(page, start, end)


def _finite_csv(raw, rank, label, *, square):
    if not raw or b"\r" in raw:
        raise AnyonWikiSL2InventoryRejected(
            label + " is empty or has an undeclared newline convention")
    lines = raw.splitlines(keepends=True)
    if b"".join(lines) != raw or any(line in (b"", b"\n") for line in lines):
        raise AnyonWikiSL2InventoryRejected(
            label + " physical row accounting is not lossless")
    tokens = []
    offset = 0
    row_widths = []
    for row_ordinal, physical in enumerate(lines, 1):
        content = physical[:-1] if physical.endswith(b"\n") else physical
        segments = content.split(b",")
        if any(not segment.strip(b" \t") for segment in segments):
            raise AnyonWikiSL2InventoryRejected(label + " has an empty token")
        row_widths.append(len(segments))
        segment_start = 0
        for column_ordinal, segment in enumerate(segments, 1):
            left = len(segment) - len(segment.lstrip(b" \t"))
            right = len(segment.rstrip(b" \t"))
            token = segment[left:right]
            if _FINITE_LEXEME.fullmatch(token) is None:
                raise AnyonWikiSL2InventoryRejected(
                    label + " contains a non-finite source lexeme")
            start = offset + segment_start + left
            end = offset + segment_start + right
            tokens.append({
                "row_ordinal": row_ordinal,
                "column_ordinal": column_ordinal,
                "byte_start": start,
                "byte_end_exclusive": end,
                "byte_count": end - start,
                "sha256": _sha256(raw[start:end]),
                "lexeme": token.decode("ascii"),
            })
            segment_start += len(segment) + 1
        offset += len(physical)
    if (
            any(width != rank for width in row_widths) or
            (square and len(lines) != rank)):
        raise AnyonWikiSL2InventoryRejected(
            label + " does not have its source-record rank shape")
    return {
        "row_count": len(lines),
        "column_count": rank,
        "token_count": len(tokens),
        "tokens": tokens,
        "finite_decimal_lexemes_only": True,
        "exact_raw_bound": True,
    }


def _child_groups(records, base_record_id, ring):
    groups = defaultdict(list)
    for record_id, record in records.items():
        match = _MODULAR_RECORD.fullmatch(record_id)
        is_direct_child = (
            record["record_kind"] == "modular_data_record" and
            record["parent_record_ids"] == [base_record_id])
        is_ring_modular_id = match is not None and match.group(1) == ring
        if not is_direct_child and not is_ring_modular_id:
            continue
        if (
                match is None or match.group(1) != ring or
                record["record_kind"] != "modular_data_record" or
                record["parent_record_ids"] != [base_record_id] or
                record["parse_state"] != "SOURCE_PRESENT_PARSED"):
            raise AnyonWikiSL2InventoryRejected(
                "modular child record escaped its based-ring parent")
        groups[int(match.group(2))].append((int(match.group(3)), record))
    for block_id, rows in groups.items():
        rows.sort(key=lambda pair: pair[0])
        if [ordinal for ordinal, _record in rows] != list(
                range(1, len(rows) + 1)):
            raise AnyonWikiSL2InventoryRejected(
                "modular child row ordinals are not contiguous")
    return dict(groups)


def _validate_child(
        record, *, base_record_id, ring, block_id, row_ordinal,
        listing_item, multtab_item, smat_item, twist_item, twist_tokens):
    expected_id = "anyonwiki:modular-data:%s:block-%d:row-%d" % (
        ring, block_id, row_ordinal)
    expected_raw_ids = sorted([
        listing_item["item_id"], multtab_item["item_id"],
        smat_item["item_id"], twist_item["item_id"],
    ])
    expected_assertions = sorted([
        {"raw_item_id": twist_item["item_id"],
         "field": "modular.block", "value": str(block_id)},
        {"raw_item_id": twist_item["item_id"],
         "field": "modular.ring_id", "value": ring},
        {"raw_item_id": twist_item["item_id"],
         "field": "modular.row", "value": str(row_ordinal)},
        {"raw_item_id": twist_item["item_id"],
         "field": "modular.twist_tokens", "value": ",".join(twist_tokens)},
    ], key=lambda row: (row["raw_item_id"], row["field"], row["value"]))
    expected_diagnostic = [{
        "code": "FINITE_DECIMAL_S_T_DATA_NOT_SOURCE_EXACT",
        "raw_item_ids": sorted([smat_item["item_id"], twist_item["item_id"]]),
    }]
    if (
            record["record_id"] != expected_id or
            record["record_kind"] != "modular_data_record" or
            record["parent_record_ids"] != [base_record_id] or
            record["source_locator"] != (
                twist_item["relative_path"] + "#row=%d" % row_ordinal) or
            record["raw_item_ids"] != expected_raw_ids or
            record["source_identity_assertions"] != expected_assertions or
            record["source_diagnostics"] != expected_diagnostic or
            record["parse_state"] != "SOURCE_PRESENT_PARSED"):
        raise AnyonWikiSL2InventoryRejected(
            "modular child record differs from its exact source join")


def _validate_base_record(record, ring, items):
    core_paths = {
        "pages/Lists/losmffr.md",
        "pages/FRPages/%s.md" % ring,
        "data/FusionRings/%s/chars.csv" % ring,
        "data/FusionRings/%s/multtab.csv" % ring,
        "data/FusionRings/%s/qdims.csv" % ring,
    }
    item_by_id = {item["item_id"]: item for item in items.values()}
    try:
        attached = {
            item_by_id[item_id]["relative_path"]
            for item_id in record["raw_item_ids"]}
    except KeyError as exc:
        raise AnyonWikiSL2InventoryRejected(
            "based-ring record names an unknown raw source item") from exc
    extras = attached - core_paths
    legal_extra = "data/NumericCategories/%s/%s_structconst.txt" % (ring, ring)
    if core_paths - attached or not extras.issubset({legal_extra}):
        raise AnyonWikiSL2InventoryRejected(
            "based-ring raw-item closure omits core support or adds an "
            "unregistered source item")
    if any(
            record["record_id"] not in items[path]["record_ids"]
            for path in attached):
        raise AnyonWikiSL2InventoryRejected(
            "based-ring raw-item reverse attachment is incomplete")
    listing_id = items["pages/Lists/losmffr.md"]["item_id"]
    assertions = sorted([
        {"raw_item_id": listing_id, "field": "listed.ring_id",
         "value": ring},
        {"raw_item_id": listing_id, "field": "listed.ring_page",
         "value": "pages/FRPages/%s.md" % ring},
    ], key=lambda row: (row["raw_item_id"], row["field"], row["value"]))
    if (
            record["source_locator"] !=
                "pages/Lists/losmffr.md#%s" % ring or
            record["source_identity_assertions"] != assertions or
            record["parent_record_ids"] != [] or
            record["source_diagnostics"] != [] or
            record["parse_state"] != "SOURCE_PRESENT_PARSED"):
        raise AnyonWikiSL2InventoryRejected(
            "based-ring record differs from its exact listing-derived join")


def _projection(record, records, items, root):
    match = _BASE_RECORD.fullmatch(record["record_id"])
    if match is None or record["record_kind"] != "based_ring_record":
        raise AnyonWikiSL2InventoryRejected(
            "SL2 inventory requires one AnyonWiki based-ring record")
    ring = match.group(1)
    rank = int(ring.split("_")[1])
    _validate_base_record(record, ring, items)
    listing_path = "pages/Lists/losmffr.md"
    page_path = "pages/FRPages/%s.md" % ring
    multtab_path = "data/FusionRings/%s/multtab.csv" % ring
    listing_item, listing_raw = _source_item(
        items, root, listing_path, required_record_ids=[record["record_id"]])
    page_item, page_raw = _source_item(
        items, root, page_path, required_record_ids=[record["record_id"]])
    multtab_item, _multtab_raw = _source_item(
        items, root, multtab_path, required_record_ids=[record["record_id"]])
    listing_start, listing_end, listing_row = _listing_occurrence(
        listing_raw, ring)
    page_blocks, sl2_span = _page_blocks(page_raw, rank)
    data_links, data_span = _data_links(page_raw, ring)
    if len(page_blocks) != len(data_links):
        raise AnyonWikiSL2InventoryRejected(
            "page SL2 rows and Data link rows differ in count")
    child_groups = _child_groups(records, record["record_id"], ring)
    if set(child_groups) != {link["source_block_id"] for link in data_links}:
        raise AnyonWikiSL2InventoryRejected(
            "page Data blocks and modular child records differ")
    blocks = []
    global_pair_ordinal = 0
    for page_block, link in zip(page_blocks, data_links):
        if page_block["block_ordinal"] != link["block_ordinal"]:
            raise AnyonWikiSL2InventoryRejected(
                "page and Data block ordinals diverged")
        block_id = link["source_block_id"]
        child_rows = child_groups[block_id]
        child_ids = [child["record_id"] for _row, child in child_rows]
        smat_item, smat_raw = _source_item(
            items, root, link["smat_relative_path"],
            required_record_ids=child_ids)
        twist_item, twist_raw = _source_item(
            items, root, link["twist_relative_path"],
            required_record_ids=child_ids)
        if (
                smat_item["record_ids"] != sorted(child_ids) or
                twist_item["record_ids"] != sorted(child_ids)):
            raise AnyonWikiSL2InventoryRejected(
                "S/twist source item reverse attachments differ from the "
                "complete block child inventory")
        smat = _finite_csv(
            smat_raw, rank, "S CSV source occurrence", square=True)
        twist = _finite_csv(
            twist_raw, rank, "twist CSV source occurrence", square=False)
        if (
                twist["row_count"] != len(page_block["page_h_vectors"]) or
                twist["row_count"] != len(child_rows)):
            raise AnyonWikiSL2InventoryRejected(
                "page h, twist CSV, and modular child row counts differ")
        twist_rows = defaultdict(list)
        for token in twist["tokens"]:
            twist_rows[token["row_ordinal"]].append(token["lexeme"])
        for row_ordinal, child in child_rows:
            _validate_child(
                child, base_record_id=record["record_id"], ring=ring,
                block_id=block_id, row_ordinal=row_ordinal,
                listing_item=listing_item, multtab_item=multtab_item,
                smat_item=smat_item, twist_item=twist_item,
                twist_tokens=twist_rows[row_ordinal])
        blocks.append({
            **page_block,
            "source_block_id": block_id,
            "data_link": link,
            "smat_item": smat_item,
            "smat_raw": smat_raw,
            "smat": smat,
            "twist_item": twist_item,
            "twist_raw": twist_raw,
            "twist": twist,
            "child_rows": child_rows,
        })
        for vector in page_block["page_h_vectors"]:
            global_pair_ordinal += 1
            vector["global_pair_ordinal"] = global_pair_ordinal
    return {
        "record": record,
        "ring": ring,
        "rank": rank,
        "listing_item": listing_item,
        "listing_raw": listing_raw,
        "listing_row": listing_row,
        "listing_row_span": _span(listing_raw, listing_start, listing_end),
        "page_item": page_item,
        "page_raw": page_raw,
        "sl2_span": sl2_span,
        "data_span": data_span,
        "blocks": blocks,
    }


def _ordinal_digest(record_id, blocks):
    body = {
        "source_record_id": record_id,
        "blocks": [{
            "block_ordinal": block["block_ordinal"],
            "source_block_id": block["source_block_id"],
            "page_table_row_sha256": block["page_table_row_span"]["sha256"],
            "page_s_sha256": block["page_s"]["span"]["sha256"],
            "page_h_sha256": [
                vector["span"]["sha256"]
                for vector in block["page_h_vectors"]],
            "smat_sha256": block["smat_raw_sha256"],
            "twist_sha256": block["twist_raw_sha256"],
            "modular_record_ids": [
                vector["modular_record_id"]
                for vector in block["page_h_vectors"]],
        } for block in blocks],
    }
    return _sha256(CI.canonical_bytes(body))


def _inventory(projection, references, raw_field_count):
    blocks = []
    block_keys = []
    pairing_keys = []
    child_ids = []
    child_artifact_ids = []
    for source, refs in zip(projection["blocks"], references["blocks"]):
        block_ordinal = source["block_ordinal"]
        block_id = source["source_block_id"]
        block_key = "block-ordinal-%d:source-block-%d" % (
            block_ordinal, block_id)
        block_keys.append(block_key)
        vectors = []
        for (row_ordinal, child), vector, child_ref in zip(
                source["child_rows"], source["page_h_vectors"],
                refs["child_records"]):
            global_ordinal = vector["global_pair_ordinal"]
            pairing_keys.append(
                "%s:pair-%d:global-%d" % (
                    block_key, row_ordinal, global_ordinal))
            child_ids.append(child["record_id"])
            child_artifact_ids.append(child_ref["artifact_id"])
            vectors.append({
                "pair_ordinal_within_block": row_ordinal,
                "global_pair_ordinal": global_ordinal,
                "span": vector["span"],
                "source_token": vector["source_token"],
                "coordinate_tokens": vector["coordinate_tokens"],
                "modular_record_id": child["record_id"],
                "modular_record_artifact_id": child_ref["artifact_id"],
                "twist_csv_row_ordinal": row_ordinal,
            })
        smat = {
            "source_file": _source_file(
                refs["smat"], source["smat_item"].get("relative_path"),
                source["smat_item"], source["smat_raw"]),
            **source["smat"],
        }
        twist = {
            "source_file": _source_file(
                refs["twist"], source["twist_item"].get("relative_path"),
                source["twist_item"], source["twist_raw"]),
            **source["twist"],
        }
        blocks.append({
            "block_ordinal": block_ordinal,
            "source_block_id": block_id,
            "page_table_row_span": source["page_table_row_span"],
            "page_s": source["page_s"],
            "page_h_vectors": vectors,
            "data_link": {
                key: source["data_link"][key]
                for key in ("span", "smat_relative_path",
                            "twist_relative_path")},
            "smat_csv": smat,
            "twist_csv": twist,
            "source_association_role": (
                "SOURCE_PHYSICAL_BLOCK_AND_ROW_ORDINALS_ONLY"),
            "mathematical_alignment_claimed": False,
        })
    digest_blocks = []
    for block in blocks:
        digest_blocks.append({
            "block_ordinal": block["block_ordinal"],
            "source_block_id": block["source_block_id"],
            "page_table_row_span": block["page_table_row_span"],
            "page_s": block["page_s"],
            "page_h_vectors": block["page_h_vectors"],
            "smat_raw_sha256": block["smat_csv"]["source_file"]["sha256"],
            "twist_raw_sha256": block["twist_csv"]["source_file"]["sha256"],
        })
    record_ref = references["base_record"]
    page_ref = references["page"]
    listing_ref = references["listing_row"]
    inventory = {
        "schema": INVENTORY_SCHEMA,
        "authority": INVENTORY_AUTHORITY,
        "source_id": "anyonwiki",
        "source_record_id": projection["record"]["record_id"],
        "ring_source_key": projection["ring"],
        "rank": projection["rank"],
        "source_join": {
            "base_record_id": projection["record"]["record_id"],
            "base_record_artifact_id": record_ref["artifact_id"],
            "modular_record_ids": child_ids,
            "modular_record_artifact_ids": child_artifact_ids,
            "source_universe_join_accounted": True,
        },
        "page_inventory": {
            "listing_source_item_id": projection["listing_item"]["item_id"],
            "listing_row_artifact_id": listing_ref["artifact_id"],
            "listing_row_span": projection["listing_row_span"],
            "page": _source_file(
                page_ref, projection["page_item"]["relative_path"],
                projection["page_item"], projection["page_raw"]),
            "sl2_section_span": projection["sl2_span"],
            "data_section_span": projection["data_span"],
            "full_page_bound": True,
        },
        "blocks": blocks,
        "counts": {
            "s_block_count": len(blocks),
            "s_h_pairing_count": len(pairing_keys),
            "page_h_coordinate_token_count": sum(
                len(vector["coordinate_tokens"])
                for block in blocks for vector in block["page_h_vectors"]),
            "smat_csv_lexeme_count": sum(
                block["smat_csv"]["token_count"] for block in blocks),
            "twist_csv_lexeme_count": sum(
                block["twist_csv"]["token_count"] for block in blocks),
            "modular_record_count": len(child_ids),
            "raw_field_count": raw_field_count,
        },
        "ordinal_closure": {
            "ordered_block_keys": block_keys,
            "ordered_pairing_keys": pairing_keys,
            "ordered_occurrence_digest_sha256": _ordinal_digest(
                projection["record"]["record_id"], digest_blocks),
            "all_block_and_pair_ordinals_contiguous": True,
            "all_source_bytes_and_counts_accounted": True,
        },
        "semantic_boundaries": dict(_FALSE_BOUNDARIES),
    }
    return validate_inventory(inventory)


def validate_inventory(inventory):
    """Validate the candidate shape and all internal ordinal/count claims."""
    try:
        CI.canonical_bytes(inventory)
        jsonschema.Draft202012Validator(
            _schema_document()).validate(inventory)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise AnyonWikiSL2InventoryRejected(
            "SL2 source inventory failed its structural contract") from exc
    if (
            inventory["authority"] != INVENTORY_AUTHORITY or
            inventory["semantic_boundaries"] != _FALSE_BOUNDARIES or
            inventory["rank"] != int(
                inventory["ring_source_key"].split("_")[1])):
        raise AnyonWikiSL2InventoryRejected(
            "SL2 source inventory escaped its semantic boundary or rank")
    blocks = inventory["blocks"]
    if [block["block_ordinal"] for block in blocks] != list(
            range(1, len(blocks) + 1)):
        raise AnyonWikiSL2InventoryRejected("block ordinals are not contiguous")
    global_ordinals = [
        vector["global_pair_ordinal"]
        for block in blocks for vector in block["page_h_vectors"]]
    if global_ordinals != list(range(1, len(global_ordinals) + 1)):
        raise AnyonWikiSL2InventoryRejected(
            "global S+h pairing ordinals are not contiguous")
    for block in blocks:
        vectors = block["page_h_vectors"]
        if [row["pair_ordinal_within_block"] for row in vectors] != list(
                range(1, len(vectors) + 1)):
            raise AnyonWikiSL2InventoryRejected(
                "within-block S+h pair ordinals are not contiguous")
        for csv in (block["smat_csv"], block["twist_csv"]):
            tokens = csv["tokens"]
            expected = [
                (row, column)
                for row in range(1, csv["row_count"] + 1)
                for column in range(1, csv["column_count"] + 1)]
            if ([(token["row_ordinal"], token["column_ordinal"])
                 for token in tokens] != expected or
                    csv["token_count"] != len(tokens)):
                raise AnyonWikiSL2InventoryRejected(
                    "CSV token ordinals or counts are incomplete")
            for token in tokens:
                try:
                    raw_token = token["lexeme"].encode("ascii")
                except UnicodeEncodeError as exc:
                    raise AnyonWikiSL2InventoryRejected(
                        "CSV lexeme is not ASCII source text") from exc
                if (
                        _FINITE_LEXEME.fullmatch(raw_token) is None or
                        token["byte_end_exclusive"] - token["byte_start"] !=
                            token["byte_count"] or
                        token["byte_count"] != len(raw_token) or
                        token["byte_end_exclusive"] >
                            csv["source_file"]["byte_count"] or
                        token["sha256"] != _sha256(raw_token)):
                    raise AnyonWikiSL2InventoryRejected(
                        "CSV lexeme byte binding is stale")
        page_s_raw = block["page_s"]["source_token"].encode("utf-8")
        page_s_span = block["page_s"]["span"]
        if (
                page_s_span["byte_count"] != len(page_s_raw) or
                page_s_span["sha256"] != _sha256(page_s_raw)):
            raise AnyonWikiSL2InventoryRejected(
                "page S token byte binding is stale")
        for vector in vectors:
            vector_raw = vector["source_token"].encode("utf-8")
            if (
                    vector["span"]["byte_count"] != len(vector_raw) or
                    vector["span"]["sha256"] != _sha256(vector_raw)):
                raise AnyonWikiSL2InventoryRejected(
                    "page h token byte binding is stale")
    child_ids = [
        vector["modular_record_id"]
        for block in blocks for vector in block["page_h_vectors"]]
    child_refs = [
        vector["modular_record_artifact_id"]
        for block in blocks for vector in block["page_h_vectors"]]
    if (
            child_ids != inventory["source_join"]["modular_record_ids"] or
            child_refs != inventory["source_join"][
                "modular_record_artifact_ids"] or
            len(child_ids) != len(set(child_ids)) or
            len(child_refs) != len(set(child_refs))):
        raise AnyonWikiSL2InventoryRejected(
            "modular child inventory is omitted, reordered, or aliased")
    counts = inventory["counts"]
    expected_counts = {
        "s_block_count": len(blocks),
        "s_h_pairing_count": len(child_ids),
        "page_h_coordinate_token_count": sum(
            len(vector["coordinate_tokens"])
            for block in blocks for vector in block["page_h_vectors"]),
        "smat_csv_lexeme_count": sum(
            block["smat_csv"]["token_count"] for block in blocks),
        "twist_csv_lexeme_count": sum(
            block["twist_csv"]["token_count"] for block in blocks),
        "modular_record_count": len(child_ids),
        "raw_field_count": 2 + 2 * len(blocks),
    }
    if counts != expected_counts:
        raise AnyonWikiSL2InventoryRejected(
            "SL2 source inventory summary counts are stale")
    block_keys = [
        "block-ordinal-%d:source-block-%d" % (
            block["block_ordinal"], block["source_block_id"])
        for block in blocks]
    pair_keys = [
        "%s:pair-%d:global-%d" % (
            block_keys[block_index], vector["pair_ordinal_within_block"],
            vector["global_pair_ordinal"])
        for block_index, block in enumerate(blocks)
        for vector in block["page_h_vectors"]]
    if (
            inventory["ordinal_closure"]["ordered_block_keys"] != block_keys or
            inventory["ordinal_closure"]["ordered_pairing_keys"] != pair_keys):
        raise AnyonWikiSL2InventoryRejected(
            "SL2 source inventory ordered keys are stale")
    digest_blocks = [{
        **block,
        "smat_raw_sha256": block["smat_csv"]["source_file"]["sha256"],
        "twist_raw_sha256": block["twist_csv"]["source_file"]["sha256"],
    } for block in blocks]
    if inventory["ordinal_closure"]["ordered_occurrence_digest_sha256"] != (
            _ordinal_digest(inventory["source_record_id"], digest_blocks)):
        raise AnyonWikiSL2InventoryRejected(
            "SL2 source inventory ordered digest is stale")
    return inventory


class AnyonWikiSL2InventoryCandidate:
    """Immutable native-profile proposal and complete exact-byte closure."""

    __slots__ = ("_profile_raw", "_artifacts")

    def __init__(self, profile, artifacts):
        self._profile_raw = CI.canonical_bytes(profile)
        self._artifacts = dict(artifacts)
        NATIVE.loads_exact_profile(self._profile_raw)
        NATIVE.validate_artifact_closure(profile, self._artifacts)

    @property
    def profile(self):
        return NATIVE.loads_exact_profile(self._profile_raw)

    @property
    def profile_raw(self):
        return bytes(self._profile_raw)

    def artifact_closure(self):
        return {key: bytes(value) for key, value in self._artifacts.items()}

    def artifact_bytes(self, artifact_id):
        try:
            return bytes(self._artifacts[artifact_id])
        except KeyError as exc:
            raise AnyonWikiSL2InventoryRejected(
                "unknown SL2 source-inventory artifact") from exc


def _raw_field(occurrence, bindings, key, item, reference):
    return NATIVE.build_raw_field(
        occurrence, bindings,
        "based-ring/%s/sl2/%s" % (
            occurrence["source_local_occurrence_id"].rsplit(":", 1)[1], key),
        item["item_id"],
        NATIVE.build_field_locator("source-specific-logical-key@v1", key),
        reference)


def _build(projection, universe, adapter_raw):
    artifacts = {}
    snapshot_ref = _artifact(
        artifacts, "anyonwiki-source-snapshot-binding@v1-candidate",
        CI.canonical_bytes(universe["body"]["snapshot"]))
    base_record_raw = CI.canonical_bytes(
        _source_only_record(projection["record"]))
    base_record_ref = _artifact(
        artifacts, "anyonwiki-based-ring-source-only-record@v1-candidate",
        base_record_raw)
    occurrence = NATIVE.build_source_occurrence(
        "anyonwiki", projection["record"]["record_id"],
        NATIVE.build_source_locator(
            "SOURCE_LOCAL_LOGICAL_KEY",
            "records/" + projection["record"]["record_id"].replace(":", "/")),
        snapshot_ref, base_record_ref)
    listing_ref = _artifact(
        artifacts, "anyonwiki-based-ring-listing-row-occurrence@v1-candidate",
        projection["listing_row"], media_type="text/plain")
    page_ref = _artifact(
        artifacts, "anyonwiki-based-ring-page-occurrence@v1-candidate",
        projection["page_raw"], media_type="text/plain")
    references = {
        "base_record": base_record_ref,
        "listing_row": listing_ref,
        "page": page_ref,
        "blocks": [],
    }
    for block in projection["blocks"]:
        smat_ref = _artifact(
            artifacts, "anyonwiki-smat-csv-source-occurrence@v1-candidate",
            block["smat_raw"], media_type="text/csv")
        twist_ref = _artifact(
            artifacts, "anyonwiki-twistfactors-csv-source-occurrence@v1-candidate",
            block["twist_raw"], media_type="text/csv")
        child_refs = [_artifact(
            artifacts, "anyonwiki-modular-data-source-only-record@v1-candidate",
            CI.canonical_bytes(_source_only_record(child)))
                      for _row, child in block["child_rows"]]
        references["blocks"].append({
            "smat": smat_ref,
            "twist": twist_ref,
            "child_records": child_refs,
        })

    raw_field_count = 2 + 2 * len(projection["blocks"])
    inventory = _inventory(projection, references, raw_field_count)
    inventory_raw = CI.canonical_bytes(inventory)
    semantic_raw = CI.canonical_bytes(_SEMANTIC_PROFILE)
    bindings = {
        "parse_envelope": _artifact(
            artifacts, INVENTORY_SCHEMA, inventory_raw),
        "source_schema": _artifact(
            artifacts,
            "anyonwiki-sl2-source-occurrence-inventory-schema@v1-candidate",
            _read(SCHEMA_PATH)),
        "source_adapter": _artifact(
            artifacts,
            "anyonwiki-sl2-source-occurrence-adapter-source@v1-candidate",
            adapter_raw, media_type="text/plain"),
        "semantic_profile": _artifact(
            artifacts, SEMANTIC_SCHEMA, semantic_raw),
    }
    fields = []
    field_by_key = {}

    def add(key, item, reference):
        field = _raw_field(occurrence, bindings, key, item, reference)
        if key in field_by_key:
            raise AnyonWikiSL2InventoryRejected("raw field key is repeated")
        field_by_key[key] = field
        fields.append(field)
        return field

    support_fields = [
        add("listing/row", projection["listing_item"], listing_ref),
        add("page/full", projection["page_item"], page_ref),
    ]
    block_fields = []
    for block, refs in zip(projection["blocks"], references["blocks"]):
        ordinal = block["block_ordinal"]
        block_fields.append((
            add("block-%d/smat-csv" % ordinal, block["smat_item"], refs["smat"]),
            add("block-%d/twist-csv" % ordinal,
                block["twist_item"], refs["twist"]),
        ))
    items = [NATIVE.build_non_assertion_item(
        occurrence, bindings, "sl2-source:page-listing-and-base-record",
        "SOURCE_SEMANTICS_UNRESOLVED",
        [field["source_field_occurrence_key"] for field in support_fields],
        [field["raw_field_id"] for field in support_fields],
        detail_profile=(
            "anyonwiki-sl2-page-source-occurrences-semantics-unresolved@"
            "v1-candidate"),
        evidence_artifacts=[])]
    for block, refs, selected_fields in zip(
            projection["blocks"], references["blocks"], block_fields):
        items.append(NATIVE.build_non_assertion_item(
            occurrence, bindings,
            "sl2-source:block-%d" % block["block_ordinal"],
            "SOURCE_SEMANTICS_UNRESOLVED",
            [field["source_field_occurrence_key"] for field in selected_fields],
            [field["raw_field_id"] for field in selected_fields],
            detail_profile=(
                "anyonwiki-sl2-physical-ordinal-correlation-semantics-"
                "unresolved@v1-candidate"),
            evidence_artifacts=refs["child_records"]))
    counts = Counter(
        raw_id for item in items for raw_id in item["raw_field_ids"])
    if counts != Counter({field["raw_field_id"]: 1 for field in fields}):
        raise AnyonWikiSL2InventoryRejected(
            "raw source occurrences are not consumed exactly once")
    profile = NATIVE.build_profile(
        source_occurrence=occurrence,
        bindings=bindings,
        raw_fields=fields,
        items=items,
        adapter_declared_native_item_keys=sorted(
            item["native_item_key"] for item in items),
        adapter_declared_raw_field_occurrence_keys=sorted(
            field["source_field_occurrence_key"] for field in fields),
        adapter_declared_source_field_occurrence_keys=sorted({
            key for item in items for key in item["source_field_occurrence_keys"]
        }),
    )
    return AnyonWikiSL2InventoryCandidate(profile, artifacts)


class AnyonWikiSL2InventorySession:
    """Validate the source universe once and build selected data-present pages."""

    __slots__ = (
        "_universe", "_records", "_items", "_root", "_adapter_raw")

    def __init__(self, universe, *, root, artifact_root, source_registry):
        del artifact_root  # Validation-derived mappings are outside this lane.
        exact, records, items = _source_only_universe(
            universe, source_registry)
        self._universe = exact
        self._root = _resolve_root(root)
        _authenticate_pinned_root(self._root, source_registry)
        self._records = records
        self._items = items
        self._adapter_raw = _read(__file__)

    def supported_record_ids(self):
        parents = {
            record["parent_record_ids"][0]
            for record in self._records.values()
            if record["record_kind"] == "modular_data_record" and
            len(record["parent_record_ids"]) == 1
        }
        return tuple(sorted(
            record_id for record_id in parents
            if _BASE_RECORD.fullmatch(record_id) is not None and
            record_id in self._records and
            self._records[record_id]["record_kind"] == "based_ring_record"))

    def build(self, record_id):
        try:
            record = self._records[record_id]
        except KeyError as exc:
            raise AnyonWikiSL2InventoryRejected(
                "requested based-ring record is absent") from exc
        projection = _projection(
            record, self._records, self._items, self._root)
        return _build(projection, self._universe, self._adapter_raw)


def build_record_inventory(
        universe, record_id, *, root, artifact_root, source_registry):
    return AnyonWikiSL2InventorySession(
        universe, root=root, artifact_root=artifact_root,
        source_registry=source_registry).build(record_id)
