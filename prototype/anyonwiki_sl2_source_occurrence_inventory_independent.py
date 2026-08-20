"""Independent exact-source replay for the AnyonWiki SL2 inventory.

This implementation does not import the primary adapter.  It reparses the
pinned page and CSV bytes, reconstructs the source-universe joins, rebuilds the
entire native profile and byte closure, and compares both exactly.  Its result
remains source-occurrence evidence only and grants no scientific authority.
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
PRIMARY_ADAPTER_PATH = os.path.join(
    _HERE, "anyonwiki_sl2_source_occurrence_inventory.py")

_BASE_RECORD = re.compile(
    r"^anyonwiki:based-ring:(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)$")
_MODULAR_RECORD = re.compile(
    r"^anyonwiki:modular-data:"
    r"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+):block-([0-9]+):row-([0-9]+)$")
_LISTING_ROW = re.compile(
    rb"(?m)^[^\n]*\{%\s*link\s+pages/FRPages/"
    rb"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)\.md\s*%\}[^\n]*(?:\n|$)")
_DATA_ROW = re.compile(
    rb"^\* \[ S-Matrix ([0-9]+) \]"
    rb"\(\{% link (data/FusionRings/"
    rb"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)/smat_([0-9]+)\.csv) %\}\), "
    rb"\[ Twist Factors([0-9]+) \]"
    rb"\(\{% link (data/FusionRings/"
    rb"FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+/twistfactors_([0-9]+)\.csv) %\}\)"
    rb"(?:\n|$)")
_UNSIGNED = rb"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
_FINITE = re.compile(
    rb"^[+-]?" + _UNSIGNED + rb"(?: I| [+-] " + _UNSIGNED + rb" I)?$")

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


class AnyonWikiSL2InventoryIndependentRejected(ValueError):
    """Independent source replay rejected a malformed or stale proposal."""


class AnyonWikiSL2InventoryIndependentOperationalUnavailable(RuntimeError):
    """Independent source bytes are unavailable; this is not a verdict."""


def _read(path):
    try:
        with open(path, "rb") as stream:
            return stream.read()
    except OSError as exc:
        raise AnyonWikiSL2InventoryIndependentOperationalUnavailable(
            "independent replay input bytes are unavailable") from exc


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _text(raw, label):
    try:
        value = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiSL2InventoryIndependentRejected(
            label + " is not UTF-8") from exc
    if (
            unicodedata.normalize("NFC", value) != value or
            any(ord(character) < 32 and character not in "\n\t"
                for character in value)):
        raise AnyonWikiSL2InventoryIndependentRejected(
            label + " is not portable text")
    return value


def _portable_path(value, label):
    if (
            not isinstance(value, str) or not value or value.startswith("/") or
            "\\" in value or posixpath.normpath(value) != value or
            any(part in {"", ".", ".."} for part in value.split("/"))):
        raise AnyonWikiSL2InventoryIndependentRejected(
            label + " is not portable")
    return value


def _root(configured):
    choices = [configured]
    if configured:
        choices.append(os.path.join(configured, "anyonwiki.github.io"))
    for choice in choices:
        if choice and os.path.isfile(
                os.path.join(choice, "pages", "Lists", "losmffr.md")):
            return os.path.realpath(choice)
    raise AnyonWikiSL2InventoryIndependentOperationalUnavailable(
        "independent replay cannot resolve the pinned AnyonWiki checkout")


def _snapshot_head(root):
    try:
        result = subprocess.run(
            ["git", "-C", root, "rev-parse", "HEAD"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, check=True)
    except (OSError, subprocess.SubprocessError) as exc:
        raise AnyonWikiSL2InventoryIndependentOperationalUnavailable(
            "independent pinned git identity is unavailable") from exc
    head = result.stdout.strip().lower()
    if re.fullmatch(r"[0-9a-f]{40,64}", head) is None:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent pinned git identity is malformed")
    return head


def _authenticate_snapshot(root, source_registry):
    try:
        contract, raw = ANYONWIKI_SOURCE._load_contract()
        registry_source = source_registry["sources"]["anyonwiki"]
        registry_contract = registry_source["source_universe_contract"]
        registry_snapshot = registry_source["public_membership_snapshot"]
    except OSError as exc:
        raise AnyonWikiSL2InventoryIndependentOperationalUnavailable(
            "independent source contract is unavailable") from exc
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent source contract or registry is malformed") from exc
    digest = hashlib.sha256()
    digest.update(raw)
    if registry_contract != {
            "path": "sources/anyonwiki_universe_manifest_v1.json",
            "schema": contract["schema"],
            "id": contract["id"],
            "sha256": digest.hexdigest()}:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent source-contract binding is stale")
    try:
        components, snapshot_hash = ANYONWIKI_SOURCE._snapshot_components(
            root, contract, git_head_reader=_snapshot_head)
    except AnyonWikiSL2InventoryIndependentOperationalUnavailable:
        raise
    except OSError as exc:
        raise AnyonWikiSL2InventoryIndependentOperationalUnavailable(
            "independent pinned snapshot bytes are unavailable") from exc
    except (RuntimeError, ValueError) as exc:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent snapshot is not a portable source tree") from exc
    if registry_snapshot != {
            "identity": contract["snapshot_membership"]["snapshot_identity"],
            "sha256": snapshot_hash,
            "components": components}:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "configured root differs from independent pinned snapshot")


_SOURCE_RECORD_FIELDS = {
    "record_id", "record_kind", "source_locator", "raw_item_ids",
    "source_identity_assertions", "source_diagnostics", "parent_record_ids",
    "parse_state",
}

_ITEM_ID_DOMAIN = b"autoTQFT\0anyonwiki-source-item@v1\0"
_ITEM_CLASSES = {
    "record_payload", "shared_record_support", "packaged_copy",
    "record_availability_evidence", "source_auxiliary",
    "unresolved_source_item",
}
_EXTERNAL_PARSE_STATES = {
    "SOURCE_PRESENT_PARSED", "SOURCE_FIELD_ABSENT",
    "SOURCE_PARSE_UNRESOLVED",
}


def _remint_item_id(relative_path):
    digest = hashlib.sha256()
    digest.update(_ITEM_ID_DOMAIN)
    digest.update(relative_path.encode("utf-8"))
    return "anyonwiki:item-sha256:" + digest.hexdigest()


def _source_only_record(record):
    if (
            not isinstance(record, dict) or
            not _SOURCE_RECORD_FIELDS.issubset(record) or
            set(record) - _SOURCE_RECORD_FIELDS - {"comparison_mappings"}):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent source record has an unknown source-layer shape")
    return {key: CI.loads_exact_json(CI.canonical_json(record[key]))
            for key in sorted(_SOURCE_RECORD_FIELDS)}


def _source_only_universe(universe, source_registry):
    try:
        exact = CI.loads_exact_json(CI.canonical_json(universe))
        body = exact["body"]
    except (KeyError, TypeError, ValueError) as exc:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent source universe is not exact source-layer JSON") from exc
    expected_id = "source-local-universe-sha256:" + hashlib.sha256(
        b"autoTQFT\0source-local-universe@v1\0" +
        CI.canonical_bytes(body)).hexdigest()
    if (
            set(exact) != {"schema", "universe_id", "body"} or
            exact["schema"] != SOURCE.UNIVERSE_SCHEMA or
            exact["universe_id"] != expected_id or
            body.get("authority") != SOURCE.UNIVERSE_AUTHORITY or
            body.get("source_id") != "anyonwiki" or
            body.get("universe_role") != "external_source" or
            body.get("snapshot") != SOURCE.source_snapshot_from_registry(
                "anyonwiki", source_registry)):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent universe identity or snapshot is stale")
    records = body.get("records")
    items = body.get("source_items")
    enumeration = body.get("enumeration")
    if not isinstance(records, list) or not isinstance(items, list) or not (
            isinstance(enumeration, dict)):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent universe enumeration is malformed")
    record_ids = [record.get("record_id") if isinstance(record, dict) else None
                  for record in records]
    item_paths = [item.get("relative_path") if isinstance(item, dict) else None
                  for item in items]
    if (
            any(not isinstance(value, str) for value in record_ids) or
            any(not isinstance(value, str) for value in item_paths) or
            record_ids != sorted(record_ids) or item_paths != sorted(item_paths)):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent records or items are out of source order")
    record_by_id = {}
    for record in records:
        projected = _source_only_record(record)
        record_id = projected["record_id"]
        if (
                not record_id or record_id in record_by_id or
                projected["raw_item_ids"] != sorted(projected["raw_item_ids"]) or
                len(projected["raw_item_ids"]) != len(set(
                    projected["raw_item_ids"])) or
                projected["parent_record_ids"] != sorted(
                    projected["parent_record_ids"]) or
                len(projected["parent_record_ids"]) != len(set(
                    projected["parent_record_ids"]))):
            raise AnyonWikiSL2InventoryIndependentRejected(
                "independent source-record identities are aliased")
        record_by_id[record_id] = projected
    required_item_fields = {
        "item_id", "relative_path", "byte_length", "sha256",
        "classification", "record_ids",
    }
    item_by_id = {}
    item_by_path = {}
    for item in items:
        if not isinstance(item, dict) or set(item) != required_item_fields:
            raise AnyonWikiSL2InventoryIndependentRejected(
                "independent source item shape changed")
        path = _portable_path(item["relative_path"], "independent source path")
        if (
                item["item_id"] != _remint_item_id(path) or
                item["item_id"] in item_by_id or path in item_by_path or
                item["classification"] not in _ITEM_CLASSES or
                item["record_ids"] != sorted(item["record_ids"]) or
                len(item["record_ids"]) != len(set(item["record_ids"])) or
                not set(item["record_ids"]).issubset(record_by_id)):
            raise AnyonWikiSL2InventoryIndependentRejected(
                "independent source-item identities are aliased")
        item_by_id[item["item_id"]] = item
        item_by_path[path] = item
    reverse = defaultdict(list)
    for record_id, record in record_by_id.items():
        if (
                not set(record["raw_item_ids"]).issubset(item_by_id) or
                not set(record["parent_record_ids"]).issubset(record_by_id) or
                record_id in record["parent_record_ids"]):
            raise AnyonWikiSL2InventoryIndependentRejected(
                "independent record references an absent item or parent")
        for item_id in record["raw_item_ids"]:
            reverse[item_id].append(record_id)
    if any(sorted(reverse[item_id]) != item["record_ids"]
           for item_id, item in item_by_id.items()):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent item/record reverse accounting differs")
    unresolved_items = sum(
        item["classification"] == "unresolved_source_item" for item in items)
    if any(record["parse_state"] not in _EXTERNAL_PARSE_STATES
           for record in record_by_id.values()):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent record has a non-external parse state")
    unresolved_records = sum(
        record["parse_state"] in {
            "SOURCE_FIELD_ABSENT", "SOURCE_PARSE_UNRESOLVED"}
        for record in record_by_id.values())
    if (
            enumeration.get("source_item_count") != len(items) or
            enumeration.get("source_record_count") != len(records) or
            enumeration.get("unresolved_source_item_count") !=
            unresolved_items or
            enumeration.get("unresolved_source_record_count") !=
            unresolved_records or
            enumeration.get("entire_pinned_snapshot") is not True or
            enumeration.get("source_item_accounting_complete") is not True or
            enumeration.get("source_local_record_identity_preserved") is not True or
            enumeration.get("deduplicated_before_accounting") is not False):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent source enumeration summary is stale")
    return exact, record_by_id, item_by_path


def _span(raw, first, after):
    if (
            isinstance(first, bool) or isinstance(after, bool) or
            not isinstance(first, int) or not isinstance(after, int) or
            first < 0 or after <= first or after > len(raw)):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent occurrence span is invalid")
    piece = raw[first:after]
    return {
        "byte_start": first,
        "byte_end_exclusive": after,
        "byte_count": len(piece),
        "sha256": _sha(piece),
    }


def _schema():
    try:
        return CI.loads_exact_json(_read(SCHEMA_PATH).decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent schema bytes are not exact JSON") from exc


def _validate_inventory(value):
    try:
        CI.canonical_bytes(value)
        jsonschema.Draft202012Validator(_schema()).validate(value)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent inventory structural contract failed") from exc
    if (
            value["authority"] != INVENTORY_AUTHORITY or
            value["semantic_boundaries"] != _FALSE_BOUNDARIES or
            value["rank"] != int(value["ring_source_key"].split("_")[1])):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "inventory escaped its no-authority or rank boundary")
    blocks = value["blocks"]
    if [row["block_ordinal"] for row in blocks] != list(
            range(1, len(blocks) + 1)):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "inventory block ordinals are not contiguous")
    vectors = [vector for block in blocks for vector in block["page_h_vectors"]]
    if [vector["global_pair_ordinal"] for vector in vectors] != list(
            range(1, len(vectors) + 1)):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "inventory global pair ordinals are not contiguous")
    for block in blocks:
        if [row["pair_ordinal_within_block"]
                for row in block["page_h_vectors"]] != list(
                    range(1, len(block["page_h_vectors"]) + 1)):
            raise AnyonWikiSL2InventoryIndependentRejected(
                "inventory local pair ordinals are not contiguous")
        for csv in (block["smat_csv"], block["twist_csv"]):
            expected = [(row, column)
                        for row in range(1, csv["row_count"] + 1)
                        for column in range(1, csv["column_count"] + 1)]
            if (
                    [(token["row_ordinal"], token["column_ordinal"])
                     for token in csv["tokens"]] != expected or
                    csv["token_count"] != len(csv["tokens"])):
                raise AnyonWikiSL2InventoryIndependentRejected(
                    "inventory CSV token ordinals are incomplete")
            for token in csv["tokens"]:
                try:
                    raw_token = token["lexeme"].encode("ascii")
                except UnicodeEncodeError as exc:
                    raise AnyonWikiSL2InventoryIndependentRejected(
                        "inventory CSV lexeme is not ASCII") from exc
                if (
                        _FINITE.fullmatch(raw_token) is None or
                        token["byte_end_exclusive"] - token["byte_start"] !=
                            token["byte_count"] or
                        token["byte_count"] != len(raw_token) or
                        token["byte_end_exclusive"] >
                            csv["source_file"]["byte_count"] or
                        token["sha256"] != _sha(raw_token)):
                    raise AnyonWikiSL2InventoryIndependentRejected(
                        "inventory CSV lexeme byte binding is stale")
        s_raw = block["page_s"]["source_token"].encode("utf-8")
        if (
                block["page_s"]["span"]["byte_count"] != len(s_raw) or
                block["page_s"]["span"]["sha256"] != _sha(s_raw)):
            raise AnyonWikiSL2InventoryIndependentRejected(
                "inventory page S token byte binding is stale")
        for vector in block["page_h_vectors"]:
            raw_vector = vector["source_token"].encode("utf-8")
            if (
                    vector["span"]["byte_count"] != len(raw_vector) or
                    vector["span"]["sha256"] != _sha(raw_vector)):
                raise AnyonWikiSL2InventoryIndependentRejected(
                    "inventory page h token byte binding is stale")
    child_ids = [vector["modular_record_id"] for vector in vectors]
    child_refs = [vector["modular_record_artifact_id"] for vector in vectors]
    if (
            child_ids != value["source_join"]["modular_record_ids"] or
            child_refs != value["source_join"]["modular_record_artifact_ids"] or
            len(child_ids) != len(set(child_ids)) or
            len(child_refs) != len(set(child_refs))):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "inventory modular child closure is aliased or incomplete")
    expected_counts = {
        "s_block_count": len(blocks),
        "s_h_pairing_count": len(vectors),
        "page_h_coordinate_token_count": sum(
            len(vector["coordinate_tokens"]) for vector in vectors),
        "smat_csv_lexeme_count": sum(
            block["smat_csv"]["token_count"] for block in blocks),
        "twist_csv_lexeme_count": sum(
            block["twist_csv"]["token_count"] for block in blocks),
        "modular_record_count": len(vectors),
        "raw_field_count": 2 + 2 * len(blocks),
    }
    if value["counts"] != expected_counts:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "inventory summary counts are stale")
    return value


def _source_item(items, root, path, required_records):
    _portable_path(path, "source item path")
    try:
        item = items[path]
    except KeyError as exc:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent source item is absent") from exc
    if not set(required_records).issubset(item["record_ids"]):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent source item attachment is incomplete")
    raw = _read(os.path.join(root, *path.split("/")))
    if len(raw) != item["byte_length"] or _sha(raw) != item["sha256"]:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent source bytes differ from the universe")
    return item, raw


def _listing(raw, ring):
    matches = [match for match in _LISTING_ROW.finditer(raw)
               if match.group(1).decode("ascii") == ring]
    if len(matches) != 1:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent listing row is absent or repeated")
    match = matches[0]
    return match.start(), match.end(), match.group(0)


def _section(raw, heading):
    marker = ("# " + heading + "\n").encode("utf-8")
    starts = [match.start() for match in re.finditer(re.escape(marker), raw)
              if match.start() == 0 or raw[match.start() - 1:match.start()] == b"\n"]
    if len(starts) != 1:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent page section is absent or repeated")
    first = starts[0]
    next_heading = raw.find(b"\n# ", first + len(marker))
    after = len(raw) if next_heading < 0 else next_heading + 1
    return first, after


def _physical_lines(raw, first, after):
    cursor = first
    result = []
    while cursor < after:
        newline = raw.find(b"\n", cursor, after)
        end = after if newline < 0 else newline + 1
        result.append((cursor, end, raw[cursor:end]))
        cursor = end
    if cursor != after or b"".join(line for _a, _b, line in result) != raw[first:after]:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent physical-line partition is not lossless")
    return result


def _s_token(page, first, raw, rank):
    begin = raw.find(b"\\begin{array}{")
    if begin < 0 or raw.find(b"\\begin{array}{", begin + 1) >= 0:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent S token has no unique array")
    spec_start = begin + len(b"\\begin{array}{")
    spec_end = raw.find(b"}", spec_start)
    close = raw.find(b"\\end{array}", spec_end + 1)
    if spec_end < 0 or close < 0 or raw.find(b"\\end{array}", close + 1) >= 0:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent S array delimiters are ambiguous")
    interior = raw[spec_end + 1:close]
    rows = [piece.strip() for piece in interior.split(b"\\\\")
            if piece.strip()]
    cells = [[cell.strip() for cell in row.split(b"&")] for row in rows]
    if (
            len(cells) != rank or
            any(len(row) != rank or any(not cell for cell in row)
                for row in cells)):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent S token is not rank-shaped")
    return {
        "span": _span(page, first, first + len(raw)),
        "source_token": _text(raw, "independent page S token"),
        "declared_array_column_spec": _text(
            raw[spec_start:spec_end], "independent S column spec"),
        "source_token_rows": [[
            _text(cell, "independent S scalar token") for cell in row]
            for row in cells],
        "observed_row_count": len(cells),
        "observed_column_counts": [len(row) for row in cells],
    }


def _h_tokens(page, first, raw, rank):
    prefix = b"\\begin{array}{l}"
    suffix = b"\\end{array}"
    if not raw.startswith(prefix) or not raw.endswith(suffix):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent h token escaped its array wrapper")
    interior = raw[len(prefix):-len(suffix)]
    pattern = (re.compile(rb"\\left\((.*?)\\right\)", re.S)
               if rank > 1 else re.compile(rb"\((.*?)\)", re.S))
    matches = list(pattern.finditer(interior))
    if not matches or pattern.sub(b"", interior).strip(b" \\n\\t\\"):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent h token partition is incomplete")
    result = []
    interior_first = first + len(prefix)
    for match in matches:
        coordinates = [part.strip() for part in match.group(1).split(b",")]
        if len(coordinates) != rank or any(not value for value in coordinates):
            raise AnyonWikiSL2InventoryIndependentRejected(
                "independent h vector is not rank-shaped")
        start = interior_first + match.start()
        end = interior_first + match.end()
        result.append({
            "span": _span(page, start, end),
            "source_token": _text(page[start:end], "independent h vector"),
            "coordinate_tokens": [
                _text(token, "independent h coordinate")
                for token in coordinates],
        })
    return result


def _page_blocks(page, rank):
    if not page or b"\r" in page:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent detail page newline contract changed")
    _text(page, "independent detail page")
    first, after = _section(
        page, r"Representations of $SL_2(\mathbb{Z})$")
    lines = _physical_lines(page, first, after)
    header = b"| $$ S $$-matrix | Twist factors |\n"
    divider = b"| :------ | :------ |\n"
    header_indices = [index for index, (_a, _b, line) in enumerate(lines)
                      if line == header]
    if len(header_indices) != 1:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent SL2 table header is ambiguous")
    header_index = header_indices[0]
    if header_index + 1 >= len(lines) or lines[header_index + 1][2] != divider:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent SL2 table divider changed")
    rows = []
    cursor = header_index + 2
    delimiter = b" $$ | $$ "
    while cursor < len(lines):
        row_first, row_after, physical = lines[cursor]
        bare = physical[:-1] if physical.endswith(b"\n") else physical
        if not bare.startswith(b"| $$ "):
            break
        if not bare.endswith(b" $$ |"):
            raise AnyonWikiSL2InventoryIndependentRejected(
                "independent SL2 row wrapper changed")
        content = bare[len(b"| $$ "):-len(b" $$ |")]
        if content.count(delimiter) != 1:
            raise AnyonWikiSL2InventoryIndependentRejected(
                "independent SL2 row cell separator is ambiguous")
        s_raw, h_raw = content.split(delimiter)
        s_first = row_first + len(b"| $$ ")
        h_first = s_first + len(s_raw) + len(delimiter)
        rows.append({
            "block_ordinal": len(rows) + 1,
            "page_table_row_span": _span(page, row_first, row_after),
            "page_s": _s_token(page, s_first, s_raw, rank),
            "page_h_vectors": _h_tokens(page, h_first, h_raw, rank),
        })
        cursor += 1
    if not rows or any(line.startswith(b"| $$ ") and line != header
                       for _a, _b, line in lines[cursor:]):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent SL2 row inventory is incomplete")
    return rows, _span(page, first, after)


def _links(page, ring):
    first, after = _section(page, "Data")
    lines = _physical_lines(page, first, after)
    selected = [(a, b, line) for a, b, line in lines
                if b"[ S-Matrix " in line]
    if not selected:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent Data section has no S links")
    result = []
    for ordinal, (row_first, row_after, physical) in enumerate(selected, 1):
        match = _DATA_ROW.fullmatch(physical)
        if match is None:
            raise AnyonWikiSL2InventoryIndependentRejected(
                "independent Data link row grammar changed")
        numbers = [int(match.group(index)) for index in (1, 4, 5, 7)]
        if len(set(numbers)) != 1 or match.group(3).decode("ascii") != ring:
            raise AnyonWikiSL2InventoryIndependentRejected(
                "independent Data link row is cross-bound")
        block = numbers[0]
        smat = match.group(2).decode("ascii")
        twist = match.group(6).decode("ascii")
        if twist != "data/FusionRings/%s/twistfactors_%d.csv" % (ring, block):
            raise AnyonWikiSL2InventoryIndependentRejected(
                "independent twist link path changed")
        result.append({
            "block_ordinal": ordinal,
            "source_block_id": block,
            "span": _span(page, row_first, row_after),
            "smat_relative_path": smat,
            "twist_relative_path": twist,
        })
    ids = [row["source_block_id"] for row in result]
    if len(ids) != len(set(ids)) or ids != sorted(ids):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent Data block IDs are repeated or reordered")
    return result, _span(page, first, after)


def _csv_tokens(raw, rank, label, square):
    if not raw or b"\r" in raw:
        raise AnyonWikiSL2InventoryIndependentRejected(
            label + " newline contract changed")
    rows = []
    row = []
    token_first = 0
    cursor = 0
    while cursor <= len(raw):
        at_end = cursor == len(raw)
        if not at_end and raw[cursor:cursor + 1] not in (b",", b"\n"):
            cursor += 1
            continue
        segment = raw[token_first:cursor]
        left = len(segment) - len(segment.lstrip(b" \t"))
        right = len(segment.rstrip(b" \t"))
        token = segment[left:right]
        if not token or _FINITE.fullmatch(token) is None:
            raise AnyonWikiSL2InventoryIndependentRejected(
                label + " has an invalid finite lexeme")
        start = token_first + left
        end = token_first + right
        row.append((start, end, token))
        if at_end or raw[cursor:cursor + 1] == b"\n":
            rows.append(row)
            row = []
        if at_end:
            break
        token_first = cursor + 1
        cursor += 1
        if token_first == len(raw) and raw[-1:] == b"\n":
            break
    if row:
        raise AnyonWikiSL2InventoryIndependentRejected(
            label + " physical row partition is unfinished")
    if (
            not rows or any(len(row) != rank for row in rows) or
            (square and len(rows) != rank)):
        raise AnyonWikiSL2InventoryIndependentRejected(
            label + " does not have the source-record rank shape")
    tokens = []
    for row_ordinal, values in enumerate(rows, 1):
        for column_ordinal, (start, end, token) in enumerate(values, 1):
            tokens.append({
                "row_ordinal": row_ordinal,
                "column_ordinal": column_ordinal,
                "byte_start": start,
                "byte_end_exclusive": end,
                "byte_count": end - start,
                "sha256": _sha(raw[start:end]),
                "lexeme": token.decode("ascii"),
            })
    return {
        "row_count": len(rows),
        "column_count": rank,
        "token_count": len(tokens),
        "tokens": tokens,
        "finite_decimal_lexemes_only": True,
        "exact_raw_bound": True,
    }


def _children(records, parent, ring):
    grouped = defaultdict(list)
    for record_id, record in records.items():
        match = _MODULAR_RECORD.fullmatch(record_id)
        is_direct_child = (
            record["record_kind"] == "modular_data_record" and
            record["parent_record_ids"] == [parent])
        is_ring_modular_id = match is not None and match.group(1) == ring
        if not is_direct_child and not is_ring_modular_id:
            continue
        if (
                match is None or match.group(1) != ring or
                record["record_kind"] != "modular_data_record" or
                record["parent_record_ids"] != [parent] or
                record["parse_state"] != "SOURCE_PRESENT_PARSED"):
            raise AnyonWikiSL2InventoryIndependentRejected(
                "independent modular child escaped its parent")
        grouped[int(match.group(2))].append((int(match.group(3)), record))
    for rows in grouped.values():
        rows.sort(key=lambda value: value[0])
        if [value[0] for value in rows] != list(range(1, len(rows) + 1)):
            raise AnyonWikiSL2InventoryIndependentRejected(
                "independent modular row ordinals are not contiguous")
    return dict(grouped)


def _check_child(
        child, parent, ring, block, row, listing, multtab, smat, twist,
        twist_tokens):
    expected_id = "anyonwiki:modular-data:%s:block-%d:row-%d" % (
        ring, block, row)
    raw_ids = sorted([
        listing["item_id"], multtab["item_id"],
        smat["item_id"], twist["item_id"]])
    assertions = sorted([
        {"raw_item_id": twist["item_id"], "field": "modular.block",
         "value": str(block)},
        {"raw_item_id": twist["item_id"], "field": "modular.ring_id",
         "value": ring},
        {"raw_item_id": twist["item_id"], "field": "modular.row",
         "value": str(row)},
        {"raw_item_id": twist["item_id"], "field": "modular.twist_tokens",
         "value": ",".join(twist_tokens)},
    ], key=lambda value: (
        value["raw_item_id"], value["field"], value["value"]))
    diagnostics = [{
        "code": "FINITE_DECIMAL_S_T_DATA_NOT_SOURCE_EXACT",
        "raw_item_ids": sorted([smat["item_id"], twist["item_id"]]),
    }]
    if (
            child["record_id"] != expected_id or
            child["record_kind"] != "modular_data_record" or
            child["parent_record_ids"] != [parent] or
            child["source_locator"] != twist["relative_path"] + "#row=%d" % row or
            child["raw_item_ids"] != raw_ids or
            child["source_identity_assertions"] != assertions or
            child["source_diagnostics"] != diagnostics or
            child["parse_state"] != "SOURCE_PRESENT_PARSED"):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent modular child source join differs")


def _check_base_record(record, ring, items):
    core = {
        "pages/Lists/losmffr.md",
        "pages/FRPages/%s.md" % ring,
        "data/FusionRings/%s/chars.csv" % ring,
        "data/FusionRings/%s/multtab.csv" % ring,
        "data/FusionRings/%s/qdims.csv" % ring,
    }
    by_id = {item["item_id"]: item for item in items.values()}
    try:
        attached = {by_id[value]["relative_path"]
                    for value in record["raw_item_ids"]}
    except KeyError as exc:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent base record names an unknown raw item") from exc
    legal_extra = "data/NumericCategories/%s/%s_structconst.txt" % (ring, ring)
    if core - attached or not (attached - core).issubset({legal_extra}):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent base raw-item closure changed")
    if any(record["record_id"] not in items[path]["record_ids"]
           for path in attached):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent base reverse attachment is incomplete")
    listing_id = items["pages/Lists/losmffr.md"]["item_id"]
    assertions = sorted([
        {"raw_item_id": listing_id, "field": "listed.ring_id",
         "value": ring},
        {"raw_item_id": listing_id, "field": "listed.ring_page",
         "value": "pages/FRPages/%s.md" % ring},
    ], key=lambda value: (
        value["raw_item_id"], value["field"], value["value"]))
    if (
            record["source_locator"] !=
                "pages/Lists/losmffr.md#%s" % ring or
            record["source_identity_assertions"] != assertions or
            record["parent_record_ids"] != [] or
            record["source_diagnostics"] != [] or
            record["parse_state"] != "SOURCE_PRESENT_PARSED"):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent base record differs from its listing-derived join")


def _project(record, records, items, root):
    match = _BASE_RECORD.fullmatch(record["record_id"])
    if match is None or record["record_kind"] != "based_ring_record":
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent replay requires a based-ring record")
    ring = match.group(1)
    rank = int(ring.split("_")[1])
    _check_base_record(record, ring, items)
    listing_path = "pages/Lists/losmffr.md"
    page_path = "pages/FRPages/%s.md" % ring
    multtab_path = "data/FusionRings/%s/multtab.csv" % ring
    listing_item, listing_raw = _source_item(
        items, root, listing_path, [record["record_id"]])
    page_item, page_raw = _source_item(
        items, root, page_path, [record["record_id"]])
    multtab_item, _ = _source_item(
        items, root, multtab_path, [record["record_id"]])
    listing_first, listing_after, listing_row = _listing(listing_raw, ring)
    page_blocks, sl2_span = _page_blocks(page_raw, rank)
    links, data_span = _links(page_raw, ring)
    if len(page_blocks) != len(links):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent page rows and Data rows differ")
    child_groups = _children(records, record["record_id"], ring)
    if set(child_groups) != {link["source_block_id"] for link in links}:
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent page and modular block inventories differ")
    blocks = []
    global_pair = 0
    for page_block, link in zip(page_blocks, links):
        if page_block["block_ordinal"] != link["block_ordinal"]:
            raise AnyonWikiSL2InventoryIndependentRejected(
                "independent physical block ordinals diverged")
        block_id = link["source_block_id"]
        child_rows = child_groups[block_id]
        child_ids = [child["record_id"] for _row, child in child_rows]
        smat_item, smat_raw = _source_item(
            items, root, link["smat_relative_path"], child_ids)
        twist_item, twist_raw = _source_item(
            items, root, link["twist_relative_path"], child_ids)
        if (
                smat_item["record_ids"] != sorted(child_ids) or
                twist_item["record_ids"] != sorted(child_ids)):
            raise AnyonWikiSL2InventoryIndependentRejected(
                "independent S/twist reverse attachments differ from the "
                "complete block child inventory")
        smat_grid = _csv_tokens(smat_raw, rank, "independent S CSV", True)
        twist_grid = _csv_tokens(twist_raw, rank, "independent twist CSV", False)
        if (
                twist_grid["row_count"] != len(page_block["page_h_vectors"]) or
                twist_grid["row_count"] != len(child_rows)):
            raise AnyonWikiSL2InventoryIndependentRejected(
                "independent page h/CSV/child row counts differ")
        tokens_by_row = defaultdict(list)
        for token in twist_grid["tokens"]:
            tokens_by_row[token["row_ordinal"]].append(token["lexeme"])
        for row, child in child_rows:
            _check_child(
                child, record["record_id"], ring, block_id, row,
                listing_item, multtab_item, smat_item, twist_item,
                tokens_by_row[row])
        for vector in page_block["page_h_vectors"]:
            global_pair += 1
            vector["global_pair_ordinal"] = global_pair
        blocks.append({
            **page_block,
            "source_block_id": block_id,
            "data_link": link,
            "smat_item": smat_item,
            "smat_raw": smat_raw,
            "smat": smat_grid,
            "twist_item": twist_item,
            "twist_raw": twist_raw,
            "twist": twist_grid,
            "child_rows": child_rows,
        })
    return {
        "record": record,
        "ring": ring,
        "rank": rank,
        "listing_item": listing_item,
        "listing_raw": listing_raw,
        "listing_row": listing_row,
        "listing_row_span": _span(listing_raw, listing_first, listing_after),
        "page_item": page_item,
        "page_raw": page_raw,
        "sl2_span": sl2_span,
        "data_span": data_span,
        "blocks": blocks,
    }


def _ref(schema, raw, media="application/json"):
    return NATIVE.artifact_reference(schema, raw, media_type=media)


def _source_file(reference, path, item, raw):
    return {
        "relative_path": path,
        "raw_item_id": item["item_id"],
        "artifact_id": reference["artifact_id"],
        "byte_count": len(raw),
        "sha256": _sha(raw),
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
                vector["span"]["sha256"] for vector in block["page_h_vectors"]],
            "smat_sha256": block["smat_raw_sha256"],
            "twist_sha256": block["twist_raw_sha256"],
            "modular_record_ids": [
                vector["modular_record_id"]
                for vector in block["page_h_vectors"]],
        } for block in blocks],
    }
    return _sha(CI.canonical_bytes(body))


def _inventory(projected, refs):
    blocks = []
    block_keys = []
    pair_keys = []
    child_ids = []
    child_ref_ids = []
    for source, selected_refs in zip(projected["blocks"], refs["blocks"]):
        block_key = "block-ordinal-%d:source-block-%d" % (
            source["block_ordinal"], source["source_block_id"])
        block_keys.append(block_key)
        vectors = []
        for (row, child), vector, child_ref in zip(
                source["child_rows"], source["page_h_vectors"],
                selected_refs["child_records"]):
            global_pair = vector["global_pair_ordinal"]
            pair_keys.append("%s:pair-%d:global-%d" % (
                block_key, row, global_pair))
            child_ids.append(child["record_id"])
            child_ref_ids.append(child_ref["artifact_id"])
            vectors.append({
                "pair_ordinal_within_block": row,
                "global_pair_ordinal": global_pair,
                "span": vector["span"],
                "source_token": vector["source_token"],
                "coordinate_tokens": vector["coordinate_tokens"],
                "modular_record_id": child["record_id"],
                "modular_record_artifact_id": child_ref["artifact_id"],
                "twist_csv_row_ordinal": row,
            })
        blocks.append({
            "block_ordinal": source["block_ordinal"],
            "source_block_id": source["source_block_id"],
            "page_table_row_span": source["page_table_row_span"],
            "page_s": source["page_s"],
            "page_h_vectors": vectors,
            "data_link": {
                key: source["data_link"][key]
                for key in ("span", "smat_relative_path", "twist_relative_path")},
            "smat_csv": {
                "source_file": _source_file(
                    selected_refs["smat"], source["smat_item"]["relative_path"],
                    source["smat_item"], source["smat_raw"]),
                **source["smat"],
            },
            "twist_csv": {
                "source_file": _source_file(
                    selected_refs["twist"],
                    source["twist_item"]["relative_path"],
                    source["twist_item"], source["twist_raw"]),
                **source["twist"],
            },
            "source_association_role": (
                "SOURCE_PHYSICAL_BLOCK_AND_ROW_ORDINALS_ONLY"),
            "mathematical_alignment_claimed": False,
        })
    digest_blocks = [{
        **block,
        "smat_raw_sha256": block["smat_csv"]["source_file"]["sha256"],
        "twist_raw_sha256": block["twist_csv"]["source_file"]["sha256"],
    } for block in blocks]
    value = {
        "schema": INVENTORY_SCHEMA,
        "authority": INVENTORY_AUTHORITY,
        "source_id": "anyonwiki",
        "source_record_id": projected["record"]["record_id"],
        "ring_source_key": projected["ring"],
        "rank": projected["rank"],
        "source_join": {
            "base_record_id": projected["record"]["record_id"],
            "base_record_artifact_id": refs["base_record"]["artifact_id"],
            "modular_record_ids": child_ids,
            "modular_record_artifact_ids": child_ref_ids,
            "source_universe_join_accounted": True,
        },
        "page_inventory": {
            "listing_source_item_id": projected["listing_item"]["item_id"],
            "listing_row_artifact_id": refs["listing_row"]["artifact_id"],
            "listing_row_span": projected["listing_row_span"],
            "page": _source_file(
                refs["page"], projected["page_item"]["relative_path"],
                projected["page_item"], projected["page_raw"]),
            "sl2_section_span": projected["sl2_span"],
            "data_section_span": projected["data_span"],
            "full_page_bound": True,
        },
        "blocks": blocks,
        "counts": {
            "s_block_count": len(blocks),
            "s_h_pairing_count": len(pair_keys),
            "page_h_coordinate_token_count": sum(
                len(vector["coordinate_tokens"])
                for block in blocks for vector in block["page_h_vectors"]),
            "smat_csv_lexeme_count": sum(
                block["smat_csv"]["token_count"] for block in blocks),
            "twist_csv_lexeme_count": sum(
                block["twist_csv"]["token_count"] for block in blocks),
            "modular_record_count": len(child_ids),
            "raw_field_count": 2 + 2 * len(blocks),
        },
        "ordinal_closure": {
            "ordered_block_keys": block_keys,
            "ordered_pairing_keys": pair_keys,
            "ordered_occurrence_digest_sha256": _ordinal_digest(
                projected["record"]["record_id"], digest_blocks),
            "all_block_and_pair_ordinals_contiguous": True,
            "all_source_bytes_and_counts_accounted": True,
        },
        "semantic_boundaries": dict(_FALSE_BOUNDARIES),
    }
    return _validate_inventory(value)


def _expected(projected, universe):
    artifacts = {}

    def add(schema, raw, media="application/json"):
        reference = _ref(schema, raw, media)
        prior = artifacts.get(reference["artifact_id"])
        if prior is not None and prior != raw:
            raise AnyonWikiSL2InventoryIndependentRejected(
                "independent content identity aliases unequal bytes")
        artifacts[reference["artifact_id"]] = bytes(raw)
        return reference

    snapshot_ref = add(
        "anyonwiki-source-snapshot-binding@v1-candidate",
        CI.canonical_bytes(universe["body"]["snapshot"]))
    base_raw = CI.canonical_bytes(_source_only_record(projected["record"]))
    base_ref = add(
        "anyonwiki-based-ring-source-only-record@v1-candidate", base_raw)
    occurrence = NATIVE.build_source_occurrence(
        "anyonwiki", projected["record"]["record_id"],
        NATIVE.build_source_locator(
            "SOURCE_LOCAL_LOGICAL_KEY",
            "records/" + projected["record"]["record_id"].replace(":", "/")),
        snapshot_ref, base_ref)
    listing_ref = add(
        "anyonwiki-based-ring-listing-row-occurrence@v1-candidate",
        projected["listing_row"], "text/plain")
    page_ref = add(
        "anyonwiki-based-ring-page-occurrence@v1-candidate",
        projected["page_raw"], "text/plain")
    refs = {
        "base_record": base_ref,
        "listing_row": listing_ref,
        "page": page_ref,
        "blocks": [],
    }
    for block in projected["blocks"]:
        smat_ref = add(
            "anyonwiki-smat-csv-source-occurrence@v1-candidate",
            block["smat_raw"], "text/csv")
        twist_ref = add(
            "anyonwiki-twistfactors-csv-source-occurrence@v1-candidate",
            block["twist_raw"], "text/csv")
        child_refs = [add(
            "anyonwiki-modular-data-source-only-record@v1-candidate",
            CI.canonical_bytes(_source_only_record(child)))
                      for _row, child in block["child_rows"]]
        refs["blocks"].append({
            "smat": smat_ref,
            "twist": twist_ref,
            "child_records": child_refs,
        })
    inventory = _inventory(projected, refs)
    bindings = {
        "parse_envelope": add(
            INVENTORY_SCHEMA, CI.canonical_bytes(inventory)),
        "source_schema": add(
            "anyonwiki-sl2-source-occurrence-inventory-schema@v1-candidate",
            _read(SCHEMA_PATH)),
        "source_adapter": add(
            "anyonwiki-sl2-source-occurrence-adapter-source@v1-candidate",
            _read(PRIMARY_ADAPTER_PATH), "text/plain"),
        "semantic_profile": add(
            SEMANTIC_SCHEMA, CI.canonical_bytes(_SEMANTIC_PROFILE)),
    }

    def raw_field(key, item, reference):
        return NATIVE.build_raw_field(
            occurrence, bindings,
            "based-ring/%s/sl2/%s" % (projected["ring"], key),
            item["item_id"],
            NATIVE.build_field_locator("source-specific-logical-key@v1", key),
            reference)

    fields = []
    support = [
        raw_field("listing/row", projected["listing_item"], listing_ref),
        raw_field("page/full", projected["page_item"], page_ref),
    ]
    fields.extend(support)
    selected_by_block = []
    for block, selected_refs in zip(projected["blocks"], refs["blocks"]):
        ordinal = block["block_ordinal"]
        selected = (
            raw_field("block-%d/smat-csv" % ordinal,
                      block["smat_item"], selected_refs["smat"]),
            raw_field("block-%d/twist-csv" % ordinal,
                      block["twist_item"], selected_refs["twist"]),
        )
        fields.extend(selected)
        selected_by_block.append(selected)
    items = [NATIVE.build_non_assertion_item(
        occurrence, bindings, "sl2-source:page-listing-and-base-record",
        "SOURCE_SEMANTICS_UNRESOLVED",
        [field["source_field_occurrence_key"] for field in support],
        [field["raw_field_id"] for field in support],
        detail_profile=(
            "anyonwiki-sl2-page-source-occurrences-semantics-unresolved@"
            "v1-candidate"), evidence_artifacts=[])]
    for block, selected_refs, selected in zip(
            projected["blocks"], refs["blocks"], selected_by_block):
        items.append(NATIVE.build_non_assertion_item(
            occurrence, bindings,
            "sl2-source:block-%d" % block["block_ordinal"],
            "SOURCE_SEMANTICS_UNRESOLVED",
            [field["source_field_occurrence_key"] for field in selected],
            [field["raw_field_id"] for field in selected],
            detail_profile=(
                "anyonwiki-sl2-physical-ordinal-correlation-semantics-"
                "unresolved@v1-candidate"),
            evidence_artifacts=selected_refs["child_records"]))
    counts = Counter(
        raw_id for item in items for raw_id in item["raw_field_ids"])
    if counts != Counter({field["raw_field_id"]: 1 for field in fields}):
        raise AnyonWikiSL2InventoryIndependentRejected(
            "independent raw fields are not consumed exactly once")
    profile = NATIVE.build_profile(
        source_occurrence=occurrence, bindings=bindings,
        raw_fields=fields, items=items,
        adapter_declared_native_item_keys=sorted(
            item["native_item_key"] for item in items),
        adapter_declared_raw_field_occurrence_keys=sorted(
            field["source_field_occurrence_key"] for field in fields),
        adapter_declared_source_field_occurrence_keys=sorted({
            key for item in items for key in item["source_field_occurrence_keys"]
        }))
    return profile, artifacts, inventory


class AnyonWikiSL2InventoryReplaySession:
    """Cache universe validation and independently replay selected candidates."""

    __slots__ = ("_universe", "_records", "_items", "_root")

    def __init__(self, universe, *, root, artifact_root, source_registry):
        del artifact_root  # Derived mappings do not belong to source identity.
        exact, records, items = _source_only_universe(
            universe, source_registry)
        self._universe = exact
        self._root = _root(root)
        _authenticate_snapshot(self._root, source_registry)
        self._records = records
        self._items = items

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

    def reconstruct(self, record_id):
        """Independently rebuild one inventory without a primary candidate."""
        try:
            record = self._records[record_id]
        except KeyError as exc:
            raise AnyonWikiSL2InventoryIndependentRejected(
                "requested independent based-ring record is absent") from exc
        projected = _project(
            record, self._records, self._items, self._root)
        return _expected(projected, self._universe)

    def replay(self, profile_or_raw, artifacts):
        if isinstance(profile_or_raw, bytes):
            profile = NATIVE.loads_exact_profile(profile_or_raw)
        else:
            profile = CI.loads_exact_json(CI.canonical_json(profile_or_raw))
            NATIVE.validate_profile(profile)
        NATIVE.validate_artifact_closure(profile, artifacts)
        if any(profile["body"]["claim_boundaries"].values()):
            raise AnyonWikiSL2InventoryIndependentRejected(
                "native profile escaped its no-authority boundary")
        occurrence = profile["body"]["source_occurrence"]
        if occurrence["source_id"] != "anyonwiki":
            raise AnyonWikiSL2InventoryIndependentRejected(
                "candidate names another source")
        try:
            record = self._records[occurrence["source_local_occurrence_id"]]
        except KeyError as exc:
            raise AnyonWikiSL2InventoryIndependentRejected(
                "candidate based-ring record is absent") from exc
        projected = _project(
            record, self._records, self._items, self._root)
        expected_profile, expected_artifacts, inventory = _expected(
            projected, self._universe)
        if profile != expected_profile:
            raise AnyonWikiSL2InventoryIndependentRejected(
                "candidate profile differs from independent reconstruction")
        if artifacts != expected_artifacts:
            raise AnyonWikiSL2InventoryIndependentRejected(
                "candidate artifact bytes differ from independent reconstruction")
        return {
            "source_id": "anyonwiki",
            "source_local_occurrence_id": record["record_id"],
            "s_block_count": inventory["counts"]["s_block_count"],
            "s_h_pairing_count": inventory["counts"]["s_h_pairing_count"],
            "page_h_coordinate_token_count": inventory["counts"][
                "page_h_coordinate_token_count"],
            "smat_csv_lexeme_count": inventory["counts"][
                "smat_csv_lexeme_count"],
            "twist_csv_lexeme_count": inventory["counts"][
                "twist_csv_lexeme_count"],
            "source_correctness_authority_granted": False,
            "source_inventory_release_authority_granted": False,
            "native_profile_reproduction_authority_granted": False,
            "mapping_authority_granted": False,
            "external_error_authority_granted": False,
            "record_disposition_authority_granted": False,
            "admission_authority_granted": False,
            "writer_authority_granted": False,
            "product_authority_granted": False,
        }


def replay(
        profile_or_raw, artifacts, *, universe, root, artifact_root,
        source_registry):
    return AnyonWikiSL2InventoryReplaySession(
        universe, root=root, artifact_root=artifact_root,
        source_registry=source_registry).replay(profile_or_raw, artifacts)
