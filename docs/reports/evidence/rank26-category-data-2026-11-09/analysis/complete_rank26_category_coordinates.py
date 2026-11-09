"""Finish a checkpointed export, sharing work between reversed tensor pairs."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import json
import lzma
import multiprocessing
from pathlib import Path
import time

from rank26_fr_coordinates import FR, ROOT, read, require
from rank26_average_fusion import HybridFusion
from rank26_transport_fusion import transport_pair


def compute(task):
    a,b,half,folder=task;f=HybridFusion(Path(half));path=Path(folder)/f'a{a:02d}-b{b:02d}.json.xz'
    if path.exists():
        saved=read(path);require(saved['half_braidings_sha256']==f.source_sha256,'pending pair binding')
        return str(path)
    pair=f.pair(a,b)
    data={'schema':'rprime4-centre-fusion-bases-v1','script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
          'half_braidings_sha256':f.source_sha256,'input_sha256':f.hashes,'pairs':[pair]}
    path.write_bytes(lzma.compress(json.dumps(data,separators=(',',':')).encode(),preset=3))
    print('new unordered pair completed',a,b,flush=True)
    return str(path)


def transfer(task):
    a,b,half,source,folder=task
    f=FR(Path(half),[Path(source)],pair_filter=lambda key:key==(a,b))
    result=transport_pair(f,a,b);path=Path(folder)/f'a{b:02d}-b{a:02d}.json.xz'
    data={'schema':'rprime4-centre-fusion-bases-v1','script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
          'half_braidings_sha256':f.source_sha256,'input_sha256':f.hashes,'pairs':[result]}
    path.write_bytes(lzma.compress(json.dumps(data,separators=(',',':')).encode(),preset=3))
    print('reverse pair transported',b,a,'seconds',result['elapsed_seconds'],flush=True)
    return str(path)


def main():
    p=argparse.ArgumentParser();p.add_argument('--objects',type=int,nargs='+',required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--workers',type=int,default=8)
    a=p.parse_args();started=time.perf_counter();half=ROOT/'source-data/rank26-centre-all26-20261108.json'
    folder=a.output.parent/'fusion-bases';paths=sorted(folder.glob('a*.json.xz'));f=FR(half,paths)
    require(set(a.objects)==set(f.ids),'all bosonic object IDs requested')
    missing=[(x,y) for i,x in enumerate(f.ids) for y in f.ids[i:] if (x,y) not in f.pairs and (y,x) not in f.pairs]
    print('retained ordered pairs',len(f.pairs),'new unordered pairs needed',len(missing),flush=True)
    pending=a.output.parent/'pending-pairs';pending.mkdir(parents=True,exist_ok=True)
    del f
    with ProcessPoolExecutor(max_workers=a.workers,mp_context=multiprocessing.get_context('spawn')) as pool:
        jobs=[pool.submit(compute,(x,y,str(half),str(pending))) for x,y in missing]
        for future in as_completed(jobs):paths.append(Path(future.result()))
    f=FR(half,paths);transfers=[]
    for x in f.ids:
        for y in f.ids:
            if (x,y) not in f.pairs:
                require((y,x) in f.pairs,'reverse fusion basis exists')
                transfers.append((y,x,str(half),f.pair_paths[y,x],str(pending)))
    del f
    with ProcessPoolExecutor(max_workers=a.workers,mp_context=multiprocessing.get_context('spawn')) as pool:
        jobs=[pool.submit(transfer,t) for t in transfers]
        for future in as_completed(jobs):paths.append(Path(future.result()))
    f=FR(half,paths);transported=len(transfers)
    require(len(f.pairs)==26**2,'all ordered tensor decompositions')
    parts=[]
    for x in f.ids:
        pairs=[f.pairs[x,y] for y in f.ids]
        data={'schema':'rprime4-centre-fusion-bases-v1','script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'half_braidings_sha256':f.source_sha256,'input_sha256':f.hashes,'pairs':pairs}
        path=folder/f'a{x:02d}.json.xz';tmp=path.with_suffix('.tmp')
        tmp.write_bytes(lzma.compress(json.dumps(data,separators=(',',':')).encode(),preset=3));tmp.replace(path)
        parts.append({'a':x,'path':str(Path('fusion-bases')/path.name),
                      'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,
                      'pairs':len(pairs),'spaces':sum(len(v['spaces']) for v in pairs),
                      'basis_vectors':sum(len(s['basis']) for v in pairs for s in v['spaces']),
                      'nonzero_coordinates':sum(len(w) for v in pairs for s in v['spaces'] for w in s['basis']),
                      'transported_pairs':sum(v.get('construction')=='braiding transport' for v in pairs)})
    require(sum(v['spaces'] for v in parts)==5336,'all nonzero fusion spaces')
    manifest={'schema':'rprime4-complete-fusion-bases-manifest-v1',
              'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'half_braidings_sha256':f.source_sha256,'input_sha256':f.hashes,
              'bosonic_indices':f.ids,'fermionic_indices':f.fusion['super_modular_indices'],
              'complete':True,'parts':parts,'new_unordered_pairs':len(missing),
              'transported_pairs':transported,'elapsed_seconds':time.perf_counter()-started}
    a.output.write_text(json.dumps(manifest,indent=2)+'\n')
    print('complete compact fusion presentation exported',flush=True)


if __name__=='__main__':main()
