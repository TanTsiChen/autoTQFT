# Fusion and braiding of anyons

[autoTQFT](../../README.md) · [Contents](../README.md) · [Category research](../FUSION_CATEGORIES.md)

[Fusion spaces](#fusion-spaces) · [Associativity](#associativity-and-changes-of-basis) · [Pentagon](#the-pentagon-equation) · [Braiding](#braiding) · [Hexagons](#the-hexagon-equations) · [Mutual braiding](#mutual-braiding-and-local-excitations)

## Fusion spaces

An anyon theory specifies consistent rules for fusion and, in two spatial dimensions, for braiding.
Category theory provides a natural language for describing these processes, as it studies objects through <strong>morphisms</strong>, which generalize the notion of a map between sets ([Kitaev 2006](https://arxiv.org/abs/cond-mat/0506438), [Kong & Zhang 2022](https://arxiv.org/abs/2205.05565)).
A <strong>tensor category</strong> extends the familiar notion of a tensor product in quantum mechanics from Hilbert spaces and linear maps to objects and morphisms.

Of particular interest here are <strong>fusion categories</strong>, a class of tensor categories with finitely many simple objects up to isomorphism.
In an anyon theory, these simple objects <i>{1,a,b,c,…}</i> represent distinct anyon types.

Their tensor products encode the fusion rules

<p align="center"><i>a ⊗ b ≅ ⊕<sub>c</sub> N<sub>ab</sub><sup>c</sup> c,</i></p>

where the non-negative integer <i>N<sub>ab</sub><sup>c</sup></i>, called the <strong>fusion multiplicity</strong>, counts the independent channels through which <i>a</i> and <i>b</i> fuse to <i>c</i>.
The maximum fusion multiplicity is <i>max<sub>a,b,c</sub>N<sub>ab</sub><sup>c</sup></i>, where <i>a,b,c</i> range over the simple objects.
The <strong>tensor unit</strong> 1 represents the vacuum and satisfies <i>1 ⊗ a ≅ a ⊗ 1 ≅ a</i> for all <i>a</i>.

The fusion of <i>a</i> and <i>b</i> to <i>c</i> is described by morphisms <i>a ⊗ b → c</i>, which form the <strong>fusion space</strong>

<p align="center"><i>V<sub>ab</sub><sup>c</sup> = Hom(a ⊗ b, c), &emsp; dim V<sub>ab</sub><sup>c</sup> = N<sub>ab</sub><sup>c</sup>.</i></p>

Here, Hom is short for “homomorphism”, and Hom(A,B) denotes the set of all morphisms from <i>A</i> to <i>B</i>.
In a fusion category, these morphisms form a vector space.
Each basis morphism in <i>V<sub>ab</sub><sup>c</sup></i> is represented graphically by a <strong>fusion tree</strong>,

<p align="center">
  <a href="../assets/fusion-vertex.png"><img src="../assets/fusion-vertex.png" width="263" alt="A vertex with inputs a and b, output c and channel μ represents a basis morphism from a ⊗ b to c."></a>
</p>

where <i>μ=1,…,N<sub>ab</sub><sup>c</sup></i> labels the independent fusion channels at the vertex.
Physically, the lines represent the trajectories of the anyons in spacetime, known as their <strong>world lines</strong>.

## Associativity and changes of basis

For three anyons of types <i>a</i>, <i>b</i> and <i>c</i>, one may first fuse <i>a</i> with <i>b</i> or <i>b</i> with <i>c</i>.
The associativity of fusion is expressed by an isomorphism called the <strong>associator</strong>,

<p align="center"><i>α<sub>a,b,c</sub> ∶ (a ⊗ b) ⊗ c → a ⊗ (b ⊗ c).</i></p>

For fixed <i>a,b,c</i> and final fusion outcome <i>d</i>, the two fusion orders define two bases of the same fusion space <i>V<sub>abc</sub><sup>d</sup></i>.
The associator relates these bases through an <i>n × n</i> change-of-basis matrix <i>F<sub>d</sub><sup>abc</sup></i>, where

<p align="center"><i>n = dim V<sub>abc</sub><sup>d</sup> = ∑<sub>x</sub> N<sub>ab</sub><sup>x</sup> N<sub>xc</sub><sup>d</sup> = ∑<sub>y</sub> N<sub>bc</sub><sup>y</sup> N<sub>ay</sub><sup>d</sup>.</i></p>

The matrix elements of <i>F<sub>d</sub><sup>abc</sup></i>, called the <strong><i>F</i>-symbols</strong>, are defined graphically by

<p align="center">
  <a href="../assets/associator.png"><img src="../assets/associator.png" width="485" alt="The tree fusing b and c first, composed with the associator, is expanded in trees fusing a and b first. Its coefficients have row (y,ρ,σ) and column (x,μ,ν)."></a>
</p>

Here, <i> ∘ </i> denotes the composition of morphisms from right to left.
The labels <i>x</i> and <i>y</i> correspond to the intermediate fusion outcomes of <i>a ⊗ b</i> and <i>b ⊗ c</i>, respectively, while <i>μ,ν,ρ,σ</i> label the independent fusion channels at the corresponding vertices.

## The pentagon equation

For four anyons, the tensor product <i>a ⊗ b ⊗ c ⊗ d</i> can be grouped in five different ways, as illustrated by the fusion trees in the diagram below.
Each arrow represents a change of basis determined by the <i>F</i>-symbols associated with the relevant part of the fusion tree.
The upper and lower paths connect the same initial and final fusion trees through different intermediate fusion bases.
For fusion to be consistent, both paths must yield the same overall transformation.
This consistency condition is known as the <strong>pentagon equation</strong>

<p align="center">
  <a href="../assets/pentagon.png"><img src="../assets/pentagon.png" width="356" alt="Five parenthesizations of four inputs and the two paths that change the fusion basis."></a>
</p>

which guarantees that different sequences of changes of fusion basis between the same two fusion trees yield the same transformation for any number of anyons.
Complete <i>(N,F)</i> data satisfying the pentagon equation and the remaining category axioms determine a fusion category.

## Braiding

In two spatial dimensions, anyons also support braiding, which is essential for topological quantum computing.
When two anyons exchange positions, their world lines form a braid.
Although clockwise and counterclockwise exchanges lead to the same final arrangement, the corresponding braids are topologically distinct and can induce different transformations of the quantum state ([Nayak et al. 2008](https://arxiv.org/abs/0707.1889)).
For non-Abelian anyons, braiding can induce non-commuting unitary transformations on the fusion space ([Kitaev 2003](https://arxiv.org/abs/quant-ph/9707021)).

The exchange of two anyons of types <i>a</i> and <i>b</i> is represented by an isomorphism

<p align="center"><i>β<sub>a,b</sub> ∶ a ⊗ b → b ⊗ a.</i></p>

Exchanging <i>a</i> and <i>b</i> can mix only fusion channels with the same outcome <i>c</i>.

For each allowed <i>c</i>, the exchange induces a map <i>V<sub>ba</sub><sup>c</sup> → V<sub>ab</sub><sup>c</sup></i> that sends <i>f<sub>ba</sub><sup>c,ν</sup></i> to <i>f<sub>ba</sub><sup>c,ν</sup> ∘ β<sub>a,b</sub></i>.
Since the exchange is invertible, <i>N<sub>ab</sub><sup>c</sup>=N<sub>ba</sub><sup>c</sup></i>.
In the chosen fusion bases, this map is represented by an <i>N<sub>ab</sub><sup>c</sup> × N<sub>ab</sub><sup>c</sup></i> matrix <i>R<sub>c</sub><sup>ab</sup></i>.
Expanding the image of <i>f<sub>ba</sub><sup>c,ν</sup></i> in the basis <i>f<sub>ab</sub><sup>c,μ</sup></i> gives the matrix elements of <i>R<sub>c</sub><sup>ab</sup></i>, called the <strong><i>R</i>-symbols</strong>,

<p align="center">
  <a href="../assets/exchange.png"><img src="../assets/exchange.png" width="274" alt="An exchange followed by fusion in channel ν expands over the uncrossed fusion channels μ, with coefficients R indexed by ν and μ."></a>
</p>

where the crossing shown on the left fixes the direction of exchange for <i>β<sub>a,b</sub></i>.
Because the fusion rules give a complete decomposition of <i>a ⊗ b</i>, the <i>R</i>-symbols for all allowed fusion outcomes <i>c</i> together determine the exchange <i>β<sub>a,b</sub></i>.

## The hexagon equations

For three anyons, one may exchange <i>a</i> first with <i>b</i> and then with <i>c</i>, or exchange <i>a</i> with <i>b ⊗ c</i> as a whole.
These two processes are illustrated by the upper and lower paths in the diagram below, respectively.
For fusion and braiding to be compatible, both paths must yield the same overall transformation.
Imposing this consistency condition for both directions of exchange gives the two <strong>hexagon equations</strong> relating the <i>F</i>- and <i>R</i>-symbols.

<p align="center">
  <a href="../assets/hexagon.png"><img src="../assets/hexagon.png" width="360" alt="Two paths for exchanging an anyon with a fused pair."></a>
</p>

The two directions of exchange are represented by <i>R<sub>c</sub><sup>+</sup>(a,b)=R<sub>c</sub><sup>ab</sup></i> and <i>R<sub>c</sub><sup>-</sup>(a,b)=(R<sub>c</sub><sup>ba</sup>)<sup>-1</sup></i>, with the same sign used throughout each equation.

With compatible <i>R</i>-symbols, the complete data <i>(N,F,R)</i> determine a <strong>braided fusion category</strong>.
Note that not every fusion category admits a braiding.

## Mutual braiding and local excitations

In a (2+1)-dimensional topological order, one may probe a bulk excitation of type <i>a</i> by winding an anyon <i>b</i> once around it, as shown on the left of the diagram below.
This process, known as mutual braiding, corresponds to the double exchange <i>β<sub>b,a</sub> ∘ β<sub>a,b</sub></i> shown by the world lines on the right.

<p align="center">
  <a href="../assets/mutual-braiding.png"><img src="../assets/mutual-braiding.png" width="338" alt="An anyon b winding around a and the corresponding pair of exchanges in spacetime."></a>
</p>

A bulk excitation has trivial mutual braiding with every anyon if and only if it is local.

In a <strong>bosonic topological order</strong>, all local excitations belong to the vacuum sector 1.
The braiding is therefore <strong>non-degenerate</strong> in the sense that each anyon <i>a ≠ 1</i> has non-trivial mutual braiding with at least one anyon <i>b</i>.
The bulk anyon theory of a (2+1)-dimensional bosonic topological order is fully characterized by a <strong>unitary modular tensor category</strong> (UMTC), defined as a braided fusion category that is unitary and has non-degenerate mutual braiding ([Moore & Seiberg 1990](https://doi.org/10.1007/978-1-4615-3802-8_8), [Turaev 1992](https://doi.org/10.1142/S0217979292000876)).

In a <strong>fermionic topological order</strong>, the vacuum is no longer uniquely identified by mutual braiding.
This is because, for fermionic theories, local excitations of even and odd fermion parity belong to distinct sectors, represented by the vacuum 1 and the local fermion <i>f</i>, respectively.
Two local fermions fuse to the vacuum, <i>f ⊗ f ≅ 1</i>, and their exchange gives a phase <i>R<sub>1</sub><sup>ff</sup>=-1</i>.
The bulk anyon theory of a fermionic topological order is fully characterized by a <strong>super-modular category</strong>, defined as a unitary braided fusion category in which only the simple objects 1 and <i>f</i> have trivial mutual braiding with every anyon ([Lan et al. 2016](https://arxiv.org/abs/1507.04673), [Bruillard et al. 2017](https://arxiv.org/abs/1603.09294)).

## Using these conventions in autoTQFT

The diagrams follow the [paper](../../README.md#paper). The fusion vertex labels above start at 1. In the [braid path code](../../prototype/autotqft/verification/fusion_braid_paths.py), multiplicity indices start at 0. The associator diagram expands a right tree in the left basis. The code stores *F* blocks with left-tree rows and right-tree columns. Use the ordered `left_basis` and `right_basis` fields of each *F* block when constructing a matrix.

[Verify a presentation](verifier.md) · [Interpret a braiding](interpreter.md) · [Compute braid actions](quantum-computation.md)
