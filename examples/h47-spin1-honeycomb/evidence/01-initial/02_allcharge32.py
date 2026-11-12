from momentum_study import *
a=scan((3,2),list(range(2,13)),'torus32',count=4)
hist=json.loads(Path('compatible_N1_records.json').read_text());n1=[x for x in hist if x['L']==[3,2]][0]['energies_h0'];f=reflect_energies([0.,min(n1)]+[a[N] for N in range(2,13)],12,0)
e=f+2.3*np.arange(25);g=int(np.argmin(e));dump('torus32/field_summary.json',{'all_f':f,'envelope':field_envelope(f),'h':2.3,'energies_at_h':e,'selected_N':g,'charge_gap':min(np.delete(e,g))-e[g],'N1_source':hist[1]})
print('FINAL32',g,e[g],min(np.delete(e,g))-e[g],flush=True)
