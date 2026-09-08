#!/usr/bin/env python3
"""Compare two proved Z5 survivor presentations with the existing C7 kernel.

Both inputs are complete survivor-verification roots.  This adapter reopens
their full physical closures, exports only positive fusion parents, builds the
existing frozen parent family, and delegates the pair proposition to the
existing full-matrix equivalence executor.  It writes every source and pair
artifact before publishing one root last.

An interrupted pair run has no reusable partial state and must use a new
output root.  A terminal receipt proves or disproves this one frozen pair
only; the bundle grants no global quotient, stable category identity,
external-comparison, novelty, admission, release, writer, or product authority.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import os
from pathlib import Path
import sys
import subprocess
from typing import Any

import jsonschema

from autotqft.evidence import exact_json as CI, files as FILES, reference as REFERENCE
import cyclic_near_group_seed_survivor_verification as SURVIVOR
import solver_verifier_contract as CONTRACT
import solver_verifier_equivalence_executor as PAIR
import solver_verifier_frozen_family as FAMILY
import solver_verifier_matrix_equivalence_executor as MATRIX


SCHEMA = "cyclic-near-group-seed-survivor-equivalence@v1-candidate"
ROOT_FILE = "equivalence.json"
ARTIFACT_DIRECTORY = "artifacts"
_AUTHORITY = (
    "two_proved_survivors_one_exact_matrix_pair_receipt_no_quotient_or_"
    "identity_or_release")
_ID_PREFIX = "cyclic-near-group-seed-survivor-equivalence-sha256-"
_ID_TAG = "autotqft-cyclic-near-group-seed-survivor-equivalence@v1"
_HERE = Path(__file__).resolve().parent
_REPO = _HERE.parent
_SCHEMA_PATH = _HERE / "schemas" / (
    "cyclic_near_group_seed_survivor_equivalence_v1_candidate.schema.json")
_FALSE_AUTHORITIES = (
    "scientific_authority",
    "execution_authority",
    "resume_authority",
    "standalone_authority",
    "category_validity_authority",
    "category_identity_authority",
    "solution_family_exhaustion_authority",
    "global_quotient_authority",
    "equivalence_authority",
    "external_comparison_authority",
    "novelty_authority",
    "proposal_method_advantage_authority",
    "permanent_proposer_share_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
)


class SurvivorEquivalenceRejected(ValueError):
    """A source, pair execution, or persisted closure changed."""


class SurvivorEquivalenceUnavailable(RuntimeError):
    """The existing exact pair executor could not run."""


def _reject(message: str) -> None:
    raise SurvivorEquivalenceRejected(message)


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()




@functools.lru_cache(maxsize=1)
def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text())
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise SurvivorEquivalenceUnavailable(
            "survivor equivalence schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _reference_matches(reference, raw, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise SurvivorEquivalenceRejected(
            label + " has an invalid artifact reference") from exc
    if expected != reference:
        _reject(label + " bytes differ from their artifact reference")


def _put(references, raws, reference, raw, label):
    _reference_matches(reference, raw, label)
    artifact_id = reference["artifact_id"]
    prior_reference = references.get(artifact_id)
    prior_raw = raws.get(artifact_id)
    if prior_reference is not None and (
            prior_reference != reference or prior_raw != raw):
        raise CI.IdentityCollisionError(
            "survivor equivalence retained unequal bytes at one identity")
    references[artifact_id] = REFERENCE.copy_exact(reference)
    raws[artifact_id] = raw


def _source(root):
    document, raw_by_id = SURVIVOR._reopen_verification_bytes(root)
    member = SURVIVOR._proved_parent_member(document, raw_by_id)
    root_raw = CI.canonical_bytes(document)
    root_reference = CONTRACT.artifact_reference(
        document["verification_id"], SURVIVOR.SCHEMA, root_raw)
    references = {
        row["reference"]["artifact_id"]: REFERENCE.copy_exact(row["reference"])
        for row in document["body"]["artifact_index"]
    }
    if set(references) != set(raw_by_id):
        _reject("source verification artifact index changed")
    references[root_reference["artifact_id"]] = root_reference
    raws = dict(raw_by_id)
    raws[root_reference["artifact_id"]] = root_raw
    return {
        "document": document,
        "reference": root_reference,
        "member": member,
        "references": references,
        "raws": raws,
    }


def _execution_closure(execution):
    if not isinstance(execution, PAIR.PairEquivalenceExecution):
        _reject("matrix pair executor returned an unknown capability")
    receipt = execution.receipt
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise SurvivorEquivalenceRejected(
            "matrix pair executor returned an invalid receipt") from exc
    receipt_reference = CONTRACT.document_reference(receipt)
    references = {receipt_reference["artifact_id"]: receipt_reference}
    raws = {}
    for artifact_id in execution.artifact_ids:
        raw = execution.artifact_bytes(artifact_id)
        if not isinstance(raw, bytes):
            _reject("matrix pair execution retained a non-byte artifact")
        raws[artifact_id] = raw
        try:
            document = CI.loads_canonical_document(raw, "matrix pair artifact")
        except ValueError:
            continue
        for nested_id, reference in SURVIVOR._artifact_references(
                document).items():
            prior = references.get(nested_id)
            if prior is not None and prior != reference:
                raise CI.IdentityCollisionError(
                    "matrix pair closure has unequal repeated references")
            references[nested_id] = reference
    if not set(raws).issubset(references):
        _reject(
            "matrix pair execution contains an artifact with no typed "
            "reference")
    for artifact_id in sorted(raws):
        _reference_matches(
            references[artifact_id], raws[artifact_id],
            "matrix pair artifact")
    return receipt, references, raws


def _one_trace_reference(receipt, predicate_id, artifact_schema):
    rows = [
        row for row in receipt["body"]["execution_trace"]
        if row["predicate_id"] == predicate_id]
    if len(rows) != 1:
        _reject("matrix pair receipt changed its predicate trace")
    matches = [
        reference for reference in rows[0]["evidence_artifacts"]
        if reference["artifact_schema"] == artifact_schema]
    if len(matches) != 1:
        _reject("matrix pair receipt changed a direct evidence binding")
    return REFERENCE.copy_exact(matches[0])


def _equivalence_id(body):
    return _ID_PREFIX + _sha256(CI.canonical_bytes([_ID_TAG, body]))


def _false_authorities():
    return {field: False for field in _FALSE_AUTHORITIES}


def _build_bundle(sources, resolved_family, execution, repository_commit):
    if len(sources) != 2:
        _reject("survivor equivalence requires exactly two source roots")
    receipt, pair_references, pair_raws = _execution_closure(execution)
    receipt_body = receipt["body"]
    if (
            receipt_body["verification_scope"] !=
                "exact_presentation_pair" or
            receipt_body["verifier_role"] !=
                "equivalence_certificate_exact_replay" or
            receipt_body["proposition_profile"] !=
                "exact-fusion-category-presentation-equivalence@v2-matrix-candidate" or
            receipt_body["verification_route_profile"] !=
                "exact-proved-parent-matrix-full-gauge-pair@v1"):
        _reject("matrix pair receipt left the exact C7 scope")

    family_reference = _one_trace_reference(
        receipt, "frozen_parent_binding", FAMILY.SCHEMA)
    pair_reference = _one_trace_reference(
        receipt, "frozen_parent_binding", PAIR.PAIR_SCHEMA)
    kernel_reference = _one_trace_reference(
        receipt, "exact_matrix_pair_equivalence", MATRIX.KERNEL_SCHEMA)
    receipt_reference = CONTRACT.document_reference(receipt)
    family_raw = pair_raws[family_reference["artifact_id"]]
    pair_raw = pair_raws[pair_reference["artifact_id"]]
    kernel_raw = pair_raws[kernel_reference["artifact_id"]]
    if CI.canonical_bytes(resolved_family.manifest_document()) != family_raw:
        _reject("matrix pair execution changed its frozen parent family")
    pair = PAIR.build_exact_presentation_pair(
        resolved_family, *resolved_family.member_ids, "fusion_category")
    if CI.canonical_bytes(pair) != pair_raw:
        _reject("matrix pair execution changed its exact pair")
    kernel = CI.loads_canonical_document(kernel_raw, "matrix pair kernel")
    ordered_ids = [
        row["subject"]["artifact_id"] for row in pair["body"]["members"]]
    MATRIX._validate_kernel(
        kernel, pair,
        resolved_family.subject_bytes(ordered_ids[0]),
        resolved_family.subject_bytes(ordered_ids[1]))
    expected_receipt_outcome = MATRIX._receipt_outcome(kernel)
    if receipt_body["outcome"] != expected_receipt_outcome:
        _reject("matrix pair receipt outcome differs from its kernel")

    references = {}
    raws = {}
    source_rows = []
    for source in sources:
        for artifact_id in sorted(source["raws"]):
            _put(
                references, raws, source["references"][artifact_id],
                source["raws"][artifact_id], "source verification artifact")
        body = source["document"]["body"]
        source_rows.append({
            "verification": REFERENCE.copy_exact(source["reference"]),
            "survivor_ordinal": body["survivor_ordinal"],
            "exact_invariant_coordinate_key":
                body["exact_invariant_coordinate_key"],
            "subject": REFERENCE.copy_exact(body["subject"]),
            "parent_receipt": REFERENCE.copy_exact(body["verification_receipt"]),
        })
    for artifact_id in sorted(pair_raws):
        _put(
            references, raws, pair_references[artifact_id],
            pair_raws[artifact_id], "matrix pair artifact")
    for artifact_id, reference in pair_references.items():
        if artifact_id in pair_raws:
            continue
        if references.get(artifact_id) != reference:
            _reject(
                "matrix pair parent dependency is absent from the source "
                "verification closures")
    source_rows.sort(key=lambda row: (
        row["subject"]["artifact_id"], row["verification"]["artifact_id"]))
    if len({row["subject"]["artifact_id"] for row in source_rows}) != 2:
        _reject("survivor pair has fewer than two exact presentations")

    artifact_index = [
        {
            "reference": references[artifact_id],
            "file": "%s/artifact-%06d.bin" % (
                ARTIFACT_DIRECTORY, ordinal),
        }
        for ordinal, artifact_id in enumerate(sorted(references), 1)
    ]
    body = {
        "authority": _AUTHORITY,
        "repository_commit": repository_commit,
        "clean_repository_observed": True,
        "source_verifications": source_rows,
        "frozen_parent_family": family_reference,
        "exact_presentation_pair": pair_reference,
        "pair_verification_receipt": receipt_reference,
        "receipt": REFERENCE.copy_exact(receipt),
        "matrix_pair_kernel": kernel_reference,
        "pair_receipt_outcome": receipt_body["outcome"],
        "matrix_pair_outcome": kernel["outcome"],
        "matrix_pair_proof_kind": kernel["proof_kind"],
        "terminal_pair_decision": kernel["outcome"] in {
            "EQUIVALENT", "DISTINCT"},
        "complete_source_and_pair_artifact_closure_retained": True,
        "artifact_index": artifact_index,
        "interruption_recovery": {
            "scope": "none_fresh_output_root_per_pair_execution",
            "completed_verifications_consumed_as_immutable_pipeline_inputs":
                True,
            "partial_pair_state_persisted": False,
            "partial_pair_state_used_as_resume_input": False,
            "interrupted_root_action":
                "retain_incomplete_and_rerun_at_fresh_root",
            "equivalence_root_written_last": True,
        },
        "terminal_result_semantics": (
            "typed_one_pair_receipt_only_no_global_quotient_or_identity_"
            "or_novelty_inference"),
        "authorities": _false_authorities(),
    }
    document = {
        "schema": SCHEMA,
        "equivalence_id": _equivalence_id(body),
        "body": body,
    }
    _validate_document(document)
    return document, raws


def _validate_document(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise SurvivorEquivalenceRejected(
            "survivor equivalence bundle failed its JSON schema") from exc
    body = document["body"]
    if (
            document["equivalence_id"] != _equivalence_id(body) or
            body["authority"] != _AUTHORITY or
            body["authorities"] != _false_authorities()):
        _reject("survivor equivalence envelope changed its scoped authority")
    source_rows = body["source_verifications"]
    if source_rows != sorted(source_rows, key=lambda row: (
            row["subject"]["artifact_id"],
            row["verification"]["artifact_id"])):
        _reject("survivor equivalence sources are not canonical")
    if len({row["subject"]["artifact_id"] for row in source_rows}) != 2:
        _reject("survivor equivalence repeats one subject")
    expected_profiles = {
        "frozen_parent_family": FAMILY.SCHEMA,
        "exact_presentation_pair": PAIR.PAIR_SCHEMA,
        "pair_verification_receipt": CONTRACT.RECEIPT_SCHEMA,
        "matrix_pair_kernel": MATRIX.KERNEL_SCHEMA,
    }
    for field, profile in expected_profiles.items():
        reference = body[field]
        if reference["artifact_schema"] != profile:
            _reject("survivor equivalence changed " + field + " profile")
    for row in source_rows:
        if (
                row["verification"]["artifact_schema"] != SURVIVOR.SCHEMA or
                row["subject"]["artifact_schema"] !=
                    SURVIVOR.SUBJECT_SCHEMA or
                row["parent_receipt"]["artifact_schema"] !=
                    CONTRACT.RECEIPT_SCHEMA):
            _reject("survivor equivalence source profile changed")
    try:
        CONTRACT.validate_verification_receipt(body["receipt"])
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise SurvivorEquivalenceRejected(
            "persisted pair receipt is invalid") from exc
    receipt = body["receipt"]
    if (
            CONTRACT.document_reference(receipt) !=
                body["pair_verification_receipt"] or
            receipt["body"]["outcome"] != body["pair_receipt_outcome"] or
            receipt["body"]["verification_scope"] !=
                "exact_presentation_pair"):
        _reject("survivor equivalence pair receipt join changed")
    expected_terminal = body["matrix_pair_outcome"] in {
        "EQUIVALENT", "DISTINCT"}
    if body["terminal_pair_decision"] is not expected_terminal:
        _reject("survivor equivalence terminal-state flag changed")
    rows = body["artifact_index"]
    ids = [row["reference"]["artifact_id"] for row in rows]
    if (
            ids != sorted(ids) or len(ids) != len(set(ids)) or
            [row["file"] for row in rows] != [
                "%s/artifact-%06d.bin" % (ARTIFACT_DIRECTORY, ordinal)
                for ordinal in range(1, len(rows) + 1)]):
        _reject("survivor equivalence artifact index is not canonical")
    indexed = {row["reference"]["artifact_id"] for row in rows}
    direct = {
        body[field]["artifact_id"] for field in expected_profiles}
    direct.update(
        row["verification"]["artifact_id"] for row in source_rows)
    if not direct.issubset(indexed):
        _reject("survivor equivalence omitted a direct artifact")
    return document


def _reachable_closure(start_references, reference_by_id, raw_by_id):
    pending = list(start_references)
    reached = set()
    while pending:
        reference = pending.pop()
        artifact_id = reference["artifact_id"]
        if artifact_id in reached:
            if reference_by_id[artifact_id] != reference:
                raise CI.IdentityCollisionError(
                    "reachable closure has unequal repeated references")
            continue
        if reference_by_id.get(artifact_id) != reference:
            _reject("reachable artifact reference differs from the index")
        raw = raw_by_id.get(artifact_id)
        if raw is None:
            _reject("reachable artifact bytes are absent")
        _reference_matches(reference, raw, "reachable artifact")
        reached.add(artifact_id)
        try:
            nested = SURVIVOR._artifact_references(
                CI.loads_canonical_document(raw, "reachable artifact"))
        except ValueError:
            continue
        pending.extend(nested.values())
    return reached


def reopen_equivalence(output_root: Path | str):
    requested = Path(output_root).absolute()
    if requested.is_symlink():
        _reject("equivalence root is not a direct directory")
    output = requested.resolve(strict=True)
    if not output.is_dir():
        _reject("equivalence root is not a real directory")
    root_raw = FILES.read_regular(
        output / ROOT_FILE, "equivalence root")
    document = CI.loads_canonical_document(root_raw, "equivalence root")
    _validate_document(document)
    rows = document["body"]["artifact_index"]
    if {path.name for path in output.iterdir()} != {
            ROOT_FILE, ARTIFACT_DIRECTORY}:
        _reject("equivalence root has extra or missing entries")
    artifacts = output / ARTIFACT_DIRECTORY
    if artifacts.is_symlink() or not artifacts.is_dir():
        _reject("equivalence artifact directory is unavailable")
    expected_files = {Path(row["file"]).name for row in rows}
    if {path.name for path in artifacts.iterdir()} != expected_files:
        _reject("equivalence artifact directory has extra or missing files")
    references = {
        row["reference"]["artifact_id"]: row["reference"] for row in rows}
    raws = {}
    for row in rows:
        path = output.joinpath(*row["file"].split("/"))
        raw = FILES.read_regular(path, "equivalence artifact")
        _reference_matches(row["reference"], raw, "equivalence artifact")
        raws[row["reference"]["artifact_id"]] = raw
    body = document["body"]
    starts = [
        row["verification"] for row in body["source_verifications"]]
    starts.append(body["pair_verification_receipt"])
    if _reachable_closure(starts, references, raws) != set(references):
        _reject("equivalence archive is not its exact reachable closure")

    members = []
    for row in body["source_verifications"]:
        verification_raw = raws[row["verification"]["artifact_id"]]
        verification = CI.loads_canonical_document(
            verification_raw, "source verification root")
        SURVIVOR._validate_bundle_document(verification)
        if (
                verification["verification_id"] !=
                    row["verification"]["artifact_id"] or
                verification["body"]["subject"] != row["subject"] or
                verification["body"]["verification_receipt"] !=
                    row["parent_receipt"] or
                verification["body"]["survivor_ordinal"] !=
                    row["survivor_ordinal"] or
                verification["body"]["exact_invariant_coordinate_key"] !=
                    row["exact_invariant_coordinate_key"]):
            _reject("source verification projection changed")
        source_ids = {
            item["reference"]["artifact_id"]
            for item in verification["body"]["artifact_index"]}
        source_raws = {artifact_id: raws[artifact_id]
                       for artifact_id in source_ids}
        for item in verification["body"]["artifact_index"]:
            _reference_matches(
                item["reference"], source_raws[item["reference"]["artifact_id"]],
                "source verification artifact")
        SURVIVOR._validate_persisted_source_bindings(
            verification["body"], source_raws)
        members.append(SURVIVOR._proved_parent_member(
            verification, source_raws))

    family = FAMILY.build_frozen_parent_family(
        "fusion-category-validity@v1", members)
    resolved = FAMILY.resolve_frozen_parent_family(
        family,
        subject_bytes_by_id={
            member["subject_reference"]["artifact_id"]:
                member["subject_bytes"] for member in members},
        receipt_bytes_by_id={
            member["receipt"]["receipt_id"]:
                CI.canonical_bytes(member["receipt"]) for member in members},
    )
    if CI.canonical_bytes(family) != raws[
            body["frozen_parent_family"]["artifact_id"]]:
        _reject("persisted frozen parent family changed")
    pair = PAIR.build_exact_presentation_pair(
        resolved, *resolved.member_ids, "fusion_category")
    if CI.canonical_bytes(pair) != raws[
            body["exact_presentation_pair"]["artifact_id"]]:
        _reject("persisted exact presentation pair changed")
    receipt_raw = raws[body["pair_verification_receipt"]["artifact_id"]]
    if CI.loads_canonical_document(receipt_raw, "persisted pair receipt") != body[
            "receipt"]:
        _reject("persisted pair receipt bytes changed")
    kernel = CI.loads_canonical_document(
        raws[body["matrix_pair_kernel"]["artifact_id"]],
        "persisted matrix pair kernel")
    ordered_ids = [
        row["subject"]["artifact_id"] for row in pair["body"]["members"]]
    MATRIX._validate_kernel(
        kernel, pair,
        resolved.subject_bytes(ordered_ids[0]),
        resolved.subject_bytes(ordered_ids[1]))
    if (
            kernel["outcome"] != body["matrix_pair_outcome"] or
            kernel["proof_kind"] != body["matrix_pair_proof_kind"] or
            MATRIX._receipt_outcome(kernel) != body["pair_receipt_outcome"]):
        _reject("persisted matrix pair outcome changed")
    return document


def _persist_bundle(output_root, document, raws):
    if output_root.is_symlink() or not output_root.is_dir():
        _reject("equivalence output root is not a real directory")
    if any(output_root.iterdir()):
        _reject("equivalence output root is not fresh and empty")
    artifacts = output_root / ARTIFACT_DIRECTORY
    artifacts.mkdir(mode=0o700)
    FILES.fsync_directory(output_root)
    by_id = {
        row["reference"]["artifact_id"]: row
        for row in document["body"]["artifact_index"]}
    if set(by_id) != set(raws):
        _reject("equivalence artifact bytes differ from the index")
    for artifact_id in sorted(by_id):
        row = by_id[artifact_id]
        raw = raws[artifact_id]
        _reference_matches(row["reference"], raw, "equivalence artifact")
        path = output_root.joinpath(*row["file"].split("/"))
        FILES.write_bytes_new(path, raw)
    FILES.fsync_directory(artifacts)
    FILES.write_bytes_new(output_root / ROOT_FILE, CI.canonical_bytes(document))
    FILES.fsync_directory(output_root)
    reopened = reopen_equivalence(output_root)
    if reopened != document:
        _reject("equivalence bundle changed after root publication")
    return reopened


def _paths_overlap(first: Path, second: Path) -> bool:
    first = first.resolve(strict=False)
    second = second.resolve(strict=False)
    return first == second or first in second.parents or second in first.parents


def _fresh_output_root(path: Path) -> Path:
    output = path.absolute()
    if output.exists() or output.is_symlink():
        _reject("equivalence output root already exists")
    requested_parent = output.parent
    if requested_parent.is_symlink():
        _reject("equivalence output parent is not a direct directory")
    parent = requested_parent.resolve(strict=True)
    if not parent.is_dir():
        _reject("equivalence output parent is not a real directory")
    output = parent / output.name
    if _paths_overlap(output, _REPO):
        _reject("equivalence output overlaps the source repository")
    output.mkdir(mode=0o700)
    FILES.fsync_directory(parent)
    return output


def _git_observation() -> str:
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=_REPO, check=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.decode(
                "ascii").strip()
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=all"],
            cwd=_REPO, check=True, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE).stdout
    except (OSError, subprocess.CalledProcessError, UnicodeDecodeError) as exc:
        raise SurvivorEquivalenceUnavailable(
            "the source checkout could not be observed") from exc
    if len(commit) != 40 or any(character not in "0123456789abcdef"
                                for character in commit):
        _reject("repository commit is malformed")
    if dirty:
        _reject("survivor equivalence requires a clean checkout")
    return commit



def _execute_with_commit(
        left_root, right_root, output_root, repository_commit,
        *, environment=None, coefficient_home_experiment=None):
    if (
            not isinstance(repository_commit, str) or
            len(repository_commit) != 40 or
            any(character not in "0123456789abcdef"
                for character in repository_commit)):
        _reject("survivor equivalence repository commit is malformed")
    sources = [_source(left_root), _source(right_root)]
    members = [source["member"] for source in sources]
    family = FAMILY.build_frozen_parent_family(
        "fusion-category-validity@v1", members)
    resolved = FAMILY.resolve_frozen_parent_family(
        family,
        subject_bytes_by_id={
            member["subject_reference"]["artifact_id"]:
                member["subject_bytes"] for member in members},
        receipt_bytes_by_id={
            member["receipt"]["receipt_id"]:
                CI.canonical_bytes(member["receipt"]) for member in members},
    )
    output = _fresh_output_root(Path(output_root))
    try:
        execution = MATRIX.execute_exact_matrix_presentation_pair(
            resolved, *resolved.member_ids, "fusion_category",
            environment=environment,
            coefficient_home_experiment=coefficient_home_experiment)
    except MATRIX.MatrixPairEquivalenceUnavailable as exc:
        raise SurvivorEquivalenceUnavailable(
            "the existing exact matrix pair executor was unavailable") \
            from exc
    document, raws = _build_bundle(
        sources, resolved, execution, repository_commit)
    return _persist_bundle(output, document, raws)


def run_equivalence(
        left_root, right_root, output_root, *, environment=None,
        coefficient_home_experiment=None):
    repository_commit = _git_observation()
    return _execute_with_commit(
        left_root, right_root, output_root, repository_commit,
        environment=dict(os.environ if environment is None else environment),
        coefficient_home_experiment=coefficient_home_experiment)


def _summary(document, *, coefficient_home_experiment=None):
    body = document["body"]
    summary = {
        "schema": (
            "cyclic-near-group-seed-survivor-equivalence-summary@v1-"
            "candidate"),
        "equivalence_id": document["equivalence_id"],
        "source_verification_ids": [
            row["verification"]["artifact_id"]
            for row in body["source_verifications"]],
        "subject_ids": [
            row["subject"]["artifact_id"]
            for row in body["source_verifications"]],
        "pair_receipt_id": body["receipt"]["receipt_id"],
        "pair_receipt_outcome": body["pair_receipt_outcome"],
        "matrix_pair_outcome": body["matrix_pair_outcome"],
        "matrix_pair_proof_kind": body["matrix_pair_proof_kind"],
        "terminal_pair_decision": body["terminal_pair_decision"],
        "global_quotient_authority": False,
        "category_identity_authority": False,
        "novelty_authority": False,
    }
    if coefficient_home_experiment is not None:
        summary["coefficient_home_experiment"] = (
            coefficient_home_experiment)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left_verification_root")
    parser.add_argument("right_verification_root")
    parser.add_argument("fresh_output_root")
    parser.add_argument(
        "--coefficient-home-experiment",
        choices=(MATRIX.RELATIVE_COEFFICIENT_HOME_EXPERIMENT,),
        default=None,
        help=(
            "run the registered non-default exact coefficient-home route; "
            "the public default remains unchanged"))
    args = parser.parse_args(argv)
    document = run_equivalence(
        args.left_verification_root,
        args.right_verification_root,
        args.fresh_output_root,
        coefficient_home_experiment=args.coefficient_home_experiment)
    print(CI.canonical_json(_summary(
        document,
        coefficient_home_experiment=args.coefficient_home_experiment)))
    return 0 if document["body"]["terminal_pair_decision"] else 2


if __name__ == "__main__":
    sys.exit(main())
