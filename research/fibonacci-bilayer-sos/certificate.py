"""Construct or replay a cluster/layer-matrix SOS, without access to ED data."""
import argparse
import hashlib
from fractions import Fraction as F
import json
import math
from pathlib import Path
import time

import numpy as np
from fourier import split as fourier_split
from redistribute import partition as strip_partition
from rotated import split as rotation_partition
from bilayer import MODEL_SHA, ROOT, matrix, partition
from gram import blocks, center, load_kernel, propose_factor, verify_factor


def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as src:
        for chunk in iter(lambda:src.read(1<<20),b''):
            h.update(chunk)
    return h.hexdigest()


def save(path, data):
    path.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')


def log(s):
    print(s,flush=True)


def bound_partition(problem):
    if (problem['model_sha256']!=MODEL_SHA or problem['scope']!='global-ground-energy'
            or problem['conditions_sha256']!=sha(ROOT/'input/physical_conditions.json')):
        raise ValueError('wrong Hamiltonian or physical scope')
    kind=problem['family']
    weight=problem['weight']
    if kind=='layer-strip-consistency':
        from layer_marginal import shape
        return kind,shape([F(v) for v in weight.split(',')])
    if kind=='adjacent-row-consistency':
        from overlap import shape
        return kind,shape([F(v) for v in weight.split(',')])
    if kind=='rotation-strips':
        return kind,rotation_partition([F(v) for v in weight.split(',')])
    if kind=='strip-layers':
        return kind,strip_partition([F(v) for v in weight.split(',')],3)
    if kind=='fourier-squares':
        return kind,fourier_split([F(v) for v in weight.split(',')])
    return kind,partition(kind,F(weight))


def construction(folder,library,kind,weight):
    folder.mkdir(parents=True,exist_ok=False)
    problem=dict(model_sha256=MODEL_SHA,conditions_sha256=sha(ROOT/'input/physical_conditions.json'),
                 scope='global-ground-energy',family=kind,weight=str(weight))
    save(folder/'problem.json',problem)
    kind,(parts,shift)=bound_partition(problem)
    cert={'problem_sha256':sha(folder/'problem.json'),'parts':[]}
    start=time.monotonic()
    for j,(dims,terms,copies) in enumerate(parts):
        log(f'component {j+1}/{len(parts)}: exact action')
        act=matrix(dims,terms)
        e=center(act)
        trial=F(math.floor(1e7*e)-2,10**7)
        log(f'component {j+1}: dimension {len(act.states)}, Gram shift {trial}')
        rec=dict(trial=str(trial),bits=27,blocks={})
        values=[]
        for k,parts0,den,w in blocks(act,kind != 'plaquette'):
            tag=f'{k[0]}{k[1]}'
            file=f'part{j}-k{tag}.npz'
            log(f'  proposing k={tag} dim={len(w)}')
            packed=propose_factor(parts0,den,w,trial)
            np.savez_compressed(folder/file,lower=packed)
            eff,rs=verify_factor(parts0,den,w,trial,27,library,packed)
            log(f'  verified k={tag}, lower={float(eff):.12f}')
            rec['blocks'][tag]={'file':file,'sha256':sha(folder/file)}
            values.append(eff)
        shift+=copies*min(values)
        cert['parts'].append(rec)
    cert['bound']=str(shift)
    save(folder/'certificate.json',cert)
    save(folder/'construction.json',dict(seconds=time.monotonic()-start,bound=str(shift),decimal=float(shift)))
    log(f'TOTAL {float(shift):.12f}')


def verify_energy_lower_bound(folder,library):
    start=time.monotonic()
    prob=json.loads((folder/'problem.json').read_bytes())
    cert=json.loads((folder/'certificate.json').read_bytes())
    if cert['problem_sha256']!=sha(folder/'problem.json'):
        raise ValueError('problem binding differs')
    kind,(parts,shift)=bound_partition(prob)
    if len(parts)!=len(cert['parts']):
        raise ValueError('incomplete decomposition')
    evidence=[]
    for j,((dims,terms,copies),rec) in enumerate(zip(parts,cert['parts'])):
        act=matrix(dims,terms)
        trial=F(rec['trial'])
        if rec['bits']!=27:
            raise ValueError('unrecognized dyadic precision')
        details={}
        for k,v,den,w in blocks(act,kind != 'plaquette'):
            tag=f'{k[0]}{k[1]}'
            entry=rec['blocks'][tag]
            file=folder/f'part{j}-k{tag}.npz'
            if entry['file']!=file.name or sha(file)!=entry['sha256']:
                raise ValueError('invalid block witness binding')
            with np.load(file,allow_pickle=False) as data:
                eff,r=verify_factor(v,den,w,trial,rec['bits'],library,data['lower'])
            details[tag]=r
            log(f'replayed component {j} k={tag} dim={len(w)}')
        if set(rec['blocks'])!=set(details):
            raise ValueError('extraneous block')
        shift+=copies*min(F(r['effective']) for r in details.values())
        evidence.append(dict(local_dims=list(dims),weight_dimension=len(act.states),copies=copies,blocks=details))
    if F(cert['bound'])!=shift:
        raise ValueError('claimed total does not equal the replayed lower bound')
    return dict(status='CERTIFIED_LOWER',scope=prob['scope'],model_sha256=MODEL_SHA,
                problem_sha256=sha(folder/'problem.json'),certificate_sha256=sha(folder/'certificate.json'),
                bound=str(shift),decimal=float(shift),parts=evidence),time.monotonic()-start


def main():
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['build','verify'])
    p.add_argument('directory',type=Path)
    p.add_argument('--kernel',type=Path,required=True)
    p.add_argument('--family',choices=['plaquette','completed-squares','fourier-squares','strip-layers','rotation-strips','adjacent-row-consistency','layer-strip-consistency'],default='plaquette')
    p.add_argument('--weight',default='1/64')
    args=p.parse_args()
    lib=load_kernel(args.kernel)
    if args.action=='build':
        construction(args.directory,lib,args.family,args.weight)
    else:
        receipt,seconds=verify_energy_lower_bound(args.directory,lib)
        dest=args.directory/'receipt.json'
        if dest.exists():
            if json.loads(dest.read_bytes())!=receipt:
                raise ValueError('earlier receipt does not match fresh replay')
        else:
            save(dest,receipt)
        log(f'REPLAYED {receipt["decimal"]:.12f} in {seconds:.3f}s')

if __name__=='__main__':
    main()
