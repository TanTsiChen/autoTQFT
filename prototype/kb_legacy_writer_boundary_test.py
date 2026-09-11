"""Unavailable KB writers stop before candidate category mathematics."""

import json
import os
import tempfile
from unittest import mock

import jsonschema

import kb_assemble
import kb_ingest
import kb_spine
from db_schema_test import (
    _ring_result_braided_complete,
    _ring_result_counterexample,
    _ring_result_empty,
    _ring_result_full_data,
    _ring_result_solved,
)


def _compatibility_only(call, expected_type):
    try:
        call()
    except expected_type:
        return
    raise AssertionError("legacy scientific writer retained positive authority")


def main():
    old_kb, old_events = kb_ingest.KB, kb_ingest.EVENTS
    with tempfile.TemporaryDirectory() as root:
        specs = os.path.join(root, "specs")
        solved = os.path.join(root, "solved")
        output = os.path.join(root, "kb")
        os.makedirs(specs)
        os.makedirs(solved)

        _compatibility_only(
            lambda: kb_assemble.assemble(
                specs, output, "untrusted-corpus-pin"),
            kb_assemble.LegacyAssemblerCompatibilityOnly)
        assert not os.path.exists(output)

        _compatibility_only(
            lambda: kb_assemble.assemble_solved(
                solved, output, "producer narration", "untrusted-pin"),
            kb_assemble.LegacyAssemblerCompatibilityOnly)
        assert not os.path.exists(output)

        _compatibility_only(
            lambda: kb_ingest.ingest_braidings(
                os.path.join(root, "untrusted.log"),
                os.path.join(root, "untrusted-r")),
            kb_ingest.NativeIngestCompatibilityOnly)
        assert not os.path.exists(output)

        _compatibility_only(
            lambda: kb_spine.ingest_spines(
                os.path.join(root, "untrusted-spines.jsonl")),
            kb_spine.SpineWriterCompatibilityOnly)
        _compatibility_only(
            lambda: kb_spine.ingest_edges(
                os.path.join(root, "untrusted-edges.jsonl")),
            kb_spine.SpineWriterCompatibilityOnly)
        assert not os.path.exists(output)

        # The current ring-result entrypoint is also non-writable under the
        # unreleased legacy KB category envelope.  This cheap development-gate
        # control proves that the public route stops before N/F/R or classifier
        # replay. There is no gate-bypassed candidate transaction tail.
        debug_kb = os.path.join(root, "debug-kb")
        registry_dir = os.path.join(debug_kb, "registry")
        os.makedirs(registry_dir)
        with open(os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "kb", "registry", "profiles.json"), encoding="utf-8") as source:
            registry = json.load(source)
        with open(os.path.join(
                registry_dir, "profiles.json"), "w", encoding="utf-8") as target:
            json.dump(registry, target, sort_keys=True)
        result_path = os.path.join(root, "ring_result.json")
        with open(result_path, "w", encoding="utf-8") as target:
            json.dump(_ring_result_solved(), target, sort_keys=True)
        try:
            kb_ingest.KB = debug_kb
            kb_ingest.EVENTS = os.path.join(debug_kb, "events.jsonl")
            unopened_specs = os.path.join(root, "specs-not-created")
            with mock.patch("subprocess.Popen", side_effect=AssertionError(
                    "unavailable writer started candidate mathematics")) as process:
                for producer in (_ring_result_solved, _ring_result_full_data,
                                 _ring_result_braided_complete, _ring_result_empty):
                    with open(result_path, "w", encoding="utf-8") as target:
                        json.dump(producer(), target, sort_keys=True)
                    expected = (
                        kb_ingest.NativeIngestNoIndependentNocatReplay
                        if producer is _ring_result_empty else
                        kb_ingest.NativeIngestCategoryContractNotWritable)
                    _compatibility_only(
                        lambda: kb_ingest.ingest_ring_result(
                            result_path, unopened_specs), expected)
                with open(result_path, "w", encoding="utf-8") as target:
                    json.dump(_ring_result_counterexample(), target, sort_keys=True)
                assert kb_ingest.ingest_ring_result(result_path, unopened_specs) is None
                process.assert_not_called()
            assert not os.path.exists(unopened_specs)
            assert not os.path.exists(os.path.join(debug_kb, "objects"))
            assert not os.path.exists(kb_ingest.EVENTS)
            assert sorted(os.listdir(debug_kb)) == ["registry"]

            for malformed in (
                    b'{"schema":"ring_result@v2","schema":"ring_result@v2"}',
                    b'{"x":NaN}', b'{"x":1e999}', b'\xff', b'{'):
                with open(result_path, "wb") as target:
                    target.write(malformed)
                _compatibility_only(
                    lambda: kb_ingest.ingest_ring_result(result_path, unopened_specs),
                    ValueError)
            with open(result_path, "w", encoding="utf-8") as target:
                target.write('{}')
            _compatibility_only(
                lambda: kb_ingest.ingest_ring_result(result_path, unopened_specs),
                jsonschema.ValidationError)
            alias = os.path.join(root, "result-alias.json")
            os.symlink(result_path, alias)
            _compatibility_only(
                lambda: kb_ingest.ingest_ring_result(alias, unopened_specs), ValueError)

            with open(result_path, "w", encoding="utf-8") as target:
                json.dump(_ring_result_solved(), target, sort_keys=True)
            registry_path = os.path.join(registry_dir, "profiles.json")
            registry["rulesets"][kb_ingest.RULESET]["forged"] = True
            with open(registry_path, "w", encoding="utf-8") as target:
                json.dump(registry, target, sort_keys=True)
            _compatibility_only(
                lambda: kb_ingest.ingest_ring_result(result_path, unopened_specs),
                RuntimeError)
            assert sorted(os.listdir(debug_kb)) == ["registry"]
        finally:
            kb_ingest.KB, kb_ingest.EVENTS = old_kb, old_events

    print("kb unavailable category writers: fail-closed before candidate mathematics PASS")


if __name__ == "__main__":
    main()
