# Candidate 01 (A23/A43): main-workflow novelty verdict, 2026-12-21 17:00

Written by the main workflow while the NOV codex was blocked by the provider. It uses NOV's gathered data (logs/cites_*.txt,
refs/*.txt), thread A's ../A/NOVELTY_A23.md, the referee report ../REF/REFEREE_A23.md and the main workflow's own web searches.
It does not replace NOV's independent REPORT.md. NOV should still audit it.

## Claim tested
A strictly finite-range, translation-invariant Hamiltonian on sites of dimension ≤ 4 with only one- and two-site terms.
Its full torus ground space is known exactly: a local unitary applied to the doubled-Fibonacci Levin–Wen ground space and
fixed ancillas, frustration-free in grouped form. It has a proved system-size-independent gap at fixed finite couplings
(≥ J/2,971,184 for the 23-site cell). Its phase is identified as Z(Fib), which is non-weakly-integral.

## Verdict: NOVEL-WITH-CAVEATS (confidence: moderate)
No work found has the conjunction "finite range + two-body + exact full ground space + proved uniform gap + non-weakly-integral order".

| Closest work | What it has | What it lacks |
|---|---|---|
| Ocko–Yoshida 1107.2697 (App. C) | non-perturbative two-body gadgets, clocks, constant gap; toric code and finite-group doubles | weakly integral only; no string-net/F-move circuit |
| Brell–Flammia–Bartlett–Doherty 1011.1942; Brell–Bartlett–Doherty 1407.4829 | two-body realizations of quantum doubles and double semion (string-net PEPS class) | perturbative (finite-order SW); no exact kernel; integral targets |
| Kapit–Simon 1307.3485; Ji–Wang 2605.13978; Shen–Ji–Wang 2611.24935; Ji–Zhang 2609.25585; Cruise–Seidel 2603.14722 | exact zero-energy two-body (two-spin) parents for non-Abelian chiral lattice states incl. Z_3 Read–Rezayi (Fibonacci type), spin-3/2 sites | Gaussian-range (not finite-range) hopping; gaps and finite-range truncations only numerical; chiral |
| Fendley–Isakov–Troyer 1210.5527; Liu–Zhao 2609.28120 | frustration-free non-commuting doubled-Fibonacci or Levin–Wen-type nets | multi-site terms; gap numerical or posed as open |
| Fell–Maier–Büchler–Lang 2609.39475; 2612.02204; 2610.03186 | rigorous excitation gaps for two-body blockade structures | Z_2 (abelian) only |
| Yu–Green–Chamon 2411.03584; Green–Chamon 2209.14333 | two-body non-Abelian combinatorial gauge theories | exact finite-group gauge symmetry, integral targets; no double gap theorem |
| Clock/history-state literature: Aharonov et al., Nagaj, Breuckmann–Terhal, Bausch–Cubitt–Ozols, Bausch–Crosson, Caha–Landau–Nagaj | the propagation/clock machinery and inverse-polynomial gaps | unique-history or complexity settings; no exclusion between many bounded clocks or topological data comparison |
| Bravyi–Vyalyi quant-ph/0308021; Marvian–Lidar 1410.5487 | no-go for COMMUTING 2-local topological order | A23 is non-commuting, so it is consistent |

## Caveats
1. The components are individually precedented: clocks, non-perturbative gadgets for D(G), and exact two-body parents for
   chiral non-Abelian states with infinite range. The novelty is the conjunction plus the gap proof (A's §§4, 10, referee-SOUND).
2. Physicality: programmed, partly irrational couplings; a large cell (23–25 four-level sites); grouped (not termwise)
   frustration-freeness. Termwise pair frustration-freeness needs A64's 110-site encoding.
3. Search coverage: forward citations of 18 seeds (405 unique citing records, from S2 and INSPIRE, which index quant-ph
   incompletely). Keyword searches by A (18 Atom requests, of which 11 returned 429), by NOV (166 logged queries) and by the main
   workflow (web). The arXiv export API and OpenAlex were throttled. Not covered: journals without arXiv, theses, talks,
   forward citations of the clock-literature seeds beyond the S2/INSPIRE records.
