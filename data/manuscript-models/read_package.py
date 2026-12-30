"""Verify or restore one model collection without executing its research code.

The source must be an unpacked collection. Restoration checks every manifest
entry and recreates logical aliases inside a new destination. Scientific replay
is a separate, explicit operation using the collection's replay.py.
"""
from pathlib import Path, PurePosixPath
import argparse
import hashlib
import json
import os
import shutil


def relative(name):
    p=PurePosixPath(name)
    if not name or p.is_absolute() or '..' in p.parts or '\\' in name:
        raise ValueError('Invalid collection-relative path')
    return Path(*p.parts)


def verify(source):
    source=Path(source).resolve()
    expected=json.loads((source/'CHECKSUMS.json').read_text())
    actual={str(p.relative_to(source)) for p in source.rglob('*') if p.is_file()}
    if actual != set(expected)|{'CHECKSUMS.json'}:
        raise ValueError('Collection has missing or unlisted files')
    for p in source.rglob('*'):
        if p.is_symlink():raise ValueError('Collection contains a symbolic link')
    for name,row in expected.items():
        p=source/relative(name)
        if p.stat().st_size!=row['bytes']:
            raise ValueError('File size mismatch: '+name)
        h=hashlib.sha256()
        with p.open('rb') as stream:
            for chunk in iter(lambda:stream.read(1024*1024),b''):h.update(chunk)
        if h.hexdigest()!=row['sha256']:raise ValueError('File digest mismatch: '+name)
    manifest=json.loads((source/'MANIFEST.json').read_text())
    logical={}
    for row in manifest['files']:
        name=str(relative(row['path']));canonical=str(relative(row['stored_as']))
        if name in logical:raise ValueError('Duplicate logical path')
        logical[name]=canonical
        if expected.get(canonical)!={'bytes':row['bytes'],'sha256':row['sha256']}:
            raise ValueError('Manifest does not bind its stored payload')
    aliases=json.loads((source/'ALIASES.json').read_text())
    if aliases!={k:v for k,v in logical.items() if k!=v}:
        raise ValueError('Alias table does not match manifest')
    return manifest


def restore(source,destination):
    source=Path(source).resolve();destination=Path(destination).resolve()
    manifest=verify(source)
    if source==destination or source in destination.parents:
        raise ValueError('Restore outside the source collection')
    if destination.exists():raise ValueError('Choose a new destination')
    shutil.copytree(source,destination)
    for row in manifest['files']:
        if row['path']==row['stored_as']:continue
        dst=destination/relative(row['path']);src=destination/relative(row['stored_as'])
        dst.parent.mkdir(parents=True,exist_ok=True)
        if dst.exists():raise ValueError('Alias conflicts with stored file')
        try:os.link(src,dst)
        except OSError:shutil.copyfile(src,dst)
    return dict(collection=manifest['collection'],logical_files=len(manifest['files']),status='restored')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('--restore',type=Path)
    a=p.parse_args()
    result=restore(a.source,a.restore) if a.restore else dict(collection=verify(a.source)['collection'],status='verified')
    print(json.dumps(result))
