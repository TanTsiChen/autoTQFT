# Candidate 01 — A23/A43: exact two-body Hamiltonian for doubled Fibonacci
Source: ../A/FLAGSHIP_A23.md (authoritative), ../A/FLAGSHIP_A21.md (sibling D(A4) version), thread note ../A/NOVELTY_A23.md.

CLAIM (the conjunction that must be new):
 F1 static, translation-invariant, finite-range Hamiltonian on a tensor product of sites of dimension ≤ 4;
 F2 every term acts on at most TWO sites (one- and two-site terms; positive groups may span more sites);
 F3 the full microscopic ground space on the torus is known exactly (frustration-free in grouped form): a position-controlled
    local unitary applied to (clock vacuum) ⊗ (clean ancillas) ⊗ (Levin–Wen Fibonacci string-net ground space);
 F4 a proved, system-size-independent spectral gap at fixed finite couplings (no perturbative/large-penalty limit);
 F5 the phase is identified as Z(Fib) ≅ Fib ⊠ Fib^rev (non-weakly-integral, global dimension 5φ²) via a uniformly gapped path.
MECHANISM: one Feynman–Kitaev-style clock particle per hexagon; triangle "reservation" sites give mutual exclusion of
 neighbouring clocks; clock transitions carry controlled one-site gates that implement F-moves (recoupling) and a digon/tadpole
 readout; tests are one-site projectors at clock positions; gap via hard-core-gas comparison of interacting clocks.

WHAT WOULD KILL IT: any earlier paper giving F1+F2+F3+F4 for ANY non-weakly-integral topological order (Fibonacci, SU(2)_k,
 Read–Rezayi, …), or for general string-nets with Fibonacci as an instance. Also partially kill: same for non-abelian
 weakly integral orders (D(G)) with a mechanism that transparently extends to string-nets (then report "incremental").
SEED PRECEDENTS: Ocko–Yoshida 1107.2697; König 0901.1333; Brell–Flammia–Bartlett–Doherty 1011.1942; Brell–Bartlett–Doherty
 1407.4829; Fell–Maier–Büchler–Lang 2609.39475; Büchler et al. 2511.04414; Fendley–Isakov–Troyer 1210.5527; Liu–Zhao 2609.28120;
 Bravyi–Vyalyi quant-ph/0308021; Marvian–Lidar 1410.5487; Darmawan–Bartlett 1403.2402, 1509.04719; Nagaj 1002.0420;
 Breuckmann–Terhal 1311.6101; Bausch–Cubitt–Ozols 1605.01718; Aharonov et al. quant-ph/0405098; Headley–Chancellor 2506.05323;
 Eck–Fendley 2408.04006; Kapit–Simon 1307.3485; Cruise–Seidel 2603.14722.

## Main-workflow addendum (2026-12-21 13:25, from NOV's downloaded texts and two lookups)
Closest recent line, which NARROWS the claim but does not kill it: exact zero-energy parent Hamiltonians with two-body (two-spin)
interactions for non-Abelian chiral lattice states, including the Z_k Read–Rezayi series (Z_3 contains Fibonacci):
 - Kapit–Simon 1307.3485: hard-core spin S = k/2 encodes the (k+1)-body on-site repulsion; two-spin exchange with Kapit–Mueller
   hopping (1006.xxxx, PRL 105, 215303) gives exact zero modes. For k = 3 the local dimension is 4.
 - Ji–Wang 2605.13978 (2026): exact parent Hamiltonians for the entire Z_k Read–Rezayi series on a lattice; gaps numerical only.
 - Shen–Ji–Wang 2611.24935 (2026): exact two-spin CSL parent Hamiltonians incl. non-Abelian parton and RR-type states; Gaussian-
   decaying (not finite-range) exchange; finite-range truncation and gaps supported only numerically.
 - Ji–Zhang 2609.25585 (2026): unified exact lattice-LLL parent Hamiltonians; stability numerical.
 - Earlier: Greiter–Schroeter–Thomale PRB 89, 165125 (2014) (non-Abelian CSL parent); Glasser–Cirac–Sierra–Nielsen NJP 17, 082001
   (2015) (Moore–Read lattice parents); Nielsen–Cirac–Sierra CFT lattice states (long-range parents).
Consequence for the claim: F2 (two-body), F3 (exact zero modes) and F5 (non-weakly-integral) are jointly PRECEDED for CHIRAL
states with infinite-range (Gaussian) interactions. The novelty therefore rests on F1 (strictly finite range) + F4 (PROVED uniform
gap) + the exactly determined full ground space, for a non-chiral doubled order. State it that way; NOV should verify that none of
these papers proves a gap or has a finite-range exact version.
