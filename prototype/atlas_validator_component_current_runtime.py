"""Exact source-bound callback activation over the flat current descriptors.

Descriptor loading and callback selection are separate operations.  Opening
this capability imports no registered callback.  Resolving one exact
role/scope validates its complete declared source inventory before and after
module import, then returns the named callable without executing it.  This
grants no scientific verdict, admission, release, writer, or product authority.
"""

import functools
import hashlib
import importlib
import os

import atlas_validator_component_current_candidate as COMPONENTS
import canonical_identity as CI


CALLBACK_BINDING_DOMAIN = (
    "autotqft.validator-callback@atlas-current-source-bound-candidate-v1")
CALLBACK_BINDING_NAMESPACE = "VC"
CALLBACK_BINDING_BODY_SCHEMA = (
    "atlas-current-validator-callback-binding-body@v1")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class CurrentValidatorCallbackRejected(ValueError):
    """One current callback or its exact source closure failed closed."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _repo_file(relative):
    if not isinstance(relative, str) or not relative:
        raise CurrentValidatorCallbackRejected(
            "current callback dependency path is invalid")
    root = os.path.realpath(REPO)
    path = os.path.realpath(os.path.join(root, relative))
    if (
            os.path.commonpath((root, path)) != root or
            not os.path.isfile(path) or os.path.islink(path)):
        raise CurrentValidatorCallbackRejected(
            "current callback dependency is not one repository file")
    return path


def _dependency_digest(paths):
    rows = []
    for relative in paths:
        with open(_repo_file(relative), "rb") as handle:
            raw = handle.read()
        rows.append({
            "path": relative,
            "sha256": hashlib.sha256(raw).hexdigest(),
        })
    return hashlib.sha256(CI.canonical_bytes(rows)).hexdigest()


_FACTORY_TOKEN = object()


class ValidatedCurrentValidatorCallbacks:
    """Process-local selector for exact current callback implementations."""

    __slots__ = ("_components", "_sealed")

    def __init__(self, components, *, _factory_token=None):
        if _factory_token is not _FACTORY_TOKEN:
            raise CurrentValidatorCallbackRejected(
                "current callback capability lacks its loader")
        if not isinstance(
                components,
                COMPONENTS.ValidatedCurrentValidatorComponentRegistry):
            raise CurrentValidatorCallbackRejected(
                "current callback capability lacks its descriptor registry")
        object.__setattr__(self, "_components", components)
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("current callback capabilities are immutable")

    def __reduce__(self):
        raise TypeError("current callback capabilities are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("current callback capabilities are process-local")

    def __copy__(self):
        raise TypeError("current callback capabilities cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("current callback capabilities cannot be copied")

    @property
    def component_registry(self):
        return self._components

    @property
    def callbacks_activated(self):
        return True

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

    def _validated_implementation(self, role, scope):
        implementation = self._components.resolve_scoped_implementation(
            role, scope=scope)
        component = implementation["component"]
        if _dependency_digest(component["dependency_paths"]) != component[
                "dependency_sha256"]:
            raise CurrentValidatorCallbackRejected(
                "current callback dependency closure changed")
        return implementation

    def resolve_component(self, role, *, scope):
        implementation = self._validated_implementation(role, scope)
        component = implementation["component"]
        entrypoint = component["entrypoint"]
        try:
            module = importlib.import_module(entrypoint["module"])
            callback = getattr(module, entrypoint["callable"])
        except (AttributeError, ImportError) as exc:
            raise CurrentValidatorCallbackRejected(
                "current callback entrypoint is unavailable") from exc
        if not callable(callback):
            raise CurrentValidatorCallbackRejected(
                "current callback entrypoint is not callable")
        if _dependency_digest(component["dependency_paths"]) != component[
                "dependency_sha256"]:
            raise CurrentValidatorCallbackRejected(
                "current callback source changed during selection")
        return callback

    def callback_binding(self, role, *, scope):
        implementation = self._validated_implementation(role, scope)
        body = {
            "schema": CALLBACK_BINDING_BODY_SCHEMA,
            "descriptor_binding": self._components.component_binding(
                role, scope=scope),
            "role": role,
            "scope": scope,
            "implementation_id": implementation["implementation_id"],
            "component": _copy_exact(implementation["component"]),
            "callbacks_activated": True,
            "released_authority": False,
            "product_authority": False,
        }
        return CI.mint_identity(
            CALLBACK_BINDING_DOMAIN, CALLBACK_BINDING_NAMESPACE, body)

    def validate_callback_binding(self, identity, role, *, scope):
        try:
            CI.validate_identity(
                identity, expected_domain=CALLBACK_BINDING_DOMAIN,
                expected_namespace=CALLBACK_BINDING_NAMESPACE)
            expected = self.callback_binding(role, scope=scope)
            if (
                    identity["id"] != expected["id"] or
                    not CI.compare_identity_for_write(identity, expected)):
                raise ValueError("current callback binding changed")
        except (KeyError, TypeError, ValueError) as exc:
            raise CurrentValidatorCallbackRejected(
                "current callback binding changed") from exc
        return identity


def open_current_validator_callbacks(components=None):
    if components is None:
        components = (
            COMPONENTS.open_default_current_validator_component_registry())
    return ValidatedCurrentValidatorCallbacks(
        components, _factory_token=_FACTORY_TOKEN)


@functools.lru_cache(maxsize=1)
def open_default_current_validator_callbacks():
    return open_current_validator_callbacks()
