#!/usr/bin/env python
"""Save a modest, reproducible bibliography/novelty check, including failures."""
import concurrent.futures
import json
from pathlib import Path
import urllib.parse
import urllib.request
from bs4 import BeautifulSoup

OUT=Path(__file__).resolve().parents[1]/'results'/'literature'
OUT.mkdir(exist_ok=True)
QUERIES={
    'dw':'Dijkgraaf Witten Topological gauge theories and group cohomology',
    'freed_quinn':'Freed Quinn Chern Simons theory with finite gauge group',
    'hansen':'Hansen Reshetikhin Turaev invariants Seifert rational surgery formula',
    'tv_center':'Turaev Virelizier On two approaches to 3 dimensional TQFTs',
    'mcg_double':'Fjelstad Fuchs Mapping class group representations from Drinfeld doubles finite groups',
    'finite_braid':'Etingof Rowell Witherspoon Braid group representations twisted quantum doubles finite groups',
    'link_entanglement':'Salton Swingle Walter Entanglement from topology Chern Simons theory',
    'cover_growth':'Turaev Viro invariants finite covers monotonicity lower bound Seifert',
    'condensation_amplitude':'anyon condensation three manifold partition function bound magnetic quotient',
    'mapping_primitive':'Dijkgraaf Witten mapping torus primitive orbit counts',
    'galois_absolute':'Galois conjugate quantum invariants absolute values Seifert',
}
URLS={
    'funar':'https://arxiv.org/abs/1101.0509',
    'fjelstad_fuchs':'https://arxiv.org/abs/1506.03263',
    'balsam_II':'https://arxiv.org/abs/1010.1222',
    'turaev_virelizier':'https://arxiv.org/abs/1006.3501',
    'salton_swingle_walter':'https://arxiv.org/abs/1611.01516',
    'dijkgraaf_witten_doi':'https://doi.org/10.1007/BF02096988',
    'hansen_doi':'https://doi.org/10.2140/agt.2001.1.627',
}


def fetch(item):
    key,url,kind,query=item
    row={'key':key,'url':url,'kind':kind,'query':query}
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (mathematical research)'})
        with urllib.request.urlopen(req,timeout=20) as response:
            data=response.read();row.update(http=response.status,final_url=response.url,bytes=len(data))
        path=OUT/(key+('.json' if kind=='crossref' else '.html'))
        path.write_bytes(data);row['raw_file']=path.name
        if kind=='crossref':
            records=json.loads(data)['message']['items']
            row['matches']=[{k:r.get(k) for k in ('title','author','DOI','URL','published','link','abstract')} for r in records]
        else:
            soup=BeautifulSoup(data,'html.parser')
            row['title']=soup.title.get_text(' ',strip=True) if soup.title else None
            abstract=soup.select_one('blockquote.abstract')
            row['abstract']=abstract.get_text(' ',strip=True) if abstract else None
            (OUT/(key+'.readable.txt')).write_text(soup.get_text(' ',strip=True))
    except Exception as exc:row['error']=str(exc)
    return row


if __name__=='__main__':
    items=[('crossref_'+k,'https://api.crossref.org/works?'+urllib.parse.urlencode({'query.bibliographic':q,'rows':3}),
            'crossref',q) for k,q in QUERIES.items()]
    items += [(k,u,'source',None) for k,u in URLS.items()]
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        records=list(pool.map(fetch,items))
    (OUT/'checks.json').write_text(json.dumps(records,indent=2)+'\n')
    for r in records:
        titles=[x.get('title') for x in r.get('matches',[])]
        print(r['key'],r.get('http',r.get('error')),r.get('title',titles),flush=True)
