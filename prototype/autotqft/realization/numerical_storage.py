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

from autotqft.realization.resource_read import read_file, regular_file


STATE_RETENTION = 'state-retention.json'


def omitted_arrays(root):
    """Explicit packaging omissions; absent files alone never authorize a result read.

    Only an independent export writes this small record. Original experiment
    records and their array bindings are unchanged. It confers no permission
    to run a measurement without its states.
    """
    path = Path(root)/STATE_RETENTION
    if not path.exists() and not path.is_symlink():
        return {}
    value = json.loads(read_file(root, STATE_RETENTION))
    if not isinstance(value, dict) or set(value) != {'omitted_arrays'}:
        raise ValueError('Invalid numerical state-retention record.')
    refs = value['omitted_arrays']
    if not isinstance(refs, dict):
        raise ValueError('Invalid omitted-state inventory.')
    for name, ref in refs.items():
        parts = Path(name).parts
        if (not name.startswith('runs/') or Path(name).is_absolute() or '..' in parts or
                not name.endswith(('.npz', '.h5')) or not isinstance(ref, dict) or
                set(ref) != {'sha256', 'byte_count'} or not isinstance(ref['sha256'], str) or
                len(ref['sha256']) != 64 or any(c not in '0123456789abcdef' for c in ref['sha256']) or
                type(ref['byte_count']) is not int or ref['byte_count'] < 0):
            raise ValueError('Invalid omitted-state binding.')
    return refs


def state_path(root, ref, *, required=False):
    """Resolve retained state availability; byte validation belongs to consumption."""
    name = ref['resource']
    omitted = omitted_arrays(root).get(name)
    if omitted is None:
        return regular_file(root, name)
    if omitted != {k: ref[k] for k in ('sha256', 'byte_count')}:
        raise ValueError('An omitted state differs from its original result binding.')
    path = Path(root)/name
    if path.exists() or path.is_symlink():
        raise ValueError('An explicitly omitted state unexpectedly has a payload.')
    if required:
        raise ValueError('These states were not retained; this operation requires a new solve or an independent retained copy.')
    return None


def check_array(root, ref, *, required=False, reader=None):
    """Validate one retained payload or its explicit omission, without loading it."""
    if state_path(root, ref, required=required) is None:
        return False
    (reader or read_file)(root, ref['resource'], ref, check_only=True)
    return True


def state_availability(root, ref):
    """Cheap capability inspection; actual consumption checks original bytes."""
    if ref['resource'] in omitted_arrays(root):
        check_array(root, ref)
        return {'states_available': False, 'unavailable_reason': 'states_not_retained'}
    present = (Path(root)/ref['resource']).is_file()
    return {'states_available': present,
            **({} if present else {'unavailable_reason': 'state_files_missing'})}


def check_output(root, name, ref, *, reader=None):
    """Check original C output; exported state omissions are the only exception."""
    if name.startswith('numerical/runs/') and name.endswith(('.npz', '.h5')):
        return check_array(Path(root)/'numerical', {'resource': name.removeprefix('numerical/'), **ref}, reader=reader)
    (reader or read_file)(root, name, ref, check_only=True)
    return True


def declared_output_omissions(root):
    return {'numerical/'+name for name in omitted_arrays(Path(root)/'numerical')}


def check_sources(root, request):
    """Keep a small actual C source snapshot with the original request bindings."""
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError('The retained numerical source snapshot is missing or linked.')
    expected = {name.removeprefix('source/'): ref for name, ref in request['files'].items()
                if name.startswith('source/')}
    present = set()
    for path in root.rglob('*'):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError('An exported source snapshot contains linked or special files.')
        if path.is_file():
            present.add(path.relative_to(root).as_posix())
    if present != set(expected):
        raise ValueError('An exported source snapshot differs from its original C request.')
    for name, ref in expected.items():
        read_file(root, name, ref, check_only=True)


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


def input_owners(*paths, calculation=False):
    """Selected inputs and their existing invocation/archive or C containers.

    Resolve enclosures equally for a model, shared study or historical frame;
    their locations need no new ownership record or state-payload scan. A C
    calculation consumes frozen input/source directories and writes into work.
    Consuming a retained C output instead protects its complete original job.
    """
    owners = set()
    for path in {Path(path).resolve() for path in paths}:
        owners.add(path)
        for parent in (path, *path.parents):
            if (parent/'worker/ledger.json').is_file():
                owners.add(parent)
            if ((parent/'request.json').is_file() and (parent/'source/driver.py').is_file()
                    and (parent/'input').is_dir() and (parent/'work').is_dir()):
                frozen = {parent/'input', parent/'source'}
                parts = path.relative_to(parent).parts
                member = parent/parts[0] if parts else parent
                # Filesystem identity also handles case aliases of input/source.
                if calculation and member.exists() and any(member.samefile(p) for p in frozen):
                    owners.update(frozen)
                    # This job owns its writable work even when the executor
                    # itself is hosted inside an invocation or allocation.
                    break
                else:
                    owners.add(parent)
    return owners


def evidence_owners(root):
    """Scientific data directories, including selected external evidence.

    Locations select files; they do not replace their scientific bindings.
    Nested legacy/portable evidence is already covered by the study root.
    """
    root = Path(root)
    owners = {root}
    locations_ = locations(root)
    for kind in ('jobs', 'sources', 'frames'):
        for value in set(locations_.get(kind, {}).values()):
            path = Path(value)
            path = path if path.is_absolute() else root/path
            owners.update(input_owners(path) if kind == 'frames' else {path})
    return owners


def study_owners(run):
    """A selected invocation plus the actual data it reads."""
    root = study_root(run)
    return input_owners(run, *evidence_owners(root))


def task_owners(task, *, frames=True):
    """Input staging and any original frames selected by its host location map.

    A continuation uses its accepted study's owners, not superseded task-frame
    locations. This inspection reads small location metadata, never state bytes.
    """
    task = Path(task)
    owners = input_owners(task, calculation=True)
    if frames and ((task/'frames.json').exists() or (task/'frames.json').is_symlink()):
        selected = json.loads(read_file(task, 'frames.json'))
        if not isinstance(selected, dict) or any(not isinstance(p, str) for p in selected.values()):
            raise ValueError('Invalid historical frame locations.')
        for path in set(selected.values()):
            owners.update(input_owners(path))
    return owners


def require_external_output(output, owners):
    """Check write isolation before creating even staging or invocation folders.

    Callers name the inputs they actually consume. Existing study writes belong
    to its accepted writer; this check governs new independent outputs only.
    """
    output = Path(output).resolve()
    owners = {Path(owner).resolve() for owner in owners}
    if any(output.is_relative_to(owner) for owner in owners):
        raise ValueError('Use an output outside all original numerical owners and inputs.')
    # resolve() removes symlinks but need not normalize case on a case-insensitive
    # filesystem. Compare existing filesystem identities without guessing an OS
    # policy or rejecting distinct names on a case-sensitive filesystem.
    identities = {(info.st_dev, info.st_ino) for owner in owners if owner.exists()
                  for info in (owner.stat(),)}
    for parent in (output, *output.parents):
        if parent.exists():
            info = parent.stat()
            if (info.st_dev, info.st_ino) in identities:
                raise ValueError('Use an output outside all original numerical owners and inputs.')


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


def retain_frames(root, history, sources, *, retain_states=None, reader=None):
    """Copy selected complete frames and their bound metadata into an independent owner.

    Validate the destination bytes, not just the source reference or a text-only
    reopened view. Reuse this boundary for portable intake and explicit export.
    """
    from autotqft.realization.resource_read import copy_file
    references = frame_references(history)
    owners, omitted = {}, {}
    for key, source in sources.items():
        _, study_id, experiment_id = key.split('/')
        prefix = 'history/'+study_id
        target = Path(root)/prefix
        for ref in references[key]:
            path = target/ref['resource']
            path.parent.mkdir(parents=True, exist_ok=True)
            available = check_array(source, ref, reader=reader)
            if available and (retain_states is None or key in retain_states):
                copy_file(source/ref['resource'], path)
                (reader or read_file)(target, ref['resource'], ref, check_only=True)
            else:
                omitted.setdefault(target, {})[ref['resource']] = {k: ref[k] for k in ('sha256', 'byte_count')}
        study = history['studies'][int(study_id[1:])-1]
        for name, text in study['files'].items():
            if name.startswith('runs/'+experiment_id+'/'):
                path = target/name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding='utf-8')
        owners[key] = prefix  # Relative locations survive moving an independent archive.
    for target, refs in omitted.items():
        write_json(target/STATE_RETENTION, {'omitted_arrays': refs})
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
    """Compare the complete accepted checkpoint, including worker request errors."""
    owner = locations(root).get('writer', {}).get('checkpoint')
    if owner is not None:
        current = read_file(owner, 'ledger.json')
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
