#!/usr/bin/env python3
"""Exact source-blind solver profile for proposer-v2 experiments.

The existing causal proposer deliberately scrubs every theory-boundary
environment variable.  Passing a reviewed profile through that interface is
therefore ineffective.  This additive module defines the intended v2 order:
scrub the ambient environment first, then install one exact reviewed profile.

It launches nothing and grants no scientific authority.  The frozen profile
document is an operational input for a future versioned proposer session and
for no-authority single-ring performance experiments.
"""

from __future__ import annotations

import hashlib
import os
from typing import Any

import canonical_identity as CI
import braided_campaign as BRAIDED
import discovery_campaign as CAMPAIGN
import production_specs as PRODUCTION


PROFILE_SCHEMA = "causal-proposal-solver-profile@v2-candidate"
PROFILE_NAME = "reviewed-exact-scalar-fr-presolve@v2-candidate"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REGISTRY_PATH = os.path.join(_HERE, "theory_boundary_registry.json")
_REGISTRY_RAW = open(_REGISTRY_PATH, "rb").read()
_REGISTRY = CI.loads_exact_json(_REGISTRY_RAW.decode("utf-8"))

_PROFILE_ITEMS = tuple(sorted(PRODUCTION.SOLVER_ENVIRONMENT.items()))
if dict(_PROFILE_ITEMS) != BRAIDED.FROZEN_SOLVER_ENVIRONMENT:
    raise RuntimeError("reviewed solver profiles do not agree exactly")
if len(_PROFILE_ITEMS) != 14:
    raise RuntimeError("reviewed solver profile changed cardinality")

_THEORY_CONTROLS = tuple(sorted({
    control
    for entry in _REGISTRY["entries"]
    for control in entry["controls"]
}))
_SCRUB_KEYS = tuple(sorted(
    set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) |
    set(CAMPAIGN.PRIOR_PRODUCT_ENVIRONMENT) |
    set(_THEORY_CONTROLS)))
_PROFILE_DIGEST = hashlib.sha256(CI.canonical_bytes([
    "autotqft-causal-proposal-solver-profile@v2", list(_PROFILE_ITEMS),
])).hexdigest()
_REGISTRY_DIGEST = hashlib.sha256(_REGISTRY_RAW).hexdigest()

_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority",
    "categorifiability_authority",
    "category_validity_authority",
    "candidate_search_completeness_authority",
    "category_equivalence_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
)


class CausalProposalProfileRejected(ValueError):
    """The environment or profile document changed exact contract."""


def _profile_document(
        _items: tuple[tuple[str, str], ...] = _PROFILE_ITEMS,
        _profile_digest: str = _PROFILE_DIGEST,
        _registry_digest: str = _REGISTRY_DIGEST,
        _control_count: int = len(_THEORY_CONTROLS)) -> dict[str, Any]:
    body: dict[str, Any] = {
        "schema": PROFILE_SCHEMA,
        "profile": PROFILE_NAME,
        "solver_environment": dict(_items),
        "solver_environment_sha256": _profile_digest,
        "theory_boundary_registry_sha256": _registry_digest,
        "theory_boundary_control_count": _control_count,
        "ambient_scrub_precedes_exact_profile_install": True,
        "source_blind": True,
        "solver_executed": False,
        "verifier_executed": False,
    }
    body.update({field: False for field in _FALSE_AUTHORITY_FIELDS})
    return body


def validate_profile_document(
        document: dict[str, Any],
        _expected: bytes = CI.canonical_bytes(_profile_document()),
        ) -> dict[str, Any]:
    if type(document) is not dict or CI.canonical_bytes(document) != _expected:
        raise CausalProposalProfileRejected(
            "causal proposer solver profile changed exact content")
    return document


def profile_document() -> dict[str, Any]:
    """Return the frozen, authority-false operational profile document."""
    return validate_profile_document(_profile_document())


def build_profiled_environment(
        environment: dict[str, str],
        _scrub_keys: tuple[str, ...] = _SCRUB_KEYS,
        _profile_items: tuple[tuple[str, str], ...] = _PROFILE_ITEMS,
        ) -> dict[str, str]:
    """Scrub ambient controls, then install the exact reviewed profile."""
    if (
            type(environment) is not dict or
            any(type(key) is not str or type(value) is not str
                for key, value in environment.items())):
        raise CausalProposalProfileRejected(
            "causal proposer environment is not an exact string mapping")
    clean = dict(environment)
    for key in _scrub_keys:
        clean.pop(key, None)
    clean.update(_profile_items)
    return clean


def validate_profiled_environment(
        environment: dict[str, str],
        _scrub_keys: tuple[str, ...] = _SCRUB_KEYS,
        _profile_items: tuple[tuple[str, str], ...] = _PROFILE_ITEMS,
        ) -> dict[str, str]:
    """Reject source controls and any drift in the installed profile."""
    if (
            type(environment) is not dict or
            any(type(key) is not str or type(value) is not str
                for key, value in environment.items())):
        raise CausalProposalProfileRejected(
            "profiled environment is not an exact string mapping")
    profile = dict(_profile_items)
    if any(environment.get(key) != value for key, value in _profile_items):
        raise CausalProposalProfileRejected(
            "profiled environment differs from the reviewed solver profile")
    forbidden = set(_scrub_keys) - set(profile)
    if any(key in environment for key in forbidden):
        raise CausalProposalProfileRejected(
            "profiled environment retains a scrubbed ambient control")
    return dict(environment)
