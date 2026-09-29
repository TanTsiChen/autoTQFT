#!/usr/bin/env python3
"""Hermetic contract tests for the installation/run-mode checker."""
import io
import os
import subprocess
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

import check_environment as envcheck


# The documented source-only setup must select this checkout, independently
# of an inherited PYTHONPATH. No installation or category construction runs.
probe = ('import os, autotqft; assert os.path.samefile(autotqft.__path__[0], '
         'os.path.join(os.environ["AUTOTQFT_REPO_ROOT"], "prototype", "autotqft"))')
for inherited in (None, "/unused/other-checkout"):
    environment = dict(os.environ)
    environment.pop("PYTHONPATH", None)
    if inherited is not None:
        environment["PYTHONPATH"] = inherited
    result = subprocess.run([
        "sh", "-c", '. .autotqft/env.local.example; exec "$1" -B -c "$2"',
        "environment-template-test", sys.executable, probe,
    ], cwd=envcheck.REPO, env=environment, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr

assert envcheck.EXACT_COMMAND_TIMEOUT is None
pins = envcheck.parse_requirements()
assert envcheck.DIRECT_PYTHON_DEPS.issubset(pins)
assert all(pins.values())
sat_pins = envcheck.parse_requirements(
    envcheck.SAT_EVIDENCE_REQUIREMENTS,
    required=envcheck.SAT_EVIDENCE_PYTHON_DEPS,
)
assert envcheck.SAT_EVIDENCE_PYTHON_DEPS.issubset(sat_pins)
assert set(pins).isdisjoint(sat_pins)
sat_python = envcheck.Report(io.StringIO())
with patch.object(envcheck.importlib.metadata, "version", side_effect=sat_pins.__getitem__):
    envcheck._check_sat_evidence_python(sat_python)
assert sat_python.ok
assert any(name == "SAT evidence Python pins"
           for _status, name, _detail in sat_python.records)
for failure in (envcheck.importlib.metadata.PackageNotFoundError, None):
    missing_or_wrong = envcheck.Report(io.StringIO())
    with patch.object(envcheck.importlib.metadata, "version",
                      side_effect=failure, return_value="not-the-selected-version"):
        envcheck._check_sat_evidence_python(missing_or_wrong)
    assert not missing_or_wrong.ok

with tempfile.TemporaryDirectory() as temporary:
    repo = os.path.join(temporary, "repo")
    data = os.path.join(temporary, "autoTQFT-data")
    work = os.path.join(data, "work")
    os.makedirs(repo)
    os.makedirs(work)
    report = envcheck.Report(io.StringIO())
    envcheck.check_storage(
        report,
        {"AUTOTQFT_DATA": data, "AUTOTQFT_WORK": work},
        repo=repo,
    )
    assert report.ok

    wrong = envcheck.Report(io.StringIO())
    envcheck.check_storage(
        wrong,
        {"AUTOTQFT_DATA": data, "AUTOTQFT_WORK": temporary},
        repo=repo,
    )
    assert not wrong.ok
    assert any(name == "data/work layout" for status, name, _ in wrong.records
               if status == "FAIL")

    inside = os.path.join(repo, "data")
    os.makedirs(os.path.join(inside, "work"))
    leaked = envcheck.Report(io.StringIO())
    envcheck.check_storage(
        leaked,
        {
            "AUTOTQFT_DATA": inside,
            "AUTOTQFT_WORK": os.path.join(inside, "work"),
        },
        repo=repo,
    )
    assert not leaked.ok

clean = envcheck.Report(io.StringIO())
envcheck.check_production_firewall(clean, {})
assert clean.ok

poisoned = envcheck.Report(io.StringIO())
envcheck.check_production_firewall(
    poisoned, {name: "configured" for name in envcheck.EXTERNAL_SOURCE_VARS})
assert not poisoned.ok
detail = next(detail for status, name, detail in poisoned.records
              if status == "FAIL" and name == "production source firewall")
assert all(name in detail for name in envcheck.EXTERNAL_SOURCE_VARS)

optional = envcheck.Report(io.StringIO())
envcheck._check_optional_sat_evidence(optional, {})
assert optional.ok
assert any(name == "LRAT evidence tools" for _status, name, _detail
           in optional.records)

partial = envcheck.Report(io.StringIO())
envcheck._check_optional_sat_evidence(
    partial, {"AUTOTQFT_CADICAL_LRAT_PRODUCER_BIN": "/missing/cadical"})
assert partial.ok
assert any(status == "WARN" for status, _name, _detail in partial.records)

with tempfile.TemporaryDirectory() as temporary:
    environment = {}
    for variable in envcheck.EXTERNAL_REQUIRED_VARS:
        path = os.path.join(temporary, variable)
        if variable in envcheck.EXTERNAL_DIR_VARS:
            os.mkdir(path)
        else:
            with open(path, "wb") as handle:
                handle.write(b"source-reader routing fixture")
        environment[variable] = path
    report = envcheck.Report(io.StringIO())
    with patch.object(envcheck, "_command", return_value=SimpleNamespace(returncode=0)) as command:
        envcheck.check_external_sources(report, environment)
    assert report.ok and command.call_count == 1
    snapshot_command = command.call_args.args[0]
    assert snapshot_command[1:] == [
        os.path.join(envcheck.REPO, "prototype", "source_universe.py"), "--check-sources"]
    # Old caches are not required by external intake, but still disclose
    # external information and remain forbidden in a source-blind environment.
    environment["KAC_VALIDATION_DERIVED"] = "/missing/retired-cache.json"
    with patch.object(envcheck, "_command", return_value=SimpleNamespace(returncode=0)):
        envcheck.check_external_sources(report, environment)
    assert report.ok
    blind = envcheck.Report(io.StringIO())
    envcheck.check_production_firewall(
        blind, {"KAC_VALIDATION_DERIVED": environment["KAC_VALIDATION_DERIVED"]})
    assert not blind.ok
    del environment["KAC_VALIDATION_DERIVED"]
    for variable in environment:
        missing = envcheck.Report(io.StringIO())
        with patch.object(envcheck, "_command", side_effect=AssertionError("unavailable source launched")):
            envcheck.check_external_sources(missing, dict(environment, **{variable: ""}))
        assert not missing.ok

print(
    "check_environment_test: exact pins, external storage, and source-firewall "
    "contracts pass")
