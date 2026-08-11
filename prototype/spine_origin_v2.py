"""Candidate-only full-category symmetry-origin binding.

The historical ``spine-origin@v1`` contract proves that a released symmetry
construction and a category-coordinate leaf resolve to the same based ring.
That is necessary provenance, but it cannot identify a fusion or braided
category.  This additive successor retains the complete v1 origin and binds it
to exact ordinary F and joint-F/R SP2 envelopes.  Validation freshly invokes a
ruleset-specific full-category adapter; equality of the based ring alone is
never accepted.

Nothing in this module releases a rule, selects a current view, writes the
product database, or establishes novelty/census completeness.
"""

import functools
import hashlib
import json
import os
import re

import jsonschema

import canonical_identity as CI
import kb_identity_v2 as K2
import spine_origin as V1


SCHEMA = "spine-origin@v2-candidate"
EVIDENCE_SCHEMA = "symmetry-coordinate-construction-origin@v2-candidate"
AUTHORITY = "candidate_full_category_bound_symmetry_origin_not_released"
BINDING_PROFILE = "complete-exact-n-f-r-and-r-to-f-parent@candidate-v1"
A1_RULESET = "a1-wzw-q6j-fr@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "spine_origin_v2_candidate.schema.json")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_SAFE_PATH = re.compile(
    r"^(?!/)(?!.*//)(?!.*(?:^|/)\.{1,2}(?:/|$))"
    r"(?!.*\\)(?!.*\/$)[^\x00]+$")


@functools.lru_cache(maxsize=1)
def _validator():
    return jsonschema.Draft202012Validator(
        json.load(open(_SCHEMA_PATH, encoding="utf-8")))


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def mint_candidate(legacy_origin, f_spine_identity, r_spine_identity):
    """Mint an authority-free v2 candidate around an exact v1 origin."""
    K2.validate_spine_identity(f_spine_identity, expected_level="F")
    K2.validate_spine_identity(r_spine_identity, expected_level="R")
    expected_f = K2.expected_f_parent_identity(r_spine_identity)
    if not CI.compare_identity_for_write(expected_f, f_spine_identity):
        raise ValueError("symmetry origin v2 R target has another F parent")
    based_ring = r_spine_identity["payload"]["based_ring_identity"]
    document = {
        "schema": SCHEMA,
        "lane": V1.SYMMETRY_LANE,
        "authority": AUTHORITY,
        "based_ring_identity_id": based_ring["id"],
        "evidence": {
            "schema": EVIDENCE_SCHEMA,
            "legacy_origin": _copy_exact(legacy_origin),
            "fusion_category_identity":
                K2.canonical_identity_reference(f_spine_identity),
            "braided_category_identity":
                K2.canonical_identity_reference(r_spine_identity),
            "binding_profile": BINDING_PROFILE,
        },
        "released_authority": False,
        "current_view_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    _validator().validate(document)
    CI.canonical_bytes(document)
    return document


def _identity_artifacts(legacy_origin, artifact_loader):
    evidence = legacy_origin["evidence"]
    expected = {
        "family_manifest": ("FM", V1.FAMILY_MANIFEST_DOMAIN),
        "family_member": ("FPM", V1.FAMILY_MEMBER_DOMAIN),
        "construction_replay": ("CR", V1.CONSTRUCTION_REPLAY_DOMAIN),
    }
    artifacts = {}
    for role, (namespace, domain) in expected.items():
        binding = evidence[role]
        if (
                not isinstance(binding, dict) or
                set(binding) != {
                    "artifact", "sha256", "canonical_identity"} or
                not isinstance(binding.get("artifact"), str) or
                not _SAFE_PATH.fullmatch(binding["artifact"]) or
                not isinstance(binding.get("sha256"), str) or
                not _SHA256.fullmatch(binding["sha256"])):
            raise ValueError(
                "symmetry origin v2 identity artifact is malformed")
        raw = artifact_loader(binding["artifact"])
        if not isinstance(raw, bytes):
            raise ValueError("symmetry origin v2 artifact loader must return bytes")
        if hashlib.sha256(raw).hexdigest() != binding["sha256"]:
            raise ValueError("symmetry origin v2 artifact digest mismatch")
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise ValueError(
                "symmetry origin v2 artifact is not canonical exact JSON") from exc
        identity = binding["canonical_identity"]
        CI.validate_identity(
            identity, expected_namespace=namespace, expected_domain=domain)
        if (
                raw != CI.canonical_bytes(document) or
                document != identity or
                raw != CI.canonical_bytes(identity)):
            raise ValueError(
                "symmetry origin v2 artifact differs from its identity")
        artifacts[role] = identity
    return artifacts


def _validate_full_result(
        result, expected_based_ring_identity,
        expected_f_spine_identity, expected_r_spine_identity):
    required = {
        "admission_grade", "based_ring_identity", "f_spine_identity",
        "r_spine_identity", "candidate_full_category_binding_established",
        "released_authority", "current_view_authority", "writer_authority",
        "product_authority",
    }
    if (
            not isinstance(result, dict) or set(result) != required or
            result["admission_grade"] != V1.FULL_CATEGORY_GRADE or
            result["candidate_full_category_binding_established"] is not True or
            any(result[field] is not False for field in (
                "released_authority", "current_view_authority",
                "writer_authority", "product_authority"))):
        raise ValueError(
            "symmetry origin v2 validator returned invalid authority")
    K2.validate_based_ring_identity(result["based_ring_identity"])
    K2.validate_spine_identity(result["f_spine_identity"], expected_level="F")
    K2.validate_spine_identity(result["r_spine_identity"], expected_level="R")
    if (
            not CI.compare_identity_for_write(
                result["based_ring_identity"], expected_based_ring_identity) or
            not CI.compare_identity_for_write(
                result["f_spine_identity"], expected_f_spine_identity) or
            not CI.compare_identity_for_write(
                result["r_spine_identity"], expected_r_spine_identity)):
        raise ValueError(
            "symmetry origin v2 validator resolved another category")
    return result


def a1_released_full_category_adapter(
        *, evidence, artifacts, expected_based_ring_identity,
        expected_f_spine_identity, expected_r_spine_identity,
        environment=None):
    """Freshly replay one released A1 member and bind its exact F/R SP2."""
    # Keep this successor adapter outside the historical A1 implementation so
    # adding the v2 candidate does not silently remint or reinterpret the
    # source-bound v1 family release.
    import symmetry_a1_s1 as A1

    committed_manifest = A1.load_manifest(os.path.join(
        _HERE, "campaigns", "symmetry_a1_s1_release_v1.json"))
    committed_manifest_identity = CI.mint_identity(
        V1.FAMILY_MANIFEST_DOMAIN, "FM", committed_manifest)
    if not CI.compare_identity_for_write(
            artifacts["family_manifest"], committed_manifest_identity):
        raise ValueError(
            "A1 S1 full-category origin uses an uncommitted family manifest")
    base = A1.released_origin_adapter(
        evidence=evidence,
        artifacts=artifacts,
        expected_based_ring_identity=expected_based_ring_identity)
    K2.validate_spine_identity(
        expected_f_spine_identity, expected_level="F")
    K2.validate_spine_identity(
        expected_r_spine_identity, expected_level="R")
    if not CI.compare_identity_for_write(
            K2.expected_f_parent_identity(expected_r_spine_identity),
            expected_f_spine_identity):
        raise ValueError(
            "A1 S1 full-category origin changed the R-to-F parent")
    candidate = artifacts[
        "construction_replay"]["payload"]["candidate"]
    spine = A1.ordinary_spine_integration(
        candidate["spec"], environment=environment)
    actual_f = spine["f_spine_identity"]
    actual_r = spine["r_spine_identity"]
    if (
            not CI.compare_identity_for_write(
                actual_f, expected_f_spine_identity) or
            not CI.compare_identity_for_write(
                actual_r, expected_r_spine_identity)):
        raise ValueError(
            "A1 S1 construction resolves to a different complete category")
    return {
        "admission_grade": A1.ADMISSION_GRADE,
        "based_ring_identity": base["based_ring_identity"],
        "f_spine_identity": actual_f,
        "r_spine_identity": actual_r,
        "candidate_full_category_binding_established": True,
        "released_authority": False,
        "current_view_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def validate_candidate(
        origin, expected_r_spine_identity, *, artifact_loader,
        l0_replay_validator, released_l0_window,
        mint_based_ring_identity, validate_based_ring_identity):
    """Validate one exact, target-bound, authority-free symmetry origin."""
    _validator().validate(origin)
    origin_before_replay = CI.canonical_bytes(origin)
    K2.validate_spine_identity(expected_r_spine_identity, expected_level="R")
    expected_f_spine_identity = K2.expected_f_parent_identity(
        expected_r_spine_identity)
    expected_based_ring_identity = expected_r_spine_identity[
        "payload"]["based_ring_identity"]
    evidence = origin["evidence"]
    legacy_origin = evidence["legacy_origin"]
    f_reference = evidence["fusion_category_identity"]
    r_reference = evidence["braided_category_identity"]
    K2.validate_identity_reference(f_reference)
    K2.validate_identity_reference(r_reference)
    K2.validate_spine_identity(
        f_reference["canonical_identity"], expected_level="F")
    K2.validate_spine_identity(
        r_reference["canonical_identity"], expected_level="R")
    if (
            not CI.compare_identity_for_write(
                f_reference["canonical_identity"],
                expected_f_spine_identity) or
            not CI.compare_identity_for_write(
                r_reference["canonical_identity"],
                expected_r_spine_identity) or
            origin["based_ring_identity_id"] !=
                expected_based_ring_identity["id"]):
        raise ValueError("symmetry origin v2 addresses another category")

    if (
            not isinstance(legacy_origin, dict) or
            set(legacy_origin) != {
                "schema", "lane", "based_ring_identity_id", "evidence"} or
            legacy_origin.get("schema") != V1.SCHEMA or
            legacy_origin.get("lane") != V1.SYMMETRY_LANE or
            not isinstance(legacy_origin.get("evidence"), dict)):
        raise ValueError("symmetry origin v2 lacks a symmetry v1 origin")
    legacy_evidence = legacy_origin["evidence"]
    if set(legacy_evidence) != {
            "schema", "construction_ruleset", "admission_grade",
            "family_manifest", "family_member", "construction_replay",
            "l0_crosscheck"}:
        raise ValueError("symmetry origin v2 has malformed v1 evidence")
    ruleset = legacy_evidence.get("construction_ruleset")
    if ruleset != A1_RULESET:
        raise ValueError(
            "symmetry origin v2 ruleset has no full-category validator")
    full_validator = a1_released_full_category_adapter
    artifacts = _identity_artifacts(legacy_origin, artifact_loader)
    if CI.canonical_bytes(origin) != origin_before_replay:
        raise ValueError("symmetry origin v2 changed during artifact loading")
    result = _validate_full_result(
        full_validator(
            evidence=_copy_exact(legacy_evidence),
            artifacts=_copy_exact(artifacts),
            expected_based_ring_identity=_copy_exact(
                expected_based_ring_identity),
            expected_f_spine_identity=_copy_exact(
                expected_f_spine_identity),
            expected_r_spine_identity=_copy_exact(
                expected_r_spine_identity)),
        expected_based_ring_identity,
        expected_f_spine_identity,
        expected_r_spine_identity)
    if CI.canonical_bytes(origin) != origin_before_replay:
        raise ValueError("symmetry origin v2 changed during category replay")
    expected_artifacts = artifacts

    # Reuse the complete v1 L0/origin validation without replaying category
    # algebra a second time.  This adapter accepts only the exact artifacts and
    # based-ring result already checked by the full-category validator above.
    def validated_v1_adapter(
            *, evidence, artifacts, expected_based_ring_identity):
        if (
                evidence != legacy_evidence or
                set(artifacts) != set((
                    "family_manifest", "family_member",
                    "construction_replay")) or
                any(not CI.compare_identity_for_write(
                    artifacts[role], expected_identity)
                    for role, expected_identity in
                    expected_artifacts.items()) or
                not CI.compare_identity_for_write(
                    expected_based_ring_identity,
                    result["based_ring_identity"])):
            raise ValueError("symmetry origin v2 changed its v1 evidence")
        return {
            "admission_grade": result["admission_grade"],
            "based_ring_identity": result["based_ring_identity"],
        }

    V1.validate_spine_origin(
        legacy_origin,
        expected_based_ring_identity,
        artifact_loader=artifact_loader,
        l0_replay_validator=l0_replay_validator,
        released_l0_window=released_l0_window,
        symmetry_validators={ruleset: validated_v1_adapter},
        mint_based_ring_identity=mint_based_ring_identity,
        validate_based_ring_identity=validate_based_ring_identity)
    if CI.canonical_bytes(origin) != origin_before_replay:
        raise ValueError("symmetry origin v2 changed during v1 replay")
    return origin
