"""Materialize the complete flat current subject/artifact candidate.

This is an explicit historical extraction tool. It reads one fixed effective
v12 artifact without importing its predecessor Python modules. The separately
owned G4 differential reconstructs that chain and proves complete projection
equality.
"""

import hashlib
import os
import tempfile

import canonical_identity as CI
import identity_domain_registry_current_candidate as IDENTITIES


SCHEMA = "atlas-subject-artifact-current-registry@v1-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-subject-artifacts@current-candidate-2")
AUTHORITY = (
    "flat_complete_effective_subject_artifact_contract_no_verdict_no_writer")
OUTPUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "atlas_subject_artifact_current_candidate.json")
_SOURCE_NAME = "atlas_subject_artifact_effective_v12_candidate.json"
_SOURCE_SHA256 = (
    "76459909e8d3735e84856523d9841b73fcba7a82fe070ec9afd773dc1903eca7")
_PROJECTED_FIELDS = (
    "artifact_bindings", "artifact_record_identity_profiles",
    "subject_bindings", "subject_default_artifacts",
    "profile_artifact_policies", "legacy_compatibility_dispositions",
    "open_requirements",
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _load_effective_source():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), _SOURCE_NAME)
    with open(path, "rb") as handle:
        raw = handle.read()
    if hashlib.sha256(raw).hexdigest() != _SOURCE_SHA256:
        raise RuntimeError("historical effective subject artifact bytes changed")
    document = CI.loads_exact_json(raw.decode("utf-8"))
    if raw != CI.canonical_bytes(document) + b"\n":
        raise RuntimeError(
            "historical effective subject artifact is not canonical")
    return document


def _profile_selectors(value, selectors):
    if isinstance(value, dict):
        required = {
            "object_kind", "identity_profile", "equivalence_ruleset"}
        if required.issubset(value):
            selector = {key: value[key] for key in sorted(required)}
            if "canonicalizer" in value:
                selector["canonicalizer"] = value["canonicalizer"]
            key = (
                selector["object_kind"], selector["identity_profile"],
                selector["equivalence_ruleset"],
                selector.get("canonicalizer", CI.CANONICALIZER),
            )
            prior = selectors.get(key)
            if prior is not None and prior != selector:
                raise RuntimeError("subject/artifact identity selector collision")
            selectors[key] = selector
        for child in value.values():
            _profile_selectors(child, selectors)
    elif isinstance(value, list):
        for child in value:
            _profile_selectors(child, selectors)


def expected_document():
    historical = _load_effective_source()
    identities = IDENTITIES.open_default_current_identity_registry()
    projection = {
        field: _copy_exact(historical[field]) for field in _PROJECTED_FIELDS}
    selectors = {}
    for value in projection.values():
        _profile_selectors(value, selectors)
    identities.resolve_profiles(list(selectors.values()))
    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "proposal-only",
        "authority": AUTHORITY,
        "identity_domain_registry": identities.artifact_reference,
        **projection,
        "contract_semantics": (
            "complete_effective_v12_projection_without_runtime_predecessor"),
        "historical_source_chain_required_at_runtime": False,
        "scientific_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "migration_authority": False,
        "compatibility_authority": False,
    }


def main():
    raw = CI.canonical_bytes(expected_document()) + b"\n"
    directory = os.path.dirname(OUTPUT)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".atlas-subject-artifact-current-", suffix=".tmp",
        dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, OUTPUT)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
