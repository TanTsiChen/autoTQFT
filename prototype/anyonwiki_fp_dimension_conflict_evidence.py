"""Source-bound candidate evidence for AnyonWiki FP-dimension comparisons.

This module seals either the Python/SymPy primary calculation or the separate
Julia/Nemo calculation against the exact pinned AnyonWiki source universe.  It
does not decide that an external record is wrong.  Its only positive claim is
that one named implementation freshly reconstructed and compared every
selected FP field under the declared exact/precision contract.
"""

from collections import Counter
from math import gcd
import hashlib
import json
import os
import subprocess

import jsonschema

import source_universe as SOURCE
import theory_candidate as CANDIDATE


SCHEMA = "anyonwiki-fp-dimension-conflict-certificate@candidate-v1"
AUTHORITY = (
    "untrusted_exact_fp_comparison_candidates_pending_human_review_"
    "no_release_authority")
PRIMARY_ROLE = "PRIMARY_PYTHON_SYMPY_EXACT_FP"
INDEPENDENT_ROLE = "INDEPENDENT_JULIA_NEMO_EXACT_FP"
REFERENCE_ID = (
    "EGNO_frobenius_perron_dimension@tensor_categories_2015_section_3_3")
THEOREM_ID = "fusion-ring-frobenius-perron-dimensions@v1"
_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "anyonwiki_fp_dimension_conflict_certificate_v1_candidate.schema.json")
SOURCE_REGISTRY_PATH = os.path.join(REPO, "sources", "manifest.json")
_IMPLEMENTATION_IDS = {
    PRIMARY_ROLE: "anyonwiki-fp-python-sympy-primary@candidate-v1",
    INDEPENDENT_ROLE: "anyonwiki-fp-julia-nemo-independent@candidate-v1",
}
_SHARED_IMPLEMENTATION_PATHS = (
    "docs/SCIENTIFIC_REFERENCES.md",
    "prototype/anyonwiki_fp_dimension_conflict_evidence.py",
    "prototype/schemas/anyonwiki_fp_dimension_conflict_certificate_v1_candidate.schema.json",
    "prototype/source_universe.py",
    "prototype/theory_candidate.py",
)
_ROLE_IMPLEMENTATION_PATHS = {
    PRIMARY_ROLE: (
        "prototype/anyonwiki_based_ring_scientific_inventory.py",
        "prototype/anyonwiki_fp_dimensions.py",
        "prototype/verify_based_ring.py",
        "requirements.txt",
    ),
    INDEPENDENT_ROLE: (
        "prototype/jl/anyonwiki_fp_dimensions_independent.jl",
        "prototype/jl/src/Verify.jl",
        "prototype/jl/Project.toml",
        "prototype/jl/Manifest.toml",
    ),
}
_BOUNDARIES = {
    "external_error_claimed": False,
    "human_review_complete": False,
    "source_record_rewritten": False,
    "record_disposition_granted": False,
    "source_correctness_authority_granted": False,
    "mapping_authority_granted": False,
    "external_reproduction_authority_granted": False,
    "release_admissible": False,
    "product_input_authorized": False,
    "writer_authority": False,
    "novelty_authority_granted": False,
    "census_authority_granted": False,
}


class AnyonWikiFPConflictEvidenceRejected(ValueError):
    """Raised when candidate FP evidence is incomplete or fails replay."""


def _canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _load(path, label):
    raw = open(path, "rb").read()
    return CANDIDATE._load_json_bytes(
        raw, label, allow_float=False), raw


def _portable(relative):
    if (
            not isinstance(relative, str) or not relative or
            relative.startswith("/") or "\\" in relative or
            "\x00" in relative or ".." in relative.split("/")):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP evidence path is not portable")
    return relative


def _implementation(role):
    if role not in _IMPLEMENTATION_IDS:
        raise AnyonWikiFPConflictEvidenceRejected(
            "unknown FP evidence implementation role")
    paths = sorted(
        set(_SHARED_IMPLEMENTATION_PATHS) |
        set(_ROLE_IMPLEMENTATION_PATHS[role]))
    sources = []
    for relative in paths:
        raw = open(os.path.join(REPO, _portable(relative)), "rb").read()
        sources.append({"path": relative, "sha256": _sha(raw)})
    return {
        "role": role,
        "implementation_id": _IMPLEMENTATION_IDS[role],
        "implementation_sha256": _sha(
            b"autoTQFT\0anyonwiki-fp-conflict-implementation@candidate-v1\0" +
            role.encode("ascii") + b"\0" + _canonical(sources)),
        "sources": sources,
    }


def _certificate_id(body):
    return "anyonwiki-fp-dimension-conflict-certificate-sha256:" + _sha(
        b"autoTQFT\0anyonwiki-fp-conflict-certificate@candidate-v1\0" +
        _canonical(body))


def _resolve_root(configured):
    for candidate in (
            configured,
            os.path.join(configured or "", "anyonwiki.github.io")):
        if os.path.isdir(os.path.join(candidate, "pages", "FRPages")):
            return os.path.realpath(candidate)
    raise AnyonWikiFPConflictEvidenceRejected(
        "AnyonWiki FP source root cannot be resolved")


def _artifact(root, items_by_path, record_id, relative, role):
    relative = _portable(relative)
    item = items_by_path.get(relative)
    if not (
            isinstance(item, dict) and
            record_id in item.get("record_ids", [])):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP source record does not bind a required raw artifact")
    raw = open(os.path.join(root, relative), "rb").read()
    if not (
            item.get("byte_length") == len(raw) and
            item.get("sha256") == _sha(raw)):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP raw artifact differs from the pinned source universe")
    return {
        "role": role,
        "relative_path": relative,
        "item_id": item["item_id"],
        "byte_length": len(raw),
        "sha256": _sha(raw),
    }


def _theorem():
    # scientific-ref: EGNO_frobenius_perron_dimension@tensor_categories_2015_section_3_3
    return {
        "id": THEOREM_ID,
        "statement": (
            "For a finite based ring, FPdim of a basis element is the "
            "largest nonnegative eigenvalue of its nonnegative integer "
            "multiplication matrix, and the total FP dimension is the sum "
            "of the squares of the simple-object FP dimensions."),
        "exact_domain": (
            "a complete finite labelled nonnegative-integer unital based "
            "ring and exact real algebraic arithmetic"),
        "assumptions": [
            "the complete page and CSV fusion tensors use the same labelled basis",
            "the page Symbolic column asserts FP values for its displayed object rows",
            "the displayed D_FP^2 row asserts the total sum of squared FP values",
        ],
    }


def _comparison_contract():
    return {
        "symbolic_arithmetic": "EXACT_REAL_ALGEBRAIC",
        "decimal_semantics": (
            "STRICT_OPEN_HALF_LAST_PLACE_UNIQUE_NEAREST"),
        "decimal_tokens_are_exact_values": False,
        "undeclared_rounding_tie_state": "REJECTED_UNRESOLVED",
    }


def _reference():
    path = "docs/SCIENTIFIC_REFERENCES.md"
    raw = open(os.path.join(REPO, path), "rb").read()
    return {
        "reference_id": REFERENCE_ID,
        "path": path,
        "sha256": _sha(raw),
        "locator": (
            "Section 3.3, Definition 3.3.3, Proposition 3.3.6, "
            "Definition 3.3.12"),
        "role": (
            "exact simple-object and total Frobenius--Perron dimensions"),
    }


def _root_identity(value):
    required = {
        "minimal_polynomial_coefficients", "root_index", "root_order"}
    if not isinstance(value, dict) or set(value) != required:
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP residual root identity has the wrong field set")
    coefficients = value["minimal_polynomial_coefficients"]
    if not (
            isinstance(coefficients, list) and len(coefficients) >= 2 and
            all(type(item) is int for item in coefficients) and
            coefficients[0] > 0 and
            gcd(*[abs(item) for item in coefficients]) == 1 and
            type(value["root_index"]) is int and
            1 <= value["root_index"] <= len(coefficients) - 1 and
            value["root_order"] == "ascending_real_roots_exact@v1"):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP residual root identity is not primitive and exact")


def _normalize_residual(row):
    required = {
        "kind", "source_token", "source_exact_identity",
        "derived_exact_identity"}
    if not isinstance(row, dict):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP residual is not an object")
    kind = row.get("kind")
    if kind == "SOURCE_SYMBOLIC_OBJECT_FP_CONFLICT_CANDIDATE":
        required.add("object_label")
        assertion_key = "object:" + str(row.get("object_label", ""))
    elif kind == "SOURCE_SYMBOLIC_TOTAL_FP_CONFLICT_CANDIDATE":
        assertion_key = "total"
    else:
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP residual has an unknown kind")
    if set(row) != required:
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP residual has the wrong exact field set")
    _root_identity(row["source_exact_identity"])
    _root_identity(row["derived_exact_identity"])
    if row["source_exact_identity"] == row["derived_exact_identity"]:
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP conflict candidate carries equal exact roots")
    result = {
        "assertion_key": assertion_key,
        "kind": kind,
        "object_label": row.get("object_label"),
        "source_token": row["source_token"],
        "source_exact_identity": row["source_exact_identity"],
        "derived_exact_identity": row["derived_exact_identity"],
    }
    return result


def _record_row(result, raw_artifacts):
    required = {
        "ring", "source_record_id", "source_locator", "rank",
        "object_count", "exact_symbolic_equality_count",
        "golden_ratio_definition_proved",
        "page_decimal_unique_nearest_count",
        "csv_decimal_unique_nearest_count", "page_decimal_places",
        "csv_decimal_places", "scientific_residuals",
    }
    if not isinstance(result, dict) or set(result) != required:
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP per-record result has the wrong exact field set")
    residuals = [_normalize_residual(row)
                 for row in result["scientific_residuals"]]
    residuals.sort(key=lambda row: row["assertion_key"])
    return {
        "ring": result["ring"],
        "source_record_id": result["source_record_id"],
        "source_locator": result["source_locator"],
        "raw_artifacts": raw_artifacts,
        "rank": result["rank"],
        "object_count": result["object_count"],
        "page_fusion_tensor_equals_csv": True,
        "based_ring_axioms_proved": True,
        "exact_symbolic_equality_count": result[
            "exact_symbolic_equality_count"],
        "golden_ratio_definition_proved": result[
            "golden_ratio_definition_proved"],
        "page_decimal_unique_nearest_count": result[
            "page_decimal_unique_nearest_count"],
        "csv_decimal_unique_nearest_count": result[
            "csv_decimal_unique_nearest_count"],
        "page_decimal_places": result["page_decimal_places"],
        "csv_decimal_places": result["csv_decimal_places"],
        "state": (
            "FP_SYMBOLIC_MATCH" if not residuals else
            "FP_SYMBOLIC_CONFLICT_CANDIDATE"),
        "scientific_residuals": residuals,
    }


def _strict_nonnegative_int(value, label):
    if type(value) is not int or value < 0:
        raise AnyonWikiFPConflictEvidenceRejected(
            label + " is not a nonnegative exact integer")


def _validate_record(row):
    required = {
        "ring", "source_record_id", "source_locator", "raw_artifacts",
        "rank", "object_count", "page_fusion_tensor_equals_csv",
        "based_ring_axioms_proved", "exact_symbolic_equality_count",
        "golden_ratio_definition_proved",
        "page_decimal_unique_nearest_count",
        "csv_decimal_unique_nearest_count", "page_decimal_places",
        "csv_decimal_places", "state", "scientific_residuals",
    }
    if not isinstance(row, dict) or set(row) != required:
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP certificate record has the wrong field set")
    ring = row["ring"]
    if not (
            isinstance(ring, str) and
            row["source_record_id"] == "anyonwiki:based-ring:" + ring and
            row["source_locator"] == "pages/Lists/losmffr.md#" + ring):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP certificate record identity is stale")
    if type(row["rank"]) is not int or row["rank"] < 1 or row[
            "object_count"] != row["rank"]:
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP certificate rank and object count disagree")
    if not (
            row["page_fusion_tensor_equals_csv"] is True and
            row["based_ring_axioms_proved"] is True and
            type(row["golden_ratio_definition_proved"]) is bool):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP certificate exact premise flags are not proved")
    roles = [artifact["role"] for artifact in row["raw_artifacts"]]
    expected_paths = [
        "pages/FRPages/%s.md" % ring,
        "data/FusionRings/%s/multtab.csv" % ring,
        "data/FusionRings/%s/qdims.csv" % ring,
    ]
    if (
            roles != ["record_page", "fusion_table", "decimal_table"] or
            [artifact["relative_path"] for artifact in
             row["raw_artifacts"]] != expected_paths or
            len({artifact["item_id"] for artifact in
                 row["raw_artifacts"]}) != 3):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP certificate raw-artifact binding is incomplete")
    for label in (
            "exact_symbolic_equality_count",
            "page_decimal_unique_nearest_count",
            "csv_decimal_unique_nearest_count"):
        _strict_nonnegative_int(row[label], "FP record " + label)
    for field in ("page_decimal_places", "csv_decimal_places"):
        values = row[field]
        if not (
                isinstance(values, dict) and values and
                all(isinstance(key, str) and key.isdigit() and
                    type(count) is int and count > 0
                    for key, count in values.items())):
            raise AnyonWikiFPConflictEvidenceRejected(
                "FP precision census is malformed")
    residuals = row["scientific_residuals"]
    if not isinstance(residuals, list):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP residual inventory is not a list")
    for residual in residuals:
        replay_input = {
            key: value for key, value in residual.items()
            if key != "assertion_key" and not (
                key == "object_label" and value is None)}
        if _normalize_residual(replay_input) != residual:
            raise AnyonWikiFPConflictEvidenceRejected(
                "FP residual is not in canonical form")
        label = residual["object_label"]
        if label is not None and not (
                isinstance(label, str) and label.isdigit() and
                1 <= int(label) <= row["rank"]):
            raise AnyonWikiFPConflictEvidenceRejected(
                "FP object residual leaves the record basis")
    keys = [item["assertion_key"] for item in residuals]
    if keys != sorted(keys) or len(keys) != len(set(keys)):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP residual assertions are repeated or unordered")
    if row["exact_symbolic_equality_count"] + len(residuals) != (
            row["rank"] + 1):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP symbolic terminal accounting does not close")
    if not (
            row["page_decimal_unique_nearest_count"] == row["rank"] + 1 and
            row["csv_decimal_unique_nearest_count"] == row["rank"] + 1 and
            sum(row["page_decimal_places"].values()) == row["rank"] + 1 and
            sum(row["csv_decimal_places"].values()) == row["rank"] + 1):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP decimal terminal accounting does not close")
    expected_state = (
        "FP_SYMBOLIC_MATCH" if not residuals else
        "FP_SYMBOLIC_CONFLICT_CANDIDATE")
    if row["state"] != expected_state:
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP record state disagrees with its residual inventory")


def _summary(records):
    residuals = [
        residual for row in records
        for residual in row["scientific_residuals"]]
    kinds = Counter(row["kind"] for row in residuals)
    return {
        "source_record_count": len(records),
        "source_object_count": sum(row["object_count"] for row in records),
        "page_csv_exact_N_match_count": sum(
            row["page_fusion_tensor_equals_csv"] is True for row in records),
        "based_ring_proved_count": sum(
            row["based_ring_axioms_proved"] is True for row in records),
        "fully_symbolic_matching_record_count": sum(
            row["state"] == "FP_SYMBOLIC_MATCH" for row in records),
        "symbolic_conflict_record_count": sum(
            row["state"] == "FP_SYMBOLIC_CONFLICT_CANDIDATE"
            for row in records),
        "exact_symbolic_equality_count": sum(
            row["exact_symbolic_equality_count"] for row in records),
        "symbolic_conflict_occurrence_count": len(residuals),
        "object_symbolic_conflict_count": kinds[
            "SOURCE_SYMBOLIC_OBJECT_FP_CONFLICT_CANDIDATE"],
        "total_symbolic_conflict_count": kinds[
            "SOURCE_SYMBOLIC_TOTAL_FP_CONFLICT_CANDIDATE"],
        "golden_ratio_definition_count": sum(
            row["golden_ratio_definition_proved"] is True for row in records),
        "page_decimal_unique_nearest_count": sum(
            row["page_decimal_unique_nearest_count"] for row in records),
        "csv_decimal_unique_nearest_count": sum(
            row["csv_decimal_unique_nearest_count"] for row in records),
        "decimal_conflict_count": 0,
        "mathematical_comparison_unresolved_count": 0,
    }


def _source_context(*, root, source_universe_path, artifact_root,
                    source_registry_path):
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
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP evidence received a stale source universe")
    records = [
        row for row in body["records"]
        if row["record_kind"] == "based_ring_record"]
    if len(records) != 353:
        raise AnyonWikiFPConflictEvidenceRejected(
            "pinned FP control denominator changed")
    items_by_path = {
        row["relative_path"]: row for row in body["source_items"]}
    if len(items_by_path) != len(body["source_items"]):
        raise AnyonWikiFPConflictEvidenceRejected(
            "source universe repeats a raw-item path")
    raw_by_ring = {}
    for record in records:
        ring = record["record_id"].split(":")[-1]
        if record["record_id"] != "anyonwiki:based-ring:" + ring:
            raise AnyonWikiFPConflictEvidenceRejected(
                "FP source record identity is malformed")
        if ring in raw_by_ring:
            raise AnyonWikiFPConflictEvidenceRejected(
                "FP source universe repeats a based-ring record")
        raw_by_ring[ring] = [
            _artifact(
                root, items_by_path, record["record_id"],
                "pages/FRPages/%s.md" % ring, "record_page"),
            _artifact(
                root, items_by_path, record["record_id"],
                "data/FusionRings/%s/multtab.csv" % ring, "fusion_table"),
            _artifact(
                root, items_by_path, record["record_id"],
                "data/FusionRings/%s/qdims.csv" % ring, "decimal_table"),
        ]
    return {
        "root": root,
        "raw_by_ring": raw_by_ring,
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
            "scientific_reference": _reference(),
        },
    }


def _run_independent(root, julia_bin, julia_project):
    if not (
            isinstance(julia_bin, str) and os.path.isfile(julia_bin) and
            os.access(julia_bin, os.X_OK)):
        raise AnyonWikiFPConflictEvidenceRejected(
            "independent FP Julia executable is unavailable")
    expected_project = os.path.realpath(os.path.join(REPO, "prototype", "jl"))
    if os.path.realpath(julia_project) != expected_project:
        raise AnyonWikiFPConflictEvidenceRejected(
            "independent FP Julia project is not this checkout")
    path = os.path.join(
        REPO, "prototype", "jl",
        "anyonwiki_fp_dimensions_independent.jl")
    completed = subprocess.run(
        [
            julia_bin, "--startup-file=no", "--history-file=no",
            "--project=" + expected_project, path, root,
        ],
        cwd=REPO, check=True, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE)
    if completed.stderr.strip():
        raise AnyonWikiFPConflictEvidenceRejected(
            "independent FP engine emitted unexpected stderr")
    return CANDIDATE._load_json_bytes(
        completed.stdout, "independent FP result", allow_float=False)


def _normalize_result(result, raw_by_ring):
    if not (
            isinstance(result, dict) and
            result.get("all_selected_records_processed") is True and
            result.get("pinned_counts_are_capability_limits") is False and
            result.get("decimal_values_are_exact_claims") is False and
            all(result.get(key) is False for key in (
                "source_correctness_authority_granted",
                "record_disposition_granted", "external_error_claimed",
                "external_reproduction_authority_granted",
                "release_authority_granted", "writer_authority_granted",
                "product_authority_granted"))):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP engine result crossed its authority boundary")
    raw_records = result.get("record_results")
    if not isinstance(raw_records, list):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP engine result lacks per-record accounting")
    rows = []
    for record in raw_records:
        ring = record.get("ring") if isinstance(record, dict) else None
        if ring not in raw_by_ring:
            raise AnyonWikiFPConflictEvidenceRejected(
                "FP result leaves the selected source domain")
        rows.append(_record_row(record, raw_by_ring[ring]))
    rings = [row["ring"] for row in rows]
    if (
            rings != sorted(rings) or len(rings) != len(set(rings)) or
            set(rings) != set(raw_by_ring)):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP result record accounting is incomplete or reordered")
    summary = _summary(rows)
    expected = {
        "source_record_count": result["pinned_snapshot_record_count"],
        "source_object_count": result["pinned_snapshot_object_count"],
        "exact_symbolic_equality_count": result[
            "exact_symbolic_equality_count"],
        "symbolic_conflict_occurrence_count": result[
            "scientific_residual_candidate_count"],
        "golden_ratio_definition_count": result[
            "golden_ratio_definition_count"],
        "page_decimal_unique_nearest_count": result[
            "page_decimal_unique_nearest_count"],
        "csv_decimal_unique_nearest_count": result[
            "csv_decimal_unique_nearest_count"],
    }
    if any(summary[key] != value for key, value in expected.items()):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP aggregate result disagrees with per-record accounting")
    return rows, summary


def validate(document):
    CANDIDATE._reject_floats(document)
    schema = json.load(open(SCHEMA_PATH, encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(document)
    body = document["body"]
    role = body["implementation"]["role"]
    if not (
            body["authority"] == AUTHORITY and
            body["implementation"] == _implementation(role) and
            body["theorem"] == _theorem() and
            body["comparison_contract"] == _comparison_contract() and
            body["inputs"]["scientific_reference"] == _reference() and
            body["claim_boundaries"] == _BOUNDARIES and
            document["certificate_id"] == _certificate_id(body)):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP certificate implementation, theorem, or identity is stale")
    records = body["records"]
    rings = [row["ring"] for row in records]
    if rings != sorted(rings) or len(rings) != len(set(rings)):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP certificate records are repeated or unordered")
    for row in records:
        _validate_record(row)
    if body["summary"] != _summary(records):
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP certificate summary is stale")
    return document


def build(*, role, root, source_universe_path, artifact_root,
          source_registry_path=SOURCE_REGISTRY_PATH,
          julia_bin=None, julia_project=None):
    context = _source_context(
        root=root, source_universe_path=source_universe_path,
        artifact_root=artifact_root,
        source_registry_path=source_registry_path)
    if role == PRIMARY_ROLE:
        # Keep the independent-certificate path free of the primary parser and
        # arithmetic implementation; import it only for the primary role.
        import anyonwiki_fp_dimensions as primary_engine
        result = primary_engine.validate_pinned_corpus(context["root"])
    elif role == INDEPENDENT_ROLE:
        result = _run_independent(
            context["root"], julia_bin, julia_project)
    else:
        raise AnyonWikiFPConflictEvidenceRejected(
            "unknown FP certificate role")
    records, summary = _normalize_result(result, context["raw_by_ring"])
    body = {
        "authority": AUTHORITY,
        "implementation": _implementation(role),
        "inputs": context["inputs"],
        "theorem": _theorem(),
        "comparison_contract": _comparison_contract(),
        "records": records,
        "summary": summary,
        "claim_boundaries": dict(_BOUNDARIES),
    }
    return validate({
        "schema": SCHEMA,
        "certificate_id": _certificate_id(body),
        "body": body,
    })


def replay(document, **kwargs):
    validate(document)
    rebuilt = build(
        role=document["body"]["implementation"]["role"], **kwargs)
    if rebuilt != document:
        raise AnyonWikiFPConflictEvidenceRejected(
            "FP certificate differs from fresh source replay")
    return rebuilt
