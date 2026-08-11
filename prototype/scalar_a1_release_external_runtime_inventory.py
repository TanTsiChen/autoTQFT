"""Path-free exact-byte inventory of the current scalar/A1 runtime inputs.

This candidate is an observation of named bytes in the current development
environment.  It is deliberately not a portable package, an execution
allowlist, a proof that excluded bytes are unreachable, a native-loader
closure, a source-trust statement, or release authority.  In particular, the
current Python virtual-environment launcher and the Julia version selector are
machine-local; a released unit must replace them with a sealed direct entry
and independently replay the relocated package.

The inventory keeps verifier Python distributions separate from producer-only
SAT distributions, retains every installed-distribution file occurrence, and
binds conservative whole Julia application/depot subtrees.  Tree scans are
performed twice and must agree.  That detects ordinary concurrent mutation;
it does not turn a mutable live filesystem into an immutable snapshot.
"""

import hashlib
import importlib.metadata
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import unicodedata

import scalar_a1_release_execution_boundary_manifest as EXECUTION_BOUNDARY
import scalar_a1_release_runtime_record as RUNTIME_RECORD


SCHEMA = "scalar-a1-release-external-runtime-inventory@v1-candidate"
INVENTORY_VERSION = (
    "autotqft-scalar-a1-release-external-runtime-inventory@candidate-1")
INVENTORY_PREFIX = "scalar-a1-release-external-runtime-inventory-sha256-"
INVENTORY_TAG = "autotqft-scalar-a1-release-external-runtime-inventory@v1"
ROOT_TAG = "autotqft-scalar-a1-release-external-runtime-root@v1"
AUTHORITY = (
    "current_environment_byte_inventory_no_execution_closure_or_authority")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_INVENTORY = os.path.join(
    _HERE, "scalar_a1_release_external_runtime_inventory_v1_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scalar_a1_release_external_runtime_inventory_v1_candidate.schema.json")

_CORE_REQUIREMENTS = "requirements.txt"
_PRODUCER_REQUIREMENTS = "requirements-sat-evidence.txt"
_JULIA_PROJECT = "prototype/jl/Project.toml"
_JULIA_MANIFEST = "prototype/jl/Manifest.toml"
_SAT_TOOLCHAIN = "prototype/toolchains/sat_evidence_toolchain_v1.json"
_INVENTORY_PRIMARY_SOURCE = (
    "prototype/scalar_a1_release_external_runtime_inventory.py")
_INVENTORY_INDEPENDENT_SOURCE = (
    "prototype/scalar_a1_release_external_runtime_inventory_independent.py")
_INVENTORY_SCHEMA_SOURCE = (
    "prototype/schemas/"
    "scalar_a1_release_external_runtime_inventory_v1_candidate.schema.json")

_VERIFIER_DISTRIBUTIONS = frozenset({
    "attrs", "jsonschema", "jsonschema-specifications", "mpmath", "numpy",
    "referencing", "rpds-py", "sympy", "typing-extensions",
})
_PRODUCER_DISTRIBUTIONS = frozenset({"python-sat", "six"})
_SELECTED_DEPOT_ROOTS = (
    "artifacts", "packages", "scratchspaces")
_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority", "release_authority", "admission_authority",
    "current_view_authority", "writer_authority", "product_authority",
    "external_union_authority", "genesis_authority",
)
_OPEN_CLOSURE_FIELDS = (
    "complete_execution_influence_closure",
    "complete_external_runtime_byte_closure",
    "native_loader_and_system_library_closure_complete",
    "julia_manifest_to_package_artifact_reachability_complete",
    "excluded_bytes_proven_unreachable",
    "extended_attribute_acl_and_hardlink_topology_closed",
    "third_party_source_checkout_independently_reverified",
    "out_of_package_trust_record_selected",
    "portable_package_complete",
    "relocation_replay_complete",
    "fresh_release_replay_complete",
)
_BODY_FIELDS = frozenset({
    "activation", "authority", "accepted_decision_handles",
    "selected_direct_runtime", "execution_boundary_manifest",
    "repository_pin_sources", "observation_platform",
    "python_launcher_control", "python_distribution_records",
    "python_distribution_file_occurrences", "native_tool_observations",
    "sat_install_receipt_root", "inventory_roots",
    "unselected_julia_depot_entries", "inventory_summary",
    "scope_and_stability", "activation_blockers",
    *_FALSE_AUTHORITY_FIELDS,
})
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_GIT_COMMIT = re.compile(r"^[0-9a-f]{40}$")
_SAFE_ROOT_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_REQUIREMENT = re.compile(
    r"([A-Za-z0-9_.-]+)==([A-Za-z0-9][A-Za-z0-9_.+!-]*)")

_PIN_SOURCE_CONTRACT = {
    _CORE_REQUIREMENTS: ("python-requirements-source@v1", "text/plain"),
    _PRODUCER_REQUIREMENTS: (
        "python-requirements-source@v1", "text/plain"),
    _INVENTORY_PRIMARY_SOURCE: ("python-source@v1", "text/plain"),
    _INVENTORY_INDEPENDENT_SOURCE: ("python-source@v1", "text/plain"),
    _INVENTORY_SCHEMA_SOURCE: (
        "json-schema-source@v1", "application/json"),
    _JULIA_MANIFEST: ("julia-manifest-source@v1", "text/plain"),
    _JULIA_PROJECT: ("julia-project-source@v1", "text/plain"),
    _SAT_TOOLCHAIN: (
        "sat-evidence-toolchain-manifest@v1", "application/json"),
}

_ROOT_CONTRACT = {
    "cpython-base-runtime": (
        "shared-python-language-runtime",
        "whole-base-runtime-minus-site-packages-and-bytecode-caches"),
    "julia-application-runtime": (
        "shared-julia-language-runtime",
        "conservative-whole-current-application-tree"),
    "julia-depot-artifacts": (
        "co-present-julia-native-artifact-bytes",
        "conservative-whole-current-depot-subtree-not-an-allowlist"),
    "julia-depot-packages": (
        "co-present-julia-package-source-bytes",
        "conservative-whole-current-depot-subtree-not-an-allowlist"),
    "julia-depot-scratchspaces": (
        "co-present-julia-package-runtime-scratch-bytes",
        "conservative-whole-current-depot-subtree-not-an-allowlist"),
    "native-cadical-lrat-producer": (
        "untrusted-proof-producer", "single-configured-executable"),
    "native-lrat-reference-checker": (
        "development-reference-checker-no-solo-authority",
        "single-configured-executable"),
    "python-producer-only-sat-distributions": (
        "untrusted-producer-only-python-dependencies",
        "exact-installed-distribution-record-union"),
    "python-verifier-core-distributions": (
        "primary-verifier-python-dependencies",
        "exact-installed-distribution-record-union"),
}

_SCOPE_AND_STABILITY = {
    "current_named_bytes_inventoried": True,
    "two_pass_live_tree_and_file_stability_observed": True,
    "mutable_live_filesystem_is_immutable_snapshot": False,
    "independent_inventory_reconstruction_complete": True,
    "independent_replay_fresh_process_required": True,
    "co_present_bytes_are_an_execution_allowlist": False,
    "python_site_packages_auto_import_permitted_in_sealed_verifier": False,
    "sealed_python_dependency_root_injection_implemented": False,
    **{field: False for field in _OPEN_CLOSURE_FIELDS},
}

_ACTIVATION_BLOCKERS = [
    "enforce_separate_producer_verifier_process_and_immutable_handoff",
    "replace_machine_local_python_and_julia_selectors_with_sealed_direct_"
    "entries",
    "close_or_fail_closed_native_loader_system_library_and_dynamic_execution_"
    "influences",
    "derive_exact_julia_manifest_package_artifact_and_scratch_reachability_"
    "without_deleting_conservative_bytes",
    "inject_only_the_sealed_python_verifier_dependency_root_after_isolated_"
    "startup",
    "bind_typed_artifact_occurrences_and_external_source_trust",
    "build_relocate_and_independently_replay_the_portable_package",
    "complete_fresh_release_replay_and_authority_acceptance",
]


class ScalarA1ReleaseExternalRuntimeInventoryRejected(ValueError):
    """The path-free external-runtime inventory failed closed."""


def _reject(message):
    raise ScalarA1ReleaseExternalRuntimeInventoryRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def _normalized_distribution(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def _portable_path(relative, *, allow_payload=False):
    if allow_payload and relative == "payload":
        return relative
    if (
            not isinstance(relative, str) or not relative or
            relative.startswith("/") or "\\" in relative or
            unicodedata.normalize("NFC", relative) != relative or
            any(part in {"", ".", ".."} for part in relative.split("/"))):
        _reject("external-runtime inventory contains a nonportable path")
    return relative


def _path_inside(path, root):
    try:
        return os.path.commonpath((os.path.realpath(path), root)) == root
    except ValueError:
        return False


def _relative_inside(path, root):
    root = os.path.realpath(root)
    absolute = os.path.abspath(path)
    try:
        if os.path.commonpath((absolute, root)) != root:
            _reject("selected runtime path escapes its logical root")
    except ValueError:
        _reject("selected runtime path is on another filesystem root")
    relative = os.path.relpath(absolute, root).replace(os.sep, "/")
    return _portable_path(relative)


def _stable_regular_file(path, relative):
    before = os.stat(path, follow_symlinks=False)
    if not stat.S_ISREG(before.st_mode):
        _reject("selected runtime entry is not a regular file")
    digest = _sha256_file(path)
    after = os.stat(path, follow_symlinks=False)
    identity_before = (
        before.st_dev, before.st_ino, before.st_mode, before.st_size,
        before.st_mtime_ns)
    identity_after = (
        after.st_dev, after.st_ino, after.st_mode, after.st_size,
        after.st_mtime_ns)
    if identity_before != identity_after:
        _reject("selected runtime file changed while it was hashed")
    return {
        "logical_path": _portable_path(relative, allow_payload=True),
        "kind": "regular-file",
        "sha256": digest,
        "byte_count": after.st_size,
        "executable": bool(after.st_mode & 0o111),
    }


def _relative_symlink_entry(path, relative, root):
    target = os.readlink(path)
    if (
            not target or os.path.isabs(target) or "\\" in target or
            "\x00" in target or unicodedata.normalize("NFC", target) != target):
        _reject("selected runtime tree contains a nonportable symlink")
    resolved = os.path.realpath(path)
    if not os.path.exists(resolved) or not _path_inside(resolved, root):
        _reject("selected runtime symlink is broken or escapes its root")
    return {
        "logical_path": _portable_path(relative),
        "kind": "relative-symbolic-link",
        "target": target.replace(os.sep, "/"),
    }


def _scan_tree_once(root, *, skip=None):
    root = os.path.realpath(root)
    if not os.path.isdir(root) or os.path.islink(root):
        _reject("selected runtime tree root is absent or symbolic")
    entries = []

    def visit(directory, prefix):
        try:
            children = sorted(os.scandir(directory), key=lambda row: row.name)
        except OSError as exc:
            raise ScalarA1ReleaseExternalRuntimeInventoryRejected(
                "selected runtime tree could not be read") from exc
        for child in children:
            if (
                    "/" in child.name or "\\" in child.name or
                    unicodedata.normalize("NFC", child.name) != child.name):
                _reject("selected runtime tree contains a nonportable name")
            relative = child.name if not prefix else prefix + "/" + child.name
            info = child.stat(follow_symlinks=False)
            is_directory = stat.S_ISDIR(info.st_mode)
            if skip is not None and skip(relative, is_directory):
                continue
            if stat.S_ISLNK(info.st_mode):
                entries.append(_relative_symlink_entry(
                    child.path, relative, root))
            elif is_directory:
                entries.append({
                    "logical_path": _portable_path(relative),
                    "kind": "directory",
                })
                visit(child.path, relative)
            elif stat.S_ISREG(info.st_mode):
                entries.append(_stable_regular_file(child.path, relative))
            else:
                _reject("selected runtime tree contains a special file")

    visit(root, "")
    entries.sort(key=lambda row: row["logical_path"])
    return entries


def _scan_tree_stable(root, *, skip=None):
    first = _scan_tree_once(root, skip=skip)
    second = _scan_tree_once(root, skip=skip)
    if first != second:
        _reject("selected runtime tree changed between inventory passes")
    return first


def _root_record(root_id, role, selection, entries):
    if _SAFE_ROOT_ID.fullmatch(root_id) is None:
        _reject("external-runtime inventory root identifier is invalid")
    paths = [entry["logical_path"] for entry in entries]
    if paths != sorted(paths) or len(paths) != len(set(paths)):
        _reject("external-runtime root entries are not sorted and unique")
    file_rows = [row for row in entries if row["kind"] == "regular-file"]
    link_rows = [
        row for row in entries if row["kind"] == "relative-symbolic-link"]
    directory_rows = [row for row in entries if row["kind"] == "directory"]
    return {
        "root_id": root_id,
        "role": role,
        "selection": selection,
        "entries": entries,
        "entry_count": len(entries),
        "regular_file_count": len(file_rows),
        "directory_count": len(directory_rows),
        "relative_symlink_count": len(link_rows),
        "total_regular_file_bytes": sum(
            row["byte_count"] for row in file_rows),
        "tree_sha256": _sha256(RUNTIME_RECORD.canonical_bytes([
            ROOT_TAG, root_id, entries])),
    }


def _single_file_root(root_id, role, path):
    first = _stable_regular_file(path, "payload")
    second = _stable_regular_file(path, "payload")
    if first != second:
        _reject("selected native tool changed between inventory passes")
    return _root_record(
        root_id, role, "single-configured-executable", [first])


def _parse_exact_requirements(path, expected_names):
    result = {}
    with open(path, encoding="utf-8") as handle:
        for number, raw in enumerate(handle, 1):
            line = raw.partition("#")[0].strip()
            if not line:
                continue
            match = _REQUIREMENT.fullmatch(line)
            if match is None:
                _reject("requirements line %d is not one exact pin" % number)
            name = _normalized_distribution(match.group(1))
            if name in result:
                _reject("requirements repeat a normalized distribution")
            result[name] = match.group(2)
    if set(result) != set(expected_names):
        _reject("requirements changed the audited dependency partition")
    return result


def _distribution_partition_once(prefix, pins, partition, root_id):
    entries = []
    records = []
    occurrences = []
    seen_paths = set()
    for requested_name in sorted(pins):
        distribution = importlib.metadata.distribution(requested_name)
        actual_name = _normalized_distribution(
            distribution.metadata.get("Name", ""))
        if actual_name != requested_name or distribution.version != pins[
                requested_name]:
            _reject("installed Python distribution differs from its exact pin")
        declared = distribution.files
        if declared is None:
            _reject("installed Python distribution has no file inventory")
        distribution_paths = []
        for package_path in declared:
            absolute = os.path.abspath(os.fspath(
                distribution.locate_file(package_path)))
            relative = _relative_inside(absolute, prefix)
            if os.path.islink(absolute):
                _reject("selected Python distribution file is symbolic")
            entry = _stable_regular_file(absolute, relative)
            if relative in seen_paths:
                _reject("selected Python distributions overlap one file path")
            seen_paths.add(relative)
            entries.append(entry)
            distribution_paths.append(relative)
            occurrences.append({
                "dependency_partition": partition,
                "distribution": requested_name,
                "version": pins[requested_name],
                "root_id": root_id,
                "logical_path": relative,
            })
        distribution_paths.sort()
        record_paths = [
            path for path in distribution_paths
            if path.endswith(".dist-info/RECORD")]
        if len(record_paths) != 1:
            _reject("installed distribution has no unique RECORD file")
        records.append({
            "dependency_partition": partition,
            "distribution": requested_name,
            "version": pins[requested_name],
            "root_id": root_id,
            "record_logical_path": record_paths[0],
            "declared_file_occurrence_count": len(distribution_paths),
        })
    entries.sort(key=lambda row: row["logical_path"])
    records.sort(key=lambda row: row["distribution"])
    occurrences.sort(key=lambda row: (
        row["dependency_partition"], row["distribution"],
        row["logical_path"]))
    return entries, records, occurrences


def _distribution_partition(prefix, pins, partition, root_id):
    first = _distribution_partition_once(prefix, pins, partition, root_id)
    second = _distribution_partition_once(prefix, pins, partition, root_id)
    if first != second:
        _reject("Python distribution inventory changed between passes")
    return first


def _source_reference(logical_path, artifact_schema, media_type="text/plain"):
    path = os.path.join(REPO, *logical_path.split("/"))
    if not os.path.isfile(path) or os.path.islink(path):
        _reject("repository pin source is absent or symbolic")
    raw = open(path, "rb").read()
    digest = _sha256(raw)
    return {
        "logical_path": logical_path,
        "artifact": {
            "schema": "scientific-artifact-reference@v1",
            "artifact_id": (
                "scalar-a1-release-external-runtime-source/" + logical_path +
                "@sha256-" + digest),
            "artifact_schema": artifact_schema,
            "sha256": digest,
            "byte_count": len(raw),
            "media_type": media_type,
        },
    }


def _document_reference(document, raw, artifact_schema, identity_field):
    return {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": document[identity_field],
        "artifact_schema": artifact_schema,
        "sha256": _sha256(raw),
        "byte_count": len(raw),
        "media_type": "application/json",
    }


def _probe_julia(environment):
    configured = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    depot_text = environment.get("JULIA_DEPOT_PATH", "").strip()
    if not configured or not project or not depot_text:
        _reject("persistent Julia runtime variables are incomplete")
    executable = shutil.which(configured, path=environment.get("PATH"))
    if executable is None:
        _reject("configured Julia launcher is unavailable")
    expected_project = os.path.join(REPO, "prototype", "jl")
    try:
        if not os.path.samefile(project, expected_project):
            _reject("configured Julia project is not the repository pin")
    except OSError:
        _reject("configured Julia project is absent")
    depot_parts = [part for part in depot_text.split(os.pathsep) if part]
    if len(depot_parts) != 1:
        _reject("selected Julia inventory requires one explicit depot root")
    depot = os.path.realpath(depot_parts[0])
    script = (
        'println("version\\t" * string(VERSION)); '
        'println("kernel\\t" * string(Sys.KERNEL)); '
        'println("architecture\\t" * string(Sys.ARCH)); '
        'println("bindir\\t" * Sys.BINDIR); '
        'println("executable\\t" * realpath(joinpath('
        'Sys.BINDIR, Base.julia_exename()))); '
        'println("project\\t" * string(Base.active_project())); '
        'println("depots\\t" * join(realpath.(DEPOT_PATH), "|"))')
    completed = subprocess.run(
        [
            executable, "--project=" + project, "--startup-file=no",
            "--history-file=no", "--compiled-modules=no", "--pkgimages=no",
            "-e", script,
        ],
        cwd=REPO, env=environment, check=False, capture_output=True, text=True)
    if completed.returncode != 0:
        _reject("direct Julia runtime probe did not complete")
    rows = {}
    for line in completed.stdout.splitlines():
        key, separator, value = line.partition("\t")
        if not separator or key in rows:
            _reject("direct Julia runtime probe output changed shape")
        rows[key] = value
    if set(rows) != {
            "version", "kernel", "architecture", "bindir", "executable",
            "project", "depots"}:
        _reject("direct Julia runtime probe fields changed")
    if (
            os.path.realpath(rows["project"]) != os.path.realpath(
                os.path.join(project, "Project.toml")) or
            rows["depots"].split("|") != [depot]):
        _reject("Julia probe selected another project or depot")
    actual_executable = os.path.realpath(rows["executable"])
    if rows["kernel"] == "Darwin":
        ancestor = actual_executable
        while os.path.dirname(ancestor) != ancestor and not ancestor.endswith(
                ".app"):
            ancestor = os.path.dirname(ancestor)
        if not ancestor.endswith(".app"):
            _reject("Darwin Julia runtime has no application root")
        runtime_root = os.path.realpath(ancestor)
    else:
        runtime_root = os.path.realpath(
            os.path.dirname(os.path.dirname(actual_executable)))
    logical_executable = _relative_inside(actual_executable, runtime_root)
    return {
        "configured_launcher": os.path.abspath(executable),
        "runtime_root": runtime_root,
        "logical_executable": logical_executable,
        "depot": depot,
        "version": rows["version"],
        "kernel": rows["kernel"],
        "architecture": rows["architecture"],
    }


def _resolve_live_environment(environment):
    configured_python = environment.get("AUTOTQFT_PYTHON", "").strip()
    if not configured_python or not os.path.isabs(configured_python):
        _reject("AUTOTQFT_PYTHON must name the active absolute interpreter")
    try:
        if not os.path.samefile(configured_python, sys.executable):
            _reject("inventory is not running under AUTOTQFT_PYTHON")
    except OSError:
        _reject("configured Python interpreter is absent")
    if sys.implementation.name != "cpython":
        _reject("selected external runtime requires CPython")
    prefix = os.path.realpath(sys.prefix)
    base_prefix = os.path.realpath(sys.base_prefix)
    actual_python = os.path.realpath(sys.executable)
    if not _path_inside(actual_python, base_prefix):
        _reject("active Python does not resolve into its base runtime")
    julia = _probe_julia(environment)
    cadical = environment.get(
        "AUTOTQFT_CADICAL_LRAT_PRODUCER_BIN", "").strip()
    lrat = environment.get(
        "AUTOTQFT_LRAT_REFERENCE_CHECKER_BIN", "").strip()
    if not cadical or not lrat:
        _reject("selected SAT evidence executables are not configured")
    return {
        "python_prefix": prefix,
        "python_base_prefix": base_prefix,
        "python_executable": os.path.abspath(configured_python),
        "python_base_executable": actual_python,
        "julia": julia,
        "cadical": os.path.realpath(cadical),
        "lrat": os.path.realpath(lrat),
    }


def _python_launcher_control(live):
    launcher = live["python_executable"]
    if not os.path.islink(launcher):
        _reject("current Python launcher is not the audited symbolic link")
    target = os.readlink(launcher).encode("utf-8")
    base_logical = _relative_inside(
        live["python_base_executable"], live["python_base_prefix"])
    pyvenv = os.path.join(live["python_prefix"], "pyvenv.cfg")
    first = _stable_regular_file(pyvenv, "pyvenv.cfg")
    second = _stable_regular_file(pyvenv, "pyvenv.cfg")
    if first != second:
        _reject("pyvenv.cfg changed between inventory passes")
    home_values = []
    for raw_line in open(pyvenv, encoding="utf-8"):
        key, separator, value = raw_line.partition("=")
        if separator and key.strip() == "home":
            home_values.append(value.strip())
    if (
            len(home_values) != 1 or
            os.path.realpath(home_values[0]) != os.path.realpath(
                os.path.dirname(live["python_base_executable"]))):
        _reject("pyvenv.cfg does not select the inventoried base runtime")
    return {
        "configured_launcher_kind": "absolute-symbolic-link",
        "configured_launcher_target_text_sha256": _sha256(target),
        "configured_launcher_target_byte_count": len(target),
        "configured_launcher_resolves_to_selected_base_executable": True,
        "selected_base_executable_logical_path": base_logical,
        "pyvenv_cfg": first,
        "pyvenv_home_resolves_to_selected_base_bin": True,
        "machine_local_launcher_or_control_text_persisted": False,
        "launcher_and_venv_relocation_complete": False,
    }


def _sat_observations(live):
    manifest_path = os.path.join(REPO, *_SAT_TOOLCHAIN.split("/"))
    manifest_raw = open(manifest_path, "rb").read()
    try:
        manifest = json.loads(manifest_raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ScalarA1ReleaseExternalRuntimeInventoryRejected(
            "SAT toolchain manifest is not JSON") from exc
    if (
            manifest.get("schema") != "sat-evidence-toolchain-manifest@v1" or
            manifest.get("toolchain_id") != "autotqft-sat-evidence@v1" or
            not isinstance(manifest.get("tools"), list) or
            len(manifest["tools"]) != 2):
        _reject("SAT toolchain manifest changed shape")
    common = os.path.commonpath((live["cadical"], live["lrat"]))
    install_root = os.path.dirname(common)
    receipt_path = os.path.join(install_root, "install-receipt.json")
    receipt_file_raw = open(receipt_path, "rb").read()
    receipt_raw = (
        receipt_file_raw[:-1] if receipt_file_raw.endswith(b"\n")
        else receipt_file_raw)
    receipt = RUNTIME_RECORD.loads_exact_json(receipt_raw)
    semantic_manifest = (
        json.dumps(manifest, ensure_ascii=False, sort_keys=True,
                   separators=(",", ":")) + "\n").encode("utf-8")
    if (
            receipt.get("schema") !=
                "sat-evidence-toolchain-install-receipt@v1" or
            receipt.get("toolchain_id") != manifest["toolchain_id"] or
            receipt.get("manifest_semantic_sha256") != _sha256(
                semantic_manifest)):
        _reject("SAT install receipt does not bind the toolchain manifest")
    configured_by_id = {
        "cadical-lrat-producer": live["cadical"],
        "lrat-trim-reference-checker": live["lrat"],
    }
    manifest_by_id = {row.get("id"): row for row in manifest["tools"]}
    receipt_by_id = {row.get("id"): row for row in receipt.get("tools", [])}
    if set(manifest_by_id) != set(configured_by_id) or set(
            receipt_by_id) != set(configured_by_id):
        _reject("SAT tool identities differ across manifest and receipt")
    observations = []
    roots = []
    root_by_tool = {
        "cadical-lrat-producer": "native-cadical-lrat-producer",
        "lrat-trim-reference-checker": "native-lrat-reference-checker",
    }
    for tool_id in sorted(configured_by_id):
        declared = manifest_by_id[tool_id]
        installed = receipt_by_id[tool_id]
        configured = configured_by_id[tool_id]
        expected = os.path.realpath(os.path.join(
            install_root, *installed.get("executable", "").split("/")))
        if configured != expected or not os.path.isfile(configured):
            _reject("configured SAT tool differs from its install receipt")
        digest = _sha256_file(configured)
        if (
                digest != installed.get("executable_sha256") or
                installed.get("source_commit") != declared.get(
                    "source_commit") or
                installed.get("release_tag") != declared.get("release_tag") or
                installed.get("role") != declared.get("role")):
            _reject("SAT binary or receipt metadata changed")
        root_id = root_by_tool[tool_id]
        observations.append({
            "tool_id": tool_id,
            "binary_root_id": root_id,
            "role": declared["role"],
            "release_tag": declared["release_tag"],
            "source_commit": declared["source_commit"],
            "receipt_binary_sha256": digest,
            "source_pin_or_binary_digest_is_scientific_authority": False,
        })
        roots.append(_single_file_root(
            root_id, declared["role"], configured))
    receipt_digest = _sha256(receipt_raw)
    receipt_reference = {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": "sat-evidence-install-receipt-sha256-" + receipt_digest,
        "artifact_schema": "sat-evidence-toolchain-install-receipt@v1",
        "sha256": receipt_digest,
        "byte_count": len(receipt_raw),
        "media_type": "application/json",
    }
    return observations, roots, receipt_reference


def _depot_exclusions(depot):
    selected = set(_SELECTED_DEPOT_ROOTS)
    rows = []
    for name in sorted(os.listdir(depot)):
        if name in selected:
            continue
        path = os.path.join(depot, name)
        if name.startswith("compiled"):
            disposition = "compiled-cache-forbidden-by-selected-julia-flags"
        elif name == "logs":
            disposition = "mutable-operational-log-not-selected"
        elif name == "registries":
            disposition = (
                "package-resolution-index-not-selected-dynamic-install-forbidden")
        else:
            _reject("Julia depot has an unreviewed top-level entry")
        if os.path.islink(path):
            kind = "symbolic-link"
        elif os.path.isdir(path):
            kind = "directory"
        elif os.path.isfile(path):
            kind = "regular-file"
        else:
            _reject("Julia depot exclusion is a special file")
        rows.append({
            "logical_name": _portable_path(name),
            "kind": kind,
            "disposition": disposition,
            "bytes_bound_by_this_inventory": False,
            "proven_unreachable_by_this_inventory": False,
        })
    return rows


def _inventory_id(body):
    return INVENTORY_PREFIX + _sha256(RUNTIME_RECORD.canonical_bytes([
        INVENTORY_TAG, body]))


def expected_document(*, environment=None):
    """Construct the current path-free inventory after two stable passes."""
    if environment is None:
        environment = dict(os.environ)
    live = _resolve_live_environment(environment)
    runtime, runtime_raw = RUNTIME_RECORD.load_runtime()
    boundary, boundary_raw = EXECUTION_BOUNDARY.load_manifest()

    core_pins = _parse_exact_requirements(
        os.path.join(REPO, _CORE_REQUIREMENTS), _VERIFIER_DISTRIBUTIONS)
    producer_pins = _parse_exact_requirements(
        os.path.join(REPO, _PRODUCER_REQUIREMENTS), _PRODUCER_DISTRIBUTIONS)
    core = _distribution_partition(
        live["python_prefix"], core_pins, "verifier-core",
        "python-verifier-core-distributions")
    producer = _distribution_partition(
        live["python_prefix"], producer_pins, "producer-only-sat",
        "python-producer-only-sat-distributions")

    series = "%d.%d" % sys.version_info[:2]
    base_site = "lib/python%s/site-packages" % series

    def skip_python_base(relative, is_directory):
        parts = relative.split("/")
        return (
            relative == base_site or relative.startswith(base_site + "/") or
            "__pycache__" in parts or
            not is_directory and relative.endswith((".pyc", ".pyo")))

    roots = [
        _root_record(
            "cpython-base-runtime", "shared-python-language-runtime",
            "whole-base-runtime-minus-site-packages-and-bytecode-caches",
            _scan_tree_stable(
                live["python_base_prefix"], skip=skip_python_base)),
        _root_record(
            "python-producer-only-sat-distributions",
            "untrusted-producer-only-python-dependencies",
            "exact-installed-distribution-record-union", producer[0]),
        _root_record(
            "python-verifier-core-distributions",
            "primary-verifier-python-dependencies",
            "exact-installed-distribution-record-union", core[0]),
        _root_record(
            "julia-application-runtime", "shared-julia-language-runtime",
            "conservative-whole-current-application-tree",
            _scan_tree_stable(live["julia"]["runtime_root"])),
    ]
    depot_roles = {
        "artifacts": "co-present-julia-native-artifact-bytes",
        "packages": "co-present-julia-package-source-bytes",
        "scratchspaces": "co-present-julia-package-runtime-scratch-bytes",
    }
    for name in _SELECTED_DEPOT_ROOTS:
        path = os.path.join(live["julia"]["depot"], name)
        roots.append(_root_record(
            "julia-depot-" + name, depot_roles[name],
            "conservative-whole-current-depot-subtree-not-an-allowlist",
            _scan_tree_stable(path)))
    native_observations, native_roots, receipt_reference = (
        _sat_observations(live))
    roots.extend(native_roots)
    roots.sort(key=lambda row: row["root_id"])

    distribution_records = sorted(
        core[1] + producer[1],
        key=lambda row: (row["dependency_partition"], row["distribution"]))
    occurrences = sorted(
        core[2] + producer[2],
        key=lambda row: (
            row["dependency_partition"], row["distribution"],
            row["logical_path"]))
    repository_sources = [
        _source_reference(_CORE_REQUIREMENTS, "python-requirements-source@v1"),
        _source_reference(
            _PRODUCER_REQUIREMENTS, "python-requirements-source@v1"),
        _source_reference(
            _INVENTORY_PRIMARY_SOURCE, "python-source@v1"),
        _source_reference(
            _INVENTORY_INDEPENDENT_SOURCE, "python-source@v1"),
        _source_reference(
            _INVENTORY_SCHEMA_SOURCE, "json-schema-source@v1",
            "application/json"),
        _source_reference(
            _JULIA_MANIFEST, "julia-manifest-source@v1", "text/plain"),
        _source_reference(
            _JULIA_PROJECT, "julia-project-source@v1", "text/plain"),
        _source_reference(
            _SAT_TOOLCHAIN, "sat-evidence-toolchain-manifest@v1",
            "application/json"),
    ]
    repository_sources.sort(key=lambda row: row["logical_path"])
    summary = {
        "root_count": len(roots),
        "entry_count": sum(row["entry_count"] for row in roots),
        "regular_file_count": sum(
            row["regular_file_count"] for row in roots),
        "directory_count": sum(row["directory_count"] for row in roots),
        "relative_symlink_count": sum(
            row["relative_symlink_count"] for row in roots),
        "total_regular_file_bytes": sum(
            row["total_regular_file_bytes"] for row in roots),
        "python_distribution_count": len(distribution_records),
        "python_distribution_file_occurrence_count": len(occurrences),
        "duplicate_occurrences_retained_without_semantic_deduplication": True,
    }
    body = {
        "activation": "current-environment-observation-candidate",
        "authority": AUTHORITY,
        "accepted_decision_handles": ["SCA1-RU-A", "SV-EXEC-1"],
        "selected_direct_runtime": RUNTIME_RECORD.runtime_reference(runtime),
        "execution_boundary_manifest": _document_reference(
            boundary, boundary_raw, EXECUTION_BOUNDARY.SCHEMA, "manifest_id"),
        "repository_pin_sources": repository_sources,
        "observation_platform": {
            "operating_system": platform.system(),
            "machine_architecture": platform.machine(),
            "python": {
                "implementation": "CPython",
                "version": platform.python_version(),
                "logical_base_executable": _relative_inside(
                    live["python_base_executable"],
                    live["python_base_prefix"]),
            },
            "julia": {
                "version": live["julia"]["version"],
                "kernel": live["julia"]["kernel"],
                "architecture": live["julia"]["architecture"],
                "logical_direct_executable": live["julia"][
                    "logical_executable"],
                "configured_version_selector_bytes_inventoried": False,
            },
        },
        "python_launcher_control": _python_launcher_control(live),
        "python_distribution_records": distribution_records,
        "python_distribution_file_occurrences": occurrences,
        "native_tool_observations": native_observations,
        "sat_install_receipt_root": receipt_reference,
        "inventory_roots": roots,
        "unselected_julia_depot_entries": _depot_exclusions(
            live["julia"]["depot"]),
        "inventory_summary": summary,
        "scope_and_stability": dict(_SCOPE_AND_STABILITY),
        "activation_blockers": list(_ACTIVATION_BLOCKERS),
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return {
        "schema": SCHEMA,
        "inventory_version": INVENTORY_VERSION,
        "inventory_id": _inventory_id(body),
        "body": body,
    }


def _validate_reference(reference, label):
    if (
            not isinstance(reference, dict) or set(reference) != {
                "schema", "artifact_id", "artifact_schema", "sha256",
                "byte_count", "media_type"} or
            reference["schema"] != "scientific-artifact-reference@v1" or
            not isinstance(reference["artifact_id"], str) or
            not reference["artifact_id"] or
            not isinstance(reference["artifact_schema"], str) or
            not reference["artifact_schema"] or
            not isinstance(reference["sha256"], str) or
            _SHA256.fullmatch(reference["sha256"]) is None or
            isinstance(reference["byte_count"], bool) or
            not isinstance(reference["byte_count"], int) or
            reference["byte_count"] <= 0 or
            not isinstance(reference["media_type"], str) or
            not reference["media_type"]):
        _reject(label + " is not an exact artifact reference")


def _validate_repository_sources(rows):
    expected_paths = sorted(_PIN_SOURCE_CONTRACT)
    if (
            not isinstance(rows, list) or
            [row.get("logical_path") for row in rows] != expected_paths):
        _reject("external-runtime repository pin-source set changed")
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"logical_path", "artifact"}:
            _reject("external-runtime pin-source row changed shape")
        logical = row["logical_path"]
        _portable_path(logical)
        reference = row["artifact"]
        _validate_reference(reference, "repository pin source")
        artifact_schema, media_type = _PIN_SOURCE_CONTRACT[logical]
        path = os.path.join(REPO, *logical.split("/"))
        if not os.path.isfile(path) or os.path.islink(path):
            _reject("external-runtime repository pin source is unavailable")
        raw = open(path, "rb").read()
        digest = _sha256(raw)
        if reference != {
                "schema": "scientific-artifact-reference@v1",
                "artifact_id": (
                    "scalar-a1-release-external-runtime-source/" + logical +
                    "@sha256-" + digest),
                "artifact_schema": artifact_schema,
                "sha256": digest,
                "byte_count": len(raw),
                "media_type": media_type}:
            _reject("external-runtime pin source differs from repository bytes")


def _validate_platform_observation(observation):
    if not isinstance(observation, dict) or set(observation) != {
            "operating_system", "machine_architecture", "python", "julia"}:
        _reject("external-runtime platform observation changed shape")
    if any(
            not isinstance(observation[field], str) or not observation[field]
            for field in ("operating_system", "machine_architecture")):
        _reject("external-runtime platform name is invalid")
    python = observation["python"]
    if (
            not isinstance(python, dict) or set(python) != {
                "implementation", "version", "logical_base_executable"} or
            python["implementation"] != "CPython" or
            not isinstance(python["version"], str) or not python["version"]):
        _reject("external-runtime Python observation changed shape")
    _portable_path(python["logical_base_executable"])
    julia = observation["julia"]
    if (
            not isinstance(julia, dict) or set(julia) != {
                "version", "kernel", "architecture",
                "logical_direct_executable",
                "configured_version_selector_bytes_inventoried"} or
            any(not isinstance(julia[field], str) or not julia[field]
                for field in ("version", "kernel", "architecture")) or
            julia["configured_version_selector_bytes_inventoried"] is not
                False):
        _reject("external-runtime Julia observation changed shape")
    _portable_path(julia["logical_direct_executable"])


def _validate_launcher_control(launcher):
    fields = {
        "configured_launcher_kind",
        "configured_launcher_target_text_sha256",
        "configured_launcher_target_byte_count",
        "configured_launcher_resolves_to_selected_base_executable",
        "selected_base_executable_logical_path", "pyvenv_cfg",
        "pyvenv_home_resolves_to_selected_base_bin",
        "machine_local_launcher_or_control_text_persisted",
        "launcher_and_venv_relocation_complete",
    }
    if not isinstance(launcher, dict) or set(launcher) != fields:
        _reject("Python launcher control changed shape")
    if (
            launcher["configured_launcher_kind"] !=
                "absolute-symbolic-link" or
            not isinstance(
                launcher["configured_launcher_target_text_sha256"], str) or
            _SHA256.fullmatch(
                launcher["configured_launcher_target_text_sha256"]) is None or
            isinstance(
                launcher["configured_launcher_target_byte_count"], bool) or
            not isinstance(
                launcher["configured_launcher_target_byte_count"], int) or
            launcher["configured_launcher_target_byte_count"] <= 0 or
            launcher[
                "configured_launcher_resolves_to_selected_base_executable"] is
                not True or
            launcher["pyvenv_home_resolves_to_selected_base_bin"] is not True or
            launcher[
                "machine_local_launcher_or_control_text_persisted"] is not
                False or
            launcher["launcher_and_venv_relocation_complete"] is not False):
        _reject("Python launcher control crossed its path-free open boundary")
    _portable_path(launcher["selected_base_executable_logical_path"])
    _validate_entry(launcher["pyvenv_cfg"])
    if launcher["pyvenv_cfg"]["logical_path"] != "pyvenv.cfg":
        _reject("Python launcher control selected another pyvenv file")


def _validate_entry(entry):
    if not isinstance(entry, dict):
        _reject("external-runtime root entry is not an object")
    kind = entry.get("kind")
    if kind == "directory":
        expected = {"logical_path", "kind"}
    elif kind == "regular-file":
        expected = {
            "logical_path", "kind", "sha256", "byte_count", "executable"}
    elif kind == "relative-symbolic-link":
        expected = {"logical_path", "kind", "target"}
    else:
        _reject("external-runtime root entry has an unknown kind")
    if set(entry) != expected:
        _reject("external-runtime root entry changed shape")
    _portable_path(entry["logical_path"], allow_payload=True)
    if kind == "regular-file":
        if (
                not isinstance(entry["sha256"], str) or
                _SHA256.fullmatch(entry["sha256"]) is None or
                isinstance(entry["byte_count"], bool) or
                not isinstance(entry["byte_count"], int) or
                entry["byte_count"] < 0 or
                not isinstance(entry["executable"], bool)):
            _reject("external-runtime regular-file entry is invalid")
    elif kind == "relative-symbolic-link":
        target = entry["target"]
        if (
                not isinstance(target, str) or not target or
                target.startswith("/") or "\\" in target or "\x00" in target):
            _reject("external-runtime symlink target is not relative")
        normalized = os.path.normpath(os.path.join(
            os.path.dirname(entry["logical_path"]), target)).replace(os.sep, "/")
        if normalized == ".." or normalized.startswith("../"):
            _reject("external-runtime symlink target escapes its root")


def _validate_root(root):
    fields = {
        "root_id", "role", "selection", "entries", "entry_count",
        "regular_file_count", "directory_count", "relative_symlink_count",
        "total_regular_file_bytes", "tree_sha256"}
    if not isinstance(root, dict) or set(root) != fields:
        _reject("external-runtime root changed shape")
    if (
            not isinstance(root["root_id"], str) or
            _SAFE_ROOT_ID.fullmatch(root["root_id"]) is None or
            not isinstance(root["role"], str) or not root["role"] or
            not isinstance(root["selection"], str) or not root["selection"] or
            not isinstance(root["entries"], list)):
        _reject("external-runtime root metadata is invalid")
    for field in (
            "entry_count", "regular_file_count", "directory_count",
            "relative_symlink_count", "total_regular_file_bytes"):
        if (
                isinstance(root[field], bool) or
                not isinstance(root[field], int) or root[field] < 0):
            _reject("external-runtime root count is not an exact integer")
    if (
            not isinstance(root["tree_sha256"], str) or
            _SHA256.fullmatch(root["tree_sha256"]) is None):
        _reject("external-runtime root digest is invalid")
    contract = _ROOT_CONTRACT.get(root["root_id"])
    if contract is None or (root["role"], root["selection"]) != contract:
        _reject("external-runtime root changed its audited role or selection")
    for entry in root["entries"]:
        _validate_entry(entry)
    rebuilt = _root_record(
        root["root_id"], root["role"], root["selection"], root["entries"])
    if rebuilt != root:
        _reject("external-runtime root summary or identity is stale")


def validate_document(document, *, require_released=False):
    """Validate the path-free recorded inventory without touching live paths."""
    if require_released:
        _reject("external-runtime inventory has no released authority")
    if (
            not isinstance(document, dict) or set(document) != {
                "schema", "inventory_version", "inventory_id", "body"}):
        _reject("external-runtime inventory envelope changed shape")
    body = document["body"]
    if not isinstance(body, dict) or set(body) != _BODY_FIELDS:
        _reject("external-runtime inventory body changed shape")
    if (
            document["schema"] != SCHEMA or
            document["inventory_version"] != INVENTORY_VERSION or
            body["activation"] != "current-environment-observation-candidate" or
            body["authority"] != AUTHORITY or
            body["accepted_decision_handles"] != ["SCA1-RU-A", "SV-EXEC-1"]):
        _reject("external-runtime inventory changed its candidate boundary")
    _validate_reference(body["selected_direct_runtime"], "selected Runtime")
    _validate_reference(
        body["execution_boundary_manifest"], "execution boundary")
    _validate_reference(body["sat_install_receipt_root"], "SAT receipt")
    runtime, runtime_raw = RUNTIME_RECORD.load_runtime()
    boundary, boundary_raw = EXECUTION_BOUNDARY.load_manifest()
    if body["selected_direct_runtime"] != RUNTIME_RECORD.runtime_reference(
            runtime):
        _reject("external-runtime inventory selected another Runtime")
    if body["execution_boundary_manifest"] != _document_reference(
            boundary, boundary_raw, EXECUTION_BOUNDARY.SCHEMA, "manifest_id"):
        _reject("external-runtime inventory selected another execution boundary")
    sat_receipt = body["sat_install_receipt_root"]
    if (
            sat_receipt["artifact_schema"] !=
                "sat-evidence-toolchain-install-receipt@v1" or
            sat_receipt["media_type"] != "application/json" or
            sat_receipt["artifact_id"] !=
                "sat-evidence-install-receipt-sha256-" +
                sat_receipt["sha256"]):
        _reject("external-runtime SAT receipt reference changed shape")
    _validate_repository_sources(body["repository_pin_sources"])
    _validate_platform_observation(body["observation_platform"])
    _validate_launcher_control(body["python_launcher_control"])

    roots = body["inventory_roots"]
    if not isinstance(roots, list):
        _reject("external-runtime roots are not an array")
    for root in roots:
        _validate_root(root)
    root_ids = [root["root_id"] for root in roots]
    expected_root_ids = sorted(_ROOT_CONTRACT)
    if root_ids != expected_root_ids:
        _reject("external-runtime logical-root set changed")
    root_index = {root["root_id"]: root for root in roots}

    records = body["python_distribution_records"]
    occurrences = body["python_distribution_file_occurrences"]
    if not isinstance(records, list) or not isinstance(occurrences, list):
        _reject("Python distribution occurrence tables changed shape")
    recorded_pins = {
        "verifier-core": _parse_exact_requirements(
            os.path.join(REPO, _CORE_REQUIREMENTS), _VERIFIER_DISTRIBUTIONS),
        "producer-only-sat": _parse_exact_requirements(
            os.path.join(REPO, _PRODUCER_REQUIREMENTS),
            _PRODUCER_DISTRIBUTIONS),
    }
    record_keys = []
    expected_occurrence_counts = {}
    for row in records:
        if not isinstance(row, dict) or set(row) != {
                "dependency_partition", "distribution", "version", "root_id",
                "record_logical_path", "declared_file_occurrence_count"}:
            _reject("Python distribution record changed shape")
        partition = row["dependency_partition"]
        name = row["distribution"]
        expected_root = (
            "python-verifier-core-distributions"
            if partition == "verifier-core"
            else "python-producer-only-sat-distributions"
            if partition == "producer-only-sat" else None)
        if (
                expected_root is None or row["root_id"] != expected_root or
                name not in recorded_pins.get(partition, {}) or
                row["version"] != recorded_pins[partition][name] or
                isinstance(row["declared_file_occurrence_count"], bool) or
                not isinstance(row["declared_file_occurrence_count"], int) or
                row["declared_file_occurrence_count"] <= 0):
            _reject("Python distribution record has invalid values")
        _portable_path(row["record_logical_path"])
        if not row["record_logical_path"].endswith(".dist-info/RECORD"):
            _reject("Python distribution record does not name RECORD")
        key = (partition, name)
        record_keys.append(key)
        expected_occurrence_counts[key] = row[
            "declared_file_occurrence_count"]
    if record_keys != sorted(set(record_keys)) or {
            name for _partition, name in record_keys} != (
                _VERIFIER_DISTRIBUTIONS | _PRODUCER_DISTRIBUTIONS):
        _reject("Python distribution record set is not exact")
    occurrence_keys = []
    actual_counts = {key: 0 for key in record_keys}
    root_paths = {
        root_id: {entry["logical_path"] for entry in root_index[root_id][
            "entries"]}
        for root_id in (
            "python-verifier-core-distributions",
            "python-producer-only-sat-distributions")}
    for row in occurrences:
        if not isinstance(row, dict) or set(row) != {
                "dependency_partition", "distribution", "version", "root_id",
                "logical_path"}:
            _reject("Python distribution file occurrence changed shape")
        key = (row["dependency_partition"], row["distribution"])
        matching = next((record for record in records if (
            record["dependency_partition"], record["distribution"]) == key), None)
        if (
                matching is None or row["version"] != matching["version"] or
                row["root_id"] != matching["root_id"]):
            _reject("Python distribution occurrence lost its owner binding")
        _portable_path(row["logical_path"])
        if row["logical_path"] not in root_paths[row["root_id"]]:
            _reject("Python occurrence names bytes outside its selected root")
        occurrence_keys.append((key[0], key[1], row["logical_path"]))
        actual_counts[key] += 1
    if occurrence_keys != sorted(set(occurrence_keys)) or actual_counts != (
            expected_occurrence_counts):
        _reject("Python distribution occurrence accounting is incomplete")

    summary = body["inventory_summary"]
    expected_summary = {
        "root_count": len(roots),
        "entry_count": sum(row["entry_count"] for row in roots),
        "regular_file_count": sum(
            row["regular_file_count"] for row in roots),
        "directory_count": sum(row["directory_count"] for row in roots),
        "relative_symlink_count": sum(
            row["relative_symlink_count"] for row in roots),
        "total_regular_file_bytes": sum(
            row["total_regular_file_bytes"] for row in roots),
        "python_distribution_count": len(records),
        "python_distribution_file_occurrence_count": len(occurrences),
        "duplicate_occurrences_retained_without_semantic_deduplication": True,
    }
    summary_counts = (
        "root_count", "entry_count", "regular_file_count", "directory_count",
        "relative_symlink_count", "total_regular_file_bytes",
        "python_distribution_count",
        "python_distribution_file_occurrence_count")
    if (
            not isinstance(summary, dict) or
            any(isinstance(summary.get(field), bool) or
                not isinstance(summary.get(field), int)
                for field in summary_counts) or
            summary != expected_summary):
        _reject("external-runtime inventory aggregate summary is stale")
    if body["scope_and_stability"] != _SCOPE_AND_STABILITY:
        _reject("external-runtime scope crossed an open closure boundary")

    tools = body["native_tool_observations"]
    toolchain = json.loads(open(
        os.path.join(REPO, *_SAT_TOOLCHAIN.split("/")),
        encoding="utf-8").read())
    tool_roots = {
        "cadical-lrat-producer": "native-cadical-lrat-producer",
        "lrat-trim-reference-checker": "native-lrat-reference-checker",
    }
    expected_tools = []
    for declared in sorted(toolchain.get("tools", []), key=lambda row: row[
            "id"]):
        tool_id = declared.get("id")
        if tool_id not in tool_roots:
            _reject("SAT toolchain source contains an unreviewed tool")
        root_id = tool_roots[tool_id]
        root = root_index[root_id]
        if (
                root["entry_count"] != 1 or
                root["entries"][0].get("kind") != "regular-file" or
                root["entries"][0].get("logical_path") != "payload"):
            _reject("native SAT root is not one exact executable")
        expected_tools.append({
            "tool_id": tool_id,
            "binary_root_id": root_id,
            "role": declared["role"],
            "release_tag": declared["release_tag"],
            "source_commit": declared["source_commit"],
            "receipt_binary_sha256": root["entries"][0]["sha256"],
            "source_pin_or_binary_digest_is_scientific_authority": False,
        })
    if (
            tools != expected_tools or
            any(_GIT_COMMIT.fullmatch(row["source_commit"]) is None
                for row in tools)):
        _reject("native tool observation changed authority or identity")

    exclusions = body["unselected_julia_depot_entries"]
    if (
            not isinstance(exclusions, list) or
            [row.get("logical_name") for row in exclusions] != sorted({
                row.get("logical_name") for row in exclusions}) or
            any(not isinstance(row, dict) or set(row) != {
                    "logical_name", "kind", "disposition",
                    "bytes_bound_by_this_inventory",
                    "proven_unreachable_by_this_inventory"}
                for row in exclusions)):
        _reject("Julia depot exclusions changed their open status")
    for row in exclusions:
        _portable_path(row["logical_name"])
        name = row["logical_name"]
        expected_disposition = (
            "compiled-cache-forbidden-by-selected-julia-flags"
            if name.startswith("compiled") else
            "mutable-operational-log-not-selected"
            if name == "logs" else
            "package-resolution-index-not-selected-dynamic-install-forbidden"
            if name == "registries" else None)
        if (
                expected_disposition is None or
                row["disposition"] != expected_disposition or
                row["kind"] not in {
                    "directory", "regular-file", "symbolic-link"} or
                row["bytes_bound_by_this_inventory"] is not False or
                row["proven_unreachable_by_this_inventory"] is not False):
            _reject("Julia depot exclusion changed policy or closure status")
    if any(body[field] is not False for field in _FALSE_AUTHORITY_FIELDS):
        _reject("external-runtime inventory acquired authority")
    if body["activation_blockers"] != _ACTIVATION_BLOCKERS:
        _reject("external-runtime activation blockers are incomplete")
    if document["inventory_id"] != _inventory_id(body):
        _reject("external-runtime inventory identity is stale")
    RUNTIME_RECORD.canonical_bytes(document)
    return document


def loads_inventory(raw, *, require_released=False):
    document = RUNTIME_RECORD.loads_exact_json(raw)
    return validate_document(document, require_released=require_released)


def load_inventory(path=DEFAULT_INVENTORY, *, require_released=False):
    file_raw = open(path, "rb").read()
    raw = file_raw[:-1] if file_raw.endswith(b"\n") else file_raw
    document = loads_inventory(raw, require_released=require_released)
    if file_raw not in {raw, raw + b"\n"}:
        _reject("external-runtime inventory has a noncanonical transport")
    return document, raw


def validate_live(document, *, environment=None):
    """Reconstruct the current inventory and require exact byte equality."""
    validate_document(document)
    expected = expected_document(environment=environment)
    if RUNTIME_RECORD.canonical_bytes(document) != (
            RUNTIME_RECORD.canonical_bytes(expected)):
        _reject("current external runtime differs from the recorded inventory")
    return document
