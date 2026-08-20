#!/usr/bin/env python3
"""Process-local adapter for the independent Julia/Nemo S+h parser.

The Julia kernel reconstructs exact values without importing or calling the
Python primary parser.  This adapter supplies only transport, exact-JSON,
source-span, proof-artifact, and authority-ceiling checks.  It is not yet the
independent 46-record inventory replay and grants no scientific authority.
"""

from __future__ import annotations

import copy
import hashlib
import os
from pathlib import Path
import subprocess
from typing import Any

import anyonwiki_sl2_exact_source_parse_contract as CONTRACT
import canonical_identity as CI
import external_record_native_claim_profile as NATIVE


HERE = Path(__file__).resolve().parent
REPOSITORY_ROOT = HERE.parent
JULIA_KERNEL = (
    HERE / "jl" / "anyonwiki_sl2_exact_source_parse_independent.jl")
REQUEST_SCHEMA = (
    "anyonwiki-sl2-exact-independent-kernel-request@v1-candidate")
RESULT_SCHEMA = (
    "anyonwiki-sl2-exact-independent-kernel-result@v1-candidate")

_RESULT_BOUNDARIES = {
    "source_truth_authority": False,
    "source_datum_validity_result_authority": False,
    "blind_product_reproduction_authority": False,
    "record_disposition_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "union_authority": False,
}
_PROOF_FIELDS = {
    "schema", "operation", "operand_exact_value", "result_exact_value",
    "proof_route", "operand_real_and_nonnegative_proved",
    "source_truth_authority", "source_datum_validity_authority",
}


class AnyonWikiSL2IndependentParseRejected(ValueError):
    """The independent request or result is malformed."""


class AnyonWikiSL2IndependentParseOperationalUnavailable(RuntimeError):
    """The independent Julia/Nemo runtime could not produce a result."""


def _reject(message: str) -> None:
    raise AnyonWikiSL2IndependentParseRejected(message)


def _copy_exact(value: Any) -> Any:
    return CI.loads_exact_json(CI.canonical_json(value))


def _validate_span_token(token: Any, span: Any) -> None:
    if not isinstance(token, str) or not token:
        _reject("independent exact source token is empty")
    try:
        CONTRACT._validate_span(span)
    except CONTRACT.AnyonWikiSL2ExactParseRejected as exc:
        raise AnyonWikiSL2IndependentParseRejected(
            "independent source span is malformed") from exc
    if span["sha256"] != hashlib.sha256(token.encode("utf-8")).hexdigest():
        _reject("independent source token differs from its exact span")


def _validate_aliases(aliases: Any) -> None:
    if not isinstance(aliases, dict):
        _reject("independent alias map is not an object")
    for alias, binding in aliases.items():
        if (
            not isinstance(alias, str) or
            not isinstance(binding, dict) or
            set(binding) != {
                "object_ordinal", "exact_value", "definition_reference"}
        ):
            _reject("independent alias binding has the wrong field set")
        ordinal = binding["object_ordinal"]
        if (
            type(ordinal) is not int or ordinal < 1 or
            alias not in {"D_" + str(ordinal), "d_" + str(ordinal)}
        ):
            _reject("independent alias binding has an invalid ordinal")
        try:
            CONTRACT._validate_algnum(binding["exact_value"])
            CONTRACT._validate_span(binding["definition_reference"])
        except CONTRACT.AnyonWikiSL2ExactParseRejected as exc:
            raise AnyonWikiSL2IndependentParseRejected(
                "independent alias evidence is malformed") from exc


def _validate_request(
        expression_tasks: Any, h_tasks: Any) -> tuple[list[dict], list[dict]]:
    if not isinstance(expression_tasks, list) or not isinstance(h_tasks, list):
        _reject("independent exact-parse task collections are not lists")
    expressions = _copy_exact(expression_tasks)
    h_coordinates = _copy_exact(h_tasks)
    for task in expressions:
        if not isinstance(task, dict) or set(task) != {
                "token", "source_span", "aliases"}:
            _reject("independent expression task has the wrong field set")
        _validate_span_token(task["token"], task["source_span"])
        _validate_aliases(task["aliases"])
    for task in h_coordinates:
        if not isinstance(task, dict) or set(task) != {
                "token", "source_span"}:
            _reject("independent h task has the wrong field set")
        _validate_span_token(task["token"], task["source_span"])
    return expressions, h_coordinates


def _proof_reference(document: Any) -> tuple[dict, bytes]:
    if not isinstance(document, dict) or set(document) != _PROOF_FIELDS:
        _reject("independent branch proof has the wrong field set")
    if (
        document["schema"] != CONTRACT.SCHEMA.replace(
            "sl2-exact-source-parse", "exact-nonnegative-branch-proof") or
        document["operation"] not in {
            "NONNEGATIVE_SQUARE_ROOT", "NONNEGATIVE_POWER_2_OVER_3"} or
        document["proof_route"] not in {
            "EXACT_NONNEGATIVE_RATIONAL",
            "EXACT_ALGEBRAIC_ORDER_CERTIFICATE"} or
        document["operand_real_and_nonnegative_proved"] is not True or
        document["source_truth_authority"] is not False or
        document["source_datum_validity_authority"] is not False
    ):
        _reject("independent branch proof changed its exact boundary")
    try:
        CONTRACT._validate_algnum(document["operand_exact_value"])
        CONTRACT._validate_algnum(document["result_exact_value"])
    except CONTRACT.AnyonWikiSL2ExactParseRejected as exc:
        raise AnyonWikiSL2IndependentParseRejected(
            "independent branch proof contains a malformed exact value") from exc
    expected_route = (
        "EXACT_NONNEGATIVE_RATIONAL"
        if set(document["operand_exact_value"]) == {"rat"}
        else "EXACT_ALGEBRAIC_ORDER_CERTIFICATE")
    if document["proof_route"] != expected_route:
        _reject("independent branch proof route differs from its operand")
    raw = CI.canonical_bytes(document)
    try:
        reference = NATIVE.artifact_reference(
            "anyonwiki-exact-nonnegative-branch-proof@v1-candidate", raw)
    except NATIVE.NativeClaimProfileRejected as exc:
        raise AnyonWikiSL2IndependentParseRejected(
            "independent proof artifact reference is malformed") from exc
    return reference, raw


def _materialize_expression(
        output: Any, task: dict, artifacts: dict[str, bytes]) -> dict:
    if not isinstance(output, dict):
        _reject("independent expression result is not an object")
    proof_documents = output.pop("proof_documents", None)
    if not isinstance(proof_documents, list):
        _reject("independent expression result lacks proof accounting")
    if output.get("source_token") != task["token"] or output.get(
            "source_span") != task["source_span"]:
        _reject("independent expression result changed its source input")

    declared: dict[str, tuple[dict, bytes]] = {}
    for proof in proof_documents:
        reference, raw = _proof_reference(proof)
        artifact_id = reference["artifact_id"]
        prior = declared.get(artifact_id)
        if prior is not None and prior != (reference, raw):
            _reject("one independent proof identity aliases unequal bytes")
        declared[artifact_id] = (reference, raw)

    used = set()
    instructions = output.get("postfix_instructions", [])
    if not isinstance(instructions, list):
        _reject("independent postfix program is not a list")
    for instruction in instructions:
        if not isinstance(instruction, dict):
            _reject("independent postfix instruction is not an object")
        if "proof_document" not in instruction:
            continue
        reference, raw = _proof_reference(instruction.pop("proof_document"))
        artifact_id = reference["artifact_id"]
        if declared.get(artifact_id) != (reference, raw):
            _reject("independent postfix proof is absent from proof accounting")
        instruction["proof_artifact"] = reference
        used.add(artifact_id)
    if used != set(declared):
        _reject("independent proof accounting contains an unused proof")
    for artifact_id, (_reference, raw) in declared.items():
        prior = artifacts.get(artifact_id)
        if prior is not None and prior != raw:
            _reject("one independent proof artifact identity aliases unequal bytes")
        artifacts[artifact_id] = raw
    try:
        CONTRACT._validate_source_expression(output)
    except CONTRACT.AnyonWikiSL2ExactParseRejected as exc:
        raise AnyonWikiSL2IndependentParseRejected(
            "independent expression violates the exact parse contract") from exc
    return output


def _materialize_h(output: Any, task: dict) -> dict:
    if not isinstance(output, dict):
        _reject("independent h result is not an object")
    if output.get("source_token") != task["token"] or output.get(
            "source_span") != task["source_span"]:
        _reject("independent h result changed its source input")
    candidate = copy.deepcopy(output)
    candidate["coordinate_kind"] = "H"
    try:
        CONTRACT._validate_h_coordinate(candidate)
    except CONTRACT.AnyonWikiSL2ExactParseRejected as exc:
        raise AnyonWikiSL2IndependentParseRejected(
            "independent h result violates the exact parse contract") from exc
    return output


def parse_batch(
        expression_tasks: list[dict], h_tasks: list[dict], *,
        julia_bin: str | None = None,
        julia_project: str | None = None,
        request_transport=None,
) -> tuple[list[dict], list[dict], dict[str, bytes]]:
    """Run one independent exact batch; no count, timeout, or RAM cap applies."""
    expressions, h_coordinates = _validate_request(expression_tasks, h_tasks)
    request = {
        "schema": REQUEST_SCHEMA,
        "expression_tasks": expressions,
        "h_tasks": h_coordinates,
    }
    if request_transport is None:
        executable = (
            os.environ.get("JULIA_BIN", "")
            if julia_bin is None else julia_bin)
        project = (
            os.environ.get("JULIA_VERIFY_PROJECT", "")
            if julia_project is None else julia_project)
        executable = executable.strip() if isinstance(executable, str) else ""
        project = project.strip() if isinstance(project, str) else ""
        if not executable or not project:
            raise AnyonWikiSL2IndependentParseOperationalUnavailable(
                "independent Julia/Nemo runtime is unavailable")
        try:
            completed = subprocess.run(
                [executable, "--startup-file=no", "--history-file=no",
                 "--project=" + project, str(JULIA_KERNEL)],
                input=CI.canonical_json(request), text=True,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                cwd=REPOSITORY_ROOT, check=False)
        except OSError as exc:
            raise AnyonWikiSL2IndependentParseOperationalUnavailable(
                "independent Julia/Nemo kernel could not start") from exc
        if completed.returncode != 0:
            raise AnyonWikiSL2IndependentParseOperationalUnavailable(
                "independent Julia/Nemo kernel did not complete")
        raw_result = completed.stdout
    else:
        try:
            raw_result = request_transport(request)
        except AnyonWikiSL2IndependentParseOperationalUnavailable:
            raise
        except RuntimeError as exc:
            raise AnyonWikiSL2IndependentParseOperationalUnavailable(
                "independent Julia/Nemo live transport did not complete") from exc
        if not isinstance(raw_result, str):
            raise AnyonWikiSL2IndependentParseOperationalUnavailable(
                "independent Julia/Nemo live transport emitted non-text output")
    try:
        result = CI.loads_exact_json(raw_result)
    except (TypeError, ValueError) as exc:
        raise AnyonWikiSL2IndependentParseOperationalUnavailable(
            "independent Julia/Nemo kernel emitted non-exact JSON") from exc
    if not isinstance(result, dict) or result.get("schema") != RESULT_SCHEMA:
        _reject("independent Julia/Nemo kernel result has the wrong schema")
    if result.get("status") == "REJECTED":
        if set(result) != {"schema", "status", "message"} or not isinstance(
                result["message"], str):
            _reject("independent rejection envelope is malformed")
        _reject("independent Julia/Nemo kernel rejected the request")
    required = {
        "schema", "status", "expressions", "h_coordinates",
        *_RESULT_BOUNDARIES,
    }
    if (
        set(result) != required or result["status"] != "PASS" or
        any(result[key] is not value
            for key, value in _RESULT_BOUNDARIES.items()) or
        not isinstance(result["expressions"], list) or
        not isinstance(result["h_coordinates"], list) or
        len(result["expressions"]) != len(expressions) or
        len(result["h_coordinates"]) != len(h_coordinates)
    ):
        _reject("independent Julia/Nemo result changed its complete boundary")
    artifacts: dict[str, bytes] = {}
    parsed_expressions = [
        _materialize_expression(copy.deepcopy(output), task, artifacts)
        for output, task in zip(result["expressions"], expressions)]
    parsed_h = [
        _materialize_h(copy.deepcopy(output), task)
        for output, task in zip(result["h_coordinates"], h_coordinates)]
    return parsed_expressions, parsed_h, artifacts
