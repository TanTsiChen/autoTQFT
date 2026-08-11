"""Fresh-process independent replay of the external-runtime byte inventory.

This implementation imports neither the primary inventory module nor any
third-party package.  It reconstructs whole trees with ``os.walk`` and Python
distribution membership directly from installed ``RECORD`` CSV files, then
checks every named byte, directory, relative link, occurrence, summary, and
content identity.  It grants no scientific or release authority.
"""

import csv
import hashlib
import io
import json
import os
import platform
import posixpath
import re
import shutil
import stat
import subprocess
import sys
import unicodedata


SCHEMA = "scalar-a1-release-external-runtime-inventory@v1-candidate"
VERSION = "autotqft-scalar-a1-release-external-runtime-inventory@candidate-1"
PREFIX = "scalar-a1-release-external-runtime-inventory-sha256-"
TAG = "autotqft-scalar-a1-release-external-runtime-inventory@v1"
ROOT_TAG = "autotqft-scalar-a1-release-external-runtime-root@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class ScalarA1ReleaseExternalRuntimeInventoryIndependentRejected(ValueError):
    """The independent external-runtime replay failed closed."""


def _reject(message):
    raise ScalarA1ReleaseExternalRuntimeInventoryIndependentRejected(message)


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            _reject("external-runtime inventory repeats a JSON key")
        result[key] = value
    return result


def _forbidden_number(_value):
    _reject("external-runtime inventory contains a non-exact JSON number")


def _walk_strings(value):
    if isinstance(value, str):
        if unicodedata.normalize("NFC", value) != value:
            _reject("external-runtime inventory string is not NFC")
    elif isinstance(value, list):
        for item in value:
            _walk_strings(item)
    elif isinstance(value, dict):
        for key, item in value.items():
            _walk_strings(key)
            _walk_strings(item)


def _canonical(value):
    _walk_strings(value)
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True,
        separators=(",", ":")).encode("utf-8")


def _loads(raw):
    if not isinstance(raw, bytes):
        _reject("external-runtime inventory input is not bytes")
    file_raw = raw
    raw = raw[:-1] if raw.endswith(b"\n") else raw
    try:
        document = json.loads(
            raw.decode("utf-8"), object_pairs_hook=_object,
            parse_float=_forbidden_number, parse_constant=_forbidden_number)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ScalarA1ReleaseExternalRuntimeInventoryIndependentRejected(
            "external-runtime inventory is not strict JSON") from exc
    if raw != _canonical(document) or file_raw not in {raw, raw + b"\n"}:
        _reject("external-runtime inventory is not canonical exact JSON")
    return document, raw


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _hash_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(256 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _portable(relative, *, payload=False):
    if payload and relative == "payload":
        return relative
    if (
            not isinstance(relative, str) or not relative or
            relative.startswith("/") or "\\" in relative or
            unicodedata.normalize("NFC", relative) != relative or
            any(part in {"", ".", ".."} for part in relative.split("/"))):
        _reject("independent replay encountered a nonportable logical path")
    return relative


def _inside(path, root):
    try:
        return os.path.commonpath((os.path.realpath(path), root)) == root
    except ValueError:
        return False


def _relative(path, root):
    absolute = os.path.abspath(path)
    try:
        if os.path.commonpath((absolute, root)) != root:
            _reject("independent replay path escaped its logical root")
    except ValueError:
        _reject("independent replay path is on another filesystem root")
    return _portable(os.path.relpath(absolute, root).replace(os.sep, "/"))


def _file_row(path, relative):
    before = os.lstat(path)
    if not stat.S_ISREG(before.st_mode):
        _reject("independent replay expected a regular file")
    digest = _hash_file(path)
    after = os.lstat(path)
    if (
            before.st_dev, before.st_ino, before.st_mode, before.st_size,
            before.st_mtime_ns) != (
                after.st_dev, after.st_ino, after.st_mode, after.st_size,
                after.st_mtime_ns):
        _reject("runtime file changed during independent hashing")
    return {
        "logical_path": _portable(relative, payload=True),
        "kind": "regular-file",
        "sha256": digest,
        "byte_count": after.st_size,
        "executable": bool(after.st_mode & 0o111),
    }


def _link_row(path, relative, root):
    target = os.readlink(path)
    if (
            not target or os.path.isabs(target) or "\\" in target or
            "\x00" in target or unicodedata.normalize("NFC", target) != target or
            not os.path.exists(os.path.realpath(path)) or
            not _inside(path, root)):
        _reject("independent replay found a broken or escaping symlink")
    return {
        "logical_path": _portable(relative),
        "kind": "relative-symbolic-link",
        "target": target.replace(os.sep, "/"),
    }


def _walk_tree(root, *, skip=None):
    root = os.path.realpath(root)
    if not os.path.isdir(root) or os.path.islink(root):
        _reject("independent runtime tree root is absent or symbolic")
    rows = []
    for current, directory_names, file_names in os.walk(
            root, topdown=True, followlinks=False):
        directory_names.sort()
        file_names.sort()
        retained = []
        for name in directory_names:
            path = os.path.join(current, name)
            relative = _relative(path, root)
            info = os.lstat(path)
            if skip is not None and skip(relative, not stat.S_ISLNK(info.st_mode)):
                continue
            if stat.S_ISLNK(info.st_mode):
                rows.append(_link_row(path, relative, root))
            elif stat.S_ISDIR(info.st_mode):
                rows.append({"logical_path": relative, "kind": "directory"})
                retained.append(name)
            else:
                _reject("os.walk returned a special directory entry")
        directory_names[:] = retained
        for name in file_names:
            path = os.path.join(current, name)
            relative = _relative(path, root)
            info = os.lstat(path)
            if skip is not None and skip(relative, False):
                continue
            if stat.S_ISLNK(info.st_mode):
                rows.append(_link_row(path, relative, root))
            elif stat.S_ISREG(info.st_mode):
                rows.append(_file_row(path, relative))
            else:
                _reject("independent runtime tree contains a special file")
    rows.sort(key=lambda row: row["logical_path"])
    return rows


def _root_record(recorded, entries):
    paths = [row["logical_path"] for row in entries]
    if paths != sorted(set(paths)):
        _reject("independent runtime entries are not sorted and unique")
    regular = [row for row in entries if row["kind"] == "regular-file"]
    directories = [row for row in entries if row["kind"] == "directory"]
    links = [row for row in entries if row["kind"] == "relative-symbolic-link"]
    rebuilt = {
        "root_id": recorded["root_id"],
        "role": recorded["role"],
        "selection": recorded["selection"],
        "entries": entries,
        "entry_count": len(entries),
        "regular_file_count": len(regular),
        "directory_count": len(directories),
        "relative_symlink_count": len(links),
        "total_regular_file_bytes": sum(row["byte_count"] for row in regular),
        "tree_sha256": _sha256(_canonical([
            ROOT_TAG, recorded["root_id"], entries])),
    }
    if rebuilt != recorded:
        _reject("independent runtime root differs from recorded exact bytes")
    return rebuilt


def _probe_julia(environment):
    launcher = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    depot_text = environment.get("JULIA_DEPOT_PATH", "").strip()
    executable = shutil.which(launcher, path=environment.get("PATH"))
    if executable is None or not project or not depot_text:
        _reject("independent Julia environment is incomplete")
    depots = [os.path.realpath(part) for part in depot_text.split(os.pathsep)
              if part]
    if len(depots) != 1:
        _reject("independent replay requires one explicit Julia depot")
    script = (
        'println(string(VERSION)); println(string(Sys.KERNEL)); '
        'println(string(Sys.ARCH)); '
        'println(realpath(joinpath(Sys.BINDIR, Base.julia_exename()))); '
        'println(string(Base.active_project())); '
        'println(join(realpath.(DEPOT_PATH), "|"))')
    completed = subprocess.run(
        [
            executable, "--project=" + project, "--startup-file=no",
            "--history-file=no", "--compiled-modules=no", "--pkgimages=no",
            "-e", script,
        ], cwd=REPO, env=environment, check=False,
        capture_output=True, text=True)
    values = completed.stdout.splitlines()
    if completed.returncode != 0 or len(values) != 6:
        _reject("independent Julia probe failed")
    version, kernel, architecture, actual, active_project, observed_depots = values
    if (
            os.path.realpath(active_project) != os.path.realpath(
                os.path.join(project, "Project.toml")) or
            observed_depots.split("|") != depots):
        _reject("independent Julia probe selected another project or depot")
    actual = os.path.realpath(actual)
    if kernel == "Darwin":
        root = actual
        while os.path.dirname(root) != root and not root.endswith(".app"):
            root = os.path.dirname(root)
        if not root.endswith(".app"):
            _reject("independent Darwin Julia root is not an application")
        root = os.path.realpath(root)
    else:
        root = os.path.realpath(os.path.dirname(os.path.dirname(actual)))
    return {
        "version": version,
        "kernel": kernel,
        "architecture": architecture,
        "runtime_root": root,
        "logical_executable": _relative(actual, root),
        "depot": depots[0],
    }


def _distribution_paths(record_path, prefix):
    relative_record = _relative(record_path, prefix)
    marker = ".dist-info/RECORD"
    if not relative_record.endswith(marker):
        _reject("distribution record path does not end in RECORD")
    site_root = relative_record[:-len(marker)].rsplit("/", 1)[0]
    raw = open(record_path, "rb").read()
    try:
        text = raw.decode("utf-8")
        rows = list(csv.reader(io.StringIO(text, newline="")))
    except (UnicodeDecodeError, csv.Error) as exc:
        raise ScalarA1ReleaseExternalRuntimeInventoryIndependentRejected(
            "installed distribution RECORD is not canonical CSV") from exc
    paths = []
    for row in rows:
        if len(row) != 3 or not row[0]:
            _reject("installed distribution RECORD row changed shape")
        relative = posixpath.normpath(posixpath.join(site_root, row[0]))
        if relative == ".." or relative.startswith("../"):
            _reject("installed distribution RECORD escapes the environment")
        _portable(relative)
        absolute = os.path.abspath(os.path.join(
            prefix, *relative.split("/")))
        if os.path.commonpath((absolute, prefix)) != prefix:
            _reject("installed distribution RECORD escaped its prefix")
        paths.append(relative)
    if len(paths) != len(set(paths)):
        _reject("installed distribution RECORD repeats a file path")
    return sorted(paths)


def _metadata_name_version(record_path):
    metadata_path = os.path.join(os.path.dirname(record_path), "METADATA")
    name = None
    version = None
    with open(metadata_path, encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("Name: ") and name is None:
                name = line[6:].strip()
            elif line.startswith("Version: ") and version is None:
                version = line[9:].strip()
            if not line.strip():
                break
    normalized = re.sub(r"[-_.]+", "-", name or "").lower()
    if not normalized or not version:
        _reject("installed distribution METADATA lacks name or version")
    return normalized, version


def _distribution_replay(body, prefix, root_index):
    reconstructed_records = []
    reconstructed_occurrences = []
    partition_entries = {
        "python-verifier-core-distributions": {},
        "python-producer-only-sat-distributions": {},
    }
    for recorded in body["python_distribution_records"]:
        record_relative = recorded["record_logical_path"]
        _portable(record_relative)
        record_path = os.path.abspath(os.path.join(
            prefix, *record_relative.split("/")))
        if os.path.commonpath((record_path, prefix)) != prefix:
            _reject("recorded distribution RECORD escapes the environment")
        actual_name, actual_version = _metadata_name_version(record_path)
        if (
                actual_name != recorded["distribution"] or
                actual_version != recorded["version"]):
            _reject("installed distribution metadata differs from its record")
        paths = _distribution_paths(record_path, prefix)
        rebuilt_record = dict(recorded)
        rebuilt_record["declared_file_occurrence_count"] = len(paths)
        reconstructed_records.append(rebuilt_record)
        for relative in paths:
            absolute = os.path.join(prefix, *relative.split("/"))
            if os.path.islink(absolute):
                _reject("selected distribution file is symbolic")
            entry = _file_row(absolute, relative)
            prior = partition_entries[recorded["root_id"]].setdefault(
                relative, entry)
            if prior != entry:
                _reject("distribution owners disagree on one selected file")
            reconstructed_occurrences.append({
                "dependency_partition": recorded["dependency_partition"],
                "distribution": recorded["distribution"],
                "version": recorded["version"],
                "root_id": recorded["root_id"],
                "logical_path": relative,
            })
    reconstructed_records.sort(key=lambda row: (
        row["dependency_partition"], row["distribution"]))
    reconstructed_occurrences.sort(key=lambda row: (
        row["dependency_partition"], row["distribution"],
        row["logical_path"]))
    if reconstructed_records != body["python_distribution_records"]:
        _reject("independent distribution RECORD accounting differs")
    if reconstructed_occurrences != body[
            "python_distribution_file_occurrences"]:
        _reject("independent distribution file occurrences differ")
    for root_id, entries in partition_entries.items():
        ordered = [entries[path] for path in sorted(entries)]
        _root_record(root_index[root_id], ordered)


def _artifact_reference_matches(reference, raw, identity=None):
    if (
            reference.get("schema") != "scientific-artifact-reference@v1" or
            reference.get("sha256") != _sha256(raw) or
            reference.get("byte_count") != len(raw) or
            _SHA256.fullmatch(reference.get("sha256", "")) is None or
            identity is not None and reference.get("artifact_id") != identity):
        _reject("independent artifact-reference byte replay failed")


def _python_launcher(body, prefix, base, configured_python):
    if not os.path.islink(configured_python):
        _reject("independent Python launcher is not symbolic")
    target = os.readlink(configured_python).encode("utf-8")
    actual = os.path.realpath(configured_python)
    logical = _relative(actual, base)
    pyvenv = os.path.join(prefix, "pyvenv.cfg")
    pyvenv_row = _file_row(pyvenv, "pyvenv.cfg")
    home = []
    for line in open(pyvenv, encoding="utf-8"):
        key, separator, value = line.partition("=")
        if separator and key.strip() == "home":
            home.append(value.strip())
    rebuilt = {
        "configured_launcher_kind": "absolute-symbolic-link",
        "configured_launcher_target_text_sha256": _sha256(target),
        "configured_launcher_target_byte_count": len(target),
        "configured_launcher_resolves_to_selected_base_executable": True,
        "selected_base_executable_logical_path": logical,
        "pyvenv_cfg": pyvenv_row,
        "pyvenv_home_resolves_to_selected_base_bin": (
            len(home) == 1 and os.path.realpath(home[0]) ==
            os.path.realpath(os.path.dirname(actual))),
        "machine_local_launcher_or_control_text_persisted": False,
        "launcher_and_venv_relocation_complete": False,
    }
    if rebuilt != body["python_launcher_control"]:
        _reject("independent Python launcher/control observation differs")


def _sat_install(body, environment, root_index):
    cadical = os.path.realpath(environment.get(
        "AUTOTQFT_CADICAL_LRAT_PRODUCER_BIN", ""))
    checker = os.path.realpath(environment.get(
        "AUTOTQFT_LRAT_REFERENCE_CHECKER_BIN", ""))
    if not os.path.isfile(cadical) or not os.path.isfile(checker):
        _reject("independent SAT tool paths are unavailable")
    common = os.path.commonpath((cadical, checker))
    install_root = os.path.dirname(common)
    receipt_file = open(
        os.path.join(install_root, "install-receipt.json"), "rb").read()
    receipt_raw = receipt_file[:-1] if receipt_file.endswith(b"\n") else receipt_file
    receipt, canonical = _loads(receipt_raw)
    if canonical != receipt_raw:
        _reject("SAT install receipt is not canonical")
    _artifact_reference_matches(body["sat_install_receipt_root"], receipt_raw)
    configured = {
        "cadical-lrat-producer": (
            cadical, "native-cadical-lrat-producer"),
        "lrat-trim-reference-checker": (
            checker, "native-lrat-reference-checker"),
    }
    receipt_rows = {row["id"]: row for row in receipt.get("tools", [])}
    if set(receipt_rows) != set(configured):
        _reject("SAT install receipt tool set changed")
    observed_rows = {row["tool_id"]: row for row in body[
        "native_tool_observations"]}
    for tool_id, (path, root_id) in configured.items():
        receipt_row = receipt_rows[tool_id]
        expected_path = os.path.realpath(os.path.join(
            install_root, *receipt_row["executable"].split("/")))
        if expected_path != path:
            _reject("configured SAT tool differs from its receipt path")
        _root_record(root_index[root_id], [_file_row(path, "payload")])
        observed = observed_rows[tool_id]
        if (
                observed["binary_root_id"] != root_id or
                observed["receipt_binary_sha256"] != _hash_file(path) or
                observed["source_commit"] != receipt_row["source_commit"] or
                observed["release_tag"] != receipt_row["release_tag"] or
                observed["role"] != receipt_row["role"] or
                observed[
                    "source_pin_or_binary_digest_is_scientific_authority"] is
                    not False):
            _reject("independent SAT tool receipt binding differs")


def _depot_exclusions(depot):
    selected = {"artifacts", "packages", "scratchspaces"}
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
            _reject("independent Julia depot has an unreviewed entry")
        kind = (
            "symbolic-link" if os.path.islink(path) else
            "directory" if os.path.isdir(path) else
            "regular-file" if os.path.isfile(path) else None)
        if kind is None:
            _reject("independent Julia depot exclusion is special")
        rows.append({
            "logical_name": _portable(name),
            "kind": kind,
            "disposition": disposition,
            "bytes_bound_by_this_inventory": False,
            "proven_unreachable_by_this_inventory": False,
        })
    return rows


def replay(raw, *, environment=None):
    """Independently replay all current named bytes in a fresh process."""
    if environment is None:
        environment = dict(os.environ)
    document, canonical = _loads(raw)
    if (
            set(document) != {
                "schema", "inventory_version", "inventory_id", "body"} or
            document["schema"] != SCHEMA or
            document["inventory_version"] != VERSION):
        _reject("independent inventory envelope changed")
    body = document["body"]
    expected_id = PREFIX + _sha256(_canonical([TAG, body]))
    if document["inventory_id"] != expected_id:
        _reject("independent inventory identity replay failed")
    if any(
            body.get(field) is not False for field in (
                "scientific_authority", "release_authority",
                "admission_authority", "current_view_authority",
                "writer_authority", "product_authority",
                "external_union_authority", "genesis_authority")):
        _reject("independent inventory acquired authority")

    configured_python = environment.get("AUTOTQFT_PYTHON", "").strip()
    if not configured_python or not os.path.isabs(configured_python):
        _reject("independent AUTOTQFT_PYTHON is missing")
    try:
        if not os.path.samefile(configured_python, sys.executable):
            _reject("independent replay uses another Python interpreter")
    except OSError:
        _reject("independent Python interpreter is absent")
    # CPython 3.12 applies the virtual-environment prefix from ``site``.
    # ``-S`` intentionally suppresses that import, so reconstruct the sealed
    # environment root from the configured launcher rather than trusting
    # ``sys.prefix`` in this isolated replay process.
    prefix = os.path.realpath(os.path.dirname(os.path.dirname(
        configured_python)))
    if not os.path.isfile(os.path.join(prefix, "pyvenv.cfg")):
        _reject("configured Python launcher has no virtual-environment root")
    base = os.path.realpath(sys.base_prefix)
    julia = _probe_julia(environment)
    platform_record = body["observation_platform"]
    if platform_record != {
            "operating_system": platform.system(),
            "machine_architecture": platform.machine(),
            "python": {
                "implementation": "CPython",
                "version": platform.python_version(),
                "logical_base_executable": _relative(
                    os.path.realpath(sys.executable), base),
            },
            "julia": {
                "version": julia["version"],
                "kernel": julia["kernel"],
                "architecture": julia["architecture"],
                "logical_direct_executable": julia["logical_executable"],
                "configured_version_selector_bytes_inventoried": False,
            }}:
        _reject("independent runtime platform observation differs")

    roots = body["inventory_roots"]
    root_index = {row["root_id"]: row for row in roots}
    if len(root_index) != len(roots):
        _reject("independent runtime inventory repeats a root")
    series = "%d.%d" % sys.version_info[:2]
    site_root = "lib/python%s/site-packages" % series

    def skip_python(relative, is_directory):
        return (
            relative == site_root or relative.startswith(site_root + "/") or
            "__pycache__" in relative.split("/") or
            not is_directory and relative.endswith((".pyc", ".pyo")))

    _root_record(
        root_index["cpython-base-runtime"],
        _walk_tree(base, skip=skip_python))
    _root_record(
        root_index["julia-application-runtime"],
        _walk_tree(julia["runtime_root"]))
    for name in ("artifacts", "packages", "scratchspaces"):
        _root_record(
            root_index["julia-depot-" + name],
            _walk_tree(os.path.join(julia["depot"], name)))
    _distribution_replay(body, prefix, root_index)
    _python_launcher(body, prefix, base, configured_python)
    _sat_install(body, environment, root_index)
    if _depot_exclusions(julia["depot"]) != body[
            "unselected_julia_depot_entries"]:
        _reject("independent Julia depot exclusion accounting differs")

    for row in body["repository_pin_sources"]:
        path = os.path.join(REPO, *row["logical_path"].split("/"))
        source_raw = open(path, "rb").read()
        _artifact_reference_matches(row["artifact"], source_raw)
    runtime_file = open(os.path.join(
        _HERE, "scalar_a1_release_runtime_contract_v1_candidate.json"),
        "rb").read()
    runtime_raw = runtime_file[:-1] if runtime_file.endswith(b"\n") else runtime_file
    _artifact_reference_matches(
        body["selected_direct_runtime"], runtime_raw,
        "scalar-a1-release-runtime-sha256-"
        "d0658240f267f4b357af375d3339c8fae5cfe3e8d119629a3ee0cee81c2aa638")
    boundary_file = open(os.path.join(
        _HERE, "scalar_a1_release_execution_boundary_v1_candidate.json"),
        "rb").read()
    boundary_raw = (
        boundary_file[:-1] if boundary_file.endswith(b"\n") else boundary_file)
    _artifact_reference_matches(
        body["execution_boundary_manifest"], boundary_raw)

    summary = body["inventory_summary"]
    rebuilt_summary = {
        "root_count": len(roots),
        "entry_count": sum(row["entry_count"] for row in roots),
        "regular_file_count": sum(
            row["regular_file_count"] for row in roots),
        "directory_count": sum(row["directory_count"] for row in roots),
        "relative_symlink_count": sum(
            row["relative_symlink_count"] for row in roots),
        "total_regular_file_bytes": sum(
            row["total_regular_file_bytes"] for row in roots),
        "python_distribution_count": len(body[
            "python_distribution_records"]),
        "python_distribution_file_occurrence_count": len(body[
            "python_distribution_file_occurrences"]),
        "duplicate_occurrences_retained_without_semantic_deduplication": True,
    }
    if summary != rebuilt_summary:
        _reject("independent external-runtime summary differs")
    scope = body["scope_and_stability"]
    if (
            scope.get("independent_inventory_reconstruction_complete") is not
                True or
            scope.get("complete_execution_influence_closure") is not False or
            scope.get("complete_external_runtime_byte_closure") is not False or
            scope.get("native_loader_and_system_library_closure_complete") is
                not False or
            scope.get("portable_package_complete") is not False or
            scope.get("fresh_release_replay_complete") is not False):
        _reject("independent replay crossed an open release boundary")
    return {
        "inventory_id": document["inventory_id"],
        "root_count": summary["root_count"],
        "entry_count": summary["entry_count"],
        "regular_file_byte_count": summary["total_regular_file_bytes"],
        "distribution_occurrence_count": summary[
            "python_distribution_file_occurrence_count"],
        "every_named_byte_and_occurrence_replayed": True,
        "fresh_process": True,
        "scientific_authority": False,
        "release_authority": False,
    }


def main(argv=None):
    arguments = sys.argv[1:] if argv is None else list(argv)
    if len(arguments) != 1:
        raise SystemExit(
            "usage: scalar_a1_release_external_runtime_inventory_"
            "independent.py INVENTORY.json")
    raw = open(arguments[0], "rb").read()
    print(_canonical(replay(raw)).decode("utf-8"))


if __name__ == "__main__":
    main()
