"""Private snapshot reuse preserves bytes, lifetime and current-evidence checks."""

from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from autotqft.realization import resource_read
from autotqft.realization.lattice_task import binding


class ResourceSnapshotTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="autotqft-snapshot-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.raw = bytes(range(256)) * 512
        self.source = self.root / "source.bin"
        self.source.write_bytes(self.raw)
        self.snapshot = resource_read.read_file(self.root, "source.bin", binding(self.raw))

    def test_private_snapshot_survives_source_change_deletion_and_move(self):
        destination = self.root / "retained.bin"
        retained = resource_read.write_file(destination, self.snapshot)
        self.assertEqual(retained, self.raw)
        self.assertEqual(deepcopy(retained), self.raw)
        self.assertNotEqual(self.source.stat().st_ino, destination.stat().st_ino)
        self.assertEqual(destination.stat().st_nlink, 1)
        self.source.write_bytes(b"changed")
        self.assertEqual(destination.read_bytes(), self.raw)
        self.source.unlink()
        moved = self.root / "moved.bin"
        destination.rename(moved)
        self.assertEqual(resource_read.read_file(self.root, moved.name, binding(self.raw)), self.raw)

    @unittest.skipUnless(sys.platform == "darwin", "Native clone control for the local filesystem")
    def test_local_filesystem_clones_without_shared_writes(self):
        destination = self.root / "clone.bin"
        cloned = resource_read._clone_file(self.source, destination)
        if not cloned:
            self.skipTest("The selected temporary filesystem does not support private clones")
        self.assertEqual(destination.read_bytes(), self.raw)
        destination.write_bytes(b"private edit")
        self.assertEqual(self.source.read_bytes(), self.raw)
        self.assertEqual(destination.stat().st_nlink, 1)

    def test_changed_or_missing_copy_hint_keeps_captured_bytes(self):
        for change in ("changed", "missing", "symlink"):
            with self.subTest(change=change):
                if self.source.exists() or self.source.is_symlink():
                    self.source.unlink()
                if change == "changed":
                    self.source.write_bytes(b"different" * len(self.raw))
                elif change == "symlink":
                    outside = self.root / "not-selected.bin"
                    outside.write_bytes(b"unselected payload")
                    self.source.symlink_to(outside)
                destination = self.root / (change + ".bin")
                resource_read.write_file(destination, self.snapshot)
                self.assertEqual(destination.read_bytes(), self.raw)
                self.assertFalse(destination.is_symlink())

    def test_unsupported_clone_uses_the_same_independent_snapshot(self):
        destination = self.root / "fallback.bin"
        with patch.object(resource_read, "_clone_file", return_value=False):
            resource_read.write_file(destination, self.snapshot)
        destination.write_bytes(b"private edit")
        self.assertEqual(self.source.read_bytes(), self.raw)

    def test_write_never_replaces_existing_evidence(self):
        destination = self.root / "existing.bin"
        destination.write_bytes(b"prior evidence")
        with self.assertRaises(FileExistsError):
            resource_read.write_file(destination, self.snapshot)
        self.assertEqual(destination.read_bytes(), b"prior evidence")

    def test_reopen_checks_actual_evidence_instead_of_copy_hint(self):
        destination = self.root / "retained.bin"
        resource_read.write_file(destination, self.snapshot)
        self.source.write_bytes(b"corrupt original")
        with self.assertRaisesRegex(ValueError, "Changed research artifact"):
            resource_read.read_file(self.root, self.source.name, binding(self.raw))
        self.assertEqual(resource_read.read_file(self.root, destination.name, binding(self.raw)), self.raw)
        destination.unlink()
        with self.assertRaisesRegex(ValueError, "Missing research artifact"):
            resource_read.read_file(self.root, destination.name, binding(self.raw))


if __name__ == "__main__":
    unittest.main()
