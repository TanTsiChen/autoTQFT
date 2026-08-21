#!/usr/bin/env python3
"""Default-unrun rank-four external-action integration scaffold.

The CLI is intentionally present before the expensive rank-four discovery
run so its operational inputs and opt-in boundary can be reviewed in advance.
It cannot run science or create an output while the exact rank-four result is
unregistered.  The inactive adapter gate is evaluated before any candidate,
reference, invariant-root, or output path is opened.

A later activation must preserve this CLI boundary, register the exact real
result and derived occurrence denominator, and route through the reviewed
adapter-aware action successor.  The existing rank-three registration is
never accepted as a substitute.
"""

from __future__ import annotations

import argparse
import os

import solver_verifier_bounded_rank4_candidate_batch as RANK4_BATCH


IMPORTED_REPO = RANK4_BATCH.REPO

_PRODUCTION_REQUIRE_REPOSITORY = RANK4_BATCH._require_repository
_PRODUCTION_REQUIRE_REGISTRATION = (
    RANK4_BATCH.require_activated_registration)
_PRODUCTION_RUN_REGISTERED_ACTION = RANK4_BATCH.run_registered_action
_PRODUCTION_VALIDATE_REGISTERED_DOSSIER = (
    RANK4_BATCH.validate_registered_dossier)
_PRODUCTION_EXTERNAL_CALLPOINTS = (
    _PRODUCTION_REQUIRE_REPOSITORY,
    _PRODUCTION_REQUIRE_REGISTRATION,
    _PRODUCTION_RUN_REGISTERED_ACTION,
    _PRODUCTION_VALIDATE_REGISTERED_DOSSIER,
)


class BoundedRank4ThreeDatabaseActionIntegrationRejected(ValueError):
    """The inactive real-action CLI or production binding is malformed."""


def _require_production_callpoints(
        _expected=_PRODUCTION_EXTERNAL_CALLPOINTS) -> None:
    current = (
        RANK4_BATCH._require_repository,
        RANK4_BATCH.require_activated_registration,
        RANK4_BATCH.run_registered_action,
        RANK4_BATCH.validate_registered_dossier,
    )
    aliases = (
        _PRODUCTION_REQUIRE_REPOSITORY,
        _PRODUCTION_REQUIRE_REGISTRATION,
        _PRODUCTION_RUN_REGISTERED_ACTION,
        _PRODUCTION_VALIDATE_REGISTERED_DOSSIER,
    )
    if (
            len(current) != len(_expected) or
            len(aliases) != len(_expected) or
            any(actual is not expected for actual, expected in zip(
                current, _expected)) or
            any(alias is not expected for alias, expected in zip(
                aliases, _expected))):
        raise BoundedRank4ThreeDatabaseActionIntegrationRejected(
            "rank-four action integration callpoint binding changed")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=(
        "run the future exact rank-four candidate x three-database action"))
    parser.add_argument("--candidate-result-root", required=True)
    parser.add_argument("--reference-scope", required=True)
    parser.add_argument("--anyonwiki-artifact-root", required=True)
    parser.add_argument("--gannon-hoehn-artifact-root", required=True)
    parser.add_argument("--kac-artifact-root", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--repo", default=IMPORTED_REPO)
    parser.add_argument("--run-real-rank4-actions", action="store_true")
    arguments = parser.parse_args(argv)
    if not arguments.run_real_rank4_actions:
        raise BoundedRank4ThreeDatabaseActionIntegrationRejected(
            "real rank-four actions require --run-real-rank4-actions")
    _require_production_callpoints()
    repo = _PRODUCTION_REQUIRE_REPOSITORY(arguments.repo)

    # This is deliberately the first scientific/operational gate.  It is
    # typed-unavailable at the current checkpoint, so none of the user paths
    # below is opened and no output directory is created.
    _PRODUCTION_REQUIRE_REGISTRATION(repo=repo)

    # Unreachable until a later reviewed activation replaces the exact
    # registration and adapter-aware executor together.  Keeping the complete
    # input surface here prevents an activation from silently narrowing the
    # three-source action contract.
    candidate_result_path = os.path.join(
        arguments.candidate_result_root, RANK4_BATCH.RANK4.RESULT_FILE)
    artifact_roots = {
        "anyonwiki": arguments.anyonwiki_artifact_root,
        "gannon_hoehn": arguments.gannon_hoehn_artifact_root,
        "kac": arguments.kac_artifact_root,
    }
    document = _PRODUCTION_RUN_REGISTERED_ACTION(
        candidate_result_path=candidate_result_path,
        candidate_result_root=arguments.candidate_result_root,
        reference_scope_path=arguments.reference_scope,
        artifact_roots=artifact_roots,
        output_path=os.path.join(
            arguments.output_dir, RANK4_BATCH.ACTION.DOSSIER_FILE),
        repo=repo)
    validated = _PRODUCTION_VALIDATE_REGISTERED_DOSSIER(
        document,
        candidate_result_path=candidate_result_path,
        candidate_result_root=arguments.candidate_result_root,
        reference_scope_path=arguments.reference_scope,
        artifact_roots=artifact_roots,
        repo=repo)
    if validated != document:
        raise BoundedRank4ThreeDatabaseActionIntegrationRejected(
            "rank-four durable action validation changed the dossier")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
