# DMRG Convergence Stage

For every candidate and restart, record objective energy after each completed
sweep, completed sweep count, final absolute objective-energy change,
configured tolerance, truncation diagnostics, bond dimensions, and termination
reason. A candidate passes the operational gate only after at least the
declared minimum completed sweeps and a final energy change no greater than the
declared tolerance.

Normal return or maximum-sweep termination is insufficient. This gate is
evidence of stability at finite settings, not proof of an exact eigenstate,
global optimum, or spectral completeness. Nonconvergence and resource stops
remain nonterminal.
