#!/usr/bin/env python3
"""Explicit real chain for the six-member fresh-verifier qualification.

The mathematical execution composes existing causal public routes.  It
deep-reopens one already-published factorized rank-two outcome, reconstructs
the released A1 levels-1-through-4 causal chain in the same process, joins the
six-member release basis, and executes the eleven-item fresh verifier
qualification.  The resulting exact closure is written through the generic
closed-artifact archive and freshly reopened before success is reported.

The A1 transitive-closure API currently accepts portable attempt bytes rather
than the resolved package capability.  The one local byte-only bridge below
therefore reopens the already-published intent, batch, and terminal archives;
it runs no algebra, verifier, identity, or writer operation.

The harness is default-unrun.  It grants no scientific, release, writer, or
product authority.  Its work directory is intentionally retained after an
interruption for diagnosis, but it is not a resume root: a retry uses a new
directory and recomputes the chain.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import subprocess
import sys

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_factorized_category_admission as FACTORIZED
import solver_verifier_causal_factorized_siblings_a1_admission as ADMISSION
import solver_verifier_causal_factorized_siblings_a1_release_basis as BASIS
import solver_verifier_causal_symmetry_a1_attempt as A1_ATTEMPT
import solver_verifier_causal_symmetry_a1_c6_assurance as A1_C6_ASSURANCE
import solver_verifier_causal_symmetry_a1_construction_membership as A1_SOURCE
import solver_verifier_causal_symmetry_a1_independent_c6 as A1_C6
import solver_verifier_causal_symmetry_a1_independent_c7 as A1_C7
import solver_verifier_causal_symmetry_a1_package as A1_PACKAGE
import solver_verifier_causal_symmetry_a1_primary_qualification as A1_PRIMARY
import solver_verifier_causal_symmetry_a1_transitive_closure as A1_TRANSITIVE
import solver_verifier_causal_symmetry_a1_verified_category_adapter as A1_HANDOFF
import solver_verifier_lane_neutral_factorized_siblings_a1_release_qualification \
    as QUALIFICATION
import theory_factorized_braided_candidate_outcome as SOURCE_OUTCOME
import theory_factorized_braided_verified_sibling_member as SIBLING_MEMBER
import theory_factorized_braided_verified_sibling_source as SIBLING_SOURCE


HERE = Path(__file__).resolve().parent
REPO = HERE.parent
LEVELS = (1, 2, 3, 4)
FAMILY_RELEASE = REPO / "symmetry" / "a1_s1_levels_1_4_release_v1"
CROSSPATH_RELEASE = (
    REPO / "symmetry" / "a1_s1_category_crosspath_level_1_release_v1")
PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
PHASES = (
    "FACTORIZED_SOURCE_REOPEN",
    "FACTORIZED_CAUSAL_ADMISSION",
    "FACTORIZED_SIBLING_ASSURANCE",
    "A1_CONSTRUCTION_PACKAGE",
    "A1_C6_ASSURANCE",
    "A1_C7_HANDOFF",
    "SIX_MEMBER_RELEASE_BASIS",
    "FRESH_VERIFIER_QUALIFICATION",
    "DURABLE_QUALIFICATION_REOPEN",
)
FALSE_AUTHORITIES = (
    "scientific_authority",
    "execution_authority",
    "resume_authority",
    "standalone_authority",
    "category_validity_authority",
    "category_identity_authority",
    "category_admission_authority",
    "equivalence_authority",
    "external_comparison_authority",
    "novelty_authority",
    "release_qualification_authority",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
)
REPLAY_THREAD_ENVIRONMENT = (
    ("JULIA_NUM_THREADS", "1"),
    ("OMP_NUM_THREADS", "1"),
    ("OPENBLAS_NUM_THREADS", "1"),
    ("BLIS_NUM_THREADS", None),
    ("MKL_NUM_THREADS", None),
    ("NUMEXPR_NUM_THREADS", None),
    ("VECLIB_MAXIMUM_THREADS", None),
)


class SixMemberReleaseQualificationIntegrationRejected(ValueError):
    """The selected input, causal chain, or durable closure changed."""


def _require_replay_thread_environment(environment):
    """Fail before work when the retained sibling runtime cannot remint."""
    for name, expected in REPLAY_THREAD_ENVIRONMENT:
        if expected is None:
            if name in environment:
                raise SixMemberReleaseQualificationIntegrationRejected(
                    "real integration requires " + name + " to be unset")
        elif environment.get(name) != expected:
            raise SixMemberReleaseQualificationIntegrationRejected(
                "real integration requires " + name + "=" + expected)


def _progress(phase, state, ordinal):
    """Best-effort stage visibility; never a branch or scientific input."""
    try:
        event = {
            "schema": PROGRESS_SCHEMA,
            "lane": "factorized_siblings_a1_release_qualification",
            "context": "REAL_INTEGRATION",
            "phase": phase,
            "unit_kind": "CAMPAIGN_PHASE",
            "unit_id": phase,
            "unit_ordinal": ordinal,
            "unit_count": len(PHASES),
            "state": state,
            "message": "best-effort operational progress only",
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }
        sys.stderr.write(PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        pass


def _read_exact(path, label):
    try:
        direct = Path(path).absolute()
        if direct.is_symlink() or not direct.is_file():
            raise ValueError(label + " is not a regular file")
        raw = direct.read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, TypeError, UnicodeError, ValueError) as exc:
        raise SixMemberReleaseQualificationIntegrationRejected(
            label + " is unavailable or invalid") from exc
    if CI.canonical_bytes(document) != raw:
        raise SixMemberReleaseQualificationIntegrationRejected(
            label + " is not canonical exact JSON")
    return document, raw


def _git(repo, *arguments, check=True):
    command = ("git", "-C", str(repo), *arguments)
    try:
        result = subprocess.run(
            command, check=check, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise SixMemberReleaseQualificationIntegrationRejected(
            "repository observation failed") from exc
    return result


def _require_clean_detached_repository(repo, expected_commit, *, current):
    direct = Path(repo).absolute()
    resolved = Path(os.path.realpath(direct))
    if direct.is_symlink() or not resolved.is_dir():
        raise SixMemberReleaseQualificationIntegrationRejected(
            "repository is absent or is a symlink")
    if current and resolved != REPO:
        raise SixMemberReleaseQualificationIntegrationRejected(
            "current integration repository differs from imported sources")
    head = _git(resolved, "rev-parse", "HEAD").stdout.strip()
    if head != expected_commit:
        raise SixMemberReleaseQualificationIntegrationRejected(
            "repository commit differs from the selected exact commit")
    if _git(resolved, "status", "--porcelain").stdout:
        raise SixMemberReleaseQualificationIntegrationRejected(
            "repository is not clean")
    symbolic = _git(
        resolved, "symbolic-ref", "-q", "HEAD", check=False)
    if symbolic.returncode == 0:
        raise SixMemberReleaseQualificationIntegrationRejected(
            "real integration requires a detached checkout")
    return resolved


def _contains(parent, child):
    try:
        return os.path.commonpath((str(parent), str(child))) == str(parent)
    except ValueError:
        return False


def _require_fresh_work_directory(path, protected):
    direct = Path(path).absolute()
    if (
            direct.exists() or direct.is_symlink() or
            not direct.parent.is_dir() or direct.parent.is_symlink()):
        raise SixMemberReleaseQualificationIntegrationRejected(
            "integration work directory must be one fresh external path")
    resolved_parent = Path(os.path.realpath(direct.parent))
    target = resolved_parent / direct.name
    for value in protected:
        resolved = Path(os.path.realpath(value))
        if _contains(resolved, target) or _contains(target, resolved):
            raise SixMemberReleaseQualificationIntegrationRejected(
                "integration work directory overlaps a protected input")
    try:
        target.mkdir()
        descriptor = os.open(str(target.parent), os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    except OSError as exc:
        raise SixMemberReleaseQualificationIntegrationRejected(
            "integration work directory could not be created") from exc
    return target


def _factorized_input(revalidation_root, source_repo):
    root = Path(revalidation_root).absolute()
    if root.is_symlink() or not root.is_dir():
        raise SixMemberReleaseQualificationIntegrationRejected(
            "factorized revalidation root is unavailable")
    candidate_root = root / "input"
    discovery = candidate_root / "discovery"
    candidate_file = "category_coordinate/candidate-01.json"
    campaign, _campaign_raw = _read_exact(
        discovery / "discovery-campaign.json", "factorized campaign")
    try:
        source_commit = campaign["body"]["code_snapshot"]["commit_sha"]
    except (KeyError, TypeError) as exc:
        raise SixMemberReleaseQualificationIntegrationRejected(
            "factorized campaign lacks its source commit") from exc
    source_repo = _require_clean_detached_repository(
        source_repo, source_commit, current=False)
    reopened = SOURCE_OUTCOME.reopen(
        str(candidate_root), candidate_file, str(root), repo=str(source_repo))
    outcome, _outcome_raw = _read_exact(
        root / "OUTCOME.json", "factorized outcome")
    body = outcome["body"]
    if (
            reopened["disposition"] != "VERIFIED_POSITIVE_ARCHIVED" or
            reopened["public_durable_reopen_passed"] is not True or
            reopened["verified_category_member"] !=
                body["verified_category_member"] or
            body["lane_neutral_archive_manifest_id"] is None):
        raise SixMemberReleaseQualificationIntegrationRejected(
            "factorized source is not one deeply reopened positive outcome")
    return {
        "root": root,
        "candidate_root": candidate_root,
        "discovery": discovery,
        "source_repo": source_repo,
        "source_commit": source_commit,
        "archive": root / "archive",
        "manifest_id": body["lane_neutral_archive_manifest_id"],
        "outcome_id": outcome["outcome_id"],
        "source_member": body["verified_category_member"],
    }


def _portable_attempt_assignments(archive_directory, package):
    """Extract the exact physical attempt closure required by A1 transit."""
    captured = {}

    def retain(closure):
        for artifact_id in closure.artifact_ids:
            reference = closure.artifact_reference(artifact_id)
            if reference["artifact_schema"] == CLOSURE.PROFILE_REGISTRY_SCHEMA:
                continue
            raw = closure.artifact_bytes(artifact_id)
            prior = captured.get(artifact_id)
            if prior is not None and prior != (reference, raw):
                raise SixMemberReleaseQualificationIntegrationRejected(
                    "A1 attempt archive reference collided")
            captured[artifact_id] = (reference, raw)

    document = package.document
    for member in document["body"]["members"]:
        state = A1_ATTEMPT._open_completed_attempt_state(
            str(archive_directory), member["attempt_id"],
            member["terminal_manifest_id"])
        directory = A1_ATTEMPT._attempt_directory(
            str(archive_directory), member["attempt_id"])
        terminal = A1_ATTEMPT.ARCHIVE.open_archive_session(
            A1_ATTEMPT._terminal_registry()).load(
                os.path.join(directory, "terminal"),
                member["terminal_manifest_id"])
        intent = A1_ATTEMPT.ARCHIVE.open_archive_session(
            A1_ATTEMPT._intent_registry()).load(
                os.path.join(directory, "intent"),
                state["terminal"]["body"]["intent_archive_manifest_id"])
        batch_session = (
            A1_ATTEMPT.BATCH_ARCHIVE.
            open_normal_return_batch_archive_session())
        batch = batch_session._archive.load(
            os.path.join(directory, "batch"),
            state["terminal"]["body"]["batch_archive_manifest_id"])
        for closure in (terminal, intent, batch):
            retain(closure)
    if not captured:
        raise SixMemberReleaseQualificationIntegrationRejected(
            "A1 package exposed no portable attempt archive")
    return tuple(captured[key] for key in sorted(captured))


def _archive_qualification(execution, output):
    registry = (
        QUALIFICATION.
        compile_release_qualification_profile_registry_candidate())
    assignments = tuple(
        (execution.artifact_reference(artifact_id),
         execution.artifact_bytes(artifact_id))
        for artifact_id in execution.artifact_ids)
    try:
        resolved = CLOSURE.resolve_closure(
            CI.canonical_bytes(execution.manifest), assignments, registry)
        session = ARCHIVE.open_archive_session(registry)
        archive_result = session.archive(resolved, str(output))
        reopened = session.load(str(output), archive_result["manifest_id"])
        root_raw = reopened.artifact_bytes(reopened.root_ids[0])
        root = QUALIFICATION.loads_release_qualification(root_raw)
        artifacts = {
            artifact_id: reopened.artifact_bytes(artifact_id)
            for artifact_id in reopened.artifact_ids}
        QUALIFICATION.validate_release_qualification_with_artifacts(
            root, artifacts)
    except Exception as exc:
        raise SixMemberReleaseQualificationIntegrationRejected(
            "fresh qualification did not close its durable archive") from exc
    if (
            reopened.manifest_id != execution.manifest_id or
            reopened.root_ids != execution.root_ids or
            archive_result["physical_closure_replayed"] is not True or
            archive_result["scientific_authority"] is not False):
        raise SixMemberReleaseQualificationIntegrationRejected(
            "durable qualification changed its exact closure")
    return archive_result, root


def run_real(*, repo, expected_commit, factorized_revalidation_root,
             factorized_source_repo, work_directory, environment=None):
    """Execute and durably archive one exact six-member qualification."""
    repo = _require_clean_detached_repository(
        repo, expected_commit, current=True)
    if environment is None:
        environment = dict(os.environ)
    if type(environment) is not dict or environment != dict(os.environ):
        raise SixMemberReleaseQualificationIntegrationRejected(
            "real integration requires the current exact environment")
    for name in ("JULIA_BIN", "JULIA_VERIFY_PROJECT", "JULIA_DEPOT_PATH"):
        if not environment.get(name, "").strip():
            raise SixMemberReleaseQualificationIntegrationRejected(
                "real integration lacks " + name)
    _require_replay_thread_environment(environment)

    _progress(PHASES[0], "STARTED", 1)
    factorized_input = _factorized_input(
        factorized_revalidation_root, factorized_source_repo)
    _progress(PHASES[0], "RETURNED", 1)
    protected = (
        repo, factorized_input["root"], factorized_input["source_repo"],
        Path(environment["JULIA_VERIFY_PROJECT"]),
        *[Path(item) for item in environment["JULIA_DEPOT_PATH"].split(
            os.pathsep) if item])
    work = _require_fresh_work_directory(work_directory, protected)

    _progress(PHASES[1], "STARTED", 2)
    factorized = FACTORIZED.build_causal_factorized_category_admission(
        str(factorized_input["archive"]),
        factorized_input["manifest_id"])
    _progress(PHASES[1], "RETURNED", 2)

    _progress(PHASES[2], "STARTED", 3)
    sibling_source = SIBLING_SOURCE.reopen_verified_braided_siblings(
        str(factorized_input["discovery"]),
        str(factorized_input["candidate_root"]),
        repo=str(factorized_input["source_repo"]))
    sibling_identities = (
        SIBLING_SOURCE.resolve_verified_sibling_identities(
            sibling_source, environment=environment))
    sibling = SIBLING_MEMBER.build_verified_unselected_sibling_member(
        sibling_identities, environment=environment)
    _progress(PHASES[2], "RETURNED", 3)

    a1_archive = work / "a1"
    a1_archive.mkdir()
    _progress(PHASES[3], "STARTED", 4)
    attempts = tuple(
        A1_ATTEMPT.supervise_a1_member(
            level, base_directory=str(a1_archive),
            attempt_nonce=(
                "six-member-release-qualification-%s-level-%d" %
                (expected_commit[:16], level)),
            invocation_ordinal=level, environment=environment)
        for level in LEVELS)
    package_document, package_assignments = (
        A1_PACKAGE.build_levels_1_4_package(
            attempts, family_release_directory=str(FAMILY_RELEASE),
            crosspath_release_directory=str(CROSSPATH_RELEASE)))
    A1_PACKAGE.publish_package(
        package_document, package_assignments, str(a1_archive))
    package = A1_PACKAGE.load_package(
        str(a1_archive), package_document["package_id"])
    portable_archive = _portable_attempt_assignments(a1_archive, package)
    construction = A1_SOURCE.execute_construction_membership(
        package, environment=environment)
    primary = A1_PRIMARY.execute_primary_qualification(
        construction, environment=environment)
    _progress(PHASES[3], "RETURNED", 4)

    _progress(PHASES[4], "STARTED", 5)
    independent_c6 = A1_C6.execute_independent_c6(
        primary, environment=environment)
    c6 = A1_C6_ASSURANCE.execute_c6_assurance(primary, independent_c6)
    _progress(PHASES[4], "RETURNED", 5)

    _progress(PHASES[5], "STARTED", 6)
    c7 = A1_C7.execute_independent_c7(c6, environment=environment)
    handoff = A1_HANDOFF.compile_verified_category_handoff(c7)
    a1 = A1_TRANSITIVE.build_a1_transitive_closure(
        c6, c7, handoff, portable_archive)
    _progress(PHASES[5], "RETURNED", 6)

    _progress(PHASES[6], "STARTED", 7)
    admitted = ADMISSION.build_causal_factorized_siblings_a1_admission(
        factorized, a1, sibling)
    basis = BASIS.build_causal_factorized_siblings_a1_release_basis(admitted)
    _progress(PHASES[6], "RETURNED", 7)

    _progress(PHASES[7], "STARTED", 8)
    execution = (
        QUALIFICATION.qualify_causal_factorized_siblings_a1_release_basis(
            basis, environment=environment))
    qualification = (
        QUALIFICATION.
        validate_causal_factorized_siblings_a1_release_qualification(
            execution))
    _progress(PHASES[7], "RETURNED", 8)

    _progress(PHASES[8], "STARTED", 9)
    _require_clean_detached_repository(
        repo, expected_commit, current=True)
    _require_clean_detached_repository(
        factorized_input["source_repo"],
        factorized_input["source_commit"], current=False)
    archive_result, durable_root = _archive_qualification(
        execution, work / "qualification")
    _require_clean_detached_repository(
        repo, expected_commit, current=True)
    _require_clean_detached_repository(
        factorized_input["source_repo"],
        factorized_input["source_commit"], current=False)
    _progress(PHASES[8], "RETURNED", 9)
    if durable_root != qualification:
        raise SixMemberReleaseQualificationIntegrationRejected(
            "durable qualification root differs from causal validation")

    body = qualification["body"]
    summary = {
        "schema": (
            "scientific-lane-neutral-factorized-siblings-a1-release-"
            "qualification-real-integration-observation@v1-candidate"),
        "current_commit": expected_commit,
        "factorized_source_commit": factorized_input["source_commit"],
        "factorized_outcome_id": factorized_input["outcome_id"],
        "qualification_id": qualification["qualification_id"],
        "qualification_manifest_id": archive_result["manifest_id"],
        "qualification_artifact_count": archive_result["artifact_count"],
        "member_count": body["member_count"],
        "support_count": body["support_count"],
        "pair_proof_count": body["pair_proof_count"],
        "fresh_verification_count": body["fresh_verification_count"],
        "worker_process_count": body["worker_process_count"],
        "batch_count": body["batch_count"],
        "public_durable_reopen_passed": True,
        **{field: False for field in FALSE_AUTHORITIES},
    }
    return summary


def _parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--repo")
    parser.add_argument("--expected-commit")
    parser.add_argument("--factorized-revalidation-root")
    parser.add_argument("--factorized-source-repo")
    parser.add_argument("--work-directory")
    return parser


def main(argv=None):
    parser = _parser()
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print(
            "six-member fresh-verifier real integration: UNRUN "
            "(explicit --run-real required)")
        return 0
    required = (
        "repo", "expected_commit", "factorized_revalidation_root",
        "factorized_source_repo", "work_directory")
    missing = [name for name in required if getattr(arguments, name) is None]
    if missing:
        parser.error("--run-real requires " + ", ".join(
            "--" + name.replace("_", "-") for name in missing))
    summary = run_real(
        repo=arguments.repo, expected_commit=arguments.expected_commit,
        factorized_revalidation_root=arguments.factorized_revalidation_root,
        factorized_source_repo=arguments.factorized_source_repo,
        work_directory=arguments.work_directory)
    print(CI.canonical_json(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
