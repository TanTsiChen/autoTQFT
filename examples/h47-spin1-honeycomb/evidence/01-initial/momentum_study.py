from honeycomb_tools import *
from itertools import product

def scan(L,charges,folder,count=4):
    d=definition(L=L);M=2*np.prod(L);model=interpret(d);H=Hamiltonian(model);dump(f'{folder}/instance.json',d)
    table=[];all_min={};rng=np.random.default_rng(81005)
    for N in charges:
      ts=time.time();space=H.translations([0,1],charges=[[0,1,2]]*int(M),target=[N]);A,rows=H.sector([[0,1,2]]*int(M),[N]);dims=0;energies=[];guards=[];blocks=[]
      for k in product(range(L[0]),range(L[1])):
        t=time.time();op,c=space.sector(k);dim=op.shape[0];dims+=dim
        if not dim:continue
        prefix=f'{folder}/N{N:02d}_k{k[0]}{k[1]}'
        if dim<=256:
          mat=op @ np.eye(dim,dtype=op.dtype);E,W=eigh(mat);diag={'method':'complete dense symmetry block','residual_max':float(np.linalg.norm(op @ W-W*E,axis=0).max()),'gram_error':float(np.linalg.norm(W.conj().T @ W-np.eye(dim)))};complete=True
        else:
          def obs(rec):
            it=rec.get('iteration',rec.get('iterations',0))
            if it and it%100==0:print('ITER',N,k,rec,flush=True)
          E,W,diag=ed.solve(op,count,method='gd',observer=obs);complete=False
        # All retained physical columns, original charge row ordering.
        physical=c.expand(W);vectors.save(prefix+'_states.npz',physical,H.basis,indices=c.indices)
        if N==charges[0]:
          z=rng.normal(size=dim)+1j*rng.normal(size=dim);z/=np.linalg.norm(z)
          err=float(np.linalg.norm(A @ c.expand(z)-c.expand(op @ z)));assert err<1e-10
        else:err=None
        rec={'N':N,'momentum':k,'dimension':dim,'energies':E,'diagnostic':diag,'complete_block':complete,'intertwiner_error':err,'seconds':time.time()-t,'state_file':prefix+'_states.npz','state_columns':'in increasing recorded energy; positive translations exp(+2pi i k/L)'}
        dump(prefix+'.json',rec);blocks.append(rec);energies.extend(E.tolist())
        if not complete:guards.append(float(E[-1]) if len(E) else -np.inf)
        print('BLOCK',L,N,k,dim,E[:6],time.time()-t,flush=True)
      assert dims==len(rows)
      all_min[N]=min(energies);guard=min(guards) if guards else np.inf
      rec={'N':N,'physical_dimension':len(rows),'sum_block_dimensions':dims,'groups':inspect_groups(energies,guard=guard),'guard':None if np.isinf(guard) else guard,'blocks':blocks,'seconds':time.time()-ts}
      dump(f'{folder}/N{N:02d}_coverage.json',rec);table.append(rec)
    dump(f'{folder}/scan_summary.json',{'L':L,'minima':all_min,'charges':list(charges),'sectors':table})
    return all_min
