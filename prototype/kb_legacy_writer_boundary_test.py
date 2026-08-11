"""Legacy KB producers cannot mint positive category-shaped records."""

import os
import tempfile

import kb_assemble
import kb_ingest
import kb_spine


def _compatibility_only(call, expected_type):
    try:
        call()
    except expected_type:
        return
    raise AssertionError("legacy scientific writer retained positive authority")


def main():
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

    print("kb legacy category writers: compatibility-only fail-closed PASS")


if __name__ == "__main__":
    main()
