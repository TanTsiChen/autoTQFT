#!/usr/bin/env python3
"""Isolated child for the exact ``1508504`` rank-three persisted validator.

The parent starts this file with the historical repository root and candidate
result path.  Before importing any project module, the child removes its own
current-prototype directory from ``sys.path`` and prepends the historical
prototype directory.  A successful child prints exactly one canonical,
zero-authority replay receipt.  It never constructs a candidate batch or runs
any three-database fibre.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys


LEGACY_COMMIT = "1508504339bb44e4e4e0319eb43a4f08b4f6ca00"
RECEIPT_SCHEMA = "bounded-rank3-1508504-historical-replay-receipt@v1-candidate"
RECEIPT_AUTHORITY = (
    "historical_rank3_persisted_validation_observation_only_no_standalone_"
    "candidate_action_comparison_or_higher_authority")


def _canonical_bytes(value) -> bytes:
    return json.dumps(
        value, ensure_ascii=True, allow_nan=False, sort_keys=True,
        separators=(",", ":")).encode("ascii")


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _reference(artifact_id, artifact_schema, raw):
    return {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": artifact_id,
        "artifact_schema": artifact_schema,
        "media_type": "application/json",
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }


def _receipt_id(body) -> str:
    return "bounded-rank3-1508504-replay-sha256-" + _sha256(
        b"autoTQFT\0bounded-rank3-1508504-replay@v1\0" +
        _canonical_bytes(body))


def _runtime_receipt():
    launcher = os.path.abspath(sys.executable)
    runtime = os.path.realpath(launcher)
    venv_config = os.path.join(
        os.path.dirname(os.path.dirname(launcher)), "pyvenv.cfg")
    try:
        with open(runtime, "rb") as handle:
            executable_raw = handle.read()
        if os.path.islink(launcher):
            launcher_kind = "symbolic-link"
            launcher_control_raw = os.readlink(launcher).encode("utf-8")
        else:
            launcher_kind = "regular-file"
            with open(launcher, "rb") as handle:
                launcher_control_raw = handle.read()
        with open(venv_config, "rb") as handle:
            pyvenv_raw = handle.read()
    except OSError as exc:
        raise RuntimeError("historical child runtime is unavailable") from exc
    core = {
        "implementation": sys.implementation.name,
        "cache_tag": sys.implementation.cache_tag,
        "version": list(sys.version_info[:5]),
        "executable_sha256": _sha256(executable_raw),
        "launcher_kind": launcher_kind,
        "launcher_control_byte_count": len(launcher_control_raw),
        "launcher_control_sha256": _sha256(launcher_control_raw),
        "pyvenv_cfg_byte_count": len(pyvenv_raw),
        "pyvenv_cfg_sha256": _sha256(pyvenv_raw),
    }
    if (
            core["implementation"] != "cpython" or
            sys.version_info[:2] != (3, 12) or
            sys.flags.optimize != 0 or
            sys.flags.isolated != 1 or
            not sys.dont_write_bytecode or
            not os.path.isfile(venv_config) or os.path.islink(venv_config)):
        raise RuntimeError("historical child runtime flags changed")
    return {
        **core,
        "runtime_fingerprint_sha256": _sha256(_canonical_bytes(core)),
        "isolated_mode": True,
        "bytecode_writes_disabled": True,
    }


def _within(base, candidate):
    try:
        return os.path.commonpath([base, candidate]) == base
    except ValueError:
        return False


def _require_import_provenance(legacy_repo, legacy_prototype,
                               current_prototype):
    for name, module in tuple(sys.modules.items()):
        value = getattr(module, "__file__", None)
        if not value or name == "__main__":
            continue
        path = os.path.realpath(value)
        if _within(current_prototype, path):
            raise RuntimeError(
                "historical child imported a current-checkout module")
        if _within(legacy_repo, path) and (
                not _within(legacy_prototype, path) or
                not path.endswith(".py") or os.path.islink(value) or
                not os.path.isfile(path)):
            raise RuntimeError(
                "historical child imported an unbound repository module")


def _emit(value) -> None:
    sys.stdout.buffer.write(_canonical_bytes(value))
    sys.stdout.buffer.flush()


def main(argv=None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if len(arguments) != 2:
        raise SystemExit("usage: historical-child <legacy-repo> <result>")
    legacy_repo = os.path.realpath(arguments[0])
    result_path = os.path.realpath(arguments[1])
    legacy_prototype = os.path.join(legacy_repo, "prototype")
    current_prototype = os.path.dirname(os.path.realpath(__file__))
    disabled_cache = os.path.join(
        legacy_repo, ".historical-replay-disabled-pycache")
    if os.path.lexists(disabled_cache):
        raise RuntimeError("historical child cache sentinel already exists")
    sys.pycache_prefix = disabled_cache
    sys.path[:] = [
        legacy_prototype,
        *[entry for entry in sys.path
          if os.path.realpath(entry or os.curdir) != current_prototype],
    ]

    # This import must resolve entirely from the exact historical checkout.
    import causal_discovery_bounded_rank3_runner as rank3  # noqa: PLC0415

    if (
            os.path.realpath(rank3.REPO) != legacy_repo or
            os.path.realpath(rank3.__file__) != os.path.join(
                legacy_prototype,
                "causal_discovery_bounded_rank3_runner.py")):
        raise RuntimeError("historical rank-three module resolved elsewhere")

    rank3._require_production_callpoints()
    document, result_raw = rank3._load_exact(
        result_path, "historical bounded rank-three result")
    validity_path = os.path.join(
        os.path.dirname(result_path), rank3.VALIDITY_FILE)
    validity, validity_raw = rank3._load_exact(
        validity_path, "historical bounded rank-three validity freeze")

    counts = {
        "persisted_validator_execution_count": 1,
        "full_archive_reopen_count": 1,
        "python_identity_validation_replay_count": 0,
        "candidate_c4_execution_count": 0,
        "candidate_c5_execution_count": 0,
        "candidate_julia_sp2_execution_count": 0,
        "complete_n_fibre_execution_count": 0,
    }
    original_identity_join = rank3._PRODUCTION_IDENTITY_JOIN

    def counted_identity_join(*args, **kwargs):
        counts["python_identity_validation_replay_count"] += 1
        return original_identity_join(*args, **kwargs)

    def forbidden_search(*_args, **_kwargs):
        counts["candidate_c4_execution_count"] += 1
        counts["candidate_c5_execution_count"] += 1
        raise RuntimeError("historical persisted replay entered search")

    def forbidden_sp2(*_args, **_kwargs):
        counts["candidate_julia_sp2_execution_count"] += 1
        raise RuntimeError("historical persisted replay entered Julia SP2")

    # The exact public closure is checked before these verdict-inert monitors
    # are installed.  Each monitor either delegates to the frozen exact join or
    # poisons a route forbidden to persisted validation.
    rank3._PRODUCTION_IDENTITY_JOIN = counted_identity_join
    rank3._PRODUCTION_SEARCH_PHASE = forbidden_search
    rank3._PRODUCTION_IDENTITY_PHASE = forbidden_sp2
    rank3._PRODUCTION_EXECUTE_IDENTITY_BATCH_PHASE = forbidden_sp2
    rank3.validate_result(
        document, result_root=os.path.dirname(result_path), repo=legacy_repo)
    _require_import_provenance(
        legacy_repo, legacy_prototype, current_prototype)

    occurrence_count = len(document["body"]["identity_occurrences"])
    if (
            occurrence_count != 31 or
            counts["python_identity_validation_replay_count"] !=
                occurrence_count or
            any(counts[key] != 0 for key in (
                "candidate_c4_execution_count",
                "candidate_c5_execution_count",
                "candidate_julia_sp2_execution_count",
                "complete_n_fibre_execution_count"))):
        raise RuntimeError("historical replay execution topology changed")

    projection = rank3.scientific_projection(document, validity)
    projection_raw = rank3._canonical_bytes(projection)
    body = {
        "authority": RECEIPT_AUTHORITY,
        "legacy_commit": LEGACY_COMMIT,
        "result": _reference(
            document["result_id"], document["schema"], result_raw),
        "validity": _reference(
            validity["validity_freeze_id"], validity["schema"], validity_raw),
        "historical_implementation": document["body"]["implementation"],
        "historical_scientific_projection": {
            "byte_count": len(projection_raw),
            "sha256": _sha256(projection_raw),
        },
        "historical_replay_runtime": _runtime_receipt(),
        "identity_occurrence_count": occurrence_count,
        "identity_occurrence_order_preserved": True,
        "execution_topology": counts,
        "serialized_scientific_authority": False,
        "candidate_batch_authority": False,
        "three_database_action_authority": False,
        "exact_positive_authority": False,
        "category_equivalence_authority": False,
        "three_database_unmatched_authority": False,
        "novelty_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    _emit({
        "schema": RECEIPT_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "receipt_id": _receipt_id(body),
        "body": body,
    })
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
