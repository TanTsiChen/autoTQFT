"""Independent exact replay of AnyonWiki universal-grading assertions.

This module imports neither the primary conflict certificate nor the primary
page parser.  It independently parses the page and CSV, reconstructs the
based-ring universal grading, enumerates every group isomorphism, and accounts
for the complete pinned based-ring record set.  Its output remains a pending
candidate with no external-error or release authority.
"""

import csv
from itertools import permutations, product
import hashlib
import io
import json
import os
import re

import jsonschema

import based_ring_exact_structure_independent as EXACT
import source_universe as SOURCE
import theory_candidate as CANDIDATE


SCHEMA = "anyonwiki-grading-conflict-certificate@candidate-v1"
AUTHORITY = (
    "untrusted_exact_external_error_candidates_pending_human_review_"
    "no_release_authority")
ROLE = "INDEPENDENT_PAGE_AND_EXACT_N"
IMPLEMENTATION_ID = "anyonwiki-grading-page-exact-n-independent@candidate-v1"
REFERENCE_ID = (
    "EGNO_based_ring_adjoint_universal_grading@"
    "tensor_categories_2015_section_3_6")
THEOREM_ID = "based-ring-group-grading-homogeneity@v1"
_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "anyonwiki_grading_conflict_certificate_v1_candidate.schema.json")
SOURCE_REGISTRY_PATH = os.path.join(REPO, "sources", "manifest.json")
_IMPLEMENTATION_PATHS = (
    "docs/SCIENTIFIC_REFERENCES.md",
    "prototype/anyonwiki_grading_conflict_independent.py",
    "prototype/based_ring_exact_structure_independent.py",
    "prototype/schemas/anyonwiki_grading_conflict_certificate_v1_candidate.schema.json",
    "prototype/source_universe.py",
    "prototype/theory_candidate.py",
)
_BOUNDARIES = {
    "external_error_claimed": False,
    "human_review_complete": False,
    "source_record_rewritten": False,
    "record_disposition_granted": False,
    "source_correctness_authority_granted": False,
    "mapping_authority_granted": False,
    "release_admissible": False,
    "product_input_authorized": False,
    "writer_authority": False,
}


class AnyonWikiGradingConflictIndependentRejected(ValueError):
    """Raised when independent evidence cannot be replayed exactly."""


def _canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _digest(raw):
    return hashlib.sha256(raw).hexdigest()


def _read_json(path, label):
    raw = open(path, "rb").read()
    return CANDIDATE._load_json_bytes(
        raw, label, allow_float=False), raw


def _implementation():
    sources = []
    for relative in sorted(_IMPLEMENTATION_PATHS):
        raw = open(os.path.join(REPO, relative), "rb").read()
        sources.append({"path": relative, "sha256": _digest(raw)})
    return {
        "role": ROLE,
        "implementation_id": IMPLEMENTATION_ID,
        "implementation_sha256": _digest(
            b"autoTQFT\0anyonwiki-grading-independent@candidate-v1\0" +
            _canonical(sources)),
        "sources": sources,
    }


def _certificate_id(body):
    return "anyonwiki-grading-conflict-certificate-sha256:" + _digest(
        b"autoTQFT\0anyonwiki-grading-conflict-certificate@candidate-v1\0" +
        _canonical(body))


def _root(configured):
    candidates = [configured]
    if configured:
        candidates.append(os.path.join(configured, "anyonwiki.github.io"))
    for candidate in candidates:
        if candidate and os.path.isdir(
                os.path.join(candidate, "data", "FusionRings")):
            return os.path.realpath(candidate)
    raise AnyonWikiGradingConflictIndependentRejected(
        "independent replay cannot resolve AnyonWiki root")


def _path(value):
    if (
            not isinstance(value, str) or not value or
            value.startswith("/") or "\\" in value or
            "\x00" in value or ".." in value.split("/")):
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent source path is not portable")
    return value


def _raw(root, items, record_id, relative, role):
    relative = _path(relative)
    item = items.get(relative)
    if item is None or record_id not in item.get("record_ids", []):
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent record lacks required source support")
    raw = open(os.path.join(root, relative), "rb").read()
    if (
            type(item.get("byte_length")) is not int or
            item["byte_length"] != len(raw) or
            item.get("sha256") != _digest(raw)):
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent source bytes do not match the universe")
    return {
        "role": role,
        "relative_path": relative,
        "item_id": item["item_id"],
        "byte_length": len(raw),
        "sha256": _digest(raw),
    }, raw


def _page_grading(raw, ring):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent page is not UTF-8") from exc
    match = re.search(
        r"(?ms)^# Universal grading\s*\n(.*?)(?=^# |\Z)", text)
    if match is None:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent page has no universal-grading section")
    section = match.group(1)
    rank = int(ring.split("_")[1])
    basis = [str(index) for index in range(1, rank + 1)]
    if "This fusion ring allows only the trivial grading." in section:
        return {
            "source_group_name_token": "trivial",
            "degree_by_basis_label": [[label, "1"] for label in basis],
            "multiplication_table": [["1"]],
        }
    pairs = re.findall(
        r"\\text\{deg\}\(\\mathbf\{([0-9]+)\}\)\s*=\s*"
        r"\\mathbf\{([0-9]+)\}'", section)
    if len(pairs) != rank or [left for left, _right in pairs] != basis:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent degree-map parse is incomplete or reordered")
    degree_by_basis = [[left, right] for left, right in pairs]
    degrees = sorted({right for _left, right in pairs}, key=int)
    if degrees != [str(index) for index in range(1, len(degrees) + 1)]:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent degree labels are not contiguous")
    name = re.search(
        r"where the degrees form the group\s*\$\$\s*(.*?)\s*\$\$\s*"
        r"with multiplication table:", section, flags=re.S)
    if name is None:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent grading group name is absent")
    block = re.search(
        r"\\begin\{array\}\{\|([l]+)\|\}\s*\\hline\s*"
        r"(.*?)\\hline\s*\\end\{array\}", section, flags=re.S)
    if block is None or len(block.group(1)) != len(degrees):
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent grading table has no rank-shaped array")
    raw_rows = [
        row.strip() for row in re.split(r"\\\\\s*(?:\n|$)", block.group(2))
        if row.strip()]
    if len(raw_rows) != len(degrees):
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent grading table row count changed")
    table = []
    for raw_row in raw_rows:
        cells = [cell.strip() for cell in raw_row.split("&")]
        decoded = []
        for cell in cells:
            token = re.fullmatch(r"\\mathbf\{([0-9]+)\}'", cell)
            if token is None:
                raise AnyonWikiGradingConflictIndependentRejected(
                    "independent grading table cell is malformed")
            decoded.append(token.group(1))
        if len(decoded) != len(degrees) or any(
                value not in degrees for value in decoded):
            raise AnyonWikiGradingConflictIndependentRejected(
                "independent grading table leaves its degree set")
        table.append(decoded)
    return {
        "source_group_name_token": name.group(1),
        "degree_by_basis_label": degree_by_basis,
        "multiplication_table": table,
    }


def _fusion(raw, ring):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent fusion table is not UTF-8") from exc
    rank = int(ring.split("_")[1])
    coordinates = {}
    reader = csv.reader(io.StringIO(text), skipinitialspace=True)
    for ordinal, row in enumerate(reader, 1):
        if not row or all(not token.strip() for token in row):
            continue
        if len(row) != 4:
            raise AnyonWikiGradingConflictIndependentRejected(
                "independent fusion row %d has the wrong arity" % ordinal)
        try:
            a, b, c, value = [int(token.strip()) for token in row]
        except ValueError as exc:
            raise AnyonWikiGradingConflictIndependentRejected(
                "independent fusion row contains a noninteger") from exc
        if (
                min(a, b, c, value) < 1 or max(a, b, c) > rank or
                (a, b, c) in coordinates):
            raise AnyonWikiGradingConflictIndependentRejected(
                "independent fusion coordinate is invalid or repeated")
        coordinates[a, b, c] = value
    if not coordinates:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent fusion table is empty")
    return {
        "rank": rank,
        "labels": [str(index) for index in range(1, rank + 1)],
        "unit_label": "1",
        "coefficients": [
            [str(a), str(b), str(c), coordinates[a, b, c]]
            for a, b, c in sorted(coordinates)],
        "zero_coefficients_implicit": True,
    }


def _page_fusion(raw, ring):
    """Independently parse the exact fusion table displayed on the page."""
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent page fusion table is not UTF-8") from exc
    section_match = re.search(
        r"(?ms)^# Fusion Rules\s*\n(.*?)(?=^# |\Z)", text)
    if section_match is None:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent page lacks a fusion-rules section")
    rank = int(ring.split("_")[1])
    table_match = re.search(
        r"\\begin\{array\}\{\|([l]+)\|\}\s*\\hline\s*"
        r"(.*?)\\hline\s*\\end\{array\}",
        section_match.group(1), flags=re.S)
    if table_match is None or len(table_match.group(1)) != rank:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent page fusion array has the wrong rank")
    raw_rows = [
        row.strip()
        for row in re.split(r"\\\\\s*(?:\n|$)", table_match.group(2))
        if row.strip()]
    if len(raw_rows) != rank:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent page fusion row count changed")
    coefficients = {}
    object_token = re.compile(r"\\mathbf\{([0-9]+)\}")
    for a, raw_row in enumerate(raw_rows, 1):
        cells = [re.sub(r"\s+", "", cell) for cell in raw_row.split("&")]
        if len(cells) != rank:
            raise AnyonWikiGradingConflictIndependentRejected(
                "independent page fusion column count changed")
        for b, cell in enumerate(cells, 1):
            summands = cell.split("+")
            if not summands:
                raise AnyonWikiGradingConflictIndependentRejected(
                    "independent page fusion cell is empty")
            for summand in summands:
                token = object_token.fullmatch(summand)
                if token is None:
                    raise AnyonWikiGradingConflictIndependentRejected(
                        "independent page fusion summand is malformed")
                c = int(token.group(1))
                if c < 1 or c > rank:
                    raise AnyonWikiGradingConflictIndependentRejected(
                        "independent page fusion label leaves the basis")
                coefficients[a, b, c] = coefficients.get((a, b, c), 0) + 1
    return {
        "rank": rank,
        "labels": [str(index) for index in range(1, rank + 1)],
        "unit_label": "1",
        "coefficients": [
            [str(a), str(b), str(c), coefficients[a, b, c]]
            for a, b, c in sorted(coefficients)],
        "zero_coefficients_implicit": True,
    }


def _operation(table):
    if not isinstance(table, list) or not table:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent group table is empty")
    size = len(table)
    labels = tuple(str(index) for index in range(1, size + 1))
    if any(
            not isinstance(row, list) or len(row) != size or
            any(value not in labels for value in row)
            for row in table):
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent group table is not square")
    operation = {
        (labels[i], labels[j]): table[i][j]
        for i in range(size) for j in range(size)}
    unit = labels[0]
    for value in labels:
        if operation[unit, value] != value or operation[value, unit] != value:
            raise AnyonWikiGradingConflictIndependentRejected(
                "independent group identity failed")
        if len([
                other for other in labels
                if operation[value, other] == unit and
                operation[other, value] == unit]) != 1:
            raise AnyonWikiGradingConflictIndependentRejected(
                "independent group inverse failed")
    if any(
            operation[operation[a, b], c] != operation[a, operation[b, c]]
            for a, b, c in product(labels, repeat=3)):
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent group associativity failed")
    return labels, operation


def _isomorphisms(left_table, right_table, left_degree, right_degree):
    left, left_product = _operation(left_table)
    right, right_product = _operation(right_table)
    if len(left) != len(right):
        return 0, 0
    total = 0
    compatible = 0
    for tail in permutations(right[1:]):
        image = {left[0]: right[0], **dict(zip(left[1:], tail))}
        if any(
                right_product[image[a], image[b]] != image[left_product[a, b]]
                for a, b in product(left, repeat=2)):
            continue
        total += 1
        if all(image[left_degree[x]] == right_degree[x] for x in left_degree):
            compatible += 1
    return total, compatible


def _table_from_indices(size, multiply):
    labels = [str(index + 1) for index in range(size)]
    table = []
    for left in range(size):
        row = []
        for right in range(size):
            value = multiply(left, right)
            if type(value) is not int or value < 0 or value >= size:
                raise AnyonWikiGradingConflictIndependentRejected(
                    "independent named group is not closed")
            row.append(labels[value])
        table.append(row)
    _operation(table)
    return table


def _named_table(token):
    if token == "trivial":
        return [["1"]]
    parts = token.split(r"\times ")
    factors = []
    for part in parts:
        match = re.fullmatch(r"\\mathbb\{Z\}_([0-9]+)", part)
        if match is None:
            factors = []
            break
        factors.append(int(match.group(1)))
    if factors and min(factors) >= 2:
        size = 1
        for factor in factors:
            size *= factor

        def coordinates(value):
            result = []
            for factor in reversed(factors):
                result.append(value % factor)
                value //= factor
            return list(reversed(result))

        def encode(values):
            result = 0
            for value, factor in zip(values, factors):
                result = result * factor + value
            return result

        def add(left, right):
            a = coordinates(left)
            b = coordinates(right)
            return encode([
                (a[index] + b[index]) % factors[index]
                for index in range(len(factors))])

        return _table_from_indices(size, add)
    dihedral = re.fullmatch(r"D_([0-9]+)", token)
    if dihedral is not None:
        n = int(dihedral.group(1))
        if n < 3:
            raise AnyonWikiGradingConflictIndependentRejected(
                "independent dihedral parameter is invalid")

        def multiply(left, right):
            left_flip, left_rotation = divmod(left, n)
            right_flip, right_rotation = divmod(right, n)
            rotation = (
                left_rotation + (-1 if left_flip else 1) * right_rotation
            ) % n
            return ((left_flip + right_flip) % 2) * n + rotation

        return _table_from_indices(2 * n, multiply)
    if token == r"\text{Q}":
        # Codes 0..7 are 1,-1,i,-i,j,-j,k,-k.
        decoded = [
            (1, 0), (-1, 0), (1, 1), (-1, 1),
            (1, 2), (-1, 2), (1, 3), (-1, 3)]
        encoded = {value: index for index, value in enumerate(decoded)}
        basis = {
            (0, 0): (1, 0), (0, 1): (1, 1),
            (0, 2): (1, 2), (0, 3): (1, 3),
            (1, 0): (1, 1), (2, 0): (1, 2), (3, 0): (1, 3),
            (1, 1): (-1, 0), (2, 2): (-1, 0), (3, 3): (-1, 0),
            (1, 2): (1, 3), (2, 3): (1, 1), (3, 1): (1, 2),
            (2, 1): (-1, 3), (3, 2): (-1, 1), (1, 3): (-1, 2),
        }

        def quaternion(left, right):
            left_sign, left_basis = decoded[left]
            right_sign, right_basis = decoded[right]
            sign, output = basis[left_basis, right_basis]
            return encoded[left_sign * right_sign * sign, output]

        return _table_from_indices(8, quaternion)
    raise AnyonWikiGradingConflictIndependentRejected(
        "independent source group name escaped its grammar")


def _name_isomorphism_count(token, table):
    count, _compatible = _isomorphisms(table, _named_table(token), {}, {})
    return count


def _witness(tensor, source, derived):
    source_degree = dict(source["degree_by_basis_label"])
    derived_degree = dict(derived["degree_by_basis_label"])
    source_labels, source_product = _operation(
        source["multiplication_table"])
    derived_labels, derived_product = _operation(
        derived["multiplication_table"])
    if set(source_degree.values()) != set(source_labels) or set(
            derived_degree.values()) != set(derived_labels):
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent grading map is not surjective")
    for a, b, c, coefficient in tensor["coefficients"]:
        source_value = source_product[source_degree[a], source_degree[b]]
        exact_value = derived_product[derived_degree[a], derived_degree[b]]
        if exact_value != derived_degree[c]:
            raise AnyonWikiGradingConflictIndependentRejected(
                "independent exact grading failed homogeneity")
        if source_value != source_degree[c]:
            return {
                "a": a,
                "b": b,
                "c": c,
                "N_abc": coefficient,
                "left_degree": source_degree[a],
                "right_degree": source_degree[b],
                "source_product_degree": source_value,
                "output_degree": source_degree[c],
                "derived_product_degree": exact_value,
            }
    return None


def _row(root, record, items):
    prefix = "anyonwiki:based-ring:"
    if not record["record_id"].startswith(prefix):
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent based-ring identity changed")
    ring = record["record_id"][len(prefix):]
    if re.fullmatch(r"FR_(\d+)_(\d+)_(\d+)_(\d+)", ring) is None:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent ring name is malformed")
    page_ref, page_raw = _raw(
        root, items, record["record_id"],
        "pages/FRPages/%s.md" % ring, "record_page")
    table_ref, table_raw = _raw(
        root, items, record["record_id"],
        "data/FusionRings/%s/multtab.csv" % ring, "fusion_table")
    source = _page_grading(page_raw, ring)
    tensor = _fusion(table_raw, ring)
    if _page_fusion(page_raw, ring) != tensor:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent displayed fusion table differs from the CSV")
    derived = EXACT.reconstruct(tensor)["universal_grading"]
    if source["degree_by_basis_label"] != derived[
            "degree_by_basis_label"]:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent source and exact degree partitions disagree")
    witness = _witness(tensor, source, derived)
    left_degree = dict(source["degree_by_basis_label"])
    right_degree = dict(derived["degree_by_basis_label"])
    total, compatible = _isomorphisms(
        source["multiplication_table"], derived["multiplication_table"],
        left_degree, right_degree)
    name_count = _name_isomorphism_count(
        source["source_group_name_token"], source["multiplication_table"])
    if total < 1:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent source and exact groups are not abstractly isomorphic")
    state = "GRADING_COMPATIBLE" if witness is None else "GRADING_TABLE_CONFLICT"
    if (state == "GRADING_COMPATIBLE") != (compatible > 0):
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent grading state and relabelling census disagree")
    return {
        "ring": ring,
        "source_record_id": record["record_id"],
        "source_locator": record["source_locator"],
        "raw_artifacts": [page_ref, table_ref],
        "source_group_name_token": source["source_group_name_token"],
        "source_degree_by_basis_label": source["degree_by_basis_label"],
        "source_multiplication_table": source["multiplication_table"],
        "derived_degree_by_basis_label": derived["degree_by_basis_label"],
        "derived_multiplication_table": derived["multiplication_table"],
        "source_group_axioms_hold": True,
        "source_group_name_matches_displayed_table": True,
        "source_group_name_isomorphism_count": name_count,
        "page_fusion_tensor_equals_csv": True,
        "source_degree_partition_equals_derived": True,
        "state": state,
        "first_exact_N_witness": witness,
        "abstract_group_isomorphism_count": total,
        "degree_map_compatible_group_isomorphism_count": compatible,
    }


def _summary(rows):
    conflicts = [row for row in rows if row["state"] == "GRADING_TABLE_CONFLICT"]
    return {
        "source_record_count": len(rows),
        "source_group_axioms_hold_count": sum(
            row["source_group_axioms_hold"] is True for row in rows),
        "source_group_name_match_count": sum(
            row["source_group_name_matches_displayed_table"] is True
            for row in rows),
        "page_csv_exact_N_match_count": sum(
            row["page_fusion_tensor_equals_csv"] is True for row in rows),
        "grading_compatible_count": len(rows) - len(conflicts),
        "grading_table_conflict_count": len(conflicts),
        "abstractly_isomorphic_conflict_count": sum(
            row["abstract_group_isomorphism_count"] > 0 for row in conflicts),
        "degree_map_compatible_conflict_count": sum(
            row["degree_map_compatible_group_isomorphism_count"] > 0
            for row in conflicts),
        "unresolved_count": 0,
    }


def _theorem():
    # scientific-ref: EGNO_based_ring_adjoint_universal_grading@tensor_categories_2015_section_3_6
    return {
        "id": THEOREM_ID,
        "statement": (
            "For a grading of a based ring by a group G, every nonzero "
            "fusion coefficient N_ab^c satisfies deg(c)=deg(a)deg(b)."),
        "exact_domain": (
            "complete finite nonnegative-integer based-ring multiplication "
            "and a finite displayed group table"),
        "assumptions": [
            "the complete exact fusion tensor uses the source page basis",
            "the displayed degree map assigns every basis element once",
            "the displayed multiplication table is the group law asserted "
            "for those same degree labels",
        ],
    }


def _validate_row(row):
    source = row["source_multiplication_table"]
    derived = row["derived_multiplication_table"]
    left_degree = dict(row["source_degree_by_basis_label"])
    right_degree = dict(row["derived_degree_by_basis_label"])
    expected_paths = [
        "pages/FRPages/%s.md" % row["ring"],
        "data/FusionRings/%s/multtab.csv" % row["ring"],
    ]
    if (
            row["source_locator"] !=
            "pages/Lists/losmffr.md#" + row["ring"] or
            [value["role"] for value in row["raw_artifacts"]] != [
                "record_page", "fusion_table"] or
            [value["relative_path"] for value in row["raw_artifacts"]] !=
            expected_paths or
            len({value["item_id"] for value in row["raw_artifacts"]}) != 2):
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent row source bindings are stale")
    if left_degree != right_degree or row[
            "source_degree_partition_equals_derived"] is not True or row[
            "page_fusion_tensor_equals_csv"] is not True:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent certificate degree partition is stale")
    total, compatible = _isomorphisms(
        source, derived, left_degree, right_degree)
    name_count = _name_isomorphism_count(
        row["source_group_name_token"], source)
    if (
            row["abstract_group_isomorphism_count"] != total or
            row["degree_map_compatible_group_isomorphism_count"] != compatible or
            row["source_group_name_matches_displayed_table"] is not True or
            row["source_group_name_isomorphism_count"] != name_count):
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent certificate isomorphism census is stale")
    witness = row["first_exact_N_witness"]
    if row["state"] == "GRADING_COMPATIBLE":
        if witness is not None or compatible < 1:
            raise AnyonWikiGradingConflictIndependentRejected(
                "independent compatible row is contradictory")
    elif row["state"] == "GRADING_TABLE_CONFLICT":
        if not isinstance(witness, dict) or compatible != 0 or not all(
                witness[label] in left_degree
                for label in ("a", "b", "c")):
            raise AnyonWikiGradingConflictIndependentRejected(
                "independent conflict witness leaves the exact domain")
        _source_labels, source_operation = _operation(source)
        _derived_labels, derived_operation = _operation(derived)
        if not (
                witness["left_degree"] == left_degree[witness["a"]] and
                witness["right_degree"] == left_degree[witness["b"]] and
                witness["output_degree"] == left_degree[witness["c"]] and
                witness["source_product_degree"] == source_operation[
                    witness["left_degree"], witness["right_degree"]] and
                witness["derived_product_degree"] == derived_operation[
                    right_degree[witness["a"]],
                    right_degree[witness["b"]]] and
                witness["source_product_degree"] != witness["output_degree"] and
                witness["derived_product_degree"] == witness["output_degree"]):
            raise AnyonWikiGradingConflictIndependentRejected(
                "independent conflict witness is invalid")
    else:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent certificate state is invalid")


def validate(document):
    CANDIDATE._reject_floats(document)
    schema = json.load(open(SCHEMA_PATH, encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(document)
    body = document["body"]
    if (
            body["authority"] != AUTHORITY or
            body["implementation"] != _implementation() or
            body["theorem"] != _theorem() or
            body["claim_boundaries"] != _BOUNDARIES or
            document["certificate_id"] != _certificate_id(body)):
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent certificate envelope is stale")
    rings = [row["ring"] for row in body["records"]]
    if rings != sorted(rings) or len(rings) != len(set(rings)):
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent records are not unique and ordered")
    for row in body["records"]:
        if row["source_record_id"] != "anyonwiki:based-ring:" + row["ring"]:
            raise AnyonWikiGradingConflictIndependentRejected(
                "independent record identity is stale")
        _validate_row(row)
    if body["summary"] != _summary(body["records"]):
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent certificate summary is stale")
    return document


def build(*, root, source_universe_path, artifact_root,
          source_registry_path=SOURCE_REGISTRY_PATH):
    root = _root(root)
    registry, registry_raw = _read_json(
        source_registry_path, "independent source registry")
    universe, universe_raw = _read_json(
        source_universe_path, "independent AnyonWiki source universe")
    SOURCE.validate_source_universe(
        universe, artifact_root=artifact_root, source_registry=registry)
    expected_snapshot = SOURCE.source_snapshot_from_registry(
        "anyonwiki", registry)
    if universe["body"]["source_id"] != "anyonwiki" or universe[
            "body"]["snapshot"] != expected_snapshot:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent source-universe binding is stale")
    source_records = [
        row for row in universe["body"]["records"]
        if row["record_kind"] == "based_ring_record"]
    # The value is a regression fact of this exact pinned snapshot, not a
    # capability, rank, multiplicity, runtime, or future-source bound.
    if len(source_records) != 353:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent pinned based-ring denominator changed")
    items = {
        row["relative_path"]: row
        for row in universe["body"]["source_items"]}
    if len(items) != len(universe["body"]["source_items"]):
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent raw-item path census repeats")
    rows = sorted(
        (_row(root, record, items) for record in source_records),
        key=lambda row: row["ring"])
    reference_path = os.path.join(REPO, "docs", "SCIENTIFIC_REFERENCES.md")
    body = {
        "authority": AUTHORITY,
        "implementation": _implementation(),
        "inputs": {
            "source_snapshot": expected_snapshot,
            "source_registry": {
                "path": "sources/manifest.json",
                "sha256": _digest(registry_raw),
            },
            "source_universe": {
                "schema": universe["schema"],
                "universe_id": universe["universe_id"],
                "sha256": _digest(universe_raw),
            },
            "scientific_reference": {
                "reference_id": REFERENCE_ID,
                "path": "docs/SCIENTIFIC_REFERENCES.md",
                "sha256": _digest(open(reference_path, "rb").read()),
                "locator": "Section 3.6",
                "role": "universal grading homogeneity of a based ring",
            },
        },
        "theorem": _theorem(),
        "records": rows,
        "summary": _summary(rows),
        "claim_boundaries": dict(_BOUNDARIES),
    }
    return validate({
        "schema": SCHEMA,
        "certificate_id": _certificate_id(body),
        "body": body,
    })


def replay(document, **kwargs):
    validate(document)
    rebuilt = build(**kwargs)
    if rebuilt != document:
        raise AnyonWikiGradingConflictIndependentRejected(
            "independent grading certificate differs from fresh replay")
    return rebuilt
