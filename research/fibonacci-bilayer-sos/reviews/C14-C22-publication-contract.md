# Verification packet C14-C22-publication

```json
{
  "id": "C14-C22-publication",
  "created": "2026-11-16T17:42:40",
  "mode": "contract",
  "inputs": {
    "publication-claims.md": "a9f2b56ae6c65a4199af84652448c7a2fca52c970ffeffe56e2a255436e5da16",
    "../CONTRACT.md": "603287c26c018550ae6b4237545a67e49de878aab8fc1e187f8ee8c840db4a29",
    "../evidence/3x3-global-receipt.json": "ac2c94e3e6f5161ed2e263c3187c2dafd8d91d789194b8f4937566b1dff08c9f",
    "../evidence/3x4-precision-receipt.json": "1e8241afc29213fb3e34490644ec3dfbb2cc5b86ce2637fb4fe3442622da8150",
    "../global_spectral.py": "08500271805947b27242b8b62a7009c068e2d7b2dd8bec3cda563a29f3337905",
    "../singlet_tight_certificate.py": "ebd713e692185428b576ceffef91102799f97dc071eda1b97e029bed7a6e37a3",
    "../singlet_precision.py": "45cd150631aadd355b40d42843749b4929274e958d86354779874894e693a214",
    "../journal/global-spectral-proof.md": "cc95842583c1f10abaa17fd974d9db6810d7e01027f0cd49f5455861b4575bbd",
    "../journal/rectangular-coupled-proof.md": "29bd6c9eac177ff836b5ebd9fbfbdb7b728335cacc8c7d2e9223a087738f2b20",
    "../journal/rectangular-singlet-residual.md": "00c2ec31ec933dfded4ffbe37c1734bd51eaea2f2cd367e16cdd6ceed43d8a2b",
    "../journal/rectangular-singlet-precision.md": "5eaf50f5637dc5951624a63d61b036127280be9e1bd13e4cff153619b0249d7d"
  },
  "focus": "Check the claimed global intervals, complete symmetry coverage, inherited level counts, physical normalization, and rounding. The original array payloads are external prerequisites; distinguish checks possible from this packet from checks requiring them."
}
```

## Instructions

You are an independent referee. You have not seen how this result was found and
you have no stake in it. Decide whether the PROOF establishes the CLAIM exactly as
stated, using only the CONTEXT supplied and standard results you can name.

Mode: contract -- The CONTEXT includes the project's CONTRACT. Decide whether the CLAIM answers that contract: same problem class, same access model and counted resources, no added promise, oracle, ancilla, memory or subclass, the comparator matched under the same resources, and every standing correction respected. A correct theorem that answers a different question is FAIL with the mismatch named.

Check in particular:
1. Quantifiers, domains, parameter ranges and the order in which parameters are chosen.
2. Normalization and conditioning: the same object is normalized the same way where it
   is used; conditional, joint and averaged statements are not interchanged.
3. Every imported theorem: its hypotheses hold here (name the theorem and source).
4. Soundness, completeness and cost separately: the procedure is correct when it
   succeeds, it starts and succeeds under the stated promises, and every resource
   (queries, time, samples, gates, memory, failure probability) is accounted for.
5. Edge cases and boundary regimes the claim covers.
Where a computation can be checked mechanically, check it (symbolic algebra, a small
numerical instance, or an exact finite case) and say what you ran.

Return ONLY a JSON object of this form:
{
  "id": "<packet id>",
  "verdict": "PASS | FAIL | GAP | UNSURE",
  "first_issue": {
    "location": "file:line",
    "statement": "the inference that fails",
    "why": "...",
    "counterexample_or_check": "..."
  },
  "other_issues": [
    {
      "location": "...",
      "severity": "major | minor",
      "note": "..."
    }
  ],
  "checked": [
    "parts or interfaces actually verified, with any computation run"
  ],
  "not_checked": [
    "parts not verified and why"
  ],
  "confidence": "high | medium | low",
  "input_sha256": {
    "<file>": "<hash copied from the packet header>"
  }
}

Rules: report the FIRST failing step precisely (file, line, the exact inference). A
missing argument is GAP, a false statement is FAIL with a counterexample or reason.
List what you did not check. Do not soften the verdict to be polite, and do not
reject the claim for style.


Focus: Check the claimed global intervals, complete symmetry coverage, inherited level counts, physical normalization, and rounding. The original array payloads are external prerequisites; distinguish checks possible from this packet from checks requiring them.

## CLAIM: publication-claims.md
`publication-claims.md`  sha256 a9f2b56ae6c65a41

```
 1  # Claims submitted for collaborator confirmation
 2
 3  The subject is the spin-(3/2,1/2) Fibonacci plaquette bilayer at lambda=1 with identity-periodic boundaries in both lattice directions.
 4  Each rung has all eight physical states, without imposed physical charges.
 5  Energies are absolute total energies divided by J_ref.
 6  The 3x3 Hamiltonian and conditions are `../input/model.json` and `../input/physical_conditions.json`.
 7  The 3x4 Hamiltonian is `../evidence/3x4-model.json` with the same conditions.
 8  Their sole model-file difference is the second period.
 9
10  The proposed 3x3 global physical enclosure is
11
12      -29.449753256776 <= E0/J_ref <= -29.449753241736711.
13
14  The exact Rayleigh upper endpoint makes the interval narrower than 1.5040e-8.
15  The numerical ED comparator is separate from both certified endpoints.
16
17  The proposed 3x4 global physical enclosure is
18
19      -47.8768295235574 <= E0/J_ref <= -47.8768295221328.
20
21  Its rational width is 7123/5000000000000, or 1.4246e-9.
22  The sector restriction must follow from the all-sector comparison, not from a presumed ground-state quantum number.
23  No external 3x4 ED result is used.
24
25  Both bounds use the complete finite operator algebra, so their SOS squares may act on every rung.
26  The scientific claim includes the validity of the complete spectral count, the physical trial and the directed arithmetic allowances under the stated binary64 and exact-integer model.
27  A solver objective or a small residual alone does not establish it.
28  No claim concerns scalable local SOS, thermodynamic extrapolation, a topological phase, or an excitation gap.
29  Independent specialist review has not yet been completed.
```

## CONTEXT: CONTRACT.md
`../CONTRACT.md`  sha256 603287c26c018550

```
 1  # Fibonacci spin bilayer SOS contract
 2
 3  ## Problem
 4  Compute independently certified ground-energy lower bounds for the identity-periodic Fibonacci spin-(3/2,1/2) plaquette bilayer, with all eight states per rung, no imposed physical charges and the retained coupling lambda=1. After the completed 3x3 calculation, assess extending the same total-energy accuracy to 3x4 and 4x4.
 5
 6  ## Access and resources
 7  Read the exact model from the autoTQFT example. Construct certificates from the Hamiltonian alone. Count construction and replay work and state the actual operator support or sector dimensions. Any symmetry restriction must cover the full physical ground energy.
 8
 9  ## Comparator
10  Use the retained same-instance ED value for 3x3. For 3x4 there is no external ED result. Compute from the Hamiltonian and compare the independent lower and variational upper bounds in units of J_ref. The 3x3 target is 1e-4 in absolute total energy, with the earlier 1e-6 comparison also recorded. The current 3x4 target is a certified total-energy interval of width at most 1e-8.
11
12  ## What the user values
13  Tighter independently replayable SOS bounds for the discovered model and a quantitative comparison to ED.
14
15  ## Standing corrections
16  - 2026-11-14. Prioritize only 3x3 in the current calculation.
17  - 2026-11-14. Enforce equality of the full reduced density matrices on the overlap of adjacent strips and test the 1e-6 total-energy target. Treat a selected list of observables as a restricted dual search, never as the full constraint.
18
19  - 2026-11-14. Keep the existing shared-row constraints and require each entire layer to agree with the strip on the full corresponding six-spin density matrix. Evaluate 1e-6 in total energy on the same 3x3 instance.
20
21  - 2026-11-14. Use the full Hermitian multiplier space for all three retained matrix overlap identities. A negative 1e-6 verdict requires an upper certificate on the full relaxation strictly below the target band.
22
23  - 2026-11-14. Continue improving the actual 3x3 SOS lower bound to an absolute total-energy difference of at most 1e-4. Preserve the existing local consistencies on any strengthened level and report any change of hierarchy.
24
25  ## Scope limits
26  The bound concerns finite total energy. No topological-phase or excitation-gap claim is requested.
27
28  ## Amendments
29  - 2026-11-14. The initial request also named 3x4. The follow-up selects 3x3 first and defers 3x4.
30  - 2026-11-14. Continue the matched 3x3 calculation by adding adjacent-strip marginal consistency to the existing relaxation. Determine whether it can reach an absolute total-energy difference of 1e-6 from the retained numerical ED reference.
31  - 2026-11-14. Strengthen the shared-row level by enforcing complete A- and B-layer six-spin marginal consistency in both strip orientations.
32  - 2026-11-14. Run the unrestricted Hermitian relaxation on 3x3 and distinguish a conclusive ceiling for this relaxation from scalar-subspace ceilings.
33  - 2026-11-14. Assess both 3x4 and 4x4 at the same coupling, boundaries and absolute total-energy benchmark. Distinguish a replayable starting bound from evidence of 1e-4 accuracy.
34  - 2026-11-14. Prioritize the periodic 3x4 calculation, with the same 1e-4 target in absolute total energy. Defer further 4x4 runs.
35  - 2026-11-15. The user confirms that no 3x4 ED file or energy is available. Calculate the 3x4 result independently and judge certification by the width of the physical total-energy interval.
36  - 2026-11-15. Use the certified exclusion of other physical sectors to focus the 3x4 computation on the zero-momentum total singlet. Compare the SOS lower and independent variational upper endpoints against an absolute total-energy width of 1e-4.
37  - 2026-11-15. Tighten the periodic 3x4 certification to an absolute total-energy width of 1e-8 in J_ref units. Reuse the previously certified physical sector and assess the gap between the SOS lower and variational upper endpoints.
38  - 2026-11-16. Verify the completed 3x3 and 3x4 results and submit a scoped pull request for collaborator confirmation. Preserve the pending independent specialist review and defer further 4x4 calculations.
```

## CONTEXT: 3x3-global-receipt.json
`../evidence/3x3-global-receipt.json`  sha256 ac2c94e3e6f5161e

```
  1  {
  2    "schema": "complete-fourier-index-sos-v1",
  3    "status": "CERTIFIED_LOWER",
  4    "scope": "global-ground-energy",
  5    "model_sha256": "7830f41caddc81d02c7a04516e739e525ec387e6b9a02e334f63984de943ed97",
  6    "conditions_sha256": "982d94f5263dab27ed1b22ccdc94386cb1c9a6177cf83e1e55666e7421160d47",
  7    "problem_sha256": "7c8d19d78b4ba185dde6d90a5c738d55289189602b410df3a6dee0107c3cec4e",
  8    "energy_kind": "total",
  9    "units": "J_ref",
 10    "full_dimension": 134217728,
 11    "central_dimension": 14368844,
 12    "momenta": [
 13      {
 14        "k": 0,
 15        "dimension": 1596620,
 16        "finite_update": 302,
 17        "index_upper": 2,
 18        "positive_margin": 0.15615827436639645,
 19        "operator_error": 0.00041196573599396004,
 20        "first_four": [
 21          -0.059845744268792446,
 22          -0.030129762091883817,
 23          0.1565702401023904,
 24          0.17717298569980325
 25        ],
 26        "assembly": {
 27          "arithmetic": 1.029864111773697e-06,
 28          "polar": 6.384625373799161e-06,
 29          "reference": 1.3063824704361204e-06
 30        },
 31        "schur": {
 32          "transfer": 8.720871956183399e-06,
 33          "weighted_gram": 0.00013111866985983476,
 34          "normal_matrix": 0.00013983954188522064,
 35          "compression_positive_floor": 1.419584893325849,
 36          "normal_positive_floor": 1.4833835200661294,
 37          "solve": 0.0004106589932910905,
 38          "roundoff": 3.6022419397574784e-10,
 39          "reference": 1.3063824704361204e-06
 40        },
 41        "moments_sha256": "2912cb12f924eb78d054fc01687db30b8f2130ef83b66708ca6cb47848852512"
 42      },
 43      {
 44        "k": 1,
 45        "dimension": 1596528,
 46        "finite_update": 306,
 47        "index_upper": 0,
 48        "positive_margin": 0.06426727058175215,
 49        "operator_error": 0.0004150527375354957,
 50        "first_four": [
 51          0.06468232331928764,
 52          0.08373217800910494,
 53          0.20457934633701752,
 54          0.21799622684982736
 55        ],
 56        "assembly": {
 57          "arithmetic": 1.048924724209333e-06,
 58          "polar": 6.384625373799161e-06,
 59          "reference": 1.3063824704361204e-06
 60        },
 61        "schur": {
 62          "transfer": 8.739932568619416e-06,
 63          "weighted_gram": 0.00013243383312752047,
 64          "normal_matrix": 0.00014117376576743915,
 65          "compression_positive_floor": 1.4728860625938724,
 66          "normal_positive_floor": 1.5274114975483286,
 67          "solve": 0.00041374598235550665,
 68          "roundoff": 3.727012518419215e-10,
 69          "reference": 1.3063824704361204e-06
 70        },
 71        "moments_sha256": "7546bf7662d02678a460af913c9d9505771e15f809fd9c587c420ab3f898d664"
 72      },
 73      {
 74        "k": 2,
 75        "dimension": 1596528,
 76        "finite_update": 306,
 77        "index_upper": 0,
 78        "positive_margin": 0.06426727058171658,
 79        "operator_error": 0.0004150527375444983,
 80        "first_four": [
 81          0.06468232331926108,
 82          0.08373217800907634,
 83          0.20457934633698485,
 84          0.2179962268497934
 85        ],
 86        "assembly": {
 87          "arithmetic": 1.048924724209333e-06,
 88          "polar": 6.384625373799161e-06,
 89          "reference": 1.3063824704361204e-06
 90        },
 91        "schur": {
 92          "transfer": 8.739932568619416e-06,
 93          "weighted_gram": 0.00013243383312752,
 94          "normal_matrix": 0.0001411737657683747,
 95          "compression_positive_floor": 1.4728860625938658,
 96          "normal_positive_floor": 1.5274114975483144,
 97          "solve": 0.0004137459823625729,
 98          "roundoff": 3.727031882213344e-10,
 99          "reference": 1.3063824704361204e-06
100        },
101        "moments_sha256": "0f2a5a4769c9acd97f20dbd4a3c81a50ec80ff83558ab7fbcbe1e28fa882843e"
102      },
103      {
104        "k": 3,
105        "dimension": 1596528,
106        "finite_update": 306,
107        "index_upper": 0,
108        "positive_margin": 0.06426727058172685,
109        "operator_error": 0.00041505273753759145,
110        "first_four": [
111          0.06468232331926443,
112          0.08373217800907976,
113          0.20457934633698885,
114          0.2179962268497981
115        ],
116        "assembly": {
117          "arithmetic": 1.048924724209333e-06,
118          "polar": 6.384625373799161e-06,
119          "reference": 1.3063824704361204e-06
120        },
121        "schur": {
122          "transfer": 8.739932568619416e-06,
123          "weighted_gram": 0.0001324338331275208,
124          "normal_matrix": 0.0001411737657669051,
125          "compression_positive_floor": 1.4728860625938685,
126          "normal_positive_floor": 1.527411497548329,
127          "solve": 0.00041374598235117266,
128          "roundoff": 3.7270768160600616e-10,
129          "reference": 1.3063824704361204e-06
130        },
131        "moments_sha256": "d0bceeae4953f602fc84f52da7896a9a2b5131af7410e71640c24262a2a6488a"
132      },
133      {
134        "k": 4,
135        "dimension": 1596528,
136        "finite_update": 308,
137        "index_upper": 0,
138        "positive_margin": 0.0965114670369337,
139        "operator_error": 0.00039283826140422515,
140        "first_four": [
141          0.09690430529833792,
142          0.20153912899764417,
143          0.25622453162231523,
144          0.3523844553796277
145        ],
146        "assembly": {
147          "arithmetic": 9.913804266718683e-07,
148          "polar": 6.384625373799161e-06,
149          "reference": 1.3063824704361204e-06
150        },
151        "schur": {
152          "transfer": 8.682388271080801e-06,
153          "weighted_gram": 0.0001315577575243525,
154          "normal_matrix": 0.00014024014586677582,
155          "compression_positive_floor": 1.488664512074112,
156          "normal_positive_floor": 1.5511029651066297,
157          "solve": 0.0003915314901868496,
158          "roundoff": 3.8873908257938115e-10,
159          "reference": 1.3063824704361204e-06
160        },
161        "moments_sha256": "c4c577ff91926ab340c31e76d97b259905b11ad2e8a44b22bd55f505d420268c"
162      },
163      {
164        "k": 5,
165        "dimension": 1596528,
166        "finite_update": 308,
167        "index_upper": 0,
168        "positive_margin": 0.09651146703692881,
169        "operator_error": 0.0003928382614058095,
170        "first_four": [
171          0.09690430529833462,
172          0.20153912899764165,
173          0.25622453162228354,
174          0.3523844553795968
175        ],
176        "assembly": {
177          "arithmetic": 9.913804266718683e-07,
178          "polar": 6.384625373799161e-06,
179          "reference": 1.3063824704361204e-06
180        },
181        "schur": {
182          "transfer": 8.682388271080801e-06,
183          "weighted_gram": 0.0001315577575243523,
184          "normal_matrix": 0.00014024014586752604,
185          "compression_positive_floor": 1.4886645120741089,
186          "normal_positive_floor": 1.551102965106632,
187          "solve": 0.0003915314901864601,
188          "roundoff": 3.8874105646614826e-10,
189          "reference": 1.3063824704361204e-06
190        },
191        "moments_sha256": "9fbc98024fc2db4b78f7ec7074316afdd7088500ca0d6a348f03f3bcdf53beb5"
192      },
193      {
194        "k": 6,
195        "dimension": 1596528,
196        "finite_update": 306,
197        "index_upper": 0,
198        "positive_margin": 0.06426727058175631,
199        "operator_error": 0.0004150527375289746,
200        "first_four": [
201          0.06468232331928529,
202          0.08373217800910208,
203          0.20457934633701333,
204          0.21799622684982356
205        ],
206        "assembly": {
207          "arithmetic": 1.048924724209333e-06,
208          "polar": 6.384625373799161e-06,
209          "reference": 1.3063824704361204e-06
210        },
211        "schur": {
212          "transfer": 8.739932568619416e-06,
213          "weighted_gram": 0.00013243383312752072,
214          "normal_matrix": 0.00014117376576775395,
215          "compression_positive_floor": 1.4728860625938711,
216          "normal_positive_floor": 1.5274114975483328,
217          "solve": 0.0004137459823526667,
218          "roundoff": 3.7269757068942655e-10,
219          "reference": 1.3063824704361204e-06
220        },
221        "moments_sha256": "e0e2d3155b9f68b09150ca1b7d7419ae4e93c3e14bbe5c7fc88217d679622d93"
222      },
223      {
224        "k": 7,
225        "dimension": 1596528,
226        "finite_update": 308,
227        "index_upper": 0,
228        "positive_margin": 0.09651146703698922,
229        "operator_error": 0.0003928382614003118,
230        "first_four": [
231          0.09690430529838953,
232          0.20153912899769566,
233          0.2562245316222887,
234          0.3523844553796021
235        ],
236        "assembly": {
237          "arithmetic": 9.913804266718683e-07,
238          "polar": 6.384625373799161e-06,
239          "reference": 1.3063824704361204e-06
240        },
241        "schur": {
242          "transfer": 8.682388271080801e-06,
243          "weighted_gram": 0.00013155775752435265,
244          "normal_matrix": 0.00014024014586692309,
245          "compression_positive_floor": 1.488664512074123,
246          "normal_positive_floor": 1.5511029651066417,
247          "solve": 0.0003915314901833483,
248          "roundoff": 3.887386705059338e-10,
249          "reference": 1.3063824704361204e-06
250        },
251        "moments_sha256": "e632c40a60161951dfdfe506c133604faf0be61ded1c0ccf2523a8299907bd66"
252      },
253      {
254        "k": 8,
255        "dimension": 1596528,
256        "finite_update": 308,
257        "index_upper": 0,
258        "positive_margin": 0.09651146703693449,
259        "operator_error": 0.0003928382613970982,
260        "first_four": [
261          0.09690430529833159,
262          0.20153912899763696,
263          0.25622453162231296,
264          0.35238445537962565
265        ],
266        "assembly": {
267          "arithmetic": 9.913804266718683e-07,
268          "polar": 6.384625373799161e-06,
269          "reference": 1.3063824704361204e-06
270        },
271        "schur": {
272          "transfer": 8.682388271080801e-06,
273          "weighted_gram": 0.00013155775752435268,
274          "normal_matrix": 0.00014024014586772849,
275          "compression_positive_floor": 1.4886645120741144,
276          "normal_positive_floor": 1.5511029651066366,
277          "solve": 0.0003915314901825663,
278          "roundoff": 3.887362389740464e-10,
279          "reference": 1.3063824704361204e-06
280        },
281        "moments_sha256": "054fee2bcf8039c293a216aa1e2a688b84addff61fcd3cefd9f58c8bdf245e7e"
282      }
283    ],
284    "index_level": "-8282401189711053/281474976710656",
285    "index_upper": 2,
286    "residual_intervals": [
287      [
288        "-306068529786258652698542217814421530355944863735171/10392900546726245392577784842415493444658507284480",
289        "-306068183347738319495439117406256335203995547951741/10392900546726245392577784842415493444658507284480"
290      ],
291      [
292        "-917629101266230714943544205070171048793853859767383/31178701558701224946374376048901225334369186480128",
293        "-917627981841172358894390201801782632045171039755177/31178701558701224946374376048901225334369186480128"
294      ]
295    ],
296    "lower_before_decimal_rounding": "-18541910303720473913704903212345337540390419880287364174521094951984706/629611737050980437188640197993344946587618349654220298101402902923525",
297    "temple_separation": "75553408446117652462636823759201393590514201958506435772168348350823/4089923761860567533401664444160414641535105315125082296669130761175040",
298    "bound": "-3681219157097/125000000000",
299    "decimal": "-29.449753256776",
300    "rayleigh_upper": "-3863125773135197423046/131176846930598631055",
301    "band_audit_sha256": "c7d141271a0a985f774868ae98151302985ccde716969537b8bf5f40389aeff0",
302    "residual_sha256": "5a0853b25e6a3ec31a93495ebd2e1c9ce25b56cde4f59a3f81f0e1bf467df39c"
303  }
```

## CONTEXT: 3x4-precision-receipt.json
`../evidence/3x4-precision-receipt.json`  sha256 1e8241afc29213fb

```
  1  {
  2    "arithmetic": {
  3      "center": -47.87682952226433,
  4      "linear_imag": 1.6691020078847587e-16,
  5      "linear_real": 4.1484255557449155e-13,
  6      "mean": {
  7        "A_assembly": 1.5060069905227264e-12,
  8        "A_distance": 4.292569424221799e-13,
  9        "B_assembly": 2.6875389974302387e-13,
 10        "B_distance": 3.8712866591420355e-12,
 11        "bare_error": 1.1634088079138322e-10,
 12        "computed": 4.148440313530633e-13,
 13        "exchange_error": 1.470335968976742e-11,
 14        "raw_mean_error": 1.3106424049425505e-10
 15      },
 16      "mean_error": 1.3108213855562684e-10,
 17      "norm_lower": "499999999985013/500000000000000",
 18      "norm_upper": "1000000000030027/1000000000000000",
 19      "numerator_residual_upper": "953651873/62500000000000",
 20      "pieces": {
 21        "0-00": 2.2690585660773386e-06,
 22        "0-01": 1.2848459960616968e-07,
 23        "0-02": 3.7770252433045545e-07,
 24        "0-03": 1.2848459960419702e-07,
 25        "0-10": 2.3676585053820723e-07,
 26        "0-11": 1.1769576255989543e-07,
 27        "0-12": 2.4512374420148287e-07,
 28        "0-13": 1.1768698030393874e-07,
 29        "0-20": 2.3676585054235644e-07,
 30        "0-21": 1.1768698030548873e-07,
 31        "0-22": 2.4512374420056246e-07,
 32        "0-23": 1.1769576256137224e-07,
 33        "1-00": 2.2956465009615618e-06,
 34        "1-01": 4.612783597162785e-06,
 35        "1-02": 2.1447329404511052e-06,
 36        "1-03": 4.612783597017874e-06,
 37        "1-10": 2.3910940736943737e-06,
 38        "1-11": 4.149161566741871e-06,
 39        "1-12": 2.5459791858559294e-06,
 40        "1-13": 4.127014012855399e-06,
 41        "1-20": 2.3910940735923736e-06,
 42        "1-21": 4.1270140128083185e-06,
 43        "1-22": 2.545979185855228e-06,
 44        "1-23": 4.14916156669388e-06,
 45        "2-00": 2.492307416806687e-06,
 46        "2-01": 1.2346425503813734e-06,
 47        "2-02": 2.2114493085678753e-06,
 48        "2-03": 1.2346425503849347e-06,
 49        "2-10": 2.8393305148114864e-06,
 50        "2-11": 1.5433720960754024e-06,
 51        "2-12": 2.446525661125516e-06,
 52        "2-13": 1.544647512756705e-06,
 53        "2-20": 2.8393305148110023e-06,
 54        "2-21": 1.54464751275591e-06,
 55        "2-22": 2.4465256611254054e-06,
 56        "2-23": 1.543372096075552e-06,
 57        "3-00": 1.6641831515992586e-07,
 58        "3-01": 2.339860681425131e-07,
 59        "3-02": 1.5488217381031824e-07,
 60        "3-03": 2.3398606814255646e-07,
 61        "3-10": 1.5821821768892148e-07,
 62        "3-11": 2.1315225447674222e-07,
 63        "3-12": 1.4873702644391827e-07,
 64        "3-13": 2.1286507018805265e-07,
 65        "3-20": 1.5821821768880832e-07,
 66        "3-21": 2.1286507018808998e-07,
 67        "3-22": 1.4873702644405422e-07,
 68        "3-23": 2.1315225447711425e-07,
 69        "4-00": 5.890762373419431e-08,
 70        "4-01": 3.56544140396773e-08,
 71        "4-02": 5.104164948654492e-08,
 72        "4-03": 3.565441403973036e-08,
 73        "4-10": 4.770710969350503e-08,
 74        "4-11": 3.758465759655649e-08,
 75        "4-12": 5.045332122878373e-08,
 76        "4-13": 3.748941800590925e-08,
 77        "4-20": 4.770710969366538e-08,
 78        "4-21": 3.748941800595295e-08,
 79        "4-22": 5.045332122873721e-08,
 80        "4-23": 3.7584657596499476e-08,
 81        "5-01": 3.5038921332655657e-09,
 82        "5-02": 3.72809422844552e-09,
 83        "5-03": 3.5038921332662113e-09,
 84        "5-10": 3.21775092052712e-09,
 85        "5-11": 3.2248402573963213e-09,
 86        "5-12": 3.6330359702679756e-09,
 87        "5-13": 3.2236373278983662e-09,
 88        "5-20": 3.217750920526974e-09,
 89        "5-21": 3.223637327899337e-09,
 90        "5-22": 3.633035970266447e-09,
 91        "5-23": 3.224840257397062e-09,
 92        "6-00": 3.739254366991847e-09
 93      },
 94      "projected_residual": 1.4253908808354642e-05,
 95      "range_witness_norm": 0.03339057241649042,
 96      "raw_norm": 0.01968191736878366,
 97      "residual_error": 1.0045211581095736e-06
 98    },
 99    "conditions": "982d94f5263dab27ed1b22ccdc94386cb1c9a6177cf83e1e55666e7421160d47",
100    "index": "2543c31e1841df7e69c8959925dbb336d83de8ead3e79412ec66b8cd72aed5e2",
101    "lower": "-239384147617787/5000000000000",
102    "model": "7e6bc6090f49e14c0029fc7a58c9b888233c3ea4cf3cd204d8a238bc83998656",
103    "outside_sector_lower": "-4778995093/100000000",
104    "previous": "4d555748305d8f6893f438b5b6862105924b3fab776475fff6158f75e15765ff",
105    "scope": "global-ground-energy",
106    "second_lower": "-9535305453/200000000",
107    "sector": "00:0",
108    "sector_certificate": "5983138573d01ffe1d29ab8b8812cb0c2e999c31f0d861d4822ee3946b42b777",
109    "shape": [
110      3,
111      4
112    ],
113    "square_steps": [
114      "-478768295235577/10000000000000",
115      "-239384147617787/5000000000000",
116      "-239384147617787/5000000000000",
117      "-239384147617787/5000000000000",
118      "-239384147617787/5000000000000",
119      "-239384147617787/5000000000000"
120    ],
121    "target": "1/100000000",
122    "target_met": true,
123    "trial": "f7f46de5e5cdd6d3b45fb452885144d9ff573b28df2af3929e8206ae599dba54",
124    "units": "total/J_ref",
125    "upper": "-29923018451333/625000000000",
126    "variance_upper": "909451894876408129/3906249999882914062500000000",
127    "width": "7123/5000000000000"
128  }
```

## CONTEXT: global_spectral.py
`../global_spectral.py`  sha256 08500271805947b2

```
  1  """Replay the complete-system SOS lower certificate, including spectral index."""
  2  import argparse,json,time
  3  from pathlib import Path
  4  from fractions import Fraction as F
  5  import numpy as np
  6  from bilayer import MODEL_SHA,ROOT,physical,matrix
  7  from tangent_certificate import digest
  8  from fourier import split
  9  from layer_product import WEIGHTS
 10  from fourier_band import Band
 11  from index_coercivity import ordered_layout,assemble,sub
 12  from band_audit import audit
 13  from validate_operations import reference_and_transfer_errors,schur_error
 14  from spectral_residual import verify as verify_residual
 15
 16  def certificate(folder,problem):
 17      sides=json.loads((folder/'band-audit.json').read_bytes())
 18      if sides['model']!=MODEL_SHA or list(map(F,sides['weights']))!=list(WEIGHTS):raise ValueError('wrong reference')
 19      _,c0=split(WEIGHTS)
 20      frame=[Band(j,folder/'full-band') for j in (0,1)]
 21      for side,result in zip(frame,sides['sides']):
 22          if side.l!=result['side']:raise ValueError('wrong layer')
 23          for key in result['blocks']:
 24              if key['file']!=digest(folder/'full-band'/f'{side.prefix}-{key["m"]}-{key["k"]}.npz'):
 25                  raise ValueError('incorrect reference frame binding')
 26      total=index=0;outputs=[]
 27      z=F(problem['index_level']);cut=F(problem['cut'])
 28      for k in range(9):
 29          file=folder/'index-certificate'/f'weighted-K{k}.npz'
 30          M=np.load(file);layout,n=ordered_layout(frame,k,float(cut))
 31          if int(M['maximum_transfer_row'])>180:raise ValueError('sparse row budget violated')
 32          if not all(np.all(np.isfinite(M[name])) for name in ('H','G','E')):raise ValueError('nonfinite moments')
 33          # z and cut below are interpreted as their binary64 values; rounded
 34          # reference eigenvalues are dyadic. No tolerance is used for membership.
 35          if float(M['cut'])!=float(cut) or F.from_float(float(M['level']))!=z:
 36              raise ValueError('different index thresholds')
 37          if not np.array_equal(M['E'],np.concatenate([s[5] for s in layout])):raise ValueError('incomplete low product space')
 38          dim=sum(len(frame[0].E[m,j])*len(frame[1].E[-m,sub(k,j)]) for m in range(-9,10,2) for j in range(9))
 39          if int(M['physical_dimension'])!=dim:raise ValueError('sector dimension mismatch')
 40          total+=dim
 41          op_err,d0,source=reference_and_transfer_errors(frame,sides,layout,k,sub)
 42          eig,error,details=schur_error(M,op_err,d0,float(z))
 43          count=int(sum(x<=error for x in eig))
 44          if count>=len(eig):raise ValueError('insufficient separated positive eigenvalues')
 45          index+=count
 46          outputs.append(dict(k=k,dimension=dim,finite_update=n,index_upper=count,positive_margin=float(eig[count]-error),
 47                          operator_error=error,first_four=list(map(float,eig)),assembly=source,schur=details,moments_sha256=digest(file)))
 48          print('verified momentum',k,'full dimension',dim,'index upper',count,'safe positive margin',eig[count]-error,flush=True)
 49      expected=sum(len(matrix((4,)*9,{},m).states)*len(matrix((2,)*9,{},-m).states) for m in range(-9,10,2))
 50      if total!=expected or total!=14368844:raise ValueError('incomplete global central representation')
 51      intervals=json.loads((folder/'spectral-intervals.json').read_text())
 52      if intervals['model']!=MODEL_SHA or intervals['conditions']!=digest(ROOT/'input/physical_conditions.json'):raise ValueError('incorrect residual scope')
 53      trials=intervals['trials'];ranges=[]
 54      for i,tr in enumerate(trials):
 55          if digest(folder/f'trial-{i}.npy')!=tr['ket']:raise ValueError('integer residual ket mismatch')
 56          e=F(tr['energy']);var=F(tr['variance']);err=F(tr['residual_upper']);lo,hi=map(F,tr['interval'])
 57          if var<0 or err<0 or err**2<var or lo!=e-err or hi!=e+err:raise ValueError('incorrect spectral inclusion')
 58          ranges.append((lo,hi))
 59      ranges.sort()
 60      if len(ranges)!=2 or index!=2 or any(hi>=z for lo,hi in ranges) or ranges[0][1]>=ranges[1][0]:
 61          raise ValueError('inclusion intervals do not exhaust the validated index')
 62      energy=F(trials[0]['energy']);variance=F(trials[0]['variance'])
 63      if tuple(map(F,trials[0]['interval']))!=ranges[0] or energy>=ranges[1][0]:
 64          raise ValueError('ground trial is not isolated below the second interval')
 65      # Spectral inclusion and the certified count give beta <= lambda_2.
 66      # Temple's inequality follows from positivity of
 67      # (H-lambda_1)(H-beta) on the complete central-weight space.
 68      beta=ranges[1][0]
 69      lower=max(ranges[0][0],energy-variance/(beta-energy))
 70      units=(lower.numerator*10**12)//lower.denominator
 71      published=F(units,10**12)-F(1,10**12)
 72      if not published<lower:raise ValueError('invalid outward lower rounding')
 73      return dict(schema='complete-fourier-index-sos-v1',status='CERTIFIED_LOWER',scope='global-ground-energy',
 74              model_sha256=MODEL_SHA,conditions_sha256=digest(ROOT/'input/physical_conditions.json'),
 75              problem_sha256=digest(folder/'global-problem.json'),energy_kind='total',units='J_ref',
 76              full_dimension=8**9,central_dimension=total,momenta=outputs,index_level=str(z),index_upper=index,
 77              residual_intervals=[[str(lo),str(hi)] for lo,hi in ranges],lower_before_decimal_rounding=str(lower),
 78              temple_separation=str(beta-energy),bound=str(published),decimal=f'{float(published):.12f}',rayleigh_upper=trials[0]['energy'],
 79              band_audit_sha256=digest(folder/'band-audit.json'),residual_sha256=digest(folder/'spectral-intervals.json'))
 80
 81  def verify_energy_lower_bound(folder,rebuild=False):
 82      begin=time.monotonic();problem=json.loads((folder/'global-problem.json').read_text())
 83      if (problem['model']!=MODEL_SHA or problem['conditions']!=digest(ROOT/'input/physical_conditions.json')
 84          or problem['shape']!=[3,3] or problem['family']!='complete-fourier-square-index'
 85          or list(map(F,problem['mode_weights']))!=list(WEIGHTS)):raise ValueError('unsupported global problem')
 86      if rebuild:
 87          for name,d in problem['frame_files'].items():
 88              if not name.startswith('band-') or Path(name).name!=name or digest(folder/'full-band'/name)!=d:raise ValueError('invalid retained basis')
 89          sides=[audit(j,folder/'full-band') for j in (0,1)]
 90          (folder/'band-audit.json').write_text(json.dumps(dict(model=MODEL_SHA,weights=list(map(str,WEIGHTS)),sides=sides),indent=2)+'\n')
 91          bands=[Band(j,folder/'full-band') for j in (0,1)]
 92          for k in range(9):assemble(bands,k,float(F(problem['index_level'])),float(F(problem['cut'])),folder/'index-certificate')
 93          del bands
 94          verify_residual(folder)
 95      proof=certificate(folder,problem)
 96      out=folder/'global-receipt.json'
 97      if out.exists():
 98          retained=json.loads(out.read_bytes())
 99          # Roundoff on different BLAS backends can change auxiliary positive
100          # margins. The integer bound and complete inertia must agree exactly.
101          for key in ('model_sha256','problem_sha256','bound','residual_sha256','index_upper','central_dimension'):
102              if retained[key]!=proof[key]:raise ValueError('replayed global certificate differs')
103          if [u['index_upper'] for u in retained['momenta']]!=[u['index_upper'] for u in proof['momenta']]:raise ValueError('momentum counts differ')
104      if rebuild or not out.exists():out.write_text(json.dumps(proof,indent=2)+'\n')
105      print('CERTIFIED GLOBAL SOS',proof['bound'],proof['decimal'],'elapsed',time.monotonic()-begin,flush=True)
106      return proof
107
108  if __name__=='__main__':
109      p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('--rebuild',action='store_true');a=p.parse_args()
110      verify_energy_lower_bound(a.folder,a.rebuild)
```

## CONTEXT: singlet_tight_certificate.py
`../singlet_tight_certificate.py`  sha256 ebd713e692185428

```
 1  """Outward 3x4 total-energy endpoints from a centered mean and a separate norm certificate."""
 2  import argparse
 3  from fractions import Fraction as F
 4  import json
 5  import math
 6  from pathlib import Path
 7  import time
 8
 9  import numpy as np
10  from certificate import save,sha
11  from singlet_coordinates import Layer,SmallLayer
12  from singlet_ritz import read_trial
13  from singlet_precision import precise_mean
14  from singlet_residual_certificate import CAP,checked_inputs,norm,outward,raw_action
15
16
17  def endpoints(prior,other,beta,z,nlo,nhi,centered,err,r):
18      if not nlo>0 or nhi<nlo or r<0 or err<0:raise ValueError('invalid input interval')
19      fl=outward(centered-err,False,15)
20      fu=outward(centered+err,True,15)
21      mu_lo=z+min(fl/nlo,fl/nhi)
22      mu_hi=z+max(fu/nlo,fu/nhi)
23      if not mu_lo<=mu_hi<min(other,beta):raise ValueError('unresolved ground sector')
24      var=r*r/nlo
25      lower=prior; steps=[]
26      for _ in range(6):
27          gap=lower+beta-2*mu_hi
28          if gap<=0:raise ValueError('insufficient complement')
29          lower=max(lower,F(math.floor((mu_lo-var/gap)*10**13),10**13))
30          steps.append(str(lower))
31      lower=min(lower,other)
32      upper=F(math.ceil(mu_hi*10**13),10**13)
33      if upper<lower:raise ValueError('inconsistent physical enclosure')
34      return lower,upper,var,steps
35
36
37  def verify(folder,index,global_lower,previous):
38      idx,base,other=checked_inputs(folder,index,global_lower)
39      previous_cert=json.loads(previous.read_bytes())
40      if (previous_cert['index']!=sha(index) or previous_cert['previous']!=sha(global_lower)
41          or any(previous_cert[k]!=base[k] for k in ('model','conditions','units','scope','shape'))
42          or previous_cert['sector']!='00:0'
43          or F(previous_cert['upper'])-F(previous_cert['lower'])!=F(previous_cert['width'])):
44          raise ValueError('different previous physical certificate')
45      z,frames,trial=read_trial(folder/'trial.npz')
46      if not -49.<z<-46.:raise ValueError('center or model outside arithmetic envelope')
47      la=Layer(4); b=SmallLayer(Layer(2),frames)
48      xx={a:np.ascontiguousarray(u @ c) for a,(u,c) in trial.items()}
49      del trial
50      if any(not np.all(np.isfinite(x)) for x in xx.values()):raise ValueError('nonfinite trial')
51      xm=math.sqrt(math.fsum(norm(x)**2 for x in xx.values()))
52      if not .99<xm<1.01:raise ValueError('invalid trial scale')
53      start=time.monotonic()
54      mean=precise_mean(la,b,xx,z)
55      print('weighted quadratic form',mean, 'elapsed',round(time.monotonic()-start),flush=True)
56      obs=raw_action(la,b,xx,z)
57      da,db=mean['A_distance'],mean['B_distance']
58      xn=xm*(1+1e-11)
59      if max(da,db)>1e-7:raise ValueError('physical frame leakage')
60      # Use the independently bounded coarse action for the variance. Its
61      # norm, and not the global Hamiltonian norm, controls the linear error
62      # of projecting the centered Rayleigh numerator onto exact A spin.
63      raw_error=(1e-6+CAP*db)*xn+1e-11
64      raw_norm=obs['raw_norm']*(1+3e-12)+raw_error
65      err_mean=mean['raw_mean_error']+2*da*raw_norm+CAP*da*da+1e-15
66      err_res=raw_error+CAP*da+2e-10*(1+obs['range_witness_norm']+obs['raw_norm'])
67      if (abs(obs['linear_imag'])>raw_error*xn+1e-11
68          or abs(mean['computed']-obs['linear_real'])>raw_error*xn+err_mean
69          or not math.isfinite(err_mean+err_res)):
70          raise ValueError('inconsistent centered actions')
71      nlo=outward(xm*xm*(1-3e-11)-da*da,False,15)
72      nhi=outward(xm*xm*(1+3e-11),True,15)
73      r=outward(obs['projected_residual']*(1+1e-10)+err_res,True,15)
74      beta=F(idx['at_most_one_below'])
75      lower,upper,var,steps=endpoints(F(previous_cert['lower']),other,beta,F.from_float(z),
76                                      nlo,nhi,mean['computed'],err_mean,r)
77      target=F(1,10**8)
78      return dict(scope=base['scope'],shape=base['shape'],units=idx['units'],sector='00:0',
79                  model=idx['model'],conditions=idx['conditions'],index=sha(index),previous=sha(previous),
80                  sector_certificate=sha(global_lower),trial=sha(folder/'trial.npz'),
81                  lower=str(lower),upper=str(upper),width=str(upper-lower),target=str(target),
82                  target_met=(upper-lower<=target),second_lower=str(beta),outside_sector_lower=str(other),
83                  variance_upper=str(var),square_steps=steps,
84                  arithmetic=dict(mean=mean,center=z,mean_error=err_mean,residual_error=err_res,
85                                  norm_lower=str(nlo),norm_upper=str(nhi),numerator_residual_upper=str(r),**obs))
86
87
88  if __name__=='__main__':
89      p=argparse.ArgumentParser(description=__doc__)
90      for key in ('folder','index','global_lower','previous','output'):p.add_argument(key,type=Path)
91      a=p.parse_args()
92      result=verify(a.folder,a.index,a.global_lower,a.previous)
93      save(a.output,result)
94      print('global physical interval',float(F(result['lower'])),float(F(result['upper'])),
95            'width',float(F(result['width'])),'passes',result['target_met'],flush=True)
```

## CONTEXT: singlet_precision.py
`../singlet_precision.py`  sha256 45cd150631aadd35

```
  1  """Certified centered quadratic form using sector weights and a posteriori binary64 errors."""
  2  import math
  3  import numpy as np
  4
  5  from singlet_coordinates import ZERO, add, neg, coefficients
  6  from singlet_residual_certificate import dot, norm
  7
  8  U=2.**-53
  9
 10
 11  def gamma(n):
 12      t=8*n*U
 13      return t/(1.-t)
 14
 15
 16  def upper_norm(x):
 17      return norm(x)*(1.+2e-12)+1e-290
 18
 19
 20  def matrix_cap(a):
 21      """An upper bound on the absolute operator norm, for a sparse or dense matrix."""
 22      if not a.shape[0] or not a.shape[1]:return 0.
 23      ab=abs(a)
 24      rows=float(np.max(np.asarray(ab.sum(axis=1))))
 25      cols=float(np.max(np.asarray(ab.sum(axis=0))))
 26      return math.sqrt(rows*cols)*(1+2e-12)+1e-290
 27
 28
 29  def sparse_cap(h):
 30      a=matrix_cap(h)
 31      n=max(np.diff(h.indptr),default=0)
 32      return a,gamma(n)*a
 33
 34
 35  def frame_errors(b):
 36      out={}
 37      for (s,k),v in b.u.items():
 38          n,m=v.shape
 39          if not m:continue
 40          if n>80 or m>26:raise ValueError('unexpected B dimensions')
 41          vnorm=upper_norm(v)
 42          gram=v.conj().T @ v
 43          eg=(upper_norm(gram-np.eye(m))+gamma(n)*vnorm**2+5*U*(vnorm**2+math.sqrt(m)))
 44          leak=0.
 45          if s<6:
 46              p=b.layer.plus(s,k,ZERO)
 47              # Assembly and coalescing of up to twelve site symbols, then a
 48              # twelve-term sparse dot. The unnormalized site-space cap is 3.5.
 49              leak=math.sqrt(12./(2*s+2))*(upper_norm(p @ v)+(128*U+gamma(12))*3.5*vnorm)
 50          out[s,k]=leak+2*(eg+leak*leak)+5*U
 51          if out[s,k]>1e-6:raise ValueError('B polar frame')
 52      return out
 53
 54
 55  def b_compression(b,src,dst,q,kind,frame_dist):
 56      s,k=src;t,kp=dst
 57      v=b.u[s,neg(k)];w=b.u[t,neg(kp)]
 58      if kind=='z':
 59          work=b.layer.z(s,neg(k),neg(q),v)
 60          absop=1.74
 61          op_error=(128*U+gamma(12))*absop
 62          multiplier=-(s+1)/s
 63      else:
 64          op=b.layer.plus(s,neg(k),neg(q))
 65          work=op @ v;absop=3.5
 66          op_error=(128*U+gamma(12))*absop
 67          multiplier=-.5*math.sqrt((2*s+3)/(2*s+1))
 68      prod=w.conj().T @ work
 69      c=coefficients()[q]*multiplier
 70      bm=c*prod
 71      nw=upper_norm(w);nv=upper_norm(v);nwork=upper_norm(work)
 72      source_error=frame_dist[s,neg(k)]
 73      dest_error=frame_dist[t,neg(kp)]
 74      # True polar frames are isometries. Intermediate matrix roundoff uses
 75      # Frobenius absolute operands. Only the source operator is sparse.
 76      err=absop*(dest_error+source_error+dest_error*source_error)
 77      err+=(1+dest_error)*op_error*nv+gamma(w.shape[0])*nw*nwork
 78      berr=abs(c)*(err+12*U*(upper_norm(prod)+err))
 79      return bm,berr
 80
 81
 82  def precise_mean(la,b,xx,z):
 83      bd=frame_errors(b);qcs=coefficients()
 84      nx={a:upper_norm(x) for a,x in xx.items()}
 85      vals=[];errs=[];abs_bare=[];a_leak2=[];details={}
 86      for (s,k),x in xx.items():
 87          h=la.h(s,k); hcap,hround=sparse_cap(h)
 88          if hcap>350 or la.h_error>1e-9:raise ValueError('A matrix cap')
 89          h_assembly=la.h_error
 90          hb=b.layer.h(s,neg(k)).toarray()
 91          bhcap=matrix_cap(hb); v=b.u[s,neg(k)]
 92          nv=upper_norm(v);rho=bd[s,neg(k)]
 93          hv=hb @ v
 94          bm=v.conj().T @ hv
 95          # Keep induced operator norms for the middle factor, including its
 96          # measured assembly error. Frobenius factors bound entrywise products.
 97          hb_error=bhcap*(2*rho+rho*rho)
 98          hb_error+=(1+rho)*(b.layer.h_error*nv+gamma(len(hb))*bhcap*nv)
 99          hb_error+=gamma(len(hb))*nv*upper_norm(hv)
100          xnorm=nx[s,k]
101          centered=h @ x+x @ bm.T-z*x
102          contribution=dot(x,centered).real
103          vals.append(contribution)
104          arithmetic=(hround+h_assembly+hb_error+gamma(bm.shape[0])*matrix_cap(bm)
105                      +12*U*(hcap+matrix_cap(bm)+abs(z)))*xnorm
106          err=xnorm*arithmetic+2e-12*xnorm*upper_norm(centered)
107          errs.append(err);abs_bare.append(err)
108          p=la.plus(s,k,ZERO)
109          le=math.sqrt(12./(2*s+2))*(upper_norm(p @ x)+(128*U+gamma(12))*7*xnorm)
110          a_leak2.append(le*le)
111      details['bare_error']=math.fsum(abs_bare)
112      bterms=[]
113      for (s,k),x in xx.items():
114          a=(s,k)
115          for q in qcs:
116              kp=add(k,q)
117              for tt,kind in ((s,'z'),(s+1,'up')):
118                  d=(tt,kp)
119                  if d not in xx or (kind=='z' and (not s or a>d)) or (kind=='up' and q==ZERO):continue
120                  y=xx[d]
121                  bm,be=b_compression(b,a,d,q,kind,bd)
122                  if kind=='z':
123                      work=la.z(s,k,q,x);acap=5.2
124                  else:
125                      work=la.plus(s,k,q) @ x;acap=7.
126                  action=work @ bm.T
127                  multiplicity=1 if d==a else 2
128                  vals.append(multiplicity*dot(y,action).real)
129                  op_error=(128*U+gamma(12))*acap
130                  bcap=matrix_cap(bm)
131                  # ||exact B map|| <= ||stored B||+be.
132                  er=(op_error*(bcap+be)+acap*be)*nx[a]
133                  er+=gamma(bm.shape[1])*bcap*upper_norm(work)
134                  er=nx[d]*er+2e-12*nx[d]*upper_norm(action)
135                  bterms.append(multiplicity*er)
136      errs.extend(bterms)
137      da=math.sqrt(math.fsum(a_leak2))*(1+1e-12)+1e-19
138      raw_error=math.fsum(errs)*(1+1e-10)+2e-14
139      details.update(exchange_error=math.fsum(bterms),A_distance=da,B_distance=max(bd.values()),
140                     A_assembly=la.h_error,B_assembly=b.layer.h_error,
141                     computed=math.fsum(vals),raw_mean_error=raw_error)
142      return details
```

## PROOF: global-spectral-proof.md
`../journal/global-spectral-proof.md`  sha256 cc95842583c1f10a

```
 1  # Complete 3 by 3 SOS and the ground energy
 2
 3  The result concerns the original periodic Fibonacci bilayer at unit coupling. Let H be its Hamiltonian in units of J_ref. The complete positive-density relaxation adds one common physical density operator whose partial traces are the existing whole-layer and strip variables. All shared-row and six-spin constraints still hold. Its dual asks for H−L I to be positive on the complete finite Hilbert space. The following calculation certifies
 4
 5      H ≥ −(3681219157097/125000000000) I.
 6
 7  The nine rungs have dimension 8 each. Every total-spin representation contains magnetic weight zero, since the sum of the eighteen site spins is an integer. H commutes with joint SU(2) rotations by its verified exchange and scalar-chirality decomposition. Consequently its full spectrum occurs in the weight-zero representation, of dimension 14,368,844. All nine translation momenta in this space are included.
 8
 9  ## A reference operator with a positive remainder
10
11  For each Cartesian spin component, the physical interlayer coupling matrix has the three Fourier-star eigenvalues 1, 1/4 and 1/16. They follow by exact Fourier inversion of its nine-by-nine periodic coefficients. For each star with transfer f choose weight w, respectively 1/2, 9/130 and 4/313. Completing the square of the two layer spin operators with coefficients √w and f/(2√w) gives H = H₀ + D with D ≥ 0. Conjugate pairs of momenta are taken together. H₀ is the sum of two single-layer operators and a scalar. The on-site spin-square contribution to the scalar is included.
12
13  Let F be the tensor product of exact unitary polar factors of the stored single-layer frames in their translation and magnetic blocks. Diagonal E consists of sums of the two stored layer energies and the scalar. The reference audit bounds ||F† H₀ F − E|| by δ. Thus in these coordinates
14
15      H ≥ E − δ I + D,       D = F† (H−H₀) F ≥ 0.
16
17  Here and below H on the left is in F coordinates. The upper bound δ is less than 0.000002. All product energies, including the ones outside the following finite correction, are retained.
18
19  ## Bounding the number of eigenvalues below a fixed level
20
21  Work in one total momentum. Fix z at the stored binary64 representation of −29.425 and select the columns P of the coordinate basis with stored E below the −28.7 cutoff. Let Q project onto the other coordinates. Let B = DP and T = P†DP. Interval estimates give T > 0 in each sector. Projection onto the range of D^(1/2)P gives D ≥ B T⁻¹ B†. This gives the operator lower comparison
22
23      H − z I ≥ E − (z+δ)I + B T⁻¹ B†.
24
25  The Q diagonal block of E−(z+δ)I has positive lower bound about 0.725. Eliminate Q by a Schur complement and the finite-rank inverse identity. The negative index of the lower comparison equals that of
26
27      P† E P − (z+δ)I + T [T + B† Q (E−z−δ)⁻¹ Q B]⁻¹ T.
28
29  Only Q coordinates occur inside the inverse of E−z−δ. This formula requires both T and the bracketed matrix to be positive. Their positive spectral margins are checked. By eigenvalue monotonicity, any upper bound on this negative index bounds the number of eigenvalues of the physical H below z. There are 302 to 308 selected product columns per momentum. Every omitted column contributes through the complete complement. Comparison of the unweighted compressed first and second moments with an independent physical-space contraction agreed to within 5 × 10⁻¹³ in their spectra for the three inequivalent momenta.
30
31  The sector (0,0) has at most two eigenvalues below z. Its third finite eigenvalue has verified positive margin greater than 0.15. Every other momentum has no eigenvalues below z. Its lowest verified margin exceeds 0.064. The full count is at most two.
32
33  ## Arithmetic bounds
34
35  Each complex binary64 number in a saved frame is a specific dyadic rational. The computed Fourier entries are square roots of the positive integer orbit lengths and the three explicit cube roots of unity. The single-spin and reference Hamiltonian coefficients are rebuilt from rational physical coefficients and the divided-power metric. All errors discussed here are deterministic norm bounds for binary64 arithmetic with unit roundoff 2⁻⁵³.
36
37  For a complex dot of length n use γ₈ₙ₊₁₆, where γ_j = ju/(1−ju). The componentwise matrix-product estimate is γ |A| |B|, with entrywise absolute values. The Frobenius bound uses || |A| ||₂ ≤ √(|| |A| ||₁ || |A| ||∞) and ||B||_F. The verifier also inflates each nonnegative norm reduction, including the final scalar operations. The added absolute allowances also dominate a possible subnormal rounding error accumulated over these finite matrix sizes. The sparse row counts cover coefficient assembly and the disjoint Fourier supports, which have at most nine entries each.
38
39  For every stored square frame V with energy vector e, the verifier bounds ||V†V−I|| by ε and ||H_layer V−V diag(e)|| by ρ. The exact unitary polar factor is within ε of V. Its reference diagonalization error is at most (ρ + 2 max|e_i| ε)/(1−ε). Summing the two layer errors and enclosing the scalar gives δ. All the single-layer coordinates that can occur at total weight zero are accounted for directly, including negative magnetic weights.
40
41  A spin matrix element between momentum eigenstates acquires a translation phase. Combining the two phases in each physical exchange gives nine times the exact Fourier transfer at their momentum difference. A raising/lowering contribution carries a further factor 1/2. The verifier computes all target magnetic blocks and full output coordinates of the selected columns of D, with exact zero elsewhere from spin and momentum selection. For each single-site compressed transfer it bounds sparse-assembly error and two matrix-product errors. The one-spin norms are bounded by 2 and 1 on the two species. The absolute physical intralayer term sums are below 210 and 45. The tensor polar-coordinate error is bounded once on the whole operator. This gives an operator bound b on the error of the computed columns of B. The same b bounds the error of their P block T before symmetrization.
42
43  For the Q block put A = Q B / √(E−z−δ), interpreted row by row. If a bounds the Frobenius norm of the computed weighted matrix, the weight error is bounded by b/√g + a(δ+2 × 10⁻¹²)/(2g), up to the explicitly added division-roundoff allowance, where g is the positive complement margin. A perturbation η of A changes its Gram matrix by at most 2aη+η². The verifier adds the sum of the separate finite-block Gram multiplication and accumulation errors. The solve is checked by its full residual and a certified positive lower bound for its coefficient matrix. The finite Hermitian eigenvalues are enclosed from the complete eigensolver residual and Gram error via the same polar-factor argument. These bounds appear separately in every sector of the receipt. The total perturbation of each finite index matrix is less than 0.001.
44
45  ## Locating the two eigenvalues and obtaining the SOS shift
46
47  For each of two independent Gaussian-integer trial vectors the verifier computes its norm, its Rayleigh energy e and the variance v = ⟨H²⟩−e² as exact rational numbers in the divided-power basis. The positive square root of v is rounded upwards. The spectral theorem places an eigenvalue in [e−√v,e+√v]. Both intervals are strictly below z and they are disjoint. The count just proved therefore identifies the lowest two eigenvalues, including multiplicity. No hypothesis about the ground state's momentum or a numerical ED gap enters the count.
48
49  Let β be the lower endpoint of the upper interval. For the lower trial, e < β ≤ λ₂. On the physical spectrum, (H−λ₁)(H−β) is positive semidefinite. Taking the trial expectation yields Temple's lower bound
50
51      λ₁ ≥ e − v/(β−e).
52
53  The verifier rounds this rational down and adds 10⁻¹² of strict slack. The reported lower endpoint is −29.449753256776. The same trial gives a physical upper bound, and their interval width is below 1.5040 × 10⁻⁸.
54
55  The complete finite operator algebra represents the shift as S†S for S = √(H−L I). The positive shift and an operator norm bound also fully specify S by a convergent binomial series. For example, set A=H−L I and S = √512 [I − Σ_{j≥1} c_j (I−A/512)^j], with c_j = (−1)^(j+1) binomial(1/2,j). The bounds 0 < A < 512 I ensure convergence in norm. The stored certificate verifies positivity by spectral count, residuals and square completion, avoiding a dense square-root matrix. This operator can use all nine rungs.
56
57  ## Ceiling on the preceding local relaxation
58
59  For the C11 local feasible family, use the exact physical Rayleigh energy of the quadratic padding ket w instead of the absolute Hamiltonian norm bound. It equals −22.61050718917249 to the displayed precision. The orbit sum of the linear repair can be divided by the size-six stabilizer, since its six stabilizer terms already dominate the representative averaged correction. With the notation of the C11 proof the global trace masses now are p=6t²r and m=6tq. The bound becomes
60
61      [E − 9t Tr(h Z) + 45t |Tr(a Z)| + p E_w + m Hcap]/(1+p+m).
62
63  The positive family and all complete consistency equations are unchanged in scope. At the retained rational step the ceiling is −29.45013730815144, rounded upwards. Its minimum difference to numerical ED exceeds 0.00038406640597.
```

## PROOF: rectangular-coupled-proof.md
`../journal/rectangular-coupled-proof.md`  sha256 29bd6c9eac177ff8

```
 1  # Coupled lower bounds on the 3 by 4 torus
 2
 3  All operators act on the pinned, doubly periodic bilayer at lambda = 1. Energies use the total Hamiltonian divided by J_ref. Write the reference as A + B + c and the physical Hamiltonian as H = A + B + c + d + K. Here c = −903/176, d = 0.273785693890909… is the verified lower bound on the sum of the plaquette squares, and K is positive. The proof works at the complete finite operator-algebra SOS level. Spatial and spin labels partition the physical Hilbert space and impose no charge on its ground state.
 4
 5  ## Counting the reference levels
 6
 7  For each translated A-layer strip h, use h ≥ tI − (tI−h)₊ at t = −7.9. Lift its deficient eigenvectors to the complete layer by adjoining the unused row. The four-strip Gram on these columns bounds each ordered A-layer eigenvalue by the min–max principle. Two lattice translations give twelve momentum sectors. The operator that maps the strip columns to physical vectors intertwines simultaneous spin rotations. On a strip spin s times the free row it suffices to diagonalize J₋J₊ at M = 0, where it equals J². Orthogonality and direct Casimir residuals enclose the spin frames. A normalized ladder-step check ties all magnetic components of each strip multiplet to its central-weight phase. The largest momentum block before this spin decomposition has dimension 3,198 and the largest spin and momentum block has dimension 753. [Spin-resolved deficit](../spin_deficit.py) and [overlap contraction](../character_deficit.py).
 8
 9  The complete central A-layer weight has dimension 1,703,636. A second calculation applies its translated integer Hamiltonian to low Ritz vectors. A spin projection commutes with the Hamiltonian, so the Ritz energy error after projection is bounded by the full residual divided by a lower bound on the projected norm. When n disjoint inclusions lie below the lower bound on the (n+1)st eigenvalue in the same spin and momentum, these inclusions exhaust the first n levels. In particular the first two A singlets at zero momentum are near −36.39141179 and −35.02583693. The A ground multiplet at momentum (0,π) has spin one and energy near −35.69425631. The complete B central weight has dimension 924. [A inclusions](../spin_inclusion.py) and [complete B-spin decomposition](../sector_schur.py).
10
11  A second strip calculation at t = −7.4 refines zero momentum. Its largest spin block has dimension 1,488. In spin one, the second reference level is at least −33.889951. A trial residual encloses an eigenvalue near −34.213753. The two facts identify the lowest spin-one multiplet in this sector. This removes a low unresolved reference level from the physical triplet comparison. [Selective spin inclusion](../sector_krylov_count.py).
12
13  ## Retaining the coupling
14
15  Choose a reference spectral subspace P in one physical spin and momentum sector, with Q its orthogonal complement. Let T = PKP and V = QKP. For z below the certified complement of A+B+c+d, put G = [Q(A+B+c+d−z)Q]⁻¹ on Q. Positivity of K gives K ≥ KP T⁺ PK, with the inverse interpreted on the support of T. Eliminating Q from this positive update gives the lower Schur form
16
17      P(A+B+c+d−z)P + T (T + V†GV)⁺ T.
18
19  For any matrix X, the second term is bounded below by TX + X†T − X†(T+V†GV)X. This inequality also holds when T is singular. Each tested z therefore gives a physical lower bound once the reduced matrix is positive and the complementary reference bound exceeds z. The arithmetic verifier uses explicit matrix errors and a downward-directed endpoint. [Full B-layer comparison](../sector_schur.py).
20
21  In total spin zero, keep the two low A singlets at zero momentum times the complete B singlet space at the selected momentum. The latter has dimension 14 at both (0,0) and (0,π). The separate scalar self-energies preserve spin and momentum in each layer. The interlayer spin exchange sends the two singlets to spin one in both layers. Its nonzero momentum transfers go to orthogonal reference channels, and the uniform mode annihilates the singlets. The scalar A transfer uses a 12-step block Krylov space with residual correction. For a positive complementary operator M ≥ gI, a target vector w and an approximate solution y, the exact inverse quadratic form is 2 Re⟨w,y⟩−⟨y,My⟩+⟨w−My,M⁻¹(w−My)⟩. The residual term is at most ‖w−My‖²/g. The same identity applies to the vector transfers, using a separate ten-step two-column Krylov space at each transfer momentum and the complete B triplet spectrum. The B transition matrices retain off-diagonal entries between distinct B singlets. [Full B-singlet comparison](../b_singlet_space.py), [A vector inverse](../vector_inverse.py) and [scalar residual Gram](../scalar_krylov.py).
22
23  For the low physical triplets at momenta (0,0) and (0,π), retain the A(0,π) triplet times the corresponding B singlet. Exchange sends B into spin one and A into spins zero, one and two. The B singlet contracts the two vector operators isotropically, so all transfer norms again follow from scalar correlations. The other momenta and all higher physical spins retain their certified sector bounds, including the sectors with no retained low product. [Triplet transfer verifier](../transfer_triplets.py).
24
25  In the physical (0,π) singlet sector an unretained reference product lies at −47.92862 to the displayed precision. Enlarge the 28-dimensional retained space by its A(0,π) singlet times the B(0,0) ground singlet. The mean interlayer exchange vanishes between the two families because its transfer coefficient is zero at (0,π). Their scalar fluctuation vectors have different layer momenta. Cauchy–Schwarz bounds the cross term of the remaining vector fluctuations in the complementary inverse. The resulting 29-column comparison gives a physical lower bound of −47.696223797 in this sector. [Extended singlet comparison](../singlet_extension.py).
26
27  Taking the minimum over all physical sector certificates gives −47.902143790. The lowest competing spin or momentum sector has energy at least −47.78995093. Since the global upper witness lies below this value, every ground state is a zero-momentum singlet. Multiplicity within that sector remains undetermined.
28
29  ## Independent physical upper witness
30
31  Start with the product of two independently spin-averaged layer trial vectors for the bare Hamiltonian. At finite volume this is an admissible physical density matrix. Apply I + Σ aᵢVᵢ on both sides, then normalize. The three Vᵢ transfer momenta along x, along y, or along both directions. Translation invariance makes their norm Gram and their bare-layer energy cross terms diagonal. Their mixed physical interlayer energies use the ordered three-spin tensors of each layer. Repeated sites contribute the spin commutators. The three numerical optimizer coefficients are converted to rationals before the independent replay evaluates the quotient and its residual allowance. [Fourier variational verifier](../fourier_trial.py).
32
33  ## Reproduction
34
35  The immutable run directory is `autoTQFT-data/work/runs/fibonacci-3x4-coupled-20261115`. Its three complete nine-site strip frames and the positive-remainder input are in the sibling run `fibonacci-3x4-full-layers-20261114`. With these two paths as the first and second positional arguments, the consolidated verifier reads the frozen implementation, checks its digests, replays the selected lower and upper receipts, and checks that the endpoints share the same Hamiltonian and energy units. [Replay command](../replay_rectangular.py).
```

## PROOF: rectangular-singlet-residual.md
`../journal/rectangular-singlet-residual.md`  sha256 00c2ec31ec933dfd

```
  1  # A full-sector residual certificate for the periodic 3 × 4 Fibonacci bilayer
  2
  3  At λ = 1, in units of total energy divided by J_ref, the physical ground energy satisfies
  4
  5      −47.8768838752 ≤ E₀/J_ref ≤ −47.8768270899.
  6
  7  The rational endpoints have difference 0.0000567853.
  8  Each calculation uses the same twelve-rung Hamiltonian with both periodic translations.
  9  The preceding certificate places every ground state in the zero-momentum total singlet sector and gives every other sector the lower bound −47.78995093.
 10  [Previous sector certificate](rectangular-coupled-proof.md).
 11
 12  ## Counting the first excited level in the selected sector
 13
 14  Take the first two zero-momentum singlets of the A reference layer times all fourteen zero-momentum singlets of B.
 15  The preceding positive-remainder comparison gives a lower matrix for the Schur complement on these 28 columns.
 16  Its complementary reference has energy above −47.67651914.
 17  For a test energy z below this floor, congruence with the strictly positive complementary block identifies the number of negative eigenvalues of the comparison operator with that of its Schur complement.
 18  If the second eigenvalue of the lower matrix, in increasing order and including multiplicities, exceeds its operator-error allowance, the comparison has at most one eigenvalue below z.
 19  Operator ordering and the min–max principle transfer the same count to the physical Hamiltonian.
 20  The audited threshold rounded down is β = −47.676527265.
 21  A physical trial has energy below β.
 22  This proves both existence and uniqueness below β in this sector.
 23  [Index test](../b_singlet_space.py).
 24
 25  ## Spin coupling and a physical variational trial
 26
 27  Write F_q^α = Σⱼ exp(iq·j) Sⱼ^α/√12 in each layer.
 28  The interlayer exchange is Σ_q c_q F_A,q · F_B,−q.
 29  The nine nonzero coefficients follow by the exact character transform of the twelve-site kernel.
 30  In a total singlet the layer spins agree.
 31  For each spin s choose a highest-weight multiplicity vector in each layer.
 32  Lowering generates its magnetic partners with the positive ladder convention.
 33  Pair the two multiplets by summing their (m,−m) products with coefficients (−1)^(s−m)/√(2s+1).
 34  This is an isometry from the tensor product of the two multiplicity spaces.
 35  Opposite layer momenta impose zero total momentum.
 36
 37  In this representation a spin-preserving exchange between highest weights has coefficient −(s+1)/s times the two longitudinal F^z matrix elements for s>0.
 38  Indeed a vector operator within a spin-s multiplet is a multiplicity matrix times the angular momentum, its highest longitudinal matrix element is s times that matrix, and J_A·J_B = −s(s+1) on the singlet.
 39  The coefficient for a transition from s to s+1 is −√[(2s+3)/(2s+1)]/2 times the two raising matrix elements.
 40  To see the normalization, take the output magnetic pair (s+1,−s−1).
 41  Only F_A^+ F_B^−/2 acting on the input pair (s,−s) reaches it.
 42  A rotation by π about the y axis maps a highest weight to a lowest weight and F^+ to −F^−.
 43  The ratio of the two singlet coefficients at these extreme pairs gives the square root in the formula.
 44  The reverse transition is the adjoint.
 45  The rank-one selection rule exhausts the possible output layer spins.
 46  The uniform exchange contributes −s(s+1)/12.
 47
 48  The trial uses all B multiplicities and adaptive A-layer directions.
 49  After expanding from the bare-layer product, three Ritz calculations used 1, 37 and 589 A columns.
 50  The final coefficient arrays have total Schmidt rank 544 across 36 spin and momentum blocks.
 51  Their A and B spins run from zero to two.
 52  The complete zero-momentum physical singlet sector has dimension 14,011,136.
 53  The centered-action test includes every output from these arrays, including spin three.
 54  In the first contraction its spin-three sector alone has residual norm 0.000902197 to the displayed precision.
 55  Disjoint spin and momentum blocks add in squared norm.
 56  [Trial construction](../singlet_ritz.py) and [highest-weight matrices](../singlet_coordinates.py).
 57
 58  ## Certification of the Rayleigh quotient and the full residual
 59
 60  The independent verifier first expands the stored pairs of factors into binary64 matrices X.
 61  It takes the resulting entries of X as the definition of the trial.
 62  On the A side the exact physical trial uses P_s X, where P_s projects onto the kernel of J_+ at magnetic weight s.
 63  Every larger spin has J₋J₊ ≥ (2s+2)I there.
 64  Thus the A projection distance is bounded by the root sum of ||J₊X||²/(2s+2) over all blocks.
 65  On the B side project each supplied frame V to the same kernel and use the isometric polar factor of P_s V.
 66  If the measured Gram error is η and the leakage norm is δ, the distance to this exact frame is at most δ+2(η+δ²) for η+δ²<1/2.
 67  The exact difference of consecutive magnetic-weight dimensions equals the number of frame columns in each momentum.
 68  Hence these polar frames exhaust the outgoing B spaces.
 69  The measured bounds on the A distance and the largest B frame distance are 2.46 × 10⁻¹⁰ and 1.34 × 10⁻¹⁰, rounded up.
 70
 71  For z = −47.87682871508996, let Y denote the computed unprojected centered action.
 72  The normalized trial mean is determined by its centered numerator.
 73  The full physical residual is bounded using one range vector W per outgoing block.
 74  With p = J₊/√12, the identity P_s(Y−p†W) = P_sY holds for every W.
 75  Consequently ||Y−p†W|| bounds the projected residual from above.
 76  The construction chooses W to remove the possible s+1 and s+2 components.
 77  Certification needs only the stored floating-point value obtained for W during replay.
 78  This argument also covers the magnetic-weight components produced by roundoff.
 79
 80  The arithmetic uses the following absolute bounds, all in standard orthonormal orbit coordinates.
 81
 82  - The Fourier tables contain integer pairs for rational and √3 parts.
 83    A raising matrix entry is assembled from at most twelve one-site transitions on an orbit representative.
 84    The square-root amplitude includes the source-to-destination orbit-size ratio.
 85    Each orbit column has at most twelve raising transitions.
 86    The adjoint has at most twelve lowering transitions per column, which gives the same row bound.
 87    The uncompressed site-space absolute norm bounds the orbit-space absolute operator norm by compression onto the positive orbit vectors.
 88    It is at most 7 for A raising, 5.2 for A longitudinal, 3.5 for B raising and 1.74 for B longitudinal.
 89    This also bounds adjoint actions.
 90    The bare Hamiltonians use exact integral quadratures.
 91    The certified assembly error is below 10⁻⁹ in operator norm.
 92    The verifier checks an absolute row and column sum at most 350 in each applied bare block and at most 160 entries in a bare row.
 93  - For complex binary64 dot products of length n the componentwise error is bounded by γ = 8nu/(1−8nu), with u = 2⁻⁵³.
 94    Sparse spin actions use at most twelve terms per matrix row.
 95    B-frame contractions have inner dimensions at most 80, with at most 26 highest-weight columns.
 96    The absolute norm of a frame is at most its Frobenius norm, below √26(1+10⁻⁵).
 97    A bare B compression, including both frame operations, costs less than 4 × 10⁻⁹ times the input norm.
 98    This uses γ at n=80 times 350·26 for each of the two products, plus the certified assembly error.
 99    For a spin transfer, two such B-frame operations, its local spin action, the A spin action and the final multiplication by the B matrix cost less than 3 × 10⁻⁹ per input norm and unit Fourier coefficient.
100    The bound follows by using 7 and 3.5 for the local absolute norms, 26 for a pair of frames, 2 for the recoupling coefficient, and the same γ for each product.
101    The induced direct-sum bound sums each single-transfer bound once per incoming spin and momentum.
102    Each direction is a partial shift of these labels.
103    With at most 27 incoming terms, summation and both bare terms fit inside 10⁻⁶ times the full input norm.
104    The separate B Gram allowance is 3 × 10⁻¹¹, and the raising leakage allowance is 3 × 10⁻¹¹ before rescaling by √[12/(2s+2)].
105    Powers, orbit indices and the integer quadratures use integer arithmetic.
106  - For displacement bounds the unprojected centered action has norm below 1000.
107    A direct term count bounds the bare A and B Hamiltonians by 387 and 90, using pair norms at most 3S² and chirality norms at most 6S³.
108    The absolute recoupling coefficients are at most 2 within one spin and √3/2 across spins.
109    The Fourier coefficients sum to 3.
110    The longitudinal exchange then costs at most 54 and the two raising directions together cost less than 125.
111    Including |z|<49 leaves room inside 1000.
112    Replacing an exact B frame by one at distance δ in both bra and ket costs less than 1000δ in the centered action, using twice the sum of the B bare and exchange bounds with the factor 1+δ.
113    Moving the A trial by distance d costs at most 1000d in residual norm and 1000d(2||X||+d) in the centered numerator.
114    Final inner products use blocks of 1024 terms and an accurately rounded scalar sum.
115    Their relative squared-norm allowance is 3 × 10⁻¹¹.
116    For the last subtraction Y−p†W an absolute allowance of 2 × 10⁻¹⁰(1+||Y||+||W||) covers assembling and applying p† and the subtraction.
117
118  The two full contractions give unpadded residual norms 0.003272762680979 to the displayed precision.
119  After the action, spin, norm and arithmetic allowances, the squared normalized residual about z is at most 0.000010720008, rounded up.
120  This also bounds the variance about the physical Rayleigh mean μ.
121  Its certified upper bound is −47.8768270899.
122  [Independent residual replay and outward arithmetic](../singlet_residual_certificate.py).
123
124  ## Completing the square on the physical sector
125
126  Let ψ be the exact normalized trial and let L be a certified lower bound in its physical sector.
127  For every unit y perpendicular to ψ, the trace of H on their two-dimensional span is at least L+β by the min–max principle.
128  Hence QHQ ≥ γQ for Q = I−|ψ⟩⟨ψ| and γ = L+β−μ_upper.
129  Write r = QHψ and let v bound ||r||².
130  For γ>μ_upper, put c = μ_lower−v/(γ−μ_upper).
131  The quadratic form of H−cI on aψ+y has the exact decomposition
132
133      (γ−c) ||y+a r/(γ−c)||²
134        + ⟨y,(QHQ−γQ)y⟩ + |a|² [μ−c−||r||²/(γ−c)].
135
136  All three terms are positive semidefinite.
137  This gives a finite-system SOS by taking the positive square root of the middle block.
138  Its support can include all twelve rungs.
139  Starting from L = −47.902143790, the successive downward-rounded lower endpoints are −47.8768916033, −47.8768838773 and −47.8768838752.
140  Each lies below the previously certified lower bound on every other spin or momentum sector.
141  The variational upper endpoint and the lower certificate together give a physical total-energy width of 567853/10¹⁰.
142
143  The immutable run is `autoTQFT-data/work/runs/fibonacci-3x4-singlet-accuracy-20261115`.
144  It contains the final trial, the second-level certificate, both independent full-action contractions and the replay scripts.
145  The Cartesian check uses two independent four-spin-half layers to exercise all three recoupling transitions.
146  Direct physical-site Fourier matrix elements on the twelve-site layers also check the orbit phases, the spin-three-half amplitudes and the real-space exchange normalization.
147  [Coordinate controls](../singlet_coordinate_check.py).
```

## PROOF: rectangular-singlet-precision.md
`../journal/rectangular-singlet-precision.md`  sha256 5eaf50f5637dc595

```
  1  # Precision of the physical 3 × 4 singlet certificate
  2
  3  On the periodic Fibonacci bilayer at λ = 1, the ground energy satisfies
  4
  5      −47.8768295235574 ≤ E₀/J_ref ≤ −47.8768295221328.
  6
  7  The exact rational width is 7123/5,000,000,000,000 = 1.4246 × 10⁻⁹.
  8
  9  The 3 × 4 certificate uses the physical second eigenvalue bound β = −47.676527265 in the zero-momentum singlet.
 10  The other spin and momentum sectors have a common lower bound of −47.78995093.
 11  Energies here are total energies divided by J_ref.
 12  The complementary square, the conventions for spin coupling, the periodic Hamiltonian and its exact Fourier coefficients are given in the [preceding proof](rectangular-singlet-residual.md).
 13
 14  ## Refining the physical trial
 15
 16  The search starts from the previous trial at −47.87682871508996.
 17  At each step all Schmidt columns of the current state remain in the next trial space.
 18  The dominant singular directions of the full residual in each spin and momentum block and their first three bare A-layer Krylov iterates enlarge this space.
 19  A Ritz calculation determines the new coefficients, and the full physical action gives the stopping test.
 20
 21  | Refinements | A columns in the new Ritz space | Full residual norm |
 22  |---:|---:|---:|
 23  | 0 | previous trial | 3.272762681 × 10⁻³ |
 24  | 1 | 2,080 | 5.444512733 × 10⁻⁴ |
 25  | 2 | 2,610 | 1.355685575 × 10⁻⁴ |
 26  | 3 | 2,704 | 4.738272689 × 10⁻⁵ |
 27  | 4 | 2,459 | 1.425390881 × 10⁻⁵ |
 28
 29  Counting all 71 occupied spin and momentum blocks gives 923 Schmidt columns in the final trial, with layer spins from zero through five.
 30  The physical singlet sector has dimension 14,011,136.
 31  The independent action also includes outgoing layer spin six.
 32  For example, its contribution to the unpadded residual norm is 3.7393 × 10⁻⁹.
 33  The four refinements and their residual checks took 631.58 seconds, with a measured peak resident set of 24,415,862,784 bytes.
 34  [Refinement code](../singlet_refinement.py).
 35
 36  ## Centered quadratic form
 37
 38  Let Xₐ be the coefficient matrix of one pair of opposite layer momenta and equal layer spin.
 39  Its entries are the binary64 numbers obtained by multiplying the two saved Schmidt factors.
 40  These entries define the trial before its A spin projection.
 41  The definition requires no accuracy assumption about how the variational search generated the factors.
 42  The exact B coordinates use the isometric polar factors of the projected B frames.
 43  Let K denote the unprojected, Hermitian highest-weight action formed with these exact B frames, including the shift −zI.
 44  Writing P for the direct sum of exact highest-weight projections on A, the projected operator PKP is the exact centered physical Hamiltonian in the coupled singlet coordinates.
 45  The unnormalized centered trial numerator is ⟨PX,KPX⟩.
 46
 47  The verifier evaluates the real part of ⟨X,KX⟩ block by block.
 48  A non-diagonal Hermitian pair contributes twice the real part of its single directed matrix element.
 49  For an edge a→d acting through A and B matrices, an error ε in its action on Xₐ contributes at most ||X_d||_F ε to the quadratic form.
 50  Consequently even the roundoff on an edge between weakly populated sectors carries both trial weights.
 51  Bare terms are handled separately on each occupied block.
 52  Within a block the calculation applies H_A to X, adds the bare B action and subtracts zX before taking the inner product.
 53  An independent calculation applies every directed edge, including those landing outside the support of X, to bound the full residual norm.
 54
 55  ## Certified arithmetic
 56
 57  Use u = 2⁻⁵³ and gₙ = 8nu/(1−8nu).
 58  For a complex matrix product with inner dimension n, the entrywise error is bounded by gₙ times the product of the absolute operand matrices.
 59  The induced norm of an entrywise absolute sparse matrix is at most the square root of its largest row sum times its largest column sum.
 60  Observed sparse shapes and the integer Hamiltonian quadrature bounds from the [coordinate replay](../singlet_residual_certificate.py) apply throughout.
 61  The endpoints are rounded outwards with rational arithmetic.
 62
 63  For a supplied B frame V, the verifier bounds the Gram defect by the computed ||V†V−I||_F plus gₙ||V||²_F and the identity-subtraction allowance.
 64  The exact raising gap at magnetic weight s is 2s+2 for J₋J₊ on the orthogonal complement of the highest weights.
 65  This gives a bound l on the distance to that subspace from the measured raising residual.
 66  If the Gram defect bound is h, the displacement to the exact isometric polar frame is at most l+2(h+l²).
 67  Each momentum has the full number of B highest weights.
 68  For a sparse spin transfer the normalized site-space absolute norm caps are 7 and 3.5 on A and B raising maps.
 69  The longitudinal caps are 5.2 and 1.74.
 70  Each local symbol, its orbit normalization and coalescing at most twelve contributions cost at most 128u times the corresponding site-space cap.
 71  Application to a vector incurs the additional twelve-term dot-product allowance.
 72  Compressing the B map propagates the two frame displacements, the local matrix error and its dense matrix-product error in order.
 73  The A action then uses this B error and the row and column sums of the computed B compression.
 74  The verifier records separate bare-layer, exchange, and spin-projection allowances. [Quadratic-form arithmetic](../singlet_precision.py).
 75
 76  Put e = X−PX and let d bound ||e|| in the direct-sum Frobenius norm.
 77  Each block contributes at most 12||F⁺₀Xₐ||²_F/(2s+2) to d², including its measured spin-action error.
 78  The correction to the centered numerator is
 79
 80      ⟨PX,KPX⟩ − ⟨X,KX⟩ = −2 Re⟨e,KX⟩ + ⟨e,Ke⟩.
 81
 82  Thus its absolute value is at most 2d||KX||+1000d².
 83  The independent residual replay supplies an upper bound on the unprojected ||KX||, and the previous operator estimate gives ||K||<1000.
 84  The exact squared norm of the projected trial is ||X||²−||e||².
 85  These two estimates enclose its normalized physical Rayleigh mean μ.
 86  The centered residual norm divided by the lower trial norm bounds the standard deviation about μ as well.
 87
 88  For a prior energy lower bound L and a certified variance v, the square on the orthogonal complement yields the lower endpoint
 89
 90      μ_lower − v/(L+β−2μ_upper),
 91
 92  provided the displayed denominator is positive.
 93  Inserting the resulting lower bound back into the denominator preserves the certificate.
 94  The global variational upper endpoint is μ_upper rounded up.
 95  The new construction uses the same finite-system SOS on twelve rungs.
 96  [Verifier and rational endpoints](../singlet_tight_certificate.py).
 97
 98  ## Physical enclosure and replay
 99
100  For the final trial the measured centered residual is 1.42539088084 × 10⁻⁵.
101  Its certified upper bound after normalization is 1.525844 × 10⁻⁵, rounded upwards.
102  The physical variance is therefore at most 2.32820 × 10⁻¹⁰.
103  The inherited second-level lower bound and the trial energy differ by more than 0.20030.
104  For the real centered numerator, the bare-layer and interlayer arithmetic errors are at most 1.164 × 10⁻¹⁰ and 1.471 × 10⁻¹¹, respectively.
105  The full numerator error including spin projection is below 1.311 × 10⁻¹⁰.
106  Starting at −47.8768838752, the first two square completions give the downward-rounded lower endpoints −47.8768295235577 and −47.8768295235574.
107  The outward-rounded Rayleigh upper bound is −47.8768295221328.
108  The other spin and momentum sectors lie above both endpoints.
109
110  The input manifest and receipts are in `autoTQFT-data/work/runs/fibonacci-3x4-singlet-1e8-20261115`.
111  Search and certification compute the physical action in different contraction orders.
112  The run includes its binary64 trial, initial sector and model bindings, arithmetic allowances and endpoint receipts.
113  The first evaluation of the physical certificate took 169.77 seconds and used a peak resident set of 17,097,605,120 bytes.
114  A second process using two threads reproduced the rational endpoints in 169.30 seconds.
115  The previous trial with the refined scalar verifier gives an interval of width 5.35216733 × 10⁻⁵.
116  This comparison quantifies the part of the improvement from refining the physical trial itself.
117  [Trial and arithmetic controls](../singlet_precision_check.py).
```
