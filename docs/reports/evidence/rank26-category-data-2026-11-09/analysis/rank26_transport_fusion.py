"""Transfer a verified fusion basis through the explicit centre braiding."""
import argparse
import hashlib
import json
from pathlib import Path
import time

from rank26_fr_coordinates import FR, ROOT, LABELS, ZERO, mul, mm, identity, require, encode


def pair_digest(pair):
    return hashlib.sha256(json.dumps(pair,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def transport_pair(f,a,b):
    require(a!=b,'transport is used to fill the opposite ordered pair')
    source=f.pairs[a,b];spaces=[];started=time.perf_counter()
    require(source.get('construction')!='braiding transport','transport proof has an independently constructed source')
    braids={q:f.braid(a,b,q) for q in LABELS}
    for item in source['spaces']:
        c=item['c'];obj=f.objects[c]
        variables=[(q,j,k) for q in LABELS for j in range(len(f.tensor_basis(b,a,q))) for k in obj.by_parent[q]]
        index={v:j for j,v in enumerate(variables)};basis=[]
        for alpha in range(len(item['basis'])):
            vector={}
            for q in LABELS:
                inc=f.inclusion(a,b,c,alpha,q)
                for (i,j),v in braids[q].items():
                    for k in obj.by_parent[q]:
                        w=inc.get((j,k),ZERO)
                        if w:
                            t=index[q,i,k];vector[t]=vector.get(t,ZERO)+mul(v,w)
            basis.append([[j,encode(v)] for j,v in sorted(vector.items()) if v])
        spaces.append({'c':c,'variables':variables,'basis':basis,
                       'checks':{'dimension':len(basis),'construction':'braiding transport'}})
    result={'a':b,'b':a,'spaces':spaces,'construction':'braiding transport',
            'source_pair':[a,b],'source_pair_sha256':pair_digest(source),'completeness':[],
            'elapsed_seconds':time.perf_counter()-started}
    f.pairs[b,a]=result
    # A change in the target pair invalidates any previously loaded target basis.
    f.inclusion.cache_clear();f.decomposition.cache_clear();f.inverse_column.cache_clear()
    for q in LABELS:
        labels,d,di=f.decomposition(b,a,q)
        if d:require(mm(di,d)==identity(len(d)),'braiding-transported decomposition is complete')
        result['completeness'].append({'parent':q,'dimension':len(labels)})
    result['elapsed_seconds']=time.perf_counter()-started
    return result


def verify_transport(f,a,b):
    saved=f.pairs[a,b]
    require(saved.get('construction')=='braiding transport' and saved['source_pair']==[b,a],
            'transport witness identifies the reverse source')
    require(saved['source_pair_sha256']==pair_digest(f.pairs[b,a]),'transport source binding')
    computed=transport_pair(f,b,a)
    require(pair_digest({'spaces':computed['spaces']})==pair_digest({'spaces':saved['spaces']}) and
            computed['completeness']==saved['completeness'],
            'every transported inclusion coordinate matches the centre braiding')
    f.pairs[a,b]=saved
    return sum(len(v) for s in saved['spaces'] for v in s['basis'])


def main():
    p=argparse.ArgumentParser();p.add_argument('--objects',type=int,nargs='+',required=True)
    p.add_argument('--right',type=int,required=True);p.add_argument('--bases-dir',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    f=FR(ROOT/'source-data/rank26-centre-all26-20261108.json',sorted(a.bases_dir.glob('a*.json.xz')))
    results=[]
    for x in a.objects:
        pair=transport_pair(f,x,a.right)
        print('basis transported',x,a.right,'seconds',pair['elapsed_seconds'],flush=True)
        checked=f.verify_pair(a.right,x)
        results.append({'source':[x,a.right],'target':[a.right,x],'intertwiner_equation_rows':checked,
                        'nonzero_fusion_spaces':len(pair['spaces']),'transport_seconds':pair['elapsed_seconds']})
    a.output.write_text(json.dumps({'schema':'rprime4-fusion-transport-check-v1',
         'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
         'half_braidings_sha256':f.source_sha256,'checks':results},indent=2)+'\n')
    print('transported bases independently verified',results,flush=True)


if __name__=='__main__':main()
