"""Local numerical artifact locations and atomic publication.

These host-only references give existing scientific IDs a storage location;
they are neither scientific evidence nor an agent resource catalogue. Bound
readers still check original bytes. Portable archives use ordinary local files.
"""

from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import shutil
import tempfile

from autotqft.realization.resource_read import read_file


@contextmanager
def writing(path):
    """Publish one complete file; failed writes leave its old bytes untouched."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink() or path.parent.is_symlink():
        raise ValueError('Linked numerical storage is not accepted.')
    fd, name = tempfile.mkstemp(prefix='.'+path.name+'-', dir=path.parent)
    os.close(fd)
    temporary = Path(name)
    try:
        yield temporary
        with temporary.open('rb') as stream:
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def write_json(path, value):
    with writing(path) as temporary:
        temporary.write_text(json.dumps(value, sort_keys=True, allow_nan=False)+'\n', encoding='utf-8')


@contextmanager
def directory(path):
    """Prepare an owned directory and publish it only after complete validation."""
    path = Path(path).absolute()
    if path.exists() or path.is_symlink():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.numerical-prepare-', dir=path.parent) as temporary:
        prepared = Path(temporary)/'prepared'
        yield prepared
        if path.exists() or path.is_symlink():
            raise FileExistsError(path)
        prepared.rename(path)


def locations(root):
    path = Path(root)/'storage.json'
    return json.loads(read_file(path.parent, path.name)) if path.exists() or path.is_symlink() else {}


def locate(root, kind, key, default):
    """Resolve an existing host-selected owner without following filesystem links."""
    path = Path(locations(root).get(kind, {}).get(key, default)).absolute()
    if path.is_symlink() or not path.is_dir():
        raise ValueError('The original numerical artifact owner is missing or linked.')
    return path


def register(root, kind, key, path):
    current = locations(root)
    current.setdefault(kind, {})[key] = str(Path(path).absolute())
    write_json(Path(root)/'storage.json', current)


def study_root(run):
    path = Path(run)/'worker/numerical-root.json'
    root = Path(json.loads(read_file(path.parent, path.name))) if path.exists() or path.is_symlink() else Path(run)/'numerical'
    if root.is_symlink() or not root.is_dir():
        raise ValueError('The retained numerical study is missing or linked.')
    return root.absolute()


def frame_root(root, key):
    if key in locations(root).get('frames', {}):
        return locate(root, 'frames', key, '')
    return Path(root)/key.rsplit('/', 1)[0]


def collection(root, key, *, measurement=False, succeeded=True):
    """Original C output and metadata, or a self-contained exported collection."""
    path = locations(root).get('jobs', {}).get(key)
    if path is None:
        source = Path(root)/'executions'/key
        return (source if succeeded else source/'work', source/'execution-request.json',
                source/'execution-result.json', source/'measurement-input.json')
    job = locate(root, 'jobs', key, path)
    source = job/'work'
    if succeeded:
        source /= 'measurement' if measurement else 'study'
    return source, job/'request.json', job/'result.json', job/'input/measurement.json'


def writer(root):
    """One live research writer. C jobs own their separate output directories."""
    path = Path(root)/'.writer.lock'
    if path.is_symlink():
        raise ValueError('Linked numerical writer lock.')
    lock = path.open('a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError as exc:
        lock.close()
        raise ValueError('The numerical study still has an active writer.') from exc
    return lock


def checkpoint(root, run, raw):
    """The durable ledger is the accepted view; output files alone are not."""
    path = Path(run)/'worker/ledger.json'
    handover = locations(root).get('writer', {}).get('checkpoint') != str(path.parent.absolute())
    existed = path.exists()
    with writing(path) as temporary:
        temporary.write_bytes(raw)
    if handover:
        try:
            register(root, 'writer', 'checkpoint', path.parent)
        except BaseException:
            if not existed:
                path.unlink(missing_ok=True)
            raise


def check_current(root, previous):
    owner = locations(root).get('writer', {}).get('checkpoint')
    if owner is not None:
        current = json.loads(read_file(owner, 'ledger.json'))['numerical_study']
        if current != previous:
            raise ValueError('This checkpoint precedes accepted research; resume the latest invocation.')


def preserve_uncommitted(root, relative):
    """Keep an unaccepted previous write for diagnosis before reusing its name."""
    path = Path(root)/relative
    if path.exists():
        directory = Path(tempfile.mkdtemp(prefix='uncommitted-', dir=root))
        shutil.move(str(path), directory/path.name)


def recover(root, ledger):
    """Separate interrupted writes from the last durable checkpoint, without deletion."""
    expected = {'plans': {ref['resource'].split('/')[1] for ref in ledger['plans']},
                'runs': {row['plan'] for row in ledger['runs']},
                'jobs': {key+'.json' for key, job in ledger.get('jobs', {}).items() if job.get('collection')}}
    for field, directory in (('measurements', 'measurements'), ('size_analyses', 'size-analyses'),
                             ('sector_analyses', 'sector-analyses')):
        expected[directory] = {ref['resource'].split('/')[1] for ref in ledger.get(field, [])}
    for directory, accepted in expected.items():
        path = Path(root)/directory
        if path.exists():
            for child in path.iterdir():
                if child.name not in accepted:
                    preserve_uncommitted(root, directory+'/'+child.name)
    for field in ('analysis', 'computation'):
        if ledger.get(field) is None:
            preserve_uncommitted(root, field+'.json')
