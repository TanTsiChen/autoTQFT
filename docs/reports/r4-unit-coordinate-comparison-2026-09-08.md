# R4 full unit-coordinate reduction: proof and bounded comparison

Work key: `r4-unit-coordinates-b0zGJ6`; immutable solver source `8a2fcf38`.
The subject is the same complete localized R4_005 presentation, following
all 44 independently replayed eliminations. This is not a different ring,
selected equation batch or resumed partial basis.

## Complete algebra, including nonzero conditions

Existing Toric machinery maps the 24 proved unit coordinates modulo their
rank-19 relation lattice to five free unit coordinates. All Smith factors
and constants are one. Every one of the 5,273 residual generators is transported.

| Complete presentation | Variables | Generators | Terms | Maximum degree |
| --- | ---: | ---: | ---: | ---: |
| After the 44 exact eliminations | 79 | 5,273 | 24,819 | 110 |
| Unit-coordinate presentation | 60 | 5,125 | 24,470 | 73 |

The candidate basis input additionally has one inverse variable and
`z * product(five free units) - 1`: 61 variables and 5,126 generators.
Omitting this equation would admit spurious zero components.

An independent Python/Fraction replay checks the entire transported ideal,
not samples or zero sets. Independent integer Smith decomposition verifies
the saturated rank-19 relation lattice. The 24-by-5 exponent map annihilates
those relations and has an integer left inverse. Its kernel is exactly the
relation lattice. Nonunit coordinates remain bijective. Thus the Laurent
coordinate change induces an isomorphism of localized quotient algebras,
preserving nilpotents and scheme multiplicity. Of all input generators, 50
map to zero; the rest yield exactly the 5,125 distinct nonzero generators.
Only proved unit monomials and nonzero rational constants are divided out.

Missing residual, incorrect map and missing nonzero-condition controls reject;
nilpotent and zero-component controls preserve their algebra. Independent replay
takes 0.562 seconds. Coordinate reduction takes 2.824 seconds; fresh elimination
plus coordinates takes 18.36 reported wall seconds with 2,201,616,384-byte peak
RSS and zero swaps. The first preparation attempt stopped at an obsolete
external-script serialization call after elimination; its failed log remains.
The correction uses the existing public codec, not a restored private wrapper.

## Full-system basis comparison

One worker runs the two QQ/degrevlex/std arms serially, with a 90-second
preparation bound and 300-second monotonic basis bound per arm. A declared
34-GiB group ceiling allows modest overrun of the approximately 32-GB design
budget with host headroom; neither arm reaches it. A real native-protocol
and failing-observer preflight passes. No partial state is reused.

| Arm | Preparation seconds | Whole monotonic seconds | Sampled group peak RSS |
| --- | ---: | ---: | ---: |
| Original 79-variable system | 6.783 | 306.965 | 2,271,510,528 bytes |
| Complete unit-coordinate system | 7.424 | 307.430 | 17,141,235,712 bytes |

Both end at the declared basis-time limit without a returned basis. Both expose
real native activity. Last observed critical-pair queues are 397,477 and 3,000;
the latter reports leading-term degree 17. These are changing internal states
of different presentations, **not comparable completion percentages or ETAs**.
No solver-time winner, generic R4 verdict, gauge-cover closure or default
promotion follows. Fewer input variables and lower degree did not guarantee a
smaller evolving basis; the candidate uses substantially more memory, still
within the intended budget.

The experiment and its one watcher are terminal. The next R4 unit should
investigate coefficient/basis growth and alternate exact coordinate or
elimination choices on this whole ideal before another solver comparison.
This result does not justify an unbounded rerun or a new batch-size sweep.
Persistent campaign control/native-channel issue 21 remains a separate launch
prerequisite; these one-shot arms used separate result files.
