"""Content-bound adapter for exact, candidate-centered category equivalence.

The adapter compares one frozen candidate with one frozen reference.  It has
no catalogue-quotient, admission, ingest, or writer authority.  Scalar
``spec@v3`` pairs use the released complete character-lattice invariants;
matrix-valued close matches fail closed until general ``equivalence@v2`` is
released.  An authenticated exact N-only reference may be excluded by
exhaustive based-ring nonisomorphism; a possible same-ring match never gains
equivalence or distinctness from incomplete F/R data.
"""

import argparse
import hashlib
import json
import os
import subprocess
import tempfile

import jsonschema

import db_schema as DBS
import discovery_campaign as CAMPAIGN
from autotqft.backends import exact_runtime as RUNTIME
import theory_candidate as CANDIDATE


SCHEMA = "candidate-equivalence@v1"
KERNEL_SCHEMA = "candidate-equivalence-kernel@v1"
AUTHORITY = (
    "exact_candidate_centered_pair_disposition_only_"
    "no_global_quotient_no_admission_no_writer")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "candidate_equivalence_v1.schema.json")
DRIVER = os.path.join(
    _HERE, "jl", "candidate_equivalence_driver.jl")

_TERMINAL_OUTCOMES = {"EQUIVALENT", "DISTINCT"}
_OUTCOMES = _TERMINAL_OUTCOMES | {
    "INDETERMINATE", "UNSUPPORTED", "INPUT_INVALID"}
_EXTERNAL_VARIABLES = set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT)
_GUARDED_REPOSITORY_ROOTS = (
    "kb",
    "rings",
    "symmetry",
    "prototype/fixtures",
    "tasks",
)
_IMPLEMENTATION_FILES = (
    "prototype/candidate_equivalence.py",
    "prototype/schemas/candidate_equivalence_v1.schema.json",
    "prototype/db_schema.py",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/theory_candidate.py",
    "prototype/schemas/theory_candidate_v1.schema.json",
    "prototype/discovery_campaign.py",
    "prototype/theory_boundary_registry.json",
    "prototype/autotqft/backends/exact_runtime.py",
    "prototype/autotqft/evidence/exact_json.py",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/jl/candidate_equivalence_driver.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/ClosedScalar.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
    "prototype/jl/src/GaugeClasses.jl",
)
_JULIA_SNAPSHOT_FILES = (
    "prototype/jl/candidate_equivalence_driver.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/ClosedScalar.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
    "prototype/jl/src/GaugeClasses.jl",
)


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _record_id(body):
    digest = hashlib.sha256(
        b"autoTQFT\0candidate-equivalence@v1\0" +
        _canonical_bytes(body)).hexdigest()
    return "candidate-equivalence-sha256:" + digest


def _spec_binding(root, relative, label):
    path = CANDIDATE._payload_path(root, relative)
    raw = open(path, "rb").read()
    document = CANDIDATE._load_json_bytes(
        raw, label, allow_float=False)
    DBS.validate_spec_v3(document)
    return path, raw, document, {
        "file": relative,
        "byte_length": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "schema": document["schema"],
        "indexing": document["indexing"],
    }


def _new_output_path(root, relative, *, repo=REPO):
    if (
            not isinstance(relative, str) or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        raise ValueError(
            "candidate-equivalence output must be a safe relative path")
    root_real = os.path.realpath(root)
    direct = os.path.abspath(os.path.join(root_real, relative))
    parent = os.path.dirname(direct)
    if (
            os.path.commonpath([root_real, direct]) != root_real or
            not os.path.isdir(parent) or
            os.path.realpath(parent) != parent or
            os.path.lexists(direct)):
        raise ValueError(
            "candidate-equivalence output parent is unsafe or output exists")
    repo_real = os.path.realpath(repo)
    for guarded_relative in _GUARDED_REPOSITORY_ROOTS:
        guarded = os.path.realpath(os.path.join(
            repo_real, guarded_relative))
        try:
            inside = os.path.commonpath([guarded, direct]) == guarded
        except ValueError:
            inside = False
        if inside:
            raise ValueError(
                "candidate-equivalence evidence cannot enter guarded "
                "scientific state")
    return direct


def _load_schema():
    return json.load(open(SCHEMA_PATH, encoding="utf-8"))


def _implementation_snapshot():
    files = []
    raw_by_file = {}
    for relative in _IMPLEMENTATION_FILES:
        path = os.path.join(REPO, relative)
        raw = open(path, "rb").read()
        raw_by_file[relative] = raw
        files.append({
            "file": relative,
            "byte_length": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        })
    return {
        "kernel": "candidate-centered-scalar-character-lattice@v1",
        "fusion_equivalence_ruleset": "equivalence@v1",
        "braided_equivalence_ruleset": (
            "equivalence@v1-joint-fr-gauge@2"),
        "files": files,
    }, raw_by_file


def _scrubbed_environment(implementation_snapshot=None):
    environment = dict(os.environ)
    relative = "prototype/theory_boundary_registry.json"
    if implementation_snapshot is None:
        raw = open(os.path.join(REPO, relative), "rb").read()
    else:
        raw = implementation_snapshot[relative]
    registry = CANDIDATE._load_json_bytes(
        raw, "theory boundary registry", allow_float=False)
    theory_controls = {
        control
        for entry in registry["entries"]
        for control in entry["controls"]
    }
    for key in _EXTERNAL_VARIABLES | theory_controls:
        environment.pop(key, None)
    return environment


def _run_kernel(
        candidate_raw, reference_raw, profile, runtime_attestation, *,
        implementation_snapshot, environment=None,
        proved_parent_pair_raw=None):
    environment = (
        _scrubbed_environment(implementation_snapshot)
        if environment is None else
        dict(environment))
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        return {
            "schema": KERNEL_SCHEMA,
            "scope": (
                "one_frozen_candidate_one_frozen_reference_only_"
                "no_global_quotient"),
            "outcome": "INDETERMINATE",
            "categorical_profile": profile,
            "proof_kind": "RUNTIME_UNAVAILABLE",
            "detail": "the pinned Julia exact runtime is unavailable",
            "evidence": {},
        }
    if runtime_attestation is None:
        return {
            "schema": KERNEL_SCHEMA,
            "scope": (
                "one_frozen_candidate_one_frozen_reference_only_"
                "no_global_quotient"),
            "outcome": "INDETERMINATE",
            "categorical_profile": profile,
            "proof_kind": "RUNTIME_ATTESTATION_UNAVAILABLE",
            "detail": (
                "the scientific process has no runtime request to verify"),
            "evidence": {},
        }
    with tempfile.TemporaryDirectory(
            prefix="autotqft-candidate-equivalence-") as temporary:
        candidate_snapshot = os.path.join(temporary, "candidate.spec.json")
        reference_snapshot = os.path.join(temporary, "reference.spec.json")
        for path, raw in (
                (candidate_snapshot, candidate_raw),
                (reference_snapshot, reference_raw)):
            if not isinstance(raw, bytes):
                raise ValueError(
                    "candidate-equivalence kernel requires frozen raw bytes")
            with open(path, "xb") as handle:
                handle.write(raw)
        if set(_JULIA_SNAPSHOT_FILES) - set(implementation_snapshot):
            raise ValueError(
                "candidate-equivalence Julia implementation snapshot is "
                "incomplete")
        snapshot_root = os.path.join(temporary, "jl")
        for relative in _JULIA_SNAPSHOT_FILES:
            suffix = relative.removeprefix("prototype/jl/")
            target = os.path.join(snapshot_root, *suffix.split("/"))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "xb") as handle:
                handle.write(implementation_snapshot[relative])
        snapshot_driver = os.path.join(
            snapshot_root, "candidate_equivalence_driver.jl")
        output = os.path.join(temporary, "kernel.json")
        runtime_request = os.path.join(temporary, "runtime-attestation.json")
        with open(runtime_request, "wb") as handle:
            handle.write(_canonical_bytes(runtime_attestation))
        parent_pair = None
        if proved_parent_pair_raw is not None:
            if not isinstance(proved_parent_pair_raw, bytes):
                raise ValueError(
                    "proved-parent pair context requires frozen exact bytes")
            parent_pair = os.path.join(
                temporary, "proved-parent-pair.json")
            with open(parent_pair, "xb") as handle:
                handle.write(proved_parent_pair_raw)
        command = [
            julia,
            "--startup-file=no",
            "--history-file=no",
            "--project=" + project,
            snapshot_driver,
            candidate_snapshot,
            reference_snapshot,
            profile,
            runtime_request,
            output,
        ]
        if parent_pair is not None:
            command.append(parent_pair)
        try:
            subprocess.run(
                command,
                cwd=REPO,
                env=environment,
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=None,
            )
        except (OSError, subprocess.SubprocessError):
            return {
                "schema": KERNEL_SCHEMA,
                "scope": (
                    "one_frozen_candidate_one_frozen_reference_only_"
                    "no_global_quotient"),
                "outcome": "INDETERMINATE",
                "categorical_profile": profile,
                "proof_kind": "RUNTIME_FAILURE",
                "detail": "the exact candidate-equivalence process did not close",
                "evidence": {},
            }
        if not os.path.isfile(output):
            return {
                "schema": KERNEL_SCHEMA,
                "scope": (
                    "one_frozen_candidate_one_frozen_reference_only_"
                    "no_global_quotient"),
                "outcome": "INDETERMINATE",
                "categorical_profile": profile,
                "proof_kind": "MISSING_KERNEL_ARTIFACT",
                "detail": "the exact process emitted no result artifact",
                "evidence": {},
            }
        raw = open(output, "rb").read()
        return CANDIDATE._load_json_bytes(
            raw, "candidate-equivalence kernel result", allow_float=False)


def build_result(root, candidate_file, reference_file, categorical_profile):
    _candidate_path, candidate_raw, _candidate, candidate_binding = (
        _spec_binding(
            root, candidate_file, "candidate equivalence candidate"))
    _reference_path, reference_raw, _reference, reference_binding = (
        _spec_binding(
            root, reference_file, "candidate equivalence reference"))
    implementation, implementation_snapshot = _implementation_snapshot()
    environment = _scrubbed_environment(implementation_snapshot)
    try:
        runtime_attestation = RUNTIME.observe(
            environment,
            observation_context="candidate_equivalence_solver_process",
            operational_timeout_seconds=None,
            repo=REPO)
    except (OSError, subprocess.SubprocessError, ValueError):
        runtime_attestation = None
        kernel = {
            "schema": KERNEL_SCHEMA,
            "scope": (
                "one_frozen_candidate_one_frozen_reference_only_"
                "no_global_quotient"),
            "outcome": "INDETERMINATE",
            "categorical_profile": categorical_profile,
            "proof_kind": "RUNTIME_ATTESTATION_UNAVAILABLE",
            "detail": (
                "the exact runtime could not be content-bound; no terminal "
                "equivalence inference is available"),
            "evidence": {},
        }
    else:
        kernel = _run_kernel(
            candidate_raw, reference_raw, categorical_profile,
            runtime_attestation,
            implementation_snapshot=implementation_snapshot,
            environment=environment)
    body = {
        "authority": AUTHORITY,
        "categorical_profile": categorical_profile,
        "candidate": candidate_binding,
        "reference": reference_binding,
        "implementation": implementation,
        "kernel": kernel,
        "runtime_attestation": runtime_attestation,
        "semantic_limits": {
            "global_equivalence_quotient": "not_claimed",
            "failed_witness_search": "never_distinct",
            "matrix_close_match": "unresolved_until_released_equivalence_v2",
            "reference_n_only_nonisomorphic": (
                "exact_necessary_invariant_exclusion"),
            "reference_same_ring_incomplete": "indeterminate",
            "external_error_claim": "not_authorized",
        },
    }
    result = {
        "schema": SCHEMA,
        "equivalence_record_id": _record_id(body),
        "body": body,
    }
    _validate_result(result, root=root, replay_terminal=False)
    return result


def _validate_kernel(kernel, profile):
    if kernel.get("schema") != KERNEL_SCHEMA:
        raise ValueError("candidate-equivalence kernel schema is stale")
    if kernel.get("categorical_profile") != profile:
        raise ValueError("candidate-equivalence kernel profile is stale")
    outcome = kernel.get("outcome")
    if outcome not in _OUTCOMES:
        raise ValueError("candidate-equivalence kernel outcome is invalid")
    proof = kernel.get("proof_kind")
    if outcome == "EQUIVALENT" and proof != (
            "EXACT_COMPLETE_CHARACTER_LATTICE_ORBIT_MATCH"):
        raise ValueError("equivalence lacks the released exact orbit proof")
    if outcome == "DISTINCT" and proof not in {
            "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION",
            "EXACT_COMPLETE_CHARACTER_LATTICE_ORBIT_SEPARATION",
            }:
        raise ValueError("distinctness lacks a complete exact invariant proof")
    if outcome not in _TERMINAL_OUTCOMES and proof in {
            "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION",
            "EXACT_COMPLETE_CHARACTER_LATTICE_ORBIT_SEPARATION",
            "EXACT_COMPLETE_CHARACTER_LATTICE_ORBIT_MATCH",
            }:
        raise ValueError("nonterminal outcome carries a terminal proof kind")


def _validate_result(document, *, root, replay_terminal):
    CANDIDATE._reject_floats(document)
    jsonschema.validate(document, _load_schema())
    body = document["body"]
    if body["authority"] != AUTHORITY:
        raise ValueError("candidate-equivalence authority is stale")
    if document["equivalence_record_id"] != _record_id(body):
        raise ValueError("candidate-equivalence record identity is stale")
    # Fresh construction already checked and froze both inputs for its kernel.
    # Reopen them at the public read boundary, not twice in the same operation.
    frozen_spec_bytes = {}
    if replay_terminal:
        for key in ("candidate", "reference"):
            binding = body[key]
            _path, raw, _spec, expected = _spec_binding(
                root, binding["file"], key + " exact specification")
            if binding != expected:
                raise ValueError("%s exact-spec binding is stale" % key)
            frozen_spec_bytes[key] = raw
    profile = body["categorical_profile"]
    _validate_kernel(body["kernel"], profile)
    runtime_attestation = body["runtime_attestation"]
    if runtime_attestation is not None:
        RUNTIME.validate_recorded(
            runtime_attestation,
            required_keys=CAMPAIGN._RUNTIME_ATTESTATION,
            repo=REPO)
        if runtime_attestation["observation_context"] != (
                "candidate_equivalence_solver_process"):
            raise ValueError(
                "candidate-equivalence runtime context is stale")
    limits = body["semantic_limits"]
    if limits != {
            "global_equivalence_quotient": "not_claimed",
            "failed_witness_search": "never_distinct",
            "matrix_close_match": (
                "unresolved_until_released_equivalence_v2"),
            "reference_n_only_nonisomorphic": (
                "exact_necessary_invariant_exclusion"),
            "reference_same_ring_incomplete": "indeterminate",
            "external_error_claim": "not_authorized",
            }:
        raise ValueError("candidate-equivalence semantic limits are stale")
    if body["kernel"]["outcome"] in _TERMINAL_OUTCOMES:
        if runtime_attestation is None:
            raise ValueError(
                "terminal candidate equivalence lacks runtime attestation")
        if not replay_terminal:
            return True
        # Recorded implementation hashes are provenance, not a lock to today's
        # source. The current kernel must still reproduce the whole exact claim.
        _implementation, implementation_snapshot = _implementation_snapshot()
        environment = _scrubbed_environment(implementation_snapshot)
        fresh_attestation = RUNTIME.observe(
            environment,
            observation_context=(
                "candidate_equivalence_fresh_replay_process"),
            operational_timeout_seconds=None,
            repo=REPO)
        RUNTIME.validate_live(
            fresh_attestation,
            required_keys=CAMPAIGN._RUNTIME_ATTESTATION,
            repo=REPO)
        replayed = _run_kernel(
            frozen_spec_bytes["candidate"],
            frozen_spec_bytes["reference"], profile,
            fresh_attestation,
            implementation_snapshot=implementation_snapshot,
            environment=environment)
        _validate_kernel(replayed, profile)
        if replayed != body["kernel"]:
            raise ValueError(
                "terminal candidate equivalence did not replay exactly")
    return True


def validate_result(document, *, root):
    """Validate and freshly replay every terminal pairwise disposition.

    A schema-valid proof-kind string is never terminal evidence.  Exact
    ``EQUIVALENT`` and ``DISTINCT`` results must be reproduced from the two
    bound specification files in a fresh Julia process. Recorded source may
    differ from today's implementation; the mathematical replay may not.
    Runtime failure or unavailability cannot validate a forged terminal outcome.
    """
    return _validate_result(document, root=root, replay_terminal=True)


def terminal_outcome(document):
    return document["body"]["kernel"]["outcome"]


def main(argv=None):
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    compare_parser = subparsers.add_parser("compare")
    compare_parser.add_argument("--root", required=True)
    compare_parser.add_argument("--candidate", required=True)
    compare_parser.add_argument("--reference", required=True)
    compare_parser.add_argument(
        "--profile", required=True,
        choices=("fusion_category", "braided_fusion_category"))
    compare_parser.add_argument(
        "--out", required=True,
        help="new output path relative to --root")
    validate_parser = subparsers.add_parser("validate")
    validate_parser.add_argument("--root", required=True)
    validate_parser.add_argument("document")
    args = parser.parse_args(argv)

    if args.command == "compare":
        result = build_result(
            args.root, args.candidate, args.reference, args.profile)
        output = _new_output_path(args.root, args.out)
        with open(output, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2, sort_keys=True)
            handle.write("\n")
        return
    raw = open(args.document, "rb").read()
    document = CANDIDATE._load_json_bytes(
        raw, "candidate-equivalence artifact", allow_float=False)
    validate_result(document, root=args.root)


if __name__ == "__main__":
    main()
