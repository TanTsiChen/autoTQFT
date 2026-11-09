"""Checkpointed, bounded-worker export of every rank-26 fusion inclusion."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import json
import lzma
from pathlib import Path
import time

from rank26_fusion_coordinates import Fusion, ROOT, require, read
from rank26_average_fusion import HybridFusion


def worker(task):
    a,half_path,folder,seeds=task;half_path=Path(half_path);folder=Path(folder)
    f=HybridFusion(half_path);path=folder/f'a{a:02d}.json.xz';pairs=[]
    source=hashlib.sha256(Path(__file__).with_name('rank26_fusion_coordinates.py').read_bytes()).hexdigest()
    if path.exists():
        prior=read(path)
        require(prior['script_sha256']==source and prior['half_braidings_sha256']==f.source_sha256,
                'checkpoint source binding')
        pairs=prior['pairs']
    done={p['b'] for p in pairs};seed_hashes={}
    for seed_path in seeds:
        seed_path=Path(seed_path);seed=read(seed_path)
        require(seed['half_braidings_sha256']==f.source_sha256 and seed['input_sha256']==f.hashes,
                'seed basis input binding')
        for pair in seed['pairs']:
            if pair['a']==a and pair['b'] not in done:
                pairs.append(pair);done.add(pair['b'])
                seed_hashes[seed_path.name]=hashlib.sha256(seed_path.read_bytes()).hexdigest()
    for b in f.ids:
        if b in done:continue
        pairs.append(f.pair(a,b))
        data={'schema':'rprime4-centre-fusion-bases-v1','script_sha256':source,
              'averaging_script_sha256':hashlib.sha256(Path(__file__).with_name('rank26_average_fusion.py').read_bytes()).hexdigest(),
              'seed_sha256':seed_hashes,
              'half_braidings_sha256':f.source_sha256,'input_sha256':f.hashes,'pairs':pairs}
        tmp=path.with_suffix('.tmp')
        tmp.write_bytes(lzma.compress(json.dumps(data,separators=(',',':')).encode(),preset=3));tmp.replace(path)
        print('checkpoint',a,b,'completed',len(pairs),'of',len(f.ids),flush=True)
    return {'a':a,'path':str(Path('fusion-bases')/path.name),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'bytes':path.stat().st_size,'pairs':len(pairs),'spaces':sum(len(p['spaces']) for p in pairs),
            'basis_vectors':sum(len(s['basis']) for p in pairs for s in p['spaces']),
            'nonzero_coordinates':sum(len(v) for p in pairs for s in p['spaces'] for v in s['basis']),
            'compute_seconds':sum(p['elapsed_seconds'] for p in pairs)}


def main():
    p=argparse.ArgumentParser();p.add_argument('--objects',type=int,nargs='+',required=True)
    p.add_argument('--half-braidings',type=Path,default=ROOT/'source-data/rank26-centre-all26-20261108.json')
    p.add_argument('--workers',type=int,default=8);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--seed',type=Path,nargs='*',default=[])
    a=p.parse_args();started=time.perf_counter();f=Fusion(a.half_braidings)
    folder=a.output.parent/'fusion-bases';folder.mkdir(parents=True,exist_ok=True)
    ids=sorted(a.objects,key=lambda x:-len(f.objects[x].labels));parts=[]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        tasks={pool.submit(worker,(x,str(a.half_braidings),str(folder),list(map(str,a.seed)))):x for x in ids}
        for future in as_completed(tasks):
            parts.append(future.result())
            out={'schema':'rprime4-complete-fusion-bases-manifest-v1',
                 'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                 'half_braidings_sha256':f.source_sha256,'input_sha256':f.hashes,
                 'bosonic_indices':f.ids,'fermionic_indices':f.fusion['super_modular_indices'],
                 'complete':set(x['a'] for x in parts)==set(f.ids),
                 'parts':sorted(parts,key=lambda x:x['a']),'elapsed_seconds':time.perf_counter()-started}
            a.output.write_text(json.dumps(out,indent=2)+'\n')
            print('finished row',tasks[future],'total rows',len(parts),flush=True)
    require(out['complete'],'all 26 fusion rows requested and completed')
    require(sum(x['pairs'] for x in parts)==26**2,'complete ordered pair coverage')
    require(sum(x['spaces'] for x in parts)==5336,'all nonzero fusion spaces')
    print('all rank-26 fusion bases complete',flush=True)


if __name__=='__main__':main()
