"""Exact selected-value pages over bytes already authorized by a role.

The trusted owner may also read one explicitly bound regular file. Model paging
never follows paths. No category dependency, summary or scientific judgment.
"""

import hashlib
import json
import os
import shutil
import sys
from functools import lru_cache
from pathlib import Path, PurePosixPath


def _clone_file(source, destination):
    """Try a private filesystem clone; never substitute a hard or symbolic link."""
    if sys.platform != "darwin":
        return False
    import ctypes
    clone = ctypes.CDLL(None).fclonefileat
    clone.argtypes = (ctypes.c_int, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint32)
    clone.restype = ctypes.c_int
    try:
        fd = os.open(source, os.O_RDONLY | os.O_NOFOLLOW)
    except OSError:
        return False
    try:
        # AT_FDCWD is ignored for the absolute destination. The source fd avoids
        # following a subsequently replaced final path component.
        return clone(fd, -2, os.fsencode(destination.absolute()), 0) == 0
    finally:
        os.close(fd)



def copy_file(source, destination):
    """Independently retain a regular file at a boundary requiring isolation.

    A filesystem clone shares storage, not writable inodes. Ordinary files are
    the fallback. Consumers keep their normal byte-binding checks in both cases.
    """
    source, destination = Path(source), Path(destination)
    if source.is_symlink() or not source.is_file() or source.stat().st_nlink != 1:
        raise ValueError('Retained inputs must be private regular files.')
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(destination)
    if not _clone_file(source, destination):
        with source.open('rb') as origin, destination.open('xb') as output:
            shutil.copyfileobj(origin, output, length=2**20)
            output.flush()
            os.fsync(output.fileno())
    return destination



JSON_SELECTION = {"type": "array", "items": {"oneOf": [
    {"type": "string"}, {"type": "integer", "minimum": 0}]},
    "description": "Optional exact JSON object keys and array indices, e.g. [\"files\",0]. An empty path selects the root. Each selection reports value_type and its member or element count when applicable. Use keys_only to inspect structure. Keep the same path and keys_only when following next_offset. No search, evaluation or indirect resource access."}
JSON_SELECTIONS = {"type": "array", "items": JSON_SELECTION, "minItems": 1, "maxItems": 8,
    "description": "Read up to eight exact paths in this one JSON resource. Use instead of json_path. Returns ordered selections with individual text, binding and next_offset; characters and offset apply to each. Continue a selection with the ordinary json_path read. Any absent path refuses the whole request."}
JSON_KEYS = {"type": "boolean", "description": "With json_path or json_paths, inspect structure without returning values: page complete object keys; arrays and scalars have no named keys and return []. value_type distinguishes all JSON types; arrays also report element_count. Mixed-type batches are supported. Uses the same offset/characters/next_offset and original binding. Omit keys_only to read exact values; append a string key or integer array index to select a child."}


@lru_cache(maxsize=1)
def _text_and_digest(raw):
    """One immutable byte view, not a parsed document or scientific verdict.

    Paging a large supplied resource must not decode/hash the whole file for
    every page. Authorization remains at each caller; a different byte value
    replaces this single cached view. No file, parser or proof result is cached.
    """
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Binary resource; read its extracted text or use it as a diagnostic input.") from exc
    return text, hashlib.sha256(raw).hexdigest()


def text_page(raw, params, *, default_characters, max_characters, total_characters=None):
    """Page already authorized bytes or an exact JSON value, without following paths.

    Role owners choose the resource and page limits. An optional shared allowance
    redistributes unused space from short selections, within each requested limit.
    Selection retains the whole resource binding and does not summarize or certify
    unselected evidence.
    """
    if isinstance(raw, bytearray):
        raw = bytes(raw)
    text, digest = _text_and_digest(raw)
    ref = {"sha256": digest, "byte_count": len(raw)}
    offset = params.get("offset", 0)
    count = min(params.get("characters", default_characters), max_characters)

    def page(text, selection):
        if offset > len(text):
            raise ValueError("Offset exceeds resource length.")
        end = min(len(text), offset + count)
        return {**ref, **selection, "text": text[offset:end],
                "total_characters": len(text), "offset": offset,
                "next_offset": end if end < len(text) else None}

    multiple = "json_paths" in params
    keys_only = params.get("keys_only", False)
    if keys_only and not ("json_path" in params or multiple):
        raise ValueError("keys_only requires json_path or json_paths; use [] for the root.")
    if multiple and "json_path" in params:
        raise ValueError("Choose json_path or json_paths, not both.")
    if multiple and (not isinstance(params["json_paths"], list) or
                     not 1 <= len(params["json_paths"]) <= 8):
        raise ValueError("json_paths requires one to eight exact paths.")
    if "json_path" in params or multiple:
        def pairs(items):
            if len(items) != len(dict(items)):
                raise ValueError("Duplicate JSON keys make a selected value ambiguous.")
            return dict(items)

        def nonfinite(value):
            raise ValueError("Nonfinite JSON values cannot be selected.")

        root = json.loads(text, object_pairs_hook=pairs, parse_constant=nonfinite)

        def value_type(value):
            return ('object' if isinstance(value, dict) else 'array' if isinstance(value, list)
                    else 'null' if value is None else 'boolean' if isinstance(value, bool)
                    else 'string' if isinstance(value, str) else 'number')

        def navigation(value, path):
            location = "json_path=" + json.dumps(path, ensure_ascii=False)
            if isinstance(value, dict):
                return (location + " selects an object with " + str(len(value))
                        + " members; read it with keys_only=true to discover its exact keys.")
            if isinstance(value, list):
                return (location + " selects an array with " + str(len(value))
                        + " elements; read it without keys_only, or append an integer index in [0, "
                        + str(len(value)) + ").")
            return location + " selects " + value_type(value) + "; read this value without keys_only. It has no child keys or indices."

        def selected(path):
            if not isinstance(path, list):
                raise ValueError("A JSON path must be a list of object keys or array indices.")
            value = root
            for index, step in enumerate(path):
                if isinstance(value, dict) and isinstance(step, str) and step in value:
                    value = value[step]
                elif isinstance(value, list) and type(step) is int and 0 <= step < len(value):
                    value = value[step]
                else:
                    raise ValueError(
                        "The requested JSON key or array index is absent at "
                        + json.dumps(path[:index + 1], ensure_ascii=False)
                        + ". " + navigation(value, path[:index]))
            selection = {"json_path": list(path), "value_type": value_type(value)}
            if isinstance(value, dict):
                selection["member_count"] = len(value)
            elif isinstance(value, list):
                selection["element_count"] = len(value)
            if keys_only:
                value = list(value) if isinstance(value, dict) else []
                selection["keys_only"] = True
            return page(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                   indent=2, allow_nan=False) + "\n", selection)

        if multiple:
            selections = [selected(path) for path in params["json_paths"]]
            if total_characters is not None:
                # Allocate complete short values first, then share the remaining
                # page among longer values. Keep the caller's selection order.
                remaining, unallocated = total_characters, len(selections)
                for item in sorted(selections, key=lambda item: len(item["text"])):
                    length = min(len(item["text"]), remaining // unallocated)
                    item["text"] = item["text"][:length]
                    end = offset + length
                    item["next_offset"] = end if end < item["total_characters"] else None
                    remaining -= length
                    unallocated -= 1
            return {**ref, "selections": selections}
        return selected(params["json_path"])
    return page(text, {})


def regular_file(root, name):
    """Resolve a regular artifact without reading its payload or trusting its bytes."""
    relative = PurePosixPath(name)
    if relative.is_absolute() or str(relative) != name or any(p in {".", ".."} for p in relative.parts):
        raise ValueError("Invalid artifact reference.")
    root = Path(root)
    path = root / name
    if root.is_symlink() or any((root / Path(*relative.parts[:i])).is_symlink()
                                for i in range(1, len(relative.parts) + 1)):
        raise ValueError("Linked research artifacts are not accepted.")
    if not path.is_file():
        raise ValueError("Missing research artifact: " + name)
    return path


def read_file(root, name, expected=None, *, check_only=False):
    """Read an explicit regular artifact; never follow a supplied outside path."""
    path = regular_file(root, name)
    if check_only:
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for part in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(part)
        actual, raw = {"sha256": digest.hexdigest(), "byte_count": path.stat().st_size}, None
    else:
        raw = path.read_bytes()
        actual = {'sha256': hashlib.sha256(raw).hexdigest(), 'byte_count': len(raw)}
    if expected is not None and actual != {k: expected[k] for k in ("sha256", "byte_count")}:
        raise ValueError("Changed research artifact: " + name)
    return raw


def checked_reader():
    """Reuse checks only within one operation on owned retained evidence.

    A different expected binding is a different check. Binary checks retain no
    payload bytes. Callers create a fresh reader for each public operation;
    neither filesystem state nor verification is cached between operations.
    """
    checked = {}

    def read(root, name, expected=None, *, check_only=False):
        path = regular_file(root, name)
        key = (str(path.absolute()),
               None if expected is None else (expected['sha256'], expected['byte_count']))
        if key in checked and (check_only or checked[key] is not None):
            return None if check_only else checked[key]
        raw = read_file(root, name, expected, check_only=check_only)
        checked[key] = raw
        return raw

    return read
