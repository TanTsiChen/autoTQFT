"""Unavailable KB writers stop before candidate category mathematics."""

import json
import os
import tempfile

import kb_assemble
import kb_ingest
import kb_spine
from db_schema_test import _ring_result_solved


def _compatibility_only(call, expected_type):
    try:
        call()
    except expected_type:
        return
    raise AssertionError("legacy scientific writer retained positive authority")


def main():
    old_kb, old_events = kb_ingest.KB, kb_ingest.EVENTS
    old_preflight = kb_ingest._preflight_native_specs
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
        # replay.  The retained candidate-mechanics tests exercise the explicit
        # test-only fault injection past this boundary at their affected-
        # semantics gate; ordinary pushes must not repeat that no-authority
        # algebra merely to rediscover this unconditional stop.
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
        preflight_calls = []

        def forbidden_preflight(*_args, **_kwargs):
            preflight_calls.append(True)
            raise AssertionError(
                "unreleased writer reached candidate category mathematics")

        try:
            kb_ingest.KB = debug_kb
            kb_ingest.EVENTS = os.path.join(debug_kb, "events.jsonl")
            kb_ingest._preflight_native_specs = forbidden_preflight
            _compatibility_only(
                lambda: kb_ingest.ingest_ring_result(result_path, root),
                kb_ingest.NativeIngestCategoryContractNotWritable)
            assert preflight_calls == []
            assert not os.path.exists(os.path.join(debug_kb, "objects"))
            assert not os.path.exists(kb_ingest.EVENTS)
        finally:
            kb_ingest.KB, kb_ingest.EVENTS = old_kb, old_events
            kb_ingest._preflight_native_specs = old_preflight

    print(
        "kb unavailable category writers: fail-closed before candidate "
        "mathematics PASS")


if __name__ == "__main__":
    main()
