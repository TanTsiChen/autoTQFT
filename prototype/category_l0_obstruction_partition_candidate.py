"""Authority-free cheap-obstruction partition of one complete L0 replay.

This candidate consumes the exact accepted-ring union of one completed
partial-canonical L0 replay.  It runs the existing necessary-condition checker
on every ring and retains a complete three-way partition:

* ``EXACT_NEGATIVE_CANDIDATE`` -- at least one exact necessary condition fails;
* ``UNDECIDED_BY_CHEAP_OBSTRUCTIONS`` -- every implemented condition passes;
* ``UNRESOLVED`` -- an implemented condition could not be decided exactly.

The first label is intentionally still a candidate boundary.  D-number rows
are rebound to the exact FP dimension and replayed by the same implementation,
not by an independent algebra system.  Nothing here may skip a solver or mint
an exhaustion, category, release, product, or writer claim.
"""

import argparse
import functools
import hashlib
import importlib.metadata
import os
from pathlib import Path
import platform
import re
import stat
import sys

import jsonschema
import canonical_identity as CI
import obstructions as OB
import spine_origin as ORIGIN


SCHEMA = "category-l0-obstruction-partition@v1-candidate"
ID_PREFIX = "category-l0-obstruction-partition-sha256-"
REPLAY_SCHEMA = "l0-partial-canonical-replay@v2-candidate"
REPLAY_RULESET = "enum-multfree@v2-candidate-partial-canonical-lex-pruning"
LEAF_ENCODING = "canonical-exact-json-lines@v1"
EXACT_NEGATIVE = "EXACT_NEGATIVE_CANDIDATE"
UNDECIDED = "UNDECIDED_BY_CHEAP_OBSTRUCTIONS"
UNRESOLVED = "UNRESOLVED"

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_obstruction_partition_v1_candidate.schema.json")
_SNAPSHOT = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
_PLAN_ID = re.compile(r"^L0PC2P-sha256-[0-9a-f]{64}$")
_FALSE_REPLAY_AUTHORITIES = {
    "scientific_authority": False,
    "exhaustion_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
}
_FALSE_AUTHORITIES = {
    **_FALSE_REPLAY_AUTHORITIES,
    "activation_authority": False,
    "exact_negative_authority": False,
    "solver_skip_authority": False,
}
_REPLAY_CHECKS = {
    "deterministic_plan_rebuilt": True,
    "prefix_cover_exact": True,
    "all_subtrees_completed": True,
    "all_subtrees_freshly_replayed": True,
    "all_counters_reproduced": True,
    "all_accepted_leaf_digests_reproduced": True,
    "all_accepted_rings_rung0_proved": True,
    "accepted_ring_union_disjoint": True,
    "partial_canonical_rule_replayed": True,
}
_SOURCE_PATHS = (
    "prototype/category_l0_obstruction_partition_candidate.py",
    "prototype/schemas/category_l0_obstruction_partition_v1_candidate.schema.json",
    "prototype/canonical_identity.py",
    "prototype/spine_origin.py",
    "prototype/obstructions.py",
    "prototype/verify_based_ring.py",
    "prototype/numberfield.py",
    "requirements.txt",
)
_REQUIREMENT_DISTRIBUTIONS = (
    "attrs",
    "jsonschema",
    "jsonschema-specifications",
    "mpmath",
    "numpy",
    "referencing",
    "rpds-py",
    "sympy",
    "typing_extensions",
)


class ObstructionPartitionIntegrityError(ValueError):
    """The input replay or derived partition is not exact and current."""


def _reject(message):
    raise ObstructionPartitionIntegrityError(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _is_integer(value, *, minimum=0):
    return (
        isinstance(value, int) and not isinstance(value, bool) and
        value >= minimum)


def _strict_keys(value, keys, label):
    if not isinstance(value, dict) or set(value) != set(keys):
        _reject(label + " has an invalid field set")


def _canonical_document(raw, label):
    if not isinstance(raw, bytes):
        _reject(label + " is not an exact byte string")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ObstructionPartitionIntegrityError(
            label + " is not strict exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document


def _leaf_digest(rings):
    return _sha256(b"\n".join(CI.canonical_bytes(ring) for ring in rings))


def _leaf_sort_key(leaf):
    return leaf["pair_count"], tuple(leaf["canonical_cellvec"])


def _validate_replay(replay, replay_raw):
    if _canonical_document(replay_raw, "L0 replay") != replay:
        _reject("L0 replay document differs from its exact bytes")
    _strict_keys(
        replay,
        {
            "schema", "plan_id", "plan_sha256", "code_snapshot",
            "enumerator_ruleset", "rank",
            "fusion_multiplicity_window_max", "replayed_subtrees",
            "accepted_ring_count", "accepted_ring_encoding",
            "accepted_ring_list_sha256", "checks",
            "candidate_replay_complete", "claim_grade", "authorities",
            "rings",
        },
        "L0 replay")
    rank = replay["rank"]
    rings = replay["rings"]
    if (
            replay["schema"] != REPLAY_SCHEMA or
            not isinstance(replay["plan_id"], str) or
            not _PLAN_ID.fullmatch(replay["plan_id"]) or
            not isinstance(replay["plan_sha256"], str) or
            not re.fullmatch(r"[0-9a-f]{64}", replay["plan_sha256"]) or
            not isinstance(replay["code_snapshot"], str) or
            not _SNAPSHOT.fullmatch(replay["code_snapshot"]) or
            replay["enumerator_ruleset"] != REPLAY_RULESET or
            not _is_integer(rank, minimum=1) or
            replay["fusion_multiplicity_window_max"] != 1 or
            not _is_integer(replay["replayed_subtrees"], minimum=1) or
            replay["accepted_ring_encoding"] != LEAF_ENCODING or
            replay["checks"] != _REPLAY_CHECKS or
            replay["candidate_replay_complete"] is not True or
            replay["claim_grade"] != "NONAUTHORITATIVE_CANDIDATE_REPLAY" or
            replay["authorities"] != _FALSE_REPLAY_AUTHORITIES or
            not isinstance(rings, list) or
            not _is_integer(replay["accepted_ring_count"]) or
            replay["accepted_ring_count"] != len(rings) or
            replay["accepted_ring_list_sha256"] != _leaf_digest(rings) or
            rings != sorted(rings, key=_leaf_sort_key)):
        _reject("L0 replay binding is inconsistent")
    specs = []
    seen = set()
    for leaf in rings:
        if leaf.get("rank") != rank:
            _reject("L0 replay mixes categorical ranks")
        spec = ORIGIN.based_ring_spec_from_l0_leaf(leaf)
        key = (leaf["pair_count"], tuple(leaf["canonical_cellvec"]))
        if key in seen:
            _reject("L0 replay repeats an accepted-ring canonical key")
        seen.add(key)
        specs.append(spec)
    return specs


def _binding(relative):
    path = _ROOT / relative
    raw = path.read_bytes()
    return {
        "path": relative,
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }


def _source_bindings():
    return [_binding(relative) for relative in _SOURCE_PATHS]


def _runtime_profile():
    return {
        "implementation": platform.python_implementation(),
        "python_version": platform.python_version(),
        "optimize": sys.flags.optimize,
        "dependency_versions": {
            distribution: importlib.metadata.version(distribution)
            for distribution in _REQUIREMENT_DISTRIBUTIONS
        },
    }


def _classify_spec(spec, target):
    result = OB.check(spec, target=target)
    outcome = result.get("outcome")
    if outcome not in {
            OB.OBSTRUCTED, OB.NO_CHEAP_OBSTRUCTION, OB.UNRESOLVED}:
        _reject("proved L0 ring produced a non-scientific obstruction outcome")
    conditions = result.get("conditions")
    if not isinstance(conditions, list):
        _reject("obstruction result has no exact condition list")
    required = [condition for condition in conditions
                if target != "fusion" or
                condition.get("name") != "commutative_fusion"]
    failed = [
        condition.get("name") for condition in required
        if isinstance(condition, dict) and condition.get("passed") is False
    ]
    if any(not isinstance(name, str) for name in failed):
        _reject("obstruction result has an unnamed failed condition")
    d_number_replayed = False
    for condition in conditions:
        if (
                isinstance(condition, dict) and
                condition.get("name") == "fpdim_is_d_number" and
                condition.get("passed") is False):
            fp_dimension = OB.frobenius_perron_global_dimension(spec)
            if (
                    fp_dimension is None or
                    condition.get("fpdim") != str(fp_dimension) or
                    OB.validate_d_number_certificate(
                        fp_dimension, condition.get("certificate")) is not False):
                _reject("d-number obstruction certificate did not replay")
            d_number_replayed = True
    if outcome == OB.OBSTRUCTED:
        failed or _reject("obstructed result has no failed condition")
        partition_class = EXACT_NEGATIVE
    elif outcome == OB.NO_CHEAP_OBSTRUCTION:
        if failed or any(
                condition.get("passed") is not True
                for condition in required):
            _reject("no-obstruction result has a non-passing condition")
        partition_class = UNDECIDED
    else:
        if failed or not any(
                condition.get("passed") is None
                for condition in required):
            _reject("unresolved result has an inconsistent condition set")
        partition_class = UNRESOLVED
    raw = CI.canonical_bytes(result)
    return {
        "partition_class": partition_class,
        "obstruction_outcome": outcome,
        "failed_conditions": failed,
        "d_number_certificate_replayed": d_number_replayed,
        "obstruction_result_json": raw.decode("utf-8"),
        "obstruction_result_byte_count": len(raw),
        "obstruction_result_sha256": _sha256(raw),
    }


def _body(replay, replay_raw, code_snapshot, target):
    if target not in OB.TARGETS:
        _reject("partition requires an explicit categorification target")
    specs = _validate_replay(replay, replay_raw)
    rows = []
    for ordinal, (leaf, spec) in enumerate(zip(replay["rings"], specs), 1):
        row = {
            "ring_ordinal": ordinal,
            "ring_sha256": _sha256(CI.canonical_bytes(leaf)),
            "spec_sha256": _sha256(CI.canonical_bytes(spec)),
            **_classify_spec(spec, target),
        }
        rows.append(row)
    totals = {
        "ring_count": len(rows),
        "exact_negative_candidate_count": sum(
            row["partition_class"] == EXACT_NEGATIVE for row in rows),
        "undecided_by_cheap_obstructions_count": sum(
            row["partition_class"] == UNDECIDED for row in rows),
        "unresolved_count": sum(
            row["partition_class"] == UNRESOLVED for row in rows),
        "d_number_certificate_replay_count": sum(
            row["d_number_certificate_replayed"] for row in rows),
    }
    return {
        "code_snapshot": code_snapshot,
        "target": target,
        "input_replay": {
            "schema": replay["schema"],
            "sha256": _sha256(replay_raw),
            "byte_count": len(replay_raw),
            "plan_id": replay["plan_id"],
            "plan_sha256": replay["plan_sha256"],
            "code_snapshot": replay["code_snapshot"],
            "rank": replay["rank"],
            "accepted_ring_count": replay["accepted_ring_count"],
            "accepted_ring_list_sha256":
                replay["accepted_ring_list_sha256"],
        },
        "source_bindings": _source_bindings(),
        "runtime_profile": _runtime_profile(),
        "rows": rows,
        "totals": totals,
        "checks": {
            "input_replay_exactly_reopened": True,
            "every_ring_replayed_as_exact_based_ring": True,
            "every_ring_classified_once": True,
            "complete_partition_accounting": True,
            "all_retained_obstruction_results_canonical": True,
            "all_failed_d_number_certificates_same_implementation_replayed":
                True,
        },
        "boundary": {
            "same_implementation_certificate_replay": True,
            "independent_implementation_replay": False,
            "solver_skip_qualified": False,
            "no_obstruction_is_positive_evidence": False,
            "complete_search_partition_claimed": False,
            "released_database_consumed": False,
        },
        "authorities": dict(_FALSE_AUTHORITIES),
    }


@functools.lru_cache(maxsize=1)
def _validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        raise ObstructionPartitionIntegrityError(
            "obstruction partition schema is unavailable or invalid") from exc
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def build_partition(replay, replay_raw, *, code_snapshot, target):
    if (
            not isinstance(code_snapshot, str) or
            not _SNAPSHOT.fullmatch(code_snapshot)):
        _reject("partition requires a full code snapshot digest")
    body = _body(replay, replay_raw, code_snapshot, target)
    digest = _sha256(CI.canonical_bytes(body))
    document = {
        "schema": SCHEMA,
        "partition_id": ID_PREFIX + digest,
        "body": body,
    }
    validate_partition(document, replay, replay_raw)
    return document


def validate_partition(document, replay, replay_raw):
    try:
        _validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise ObstructionPartitionIntegrityError(
            "obstruction partition fails its strict schema") from exc
    body = document["body"]
    digest = _sha256(CI.canonical_bytes(body))
    if document["partition_id"] != ID_PREFIX + digest:
        _reject("obstruction partition identity differs")
    rebuilt = {
        "schema": SCHEMA,
        "partition_id": ID_PREFIX + digest,
        "body": _body(replay, replay_raw, body["code_snapshot"], body["target"]),
    }
    rebuilt_digest = _sha256(CI.canonical_bytes(rebuilt["body"]))
    rebuilt["partition_id"] = ID_PREFIX + rebuilt_digest
    if CI.canonical_bytes(rebuilt) != CI.canonical_bytes(document):
        _reject("obstruction partition differs from exact current replay")
    return document


def _read_canonical_file(path, label):
    selected = Path(path).absolute()
    if selected.is_symlink():
        _reject(label + " is a symbolic link")
    try:
        info = selected.stat(follow_symlinks=False)
        raw = selected.read_bytes()
    except OSError as exc:
        raise ObstructionPartitionIntegrityError(label + " is unavailable") from exc
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        _reject(label + " is not one regular single-link file")
    return _canonical_document(raw, label), raw


def load_partition(path, replay_path):
    replay, replay_raw = _read_canonical_file(replay_path, "L0 replay")
    document, _raw = _read_canonical_file(path, "obstruction partition")
    return validate_partition(document, replay, replay_raw)


def write_partition(path, document):
    try:
        _validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise ObstructionPartitionIntegrityError(
            "refusing to write a malformed obstruction partition") from exc
    if document["partition_id"] != ID_PREFIX + _sha256(
            CI.canonical_bytes(document["body"])):
        _reject("refusing to write an unbound obstruction partition")
    selected = Path(path).absolute()
    parent = selected.parent
    if parent.is_symlink() or not parent.is_dir():
        _reject("partition output parent must be an existing real directory")
    raw = CI.canonical_bytes(document)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    flags |= getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(selected, flags, 0o600)
    except OSError as exc:
        raise ObstructionPartitionIntegrityError(
            "partition output could not be created exclusively") from exc
    try:
        offset = 0
        while offset < len(raw):
            written = os.write(descriptor, raw[offset:])
            if written <= 0:
                _reject("partition output write made no progress")
            offset += written
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    directory = os.open(parent, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--replay", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--code-snapshot", required=True)
    parser.add_argument("--target", choices=OB.TARGETS, required=True)
    args = parser.parse_args(argv)
    replay, replay_raw = _read_canonical_file(args.replay, "L0 replay")
    document = build_partition(
        replay, replay_raw, code_snapshot=args.code_snapshot, target=args.target)
    write_partition(args.output, document)
    load_partition(args.output, args.replay)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
