from fast_momentum_study import *
# The 4x3 shape tests whether differing finite density, not stable rank, accounts
# for the 3x2 versus 3x3 low windows. No filling is imposed; further charges will
# be chosen from these energies and the distant-charge bound.
p=INPUT/'history/weighted-honeycomb/numerical/onebody_4x3.json';r=json.loads(p.read_text());old=r['instance'];H=Hamiltonian(interpret(old));A,rows=H.sector([[0,1,2]]*24,[1]);B,rr=dense_literal(definition(L=(4,3)),1);assert np.array_equal(rows,rr);h0=number(old['instance']['parameters']['p4']);err=np.linalg.norm(A @ np.eye(24)-h0*np.eye(24)-B);assert err<1e-11
dump('compatible_N1_43.json',{'source':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'original_owner':'line05-spin1-honeycomb-0001','energies_h0':np.array(r['energies'])-h0,'native_action_error':err,'scope':'N1 energies only; no historical vectors or N>=2 values read'})
out=scan_fast((4,3),list(range(2,7)),'torus43',{n:4 for n in range(2,7)})
print('CHECKPOINT43',[(r['N'],r['groups'][0]['min']+2.3*r['N']) for r in out],flush=True)
