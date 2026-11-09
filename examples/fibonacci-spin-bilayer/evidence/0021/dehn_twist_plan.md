# A separately authorized twist experiment for this Hamiltonian

**Status:** construction specification, not executed, not an assertion of a gapped modular path. No path Hamiltonian has inherited the present spectrum. No site-shear permutation was applied to a saved state in this inquiry.

## Target, signs, and concrete Hamiltonian family

Let a=(3,0), b=(0,3), with intersection a·b=+1. Define the desired endpoint identification R by the lifted, orientation-preserving map F+(x,y)=(x+y,y); it sends (a,b) to (a,a+b). Both factors on each rung move together. There are no fermion signs or imposed onsite spin rotations. Its inverse is F-(x,y)=(x-y,y). Let P± be the corresponding active factor unitaries, once independently validated. In the maintained `vectors.permute` convention, output at (x,y,layer) for P+ receives input at (x-y,y,layer), reduced modulo three. This is an endpoint-identification specification, **not** permission to call an arbitrary permutation a measured twist.

A concrete candidate local re-bonding family on the fixed factor Hilbert space is

    H(t) = (1-t) H0 + t Hminus,   0 <= t <= 1,
    Hminus = P- H0 P-†,          R = P+.

Equivalently, replace every lifted offset (dx,dy) in a second copy of the entire physical definition by (dx-dy,dy), then interpolate the two complete occurrence lists. The endpoint covariance to check is R H(1) R† = H(0). The algebraic closure uses R, not R†. The positive homology convention is assigned to this specified R; matching a future measured holonomy to T rather than T inverse still requires the *marked physical deformation* to realize this convention, not just matching a matrix label. Reversing the path with the inverse identification should give the inverse holonomy in the same frame.

This family is Hermitian, SU(2)-invariant and translation-invariant by construction, retains all eight states/rung, and has zero field and charges=[]. It is a candidate microscopic shear interpolation, not an automatically physical Dehn twist. The original contract specifies graph couplings, not a distance-dependent constitutive law. Its interpretation as a shear must be supplied by a lifted local re-bonding/marked-torus construction and verified to remain in the same isolated low-space regime. A convex combination alone does not prove that premise. Simply changing lattice vectors while leaving the spin matrix unchanged is not this experiment and would supply no measured deformation.

### Every interaction is moved, including orientation and multiplicities

In E0 units the initial H is exactly

    sum_A,NN S_i.S_j + (1/2) sum_A,NNN S_i.S_j
    + (3/20) sum_A,T S_i.(S_j cross S_k)
    + sum_B,NN s_i.s_j + sum_B,T s_i.(s_j cross s_k)
    + (1/16) sum_p sum_{u,v in p} S_u.s_v.

For the inverse-shear endpoint:

| Original lifted object | Endpoint object |
|---|---|
| NN offset (1,0) | (1,0) |
| NN offset (0,1) | (-1,1) |
| A NNN offset (1,1) | (0,1) |
| A NNN offset (1,-1) | (2,-1) |
| Square (a,b,c,d)=((0,0),(1,0),(1,1),(0,1)) | ((0,0),(1,0),(0,1),(-1,1)) |

Translate each lifted occurrence over all nine original anchors. F- permutes these anchors modulo three. Preserve all 18 NN occurrences per layer and 18 A NNN occurrences, not only their distinct reduced endpoint pairs. For each layer preserve the four **ordered** triangles per square (a,c,b), (a,d,c), (a,d,b), (b,d,c), with their original six signed Cartesian products, coefficients 3/20 for A and 1 for B. Determinant(F-)=+1 preserves clockwise orientation on the lift. Reducing positions modulo three or sorting vertices must not be allowed to flip the scalar-chirality sign.

Move the whole interlayer square domain, including all four A and four B corner slots. Its 16 ordered A/B corner pairs, including coincident-rung pairs, each retain coefficient 1/16. Do not keep the old square kernel while shearing only mother bonds. At intermediate t both complete original and sheared square families occur with weights (1-t)/16 and t/16, respectively. There is no projection to a rung spin, subtraction of uniform exchange, extra counterterm, or truncation of terms. The original definition has 1,026 Cartesian occurrences; the unsimplified interior family has two copies (up to 2,052). Any combining of identical operator products must retain an occurrence-to-coefficient audit.

These lifted supports have bounded finite range (some sheared separations reach sqrt(5) a0). On a 3x3 torus that is not a separation-of-scales argument. A physical justification must retain the marked cycles across seams and explain the local rebonding, not infer locality from reduced endpoint distances alone.

## Validation before state preparation

1. Generate ordinary finite physical definitions for the two endpoint lists and each interpolation node, retaining lifted members, Cartesian signs, units, multiplicities and hashes. Do not edit the supplied definition in place.
2. Check termwise endpoint covariance, Hermiticity, total-spin conservation, translations and the exact factor order. Test independent Cartesian matrix elements/local products, especially triangles and the full square interaction. Check that the path is not constant/retraced in H with identity identification. No C4 equivalence is assumed at interior t.
3. Establish the active P± convention on small product vectors and verify P+P-=I. Use independent term relabeling to check R H1 R†=H0. A raw many-body overlap of P+ alone at H0 is not a substitute: P+ is not established as a symmetry of H0.
4. Audit the continuous marked shear/rebonding interpretation. If it cannot be specified consistently, the concrete missing operation is a physically qualified shear-path builder, not a missing polar-matrix multiplication. Stop at that gap rather than naming an arbitrary interpolation T.

## Low-space and exterior coverage

Begin with the recorded rank-two diagnostic span, **not** an imposed exact ground rank. Track its two-dimensional spectral projector only while it remains isolated from all exterior states. At every interior node solve for at least four lowest states in each of the nine M=0 momentum blocks, using native double precision with residual target 1e-8 E0 (or a tighter target only if step-error comparisons require it). M=0 is a computational block containing a component of each integer-S multiplet; charges=[] remains unrestricted. Interior shear breaks C4, so the old three momentum representatives cannot cover all nine sectors. The selected K=00 remains invariant under F±, but exterior states at other K still matter.

Use fresh cold starts for numerical lowest-index coverage; retained frames can supply a separate tracking check. Record all returned roots, H residuals, source Grams, spin/translation labels, pair width, separation to the nearest exterior level, and missing/unreturned roots. Add independent cold K=00 repeats at t=1/4,1/2,3/4 on the first mesh, and three distinct new midpoints on the refined mesh. These checks are numerical coverage, not inertia/enclosure certificates. If a low-space crossing, rank change or inadequate exterior window appears, diagnose it; do not project it away, silently maintain rank two, or automatically launch an unbounded expansion. A new research decision would be required.

The compatible initial K=00 vectors can be reused at their original accuracy. The endpoint frame may be obtained as P- Q0 **after** endpoint validation, since H1 is then unitarily equivalent to H0. Its energies/residuals can be checked without a separate endpoint eigensolve. Exterior endpoint energies are inherited only through this proved unitary equivalence. Interior H(t) never inherits the H0 spectrum. Missing momentum-coordinate inputs for interior solves require separately authorized preparation/reuse; none is generated here.

## Overlaps, closure and nonuniversal contributions

Use ordinary orthonormal frames Qj for the selected projector, not QR-repaired entropy candidates. Compute every raw chronological overlap Xj=Q[j+1]†Q[j], with the actual physical support maps. Retain link singular values and compare meshes before interpreting transport. Compute the raw closure C=Q0† R Qend and direct endpoint-image leakage; do not assume C=I merely because a convenient endpoint gauge can make it so. Verify closure against the full represented H and compare the reversed loop. A nonunitary closure is not polar-repaired.

The maintained helper `modular.subspace_parallel_transport(X, endpoint_overlap=C)` returns C times the product of link polar factors. Those link polar factors define projector parallel transport, not MES orthogonalization. They do not certify a physical path, a spectral gap, its endpoint identification, or the modular word. A subsequent projection into any entropy-candidate frame must retain its nonidentity Gram and leakage; it is not automatically an anyon basis.

This construction omits dynamical phases by definition. A real-time adiabatic experiment would need their explicit removal and a justified treatment of finite splitting versus the exterior gap. The starting width 0.01849 E0 is nonzero. Common geometric/Hall-viscosity and other extensive phases, framing conventions and finite-size corrections are separate from relative spins. One 3x3 loop cannot separate an extensive common phase from a universal central-charge contribution. Ratios may cancel a common phase only after sector identification and approximate diagonal twist action are established. Neither C4 eigenvalues nor the present two-cut overlap substitutes for these measurements.

## Complete initial workload, not authorization

A concrete first discretization is t=j/16, with 17 nodes and 16 links. Reuse the two validated endpoints; there are **15 interior nodes x 9 sectors = 135 primary block solves**, each requesting four roots, plus **3 independent K=00 repeats**: 138 block solves. A step-halving comparison t=j/32 adds **16 new interior nodes x 9 sectors = 144 primary solves**, plus 3 additional K=00 repeats: 147 more. Total planned initial-plus-refinement work is **285 block solves, 1,140 requested root columns**, 48 separately retained chronological link matrices (16 coarse and 32 fine), and raw endpoint closure/reversal checks. Requested roots are not guaranteed returns. This is a finite initial plan; extension requires a new decision.

At these sizes each momentum block is about 1.5966 million complex coordinates. A single retained complex128 column is about 25.55 MB; four are about 102.2 MB. Keeping all requested columns across both meshes and repeats is roughly 29.1 GB, excluding coordinate maps, diagnostics, endpoints and checkpoints. A 96-column search basis alone occupies about 2.45 GB per block, not a whole-command memory estimate. Native solver workspace, action/translation maps, block-action buffers, runtime, and output lifetimes must be freshly estimated for each actual future command through maintained requirement helpers. Process concurrency must be chosen from actual capacity, not from these storage counts.

Additional work comprises all definition/local-action tests above, complete residual/Gram/spin/spatial measurements for returned roots, physical link contractions, direct closure leakage, path-step comparison, reverse-link composition, and a separately specified phase/finite-size study if central-charge information is sought. No reliable wall-clock forecast follows from the present tiny contraction jobs. The original H0 K=00 eigensolve took about 7,267 s with different requested-root settings; it is historical context, not a calibrated cost for this changed family. These solves, missing coordinate preparations and state storage are far beyond the retained-state-only operations authorized here.

## Maintained-method boundary

The supplied lattice interpreter can represent explicit translated domains and parameterized coefficients, and maintained ED/vector routines can solve such a finite definition and contract supplied overlaps. The transport helper only composes supplied links. There is **no identified maintained primitive that constructs and certifies this oriented many-body lattice shear**, its continuously marked geometry, or the treatment of every chirality/square occurrence. The recipe specifies what an isolated implementation and validation must supply. Nothing here schedules or automatically authorizes that successor.
