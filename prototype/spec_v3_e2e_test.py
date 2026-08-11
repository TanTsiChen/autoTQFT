"""Content-bound solver -> checker -> KB ingestion -> spine exact-root test.

This suite is environment-dependent because it launches the Manifest-pinned
Julia core. It is intentionally separate from the Python-only pre-push gate.
Run it through the permanent repository environment:

    "$AUTOTQFT_PYTHON" prototype/spec_v3_e2e_test.py
"""

import json
import os
import subprocess
import tempfile

import db_schema
import kb_ingest as KI
from db_schema_test import _ring_result_solved


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DRIVER = os.path.join(HERE, "jl", "spec_v3_e2e_driver.jl")


def _julia_command(*args):
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT must be set by "
            ".autotqft/env.local")
    subprocess.run(
        [
            julia,
            "--startup-file=no",
            "--history-file=no",
            "--project=" + project,
            DRIVER,
            *args,
        ],
        cwd=ROOT,
        check=True)


def _write_json(path, document):
    with open(path, "w") as handle:
        json.dump(document, handle, sort_keys=True)


def _emitted_files(directory):
    return sorted(
        name for name in os.listdir(directory)
        if name.startswith("solved_") and name.endswith(".json"))


def main():
    old_kb, old_events = KI.KB, KI.EVENTS
    old_contract_gate = KI._native_category_contract_gate
    try:
        with tempfile.TemporaryDirectory() as temporary:
            first = os.path.join(temporary, "first")
            second = os.path.join(temporary, "second")
            os.makedirs(first)
            os.makedirs(second)

            # Separate Julia processes must solve, canonically order, and emit
            # byte-identical exact artifacts.
            _julia_command("emit", first)
            _julia_command("emit", second)
            names = _emitted_files(first)
            assert names
            assert names == _emitted_files(second)
            for name in names:
                assert open(
                    os.path.join(first, name), "rb").read() == open(
                    os.path.join(second, name), "rb").read()

            specs = [
                db_schema.load_scalar_spec(
                    os.path.join(first, name))
                for name in names]
            assert all(spec["schema"] == "spec@v3" for spec in specs)
            assert any(
                "coeffs" in value
                for spec in specs
                for value in spec["F"].values())
            assert all(
                "re" not in value and "im" not in value
                for spec in specs
                for value in spec["F"].values())

            kb = os.path.join(temporary, "kb")
            object_dir = os.path.join(kb, "objects")
            registry_dir = os.path.join(kb, "registry")
            os.makedirs(object_dir)
            os.makedirs(registry_dir)
            released_registry = json.load(open(os.path.join(
                ROOT, "kb", "registry", "profiles.json"),
                encoding="utf-8"))
            _write_json(
                os.path.join(registry_dir, "profiles.json"),
                {
                    "schema": "profiles-registry@v1",
                    "current": KI.RULESET,
                    "rulesets": {
                        KI.RULESET:
                            released_registry["rulesets"][KI.RULESET],
                    },
                })
            open(os.path.join(kb, "events.jsonl"), "w").close()
            KI.KB = kb
            KI.EVENTS = os.path.join(kb, "events.jsonl")

            first_spec = specs[0]
            count = len(specs)
            result = _ring_result_solved()
            result["ring"] = first_spec["ring"]
            result["object"] = {
                "rank": len(first_spec["labels"]),
                "labels": first_spec["labels"],
                "unit": first_spec["unit"],
                "N": first_spec["N"],
            }
            result["pentagon"].update({
                "n_solutions": count,
                "n_certified": count,
            })
            result["f_classes"] = [
                {
                    "k": index,
                    "spec": name,
                    "verdict": "PROVED",
                }
                for index, name in enumerate(names, 1)]
            result["r4"].update({
                "vdim": count,
                "extracted": count,
            })
            result["f_completeness"]["terminal_verifier"] = {
                "total": count,
                "proved": count,
                "disproved": 0,
                "unresolved": 0,
            }
            result_path = os.path.join(first, "ring_result.json")
            _write_json(result_path, result)
            try:
                KI.ingest_ring_result(result_path, first)
            except KI.NativeIngestCategoryContractNotWritable:
                pass
            else:
                raise AssertionError(
                    "unreleased scalar KB contract minted E2E entries")
            assert os.listdir(object_dir) == []
            assert open(KI.EVENTS).read() == ""

            # Isolated test-only bypass preserves coverage of the candidate
            # entry/spine mechanics without granting writer authority.
            KI._native_category_contract_gate = lambda: None
            KI.ingest_ring_result(result_path, first)

            for index, spec in enumerate(specs, 1):
                entry_path = os.path.join(
                    object_dir,
                    "SOLVED__R3_V3E2E__%d.json" % index)
                entry = json.load(open(entry_path))
                assert entry["payload"]["object"]["F"] == spec["F"]

            spine_rows = os.path.join(
                temporary, "spine_results.jsonl")
            _julia_command(
                "spine", object_dir, first, spine_rows)
            rows = [
                json.loads(line)
                for line in open(spine_rows)
                if line.strip()]
            assert any(
                row.get("kind") == "spine" and
                row.get("level") == "F"
                for row in rows)
    finally:
        KI.KB, KI.EVENTS = old_kb, old_events
        KI._native_category_contract_gate = old_contract_gate

    print(
        "spec_v3_e2e_test: clean-process bytes and "
        "solver/checker plus guarded candidate-ingest/spine exact identity pass")


if __name__ == "__main__":
    main()
