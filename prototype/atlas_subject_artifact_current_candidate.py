"""Self-contained complete current subject/artifact-registry candidate.

The exact flat artifact preserves the complete effective-v12 semantic
projection while its ordinary loader imports no subject-registry or numbered
identity-registry predecessor. It is proposal-only and grants no downstream,
migration, or compatibility authority.
"""

import functools
import hashlib
import os
import types

import canonical_identity as CI
import identity_domain_registry_current_candidate as IDENTITIES


SCHEMA = "atlas-subject-artifact-current-registry@v1-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-subject-artifacts@current-candidate-2")
AUTHORITY = (
    "flat_complete_effective_subject_artifact_contract_no_verdict_no_writer")
REGISTRY_SHA256 = (
    "b053a985733859f57c7cc9bb71612eca58fbb1cea281b86e31739965dffa9e04")
ARTIFACT_BINDING_COUNT = 8
ARTIFACT_RECORD_PROFILE_COUNT = 8
SUBJECT_BINDING_COUNT = 10
SUBJECT_DEFAULT_COUNT = 10
PROFILE_POLICY_COUNT = 9
LEGACY_DISPOSITION_COUNT = 5
OPEN_REQUIREMENT_COUNT = 21
IDENTITY_PROFILE_COUNT = 37
ARTIFACT_ID_PREFIX = "atlas-subject-artifact-current-sha256-"
EXPECTED_ARTIFACT_IDS = (
    "balanced_coordinates",
    "based_ring_equivalence_context",
    "compatible_unitary_metric",
    "f_coordinates",
    "n_coordinates",
    "pivotal_coordinates",
    "r_coordinates",
    "scientific_edge_witness",
)
EXPECTED_SUBJECT_IDS = (
    "balanced_child", "based_ring", "braided_parent",
    "construction_presentation", "fusion_parent", "pivotal_child",
    "ribbon_child", "scientific_edge_key", "spherical_child",
    "theorem_domain",
)
EXPECTED_POLICY_IDS = (
    "balanced_braided_fusion_category", "braided_fusion_category",
    "compatible_unitary_ribbon_category", "fusion_category",
    "modular_category", "pivotal_fusion_category",
    "ribbon_fusion_category", "spherical_fusion_category",
    "unitary_modular_tensor_category",
)
EXPECTED_LEGACY_IDS = (
    "balanced_coordinates", "f_coordinates", "n_coordinates",
    "pivotal_coordinates", "r_coordinates",
)
DEFAULT_REGISTRY = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "atlas_subject_artifact_current_candidate.json")

_FIELDS = {
    "schema", "registry_version", "activation", "authority",
    "identity_domain_registry", "artifact_bindings",
    "artifact_record_identity_profiles", "subject_bindings",
    "subject_default_artifacts", "profile_artifact_policies",
    "legacy_compatibility_dispositions", "open_requirements",
    "contract_semantics", "historical_source_chain_required_at_runtime",
    "scientific_authority", "admission_authority", "release_authority",
    "writer_authority", "product_authority", "migration_authority",
    "compatibility_authority",
}


class CurrentSubjectArtifactRegistryRejected(ValueError):
    """The flat current subject/artifact registry failed closed."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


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
                raise CurrentSubjectArtifactRegistryRejected(
                    "subject/artifact identity selector collision")
            selectors[key] = selector
        for child in value.values():
            _profile_selectors(child, selectors)
    elif isinstance(value, list):
        for child in value:
            _profile_selectors(child, selectors)


def _index_rows(rows, expected_ids, label):
    if (
            not isinstance(rows, list) or
            tuple(row.get("id") for row in rows) != expected_ids or
            len({row["id"] for row in rows}) != len(rows)):
        raise CurrentSubjectArtifactRegistryRejected(
            "current subject/artifact " + label + " changed")
    return {row["id"]: row for row in rows}


def _validate_semantic_projection(document):
    artifacts = _index_rows(
        document["artifact_bindings"], EXPECTED_ARTIFACT_IDS,
        "artifact bindings")
    records = _index_rows(
        document["artifact_record_identity_profiles"],
        EXPECTED_ARTIFACT_IDS, "artifact record profiles")
    subjects = _index_rows(
        document["subject_bindings"], EXPECTED_SUBJECT_IDS,
        "subject bindings")
    defaults = _index_rows(
        document["subject_default_artifacts"], EXPECTED_SUBJECT_IDS,
        "subject defaults")
    policies = _index_rows(
        document["profile_artifact_policies"], EXPECTED_POLICY_IDS,
        "profile policies")
    legacy = _index_rows(
        document["legacy_compatibility_dispositions"], EXPECTED_LEGACY_IDS,
        "legacy dispositions")
    artifact_ids = set(artifacts)
    if set(records) != artifact_ids or any(
            set(row["required_artifact_profiles"]) - artifact_ids
            for row in defaults.values()):
        raise CurrentSubjectArtifactRegistryRejected(
            "current subject/artifact record or default projection changed")
    for row in artifacts.values():
        for parent in row.get("parent_artifact_roles", []):
            if parent["artifact_profile"] not in artifact_ids:
                raise CurrentSubjectArtifactRegistryRejected(
                    "current artifact parent names an unknown artifact")
    for row in policies.values():
        for field in (
                "local_required_artifact_roles",
                "effective_required_artifact_roles"):
            for role in row[field]:
                if role["artifact_profile"] not in artifact_ids:
                    raise CurrentSubjectArtifactRegistryRejected(
                        "current profile policy names an unknown artifact")
    if any(
            not row["status"].startswith("compatibility_only_")
            for row in legacy.values()):
        raise CurrentSubjectArtifactRegistryRejected(
            "legacy disposition acquired current compatibility authority")
    requirements = document["open_requirements"]
    if (
            not isinstance(requirements, list) or
            len(requirements) != OPEN_REQUIREMENT_COUNT or
            len(set(requirements)) != len(requirements) or
            any(not isinstance(value, str) or not value
                for value in requirements)):
        raise CurrentSubjectArtifactRegistryRejected(
            "current subject/artifact open requirements changed")
    return artifacts, records, subjects, defaults, policies, legacy


def loads_current_subject_artifact_registry(raw):
    if not isinstance(raw, bytes):
        raise CurrentSubjectArtifactRegistryRejected(
            "current subject/artifact registry input is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CurrentSubjectArtifactRegistryRejected(
            "current subject/artifact registry bytes are invalid") from exc
    if (
            raw != CI.canonical_bytes(document) + b"\n" or
            hashlib.sha256(raw).hexdigest() != REGISTRY_SHA256 or
            not isinstance(document, dict) or set(document) != _FIELDS or
            document["schema"] != SCHEMA or
            document["registry_version"] != REGISTRY_VERSION or
            document["activation"] != "proposal-only" or
            document["authority"] != AUTHORITY or
            document["contract_semantics"] !=
                "complete_effective_v12_projection_without_runtime_predecessor" or
            document["historical_source_chain_required_at_runtime"] is not
                False or
            any(document[field] is not False for field in (
                "scientific_authority", "admission_authority",
                "release_authority", "writer_authority", "product_authority",
                "migration_authority", "compatibility_authority"))):
        raise CurrentSubjectArtifactRegistryRejected(
            "current subject/artifact registry differs from its reviewed binding")
    _validate_semantic_projection(document)
    identities = IDENTITIES.open_default_current_identity_registry()
    if document["identity_domain_registry"] != identities.artifact_reference:
        raise CurrentSubjectArtifactRegistryRejected(
            "current subject/artifact registry names another identity snapshot")
    selectors = {}
    for field in (
            "artifact_bindings", "artifact_record_identity_profiles",
            "subject_bindings", "legacy_compatibility_dispositions"):
        _profile_selectors(document[field], selectors)
    if len(selectors) != IDENTITY_PROFILE_COUNT:
        raise CurrentSubjectArtifactRegistryRejected(
            "current subject/artifact identity profile set changed")
    try:
        identities.resolve_profiles(list(selectors.values()))
    except (KeyError, TypeError, ValueError) as exc:
        raise CurrentSubjectArtifactRegistryRejected(
            "current subject/artifact identity profile does not resolve") \
            from exc
    return document


def _load_exact(path):
    if (
            not isinstance(path, str) or not path or os.path.islink(path) or
            not os.path.isfile(path)):
        raise CurrentSubjectArtifactRegistryRejected(
            "current subject/artifact registry path is not one real file")
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise CurrentSubjectArtifactRegistryRejected(
            "current subject/artifact registry bytes are unavailable") from exc
    return loads_current_subject_artifact_registry(raw), raw


_FACTORY_TOKEN = object()


class ValidatedCurrentSubjectArtifactRegistry:
    """Immutable process-local resolver over one complete flat artifact."""

    __slots__ = (
        "_raw", "_artifacts", "_records", "_subjects", "_defaults",
        "_policies", "_legacy", "_sealed")

    def __init__(self, document, raw, *, _factory_token=None):
        if _factory_token is not _FACTORY_TOKEN:
            raise CurrentSubjectArtifactRegistryRejected(
                "current subject/artifact capability lacks its loader")
        collections = _validate_semantic_projection(document)
        names = (
            "_artifacts", "_records", "_subjects", "_defaults",
            "_policies", "_legacy")
        object.__setattr__(self, "_raw", bytes(raw))
        for name, rows in zip(names, collections):
            object.__setattr__(self, name, types.MappingProxyType({
                row_id: CI.canonical_bytes(row)
                for row_id, row in rows.items()}))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError(
            "current subject/artifact capabilities are immutable")

    def __reduce__(self):
        raise TypeError(
            "current subject/artifact capabilities are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError(
            "current subject/artifact capabilities are process-local")

    def __copy__(self):
        raise TypeError(
            "current subject/artifact capabilities cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError(
            "current subject/artifact capabilities cannot be copied")

    @property
    def raw(self):
        return self._raw

    @property
    def document(self):
        return CI.loads_exact_json(self._raw.decode("utf-8"))

    @property
    def registry_sha256(self):
        return hashlib.sha256(self._raw).hexdigest()

    @property
    def artifact_binding_ids(self):
        return tuple(self._artifacts)

    @property
    def subject_binding_ids(self):
        return tuple(self._subjects)

    @property
    def profile_policy_ids(self):
        return tuple(self._policies)

    @property
    def identity_domain_registry(self):
        return _copy_exact(self.document["identity_domain_registry"])

    @property
    def artifact_reference(self):
        import solver_verifier_contract as CONTRACT

        return CONTRACT.artifact_reference(
            ARTIFACT_ID_PREFIX + self.registry_sha256, SCHEMA, self._raw,
            media_type="application/json")

    @property
    def open_requirements(self):
        return tuple(self.document["open_requirements"])

    @property
    def legacy_compatibility_dispositions(self):
        return tuple(
            _copy_exact(row)
            for row in self.document["legacy_compatibility_dispositions"])

    @property
    def scientific_authority(self):
        return False

    @property
    def admission_authority(self):
        return False

    @property
    def release_authority(self):
        return False

    @property
    def writer_authority(self):
        return False

    @property
    def product_authority(self):
        return False

    @property
    def migration_authority(self):
        return False

    @property
    def compatibility_authority(self):
        return False

    @staticmethod
    def _resolve(index, row_id, label):
        if not isinstance(row_id, str) or not row_id:
            raise CurrentSubjectArtifactRegistryRejected(
                "current " + label + " identity is invalid")
        try:
            return CI.loads_exact_json(index[row_id].decode("utf-8"))
        except KeyError as exc:
            raise CurrentSubjectArtifactRegistryRejected(
                "current " + label + " does not resolve exactly once") from exc

    def resolve_artifact_binding(self, artifact_id):
        return self._resolve(self._artifacts, artifact_id, "artifact binding")

    def resolve_artifact_record_identity_profile(self, artifact_id):
        return self._resolve(
            self._records, artifact_id, "artifact record profile")[
                "identity_profile"]

    def resolve_subject_binding(self, subject_id):
        return self._resolve(self._subjects, subject_id, "subject binding")

    def resolve_subject_default_artifacts(self, subject_id):
        return tuple(self._resolve(
            self._defaults, subject_id, "subject default")[
                "required_artifact_profiles"])

    def resolve_profile_artifact_policy(self, profile_id):
        return self._resolve(self._policies, profile_id, "profile policy")

    def effective_profile_artifact_roles_for_value(
            self, profile_id, exact_value):
        if not isinstance(exact_value, bool):
            raise CurrentSubjectArtifactRegistryRejected(
                "categorical-profile artifact value is not Boolean")
        result = []
        for row in self.resolve_profile_artifact_policy(profile_id)[
                "effective_required_artifact_roles"]:
            applicability = row["value_applicability"]
            if applicability == "all_exact_values":
                applies = True
            elif applicability == "proved_true_only":
                applies = exact_value is True
            elif applicability == "proved_false_only":
                applies = exact_value is False
            else:
                raise CurrentSubjectArtifactRegistryRejected(
                    "profile artifact value applicability is unknown")
            if applies:
                result.append((row["role"], row["artifact_profile"]))
        return tuple(result)


def open_current_subject_artifact_registry(path=DEFAULT_REGISTRY):
    document, raw = _load_exact(path)
    return ValidatedCurrentSubjectArtifactRegistry(
        document, raw, _factory_token=_FACTORY_TOKEN)


@functools.lru_cache(maxsize=1)
def open_default_current_subject_artifact_registry():
    return open_current_subject_artifact_registry(DEFAULT_REGISTRY)
