#!/usr/bin/env python3
"""Mechanical installation and run-mode checks for autoTQFT.

This checker establishes environment availability, not scientific closure.
In particular, it never converts missing software, missing external sources,
timeouts, or the currently open coverage audit into a mathematical verdict.
"""
import argparse
import importlib.metadata
import os
import re
import shutil
import subprocess
import sys
import tomllib


REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIREMENTS = os.path.join(REPO, "requirements.txt")
SAT_EVIDENCE_REQUIREMENTS = os.path.join(
    REPO, "requirements-sat-evidence.txt")
JULIA_PROJECT = os.path.join(REPO, "prototype", "jl")
LEAN_PROJECT = os.path.join(REPO, "prototype", "lean")
PYTHON_SERIES = (3, 12)
EXTERNAL_SOURCE_VARS = (
    "AUTOTQFT_EXTERNAL_DB_ROOT",
    "ANYONWIKI_DIR",
    "GANNONHOEHN_DIR",
    "KAC_ARCHIVE",
    "KAC_BIN",
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
)
EXTERNAL_REQUIRED_VARS = EXTERNAL_SOURCE_VARS[1:]
EXTERNAL_DIR_VARS = {
    "AUTOTQFT_EXTERNAL_DB_ROOT", "ANYONWIKI_DIR", "GANNONHOEHN_DIR"}
DIRECT_PYTHON_DEPS = {"jsonschema", "mpmath", "numpy", "python-flint", "scipy", "sympy"}
SAT_EVIDENCE_PYTHON_DEPS = {"python-sat", "six"}
EXACT_COMMAND_TIMEOUT = None
SAT_EVIDENCE_TOOLS = (
    (
        "AUTOTQFT_CADICAL_LRAT_PRODUCER_BIN",
        "CaDiCaL LRAT producer",
        "1.9.5",
    ),
    (
        "AUTOTQFT_LRAT_REFERENCE_CHECKER_BIN",
        "LRAT reference checker",
        "0.2.0",
    ),
)


def _normalized_distribution(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def parse_requirements(path=REQUIREMENTS, *, required=None):
    """Read the complete exact-pin file and reject non-exact entries."""
    if required is None:
        required = DIRECT_PYTHON_DEPS
    result = {}
    with open(path, encoding="utf-8") as handle:
        for line_number, raw in enumerate(handle, 1):
            line = raw.partition("#")[0].strip()
            if not line:
                continue
            match = re.fullmatch(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+!-]+)", line)
            if not match:
                raise ValueError(
                    "requirements line %d is not one exact distribution pin"
                    % line_number)
            name = _normalized_distribution(match.group(1))
            if name in result:
                raise ValueError("requirements contain a duplicate distribution")
            result[name] = match.group(2)
    if not set(required).issubset(result):
        raise ValueError("requirements omit a direct autoTQFT dependency")
    return result


class Report:
    """Small human-readable result ledger; warnings never become failures."""

    def __init__(self, stream=None):
        self.stream = sys.stdout if stream is None else stream
        self.records = []

    def _add(self, status, name, detail):
        self.records.append((status, name, detail))
        print("%-5s %-30s %s" % (status, name, detail), file=self.stream)

    def passed(self, name, detail):
        self._add("PASS", name, detail)

    def failed(self, name, detail):
        self._add("FAIL", name, detail)

    def warning(self, name, detail):
        self._add("WARN", name, detail)

    def info(self, name, detail):
        self._add("INFO", name, detail)

    @property
    def ok(self):
        return not any(status == "FAIL" for status, _name, _detail in self.records)


def _inside(path, parent):
    path = os.path.realpath(path)
    parent = os.path.realpath(parent)
    try:
        return os.path.commonpath([path, parent]) == parent
    except ValueError:
        return False


def _command(
        command, *, cwd, env, timeout, report, name, accepted=(0,),
        stream=False):
    try:
        completed = subprocess.run(
            command,
            cwd=cwd,
            env=env,
            text=True,
            capture_output=not stream,
            timeout=timeout,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        report.failed(name, "could not complete; run the documented command directly")
        return None
    if completed.returncode not in accepted:
        report.failed(
            name,
            "exited with status %d; run the documented command directly"
            % completed.returncode,
        )
        return completed
    return completed


def check_python(report, env):
    if sys.version_info[:2] != PYTHON_SERIES:
        report.failed(
            "Python interpreter",
            "requires CPython %d.%d.x; active interpreter is %d.%d"
            % (PYTHON_SERIES + sys.version_info[:2]),
        )
    elif sys.implementation.name != "cpython":
        report.failed("Python interpreter", "the supported runtime is CPython")
    else:
        report.passed(
            "Python interpreter",
            "CPython %d.%d.%d" % sys.version_info[:3],
        )

    configured = env.get("AUTOTQFT_PYTHON", "").strip()
    if not configured:
        report.failed(
            "AUTOTQFT_PYTHON",
            "missing from the persistent core environment",
        )
    elif not os.path.isabs(configured) or not os.path.isfile(configured):
        report.failed(
            "AUTOTQFT_PYTHON",
            "must name an existing absolute interpreter path",
        )
    else:
        configured_dir = os.path.dirname(os.path.abspath(configured))
        active_dir = os.path.dirname(os.path.abspath(sys.executable))
        try:
            same_environment = os.path.samefile(configured_dir, active_dir)
        except OSError:
            same_environment = False
        if not same_environment:
            report.failed(
                "AUTOTQFT_PYTHON",
                "the checker was not run from the configured Python environment",
            )
        else:
            report.passed(
                "AUTOTQFT_PYTHON",
                "active interpreter belongs to the configured environment",
            )

    try:
        requirements = parse_requirements()
    except (OSError, ValueError) as exc:
        report.failed("Python dependency pins", str(exc))
        return
    mismatches = []
    for distribution, expected in sorted(requirements.items()):
        try:
            actual = importlib.metadata.version(distribution)
        except importlib.metadata.PackageNotFoundError:
            mismatches.append("%s is missing" % distribution)
            continue
        if actual != expected:
            mismatches.append(
                "%s is %s, expected %s" % (distribution, actual, expected))
    if mismatches:
        report.failed("Python dependency pins", "; ".join(mismatches))
    else:
        report.passed(
            "Python dependency pins",
            "%d exact distribution versions match" % len(requirements),
        )


def check_git(report, env):
    git = shutil.which("git", path=env.get("PATH"))
    if not git:
        report.failed("Git checkout", "git is unavailable")
        return
    result = _command(
        [git, "-C", REPO, "rev-parse", "--show-toplevel"],
        cwd=REPO,
        env=env,
        timeout=15,
        report=report,
        name="Git checkout",
    )
    if result is None or result.returncode != 0:
        return
    if os.path.realpath(result.stdout.strip()) != os.path.realpath(REPO):
        report.failed("Git checkout", "script does not belong to this checkout root")
    else:
        report.passed("Git checkout", "repository root resolves exactly")


def check_storage(report, env, repo=REPO):
    values = {}
    for variable in ("AUTOTQFT_DATA", "AUTOTQFT_WORK"):
        value = env.get(variable, "").strip()
        if not value:
            report.failed(variable, "missing from the persistent core environment")
            continue
        if not os.path.isabs(value):
            report.failed(variable, "must be an absolute path")
            continue
        if not os.path.isdir(value):
            report.failed(variable, "directory does not exist")
            continue
        if _inside(value, repo):
            report.failed(variable, "persistent data must stay outside the Git checkout")
            continue
        if not os.access(value, os.R_OK | os.W_OK | os.X_OK):
            report.failed(variable, "directory is not readable, writable, and searchable")
            continue
        values[variable] = os.path.realpath(value)
        report.passed(variable, "external persistent directory is available")

    data = values.get("AUTOTQFT_DATA")
    work = values.get("AUTOTQFT_WORK")
    if data and work:
        expected = os.path.realpath(os.path.join(data, "work"))
        if work != expected:
            report.failed(
                "data/work layout",
                "AUTOTQFT_WORK must be AUTOTQFT_DATA/work",
            )
        else:
            report.passed("data/work layout", "canonical external layout matches")


def check_core(report, env):
    check_python(report, env)
    check_git(report, env)
    check_storage(report, env)


def _resolve_executable(value, env):
    if not value:
        return None
    if os.path.isabs(value):
        return value if os.path.isfile(value) and os.access(value, os.X_OK) else None
    return shutil.which(value, path=env.get("PATH"))


def _manifest_julia_version(report):
    manifest_path = os.path.join(JULIA_PROJECT, "Manifest.toml")
    try:
        with open(manifest_path, "rb") as handle:
            version = tomllib.load(handle)["julia_version"]
    except (OSError, KeyError, tomllib.TOMLDecodeError):
        report.failed("Julia manifest", "pinned Manifest.toml is unreadable")
        return None
    report.passed("Julia manifest", "pinned environment declares Julia " + version)
    return version


def _check_sysimage(report, env, julia, project):
    configured = env.get("JULIA_SYSIMAGE", "").strip()
    if not configured:
        report.info("Julia sysimage", "not selected; plain Julia is supported")
        return None
    if not os.path.isabs(configured) or not os.path.isfile(configured):
        report.failed("Julia sysimage", "configured image is not an existing absolute file")
        return None
    resolver = os.path.join(project, "latest_sysimage.sh")
    result = _command(
        ["sh", resolver, project, os.path.dirname(configured)],
        cwd=REPO,
        env=env,
        timeout=60,
        report=report,
        name="Julia sysimage",
    )
    if result is None or result.returncode != 0:
        return None
    selected = result.stdout.strip()
    if not selected or os.path.realpath(selected) != os.path.realpath(configured):
        report.failed(
            "Julia sysimage",
            "Manifest/runtime fingerprint does not select the configured image",
        )
        return None
    report.passed("Julia sysimage", "Manifest and runtime fingerprint match")
    return configured


def _check_optional_msolve(report, env):
    configured = env.get("MSOLVE_BIN", "").strip()
    if not configured:
        report.info("msolve proposer", "not configured; optional lane remains unavailable")
        return
    executable = _resolve_executable(configured, env)
    if not executable:
        report.warning(
            "msolve proposer",
            "configured optional executable is unavailable",
        )
        return
    try:
        result = subprocess.run(
            [executable, "-h"],
            cwd=REPO,
            env=env,
            text=True,
            capture_output=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        report.warning("msolve proposer", "optional executable did not start cleanly")
        return
    loader_text = (result.stdout + result.stderr).lower()
    loader_markers = (
        "dyld",
        "error while loading shared libraries",
        "library not loaded",
        "image not found",
    )
    if result.returncode < 0 or result.returncode in (126, 127) or any(
            marker in loader_text for marker in loader_markers):
        report.warning(
            "msolve proposer",
            "optional executable has an unresolved native-runtime dependency",
        )
    else:
        report.info(
            "msolve proposer",
            "optional untrusted proposal engine starts on this host",
        )


def _check_optional_sat_evidence(report, env):
    configured = [
        (variable, name, expected, env.get(variable, "").strip())
        for variable, name, expected in SAT_EVIDENCE_TOOLS
    ]
    present = [value for _variable, _name, _expected, value in configured]
    if not any(present):
        report.info(
            "LRAT evidence tools",
            "not configured; proposal-v2 native generation remains unavailable",
        )
        return
    if not all(present):
        report.warning(
            "LRAT evidence tools",
            "configuration is partial; both producer and reference checker are needed",
        )
        return
    for _variable, name, expected, value in configured:
        executable = _resolve_executable(value, env)
        if not executable:
            report.warning(name, "configured optional executable is unavailable")
            continue
        try:
            completed = subprocess.run(
                [executable, "--version"],
                cwd=REPO,
                env=env,
                text=True,
                capture_output=True,
                timeout=10,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            report.warning(name, "optional executable did not start cleanly")
            continue
        version = (completed.stdout + completed.stderr).strip()
        if completed.returncode != 0:
            report.warning(name, "optional executable did not report its version")
        elif version != expected:
            report.warning(
                name,
                "configured replaceable tool reports %s; pinned default is %s"
                % (version or "no version", expected),
            )
        else:
            report.info(
                name,
                "configured tool reports pinned-default version %s; this "
                "does not verify its source receipt or grant proof authority"
                % expected,
            )


def _check_sat_evidence_python(report):
    try:
        requirements = parse_requirements(
            SAT_EVIDENCE_REQUIREMENTS,
            required=SAT_EVIDENCE_PYTHON_DEPS,
        )
    except (OSError, ValueError) as exc:
        report.failed("SAT evidence Python pins", str(exc))
        return
    mismatches = []
    for distribution, expected in sorted(requirements.items()):
        try:
            actual = importlib.metadata.version(distribution)
        except importlib.metadata.PackageNotFoundError:
            mismatches.append("%s is missing" % distribution)
            continue
        if actual != expected:
            mismatches.append(
                "%s is %s, expected %s" % (distribution, actual, expected))
    if mismatches:
        report.failed("SAT evidence Python pins", "; ".join(mismatches))
    else:
        report.passed(
            "SAT evidence Python pins",
            "%d exact untrusted-proposer distribution versions match"
            % len(requirements),
        )


def check_theory(report, env):
    _check_sat_evidence_python(report)
    julia_value = env.get("JULIA_BIN", "").strip()
    julia = _resolve_executable(julia_value, env)
    if not julia:
        report.failed("Julia executable", "JULIA_BIN is missing or not executable")
        _check_optional_msolve(report, env)
        _check_optional_sat_evidence(report, env)
        return

    project_value = env.get("JULIA_VERIFY_PROJECT", "").strip()
    if (
        not project_value
        or not os.path.isdir(project_value)
        or os.path.realpath(project_value) != os.path.realpath(JULIA_PROJECT)
    ):
        report.failed(
            "Julia project",
            "JULIA_VERIFY_PROJECT must name this checkout's prototype/jl",
        )
        _check_optional_msolve(report, env)
        _check_optional_sat_evidence(report, env)
        return
    report.passed("Julia project", "current checkout owns the pinned environment")

    depot_value = env.get("JULIA_DEPOT_PATH", "").strip()
    depots = depot_value.split(os.pathsep) if depot_value else []
    if (
        len(depots) != 1
        or not os.path.isabs(depots[0])
        or not os.path.isdir(depots[0])
        or _inside(depots[0], REPO)
    ):
        report.failed(
            "Julia depot",
            "JULIA_DEPOT_PATH must be one existing absolute directory outside the checkout",
        )
    else:
        report.passed("Julia depot", "external persistent depot is available")

    expected_version = _manifest_julia_version(report)
    version_result = _command(
        [
            julia,
            "--startup-file=no",
            "--history-file=no",
            "--project=" + project_value,
            "-e",
            "print(VERSION)",
        ],
        cwd=REPO,
        env=env,
        timeout=60,
        report=report,
        name="Julia executable",
    )
    if version_result is not None and version_result.returncode == 0:
        actual_version = version_result.stdout.strip()
        if expected_version and actual_version != expected_version:
            report.failed(
                "Julia executable",
                "runtime %s does not match Manifest Julia %s"
                % (actual_version, expected_version),
            )
        else:
            report.passed("Julia executable", "runtime version matches Manifest")

    image = _check_sysimage(report, env, julia, project_value)
    command = [
        julia,
        "--startup-file=no",
        "--history-file=no",
        "--project=" + project_value,
    ]
    if image:
        command += ["-J", image]
    command.append(os.path.join(project_value, "gate_test.jl"))
    gate = _command(
        command,
        cwd=REPO,
        env=env,
        timeout=EXACT_COMMAND_TIMEOUT,
        report=report,
        name="Julia exact-core gate",
        stream=True,
    )
    if gate is not None and gate.returncode == 0:
        report.passed(
            "Julia exact-core gate",
            "pinned Singular/Nemo/Hecke/JSON stack executes the gate suite",
        )
    _check_optional_msolve(report, env)
    _check_optional_sat_evidence(report, env)


def check_production_firewall(report, env):
    present = [name for name in EXTERNAL_SOURCE_VARS if env.get(name, "").strip()]
    if present:
        report.failed(
            "production source firewall",
            "external variables are set: " + ", ".join(present),
        )
    else:
        report.passed(
            "production source firewall",
            "all seven external-source variables are absent",
        )


def check_external_sources(report, env):
    usable = True
    # AUTOTQFT_EXTERNAL_DB_ROOT is a convenience root, not a source input.
    # It is still forbidden in blind production, but external validation may
    # configure the six source inputs directly without defining the helper.
    for variable in EXTERNAL_REQUIRED_VARS:
        value = env.get(variable, "").strip()
        expected_directory = variable in EXTERNAL_DIR_VARS
        exists = os.path.isdir(value) if expected_directory else os.path.isfile(value)
        if not value or not os.path.isabs(value) or not exists:
            report.failed(
                variable,
                "must name an existing absolute %s"
                % ("directory" if expected_directory else "file"),
            )
            usable = False
        elif _inside(value, REPO):
            report.failed(variable, "external source material must stay outside Git")
            usable = False
        else:
            report.passed(variable, "external validation input is available")
    if not usable:
        return

    manifest_check = _command(
        [
            sys.executable,
            os.path.join(REPO, "prototype", "gen_sources_manifest.py"),
            "--check",
        ],
        cwd=REPO,
        env=env,
        timeout=EXACT_COMMAND_TIMEOUT,
        report=report,
        name="external source pin",
        stream=True,
    )
    if manifest_check is not None and manifest_check.returncode == 0:
        report.passed(
            "external source pin",
            "all three configured source snapshots match the committed manifest",
        )

    derived_check = _command(
        [
            sys.executable,
            os.path.join(REPO, "prototype", "gen_kac_reference.py"),
            "--check-derived-v1",
            "--source-input",
            env["KAC_SOURCE_CAPTURE"],
            "--output",
            env["KAC_VALIDATION_DERIVED"],
        ],
        cwd=REPO,
        env=env,
        timeout=EXACT_COMMAND_TIMEOUT,
        report=report,
        name="Kac derived replay",
        stream=True,
    )
    if derived_check is not None and derived_check.returncode == 0:
        report.passed(
            "Kac derived replay",
            "validation-derived artifact exactly replays from source capture",
        )


def check_formal(report, env):
    lake = shutil.which("lake", path=env.get("PATH"))
    if not lake:
        report.failed("Lean toolchain", "lake is unavailable; install the pinned elan toolchain")
        return
    version = _command(
        [lake, "env", "lean", "--version"],
        cwd=LEAN_PROJECT,
        env=env,
        timeout=120,
        report=report,
        name="Lean toolchain",
    )
    expected = open(
        os.path.join(LEAN_PROJECT, "lean-toolchain"),
        encoding="utf-8",
    ).read().strip().rsplit(":", 1)[-1].lstrip("v")
    if version is not None and version.returncode == 0:
        if expected not in version.stdout:
            report.failed("Lean toolchain", "active Lean does not match the pinned toolchain")
        else:
            report.passed("Lean toolchain", "active Lean matches " + expected)
    build = _command(
        [lake, "build"],
        cwd=LEAN_PROJECT,
        env=env,
        timeout=EXACT_COMMAND_TIMEOUT,
        report=report,
        name="Lean kernel build",
        stream=True,
    )
    if build is not None and build.returncode == 0:
        report.passed("Lean kernel build", "based-ring E4 kernel builds")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="check an autoTQFT installation and explicit run mode")
    parser.add_argument(
        "profile",
        choices=("core", "theory", "production", "external", "formal"),
        help=(
            "core Python/storage; theory adds Julia; production adds the "
            "source firewall; external checks pinned validation inputs; formal "
            "checks the optional Lean lane"
        ),
    )
    args = parser.parse_args(argv)
    report = Report()
    env = dict(os.environ)
    check_core(report, env)
    if args.profile in ("theory", "production", "external"):
        check_theory(report, env)
    if args.profile == "production":
        check_production_firewall(report, env)
    elif args.profile == "external":
        check_external_sources(report, env)
    elif args.profile == "formal":
        check_formal(report, env)

    print(
        "ENVIRONMENT %s: %s"
        % (args.profile.upper(), "PASS" if report.ok else "FAIL"),
        file=report.stream,
    )
    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
