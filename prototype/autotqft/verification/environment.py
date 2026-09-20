"""Source-blind environment boundary shared by exact verification stages."""

from __future__ import annotations

import os
from pathlib import Path

from autotqft.evidence import exact_json as CI


EXTERNAL_SOURCE_ENVIRONMENT = frozenset({
    "AUTOTQFT_EXTERNAL_DB_ROOT",
    "ANYONWIKI_DIR",
    "GANNONHOEHN_DIR",
    "KAC_ARCHIVE",
    "KAC_BIN",
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
})
PRIOR_PRODUCT_ENVIRONMENT = frozenset({"KB_DIR"})
_PROTOTYPE = Path(__file__).resolve().parents[2]
_REGISTRY = _PROTOTYPE / "theory_boundary_registry.json"


def theory_control_environment(registry_raw=None):
    """Return declared scientific inputs, excluding the stderr-only switch."""
    try:
        if registry_raw is None:
            registry_raw = _REGISTRY.read_bytes()
        if not isinstance(registry_raw, bytes):
            raise TypeError("theory registry is not frozen bytes")
        registry = CI.loads_exact_json(registry_raw.decode("utf-8"))
        return frozenset(
            control
            for entry in registry["entries"]
            for control in entry["controls"]
            if control != "AUTOTQFT_REPLAY_DEBUG")
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise ValueError("theory control firewall registry is unavailable") \
            from exc


def scrub_source_blind(environment=None, *, registry_raw=None):
    """Remove external-source, prior-product, and theory-control inputs."""
    clean = dict(os.environ if environment is None else environment)
    forbidden = (
        EXTERNAL_SOURCE_ENVIRONMENT |
        PRIOR_PRODUCT_ENVIRONMENT |
        theory_control_environment(registry_raw))
    for name in forbidden:
        clean.pop(name, None)
    return clean
