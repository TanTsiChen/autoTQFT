"""Check nonperturbative conversion and related Hamiltonian gadgets."""
import budget,runpy,sys
cli=runpy.run_path('../tools/lit.py')['main']
for cmd,s in [('arxiv','au:Biamonte AND (all:"conversion" OR all:"non-perturbative")'),
              ('arxiv','(all:"Hamiltonian gadgets" OR all:"Hamiltonian gadget") AND (all:"spectral gap" OR all:"ground space" OR all:"ground state")'),
              ('arxiv','(all:"two-local" OR all:"2-local") AND all:"simulator" AND (all:"constant strength" OR all:"exact simulation" OR all:"frustration-free")'),
              ('arxiv','all:"Hamiltonian" AND all:"frustration-free" AND (all:"history states" OR all:"history state")')]:
    print('LOOKUP',cmd,s,flush=True)
    sys.argv=['../tools/lit.py',cmd,s,'--max','60','--abstracts']
    try:cli()
    except SystemExit as e:print('EXIT',e.code)
    except Exception as e:print('ERROR',str(e))
    sys.stdout.flush()
