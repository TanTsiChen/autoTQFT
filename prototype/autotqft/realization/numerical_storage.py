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
    path = Path(locations(root).get(kind, {}).get(key, default))
    path = (path if path.is_absolute() else Path(root)/path).absolute()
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


def frame_references(history):
    """Original array inventory, grouped by its existing historical experiment ID."""
    result = {}
    for ordinal, study in enumerate(history['studies'], 1):
        for ref in study['raw_arrays']:
            key = 'history/s%04d/' % ordinal + ref['resource'].split('/')[1]
            result.setdefault(key, []).append(ref)
    return result


def frame_sources(root, history, *, directory='history'):
    """Resolve supplied frames without interpreting a missing registered file as omission.

    Portable task inputs and earlier independent archives select files in their
    local directory. Once accepted, the location map records that selection,
    including an empty map for explicitly text-only history.
    """
    references = frame_references(history)
    owners = locations(root).get('frames') if directory == 'history' else None
    if owners is None:
        owners = {key: directory+'/'+key.split('/')[1] for key, refs in references.items()
                  if any((Path(root)/directory/key.split('/')[1]/ref['resource']).is_file()
                         for ref in refs)}
    if not isinstance(owners, dict) or set(owners) - set(references):
        raise ValueError('A retained frame is outside the bound original history.')
    return {key: (Path(owner) if Path(owner).is_absolute() else Path(root)/owner)
            for key, owner in owners.items()}


def retain_frames(root, history, sources):
    """Copy selected complete frames and their bound metadata into an independent owner.

    Validate the destination bytes, not just the source reference or a text-only
    reopened view. Reuse this boundary for portable intake and explicit export.
    """
    from autotqft.realization.resource_read import copy_file
    references = frame_references(history)
    owners = {}
    for key, source in sources.items():
        _, study_id, experiment_id = key.split('/')
        prefix = 'history/'+study_id
        target = Path(root)/prefix
        for ref in references[key]:
            path = target/ref['resource']
            path.parent.mkdir(parents=True, exist_ok=True)
            copy_file(source/ref['resource'], path)
            read_file(target, ref['resource'], ref, check_only=True)
        study = history['studies'][int(study_id[1:])-1]
        for name, text in study['files'].items():
            if name.startswith('runs/'+experiment_id+'/'):
                path = target/name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding='utf-8')
        owners[key] = prefix  # Relative locations survive moving an independent archive.
    current = locations(root)
    current['frames'] = owners
    write_json(Path(root)/'storage.json', current)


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
