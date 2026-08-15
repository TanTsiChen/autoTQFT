"""Focused deterministic-receipt boundary checks for admission v1/v2/v3.

The fixtures are deliberately synthetic and grant no scientific authority.
They test only the exact ordering contract: a valid deterministic receipt
reaches its still-mandatory assurance replay, while a changed but internally
rehash-consistent receipt is rejected before that replay starts.  Native
category replay remains in the separate scientific integration verticals.
"""

import copy
import importlib
import sys
import types

import atlas_record_engine as RECORD_ENGINE
import canonical_identity as CI


# Admission v1 imports the complete based-ring evidence implementation even
# though the receipt-ordering path touches it only after the boundary tested
# here.  Substitute its interface before loading the production admission
# module; the full E3 implementation remains covered by its own verticals.
_PACKAGE_STUB = types.ModuleType("based_ring_canonical_evidence_package")
_PACKAGE_STUB.MANIFEST_SCHEMA = "synthetic-package-manifest@v1"
_PACKAGE_STUB.MANIFEST_AUTHORITY = "synthetic-no-authority"
_PACKAGE_STUB.PackageEvidenceRejected = type(
    "PackageEvidenceRejected", (ValueError,), {})
_PACKAGE_STUB.PackageLocatorUnresolved = type(
    "PackageLocatorUnresolved", (RuntimeError,), {})
_PACKAGE_STUB.validate_package_members = lambda *_args, **_kwargs: None
sys.modules["based_ring_canonical_evidence_package"] = _PACKAGE_STUB

_BASED_RING_STUB = types.ModuleType("based_ring_canonical_release_candidate")
_BASED_RING_STUB.E3_ROUTE = "synthetic-e3-route"
_BASED_RING_STUB.E3_PROFILE = "synthetic-e3-profile"
_BASED_RING_STUB.ReleaseCandidateEvidenceRejected = type(
    "ReleaseCandidateEvidenceRejected", (ValueError,), {})
_BASED_RING_STUB.ReleaseCandidateUnresolved = type(
    "ReleaseCandidateUnresolved", (RuntimeError,), {})
_BASED_RING_STUB.resolve_based_ring_subject = lambda *_args, **_kwargs: None
sys.modules["based_ring_canonical_release_candidate"] = _BASED_RING_STUB

SUPPORT_V1 = importlib.import_module("atlas_support_record_v1")
ADMISSION_V1 = importlib.import_module("atlas_successor_admission_v1")


# ``atlas_support_record_v2`` imports the full F/R context registry only to
# bind these constants at module definition time.  That registry closure has
# its own scientific tests; importing it here would replay every predecessor
# registry before this control-flow test could reach the receipt boundary.
# A private module stub therefore supplies only the constants needed to load
# the production admission modules.  No context result is minted or accepted
# in this synthetic test.
_CONTEXT_STUB = types.ModuleType("atlas_fr_context_subject")
_CONTEXT_STUB.RESULT_BODY_SCHEMA = (
    "atlas-context-bound-subject-resolution-result-body@v1")
_CONTEXT_STUB.F_SCOPE = "fusion_category_scalar_with_based_ring_context"
_CONTEXT_STUB.R_SCOPE = (
    "braided_fusion_category_scalar_with_based_ring_context")
_CONTEXT_STUB.validate_resolution_result = lambda *_args, **_kwargs: None
sys.modules["atlas_fr_context_subject"] = _CONTEXT_STUB

ADMISSION_V2 = importlib.import_module("atlas_successor_admission_v2")
ADMISSION_V3 = importlib.import_module("atlas_successor_admission_v3")
CLAIMS = importlib.import_module("atlas_successor_claim_v1")
SUPPORT_V2 = importlib.import_module("atlas_support_record_v2")


def _profile_entry(label, namespace):
    return {
        "domain": (
            "autotqft.test.admission-deterministic-boundary.profile.%s@v1" %
            label),
        "namespace": namespace,
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": CI.DIGEST_ALGORITHM,
    }


def _profile_selector(entries):
    def select(profile):
        return entries[profile["identity_profile"]]
    return select


def _install_synthetic_profiles():
    """Isolate this control-flow test from versioned registry replay.

    Registry closure and exact production profile binding have their own tests.
    Replaying the complete predecessor registry chain here would test that
    unrelated proposition again before reaching the receipt boundary.
    """
    replacements = [
        # Interchange-schema conformance is tested independently.  Keeping it
        # out of this fixture avoids recursively walking the same expanded
        # identity DAG before and after the ordering check under test.
        (ADMISSION_V1, "_load_schema", lambda: {}),
        (ADMISSION_V2, "_load_schema", lambda: {}),
        (ADMISSION_V3, "_load_schema", lambda: {}),
        (SUPPORT_V1, "_profile", _profile_selector({
            SUPPORT_V1._SUBJECT_PROFILE["identity_profile"]:
                _profile_entry("support-v1", "S1"),
        })),
        (SUPPORT_V2, "_profile_entry", lambda: _profile_entry(
            "support-v2", "S2")),
        (CLAIMS, "_profile", _profile_selector({
            CLAIMS._CLAIM_PROFILE["identity_profile"]:
                _profile_entry("claim-v1", "CL"),
        })),
        (ADMISSION_V1, "_profile", _profile_selector({
            ADMISSION_V1._ASSURANCE_PROFILE["identity_profile"]:
                _profile_entry("admission-v1-assurance", "A1"),
            ADMISSION_V1._RECEIPT_PROFILE["identity_profile"]:
                _profile_entry("admission-v1-receipt", "R1"),
        })),
        (ADMISSION_V2, "_profile", _profile_selector({
            ADMISSION_V2._ASSURANCE_PROFILE["identity_profile"]:
                _profile_entry("admission-v2-assurance", "A2"),
            ADMISSION_V2._RECEIPT_PROFILE["identity_profile"]:
                _profile_entry("admission-v2-receipt", "R2"),
        })),
        (ADMISSION_V3, "_profile", _profile_selector({
            ADMISSION_V3._ASSURANCE_PROFILE["identity_profile"]:
                _profile_entry("admission-v3-assurance", "A3"),
            ADMISSION_V3._RECEIPT_PROFILE["identity_profile"]:
                _profile_entry("admission-v3-receipt", "R3"),
        })),
    ]
    originals = []
    for module, name, replacement in replacements:
        originals.append((module, name, getattr(module, name)))
        setattr(module, name, replacement)
    return originals


def _restore_profiles(originals):
    for module, name, original in reversed(originals):
        setattr(module, name, original)


def _identity(namespace, label, payload=None):
    return CI.mint_identity(
        "autotqft.test.admission-deterministic-boundary.%s@v1" % label,
        namespace, payload if payload is not None else {"label": label})


def _reference(identity):
    return RECORD_ENGINE.identity_reference(
        identity, streaming=True, copy_identity=False)


def _remint(document, change):
    old = document["canonical_identity"]
    payload = copy.deepcopy(old["payload"])
    change(payload)
    identity = RECORD_ENGINE.mint_identity_streaming(
        old["domain"], old["namespace"], payload)
    return {
        "schema": document["schema"],
        "receipt_id": identity["id"],
        "canonical_identity": identity,
    }


def _v1_receipt():
    runtime = _identity("RT", "v1-runtime")
    dependencies = [
        _reference(_identity("SR", "v1-dependency-0")),
        _reference(_identity("SR", "v1-dependency-1")),
    ]
    record = SUPPORT_V1._mint(
        SUPPORT_V1._SUBJECT_PROFILE, {
            "schema": SUPPORT_V1.SUBJECT_BODY_SCHEMA,
            "runtime_contract": _reference(runtime),
            "support_dependencies": dependencies,
        })
    assurance = _identity("AB", "v1-assurance", {
        "target_record": _reference(record),
    })
    return ADMISSION_V1._receipt_from_assurance(record, assurance)


def _v2_receipt():
    runtime = _identity("RT", "v2-runtime")
    dependencies = [
        _reference(_identity("SR", "v2-dependency-0")),
        _reference(_identity("SR", "v2-dependency-1")),
    ]
    record = SUPPORT_V2._mint({
        "schema": SUPPORT_V2.BODY_SCHEMA,
        "runtime_contract": _reference(runtime),
        "support_dependencies": dependencies,
    })
    assurance = ADMISSION_V2._mint(
        ADMISSION_V2._ASSURANCE_PROFILE, {
            "schema": ADMISSION_V2.ASSURANCE_BODY_SCHEMA,
            "target_record": _reference(record),
        })
    return ADMISSION_V2._receipt_from_assurance(record, assurance)


def _v3_receipt():
    runtime = _identity("RT", "v3-runtime")
    dependencies = [
        _reference(_identity("SR", "v3-dependency-0")),
        _reference(_identity("SR", "v3-dependency-1")),
    ]
    claim = CLAIMS._mint(
        CLAIMS._CLAIM_PROFILE, {
            "schema": CLAIMS.BODY_SCHEMA,
            "runtime_contract": _reference(runtime),
            "assertion": {
                "support_dependencies": dependencies,
                "required_claims": [],
            },
        })
    assurance = ADMISSION_V3._mint(
        ADMISSION_V3._ASSURANCE_PROFILE, {
            "schema": ADMISSION_V3.ASSURANCE_BODY_SCHEMA,
            "target_record": _reference(claim),
        })
    return ADMISSION_V3._receipt_from_assurance(claim, assurance)


def _check_boundary(module, receipt, validator_name, label):
    execution = module.AdmissionExecutionContext(
        {}, "synthetic-julia", "synthetic-project", "synthetic-reference")
    original = getattr(module, validator_name)
    calls = {"count": 0}

    def counted(*_args, **_kwargs):
        calls["count"] += 1
        return None

    setattr(module, validator_name, counted)
    try:
        module.validate_admission_receipt(receipt, execution=execution)
        if calls["count"] != 1:
            raise AssertionError(label + " valid receipt skipped assurance replay")

        changed = _remint(
            receipt, lambda body: body["support_dependencies"].reverse()
            if "support_dependencies" in body
            else body["record_dependencies"].reverse())
        try:
            module.validate_admission_receipt(changed, execution=execution)
        except ValueError:
            pass
        else:
            raise AssertionError(label + " accepted a changed receipt")
        if calls["count"] != 1:
            raise AssertionError(label + " changed receipt reached assurance replay")
    finally:
        setattr(module, validator_name, original)

    body = receipt["canonical_identity"]["payload"]
    assert body["released_authority"] is False
    assert body["product_authority"] is False


def main():
    originals = _install_synthetic_profiles()
    try:
        _check_boundary(
            ADMISSION_V1, _v1_receipt(), "_validate_assurance_bundle", "v1")
        _check_boundary(
            ADMISSION_V2, _v2_receipt(), "_validate_assurance_bundle", "v2")
        _check_boundary(
            ADMISSION_V3, _v3_receipt(), "_validate_assurance", "v3")
    finally:
        _restore_profiles(originals)
    print(
        "atlas_admission_deterministic_boundary_test: exact valid-replay, "
        "changed-receipt fail-before-replay, and no-authority controls passed")


if __name__ == "__main__":
    main()
