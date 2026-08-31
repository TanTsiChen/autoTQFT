#!/usr/bin/env python3
"""Check structural integrity of declared scientific-reference bindings.

This checker cannot infer whether a scientific claim needs a citation or whether
the cited result proves it.  Those are scientific-review obligations owned by
docs/SCIENTIFIC_REFERENCE_POLICY.md.
"""

import argparse
from pathlib import Path
import re
import subprocess
import sys


REGISTRY_RELATIVE = Path("docs/SCIENTIFIC_REFERENCES.md")
REFERENCE_HEADING = re.compile(r"^### `([^`]+)`\s*$", re.MULTILINE)
REFERENCE_ID = re.compile(r"^[A-Za-z0-9_.:@+-]+$")
MARKER = re.compile(r"scientific-ref:\s*([A-Za-z0-9_.:@+-]+)")
REQUIRED_FIELDS = (
    "- **Source:**",
    "- **Pin:**",
    "- **Locator:**",
    "- **Repository role:**",
    "- **Applicability:**",
)
TEXT_SUFFIXES = {
    ".jl", ".json", ".lean", ".md", ".py", ".sh", ".toml", ".yaml", ".yml",
}


def parse_registry(text):
    """Return (reference_ids, errors) from the Markdown registry."""
    matches = list(REFERENCE_HEADING.finditer(text))
    references = {}
    errors = []
    for index, match in enumerate(matches):
        reference_id = match.group(1)
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        block = text[match.end():end]
        if not REFERENCE_ID.fullmatch(reference_id):
            errors.append("invalid scientific reference id: " + reference_id)
        if reference_id in references:
            errors.append("duplicate scientific reference id: " + reference_id)
        references[reference_id] = block
        for field in REQUIRED_FIELDS:
            if field not in block:
                errors.append(reference_id + " is missing " + field)
        if "https://" not in block:
            errors.append(reference_id + " has no HTTPS source link")
    if not references:
        errors.append("scientific reference registry has no entries")
    return references, errors


def repository_text_files(root):
    result = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=root,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    paths = (root / line for line in result.stdout.splitlines())
    return [
        path for path in paths
        if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES
    ]


def check(root, registry_path=None, files=None):
    root = Path(root).resolve()
    registry_path = Path(registry_path or root / REGISTRY_RELATIVE)
    errors = []
    try:
        registry_text = registry_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        return ["cannot read scientific reference registry: " + str(exc)]
    references, registry_errors = parse_registry(registry_text)
    errors.extend(registry_errors)

    if files is None:
        try:
            files = repository_text_files(root)
        except (OSError, subprocess.CalledProcessError) as exc:
            return errors + ["cannot enumerate repository text files: " + str(exc)]

    uses = {reference_id: [] for reference_id in references}
    for path in files:
        path = Path(path)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append("cannot inspect %s: %s" % (path, exc))
            continue
        try:
            display = str(path.resolve().relative_to(root))
        except ValueError:
            display = str(path)
        for match in MARKER.finditer(text):
            reference_id = match.group(1)
            line = text.count("\n", 0, match.start()) + 1
            if reference_id not in references:
                errors.append(
                    "%s:%d uses unknown scientific reference %s" %
                    (display, line, reference_id))
            else:
                uses[reference_id].append("%s:%d" % (display, line))

    for reference_id, locations in uses.items():
        if not locations:
            errors.append(
                "scientific reference index contains unused entry: " + reference_id)
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--root",
        default=str(Path(__file__).resolve().parents[1]),
        help="repository root (default: parent of scripts/)")
    parser.add_argument("--registry", help="override registry path")
    args = parser.parse_args(argv)
    errors = check(args.root, args.registry)
    if errors:
        for error in errors:
            print("scientific_reference_check: ERROR: " + error, file=sys.stderr)
        return 1
    references, _ = parse_registry(
        Path(args.registry or Path(args.root) / REGISTRY_RELATIVE).read_text(
            encoding="utf-8"))
    print(
        "scientific_reference_check: PASS (%d registered dependencies)" %
        len(references))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
