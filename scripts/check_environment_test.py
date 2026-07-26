#!/usr/bin/env python3
"""Hermetic contract tests for the installation/run-mode checker."""
import io
import os
import tempfile

import check_environment as envcheck


pins = envcheck.parse_requirements()
assert envcheck.DIRECT_PYTHON_DEPS.issubset(pins)
assert all(pins.values())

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

print(
    "check_environment_test: exact pins, external storage, and source-firewall "
    "contracts pass")
