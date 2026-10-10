"""Record the actual Python or configured Julia/Singular exact runtime."""

from __future__ import annotations

import hashlib
import math
from pathlib import Path
import platform as python_platform
import sys
import time
from decimal import Decimal, InvalidOperation

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.backends import julia_process as PROCESS


SCHEMA = "exact-runtime-attestation@v1"
OBSERVATION_CONTEXT = "single_closed_presentation_primary_process"
INDEPENDENT_C7_CONTEXT = "cr1_independent_c7_process"
INDEPENDENT_C7_SCHEMA = "exact-runtime-attestation@v3"
PYTHON_CONTEXTS = {OBSERVATION_CONTEXT, "braided_child_from_fusion_parent_process"}
REQUIRED_KEYS = {
    "python_runtime", "julia_runtime", "oscar_environment",
    "singular_runtime", "platform", "thread_environment",
    "resource_controls",
}
_PROTOTYPE = Path(__file__).resolve().parents[2]
REPO = _PROTOTYPE.parent
_SCHEMA_PATH = (
    _PROTOTYPE / "schemas" / "exact_runtime_attestation_v1.schema.json")
_PROBE = _PROTOTYPE / "jl" / "exact_runtime_probe.jl"
_UNOBSERVED = object()


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _attestation_id(body, observation_context):
    independent = observation_context == INDEPENDENT_C7_CONTEXT
    prefix = "exact-runtime-attestation-v3-sha256:" if independent else "exact-runtime-attestation-sha256:"
    schema = INDEPENDENT_C7_SCHEMA if independent else SCHEMA
    return prefix + _sha256(
        b"autoTQFT\0" + schema.encode("utf-8") + b"\0" +
        CI.canonical_bytes({
            "observation_context": observation_context,
            "body": body,
        }))


def bind_observation(body, observation_context):
    """Frame the same observed body for a context; do not measure or validate.

    Shared-process contexts may bind one observation independently. This is
    neither another process observation nor a reusable verification result.
    """
    body = CI.loads_exact_json(CI.canonical_json(body))
    schema = INDEPENDENT_C7_SCHEMA if observation_context == INDEPENDENT_C7_CONTEXT else SCHEMA
    return {"schema": schema, "observation_context": observation_context,
            "attestation_id": _attestation_id(body, observation_context), "body": body}


def _resource_controls(operational_timeout_seconds):
    if operational_timeout_seconds is not None and (
            isinstance(operational_timeout_seconds, bool) or
            not isinstance(operational_timeout_seconds, (int, float)) or
            not math.isfinite(operational_timeout_seconds) or operational_timeout_seconds <= 0):
        raise ValueError("operational timeout must be a finite positive number or absent")
    return {
        "wall_time_seconds": "DISABLED" if operational_timeout_seconds is None else
            format(operational_timeout_seconds, ".17g"),
        "memory_limit": "NOT_INSTALLED",
        "semantics": "operational_only_nonterminal_on_exhaustion",
    }


def _python_runtime(*, exact=False):
    observed = {"implementation": "CPython", "version": python_platform.python_version()}
    if exact:
        import sympy
        from importlib.metadata import version
        from sympy.external.gmpy import GROUND_TYPES
        observed["exact_packages"] = {"sympy": sympy.__version__,
            "ground_types": GROUND_TYPES, "python_flint": version("python-flint")}
    return observed


def _validate(document, repo, expected_context, required_keys, require_live_runtime):
    schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
    expected_schema = SCHEMA
    if expected_context == INDEPENDENT_C7_CONTEXT:
        # C7 keeps its original wire format, but shares the complete native-body
        # checks. Only an explicitly C7-scoped consumer accepts this envelope.
        overlay = CI.loads_exact_json((_SCHEMA_PATH.parent /
            "exact_runtime_attestation_v3.schema.json").read_text(encoding="utf-8"))
        for key in ("schema", "attestation_id", "observation_context"):
            schema["properties"][key] = overlay["properties"][key]
        expected_schema = INDEPENDENT_C7_SCHEMA
    jsonschema.Draft202012Validator(schema).validate(document)
    if (
            document["schema"] != expected_schema or
            (expected_context is not None and
             document["observation_context"] != expected_context) or
            len(required_keys) != len(REQUIRED_KEYS) or set(required_keys) != REQUIRED_KEYS or
            set(document["body"]) != REQUIRED_KEYS or
            document["attestation_id"] != _attestation_id(
                document["body"], document["observation_context"])):
        raise ValueError("exact runtime attestation contract changed")
    body = document["body"]
    environment = body["oscar_environment"]
    singular = body["singular_runtime"]
    wall_time = body["resource_controls"]["wall_time_seconds"]
    python_only = body["julia_runtime"] is None
    if python_only:
        if (environment is not None or singular is not None or
                body["thread_environment"]["julia_threads"] is not None or
                "exact_packages" not in body["python_runtime"] or
                document["observation_context"] not in PYTHON_CONTEXTS or
                wall_time != "DISABLED"):
            raise ValueError("Python-only observation is not a qualified local runtime")
    else:
        if environment is None or singular is None or body["thread_environment"]["julia_threads"] is None:
            raise ValueError("native runtime observation is incomplete")
        # A manifest's resolver versions and the actual loaded versions are
        # observations, not a second package-qualification gate. A Julia patch
        # update or an unused installed package does not change a proof subject.
        if singular["julia_package_version"] != environment["package_versions"]["Singular"]["runtime"]:
            raise ValueError("Singular runtime disagrees with its recorded package version")
    if wall_time != "DISABLED":
        try:
            timeout = Decimal(wall_time)
        except InvalidOperation as exc:
            raise ValueError("recorded operational timeout is invalid") from exc
        if not timeout.is_finite() or timeout <= 0:
            raise ValueError("recorded operational timeout must be positive")
    if require_live_runtime and (sys.implementation.name != "cpython" or
            body["python_runtime"] != _python_runtime(exact="exact_packages" in body["python_runtime"])):
        raise ValueError("exact runtime differs from its producing Python")
    return document


def observe(environment, *, repo=REPO, observation_context=OBSERVATION_CONTEXT,
            operational_timeout_seconds=None, python_exact=False, native_observation=_UNOBSERVED,
            bind_dependencies=False):
    """Observe the selected verifier's runtime, not unused installed backends.

    ``python_exact`` is selected only after the complete scalar input fits the
    qualified Python arithmetic domain. It is not a missing-Julia fallback.
    Native fields are null when unused; completed native observations retain
    their original meaning and never require today's installed environment.
    A native worker may supply its own observation; the same complete checks
    then bind the actual executing process without a separate probe process.
    A requested wall budget includes command resolution and the probe itself;
    exhaustion raises an operational nonresult, never an attestation.
    Only attempt resume requests ``bind_dependencies``: the same native probe
    also hashes Julia's actual selected dependency files, without Python
    guessing their names or adding current-environment checks to result reads.
    """
    started = time.monotonic()
    schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
    if (observation_context != INDEPENDENT_C7_CONTEXT and
            observation_context not in schema["properties"]["observation_context"]["enum"]):
        raise ValueError("unsupported exact-runtime observation context")
    controls = _resource_controls(operational_timeout_seconds)
    deadline = None if operational_timeout_seconds is None else started + operational_timeout_seconds
    if python_exact:
        if bind_dependencies:
            raise ValueError("Julia dependency binding requires a native runtime")
        if native_observation is not _UNOBSERVED:
            raise ValueError("Python exact observation cannot carry a native body")
        if observation_context not in PYTHON_CONTEXTS or operational_timeout_seconds is not None:
            raise ValueError("Python exact observation requires a qualified unbounded local context")
        thread_names = schema["properties"]["body"]["properties"][
            "thread_environment"]["properties"]["variables"]["required"]
        body = {
            "python_runtime": _python_runtime(exact=True),
            "julia_runtime": None, "oscar_environment": None, "singular_runtime": None,
            "platform": {"kernel": python_platform.system(),
                         "architecture": python_platform.machine(),
                         "word_size_bits": 64 if sys.maxsize > 2**32 else 32},
            "thread_environment": {"julia_threads": None,
                "variables": {name: environment.get(name, "UNSET") for name in thread_names}},
            "resource_controls": controls,
        }
        return validate_live(bind_observation(body, observation_context),
                             repo=repo, expected_context=observation_context)
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise ValueError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for attestation")
    observation = native_observation
    if observation is _UNOBSERVED:
        arguments = ["--bind-dependencies"] if bind_dependencies else []
        command = PROCESS.configured_julia_command(environment, _PROBE, *arguments,
                                                   repo=repo, deadline=deadline)
        completed = PROCESS.capture_process(command, repo=repo, environment=environment,
                                            deadline=deadline, text=True)
        if completed.returncode != 0:
            raise ValueError("exact Julia runtime probe failed: " +
                             PROCESS.process_failure_detail(completed.returncode, completed.stderr))
        try:
            observation = CI.loads_exact_json(completed.stdout)
        except (TypeError, ValueError) as exc:
            raise ValueError("exact Julia runtime probe did not emit exact JSON") from exc
    if not isinstance(observation, dict) or set(observation) != REQUIRED_KEYS - {
            "python_runtime", "resource_controls"}:
        raise ValueError("exact Julia runtime probe fields changed")
    body = {
        "python_runtime": _python_runtime(exact=python_exact),
        **observation,
        "resource_controls": controls,
    }
    try:
        document = validate_live(bind_observation(body, observation_context),
                                 repo=repo, expected_context=observation_context)
    except jsonschema.ValidationError as exc:
        raise ValueError("executing native runtime observation is invalid") from exc
    if bind_dependencies and not all(name in document["body"]["oscar_environment"] for name in
            ("project_toml_sha256", "manifest_toml_sha256")):
        raise ValueError("selected Julia dependency binding is absent")
    return document


def validate_recorded(document, *, repo=REPO, expected_context=None, required_keys=REQUIRED_KEYS):
    """Check recorded integrity/consistency, not today's installed environment.

    The retaining consumer checks the artifact's recorded reference and source
    closure. This provenance check does not authorize execution or attempt reuse.
    ``repo`` remains an accepted argument for existing readers, but is not read.
    """
    return _validate(document, repo, expected_context, required_keys, False)


def validate_live(document, *, repo=REPO, expected_context=None, required_keys=REQUIRED_KEYS):
    """Check a fresh observation, not equality with today\'s repository files."""
    return _validate(document, repo, expected_context, required_keys, True)
