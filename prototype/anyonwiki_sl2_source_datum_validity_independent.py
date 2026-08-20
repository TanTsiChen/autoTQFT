#!/usr/bin/env python3
"""Independent Julia/Nemo checker for exact AnyonWiki ``S+h`` data.

One Julia process evaluates every physical ``S+h`` pairing of one source
record.  Per-pair receipts bind that record execution and the independently
reconstructed source parse and exact ``N``/FP data.  The module never imports
the Python/SymPy/PARI primary checker or a primary result.

The result is candidate evidence for source-datum self-consistency only.  It
does not establish source truth, categorifiability, reproduction, mapping,
external error, record disposition, admission, release, writer, product,
novelty, census, genesis, or union authority.
"""

from __future__ import annotations

import copy
from contextlib import contextmanager
import functools
import hashlib
import math
import os
from pathlib import Path
import subprocess
from types import MappingProxyType
from typing import Any, Iterable

import jsonschema

import anyonwiki_exact_based_ring_fp_derivation_independent as FP
import anyonwiki_sl2_exact_source_parse_contract as PARSE_CONTRACT
import anyonwiki_sl2_exact_source_parse_independent_profile as PARSE
import anyonwiki_sl2_source_semantics as SEMANTICS
import canonical_identity as CI
import external_record_native_claim_profile as NATIVE


HERE = Path(__file__).resolve().parent
REPOSITORY_ROOT = HERE.parent
SCHEMA_PATH = (
    HERE / "schemas" /
    "anyonwiki_sl2_source_datum_validity_v1_candidate.schema.json")
SCHEMA = "anyonwiki-sl2-source-datum-validity@v1-candidate"
RECEIPT_PREFIX = "anyonwiki-sl2-source-datum-validity-sha256:"
REQUEST_SCHEMA = (
    "anyonwiki-sl2-source-datum-validity-independent-request@v1-candidate")
RESULT_SCHEMA = (
    "anyonwiki-sl2-source-datum-validity-independent-result@v1-candidate")
RUNTIME_SCHEMA = (
    "anyonwiki-sl2-source-datum-validity-independent-runtime@v1-candidate")
COMPONENT_SCHEMA = (
    "anyonwiki-sl2-source-datum-validity-independent-component@v1-candidate")
SEMANTIC_SCHEMA = "anyonwiki-sl2-source-semantics@v1-candidate"
KERNEL = HERE / "jl" / "anyonwiki_sl2_source_datum_validity_independent.jl"
AUTHORITY = (
    "independent_exact_source_datum_self_consistency_candidate_only_no_"
    "source_truth_no_categorifiability_no_reproduction_no_mapping_no_error_"
    "no_disposition_no_admission_no_release_no_writer_no_product_no_union")
PROPOSITION = "anyonwiki-fusion-ring-s-h-datum-validity@v2-candidate"

EQUATIONS = (
    "COMPLETE_EXACT_UNITAL_BASED_RING_WITH_DUALITY",
    "S_AW_COMPLETE_RANK_BY_RANK_MATRIX",
    "S_AW_SYMMETRIC",
    "S_AW_UNITARY",
    "S_AW_POSITIVE_FP_FIRST_ROW",
    "S_AW_SQUARED_EQUALS_CHARGE_CONJUGATION",
    "S_AW_SIMULTANEOUSLY_DIAGONALIZES_ALL_LABELLED_FUSION_MATRICES",
    "S_AW_EXACT_VERLINDE_REPRODUCES_LABELLED_N",
    "H_RATIONAL_MOD_ONE_WITH_UNIT_ZERO",
    "THETA_FINITE_ORDER",
    "THETA_DUAL_CONSISTENCY",
    "DUAL_FIRST_INDEX_SOURCE_BALANCING",
    "SOURCE_PROJECTIVE_ST_CUBED_EQUALS_POSITIVE_GAUSS_ANOMALY_TIMES_S_SQUARED",
    "POSITIVE_GAUSS_ANOMALY_EXACT_UNIT_MODULUS",
)

_FALSE_BOUNDARIES = {
    "source_value_truth_authority": False,
    "source_correctness_authority": False,
    "categorifiability_authority": False,
    "category_identity_authority": False,
    "blind_product_reproduction_authority": False,
    "category_mapping_authority": False,
    "category_equivalence_authority": False,
    "compatible_mapping_fibre_authority": False,
    "external_error_authority": False,
    "record_disposition_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "novelty_authority": False,
    "census_authority": False,
    "genesis_authority": False,
    "union_authority": False,
}
_KERNEL_FALSE = {
    "source_truth_authority": False,
    "categorifiability_authority": False,
    "reproduction_authority": False,
    "mapping_authority": False,
    "external_error_authority": False,
    "record_disposition_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "novelty_authority": False,
    "census_authority": False,
    "union_authority": False,
}
_FACTORY_TOKEN = object()


class AnyonWikiSL2IndependentValidityRejected(ValueError):
    """The independent request, evidence, result, or join is malformed."""


class AnyonWikiSL2IndependentValidityOperationalUnavailable(RuntimeError):
    """Required exact bytes or Julia/Nemo execution are unavailable."""


def _reject(message: str) -> None:
    raise AnyonWikiSL2IndependentValidityRejected(message)


def _is_int(value: Any) -> bool:
    return type(value) is int


def _read(path: Path) -> bytes:
    try:
        return path.read_bytes()
    except OSError as exc:
        raise AnyonWikiSL2IndependentValidityOperationalUnavailable(
            "independent source-datum component is unavailable") from exc


def _reference(
        schema: str, raw: bytes, media_type: str = "application/json",
) -> dict[str, Any]:
    try:
        return NATIVE.artifact_reference(
            schema, raw, media_type=media_type)
    except NATIVE.NativeClaimProfileRejected as exc:
        raise AnyonWikiSL2IndependentValidityRejected(
            "independent source-datum artifact reference is malformed") from exc


def _insert(
        artifacts: dict[str, bytes], reference: dict[str, Any], raw: bytes,
) -> None:
    prior = artifacts.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        _reject("one independent content identity aliases unequal bytes")
    artifacts[reference["artifact_id"]] = bytes(raw)


def _exact_json(raw: bytes, label: str) -> dict[str, Any]:
    try:
        value = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise AnyonWikiSL2IndependentValidityRejected(
            label + " is not exact JSON") from exc
    if not isinstance(value, dict):
        _reject(label + " is not an object")
    return value


def _artifact_references(value: Any):
    if isinstance(value, dict):
        if set(value) == {
                "artifact_id", "artifact_schema", "media_type",
                "byte_count", "sha256"}:
            try:
                NATIVE._validate_artifact_reference(value)
            except NATIVE.NativeClaimProfileRejected as exc:
                raise AnyonWikiSL2IndependentValidityRejected(
                    "nested independent artifact reference is malformed") from exc
            yield value
            return
        for nested in value.values():
            yield from _artifact_references(nested)
    elif isinstance(value, list):
        for nested in value:
            yield from _artifact_references(nested)


def _recursive_closure(
        document: dict[str, Any], artifacts: dict[str, bytes],
) -> None:
    references: dict[str, dict[str, Any]] = {}
    pending = list(_artifact_references(document))
    while pending:
        reference = pending.pop()
        artifact_id = reference["artifact_id"]
        prior = references.get(artifact_id)
        if prior is not None:
            if prior != reference:
                _reject("one independent artifact ID aliases unequal metadata")
            continue
        references[artifact_id] = reference
        try:
            raw = artifacts[artifact_id]
        except KeyError as exc:
            raise AnyonWikiSL2IndependentValidityOperationalUnavailable(
                "independent source-datum closure is incomplete") from exc
        if _reference(
                reference["artifact_schema"], raw,
                reference["media_type"]) != reference:
            _reject("independent closure bytes differ from their reference")
        if reference["media_type"] == "application/json":
            pending.extend(_artifact_references(
                _exact_json(raw, "independent closure artifact")))
    if set(artifacts) != set(references):
        _reject("independent closure contains an unreferenced artifact")


@functools.lru_cache(maxsize=1)
def _schema() -> dict[str, Any]:
    raw = _read(SCHEMA_PATH)
    try:
        schema = CI.loads_exact_json(raw.decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (UnicodeDecodeError, ValueError,
            jsonschema.exceptions.SchemaError) as exc:
        raise AnyonWikiSL2IndependentValidityRejected(
            "source-datum validity schema is malformed") from exc
    return schema


def receipt_id(body: dict[str, Any]) -> str:
    return RECEIPT_PREFIX + hashlib.sha256(CI.canonical_bytes(body)).hexdigest()


def _based_total(rank: int) -> int:
    return (
        rank ** 3 + 2 * rank ** 2 + (rank + 1) + rank ** 2 +
        rank ** 4 + rank ** 3 + 2 * rank ** 3)


def _validate_equations(
        equations: Any, summary: Any, rank: int,
) -> None:
    if (
            not isinstance(equations, list) or
            tuple(row.get("equation") for row in equations) != EQUATIONS):
        _reject("independent result omitted or reordered an equation")
    totals = (
        _based_total(rank), rank ** 2 + 1, rank ** 2, rank ** 2,
        2 * rank, rank ** 2, rank ** 3, rank ** 3, rank + 1,
        rank + 1, rank, rank ** 2, rank ** 2, 1,
    )
    for row, total in zip(equations, totals):
        if not isinstance(row, dict) or set(row) != {
                "equation", "state", "quantifier_total",
                "quantifier_checked", "quantifier_unresolved",
                "failure_count", "failures", "unresolved_reasons"}:
            _reject("independent equation result has the wrong field set")
        if not all(_is_int(row[key]) for key in (
                "quantifier_total", "quantifier_checked",
                "quantifier_unresolved", "failure_count")):
            _reject("independent equation counts are not exact integers")
        failure_keys = [CI.canonical_json(value) for value in row["failures"]]
        if (
                row["quantifier_total"] != total or
                row["quantifier_checked"] < 0 or
                row["quantifier_unresolved"] < 0 or
                row["quantifier_checked"] + row[
                    "quantifier_unresolved"] != total or
                row["failure_count"] != len(row["failures"]) or
                row["failure_count"] > row["quantifier_checked"] or
                failure_keys != sorted(set(failure_keys)) or
                row["unresolved_reasons"] != sorted(set(
                    row["unresolved_reasons"]))):
            _reject("independent equation accounting is stale")
        expected_state = (
            "DISPROVED_WITH_TYPED_UNRESOLVED"
            if row["failure_count"] and row["quantifier_unresolved"] else
            "DISPROVED" if row["failure_count"] else
            "TYPED_UNRESOLVED" if row["quantifier_unresolved"] else
            "PROVED")
        if row["state"] != expected_state:
            _reject("independent equation state differs from exact accounting")
    if not isinstance(summary, dict) or set(summary) != {
            "state", "equation_count", "proved_equation_count",
            "disproved_equation_count", "typed_unresolved_equation_count",
            "failure_count", "quantifier_total", "quantifier_checked",
            "quantifier_unresolved", "derived"}:
        _reject("independent result summary has the wrong field set")
    expected = {
        "equation_count": 14,
        "proved_equation_count": sum(
            row["state"] == "PROVED" for row in equations),
        "disproved_equation_count": sum(row["state"] in {
            "DISPROVED", "DISPROVED_WITH_TYPED_UNRESOLVED"}
            for row in equations),
        "typed_unresolved_equation_count": sum(row["state"] in {
            "TYPED_UNRESOLVED", "DISPROVED_WITH_TYPED_UNRESOLVED"}
            for row in equations),
        "failure_count": sum(row["failure_count"] for row in equations),
        "quantifier_total": sum(row["quantifier_total"] for row in equations),
        "quantifier_checked": sum(
            row["quantifier_checked"] for row in equations),
        "quantifier_unresolved": sum(
            row["quantifier_unresolved"] for row in equations),
    }
    if any(not _is_int(summary[key]) or summary[key] != value
           for key, value in expected.items()):
        _reject("independent summary differs from equation accounting")
    state = (
        "REFUTED_SOURCE_DATUM_SELF_CONSISTENCY_CANDIDATE"
        if expected["failure_count"] else
        "TYPED_UNRESOLVED_SOURCE_DATUM"
        if expected["quantifier_unresolved"] else
        "PROVED_SOURCE_DATUM_SELF_CONSISTENCY_CANDIDATE")
    if summary["state"] != state:
        _reject("independent aggregate state differs from exact accounting")
    derived = summary["derived"]
    if not isinstance(derived, dict) or set(derived) != {
            "dual_object_ordinals", "theta_orders", "common_theta_order",
            "all_equations_retained", "first_error_stop_used"}:
        _reject("independent derived summary has the wrong field set")
    dual = derived["dual_object_ordinals"]
    if (
            not isinstance(dual, list) or len(dual) != rank or
            any(not _is_int(value) or not 1 <= value <= rank for value in dual) or
            any(dual[dual[index] - 1] != index + 1 for index in range(rank)) or
            derived["all_equations_retained"] is not True or
            derived["first_error_stop_used"] is not False):
        _reject("independent derived duality or execution policy is stale")
    orders = derived["theta_orders"]
    common = derived["common_theta_order"]
    if orders is None:
        if common is not None:
            _reject("unresolved theta orders carry a common order")
    elif (
            not isinstance(orders, list) or len(orders) != rank or
            any(not _is_int(value) or value < 1 for value in orders) or
            not _is_int(common) or common != math.lcm(*orders)):
        _reject("independent theta-order accounting is stale")


def validate_receipt(document: Any) -> dict[str, Any]:
    try:
        exact = CI.loads_exact_json(CI.canonical_json(document))
        jsonschema.Draft202012Validator(_schema()).validate(exact)
    except (TypeError, ValueError,
            jsonschema.exceptions.ValidationError) as exc:
        raise AnyonWikiSL2IndependentValidityRejected(
            "independent validity receipt violates its schema") from exc
    body = exact["body"]
    if (
            exact["receipt_id"] != receipt_id(body) or
            body["authority"] != AUTHORITY or
            body["checker_role"] != "INDEPENDENT_JULIA_NEMO" or
            body["proposition_id"] != PROPOSITION or
            body["source_id"] != "anyonwiki" or
            body["source_record_id"] !=
                "anyonwiki:based-ring:" + body["ring_source_key"] or
            body["authority_boundaries"] != _FALSE_BOUNDARIES):
        _reject("independent validity receipt changed identity or authority")
    rank = body["rank"]
    if not _is_int(rank) or rank < 1:
        _reject("independent validity rank is not a positive exact integer")
    semantic = SEMANTICS.load_profile()["source_datum_validity_proposition"]
    if (
            semantic["proposition_id"] != PROPOSITION or
            tuple(semantic["required_equations"]) != EQUATIONS or
            semantic["equation_omission_permitted"] is not False):
        _reject("independent validity differs from the frozen proposition")
    pair = body["pair_identity"]
    if any(not _is_int(pair[key]) or pair[key] < 1 for key in (
            "source_block_id", "block_ordinal",
            "pair_ordinal_within_block")):
        _reject("independent physical pairing identity is malformed")
    _validate_equations(body["equation_results"], body["summary"], rank)
    bindings = body["bindings"]
    expected_roles = {
        "independent_parse_receipt": (PARSE_CONTRACT.SCHEMA, "application/json"),
        "exact_based_ring_fp_derivation": (FP.SCHEMA, "application/json"),
        "semantic_profile": (SEMANTIC_SCHEMA, "application/json"),
        "independent_execution": (RESULT_SCHEMA, "application/json"),
        "checker_component": (COMPONENT_SCHEMA, "text/x-python"),
        "runtime_manifest": (RUNTIME_SCHEMA, "application/json"),
    }
    if set(bindings) != set(expected_roles):
        _reject("independent validity bindings have the wrong exact field set")
    for role, expected in expected_roles.items():
        reference = bindings[role]
        try:
            NATIVE._validate_artifact_reference(reference)
        except NATIVE.NativeClaimProfileRejected as exc:
            raise AnyonWikiSL2IndependentValidityRejected(
                "independent validity binding is malformed") from exc
        if (reference["artifact_schema"], reference["media_type"]) != expected:
            _reject("independent validity binding role changed: " + role)
    return exact


def _expected_pairs(blocks: list[dict[str, Any]]) -> list[dict[str, int]]:
    return [{
        "source_block_id": block["source_block_id"],
        "block_ordinal": block["block_ordinal"],
        "pair_ordinal_within_block": vector["pair_ordinal_within_block"],
    } for block in blocks for vector in block["h_vectors"]]


def _kernel_request(
        parse_receipt: dict[str, Any], artifacts: dict[str, bytes],
) -> tuple[dict[str, Any], dict[str, Any]]:
    PARSE_CONTRACT.validate_receipt(parse_receipt)
    body = parse_receipt["body"]
    if body["parser_role"] != "INDEPENDENT_JULIA_NEMO":
        _reject("independent validity received a non-independent parse")
    fp_reference = body["bindings"]["exact_based_ring_fp_derivation"]
    try:
        fp_document = _exact_json(
            artifacts[fp_reference["artifact_id"]],
            "independent exact N/FP artifact")
    except KeyError as exc:
        raise AnyonWikiSL2IndependentValidityOperationalUnavailable(
            "independent exact N/FP artifact is unavailable") from exc
    FP.validate(fp_document)
    fp_body = fp_document["body"]
    subject = (
        body["source_id"], body["source_record_id"],
        body["ring_source_key"], body["rank"])
    if (
            subject != (
                fp_body["source_id"], fp_body["source_record_id"],
                fp_body["ring_source_key"], fp_body["rank"])):
        _reject("independent validity parse is detached from exact N/FP")
    request = {
        "schema": REQUEST_SCHEMA,
        "proposition_id": PROPOSITION,
        "source_id": body["source_id"],
        "source_record_id": body["source_record_id"],
        "ring_source_key": body["ring_source_key"],
        "rank": body["rank"],
        "fp_body": fp_body,
        "blocks": body["blocks"],
    }
    return request, fp_document


def _validate_kernel_result(
        result: Any, request: dict[str, Any],
) -> dict[str, Any]:
    expected_fields = {
        "schema", "status", "source_id", "source_record_id",
        "ring_source_key", "rank", "julia_version", "nemo_version",
        "results", "implementation_observations", *_KERNEL_FALSE,
    }
    if (
            not isinstance(result, dict) or set(result) != expected_fields or
            result["schema"] != RESULT_SCHEMA or result["status"] != "PASS" or
            any(result[key] is not value
                for key, value in _KERNEL_FALSE.items()) or
            (result["source_id"], result["source_record_id"],
             result["ring_source_key"], result["rank"]) !=
            (request["source_id"], request["source_record_id"],
             request["ring_source_key"], request["rank"]) or
            not isinstance(result["julia_version"], str) or
            not result["julia_version"] or
            not isinstance(result["nemo_version"], str) or
            not result["nemo_version"] or
            not isinstance(result["results"], list)):
        _reject("independent Julia/Nemo result changed its exact boundary")
    observations = result["implementation_observations"]
    if (
            not isinstance(observations, dict) or set(observations) != {
                "block_count", "exact_cyclotomic_block_count",
                "exact_cyclotomic_gauss_only_block_count",
                "complete_qqbar_fallback_block_count",
                "cyclotomic_projection_enabled", "numerical_tolerance_used",
                "equation_omission_used", "rank_or_record_cap_used"} or
            any(type(observations[key]) is not int or observations[key] < 0
                for key in (
                    "block_count", "exact_cyclotomic_block_count",
                    "exact_cyclotomic_gauss_only_block_count",
                    "complete_qqbar_fallback_block_count")) or
            observations["block_count"] != len(request["blocks"]) or
            observations["exact_cyclotomic_block_count"] +
                observations["exact_cyclotomic_gauss_only_block_count"] +
                observations["complete_qqbar_fallback_block_count"] !=
                observations["block_count"] or
            observations["cyclotomic_projection_enabled"] is not True or
            any(observations[key] is not False for key in (
                "numerical_tolerance_used", "equation_omission_used",
                "rank_or_record_cap_used"))):
        _reject("independent exact-arithmetic route accounting is malformed")
    pairs = _expected_pairs(request["blocks"])
    if len(result["results"]) != len(pairs):
        _reject("independent Julia/Nemo result changed pair cardinality")
    for row, pair in zip(result["results"], pairs):
        if not isinstance(row, dict) or set(row) != {
                "pair_identity", "equation_results", "summary"}:
            _reject("independent Julia/Nemo pair has the wrong field set")
        if row["pair_identity"] != pair:
            _reject("independent Julia/Nemo result omitted or reordered a pair")
        _validate_equations(
            row["equation_results"], row["summary"], request["rank"])
    return result


def _run(request: dict[str, Any]) -> dict[str, Any]:
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise AnyonWikiSL2IndependentValidityOperationalUnavailable(
            "independent Julia/Nemo runtime is unavailable")
    try:
        completed = subprocess.run(
            [julia, "--startup-file=no", "--history-file=no",
             "--project=" + project, str(KERNEL)],
            input=CI.canonical_json(request), text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            cwd=REPOSITORY_ROOT, check=False)
    except OSError as exc:
        raise AnyonWikiSL2IndependentValidityOperationalUnavailable(
            "independent Julia/Nemo runtime could not start") from exc
    if completed.returncode != 0:
        raise AnyonWikiSL2IndependentValidityOperationalUnavailable(
            "independent Julia/Nemo runtime did not complete")
    return _validated_wire_result(completed.stdout, request)


def _validated_wire_result(
        raw: str, request: dict[str, Any]) -> dict[str, Any]:
    try:
        result = CI.loads_exact_json(raw)
    except (TypeError, ValueError) as exc:
        raise AnyonWikiSL2IndependentValidityOperationalUnavailable(
            "independent Julia/Nemo output is not exact JSON") from exc
    if (
            isinstance(result, dict) and result.get("schema") == RESULT_SCHEMA and
            result.get("status") == "REJECTED"):
        if set(result) != {"schema", "status", "message"} or not isinstance(
                result["message"], str):
            _reject("independent Julia/Nemo rejection is malformed")
        _reject("independent Julia/Nemo rejected its exact predecessor")
    return _validate_kernel_result(result, request)


class _LiveJuliaWorker:
    """One process-local Julia worker for an ordered live record stream.

    The worker amortizes runtime startup only.  Every call sends one complete
    record request through the unchanged independent ``execute`` function and
    validates one complete result.  It is never serialized or accepted by a
    persisted replay path.
    """

    __slots__ = ("_process", "request_count", "_closed")

    def __init__(self):
        julia = os.environ.get("JULIA_BIN", "").strip()
        project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
        if not julia or not project:
            raise AnyonWikiSL2IndependentValidityOperationalUnavailable(
                "independent Julia/Nemo runtime is unavailable")
        try:
            self._process = subprocess.Popen(
                [julia, "--startup-file=no", "--history-file=no",
                 "--project=" + project, str(KERNEL), "--stream"],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                errors="strict", bufsize=1,
                cwd=REPOSITORY_ROOT)
        except OSError as exc:
            raise AnyonWikiSL2IndependentValidityOperationalUnavailable(
                "independent live Julia/Nemo runtime could not start") from exc
        self.request_count = 0
        self._closed = False

    def execute(self, request: dict[str, Any]) -> dict[str, Any]:
        if self._closed:
            raise AnyonWikiSL2IndependentValidityOperationalUnavailable(
                "independent live Julia/Nemo runtime is closed")
        stdin = self._process.stdin
        stdout = self._process.stdout
        if stdin is None or stdout is None:
            raise AnyonWikiSL2IndependentValidityOperationalUnavailable(
                "independent live Julia/Nemo pipes are unavailable")
        try:
            stdin.write(CI.canonical_json(request) + "\n")
            stdin.flush()
            raw = stdout.readline()
        except (BrokenPipeError, OSError) as exc:
            raise AnyonWikiSL2IndependentValidityOperationalUnavailable(
                "independent live Julia/Nemo transport failed") from exc
        if raw == "":
            raise AnyonWikiSL2IndependentValidityOperationalUnavailable(
                "independent live Julia/Nemo runtime terminated early")
        self.request_count += 1
        return _validated_wire_result(raw, request)

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        close_error = None
        if self._process.stdin is not None:
            try:
                self._process.stdin.close()
            except OSError as exc:
                close_error = exc
        returncode = self._process.wait()
        if self._process.stdout is not None:
            self._process.stdout.close()
        if close_error is not None or returncode != 0:
            raise AnyonWikiSL2IndependentValidityOperationalUnavailable(
                "independent live Julia/Nemo runtime did not close cleanly"
            ) from close_error

    def abort(self) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            self._process.terminate()
        except OSError:
            pass
        self._process.wait()
        if self._process.stdin is not None:
            try:
                self._process.stdin.close()
            except OSError:
                pass
        if self._process.stdout is not None:
            self._process.stdout.close()


def _runtime_document(
        parse_receipt: dict[str, Any], parse_artifacts: dict[str, bytes],
        result: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, bytes], dict[str, Any]]:
    artifacts: dict[str, bytes] = {}
    components = []
    checker_reference = None
    for role, path, schema, media_type in (
            ("independent_validity_adapter", Path(__file__).resolve(),
             COMPONENT_SCHEMA, "text/x-python"),
            ("independent_validity_kernel", KERNEL,
             COMPONENT_SCHEMA, "text/x-julia"),
            ("shared_validity_schema", SCHEMA_PATH,
             "anyonwiki-sl2-source-datum-validity-schema@v1-candidate",
             "application/schema+json"),
            ("scientific_equation_audit",
             REPOSITORY_ROOT / "docs" / "reports" /
             "anyonwiki-sl2-source-datum-validity-equation-audit-2026-08-18.md",
             "anyonwiki-sl2-source-datum-validity-scientific-audit@v1-candidate",
             "text/markdown"),
            ("scientific_reference_registry",
             REPOSITORY_ROOT / "docs" / "SCIENTIFIC_REFERENCES.md",
             "autotqft-scientific-reference-registry@v1-candidate",
             "text/markdown")):
        raw = _read(path)
        reference = _reference(schema, raw, media_type)
        _insert(artifacts, reference, raw)
        components.append({"role": role, "reference": reference})
        if role == "independent_validity_adapter":
            checker_reference = reference
    predecessor_reference = parse_receipt["body"]["bindings"]["runtime_manifest"]
    try:
        predecessor = _exact_json(
            parse_artifacts[predecessor_reference["artifact_id"]],
            "independent parse runtime manifest")
    except KeyError as exc:
        raise AnyonWikiSL2IndependentValidityOperationalUnavailable(
            "independent parse runtime manifest is unavailable") from exc
    reported = result["julia_version"] + "|" + result["nemo_version"]
    if predecessor.get("julia_nemo_version") != reported:
        _reject("validity and parse executions used different Julia/Nemo versions")
    document = {
        "schema": RUNTIME_SCHEMA,
        "julia_nemo_version": reported,
        "predecessor_runtime_manifest": predecessor_reference,
        "components": components,
        "record_batched_single_julia_process": True,
        "per_pair_julia_process_used": False,
        "numerical_tolerance_used": False,
        "sampled_quantifier_used": False,
        "rank_or_record_cap_used": False,
        "complete_transitive_runtime_closure_claimed": False,
        "primary_checker_imported": False,
        "source_truth_authority": False,
        "release_authority": False,
    }
    assert checker_reference is not None
    return document, artifacts, checker_reference


class _ValidatedRecordEvidence:
    """One immutable, recursively validated closure shared by record rows."""

    __slots__ = ("_artifacts", "_bindings_raw")

    def __init__(
            self, bindings: dict[str, Any], artifacts: dict[str, bytes], *,
            _factory_token: object | None = None):
        if _factory_token is not _FACTORY_TOKEN:
            _reject("record evidence requires the authenticated factory")
        _recursive_closure({"bindings": bindings}, artifacts)
        self._artifacts = {
            key: bytes(value) for key, value in artifacts.items()}
        self._bindings_raw = CI.canonical_bytes(bindings)

    def accepts(self, receipt: dict[str, Any]) -> bool:
        return CI.canonical_bytes(receipt["body"]["bindings"]) == (
            self._bindings_raw)

    def artifact_closure(self) -> dict[str, bytes]:
        return {key: bytes(value) for key, value in self._artifacts.items()}


class AnyonWikiSL2IndependentValidityCandidate:
    """Immutable independent per-pair result and complete byte closure."""

    __slots__ = ("_receipt_raw", "_record_evidence")

    def __init__(
            self, receipt: dict[str, Any],
            record_evidence: _ValidatedRecordEvidence, *,
            _factory_token: object | None = None):
        if (
                _factory_token is not _FACTORY_TOKEN or
                type(record_evidence) is not _ValidatedRecordEvidence):
            _reject("independent validity candidates require their factory")
        validate_receipt(receipt)
        if not record_evidence.accepts(receipt):
            _reject("independent pair changed its validated record evidence")
        self._receipt_raw = CI.canonical_bytes(receipt)
        self._record_evidence = record_evidence

    @property
    def receipt(self) -> dict[str, Any]:
        return _exact_json(self._receipt_raw, "independent validity receipt")

    @property
    def receipt_raw(self) -> bytes:
        return bytes(self._receipt_raw)

    def artifact_closure(self) -> dict[str, bytes]:
        return self._record_evidence.artifact_closure()


def _live_factory_view(
        candidate: AnyonWikiSL2IndependentValidityCandidate,
) -> tuple[dict[str, Any], MappingProxyType]:
    """Expose one read-only same-process view without copying record evidence."""
    if type(candidate) is not AnyonWikiSL2IndependentValidityCandidate:
        _reject("live factory view requires an independent factory candidate")
    return (
        candidate.receipt,
        MappingProxyType(candidate._record_evidence._artifacts),
    )


def _artifact_document(
        reference: dict[str, Any], artifacts: dict[str, bytes], label: str,
) -> dict[str, Any]:
    try:
        raw = artifacts[reference["artifact_id"]]
    except KeyError as exc:
        raise AnyonWikiSL2IndependentValidityOperationalUnavailable(
            label + " is unavailable") from exc
    if _reference(
            reference["artifact_schema"], raw,
            reference["media_type"]) != reference:
        _reject(label + " differs from its exact reference")
    return _exact_json(raw, label)


def validate_with_artifacts(
        receipt: dict[str, Any], artifacts: dict[str, bytes],
) -> None:
    """Validate stored independent evidence without rerunning mathematics."""
    exact = validate_receipt(receipt)
    if not isinstance(artifacts, dict):
        _reject("independent validity closure is not a mapping")
    _recursive_closure(exact, artifacts)
    body = exact["body"]
    bindings = body["bindings"]
    parse_receipt = _artifact_document(
        bindings["independent_parse_receipt"], artifacts,
        "independent exact-parse receipt")
    PARSE_CONTRACT.validate_receipt(parse_receipt)
    if parse_receipt["body"]["parser_role"] != "INDEPENDENT_JULIA_NEMO":
        _reject("independent validity closure contains another parse role")
    request, _fp = _kernel_request(parse_receipt, artifacts)
    execution = _artifact_document(
        bindings["independent_execution"], artifacts,
        "independent Julia/Nemo execution")
    _validate_kernel_result(execution, request)
    subject = (
        body["source_id"], body["source_record_id"],
        body["ring_source_key"], body["rank"])
    parse_body = parse_receipt["body"]
    if subject != (
            parse_body["source_id"], parse_body["source_record_id"],
            parse_body["ring_source_key"], parse_body["rank"]):
        _reject("independent validity receipt changed its parse subject")
    if (
            bindings["exact_based_ring_fp_derivation"] != parse_body[
                "bindings"]["exact_based_ring_fp_derivation"] or
            bindings["semantic_profile"] != parse_body[
                "bindings"]["semantic_profile"]):
        _reject("independent validity receipt changed scientific inputs")
    rows = {CI.canonical_json(row["pair_identity"]): row
            for row in execution["results"]}
    key = CI.canonical_json(body["pair_identity"])
    if key not in rows or len(rows) != len(execution["results"]):
        _reject("independent execution pair identities are incomplete or repeated")
    selected = rows[key]
    if (
            body["equation_results"] != selected["equation_results"] or
            body["summary"] != selected["summary"]):
        _reject("stored independent pair differs from its execution")
    runtime = _artifact_document(
        bindings["runtime_manifest"], artifacts,
        "independent validity runtime manifest")
    expected_runtime, expected_runtime_artifacts, expected_checker = (
        _runtime_document(parse_receipt, artifacts, execution))
    if (
            set(runtime) != {
                "schema", "julia_nemo_version",
                "predecessor_runtime_manifest", "components",
                "record_batched_single_julia_process",
                "per_pair_julia_process_used", "numerical_tolerance_used",
                "sampled_quantifier_used", "rank_or_record_cap_used",
                "complete_transitive_runtime_closure_claimed",
                "primary_checker_imported", "source_truth_authority",
                "release_authority"} or
            runtime.get("schema") != RUNTIME_SCHEMA or
            runtime.get("julia_nemo_version") !=
                execution["julia_version"] + "|" + execution["nemo_version"] or
            runtime.get("record_batched_single_julia_process") is not True or
            runtime.get("per_pair_julia_process_used") is not False or
            any(runtime.get(key) is not False for key in (
                "numerical_tolerance_used", "sampled_quantifier_used",
                "rank_or_record_cap_used", "primary_checker_imported",
                "complete_transitive_runtime_closure_claimed",
                "source_truth_authority", "release_authority"))):
        _reject("independent validity runtime boundary changed")
    if (
            runtime != expected_runtime or
            bindings["checker_component"] != expected_checker or
            any(artifacts.get(artifact_id) != raw
                for artifact_id, raw in expected_runtime_artifacts.items())):
        _reject("independent validity runtime differs from current exact bytes")


def replay_with_artifacts(
        receipt: dict[str, Any], artifacts: dict[str, bytes],
) -> None:
    """Freshly rerun the bound record execution and compare exact bytes."""
    validate_with_artifacts(receipt, artifacts)
    body = receipt["body"]
    parse_receipt = _artifact_document(
        body["bindings"]["independent_parse_receipt"], artifacts,
        "independent exact-parse receipt")
    request, _fp = _kernel_request(parse_receipt, artifacts)
    fresh = _run(request)
    stored = _artifact_document(
        body["bindings"]["independent_execution"], artifacts,
        "independent Julia/Nemo execution")
    if fresh != stored:
        _reject("stored independent execution differs from fresh replay")


class AnyonWikiSL2IndependentValiditySession:
    """Build one independent parse and one Julia execution per source record."""

    __slots__ = ("_parse", "_live_worker")

    def __init__(
            self, universe: dict, *, root: str, artifact_root: str,
            source_registry: dict):
        self._parse = PARSE.AnyonWikiSL2IndependentParseSession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=source_registry)
        self._live_worker: _LiveJuliaWorker | None = None

    def supported_record_ids(self) -> tuple[str, ...]:
        return self._parse.supported_record_ids()

    @contextmanager
    def live_record_stream(self):
        """Amortize Julia startup across one ordered, process-local stream.

        Stored-evidence replay deliberately cannot consume this capability. A
        nested stream or any exception aborts the worker and returns no
        aggregate completion claim.
        """
        if self._live_worker is not None:
            _reject("independent live record streams may not be nested")
        worker = _LiveJuliaWorker()
        self._live_worker = worker
        try:
            yield self
        except BaseException:
            self._live_worker = None
            worker.abort()
            raise
        else:
            self._live_worker = None
            worker.close()

    def iter_record(
            self, record_id: str,
    ) -> Iterable[AnyonWikiSL2IndependentValidityCandidate]:
        parse_candidate = self._parse.build(record_id)
        parse_receipt = parse_candidate.receipt
        artifacts = parse_candidate.artifact_closure()
        parse_raw = parse_candidate.receipt_raw
        parse_reference = _reference(parse_receipt["schema"], parse_raw)
        _insert(artifacts, parse_reference, parse_raw)
        request, _fp = _kernel_request(parse_receipt, artifacts)
        result = (
            _run(request) if self._live_worker is None else
            self._live_worker.execute(request))
        result_raw = CI.canonical_bytes(result)
        result_reference = _reference(RESULT_SCHEMA, result_raw)
        _insert(artifacts, result_reference, result_raw)
        runtime, runtime_artifacts, checker_reference = _runtime_document(
            parse_receipt, artifacts, result)
        for artifact_id, raw in runtime_artifacts.items():
            prior = artifacts.get(artifact_id)
            if prior is not None and prior != raw:
                _reject("independent runtime aliases predecessor bytes")
            artifacts[artifact_id] = raw
        runtime_raw = CI.canonical_bytes(runtime)
        runtime_reference = _reference(RUNTIME_SCHEMA, runtime_raw)
        _insert(artifacts, runtime_reference, runtime_raw)
        parse_body = parse_receipt["body"]
        common_bindings = {
            "independent_parse_receipt": parse_reference,
            "exact_based_ring_fp_derivation": parse_body[
                "bindings"]["exact_based_ring_fp_derivation"],
            "semantic_profile": parse_body[
                "bindings"]["semantic_profile"],
            "independent_execution": result_reference,
            "checker_component": checker_reference,
            "runtime_manifest": runtime_reference,
        }
        record_evidence = _ValidatedRecordEvidence(
            common_bindings, artifacts, _factory_token=_FACTORY_TOKEN)
        for row in result["results"]:
            body = {
                "authority": AUTHORITY,
                "checker_role": "INDEPENDENT_JULIA_NEMO",
                "proposition_id": PROPOSITION,
                "source_id": "anyonwiki",
                "source_record_id": parse_body["source_record_id"],
                "ring_source_key": parse_body["ring_source_key"],
                "rank": parse_body["rank"],
                "pair_identity": copy.deepcopy(row["pair_identity"]),
                "bindings": copy.deepcopy(common_bindings),
                "equation_results": copy.deepcopy(row["equation_results"]),
                "summary": copy.deepcopy(row["summary"]),
                "authority_boundaries": copy.deepcopy(_FALSE_BOUNDARIES),
            }
            receipt = {
                "schema": SCHEMA,
                "receipt_id": receipt_id(body),
                "body": body,
            }
            yield AnyonWikiSL2IndependentValidityCandidate(
                receipt, record_evidence, _factory_token=_FACTORY_TOKEN)
