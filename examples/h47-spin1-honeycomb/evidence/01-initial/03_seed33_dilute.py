from momentum_study_v2 import *
a=scan((3,3),list(range(2,7)),'seed33_dilute',count=4)
hist=json.loads(Path('compatible_N1_records.json').read_text());one=[x for x in hist if x['L']==[3,3]][0]['energies_h0'];lam=min(one);delta=min(e for e in one if e>lam+1e-8)-lam
f={0:0.,1:lam,**a};energies={n:v+2.3*n for n,v in f.items()};best=min(energies.values())
# Spin-specific lambda bound and exact antiunitary reflection.
bounds=[lam*min(n,36-n)+2.3*n for n in range(37)]
for n,v in f.items():bounds[n]=v+2.3*n;bounds[36-n]=v+2.3*(36-n)
dump('seed33_dilute/field_summary.json',{'known_f':f,'h':2.3,'known_E':energies,'best_known_N':min(energies,key=energies.get),'best_known_E':best,'lower_bounds':bounds,'unresolved_competitors':[n for n in range(37) if n not in f and 36-n not in f and bounds[n]<=best+1e-8],'lambda':lam,'coefficient_mode_gap':delta,'exact_N2_sufficient_field_interval':[ -lam-delta/9,-lam]})
print('SEED33',energies,'unresolved',[n for n in range(37) if n not in f and 36-n not in f and bounds[n]<=best+1e-8],flush=True)
