"""Primary exact audit of AnyonWiki universal-grading source assertions.

The source page supplies both a degree map and a displayed group table.  A
group grading of a based ring must satisfy

    N[a,b,c] > 0  =>  degree(c) = degree(a) degree(b).

This module parses all 353 pinned pages, derives the universal grading from
the complete exact fusion tensor without using the page answer, and retains
every sibling record.  A conflict row is only an external-error *candidate*.
It grants no source-correctness, record-disposition, release, writer, or
product authority.
"""

from itertools import permutations, product
import hashlib
import json
import os
import re

import jsonschema

import anyonwiki_based_ring_scientific_inventory as PAGE
import based_ring_exact_structure as EXACT
import source_universe as SOURCE
import theory_candidate as CANDIDATE


SCHEMA = "anyonwiki-grading-conflict-certificate@candidate-v1"
AUTHORITY = (
    "untrusted_exact_external_error_candidates_pending_human_review_"
    "no_release_authority")
ROLE = "PRIMARY_PAGE_AND_EXACT_N"
IMPLEMENTATION_ID = "anyonwiki-grading-page-exact-n-primary@candidate-v1"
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
    "prototype/anyonwiki_based_ring_scientific_inventory.py",
    "prototype/anyonwiki_grading_conflict.py",
    "prototype/based_ring_exact_structure.py",
    "prototype/schemas/anyonwiki_grading_conflict_certificate_v1_candidate.schema.json",
    "prototype/source_universe.py",
    "prototype/theory_candidate.py",
    "prototype/verify_based_ring.py",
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


class AnyonWikiGradingConflictRejected(ValueError):
    """Raised when candidate evidence is malformed or fails exact replay."""


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _load(path, label):
    raw = open(path, "rb").read()
    return CANDIDATE._load_json_bytes(
        raw, label, allow_float=False), raw


def _implementation():
    sources = []
    for relative in sorted(_IMPLEMENTATION_PATHS):
        raw = open(os.path.join(REPO, relative), "rb").read()
        sources.append({"path": relative, "sha256": _sha(raw)})
    return {
        "role": ROLE,
        "implementation_id": IMPLEMENTATION_ID,
        "implementation_sha256": _sha(
            b"autoTQFT\0anyonwiki-grading-primary@candidate-v1\0" +
            _canonical_bytes(sources)),
        "sources": sources,
    }


def _certificate_id(body):
    return "anyonwiki-grading-conflict-certificate-sha256:" + _sha(
        b"autoTQFT\0anyonwiki-grading-conflict-certificate@candidate-v1\0" +
        _canonical_bytes(body))


def _resolve_root(configured):
    for candidate in (
            configured,
            os.path.join(configured or "", "anyonwiki.github.io")):
        if os.path.isdir(os.path.join(candidate, "pages", "FRPages")):
            return os.path.realpath(candidate)
    raise AnyonWikiGradingConflictRejected(
        "AnyonWiki root does not contain based-ring pages")


def _portable(relative):
    if (
            not isinstance(relative, str) or not relative or
            relative.startswith("/") or "\\" in relative or
            "\x00" in relative or ".." in relative.split("/")):
        raise AnyonWikiGradingConflictRejected(
            "source artifact path is not portable")
    return relative


def _artifact(root, items_by_path, record_id, relative, role):
    relative = _portable(relative)
    item = items_by_path.get(relative)
    if not (
            isinstance(item, dict) and
            record_id in item.get("record_ids", [])):
        raise AnyonWikiGradingConflictRejected(
            "source record does not bind a required raw artifact")
    raw = open(os.path.join(root, relative), "rb").read()
    if not (
            item.get("byte_length") == len(raw) and
            item.get("sha256") == _sha(raw)):
        raise AnyonWikiGradingConflictRejected(
            "source item bytes differ from the pinned universe")
    return {
        "role": role,
        "relative_path": relative,
        "item_id": item["item_id"],
        "byte_length": len(raw),
        "sha256": _sha(raw),
    }, raw


def _table_parts(table):
    if not isinstance(table, list) or not table:
        raise AnyonWikiGradingConflictRejected("group table is empty")
    size = len(table)
    labels = [str(index + 1) for index in range(size)]
    if any(
            not isinstance(row, list) or len(row) != size or
            any(value not in labels for value in row)
            for row in table):
        raise AnyonWikiGradingConflictRejected(
            "group table is not square over contiguous labels")
    return labels, {
        (labels[i], labels[j]): table[i][j]
        for i in range(size) for j in range(size)
    }


def _prove_group(table):
    labels, operation = _table_parts(table)
    unit = labels[0]
    if any(
            operation[unit, value] != value or
            operation[value, unit] != value
            for value in labels):
        raise AnyonWikiGradingConflictRejected(
            "displayed grading table has no first-label identity")
    for a, b, c in product(labels, repeat=3):
        if operation[operation[a, b], c] != operation[a, operation[b, c]]:
            raise AnyonWikiGradingConflictRejected(
                "displayed grading table is not associative")
    for value in labels:
        inverses = [
            candidate for candidate in labels
            if operation[value, candidate] == unit and
            operation[candidate, value] == unit]
        if len(inverses) != 1:
            raise AnyonWikiGradingConflictRejected(
                "displayed grading table has no unique inverse")
    return labels, operation


def _isomorphism_counts(source_table, derived_table, source_degrees,
                        derived_degrees):
    source_labels, source_operation = _prove_group(source_table)
    derived_labels, derived_operation = _prove_group(derived_table)
    if len(source_labels) != len(derived_labels):
        return 0, 0
    source_unit = source_labels[0]
    derived_unit = derived_labels[0]
    abstract_count = 0
    compatible_count = 0
    for images in permutations(derived_labels[1:]):
        mapping = {
            source_unit: derived_unit,
            **dict(zip(source_labels[1:], images)),
        }
        if any(
                mapping[source_operation[a, b]] !=
                derived_operation[mapping[a], mapping[b]]
                for a, b in product(source_labels, repeat=2)):
            continue
        abstract_count += 1
        if all(
                mapping[source_degrees[label]] == derived_degrees[label]
                for label in source_degrees):
            compatible_count += 1
    return abstract_count, compatible_count


def _operation_table(elements, multiply):
    if not elements or len(elements) != len(set(elements)):
        raise AnyonWikiGradingConflictRejected(
            "named-group construction has a repeated element")
    position = {value: index for index, value in enumerate(elements)}
    labels = [str(index + 1) for index in range(len(elements))]
    table = []
    for left in elements:
        row = []
        for right in elements:
            result = multiply(left, right)
            if result not in position:
                raise AnyonWikiGradingConflictRejected(
                    "named-group construction is not closed")
            row.append(labels[position[result]])
        table.append(row)
    _prove_group(table)
    return table


def _named_group_table(token):
    if token == "trivial":
        return [["1"]]
    cyclic_parts = token.split(r"\times ")
    factors = []
    for part in cyclic_parts:
        match = re.fullmatch(r"\\mathbb\{Z\}_([0-9]+)", part)
        if match is None:
            factors = []
            break
        factors.append(int(match.group(1)))
    if factors and all(value >= 2 for value in factors):
        elements = list(product(*[range(value) for value in factors]))
        return _operation_table(
            elements,
            lambda left, right: tuple(
                (left[index] + right[index]) % factors[index]
                for index in range(len(factors))))
    dihedral = re.fullmatch(r"D_([0-9]+)", token)
    if dihedral is not None:
        order = int(dihedral.group(1))
        if order < 3:
            raise AnyonWikiGradingConflictRejected(
                "displayed dihedral parameter is below three")
        elements = [(rotation, reflection)
                    for reflection in (0, 1)
                    for rotation in range(order)]
        return _operation_table(
            elements,
            lambda left, right: (
                (left[0] + (-1 if left[1] else 1) * right[0]) % order,
                (left[1] + right[1]) % 2))
    if token == r"\text{Q}":
        # (sign, basis) with basis 0,1,2,3 denoting 1,i,j,k.
        elements = [(sign, basis) for basis in range(4) for sign in (1, -1)]
        positive = {
            (0, 0): (1, 0), (0, 1): (1, 1),
            (0, 2): (1, 2), (0, 3): (1, 3),
            (1, 0): (1, 1), (2, 0): (1, 2), (3, 0): (1, 3),
            (1, 1): (-1, 0), (2, 2): (-1, 0), (3, 3): (-1, 0),
            (1, 2): (1, 3), (2, 3): (1, 1), (3, 1): (1, 2),
            (2, 1): (-1, 3), (3, 2): (-1, 1), (1, 3): (-1, 2),
        }

        def multiply(left, right):
            sign, basis = positive[left[1], right[1]]
            return left[0] * right[0] * sign, basis

        return _operation_table(elements, multiply)
    raise AnyonWikiGradingConflictRejected(
        "source grading group name escaped the exact registered grammar")


def _group_name_isomorphism_count(token, displayed_table):
    named = _named_group_table(token)
    count, _unused = _isomorphism_counts(
        displayed_table, named, {}, {})
    return count


def _first_witness(tensor, source_grading, derived_grading):
    source_degree = dict(source_grading["degree_by_basis_label"])
    derived_degree = dict(derived_grading["degree_by_basis_label"])
    source_labels, source_operation = _prove_group(
        source_grading["multiplication_table"])
    derived_labels, derived_operation = _prove_group(
        derived_grading["multiplication_table"])
    if set(source_degree.values()) != set(source_labels):
        raise AnyonWikiGradingConflictRejected(
            "source degree map is not onto its displayed group")
    if set(derived_degree.values()) != set(derived_labels):
        raise AnyonWikiGradingConflictRejected(
            "derived degree map is not onto its exact group")
    for a, b, c, value in tensor["coefficients"]:
        left = source_degree[a]
        right = source_degree[b]
        output = source_degree[c]
        source_product = source_operation[left, right]
        derived_product = derived_operation[
            derived_degree[a], derived_degree[b]]
        if derived_product != derived_degree[c]:
            raise AnyonWikiGradingConflictRejected(
                "source-blind universal grading contradicts exact N")
        if source_product != output:
            return {
                "a": a,
                "b": b,
                "c": c,
                "N_abc": value,
                "left_degree": left,
                "right_degree": right,
                "source_product_degree": source_product,
                "output_degree": output,
                "derived_product_degree": derived_product,
            }
    return None


def _record_row(root, record, items_by_path):
    ring = record["record_id"].split(":")[-1]
    if not re.fullmatch(r"FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+", ring):
        raise AnyonWikiGradingConflictRejected(
            "based-ring record has a malformed source-local identity")
    page_path = "pages/FRPages/%s.md" % ring
    multtab_path = "data/FusionRings/%s/multtab.csv" % ring
    page_ref, page_raw = _artifact(
        root, items_by_path, record["record_id"], page_path, "record_page")
    multtab_ref, multtab_raw = _artifact(
        root, items_by_path, record["record_id"], multtab_path,
        "fusion_table")
    source = PAGE.scientific_structure_assertions_from_page(page_raw, ring)[
        "universal_grading"]
    tensor = PAGE.fusion_tensor_from_multtab(multtab_raw, ring)
    if PAGE.fusion_tensor_from_page(page_raw, ring) != tensor:
        raise AnyonWikiGradingConflictRejected(
            "displayed page fusion tensor differs from the pinned CSV")
    derived = EXACT.derive(tensor)["universal_grading"]
    if source["components"] != derived["components"] or source[
            "degree_by_basis_label"] != derived["degree_by_basis_label"]:
        raise AnyonWikiGradingConflictRejected(
            "source degree partition differs from the source-blind result")
    _prove_group(source["multiplication_table"])
    witness = _first_witness(tensor, source, derived)
    source_degrees = dict(source["degree_by_basis_label"])
    derived_degrees = dict(derived["degree_by_basis_label"])
    abstract_count, compatible_count = _isomorphism_counts(
        source["multiplication_table"], derived["multiplication_table"],
        source_degrees, derived_degrees)
    name_count = _group_name_isomorphism_count(
        source["source_group_name_token"], source["multiplication_table"])
    if abstract_count < 1:
        raise AnyonWikiGradingConflictRejected(
            "displayed and derived grading groups are not isomorphic")
    state = (
        "GRADING_COMPATIBLE" if witness is None else
        "GRADING_TABLE_CONFLICT")
    if (state == "GRADING_COMPATIBLE") != (compatible_count >= 1):
        raise AnyonWikiGradingConflictRejected(
            "grading state disagrees with degree-compatible group relabelling")
    return {
        "ring": ring,
        "source_record_id": record["record_id"],
        "source_locator": record["source_locator"],
        "raw_artifacts": [page_ref, multtab_ref],
        "source_group_name_token": source["source_group_name_token"],
        "source_degree_by_basis_label": source[
            "degree_by_basis_label"],
        "source_multiplication_table": source["multiplication_table"],
        "derived_degree_by_basis_label": derived[
            "degree_by_basis_label"],
        "derived_multiplication_table": derived[
            "multiplication_table"],
        "source_group_axioms_hold": True,
        "source_group_name_matches_displayed_table": True,
        "source_group_name_isomorphism_count": name_count,
        "page_fusion_tensor_equals_csv": True,
        "source_degree_partition_equals_derived": True,
        "state": state,
        "first_exact_N_witness": witness,
        "abstract_group_isomorphism_count": abstract_count,
        "degree_map_compatible_group_isomorphism_count": compatible_count,
    }


def _summary(records):
    conflicts = [
        row for row in records if row["state"] == "GRADING_TABLE_CONFLICT"]
    compatible = [
        row for row in records if row["state"] == "GRADING_COMPATIBLE"]
    return {
        "source_record_count": len(records),
        "source_group_axioms_hold_count": sum(
            row["source_group_axioms_hold"] is True for row in records),
        "source_group_name_match_count": sum(
            row["source_group_name_matches_displayed_table"] is True
            for row in records),
        "page_csv_exact_N_match_count": sum(
            row["page_fusion_tensor_equals_csv"] is True for row in records),
        "grading_compatible_count": len(compatible),
        "grading_table_conflict_count": len(conflicts),
        "abstractly_isomorphic_conflict_count": sum(
            row["abstract_group_isomorphism_count"] > 0
            for row in conflicts),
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


def _validate_record(row):
    required = {
        "ring", "source_record_id", "source_locator", "raw_artifacts",
        "source_group_name_token", "source_degree_by_basis_label",
        "source_multiplication_table", "derived_degree_by_basis_label",
        "derived_multiplication_table", "source_group_axioms_hold",
        "source_group_name_matches_displayed_table",
        "source_group_name_isomorphism_count",
        "page_fusion_tensor_equals_csv",
        "source_degree_partition_equals_derived", "state",
        "first_exact_N_witness", "abstract_group_isomorphism_count",
        "degree_map_compatible_group_isomorphism_count",
    }
    if not isinstance(row, dict) or set(row) != required:
        raise AnyonWikiGradingConflictRejected(
            "grading certificate row has the wrong field set")
    if row["source_record_id"] != "anyonwiki:based-ring:" + row["ring"]:
        raise AnyonWikiGradingConflictRejected(
            "grading row source-record identity is stale")
    if [value["role"] for value in row["raw_artifacts"]] != [
            "record_page", "fusion_table"]:
        raise AnyonWikiGradingConflictRejected(
            "grading row raw-artifact roles are incomplete")
    expected_paths = [
        "pages/FRPages/%s.md" % row["ring"],
        "data/FusionRings/%s/multtab.csv" % row["ring"],
    ]
    if (
            row["source_locator"] !=
            "pages/Lists/losmffr.md#" + row["ring"] or
            [value["relative_path"] for value in row["raw_artifacts"]] !=
            expected_paths or
            len({value["item_id"] for value in row["raw_artifacts"]}) != 2):
        raise AnyonWikiGradingConflictRejected(
            "grading row source locator or raw bindings are stale")
    _source_labels, source_operation = _prove_group(
        row["source_multiplication_table"])
    _derived_labels, derived_operation = _prove_group(
        row["derived_multiplication_table"])
    source_degree = dict(row["source_degree_by_basis_label"])
    derived_degree = dict(row["derived_degree_by_basis_label"])
    if (
            len(source_degree) != len(row["source_degree_by_basis_label"]) or
            source_degree != derived_degree or
            row["source_group_axioms_hold"] is not True or
            row["page_fusion_tensor_equals_csv"] is not True or
            row["source_degree_partition_equals_derived"] is not True):
        raise AnyonWikiGradingConflictRejected(
            "grading row degree partition or group proof is stale")
    abstract, compatible = _isomorphism_counts(
        row["source_multiplication_table"],
        row["derived_multiplication_table"], source_degree, derived_degree)
    name_count = _group_name_isomorphism_count(
        row["source_group_name_token"], row["source_multiplication_table"])
    if (
            row["abstract_group_isomorphism_count"] != abstract or
            row["degree_map_compatible_group_isomorphism_count"] !=
            compatible or
            row["source_group_name_matches_displayed_table"] is not True or
            row["source_group_name_isomorphism_count"] != name_count):
        raise AnyonWikiGradingConflictRejected(
            "grading row group-isomorphism census is stale")
    if row["state"] == "GRADING_COMPATIBLE":
        if row["first_exact_N_witness"] is not None or compatible < 1:
            raise AnyonWikiGradingConflictRejected(
                "compatible grading row contains a contradiction")
    elif row["state"] == "GRADING_TABLE_CONFLICT":
        witness = row["first_exact_N_witness"]
        if not isinstance(witness, dict) or compatible != 0:
            raise AnyonWikiGradingConflictRejected(
                "conflicting grading row lacks a strict witness")
        if not all(
                witness[label] in source_degree
                for label in ("a", "b", "c")):
            raise AnyonWikiGradingConflictRejected(
                "grading witness leaves the source basis")
        if not (
                witness["left_degree"] == source_degree[witness["a"]] and
                witness["right_degree"] == source_degree[witness["b"]] and
                witness["output_degree"] == source_degree[witness["c"]] and
                witness["source_product_degree"] == source_operation[
                    witness["left_degree"], witness["right_degree"]] and
                witness["derived_product_degree"] == derived_operation[
                    derived_degree[witness["a"]],
                    derived_degree[witness["b"]]]):
            raise AnyonWikiGradingConflictRejected(
                "grading witness does not bind its exact displayed tables")
        if witness["source_product_degree"] == witness["output_degree"]:
            raise AnyonWikiGradingConflictRejected(
                "grading witness does not contradict the displayed table")
        if witness["derived_product_degree"] != witness["output_degree"]:
            raise AnyonWikiGradingConflictRejected(
                "grading witness is not supported by the exact derivation")
    else:
        raise AnyonWikiGradingConflictRejected("unknown grading row state")


def validate(document):
    CANDIDATE._reject_floats(document)
    schema = json.load(open(SCHEMA_PATH, encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(document)
    body = document["body"]
    if body["authority"] != AUTHORITY or body[
            "implementation"] != _implementation():
        raise AnyonWikiGradingConflictRejected(
            "grading certificate implementation or authority is stale")
    if body["theorem"] != _theorem() or body[
            "claim_boundaries"] != _BOUNDARIES:
        raise AnyonWikiGradingConflictRejected(
            "grading theorem or authority boundary is stale")
    if document["certificate_id"] != _certificate_id(body):
        raise AnyonWikiGradingConflictRejected(
            "grading certificate identity is stale")
    records = body["records"]
    rings = [row["ring"] for row in records]
    if rings != sorted(rings) or len(rings) != len(set(rings)):
        raise AnyonWikiGradingConflictRejected(
            "grading certificate records are not unique and ordered")
    for row in records:
        _validate_record(row)
    if body["summary"] != _summary(records):
        raise AnyonWikiGradingConflictRejected(
            "grading certificate summary is stale")
    return document


def build(*, root, source_universe_path, artifact_root,
          source_registry_path=SOURCE_REGISTRY_PATH):
    root = _resolve_root(root)
    source_registry, registry_raw = _load(
        source_registry_path, "source registry")
    universe, universe_raw = _load(
        source_universe_path, "AnyonWiki source universe")
    SOURCE.validate_source_universe(
        universe, artifact_root=artifact_root,
        source_registry=source_registry)
    body = universe["body"]
    snapshot = SOURCE.source_snapshot_from_registry(
        "anyonwiki", source_registry)
    if body["source_id"] != "anyonwiki" or body["snapshot"] != snapshot:
        raise AnyonWikiGradingConflictRejected(
            "grading certificate received a stale source universe")
    records = [
        row for row in body["records"]
        if row["record_kind"] == "based_ring_record"]
    # This is a regression fact for the exact pinned source snapshot, not a
    # capability, rank, multiplicity, runtime, or future-source bound.
    if len(records) != 353:
        raise AnyonWikiGradingConflictRejected(
            "pinned based-ring control denominator changed")
    items_by_path = {
        row["relative_path"]: row for row in body["source_items"]}
    if len(items_by_path) != len(body["source_items"]):
        raise AnyonWikiGradingConflictRejected(
            "source universe repeats a raw-item path")
    rows = sorted(
        (_record_row(root, record, items_by_path) for record in records),
        key=lambda row: row["ring"])
    reference_path = os.path.join(REPO, "docs", "SCIENTIFIC_REFERENCES.md")
    document_body = {
        "authority": AUTHORITY,
        "implementation": _implementation(),
        "inputs": {
            "source_snapshot": snapshot,
            "source_registry": {
                "path": "sources/manifest.json",
                "sha256": _sha(registry_raw),
            },
            "source_universe": {
                "schema": universe["schema"],
                "universe_id": universe["universe_id"],
                "sha256": _sha(universe_raw),
            },
            "scientific_reference": {
                "reference_id": REFERENCE_ID,
                "path": "docs/SCIENTIFIC_REFERENCES.md",
                "sha256": _sha(open(reference_path, "rb").read()),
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
        "certificate_id": _certificate_id(document_body),
        "body": document_body,
    })


def replay(document, **kwargs):
    validate(document)
    rebuilt = build(**kwargs)
    if rebuilt != document:
        raise AnyonWikiGradingConflictRejected(
            "primary grading certificate differs from fresh source replay")
    return rebuilt
