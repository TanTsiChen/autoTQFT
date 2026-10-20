"""Dated synthetic compute facts for portable command-boundary controls only."""

import json
from pathlib import Path
import socket
import sys


def profile(root, hosts=None):
    root = Path(root)
    hosts = hosts or {'default': socket.gethostname().lower().split('.')[0]}
    observers = {}
    for name, host in hosts.items():
        observer = root/('node-observer' if name == 'default' else 'node-observer-'+name)
        observer.write_text('#!'+sys.executable+'\nhost='+repr(host)+'''\nimport json,os,sys,time
from pathlib import Path
root=Path(__file__).parent
assert len(sys.argv)==2 and isinstance(json.loads(sys.argv[1]),dict)
with (root/'probes.jsonl').open('a') as log:
    log.write(json.dumps(dict(host=host,startup=bool(os.environ.get('PBS_JOBID'))))+'\\n')
path=root/('startup-observations.json' if os.environ.get('PBS_JOBID') else 'observations.json')
overrides=json.loads(path.read_text()).get(host,{}) if path.exists() else {}
if overrides.get('fail'): sys.exit(17)
if overrides.get('delay'): time.sleep(overrides.pop('delay'))
now=time.time()
value=dict(hostname=host,started_at=now-.01,observed_at=now,
    coverage=dict(cpu=True,memory=True,processes=True,pressure=True),
    cpu_count=64,busy_cpu_cores=0,host_busy_cpu_cores=0,
    memory_total_bytes=256*1024**3,memory_available_bytes=128*1024**3,
    memory_pressure=0,other_process_count=0,other_process_cpu_seconds=0)
value.update(overrides)
print(json.dumps(value))
''')
        observer.chmod(0o700)
        observers[name] = str(observer)
    return dict(observation={'sample_seconds': .01}, sharing_modes=['shared', 'exclusive'],
                destinations={key: dict(compute_host=host, ssh_hops=[], observer=[observers[key]])
                              for key, host in hosts.items()})


def native_code():
    """Prepend native site queries to existing job-state command fixtures."""
    return '''
if name == 'qstat' and '-Bf' in sys.argv:
    print(json.dumps({'Server':{'server.example.invalid':{'default_queue':'example'}}})); sys.exit()
if name == 'qstat' and '-Qf' in sys.argv:
    print(json.dumps({'Queue':{'example':{'enabled':'True','started':'True','queue_type':'Execution'}}})); sys.exit()
if name == 'pbsnodes':
    import socket
    host=socket.gethostname().lower().split('.')[0]
    nodes={host:dict(state='free',resources_available=dict(host=host,ncpus=64,mem='128gb'))}
    path=root/'vnodes.json'
    print(json.dumps({'nodes':json.loads(path.read_text()) if path.exists() else nodes})); sys.exit()
'''
