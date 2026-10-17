**No qualified flagship:** 17 cards, comprising 11 REFUTED, 5 KNOWN, and 1 UNRESOLVED.

- **B801 REFUTED:** \(C_5\) gives three unmarked gauging outputs, not five.
- **B802 REFUTED:** Gauging-output counts exceed every fixed polynomial in group order, even after Morita identifications.
- **B803 REFUTED:** Type-III twisting changes \(C_2^3\) double dimensions from \(1^{64}\) to \(1^8,2^{14}\).
- **B804 REFUTED:** Cyclic twisting changes the \(C_3\) output fusion group from \(C_3^2\) to \(C_9\).
- **B805 REFUTED:** Only 28 of 64 toric-code fractionalizations for \(C_2^2\) are unobstructed.
- **B806 REFUTED:** Associative zesting need not admit a braiding.
- **B807 REFUTED:** Centering does not commute with zesting; ranks become 64 versus 22.
- **B808 REFUTED:** Double semion shows centering need not produce a fiber functor.
- **B809 KNOWN:** The center of a group extension is a gauging of the neutral center.
- **B810 KNOWN:** Crossed zesting exhausts extensions with a fixed Picard homomorphism.
- **B811 REFUTED:** Zesting and Galois transport cannot connect the rank-three and rank-four extensions of sVec.
- **B812 REFUTED:** Schopieray’s integral rank-five category \(K\) has no minimal extension.
- **B813 KNOWN:** Relative stacking cancels the extension obstruction at its cohomological order.
- **B814 REFUTED:** The Yang–Lee center remains nonunitarizable.
- **B815 KNOWN:** Cyclic actions have no remaining \(H^4\) obstruction after the preceding obstruction vanishes.
- **B816 UNRESOLVED:** Every integral super-modular category has exactly eight integral minimal extensions.
- **B817 KNOWN:** Odd-dimensional modular categories of rank at most 23 are pointed.

The unqualified B816 question reduces to existence of **one integral minimal extension**. Its equality case is sVec: eight pointed extensions and eight Ising extensions. Ostrik–Yu already settle the entire weakly group-theoretical range. Unrestricted novelty and the smallest open case remain unestablished.

**Most likely kill:** an integral super-modular category whose extension defects have dimensions in \(\mathbb Z\sqrt n\), with square-free \(n\notin\{1,2\}\). This would require leaving the known weakly group-theoretical range. \(TY(C_6)\) supplies a fusion-level \(\sqrt6\) witness, but has no braiding.

Exact checks passed in **instrMCPdev**: 1,829 cyclic twists, 165 group presentations, 1,478 electric-wall records, 379 magnetic quotients, and all 115 input rings. Arbitrary-power and shared-parity fiber-product analyses are recorded. The computational corpus is **not exhaustive SmallGroups coverage**; the all-group argument covers B816’s already-known range. Twenty primary PDFs were retrieved. All 28 input files remain unchanged.

Deliverables: [CARDS.md](CARDS.md), [FLAGSHIP.tex](FLAGSHIP.tex), and [reproduction instructions](README.txt). TeX source checks passed; PDF compilation timed out.