"""Lane-neutral exact identity for one complete scalar braided category.

The caller owns the ordinary closed-object verifier and must invoke this
primitive only after that verifier has returned ``PROVED`` for the identical
frozen ``spec@v3`` bytes.  This module then performs the existing independent
logical N/F/R validity replay and the existing complete scalar SP2 orbit
identity.  It selects no coordinates, runs no solver, persists no outcome, and
grants no family, novelty, admission, release, writer, or product authority.

Keeping this exact work here prevents proposal-method experiments from owning
different copies of scalar category identity.  General matrix category
identity remains a separate unsupported capability; a presentation digest is
never substituted for it.
"""

from __future__ import annotations

import os

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import canonical_identity as CI
import solver_verifier_causal_survivor_identity as IDENTITY
import solver_verifier_proposal_adapters as PROPOSAL
import solver_verifier_scalar_spec_transport as TRANSPORT


def _logical_validity_replay(spec_raw):
    """Return logical coordinates after the existing exact validity replay."""
    try:
        spec = CI.loads_exact_json(spec_raw.decode("utf-8"))
        logical = TRANSPORT.complete_scalar_logical_coordinates(spec)
    except (KeyError, TypeError, UnicodeError, ValueError) as exc:
        raise IDENTITY.CausalSurvivorIdentityDisagreement(
            "logical N/F/R transport could not close") from exc
    try:
        n_proposition = N_ARTIFACT.build_validity_proposition(
            logical["logical_n"])
        f_proposition = F_ARTIFACT.build_validity_proposition(
            logical["logical_f"], n_proposition)
        r_proposition = R_ARTIFACT.build_validity_proposition(
            logical["logical_r"], f_proposition)
    except (OSError, RuntimeError) as exc:
        raise IDENTITY.CausalSurvivorIdentityUnavailable(
            "logical validity replay runtime is unavailable") from exc
    except (KeyError, TypeError, ValueError) as exc:
        raise IDENTITY.CausalSurvivorIdentityDisagreement(
            "logical validity replay could not close") from exc
    if (
            n_proposition["payload"]["outcome"] != "PROVED_VALID" or
            f_proposition["payload"]["outcome"] != "PROVED_VALID" or
            r_proposition["payload"]["outcome"] != "PROVED_VALID"):
        raise IDENTITY.CausalSurvivorIdentityDisagreement(
            "logical validity replay disagrees with ordinary verification")
    return logical


def validate_complete_scalar_braided_identity_kernel(spec_raw, kernel):
    """Replay exact logical validity and validate one stored SP2 kernel."""
    logical = _logical_validity_replay(spec_raw)
    IDENTITY._validate_kernel(kernel, logical["logical_r"])
    return kernel


def compute_complete_scalar_braided_identity_kernel(
        spec_raw, environment=None, *, stage_observer=None):
    """Replay logical validity and return the complete scalar SP2 kernel.

    ``stage_observer`` is a verdict-inert test/telemetry hook called exactly
    once, immediately before the SP2 kernel is invoked.  Observer failure is
    intentionally not swallowed here: callers that use it for exact stage
    accounting must detect a broken accounting contract.
    """
    forbidden = set(PROPOSAL.CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | {
        "KB_DIR"}
    if any(os.environ.get(name, "").strip() for name in forbidden):
        raise IDENTITY.CausalSurvivorIdentityUnavailable(
            "ambient source-firewall controls must be absent for logical replay")
    clean = PROPOSAL._scrubbed_environment(environment)
    for name in ("JULIA_BIN", "JULIA_VERIFY_PROJECT"):
        if clean.get(name, "").strip() != os.environ.get(name, "").strip():
            raise IDENTITY.CausalSurvivorIdentityUnavailable(
                "logical replay runtime must match the source-blind ambient "
                "runtime")
    logical = _logical_validity_replay(spec_raw)
    if stage_observer is not None:
        stage_observer("IDENTITY_KERNEL_INVOKED")
    kernel = IDENTITY._run_kernel(spec_raw, clean)
    IDENTITY._validate_kernel(kernel, logical["logical_r"])
    return kernel


def compute_complete_scalar_braided_identity(
        spec_raw, environment=None, *, stage_observer=None):
    """Replay logical validity and return the complete scalar SP2 subject."""
    kernel = compute_complete_scalar_braided_identity_kernel(
        spec_raw, environment, stage_observer=stage_observer)
    return kernel["semantic_subject"]
