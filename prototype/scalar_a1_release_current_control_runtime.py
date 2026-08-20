"""One flat-current source binding for scalar/A1 control layers v3--v9.

The scientific artifacts still retain their distinct successor, independent
C6, C6-assurance, native-context, admission, membership, and independent-C7
Runtime schemas.  This module constructs those seven exact documents from one
opened current semantic-interface snapshot.  It never loads a numbered
Runtime, component registry, or effective-component predecessor.

Each layer uses the exact current profile projection for its claim and names
the preceding current Runtime as a typed dependency.  Source files already
bound by that predecessor are not copied into every later component list;
the resulting transitive closure is complete without the historical
cumulative-source multiplication.  No scientific or release authority is
granted.
"""

import os
from functools import lru_cache

import atlas_cr1_runtime_contract_current_candidate as CR1_RUNTIME
import atlas_runtime_contract_current_candidate as BASE_RUNTIME
import atlas_validator_component_current_candidate as COMPONENTS
import atlas_validator_component_current_runtime as CALLBACKS
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import exact_runtime_attestation_v2 as EXECUTION_V2
import scalar_a1_release_current_direct_profile_registry as PROFILES
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_c6_assurance as ASSURANCE
import solver_verifier_cr1_candidate_admission as ADMISSION
import solver_verifier_cr1_category_membership as MEMBERSHIP
import solver_verifier_cr1_independent_c6_records as C6_RECORDS
import solver_verifier_cr1_independent_c7 as INDEPENDENT_C7
import solver_verifier_cr1_native_n_context as NATIVE
import solver_verifier_cr1_successor_compact as SUCCESSOR
import solver_verifier_cr1_successor_resolved as RESOLVED
import atlas_fr_receipt_backed_subject as RECEIPT_C7


AUTHORITY = (
    "flat_current_control_runtime_projection_no_scientific_or_release_"
    "authority")
PROFILE_ROLE = "atlas_profile_registry_validator"
_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
_SELF_PATH = "prototype/scalar_a1_release_current_control_runtime.py"
_COMPONENT_PATH = "prototype/atlas_validator_component_current_candidate.json"
_BASE_RUNTIME_PATH = "prototype/atlas_runtime_contract_current_candidate.json"

_STAGES = (
    ("successor", "closed_artifact_scalar_a1_receipt_backed_successor",
     "compile_current_successor_profile_registry_candidate"),
    ("c6", "closed_artifact_scalar_a1_receipt_backed_independent_c6",
     "compile_current_c6_profile_registry_candidate"),
    ("assurance", "closed_artifact_scalar_a1_c6_assurance",
     "compile_current_c6_assurance_profile_registry_candidate"),
    ("native", "closed_artifact_scalar_a1_native_n_context_claim_validation",
     "compile_current_native_profile_registry_candidate"),
    ("admission", "closed_artifact_scalar_a1_candidate_admission",
     "compile_current_admission_profile_registry_candidate"),
    ("membership", "closed_artifact_scalar_a1_category_identity_membership",
     "compile_current_membership_profile_registry_candidate"),
    ("independent_c7",
     "closed_artifact_scalar_a1_independent_c7_category_identity",
     "compile_current_independent_c7_profile_registry_candidate"),
)


class ScalarA1ReleaseCurrentControlRuntimeRejected(ValueError):
    """The flat-current control Runtime stack failed closed."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _repo_file(relative):
    if not isinstance(relative, str) or not relative:
        raise ScalarA1ReleaseCurrentControlRuntimeRejected(
            "current control Runtime source path is invalid")
    root = os.path.realpath(REPO)
    path = os.path.realpath(os.path.join(root, relative))
    if (
            os.path.commonpath((root, path)) != root or
            not os.path.isfile(path) or os.path.islink(path)):
        raise ScalarA1ReleaseCurrentControlRuntimeRejected(
            "current control Runtime source is not one repository file")
    return path


def _source_assignment(relative):
    raw = open(_repo_file(relative), "rb").read()
    return CR1_RUNTIME._source_reference(relative, raw), raw


def _source_rows(paths):
    rows = []
    for relative in sorted(set(paths)):
        reference, _raw = _source_assignment(relative)
        rows.append({"logical_name": relative, "artifact": reference})
    if not rows:
        raise ScalarA1ReleaseCurrentControlRuntimeRejected(
            "current control Runtime has no exact source component")
    return rows


def _runtime_reference(document, schema):
    return CONTRACT.artifact_reference(
        document["runtime_id"], schema, CI.canonical_bytes(document),
        media_type="application/json")


def _runtime_document(schema, runtime_id, body):
    return {
        "schema": schema,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "runtime_id": runtime_id,
        "body": body,
    }


def _component_selection(components, callbacks, scope, callable_name):
    compiler = callbacks.resolve_component(PROFILE_ROLE, scope=scope)
    expected = getattr(PROFILES, callable_name)
    if compiler is not expected:
        raise ScalarA1ReleaseCurrentControlRuntimeRejected(
            "current component selected another profile compiler for " + scope)
    registry = compiler()
    binding = components.component_binding(PROFILE_ROLE, scope=scope)
    components.validate_component_binding(
        binding, PROFILE_ROLE, scope=scope)
    implementation = components.resolve_scoped_implementation(
        PROFILE_ROLE, scope=scope)
    if (
            implementation["component"]["entrypoint"] != {
                "module": "scalar_a1_release_current_direct_profile_registry",
                "callable": callable_name,
            } or
            binding["payload"]["implementation_id"] !=
                implementation["implementation_id"]):
        raise ScalarA1ReleaseCurrentControlRuntimeRejected(
            "current component binding and callback selection differ")
    return registry, binding, implementation


def _false_authority():
    return {
        "scientific_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "admission_authority": False,
        "current_view_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def _build_documents():
    base_capability = BASE_RUNTIME.open_default_current_runtime_contract()
    cr1_document, _cr1_raw = CR1_RUNTIME.load_registry(
        expected_semantic_sha256=CR1_RUNTIME.REGISTRY_SHA256)
    components = COMPONENTS.open_default_current_validator_component_registry()
    callbacks = CALLBACKS.open_current_validator_callbacks(components)

    selected = {}
    dependency_sets = []
    for stage, scope, callable_name in _STAGES:
        registry, binding, implementation = _component_selection(
            components, callbacks, scope, callable_name)
        selected[stage] = {
            "registry": registry,
            "binding": binding,
            "implementation": implementation,
        }
        dependency_sets.append(tuple(
            implementation["component"]["dependency_paths"]))
    if any(paths != dependency_sets[0] for paths in dependency_sets[1:]):
        raise ScalarA1ReleaseCurrentControlRuntimeRejected(
            "current profile projections do not share one source boundary")

    cr1_paths = set(CR1_RUNTIME._validated_sources()[5])
    successor_paths = (
        set(dependency_sets[0]) - cr1_paths) | {_SELF_PATH}
    successor_components = _source_rows(successor_paths)
    stage_components = {
        "c6": _source_rows((
            _SELF_PATH,
            "prototype/solver_verifier_cr1_independent_c6_records.py",
            "prototype/solver_verifier_cr1_successor_compact_c6.py",
        )),
        "assurance": _source_rows((
            _SELF_PATH, "prototype/solver_verifier_cr1_c6_assurance.py")),
        "native": _source_rows((
            _SELF_PATH, "prototype/solver_verifier_cr1_native_n_context.py")),
        "admission": _source_rows((
            _SELF_PATH, "prototype/solver_verifier_cr1_candidate_admission.py")),
        "membership": _source_rows((
            _SELF_PATH, "prototype/solver_verifier_cr1_category_membership.py")),
        "independent_c7": _source_rows((
            _SELF_PATH, "prototype/solver_verifier_cr1_independent_c7.py")),
    }

    component_reference, _component_raw = _source_assignment(_COMPONENT_PATH)
    base_runtime_reference, _base_runtime_raw = _source_assignment(
        _BASE_RUNTIME_PATH)
    profile_reference = lambda registry: {
        "schema": CLOSURE.PROFILE_REGISTRY_SCHEMA,
        "registry_id": registry.document["registry_id"],
    }

    # These two scopes were introduced after the frozen v1 Runtime surface
    # projected by BASE_RUNTIME.  Select them from the same opened current
    # callback capability as every other component in this stack; do not
    # pretend that the base Runtime selected scopes it never contained.
    f_binding = callbacks.callback_binding(
        RECEIPT_C7.COMPONENT_ROLE, scope=RECEIPT_C7.F_SCOPE)
    r_binding = callbacks.callback_binding(
        RECEIPT_C7.COMPONENT_ROLE, scope=RECEIPT_C7.R_SCOPE)
    successor_body = {
        "activation": "release-candidate",
        "authority": "combined_exact_byte_runtime_no_verdict_no_writer",
        "base_cr1_runtime_contract": CR1_RUNTIME.runtime_reference(
            cr1_document),
        "base_atlas_runtime_contract": base_runtime_reference,
        "effective_component_registry": component_reference,
        "profile_registry": profile_reference(
            selected["successor"]["registry"]),
        "profile_component_binding": selected["successor"]["binding"],
        "receipt_backed_c7_component_bindings": [
            {"level": "F", "component": f_binding},
            {"level": "R", "component": r_binding},
        ],
        "components": successor_components,
        "compatibility_scopes": list(SUCCESSOR.COMPATIBILITY_SCOPES),
        "exact_source_bytes_required": True,
        "caller_selected_callbacks": False,
        "matrix_or_additional_family_completion_claimed": False,
        "scientific_authority": False,
        "admission_authority": False,
        "current_view_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    successor = _runtime_document(
        SUCCESSOR.RUNTIME_SCHEMA,
        SUCCESSOR._document_id(
            SUCCESSOR._RUNTIME_PREFIX, SUCCESSOR._RUNTIME_TAG,
            successor_body),
        successor_body)
    SUCCESSOR.validate_runtime(successor)

    c6_body = {
        "activation": "release-candidate",
        "authority": C6_RECORDS.PROFILE_RUNTIME_AUTHORITY,
        "base_successor_runtime_contract": _runtime_reference(
            successor, SUCCESSOR.RUNTIME_SCHEMA),
        "effective_component_registry": component_reference,
        "profile_registry": profile_reference(selected["c6"]["registry"]),
        "profile_component_binding": selected["c6"]["binding"],
        "components": stage_components["c6"],
        "execution_runtime_schema": EXECUTION_V2.SCHEMA,
        "exact_source_bytes_required": True,
        "caller_selected_callbacks": False,
        "category_algebra_recomputed": False,
        **_false_authority(),
    }
    c6 = _runtime_document(
        C6_RECORDS.PROFILE_RUNTIME_SCHEMA,
        C6_RECORDS._content_id(
            C6_RECORDS._PROFILE_RUNTIME_PREFIX,
            C6_RECORDS._PROFILE_RUNTIME_TAG, c6_body),
        c6_body)
    C6_RECORDS.validate_profile_runtime(c6)

    assurance_body = {
        "activation": "release-candidate",
        "authority": ASSURANCE.RUNTIME_AUTHORITY,
        "base_c6_profile_runtime_contract": C6_RECORDS.profile_runtime_reference(
            c6),
        "effective_component_registry": component_reference,
        "profile_registry": profile_reference(
            selected["assurance"]["registry"]),
        "profile_component_binding": selected["assurance"]["binding"],
        "components": stage_components["assurance"],
        "exact_source_bytes_required": True,
        "caller_selected_callbacks": False,
        "category_algebra_recomputed": False,
        **_false_authority(),
    }
    assurance = _runtime_document(
        ASSURANCE.RUNTIME_SCHEMA,
        ASSURANCE._content_id(
            ASSURANCE._RUNTIME_PREFIX, ASSURANCE._RUNTIME_TAG,
            assurance_body),
        assurance_body)
    ASSURANCE.validate_runtime(assurance)

    native_body = {
        "activation": "release-candidate",
        "authority": NATIVE.RUNTIME_AUTHORITY,
        "base_assurance_runtime_contract": ASSURANCE.runtime_reference(
            assurance),
        "effective_component_registry": component_reference,
        "profile_registry": profile_reference(selected["native"]["registry"]),
        "profile_component_binding": selected["native"]["binding"],
        "components": stage_components["native"],
        "exact_source_bytes_required": True,
        "caller_selected_callbacks": False,
        "category_algebra_recomputed": False,
        **_false_authority(),
    }
    native = _runtime_document(
        NATIVE.RUNTIME_SCHEMA,
        NATIVE._content_id(
            NATIVE._RUNTIME_PREFIX, NATIVE._RUNTIME_TAG, native_body),
        native_body)
    NATIVE.validate_runtime(native)

    admission_body = {
        "activation": "release-candidate",
        "authority": ADMISSION.RUNTIME_AUTHORITY,
        "base_native_runtime_contract": NATIVE.runtime_reference(native),
        "effective_component_registry": component_reference,
        "profile_registry": profile_reference(
            selected["admission"]["registry"]),
        "profile_component_binding": selected["admission"]["binding"],
        "components": stage_components["admission"],
        "exact_source_bytes_required": True,
        "caller_selected_callbacks": False,
        "category_algebra_recomputed": False,
        **_false_authority(),
    }
    admission = _runtime_document(
        ADMISSION.RUNTIME_SCHEMA,
        ADMISSION._content_id(
            ADMISSION._RUNTIME_PREFIX, ADMISSION._RUNTIME_TAG,
            admission_body),
        admission_body)
    ADMISSION.validate_runtime(admission)

    membership_body = {
        "activation": "release-candidate",
        "authority": MEMBERSHIP.RUNTIME_AUTHORITY,
        "base_candidate_admission_runtime": ADMISSION.runtime_reference(
            admission),
        "effective_component_registry": component_reference,
        "profile_registry": profile_reference(
            selected["membership"]["registry"]),
        "profile_component_binding": selected["membership"]["binding"],
        "components": stage_components["membership"],
        "exact_source_bytes_required": True,
        "caller_selected_callbacks": False,
        "category_algebra_recomputed": False,
        "independent_c7_implementation_bound": False,
        **_false_authority(),
    }
    membership = _runtime_document(
        MEMBERSHIP.RUNTIME_SCHEMA,
        MEMBERSHIP._content_id(
            MEMBERSHIP._RUNTIME_PREFIX, MEMBERSHIP._RUNTIME_TAG,
            membership_body),
        membership_body)
    MEMBERSHIP.validate_runtime(membership)

    independent_body = {
        "activation": "release-candidate",
        "authority": INDEPENDENT_C7.RUNTIME_AUTHORITY,
        "base_category_membership_runtime": MEMBERSHIP.runtime_reference(
            membership),
        "effective_component_registry": component_reference,
        "profile_registry": profile_reference(
            selected["independent_c7"]["registry"]),
        "profile_component_binding": selected["independent_c7"]["binding"],
        "components": stage_components["independent_c7"],
        "execution_runtime_schema": INDEPENDENT_C7_MATH_RUNTIME_SCHEMA,
        "exact_source_bytes_required": True,
        "caller_selected_callbacks": False,
        "primary_c7_orbit_implementation_selected": False,
        "independent_c7_implementation_selected": True,
        "category_algebra_recomputed": False,
        **_false_authority(),
    }
    independent = _runtime_document(
        INDEPENDENT_C7.RUNTIME_SCHEMA,
        INDEPENDENT_C7._content_id(
            INDEPENDENT_C7._RUNTIME_PREFIX, INDEPENDENT_C7._RUNTIME_TAG,
            independent_body),
        independent_body)
    INDEPENDENT_C7.validate_runtime(independent)

    return {
        "base_capability": base_capability,
        "cr1_document": cr1_document,
        "components": components,
        "callbacks": callbacks,
        "selected": selected,
        "documents": {
            "successor": successor,
            "c6": c6,
            "assurance": assurance,
            "native": native,
            "admission": admission,
            "membership": membership,
            "independent_c7": independent,
        },
        "stage_source_paths": {
            "successor": tuple(sorted(successor_paths)),
            **{
                stage: tuple(
                    row["logical_name"] for row in stage_components[stage])
                for stage in stage_components
            },
        },
        "source_paths": tuple(sorted(
            set().union(successor_paths, *(
                {row["logical_name"] for row in rows}
                for rows in stage_components.values())))),
    }


# Kept as a name instead of importing the mathematical implementation module
# under a second alias in every caller.
import atlas_fr_independent_c7 as _INDEPENDENT_C7_MATH
INDEPENDENT_C7_MATH_RUNTIME_SCHEMA = _INDEPENDENT_C7_MATH.EXECUTION_RUNTIME.SCHEMA


def _put(assignments, reference, raw):
    prior = assignments.get(reference["artifact_id"])
    value = (_copy_exact(reference), bytes(raw))
    if prior is not None and prior != value:
        raise CI.IdentityCollisionError(
            "current control Runtime source address collided")
    assignments[reference["artifact_id"]] = value


def _assignments_through(data, terminal_stage):
    stage_order = tuple(stage for stage, _scope, _callable in _STAGES)
    if terminal_stage not in stage_order:
        raise ScalarA1ReleaseCurrentControlRuntimeRejected(
            "unknown current control assignment stage")
    selected_stages = stage_order[:stage_order.index(terminal_stage) + 1]
    assignments = {}
    for reference, raw in CR1_RUNTIME.artifact_assignments(
            data["cr1_document"]):
        _put(assignments, reference, raw)
    source_paths = set().union(*(
        set(data["stage_source_paths"][stage]) for stage in selected_stages))
    for relative in sorted(source_paths):
        reference, raw = _source_assignment(relative)
        _put(assignments, reference, raw)
    for stage in selected_stages:
        document = data["documents"][stage]
        schema = document["schema"]
        _put(
            assignments, _runtime_reference(document, schema),
            CI.canonical_bytes(document))
    return tuple(assignments[key] for key in sorted(assignments))


def _all_assignments(data):
    return _assignments_through(data, "independent_c7")


class ValidatedCurrentControlRuntimeStack:
    """Immutable process-local current control-plane projection."""

    __slots__ = ("_data", "_assignments", "_capabilities", "_sealed")

    def __init__(self, data, *, _factory_token=None):
        if _factory_token is not _FACTORY_TOKEN:
            raise ScalarA1ReleaseCurrentControlRuntimeRejected(
                "current control Runtime stack lacks its fixed loader")
        capabilities = {
            "assurance": ASSURANCE._open_fixed_runtime(
                data["documents"]["assurance"],
                _factory_token=ASSURANCE._FIXED_RUNTIME_FACTORY_TOKEN),
            "native": NATIVE._open_fixed_runtime(
                data["documents"]["native"],
                _factory_token=NATIVE._FIXED_RUNTIME_FACTORY_TOKEN),
            "admission": ADMISSION._open_fixed_runtime(
                data["documents"]["admission"],
                _factory_token=ADMISSION._FIXED_RUNTIME_FACTORY_TOKEN),
            "membership": MEMBERSHIP._open_fixed_runtime(
                data["documents"]["membership"],
                _factory_token=MEMBERSHIP._FIXED_RUNTIME_FACTORY_TOKEN),
            "independent_c7": INDEPENDENT_C7._open_fixed_runtime(
                data["documents"]["independent_c7"],
                _factory_token=INDEPENDENT_C7._FIXED_RUNTIME_FACTORY_TOKEN),
        }
        object.__setattr__(self, "_data", data)
        object.__setattr__(self, "_assignments", _all_assignments(data))
        object.__setattr__(self, "_capabilities", capabilities)
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("current control Runtime stacks are immutable")

    def __reduce__(self):
        raise TypeError("current control Runtime stacks are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("current control Runtime stacks are process-local")

    @property
    def assignments(self):
        return tuple(
            (_copy_exact(reference), bytes(raw))
            for reference, raw in self._assignments)

    def assignments_through(self, stage):
        return tuple(
            (_copy_exact(reference), bytes(raw))
            for reference, raw in _assignments_through(self._data, stage))

    def document(self, stage):
        try:
            return _copy_exact(self._data["documents"][stage])
        except KeyError as exc:
            raise ScalarA1ReleaseCurrentControlRuntimeRejected(
                "unknown current control Runtime stage") from exc

    def registry(self, stage):
        try:
            return self._data["selected"][stage]["registry"]
        except KeyError as exc:
            raise ScalarA1ReleaseCurrentControlRuntimeRejected(
                "unknown current control profile stage") from exc

    def capability(self, stage):
        if stage == "successor":
            return self.fresh_successor_capability()
        try:
            return self._capabilities[stage]
        except KeyError as exc:
            raise ScalarA1ReleaseCurrentControlRuntimeRejected(
                "current control stage has no process-local capability") \
                from exc

    def fresh_successor_capability(self):
        """Return a route-local resolver with an empty exact-result cache."""
        return RESOLVED.ValidatedRuntimeResolver(
            self._data["documents"]["successor"],
            _validated_runtime_factory=RESOLVED._FIXED_RUNTIME_FACTORY_TOKEN)

    @property
    def scientific_authority(self):
        return False

    @property
    def release_authority(self):
        return False


_FACTORY_TOKEN = object()


@lru_cache(maxsize=1)
def open_current_control_runtime_stack():
    return ValidatedCurrentControlRuntimeStack(
        _build_documents(), _factory_token=_FACTORY_TOKEN)
