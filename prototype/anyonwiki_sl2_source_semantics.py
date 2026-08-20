#!/usr/bin/env python3
"""Accepted AnyonWiki S/h interpretation contract; no value-result authority."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path
from typing import Any

import jsonschema


HERE = Path(__file__).resolve().parent
REPOSITORY_ROOT = HERE.parent
PROFILE_PATH = REPOSITORY_ROOT / "sources" / "anyonwiki_sl2_source_semantics_v1_candidate.json"
SCHEMA_PATH = HERE / "schemas" / "anyonwiki_sl2_source_semantics_v1_candidate.schema.json"


class AnyonWikiSL2SemanticsRejected(ValueError):
    """The supplied contract or source binding is malformed or wrong."""


class AnyonWikiSL2SemanticsOperationalUnavailable(RuntimeError):
    """Required repository or source bytes cannot currently be read."""


_EXPECTED_EVIDENCE = (
    (
        "fusion_ring_s_matrix_definition",
        "pages/Concepts/S-Matrix.md",
        2646,
        "3c39c4fe9eb21f1aeb2ac6dabf74cdebc8e4cd3f46c3e41277f5e6a507cf9707",
    ),
    (
        "blank_global_twist_factor_definition",
        "pages/Concepts/TwistFactors.md",
        61,
        "1aef81accaad43c7c9c8bdef0cca5b75e3121888c0e6eea0a71ab9762b3ef296",
    ),
    (
        "positive_twist_exponent_family_definition",
        "pages/FRPagesLists/FR_series_so_even_2.md",
        8947,
        "fdb15f7179e7c174052ecf3feb25768ec8498beca97c305aac928d2430abf775",
    ),
    (
        "root_object_order_definition",
        "pages/Concepts/RootObjects.md",
        1316,
        "4d9af87031e874e9154be5addd4a7a462864ed691528aa027c98d283e66ce114",
    ),
    (
        "page_s_and_h_rendering_generator",
        "code/Mathematica/GenerateRingPage.wl",
        16199,
        "ae814857e077576c4b974add4456916fd40e6f16c45aba4c8bf1c5ba488e7661",
    ),
    (
        "finite_precision_csv_generator",
        "code/Mathematica/GenerateFusionRingList.wl",
        2902,
        "089541a03be4c1fb3d207126acc31088424e6777b618add2e65e94fc0c1e0bfe",
    ),
)


def _reject(message: str) -> None:
    raise AnyonWikiSL2SemanticsRejected(message)


def _pairs_no_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            _reject(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _load_json(path: Path) -> dict[str, Any]:
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise AnyonWikiSL2SemanticsOperationalUnavailable(
            f"required contract file is unavailable: {path.name}"
        ) from exc
    try:
        value = json.loads(raw, object_pairs_hook=_pairs_no_duplicates)
    except AnyonWikiSL2SemanticsRejected:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        _reject(f"invalid exact JSON in {path.name}: {exc}")
    if type(value) is not dict:
        _reject(f"{path.name} is not a JSON object")
    return value


def validate_profile_document(document: dict[str, Any]) -> None:
    schema = _load_json(SCHEMA_PATH)
    try:
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.Draft202012Validator(schema).validate(document)
    except jsonschema.exceptions.SchemaError as exc:
        _reject(f"repository semantics schema is invalid: {exc.message}")
    except jsonschema.exceptions.ValidationError as exc:
        _reject(f"semantics profile violates schema: {exc.message}")

    observed_evidence = tuple(
        (
            row["role"],
            row["relative_path"],
            row["byte_count"],
            row["sha256"],
        )
        for row in document["source_evidence"]
    )
    if observed_evidence != _EXPECTED_EVIDENCE:
        _reject("source-evidence order or exact binding differs from the accepted decision")

    boundaries = document["authority_boundaries"]
    if not boundaries or any(type(value) is not bool or value for value in boundaries.values()):
        _reject("every candidate authority boundary must be present and false")


def load_profile() -> dict[str, Any]:
    document = _load_json(PROFILE_PATH)
    validate_profile_document(document)
    return document


def _bound_file_bytes(root: Path, binding: dict[str, Any]) -> bytes:
    relative = Path(binding["relative_path"])
    if relative.is_absolute() or ".." in relative.parts:
        _reject("bound path is not repository-relative and path-free")
    try:
        resolved_root = root.resolve(strict=True)
    except OSError as exc:
        raise AnyonWikiSL2SemanticsOperationalUnavailable(
            "configured root is unavailable"
        ) from exc
    direct = resolved_root / relative
    try:
        resolved = direct.resolve(strict=True)
    except FileNotFoundError as exc:
        raise AnyonWikiSL2SemanticsOperationalUnavailable(
            f"bound file is unavailable: {binding['relative_path']}"
        ) from exc
    except OSError as exc:
        raise AnyonWikiSL2SemanticsOperationalUnavailable(
            f"bound file cannot be resolved: {binding['relative_path']}"
        ) from exc
    if direct != resolved or resolved_root not in resolved.parents:
        _reject(f"bound file is symlinked or escapes its root: {binding['relative_path']}")
    try:
        raw = resolved.read_bytes()
    except OSError as exc:
        raise AnyonWikiSL2SemanticsOperationalUnavailable(
            f"bound file cannot be read: {binding['relative_path']}"
        ) from exc
    if len(raw) != binding["byte_count"]:
        _reject(f"bound file byte count differs: {binding['relative_path']}")
    if hashlib.sha256(raw).hexdigest() != binding["sha256"]:
        _reject(f"bound file digest differs: {binding['relative_path']}")
    return raw


def validate_repository_binding(
    document: dict[str, Any], repository_root: Path = REPOSITORY_ROOT
) -> None:
    validate_profile_document(document)
    _bound_file_bytes(repository_root, document["accepted_decision"])
    _bound_file_bytes(repository_root, document["scientific_equation_audit"])


def _source_head(source_root: Path) -> str:
    try:
        result = subprocess.run(
            ["git", "-C", str(source_root), "rev-parse", "HEAD"],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
    except OSError as exc:
        raise AnyonWikiSL2SemanticsOperationalUnavailable(
            "git is unavailable for source snapshot authentication"
        ) from exc
    if result.returncode != 0:
        raise AnyonWikiSL2SemanticsOperationalUnavailable(
            "configured AnyonWiki root is not an inspectable Git snapshot"
        )
    return result.stdout.strip()


def validate_source_binding(document: dict[str, Any], source_root: Path) -> None:
    validate_profile_document(document)
    if _source_head(source_root) != document["source_commit_oid"]:
        _reject("configured AnyonWiki source commit differs from the accepted snapshot")
    for binding in document["source_evidence"]:
        _bound_file_bytes(source_root, binding)


# scientific-ref: EGNO_modular_S_twist_projective_data@tensor_categories_2015_sections_8_13_8_17
