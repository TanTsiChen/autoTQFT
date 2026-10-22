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
    cpu_count=64,host_cpu_count=64,busy_cpu_cores=0,host_busy_cpu_cores=0,
    memory_total_bytes=256*1024**3,memory_available_bytes=128*1024**3,
    memory_pressure=0,other_process_count=0,other_process_cpu_seconds=0)
value.update(overrides)
if 'host_busy_cpu_cores' not in overrides: value['host_busy_cpu_cores']=value['busy_cpu_cores']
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


def collecting_observer(root):
    """Executable adapter using the real collector with synthetic idle procfs.

    The actual submit/run.sh path supplies its startup context. Only process
    and host facts are fixtures; the collector, parent checks and payload
    startup/refusal are exercised unchanged.
    """
    from autotqft.execution import placement
    path = Path(root)/'collecting-observer'
    path.write_text('#!'+sys.executable+'\nSOURCE='+repr(placement.__file__)+r'''
import importlib.util,json,os,shlex,sys,tempfile
from pathlib import Path
from unittest.mock import patch
spec=importlib.util.spec_from_file_location("collector",SOURCE)
module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
root=Path(__file__).parent
settings=json.loads(sys.argv[1])
startup=bool(os.environ.get("PBS_JOBID"))
mode=((root/"collector-case").read_text() if (startup or (root/"peer-preflight").exists())
      and (root/"collector-case").exists() else "")
with tempfile.TemporaryDirectory(dir=root) as temporary:
    proc=Path(temporary); (proc/"self").mkdir(); (proc/"pressure").mkdir()
    (proc/"self/status").write_text("NSpid:\t1\n")
    (proc/"self/exe").symlink_to(sys.executable)
    (proc/"mounts").write_text("proc /proc proc rw 0 0\n")
    (proc/"meminfo").write_text("MemTotal: 1048576 kB\nMemAvailable: 524288 kB\n")
    (proc/"pressure/memory").write_text("some avg10=0.00 avg60=0.00 avg300=0.00 total=0\n")
    (proc/"uptime").write_text("10 0\n")
    own,parent,shell,work=os.getpid(),os.getppid(),os.getpid()+10000000,os.getpid()+10000001
    own_argv=[sys.executable,*sys.argv]
    entries=[(own,parent if startup else shell,sys.executable,own_argv)]
    if startup:
        context=json.loads(os.environ.get(getattr(module,"STARTUP_CONTEXT",""),"null"))
        run=(Path(context["script"]) if context else
             max(root.rglob("run.sh"),key=lambda path:path.stat().st_mtime_ns))
        words=shlex.split(run.read_text()); offset=words.index(Path(SOURCE).read_text())
        invocation=words[offset-4:offset+5]; invocation[-1]=str(run)
        if mode=="research-parent": invocation=[sys.executable,"research-driver.py"]
        entries.append((parent,shell,"/bin/sh" if mode=="wrong-executable" else sys.executable,invocation))
        shell_argv=["sh",str(run)]
    else:
        shell_argv=["sh","-c",shlex.join(module.collector_command(
            dict(observer=[sys.argv[0]]),settings,sys.executable))]
    if mode=="wrong-shell": shell_argv=["sh","research.sh"]
    entries.append((shell,work if mode=="research-ancestor" else 0,"/bin/sh",shell_argv))
    peer,peer_shell=own+10000002,own+10000003
    if mode.startswith("peer-"):
        peer_argv=list(own_argv)
        if mode=="peer-standard":
            peer_argv=[sys.executable,"-I","-S","-","collect",sys.argv[1],module.OBSERVER_MARKER]
        if mode=="peer-policy": peer_argv[-1]=json.dumps(dict(settings,sample_seconds=.02))
        if mode=="peer-research": peer_argv=[sys.executable,"science.py",sys.argv[1]]
        if mode=="peer-operand": peer_argv.append("science.py")
        if mode=="peer-malformed-policy": peer_argv[-1]="[]"
        peer_launch=(peer_argv if mode=="peer-standard" else
                     module.collector_command(dict(observer=[sys.argv[0]]),
                                              json.loads(peer_argv[-1]) if mode=="peer-policy" else settings,
                                              sys.executable))
        entries.append((peer,peer_shell,"/bin/sh" if mode=="peer-executable" else sys.executable,peer_argv))
        entries.append((peer_shell,0,"/bin/sh",["sh","-c",shlex.join(peer_launch)]))
        if mode=="peer-child": entries.append((work,peer,sys.executable,[sys.executable,"science.py"]))
    for case,ancestor in (("sibling",parent),("shell-sibling",shell),
                          ("descendant",own),("research-ancestor",0)):
        if mode==case: entries.append((work,ancestor,sys.executable,[sys.executable,"science.py"]))
    rows={}
    for pid,ancestor,executable,argv in entries:
        entry=proc/str(pid); entry.mkdir()
        (entry/"exe").symlink_to(executable)
        (entry/"cmdline").write_bytes(b"\0".join(arg.encode() for arg in argv)+b"\0")
        rows[pid]=dict(parent=ancestor,start=0,ticks=0,rss=1024,uid=os.getuid(),cgroups=["/control"])
    (proc/"self/cmdline").symlink_to(proc/str(own)/"cmdline")
    if mode=="peer-old": rows[peer]["start"]=-10000
    if mode=="peer-user": rows[peer]["uid"]+=1
    if mode=="peer-missing-context": os.environ.pop(module.OBSERVER_COMMAND,None)
    if mode=="peer-changed-program":
        os.environ[module.OBSERVER_COMMAND]=json.dumps([str(root/"science.py"),sys.argv[1]])
    if mode=="old-controller": rows[parent]["start"]=-10000
    if mode=="old-shell": rows[shell]["start"]=-10000
    if mode=="wrong-user": rows[parent]["uid"]+=1
    if mode=="missing-context": os.environ.pop(module.STARTUP_CONTEXT,None)
    if mode=="malformed-context": os.environ[module.STARTUP_CONTEXT]="[]"
    if mode in ("wrong-parent","changed-script"):
        context=json.loads(os.environ[module.STARTUP_CONTEXT])
        if mode=="wrong-parent": context["pid"]+=1
        else: context["script"]="research.sh"
        os.environ[module.STARTUP_CONTEXT]=json.dumps(context)
    cpu_total=64 if mode.startswith("affinity-") else 4
    allowed=set(range(3 if startup and mode.startswith("affinity-") else cpu_total))
    host_busy=54 if mode=="affinity-busy" else 0
    with patch.object(module.sys,"platform","linux"), \
         patch.object(module.os,"sched_getaffinity",return_value=allowed,create=True), \
         patch.object(module,"_processes",return_value=(rows,False)), \
         patch.object(module,"_cpu",side_effect=[
             {n:(100,100) for n in range(cpu_total)},
             {n:(200,100 if n >= cpu_total-host_busy else 200) for n in range(cpu_total)}]):
        observed=module.collect(settings,proc=proc)
with (root/"collector-facts.jsonl").open("a") as stream:
    stream.write(json.dumps(dict(startup=startup,**observed))+"\n")
print(json.dumps(observed))
''')
    path.chmod(0o700)
    return str(path)
