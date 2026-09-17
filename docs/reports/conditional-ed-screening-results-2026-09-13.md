# Conditional ED screening on frozen spectra

The [registered question](autonomous-construction-and-ed-screening-protocol-2026-09-13.md#ed-screening-question)
exposes a real interface defect: the comparison's `comparison_eligible` flag
required the blind allocation heuristic to have selected a prefix, and also
required state precision for an energy comparison. Neither condition is a
necessary prerequisite for examining a proposed multiplicity on an already
supported ordered spectrum. A target can help formulate this question without
establishing its answer.

## Implemented change

The existing `target-comparison.compare_quantity` now returns a conditional
spectral view of the predicted multiplicity. It separates internal splitting,
the gap above the prefix, ordered-spectrum support, state precision, geometric
applicability and the original allocation decision. New records omit the
misleading eligibility flag. Historical records remain immutable and reopen
with their original meaning; they are not reminted.

The same operation accepts an original frozen size analysis. It examines the
predicted prefix in every registered instance, even if that blind size analysis
selected other prefixes. It keeps unavailable instances and separate boundary
conditions, requires unchanged physical definitions and couplings, and binds
the original plans, spectra, arrays and size analysis. Every competing prefix
remains available in the original catalogue. The view adds no fit, asymptotic
assumption or claim that different widths approach the same limit.

Initial numerical inputs, allocation and blind history remain unchanged.
Comparison cannot submit a job or measure a state. A later calculation directed
by a hypothesis would require explicit exposure and a separate analysis; this
increment does not implement or disguise that route. The comparison brief now
explains the distinction between a blind allocation heuristic and a test of a
proposed manifold. No fixed model family, size sequence or numerical acceptance
score is introduced.

## Qualification

All 51 affected study/handoff tests pass. New controls cover a complete spectrum
whose proposed four-state prefix fails the allocation ratio, a misleading
two-state hypothesis, missing exterior levels, an unreturned prefix, omitted
ordered-index support, a restricted sector, incompatible geometry and an
excited-cluster cut. They do not label the finite spectral control topological.
A real tiny numerical study preserves a previously unselected prefix and an
unavailable size through comparison and public reopening, without changing
the original study bytes or rerunning ED.

The actual assembled control's completed prediction-aware comparison reopens
through its public reader. A fresh deterministic comparison consumes the same
frozen data and strict pointed-V4 prediction. Its original numerical size study
requested `q = 1, 2, 4`; none of its seven spectra selected four as a blind
allocation candidate. The new view nevertheless reports:

| Instance | Four-state internal splitting | Exterior gap | Scope |
| --- | ---: | ---: | --- |
| Periodic 2x2 | 10.845715 | 3.229670 | Supported finite energies |
| Periodic 3x2 | 9.646066 | 1.075626 | Supported finite energies |
| Periodic 4x2 | 8.517107 | 2.056736 | Supported finite energies |
| Periodic 3x3 | 9.505725 | 0 | Prefix cuts an excited cluster |
| Periodic 6x2 | 7.259716 | 2.327880 | Supported finite energies |
| Periodic 4x3 | 8.351788 | 1.126631 | Supported finite energies |
| Open 4x3 | 8.566034 | 0.915601 | Torus prediction inapplicable |

These are the retained square transverse-field Ising control at field -5,
not newly proposed topological models. Large internal splittings and a positive
gap after four states do not identify a four-dimensional ground manifold.
The unchanged input includes unfavorable and inapplicable observations. Zero
new numerical jobs run, and every original comparison file remains byte-identical.
This is deterministic reanalysis, not a new blind or actual-model study.

## Scientific and release limits

ED screening can support further study, expose counterevidence, or remain
inconclusive at its accessible scales. A resource limit, failed heuristic,
requested multiplicity or isolated positive finite gap alone does not justify
scientific rejection or phase admission. Expected multiplicity is useful after
the initial evidence freezes; complete category data need not enter the solver.
Coverage, finite-size effects and competing physical explanations still need
their own analysis. Useful physical scaling and autonomous construction remain
the separate [roadmap milestones](../ROADMAP.md#parallel-category-to-lattice-development).
