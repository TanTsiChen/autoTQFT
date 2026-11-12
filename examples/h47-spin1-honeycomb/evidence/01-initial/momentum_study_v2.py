from honeycomb_tools import *
from itertools import product

def scan(L,charges,folder,count=4):
    d=definition(L=L);M=int(2*np.prod(L));model=interpret(d);H=Hamiltonian(model)
    ip=Path(f'{folder}/instance.json')
    if ip.exists():assert json.loads(ip.read_text())==d
    else:dump(ip,d)
    table=[];all_min={};rng=np.random.default_rng(81005)
    for N in charges:
      ts=time.time();space=H.translations([0,1],charges=[[0,1,2]]*M,target=[N]);A,rows=H.sector([[0,1,2]]*M,[N]);dims=0;energies=[];guards=[];blocks=[]
      for k in product(range(L[0]),range(L[1])):
        t=time.time();op,c=space.sector(k);dim=op.shape[0];dims+=dim
        if not dim:continue
        prefix=f'{folder}/N{N:02d}_k{k[0]}{k[1]}'
        record_path=Path(prefix+'.json');state_path=Path(prefix+'_states.npz')
        if record_path.exists():
          rec=json.loads(record_path.read_text());E=np.array(rec['energies']);complete=rec['complete_block'];blocks.append(rec);energies.extend(E.tolist())
          if not complete:guards.append(float(E[-1]) if len(E) else -np.inf)
          print('REUSE',prefix,flush=True);continue
        if state_path.exists():
          physical,basis,savedrows=vectors.load(state_path);assert np.array_equal(savedrows,c.indices)
          W=c.compress(physical);applied=op @ W;E=np.real(np.sum(W.conj()*applied,axis=0));complete=W.shape[1]==dim
          diag={'method':'recover existing completed dense columns, no solve replay','original_job':'rd138b78684159b24543b422ab0fe7df6382e9c9962ee5caf538d610be92bbe1','residual_max':float(np.linalg.norm(applied-W*E,axis=0).max()),'gram_error':float(np.linalg.norm(W.conj().T @ W-np.eye(len(E))))}
        elif dim<=256:
          mat=op @ np.eye(dim,dtype=op.dtype);E,W=eigh(mat);diag={'method':'complete dense symmetry block','residual_max':float(np.linalg.norm(op @ W-W*E,axis=0).max()),'gram_error':float(np.linalg.norm(W.conj().T @ W-np.eye(dim)))};complete=True
          physical=c.expand(W);vectors.save(state_path,physical,H.basis,indices=c.indices)
        else:
          def obs(rec):
            it=rec.get('iteration',rec.get('iterations',0))
            if it and it%100==0:print('ITER',N,k,rec,flush=True)
          E,W,diag=ed.solve(op,count,method='gd',observer=obs);complete=False
          physical=c.expand(W);vectors.save(state_path,physical,H.basis,indices=c.indices)
        if N==charges[0]:
          z=rng.normal(size=(dim,1))+1j*rng.normal(size=(dim,1));z/=np.linalg.norm(z)
          err=float(np.linalg.norm(A @ c.expand(z)-c.expand(op @ z)));assert err<1e-10
        else:err=None
        rec={'N':N,'momentum':k,'dimension':dim,'energies':E,'diagnostic':diag,'complete_block':complete,'intertwiner_error':err,'seconds':time.time()-t,'state_file':str(state_path),'state_columns':'in increasing recorded energy; positive translations exp(+2pi i k/L)'}
        dump(record_path,rec);blocks.append(rec);energies.extend(E.tolist())
        if not complete:guards.append(float(E[-1]) if len(E) else -np.inf)
        print('BLOCK',L,N,k,dim,E[:6],time.time()-t,flush=True)
      assert dims==len(rows)
      all_min[N]=min(energies);guard=min(guards) if guards else np.inf
      rec={'N':N,'physical_dimension':len(rows),'sum_block_dimensions':dims,'groups':inspect_groups(energies,guard=guard),'guard':None if np.isinf(guard) else guard,'blocks':blocks,'seconds':time.time()-ts}
      cp=Path(f'{folder}/N{N:02d}_coverage.json')
      if not cp.exists():dump(cp,rec)
      table.append(rec)
    dump(f'{folder}/scan_summary.json',{'L':L,'minima':all_min,'charges':list(charges),'sectors':table})
    return all_min
