"""Derive the direct scalar/A1 authority-acceptance candidate inventory.

This additive v2 audit binds the reviewed semantic seed, both fixed Runtime
surfaces, the three direct adapter acceptance boundaries, and the exact
acceptance-relevant occurrences observed in the completed two-route terminal
graph.  It deliberately keeps four notions separate:

* profile dependency types are not artifact instances;
* observed artifact occurrences are not execution-influence edges;
* bound source bytes are not proof that an imported object was not replaced;
* a candidate rejection mechanism is not a persisted fresh replay receipt.

The primary inventory is therefore useful mechanical evidence, but the
authority graph remains unestablished until every negative boundary has a
fresh receipt and a distinct implementation reconstructs the same graph.
No scientific, release, admission, writer, product, external-union, or
genesis authority is granted here.
"""

import ast
import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import scalar_a1_release_direct_downstream_occurrence_observation as OBSERVED
import scalar_a1_release_profile_callback_binding as CALLBACKS
import scalar_a1_release_profile_registry_snapshot as SNAPSHOT
import scalar_a1_release_runtime_contract as ROUTE_RUNTIME
import scalar_a1_release_semantic_seed_manifest as SEED
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_origin_support_candidate as SUPPORT
import solver_verifier_category_v2_release_qualification_candidate as QUAL
import solver_verifier_category_v2_release_qualification_direct_runtime \
    as DOWNSTREAM_RUNTIME
import solver_verifier_contract as CONTRACT


SCHEMA = "scalar-a1-release-authority-acceptance-audit@v2-candidate"
AUDIT_VERSION = (
    "autotqft-scalar-a1-release-authority-acceptance@candidate-2")
AUDIT_PREFIX = "scalar-a1-release-authority-acceptance-v2-sha256-"
AUDIT_TAG = "autotqft-scalar-a1-release-authority-acceptance@v2"
AUTHORITY = (
    "direct_runtime_adapter_and_observed_instance_inventory_only_"
    "no_scientific_or_release_authority")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_AUDIT = os.path.join(
    _HERE,
    "scalar_a1_release_authority_acceptance_audit_v2_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scalar_a1_release_authority_acceptance_audit_v2_candidate.schema.json")

_FALSE_AUTHORITY_FIELDS = SEED._FALSE_AUTHORITY_FIELDS
_QUALIFICATION_PROFILE_COUNT = 83
_QUALIFICATION_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "e010c45b75950516bcf3a5fbcb02670f5668c3f6022e8db4b217fb9553844bc8")
_FORBIDDEN_ADAPTER_IMPORTS = frozenset({
    "atlas_runtime_contract_v10",
    "atlas_runtime_contract_v11",
    "atlas_runtime_contract_v12",
    "solver_verifier_category_v2_matrix_pair_adapter",
    "solver_verifier_category_v2_release_origin_support_adapter",
    "solver_verifier_category_v2_release_origin_support_profile_registry",
    "solver_verifier_category_v2_release_qualification_adapter",
    "solver_verifier_category_v2_release_qualification_profile_registry",
})

_STAGE_SPECS = {
    "route-membership-and-assurance": {
        "module": (
            "solver_verifier_category_v2_release_scalar_a1_direct_adapter"),
        "callable": "adapt_membership_chain",
        "runtime_import_alias": "RELEASE_RUNTIME",
        "runtime_module": "scalar_a1_release_runtime_contract",
        "runtime_guard": "_root_assignments",
        "runtime_guard_call": "RELEASE_RUNTIME.root_role_assignments",
        "stage_required_calls": (
            "CANDIDATE_ADAPTER._require_registry",
            "RELEASE.build_assurance_candidate",
            "RELEASE.build_membership_candidate",
            "RELEASE.build_route_manifest",
            "_root_assignments",
        ),
        "session_factory": None,
        "profile_compiler_call": None,
        "runtime_surface": "direct-route-runtime",
    },
    "pair-and-partition-assurance-qualification": {
        "module": (
            "solver_verifier_category_v2_release_qualification_direct_"
            "adapter"),
        "callable": "qualify_partition_candidate",
        "runtime_import_alias": "RUNTIME",
        "runtime_module": (
            "solver_verifier_category_v2_release_qualification_direct_"
            "runtime"),
        "runtime_guard": "_runtime_roots",
        "runtime_guard_call": "RUNTIME.root_role_assignments",
        "stage_required_calls": (
            "PROFILES.compile_direct_qualification_profile_registry_"
            "candidate",
            "QUAL.build_pair_qualification_candidate",
            "QUAL.build_partition_qualification_candidate",
            "RUNTIME.artifact_assignments",
            "RUNTIME.load_registry",
            "_require_session",
        ),
        "session_factory": "open_qualification_session",
        "profile_compiler_call": (
            "PROFILES.compile_direct_qualification_profile_registry_"
            "candidate"),
        "runtime_surface": "direct-downstream-runtime",
    },
    "selected-proposal-origin-support": {
        "module": (
            "solver_verifier_category_v2_release_origin_support_direct_"
            "adapter"),
        "callable": "assemble_partition_origin_support_candidate",
        "runtime_import_alias": "RUNTIME",
        "runtime_module": (
            "solver_verifier_category_v2_release_qualification_direct_"
            "runtime"),
        "runtime_guard": "_runtime_roots",
        "runtime_guard_call": "RUNTIME.root_role_assignments",
        "stage_required_calls": (
            "PROFILES.compile_direct_origin_support_profile_registry_"
            "candidate",
            "RUNTIME.load_registry",
            "SUPPORT.build_partition_origin_support_candidate",
            "_require_session",
        ),
        "session_factory": "open_origin_support_session",
        "profile_compiler_call": (
            "PROFILES.compile_direct_origin_support_profile_registry_"
            "candidate"),
        "runtime_surface": "direct-downstream-runtime",
    },
}

_ACCEPTANCE_SCHEMA_STAGE = {
    RELEASE.ROUTE_SCHEMA: "route-membership-and-assurance",
    RELEASE.ASSURANCE_SCHEMA: "route-membership-and-assurance",
    RELEASE.MEMBERSHIP_SCHEMA: "route-membership-and-assurance",
    RELEASE.PAIR_SCHEMA: "pair-and-partition-assurance-qualification",
    RELEASE.SCOPE_SCHEMA: "pair-and-partition-assurance-qualification",
    RELEASE.PARTITION_SCHEMA: "pair-and-partition-assurance-qualification",
    QUAL.PAIR_QUALIFICATION_SCHEMA:
        "pair-and-partition-assurance-qualification",
    QUAL.PARTITION_QUALIFICATION_SCHEMA:
        "pair-and-partition-assurance-qualification",
    SUPPORT.ORIGIN_SUPPORT_SCHEMA: "selected-proposal-origin-support",
    SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA:
        "selected-proposal-origin-support",
}

_CONTROL_SOURCE_PATHS = (
    "prototype/scalar_a1_release_direct_downstream_occurrence_observation.py",
    "prototype/scalar_a1_release_direct_downstream_occurrence_observation_"
    "test.py",
    "prototype/scalar_a1_release_profile_projection_test.py",
    "prototype/scalar_a1_release_profile_registry_snapshot_test.py",
    "prototype/scalar_a1_release_runtime_contract_test.py",
    "prototype/scalar_a1_release_semantic_seed_manifest_test.py",
    "prototype/solver_verifier_category_v2_release_candidate_test.py",
    "prototype/solver_verifier_category_v2_release_direct_downstream_"
    "adapter_test.py",
    "prototype/solver_verifier_category_v2_release_qualification_direct_"
    "runtime_test.py",
    "prototype/solver_verifier_category_v2_release_scalar_a1_direct_"
    "adapter_test.py",
)


class ScalarA1ReleaseAuthorityAcceptanceV2Rejected(ValueError):
    """The direct authority-acceptance candidate failed closed."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _audit_id(body):
    return AUDIT_PREFIX + _sha256(CI.canonical_bytes([AUDIT_TAG, body]))


def _repo_file(repo, relative):
    root = os.path.realpath(repo)
    path = os.path.realpath(os.path.join(root, *relative.split("/")))
    if (
            os.path.commonpath((root, path)) != root or
            not os.path.isfile(path) or os.path.islink(path)):
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "authority-acceptance source is absent, symbolic, or outside "
            "the repository")
    return path


def _source_row(repo, relative):
    raw = open(_repo_file(repo, relative), "rb").read()
    return {
        "logical_path": relative,
        "sha256": _sha256(raw),
        "byte_count": len(raw),
    }


def _load_exact_json_root(roots, role):
    try:
        reference, raw = roots[role]
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (KeyError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "Runtime root is not exact JSON: " + role) from exc
    if CI.canonical_bytes(document) not in {raw, raw[:-1]}:
        # A persisted canonical JSON root may carry exactly one transport LF.
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "Runtime root is not canonical exact JSON: " + role)
    return document, raw


def _root_rows(roots):
    return [{
        "role": role,
        "artifact": _copy_exact(reference),
    } for role, (reference, _raw) in sorted(roots.items())]


def _call_names(function):
    return {
        ast.unparse(node.func)
        for node in ast.walk(function)
        if isinstance(node, ast.Call)
    }


def _adapter_rows(seed, *, repo):
    rows = []
    for selected in seed["body"]["accepted_adapter_chain"]:
        stage = selected["stage"]
        spec = _STAGE_SPECS.get(stage)
        if spec is None or any(
                selected[key] != spec[key]
                for key in ("module", "callable")):
            raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
                "semantic seed names an unreviewed adapter stage")
        relative = "prototype/" + spec["module"].replace(".", "/") + ".py"
        path = _repo_file(repo, relative)
        raw = open(path, "rb").read()
        try:
            tree = ast.parse(raw, filename=relative)
        except SyntaxError as exc:
            raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
                "selected adapter source is not valid Python") from exc
        imports = {}
        imported_modules = set()
        for node in tree.body:
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports[alias.asname or alias.name] = alias.name
                    imported_modules.add(alias.name)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported_modules.add(node.module)
        functions = {
            node.name: node for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        if set(imports) & {"Runtime", "runtime"}:
            raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
                "selected adapter uses an ambiguous Runtime alias")
        if imports.get(spec["runtime_import_alias"]) != spec["runtime_module"]:
            raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
                "selected adapter changed its fixed Runtime import")
        if _FORBIDDEN_ADAPTER_IMPORTS & imported_modules:
            raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
                "selected adapter imports a forbidden predecessor or scope")
        try:
            stage_calls = _call_names(functions[spec["callable"]])
            guard_calls = _call_names(functions[spec["runtime_guard"]])
        except KeyError as exc:
            raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
                "selected adapter callable or Runtime guard is absent") from exc
        missing_calls = sorted(
            set(spec["stage_required_calls"]) - stage_calls)
        if missing_calls or spec["runtime_guard_call"] not in guard_calls:
            raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
                "selected adapter changed a fixed acceptance call")
        if spec["session_factory"] is not None:
            factory = functions.get(spec["session_factory"])
            if factory is None:
                raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
                    "selected adapter session factory is absent")
        rows.append({
            **_copy_exact(selected),
            "source": {
                "logical_path": relative,
                "sha256": _sha256(raw),
                "byte_count": len(raw),
            },
            "fixed_runtime_module": spec["runtime_module"],
            "fixed_runtime_import_alias": spec["runtime_import_alias"],
            "runtime_root_guard": spec["runtime_guard"],
            "runtime_root_guard_call": spec["runtime_guard_call"],
            "required_stage_calls": list(spec["stage_required_calls"]),
            "session_factory": spec["session_factory"],
            "fixed_profile_compiler_call": spec["profile_compiler_call"],
            "runtime_surface": spec["runtime_surface"],
            "forbidden_imports_present": [],
            "static_source_and_acceptance_call_binding_complete": True,
        })
    if [row["stage"] for row in rows] != list(_STAGE_SPECS):
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "selected adapter chain order changed")
    return rows


def _callback_rows(callback_binding, profile_schemas):
    rows = [{
        key: callback[key] for key in (
            "artifact_schema", "callback_role", "module", "qualname",
            "callable_kind", "source_logical_path", "source_sha256",
            "first_line")
    } for callback in callback_binding["body"]["callbacks"]]
    rows.sort(key=lambda row: (
        row["artifact_schema"], row["callback_role"], row["module"],
        row["qualname"], row["first_line"]))
    slots = {(row["artifact_schema"], row["callback_role"]) for row in rows}
    expected = {
        (schema, role)
        for schema in profile_schemas
        for role in ("dependency_extractor", "validator")}
    if slots != expected or len(rows) != len(slots):
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "profile callback acceptance slots are incomplete or repeated")
    return rows


def _direct_downstream_profile_references(snapshot):
    """Project the frozen 83-profile ancestor without loading callbacks."""
    origin_schemas = {
        SUPPORT.ORIGIN_SUPPORT_SCHEMA,
        SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA,
    }
    qualification_body = _copy_exact(snapshot["body"])
    qualification_body["profiles"] = [
        row for row in qualification_body["profiles"]
        if row["artifact_schema"] not in origin_schemas]
    qualification = CLOSURE._mint_registry_document(qualification_body)
    CLOSURE.validate_profile_registry(qualification)
    if (
            qualification["registry_id"] != _QUALIFICATION_REGISTRY_ID or
            len(qualification["body"]["profiles"]) !=
                _QUALIFICATION_PROFILE_COUNT):
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "frozen 83-profile qualification projection changed")
    qualification_raw = CI.canonical_bytes(qualification)
    origin_raw = CI.canonical_bytes(snapshot)
    return (
        CONTRACT.artifact_reference(
            qualification["registry_id"], CLOSURE.PROFILE_REGISTRY_SCHEMA,
            qualification_raw),
        CONTRACT.artifact_reference(
            snapshot["registry_id"], CLOSURE.PROFILE_REGISTRY_SCHEMA,
            origin_raw),
    )


def _route_profile_reference(observation, references):
    route_ids = {
        artifact_id for artifact_id, reference in references.items()
        if reference["artifact_schema"] == RELEASE.ROUTE_SCHEMA}
    profile_ids = {
        edge["dependency_artifact_id"]
        for edge in observation["body"]["dependency_occurrences"]
        if edge["dependent_artifact_id"] in route_ids and
        edge["role"] == "source_profile_registry"}
    if len(route_ids) != 4 or len(profile_ids) != 1:
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "observed route-profile acceptance surface changed")
    return _copy_exact(references[next(iter(profile_ids))])


def _route_role_inventory(observation, references, seed):
    route_ids = {
        artifact_id for artifact_id, reference in references.items()
        if reference["artifact_schema"] == RELEASE.ROUTE_SCHEMA}
    grouped = {artifact_id: [] for artifact_id in route_ids}
    for edge in observation["body"]["dependency_occurrences"]:
        if (
                edge["dependent_artifact_id"] in route_ids and
                edge["role"] == "route_role_artifact"):
            try:
                role = edge["occurrence"].split("-", 2)[2]
            except (AttributeError, IndexError) as exc:
                raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
                    "observed route-role occurrence is malformed") from exc
            grouped[edge["dependent_artifact_id"]].append(role)
    expected = {
        row["category_level"]: tuple(
            role["role"] for role in row["roles"])
        for row in seed["body"]["release_role_requirements"]}
    observed = [tuple(rows) for _artifact_id, rows in sorted(grouped.items())]
    if (
            observed.count(expected["F"]) != 2 or
            observed.count(expected["R"]) != 2 or
            len(observed) != 4):
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "observed route-role inventories differ from the semantic seed")
    return {
        "route_manifest_count": len(observed),
        "f_role_inventory_occurrence_count": observed.count(expected["F"]),
        "r_role_inventory_occurrence_count": observed.count(expected["R"]),
        "route_role_artifact_occurrence_count": sum(map(len, observed)),
        "route_labels_rederived_from_persisted_artifact_bytes": False,
    }


def _acceptance_instance_edges(observation, references):
    rows = []
    for edge in observation["body"]["dependency_occurrences"]:
        dependent = references[edge["dependent_artifact_id"]]
        stage = _ACCEPTANCE_SCHEMA_STAGE.get(dependent["artifact_schema"])
        if stage is None:
            continue
        if (
                dependent["artifact_schema"] == RELEASE.ROUTE_SCHEMA and
                edge["role"] != "route_role_artifact"):
            continue
        rows.append({
            "stage": stage,
            "dependent_artifact": _copy_exact(dependent),
            "role": edge["role"],
            "occurrence": edge["occurrence"],
            "dependency_artifact": _copy_exact(
                references[edge["dependency_artifact_id"]]),
        })
    rows.sort(key=lambda row: (
        row["stage"], row["dependent_artifact"]["artifact_id"],
        row["role"], row["occurrence"],
        row["dependency_artifact"]["artifact_id"]))
    if not rows:
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "observed terminal graph has no selected acceptance edges")
    return rows


def _downstream_runtime_occurrences(document, observation, references):
    runtime_reference = DOWNSTREAM_RUNTIME.runtime_reference(document)
    rows = [{
        "dependent_artifact": _copy_exact(runtime_reference),
        "role": occurrence.role,
        "occurrence": occurrence.occurrence,
        "dependency_artifact": _copy_exact(occurrence.reference),
    } for occurrence in DOWNSTREAM_RUNTIME.RUNTIME_RECORD.artifact_occurrences(
        document)]
    rows.sort(key=lambda row: (
        row["role"], row["occurrence"],
        row["dependency_artifact"]["artifact_id"]))
    actual = {
        (edge["role"], edge["occurrence"], edge["dependency_artifact_id"])
        for edge in observation["body"]["dependency_occurrences"]
        if edge["dependent_artifact_id"] == runtime_reference["artifact_id"]}
    expected = {
        (row["role"], row["occurrence"],
         row["dependency_artifact"]["artifact_id"])
        for row in rows}
    if actual != expected or any(
            row["dependency_artifact"]["artifact_id"] not in references
            for row in rows):
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "downstream Runtime component occurrences changed")
    return rows


def _denial_inventory(control_sources):
    evidence = {
        row["logical_path"]: row for row in control_sources}

    def paths(*values):
        return [_copy_exact(evidence[value]) for value in values]

    covered = (
        "candidate rejection mechanism is exact, but no persisted fresh "
        "negative-replay receipt is bound")
    return [
        {
            "denial_class": "caller-or-legacy-runtime-capability",
            "candidate_rejection_mechanism_bound": True,
            "persisted_fresh_replay_receipt_bound": False,
            "evidence_sources": paths(
                "prototype/scalar_a1_release_runtime_contract_test.py",
                "prototype/solver_verifier_category_v2_release_"
                "qualification_direct_runtime_test.py",
                "prototype/solver_verifier_category_v2_release_direct_"
                "downstream_adapter_test.py",
                "prototype/solver_verifier_category_v2_release_scalar_a1_"
                "direct_adapter_test.py"),
            "remaining_obligation": covered,
        },
        {
            "denial_class": "crossed-runtime-root-or-process-local-session",
            "candidate_rejection_mechanism_bound": True,
            "persisted_fresh_replay_receipt_bound": False,
            "evidence_sources": paths(
                "prototype/scalar_a1_release_runtime_contract_test.py",
                "prototype/solver_verifier_category_v2_release_direct_"
                "downstream_adapter_test.py",
                "prototype/solver_verifier_category_v2_release_scalar_a1_"
                "direct_adapter_test.py"),
            "remaining_obligation": covered,
        },
        {
            "denial_class": "missing-or-extra-profile",
            "candidate_rejection_mechanism_bound": True,
            "persisted_fresh_replay_receipt_bound": False,
            "evidence_sources": paths(
                "prototype/scalar_a1_release_profile_registry_snapshot_"
                "test.py"),
            "remaining_obligation": covered,
        },
        {
            "denial_class": "missing-or-extra-release-role",
            "candidate_rejection_mechanism_bound": True,
            "persisted_fresh_replay_receipt_bound": False,
            "evidence_sources": paths(
                "prototype/scalar_a1_release_semantic_seed_manifest_test.py",
                "prototype/solver_verifier_category_v2_release_candidate_"
                "test.py"),
            "remaining_obligation": covered,
        },
        {
            "denial_class": "missing-extra-or-retargeted-artifact-occurrence",
            "candidate_rejection_mechanism_bound": True,
            "persisted_fresh_replay_receipt_bound": False,
            "evidence_sources": paths(
                "prototype/scalar_a1_release_direct_downstream_occurrence_"
                "observation.py",
                "prototype/scalar_a1_release_direct_downstream_occurrence_"
                "observation_test.py"),
            "remaining_obligation": covered,
        },
        {
            "denial_class": "matrix-or-other-unselected-scope-schema-result",
            "candidate_rejection_mechanism_bound": True,
            "persisted_fresh_replay_receipt_bound": False,
            "evidence_sources": paths(
                "prototype/scalar_a1_release_profile_projection_test.py",
                "prototype/scalar_a1_release_profile_registry_snapshot_"
                "test.py",
                "prototype/scalar_a1_release_runtime_contract_test.py"),
            "remaining_obligation": covered,
        },
        {
            "denial_class": "caller-callback-injection-or-resolver-bypass",
            "candidate_rejection_mechanism_bound": True,
            "persisted_fresh_replay_receipt_bound": False,
            "evidence_sources": paths(
                "prototype/scalar_a1_release_profile_projection_test.py",
                "prototype/scalar_a1_release_runtime_contract_test.py"),
            "remaining_obligation": covered,
        },
        {
            "denial_class": "terminal-output-root-substitution",
            "candidate_rejection_mechanism_bound": True,
            "persisted_fresh_replay_receipt_bound": False,
            "evidence_sources": paths(
                "prototype/scalar_a1_release_direct_downstream_occurrence_"
                "observation.py",
                "prototype/scalar_a1_release_direct_downstream_occurrence_"
                "observation_test.py"),
            "remaining_obligation": covered,
        },
        {
            "denial_class": "deferred-authority-field-escalation",
            "candidate_rejection_mechanism_bound": True,
            "persisted_fresh_replay_receipt_bound": False,
            "evidence_sources": paths(
                "prototype/scalar_a1_release_runtime_contract_test.py",
                "prototype/solver_verifier_category_v2_release_"
                "qualification_direct_runtime_test.py",
                "prototype/scalar_a1_release_direct_downstream_occurrence_"
                "observation_test.py"),
            "remaining_obligation": covered,
        },
        {
            "denial_class": "static-adapter-source-or-import-substitution",
            "candidate_rejection_mechanism_bound": True,
            "persisted_fresh_replay_receipt_bound": False,
            "evidence_sources": paths(
                "prototype/solver_verifier_category_v2_release_direct_"
                "downstream_adapter_test.py",
                "prototype/solver_verifier_category_v2_release_scalar_a1_"
                "direct_adapter_test.py"),
            "remaining_obligation": covered,
        },
        {
            "denial_class": (
                "post-import-monkeypatch-or-hostile-process-substitution"),
            "candidate_rejection_mechanism_bound": False,
            "persisted_fresh_replay_receipt_bound": False,
            "evidence_sources": [],
            "remaining_obligation": (
                "enforce the selected imports and callbacks in the sealed "
                "fresh release process, then persist adversarial replay"),
        },
        {
            "denial_class": "portable-package-byte-or-trust-substitution",
            "candidate_rejection_mechanism_bound": False,
            "persisted_fresh_replay_receipt_bound": False,
            "evidence_sources": [],
            "remaining_obligation": (
                "bind the portable exact-byte package, distinct verifier, "
                "and out-of-package trust record before replay"),
        },
    ]


def expected_document(*, repo=REPO):
    seed, seed_raw = SEED.load_manifest()
    SEED.validate_document(seed, repo=repo)

    route_document, _route_raw = ROUTE_RUNTIME.load_runtime(repo=repo)
    route_capability = ROUTE_RUNTIME.open_runtime()
    route_roots = ROUTE_RUNTIME.root_role_assignments(route_capability)
    if set(route_roots) != set(seed["body"]["direct_runtime_root_roles"]):
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "direct route Runtime roots differ from the semantic seed")
    bound_seed, bound_seed_raw = _load_exact_json_root(
        route_roots, "semantic_seed_manifest_root")
    if bound_seed != seed or bound_seed_raw != seed_raw:
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "direct route Runtime binds another semantic seed")
    snapshot, _snapshot_raw = _load_exact_json_root(
        route_roots, "profile_registry_root")
    callbacks, _callback_raw = _load_exact_json_root(
        route_roots, "callback_binding_root")
    SNAPSHOT.validate_registry(snapshot)
    CALLBACKS.validate_document(callbacks, repo=repo)
    profile_graph = SNAPSHOT.authority_acceptance_profile_graph(snapshot)
    callback_rows = _callback_rows(
        callbacks, profile_graph["reachable_artifact_schemas"])

    downstream_document, _downstream_raw = DOWNSTREAM_RUNTIME.load_registry(
        repo=repo)
    downstream_capability = (
        DOWNSTREAM_RUNTIME.open_category_release_qualification_runtime(
            repo=repo))
    downstream_roots = DOWNSTREAM_RUNTIME.root_role_assignments(
        downstream_capability, repo=repo)

    observation, observation_raw = OBSERVED.load_observation()
    observation_facts = OBSERVED.validate_observation(
        observation, runtime_document=downstream_document)
    references = {
        row["artifact_id"]: row
        for row in observation["body"]["artifact_index"]}
    terminal_reference = references[OBSERVED.TERMINAL_ROOT_ID]
    if terminal_reference["artifact_schema"] != (
            SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA):
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "terminal observation root profile changed")

    qualification_registry_reference, origin_registry_reference = (
        _direct_downstream_profile_references(snapshot))

    adapter_rows = _adapter_rows(seed, repo=repo)
    route_profile = _route_profile_reference(observation, references)
    route_roles = _route_role_inventory(observation, references, seed)
    acceptance_edges = _acceptance_instance_edges(observation, references)
    runtime_occurrences = _downstream_runtime_occurrences(
        downstream_document, observation, references)

    shared_runtime_roots = []
    for route_role, (route_reference, _route_bytes) in sorted(
            route_roots.items()):
        for downstream_role, (downstream_reference, _downstream_bytes) in (
                sorted(downstream_roots.items())):
            if route_reference == downstream_reference:
                shared_runtime_roots.append({
                    "route_runtime_role": route_role,
                    "downstream_runtime_role": downstream_role,
                    "artifact": _copy_exact(route_reference),
                })

    control_sources = [
        _source_row(repo, relative) for relative in _CONTROL_SOURCE_PATHS]
    denial_inventory = _denial_inventory(control_sources)
    open_denials = [
        row["denial_class"] for row in denial_inventory
        if not (
            row["candidate_rejection_mechanism_bound"] and
            row["persisted_fresh_replay_receipt_bound"])]
    stage_counts = {
        stage: sum(row["stage"] == stage for row in acceptance_edges)
        for stage in _STAGE_SPECS}

    body = {
        "activation": "direct-runtime-and-instance-evidence-candidate",
        "authority": AUTHORITY,
        "accepted_architecture": (
            "adr-0043-exact-authority-projection-four-closure"),
        "semantic_seed": {
            "artifact": _copy_exact(
                route_roots["semantic_seed_manifest_root"][0]),
            "manifest_id": seed["manifest_id"],
            "accepted_proposition": seed["body"]["accepted_proposition"],
            "accepted_routes": _copy_exact(seed["body"]["accepted_routes"]),
            "accepted_identity_profiles": _copy_exact(
                seed["body"]["accepted_identity_profiles"]),
            "complete_n_eligibility": _copy_exact(
                seed["body"]["complete_n_eligibility"]),
        },
        "route_runtime_acceptance": {
            "runtime": _copy_exact(
                route_roots["runtime_contract_semantic_root"][0]),
            "capability_root_occurrences": _root_rows(route_roots),
            "capability_root_occurrence_count": len(route_roots),
            "projected_route_root_roles": list(
                seed["body"]["route_manifest_root_roles"]),
            "projected_route_roots": [{
                "role": role,
                "artifact": _copy_exact(route_roots[role][0]),
            } for role in seed["body"]["route_manifest_root_roles"]],
        },
        "downstream_runtime_acceptance": {
            "runtime": _copy_exact(
                DOWNSTREAM_RUNTIME.runtime_reference(downstream_document)),
            "capability_root_occurrences": _root_rows(downstream_roots),
            "capability_root_occurrence_count": len(downstream_roots),
            "runtime_component_occurrences": runtime_occurrences,
            "runtime_component_occurrence_count": len(runtime_occurrences),
            "qualification_profile_registry": _copy_exact(
                qualification_registry_reference),
            "qualification_profile_count": _QUALIFICATION_PROFILE_COUNT,
            "origin_support_profile_registry": _copy_exact(
                origin_registry_reference),
            "origin_support_profile_count": SNAPSHOT.PROFILE_COUNT,
        },
        "shared_runtime_roots": shared_runtime_roots,
        "shared_runtime_root_count": len(shared_runtime_roots),
        "selected_component": _copy_exact(
            seed["body"]["selected_component"]),
        "type_acceptance_profile_graph": profile_graph,
        "type_acceptance_profile_count": len(
            profile_graph["reachable_artifact_schemas"]),
        "type_acceptance_edge_count": len(
            profile_graph["typed_dependency_edges"]),
        "profile_callback_bindings": callback_rows,
        "profile_callback_binding_count": len(callback_rows),
        "adapter_acceptance_stages": adapter_rows,
        "adapter_acceptance_stage_count": len(adapter_rows),
        "terminal_instance_observation": {
            "manifest": _copy_exact(CLOSURE.manifest_reference(observation)),
            "manifest_sha256": _sha256(observation_raw),
            "transport_byte_count": len(observation_raw),
            "terminal_root": _copy_exact(terminal_reference),
            "artifact_count": observation_facts["artifact_count"],
            "typed_occurrence_count": observation_facts[
                "dependency_occurrence_count"],
            "selected_acceptance_edges": acceptance_edges,
            "selected_acceptance_edge_count": len(acceptance_edges),
            "selected_acceptance_dependent_artifact_count": len({
                row["dependent_artifact"]["artifact_id"]
                for row in acceptance_edges}),
            "selected_acceptance_dependency_artifact_count": len({
                row["dependency_artifact"]["artifact_id"]
                for row in acceptance_edges}),
            "selected_acceptance_edge_count_by_stage": stage_counts,
            "route_input_profile_registry": route_profile,
            **route_roles,
            "integrated_direct_downstream_differential_complete": True,
            "persisted_artifact_payload_bytes_complete": False,
        },
        "acceptance_instance_edge_selection_rule": {
            "selected_consumer_schemas": [{
                "artifact_schema": schema,
                "stage": stage,
                "accepted_roles": (
                    ["route_role_artifact"]
                    if schema == RELEASE.ROUTE_SCHEMA else ["*"]),
            } for schema, stage in sorted(_ACCEPTANCE_SCHEMA_STAGE.items())],
            "route_manifest_source_closure_occurrences_excluded": True,
            "exclusion_reason": (
                "source-closure and transport occurrences remain in the "
                "complete terminal manifest and belong to the distinct "
                "artifact/source closures; only declared route roles are "
                "authority-acceptance edges"),
        },
        "denial_control_sources": control_sources,
        "negative_authority_boundary_inventory": denial_inventory,
        "open_negative_authority_boundaries": open_denials,
        "deferred_authority_sinks": [{
            "claim_class": claim_class,
            "accepted_by_selected_surface": False,
        } for claim_class in seed["body"]["deferred_claim_classes"]],
        "profile_type_edges_are_instance_edges": False,
        "terminal_occurrence_manifest_is_authority_graph": False,
        "source_presence_proves_runtime_acceptance": False,
        "semantic_seed_exactly_bound": True,
        "route_runtime_root_surface_exactly_bound": True,
        "downstream_runtime_root_surface_exactly_bound": True,
        "profile_descriptor_and_callback_inventory_complete": True,
        "static_adapter_acceptance_edges_exactly_bound": True,
        "observed_terminal_acceptance_edge_inventory_complete": True,
        "negative_authority_boundary_replay_complete": False,
        "authority_acceptance_graph_established": False,
        "independent_authority_graph_reconstruction_complete": False,
        "activation_blockers": [
            "enforce_and_replay_every_open_negative_authority_boundary",
            "independently_reconstruct_the_complete_authority_graph_and_"
            "prove_exact_set_equality",
            "close_execution_influence_and_exact_source_byte_graphs",
            "bind_complete_artifact_payload_and_typed_occurrence_package",
            "bind_portable_package_out_of_package_trust_and_fresh_release_"
            "replay",
        ],
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return {
        "schema": SCHEMA,
        "audit_version": AUDIT_VERSION,
        "audit_id": _audit_id(body),
        "body": body,
    }


def _load_schema(repo=REPO):
    relative = os.path.relpath(SCHEMA_PATH, REPO).replace(os.sep, "/")
    return json.loads(open(
        _repo_file(repo, relative), encoding="utf-8").read())


def validate_document(document, *, repo=REPO, require_released=False):
    if require_released:
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "authority-acceptance v2 candidate has no released authority")
    try:
        schema = _load_schema(repo)
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(document, schema)
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "authority-acceptance v2 candidate failed its exact schema") \
            from exc
    if document != expected_document(repo=repo):
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "authority-acceptance v2 candidate differs from exact inputs")
    return document


def load_audit(
        path=DEFAULT_AUDIT, *, expected_audit_id=None, repo=REPO,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "authority-acceptance v2 candidate is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "authority-acceptance v2 candidate bytes are not canonical")
    validate_document(
        document, repo=repo, require_released=require_released)
    if (
            expected_audit_id is not None and
            document["audit_id"] != expected_audit_id):
        raise ScalarA1ReleaseAuthorityAcceptanceV2Rejected(
            "authority-acceptance v2 candidate differs from its binding")
    return document, raw


if __name__ == "__main__":
    print(CI.canonical_json(expected_document()))
