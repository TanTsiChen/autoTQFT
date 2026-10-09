"""Local lattice material ownership, separate from scientific byte contracts.

Selections carry checked original files through preparation and retention.
New bytes are owned once; local views contain only bound file references.
These locators are not model-visible resources or a portable archive format.
"""

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path, PurePosixPath

from autotqft.realization.resource_read import regular_file, read_file as read_regular


INDEX = '.materials.json'


def binding(raw):
    return {'sha256': hashlib.sha256(raw).hexdigest(), 'byte_count': len(raw)}


@dataclass(frozen=True)
class Material:
    """An original regular file and its checked bytes within one operation."""
    path: Path
    raw: bytes


def data(value):
    return value.raw if isinstance(value, Material) else value


class Files(dict):
    """Ordinary byte inputs with explicit original selections for their callers."""

    def __init__(self):
        super().__init__()
        self.originals = {}

    def add(self, name, value):
        self[name] = data(value)
        if isinstance(value, Material):
            self.originals[name] = value
        else:
            self.originals.pop(name, None)

    def selected(self, name):
        return self.originals.get(name, self[name])


def _path(root, name):
    relative = PurePosixPath(name)
    if (not relative.parts or relative.is_absolute() or str(relative) != name or
            any(p in {'.', '..'} for p in relative.parts) or relative.name == INDEX):
        raise ValueError('Invalid lattice material name.')
    root = Path(root)
    if root.is_symlink() or any((root / Path(*relative.parts[:i])).is_symlink()
                               for i in range(1, len(relative.parts) + 1)):
        raise ValueError('Lattice inputs must be regular files, without links.')
    return root / name


def _index(directory):
    path = directory / INDEX
    if not path.exists() and not path.is_symlink():
        return {}
    result = json.loads(read_regular(directory, INDEX))
    if not isinstance(result, dict):
        raise ValueError('Invalid local lattice material index.')
    return result


def location(root, name):
    """Resolve a selected local locator; this alone does not validate evidence."""
    path = _path(root, name)
    ref = _index(path.parent).get(path.name)
    if ref is not None:
        if path.exists():
            raise ValueError('A lattice material has two owners: ' + name)
        if (not isinstance(ref, dict) or set(ref) != {'file', 'sha256', 'byte_count'} or
                not isinstance(ref['file'], str) or Path(ref['file']).is_absolute()):
            raise ValueError('Invalid local lattice material binding.')
        path = path.parent / ref['file']
        path = regular_file(path.parent, path.name)
    else:
        path = regular_file(root, name)
    return path.resolve(), ref


def exists(root, name):
    """Observe a logical entry; a present entry still requires a checked read."""
    path = _path(root, name)
    return path.exists() or path.name in _index(path.parent)


def names(root):
    """List logical children, excluding the local locator index itself."""
    root = Path(root)
    return ({p.name for p in root.iterdir() if p.name != INDEX} | set(_index(root))) if root.exists() else set()


def select(root, name, expected=None):
    """Read a local selected resource, checking the actual original each time."""
    path, reference = location(root, name)
    if reference is not None and expected is not None and any(
            reference[k] != expected[k] for k in ('sha256', 'byte_count')):
        raise ValueError('Changed research artifact: ' + name)
    return Material(path, read_regular(path.parent, path.name, reference or expected))


def read(root, name, expected=None, *, check_only=False):
    raw = select(root, name, expected).raw
    return None if check_only else raw


def reader():
    """A checked byte view for this one operation; no cross-operation cache."""
    checked = {}

    def read_once(root, name, expected=None, *, check_only=False):
        key = (str(Path(root).resolve()), name,
               None if expected is None else (expected['sha256'], expected['byte_count']))
        if key not in checked:
            checked[key] = select(root, name, expected)
        return None if check_only else checked[key].raw
    return read_once


def retain(root, name, value, *, owner=None):
    """Retain new bytes or reference an already selected immutable original."""
    path = _path(root, name)
    path.parent.mkdir(parents=True, exist_ok=True)
    refs = _index(path.parent)
    if path.exists() or path.name in refs:
        raise FileExistsError(path)
    if isinstance(value, Material):
        original = value
    else:
        destination = _path(owner if owner is not None else root, name)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open('xb') as stream:
            stream.write(value)
        original = Material(destination.resolve(), value)
    if original.path != path.resolve():
        # Both endpoints must use the same physical directory coordinates.
        # An alias in an ancestor (for example the system temporary root)
        # changes lexical depth but not where this index is actually stored.
        refs[path.name] = {'file': os.path.relpath(original.path.resolve(), path.parent.resolve()),
                           **binding(original.raw)}
        temporary = path.parent / (INDEX + '.tmp')
        temporary.write_text(json.dumps(refs, sort_keys=True, indent=2) + '\n')
        temporary.replace(path.parent / INDEX)
    return original


def product_root(run, role, explicit=None):
    """Choose an owned output outside invocation recovery and mutable drafts."""
    run = Path(run).resolve()
    base = Path(explicit) if explicit is not None else run.with_name(run.name + '-products')
    root = (base / role).resolve()
    if root == run or root.is_relative_to(run) or run.is_relative_to(root):
        raise ValueError('Scientific products need a location separate from invocation recovery.')
    root.mkdir(parents=True, exist_ok=False)
    return root


def export(output, selected):
    """Explicit independent export of an already selected scientific closure."""
    output = Path(output)
    # Validate all originals before creating a destination. No partial success
    # may hide a missing or changed dependency.
    checked = {name: select(value.path.parent, value.path.name, binding(value.raw)).raw
               if isinstance(value, Material) else value for name, value in selected.items()}
    output.mkdir(parents=True, exist_ok=False)
    for name, raw in checked.items():
        retain(output, name, raw)
    return output
