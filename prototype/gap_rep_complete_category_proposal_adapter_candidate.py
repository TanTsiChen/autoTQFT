#!/usr/bin/env python3
"""Bridge replayed GAP ``Rep(G)`` data to complete untrusted N/F/R proposals.

GAP supplies a portable character/fusion proposal for three fixed explicit
groups.  The existing Julia constructors independently materialize complete
representation-category coordinates in deterministic Clebsch--Gordan gauges.
This adapter joins the two only after a complete full-N comparison.  It does
not treat GAP as a category verifier, does not call a Groebner backend, and
does not grant validity, equivalence, identity, or lifecycle authority.

The adapter deliberately reuses ``theory-candidate@v1`` for its output rather
than defining another candidate intake or persistence framework.  A caller
may archive the returned observation through an existing claim-specific
owner; reopening requires the same GAP trial, plan, and complete spec bytes.
"""

from __future__ import annotations

import copy
import hashlib
import os
from pathlib import Path
import stat
import subprocess

import jsonschema

import canonical_identity as CI
import db_schema as DBS
import discovery_campaign as CAMPAIGN
import gap_rep_character_fusion_trial_candidate as GAP_TRIAL
import theory_candidate as CANDIDATE


PLAN_SCHEMA = "gap-rep-complete-category-proposal-plan@v1-candidate"
PLAN_ID_PREFIX = "gap-rep-complete-category-proposal-plan-sha256-"
OBSERVATION_SCHEMA = (
    "gap-rep-complete-category-proposal-observation@v1-candidate")
OBSERVATION_ID_PREFIX = (
    "gap-rep-complete-category-proposal-observation-sha256-")
AUTHORITY = (
    "gap_character_fusion_to_deterministic_complete_nfr_proposal_no_verdict")
PRODUCER_RULESET = "gap-rep-to-exact-cg-complete-proposal@v1"

_HERE = Path(__file__).resolve().parent
_REPO = _HERE.parent
_SOURCE_PATHS = (
    "prototype/gap_rep_complete_category_proposal_adapter_candidate.py",
    "prototype/gap_rep_character_fusion_trial_candidate.py",
    "prototype/theory_candidate.py",
    "prototype/discovery_claims.py",
    "prototype/db_schema.py",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/schemas/theory_candidate_v1.schema.json",
    "prototype/jl/finite_group_scalar_rep_category_generate.jl",
    "prototype/jl/finite_group_matrix_rep_category_generate.jl",
    "prototype/jl/src/FiniteGroupScalarRepCategory.jl",
    "prototype/jl/src/Solve.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "requirements.txt",
)

_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "gap_backend_authority": False,
    "category_validity_authority": False,
    "category_existence_authority": False,
    "category_equivalence_authority": False,
    "category_identity_authority": False,
    "solution_family_exhaustion_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
}

_ROUTES = {
    "rep_s3": {
        "category_family": "Rep(S3)",
        "driver": "prototype/jl/finite_group_scalar_rep_category_generate.jl",
        "driver_schema": (
            "finite-group-scalar-rep-category-generation@v1-candidate"),
        "presentation_profile": "scalar@v1",
        "labels": ["1", "e", "r1"],
        "unit": "1",
        "reference_to_constructor_labels": {
            "A": "1", "B": "e", "C": "r1",
        },
        "expected_maximum_fusion_multiplicity": 1,
        "category_name_suffix": "deterministic-CG-gauge",
    },
    "rep_d11_order_22": {
        "category_family": "Rep(D11-order22)",
        "driver": "prototype/jl/finite_group_scalar_rep_category_generate.jl",
        "driver_schema": (
            "finite-group-scalar-rep-category-generation@v1-candidate"),
        "presentation_profile": "scalar@v1",
        "labels": ["1", "e", "r1", "r2", "r3", "r4", "r5"],
        "unit": "1",
        "reference_to_constructor_labels": {
            "A": "1", "B": "e", "V1": "r1", "V2": "r2",
            "V3": "r3", "V4": "r4", "V5": "r5",
        },
        "expected_maximum_fusion_multiplicity": 1,
        "category_name_suffix": "deterministic-CG-gauge",
    },
    "rep_a4": {
        "category_family": "Rep(A4)",
        "driver": "prototype/jl/finite_group_matrix_rep_category_generate.jl",
        "driver_schema": (
            "finite-group-matrix-rep-category-generation@v1-candidate"),
        "presentation_profile": "multiplicity@v2",
        "labels": ["1", "1p", "1pp", "3"],
        "unit": "1",
        "reference_to_constructor_labels": {
            "1": "1", "1p": "1p", "1pp": "1pp", "3": "3",
        },
        "expected_maximum_fusion_multiplicity": 2,
        "category_name_suffix": "independent-exact-CG-gauge",
    },
}


class GapRepCompleteCategoryProposalRejected(ValueError):
    """A GAP bridge, constructor proposal, or portable reopen changed."""


class GapRepCompleteCategoryProposalOperationalError(RuntimeError):
    """The configured exact constructor process could not return normally."""


def _reject(message):
    raise GapRepCompleteCategoryProposalRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))


def _source_binding(relative):
    raw = (_REPO / relative).read_bytes()
    return {
        "path": relative,
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }


def _implementation_reference():
    bindings = [_source_binding(relative) for relative in _SOURCE_PATHS]
    return {
        "implementation_id": (
            "gap-rep-complete-category-proposal-implementation-sha256-" +
            _sha256(CI.canonical_bytes(bindings))),
        "source_bindings": bindings,
        "complete_transitive_source_closure_claimed": False,
    }


def _selected_isomorphism(replay_group):
    comparison = replay_group["proved_predicates"][
        "fixed_control_full_n_isomorphism"]
    witnesses = comparison[
        "complete_gap_index_to_repo_label_isomorphisms"]
    if (
            comparison["outcome"] != "PROVED_COMPLETE_FINITE_SET" or
            comparison["category_equivalence"] is not False or
            comparison["isomorphism_count"] != len(witnesses) or
            not witnesses):
        _reject("GAP full-N isomorphism replay is unavailable")
    return min(witnesses, key=CI.canonical_bytes), len(witnesses)


def _member(group, replay_group):
    identifier = group["identifier"]
    route = _ROUTES[identifier]
    selected, witness_count = _selected_isomorphism(replay_group)
    reference_to_constructor = route["reference_to_constructor_labels"]
    try:
        gap_to_constructor = {
            gap_index: reference_to_constructor[label]
            for gap_index, label in selected.items()
        }
    except KeyError as exc:
        raise GapRepCompleteCategoryProposalRejected(
            "GAP full-N witness left the constructor label universe") from exc
    rank = group["rank"]
    if (
            set(gap_to_constructor) !=
                {str(index) for index in range(1, rank + 1)} or
            set(gap_to_constructor.values()) != set(route["labels"])):
        _reject("GAP-to-constructor full-N witness is not a bijection")

    dense = {}
    for left in range(rank):
        for right in range(rank):
            for target in range(rank):
                dense[(
                    gap_to_constructor[str(left + 1)],
                    gap_to_constructor[str(right + 1)],
                    gap_to_constructor[str(target + 1)],
                )] = group["fusion_coefficients"][left][right][target]
    labels = route["labels"]
    if set(dense) != {
            (left, right, target)
            for left in labels for right in labels for target in labels}:
        _reject("GAP-to-constructor full-N bridge is incomplete")
    rows = [
        [left, right, target, dense[(left, right, target)]]
        for left in labels for right in labels for target in labels
        if dense[(left, right, target)]
    ]
    maximum = max(row[3] for row in rows)
    if maximum != route["expected_maximum_fusion_multiplicity"]:
        _reject("GAP-to-constructor fusion multiplicity changed")
    return {
        "group_identifier": identifier,
        "mathematical_object": group["mathematical_object"],
        "explicit_group_construction": _copy_exact(group["construction"]),
        "group_order": group["order"],
        "category_family": route["category_family"],
        "constructor_driver": route["driver"],
        "constructor_output_schema": route["driver_schema"],
        "presentation_profile": route["presentation_profile"],
        "labels": list(labels),
        "unit": route["unit"],
        "selected_gap_index_to_constructor_label": gap_to_constructor,
        "full_n_isomorphism_witness_count": witness_count,
        "selected_witness_rule": (
            "lexicographically-smallest-canonical-complete-full-n-"
            "isomorphism"),
        "complete_nonzero_N": rows,
        "nonzero_N_row_count": len(rows),
        "complete_N_sha256": _sha256(CI.canonical_bytes(rows)),
        "maximum_fusion_multiplicity": maximum,
        "complete_gap_character_and_full_N_replayed": True,
        "complete_N_bridge_to_constructor_labels": True,
        "constructor_materialization_started": False,
        "F_coordinates_present": False,
        "R_coordinates_present": False,
        "general_category_verifier_executed": False,
    }


def _body(trial_document):
    validation = GAP_TRIAL.validate_trial(trial_document)
    groups = {
        group["identifier"]: group
        for group in trial_document["gap_export"]["groups"]
    }
    replay_groups = trial_document["independent_replay"]["groups"]
    if set(groups) != set(_ROUTES) or set(replay_groups) != set(_ROUTES):
        _reject("GAP proposal route set changed")
    members = [
        _member(groups[identifier], replay_groups[identifier])
        for identifier in _ROUTES
    ]
    return {
        "authority": AUTHORITY,
        "implementation": _implementation_reference(),
        "gap_trial": {
            "schema": trial_document["schema"],
            "profile": trial_document["profile"],
            "document_sha256": validation["document_sha256"],
            "observed_gap_version": validation["observed_gap_version"],
            "executable_source_binding": False,
        },
        "members": members,
        "member_count": len(members),
        "complete_gap_character_and_full_N_member_count": len(members),
        "complete_NFR_materialized_member_count": 0,
        "general_category_verifier_execution_count": 0,
        "external_database_consumed": False,
        "gap_singular_interface_invoked": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def build_plan(trial_document):
    """Build the fixed portable GAP-to-constructor plan without Julia work."""
    body = _body(trial_document)
    document = {
        "schema": PLAN_SCHEMA,
        "plan_id": PLAN_ID_PREFIX + _sha256(CI.canonical_bytes(body)),
        "body": body,
    }
    return validate_plan(document, trial_document)


def validate_plan(document, trial_document):
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", "plan_id", "body"} or
            document.get("schema") != PLAN_SCHEMA or
            document.get("plan_id") !=
                PLAN_ID_PREFIX + _sha256(CI.canonical_bytes(
                    document.get("body")))):
        _reject("GAP complete-category proposal plan changed shape or identity")
    expected_body = _body(trial_document)
    expected = {
        "schema": PLAN_SCHEMA,
        "plan_id": PLAN_ID_PREFIX + _sha256(
            CI.canonical_bytes(expected_body)),
        "body": expected_body,
    }
    if CI.canonical_bytes(document) != CI.canonical_bytes(expected):
        _reject("GAP complete-category proposal plan changed inputs")
    return document


def _plan_member(plan, identifier):
    matches = [
        member for member in plan["body"]["members"]
        if member["group_identifier"] == identifier
    ]
    if len(matches) != 1:
        _reject("GAP proposal plan member selection is not unique")
    return matches[0]


def _new_output_path(root_directory, relative):
    supplied_root = Path(root_directory).absolute()
    if supplied_root.is_symlink() or not supplied_root.is_dir():
        _reject("GAP proposal output root is absent or a symlink")
    # macOS commonly presents /var through the system /private/var alias.
    # Resolve that enclosing alias once, then continue to reject any symlink
    # introduced inside the caller-owned output root.
    root = supplied_root.resolve()
    if (
            not isinstance(relative, str) or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        _reject("GAP proposal output path is not a safe relative path")
    direct = root.joinpath(*relative.split("/"))
    parent = direct.parent
    if (
            parent.is_symlink() or not parent.is_dir() or
            parent.resolve() != parent.absolute() or
            os.path.commonpath([os.fspath(root.resolve()),
                                os.fspath(parent.resolve())]) !=
                os.fspath(root.resolve()) or
            os.path.lexists(direct)):
        _reject("GAP proposal output leaf is not one fresh local file")
    return root, direct


def _scrubbed_environment(environment):
    clean = dict(os.environ if environment is None else environment)
    for name in set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | {"KB_DIR"}:
        clean.pop(name, None)
    clean.pop("PYTHONPATH", None)
    clean["PYTHONNOUSERSITE"] = "1"
    clean["PYTHONDONTWRITEBYTECODE"] = "1"
    return clean


def _constructor_command(member, output, environment):
    julia = str(environment.get("JULIA_BIN", "")).strip()
    if not julia or not os.path.isfile(julia) or not os.access(julia, os.X_OK):
        raise GapRepCompleteCategoryProposalOperationalError(
            "JULIA_BIN does not name the configured exact Julia executable")
    project = _REPO / "prototype" / "jl"
    driver = _REPO / member["constructor_driver"]
    if not project.is_dir() or not driver.is_file():
        raise GapRepCompleteCategoryProposalOperationalError(
            "the exact finite-group constructor source is unavailable")
    return [
        julia,
        "--startup-file=no",
        "--history-file=no",
        "--project=" + os.fspath(project),
        os.fspath(driver),
        member["category_family"],
        os.fspath(output),
    ]


def _read_spec(root, relative, member):
    try:
        path = Path(CANDIDATE._payload_path(os.fspath(root), relative))
        metadata = path.lstat()
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_nlink != 1:
            _reject("GAP proposal spec is not one regular file")
        raw = path.read_bytes()
        spec = CI.loads_exact_json(raw.decode("utf-8"))
        if CI.canonical_bytes(spec) != raw:
            _reject("GAP proposal spec is not canonical exact JSON")
        DBS.validate_spec_v3(spec)
    except GapRepCompleteCategoryProposalRejected:
        raise
    except (
            OSError, TypeError, UnicodeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise GapRepCompleteCategoryProposalRejected(
            "GAP proposal spec could not be reopened") from exc

    expected_dense = {
        (left, right, target): multiplicity
        for left, right, target, multiplicity in member["complete_nonzero_N"]
    }
    observed_dense = {}
    for left, right, target, multiplicity in spec["N"]:
        key = (left, right, target)
        if key in observed_dense:
            _reject("GAP proposal constructor duplicated an N row")
        observed_dense[key] = multiplicity
    route = _ROUTES[member["group_identifier"]]
    expected_category = (
        member["category_family"] + "-" + route["category_name_suffix"])
    maximum = max(observed_dense.values())
    if (
            spec["schema"] != DBS.SPEC_V3 or
            spec["indexing"] != member["presentation_profile"] or
            spec["labels"] != member["labels"] or
            spec["unit"] != member["unit"] or
            spec["ring"] != member["category_family"] + "-fusion-ring" or
            spec["cat"] != expected_category or
            spec["unrecognised"] != [] or
            observed_dense != expected_dense or
            maximum != member["maximum_fusion_multiplicity"] or
            (spec["multiplicity_free"] is not
                (member["presentation_profile"] == "scalar@v1")) or
            not spec["F"] or not spec["R"]):
        _reject("GAP proposal constructor did not preserve the complete plan")
    return spec, raw


def _coordinate_count(spec, field):
    # Both spec@v3 profiles serialize one exact scalar coordinate per key.
    # multiplicity@v2 carries channel indices in that key; its value is not a
    # matrix block whose mapping members should be counted recursively.
    return len(spec[field])


def _canonical_nonzero_n_rows(spec, labels):
    dense = {
        (left, right, target): multiplicity
        for left, right, target, multiplicity in spec["N"]
    }
    return [
        [left, right, target, dense[(left, right, target)]]
        for left in labels for right in labels for target in labels
        if (left, right, target) in dense
    ]


def _expected_constructor_metadata(member, spec, raw):
    metadata = {
        "schema": member["constructor_output_schema"],
        "category_family": member["category_family"],
        "fusion_nonzero_row_count": len(spec["N"]),
        "F_coordinate_count": _coordinate_count(spec, "F"),
        "R_coordinate_count": _coordinate_count(spec, "R"),
        "spec_byte_count": len(raw),
        "spec_sha256": _sha256(raw),
        "complete_explicit_irrep_construction": True,
        "complete_CG_channel_construction": True,
        "general_category_verifier_executed": False,
        "scientific_authority": False,
        "execution_authority": False,
        "category_identity_authority": False,
        "general_solver_skip_authority": False,
        "novelty_authority": False,
        "release_authority": False,
        "standalone_authority": False,
    }
    if member["presentation_profile"] == "multiplicity@v2":
        metadata["maximum_fusion_multiplicity"] = member[
            "maximum_fusion_multiplicity"]
    return metadata


def _candidate_envelope(root, relative, member):
    return CANDIDATE.build_envelope(
        os.fspath(root), relative,
        "claimed_exact_presentation", "application/json", DBS.SPEC_V3,
        "symmetry_coordinate", "deterministic_constructor",
        PRODUCER_RULESET, member["presentation_profile"],
        "braided_fusion_category", ["object_existence"])


def _observation_body(plan, member, relative, spec, raw, metadata, envelope):
    return {
        "authority": AUTHORITY,
        "plan_id": plan["plan_id"],
        "gap_trial_document_sha256": plan["body"]["gap_trial"][
            "document_sha256"],
        "group_identifier": member["group_identifier"],
        "category_family": member["category_family"],
        "selected_gap_index_to_constructor_label": _copy_exact(
            member["selected_gap_index_to_constructor_label"]),
        "complete_N_bridge": {
            "planned_nonzero_N_row_count": member["nonzero_N_row_count"],
            "planned_complete_N_sha256": member["complete_N_sha256"],
            "constructor_nonzero_N_row_count": len(spec["N"]),
            "constructor_complete_N_sha256": _sha256(CI.canonical_bytes(
                _canonical_nonzero_n_rows(spec, member["labels"]))),
            "exact_full_N_agreement": True,
        },
        "constructor": metadata,
        "spec_artifact": {
            "file": relative,
            "schema": DBS.SPEC_V3,
            "presentation_profile": member["presentation_profile"],
            "byte_count": len(raw),
            "sha256": _sha256(raw),
            "complete_N_present": True,
            "complete_F_present": True,
            "complete_R_present": True,
            "general_category_verifier_executed": False,
        },
        "theory_candidate": envelope,
        "gap_singular_interface_invoked": False,
        "unknown_coordinates_selected": False,
        "general_solver_invoked": False,
        "external_database_consumed": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def _observation(plan, member, relative, spec, raw, metadata, envelope):
    body = _observation_body(
        plan, member, relative, spec, raw, metadata, envelope)
    return {
        "schema": OBSERVATION_SCHEMA,
        "observation_id": (
            OBSERVATION_ID_PREFIX + _sha256(CI.canonical_bytes(body))),
        "body": body,
    }


def materialize_member(
        plan, trial_document, group_identifier, root_directory, output_file,
        *, environment=None):
    """Run one deterministic constructor and return an unverified candidate."""
    validate_plan(plan, trial_document)
    if group_identifier not in _ROUTES:
        _reject("unsupported GAP proposal plan member")
    member = _plan_member(plan, group_identifier)
    root, output = _new_output_path(root_directory, output_file)
    clean = _scrubbed_environment(environment)
    command = _constructor_command(member, output, clean)
    try:
        completed = subprocess.run(
            command, cwd=_REPO, env=clean, check=False,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except OSError as exc:
        raise GapRepCompleteCategoryProposalOperationalError(
            "the exact finite-group constructor could not start") from exc
    if completed.returncode != 0:
        raise GapRepCompleteCategoryProposalOperationalError(
            "the exact finite-group constructor exited nonzero")
    if completed.stderr.strip():
        raise GapRepCompleteCategoryProposalOperationalError(
            "the exact finite-group constructor emitted unexpected stderr")
    try:
        lines = completed.stdout.splitlines()
        if len(lines) != 1:
            raise ValueError("constructor stdout line count changed")
        metadata = CI.loads_exact_json(lines[0].decode("utf-8"))
        if (
                not isinstance(metadata, dict) or
                CI.canonical_bytes(metadata) != lines[0]):
            raise ValueError("constructor metadata is noncanonical")
    except (TypeError, UnicodeError, ValueError) as exc:
        raise GapRepCompleteCategoryProposalOperationalError(
            "the exact finite-group constructor metadata is invalid") from exc
    spec, raw = _read_spec(root, output_file, member)
    expected_metadata = _expected_constructor_metadata(member, spec, raw)
    if metadata != expected_metadata:
        changed = sorted(
            set(metadata) ^ set(expected_metadata) |
            {key for key in set(metadata) & set(expected_metadata)
             if metadata[key] != expected_metadata[key]})
        _reject(
            "exact finite-group constructor metadata changed for %s (%s)" %
            (group_identifier, ",".join(changed)))
    envelope = _candidate_envelope(root, output_file, member)
    observation = _observation(
        plan, member, output_file, spec, raw, metadata, envelope)
    return validate_materialized(
        observation, plan, trial_document, root_directory)


def validate_materialized(
        observation, plan, trial_document, root_directory):
    """Publicly reopen one complete proposal without rerunning GAP or Julia."""
    validate_plan(plan, trial_document)
    if (
            not isinstance(observation, dict) or
            set(observation) != {"schema", "observation_id", "body"} or
            observation.get("schema") != OBSERVATION_SCHEMA or
            observation.get("observation_id") !=
                OBSERVATION_ID_PREFIX + _sha256(CI.canonical_bytes(
                    observation.get("body")))):
        _reject("GAP proposal observation changed shape or identity")
    body = observation["body"]
    if not isinstance(body, dict):
        _reject("GAP proposal observation body changed shape")
    identifier = body.get("group_identifier")
    if identifier not in _ROUTES:
        _reject("GAP proposal observation member changed")
    member = _plan_member(plan, identifier)
    artifact = body.get("spec_artifact")
    if not isinstance(artifact, dict):
        _reject("GAP proposal observation artifact changed shape")
    relative = artifact.get("file")
    root = Path(root_directory).absolute()
    spec, raw = _read_spec(root, relative, member)
    metadata = _expected_constructor_metadata(member, spec, raw)
    envelope = _candidate_envelope(root, relative, member)
    CANDIDATE.validate_envelope(envelope, root=os.fspath(root))
    expected = _observation(
        plan, member, relative, spec, raw, metadata, envelope)
    if CI.canonical_bytes(observation) != CI.canonical_bytes(expected):
        _reject("GAP complete-category proposal observation changed inputs")
    return observation


def main():
    raise SystemExit(
        "library-only GAP proposal adapter; use its claim-specific caller")


if __name__ == "__main__":
    main()
