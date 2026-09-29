"""Independent source replay for candidate AnyonWiki native-claim profiles.

This module intentionally does not import the primary AnyonWiki native-claim
adapter. It reparses the four pinned source channels and reconstructs the
complete direct projection, including original bytes. Passing replay authenticates
that source-local projection; it grants no category-reference, novelty,
mapping, external-error, admission, writer, or product role.

Aggregate numeric rows are independently tokenized from exact member bytes.
Finite decimal F/R/pivotal values remain source tokens rather than exact
algebraic values or source-correctness evidence, and an absent optional
hexagon member remains absence rather than a negative scientific assertion.

The reviewed official source history is recorded in
sources/anyonwiki_native_claim_semantics_v1_candidate.json: current T/F tokens
descend from True/False Boolean cells. This separate parser implements that
interpretation directly: T is a positive existential, F the source's negative
Boolean assertion, and blank absence. It checks bound source bytes, not a
runtime history/policy protocol. F has no theorem/proof/truth authority.
`source_assertion` is True, False or None for the source assertion or absence;
listed blank property cells are None, never a negative. Aggregate support has
implicit multiplicity one; numeric symbol bytes are finite-decimal tokens and
the individual ZIP remains packaging metadata. A successful replay returns
only the checked source occurrence ID, not a new authority envelope.
"""

import csv
import hashlib
import io
import os
import posixpath
import re
import zipfile

from autotqft.evidence import exact_json as CI
import source_universe as SOURCE


AUTHORITY = "source_projection_only_no_validity_reproduction_mapping_error_or_admission"

_RING_RECORD = re.compile(
    r"^anyonwiki:based-ring:(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)$")
_LISTED_RECORD = re.compile(
    r"^anyonwiki:listed-categorification:"
    r"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+):"
    r"([0-9]+_[0-9]+_[0-9]+)$")
_AGGREGATE_RECORD = re.compile(
    r"^anyonwiki:aggregate-categorification:"
    r"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+):"
    r"([0-9]+_[0-9]+_[0-9]+)$")
_MODULAR_RECORD = re.compile(
    r"^anyonwiki:modular-data:"
    r"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+):"
    r"block-([0-9]+):row-([0-9]+)$")
_ICON = re.compile(r'src="(/images/[A-Za-z]+\.png)"')
_FINAL_FIVE_CELLS = re.compile(
    r"\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|\s*$")
_DECIMAL_TOKEN = re.compile(
    r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")
_NONSPACE_TOKEN = re.compile(r"\S+")
_RING_COLUMNS = ("FC", "PFC", "UFC", "BFC", "MFC")
_CATEGORY_PROPERTIES = (
    "braided", "unitary", "spherical", "ribbon", "modular")


class AnyonWikiNativeClaimIndependentRejected(ValueError):
    """Independent source replay failed closed."""


class AnyonWikiNativeClaimIndependentOperationalUnavailable(
        AnyonWikiNativeClaimIndependentRejected):
    """Required local source bytes are unavailable; no error verdict."""


def _read(path):
    with open(path, "rb") as handle:
        return handle.read()


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _resolve_root(configured):
    for candidate in (
            configured,
            os.path.join(configured, "anyonwiki.github.io")
            if configured else None):
        if candidate and os.path.isfile(
                os.path.join(candidate, "pages", "Lists", "losmffr.md")):
            return os.path.realpath(candidate)
    raise AnyonWikiNativeClaimIndependentOperationalUnavailable(
        "cannot resolve the AnyonWiki root")


def _one_record(records_by_id, record_id):
    try:
        return records_by_id[record_id]
    except KeyError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            "source universe has no unique requested record") from exc


def _source_item(items_by_path, record, root, relative, source_cache):
    try:
        item = items_by_path[relative]
    except KeyError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            "source universe has no unique expected raw item") from exc
    if (
            item["item_id"] not in record["raw_item_ids"] or
            record["record_id"] not in item["record_ids"]):
        raise AnyonWikiNativeClaimIndependentRejected(
            "expected raw item is not mutually attached to its record")
    raw = source_cache.get(relative)
    if raw is None:
        raw = _read(os.path.join(root, *relative.split("/")))
        if len(raw) != item["byte_length"] or _sha256(raw) != item["sha256"]:
            raise AnyonWikiNativeClaimIndependentRejected(
                "source-universe raw item bytes changed")
        source_cache[relative] = raw
    return item, raw


def _lines(raw, label):
    try:
        return raw.decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " is not UTF-8") from exc


def _matching_row(raw, marker, label):
    rows = [line for line in _lines(raw, label) if marker in line]
    if len(rows) != 1:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " has no unique source row")
    return rows[0]


def _final_five(line, label):
    match = _FINAL_FIVE_CELLS.search(line)
    if match is None:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " does not have five terminal property cells")
    return [value.strip() for value in match.groups()]


def _csv_rows(raw, label):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " is not UTF-8") from exc
    rows = []
    for row in csv.reader(io.StringIO(text)):
        values = [value.strip() for value in row]
        if any(values):
            if any(not value for value in values):
                raise AnyonWikiNativeClaimIndependentRejected(
                    label + " has an empty token")
            rows.append(values)
    if not rows:
        raise AnyonWikiNativeClaimIndependentRejected(label + " is empty")
    return rows


def _nonblank_lines(raw, label):
    try:
        rows = raw.decode("utf-8").splitlines(keepends=True)
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " is not UTF-8") from exc
    selected = [row.encode("utf-8") for row in rows if row.strip()]
    if not selected:
        raise AnyonWikiNativeClaimIndependentRejected(label + " is empty")
    return selected


def _fusion_tensor_projection(ring, raw):
    try:
        rank = int(ring.split("_")[1])
        text = raw.decode("utf-8")
    except (IndexError, ValueError, UnicodeDecodeError) as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            "independent multiplication table has no exact rank/UTF-8") \
            from exc
    coefficients = {}
    for line_number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        tokens = [token.strip() for token in line.split(",")]
        if len(tokens) != 4 or any(not re.fullmatch(r"[0-9]+", token)
                                   for token in tokens):
            raise AnyonWikiNativeClaimIndependentRejected(
                "independent multiplication row is not four natural numbers")
        a, b, c, multiplicity = map(int, tokens)
        if (
                min(a, b, c, multiplicity) < 1 or
                max(a, b, c) > rank or (a, b, c) in coefficients):
            raise AnyonWikiNativeClaimIndependentRejected(
                "independent multiplication coordinate is invalid")
        coefficients[(a, b, c)] = multiplicity
    if not coefficients or {
            label for coordinate in coefficients for label in coordinate
    } != set(range(1, rank + 1)):
        raise AnyonWikiNativeClaimIndependentRejected(
            "independent multiplication table has incomplete label support")
    return {
        "rank": rank,
        "labels": [str(value) for value in range(1, rank + 1)],
        "unit_label": "1",
        "coefficients": [
            [str(a), str(b), str(c), value]
            for (a, b, c), value in sorted(coefficients.items())],
        "zero_coefficients_implicit": True,
    }


def _ring_projection(
        ring, items_by_path, record, root,
        source_cache):
    _, list_raw = _source_item(items_by_path, record, root,
                               "pages/Lists/losmffr.md", source_cache)
    row = _matching_row(
        list_raw, "pages/FRPages/%s.md" % ring,
        "AnyonWiki ring list")
    tokens = _final_five(row, "AnyonWiki ring list")
    allowed = {"T", "F", ""}
    if any(token not in allowed for token in tokens):
        raise AnyonWikiNativeClaimIndependentRejected(
            "AnyonWiki ring row contains an unknown truth token")
    multtab_path = "data/FusionRings/%s/multtab.csv" % ring
    _multtab_item, multtab_raw = _source_item(
        items_by_path, record, root, multtab_path, source_cache)
    return {
        "semantic_scope": (
            "ring_status_and_exact_fusion_tensor_detail_science_pending"),
        "ring": ring,
        "multtab_path": multtab_path,
        "multtab_raw": multtab_raw,
        "fusion_tensor": _fusion_tensor_projection(ring, multtab_raw),
        "fields": [
            {"column": column, "token": token,
             "source_assertion": None if not token else token == "T"}
            for column, token in zip(_RING_COLUMNS, tokens)],
    }


def _category_projection(ring, category, list_raw):
    data_link = "data/NumericCategories/%s/data_%s.zip" % (
        ring, category)
    row = _matching_row(
        list_raw, data_link,
        "AnyonWiki listed-category table")
    cells = _final_five(row, "AnyonWiki listed-category table")
    fields = []
    for name, cell in zip(_CATEGORY_PROPERTIES, cells):
        icon_path = "/images/" + name.capitalize() + ".png"
        icons = _ICON.findall(cell)
        if not cell:
            present = False
        elif icons == [icon_path]:
            present = True
        else:
            raise AnyonWikiNativeClaimIndependentRejected(
                "listed-category property is neither blank nor its exact icon")
        fields.append({
            "property": name,
            "icon_path": icon_path,
            "present": present,
            "raw_cell": cell,
            "source_assertion": True if present else None,
        })
    return {
        "semantic_scope": (
            "listed_category_existence_and_positive_properties_only"),
        "ring": ring,
        "category": category,
        "data_link": data_link,
        "fields": fields,
    }


def _modular_projection(
        items_by_path, record, root, source_cache, ring, block, row):
    base = "data/FusionRings/%s" % ring
    s_path = "%s/smat_%d.csv" % (base, block)
    twist_path = "%s/twistfactors_%d.csv" % (base, block)
    _s_item, s_raw = _source_item(
        items_by_path, record, root, s_path, source_cache)
    _twist_item, twist_raw = _source_item(
        items_by_path, record, root, twist_path, source_cache)
    s_tokens = _csv_rows(s_raw, "AnyonWiki fusion-ring S matrix")
    twist_rows = _csv_rows(
        twist_raw, "AnyonWiki fusion-ring twist block")
    raw_twist_rows = _nonblank_lines(
        twist_raw, "AnyonWiki fusion-ring twist block")
    if row < 1 or row > len(twist_rows):
        raise AnyonWikiNativeClaimIndependentRejected(
            "twist-row locator is outside the source block")
    return {
        "semantic_scope": "fusion_ring_associated_s_t_row_only",
        "ring": ring,
        "block": block,
        "row": row,
        "s_path": s_path,
        "twist_path": twist_path,
        "s_tokens": s_tokens,
        "twist_tokens": twist_rows[row - 1],
        "s_raw": s_raw,
        "twist_row_raw": raw_twist_rows[row - 1],
    }


def _aggregate_archive(
        items_by_path, record, root, source_cache, archive_cache):
    relative = "data/NumericCategories.zip"
    source_item, archive_raw = _source_item(
        items_by_path, record, root, relative, source_cache)
    cached = archive_cache.get(relative)
    if cached is None:
        try:
            handle = zipfile.ZipFile(io.BytesIO(archive_raw))
            information = handle.infolist()
        except (OSError, zipfile.BadZipFile) as exc:
            raise AnyonWikiNativeClaimIndependentRejected(
                "aggregate source item is not a readable ZIP") from exc
        all_names = tuple(row.filename for row in information)
        if len(set(all_names)) != len(all_names):
            raise AnyonWikiNativeClaimIndependentRejected(
                "aggregate ZIP has duplicate member names")
        file_names = []
        for row in information:
            name = row.filename
            reduced = posixpath.normpath(name)
            parts = reduced.split("/")
            if (
                    not name or "\\" in name or name[:1] == "/" or
                    reduced != name.rstrip("/") or
                    any(part in {"", ".", ".."} for part in parts)):
                raise AnyonWikiNativeClaimIndependentRejected(
                    "aggregate ZIP contains an unsafe member path")
            if not row.is_dir():
                file_names.append(name)
        cached = (
            source_item["item_id"], handle, frozenset(file_names))
        archive_cache[relative] = cached
    if cached[0] != source_item["item_id"]:
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate ZIP source-item binding changed")
    return source_item, cached[1], cached[2]


def _read_archive_member(handle, names, member, label):
    if member not in names:
        raise AnyonWikiNativeClaimIndependentRejected(label + " is missing")
    try:
        with handle.open(member, "r") as stream:
            return stream.read()
    except (KeyError, OSError, RuntimeError, zipfile.BadZipFile) as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " cannot be independently read") from exc


def _independent_support_summary(raw, rank):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate support is not UTF-8") from exc
    triples = set()
    used_labels = set()
    count = 0
    for source_line_number, line in enumerate(text.splitlines(), 1):
        tokens = _NONSPACE_TOKEN.findall(line)
        if not tokens:
            continue
        if len(tokens) != 3 or any(
                re.fullmatch(r"[0-9]+", token) is None for token in tokens):
            raise AnyonWikiNativeClaimIndependentRejected(
                "aggregate support row %d is not three positive integers" %
                source_line_number)
        triple = tuple(map(int, tokens))
        if any(not 1 <= value <= rank for value in triple):
            raise AnyonWikiNativeClaimIndependentRejected(
                "aggregate support coordinate is outside its rank")
        if triple in triples:
            raise AnyonWikiNativeClaimIndependentRejected(
                "aggregate support repeats a source triple")
        triples.add(triple)
        used_labels.update(triple)
        count += 1
    if count == 0 or used_labels != set(range(1, rank + 1)):
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate support label domain is incomplete")
    return {
        "source_row_count": count,
        "coordinate_label_count": 3,
        "source_rank": rank,
        "raw_sha256": _sha256(raw),
    }


def _independent_numeric_summary(raw, rank, coordinate_count, label):
    try:
        decoded = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " numeric rows are not UTF-8") from exc
    number_of_rows = 0
    for source_line_number, line in enumerate(decoded.splitlines(), 1):
        parts = _NONSPACE_TOKEN.findall(line)
        if not parts:
            continue
        if len(parts) != coordinate_count + 2:
            raise AnyonWikiNativeClaimIndependentRejected(
                "%s row %d has an unexpected arity" % (
                    label, source_line_number))
        coordinates = parts[:coordinate_count]
        if any(re.fullmatch(r"[0-9]+", value) is None
               for value in coordinates):
            raise AnyonWikiNativeClaimIndependentRejected(
                label + " has a noninteger coordinate")
        if any(not 1 <= int(value) <= rank for value in coordinates):
            raise AnyonWikiNativeClaimIndependentRejected(
                label + " coordinate exceeds the source rank")
        if any(_DECIMAL_TOKEN.fullmatch(value) is None
               for value in parts[-2:]):
            raise AnyonWikiNativeClaimIndependentRejected(
                label + " has a non-decimal real/imaginary token")
        number_of_rows += 1
    if number_of_rows < 1:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " numeric payload is empty")
    return {
        "source_row_count": number_of_rows,
        "coordinate_label_count": coordinate_count,
        "numeric_component_count": 2,
        "numeric_components": ["real", "imaginary"],
        "raw_sha256": _sha256(raw),
    }


def _aggregate_projection(
        items_by_path, record, root, source_cache,
        archive_cache, ring, category):
    archive_item, handle, names = _aggregate_archive(
        items_by_path, record, root, source_cache, archive_cache)
    archive_path = "data/NumericCategories.zip"
    archive_root = "FusionCategories"
    category_path = "/".join((archive_root, ring, "cat_" + category))
    struct_path = "/".join((archive_root, ring, ring + "_structconst.txt"))
    individual_path = "/".join((
        archive_root, ring, "data_" + category + ".zip"))
    pentsol_path = category_path + "/" + category + "_pentsol.txt"
    pivsol_path = category_path + "/" + category + "_pivsol.txt"
    hexsol_path = category_path + "/" + category + "_hexsol.txt"
    observed_category_members = {
        value for value in names if value.startswith(category_path + "/")}
    mandatory = {pentsol_path, pivsol_path}
    possible = mandatory | {hexsol_path}
    if not mandatory <= observed_category_members or not (
            observed_category_members <= possible):
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate category member inventory is not exact")
    r_is_present = hexsol_path in observed_category_members
    struct_raw = _read_archive_member(
        handle, names, struct_path, "aggregate structconst")
    pentsol_raw = _read_archive_member(
        handle, names, pentsol_path, "aggregate pentsol")
    pivsol_raw = _read_archive_member(
        handle, names, pivsol_path, "aggregate pivsol")
    hexsol_raw = (
        _read_archive_member(handle, names, hexsol_path, "aggregate hexsol")
        if r_is_present else None)
    individual_raw = _read_archive_member(
        handle, names, individual_path, "aggregate individual ZIP")
    rank_match = re.fullmatch(r"FR_([0-9]+)_[0-9]+_[0-9]+_[0-9]+", ring)
    if rank_match is None:
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate ring ID has no independently readable rank")
    rank = int(rank_match.group(1))
    support_summary = _independent_support_summary(struct_raw, rank)
    f_summary = _independent_numeric_summary(
        pentsol_raw, rank, 6,
        "aggregate F-symbol")
    pivotal_summary = _independent_numeric_summary(
        pivsol_raw, rank, 1,
        "aggregate pivotal")
    r_summary = (
        _independent_numeric_summary(
            hexsol_raw, rank, 3,
            "aggregate R-symbol")
        if hexsol_raw is not None else None)

    wanted_assertions = {
        "archive.category_path": category_path,
        "archive.structconst_member_sha256": support_summary["raw_sha256"],
        "archive.individual_zip_member_sha256": _sha256(individual_raw),
        "archive.member_sha256:" + posixpath.basename(pentsol_path):
            f_summary["raw_sha256"],
        "archive.member_sha256:" + posixpath.basename(pivsol_path):
            pivotal_summary["raw_sha256"],
    }
    if hexsol_raw is not None:
        wanted_assertions[
            "archive.member_sha256:" + posixpath.basename(hexsol_path)
        ] = r_summary["raw_sha256"]
    actual_assertions = {}
    for row in record["source_identity_assertions"]:
        if row["raw_item_id"] != archive_item["item_id"]:
            raise AnyonWikiNativeClaimIndependentRejected(
                "aggregate assertion is attached to a different source item")
        if row["field"] in actual_assertions:
            raise AnyonWikiNativeClaimIndependentRejected(
                "aggregate assertion field appears twice")
        actual_assertions[row["field"]] = row["value"]
    if actual_assertions != wanted_assertions:
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate assertions do not replay from member bytes")
    if record["source_locator"] != archive_path + "!" + category_path:
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate source locator does not identify its category path")

    page_path = "pages/Lists/losmffc.md"
    page_item, page_bytes = _source_item(
        items_by_path, record, root, page_path, source_cache)
    if set(record["raw_item_ids"]) != {
            archive_item["item_id"], page_item["item_id"]}:
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate record contains an unmodeled raw-item attachment")
    listed_locator = "data/NumericCategories/%s/data_%s.zip" % (
        ring, category)
    listed_count = page_bytes.count(
        listed_locator.encode("utf-8"))
    if listed_count not in (0, 1):
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate/listed relation cannot be independently classified")
    wanted_diagnostics = [{
        "code": "FINITE_DECIMAL_F_R_PIVOTAL_DATA_NOT_SOURCE_EXACT",
        "raw_item_ids": [archive_item["item_id"]],
    }]
    if hexsol_raw is None:
        wanted_diagnostics.append({
            "code": "SOURCE_HEXAGON_PAYLOAD_ABSENT",
            "raw_item_ids": [archive_item["item_id"]],
        })
    if listed_count == 0:
        wanted_diagnostics.append({
            "code": "AGGREGATE_OCCURRENCE_NOT_IN_INDIVIDUAL_CATEGORY_TABLE",
            "raw_item_ids": sorted([
                archive_item["item_id"], page_item["item_id"]]),
        })
    wanted_diagnostics = sorted(
        wanted_diagnostics,
        key=lambda row: (row["code"], tuple(row["raw_item_ids"])))
    if record["source_diagnostics"] != wanted_diagnostics:
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate diagnostics do not match replayed source state")

    return {
        "semantic_scope": "aggregate_category_numeric_solution_occurrence",
        "ring": ring,
        "category": category,
        "archive_path": archive_path,
        "category_path": category_path,
        "category_path_raw": category_path.encode("utf-8"),
        "struct_path": struct_path,
        "structconst_raw": struct_raw,
        "support_summary": support_summary,
        "pentsol_path": pentsol_path,
        "pentsol_raw": pentsol_raw,
        "f_summary": f_summary,
        "pivsol_path": pivsol_path,
        "pivsol_raw": pivsol_raw,
        "pivotal_summary": pivotal_summary,
        "hexsol_path": hexsol_path,
        "hexsol_raw": hexsol_raw,
        "r_summary": r_summary,
        "individual_zip_path": individual_path,
        "individual_zip_raw": individual_raw,
        "archive_raw_item_id": archive_item["item_id"],
    }


def _projection(
        items_by_path, record, root, source_cache,
        archive_cache):
    record_id = record["record_id"]
    match = _RING_RECORD.fullmatch(record_id)
    if match and record["record_kind"] == "based_ring_record":
        return _ring_projection(
            match.group(1), items_by_path, record,
            root, source_cache)
    match = _LISTED_RECORD.fullmatch(record_id)
    if match and record["record_kind"] == "categorification_record":
        _, list_raw = _source_item(
            items_by_path, record, root, "pages/Lists/losmffc.md", source_cache)
        return _category_projection(
            match.group(1), match.group(2), list_raw)
    match = _AGGREGATE_RECORD.fullmatch(record_id)
    if match and record["record_kind"] == "categorification_record":
        return _aggregate_projection(
            items_by_path, record, root, source_cache, archive_cache,
            match.group(1), match.group(2))
    match = _MODULAR_RECORD.fullmatch(record_id)
    if match and record["record_kind"] == "modular_data_record":
        return _modular_projection(
            items_by_path, record, root, source_cache, match.group(1),
            int(match.group(2)), int(match.group(3)))
    raise AnyonWikiNativeClaimIndependentRejected(
        "record kind is outside the source-native candidate lane")


def _same_exact(actual, expected):
    """Compare process-local source values without bool/int coercion."""
    if type(actual) is not type(expected):
        return False
    if type(expected) is dict:
        return (actual.keys() == expected.keys()
                and all(type(key) is str for key in actual)
                and all(_same_exact(actual[key], value)
                        for key, value in expected.items()))
    if type(expected) is list:
        return (len(actual) == len(expected)
                and all(_same_exact(a, b) for a, b in zip(actual, expected)))
    return type(expected) in (str, bytes, int, bool, type(None)) and actual == expected


def _replay_validated(
        profile, *, records_by_id, items_by_path, root, source_cache,
        archive_cache, snapshot):
    """Reconstruct the complete source meaning independently, then compare."""
    try:
        if type(profile) is not dict or type(profile["record"]) is not dict:
            raise ValueError("source record is not a mapping")
        record_id = profile["record"]["record_id"]
        if type(record_id) is not str:
            raise ValueError("source record ID is not a string")
    except (KeyError, TypeError, ValueError) as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            "source record cannot be selected") from exc
    record = _one_record(records_by_id, record_id)
    projection = _projection(
        items_by_path, record, root, source_cache,
        archive_cache)
    expected = {
        "source_id": "anyonwiki", "record": record, "snapshot": snapshot,
        "authority": AUTHORITY, "projection": projection,
    }
    if not _same_exact(profile, expected):
        raise AnyonWikiNativeClaimIndependentRejected(
            "record fields or meaning differ from independent source reconstruction")
    return record_id

class AnyonWikiNativeClaimReplaySession:
    """Validate exact source context once, then replay explicit profiles.

    The cache is process-local and non-authoritative. Each record is compared
    in full with an independent exact source interpretation; no artifact-ID
    closure or current producer checkout is involved. Repeated whole-universe
    validation is shared, not the primary parser or scientific interpretation.
    """

    __slots__ = (
        "_records_by_id", "_items_by_path", "_root",
        "_source_cache", "_archive_cache", "_snapshot")

    def __init__(
            self, universe, *, root, source_registry):
        root = _resolve_root(root)
        exact_universe = CI.loads_exact_json(CI.canonical_json(universe))
        SOURCE.validate_source_inventory(exact_universe, source_registry=source_registry)
        if exact_universe["body"]["source_id"] != "anyonwiki":
            raise AnyonWikiNativeClaimIndependentRejected(
                "independent replay received another source universe")
        records_by_id = {
            row["record_id"]: {key: value for key, value in row.items()
                               if key != "comparison_mappings"}
            for row in exact_universe["body"]["records"]}
        items_by_path = {
            row["relative_path"]: row
            for row in exact_universe["body"]["source_items"]}
        if (
                len(records_by_id) !=
                len(exact_universe["body"]["records"]) or
                len(items_by_path) !=
                len(exact_universe["body"]["source_items"])):
            raise AnyonWikiNativeClaimIndependentRejected(
                "independent exact source indices contain aliases")
        self._records_by_id = records_by_id
        self._items_by_path = items_by_path
        self._root = root
        self._source_cache = {}
        self._archive_cache = {}
        self._snapshot = exact_universe["body"]["snapshot"]

    def replay(self, profile):
        """Replay one profile without repeating session-wide validation."""
        return _replay_validated(
            profile,
            records_by_id=self._records_by_id,
            items_by_path=self._items_by_path, root=self._root,
            source_cache=self._source_cache,
            archive_cache=self._archive_cache,
            snapshot=self._snapshot)


def replay(
        profile, *, universe, root,
        source_registry):
    """Standalone one-profile oracle; validates the whole input every call."""
    session = AnyonWikiNativeClaimReplaySession(
        universe, root=root,
        source_registry=source_registry)
    return session.replay(profile)
