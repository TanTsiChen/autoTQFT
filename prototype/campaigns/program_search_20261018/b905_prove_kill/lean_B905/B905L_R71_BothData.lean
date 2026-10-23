import B905L_R58_E8Example
import B905L_R65_Lagrangian


/-!
# Round 71 (data): a type-zero action of `F₂⁵` on `E₈` in which **both** odd classes span two
dimensions

Generators (in the orthogonal frame `r₀, …, r₇` of `E₈`, `P = A₁⁸`):
* `k₁ = (1,0,0,0,0)`, `k₂ = (0,1,0,0,0)`: toral, toral vectors `r₀ + r₁`, `r₀ + r₂` (as in R67's `L5`);
* `a = (0,0,1,0,0)`: `−1` on `span(r₀, r₁, r₆, r₇)`;
* `b = (0,0,0,1,0)`: `−1` on `span(r₂, r₃, r₆, r₇)`;
* `c = (0,0,0,0,1)`: `−1` on `span(r₄, r₅, r₆, r₇)`.

So the four frame pieces `{r₀,r₁}`, `{r₂,r₃}`, `{r₄,r₅}`, `{r₆,r₇}` carry the characters
`l_a`, `l_b`, `l_c`, `l_a + l_b + l_c`. Every nonzero element has type zero; `c = 8`, `k = 2`,
`δ = 2`, `r = 5`, `e = 3` (`8 r = 5 c`).

Data: `scripts/R71/gen_both.py`, `scripts/R71/gen_lean_both.py`; all identities are checked by the
kernel (`decide +kernel`).
-/

open Matrix

namespace B905.LatticeL
namespace R71B

open K11 R13 R33 R39 R58 R63 R64

def S000 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, 0;
     0, 1, 0, 0, 0, 0, 0, 0;
     0, 0, 1, 0, 0, 0, 0, 0;
     0, 0, 0, 1, 0, 0, 0, 0;
     0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

def S001 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![-1, 0, 0, 0, 0, 0, 0, 0;
     -1, 1, 0, 0, 0, -1, 0, 0;
     -2, 0, 1, 0, 0, -1, 0, 0;
     -2, 0, 0, 1, 0, -2, 0, 0;
     -1, 0, 0, 0, 1, -2, 0, 0;
     0, 0, 0, 0, 0, -1, 0, 0;
     0, 0, 0, 0, 0, 0, -1, 0;
     0, 0, 0, 0, 0, 0, 0, -1]

def S010 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![-1, 0, 0, 0, 0, 0, 0, 0;
     -1, 1, 0, -1, 0, 1, 0, -1;
     -2, 0, 1, -1, 0, 1, 0, -1;
     -2, 0, 0, -1, 0, 2, 0, -2;
     -2, 0, 0, 0, -1, 2, 0, -2;
     -2, 0, 0, 0, 0, 1, 0, -2;
     -1, 0, 0, 0, 0, 0, 1, -2;
     0, 0, 0, 0, 0, 0, 0, -1]

def S011 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, 0;
     2, 1, 0, -1, 0, 0, 0, 1;
     2, 0, 1, -1, 0, 0, 0, 1;
     4, 0, 0, -1, 0, 0, 0, 2;
     3, 0, 0, 0, -1, 0, 0, 2;
     2, 0, 0, 0, 0, -1, 0, 2;
     1, 0, 0, 0, 0, 0, -1, 2;
     0, 0, 0, 0, 0, 0, 0, 1]

def S100 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![-1, 0, 0, 0, 0, 0, 0, 0;
     -2, -1, 0, 1, 0, 0, 0, -1;
     -2, 0, -1, 1, 0, 0, 0, -1;
     -4, 0, 0, 1, 0, 0, 0, -2;
     -3, 0, 0, 0, 1, 0, 0, -2;
     -2, 0, 0, 0, 0, 1, 0, -2;
     -1, 0, 0, 0, 0, 0, 1, -2;
     0, 0, 0, 0, 0, 0, 0, -1]

def S101 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, 0;
     1, -1, 0, 1, 0, -1, 0, 1;
     2, 0, -1, 1, 0, -1, 0, 1;
     2, 0, 0, 1, 0, -2, 0, 2;
     2, 0, 0, 0, 1, -2, 0, 2;
     2, 0, 0, 0, 0, -1, 0, 2;
     1, 0, 0, 0, 0, 0, -1, 2;
     0, 0, 0, 0, 0, 0, 0, 1]

def S110 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![1, 0, 0, 0, 0, 0, 0, 0;
     1, -1, 0, 0, 0, 1, 0, 0;
     2, 0, -1, 0, 0, 1, 0, 0;
     2, 0, 0, -1, 0, 2, 0, 0;
     1, 0, 0, 0, -1, 2, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

def S111 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![-1, 0, 0, 0, 0, 0, 0, 0;
     0, -1, 0, 0, 0, 0, 0, 0;
     0, 0, -1, 0, 0, 0, 0, 0;
     0, 0, 0, -1, 0, 0, 0, 0;
     0, 0, 0, 0, -1, 0, 0, 0;
     0, 0, 0, 0, 0, -1, 0, 0;
     0, 0, 0, 0, 0, 0, -1, 0;
     0, 0, 0, 0, 0, 0, 0, -1]

/-- The isometries `S(a) = S_a^{a₂} S_b^{a₃} S_c^{a₄}`. -/
def SB (a : Fin 5 → ZMod 2) : Matrix (Fin 8) (Fin 8) ℤ :=
  (if a 2 = 0 then (if a 3 = 0 then (if a 4 = 0 then S000 else S001) else (if a 4 = 0 then S010 else S011)) else (if a 3 = 0 then (if a 4 = 0 then S100 else S101) else (if a 4 = 0 then S110 else S111)))

def tTab (a : Fin 5 → ZMod 2) : Fin 8 → ZMod (2 ^ (5 + 1)) :=
  (if a 0 = 0 then (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then (if a 4 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![0, 0, 0, 32, 0, 0, 32, 0]) else (if a 4 = 0 then ![0, 32, 32, 0, 0, 0, 32, 32] else ![0, 32, 32, 32, 0, 0, 0, 32])) else (if a 3 = 0 then (if a 4 = 0 then ![0, 0, 0, 0, 32, 0, 32, 0] else ![0, 0, 0, 32, 32, 0, 0, 0]) else (if a 4 = 0 then ![0, 32, 32, 0, 32, 0, 0, 32] else ![0, 32, 32, 32, 32, 0, 32, 32]))) else (if a 2 = 0 then (if a 3 = 0 then (if a 4 = 0 then ![32, 0, 0, 0, 0, 32, 0, 0] else ![32, 0, 0, 32, 0, 32, 32, 0]) else (if a 4 = 0 then ![32, 32, 32, 0, 0, 32, 32, 32] else ![32, 32, 32, 32, 0, 32, 0, 32])) else (if a 3 = 0 then (if a 4 = 0 then ![32, 0, 0, 0, 32, 32, 32, 0] else ![32, 0, 0, 32, 32, 32, 0, 0]) else (if a 4 = 0 then ![32, 32, 32, 0, 32, 32, 0, 32] else ![32, 32, 32, 32, 32, 32, 32, 32])))) else (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then (if a 4 = 0 then ![32, 0, 0, 0, 0, 0, 0, 0] else ![32, 0, 0, 32, 0, 0, 32, 0]) else (if a 4 = 0 then ![32, 32, 32, 0, 0, 0, 32, 32] else ![32, 32, 32, 32, 0, 0, 0, 32])) else (if a 3 = 0 then (if a 4 = 0 then ![32, 0, 0, 0, 32, 0, 32, 0] else ![32, 0, 0, 32, 32, 0, 0, 0]) else (if a 4 = 0 then ![32, 32, 32, 0, 32, 0, 0, 32] else ![32, 32, 32, 32, 32, 0, 32, 32]))) else (if a 2 = 0 then (if a 3 = 0 then (if a 4 = 0 then ![0, 0, 0, 0, 0, 32, 0, 0] else ![0, 0, 0, 32, 0, 32, 32, 0]) else (if a 4 = 0 then ![0, 32, 32, 0, 0, 32, 32, 32] else ![0, 32, 32, 32, 0, 32, 0, 32])) else (if a 3 = 0 then (if a 4 = 0 then ![0, 0, 0, 0, 32, 32, 32, 0] else ![0, 0, 0, 32, 32, 32, 0, 0]) else (if a 4 = 0 then ![0, 32, 32, 0, 32, 32, 0, 32] else ![0, 32, 32, 32, 32, 32, 32, 32])))))

def UL000 : List (List ℤ) := [[1, 0, 0, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 0, 0, 1]]

def LL000 : List (List ℤ) := [[1, 0, 0, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 0, 0, 1]]

def UL001 : List (List ℤ) := [[0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1], [1, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]

def LL001 : List (List ℤ) := [[0, 0, 0, 0, 1, 0, 0, 0], [0, 1, 0, 0, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 0]]

def UL010 : List (List ℤ) := [[0, 0, 0, 0], [0, 0, 0, 1], [1, 0, 0, 0], [0, 1, 0, 0], [0, 1, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 0]]

def LL010 : List (List ℤ) := [[0, 0, 1, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0], [0, 1, 0, 0, 0, 0, 0, 0]]

def UL011 : List (List ℤ) := [[0, 0, 2, -2], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 4, -3], [0, 0, 3, -2], [0, 0, 2, -1], [0, 0, 1, 0], [0, 0, 0, 1]]

def LL011 : List (List ℤ) := [[0, 1, 0, 0, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0, 0, 0], [0, 0, 0, 0, -1, 2, 0, 0], [0, 0, 0, 0, -2, 3, 0, 0]]

def UL100 : List (List ℤ) := [[0, 0, 0, 0], [0, 0, 0, 1], [0, 0, 0, 1], [0, 0, 0, 2], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 0]]

def LL100 : List (List ℤ) := [[0, 0, 0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0], [0, 1, 0, 0, 0, 0, 0, 0]]

def UL101 : List (List ℤ) := [[0, 0, 2, -2], [0, 1, -1, 1], [0, 1, 0, 0], [0, 2, -2, 2], [1, 0, 0, 0], [0, 0, 2, -1], [0, 0, 1, 0], [0, 0, 0, 1]]

def LL101 : List (List ℤ) := [[0, 0, 0, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 0, 0, 0], [0, 1, -1, 0, 0, 1, 0, 0], [0, 2, -2, 0, 0, 1, 0, 0]]

def UL110 : List (List ℤ) := [[-2, 4, 0, 0], [0, 1, 0, 0], [-1, 3, 0, 0], [0, 2, 0, 0], [1, 0, 0, 0], [2, -2, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]

def LL110 : List (List ℤ) := [[0, 3, -1, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 0, 0, 1]]

def UL111 : List (List ℤ) := []

def LL111 : List (List ℤ) := []

/-- Rank of the fixed lattice of `SB a`. -/
def dd (a : Fin 5 → ZMod 2) : ℕ :=
  (if a 2 = 0 then (if a 3 = 0 then (if a 4 = 0 then 8 else 4) else (if a 4 = 0 then 4 else 4)) else (if a 3 = 0 then (if a 4 = 0 then 4 else 4) else (if a 4 = 0 then 4 else 0)))

def ULf (a : Fin 5 → ZMod 2) : List (List ℤ) :=
  (if a 2 = 0 then (if a 3 = 0 then (if a 4 = 0 then UL000 else UL001) else (if a 4 = 0 then UL010 else UL011)) else (if a 3 = 0 then (if a 4 = 0 then UL100 else UL101) else (if a 4 = 0 then UL110 else UL111)))

def LLf (a : Fin 5 → ZMod 2) : List (List ℤ) :=
  (if a 2 = 0 then (if a 3 = 0 then (if a 4 = 0 then LL000 else LL001) else (if a 4 = 0 then LL010 else LL011)) else (if a 3 = 0 then (if a 4 = 0 then LL100 else LL101) else (if a 4 = 0 then LL110 else LL111)))

def wTab (a : Fin 5 → ZMod 2) : Fin 8 → ℤ :=
  (if a 0 = 0 then (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then (if a 4 = 0 then ![0, 0, 0, 0, 0, 0, 0, 0] else ![0, 1, 1, 2, 1, 0, 0, 0]) else (if a 4 = 0 then ![0, 2, 2, 3, 3, 3, 2, 0] else ![12, 16, 22, 31, 25, 19, 13, 7])) else (if a 3 = 0 then (if a 4 = 0 then ![0, 2, 2, 4, 4, 3, 2, 0] else ![8, 11, 15, 22, 18, 13, 9, 5]) else (if a 4 = 0 then ![2, 3, 4, 6, 5, 4, 3, 2] else ![0, 0, 0, 0, 0, 0, 0, 0]))) else (if a 2 = 0 then (if a 3 = 0 then (if a 4 = 0 then ![10, 14, 19, 28, 23, 18, 12, 6] else ![0, 1, 1, 2, 1, 0, 0, 0]) else (if a 4 = 0 then ![0, 3, 3, 5, 5, 5, 3, 0] else ![14, 19, 26, 37, 30, 23, 16, 9])) else (if a 3 = 0 then (if a 4 = 0 then ![0, 3, 3, 6, 6, 5, 3, 0] else ![10, 14, 19, 28, 23, 17, 12, 7]) else (if a 4 = 0 then ![2, 3, 4, 6, 5, 4, 3, 2] else ![0, 0, 0, 0, 0, 0, 0, 0])))) else (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then (if a 4 = 0 then ![4, 5, 7, 10, 8, 6, 4, 2] else ![0, 1, 1, 2, 1, 0, 0, 0]) else (if a 4 = 0 then ![0, 2, 2, 3, 3, 3, 2, 0] else ![12, 16, 22, 31, 25, 19, 13, 7])) else (if a 3 = 0 then (if a 4 = 0 then ![0, 2, 2, 4, 4, 3, 2, 0] else ![8, 11, 15, 22, 18, 13, 9, 5]) else (if a 4 = 0 then ![2, 3, 4, 6, 5, 4, 3, 2] else ![0, 0, 0, 0, 0, 0, 0, 0]))) else (if a 2 = 0 then (if a 3 = 0 then (if a 4 = 0 then ![6, 9, 12, 18, 15, 12, 8, 4] else ![0, 1, 1, 2, 1, 0, 0, 0]) else (if a 4 = 0 then ![0, 3, 3, 5, 5, 5, 3, 0] else ![14, 19, 26, 37, 30, 23, 16, 9])) else (if a 3 = 0 then (if a 4 = 0 then ![0, 3, 3, 6, 6, 5, 3, 0] else ![10, 14, 19, 28, 23, 17, 12, 7]) else (if a 4 = 0 then ![2, 3, 4, 6, 5, 4, 3, 2] else ![0, 0, 0, 0, 0, 0, 0, 0])))))

def NTab (a : Fin 5 → ZMod 2) : ℤ :=
  (if a 0 = 0 then (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then (if a 4 = 0 then 2 else 2) else (if a 4 = 0 then 2 else 2)) else (if a 3 = 0 then (if a 4 = 0 then 2 else 2) else (if a 4 = 0 then 2 else 2))) else (if a 2 = 0 then (if a 3 = 0 then (if a 4 = 0 then 2 else 2) else (if a 4 = 0 then 2 else 2)) else (if a 3 = 0 then (if a 4 = 0 then 2 else 2) else (if a 4 = 0 then 2 else 2)))) else (if a 1 = 0 then (if a 2 = 0 then (if a 3 = 0 then (if a 4 = 0 then 2 else 2) else (if a 4 = 0 then 2 else 2)) else (if a 3 = 0 then (if a 4 = 0 then 2 else 2) else (if a 4 = 0 then 2 else 2))) else (if a 2 = 0 then (if a 3 = 0 then (if a 4 = 0 then 2 else 2) else (if a 4 = 0 then 2 else 2)) else (if a 3 = 0 then (if a 4 = 0 then 2 else 2) else (if a 4 = 0 then 2 else 2)))))

def frameE8 : Fin 8 → Fin 8 → ℤ :=
  ![![0, 1, 0, 0, 0, 0, 0, 0],
    ![0, 0, -1, 0, 0, 0, 0, 0],
    ![0, 1, 1, 2, 1, 0, 0, 0],
    ![0, 0, 0, 0, -1, 0, 0, 0],
    ![0, 1, 1, 2, 2, 2, 1, 0],
    ![0, 0, 0, 0, 0, 0, -1, 0],
    ![2, 3, 4, 6, 5, 4, 3, 2],
    ![-2, -2, -3, -4, -3, -2, -1, 0]]

def stabCoef (a : Fin 5 → ZMod 2) : Fin 8 → Fin 8 → ZMod 2 :=
  (if a 2 = 0 then (if a 3 = 0 then (if a 4 = 0 then ![![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0]] else ![![0, 0, 0, 0, 0, 1, 1, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 1, 1], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0]]) else (if a 4 = 0 then ![![0, 0, 0, 1, 0, 0, 1, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 1, 1], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 1, 1], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 1, 1]] else ![![0, 0, 0, 1, 0, 1, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 1, 1], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 1, 1]])) else (if a 3 = 0 then (if a 4 = 0 then ![![0, 0, 0, 1, 0, 1, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 1, 1], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 1, 1]] else ![![0, 0, 0, 1, 0, 0, 1, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 1, 1], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 1, 1], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 1, 1]]) else (if a 4 = 0 then ![![0, 0, 0, 0, 0, 1, 1, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 1, 1], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0]] else ![![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 0, 0, 0, 0, 0, 0]])))


lemma SB_isometry : ∀ a, (SB a)ᵀ * E8Data.G * SB a = E8Data.G := by decide +kernel

lemma SB_add : ∀ a b, SB (a + b) = SB a * SB b := by decide +kernel

lemma tTab_cocycle : ∀ a b i, tTab (a + b) i =
    tTab b i + ∑ j, tTab a j * ((SB b j i : ℤ) : ZMod (2 ^ (5 + 1))) +
      (2 ^ 5 : ZMod (2 ^ (5 + 1))) * (((Fbit E8Data.G (SB a) (fun k => SB b k i)).val : ℕ) :
        ZMod (2 ^ (5 + 1))) := by decide +kernel

lemma SB_faithful : ∀ a, SB a = 1 → tTab a = 0 → a = 0 := by decide +kernel

/-- **The explicit lifted action** of `F₂⁵` on `E₈`. -/
def LB : LiftedAction E8Data.G 5 where
  S := SB
  t := tTab
  S_zero := by decide
  t_zero := by decide
  isometry := SB_isometry
  S_add := SB_add
  cocycle := tTab_cocycle
  faithful := SB_faithful

/-- A `ℤ`-basis (columns) of the fixed lattice of `SB a`. -/
def UU (a : Fin 5 → ZMod 2) : Matrix (Fin 8) (Fin (dd a)) ℤ :=
  Matrix.of fun i j => ((ULf a).getD i []).getD j 0

/-- An integral left inverse of `UU a`. -/
def LLm (a : Fin 5 → ZMod 2) : Matrix (Fin (dd a)) (Fin 8) ℤ :=
  Matrix.of fun j i => ((LLf a).getD j []).getD i 0

/-- The phase bits on the basis vectors. -/
def bb (a : Fin 5 → ZMod 2) (j : Fin (dd a)) : ZMod 2 :=
  if phase LB a (fun i => UU a i j) = 0 then 0 else 1

lemma UU_fixed : ∀ a, (SB a - 1) * UU a = 0 := by decide +kernel

lemma LLm_UU : ∀ a, LLm a * UU a = 1 := by decide +kernel

lemma K_ident : ∀ a, (2 : ℤ) • (1 - UU a * LLm a) = (UU a * LLm a - 1) * (SB a - 1) := by
  decide +kernel

lemma bb_spec : ∀ a j, ∑ i, tTab a i * ((UU a i j : ℤ) : ZMod (2 ^ (5 + 1))) +
    (2 ^ 5 : ZMod (2 ^ (5 + 1))) * (((Fbit E8Data.G (SB a) (fun i => UU a i j)).val : ℕ) :
      ZMod (2 ^ (5 + 1))) =
    (2 ^ 5 : ZMod (2 ^ (5 + 1))) * (((bb a j).val : ℕ) : ZMod (2 ^ (5 + 1))) := by
  decide +kernel

lemma NTab_ne : ∀ a, NTab a ≠ 0 := by decide +kernel

lemma wTab_fixed : ∀ a, SB a *ᵥ wTab a = wTab a := by decide +kernel

lemma wTab_cong : ∀ a (j : Fin (dd a)), (2 * NTab a) ∣ 2 * (wTab a ⬝ᵥ (E8Data.G *ᵥ
    (fun i => UU a i j))) - NTab a * bitOf (phase LB a (fun i => UU a i j)) := by decide +kernel

lemma SB_trace : ∀ a, (SB a).trace = 2 * (dd a : ℤ) - 8 := by decide +kernel

lemma wTab_div : ∀ a, a ≠ 0 → 8 * NTab a ^ 2 ∣
    NTab a ^ 2 * (8 - (dd a : ℤ)) + 8 * (wTab a ⬝ᵥ (E8Data.G *ᵥ wTab a)) := by decide +kernel

lemma frame_pair_even : ∀ i j, (2 : ℤ) ∣ frameE8 i ⬝ᵥ (E8Data.G *ᵥ frameE8 j) := by decide +kernel

def pf (a : Fin 5 → ZMod 2) (i : Fin 8) : Fin 8 → ℤ :=
  if SB a *ᵥ frameE8 i = frameE8 i then frameE8 i else 0

lemma frame_half : ∀ a i, frameE8 i + SB a *ᵥ frameE8 i = (2 : ℤ) • pf a i := by decide +kernel

def frRedE : Fin 8 → Fin 8 → ZMod 2 := fun i k => (((E8Data.G *ᵥ frameE8 i) k : ℤ) : ZMod 2)

lemma stab_basis : ∀ a j, (fun k => (((E8Data.G *ᵥ (Pi.single j 1 + SB a *ᵥ Pi.single j 1)) k :
    ℤ) : ZMod 2)) = ∑ i, stabCoef a j i • frRedE i := by decide +kernel

lemma frRed_indep : ∀ g : Fin 4 → ZMod 2,
    g 0 • frRedE 0 + g 1 • frRedE 1 + g 2 • frRedE 2 + g 3 • frRedE 4 = 0 → g = 0 := by
  decide +kernel

/-- The integral combination `∑ gᵢ rᵢ` of frame roots (`gᵢ ∈ {0,1}`). -/
def v0 (g : Fin 8 → ZMod 2) : Fin 8 → ℤ := ∑ i, ((g i).val : ℤ) • frameE8 i

/-- The toral vectors, explicitly. -/
def toralVecE (k : Fin 5 → ZMod 2) : Fin 8 → ZMod 2 :=
  fun j => ((((tTab k j).val / 2 ^ 5 : ℕ) : ℤ) : ZMod 2)

/-- **Two odd classes.** Every odd combination of frame roots is congruent modulo `M` to `r₀` or
to `r₄`. -/
lemma cls_cover : ∀ g : Fin 8 → ZMod 2, ¬ (4 : ℤ) ∣ v0 g ⬝ᵥ (E8Data.G *ᵥ v0 g) →
    (∃ k, SB k = 1 ∧ toralVecE k =
      fun m => (((E8Data.G *ᵥ (v0 g + frameE8 0)) m : ℤ) : ZMod 2)) ∨
    (∃ k, SB k = 1 ∧ toralVecE k =
      fun m => (((E8Data.G *ᵥ (v0 g + frameE8 4)) m : ℤ) : ZMod 2)) := by decide +kernel

/-- Eight elements with distinct isometries. -/
def emb8 (i : Fin 8) : Fin 5 → ZMod 2 :=
  ![0, 0, ((i.val / 4 : ℕ) : ZMod 2), ((i.val / 2 : ℕ) : ZMod 2), ((i.val : ℕ) : ZMod 2)]

lemma SB_emb8_injective : Function.Injective (fun i => SB (emb8 i)) := by decide +kernel


/-! ### Extra finite facts for the two-class analysis -/

lemma frame_norm : ∀ i, frameE8 i ⬝ᵥ (E8Data.G *ᵥ frameE8 i) = 2 := by decide +kernel

lemma frame_eigen : ∀ (g : Fin 5 → ZMod 2) (i : Fin 8),
    SB g *ᵥ frameE8 i = frameE8 i ∨ SB g *ᵥ frameE8 i = -frameE8 i := by decide +kernel

/-- `b = e₃` fixes `r₀` and negates `r₂`. -/
lemma b_r0 : SB ![0, 0, 0, 1, 0] *ᵥ frameE8 0 = frameE8 0 := by decide +kernel

lemma b_r2 : SB ![0, 0, 0, 1, 0] *ᵥ frameE8 2 = -frameE8 2 := by decide +kernel

/-- `a = e₂` negates `r₀`. -/
lemma a_r0 : SB ![0, 0, 1, 0, 0] *ᵥ frameE8 0 = -frameE8 0 := by decide +kernel

/-- `a = e₂` fixes `r₄` and negates `r₆`. -/
lemma a_r4 : SB ![0, 0, 1, 0, 0] *ᵥ frameE8 4 = frameE8 4 := by decide +kernel

lemma a_r6 : SB ![0, 0, 1, 0, 0] *ᵥ frameE8 6 = -frameE8 6 := by decide +kernel

/-- `c = e₄` negates `r₄`. -/
lemma c_r4 : SB ![0, 0, 0, 0, 1] *ᵥ frameE8 4 = -frameE8 4 := by decide +kernel

/-- `r₂` lies in the class of `r₀`. -/
lemma cls_r2 : ∃ k, SB k = 1 ∧ toralVecE k =
    fun m => (((E8Data.G *ᵥ (frameE8 2 + frameE8 0)) m : ℤ) : ZMod 2) := by decide +kernel

/-- `r₆` lies in the class of `r₄`. -/
lemma cls_r6 : ∃ k, SB k = 1 ∧ toralVecE k =
    fun m => (((E8Data.G *ᵥ (frameE8 6 + frameE8 4)) m : ℤ) : ZMod 2) := by decide +kernel

end R71B
end B905.LatticeL
