"""Run the unmodified lit.py CLI with a shared rate limiter."""
import budget
import runpy, sys
batch=int(sys.argv[1])
cli=runpy.run_path('../tools/lit.py')['main']
batches=[
[('abs',s) for s in ['0704.0208','0907.2204','0907.2203']]+[('arxiv','all:"fusion categories" AND au:Hong AND (au:Hagge OR au:Rowell)')],
[('abs',s) for s in ['1107.2697','0901.1333','1712.07395','2401.02368','1701.05182','1407.4829']],
[('arxiv',s) for s in ['all:"Hamiltonian simulation" AND (all:"exact" OR all:"perfect") AND (all:"gadgets" OR all:"low-energy subspace")','all:"circuit-to-Hamiltonian" AND (all:"topological" OR all:"two-local" OR all:"2-local")','(all:"string-net" OR all:"topological code") AND (all:"gadget" OR all:"history state" OR all:"two-local" OR all:"two-body")','(all:"E6" OR all:"half E6" OR all:"near-group") AND (all:"string-net" OR all:"Levin-Wen" OR all:"two-body Hamiltonian")']],
[('cites',s) for s in ['2401.02368','1712.07395','0901.1333']],
[('cites','1701.05182'),('arxiv','all:"Hamiltonian" AND (all:"exact gadgets" OR all:"perfect simulation" OR all:"nonperturbative gadgets" OR all:"non-perturbative gadgets")')],
[('arxiv',s) for s in ['all:"spectral gap" AND (all:"history states" OR all:"circuit-to-Hamiltonian" OR all:"history state")','all:"Hamiltonian" AND (all:"frustration-free" OR all:"frustration free") AND (all:"locality reduction" OR all:"locality-reduction" OR all:"locality reducing")','(all:"two-body" OR all:"two-local" OR all:"2-local") AND (all:"topological order" OR all:"topological codes" OR all:"string-nets") AND (all:"exact" OR all:"gap")']],
]
for act,q in batches[batch]:
    sys.argv=['../tools/lit.py',act,q,'--max','100']
    print('LOOKUP',act,q,flush=True)
    try: cli()
    except SystemExit as e: print('EXIT',e.code)
    except Exception as e: print('ERROR',str(e))
    sys.stdout.flush()
