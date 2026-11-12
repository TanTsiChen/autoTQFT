from honeycomb_tools import *
from equal_ladder_fast import action as fast_action
from itertools import product

def scan_fast(L,charges,folder,counts):
    d=definition(L=L);M=2*L[0]*L[1];H=Hamiltonian(interpret(d));ip=Path(folder+'/instance.json')
    if ip.exists():assert json.loads(ip.read_text())==d
    else:dump(ip,d)
    _,_,T,_=literal(d);assert not np.any((abs(T)>0)&(abs(T)<=1e-15)), 'No tiny coefficient omission allowed in production.'
    out=[]
    for N in charges:
      start=time.time();space=H.translations([0,1],charges=[[0,1,2]]*M,target=[N]);blocks=[];dims=0
      for k in product(range(L[0]),range(L[1])):
        native,c=space.sector(k);dim=native.shape[0];dims+=dim
        if not dim:continue
        prefix=f'{folder}/N{N:02d}_k{k[0]}{k[1]}';rp=Path(prefix+'.json')
        if rp.exists():blocks.append(json.loads(rp.read_text()));print('REUSE',prefix,flush=True);continue
        assert not Path(prefix+'_states.npz').exists(), 'Inspect retained unrecorded columns before recovery.'
        op=fast_action(d,c,N);t=time.time();count=counts[N]
        if dim<=256:
          E,W=eigh(op @ np.eye(dim,dtype=complex));diag={'method':'complete dense block from audited equal-ladder action','residual_max':float(np.linalg.norm(op @ W-W*E,axis=0).max()),'gram_error':np.linalg.norm(W.conj().T @ W-np.eye(dim))};complete=True
        else:
          def obs(r):
            it=r.get('iteration',0)
            if it and it%100==0:print('ITER',N,k,r,flush=True)
          E,W,diag=ed.solve(op,count,method='gd',observer=obs);complete=False
        V=c.expand(W);vectors.save(prefix+'_states.npz',V,H.basis,indices=c.indices)
        # Original native callback cross-check on lowest returned column in every block.
        native_res=float(np.linalg.norm(native @ W[:,0]-E[0]*W[:,0]));assert native_res<2e-8
        r={'N':N,'momentum':k,'dimension':dim,'energies':E,'diagnostic':diag,'complete_block':complete,'requested_count':count,'native_lowest_residual':native_res,'seconds':time.time()-t,'state_file':prefix+'_states.npz','action':'equal_ladder_fast.action with qualified TranslationSpace coordinates','state_columns':'in increasing energy; positive translations exp(+2pi i k/L)'};dump(rp,r);blocks.append(r);print('BLOCK',L,N,k,dim,E[:5],time.time()-t,flush=True)
      guards=[b['energies'][-1] for b in blocks if not b['complete_block']];energies=[e for b in blocks for e in b['energies']];guard=min(guards) if guards else np.inf
      assert dims==len(space.indices)
      r={'N':N,'physical_dimension':len(space.indices),'sum_block_dimensions':dims,'groups':inspect_groups(energies,guard),'guard':None if np.isinf(guard) else guard,'blocks':blocks,'seconds':time.time()-start};dump(f'{folder}/N{N:02d}_coverage.json',r);out.append(r);print('CHARGE',N,min(energies),min(energies)+2.3*N,'seconds',time.time()-start,flush=True)
    dump(f'{folder}/scan_N{min(charges):02d}_N{max(charges):02d}.json',out)
    return out
