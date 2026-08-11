"""Clean-process replay of the direct scalar/A1 terminal artifact archive.

The replayer declares the direct 85-profile compiler and selected production
validators as its runtime surface.  It does not import the 4,146-line
historical vertical, Runtime-v10 through Runtime-v12, their downstream
adapters or compilers, or the matrix adapter.  An exact finite inventory of
solver, construction, local-algebra, C6, C7, and equivalence Python
entrypoints is made fatal before that runtime surface is imported and remains
fatal while the archived terminal closure and its high-level joins are
replayed from exact bytes.

This proves a clean artifact/consumer replay for one fixed terminal graph.  It
does not independently reconstruct any closure, authenticate the archive
or the current source tree, prove that the fatal-entrypoint inventory or the
declared import surface is a complete execution-influence graph, establish
that every unregistered category-mathematics path remained inactive, or grant
any authority.
"""

import argparse
import ast
from contextlib import contextmanager
import hashlib
import importlib
import importlib.abc
import json
import os
import sys
import tempfile
from types import FunctionType, MappingProxyType, SimpleNamespace

import jsonschema

import canonical_identity as CI


SCHEMA = "scalar-a1-release-clean-direct-terminal-replay@v1-candidate"
REPLAY_VERSION = (
    "autotqft-scalar-a1-release-clean-direct-terminal-replay@candidate-1")
REPLAY_PREFIX = "scalar-a1-release-clean-direct-terminal-replay-sha256-"
REPLAY_TAG = "autotqft-scalar-a1-release-clean-direct-terminal-replay@v1"
AUTHORITY = (
    "clean_exact_artifact_and_join_replay_only_no_scientific_or_release_"
    "authority")

TERMINAL_MANIFEST_ID = (
    "closed-artifact-closure-manifest-sha256-"
    "f9952be06b2c7437952c385f0cbab04e9fb0107f92fc2e8d798c5a30489b57e0")
TERMINAL_ROOT_ID = (
    "ROQ2-sha256-"
    "596b31543d02eca2d26fe4e292c6a047231865ea7a91e313c1eeea1d593d7fc4")
ROUTE_RUNTIME_ID = (
    "scalar-a1-release-runtime-sha256-"
    "d0658240f267f4b357af375d3339c8fae5cfe3e8d119629a3ee0cee81c2aa638")
DOWNSTREAM_RUNTIME_ID = (
    "atlas-category-release-qualification-runtime-sha256-"
    "3dfe19c32d816a0fbccabf6caad9c0a92dce7055335f3b0af8d106d4b62cf310")
PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "128fa9e2ad3cbfdb445da27b72a1d46a71806b15cbb7d07ac5926796fceb718f")

_ROUTE_ROOT_IDS = MappingProxyType({
    "component_registry_root": (
        "scalar-a1-release-repository-source/prototype/"
        "scalar_a1_release_profile_effective_projection_v1_candidate.json@"
        "sha256-8282df55e095f7b48afaf03565fee959f5492c74f4b7964128a4801ea569fa22"),
    "identity_registry_root": (
        "scalar-a1-release-repository-source/prototype/"
        "identity_domain_registry_artifact_v19_candidate.json@"
        "sha256-db975b00df57cdd3d3b4508e3716b9f20f6461543e203dd127c36b397f99b816"),
    "runtime_contract_root": (
        "scalar-a1-release-repository-source/prototype/"
        "scalar_a1_release_runtime_contract_v1_candidate.json@"
        "sha256-9bff2a2068450d728109e8aeef31c6ecb29da8f1e5906524fed35534d98e0562"),
})


def _artifact_reference(artifact_id, artifact_schema, sha256, byte_count):
    return {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": artifact_id,
        "artifact_schema": artifact_schema,
        "sha256": sha256,
        "byte_count": byte_count,
        "media_type": "application/json",
    }


def _fixed_reference_expectations():
    return {
        "terminal_manifest": _artifact_reference(
            TERMINAL_MANIFEST_ID,
            "closed-artifact-closure-manifest@v1-candidate",
            "4a11953479f73cacd2873e810d25036a7499bcaa44d7abf573905274c7ebc3e1",
            2472089),
        "terminal_root": _artifact_reference(
            TERMINAL_ROOT_ID,
            ("scientific-category-release-partition-origin-support-"
             "qualification@v1-candidate"),
            "f63d1bdd3b68a72ce0c2a9c37d8d67efacd0d9db535f9ad01e537f1b79ca2746",
            8370),
        "profile_registry": _artifact_reference(
            PROFILE_REGISTRY_ID,
            "closed-artifact-profile-registry@v1-candidate",
            "003b1008ad8e5e3748da1119c1c0b9e0c274967af455c26aa5e4ed5556cdbfe9",
            74921),
        "route_runtime": _artifact_reference(
            ROUTE_RUNTIME_ID,
            "scalar-a1-release-runtime-contract@v1-candidate",
            "9bff2a2068450d728109e8aeef31c6ecb29da8f1e5906524fed35534d98e0562",
            21637),
        "downstream_runtime": _artifact_reference(
            DOWNSTREAM_RUNTIME_ID,
            "atlas-category-release-qualification-runtime@v1-candidate",
            "46978a53fed9bd2171ca0ef68d6391f43f1645820d8a8b0beeac7443e24d43a0",
            191238),
    }


def _route_root_reference_expectations():
    return {
        "component_registry_root": _artifact_reference(
            _ROUTE_ROOT_IDS["component_registry_root"],
            "json-document-source@v1",
            "8282df55e095f7b48afaf03565fee959f5492c74f4b7964128a4801ea569fa22",
            2362),
        "identity_registry_root": _artifact_reference(
            _ROUTE_ROOT_IDS["identity_registry_root"],
            "json-document-source@v1",
            "db975b00df57cdd3d3b4508e3716b9f20f6461543e203dd127c36b397f99b816",
            4096),
        "runtime_contract_root": _artifact_reference(
            _ROUTE_ROOT_IDS["runtime_contract_root"],
            "json-document-source@v1",
            "9bff2a2068450d728109e8aeef31c6ecb29da8f1e5906524fed35534d98e0562",
            21637),
    }

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scalar_a1_release_clean_direct_terminal_replay_v1_candidate.schema.json")
CANDIDATE_PATH = os.path.join(
    _HERE,
    "scalar_a1_release_clean_direct_terminal_replay_v1_candidate.json")

_FORBIDDEN_MODULES = frozenset({
    "atlas_fr_receipt_backed_subject_test",
    "atlas_runtime_contract_v10",
    "atlas_runtime_contract_v11",
    "atlas_runtime_contract_v12",
    "capture_scalar_a1_release_direct_downstream_occurrence_observation",
    "capture_scalar_a1_release_direct_route_occurrence_observation",
    "solver_verifier_category_v2_matrix_pair_adapter",
    "solver_verifier_category_v2_release_origin_support_adapter",
    "solver_verifier_category_v2_release_origin_support_profile_registry",
    "solver_verifier_category_v2_release_qualification_adapter",
    "solver_verifier_category_v2_release_qualification_profile_registry",
    "solver_verifier_category_v2_release_scalar_a1_adapter",
})

_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority",
    "release_authority",
    "admission_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
    "genesis_authority",
)

_RUNTIME_MODULES = MappingProxyType({
    "ARCHIVE": "closed_artifact_archive",
    "CLOSURE": "closed_artifact_closure",
    "PROFILES": "scalar_a1_release_direct_profile_subregistries",
    "ROUTE_RUNTIME": "scalar_a1_release_runtime_contract",
    "RELEASE": "solver_verifier_category_v2_release_candidate",
    "SUPPORT": (
        "solver_verifier_category_v2_release_origin_support_candidate"),
    "QUAL": "solver_verifier_category_v2_release_qualification_candidate",
    "DOWNSTREAM_RUNTIME": (
        "solver_verifier_category_v2_release_qualification_direct_runtime"),
})

# This is an exact, deliberately finite denial surface.  It is evidence about
# these named Python entrypoints, not a claim that every possible algebra or
# execution influence has been enumerated.
_FATAL_ENTRYPOINT_SPECS = (
    ("solver_verifier_proposal_adapters", "propose_scalar_fusion_children"),
    ("solver_verifier_proposal_adapters", "propose_scalar_braiding_children"),
    ("solver_verifier_proposal_adapters", "propose_a1_symmetry_category"),
    ("symmetry_a1_s1", "generate_primary"),
    ("symmetry_a1_s1", "ordinary_spine_integration"),
    ("symmetry_a1_s1", "validate_artifact"),
    ("solver_verifier_object_executor", "execute_closed_presentation"),
    ("solver_verifier_object_executor", "_run_kernel"),
    ("solver_verifier_braided_child_executor",
     "execute_braided_child_presentation"),
    ("solver_verifier_braided_child_executor", "_run_kernel"),
    ("atlas_n_primary_artifact", "build_validity_proposition"),
    ("atlas_f_primary_artifact", "build_validity_proposition"),
    ("atlas_r_primary_artifact", "build_validity_proposition"),
    ("based_ring_canonical_release_candidate",
     "build_n_validity_proposition"),
    ("based_ring_canonical_release_candidate",
     "build_canonical_proposition"),
    ("based_ring_canonical_release_candidate", "build_equivalence_context"),
    ("based_ring_canonical_release_candidate", "resolve_based_ring_subject"),
    ("atlas_fr_receipt_backed_subject", "resolve_subject_from_receipt"),
    ("atlas_fr_receipt_backed_subject", "_run_kernel"),
    ("atlas_f_scalar_subject", "resolve_scalar_subject"),
    ("atlas_f_scalar_subject", "_run_kernel"),
    ("atlas_r_scalar_subject", "resolve_scalar_subject"),
    ("atlas_r_scalar_subject", "_run_kernel"),
    ("atlas_fr_context_subject", "resolve_subject"),
    ("atlas_fr_context_subject", "_run_kernel"),
    ("solver_verifier_cr1_independent_c6", "execute_route"),
    ("solver_verifier_cr1_independent_c6", "_run_math"),
    ("solver_verifier_cr1_independent_c7", "validate_resolved_manifest"),
    ("solver_verifier_cr1_independent_c7", "validate_resolved_replay"),
    ("atlas_fr_independent_c7", "_run_evaluator"),
    ("atlas_fr_independent_c7", "replay_category_identity"),
)


class ScalarA1ReleaseCleanReplayRejected(ValueError):
    """The clean direct terminal replay failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _replay_id(body):
    return REPLAY_PREFIX + _sha256(CI.canonical_bytes([REPLAY_TAG, body]))


def _forbidden_imports_present():
    return sorted(_FORBIDDEN_MODULES & set(sys.modules))


def _fatal_entrypoints():
    """Exact registered algebra/search surface forbidden below assurance."""
    return _FATAL_ENTRYPOINT_SPECS


def _entrypoint_rows(controls):
    return [{
        "module": module_name,
        "callable": name,
    } for module_name, name in controls]


class _ForbiddenModuleFinder(importlib.abc.MetaPathFinder):
    """Reject the named predecessor modules throughout dynamic replay."""

    def __init__(self, forbidden):
        self._forbidden = frozenset(forbidden)

    def find_spec(self, fullname, _path, _target=None):
        if fullname in self._forbidden:
            raise ScalarA1ReleaseCleanReplayRejected(
                "clean replay attempted a forbidden predecessor import: " +
                fullname)
        return None


def _entrypoint_code_keys(controls):
    keys = {}
    definition_counts_by_path = {}
    for module_name, callable_name in controls:
        path = os.path.realpath(os.path.join(
            _HERE, module_name.replace(".", os.sep) + ".py"))
        if not os.path.isfile(path):
            raise ScalarA1ReleaseCleanReplayRejected(
                "registered fatal entrypoint source is unavailable")
        if path not in definition_counts_by_path:
            try:
                with open(path, encoding="utf-8") as handle:
                    tree = ast.parse(handle.read(), filename=path)
            except (OSError, SyntaxError, UnicodeError) as exc:
                raise ScalarA1ReleaseCleanReplayRejected(
                    "registered fatal entrypoint source is not parseable") \
                    from exc
            counts = {}
            for node in tree.body:
                if isinstance(
                        node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    counts[node.name] = counts.get(node.name, 0) + 1
            definition_counts_by_path[path] = counts
        if definition_counts_by_path[path].get(callable_name) != 1:
            raise ScalarA1ReleaseCleanReplayRejected(
                "registered fatal entrypoint is not one top-level function")
        key = path, callable_name
        if key in keys:
            raise ScalarA1ReleaseCleanReplayRejected(
                "registered fatal entrypoint is duplicated")
        keys[key] = (module_name, callable_name)
    return keys


def _load_runtime_modules():
    loaded = {
        alias: importlib.import_module(module_name)
        for alias, module_name in _RUNTIME_MODULES.items()}
    return SimpleNamespace(**loaded)


def _fatal_loaded_entrypoint_trap(*_args, **_kwargs):
    # This code object is installed into functions owned by other modules, so
    # it may use only builtins and constants rather than this module's globals.
    raise ValueError(
        "clean terminal replay attempted a registered category algebra or "
        "search entrypoint")


@contextmanager
def _fatal_algebra_boundary(controls=None, forbidden_modules=None):
    if controls is None:
        controls = _fatal_entrypoints()
    if forbidden_modules is None:
        forbidden_modules = _FORBIDDEN_MODULES
    controls = tuple(controls)
    code_keys = _entrypoint_code_keys(controls)
    target_names = frozenset(name for _path, name in code_keys)
    target_basenames = frozenset(
        (os.path.basename(path), name) for path, name in code_keys)
    invoked = []
    previous_profile = sys.getprofile()
    if previous_profile is not None:
        raise ScalarA1ReleaseCleanReplayRejected(
            "clean replay requires an unprofiled current thread")
    finder = _ForbiddenModuleFinder(forbidden_modules)
    late_import_finder = None
    patched_functions = []
    sealed = False

    def reject_registered_call(frame, event, _argument):
        if event == "call":
            filename = frame.f_code.co_filename
            callable_name = frame.f_code.co_name
            key = (filename, callable_name)
            target = code_keys.get(key)
            if target is None and callable_name in target_names:
                basename_key = (os.path.basename(filename), callable_name)
                if basename_key in target_basenames:
                    key = (os.path.realpath(filename), callable_name)
                    target = code_keys.get(key)
                    if target is None:
                        raise ScalarA1ReleaseCleanReplayRejected(
                            "registered category algebra or search source was "
                            "substituted: " + os.path.basename(filename) +
                            "." + callable_name)
            if target is not None:
                invoked.append(target)
                raise ScalarA1ReleaseCleanReplayRejected(
                    "clean terminal replay attempted registered category "
                    "algebra or search entrypoint: " + target[0] + "." +
                    target[1])
        return reject_registered_call

    def seal_loaded_entrypoints():
        nonlocal late_import_finder, sealed
        if sealed:
            raise ScalarA1ReleaseCleanReplayRejected(
                "clean replay algebra boundary was sealed twice")
        if sys.getprofile() is not reject_registered_call:
            raise ScalarA1ReleaseCleanReplayRejected(
                "clean replay import-phase algebra guard was removed")

        loaded_rows = []
        unloaded_modules = set()
        functions = []
        seen_functions = set()
        for module_name, callable_name in controls:
            owner = sys.modules.get(module_name)
            if owner is None:
                unloaded_modules.add(module_name)
                continue
            expected_path = os.path.realpath(os.path.join(
                _HERE, module_name.replace(".", os.sep) + ".py"))
            actual_path = os.path.realpath(
                getattr(owner, "__file__", ""))
            function = getattr(owner, callable_name, None)
            if (
                    actual_path != expected_path or
                    not isinstance(function, FunctionType) or
                    os.path.realpath(function.__code__.co_filename) !=
                        expected_path or
                    function.__code__.co_name != callable_name or
                    function.__code__.co_freevars or
                    id(function) in seen_functions):
                raise ScalarA1ReleaseCleanReplayRejected(
                    "loaded registered algebra entrypoint was substituted")
            seen_functions.add(id(function))
            functions.append(function)
            loaded_rows.append({
                "module": module_name,
                "callable": callable_name,
            })

        trap = _fatal_loaded_entrypoint_trap
        if trap.__code__.co_freevars:
            raise ScalarA1ReleaseCleanReplayRejected(
                "clean replay fatal trap unexpectedly has free variables")
        for function in functions:
            patched_functions.append((
                function, function.__code__, function.__defaults__,
                function.__kwdefaults__))
            function.__code__ = trap.__code__
            function.__defaults__ = trap.__defaults__
            function.__kwdefaults__ = trap.__kwdefaults__

        late_import_finder = _ForbiddenModuleFinder({
            module_name for module_name, _callable_name in controls})
        sys.meta_path.insert(0, late_import_finder)
        sys.setprofile(previous_profile)
        sealed = True
        return {
            "loaded_entrypoints": loaded_rows,
            "unloaded_modules": sorted(unloaded_modules),
        }

    sys.meta_path.insert(0, finder)
    sys.setprofile(reject_registered_call)
    try:
        yield controls, invoked, seal_loaded_entrypoints
    finally:
        profile_guard_intact = (
            sys.getprofile() is previous_profile if sealed else
            sys.getprofile() is reject_registered_call)
        sys.setprofile(previous_profile)
        for function, code, defaults, kwdefaults in reversed(
                patched_functions):
            function.__code__ = code
            function.__defaults__ = defaults
            function.__kwdefaults__ = kwdefaults
        if late_import_finder is not None:
            try:
                sys.meta_path.remove(late_import_finder)
            except ValueError:
                raise ScalarA1ReleaseCleanReplayRejected(
                    "clean replay late-import guard was removed during "
                    "execution")
        try:
            sys.meta_path.remove(finder)
        except ValueError:
            raise ScalarA1ReleaseCleanReplayRejected(
                "clean replay import guard was removed during execution")
        if not profile_guard_intact and not invoked:
            raise ScalarA1ReleaseCleanReplayRejected(
                "clean replay algebra profile guard was removed during "
                "execution")


def _documents(resolved, schema, loader):
    rows = []
    for reference in resolved.manifest["body"]["artifact_index"]:
        if reference["artifact_schema"] != schema:
            continue
        raw = resolved.artifact_bytes(reference["artifact_id"])
        document = loader(raw)
        rows.append((reference, document))
    return tuple(rows)


def _one_document(resolved, schema, loader, label):
    rows = _documents(resolved, schema, loader)
    if len(rows) != 1:
        raise ScalarA1ReleaseCleanReplayRejected(
            label + " does not occur exactly once")
    return rows[0]


def _route_root_bindings(route_documents, route_roots):
    selected = {
        role: route_roots[role][0]
        for role in (
            "component_registry_root",
            "identity_registry_root",
            "runtime_contract_root")}
    for _reference, document in route_documents:
        bindings = {
            row["role"]: row["artifact"]
            for row in document["canonical_identity"]["payload"][
                "role_bindings"]}
        for role, reference in selected.items():
            if bindings.get(role) != reference:
                raise ScalarA1ReleaseCleanReplayRejected(
                    "route manifest changed a fixed direct Runtime root")
    return [{
        "role": role,
        "artifact": _copy_exact(reference),
    } for role, reference in selected.items()]


def _origin_lane_facts(resolved, support_documents, release):
    route_levels = set()
    lane_rows = []
    for _reference, support in support_documents:
        body = support["canonical_identity"]["payload"]
        route_level = (body["route"], body["category_level"])
        route_levels.add(route_level)
        lanes = set()
        for reference in body["selected_proposal_origins"]:
            raw = resolved.artifact_bytes(reference["artifact_id"])
            origin = CI.loads_exact_json(raw.decode("utf-8"))
            if (
                    CI.canonical_bytes(origin) != raw or
                    origin["origin_id"] != reference["artifact_id"] or
                    origin["body"]["proposal_artifact"] !=
                        body["selected_proposal"]):
                raise ScalarA1ReleaseCleanReplayRejected(
                    "selected proposal-origin bytes changed")
            lanes.add(origin["body"]["lane"])
        lane_rows.append({
            "route": body["route"],
            "category_level": body["category_level"],
            "lanes": sorted(lanes),
            "selected_origin_count": body["selected_origin_count"],
        })
    expected = {
        (release.SCALAR_ROUTE, "F"),
        (release.SCALAR_ROUTE, "R"),
        (release.A1_ROUTE, "F"),
        (release.A1_ROUTE, "R"),
    }
    if route_levels != expected:
        raise ScalarA1ReleaseCleanReplayRejected(
            "origin support does not cover the four route/level occurrences")
    lane_rows.sort(key=lambda row: (row["route"], row["category_level"]))
    return lane_rows


def replay_archive(archive_directory):
    forbidden_before = _forbidden_imports_present()
    if forbidden_before:
        raise ScalarA1ReleaseCleanReplayRejected(
            "clean replay process already contains a forbidden predecessor")

    with _fatal_algebra_boundary() as (
            controls, invoked, seal_loaded_entrypoints):
        modules = _load_runtime_modules()
        archive = modules.ARCHIVE
        closure = modules.CLOSURE
        profiles = modules.PROFILES
        route_runtime = modules.ROUTE_RUNTIME
        release = modules.RELEASE
        support = modules.SUPPORT
        qualification = modules.QUAL
        downstream_runtime = modules.DOWNSTREAM_RUNTIME
        # Runtime loading imports every currently registered fatal
        # entrypoint.  Seal those exact function objects before compiling the
        # descriptor registry so the global import-time profiler need not
        # cover a long, non-algebraic registry compilation.
        entrypoint_guard_partition = seal_loaded_entrypoints()
        registry = (
            profiles.compile_direct_origin_support_profile_registry_candidate())
        if registry.document["registry_id"] != (
                profiles.ORIGIN_SUPPORT_REGISTRY_ID):
            raise ScalarA1ReleaseCleanReplayRejected(
                "clean replay compiled another profile registry")
        resolved = archive.open_archive_session(registry).load(
            archive_directory, TERMINAL_MANIFEST_ID)
        manifest = resolved.manifest
        if (
                manifest["manifest_id"] != TERMINAL_MANIFEST_ID or
                resolved.root_ids != (TERMINAL_ROOT_ID,) or
                manifest["body"]["artifact_count"] != 1015 or
                manifest["body"]["dependency_occurrence_count"] != 6639 or
                manifest["body"]["profile_registry"] != registry.reference):
            raise ScalarA1ReleaseCleanReplayRejected(
                "clean replay terminal manifest changed")

        route_runtime_document, _route_runtime_raw = (
            route_runtime.load_runtime())
        if route_runtime_document["runtime_id"] != ROUTE_RUNTIME_ID:
            raise ScalarA1ReleaseCleanReplayRejected(
                "clean replay selected another route Runtime")
        route_roots = route_runtime.root_role_assignments(
            route_runtime.open_runtime())

        runtime_reference, runtime_document = _one_document(
            resolved, qualification.QUALIFICATION_RUNTIME_SCHEMA,
            downstream_runtime.loads_runtime, "downstream Runtime")
        if (
                runtime_document["runtime_id"] != DOWNSTREAM_RUNTIME_ID or
                runtime_reference !=
                    downstream_runtime.runtime_reference(runtime_document)):
            raise ScalarA1ReleaseCleanReplayRejected(
                "clean replay selected another downstream Runtime")

        route_documents = _documents(
            resolved, release.ROUTE_SCHEMA, release.loads_route_manifest)
        if (
                len(route_documents) != 4 or
                {(document["canonical_identity"]["payload"]["route"],
                  document["canonical_identity"]["payload"][
                      "category_level"])
                 for _reference, document in route_documents} != {
                    (release.SCALAR_ROUTE, "F"),
                    (release.SCALAR_ROUTE, "R"),
                    (release.A1_ROUTE, "F"),
                    (release.A1_ROUTE, "R"),
                }):
            raise ScalarA1ReleaseCleanReplayRejected(
                "clean replay lacks the four exact route manifests")
        route_root_bindings = _route_root_bindings(
            route_documents, route_roots)

        assurances = _documents(
            resolved, release.ASSURANCE_SCHEMA, release.loads_assurance)
        memberships = _documents(
            resolved, release.MEMBERSHIP_SCHEMA, release.loads_membership)
        pairs = _documents(
            resolved, release.PAIR_SCHEMA, release.loads_pair_disposition)
        scopes = _documents(
            resolved, release.SCOPE_SCHEMA, release.loads_selected_scope)
        partitions = _documents(
            resolved, release.PARTITION_SCHEMA, release.loads_partition)
        pair_qualifications = _documents(
            resolved, qualification.PAIR_QUALIFICATION_SCHEMA,
            qualification.loads_pair_qualification)
        partition_reference, partition_qualification = _one_document(
            resolved, qualification.PARTITION_QUALIFICATION_SCHEMA,
            qualification.loads_partition_qualification,
            "partition assurance qualification")
        support_documents = _documents(
            resolved, support.ORIGIN_SUPPORT_SCHEMA,
            support.loads_membership_origin_support)
        terminal_reference, terminal_document = _one_document(
            resolved, support.PARTITION_ORIGIN_SUPPORT_SCHEMA,
            support.loads_partition_origin_support,
            "partition origin support")
        if (
                len(assurances) != 4 or len(memberships) != 4 or
                len(pairs) != 1 or len(scopes) != 1 or
                len(partitions) != 1 or len(pair_qualifications) != 1 or
                len(support_documents) != 4 or
                terminal_reference["artifact_id"] != TERMINAL_ROOT_ID):
            raise ScalarA1ReleaseCleanReplayRejected(
                "clean replay claim/assurance multiplicities changed")

        qualification.validate_qualification_closure(
            partition_qualification, resolved, runtime_reference)
        support.validate_origin_support_closure(
            terminal_document, resolved)
        origin_lanes = _origin_lane_facts(
            resolved, support_documents, release)
        terminal_manifest_reference = _copy_exact(
            closure.manifest_reference(resolved.manifest))
        route_runtime_reference = _copy_exact(
            route_runtime.runtime_reference(route_runtime_document))
        forbidden_after = _forbidden_imports_present()
        if forbidden_after:
            raise ScalarA1ReleaseCleanReplayRejected(
                "clean replay imported a forbidden predecessor")

    body = {
        "activation": "local-clean-replay-candidate",
        "authority": AUTHORITY,
        "terminal_manifest": terminal_manifest_reference,
        "terminal_root": _copy_exact(terminal_reference),
        "profile_registry": _copy_exact(registry.reference),
        "route_runtime": route_runtime_reference,
        "downstream_runtime": _copy_exact(runtime_reference),
        "route_runtime_root_bindings": route_root_bindings,
        "artifact_count": len(resolved.artifact_ids),
        "typed_occurrence_count": resolved.manifest["body"][
            "dependency_occurrence_count"],
        "route_manifest_count": len(route_documents),
        "assurance_count": len(assurances),
        "membership_count": len(memberships),
        "pair_disposition_count": len(pairs),
        "selected_scope_count": len(scopes),
        "partition_count": len(partitions),
        "pair_qualification_count": len(pair_qualifications),
        "partition_qualification_count": 1,
        "membership_origin_support_count": len(support_documents),
        "partition_origin_support_count": 1,
        "origin_lane_facts": origin_lanes,
        "fatal_algebra_entrypoints": _entrypoint_rows(controls),
        "fatal_algebra_entrypoint_count": len(controls),
        "registered_fatal_algebra_entrypoints_invoked": [
            {"module": module_name, "callable": callable_name}
            for module_name, callable_name in invoked],
        "registered_fatal_algebra_entrypoints_not_invoked": not invoked,
        "registered_algebra_entrypoints_guarded_during_import": True,
        "registered_algebra_entrypoints_guarded_during_replay": True,
        "loaded_registered_algebra_entrypoints_guarded":
            entrypoint_guard_partition["loaded_entrypoints"],
        "loaded_registered_algebra_entrypoint_count": len(
            entrypoint_guard_partition["loaded_entrypoints"]),
        "unloaded_registered_algebra_modules_import_blocked":
            entrypoint_guard_partition["unloaded_modules"],
        "unloaded_registered_algebra_module_count": len(
            entrypoint_guard_partition["unloaded_modules"]),
        "loaded_function_object_code_guard_active_during_replay": True,
        "registered_algebra_module_reimport_blocked_during_replay": True,
        "registered_algebra_entrypoint_inventory_complete": False,
        "algebra_entrypoint_guard_scope": (
            "registered-exact-source-import-profile-then-loaded-function-"
            "object-and-late-module-import-guards"),
        "subprocess_and_other_thread_execution_guarded": False,
        "forbidden_predecessor_modules_present_before": forbidden_before,
        "forbidden_predecessor_modules_present_after": forbidden_after,
        "forbidden_predecessor_import_guard_active": True,
        "direct_profile_compiler_selected": True,
        "exact_archive_physical_closure_replayed": True,
        "high_level_qualification_and_origin_joins_replayed": True,
        "registered_category_algebra_entrypoint_invoked": False,
        "complete_category_algebra_nonexecution_established": False,
        "historical_vertical_imported": False,
        "independent_implementation": False,
        "independent_evidence": False,
        "complete_execution_influence_closure_established": False,
        "exact_source_byte_closure_established": False,
        "portable_package_complete": False,
        "out_of_package_trust_selected": False,
        "fresh_release_replay_complete": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = {
        "schema": SCHEMA,
        "replay_version": REPLAY_VERSION,
        "replay_id": _replay_id(body),
        "body": body,
    }
    validate_receipt(document)
    return document


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return schema


def validate_receipt(document, *, require_released=False):
    if require_released:
        raise ScalarA1ReleaseCleanReplayRejected(
            "clean replay candidate has no released authority")
    try:
        jsonschema.validate(document, _load_schema())
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise ScalarA1ReleaseCleanReplayRejected(
            "clean replay receipt failed its schema") from exc
    if document["replay_id"] != _replay_id(document["body"]):
        raise ScalarA1ReleaseCleanReplayRejected(
            "clean replay receipt identity changed")
    body = document["body"]
    fixed_references = _fixed_reference_expectations()
    if any(
            body[field] != reference
            for field, reference in fixed_references.items()):
        raise ScalarA1ReleaseCleanReplayRejected(
            "clean replay receipt changed a fixed artifact boundary")
    root_bindings = body["route_runtime_root_bindings"]
    root_references = _route_root_reference_expectations()
    if (
            [row["role"] for row in root_bindings] != list(_ROUTE_ROOT_IDS) or
            any(
                row["artifact"] != root_references[row["role"]]
                for row in root_bindings)):
        raise ScalarA1ReleaseCleanReplayRejected(
            "clean replay receipt changed a fixed route Runtime root")
    route_levels = {
        (row["route"], row["category_level"])
        for row in body["origin_lane_facts"]}
    if route_levels != {
            ("scalar_category", "F"), ("scalar_category", "R"),
            ("a1_symmetry", "F"), ("a1_symmetry", "R")}:
        raise ScalarA1ReleaseCleanReplayRejected(
            "clean replay receipt changed its route/level surface")
    expected_lanes = {
        ("scalar_category", "F"): ["category_coordinates"],
        ("scalar_category", "R"): ["category_coordinates"],
        ("a1_symmetry", "F"): ["symmetry_coordinates"],
        ("a1_symmetry", "R"): ["symmetry_coordinates"],
    }
    if any(
            row["lanes"] != expected_lanes[
                (row["route"], row["category_level"])]
            for row in body["origin_lane_facts"]):
        raise ScalarA1ReleaseCleanReplayRejected(
            "clean replay receipt changed a persisted proposal-origin lane")
    if (
            body["fatal_algebra_entrypoints"] !=
                _entrypoint_rows(_fatal_entrypoints()) or
            body["fatal_algebra_entrypoint_count"] !=
                len(_fatal_entrypoints()) or
            body["registered_fatal_algebra_entrypoints_invoked"] or
            body["forbidden_predecessor_modules_present_before"] or
            body["forbidden_predecessor_modules_present_after"]):
        raise ScalarA1ReleaseCleanReplayRejected(
            "clean replay receipt changed its exact denial controls")
    loaded_entrypoints = {
        (row["module"], row["callable"])
        for row in body[
            "loaded_registered_algebra_entrypoints_guarded"]}
    unloaded_modules = set(
        body["unloaded_registered_algebra_modules_import_blocked"])
    expected_entrypoints = set(_fatal_entrypoints())
    expected_modules = {module for module, _name in expected_entrypoints}
    if (
            body["loaded_registered_algebra_entrypoint_count"] !=
                len(loaded_entrypoints) or
            body["unloaded_registered_algebra_module_count"] !=
                len(unloaded_modules) or
            not unloaded_modules.issubset(expected_modules) or
            loaded_entrypoints != {
                row for row in expected_entrypoints
                if row[0] not in unloaded_modules}):
        raise ScalarA1ReleaseCleanReplayRejected(
            "clean replay receipt does not partition every registered "
            "entrypoint into a loaded code guard or blocked module")
    if any(
            document["body"][field] is not False
            for field in _FALSE_AUTHORITY_FIELDS):
        raise ScalarA1ReleaseCleanReplayRejected(
            "clean replay receipt crossed its no-authority boundary")
    CI.canonical_bytes(document)
    return document


def loads_receipt(raw, *, require_released=False):
    if not isinstance(raw, bytes):
        raise ScalarA1ReleaseCleanReplayRejected(
            "clean replay receipt is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseCleanReplayRejected(
            "clean replay receipt is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise ScalarA1ReleaseCleanReplayRejected(
            "clean replay receipt is not canonical")
    return validate_receipt(document, require_released=require_released)


def _write_once(path, raw):
    directory = os.path.dirname(os.path.abspath(path))
    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-clean-replay-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            # Publish one fully flushed inode without permitting replacement
            # of an earlier scientific receipt.
            os.link(temporary, path)
        except FileExistsError:
            with open(path, "rb") as handle:
                existing = handle.read()
            if existing != raw:
                raise ScalarA1ReleaseCleanReplayRejected(
                    "clean replay receipt output already exists with "
                    "different immutable bytes")
            return "IDEMPOTENT"
        return "PUBLISHED"
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    finally:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="replay the fixed direct terminal archive cleanly")
    parser.add_argument("--archive-directory", required=True)
    parser.add_argument("--receipt-output")
    arguments = parser.parse_args(argv)
    receipt = replay_archive(arguments.archive_directory)
    raw = CI.canonical_bytes(receipt)
    publication = None
    if arguments.receipt_output:
        publication = _write_once(arguments.receipt_output, raw)
    print(
        "scalar_a1_release_clean_direct_terminal_replay: " +
        receipt["replay_id"] + " artifacts=" +
        str(receipt["body"]["artifact_count"]) + " occurrences=" +
        str(receipt["body"]["typed_occurrence_count"]) +
        (" receipt=" + publication if publication else ""),
        flush=True)


if __name__ == "__main__":
    main()
