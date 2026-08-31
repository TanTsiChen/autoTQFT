#!/usr/bin/env python3
"""Mutation controls for scientific_reference_check.py."""

from pathlib import Path
import subprocess
import tempfile

import scientific_reference_check as CHECK


MARKER_LABEL = "scientific-" + "ref:"


def registry(reference_id="RefA", *, include_applicability=True):
    fields = [
        "# Scientific references",
        "",
        "### `%s`" % reference_id,
        "",
        "- **Source:** A. Author, [*Title*](https://example.test/source).",
        "- **Pin:** immutable-v1.",
        "- **Locator:** Theorem 1.",
        "- **Repository role:** exact test role.",
    ]
    if include_applicability:
        fields.append("- **Applicability:** exact test hypotheses.")
    return "\n".join(fields) + "\n"


def run_case(registry_text, source_text):
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        registry_path = root / "registry.md"
        source_path = root / "science.py"
        registry_path.write_text(registry_text, encoding="utf-8")
        source_path.write_text(source_text, encoding="utf-8")
        return CHECK.check(
            root,
            registry_path=registry_path,
            files=[registry_path, source_path])


def main():
    assert not run_case(
        registry(), "# %s RefA\n" % MARKER_LABEL)

    errors = run_case(
        registry(), "# %s Missing\n" % MARKER_LABEL)
    assert any("unknown scientific reference Missing" in error for error in errors)
    assert any("unused entry: RefA" in error for error in errors)

    errors = run_case(
        registry(include_applicability=False),
        "# %s RefA\n" % MARKER_LABEL)
    assert any("missing - **Applicability:**" in error for error in errors)

    errors = run_case(
        registry() + registry(),
        "# %s RefA\n" % MARKER_LABEL)
    assert any("duplicate scientific reference id" in error for error in errors)

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        tracked = root / "deleted_science.py"
        tracked.write_text("# %s RefA\n" % MARKER_LABEL, encoding="utf-8")
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        subprocess.run(
            ["git", "add", tracked.name], cwd=root, check=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        tracked.unlink()
        assert tracked not in CHECK.repository_text_files(root)

    print("scientific_reference_check_test: all tests passed")


if __name__ == "__main__":
    main()
