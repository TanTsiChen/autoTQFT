from honeycomb_tools import *
from scipy.linalg import null_space

def arr(x):
    if isinstance(x,dict) and set(x)=={'real','imag'}:return complex(x['real'],x['imag'])
    if isinstance(x,list):return np.array([arr(z) for z in x])
    return x

results=[]
for path in sorted(Path('entropy32_43').glob('torus*.json')):
    r=json.loads(path.read_text())
    if not r.get('measured',True):continue
    ex=r['purity_extrema'];poly=ex['polynomial'];a=poly['constant'];b=arr(poly['linear_half']);A=arr(poly['quadratic']);coords=arr(r['native_search']['coordinates']);checks=[]
    for i in r['distinct_candidate_indices']:
      c=coords[:,i];v=np.array([2*(c[0].conjugate()*c[1]).real,2*(c[0].conjugate()*c[1]).imag,abs(c[0])**2-abs(c[1])**2]);v/=np.linalg.norm(v);p=a+2*b @ v+v @ A @ v;u=A @ v+b;mu=v @ u;Q=null_space(v[None,:]);grad=-2*Q.T @ u/p;hess=-2*Q.T @ (A-mu*np.eye(3)) @ Q/p+4*np.outer(Q.T @ u,Q.T @ u)/p**2;vals=np.linalg.eigvalsh(hess)
      checks.append({'candidate_index':i,'S2':-np.log(p),'Bloch_tangent_gradient_norm':np.linalg.norm(grad),'tangent_S2_curvatures':vals,'isolated_local_minimum_numerically':bool(min(vals)>0),'warning':'Two physical tangent directions; global ray phase removed. Positive local curvature is not equal-entropy, orthogonality or topological evidence.'})
    direct=r['extrema_direct_Schmidt']['states'];results.append({'source':str(path),'candidates':checks,'global_extrema_Schmidt_errors':[abs(direct[j]['renyi2_nats']-ex[k]['S2']) for j,k in enumerate(['max_purity','min_purity'])]})
dump('entropy_local_curvature.json',results)
files=['14_entropy_local_curvature.py','entropy_local_curvature.json','evidence_bindings_final.json'];dump('evidence_binding_supplement.json',{p:{'sha256':hashlib.sha256(Path(p).read_bytes()).hexdigest(),'bytes':Path(p).stat().st_size} for p in files})
print('CURVATURE_MIN',min(min(c['tangent_S2_curvatures']) for r in results for c in r['candidates']),'GRAD_MAX',max(c['Bloch_tangent_gradient_norm'] for r in results for c in r['candidates']),'SCHMIDT_MAX',max(max(r['global_extrema_Schmidt_errors']) for r in results),flush=True)
