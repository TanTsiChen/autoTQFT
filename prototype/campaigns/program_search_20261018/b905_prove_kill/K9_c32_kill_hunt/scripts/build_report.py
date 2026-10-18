"""Optional TeX build with a local cache and a certificate-validating HTTP proxy.

The official macOS Tectonic binary's TLS backend cannot parse this host's
certificate store. Python requests verifies the upstream TLS connection;
Tectonic accesses only the loopback proxy. No certificate checks are disabled.
The 2.9 GB TeX archive is accessed by byte ranges, never downloaded whole.
"""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import hashlib
import io
import json
import os
import subprocess
import sys
import tarfile
import threading
import requests

ROOT=Path(__file__).resolve().parents[1]
ENGINE_URL='https://github.com/tectonic-typesetting/tectonic/releases/download/tectonic%400.15.0/tectonic-0.15.0-aarch64-apple-darwin.tar.gz'
BUNDLE_URL='https://data1b.fullyjustified.net/tlextras-2022.0r0.tar'

def main():
    assert Path(sys.prefix).name=='instrMCPdev'
    engine=ROOT/'tools'/'tectonic'
    if not engine.exists():
        response=requests.get(ENGINE_URL,timeout=90);response.raise_for_status()
        engine.parent.mkdir(exist_ok=True)
        with tarfile.open(fileobj=io.BytesIO(response.content),mode='r:gz') as archive:
            member=next(m for m in archive.getmembers() if Path(m.name).name=='tectonic')
            engine.write_bytes(archive.extractfile(member).read());engine.chmod(0o755)
    cache=ROOT/'results'/'tex_proxy_cache';cache.mkdir(exist_ok=True)
    format_cache=ROOT/'results'/'tex_cache';format_cache.mkdir(exist_ok=True)
    manifest=[]
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_HEAD(self):self.serve(True)
        def do_GET(self):self.serve(False)
        def serve(self,head):
            if self.path not in ['/bundle.tar','/bundle.tar.index.gz']:
                self.send_error(404);return
            url=BUNDLE_URL+('.index.gz' if self.path.endswith('.index.gz') else '')
            range_header=self.headers.get('Range')
            if not head and self.path=='/bundle.tar' and not range_header:
                self.send_error(400,'A byte range is required');return
            key=hashlib.sha256((url+str(range_header)+str(head)).encode()).hexdigest()
            data_path=cache/(key+'.bin');meta_path=cache/(key+'.json')
            if data_path.exists() and meta_path.exists():
                data=data_path.read_bytes();meta=json.loads(meta_path.read_text())
            else:
                headers={'Range':range_header} if range_header else {}
                response=requests.request('HEAD' if head else 'GET',url,headers=headers,timeout=90)
                response.raise_for_status();data=b'' if head else response.content
                assert head or len(data)<10_000_000,'Unexpected whole-bundle response'
                meta={'status':response.status_code,'headers':dict(response.headers),
                      'url':url,'range':range_header,'sha256':hashlib.sha256(data).hexdigest()}
                data_path.write_bytes(data);meta_path.write_text(json.dumps(meta,indent=2)+'\n')
            manifest.append({'key':key,'url':url,'range':range_header,'bytes':len(data),
                             'sha256':meta['sha256']})
            self.send_response(meta['status'])
            for k,v in meta['headers'].items():
                if k.lower() in ['content-length','content-range','content-type','accept-ranges','etag','last-modified']:
                    self.send_header(k,v)
            self.end_headers()
            if not head:self.wfile.write(data)
    server=ThreadingHTTPServer(('<local-host>',0),Handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    env=os.environ.copy();env['TECTONIC_INTERNAL_TEST_ROOT']=str(format_cache)
    env['TECTONIC_CACHE_DIR']=str(format_cache)
    try:
        with (ROOT/'results'/'tex_build.log').open('w') as log:
            result=subprocess.run([str(engine),'--untrusted','--keep-logs','--web-bundle',
                '<local-bundle-url>:%d/bundle.tar'%server.server_port,'--outdir','results','K9_REPORT.tex'],
                cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=600)
    finally:
        server.shutdown();server.server_close()
        (ROOT/'results'/'tex_proxy_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    if result.returncode:
        print((ROOT/'results'/'tex_build.log').read_text()[-5000:]);raise SystemExit(result.returncode)
    print('TeX compiled:',ROOT/'results'/'K9_REPORT.pdf')

if __name__=='__main__':main()
