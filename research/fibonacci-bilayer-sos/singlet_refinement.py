"""Refine a saved physical singlet trial with restarted block Krylov spaces."""
import argparse
from pathlib import Path
import time
from certificate import save, sha
from rectangular_tori import instance
from singlet_coordinates import Layer, SmallLayer
from singlet_ritz import blocks, edges, full_action, grow, ground, read_trial, schmidt, write_trial


def run(folder, seed, goal):
    folder.mkdir(exist_ok=False)
    save(folder/'model.json',instance(3))
    z,frames,trial=read_trial(seed)
    la=Layer(4); b=SmallLayer(Layer(2),frames); edge=edges(b,blocks(b))
    save(folder/'seed.json',dict(trial=sha(seed),residual_goal=goal))
    start=time.monotonic()
    for step in range(14):
        cutoff=min(goal/300.,5e-8)
        obs,dirs=full_action(la,b,trial,edge,z,True,minimum=cutoff,directions_per_block=8)
        save(folder/f'round-{step:02d}.json',dict(round=step,center=z,**obs))
        print('round',step,'center',z,'residual',obs['residual'],'elapsed',round(time.monotonic()-start),flush=True)
        if obs['residual']<=goal:
            if not step:write_trial(folder/'trial.npz',trial,b,z)
            return
        # Restart from all Schmidt columns of the accepted trial. Each added
        # residual direction and its bare-layer Krylov iterates live in its
        # physical spin and momentum. The checkpoint suffices for a restart.
        us={a:u for a,(u,c) in trial.items()}
        previous={a:c for a,(u,c) in trial.items()}
        del trial
        grow(la,us,dirs,minimum=cutoff,relative=.0004,depth_limit=4)
        print('Ritz space',sum(x.shape[1] for x in us.values()),'columns',flush=True)
        z,coef=ground(la,b,us,edge,previous)
        trial=schmidt(us,coef)
        del us,coef,previous,dirs
        write_trial(folder/'trial.npz',trial,b,z)
        print('saved',z,'Schmidt rank',sum(u.shape[1] for u,c in trial.values()),'elapsed',round(time.monotonic()-start),flush=True)
    raise RuntimeError('physical trial needs further enrichment')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path); p.add_argument('seed',type=Path)
    p.add_argument('--residual',type=float,default=2.4e-5)
    a=p.parse_args();run(a.folder,a.seed,a.residual)
