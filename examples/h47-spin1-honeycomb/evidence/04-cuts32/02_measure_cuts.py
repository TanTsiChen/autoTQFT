from cut_tools_v2 import *
from autotqft.lattice import interpret
from autotqft.numerical.basis import ProductBasis
from autotqft.numerical import vectors

start=time.monotonic()
audit=read('input_state_audit.json');assert audit['exact_match_retained_instance']
cuts=read('cut_definitions.json')['cuts'];basis=ProductBasis.from_model(interpret(json.loads(Path('instance_44.json').read_text())))
# Independent physical-coordinate/partial-trace qualification, not a spectrum.
rng=np.random.default_rng(20261104);ind2=digits(32,2);W2=np.linalg.qr(rng.normal(size=(len(ind2),2))+1j*rng.normal(size=(len(ind2),2)))[0]
c=np.array([np.sqrt(.37),np.sqrt(.63)*np.exp(.731j)]);tests=[]
for r in cuts:
 Fs=[coefficient_block(W2,ind2,np.arange(len(ind2)),np.ones(len(ind2)),r['region'],2,q) for q in range(3)]
 T=sum((tensor(F) for F in Fs),np.zeros((2,2,2,2),complex))
 native=vectors.schmidt_blocks(W2,basis,region=r['region'],indices=ind2);ref=sum((tensor(F) for F in native),np.zeros_like(T))
 ent=vectors.entropy((W2 @ c)[:,None],basis,region=r['region'],indices=ind2)['states'][0]
 error=float(np.max(abs(T-ref)));s2=-np.log(contract(T,c).real)
 assert error<1e-12 and abs(s2-ent['renyi2_nats'])<1e-12
 tests.append(dict(cut=r['label'],tensor_vs_public_blocks_error=error,S2_streamed=s2,S2_public=ent['renyi2_nats'],norm=sum(np.vdot(F[:,:,0],F[:,:,0]).real for F in Fs)))
 print('QUALIFIED',r['label'],error,flush=True)
dump('cut_method_qualification.json',dict(scope='Same 32-site full ordinary C3 factors; random complex two-column N=2 physical arrays used only to qualify arbitrary site mapping and contraction. No spectral inheritance from N=2.',tests=tests,public_API='vectors.schmidt_blocks and vectors.entropy',method='Exact charge-block coefficient expansion from sorted product indices; preserves all n=2 local occupations. Left-cut quartic tensor evaluated on smaller Gram side, with index order preserved.',precision='complex128 throughout',elapsed_seconds=time.monotonic()-start))
del Fs,native,W2
primary=read(OLD/'ed44/N8_gd3/k00.json');independent=read(OLD/'ed44/N8_independent_gd32_4/k00.json')
W=np.ascontiguousarray(np.load(OLD/primary['reduced_columns'],mmap_mode='r')[:,:2]);ind=np.load(OLD/primary['physical_indices'],mmap_mode='r')
with np.load(OLD/primary['coordinate_map']) as a:columns=a['columns'];amplitudes=a['amplitudes']
assert W.shape==(3108324,2) and len(ind)==49721892
G=W.conj().T @ W
Wi=np.ascontiguousarray(np.load(OLD/independent['reduced_columns'],mmap_mode='r')[:,:2]);Gi=Wi.conj().T @ Wi;K=W.conj().T @ Wi
phase=np.diag(K)/abs(np.diag(K));Wi*=phase.conj()[None,:];K_aligned=W.conj().T @ Wi
ray_difference=np.linalg.norm(Wi-W,axis=0)
span_difference=np.linalg.norm(Wi-W @ np.linalg.solve(G,K_aligned))
assert max(ray_difference)<1e-6 and span_difference<1e-6
# A uniform empirical continuity bound for ALL rays and spatial cuts follows
# from the norm of the phase-aligned basis difference; this is a comparison
# of the two retained searches, not a rigorous true-eigenstate error certificate.
basis_difference_opnorm=float(np.linalg.svd((Wi-W).conj().T @ (Wi-W),compute_uv=False)[0]**.5)
dump('retained_pair_recheck.json',dict(primary=primary,independent=independent,primary_gram=G,independent_gram=Gi,raw_cross_overlap=K,independent_phase_alignment=phase,phase_aligned_cross_overlap=K_aligned,phase_aligned_ray_difference=ray_difference,subspace_direct_difference=span_difference,basis_difference_opnorm=basis_difference_opnorm,purity_continuity_bound_between_normalized_aligned_rays=4*basis_difference_opnorm,scope='Reads original reduced arrays only. Original deterministic momentum-coordinate compatibility is inherited from the byte-checked independent comparison. Direct reduced-vector differences independently confirm alignment. Spectral indices retain original numerical, not rigorous, qualification.'))
print('STATES_READY',ray_difference,span_difference,flush=True)

for r in cuts+[{**next(r for r in cuts if r['label']=='diagonal16'),'label':'diagonal16_independent','original_label':'diagonal16'}]:
 label=r['label'];curW=Wi if 'independent' in label else W;T=np.zeros((2,2,2,2),complex);Gram=np.zeros((2,2),complex);blocks=[];cut_start=time.monotonic();totpairs=0
 for q in range(9):
  t=time.monotonic();F=coefficient_block(curW,ind,columns,amplitudes,r['region'],8,q);totpairs+=F.shape[0]*F.shape[1]
  Z=tensor(F);gg=F.reshape(-1,2).conj().T @ F.reshape(-1,2);T+=Z;Gram+=gg
  direct=direct_purity(F,c);check=abs(direct-contract(Z,c))
  rec=dict(q_region=q,q_complement=8-q,shape=F.shape,gram=gg,left_cut_tensor=Z,direct_coherent_purity=direct,direct_tensor_error=check,seconds=time.monotonic()-t)
  if label=='strip16':
   saved=np.load(OLD/f'cut44_k00_prefix16/charge{q}.npy',mmap_mode='r');rec['old_coefficient_max_error']=float(np.max(abs(saved-F)));assert rec['old_coefficient_max_error']<1e-14;del saved
  assert check<1e-12
  blocks.append(rec);print('BLOCK',label,q,F.shape,rec['seconds'],check,flush=True);del F,Z;gc.collect()
 assert totpairs==49721892 and np.linalg.norm(Gram-np.eye(2))<1e-10
 result=dict(label=label,cut=r,primary_state_source=str(OLD/primary['reduced_columns']),independent_source=str(OLD/independent['reduced_columns']) if 'independent' in label else None,selected_columns=[0,1],state_precision='complex128; complete fixed-N8 coefficient support, untruncated',gram=Gram,gram_defect=np.linalg.norm(Gram-np.eye(2)),coefficient_pairs_covered=totpairs,left_cut_tensor=T,block_records=blocks,elapsed_seconds=time.monotonic()-cut_start,scope='Independently evaluated physical spatial cut in the inherited numerically qualified two-level window. No mixed-state entropy is identified with pure-state bipartite entanglement.')
 if label=='strip16':
  old=read(OLD/'N8_physical_cut_interference.json');result['old_tensor_max_error']=float(np.max(abs(T-np.array(old['left_cut_tensor']))));assert result['old_tensor_max_error']<1e-12
 dump(f'measured_{label}.json',result);print('CUT_DONE',label,result['elapsed_seconds'],flush=True)
print('ALL_CUTS_DONE',time.monotonic()-start,flush=True)
