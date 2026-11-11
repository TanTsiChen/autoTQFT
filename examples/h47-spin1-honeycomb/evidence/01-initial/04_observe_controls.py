from physical_observables import *
start=time.time();out=[]
for folder,N,q in [('torus22',2,3),('torus32',3,2)]:
    d=json.loads(Path(folder+'/instance.json').read_text())
    if folder=='torus22':
      W,b,rows=vectors.load('torus22/N02_states.npz');W=W[:,:q];ids={'source':'torus22/N02_states.npz','columns':[0,1,2]}
    else:W,rows,ids=window(folder,N,q)
    for count in [1,q]:
      rec=measure(d,W[:,:count],rows,{'folder':folder,'N':N,'columns':ids,'retained_count':count})
      path=f'observations/{folder}_N{N:02d}_q{count}.json';dump(path,rec);out.append({'path':path,**{k:rec[k] for k in ['q','N','M','total_D','density_scalar_defect','D_scalar_defect','max_bond_scalar_defect','max_current_scalar_defect','rho_B_eigenvalues','rho_pair_eigenvalues','coherent_continuity_error','energy_contraction_trace']}})
    print('MEASURE',folder,N,flush=True)
# Chosen independent probes: attractive single-ion below lambda; remove t3 compensation; open y boundary.
for label,kw in [('Uminus3',{'U':-3}),('t3zero',{'t3':0}),('cylinder22',{'periodic':(True,False)})]:
    d=definition(**kw);model=interpret(d);H=Hamiltonian(model);folder='controls/'+label;dump(folder+'/instance.json',d);f=[0.];spec=[]
    for N in range(1,9):
      A,rows=dense_literal(d,N)
      if N==1 and label=='Uminus3':
        # Identical N1: use the already owned compatible spectrum, not replay.
        E=np.array(json.loads(Path('compatible_N1_records.json').read_text())[0]['energies_h0']);W=None;res=None
      else:
        E,W=eigh(A,driver='evd');res=float(np.linalg.norm(A @ W-W*E,axis=0).max());vectors.save(f'{folder}/N{N:02d}_states.npz',W,H.basis,indices=rows)
      f.append(E[0]);rec={'N':N,'energies':E,'dimension':len(E),'groups':inspect_groups(E),'residual_max':res,'state_file':None if W is None else f'{folder}/N{N:02d}_states.npz'};dump(f'{folder}/N{N:02d}.json',rec);spec.append(rec)
    U=number(d['instance']['parameters']['p5']);V=number(d['instance']['parameters']['p6']);allf=reflect_energies(f,8,U,V);at=allf+2.3*np.arange(17);g=int(np.argmin(at));ng=min(g,16-g)
    q=spec[ng-1]['groups'][0]['multiplicity'] if ng else 1
    if ng:
      W,b,rows=vectors.load(f'{folder}/N{ng:02d}_states.npz');W=W[:,:q]
      if g>8:W=W[::-1].conj();rows=3**8-1-rows[::-1]
      ob=measure(d,W,rows,{'original_file':f'{folder}/N{ng:02d}_states.npz','selected_N':g,'reflected':g>8,'columns':list(range(q))});dump(folder+'/ground_observations.json',ob)
    else:ob=None
    info={'label':label,'all_f':allf,'h':2.3,'energies_at_h':at,'selected_N':g,'ground_multiplicity':q,'charge_gap':min(np.delete(at,g))-at[g],'envelope':field_envelope(allf),'pair_binding':f[2]-2*f[1],'neutral_groups':[] if ng==0 else spec[ng-1]['groups'],'observation_summary':None if ob is None else {k:ob[k] for k in ['total_D','rho_B_eigenvalues','rho_pair_eigenvalues','energy_contraction_trace','density_scalar_defect','max_bond_scalar_defect']}}
    dump(folder+'/summary.json',info);out.append(info);print('CONTROL',label,g,at[g],info['charge_gap'],info['pair_binding'],flush=True)
dump('observations/checkpoint_summary.json',{'observations':out,'seconds':time.time()-start})
