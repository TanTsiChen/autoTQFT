"""Receive authenticated staged files and fetch missing public pinned archives."""
from pathlib import Path
from urllib.request import Request,urlopen
import concurrent.futures,hashlib,json,os,sys,tarfile,time

root=Path(__file__).resolve().parent
deployment=json.loads((root/'deployment.local.json').read_text())
archive=root/'payload.tar.gz';data=archive.read_bytes()
assert len(data)==deployment['staged_prefix_bytes']
assert hashlib.sha256(data).hexdigest()==deployment['staged_prefix_sha256']
payload=root/'payload';payload.mkdir(exist_ok=False)
try:
    with tarfile.open(archive,'r|gz') as tar:
        for member in tar:
            relative=Path(member.name)
            assert not relative.is_absolute() and '..' not in relative.parts and member.isfile()
            raw=tar.extractfile(member).read()
            if len(raw)!=member.size:break
            path=payload/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
except (tarfile.ReadError,EOFError):
    pass
manifest=json.loads((root/'scientific-source-manifest.json').read_text())
(payload/'run/source-manifest.json').write_text(json.dumps(manifest))
for relative,digest in deployment['prepared_files'].items():
    assert hashlib.sha256((payload/relative).read_bytes()).hexdigest()==digest,relative
inventory=json.loads((payload/'run/inventory.json').read_text())
commit=inventory['summary']['source_commit']
def receive(row):
    path=payload/'external'/row['archive']
    if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest()==row['archive_sha256']:
        return {'id':row['id'],'source':'staged','sha256':row['archive_sha256']}
    url='https://raw.githubusercontent.com/AnyonWiki/anyonwiki.github.io/'+commit+'/'+row['archive']
    error=None
    for attempt in range(3):
        try:
            with urlopen(Request(url,headers={'User-Agent':'autoTQFT-source-audit'}),timeout=30) as response:raw=response.read()
            assert hashlib.sha256(raw).hexdigest()==row['archive_sha256']
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
            return {'id':row['id'],'source':'pinned_remote_download','sha256':row['archive_sha256']}
        except Exception as caught:error=repr(caught)
    return {'id':row['id'],'source':'unavailable','error':error}
receipts=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for row in pool.map(receive,inventory['records']):
        receipts.append(row)
        if len(receipts)%50==0:print(json.dumps({'archives_received':len(receipts),'total':len(inventory['records'])}),flush=True)
(payload/'run/source-receiving.json').write_text(json.dumps(receipts))
if any(row['source']=='unavailable' for row in receipts):raise RuntimeError('Source reception incomplete')
os.execv(sys.executable,[sys.executable,str(payload/'run/sources/run_remote.py')])
