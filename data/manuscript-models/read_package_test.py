"""Controls for exact payload binding and safe alias restoration."""
from pathlib import Path
import hashlib
import json
import tempfile
import unittest
import read_package


class PackageTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/'collection'
        self.root.mkdir()
        raw=b'{"energy": -1.5}\n'
        (self.root/'result.json').write_bytes(raw)
        row=dict(path='result.json',stored_as='result.json',bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        alias=dict(row,path='reused/result.json')
        self.manifest=dict(collection='synthetic-model',files=[row,alias])
        self.write('MANIFEST.json',self.manifest)
        self.write('ALIASES.json',{'reused/result.json':'result.json'})
        self.bind()

    def write(self,name,value):
        (self.root/name).write_text(json.dumps(value))

    def bind(self):
        rows={p.name:dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in self.root.iterdir() if p.name!='CHECKSUMS.json'}
        self.write('CHECKSUMS.json',rows)

    def test_restore_identical_payload(self):
        target=Path(self.tmp.name)/'restored'
        read_package.restore(self.root,target)
        self.assertEqual((target/'result.json').read_bytes(),(target/'reused/result.json').read_bytes())

    def test_tampered_value(self):
        (self.root/'result.json').write_text('{"energy": 9}')
        with self.assertRaises(ValueError):read_package.verify(self.root)

    def test_extra_unlisted_record(self):
        (self.root/'extra.json').write_text('{}')
        with self.assertRaises(ValueError):read_package.verify(self.root)

    def test_alias_traversal(self):
        self.manifest['files'][1]['path']='../outside.json'
        self.write('MANIFEST.json',self.manifest);self.bind()
        with self.assertRaises(ValueError):read_package.verify(self.root)

    def test_conflicting_alias_metadata(self):
        self.write('ALIASES.json',{'reused/result.json':'MANIFEST.json'});self.bind()
        with self.assertRaises(ValueError):read_package.verify(self.root)

    def test_recursive_destination(self):
        with self.assertRaises(ValueError):read_package.restore(self.root,self.root/'restored')

    def test_symlink(self):
        (self.root/'result.json').rename(self.root/'source.json')
        (self.root/'result.json').symlink_to('source.json');self.bind()
        with self.assertRaises(ValueError):read_package.verify(self.root)


if __name__=='__main__':unittest.main()
