"""Original-material reuse, mutation and independent export controls."""

import json
from pathlib import Path
import shutil
import tempfile
import unittest

from autotqft.lattice import materials


def fixture_file(path):
    """Select the physical file a test reads or deliberately corrupts/restores.

    This is fixture mutation, not an evidence reader: do not validate a binding
    before restoring deliberately corrupted bytes. Scientific assertions use
    the public readers, which must still reject that corruption.
    """
    path = Path(path)
    index = path.parent / materials.INDEX
    if index.is_file():
        ref = json.loads(index.read_text()).get(path.name)
        if ref is not None:
            return (path.parent / ref['file']).resolve()
    return path


def inline_fixture(root):
    """Construct the older plain-file fixture before testing its old format.

    This is test fixture creation, never a rewrite of retained research.
    New-format mutation tests keep all original bindings instead.
    """
    for index in Path(root).rglob(materials.INDEX):
        files = {name: materials.read(index.parent, name) for name in json.loads(index.read_text())}
        index.unlink()
        for name, raw in files.items():
            (index.parent / name).write_bytes(raw)


def fixture_tree(root):
    """Enumerate fixture payloads and indices, including locally selected files."""
    for path in Path(root).rglob('*'):
        if path.is_file():
            yield path
            if path.name == materials.INDEX:
                yield from (path.parent / name for name in json.loads(path.read_text()))


class MaterialTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_locator_uses_physical_coordinates_with_an_aliased_ancestor(self):
        root = self.root.resolve()
        physical = root / 'physical' / 'nested'
        physical.mkdir(parents=True)
        alias = root / 'alias'
        alias.symlink_to(physical, target_is_directory=True)
        first = materials.retain(alias / 'view', 'report.txt', b'original observation',
                                 owner=physical / 'results')
        selected = materials.select(alias / 'view', 'report.txt')
        self.assertEqual(selected, first)
        materials.retain(physical / 'second', 'report.txt', selected)
        alias.unlink()
        for view in ('view', 'second'):
            self.assertEqual(materials.read(physical / view, 'report.txt'), first.raw)
            self.assertEqual(materials.location(physical / view, 'report.txt')[0], first.path)
        self.assertEqual(list(physical.rglob('report.txt')), [first.path])

    def test_repeated_selections_keep_one_original_after_views_are_removed(self):
        raw = b'original proof material\n' * 50000
        owner = self.root / 'products'
        first = materials.retain(self.root / 'task', 'proof.bin', raw, owner=owner)
        selected = materials.select(self.root / 'task', 'proof.bin', materials.binding(raw))
        for name in ('invocation', 'calculation', 'check', 'feedback'):
            materials.retain(self.root / name, 'proof.bin', selected)
            selected = materials.select(self.root / name, 'proof.bin')
            self.assertEqual(selected.path, first.path)
        for name in ('task', 'invocation', 'calculation', 'check'):
            shutil.rmtree(self.root / name)
        self.assertEqual(materials.read(self.root / 'feedback', 'proof.bin'), raw)
        self.assertEqual([p.resolve() for p in self.root.rglob('proof.bin')], [first.path])
        first.path.unlink()
        with self.assertRaises(ValueError):
            materials.read(self.root / 'feedback', 'proof.bin')

    def test_new_bytes_freeze_mutable_inputs_and_explicit_export_is_independent(self):
        draft = self.root / 'draft.txt'
        draft.write_bytes(b'first version')
        item = materials.retain(self.root / 'task', 'source.txt', draft.read_bytes(),
                                owner=self.root / 'products')
        draft.write_bytes(b'changed draft')
        self.assertEqual(materials.read(self.root / 'task', 'source.txt'), b'first version')
        destination = materials.export(self.root / 'export', {'source.txt': item})
        shutil.rmtree(self.root / 'products')
        self.assertEqual((destination / 'source.txt').read_bytes(), b'first version')

    def test_later_reads_and_export_reject_changed_originals(self):
        item = materials.retain(self.root / 'view', 'result.json', b'{"value":1}',
                                owner=self.root / 'products')
        self.assertEqual(materials.read(self.root / 'view', 'result.json'), item.raw)
        item.path.write_bytes(b'{"value":2}')
        with self.assertRaisesRegex(ValueError, 'Changed research artifact'):
            materials.read(self.root / 'view', 'result.json')
        with self.assertRaises(ValueError):
            materials.export(self.root / 'invalid-export', {'result.json': item})
        self.assertFalse((self.root / 'invalid-export').exists())

    def test_product_location_is_independent_of_the_invocation(self):
        run = self.root / 'invocation'
        run.mkdir()
        owner = materials.product_root(run, 'lattice', self.root / 'results')
        item = materials.retain(owner, 'model.json', b'{"untrusted":"candidate"}')
        materials.retain(run / 'lattice', 'model.json', item)
        shutil.rmtree(run)
        self.assertEqual(materials.read(owner, 'model.json'), item.raw)
        with self.assertRaises(ValueError):
            materials.product_root(self.root / 'next', 'lattice', self.root / 'next/products')


if __name__ == '__main__':
    unittest.main()
