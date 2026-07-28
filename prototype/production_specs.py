"""Emit and validate the released-own-canon blind-product campaign intake.

The campaign is generated only from the committed, independently replayed
category-L0 canon. External database rows, tags, and paths are not inputs.
Every manifest binds the exact theory-boundary registry disposition, ruleset
registry, scientific windows, released ring-list digests, and specification
bytes.

The current repository has open theory boundaries. It may therefore emit an
explicit ``development_candidate`` for contract testing, but autonomous
authority fails closed until the blind-product boundary disposition is ready.

Usage:
  python3 production_specs.py emit <out_dir> \
      --authority development_candidate \
      [--categorical-rank-window-max 7]
  python3 production_specs.py validate <manifest> <spec_dir> \
      [--require-autonomous]
"""

import argparse
import hashlib
import json
import os

import category_l0_canon as L0_CANON
import db_schema as DBS
import theory_boundary_gate as BOUNDARY


CAMPAIGN_SCHEMA = "production-campaign@v2"
POLICY = (
    "scheduler-policy@v1: rank-asc, size-asc; operational stops are "
    "non-semantic and every resource residual remains open")
AUTHORITIES = ("development_candidate", "autonomous_blind_product")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)

EXTERNAL_SOURCE_ENVIRONMENT = frozenset({
    "AUTOTQFT_EXTERNAL_DB_ROOT",
    "ANYONWIKI_DIR",
    "GANNONHOEHN_DIR",
    "KAC_ARCHIVE",
    "KAC_BIN",
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
})

THREAD_ENVIRONMENT = {
    "JULIA_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1",
    "OMP_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "VECLIB_MAXIMUM_THREADS": "1",
    "BLIS_NUM_THREADS": "1",
    "NUMEXPR_NUM_THREADS": "1",
}

# This is the strict scalar-parent product profile available today. Open
# registry boundaries still prevent autonomous authority. As matrix and
# refinement capabilities land, this versioned manifest field must evolve
# before those new rules can launch.
SOLVER_ENVIRONMENT = {
    "AUTOTQFT_GLOBAL_F_COVERAGE": "1",
    "AUTOTQFT_GLOBAL_F_COMPLETENESS": "1",
    "AUTOTQFT_F_COVERAGE_ROUTE": "full_ideal_atlas",
    "AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS": "1",
    "AUTOTQFT_NOCAT_AUDIT": "0",
    "AUTOTQFT_PENTAGON_ENGINE": "singular",
    "AUTOTQFT_PENTAGON_PRESOLVE": "1",
    "AUTOTQFT_PRESOLVE_BUDGET": "0",
    "AUTOTQFT_PRESOLVE_MAX_POPS": "0",
    "AUTOTQFT_PRESOLVE_FALLBACK_MAX_POPS": "0",
    "AUTOTQFT_PRESOLVE_UNITS": "1",
    "AUTOTQFT_PRESOLVE_COMPONENTS": "0",
    "AUTOTQFT_PRESOLVE_STATS_ONLY": "0",
    "AUTOTQFT_C4_UNBOUNDED_FALLBACK": "1",
}


def _no_duplicate_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate JSON key in production campaign input")
        out[key] = value
    return out


def _load_json_file(path, label):
    try:
        text = open(path, "rb").read().decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("%s is not UTF-8" % label) from exc
    try:
        return json.loads(
            text,
            object_pairs_hook=_no_duplicate_object,
            parse_float=lambda _value: (
                (_ for _ in ()).throw(
                    ValueError(
                        "%s contains a floating-point JSON value" % label))),
            parse_constant=lambda _value: (
                (_ for _ in ()).throw(
                    ValueError("%s contains a non-finite JSON value" % label))),
        )
    except json.JSONDecodeError as exc:
        raise ValueError("%s is not valid JSON" % label) from exc


def _reject_floats(value):
    if isinstance(value, float):
        raise ValueError(
            "production campaign contains a floating-point value")
    if isinstance(value, list):
        for item in value:
            _reject_floats(item)
    elif isinstance(value, dict):
        for item in value.values():
            _reject_floats(item)


def _file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _spec_bytes(spec):
    return json.dumps(
        spec, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _ruleset_binding(repo):
    path = os.path.join(repo, "kb", "registry", "profiles.json")
    document = _load_json_file(path, "ruleset registry")
    current = document.get("current")
    if (not isinstance(current, str) or
            current not in document.get("rulesets", {})):
        raise ValueError("ruleset registry current key does not resolve")
    return {
        "registry_file": "kb/registry/profiles.json",
        "registry_file_sha256": _file_sha256(path),
        "ruleset": current,
    }


def _validate_rank_window(value):
    if (not isinstance(value, int) or isinstance(value, bool) or value < 1):
        raise ValueError(
            "categorical_rank_window_max must be a positive categorical rank")


def _build_specs(repo, categorical_rank_window_max):
    _validate_rank_window(categorical_rank_window_max)
    canon_manifest, canon_documents = L0_CANON.load_canon(repo)
    canon_rows = {
        row["categorical_rank"]: row
        for row in canon_manifest["rank_files"]
    }
    requested_ranks = set(range(1, categorical_rank_window_max + 1))
    if (
            not requested_ranks <= set(canon_documents) or
            not requested_ranks <= set(canon_rows)):
        raise ValueError(
            "requested categorical-rank window is outside the released "
            "own canon")
    rows = []
    specs = {}
    order = 0
    for rank in range(1, categorical_rank_window_max + 1):
        document = canon_documents[rank]
        canon_row = canon_rows[rank]
        records_source = document["replay"]["rings"]
        if (
                document["rank"] != rank or
                document["count"] != canon_row["count"] or
                document["count"] != len(records_source)):
            raise ValueError("rank-%d released own canon is malformed" % rank)
        canon_sha = canon_row["accepted_ring_list_sha256"]
        records = sorted(
            enumerate(records_source, 1),
            key=lambda item: (len(item[1]["N"]), item[0]))
        for canon_position, record in records:
            ring = "R%d_%03d" % (rank, canon_position)
            order += 1
            fusion_rows = [
                [str(left), str(right), str(output), int(multiplicity)]
                for left, right, output, multiplicity in record["N"]
            ]
            labels = sorted(
                {label for row in fusion_rows for label in row[:3]},
                key=int)
            spec = {
                "schema": DBS.SPEC_V3,
                "indexing": "scalar@v1",
                "ring": ring,
                "cat": "",
                "labels": labels,
                "unit": "1",
                "N": fusion_rows,
                "F": {},
                "R": {},
                "unrecognised": [],
                "multiplicity_free": all(row[3] <= 1 for row in fusion_rows),
            }
            DBS.validate_scalar_spec(spec)
            if (len(labels) != rank or
                    not spec["multiplicity_free"] or
                    any(row[3] != 1 for row in fusion_rows)):
                raise ValueError(
                    "%s is outside the multiplicity-free rank window" % ring)
            filename = "%04d_%s.json" % (order, ring)
            blob = _spec_bytes(spec)
            rows.append({
                "order": order,
                "ring": ring,
                "rank": rank,
                "n_rows": len(fusion_rows),
                "file": filename,
                "canon_list_sha256": canon_sha,
                "spec_sha256": hashlib.sha256(blob).hexdigest(),
            })
            specs[filename] = blob
    return rows, specs


def build_manifest(
        categorical_rank_window_max, authority, *, repo=REPO):
    if authority not in AUTHORITIES:
        raise ValueError("unsupported production campaign authority")
    rows, _specs = _build_specs(repo, categorical_rank_window_max)
    registry_path = os.path.join(
        repo, "prototype", "theory_boundary_registry.json")
    disposition = BOUNDARY.build_disposition(
        "blind_product_generation", registry_path)
    if authority == "autonomous_blind_product":
        BOUNDARY.validate_disposition(
            disposition, registry_path, require_ready=True)
    return {
        "schema": CAMPAIGN_SCHEMA,
        "authority": authority,
        "policy": POLICY,
        "scientific_window": {
            "categorical_rank_window_max": categorical_rank_window_max,
            "fusion_multiplicity_window_max": 1,
        },
        "ruleset": _ruleset_binding(repo),
        "theory_boundary_disposition": disposition,
        "solver_environment": dict(SOLVER_ENVIRONMENT),
        "thread_environment": dict(THREAD_ENVIRONMENT),
        "n_specs": len(rows),
        "rings": rows,
    }


def validate_campaign_manifest(
        manifest, *, repo=REPO, require_autonomous=False):
    _reject_floats(manifest)
    required = {
        "schema",
        "authority",
        "policy",
        "scientific_window",
        "ruleset",
        "theory_boundary_disposition",
        "solver_environment",
        "thread_environment",
        "n_specs",
        "rings",
    }
    if not isinstance(manifest, dict) or set(manifest) != required:
        raise ValueError("production campaign manifest shape is invalid")
    if manifest["schema"] != CAMPAIGN_SCHEMA:
        raise ValueError("unsupported production campaign schema")
    if manifest["authority"] not in AUTHORITIES:
        raise ValueError("unsupported production campaign authority")
    if manifest["policy"] != POLICY:
        raise ValueError("production scheduler policy is stale")
    if (not isinstance(manifest["scientific_window"], dict) or
            set(manifest["scientific_window"]) != {
                "categorical_rank_window_max",
                "fusion_multiplicity_window_max",
            } or
            manifest["scientific_window"][
                "fusion_multiplicity_window_max"] != 1):
        raise ValueError("production scientific window is malformed")
    rank_window = manifest["scientific_window"][
        "categorical_rank_window_max"]
    _validate_rank_window(rank_window)
    if manifest["ruleset"] != _ruleset_binding(repo):
        raise ValueError("production ruleset binding is stale or mutated")
    if manifest["solver_environment"] != SOLVER_ENVIRONMENT:
        raise ValueError("production solver environment is stale or mutated")
    if manifest["thread_environment"] != THREAD_ENVIRONMENT:
        raise ValueError("production thread environment is stale or mutated")

    registry_path = os.path.join(
        repo, "prototype", "theory_boundary_registry.json")
    disposition = manifest["theory_boundary_disposition"]
    BOUNDARY.validate_disposition(disposition, registry_path)
    if disposition["phase"] != "blind_product_generation":
        raise ValueError("production campaign binds the wrong boundary phase")
    if manifest["authority"] == "autonomous_blind_product":
        BOUNDARY.validate_disposition(
            disposition, registry_path, require_ready=True)
    if require_autonomous and (
            manifest["authority"] != "autonomous_blind_product"):
        raise ValueError(
            "development candidate has no autonomous product authority")

    expected_rows, _specs = _build_specs(repo, rank_window)
    if (manifest["rings"] != expected_rows or
            manifest["n_specs"] != len(expected_rows)):
        raise ValueError(
            "production campaign target set is incomplete, stale, or reordered")
    return manifest


def campaign_environment(
        manifest, base_environment, *, repo=REPO,
        require_autonomous=True):
    """Install the manifest environment after removing every ambient control."""
    validate_campaign_manifest(
        manifest, repo=repo, require_autonomous=require_autonomous)
    registry_path = os.path.join(
        repo, "prototype", "theory_boundary_registry.json")
    registry, _raw = BOUNDARY.load_registry(registry_path)
    audited_controls = {
        control
        for entry in registry["entries"]
        for control in entry["controls"]
    }
    environment = dict(base_environment)
    for key in (
            audited_controls |
            EXTERNAL_SOURCE_ENVIRONMENT |
            set(THREAD_ENVIRONMENT)):
        environment.pop(key, None)
    environment.update(manifest["solver_environment"])
    environment.update(manifest["thread_environment"])
    if any(key in environment for key in EXTERNAL_SOURCE_ENVIRONMENT):
        raise ValueError("production source firewall did not close")
    return environment


def validate_spec_directory(
        manifest, spec_directory, *, repo=REPO, require_autonomous=False):
    validate_campaign_manifest(
        manifest, repo=repo, require_autonomous=require_autonomous)
    rank_window = manifest["scientific_window"][
        "categorical_rank_window_max"]
    _rows, expected_specs = _build_specs(repo, rank_window)
    if not os.path.isdir(spec_directory):
        raise ValueError("production specification directory is absent")
    actual_json = {
        name for name in os.listdir(spec_directory)
        if name.endswith(".json") and name != "campaign_manifest.json"
    }
    if actual_json != set(expected_specs):
        raise ValueError(
            "production specification directory has missing or extra JSON")
    for filename, expected in expected_specs.items():
        path = os.path.join(spec_directory, filename)
        actual = open(path, "rb").read()
        if actual != expected:
            raise ValueError(
                "%s bytes differ from the frozen own-canon specification" %
                filename)
        spec = _load_json_file(path, "production specification")
        DBS.validate_scalar_spec(spec)
    return [
        os.path.join(spec_directory, row["file"])
        for row in manifest["rings"]
    ]


def emit(
        out_dir, categorical_rank_window_max, authority, *, repo=REPO):
    manifest = build_manifest(
        categorical_rank_window_max, authority, repo=repo)
    if os.path.exists(out_dir):
        if not os.path.isdir(out_dir):
            raise ValueError("production output path is not a directory")
        if os.listdir(out_dir):
            raise ValueError(
                "production output directory must be empty; stale files "
                "cannot share a campaign")
    else:
        os.makedirs(out_dir)
    _rows, specs = _build_specs(repo, categorical_rank_window_max)
    for filename, blob in specs.items():
        with open(os.path.join(out_dir, filename), "wb") as handle:
            handle.write(blob)
    with open(
            os.path.join(out_dir, "campaign_manifest.json"),
            "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=1, sort_keys=True)
        handle.write("\n")
    validate_spec_directory(
        manifest, out_dir, repo=repo,
        require_autonomous=authority == "autonomous_blind_product")
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="emit or validate the blind own-canon product campaign")
    sub = parser.add_subparsers(dest="command", required=True)
    emit_parser = sub.add_parser("emit")
    emit_parser.add_argument("out_dir")
    emit_parser.add_argument(
        "--categorical-rank-window-max", type=int, default=7)
    emit_parser.add_argument("--authority", choices=AUTHORITIES, required=True)
    validate_parser = sub.add_parser("validate")
    validate_parser.add_argument("manifest")
    validate_parser.add_argument("spec_dir")
    validate_parser.add_argument("--repo", default=REPO)
    validate_parser.add_argument("--require-autonomous", action="store_true")
    args = parser.parse_args(argv)

    if args.command == "emit":
        manifest = emit(
            args.out_dir,
            args.categorical_rank_window_max,
            args.authority)
        print(
            "production specs: %d rings; authority=%s; boundary_blockers=%d" %
            (
                manifest["n_specs"],
                manifest["authority"],
                len(manifest[
                    "theory_boundary_disposition"]["blockers"]),
            ))
        return 0
    manifest = _load_json_file(
        args.manifest, "production campaign manifest")
    paths = validate_spec_directory(
        manifest, args.spec_dir, repo=os.path.realpath(args.repo),
        require_autonomous=args.require_autonomous)
    for path in paths:
        print(os.path.abspath(path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
