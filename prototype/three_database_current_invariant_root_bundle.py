#!/usr/bin/env python3
"""Persist current exact three-database invariant artifact roots.

This non-routine operational harness reuses the exact source/runtime/input
binding, isolation, generators, and production guard of the real finite-scope
harness.  It runs the AnyonWiki, Gannon--Hoehn--Yamauchi, and Kac generators
once each into three persistent create-new subroots, stores each sealed source
universe, and emits one canonical content-bound locator manifest.

The bundle is only an input prerequisite for the existing candidate-by-scope
action integration.  It performs no union or scope rebuild, independent source
replay, full native composition, candidate comparison, C4, C5, or Julia SP2,
and grants no scientific disposition or product authority.

After both the scope and bundle harnesses have real exact-run evidence, their
common three-generator orchestration is a cleanup checkpoint.  This increment
reuses the audited lower-level bindings without moving the frozen scope route.
"""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
from typing import Any, Mapping

import canonical_identity as CI
import jsonschema
import source_universe as SOURCE
import three_database_reference_scope_real_integration as REAL_SCOPE


SCHEMA = "three-database-current-invariant-root-bundle@v1"
BUNDLE_FILE = "three_database_current_invariant_root_bundle.json"
UNIVERSE_FILE = "source_universe.json"
AUTHORITY = (
    "operational_exact_source_universe_and_invariant_root_locator_only_no_"
    "source_authentication_no_reproduction_no_comparison_no_product")
OPERATION_ROLE = (
    "current_invariant_root_prerequisite_for_existing_rank2_three_database_"
    "action_integration")
SOURCE_ORDER = tuple(REAL_SCOPE.UNION.MEMBERSHIP_SOURCES)
EXPECTED_INVARIANT_ARTIFACT_COUNTS = {
    "anyonwiki": 2745,
    "gannon_hoehn": 655,
    "kac": 426,
}
EXPECTED_AVAILABLE_INVARIANT_ARTIFACT_COUNT = 3826
_FALSE_AUTHORITIES = (
    "standalone_source_replay_authority",
    "source_authentication_authority",
    "source_universe_completeness_authority",
    "native_profile_completeness_authority",
    "native_profile_reproduction_authority",
    "category_equivalence_authority",
    "exact_positive_reference_authority",
    "three_database_unmatched_verdict_authority",
    "novelty_authority",
    "external_error_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
)

_PRODUCTION_REAL_SCOPE_GUARD = REAL_SCOPE._require_production_callpoints
_PRODUCTION_REQUIRE_BINDING = REAL_SCOPE._PRODUCTION_REQUIRE_BINDING
_PRODUCTION_REQUIRE_CLEAN = REAL_SCOPE._PRODUCTION_REQUIRE_CLEAN
_PRODUCTION_REQUIRE_SAME = REAL_SCOPE._PRODUCTION_REQUIRE_SAME
_PRODUCTION_FRESH_OUTPUT = REAL_SCOPE._PRODUCTION_FRESH_OUTPUT
_PRODUCTION_LOAD_REGISTRY = REAL_SCOPE._PRODUCTION_LOAD_REGISTRY
_PRODUCTION_STRICT_UNIVERSE = REAL_SCOPE._PRODUCTION_STRICT_UNIVERSE
_PRODUCTION_WITHIN = REAL_SCOPE._PRODUCTION_WITHIN
_PRODUCTION_ANYONWIKI_GENERATE = REAL_SCOPE._PRODUCTION_ANYONWIKI_GENERATE
_PRODUCTION_GHY_GENERATE = REAL_SCOPE._PRODUCTION_GHY_GENERATE
_PRODUCTION_KAC_GENERATE = REAL_SCOPE._PRODUCTION_KAC_GENERATE
_PRODUCTION_SOURCE_LOAD = SOURCE.load_source_universe
_PRODUCTION_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_LOADS_EXACT = CI.loads_exact_json
_PRODUCTION_EXTERNAL_CALLPOINTS = (
    _PRODUCTION_REAL_SCOPE_GUARD,
    _PRODUCTION_REQUIRE_BINDING,
    _PRODUCTION_REQUIRE_CLEAN,
    _PRODUCTION_REQUIRE_SAME,
    _PRODUCTION_FRESH_OUTPUT,
    _PRODUCTION_LOAD_REGISTRY,
    _PRODUCTION_STRICT_UNIVERSE,
    _PRODUCTION_WITHIN,
    _PRODUCTION_ANYONWIKI_GENERATE,
    _PRODUCTION_GHY_GENERATE,
    _PRODUCTION_KAC_GENERATE,
    _PRODUCTION_SOURCE_LOAD,
    _PRODUCTION_CANONICAL_BYTES,
    _PRODUCTION_LOADS_EXACT,
)


class CurrentInvariantRootBundleRejected(ValueError):
    """The persistent bundle crossed its exact operational boundary."""


class CurrentInvariantRootBundleUnavailable(RuntimeError):
    """A required input, artifact root, or persistent byte is unavailable."""


class FrozenCurrentInvariantRootBundle:
    """One fully reopened bundle and its portable artifact-root locators."""

    def __init__(self, document, raw_bytes, artifact_roots):
        self.document = document
        self.raw_bytes = raw_bytes
        self.artifact_roots = artifact_roots


def _reject(message: str) -> None:
    raise CurrentInvariantRootBundleRejected(message)


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _bundle_id(body: Mapping[str, Any]) -> str:
    digest = hashlib.sha256(
        b"autoTQFT\0three-database-current-invariant-root-bundle@v1\0" +
        _PRODUCTION_CANONICAL_BYTES(body)).hexdigest()
    return "three-database-invariant-root-bundle-sha256:" + digest


def _is_lower_hex(value: Any, length: int) -> bool:
    return (
        type(value) is str and len(value) == length and
        all(character in "0123456789abcdef" for character in value))


def _nonnegative_integer_tree(value: Any) -> bool:
    if type(value) is int:
        return value >= 0
    if type(value) is dict:
        return all(
            type(key) is str and _nonnegative_integer_tree(child)
            for key, child in value.items())
    return False


def _available_invariant_count(universe: Mapping[str, Any]) -> int:
    count = 0
    for record in universe["body"]["records"]:
        for mapping in record.get("comparison_mappings", []):
            if (
                    mapping.get("mapping_kind") ==
                        "exact_necessary_invariants" and
                    mapping.get("state") == "AVAILABLE"):
                count += 1
    return count


def _source_row(
        source_id: str, universe: Mapping[str, Any], raw: bytes) -> dict[str, Any]:
    body = universe["body"]
    artifact_count = _PRODUCTION_AVAILABLE_COUNT(universe)
    return {
        "source_id": source_id,
        "artifact_root_relative": source_id,
        "universe_document_relative": source_id + "/" + UNIVERSE_FILE,
        "universe_schema": SOURCE.UNIVERSE_SCHEMA,
        "universe_id": universe["universe_id"],
        "universe_definition_id": body["universe_definition_id"],
        "source_item_count": len(body["source_items"]),
        "source_record_count": len(body["records"]),
        "available_exact_invariant_artifact_count": artifact_count,
        "universe_document_byte_length": len(raw),
        "universe_document_sha256": _sha256(raw),
    }


def _document(
        universes: list[Mapping[str, Any]], raw_universes: list[bytes],
        *, commit: str, runtime_fingerprint_sha256: str) -> dict[str, Any]:
    rows = [
        _PRODUCTION_SOURCE_ROW(source_id, universe, raw)
        for source_id, universe, raw in zip(
            SOURCE_ORDER, universes, raw_universes)
    ]
    body = {
        "authority": AUTHORITY,
        "operation_role": OPERATION_ROLE,
        "repository_commit": commit,
        "runtime_fingerprint_sha256": runtime_fingerprint_sha256,
        "source_order": list(SOURCE_ORDER),
        "source_count": len(rows),
        "source_record_counts": dict(REAL_SCOPE.EXPECTED_SOURCE_RECORD_COUNTS),
        "source_item_counts": dict(REAL_SCOPE.EXPECTED_SOURCE_ITEM_COUNTS),
        "available_exact_invariant_artifact_count": sum(
            row["available_exact_invariant_artifact_count"] for row in rows),
        "sources": rows,
        "execution_topology": {
            "source_generator_call_counts": {
                source_id: 1 for source_id in SOURCE_ORDER},
            "persistent_artifact_root_count": 3,
            "sealed_source_universe_document_count": 3,
            "durable_bundle_reopen_count": 1,
            "union_selection_execution_count": 0,
            "reference_scope_build_count": 0,
            "independent_source_replay_count": 0,
            "full_native_composition_count": 0,
            "candidate_comparison_count": 0,
            "candidate_c4_execution_count": 0,
            "candidate_c5_execution_count": 0,
            "candidate_julia_sp2_execution_count": 0,
        },
        **{field: False for field in _FALSE_AUTHORITIES},
    }
    return {
        "schema": SCHEMA,
        "bundle_id": _PRODUCTION_BUNDLE_ID(body),
        "body": body,
    }


def _validate_envelope(document: Any) -> dict[str, Any]:
    try:
        body = document["body"]
        rows = body["sources"]
        topology = body["execution_topology"]
    except (KeyError, TypeError) as exc:
        raise CurrentInvariantRootBundleRejected(
            "invariant-root bundle envelope is malformed") from exc
    expected_topology = {
        "source_generator_call_counts": {
            source_id: 1 for source_id in SOURCE_ORDER},
        "persistent_artifact_root_count": 3,
        "sealed_source_universe_document_count": 3,
        "durable_bundle_reopen_count": 1,
        "union_selection_execution_count": 0,
        "reference_scope_build_count": 0,
        "independent_source_replay_count": 0,
        "full_native_composition_count": 0,
        "candidate_comparison_count": 0,
        "candidate_c4_execution_count": 0,
        "candidate_c5_execution_count": 0,
        "candidate_julia_sp2_execution_count": 0,
    }
    expected_row_keys = {
        "source_id", "artifact_root_relative",
        "universe_document_relative", "universe_schema", "universe_id",
        "universe_definition_id", "source_item_count", "source_record_count",
        "available_exact_invariant_artifact_count",
        "universe_document_byte_length", "universe_document_sha256",
    }
    expected_body_keys = {
        "authority", "operation_role", "repository_commit",
        "runtime_fingerprint_sha256", "source_order", "source_count",
        "source_record_counts", "source_item_counts",
        "available_exact_invariant_artifact_count", "sources",
        "execution_topology", *_FALSE_AUTHORITIES,
    }
    if (
            type(document) is not dict or set(document) != {
                "schema", "bundle_id", "body"} or
            type(body) is not dict or set(body) != expected_body_keys or
            type(rows) is not list or
            document["schema"] != SCHEMA or
            body["authority"] != AUTHORITY or
            body["operation_role"] != OPERATION_ROLE or
            not _PRODUCTION_IS_LOWER_HEX(body["repository_commit"], 40) or
            not _PRODUCTION_IS_LOWER_HEX(
                body["runtime_fingerprint_sha256"], 64) or
            body["source_order"] != list(SOURCE_ORDER) or
            not _PRODUCTION_NONNEGATIVE_INTEGER_TREE(body["source_count"]) or
            body["source_count"] != 3 or
            not _PRODUCTION_NONNEGATIVE_INTEGER_TREE(
                body["source_record_counts"]) or
            body["source_record_counts"] !=
                REAL_SCOPE.EXPECTED_SOURCE_RECORD_COUNTS or
            not _PRODUCTION_NONNEGATIVE_INTEGER_TREE(
                body["source_item_counts"]) or
            body["source_item_counts"] !=
                REAL_SCOPE.EXPECTED_SOURCE_ITEM_COUNTS or
            not _PRODUCTION_NONNEGATIVE_INTEGER_TREE(
                body["available_exact_invariant_artifact_count"]) or
            body["available_exact_invariant_artifact_count"] !=
                EXPECTED_AVAILABLE_INVARIANT_ARTIFACT_COUNT or
            not _PRODUCTION_NONNEGATIVE_INTEGER_TREE(topology) or
            topology != expected_topology or
            any(body[field] is not False for field in _FALSE_AUTHORITIES) or
            len(rows) != 3 or
            any(
                type(row) is not dict or set(row) != expected_row_keys
                for row in rows) or
            [row["source_id"] for row in rows] != list(SOURCE_ORDER) or
            document["bundle_id"] != _PRODUCTION_BUNDLE_ID(body)):
        _reject("invariant-root bundle envelope changed its exact boundary")
    for row in rows:
        source_id = row["source_id"]
        if (
                row["artifact_root_relative"] != source_id or
                row["universe_document_relative"] !=
                    source_id + "/" + UNIVERSE_FILE or
                row["universe_schema"] != SOURCE.UNIVERSE_SCHEMA or
                type(row["universe_id"]) is not str or
                not row["universe_id"] or
                type(row["universe_definition_id"]) is not str or
                not row["universe_definition_id"] or
                not _PRODUCTION_NONNEGATIVE_INTEGER_TREE(
                    row["source_item_count"]) or
                row["source_item_count"] !=
                    REAL_SCOPE.EXPECTED_SOURCE_ITEM_COUNTS[source_id] or
                not _PRODUCTION_NONNEGATIVE_INTEGER_TREE(
                    row["source_record_count"]) or
                row["source_record_count"] !=
                    REAL_SCOPE.EXPECTED_SOURCE_RECORD_COUNTS[source_id] or
                not _PRODUCTION_NONNEGATIVE_INTEGER_TREE(
                    row["available_exact_invariant_artifact_count"]) or
                row["available_exact_invariant_artifact_count"] !=
                    EXPECTED_INVARIANT_ARTIFACT_COUNTS[source_id] or
                not _PRODUCTION_NONNEGATIVE_INTEGER_TREE(
                    row["universe_document_byte_length"]) or
                row["universe_document_byte_length"] <= 0 or
                not _PRODUCTION_IS_LOWER_HEX(
                    row["universe_document_sha256"], 64)):
            _reject("invariant-root bundle source row is not exact")
    return document


def _safe_relative(root: str, relative: str, *, directory: bool) -> str:
    if (
            type(relative) is not str or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        _reject("invariant-root bundle contains a nonportable locator")
    root = os.path.realpath(root)
    direct = os.path.abspath(os.path.join(root, *relative.split("/")))
    resolved = os.path.realpath(direct)
    present = os.path.isdir(resolved) if directory else os.path.isfile(resolved)
    if (
            direct != resolved or not present or os.path.islink(direct) or
            os.path.commonpath([root, resolved]) != root):
        raise CurrentInvariantRootBundleUnavailable(
            "invariant-root bundle locator is unavailable")
    return resolved


def reopen_current_invariant_root_bundle(
        path: str, *, source_registry: Mapping[str, Any]
        ) -> FrozenCurrentInvariantRootBundle:
    _require_production_callpoints()
    direct = os.path.abspath(path)
    resolved = os.path.realpath(path)
    root = os.path.realpath(os.path.dirname(direct))
    if (
            direct != resolved or os.path.basename(direct) != BUNDLE_FILE or
            not os.path.isfile(resolved) or os.path.islink(direct)):
        raise CurrentInvariantRootBundleUnavailable(
            "invariant-root bundle manifest is unavailable")
    try:
        raw = Path(resolved).read_bytes()
        document = _PRODUCTION_LOADS_EXACT(raw.decode("utf-8"))
    except OSError as exc:
        raise CurrentInvariantRootBundleUnavailable(
            "invariant-root bundle manifest could not be read") from exc
    except (UnicodeError, TypeError, ValueError) as exc:
        raise CurrentInvariantRootBundleRejected(
            "invariant-root bundle manifest is not exact JSON") from exc
    _PRODUCTION_VALIDATE_ENVELOPE(document)
    if raw != _PRODUCTION_CANONICAL_BYTES(document):
        _reject("invariant-root bundle manifest is not canonical JSON")
    artifact_roots = {}
    for row in document["body"]["sources"]:
        source_id = row["source_id"]
        artifact_root = _PRODUCTION_SAFE_RELATIVE(
            root, row["artifact_root_relative"], directory=True)
        universe_path = _PRODUCTION_SAFE_RELATIVE(
            root, row["universe_document_relative"], directory=False)
        try:
            universe_raw = Path(universe_path).read_bytes()
            universe = _PRODUCTION_SOURCE_LOAD(
                universe_path, artifact_root=artifact_root,
                source_registry=source_registry)
        except OSError as exc:
            raise CurrentInvariantRootBundleUnavailable(
                "persisted source universe is unavailable") from exc
        except (
                UnicodeError, TypeError, ValueError,
                jsonschema.ValidationError, jsonschema.SchemaError) as exc:
            raise CurrentInvariantRootBundleRejected(
                "persisted source universe failed exact validation") from exc
        _PRODUCTION_STRICT_UNIVERSE(universe, source_id, source_registry)
        if (
                universe_raw != _PRODUCTION_CANONICAL_BYTES(universe) or
                len(universe_raw) != row["universe_document_byte_length"] or
                _PRODUCTION_SHA256(universe_raw) !=
                    row["universe_document_sha256"] or
                universe["universe_id"] != row["universe_id"] or
                universe["body"]["universe_definition_id"] !=
                    row["universe_definition_id"] or
                _PRODUCTION_AVAILABLE_COUNT(universe) !=
                    row["available_exact_invariant_artifact_count"]):
            _reject("persisted source universe differs from its bundle row")
        artifact_roots[source_id] = artifact_root
    return FrozenCurrentInvariantRootBundle(document, raw, artifact_roots)


def _write_new(path: str, raw: bytes) -> None:
    try:
        with open(path, "xb") as handle:
            handle.write(raw)
    except OSError as exc:
        raise CurrentInvariantRootBundleUnavailable(
            "invariant-root bundle artifact could not be created") from exc


def _pipeline_core(
        binding: Mapping[str, str], output_root: str,
        source_registry: Mapping[str, Any], commit: str, operations):
    generate_anyonwiki, generate_ghy, generate_kac, reopen_bundle = operations
    calls = {
        "anyonwiki": 0,
        "gannon_hoehn": 0,
        "kac": 0,
        "durable_bundle_reopen": 0,
    }
    artifact_roots = {
        source_id: os.path.join(output_root, source_id)
        for source_id in SOURCE_ORDER}
    for root in artifact_roots.values():
        os.mkdir(root)
        if (
                os.path.realpath(root) != os.path.abspath(root) or
                not _PRODUCTION_WITHIN(os.path.realpath(output_root), root)):
            _reject("persistent invariant artifact root escaped output")

    calls["anyonwiki"] += 1
    anyonwiki = generate_anyonwiki(
        binding["anyonwiki_root"], artifact_roots["anyonwiki"],
        source_registry)
    calls["gannon_hoehn"] += 1
    ghy = generate_ghy(
        binding["ghy_capture_root"], artifact_roots["gannon_hoehn"],
        source_registry)
    calls["kac"] += 1
    kac = generate_kac(
        binding["kac_source_capture"], binding["kac_validation_derived"],
        artifact_roots["kac"], source_registry)
    universes = [anyonwiki, ghy, kac]
    raw_universes = []
    for source_id, universe in zip(SOURCE_ORDER, universes):
        _PRODUCTION_STRICT_UNIVERSE(universe, source_id, source_registry)
        raw = _PRODUCTION_CANONICAL_BYTES(universe)
        _PRODUCTION_WRITE_NEW(
            os.path.join(artifact_roots[source_id], UNIVERSE_FILE), raw)
        raw_universes.append(raw)

    document = _PRODUCTION_DOCUMENT(
        universes, raw_universes, commit=commit,
        runtime_fingerprint_sha256=binding["runtime_fingerprint_sha256"])
    _PRODUCTION_VALIDATE_ENVELOPE(document)
    manifest_path = os.path.join(output_root, BUNDLE_FILE)
    expected_raw = _PRODUCTION_CANONICAL_BYTES(document)
    _PRODUCTION_WRITE_NEW(manifest_path, expected_raw)
    calls["durable_bundle_reopen"] += 1
    frozen = reopen_bundle(manifest_path, source_registry=source_registry)
    if (
            frozen.raw_bytes != expected_raw or
            frozen.document != document or
            frozen.artifact_roots != {
                key: os.path.realpath(value)
                for key, value in artifact_roots.items()} or
            calls != {
                "anyonwiki": 1, "gannon_hoehn": 1, "kac": 1,
                "durable_bundle_reopen": 1}):
        _reject("invariant-root bundle lost its once-only persistence topology")
    return frozen, calls


def _execute_pipeline(
        binding: Mapping[str, str], output_root: str,
        source_registry: Mapping[str, Any], commit: str):
    _require_production_callpoints()
    return _PRODUCTION_PIPELINE_CORE(
        binding, output_root, source_registry, commit,
        _PRODUCTION_OPERATIONS)


_PRODUCTION_SHA256 = _sha256
_PRODUCTION_BUNDLE_ID = _bundle_id
_PRODUCTION_IS_LOWER_HEX = _is_lower_hex
_PRODUCTION_NONNEGATIVE_INTEGER_TREE = _nonnegative_integer_tree
_PRODUCTION_AVAILABLE_COUNT = _available_invariant_count
_PRODUCTION_SOURCE_ROW = _source_row
_PRODUCTION_SAFE_RELATIVE = _safe_relative
_PRODUCTION_DOCUMENT = _document
_PRODUCTION_VALIDATE_ENVELOPE = _validate_envelope
_PRODUCTION_REOPEN_BUNDLE = reopen_current_invariant_root_bundle
_PRODUCTION_WRITE_NEW = _write_new
_PRODUCTION_PIPELINE_CORE = _pipeline_core
_PRODUCTION_EXECUTE_PIPELINE = _execute_pipeline
_PRODUCTION_OPERATIONS = (
    _PRODUCTION_ANYONWIKI_GENERATE,
    _PRODUCTION_GHY_GENERATE,
    _PRODUCTION_KAC_GENERATE,
    _PRODUCTION_REOPEN_BUNDLE,
)
_PRODUCTION_INTERNAL_CALLPOINTS = (
    _PRODUCTION_SHA256,
    _PRODUCTION_BUNDLE_ID,
    _PRODUCTION_IS_LOWER_HEX,
    _PRODUCTION_NONNEGATIVE_INTEGER_TREE,
    _PRODUCTION_AVAILABLE_COUNT,
    _PRODUCTION_SOURCE_ROW,
    _PRODUCTION_SAFE_RELATIVE,
    _PRODUCTION_DOCUMENT,
    _PRODUCTION_VALIDATE_ENVELOPE,
    _PRODUCTION_REOPEN_BUNDLE,
    _PRODUCTION_WRITE_NEW,
    _PRODUCTION_PIPELINE_CORE,
    _PRODUCTION_EXECUTE_PIPELINE,
)


def _require_production_callpoints(
        _external_expected=_PRODUCTION_EXTERNAL_CALLPOINTS,
        _internal_expected=_PRODUCTION_INTERNAL_CALLPOINTS,
        _operations_expected=_PRODUCTION_OPERATIONS) -> None:
    external_current = (
        REAL_SCOPE._require_production_callpoints,
        REAL_SCOPE._PRODUCTION_REQUIRE_BINDING,
        REAL_SCOPE._PRODUCTION_REQUIRE_CLEAN,
        REAL_SCOPE._PRODUCTION_REQUIRE_SAME,
        REAL_SCOPE._PRODUCTION_FRESH_OUTPUT,
        REAL_SCOPE._PRODUCTION_LOAD_REGISTRY,
        REAL_SCOPE._PRODUCTION_STRICT_UNIVERSE,
        REAL_SCOPE._PRODUCTION_WITHIN,
        REAL_SCOPE._PRODUCTION_ANYONWIKI_GENERATE,
        REAL_SCOPE._PRODUCTION_GHY_GENERATE,
        REAL_SCOPE._PRODUCTION_KAC_GENERATE,
        SOURCE.load_source_universe,
        CI.canonical_bytes,
        CI.loads_exact_json,
    )
    external_aliases = (
        _PRODUCTION_REAL_SCOPE_GUARD,
        _PRODUCTION_REQUIRE_BINDING,
        _PRODUCTION_REQUIRE_CLEAN,
        _PRODUCTION_REQUIRE_SAME,
        _PRODUCTION_FRESH_OUTPUT,
        _PRODUCTION_LOAD_REGISTRY,
        _PRODUCTION_STRICT_UNIVERSE,
        _PRODUCTION_WITHIN,
        _PRODUCTION_ANYONWIKI_GENERATE,
        _PRODUCTION_GHY_GENERATE,
        _PRODUCTION_KAC_GENERATE,
        _PRODUCTION_SOURCE_LOAD,
        _PRODUCTION_CANONICAL_BYTES,
        _PRODUCTION_LOADS_EXACT,
    )
    internal_current = (
        _sha256,
        _bundle_id,
        _is_lower_hex,
        _nonnegative_integer_tree,
        _available_invariant_count,
        _source_row,
        _safe_relative,
        _document,
        _validate_envelope,
        reopen_current_invariant_root_bundle,
        _write_new,
        _pipeline_core,
        _execute_pipeline,
    )
    internal_aliases = (
        _PRODUCTION_SHA256,
        _PRODUCTION_BUNDLE_ID,
        _PRODUCTION_IS_LOWER_HEX,
        _PRODUCTION_NONNEGATIVE_INTEGER_TREE,
        _PRODUCTION_AVAILABLE_COUNT,
        _PRODUCTION_SOURCE_ROW,
        _PRODUCTION_SAFE_RELATIVE,
        _PRODUCTION_DOCUMENT,
        _PRODUCTION_VALIDATE_ENVELOPE,
        _PRODUCTION_REOPEN_BUNDLE,
        _PRODUCTION_WRITE_NEW,
        _PRODUCTION_PIPELINE_CORE,
        _PRODUCTION_EXECUTE_PIPELINE,
    )
    if (
            external_current != _external_expected or
            external_aliases != _external_expected or
            internal_current != _internal_expected or
            internal_aliases != _internal_expected or
            _PRODUCTION_OPERATIONS != _operations_expected):
        _reject("invariant-root bundle production callpoint binding changed")
    try:
        _PRODUCTION_REAL_SCOPE_GUARD()
    except (
            REAL_SCOPE.ThreeDatabaseReferenceScopeRealIntegrationRejected,
            REAL_SCOPE.SCOPE.ThreeDatabaseReferenceScopeRejected,
            REAL_SCOPE.SCOPE.ThreeDatabaseReferenceScopeUnavailable,
            REAL_SCOPE.SCOPE.ThreeDatabaseReferenceScopeDisagreement) as exc:
        raise CurrentInvariantRootBundleRejected(
            "shared exact-source production guard rejected") from exc


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=(
        "persist current exact three-database invariant artifact roots"))
    parser.add_argument("--repo", required=True)
    parser.add_argument("--anyonwiki-root", required=True)
    parser.add_argument("--ghy-capture-root", required=True)
    parser.add_argument("--kac-source-capture", required=True)
    parser.add_argument("--kac-validation-derived", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument(
        "--run-real-bundle", action="store_true",
        help="explicitly authorize three current external-source generations")
    return parser


def main(argv=None) -> None:
    parser = _argument_parser()
    arguments = parser.parse_args(argv)
    if not arguments.run_real_bundle:
        parser.error("--run-real-bundle is required; default is no run")
    _require_production_callpoints()
    binding = _PRODUCTION_REQUIRE_BINDING(
        repo=arguments.repo, anyonwiki_root=arguments.anyonwiki_root,
        ghy_capture_root=arguments.ghy_capture_root,
        kac_source_capture=arguments.kac_source_capture,
        kac_validation_derived=arguments.kac_validation_derived,
        environment=os.environ)
    commit = _PRODUCTION_REQUIRE_CLEAN(binding["repo"])
    output_root = _PRODUCTION_FRESH_OUTPUT(
        arguments.output_dir, binding, os.environ)
    source_registry = _PRODUCTION_LOAD_REGISTRY()
    frozen, calls = _PRODUCTION_EXECUTE_PIPELINE(
        binding, output_root, source_registry, commit)
    _PRODUCTION_REQUIRE_SAME(binding["repo"], commit)
    rows = frozen.document["body"]["sources"]
    print(
        "three_database_current_invariant_root_bundle=PASS commit=%s "
        "bundle_id=%s records=2745/677/426 invariant_artifacts=2745/655/426 "
        "generators=1/1/1 durable_reopen=1 union_scope_rebuild=0 "
        "independent_source_replay=0 full_native_composition=0 comparison=0 "
        "c4=0 c5=0 julia_sp2=0 source_authentication_authority=false "
        "native_profile_reproduction_authority=false "
        "category_equivalence_authority=false "
        "three_database_unmatched_verdict_authority=false "
        "novelty_authority=false admission_authority=false "
        "release_authority=false writer_authority=false product_authority=false "
        "artifact_roots=%s" % (
            commit, frozen.document["bundle_id"],
            ",".join(row["artifact_root_relative"] for row in rows)))


if __name__ == "__main__":
    main()
