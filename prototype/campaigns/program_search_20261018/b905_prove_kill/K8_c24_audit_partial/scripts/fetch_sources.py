"""Download primary papers, preserving hashes and extractable statements."""
from common import OUT, save
import hashlib, subprocess, requests
from concurrent.futures import ThreadPoolExecutor

PAPERS = {'BLS':'2203.15992v3', 'Shimakura':'1811.05119',
          'vEMS':'1507.08142', 'BK':'math/0402315',
          'HM':'2010.00849', 'BM':'1012.4134v3', 'Yu':'1108.2398v2',
          'Moller':'1611.09843v2', 'MollerPositivity':'1803.03702v1',
          'McRae':'1910.13226', 'CM':'1603.05645'}
directory = OUT / 'sources'
directory.mkdir(exist_ok=True)

def fetch(item):
    label, arxiv = item
    url = 'https://arxiv.org/pdf/' + arxiv
    p = directory / (label + '.pdf')
    if not p.exists():
        r = requests.get(url, timeout=60); r.raise_for_status()
        assert r.content.startswith(b'%PDF'), (url, r.content[:100])
        p.write_bytes(r.content)
    subprocess.run(['pdftotext','-layout',str(p),str(p.with_suffix('.txt'))], check=True)
    return {'label':label,'url':url,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}

if __name__ == '__main__':
    with ThreadPoolExecutor(max_workers=4) as pool:
        records = list(pool.map(fetch,PAPERS.items()))
    save('sources/manifest.json',records)
    print('Downloaded and extracted',len(records),'primary sources.')
