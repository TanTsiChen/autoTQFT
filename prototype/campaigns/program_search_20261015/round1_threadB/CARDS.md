# Thread B: exact operation cards

Saved research ledger. **No new theorem or certified-new flagship is claimed.** B23 is a provisional thermal prediction for the minimum number of layers needed to reach a pointed child. B14 is its weaker two-layer consequence, not an independent second flagship. Their known-case proofs use existing structure theorems; the universal extension remains open.

Every table below contains every case actually tested for that card. Longer sector inventories, polynomial coordinates and branching matrices are in `results/operations.json` and `results/categories.json`. `z` means the primitive root declared by each fixture's `cyclotomic_order`; all coefficients and comparisons are exact.

Evidence grades: named category invariant fixtures use standard existence constructions; operation fixtures use known condensable algebras and independently checked dimensions/branching; `RING_ONLY` asserts only based-ring identities. No generated fusion tensor is promoted to a category. No general F/R or pentagon solver was run.

Coverage: 132 named invariant fixtures, 120 operation records, 8 TY inputs with Fourier F blocks, 115 canon rings, 23 cards. Duplicate presentations are intentionally retained as controls, not independent evidence.

## B01 — Rank cooling — REFUTED

**GUESS.** Every nontrivial connected etale condensation lowers the number of local simple anyons.

**Smallest case drawn.** D(S3), A=1+sign

**Verdict.** Electric Z2 ungauging gives D(Z3): rank 8 -> 9, although dimension 36 -> 9.

**Literature anchors.** Natale-core, DGNO. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| D(S3) -> D(Z3) | {"parent_rank":8,"child_rank":9,"algebra":"1+sign","dim_A":2,"parent_D":36,"child_D":9,"check":true,"pass":false} |
| D(A4) -> D(V4) | {"parent_rank":14,"child_rank":16,"algebra":"Fun(A4/V4)","dim_A":3,"parent_D":144,"child_D":16,"check":true,"pass":false} |
| D(D8) -> D(Z4) | {"parent_rank":22,"child_rank":16,"algebra":"Fun(D8/Z4)","dim_A":2,"parent_D":64,"child_D":16,"check":true,"pass":true} |
| D(D8) -> D(V4) | {"parent_rank":22,"child_rank":16,"algebra":"Fun(D8/V4)","dim_A":2,"parent_D":64,"child_D":16,"check":true,"pass":true} |
| D^0(Z2) | {"algebra":[[0,0],[0,1]],"parent_rank":4,"child_rank":1,"pass":true} |
| D^0(Z2) | {"algebra":[[0,0],[1,0]],"parent_rank":4,"child_rank":1,"pass":true} |
| D^1(Z2) | {"algebra":[[0,0],[0,1]],"parent_rank":4,"child_rank":1,"pass":true} |
| D^0(Z3) | {"algebra":[[0,0],[0,1],[0,2]],"parent_rank":9,"child_rank":1,"pass":true} |
| D^0(Z3) | {"algebra":[[0,0],[1,0],[2,0]],"parent_rank":9,"child_rank":1,"pass":true} |
| D^1(Z3) | {"algebra":[[0,0],[0,1],[0,2]],"parent_rank":9,"child_rank":1,"pass":true} |
| D^2(Z3) | {"algebra":[[0,0],[0,1],[0,2]],"parent_rank":9,"child_rank":1,"pass":true} |
| D^0(Z4) | {"algebra":[[0,0],[0,2]],"parent_rank":16,"child_rank":4,"pass":true} |
| D^0(Z4) | {"algebra":[[0,0],[2,0]],"parent_rank":16,"child_rank":4,"pass":true} |
| D^0(Z4) | {"algebra":[[0,0],[2,2]],"parent_rank":16,"child_rank":4,"pass":true} |
| D^0(Z4) | {"algebra":[[0,0],[0,1],[0,2],[0,3]],"parent_rank":16,"child_rank":1,"pass":true} |
| D^0(Z4) | {"algebra":[[0,0],[0,2],[2,0],[2,2]],"parent_rank":16,"child_rank":1,"pass":true} |
| D^0(Z4) | {"algebra":[[0,0],[1,0],[2,0],[3,0]],"parent_rank":16,"child_rank":1,"pass":true} |
| D^1(Z4) | {"algebra":[[0,0],[0,2]],"parent_rank":16,"child_rank":4,"pass":true} |
| D^1(Z4) | {"algebra":[[0,0],[0,1],[0,2],[0,3]],"parent_rank":16,"child_rank":1,"pass":true} |
| D^2(Z4) | {"algebra":[[0,0],[0,2]],"parent_rank":16,"child_rank":4,"pass":true} |
| D^2(Z4) | {"algebra":[[0,0],[0,1],[0,2],[0,3]],"parent_rank":16,"child_rank":1,"pass":true} |
| D^2(Z4) | {"algebra":[[0,0],[0,2],[2,1],[2,3]],"parent_rank":16,"child_rank":1,"pass":true} |
| D^3(Z4) | {"algebra":[[0,0],[0,2]],"parent_rank":16,"child_rank":4,"pass":true} |
| D^3(Z4) | {"algebra":[[0,0],[0,1],[0,2],[0,3]],"parent_rank":16,"child_rank":1,"pass":true} |
| D^0(Z5) | {"algebra":[[0,0],[0,1],[0,2],[0,3],[0,4]],"parent_rank":25,"child_rank":1,"pass":true} |
| D^0(Z5) | {"algebra":[[0,0],[1,0],[2,0],[3,0],[4,0]],"parent_rank":25,"child_rank":1,"pass":true} |
| D^1(Z5) | {"algebra":[[0,0],[0,1],[0,2],[0,3],[0,4]],"parent_rank":25,"child_rank":1,"pass":true} |
| D^2(Z5) | {"algebra":[[0,0],[0,1],[0,2],[0,3],[0,4]],"parent_rank":25,"child_rank":1,"pass":true} |
| D^3(Z5) | {"algebra":[[0,0],[0,1],[0,2],[0,3],[0,4]],"parent_rank":25,"child_rank":1,"pass":true} |
| D^4(Z5) | {"algebra":[[0,0],[0,1],[0,2],[0,3],[0,4]],"parent_rank":25,"child_rank":1,"pass":true} |
| D^0(Z6) | {"algebra":[[0,0],[0,3]],"parent_rank":36,"child_rank":9,"pass":true} |
| D^0(Z6) | {"algebra":[[0,0],[3,0]],"parent_rank":36,"child_rank":9,"pass":true} |
| D^0(Z6) | {"algebra":[[0,0],[0,2],[0,4]],"parent_rank":36,"child_rank":4,"pass":true} |
| D^0(Z6) | {"algebra":[[0,0],[2,0],[4,0]],"parent_rank":36,"child_rank":4,"pass":true} |
| D^0(Z6) | {"algebra":[[0,0],[0,1],[0,2],[0,3],[0,4],[0,5]],"parent_rank":36,"child_rank":1,"pass":true} |
| D^0(Z6) | {"algebra":[[0,0],[0,2],[0,4],[3,0],[3,2],[3,4]],"parent_rank":36,"child_rank":1,"pass":true} |
| D^0(Z6) | {"algebra":[[0,0],[0,3],[2,0],[2,3],[4,0],[4,3]],"parent_rank":36,"child_rank":1,"pass":true} |
| D^0(Z6) | {"algebra":[[0,0],[1,0],[2,0],[3,0],[4,0],[5,0]],"parent_rank":36,"child_rank":1,"pass":true} |
| D^1(Z6) | {"algebra":[[0,0],[0,3]],"parent_rank":36,"child_rank":9,"pass":true} |
| D^1(Z6) | {"algebra":[[0,0],[0,2],[0,4]],"parent_rank":36,"child_rank":4,"pass":true} |
| D^1(Z6) | {"algebra":[[0,0],[0,1],[0,2],[0,3],[0,4],[0,5]],"parent_rank":36,"child_rank":1,"pass":true} |
| D^2(Z6) | {"algebra":[[0,0],[0,3]],"parent_rank":36,"child_rank":9,"pass":true} |
| D^2(Z6) | {"algebra":[[0,0],[3,1]],"parent_rank":36,"child_rank":9,"pass":true} |
| D^2(Z6) | {"algebra":[[0,0],[0,2],[0,4]],"parent_rank":36,"child_rank":4,"pass":true} |
| D^2(Z6) | {"algebra":[[0,0],[0,1],[0,2],[0,3],[0,4],[0,5]],"parent_rank":36,"child_rank":1,"pass":true} |
| D^2(Z6) | {"algebra":[[0,0],[0,2],[0,4],[3,1],[3,3],[3,5]],"parent_rank":36,"child_rank":1,"pass":true} |
| D^3(Z6) | {"algebra":[[0,0],[0,3]],"parent_rank":36,"child_rank":9,"pass":true} |
| D^3(Z6) | {"algebra":[[0,0],[0,2],[0,4]],"parent_rank":36,"child_rank":4,"pass":true} |
| D^3(Z6) | {"algebra":[[0,0],[2,2],[4,4]],"parent_rank":36,"child_rank":4,"pass":true} |
| D^3(Z6) | {"algebra":[[0,0],[0,1],[0,2],[0,3],[0,4],[0,5]],"parent_rank":36,"child_rank":1,"pass":true} |
| D^3(Z6) | {"algebra":[[0,0],[0,3],[2,2],[2,5],[4,1],[4,4]],"parent_rank":36,"child_rank":1,"pass":true} |
| D^4(Z6) | {"algebra":[[0,0],[0,3]],"parent_rank":36,"child_rank":9,"pass":true} |
| D^4(Z6) | {"algebra":[[0,0],[3,2]],"parent_rank":36,"child_rank":9,"pass":true} |
| D^4(Z6) | {"algebra":[[0,0],[0,2],[0,4]],"parent_rank":36,"child_rank":4,"pass":true} |
| D^4(Z6) | {"algebra":[[0,0],[0,1],[0,2],[0,3],[0,4],[0,5]],"parent_rank":36,"child_rank":1,"pass":true} |
| D^4(Z6) | {"algebra":[[0,0],[0,2],[0,4],[3,0],[3,2],[3,4]],"parent_rank":36,"child_rank":1,"pass":true} |
| D^5(Z6) | {"algebra":[[0,0],[0,3]],"parent_rank":36,"child_rank":9,"pass":true} |
| D^5(Z6) | {"algebra":[[0,0],[0,2],[0,4]],"parent_rank":36,"child_rank":4,"pass":true} |
| D^5(Z6) | {"algebra":[[0,0],[0,1],[0,2],[0,3],[0,4],[0,5]],"parent_rank":36,"child_rank":1,"pass":true} |
| D(S3) | {"algebra":[{"label":["e",0],"multiplicity":1},{"label":["e",1],"multiplicity":1},{"label":["e",2],"multiplicity":2}],"parent_rank":8,"child_rank":1,"pass":true} |
| D(D8) | {"algebra":[{"label":["e",0],"multiplicity":1},{"label":["e",1],"multiplicity":1},{"label":["e",2],"multiplicity":1},{"label":["e",3],"multiplicity":1},{"label":["e",4],"multiplicity":2}],"parent_rank":22,"child_rank":1,"pass":true} |
| D(Q8) | {"algebra":[{"label":["e",0],"multiplicity":1},{"label":["e",1],"multiplicity":1},{"label":["e",2],"multiplicity":1},{"label":["e",3],"multiplicity":1},{"label":["e",4],"multiplicity":2}],"parent_rank":22,"child_rank":1,"pass":true} |
| D(A4) | {"algebra":[{"label":["e",0],"multiplicity":1},{"label":["e",1],"multiplicity":1},{"label":["e",2],"multiplicity":1},{"label":["e",3],"multiplicity":3}],"parent_rank":14,"child_rank":1,"pass":true} |
| D(A5) | {"algebra":[{"label":["e",0],"multiplicity":1},{"label":["e",1],"multiplicity":3},{"label":["e",2],"multiplicity":3},{"label":["e",3],"multiplicity":4},{"label":["e",4],"multiplicity":5}],"parent_rank":22,"child_rank":1,"pass":true} |
| D(S3) | {"algebra":[["e",0],["e",1]],"parent_rank":8,"child_rank":9,"pass":false} |
| D(S3) | {"algebra":[["e",0],["transposition",0],["3-cycle",0]],"parent_rank":8,"child_rank":1,"pass":true} |
| SU(2)_4 | {"algebra":[0,4],"parent_rank":5,"child_rank":3,"pass":true} |
| SU(2)_8 | {"algebra":[0,8],"parent_rank":9,"child_rank":4,"pass":true} |
| SU(2)_12 | {"algebra":[0,12],"parent_rank":13,"child_rank":5,"pass":true} |
| SU(2)_16 | {"algebra":[0,16],"parent_rank":17,"child_rank":6,"pass":true} |
| SU(2)_20 | {"algebra":[0,20],"parent_rank":21,"child_rank":7,"pass":true} |
| SU(2)_24 | {"algebra":[0,24],"parent_rank":25,"child_rank":8,"pass":true} |
| SU(2)_28 | {"algebra":[0,28],"parent_rank":29,"child_rank":9,"pass":true} |
| SU(2)_10 | {"algebra":[0,6],"parent_rank":11,"child_rank":3,"pass":true} |
| SU(2)_28 | {"algebra":[0,10,18,28],"parent_rank":29,"child_rank":2,"pass":true} |
| SU(3)_5 | {"algebra":[[0,0],[2,2]],"parent_rank":21,"child_rank":6,"pass":true} |
| SU(3)_3 | {"algebra":[[0,0],[3,0],[0,3]],"parent_rank":10,"child_rank":4,"pass":true} |
| SU(3)_9 | {"algebra":[[0,0],[9,0],[0,9],[4,4],[4,1],[1,4]],"parent_rank":55,"child_rank":3,"pass":true} |
| SU(2)_4^2 | {"algebra":[[0,0],[4,4]],"parent_rank":25,"child_rank":8,"pass":true} |
| SU(2)_6^2 | {"algebra":[[0,0],[2,4],[4,2],[6,6]],"parent_rank":49,"child_rank":3,"pass":true} |
| Three-fermion^2 | {"algebra":[[0,0],[1,1]],"parent_rank":16,"child_rank":4,"pass":true} |
| Three-fermion^2 | {"algebra":[[0,0],[1,2]],"parent_rank":16,"child_rank":4,"pass":true} |
| Three-fermion^2 | {"algebra":[[0,0],[1,3]],"parent_rank":16,"child_rank":4,"pass":true} |
| Three-fermion^2 | {"algebra":[[0,0],[2,1]],"parent_rank":16,"child_rank":4,"pass":true} |
| Three-fermion^2 | {"algebra":[[0,0],[2,2]],"parent_rank":16,"child_rank":4,"pass":true} |
| Three-fermion^2 | {"algebra":[[0,0],[2,3]],"parent_rank":16,"child_rank":4,"pass":true} |
| Three-fermion^2 | {"algebra":[[0,0],[3,1]],"parent_rank":16,"child_rank":4,"pass":true} |
| Three-fermion^2 | {"algebra":[[0,0],[3,2]],"parent_rank":16,"child_rank":4,"pass":true} |
| Three-fermion^2 | {"algebra":[[0,0],[3,3]],"parent_rank":16,"child_rank":4,"pass":true} |
| Three-fermion^2 | {"algebra":[[0,0],[1,1],[2,2],[3,3]],"parent_rank":16,"child_rank":1,"pass":true} |
| Three-fermion^2 | {"algebra":[[0,0],[1,1],[2,3],[3,2]],"parent_rank":16,"child_rank":1,"pass":true} |
| Three-fermion^2 | {"algebra":[[0,0],[1,2],[2,1],[3,3]],"parent_rank":16,"child_rank":1,"pass":true} |
| Three-fermion^2 | {"algebra":[[0,0],[1,2],[2,3],[3,1]],"parent_rank":16,"child_rank":1,"pass":true} |
| Three-fermion^2 | {"algebra":[[0,0],[1,3],[2,1],[3,2]],"parent_rank":16,"child_rank":1,"pass":true} |
| Three-fermion^2 | {"algebra":[[0,0],[1,3],[2,2],[3,1]],"parent_rank":16,"child_rank":1,"pass":true} |
| Ising(1)^2 | {"algebra":"1 + psi x psi","parent_rank":9,"child_rank":4,"pass":true} |

Machine-readable table: `results/B01.json`.

## B02 — Equal-size condensates have equal outputs — REFUTED

**GUESS.** In a fixed parent C, FPdim(A)=FPdim(B) predicts braided-equivalent local children.

**Smallest case drawn.** D(Z4), H=< (2,0) > versus < (2,2) >

**Verdict.** Order-two condensates give respectively toric code and double semion (both rank and dimension 4).

**Literature anchors.** DMNO, pointed-classification. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| [[0,0],[0,2]] | {"dim_A":2,"rank_child":4,"child_twists":["0","0","0","1/2"]} |
| [[0,0],[2,0]] | {"dim_A":2,"rank_child":4,"child_twists":["0","0","0","1/2"]} |
| [[0,0],[2,2]] | {"dim_A":2,"rank_child":4,"child_twists":["0","0","1/4","3/4"]} |

Machine-readable table: `results/B02.json`.

## B03 — Confluent condensation endpoints — KNOWN

**GUESS.** All completely anisotropic endpoints obtained by maximal connected etale condensation of C are braided equivalent.

**Smallest case drawn.** Toric code electric and magnetic boundaries

**Verdict.** Uniqueness of the completely anisotropic representative of a Witt class; not a new flow law.

**Literature anchors.** DMNO. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| D^0(Z2) | {"maximal_algebra":[[0,0],[0,1]],"endpoint":"Vec","pass":true} |
| D^0(Z2) | {"maximal_algebra":[[0,0],[1,0]],"endpoint":"Vec","pass":true} |
| D^1(Z2) | {"maximal_algebra":[[0,0],[0,1]],"endpoint":"Vec","pass":true} |
| D^0(Z3) | {"maximal_algebra":[[0,0],[0,1],[0,2]],"endpoint":"Vec","pass":true} |
| D^0(Z3) | {"maximal_algebra":[[0,0],[1,0],[2,0]],"endpoint":"Vec","pass":true} |
| D^0(Z4) | {"maximal_algebra":[[0,0],[0,1],[0,2],[0,3]],"endpoint":"Vec","pass":true} |
| D^0(Z4) | {"maximal_algebra":[[0,0],[0,2],[2,0],[2,2]],"endpoint":"Vec","pass":true} |
| D^0(Z4) | {"maximal_algebra":[[0,0],[1,0],[2,0],[3,0]],"endpoint":"Vec","pass":true} |

Machine-readable table: `results/B03.json`.

## B04 — Flatten sequential condensation — KNOWN

**GUESS.** A local condensate after condensation of A lifts to a single connected etale algebra in C; dimensions multiply.

**Smallest case drawn.** D(Z4), H of order 2 inside an electric Lagrangian of order 4

**Verdict.** Transitivity of local modules / extension of etale algebras.

**Literature anchors.** DMNO. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| D(Z4): 2 then 2 | {"parent_D":16,"intermediate_D":4,"final_D":1,"lift_dim":4,"pass":true} |
| D(S3): quotient Z2 then remaining Z3 electric algebra | {"parent_D":36,"intermediate_D":9,"final_D":1,"lift_dim":6,"pass":true} |

Machine-readable table: `results/B04.json`.

## B05 — Order-free incompatible measurements — REFUTED

**GUESS.** Any two condensates can be successively condensed in either order without changing the available sectors.

**Smallest case drawn.** Electric and magnetic algebras of the toric code

**Verdict.** The mutual monodromy is -1: condensing either confines the other; the proposed second local operation is undefined.

**Literature anchors.** Bais-Slingerland. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| e then m | {"q_e":"0","q_m":"0","monodromy_exponent":"1/2","second_is_local":false} |
| m then e | {"monodromy_exponent":"1/2","second_is_local":false} |

Machine-readable table: `results/B05.json`.

## B06 — Condense every boson — REFUTED

**GUESS.** Every simple object with topological twist 1 occurs in a nontrivial connected etale algebra.

**Smallest case drawn.** SU(2)_13, label 10

**Verdict.** j=10 has h=2, but SU(2)_13 has only the trivial connected etale algebra by ADE. Twist tests cannot replace multiplication and associativity.

**Literature anchors.** KO-ADE. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| SU(2)_4 | {"label":4,"twist":"1","dimension":"1","occurs_in_etale_algebra":true} |
| SU(2)_8 | {"label":8,"twist":"1","dimension":"1","occurs_in_etale_algebra":true} |
| SU(2)_10 | {"label":6,"twist":"1","dimension":"-z**12 + 2*z**4 + 2","occurs_in_etale_algebra":true} |
| SU(2)_12 | {"label":12,"twist":"1","dimension":"1","occurs_in_etale_algebra":true} |
| SU(2)_13 | {"label":10,"twist":"1","dimension":"-2*z**14 - z**12 + z**8 + 2*z**6 + 2*z**4 + z**2 - 1","occurs_in_etale_algebra":false} |
| SU(2)_16 | {"label":16,"twist":"1","dimension":"1","occurs_in_etale_algebra":true} |

Machine-readable table: `results/B06.json`.

## B07 — Thermally silent means gappable — REFUTED

**GUESS.** Multiplicative central charge 1 implies the existence of a Lagrangian algebra.

**Smallest case drawn.** Metric(Z5,q(x)=exp(2*pi*i*x^2/5))

**Verdict.** The positive quadratic Gauss sum is sqrt(5), hence xi=1. No nonzero isotropic element exists and 5 is not a square.

**Literature anchors.** Kaidi-et-al. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| Metric(Z5,a=1) | {"gauss":"-2*z**3 - 2*z**2 - 1","gauss_squared":"5","central_charge":"1","max_isotropic_size":1,"boundary":false} |
| D^0(Z2) | {"gauss":"2","global_dimension":4,"boundary":true} |

Machine-readable table: `results/B07.json`.

## B08 — Coprime lens-space completeness — REFUTED

**GUESS.** If all xi_n with gcd(n,ord(T))=1 equal 1, then C has a gapped boundary.

**Smallest case drawn.** Metric(Z3^2) x Metric(Z7^2), q=sum of two squares at each prime

**Verdict.** All 12 coprime Gauss phases are 1; each primary plane is anisotropic. A Lagrangian would need isotropic subgroups of orders 3 and 7, neither of which exists.

**Literature anchors.** Kaidi-et-al, NSW-higher. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| n=1 | {"tau_n":"21","xi_n":"1","coprime":true} |
| n=2 | {"tau_n":"21","xi_n":"1","coprime":true} |
| n=4 | {"tau_n":"21","xi_n":"1","coprime":true} |
| n=5 | {"tau_n":"21","xi_n":"1","coprime":true} |
| n=8 | {"tau_n":"21","xi_n":"1","coprime":true} |
| n=10 | {"tau_n":"21","xi_n":"1","coprime":true} |
| n=11 | {"tau_n":"21","xi_n":"1","coprime":true} |
| n=13 | {"tau_n":"21","xi_n":"1","coprime":true} |
| n=16 | {"tau_n":"21","xi_n":"1","coprime":true} |
| n=17 | {"tau_n":"21","xi_n":"1","coprime":true} |
| n=19 | {"tau_n":"21","xi_n":"1","coprime":true} |
| n=20 | {"tau_n":"21","xi_n":"1","coprime":true} |

Machine-readable table: `results/B08.json`.

## B09 — Prime-saturated lens-space layer counter — REFUTED

**GUESS.** The lcm of orders of nonzero Gauss phases at n with gcd(n,N/gcd(n,N))=1 gives the least identical-layer count admitting a boundary.

**Smallest case drawn.** SU(2)_4, n=4, N=24

**Verdict.** At the actual twist order N=24, n=8 is saturated. tau_8=6-2*sqrt(3)*i has phase exp(-pi*i/6), order 12, but SU(2)_4 has Witt order 4 via its Z3 child. Gauging changes these non-coprime phases.

**Literature anchors.** Kaidi-et-al, NSW-higher. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| SU(2)_4 n=1 | {"twist_order":24,"saturated":true,"tau_n":"4*z**4 - 2","known_gapping_layers":4} |
| SU(2)_4 n=3 | {"twist_order":24,"saturated":true,"tau_n":"6","known_gapping_layers":4} |
| SU(2)_4 n=5 | {"twist_order":24,"saturated":true,"tau_n":"2 - 4*z**4","known_gapping_layers":4} |
| SU(2)_4 n=7 | {"twist_order":24,"saturated":true,"tau_n":"4*z**4 - 2","known_gapping_layers":4} |
| SU(2)_4 n=8 | {"twist_order":24,"saturated":true,"tau_n":"8 - 4*z**4","known_gapping_layers":4} |
| SU(2)_4 n=9 | {"twist_order":24,"saturated":true,"tau_n":"6","known_gapping_layers":4} |
| SU(2)_4 n=11 | {"twist_order":24,"saturated":true,"tau_n":"2 - 4*z**4","known_gapping_layers":4} |
| SU(2)_4 n=13 | {"twist_order":24,"saturated":true,"tau_n":"4*z**4 - 2","known_gapping_layers":4} |
| SU(2)_4 n=15 | {"twist_order":24,"saturated":true,"tau_n":"6","known_gapping_layers":4} |
| SU(2)_4 n=16 | {"twist_order":24,"saturated":true,"tau_n":"4*z**4 + 4","known_gapping_layers":4} |
| SU(2)_4 n=17 | {"twist_order":24,"saturated":true,"tau_n":"2 - 4*z**4","known_gapping_layers":4} |
| SU(2)_4 n=19 | {"twist_order":24,"saturated":true,"tau_n":"4*z**4 - 2","known_gapping_layers":4} |
| SU(2)_4 n=21 | {"twist_order":24,"saturated":true,"tau_n":"6","known_gapping_layers":4} |
| SU(2)_4 n=23 | {"twist_order":24,"saturated":true,"tau_n":"2 - 4*z**4","known_gapping_layers":4} |
| SU(2)_4 n=24 | {"twist_order":24,"saturated":true,"tau_n":"12","known_gapping_layers":4} |

Machine-readable table: `results/B09.json`.

## B10 — Forget the gauging cocycle — REFUTED

**GUESS.** The symmetry group and its action on the original anyons determine the gauged theory.

**Smallest case drawn.** Gauge a trivial Z2 action on Vec, with either H^3(Z2,U(1)) choice

**Verdict.** Toric code and double semion have the same fusion group but different twists.

**Literature anchors.** DW, ENO-extensions. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| omega=0 | {"gauged":"D^0(Z2)","twists":["0","0","0","1/2"],"rank":4} |
| omega=1 | {"gauged":"D^1(Z2)","twists":["0","0","1/4","3/4"],"rank":4} |

Machine-readable table: `results/B10.json`.

## B11 — Predict electric ungauging outputs — KNOWN

**GUESS.** For N normal in G, condensing Fun(G/N) in Z(Vec_G^omega) gives Z(Vec_N^(omega|N)).

**Smallest case drawn.** G=S3, N=Z3

**Verdict.** Restriction of a finite-group gauge theory / de-equivariantization. Includes confined coset fluxes; not a new construction.

**Literature anchors.** DGNO, DW. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| D(S3) -> D(Z3) | {"parent_rank":8,"child_rank":9,"algebra":"1+sign","dim_A":2,"parent_D":36,"child_D":9,"check":true} |
| D(A4) -> D(V4) | {"parent_rank":14,"child_rank":16,"algebra":"Fun(A4/V4)","dim_A":3,"parent_D":144,"child_D":16,"check":true} |
| D(D8) -> D(Z4) | {"parent_rank":22,"child_rank":16,"algebra":"Fun(D8/Z4)","dim_A":2,"parent_D":64,"child_D":16,"check":true} |
| D(D8) -> D(V4) | {"parent_rank":22,"child_rank":16,"algebra":"Fun(D8/V4)","dim_A":2,"parent_D":64,"child_D":16,"check":true} |
| D^0(Z2) full electric condensation | {"dim_A":2,"child":"Vec","boundary":"Vec_Z2^omega_0","confined_count":1,"pass":true} |
| D^1(Z2) full electric condensation | {"dim_A":2,"child":"Vec","boundary":"Vec_Z2^omega_1","confined_count":1,"pass":true} |
| D^0(Z3) full electric condensation | {"dim_A":3,"child":"Vec","boundary":"Vec_Z3^omega_0","confined_count":2,"pass":true} |
| D^1(Z3) full electric condensation | {"dim_A":3,"child":"Vec","boundary":"Vec_Z3^omega_1","confined_count":2,"pass":true} |
| D^2(Z3) full electric condensation | {"dim_A":3,"child":"Vec","boundary":"Vec_Z3^omega_2","confined_count":2,"pass":true} |
| D^0(Z4) full electric condensation | {"dim_A":4,"child":"Vec","boundary":"Vec_Z4^omega_0","confined_count":3,"pass":true} |
| D^1(Z4) full electric condensation | {"dim_A":4,"child":"Vec","boundary":"Vec_Z4^omega_1","confined_count":3,"pass":true} |
| D^2(Z4) full electric condensation | {"dim_A":4,"child":"Vec","boundary":"Vec_Z4^omega_2","confined_count":3,"pass":true} |
| D^3(Z4) full electric condensation | {"dim_A":4,"child":"Vec","boundary":"Vec_Z4^omega_3","confined_count":3,"pass":true} |
| D^0(Z5) full electric condensation | {"dim_A":5,"child":"Vec","boundary":"Vec_Z5^omega_0","confined_count":4,"pass":true} |
| D^1(Z5) full electric condensation | {"dim_A":5,"child":"Vec","boundary":"Vec_Z5^omega_1","confined_count":4,"pass":true} |
| D^2(Z5) full electric condensation | {"dim_A":5,"child":"Vec","boundary":"Vec_Z5^omega_2","confined_count":4,"pass":true} |
| D^3(Z5) full electric condensation | {"dim_A":5,"child":"Vec","boundary":"Vec_Z5^omega_3","confined_count":4,"pass":true} |
| D^4(Z5) full electric condensation | {"dim_A":5,"child":"Vec","boundary":"Vec_Z5^omega_4","confined_count":4,"pass":true} |
| D^0(Z6) full electric condensation | {"dim_A":6,"child":"Vec","boundary":"Vec_Z6^omega_0","confined_count":5,"pass":true} |
| D^1(Z6) full electric condensation | {"dim_A":6,"child":"Vec","boundary":"Vec_Z6^omega_1","confined_count":5,"pass":true} |
| D^2(Z6) full electric condensation | {"dim_A":6,"child":"Vec","boundary":"Vec_Z6^omega_2","confined_count":5,"pass":true} |
| D^3(Z6) full electric condensation | {"dim_A":6,"child":"Vec","boundary":"Vec_Z6^omega_3","confined_count":5,"pass":true} |
| D^4(Z6) full electric condensation | {"dim_A":6,"child":"Vec","boundary":"Vec_Z6^omega_4","confined_count":5,"pass":true} |
| D^5(Z6) full electric condensation | {"dim_A":6,"child":"Vec","boundary":"Vec_Z6^omega_5","confined_count":5,"pass":true} |

Machine-readable table: `results/B11.json`.

## B12 — One-layer bosonic abelianization — REFUTED

**GUESS.** Every weakly integral UMTC condenses to a pointed modular category in one layer.

**Smallest case drawn.** Ising

**Verdict.** Ising has no nonunit boson, hence no nontrivial connected etale algebra; its sigma anyon remains non-Abelian.

**Literature anchors.** DMNO, Natale-core. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| Ising(1) | {"nonunit_twists":["1/2","1/16"],"nontrivial_etale_algebra":false,"one_copy_pointed_output":false} |
| Ising(3) | {"nonunit_twists":["1/2","3/16"],"nontrivial_etale_algebra":false,"one_copy_pointed_output":false} |
| Ising(5) | {"nonunit_twists":["1/2","5/16"],"nontrivial_etale_algebra":false,"one_copy_pointed_output":false} |
| Ising(7) | {"nonunit_twists":["1/2","7/16"],"nontrivial_etale_algebra":false,"one_copy_pointed_output":false} |
| Ising(9) | {"nonunit_twists":["1/2","9/16"],"nontrivial_etale_algebra":false,"one_copy_pointed_output":false} |
| Ising(11) | {"nonunit_twists":["1/2","11/16"],"nontrivial_etale_algebra":false,"one_copy_pointed_output":false} |
| Ising(13) | {"nonunit_twists":["1/2","13/16"],"nontrivial_etale_algebra":false,"one_copy_pointed_output":false} |
| Ising(15) | {"nonunit_twists":["1/2","15/16"],"nontrivial_etale_algebra":false,"one_copy_pointed_output":false} |

Machine-readable table: `results/B12.json`.

## B13 — Diagonal dimension-charge integralization — KNOWN

**GUESS.** Let E be the square-class dimension grading of a weakly integral UMTC C and H=C_int' its elementary abelian character subgroup. Condensing sum_(h in H) h x h in C x C yields an integral local category.

**Smallest case drawn.** Ising x Ising

**Verdict.** A consequence of the dimension grading, centralizer duality and simple-current orbit resolution. It promises integral, not pointed, output.

**Literature anchors.** GN-dimension-grading, DGNO. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| Ising(1)^2 | {"H":"Z2 fermion","dim_A":2,"local_dimensions":[1,1,1,1],"pass":true} |
| Ising(3)^2 | {"H":"Z2 fermion","dim_A":2,"local_dimensions":[1,1,1,1],"pass":true} |
| Ising(5)^2 | {"H":"Z2 fermion","dim_A":2,"local_dimensions":[1,1,1,1],"pass":true} |
| Ising(7)^2 | {"H":"Z2 fermion","dim_A":2,"local_dimensions":[1,1,1,1],"pass":true} |
| Ising(9)^2 | {"H":"Z2 fermion","dim_A":2,"local_dimensions":[1,1,1,1],"pass":true} |
| Ising(11)^2 | {"H":"Z2 fermion","dim_A":2,"local_dimensions":[1,1,1,1],"pass":true} |
| Ising(13)^2 | {"H":"Z2 fermion","dim_A":2,"local_dimensions":[1,1,1,1],"pass":true} |
| Ising(15)^2 | {"H":"Z2 fermion","dim_A":2,"local_dimensions":[1,1,1,1],"pass":true} |
| D(S3)^2 | {"H":"trivial (already integral)","dim_A":1,"pointed":false,"integral":true} |
| SU(2)_4^2 | {"H":"Z2 boson","dim_A":2,"local_global_dimension":36,"integral":true,"local_dimensions":["1","2","1","3","3","2","2","2"]} |

Machine-readable table: `results/B13.json`.

## B14 — Exchange-compatible two-layer abelianization — SURVIVES

**GUESS.** For every weakly integral UMTC C, C x C has a layer-swap-equivariant connected etale algebra A with pointed local modules.

**Smallest case drawn.** Ising^2: A=1+psi x psi

**Verdict.** Every in-domain fixture has an explicit known-construction witness. The weakly group-theoretical case follows from Natale's core theorem. Extension to all weakly integral UMTCs is conjectural; no evidence in an unknown non-WGT case and no certified novelty.

**Literature anchors.** Natale-core, Natale-Witt, ENO-WGT-question. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| SU(2)_1 | {"status":"PASS","dim_C":2,"square_algebra_dimension":1,"pointed_child_dimension":4,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| SU(2)_2 | {"status":"PASS","dim_C":4,"square_algebra_dimension":2,"pointed_child_dimension":4,"witness":"Ising(3) diagonal fermion","exchange_equivariance":"factor swap fixes multiplication"} |
| SU(2)_3 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_4 | {"status":"PASS","dim_C":12,"square_algebra_dimension":4,"pointed_child_dimension":9,"witness":"(0+4) in each layer -> Metric(Z3)^2","exchange_equivariance":"canonical factor swap"} |
| SU(2)_5 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_6 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_7 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_8 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_9 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_10 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_11 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_12 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_13 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_14 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_15 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_16 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_18 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_20 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_24 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_28 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SO(3)_3 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SO(3)_5 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SO(3)_7 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SO(3)_9 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| Fibonacci | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| Yang-Lee | {"status":"OUTSIDE_HYPOTHESIS","reason":"nonunitary and not weakly integral"} |
| Fibonacci^2 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(3)_1 | {"status":"PASS","dim_C":3,"square_algebra_dimension":1,"pointed_child_dimension":9,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| SU(3)_2 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(3)_3 | {"status":"PASS","dim_C":36,"square_algebra_dimension":9,"pointed_child_dimension":16,"witness":"Z3 regular algebra in each layer -> three-fermion^2","exchange_equivariance":"canonical factor swap"} |
| SU(3)_4 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(3)_5 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(3)_9 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| Ising(1) | {"status":"PASS","dim_C":4,"square_algebra_dimension":2,"pointed_child_dimension":4,"witness":"1 + psi x psi","exchange_equivariance":"factor swap fixes multiplication"} |
| Ising(3) | {"status":"PASS","dim_C":4,"square_algebra_dimension":2,"pointed_child_dimension":4,"witness":"1 + psi x psi","exchange_equivariance":"factor swap fixes multiplication"} |
| Ising(5) | {"status":"PASS","dim_C":4,"square_algebra_dimension":2,"pointed_child_dimension":4,"witness":"1 + psi x psi","exchange_equivariance":"factor swap fixes multiplication"} |
| Ising(7) | {"status":"PASS","dim_C":4,"square_algebra_dimension":2,"pointed_child_dimension":4,"witness":"1 + psi x psi","exchange_equivariance":"factor swap fixes multiplication"} |
| Ising(9) | {"status":"PASS","dim_C":4,"square_algebra_dimension":2,"pointed_child_dimension":4,"witness":"1 + psi x psi","exchange_equivariance":"factor swap fixes multiplication"} |
| Ising(11) | {"status":"PASS","dim_C":4,"square_algebra_dimension":2,"pointed_child_dimension":4,"witness":"1 + psi x psi","exchange_equivariance":"factor swap fixes multiplication"} |
| Ising(13) | {"status":"PASS","dim_C":4,"square_algebra_dimension":2,"pointed_child_dimension":4,"witness":"1 + psi x psi","exchange_equivariance":"factor swap fixes multiplication"} |
| Ising(15) | {"status":"PASS","dim_C":4,"square_algebra_dimension":2,"pointed_child_dimension":4,"witness":"1 + psi x psi","exchange_equivariance":"factor swap fixes multiplication"} |
| Metric(Z2,a=1) | {"status":"PASS","dim_C":2,"square_algebra_dimension":1,"pointed_child_dimension":4,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z2,a=3) | {"status":"PASS","dim_C":2,"square_algebra_dimension":1,"pointed_child_dimension":4,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z3,a=1) | {"status":"PASS","dim_C":3,"square_algebra_dimension":1,"pointed_child_dimension":9,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z3,a=2) | {"status":"PASS","dim_C":3,"square_algebra_dimension":1,"pointed_child_dimension":9,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z4,a=1) | {"status":"PASS","dim_C":4,"square_algebra_dimension":1,"pointed_child_dimension":16,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z4,a=3) | {"status":"PASS","dim_C":4,"square_algebra_dimension":1,"pointed_child_dimension":16,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z4,a=5) | {"status":"PASS","dim_C":4,"square_algebra_dimension":1,"pointed_child_dimension":16,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z4,a=7) | {"status":"PASS","dim_C":4,"square_algebra_dimension":1,"pointed_child_dimension":16,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z5,a=1) | {"status":"PASS","dim_C":5,"square_algebra_dimension":1,"pointed_child_dimension":25,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z5,a=2) | {"status":"PASS","dim_C":5,"square_algebra_dimension":1,"pointed_child_dimension":25,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z5,a=3) | {"status":"PASS","dim_C":5,"square_algebra_dimension":1,"pointed_child_dimension":25,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z5,a=4) | {"status":"PASS","dim_C":5,"square_algebra_dimension":1,"pointed_child_dimension":25,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z6,a=1) | {"status":"PASS","dim_C":6,"square_algebra_dimension":1,"pointed_child_dimension":36,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z6,a=5) | {"status":"PASS","dim_C":6,"square_algebra_dimension":1,"pointed_child_dimension":36,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z6,a=7) | {"status":"PASS","dim_C":6,"square_algebra_dimension":1,"pointed_child_dimension":36,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z6,a=11) | {"status":"PASS","dim_C":6,"square_algebra_dimension":1,"pointed_child_dimension":36,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z7,a=1) | {"status":"PASS","dim_C":7,"square_algebra_dimension":1,"pointed_child_dimension":49,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z7,a=2) | {"status":"PASS","dim_C":7,"square_algebra_dimension":1,"pointed_child_dimension":49,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z7,a=3) | {"status":"PASS","dim_C":7,"square_algebra_dimension":1,"pointed_child_dimension":49,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z7,a=4) | {"status":"PASS","dim_C":7,"square_algebra_dimension":1,"pointed_child_dimension":49,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z7,a=5) | {"status":"PASS","dim_C":7,"square_algebra_dimension":1,"pointed_child_dimension":49,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z7,a=6) | {"status":"PASS","dim_C":7,"square_algebra_dimension":1,"pointed_child_dimension":49,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z8,a=1) | {"status":"PASS","dim_C":8,"square_algebra_dimension":1,"pointed_child_dimension":64,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z8,a=3) | {"status":"PASS","dim_C":8,"square_algebra_dimension":1,"pointed_child_dimension":64,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z8,a=5) | {"status":"PASS","dim_C":8,"square_algebra_dimension":1,"pointed_child_dimension":64,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z8,a=7) | {"status":"PASS","dim_C":8,"square_algebra_dimension":1,"pointed_child_dimension":64,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z8,a=9) | {"status":"PASS","dim_C":8,"square_algebra_dimension":1,"pointed_child_dimension":64,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z8,a=11) | {"status":"PASS","dim_C":8,"square_algebra_dimension":1,"pointed_child_dimension":64,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z8,a=13) | {"status":"PASS","dim_C":8,"square_algebra_dimension":1,"pointed_child_dimension":64,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z8,a=15) | {"status":"PASS","dim_C":8,"square_algebra_dimension":1,"pointed_child_dimension":64,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z9,a=1) | {"status":"PASS","dim_C":9,"square_algebra_dimension":1,"pointed_child_dimension":81,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z9,a=2) | {"status":"PASS","dim_C":9,"square_algebra_dimension":1,"pointed_child_dimension":81,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z9,a=4) | {"status":"PASS","dim_C":9,"square_algebra_dimension":1,"pointed_child_dimension":81,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z9,a=5) | {"status":"PASS","dim_C":9,"square_algebra_dimension":1,"pointed_child_dimension":81,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z9,a=7) | {"status":"PASS","dim_C":9,"square_algebra_dimension":1,"pointed_child_dimension":81,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z9,a=8) | {"status":"PASS","dim_C":9,"square_algebra_dimension":1,"pointed_child_dimension":81,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z10,a=1) | {"status":"PASS","dim_C":10,"square_algebra_dimension":1,"pointed_child_dimension":100,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z10,a=3) | {"status":"PASS","dim_C":10,"square_algebra_dimension":1,"pointed_child_dimension":100,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z10,a=7) | {"status":"PASS","dim_C":10,"square_algebra_dimension":1,"pointed_child_dimension":100,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z10,a=9) | {"status":"PASS","dim_C":10,"square_algebra_dimension":1,"pointed_child_dimension":100,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z10,a=11) | {"status":"PASS","dim_C":10,"square_algebra_dimension":1,"pointed_child_dimension":100,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z10,a=13) | {"status":"PASS","dim_C":10,"square_algebra_dimension":1,"pointed_child_dimension":100,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z10,a=17) | {"status":"PASS","dim_C":10,"square_algebra_dimension":1,"pointed_child_dimension":100,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z10,a=19) | {"status":"PASS","dim_C":10,"square_algebra_dimension":1,"pointed_child_dimension":100,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z11,a=1) | {"status":"PASS","dim_C":11,"square_algebra_dimension":1,"pointed_child_dimension":121,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z11,a=2) | {"status":"PASS","dim_C":11,"square_algebra_dimension":1,"pointed_child_dimension":121,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z11,a=3) | {"status":"PASS","dim_C":11,"square_algebra_dimension":1,"pointed_child_dimension":121,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z11,a=4) | {"status":"PASS","dim_C":11,"square_algebra_dimension":1,"pointed_child_dimension":121,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z11,a=5) | {"status":"PASS","dim_C":11,"square_algebra_dimension":1,"pointed_child_dimension":121,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z11,a=6) | {"status":"PASS","dim_C":11,"square_algebra_dimension":1,"pointed_child_dimension":121,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z11,a=7) | {"status":"PASS","dim_C":11,"square_algebra_dimension":1,"pointed_child_dimension":121,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z11,a=8) | {"status":"PASS","dim_C":11,"square_algebra_dimension":1,"pointed_child_dimension":121,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z11,a=9) | {"status":"PASS","dim_C":11,"square_algebra_dimension":1,"pointed_child_dimension":121,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Metric(Z11,a=10) | {"status":"PASS","dim_C":11,"square_algebra_dimension":1,"pointed_child_dimension":121,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^0(Z2) | {"status":"PASS","dim_C":4,"square_algebra_dimension":1,"pointed_child_dimension":16,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^1(Z2) | {"status":"PASS","dim_C":4,"square_algebra_dimension":1,"pointed_child_dimension":16,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^0(Z3) | {"status":"PASS","dim_C":9,"square_algebra_dimension":1,"pointed_child_dimension":81,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^1(Z3) | {"status":"PASS","dim_C":9,"square_algebra_dimension":1,"pointed_child_dimension":81,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^2(Z3) | {"status":"PASS","dim_C":9,"square_algebra_dimension":1,"pointed_child_dimension":81,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^0(Z4) | {"status":"PASS","dim_C":16,"square_algebra_dimension":1,"pointed_child_dimension":256,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^1(Z4) | {"status":"PASS","dim_C":16,"square_algebra_dimension":1,"pointed_child_dimension":256,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^2(Z4) | {"status":"PASS","dim_C":16,"square_algebra_dimension":1,"pointed_child_dimension":256,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^3(Z4) | {"status":"PASS","dim_C":16,"square_algebra_dimension":1,"pointed_child_dimension":256,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^0(Z5) | {"status":"PASS","dim_C":25,"square_algebra_dimension":1,"pointed_child_dimension":625,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^1(Z5) | {"status":"PASS","dim_C":25,"square_algebra_dimension":1,"pointed_child_dimension":625,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^2(Z5) | {"status":"PASS","dim_C":25,"square_algebra_dimension":1,"pointed_child_dimension":625,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^3(Z5) | {"status":"PASS","dim_C":25,"square_algebra_dimension":1,"pointed_child_dimension":625,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^4(Z5) | {"status":"PASS","dim_C":25,"square_algebra_dimension":1,"pointed_child_dimension":625,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^0(Z6) | {"status":"PASS","dim_C":36,"square_algebra_dimension":1,"pointed_child_dimension":1296,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^1(Z6) | {"status":"PASS","dim_C":36,"square_algebra_dimension":1,"pointed_child_dimension":1296,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^2(Z6) | {"status":"PASS","dim_C":36,"square_algebra_dimension":1,"pointed_child_dimension":1296,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^3(Z6) | {"status":"PASS","dim_C":36,"square_algebra_dimension":1,"pointed_child_dimension":1296,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^4(Z6) | {"status":"PASS","dim_C":36,"square_algebra_dimension":1,"pointed_child_dimension":1296,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D^5(Z6) | {"status":"PASS","dim_C":36,"square_algebra_dimension":1,"pointed_child_dimension":1296,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| D(S3) | {"status":"PASS","dim_C":36,"square_algebra_dimension":36,"pointed_child_dimension":1,"witness":"electric Lagrangian in each layer","exchange_equivariance":"canonical factor swap"} |
| D(D8) | {"status":"PASS","dim_C":64,"square_algebra_dimension":64,"pointed_child_dimension":1,"witness":"electric Lagrangian in each layer","exchange_equivariance":"canonical factor swap"} |
| D(Q8) | {"status":"PASS","dim_C":64,"square_algebra_dimension":64,"pointed_child_dimension":1,"witness":"electric Lagrangian in each layer","exchange_equivariance":"canonical factor swap"} |
| D(A4) | {"status":"PASS","dim_C":144,"square_algebra_dimension":144,"pointed_child_dimension":1,"witness":"electric Lagrangian in each layer","exchange_equivariance":"canonical factor swap"} |
| D(A5) | {"status":"PASS","dim_C":3600,"square_algebra_dimension":3600,"pointed_child_dimension":1,"witness":"electric Lagrangian in each layer","exchange_equivariance":"canonical factor swap"} |
| Rep(Z2) | {"status":"OUTSIDE_HYPOTHESIS","reason":"symmetric, not modular"} |
| Rep(S3) | {"status":"OUTSIDE_HYPOTHESIS","reason":"symmetric, not modular"} |
| Rep(D8) | {"status":"OUTSIDE_HYPOTHESIS","reason":"symmetric, not modular"} |
| Rep(Q8) | {"status":"OUTSIDE_HYPOTHESIS","reason":"symmetric, not modular"} |
| Ising(1)^2 | {"status":"PASS","dim_C":16,"square_algebra_dimension":4,"pointed_child_dimension":16,"witness":"intralayer diagonal-fermion condensate, then product of the two algebras","exchange_equivariance":"canonical factor swap"} |
| SU(2)_4^2 | {"status":"PASS","dim_C":144,"square_algebra_dimension":16,"pointed_child_dimension":81,"witness":"simple-current algebra in each of the four SU(2)_4 factors","exchange_equivariance":"canonical factor swap"} |
| SU(2)_6^2 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| Fibonacci x Fibonacci^rev | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| Yang-Lee x Yang-Lee^rev | {"status":"OUTSIDE_HYPOTHESIS","reason":"nonunitary and not weakly integral"} |
| Semion^2 | {"status":"PASS","dim_C":4,"square_algebra_dimension":1,"pointed_child_dimension":16,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Three-fermion | {"status":"PASS","dim_C":4,"square_algebra_dimension":1,"pointed_child_dimension":16,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Three-fermion^2 | {"status":"PASS","dim_C":16,"square_algebra_dimension":1,"pointed_child_dimension":256,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"} |
| Z(TY(Z2,chi=standard,tau=1/sqrt(2))) | {"status":"PASS_THEOREM_CERTIFICATE","dim_C":16,"square_algebra_dimension":16,"pointed_child_dimension":1,"witness":"product of canonical center Lagrangians; only dimensions/restrictions checked here","exchange_equivariance":"canonical factor swap"} |
| Z(TY(Z2,chi=standard,tau=-1/sqrt(2))) | {"status":"PASS_THEOREM_CERTIFICATE","dim_C":16,"square_algebra_dimension":16,"pointed_child_dimension":1,"witness":"product of canonical center Lagrangians; only dimensions/restrictions checked here","exchange_equivariance":"canonical factor swap"} |
| Z(TY(Z3,chi=standard,tau=1/sqrt(3))) | {"status":"PASS_THEOREM_CERTIFICATE","dim_C":36,"square_algebra_dimension":36,"pointed_child_dimension":1,"witness":"product of canonical center Lagrangians; only dimensions/restrictions checked here","exchange_equivariance":"canonical factor swap"} |
| Z(TY(Z3,chi=standard,tau=-1/sqrt(3))) | {"status":"PASS_THEOREM_CERTIFICATE","dim_C":36,"square_algebra_dimension":36,"pointed_child_dimension":1,"witness":"product of canonical center Lagrangians; only dimensions/restrictions checked here","exchange_equivariance":"canonical factor swap"} |
| Z(TY(Z4,chi=standard,tau=1/sqrt(4))) | {"status":"PASS_THEOREM_CERTIFICATE","dim_C":64,"square_algebra_dimension":64,"pointed_child_dimension":1,"witness":"product of canonical center Lagrangians; only dimensions/restrictions checked here","exchange_equivariance":"canonical factor swap"} |
| Z(TY(Z4,chi=standard,tau=-1/sqrt(4))) | {"status":"PASS_THEOREM_CERTIFICATE","dim_C":64,"square_algebra_dimension":64,"pointed_child_dimension":1,"witness":"product of canonical center Lagrangians; only dimensions/restrictions checked here","exchange_equivariance":"canonical factor swap"} |
| Z(TY(Z5,chi=standard,tau=1/sqrt(5))) | {"status":"PASS_THEOREM_CERTIFICATE","dim_C":100,"square_algebra_dimension":100,"pointed_child_dimension":1,"witness":"product of canonical center Lagrangians; only dimensions/restrictions checked here","exchange_equivariance":"canonical factor swap"} |
| Z(TY(Z5,chi=standard,tau=-1/sqrt(5))) | {"status":"PASS_THEOREM_CERTIFICATE","dim_C":100,"square_algebra_dimension":100,"pointed_child_dimension":1,"witness":"product of canonical center Lagrangians; only dimensions/restrictions checked here","exchange_equivariance":"canonical factor swap"} |

Machine-readable table: `results/B14.json`.

## B15 — Invertible-only condensation can do the whole job — REFUTED

**GUESS.** The two-layer routine can always use only condensates of invertible anyons.

**Smallest case drawn.** D(A5)^2

**Verdict.** D(A5) has exactly one invertible simple (A5 is perfect and centerless). So does its square. No nontrivial invertible condensate exists, but an electric Lagrangian does.

**Literature anchors.** DW, Natale-core. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| D(S3) | {"invertibles":2,"square_invertibles":4,"electric_A_dimension":6,"only_invertibles_routine_blocked":false} |
| D(D8) | {"invertibles":8,"square_invertibles":64,"electric_A_dimension":8,"only_invertibles_routine_blocked":false} |
| D(Q8) | {"invertibles":8,"square_invertibles":64,"electric_A_dimension":8,"only_invertibles_routine_blocked":false} |
| D(A4) | {"invertibles":3,"square_invertibles":9,"electric_A_dimension":12,"only_invertibles_routine_blocked":false} |
| D(A5) | {"invertibles":1,"square_invertibles":1,"electric_A_dimension":60,"only_invertibles_routine_blocked":true} |

Machine-readable table: `results/B15.json`.

## B16 — Galois transport of condensation — KNOWN

**GUESS.** Algebraic Galois base change commutes with forming local modules for a connected etale algebra.

**Smallest case drawn.** Fibonacci x reverse -> Vec, then its Yang-Lee conjugate

**Verdict.** Transport the multiplication, unit, braiding and separability idempotent; polynomial identities remain identities. Unitarity and positive spherical dimensions are not preserved.

**Literature anchors.** base-change. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| Fibonacci x reverse | {"algebra":"1 + tau x tau","spherical_dim_A":"-z**6 + z**4 + 3","parent_spherical_D":"-5*z**6 + 5*z**4 + 10","child":"Vec","pass":true} |
| Yang-Lee x reverse | {"algebra":"1 + tau x tau","spherical_dim_A":"z**6 - z**4 + 2","parent_spherical_D":"5*z**6 - 5*z**4 + 5","child":"Vec","pass":true} |

Machine-readable table: `results/B16.json`.

## B17 — Zesting preserves condensation choices — REFUTED

**GUESS.** Changing the associative/ribbon zesting while preserving fusion rules leaves the condensate graph unchanged.

**Smallest case drawn.** Toric code and double semion

**Verdict.** The same fusion group has two versus one Lagrangian subgroups. Full associator/braiding data matter.

**Literature anchors.** zesting, pointed-classification. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| D^0(Z2) | {"fusion_group":"Z2 x Z2","Lagrangian_subgroups":[[[0,0],[0,1]],[[0,0],[1,0]]],"number":2} |
| D^1(Z2) | {"fusion_group":"Z2 x Z2","Lagrangian_subgroups":[[[0,0],[0,1]]],"number":1} |

Machine-readable table: `results/B17.json`.

## B18 — Noise equals coherent condensation — REFUTED

**GUESS.** Nonselective Wilson-loop dephasing is the same physical operation as coherent projection to the vacuum channel.

**Smallest case drawn.** A toric-code logical ground-space state |++>

**Verdict.** Dephasing gives a mixed state of rank 2 and purity 1/2; selective projection gives rank 1 and purity 1. This refutes equality of channels, not any proposed classification of mixed-state topological order.

**Literature anchors.** elementary-channel-calculation. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| nonselective dephasing | {"density_matrix":[["1/4","1/4","0","0"],["1/4","1/4","0","0"],["0","0","1/4","1/4"],["0","0","1/4","1/4"]],"rank":2,"purity":"1/2"} |
| selective projection | {"density_matrix":[["1/2","1/2","0","0"],["1/2","1/2","0","0"],["0","0","0","0"],["0","0","0","0"]],"rank":1,"purity":"1"} |

Machine-readable table: `results/B18.json`.

## B19 — The local child determines its wall — REFUTED

**GUESS.** Two condensations in the same bulk with the same local child have tensor-equivalent boundary excitation categories.

**Smallest case drawn.** D(S3): electric and magnetic Lagrangian boundaries

**Verdict.** The two boundaries have local child Vec but boundary categories Vec_S3 (rank 6) and Rep(S3) (rank 3). Wall spectra carry information absent from the local child.

**Literature anchors.** Morita-centers, DW. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| electric boundary | {"bulk":"D(S3)","dim_A":6,"local_child":"Vec","wall":"Vec_S3","wall_rank":6,"wall_dimensions":[1,1,1,1,1,1]} |
| magnetic boundary | {"bulk":"D(S3)","dim_A":6,"local_child":"Vec","wall":"Rep(S3)","wall_rank":3,"wall_dimensions":[1,1,2]} |

Machine-readable table: `results/B19.json`.

## B20 — Conformal embeddings are just simple-current gauging — REFUTED

**GUESS.** Every conformal-embedding condensation algebra is a sum of invertible parent objects.

**Smallest case drawn.** SU(2)_10 subset SO(5)_1

**Verdict.** The E6 algebra is 0+6 with d_6=2+sqrt(3). The SU(3)_5 E5 algebra is another noninvertible example.

**Literature anchors.** KO-ADE, SU3-modular-invariants. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| SU(2)_10 | {"algebra_labels":[0,6],"dim_A":"-z**12 + 2*z**4 + 3","child_rank":3,"all_summands_invertible":false} |
| SU(2)_28 | {"algebra_labels":[0,10,18,28],"dim_A":"-2*z**28 - 4*z**24 - 2*z**20 + 2*z**16 + 4*z**12 + 6*z**8 + 6*z**4 + 6","child_rank":2,"all_summands_invertible":false} |
| SU(3)_5 | {"algebra_labels":[[0,0],[2,2]],"dim_A":"-2*z**10 + 2*z**6 + 2*z**2 + 4","child_rank":6,"all_summands_invertible":false} |
| SU(3)_3 | {"algebra_labels":[[0,0],[3,0],[0,3]],"dim_A":"3","child_rank":4,"all_summands_invertible":true} |
| SU(3)_9 | {"algebra_labels":[[0,0],[9,0],[0,9],[4,4],[4,1],[1,4]],"dim_A":"-12*z**18 + 24*z**6 + 24","child_rank":3,"all_summands_invertible":false} |
| SU(2)_6^2 | {"algebra_labels":[[0,0],[2,4],[4,2],[6,6]],"dim_A":"-4*z**12 + 4*z**4 + 8","child_rank":3,"all_summands_invertible":false} |

Machine-readable table: `results/B20.json`.

## B21 — Ring canon predicts the operation graph — REFUTED

**GUESS.** Fusion coefficients alone determine which condensations and gauging outputs are physically available.

**Smallest case drawn.** All Ising twists and the toric-code/double-semion pair

**Verdict.** The canon checks 115 associative based rings, not algebras in categories. Ising twists share one N; toric code and double semion share one N but have different Lagrangian counts.

**Literature anchors.** input-canon, DW. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| rank 1 | {"rings_checked":1,"categorification_inferred":false,"condensation_inferred":false} |
| rank 2 | {"rings_checked":2,"categorification_inferred":false,"condensation_inferred":false} |
| rank 3 | {"rings_checked":4,"categorification_inferred":false,"condensation_inferred":false} |
| rank 4 | {"rings_checked":10,"categorification_inferred":false,"condensation_inferred":false} |
| rank 5 | {"rings_checked":16,"categorification_inferred":false,"condensation_inferred":false} |
| rank 6 | {"rings_checked":39,"categorification_inferred":false,"condensation_inferred":false} |
| rank 7 | {"rings_checked":43,"categorification_inferred":false,"condensation_inferred":false} |
| Ising(1),...,Ising(15) | {"distinct_twist_choices":8,"same_N":true} |
| toric code vs double semion | {"same_N":true,"Lagrangian_counts":[2,1]} |

Machine-readable table: `results/B21.json`.

## B22 — Remove weak integrality from the two-layer routine — REFUTED

**GUESS.** Every UMTC has a pointed local child after condensing an algebra in two identical layers.

**Smallest case drawn.** Fibonacci^2; SU(2)_6 supplies a finite four-layer comparison

**Verdict.** Fibonacci^2 has no nonunit boson and is not pointed. SU(2)_6^2 supplies a second obstruction: its central charge has order 16, whereas pointed categories have charge order dividing 8. The checked SO(9)_1 embedding gives a four-layer route for SU(2)_6.

**Literature anchors.** DNO-Witt, orthogonal-level-rank. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| Fibonacci^2 | {"twist_exponents":["0","2/5","2/5","4/5"],"nontrivial_etale_algebra_possible":false,"pointed":false} |
| SU(2)_6^2 | {"D_single":"-8*z**12 + 8*z**4 + 16","xi_square":"-z**2","xi_square_power8":"-1","pointed_child_possible":false} |
| SU(2)_6^2 -> SO(9)_1 | {"algebra_support":[[0,0],[2,4],[4,2],[6,6]],"algebra_dimension":"-4*z**12 + 4*z**4 + 8","boundary_rank":12,"local_rank":3,"local_twists":["0","1/2","9/16"]} |
| SU(2)_6^4 -> Metric(Z4,a=1) | {"route":"apply the above embedding to each pair, then condense the diagonal Ising(9) fermion","pointed_rank":4} |
| SU(2)_10^2 | {"route":"E6 condensation in each copy, then the diagonal Ising(5) fermion","pointed_rank":4,"weak_integrality_necessary_for_every_individual_input":false} |

Machine-readable table: `results/B22.json`.

## B23 — Thermal switch for the minimal abelianization layer count — SURVIVES

**GUESS.** For a weakly integral UMTC C, let ell_ab(C) be the least positive m such that C^m admits a connected etale algebra with pointed local modules. Then ell_ab(C)=1 if xi(C)^8=1, and ell_ab(C)=2 if xi(C)^8=-1.

**Smallest case drawn.** SU(2)_4 has xi^8=1 and needs one layer; Ising has xi^8=-1 and needs two

**Verdict.** Exact thermal phases and explicit algebras agree on every in-domain fixture. This is a sharper operational reformulation of the weakly-integral Witt-containment question, not a certified new conjecture. The known WGT case follows from Natale's core theorem. B14 is the weaker two-layer consequence, not an independent second flagship.

**Literature anchors.** Natale-core, Natale-Witt, ENO-WGT-question, DNO-Witt. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.

| Exact case | Recorded exact test data |
|---|---|
| SU(2)_1 | {"status":"PASS","dim_C":2,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":2,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| SU(2)_2 | {"status":"PASS","dim_C":4,"xi_power8":-1,"predicted_min_layers":2,"witness_algebra_dimension":2,"pointed_child_dimension":4,"witness":"Ising(3) diagonal fermion","minimality":"xi^8=-1 forbids a pointed one-layer child"} |
| SU(2)_3 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_4 | {"status":"PASS","dim_C":12,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":2,"pointed_child_dimension":3,"witness":"0+4 simple-current algebra","minimality":"positive layer counts start at 1"} |
| SU(2)_5 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_6 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_7 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_8 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_9 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_10 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_11 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_12 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_13 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_14 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_15 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_16 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_18 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_20 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_24 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(2)_28 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SO(3)_3 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SO(3)_5 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SO(3)_7 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SO(3)_9 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| Fibonacci | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| Yang-Lee | {"status":"OUTSIDE_HYPOTHESIS","reason":"nonunitary and not weakly integral"} |
| Fibonacci^2 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(3)_1 | {"status":"PASS","dim_C":3,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":3,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| SU(3)_2 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(3)_3 | {"status":"PASS","dim_C":36,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":3,"pointed_child_dimension":4,"witness":"Z3 regular algebra -> SO(8)_1","minimality":"positive layer counts start at 1"} |
| SU(3)_4 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(3)_5 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| SU(3)_9 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| Ising(1) | {"status":"PASS","dim_C":4,"xi_power8":-1,"predicted_min_layers":2,"witness_algebra_dimension":2,"pointed_child_dimension":4,"witness":"1 + psi x psi","minimality":"xi^8=-1 forbids a pointed one-layer child"} |
| Ising(3) | {"status":"PASS","dim_C":4,"xi_power8":-1,"predicted_min_layers":2,"witness_algebra_dimension":2,"pointed_child_dimension":4,"witness":"1 + psi x psi","minimality":"xi^8=-1 forbids a pointed one-layer child"} |
| Ising(5) | {"status":"PASS","dim_C":4,"xi_power8":-1,"predicted_min_layers":2,"witness_algebra_dimension":2,"pointed_child_dimension":4,"witness":"1 + psi x psi","minimality":"xi^8=-1 forbids a pointed one-layer child"} |
| Ising(7) | {"status":"PASS","dim_C":4,"xi_power8":-1,"predicted_min_layers":2,"witness_algebra_dimension":2,"pointed_child_dimension":4,"witness":"1 + psi x psi","minimality":"xi^8=-1 forbids a pointed one-layer child"} |
| Ising(9) | {"status":"PASS","dim_C":4,"xi_power8":-1,"predicted_min_layers":2,"witness_algebra_dimension":2,"pointed_child_dimension":4,"witness":"1 + psi x psi","minimality":"xi^8=-1 forbids a pointed one-layer child"} |
| Ising(11) | {"status":"PASS","dim_C":4,"xi_power8":-1,"predicted_min_layers":2,"witness_algebra_dimension":2,"pointed_child_dimension":4,"witness":"1 + psi x psi","minimality":"xi^8=-1 forbids a pointed one-layer child"} |
| Ising(13) | {"status":"PASS","dim_C":4,"xi_power8":-1,"predicted_min_layers":2,"witness_algebra_dimension":2,"pointed_child_dimension":4,"witness":"1 + psi x psi","minimality":"xi^8=-1 forbids a pointed one-layer child"} |
| Ising(15) | {"status":"PASS","dim_C":4,"xi_power8":-1,"predicted_min_layers":2,"witness_algebra_dimension":2,"pointed_child_dimension":4,"witness":"1 + psi x psi","minimality":"xi^8=-1 forbids a pointed one-layer child"} |
| Metric(Z2,a=1) | {"status":"PASS","dim_C":2,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":2,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z2,a=3) | {"status":"PASS","dim_C":2,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":2,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z3,a=1) | {"status":"PASS","dim_C":3,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":3,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z3,a=2) | {"status":"PASS","dim_C":3,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":3,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z4,a=1) | {"status":"PASS","dim_C":4,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":4,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z4,a=3) | {"status":"PASS","dim_C":4,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":4,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z4,a=5) | {"status":"PASS","dim_C":4,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":4,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z4,a=7) | {"status":"PASS","dim_C":4,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":4,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z5,a=1) | {"status":"PASS","dim_C":5,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":5,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z5,a=2) | {"status":"PASS","dim_C":5,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":5,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z5,a=3) | {"status":"PASS","dim_C":5,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":5,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z5,a=4) | {"status":"PASS","dim_C":5,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":5,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z6,a=1) | {"status":"PASS","dim_C":6,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":6,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z6,a=5) | {"status":"PASS","dim_C":6,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":6,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z6,a=7) | {"status":"PASS","dim_C":6,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":6,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z6,a=11) | {"status":"PASS","dim_C":6,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":6,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z7,a=1) | {"status":"PASS","dim_C":7,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":7,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z7,a=2) | {"status":"PASS","dim_C":7,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":7,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z7,a=3) | {"status":"PASS","dim_C":7,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":7,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z7,a=4) | {"status":"PASS","dim_C":7,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":7,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z7,a=5) | {"status":"PASS","dim_C":7,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":7,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z7,a=6) | {"status":"PASS","dim_C":7,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":7,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z8,a=1) | {"status":"PASS","dim_C":8,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":8,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z8,a=3) | {"status":"PASS","dim_C":8,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":8,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z8,a=5) | {"status":"PASS","dim_C":8,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":8,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z8,a=7) | {"status":"PASS","dim_C":8,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":8,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z8,a=9) | {"status":"PASS","dim_C":8,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":8,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z8,a=11) | {"status":"PASS","dim_C":8,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":8,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z8,a=13) | {"status":"PASS","dim_C":8,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":8,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z8,a=15) | {"status":"PASS","dim_C":8,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":8,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z9,a=1) | {"status":"PASS","dim_C":9,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":9,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z9,a=2) | {"status":"PASS","dim_C":9,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":9,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z9,a=4) | {"status":"PASS","dim_C":9,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":9,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z9,a=5) | {"status":"PASS","dim_C":9,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":9,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z9,a=7) | {"status":"PASS","dim_C":9,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":9,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z9,a=8) | {"status":"PASS","dim_C":9,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":9,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z10,a=1) | {"status":"PASS","dim_C":10,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":10,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z10,a=3) | {"status":"PASS","dim_C":10,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":10,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z10,a=7) | {"status":"PASS","dim_C":10,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":10,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z10,a=9) | {"status":"PASS","dim_C":10,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":10,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z10,a=11) | {"status":"PASS","dim_C":10,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":10,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z10,a=13) | {"status":"PASS","dim_C":10,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":10,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z10,a=17) | {"status":"PASS","dim_C":10,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":10,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z10,a=19) | {"status":"PASS","dim_C":10,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":10,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z11,a=1) | {"status":"PASS","dim_C":11,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":11,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z11,a=2) | {"status":"PASS","dim_C":11,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":11,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z11,a=3) | {"status":"PASS","dim_C":11,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":11,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z11,a=4) | {"status":"PASS","dim_C":11,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":11,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z11,a=5) | {"status":"PASS","dim_C":11,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":11,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z11,a=6) | {"status":"PASS","dim_C":11,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":11,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z11,a=7) | {"status":"PASS","dim_C":11,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":11,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z11,a=8) | {"status":"PASS","dim_C":11,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":11,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z11,a=9) | {"status":"PASS","dim_C":11,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":11,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Metric(Z11,a=10) | {"status":"PASS","dim_C":11,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":11,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^0(Z2) | {"status":"PASS","dim_C":4,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":4,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^1(Z2) | {"status":"PASS","dim_C":4,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":4,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^0(Z3) | {"status":"PASS","dim_C":9,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":9,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^1(Z3) | {"status":"PASS","dim_C":9,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":9,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^2(Z3) | {"status":"PASS","dim_C":9,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":9,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^0(Z4) | {"status":"PASS","dim_C":16,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":16,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^1(Z4) | {"status":"PASS","dim_C":16,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":16,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^2(Z4) | {"status":"PASS","dim_C":16,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":16,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^3(Z4) | {"status":"PASS","dim_C":16,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":16,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^0(Z5) | {"status":"PASS","dim_C":25,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":25,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^1(Z5) | {"status":"PASS","dim_C":25,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":25,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^2(Z5) | {"status":"PASS","dim_C":25,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":25,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^3(Z5) | {"status":"PASS","dim_C":25,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":25,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^4(Z5) | {"status":"PASS","dim_C":25,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":25,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^0(Z6) | {"status":"PASS","dim_C":36,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":36,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^1(Z6) | {"status":"PASS","dim_C":36,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":36,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^2(Z6) | {"status":"PASS","dim_C":36,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":36,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^3(Z6) | {"status":"PASS","dim_C":36,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":36,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^4(Z6) | {"status":"PASS","dim_C":36,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":36,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D^5(Z6) | {"status":"PASS","dim_C":36,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":36,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| D(S3) | {"status":"PASS","dim_C":36,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":6,"pointed_child_dimension":1,"witness":"electric Lagrangian","minimality":"positive layer counts start at 1"} |
| D(D8) | {"status":"PASS","dim_C":64,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":8,"pointed_child_dimension":1,"witness":"electric Lagrangian","minimality":"positive layer counts start at 1"} |
| D(Q8) | {"status":"PASS","dim_C":64,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":8,"pointed_child_dimension":1,"witness":"electric Lagrangian","minimality":"positive layer counts start at 1"} |
| D(A4) | {"status":"PASS","dim_C":144,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":12,"pointed_child_dimension":1,"witness":"electric Lagrangian","minimality":"positive layer counts start at 1"} |
| D(A5) | {"status":"PASS","dim_C":3600,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":60,"pointed_child_dimension":1,"witness":"electric Lagrangian","minimality":"positive layer counts start at 1"} |
| Rep(Z2) | {"status":"OUTSIDE_HYPOTHESIS","reason":"symmetric, not modular"} |
| Rep(S3) | {"status":"OUTSIDE_HYPOTHESIS","reason":"symmetric, not modular"} |
| Rep(D8) | {"status":"OUTSIDE_HYPOTHESIS","reason":"symmetric, not modular"} |
| Rep(Q8) | {"status":"OUTSIDE_HYPOTHESIS","reason":"symmetric, not modular"} |
| Ising(1)^2 | {"status":"PASS","dim_C":16,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":2,"pointed_child_dimension":4,"witness":"diagonal fermion","minimality":"positive layer counts start at 1"} |
| SU(2)_4^2 | {"status":"PASS","dim_C":144,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":4,"pointed_child_dimension":9,"witness":"product of the two simple-current algebras","minimality":"positive layer counts start at 1"} |
| SU(2)_6^2 | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| Fibonacci x Fibonacci^rev | {"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"} |
| Yang-Lee x Yang-Lee^rev | {"status":"OUTSIDE_HYPOTHESIS","reason":"nonunitary and not weakly integral"} |
| Semion^2 | {"status":"PASS","dim_C":4,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":4,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Three-fermion | {"status":"PASS","dim_C":4,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":4,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Three-fermion^2 | {"status":"PASS","dim_C":16,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":1,"pointed_child_dimension":16,"witness":"already pointed","minimality":"positive layer counts start at 1"} |
| Z(TY(Z2,chi=standard,tau=1/sqrt(2))) | {"status":"PASS_THEOREM_CERTIFICATE","dim_C":16,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":4,"pointed_child_dimension":1,"witness":"canonical center Lagrangian (theorem certificate)","minimality":"positive layer counts start at 1"} |
| Z(TY(Z2,chi=standard,tau=-1/sqrt(2))) | {"status":"PASS_THEOREM_CERTIFICATE","dim_C":16,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":4,"pointed_child_dimension":1,"witness":"canonical center Lagrangian (theorem certificate)","minimality":"positive layer counts start at 1"} |
| Z(TY(Z3,chi=standard,tau=1/sqrt(3))) | {"status":"PASS_THEOREM_CERTIFICATE","dim_C":36,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":6,"pointed_child_dimension":1,"witness":"canonical center Lagrangian (theorem certificate)","minimality":"positive layer counts start at 1"} |
| Z(TY(Z3,chi=standard,tau=-1/sqrt(3))) | {"status":"PASS_THEOREM_CERTIFICATE","dim_C":36,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":6,"pointed_child_dimension":1,"witness":"canonical center Lagrangian (theorem certificate)","minimality":"positive layer counts start at 1"} |
| Z(TY(Z4,chi=standard,tau=1/sqrt(4))) | {"status":"PASS_THEOREM_CERTIFICATE","dim_C":64,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":8,"pointed_child_dimension":1,"witness":"canonical center Lagrangian (theorem certificate)","minimality":"positive layer counts start at 1"} |
| Z(TY(Z4,chi=standard,tau=-1/sqrt(4))) | {"status":"PASS_THEOREM_CERTIFICATE","dim_C":64,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":8,"pointed_child_dimension":1,"witness":"canonical center Lagrangian (theorem certificate)","minimality":"positive layer counts start at 1"} |
| Z(TY(Z5,chi=standard,tau=1/sqrt(5))) | {"status":"PASS_THEOREM_CERTIFICATE","dim_C":100,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":10,"pointed_child_dimension":1,"witness":"canonical center Lagrangian (theorem certificate)","minimality":"positive layer counts start at 1"} |
| Z(TY(Z5,chi=standard,tau=-1/sqrt(5))) | {"status":"PASS_THEOREM_CERTIFICATE","dim_C":100,"xi_power8":1,"predicted_min_layers":1,"witness_algebra_dimension":10,"pointed_child_dimension":1,"witness":"canonical center Lagrangian (theorem certificate)","minimality":"positive layer counts start at 1"} |

Machine-readable table: `results/B23.json`.

## Limits that affect interpretation

All B14 positive cases lie in families covered by existing theory. There is no independently tested non-WGT weakly integral category. A failed search for one would not add evidence. The ring canon supplies no test of B14's algebra-existence claim.

SU(3)_9 has only the conformal local blocks checked. TY uses its standard construction and verifies a Fourier associator block; it does not replay every pentagon. The exotic fixtures are dimension controls only. These gaps are explicit in `results/coverage.json`.
