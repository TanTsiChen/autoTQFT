from honeycomb_tools import *
import scipy,sys,platform
from autotqft.lattice.physical_conditions import resolve_charges
start=time.time();rng=np.random.default_rng(230501)
bind={}
for name in ['question.json','model.json','physical_conditions.json','matching-blind-history.json']:
    b=(INPUT/name).read_bytes();p=Path('source_originals')/name;p.parent.mkdir(exist_ok=True);p.open('xb').write(b);bind[name]={'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
for path in [Path(__file__),Path('honeycomb_tools.py')]:bind[str(path)]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
import autotqft.numerical.hamiltonian as hm,autotqft.numerical.ed as em
for mod in [hm,em]:
    p=Path(mod.__file__);bind[mod.__name__]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'original':str(p)}
dump('source_binding.json',{'bindings':bind,'versions':{'python':sys.version,'numpy':np.__version__,'scipy':scipy.__version__},'threads':{k:os.environ.get(k) for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMBA_NUM_THREADS']},'physical_conditions':json.loads((INPUT/'physical_conditions.json').read_text())})
B=np.array(SOURCE['local_spaces']['h0']['operators']['o3']['matrix'],complex);n=np.diag([0,1,2]);D=np.diag([0,0,1]);Sz=n-np.eye(3);Sx=(B+B.T.conj())/np.sqrt(2);Sy=(B.T.conj()-B)/(1j*np.sqrt(2))
audit={'BdB':np.linalg.norm(B.T.conj() @ B-n+D),'commutator':np.linalg.norm(B @ B.T.conj()-B.T.conj() @ B-np.eye(3)+n),'B3':np.linalg.norm(np.linalg.matrix_power(B,3))}
J=.37+.23j
# kron order: destination then source
lhs=J*np.kron(B.T.conj(),B)+np.conj(J)*np.kron(B,B.T.conj())
rhs=J.real*(np.kron(Sx,Sx)+np.kron(Sy,Sy))+J.imag*(np.kron(Sx,Sy)-np.kron(Sy,Sx))
audit['spin_bilinear_error']=np.linalg.norm(lhs-rhs)
audit['positive_cell_area']=float(np.linalg.det(np.array([[np.sqrt(3)/2,-np.sqrt(3)/2],[1.5,1.5]])))
audit['triangle_products']={'A':-np.exp(3j*np.pi*.4),'B':-np.exp(-3j*np.pi*.4)}
audit['action_checks']=[]
for per in [(True,True),(True,False)]:
    d=definition(periodic=per,h={'rational':[23,10]},U={'rational':[7,10]},V={'rational':[-1,5]});model=interpret(d);H=Hamiltonian(model)
    assert resolve_charges(model,{'charges':[]}) is None
    for N in [2,4,6]:
        a,rows=H.sector([[0,1,2]]*8,[N]);A,r=dense_literal(d,N);assert np.array_equal(rows,r)
        z=rng.normal(size=(len(rows),3))+1j*rng.normal(size=(len(rows),3));z/=np.linalg.norm(z,axis=0)
        err=np.linalg.norm(a @ z-A @ z);assert err<1e-11
        col=1;ket=tuple(digits(rows[col:col+1],8)[0]);exact=model.column(ket);ev=np.zeros(len(rows),complex)
        for state,val in exact.items():ev[np.searchsorted(rows,sum(int(s)*3**(7-i) for i,s in enumerate(state)))]=complex(val.evalf())
        exacterr=np.linalg.norm(ev-A[:,col]);assert exacterr<1e-11
        audit['action_checks'].append({'periodic':per,'N':N,'dimension':len(rows),'native_literal_error':err,'interpreter_column_error':exacterr,'construction':H.construction})
    edges,dens,T,p=literal(d)
    audit.setdefault('occurrences',[]).append({'periodic':per,'forward_hops':len(edges),'density_occurrences':len(dens),'unique_unordered_pairs':len(set(tuple(sorted((i,j))) for i,j,*_ in edges))})
# Antiunitary C K at h=0: periodic E_(2M-N)=E_N+(U+6V)(M-N).
d=definition(U={'rational':[7,10]},V={'rational':[-1,5]});A,rows=dense_literal(d,3);C,rs=dense_literal(d,13)
scalar=(.7-1.2)*(8-3);audit['antiunitary_matrix_error']=np.linalg.norm(C[::-1,::-1]-A.conj()-scalar*np.eye(len(A)));assert audit['antiunitary_matrix_error']<1e-11
# Coefficient conjugation and N1 historical compatibility, without repeating completed solves.
hist=[]
for L in [(2,2),(3,2),(3,3)]:
    file=INPUT/f'history/weighted-honeycomb/numerical/onebody_{L[0]}x{L[1]}.json';old=json.loads(file.read_text());cur=definition(L=L)
    historical=old['instance'];a,rs=dense_literal(cur,1);b,rb=dense_literal(historical,1)
    assert np.max(abs(a-b))<1e-12
    # Their onebody record uses h=0. Preserve owner and all eigenvalues; no arrays read.
    h_old=number(historical['instance']['parameters']['p4']);vals=np.asarray(old['energies'])-h_old
    hist.append({'L':L,'source':str(file),'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'action_error':float(np.max(abs(a-b))),'energies_h0':vals,'original_owner':'line05-spin1-honeycomb-0001','scope':'N1 only; no vectors reused; N0 analytic 0'})
    if L==(2,2):n1=vals
    elif L==(3,3):seedvals=vals
    flipped=definition(L=L,phi_pi={'rational':[-2,5]});af,_=dense_literal(flipped,1);audit.setdefault('phi_conjugation',[]).append(float(np.linalg.norm(af-a.conj())))
dump('validation.json',audit);dump('compatible_N1_records.json',hist)
# Full small reference, with all spectral values in each direct sector. Upper charges by checked antiunitary symmetry.
d=definition();model=interpret(d);H=Hamiltonian(model);dump('torus22/instance.json',d)
low=[0.,float(min(n1))];s=[{'N':0,'energies':[0.],'method':'analytic vacuum'},{'N':1,'energies':n1,'method':'compatible completed N1 record'}]
for N in range(2,9):
    t=time.time();A,rows=dense_literal(d,N);E,W=eigh(A,driver='evd');res=np.linalg.norm(A @ W-W*E,axis=0)
    vectors.save(f'torus22/N{N:02d}_states.npz',W,H.basis,indices=rows)
    rec={'N':N,'dimension':len(E),'energies':E,'residual_max':max(res),'gram_error':np.linalg.norm(W.conj().T @ W-np.eye(len(E))),'groups':inspect_groups(E),'seconds':time.time()-t,'state_file':f'torus22/N{N:02d}_states.npz'}
    dump(f'torus22/N{N:02d}.json',rec);s.append(rec);low.append(E[0]);print('complete22',N,len(E),E[:10],time.time()-t,flush=True)
f=reflect_energies(low,8,0);at=f+2.3*np.arange(17);g=int(np.argmin(at));dump('torus22/summary.json',{'sectors':s,'all_f':f,'envelope':field_envelope(f),'h':2.3,'selected_N':g,'energies_at_h':at,'charge_gap':min(np.delete(at,g))-at[g],'runtime_seconds':time.time()-start})
print('SUMMARY22',g,at[g],min(np.delete(at,g))-at[g],flush=True)
