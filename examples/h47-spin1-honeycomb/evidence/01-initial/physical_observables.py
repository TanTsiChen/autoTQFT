from honeycomb_tools import *

def measure(d,W,rows,identity):
    edges,dens,T,p=literal(d);M=len(T);q=W.shape[1];occ=digits(rows,M);st=3**np.arange(M-1,-1,-1,dtype=np.int64);gram=W.conj().T @ W
    def diag(vals):return W.conj().T @ (np.asarray(vals)[:,None]*W)
    def transfer(i,j,power=1): # destination i, source j
      if i==j:return diag((occ[:,i]>0) if power==1 else (occ[:,i]==2))
      src=np.where((occ[:,j]>=power)&(occ[:,i]<=2-power))[0];dst=np.searchsorted(rows,rows[src]+power*(st[i]-st[j]));return W[dst].conj().T @ W[src]
    def defect(X):return float(np.linalg.norm(X-np.trace(X)*np.eye(q)/q,2))
    nm=[diag(occ[:,i]) for i in range(M)];dm=[diag(occ[:,i]==2) for i in range(M)]
    means=np.array([np.trace(x).real/q for x in nm]);double=np.array([np.trace(x).real/q for x in dm]);probs=np.sum(abs(W)**2,axis=1)/q
    cov=(occ.T*probs) @ occ-np.outer(means,means)
    rho=np.empty((M,M),complex);pair=np.empty((M,M),complex);bond=[];energy=p['p4']*sum(nm)+p['p5']*sum(dm)
    for i in range(M):
      for j in range(M):rho[i,j]=np.trace(transfer(i,j))/q;pair[i,j]=np.trace(transfer(i,j,2))/q
    for i,j,c,kind,lift in edges:
      X=transfer(j,i);kin=c*X+np.conj(c)*X.conj().T;current=-1j*(c*X-np.conj(c)*X.conj().T);energy+=kin
      bond.append({'source':i,'destination':j,'coefficient':c,'kind':kind,'lift':lift,'Bd_destination_B_source':X,'kinetic':kin,'current_into_destination':current,'kinetic_scalar_defect':defect(kin),'current_scalar_defect':defect(current)})
    for i,j in dens:energy+=p['p6']*diag(occ[:,i]*occ[:,j])
    div=np.zeros((M,q,q),complex)
    for r in bond:div[r['destination']]+=r['current_into_destination'];div[r['source']]-=r['current_into_destination']
    cont=max(float(np.linalg.norm(div[i]-1j*(energy @ nm[i]-nm[i] @ energy))) for i in range(M))
    out={'identity':identity,'q':q,'N':int(occ[0].sum()),'M':M,'gram_error':float(np.linalg.norm(gram-np.eye(q))),'n_matrices':nm,'D_matrices':dm,'mean_n':means,'mean_D':double,'total_D':sum(double),'mean_Sz2':float(np.mean(1-means+2*double)),'density_scalar_defect':max(map(defect,nm)),'D_scalar_defect':max(map(defect,dm)),'max_bond_scalar_defect':max(x['kinetic_scalar_defect'] for x in bond),'max_current_scalar_defect':max(x['current_scalar_defect'] for x in bond),'rho_B':rho,'rho_pair':pair,'rho_B_eigenvalues':np.linalg.eigvalsh(rho),'rho_pair_eigenvalues':np.linalg.eigvalsh(pair),'connected_density':cov,'connected_density_eigenvalues':np.linalg.eigvalsh(cov),'energy_matrix':energy,'energy_contraction_trace':np.trace(energy).real/q,'bond_matrices':bond,'rho_trace_error':float(abs(np.trace(rho)-(occ[0].sum()-sum(double)))),'pair_trace_error':float(abs(np.trace(pair)-sum(double))),'coherent_continuity_error':cont,'conventions':'rho_B[i,j]=<Bd_i B_j>, transverse <S+_i S-_j>=2rho_B; quadrupolar=4rho_pair; scalar defect spectral norm. Current into j=2 Im(J<Bd_j B_i>).'}
    return out

def window(folder,N,count):
    records0=[json.loads(p.read_text()) for p in sorted(Path(folder).glob(f'N{N:02d}_k[0-9][0-9].json'))]
    levels=sorted((e,j,r['state_file'],r['momentum']) for r in records0 for j,e in enumerate(r['energies']))[:count]
    cols=[];ids=[]
    for e,j,path,k in levels:
      v,b,rows=vectors.load(path);cols.append(v[:,j]);ids.append({'source':path,'column':j,'energy_h0':e,'momentum':k})
    return np.column_stack(cols),rows,ids
