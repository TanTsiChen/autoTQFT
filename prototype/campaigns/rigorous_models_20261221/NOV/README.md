# Novelty checker
Independent adversarial prior-art audit of candidate models. Add a claim card to candidates/ (NN_name.md: claim as
features F1..F5, what would kill it, seed precedents, source files), then launch:
  tmux new-session -d -s rig-NOV -n compute -c <root>/NOV "<root>/run_thread2.sh NOV 0 prompt.txt"
(or prompt_<card>.txt for a single new card). Literature helper: ../tools/lit.py (cached in litcache/, paced, retries).
Output: REPORT.md, logs/search_log.tsv, final_message.md.

## Replaying the audit offline

Run these commands from NOV with the existing litcache directory.

```sh
python screen.py
python check_search.py
```

The first command reads the cached records with network access disabled in the helper. It rewrites logs/screen.tsv with title and abstract tags, including overlapping INSPIRE versions. The second command checks query coverage, raw counts, bibliography files, local PDFs, report links, message length and disk usage. It rebuilds logs/coverage.tsv. A dash there means that the source did not supply a list. Zero means the source returned a list with zero entries.

Seeds are grouped by card in seeds.txt. Card 05 also uses 01 and 03. Backward targets are in backward.txt. Each line number of keywords.tsv is part of its raw file name, for example logs/kw05_155.txt. Append new queries to preserve those links. The .err files preserve index and throttling diagnostics. logs/search_log.tsv retains all attempts, including interruptions and retries.

The original shared helper is read-only. For this run Semantic Scholar stopped after two exhausted requests. continue_cites.py uses inspire_only.py for remaining forward lookups and skips completed IDs. The local bibliography extractions in local_refs.py filled missing backward lists. The report describes scope, screening and index limitations. The paper filenames in refs/ use an underscore for the slash in older arXiv identifiers.

## Round 2

The appended sections use the current manuscripts linked in REPORT.md. The handoff concerns cards 06–09 only. The first five verdicts and their historical search totals stay in the original part of the report. The same seed, keyword, bibliography and log files now cover both rounds. Where a lookup recovered a previously missing index, the supplementary union has an `_r2` suffix. The screen uses the full cached abstracts. Open citations, external priority, reuse inside the program and checks of numerical constants in the manuscripts are separate questions.

The second pass rebuilds both logs/coverage.tsv (per seed) and logs/card_coverage.tsv (per card and shared unions). The totals use the last completed lookup for each seed. The earlier totals in REPORT.md are historical. For the new scope use the 06-09 row. Source availability and the limits of the three locally recovered Semantic Scholar responses are documented at the end of REPORT.md. The offline pass includes the original versions even after a recovery.

The serial lookup driver r2_lookup.py accepts card numbers for forward lists and kw-prefixed card numbers for keyword lists. It skips attempted batches. Its source-stop counter is scoped to the recorded second round. The direct bibliography extractor r2_bibliography.py handles the two-column interruption in Chen et al. and the alphabetic keys in Yang. The raw helper output is capped at 1,500 characters per abstract. The screen reads the full cached versions.

## Round 3

REPORT.md keeps 01–09 intact and numbers the additions 10–13. The review order and the four paragraphs in final_message.md are 11, 10, 12, 13. The first independent selections in logs/shortlist.tsv predate the corresponding thread-note reviews. Follow-ups from the citation searches can change the closest comparison. In particular the Wang paper for 11 appears on the Castelnovo et al. and Nachtergaele et al. trails. The report distinguishes direct claims in papers from deductions by substitution, grouping sites or evaluating an observable.

The two offline commands above cover all three rounds. Check the 10-13 row of logs/card_coverage.tsv for the new cards as a group, with one copy of each shared seed. The 01-13 row includes the earlier cards. The linked citation counts use the latest completed union per seed. The four refid columns in the card table report additional searches for literal arXiv identifiers in INSPIRE reference metadata where the linked list was missing or empty. In logs/coverage.tsv the last three columns give the corresponding hits, abstracts and raw filename. These rows can duplicate other searches. Keep them separate from the linked unions. Column values of zero or a dash do not support negative conclusions.

For the recorded search, r3_lookup.py ran the helper serially with the same card and kw prefixes as round two. The fresh Semantic Scholar calls stopped after two exhausted requests, with INSPIRE and cached responses available thereafter. The per-seed fallback in r3_supplement.py uses the same pacing. Entries beginning with refid_ are distinct from the multi-ID exploratory queries in keywords.tsv. Supplementary direct bibliographies in r3_bibliography.py recover missing or incomplete index lists from primary texts. Some PDFs were already available in the workspace. Their acquisition rows distinguish those copies from network downloads. No remote access is needed for verification.

## Round 4

REPORT.md retains the original 01–13 verdicts and appends 14, 15(a), 15(b) and 16. The three paragraphs in final_message.md cover only the new cards. The 14-16 and 01-16 rows in logs/card_coverage.tsv give current and cumulative totals. The forward counts use one completed lookup per seed, with duplicate INSPIRE versions and literal-reference lists recorded separately. logs/shortlist.tsv distinguishes initial selections from later leads.

Run the two offline commands above after a change to the query history. The checker also verifies the saved 01–13 report prefix, the current handoff order, the local text of each source and the PDF hashes for supplemental copies in the other threads. For the independent checks of contact counts, selected fusion coefficients, boundary vectors and wall actions, run `python r4_checks.py` from NOV with the adjacent source directories available. This reads the exports without invoking the authors' programs.

The recorded serial searches use r4_lookup.py, with card numbers for citations and kw14, kw15 or kw16 for keyword batches. After Semantic Scholar exhausted two requests the driver used INSPIRE alone. r4_supplement.py handles missing or empty unions. r4_bibliography.py extracts full reference lists where the index was incomplete or unavailable. The Evans–Pinto sequel has a Crossref record and an OpenAlex access record in logs/. Access to the full journal article failed. The DOI queries are logged separately from the arXiv seeds.

For disk usage, r4_papers.py retains the supplemental text and records each original PDF's SHA-256 in logs/search_log.tsv. An `ok text` entry gives the read-only source path or the arXiv HTTP status. The latter records the digest at download time. Only the four core new fracton PDFs are retained as PDFs inside NOV. All prior PDFs remain in place.

## Round 5

The report and four handoff paragraphs follow the requested priority order 17, 19, 20, 18. The checker verifies the original 188,100 bytes covering 01–16 and uses the 17-20 and 01-20 rows of logs/card_coverage.tsv for the new and cumulative counts. A shared forward batch contributes once to a union. An indexed or direct bibliography counts as one backward target. Review logs/shortlist.tsv for the initial comparisons before the author notes, and REPORT.md for subsequent leads.

Run the two offline commands at the top to rebuild the tables. Run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python r5_checks.py` with SymPy and the sibling directories available to check selected coefficients, graph counts, subcategories and transfer identities using exact arithmetic. The script reads the model exports. It does not run any authors' proof programs.

The recorded searches used r5_lookup.py for paced keyword and seed queries, with r5_queue.py for shared seeds and literal INSPIRE reference searches. `python r5_queue.py remaining` is an offline inventory. The two exhausted Semantic Scholar requests triggered the INSPIRE-only fallback. r5_bibliography.py handles the numbered or keyed references in primary texts when the index was unavailable. It verifies existing extractions on replay. r5_papers.py keeps extracted texts and logs PDF origins and hashes, retaining the earlier archive.

To keep both file sizes and allocated space below 1 GB, r5_cache.py stores large cached responses in gzip format. This includes 29 earlier replies larger than 600,000 bytes. It checks the decompressed bytes against the original before keeping just the compressed file. The query hash in litcache/index.tsv is unchanged. Both screen.py and inspire_only.py read either form using r5_cache.read_reply. The shared online helper recognizes only raw cache files, so use the offline screen for replay.

## Round 6

The new sections and the two handoff paragraphs follow cards 22 and 21 in that order. The checker verifies the original 246,668 report bytes for 01–20. Use the 21-22 row of logs/card_coverage.tsv for this round and the 01-22 row for the union. The original shortlist is in logs/shortlist.tsv. The report distinguishes later discoveries from the comparisons selected before reading the round-eight novelty notes.

Run the two offline commands above to regenerate the coverage tables. The recorded searches used r6_lookup.py and r6_queue.py with the shared client and the existing source-stop fallback. `python r6_queue.py remaining` checks for uncovered seeds and bibliographies. The 94 replay-cites entries reflect earlier index coverage. r6_replay.py invokes the CLI with cached responses only, checks the saved output byte for byte and skips logged replays. The screen reads unabridged cached responses, including gzip replies. For storage, the same lossless packing used in round five was extended to older replies over 12,000 bytes except identifier lookups. Online service refreshes are separate from replay. r6_bibliography.py extracts the two new full reference lists from downloaded texts. Supplemental PDF extraction followed r5_papers.py, retaining text, origin and digest. The PDF of hep-th/0201173v1 was retained for the primary table comparison.

Run the following from NOV with the read-only sibling exports available.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python r6_checks.py
python r6_oct.py
```

The first reader needs SymPy. It checks B's bare entries, transfer identities and scale arithmetic, a local commutator estimate, C's file digests, clock inertia, signed holonomies, subcategories and coordinate counts. The second uses only the standard library. It transcribes the 2002 super-octahedron table shown in logs/r6_table2.png and compares it with the balancing formula from C113, distinguishing the printed matrix from the normalization correction explained in REPORT.md. It computes fusion from the corrected table by exact Verlinde sums and prints the simultaneous label map. Neither script invokes a thread's construction code or performs numerical simulation.

The second reader also needs the later C113 export at ../C/results/r9/c113_torus.json. It contracts the shear and quarter-turn on the 132 raw labels with the exported basis. The resulting matrix and twist comparison checks the finite algebra in the addendum. It does not verify the analytic transport limit.

## Round 7

The new report sections and the four paragraphs in final_message.md follow the priority order 23, 24, 26, 25. The checker compares the first 305,527 bytes of REPORT.md with the saved SHA-256 for cards 01–22. The initial comparisons in logs/shortlist.tsv precede the reviews of the corresponding author notes. The report labels deductions from published models separately, including the two-position encoding of the Fell Hamiltonian.

Run the following offline from NOV with the read-only sibling sources and exports available.

```sh
python screen.py
python r7_queue.py remaining
python r7_checks.py
python check_search.py
```

The queue lists seeds lacking an attempt and targets lacking a bibliography. An empty queue can coexist with failed index lookups. The screen uses full cached abstracts where available. The checker rebuilds logs/coverage.tsv by seed, logs/card_coverage.tsv by card and logs/additional_coverage.tsv by supplemental citation page. Use the 23-26 and 01-26 rows for this round and the cumulative union. Shared seeds count once per union. Literal INSPIRE reference matches have separate columns. The two saved Semantic Scholar pages from A and twelve OpenAlex journal citation pages can overlap the primary lists and are counted separately. Failed and empty requests carry no weight in the verdicts.

The recorded searches used r7_lookup.py and r7_queue.py for paced requests, r7_replay.py for byte comparisons of 104 shared lists, r7_extra.py and r7_oa.py for the additional pages, and r7_data.py for two repository inventories and their documentation at recorded commits. After two exhausted Semantic Scholar requests, r7_bibliography.py recovered 23 missing lists directly from papers. The new primary texts in refs/ have PDF origins and SHA-256 digests in logs/search_log.tsv. As in round six, r7_papers.py retained extracted text for supplemental reads and r7_cache.py checked decompressed bytes before removing the large raw cache copies. The offline reader accepts either form.

The standard-library reader r7_checks.py verifies selected gas couplings and counts, quartic unitarity and centre data, the qutrit star identity, both finite torus projections, matched spin determinants and leakage constants. It uses exact arithmetic. The checks do not establish the many-body gap proofs, the thermodynamic transport limit or the open heat-trace bound H5.

## Round 8

Cards 27 and 28 follow the original 357,259 bytes of REPORT.md. The SHA-256 check in check_search.py preserves cards 01–26. The two independent shortlists in logs/shortlist.tsv predate the respective round 10 author-note reviews. The handoff in final_message.md covers just the two new cards.

Run these checks offline from NOV with the sibling sources and exports accessible for reading.

```sh
python r8_queue.py remaining
python r8_bibliography.py
python screen.py
python r8_review.py 27
python r8_review.py 28
python r8_checks.py
python r8_words.py
python check_search.py
```

The queue lists missing attempts and missing backward lists. An attempted citation lookup can still have failed. The bibliography reader verifies ten primary lists including two expansions of short index lists. The screen uses full cached abstracts and keeps additional index versions. The review filter selects overlapping features for manual inspection and can take a title regular expression as its second argument. Filters do not decide priority. The final checker rebuilds logs/coverage.tsv, logs/card_coverage.tsv and logs/additional_coverage.tsv. Use the 27-28 and 01-28 rows for the round and cumulative unions. Literal arXiv references and journal-record supplements are separate from the primary trails.

The recorded queries used r8_lookup.py and r8_queue.py. The 97 shared forward trails were replayed through the offline client in r8_replay.py and compared with the stored bytes. A replay retains its original index date, service gaps and page limits. The four new OpenAlex citation lists used r8_oa.py. The new primary texts in refs/ are extractions by r8_papers.py and r8_stream.py. The log records PDF origin and SHA-256, including for the four read-only local copies. Large helper replies remain readable after lossless packing by r7_cache.py.

The standard-library reader r8_checks.py tests the C138 templates over the real number field, compares the two edge costs with Liu–Zhao, checks disk weights and bounds, reads the three gas tables and verifies layout witnesses, group counts and selected gap estimates. Its separate B176 calculation adds a register-number product and compares all wrong-number bounds. The modified interaction table exists only within the check. The NumPy reader r8_words.py uses bounded integer sums to verify the annular, open and disk power inequalities. Neither reader imports a construction program or simulates a lattice. These are local algebra and certificate checks. The report identifies which many-body proof steps still rely on the manuscripts.

## Round 9 physical models

The report appends cards 29, 30, 32 and 31 in the requested order. The original report through 28 and the first 2,915 search events form the previous round. The checks require the read-only A, B, C, D and tools siblings. Run from NOV with Python and SymPy available.

```sh
python r9_queue.py remaining
python r9_bibliography.py
python screen.py
python r9_review.py 29
python r9_review.py 30
python r9_review.py 32
python r9_review.py 31
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python r9_checks.py
python check_search.py
```

The queue reports missing attempts or bibliographies. An attempted citation lookup can be empty or unavailable. The screen classifies every cached title and full available abstract. The review script selects leads by overlapping topics and accepts an optional title regular expression. The checker verifies the first 407,158 report bytes, reconciles all primary trails, links, extracted bibliographies, coverage counts, four paragraphs and archive sizes. The 29-32 and 01-32 rows in logs/card_coverage.tsv give the round and cumulative unions. The cards sharing a previously archived alternate index page appear together in logs/additional_coverage.tsv. Count the page once. The 46 literal-reference lookups are listed separately in logs/coverage.tsv.

For provenance, r9_lookup.py, r9_queue.py and r9_source.py ran bounded queues. After two exhausted requests, Semantic Scholar and OpenAlex were stopped individually. r9_replay.py reran shared trails against the local cache and compared their CLI output byte for byte. It does not refresh the index date. r9_bibliography.py verifies 11 newly extracted reference lists including numbered endnotes. r9_papers.py retained extracted text and the PDF origin and digest for new papers. The sole withdrawn seed has metadata in logs/abs_math-ph_0108016.txt.

To stay below the directory limit, r9_cache.py packs large helper replies, including control-number lookups. The optional `--keywords` pass also losslessly packed 65 large, unlinked keyword display files as logs/kw*.txt.gz. The uncompressed and decompressed bytes were compared before removing duplicate copies. Read these with `gzip -dc` and the filename. The title and abstract screen reads the original service payloads through the gzip-aware cache reader.

The independent reader r9_checks.py uses exact arithmetic. It verifies the basis change from A’s one-particle matrix to Bachmann–Goller–Porta for arbitrary link signs, reconstructs the A moments and band estimate, checks B’s filter and degree calculation against the recorded rank, verifies D’s physical Pauli returns, signs and contact counts, and tests C’s triangle relations and dimension formulas. It does not run simulations or the authors’ construction programs. The global sector, spectral and topological arguments still depend on the manuscripts as specified in REPORT.md.

## Round 10 physical models

The appended sections cover 34 first, including A265 and A266, then 33, including both circuit layouts. The report prefix through 32 is fixed at 456,622 bytes and the first 3,374 search events belong to earlier rounds. Use the following offline checks from NOV with Python, pdftotext and the original read-only sibling directories available.

```sh
python r10_queue.py remaining
python r10_bibliography.py
python r10_checks.py
python screen.py
python r10_review.py 34
python r10_review.py 33
python check_search.py
```

The queue reports gaps in attempted searches and positive backward lists. The bibliography reader checks nine numbered paper lists against their sources. It includes endnotes, strips page markers and separates columns for three PDFs. The screen reads the full cached titles and abstracts. The review script prints the source batch and row for leads on either card and accepts a title regular expression as a second argument. The final checker verifies the frozen report prefix, per-seed forward calls and replays, bibliography and screening counts, links, message order and directory size. It rewrites logs/coverage.tsv, logs/card_coverage.tsv and logs/additional_coverage.tsv. See the 33-34 and 01-34 rows for the round and cumulative unions. Reference-string hits and duplicate index versions are separate from the primary counts.

The search used r10_source.py, r10_lookup.py and r10_queue.py with per-service stops. The 115 previously queried seeds went through r10_replay.py using the cached helper and original index subsets. An exact byte match leaves the original page limits and failures in force. After two exhausted Semantic Scholar requests the queue used the INSPIRE branch of the same helper. Six new backward calls could only check the local cache. Paper bibliographies cover all six. The 35 new texts in refs/ came from r10_papers.py. The search log records the SHA-256 of each PDF, including eight read-only local copies.

The archive uses lossless gzip for large helper replies, unlinked keyword displays and selected older unlinked text extractions with retained PDFs. Use `gzip -dc` on a .gz file to read the original bytes. The optional packing passes in r10_cache.py verify each copy before unlinking the duplicate. All round 10 seed texts and all linked report files remain directly readable. The raw cache reader accepts either storage format.

The standard-library reader r10_checks.py compares the 46 ion rows, evaluates the two return coefficients in the biquadratic field, and checks twists, fusion closure and nondegeneracy from the supplied braided data. For 33 it checks local operator identities, contacts, bridge signs, the fourth-order return, the reflection constant, winding inequality and dihedral orbit counts. It separately tests the original Gauss transformation and the altered ring with the identity contribution removed. These are exact local or algebraic checks. The thermodynamic estimates and the calibrated probe assumptions still require the manuscript arguments.

## Round 11 physical models

The two sections after byte 495,346 of REPORT.md concern D187 with D188 and D189, then A278. The first 3,651 search events are from earlier rounds. The new search adds 242 events. Run the following offline checks from NOV with the original sibling trees available for reading.

```sh
python r11_queue.py remaining
python r11_bibliography.py
python r11_checks.py
python screen.py
python r11_review.py 35
python r11_review.py 36
python check_search.py
```

The queue checks missing forward attempts and backward lists. A failed forward lookup counts as an attempt. Use the service columns in logs/coverage.tsv for availability. The bibliography reader verifies 179 entries taken from four primary papers. The screen reads the original cached titles and full available abstracts, including merged duplicates. The review command lists selected leads by ID and row in the source batch. A second argument can be a regular expression on titles. The final checker regenerates logs/coverage.tsv, logs/card_coverage.tsv and logs/additional_coverage.tsv, verifies the report prefix and linked files, and checks the order and size of final_message.md. Card rows 35, 36, 35-36 and 01-36 give per-card and combined counts. Each combined row counts a shared seed once. Literal arXiv-reference searches appear in separate columns.

The new queries used r11_source.py, r11_lookup.py and r11_queue.py. After the two exhausted Semantic Scholar requests, forward runs used the INSPIRE branch in inspire_only.py. The final Chen–Tata backward check used the local cache only, with the complete article bibliography extracted by r11_bibliography.py. The 94 old forward and nine old backward displays were checked with the lit.py command line and the original cached source selection in r11_replay.py. A byte match preserves the original gaps. The 31 additional paper texts came from r10_papers.py. It uses read-only local PDFs where available and otherwise streams PDFs to pdftotext, recording their origin and digest.

To stay within the storage limit, r11_archive.py packs large unlinked older forward displays as .txt.gz after a lossless byte check. Logs for the 33–36 seeds and all linked paths remain directly readable. Use the filename column in logs/coverage.tsv, or call r11_archive.display with the batch name. The cache and keyword compression from round 10 still applies. Reproduction does not require running a packing or online acquisition command.

The standard-library checks in r11_checks.py rebuild the contact list, support ranks, signs and gain inequalities of each island layout. They check the seven supplied moment tables, rational interpolation bounds and exponentially small winding estimates. For the ion proposal they recover the virtual routing, return coefficient and local cochain sign from the listed pair matrix elements. The braided checks compare the ordinary and twisted files with the frozen run hashes, verify the 16-metaplectic fusion products, evaluate ribbon traces, balancing and indicators, and test the reversed wire data with a single graded twist. They do not regenerate the input walks, rerun the full category verifier or certify the many-body and device arguments.

## Round 12 physical models

The report continues with 37 (A290) and 38 (C225). The physical comparison uses the number and dimension of individual sites and the support of a static interaction, and discusses hardware maturity separately. The independent starting lists and their dates are in logs/shortlist.tsv. The cutoff for the earlier report is 536,280 bytes and the previous log contains 3,893 events.

Run these commands from NOV for an offline check. The local calculations read the linked inputs from the adjacent A and C directories. The literature screen reads only the existing cache.

```sh
python r12_queue.py remaining
python r12_bibliography.py
python r12_ising.py
python r12_ions.py
python r12_atoms.py
python screen.py
python check_search.py
python r12_review.py 37
python r12_review.py 38
```

The queue checks for unattempted seed trails and missing bibliographies. The review accepts an optional title regular expression and lists source batch and row for each selected lead. The screen uses full available abstract text and both records of an index overlap. The checker verifies linked paths, handoff order and length, archive size, the earlier report hash and the round-specific seed and bibliography coverage. It writes logs/coverage.tsv by seed and logs/card_coverage.tsv by card and combined scope. See rows 37, 38, 37-38 and 01-38. Two previous OpenAlex batches shared with 37 are in logs/additional_coverage.tsv. Overlaps and literal-reference searches have their own columns.

For acquisition, r12_source.py and r12_lookup.py use the paced literature client. The new INSPIRE queries with explicit abstracts.value fields correct the initial ambiguous shorthand. The 29 new forward trails include 16 via inspire_only.py after two exhausted Semantic Scholar requests. The 103 earlier forward and eleven earlier backward trails were checked by r12_replay.py against the original cached service responses. Their retrieval dates and limits still apply. The primary bibliography reader checks seven lists including six newly extracted ones. Text acquisition followed r10_papers.py, retaining source and PDF digest. The existing helpers read packed cache replies, keyword displays and older forward displays. r12_archive.py also losslessly packs older unlinked text extractions where the original PDF remains available. No packing or online commands are necessary for replay.

The cyclic check in r12_ising.py evaluates the published orbifold matrices and Verlinde formula at a primitive 144th root modulo 577, compares the result with the super-tetrahedron table and C98 data, and tests fusion closure and internal centers. r12_ions.py regenerates the interactions, their local symmetry, the two-spin Fourier coefficients and the binary and ternary selection tests. r12_atoms.py checks all single-link words and endpoint permutations, returning paths at three repulsions, complementary moves on flat squares, commuting holonomy orbits and the S₃ data receipt. These are exact finite checks. They do not establish uniform many-body stability, certify optical controls or rerun a full braided verifier.

## Round 13 physical models and obstructions

The new sections cover 42 (A301), 41 (B259 and B268), 39 (D222) and 40 (C238–242 and the native SU(N) restrictions), in that order. The first 578,409 bytes of REPORT.md and the first 4,173 search events belong to the earlier rounds. The starting comparisons for all four cards are dated in logs/shortlist.tsv. The report separates published results from earlier work in the program and includes a physical comparison for each card.

Run the following checks offline from NOV with the adjacent model directories available for reading. The screen can be skipped when the cached responses and the screen rules are unchanged.

```sh
python r13_queue.py remaining
python r13_bibliography.py
python r13_fib.py
python r13_square.py
python r13_ion.py
python screen.py
python check_search.py
python r13_review.py 42
python r13_review.py 41
python r13_review.py 39
python r13_review.py 40
```

The queue reports missing citation attempts and missing positive backward lists. The bibliography checker verifies 1,268 entries across 19 new primary lists. The search log gained 440 events, including 98 keyword queries across INSPIRE, arXiv and Crossref. The 196 distinct seeds have 177 positive forward lists containing 14,000 rows, 13,512 with abstracts. These counts exclude 2,404 additional versions retained for screening, literal-reference searches and four shared OpenAlex batches. The automated screen reads titles and full available abstracts. The review scripts print selected leads with their original batch and row. An optional second argument filters titles by regular expression for closer reading.

The final checker verifies the earlier report hash, archive links, seed texts, query and replay counts, screening coverage, four-paragraph handoff and directory size. It regenerates logs/coverage.tsv by seed, logs/card_coverage.tsv by card and union, and logs/additional_coverage.tsv for the shared batches. The rows 39-42 and 01-42 count each shared seed once within that scope. Failed or empty requests establish only that a search was attempted.

For provenance, r13_source.py, r13_lookup.py and r13_queue.py used the paced literature helper. r13_replay.py reproduced 130 forward and 21 backward displays from cached responses. Their original dates and page limits still apply. After two exhausted Semantic Scholar requests the remaining 55 new forward trails used INSPIRE alone. Nineteen subsequent reference checks were cache-only. All 51 backward targets have indexed or primary bibliographies. All 196 seed papers have retained text. For the 66 newly acquired texts, r13_papers.py preferred read-only local PDFs and otherwise piped arXiv downloads through pdftotext. Each PDF origin and digest is recorded in logs/search_log.tsv.

The archive uses lossless gzip for selected older extractions and citation displays. r13_archive.py checks the bytes before removing a duplicate and protects paths cited by the neighboring threads. Use `gzip -dc` with the filename in the coverage table, or read a paper by line range or expression with `python r13_text.py 1305.2229:6581-6705` or `python r13_text.py 1106.3267:'Theorem IV\.5|Corollary IV\.10'`. Offline verification needs no archive or acquisition run.

The finite checks use exact arithmetic. r13_fib.py checks both Fibonacci overlap scalars, the two A306 coefficients, B259's two shells and the measured projector on all 175 legal words of the small torus. r13_square.py checks signed circulations, fourth-order coefficients, contact and tone counts and the eight simultaneous conjugacy classes. r13_ion.py checks the SU(N) multiplicities, surviving vacancy paths, leading gap coefficients, an extremal inverse calculation and the supplied braided data digest. These tests leave the uniform many-body estimates, the full braided verification and device feasibility to the respective original arguments.

## Round 14

REPORT.md adds 43 and 44 after the preserved 635,914-byte prefix. Candidate 43 separates the six-atom implementation, the two spectral consequences and the hard-square array. Candidate 44 distinguishes the lower bound for the summed square Hamiltonian from the two compressed powers used on the vacancy magnets. logs/shortlist.tsv records the independent comparisons before the thread-note audits. The final_message.md handoff has one paragraph per new card.

Run the following offline checks from NOV with the adjacent model sources available read-only. The screen can be skipped if the cache, logged batches and filters are unchanged.

~~~sh
python r14_queue.py remaining
python r14_bibliography.py
python r14_checks.py
python screen.py
python check_search.py
python r14_archive.py
~~~

The queue inventory prints pending citation attempts and missing positive bibliographies. The bibliography check reconstructs 1,819 numbered references from 25 papers and compares them with the archived lists. The integer and rational checks cover B287's incidence count, the B290 gap estimate and A319's two patch thresholds and 76 placements. For C225 and C238 the script enumerates the 16 required changes in ordered pairs on the affected atoms, accumulates hole and collision costs, and compares every monomial with the saved C data. It also checks the C225 interference inequality and all C238 sign patterns at the three specified costs. These are finite algebra checks. They do not test spectral gaps numerically or certify a laboratory realization.

The query log gains 417 events after the earlier 4,613. There were 30 keyword searches per card. The 176 distinct seeds include 104 new forward calls and 72 offline replays. The latter use r14_replay.py and the original service pages, with a byte comparison against each display. After two exhausted Semantic Scholar calls the remaining 99 new forward calls used INSPIRE alone. Of 35 backward commands, ten were replays and 25 were cache-only. Primary bibliographies cover all 32 targets without indexed references. Empty, failed and throttled attempts have no weight in the verdicts. Acquisition used r14_papers.py to extract 39 available local PDFs and 64 arXiv streams, retaining text and the PDF hashes. The paced query drivers are r14_source.py, r14_lookup.py and r14_queue.py.

The full cached screen includes overlapping versions and abstracts longer than the text displays. Use `python r14_review.py 43` or `python r14_review.py 44` for selected matches, or supply a title regular expression as the second argument. check_search.py verifies the old report hash, new seed coverage, reference lists, evidence links, message and storage. It rebuilds logs/coverage.tsv, logs/card_coverage.tsv and logs/additional_coverage.tsv. The 43-44 union has 8,582 primary forward rows, including 8,423 with abstracts. Literal-reference searches, the additional OpenAlex batch and 1,005 overlapping versions are recorded separately. The cumulative figures are in 01-44.

To stay below 1 GB, large unlinked displays and texts use lossless gzip. The archive helpers checked each expanded stream before removing its raw duplicate. The earlier 2,592 unlinked diagnostic files are stored by basename in logs/stderr_01_42.zip. Use `unzip -p logs/stderr_01_42.zip 'filename.err'` to view an archived diagnostic. Calling r14_archive.py without flags verifies the ZIP and reports apparent and allocated file bytes. Use `python r13_text.py 2105.12579:80-118` to read a passage from either a plain or compressed extraction.

## Round 15

The additions to REPORT.md cover A332 (45), then D233 and D234 separately (46). The two paragraphs in final_message.md are the current handoff. The original 681,931 report bytes and the first 5,030 search events are protected by digest checks. The eight shared seeds count once in the 45-46 union. Use the 01-46 row for the current cumulative totals.

Run these commands from NOV using the existing Python environment for offline verification.

~~~sh
python r15_queue.py remaining
python r15_bibliography.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python r15_ions.py
python r15_circuits.py
python screen.py
python check_search.py
python r15_cache.py
~~~

The queue checks logged attempts and the presence of positive backward evidence. The bibliography check reconstructs 376 entries across the eight new primary lists. All 18 targets have numbered primary references. The ion check reads the A332 pair table to recover the projected Pauli coefficients, including excursions from the shared doublet. It checks the face resolvent, cover counts, NFR receipt digest, dimensions and twist tests. The circuit check uses the two D contact tables, performs a Walsh transform on four-link words, tests endpoint actions, enumerates the return paths and checks the rational bounds in (9) and §6.4. It compares the centre file digests with D's release list and recomputes twists from both R tables. These checks read sibling directories without writing there. They do not rerun the frozen verifiers, prove the spectral flows or test device feasibility.

The [query log](logs/search_log.tsv) includes 275 new events. Of 135 resolved seeds, 102 use archived forward calls replayed by r15_replay.py with the same helper and byte checks. The 33 new citation calls include 27 using INSPIRE alone after two exhausted Semantic Scholar attempts. Eight backward commands ran cache-only at that point. Ten were replays. The 75 keyword formulations used INSPIRE, arXiv and Crossref. The incomplete 2308.? fragment remains unidentified. Empty and failed calls have zero weight. Drivers for the original searches are r15_source.py, r15_lookup.py and r15_queue.py. Full-text retrieval used r14_papers.py with cards 45 and 46 and saved the 33 new texts compressed, with the PDF origins and hashes in the log.

The [card table](logs/card_coverage.tsv) counts 7,125 forward rows, including 6,902 abstracts. The [seed table](logs/coverage.tsv) gives filenames and separates literal-reference supplements. The [additional table](logs/additional_coverage.tsv) lists the shared OpenAlex batch. Wait for screen.py to finish writing logs/screen.tsv before running check_search.py or the review tools. Use `python r15_review.py 45` or `python r15_review.py 46` to select leads from the full screen, with an optional second argument for a title regular expression. Check a passage in either plain or compressed text with `python r13_text.py 2402.16743:1766-1820`.

To fit the 1 GB limit, r15_cache.py verified and losslessly combined 3,232 older compressed responses into 40 tar.xz archives. The file litcache/legacy.tsv maps the original URL keys to the archives. The offline reader r5_cache.read_reply resolves raw files, gzip files and archived members in order. Running r15_cache.py with no flags tests the archive index and reports both apparent and allocated bytes. No original PDF was removed.

## Round 16

Sections 47–49 in [REPORT.md](REPORT.md) cover the three circuit intervals and restricted product counts, the improved estimate on the existing six-ion magnet, and the two spectra of an electric slit in the six-atom array. The three paragraphs in [final_message.md](final_message.md) cover only this round. The cumulative scope in [card coverage](logs/card_coverage.tsv) is 01-49. A digest check protects the original 723,057 report bytes and the first 5,305 query events plus the header.

Run the following from NOV for offline verification. Wait for the screen to finish before reading the tables or selecting leads.

~~~sh
python r16_queue.py remaining
python r16_bibliography.py
python r16_windows.py
python r16_magnet.py
python r16_slits.py
python screen.py
python check_search.py
python r15_cache.py
~~~

The queue reports missing requests and missing backward evidence. The bibliography check compares 968 primary entries from 21 articles, including the columns of the two-column Rydberg paper. The other nine bibliographies were already available. The [seed table](logs/coverage.tsv) records all 30 backward targets and the literal reference searches for missing or empty forward lists. The [additional table](logs/additional_coverage.tsv) is reserved for earlier supplemental OpenAlex and cached Semantic Scholar pages. No such pages were added for these cards. Use `python r16_review.py 47`, `python r16_review.py 48` or `python r16_review.py 49` to extract leads. An optional second argument selects by title regular expression. The offline screen works on complete cached abstracts, including duplicate identifiers with different service versions. Read compressed or plain sources with `python r13_text.py '2409.07544:1057-1078'`.

The [query log](logs/search_log.tsv) adds 363 events. Of 155 seed trails, 79 are byte-checked archived replays via r16_replay.py. The remaining 76 calls include 51 using INSPIRE alone following two prolonged Semantic Scholar backoffs. The original queues used r16_lookup.py, r16_source.py and r16_queue.py. The keyword searches used INSPIRE, Crossref and arXiv. The original backward calls used the shared helper, with nine offline replays. The full-text driver r16_papers.py reads local PDFs or streams arXiv PDFs to pdftotext. It retains compressed text and records each PDF origin and digest. Use r10_cache.py with the --keywords option for byte-verified gzip packing of unlinked keyword displays and large responses. Running r15_cache.py without flags verifies the archived response index and measures storage. All jobs use NOV for outputs.

The circuit check reads the D248 contacts, tests both link frames, computes the alternating rank and signed expansions, counts star orders and bounds the positive recurrences and finite-size inequalities. The magnet check regenerates eleven low walk moments in each field, evaluates the full degree-140 certificate from the supplied data, reconstructs the second spatial moment and checks the final scalar bounds. The slit check compares binary cycle ranks, face membership, and independent collar shifts on 24 geometries. It checks the ring, calibration and example width inequalities with rational arithmetic. These are limited independent tests. No frozen category kernel or numerical many-body simulation was run.

## Round 17

The four new cards are [50](candidates/50_D262_split_plaquette_DD4.md), [51](candidates/51_C298_C299_atomic_DS3_windows.md), [52](candidates/52_B_programmed_holonomies.md) and [53](candidates/53_A_window_r21.md). The [independent shortlists](logs/shortlist.tsv) track the comparisons selected before consulting the thread assessments. The [query log](logs/search_log.tsv) distinguishes new searches from byte-checked offline replays. The first 781,563 bytes of REPORT.md and 5,668 events in the log are fixed by digest in check_search.py.

The Round 17 additions include 179 distinct seeds, 38 primary bibliographies and 75 keyword formulations. [Coverage by seed](logs/coverage.tsv) separates Semantic Scholar, INSPIRE, their union and the literal reference supplements. [Coverage by card](logs/card_coverage.tsv) includes 50–53 and the cumulative 01–53 rows. [Round 17 in the report](REPORT.md#round-17--search-coverage-and-limits) explains which records are title-only and which requests were limited to the cache. The handoff in final_message.md covers only 50–53.

Run the offline checks in NOV with the following commands. The existing screen already includes Round 17. To rebuild it, run `python screen.py` before check_search.py and let it finish.

~~~sh
python r17_queue.py remaining
python r17_bibliography.py
python r17_checks.py
python check_search.py
python r15_cache.py
~~~

The [review tool](r17_review.py) selects leads by card, including records with overlapping index versions. Use `python r17_review.py 50` or a title filter such as `python r17_review.py 51 'ring.exchange|permutation group'`. Read the primary text with `python r13_text.py '2103.16625:484-547' 'cond-mat/0302104:2204-2234'`. These readers handle both compressed and plain files. The screen evaluates the original complete abstracts, including text beyond the truncated display.

The network phase used r17_lookup.py, r17_source.py and r17_queue.py with the shared client. The 147 forward and 23 backward replays used r17_replay.py and earlier cached replies. After two extended Semantic Scholar backoffs, the forward queue used INSPIRE alone and r17_offline.py checked stored backward replies. The acquisition driver r16_papers.py used the additional local PDF directory ../B/results/phys10 for this round. The primary bibliography check reconstructs 798 numbered entries in 18 papers, including three where indexed lists were available. The remaining 20 primary lists were retained from previous rounds. The original index displays are retained even where unrelated entries were identified. Further checks of the archived files and prior digests are in check_search.py.

The exact tests in r17_checks.py use the literal D262 contact file, test the flat-sign identity, unequal extensions, neighboring moves and the seam characters, then bound the scalar recurrences at both endpoints. They contract the full C298 four-link alphabet by paths, count the 24 star orders and check four sufficient size floors. They also check the two holonomy gap floors, the logical commutator, the eight corrected projection outcomes and selected A356 inequalities. No many-body simulation or independent certification of the full proofs is implied.

## Round 18

The [report](REPORT.md) appends [54](candidates/54_B363_Rydberg_DD4.md), [55](candidates/55_C313_exact_quadrupole_DD4.md), [56](candidates/56_D276_D278_order64_doubles.md) and [57](candidates/57_A369_four_hexon_DD4.md) in that order. The table after 57 compares the three dihedral proposals with 50. Each verdict separates priority for the ideal Hamiltonian from admissibility under the physical redirect. The [handoff](final_message.md) covers only these four cards. The digests in check_search.py protect the original 817,740 report bytes and the header and first 6,026 query events.

Use these offline checks in NOV. To regenerate the full screen, run `python screen.py` first and wait for it to finish. It writes logs/screen.tsv in place.

~~~sh
python r18_queue.py remaining
python r18_bibliography.py
python r18_checks.py
python check_search.py
python r15_cache.py
~~~

The [shortlist](logs/shortlist.tsv) records initial comparisons. The [search log](logs/search_log.tsv) adds 364 events. The [card table](logs/card_coverage.tsv) includes rows 54–57, their union and 01–57. The [seed table](logs/coverage.tsv) separates index counts and literal reference supplements. The [additional batches](logs/additional_coverage.tsv) cover earlier rounds. Round 18 uses 147 distinct forward trails, 112 keyword calls and 30 primary bibliographies. Repeated searches with explicit INSPIRE abstract fields are counted as calls. The [coverage notes](REPORT.md#round-18--search-coverage-and-limits) distinguish archived snapshots, ceilings, empty calls and failures. Use `python r18_review.py 56` to select likely matches or add a title filter as in `python r18_review.py 57 "flux ladder|dihedral"`. Use `python r18_text.py 2609.26914 "1295:1328"` for a primary passage with PDF page and extraction line numbers.

The original searches used r18_lookup.py, r18_queue.py and r18_source.py with the shared helper. The [offline replay](r18_replay.py) checked the original displays byte for byte on 108 forward trails and 17 distinct backward targets. After two Semantic Scholar backoffs, 37 new forward commands used INSPIRE alone and 13 backward commands used the cache only through r18_offline.py. The primary bibliography reader checks 868 entries in thirteen new lists. The other seventeen lists were retained. The full-text driver r16_papers.py used local files or PDF streams with digests. The archive reader r11_archive.display accepts plain or gzip displays. For space, r18_archive.py losslessly stored 567 unlinked diagnostics in logs/stderr_43_53.zip and compressed unlinked older displays. The archived reply index remains readable through r5_cache.read_reply.

The [local checks](r18_checks.py) compare the two marker returns and ten conflicts, the quadrupole read assignments and period counts, and the two sign tables and triangle syndromes. They match both trilinear forms to Draisma–Shaw, evaluate the radical intersection bounds for all 4,096 ordered flux pairs per ring and check the attaining central character products. The hexon tests reconstruct the good corner actions from the contact table, enumerate 262,144 paths, check the reflection sum under 64 two-sided seam choices and evaluate the width inequalities at the five endpoints. These are exact finite checks. They leave the full thermodynamic proofs and device realizations to separate review.

## Round 19

[REPORT.md](REPORT.md) appends the [circuit](candidates/58_D290_circuit_DS3_quadratic.md), [Rydberg array](candidates/59_B378_Rydberg_DS3.md), [chiral magnet](candidates/60_A382_chiral_I3xI1.md) and [support bounds](candidates/61_C_natural_exactness_bounds.md). The [current handoff](final_message.md) covers 58–61 only. The [coverage notes](REPORT.md#round-19--search-coverage-and-limits) give the assumptions behind the physical comparisons, index ceilings and gaps. The checker protects the first 872,950 bytes of the report and the header and first 6,390 events of the query log by SHA-256.

Run the offline checks from NOV. To rebuild the title and abstract screen, first run `python screen.py` and let the in-place write finish before checking coverage.

~~~sh
python r19_queue.py remaining
python r19_bibliography.py
python r19_checks.py
python check_search.py
python r15_cache.py
~~~

Use `python r19_review.py 59` to show likely matches with their exact source rows. Use `python r18_text.py 2505.18265 '828:852,2196:2202'` to inspect the conditional commutator and the two flux constraints with page and extraction line numbers. The [shortlist](logs/shortlist.tsv) records the initial comparisons before thread review. The [query log](logs/search_log.tsv) adds 298 events. The [seed](logs/coverage.tsv), [card](logs/card_coverage.tsv) and [supplementary](logs/additional_coverage.tsv) tables cover 148 distinct trails, 78 keyword searches, 31 primary bibliographies and the two earlier supplementary pages reused for 60. Supplemental rows are separate from the main union.

The searches used r19_lookup.py, r19_queue.py and r19_source.py with the shared client. After two long Semantic Scholar backoffs the remaining twelve new forward calls used INSPIRE alone. The [replay driver](r19_replay.py) byte-checked 124 forward and 22 backward displays against earlier cached snapshots. The [bibliography reader](r19_bibliography.py) reconstructs 764 numbered entries in thirteen new lists. The other eighteen already had primary lists. The PDF acquisition driver r16_papers.py also searched ../B/results/phys12 for this round. It recorded digests and retained the extracted text for twelve existing and twelve streamed PDFs. Unlinked displays and texts use gzip readable by r11_archive.display and r13_archive.paper. The additional lossless archives are logs/stderr_54_57.zip for 171 older diagnostics and litcache/legacy47.tar.xz and legacy48.tar.xz for 134 replies accessed through the shared cache reader.

[Exact checks](r19_checks.py) compare the three Wen conventions for every sign pattern, evaluate the two local returns and selected gap inequalities, and count the listed interactions in D290 and A382. Integer elimination tests the exceptional class energy on all link grids in C330. These checks leave the all-size proofs, parity-gauging classification and platform feasibility to separate review.

## Round 20

[REPORT.md](REPORT.md#62--d303-static-tolerances-for-the-d290-circuit) appends 62–64. The [handoff](final_message.md) contains only those three cards. The checker verifies the first 916,466 report bytes and the header and first 6,688 search events by digest. For offline verification after a fresh screen, run these commands from NOV.

~~~sh
python r20_queue.py remaining
python r20_bibliography.py
python r20_checks.py
python check_search.py
python r15_cache.py
~~~

The [search log](logs/search_log.tsv) adds 333 events. The [initial comparisons](logs/shortlist.tsv) precede the authors' novelty notes. The [card table](logs/card_coverage.tsv) has 62-64 and 01-64 totals. The [seed table](logs/coverage.tsv) separates the 138 forward trails from literal-reference searches. The [additional table](logs/additional_coverage.tsv) records the failed Wüster journal citation lookup. Keep the OpenAlex count on the article record separate from retrieved papers.

The serial source and citation queues use r20_lookup.py with the shared helper. [Offline replay](r20_replay.py) matched 83 forward and eleven backward displays byte for byte. After two Semantic Scholar failures the remaining new citations used INSPIRE alone and reference requests used the cache. [Primary bibliographies](r20_bibliography.py) supply the omitted lists. Use `python r20_review.py 64` for a second pass over matching titles and `python r18_text.py 1802.01590 '1085:1103'` to read the staggered-pairing example. The [exact checks](r20_checks.py) cover selected rational inequalities, the translated patch energy, the turn identity and the square dispersion.

The [PDF reader](r20_papers.py) records original digests and retains searchable text for 25 local and 30 streamed papers. The versioned retry of 2412.21112 reproduced the PDF stream warnings and identical text. To stay below 1 GB, [18 unlinked PDF originals](logs/r20_pdf.tsv) and 25 new citation displays were losslessly compressed with gzip. Read the former with gzip and the latter through r11_archive.display. The checker decompresses each archived PDF and verifies its digest. The cache reader accesses 164 additional replies in litcache/legacy49.tar.xz and legacy50.tar.xz by URL key.

## Round 21

[REPORT.md](REPORT.md#65--c366-resonant-pair-conversion-in-a-six-atom-s₃-array) appends 65–68. The [current handoff](final_message.md) covers just these four cards. The checker protects the first 931,429 bytes of the report and the header and first 7,021 search events by SHA-256. It also verifies that every quotation in these four sections occurs in a cited text on the same line after normalizing punctuation, spacing and case. From NOV the following checks use only local files.

~~~sh
python r21_queue.py remaining
python r21_bibliography.py --verify
python r21_checks.py
python check_search.py
python r15_cache.py
~~~

The [log](logs/search_log.tsv) adds 458 events. [Initial comparisons](logs/shortlist.tsv) preceded the thread audits. The [card table](logs/card_coverage.tsv) includes 65–68, their union and the cumulative 01–68 totals. The [seed table](logs/coverage.tsv) gives the page counts for 203 forward trails plus literal reference searches. The [supplement table](logs/additional_coverage.tsv) separates earlier partial pages and the failed Wüster citation query. See [coverage and limits](REPORT.md#round-21--search-coverage-and-limits) for the 81 formulations and the provider stops.

The serial search scripts `r21_lookup.py`, `r21_source.py` and `r21_queue.py` used the shared client. [Cache replay](r21_replay.py) matched 120 forward and 15 backward displays byte for byte. After two long Semantic Scholar backoffs, 73 forward calls used INSPIRE alone. All 25 cache-only reference requests missed. The 40 direct bibliographies include [26 new lists](r21_bibliography.py). To regenerate the title and abstract tags, run `python screen.py` before the checker and wait for the screen write to finish. Use `python r21_review.py 65` to select titles for a second pass and `python r18_text.py 2001.10357 '604:630'` to inspect the fourth-order triangle passage.

The [PDF reader](r21_papers.py) and [alternate sources](r21_alternates.py) recorded digests for 36 local and 48 streamed originals, storing searchable text. For space, [18 existing unlinked PDFs](logs/r21_pdf.tsv) and 32 citation displays use gzip. The checker validates the PDFs against the original digests. The shared cache reader handles 195 further replies in litcache/legacy51.tar.xz through legacy53.tar.xz. Use `r13_archive.paper` for extracted text and `r11_archive.display` for citation lists.

The [exact checks](r21_checks.py) compare the full C366 cell graph, the shortest phased returns, the gap comparison and the quartet inverse. They also check the junction dimensions, every tetron ordering and vector mask, and D316's physical line counts and local returns. These checks use integer and rational arithmetic. They leave the all-size estimates and simultaneous control on the proposed platforms to independent verification.

## Round 22

[REPORT.md](REPORT.md#69--a428429-polarization-exchange-on-a-partially-blocked-array) adds 69–72. [final_message.md](final_message.md) now contains only these four paragraphs. [check_search.py](check_search.py) protects the first 961,688 report bytes and the header and first 7,479 events by SHA-256. It checks every quotation in the new verdicts against the primary sources cited on the same line, validates links and regenerates the coverage tables.

Run the offline checks from NOV.

~~~sh
python r22_queue.py remaining
python r22_bibliography.py --verify
python r22_checks.py
python check_search.py
python r15_cache.py
~~~

The [log](logs/search_log.tsv) includes 424 new events. The [initial comparisons](logs/shortlist.tsv) precede each internal novelty audit. [Search coverage and limits](REPORT.md#round-22--search-coverage-and-limits) distinguishes the 180 seed trails, literal citation searches, the 80-record page for the 2012 review DOI and the 93 keyword requests. See the [card totals](logs/card_coverage.tsv) for the four cards, their union and 01–72, [per-seed lists](logs/coverage.tsv) for both directions and [additional pages](logs/additional_coverage.tsv) for older supplements.

The serial jobs used r22_lookup.py, r22_source.py and r22_queue.py. [Offline replay](r22_replay.py) verified 111 shared forward displays and 14 backward displays byte for byte. After two long backoffs the last 43 forward calls used INSPIRE alone and the last four reference calls were cache-only. All 37 primary bibliographies are available, including [22 new extractions](r22_bibliography.py). The [text reader](r22_papers.py) recorded digests for 39 local and 30 streamed originals. [61 unlinked PDF files](logs/r22_pdf.tsv) are losslessly compressed and verified by digest. The cache reader handles another 201 responses in litcache/legacy54.tar.xz and legacy55.tar.xz.

Use `python screen.py` for a complete regeneration of title and abstract tags. After a complete screen, `python screen.py --append` adds newly logged batches when the filters and prior batches are unchanged. Finish the screen before running the checker. For a narrower review, `python r22_review.py 69` selects candidate titles. `python r18_text.py 2410.21424 '357:395,858:880'` locates the spin-one exchange and the accompanying diagonal shift. `python r18_text.py 2407.03928 '685:714'` locates the transmission-line exchange.

The [exact checks](r22_checks.py) use the A contact data, D's rational response vectors and the displayed Hamiltonians. They check spin conflicts, occupied-state inverses, the three-square loss polynomial, both endpoint bounds, the wall costs, the repaired relay, trivalent counts and isolated-bond estimates. They do not verify the full many-body proofs or hardware control.

## Round 23

[REPORT.md](REPORT.md#73--b451-a-dihedral-double-from-a-pair-source-and-a-single-source) adds 73–75. [final_message.md](final_message.md) contains the three new verdicts. The [search checker](check_search.py) preserves the prior 994,430 report bytes and the header plus 7,903 earlier [log events](logs/search_log.tsv) by SHA-256. It checks each quotation against a linked paper on the same line, verifies the seed sets and bibliography lists, and writes [per-card](logs/card_coverage.tsv), [per-seed](logs/coverage.tsv) and [supplementary](logs/additional_coverage.tsv) coverage. The card table includes 73–75 and 01–75 unions.

Run the offline checks from NOV with SymPy available.

~~~sh
python r23_queue.py remaining
python r23_bibliography.py --verify
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python r23_checks.py
python check_search.py
python r15_cache.py
~~~

The [search limits](REPORT.md#round-23--search-coverage-and-limits) distinguish 39 new forward calls from 119 [archived replays](r23_replay.py). The 344 events also cover literal-reference searches, [formulations 1967–2035](keywords.tsv), retrievals, backward requests and new bibliographies. The serial drivers are r23_lookup.py, r23_source.py and r23_queue.py. After two Semantic Scholar failures, new forward calls used INSPIRE alone and new backward calls used [cached responses only](r23_offline.py). All 38 primary lists are available, with 21 [new extractions](r23_bibliography.py). The [reader](r23_papers.py) added compressed text from 15 local and 24 streamed PDFs with original digests. The [shortlists](logs/shortlist.tsv) record the comparisons before consulting each thread's novelty assessment.

The full screen uses the original cached abstracts, including the parts past the displayed cutoff. Run `python screen.py` to regenerate it if changing the filters, or `python screen.py --append` to add new batches with unchanged filters. Finish the screen before checking coverage. Use `python r23_review.py 73` to inspect the narrower list for a card. For the passages on the clock extension and the quaternion identity return, use `python r18_text.py 2608.05294 '1367:1371'` and `python r18_text.py 2209.14333 '759:768'`.

The [finite checks](r23_checks.py) use exact arithmetic for the word and group comparisons, local inverses, vacancy margins, trit moment matrix, translated zeros and fourth-order relay subtraction. They read the B coordinate counts and D joint entries without modifying either thread. They check the bracket from those entries and the reported rotor margin. Full spectral proofs, experimental control and independent regeneration of the category data lie outside these checks.

## Round 24

The audit starts at [77, A470](REPORT.md#77--a470-signed-trit-transport-from-two-additive-pair-forces), followed by 76, 78, 79 and 80. The five paragraphs in [final_message.md](final_message.md) use the same order. The [report](REPORT.md#round-24--search-coverage-and-limits) distinguishes model priority, earlier mechanisms and strict P. In particular, use the two separate windows for A470 and A472 when comparing to B465.

To verify the current archive offline from NOV, run the following commands with SymPy and pdftotext available.

~~~sh
python r24_queue.py remaining
python r24_bibliography.py --verify
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python r24_checks.py
python screen.py --append
python check_search.py
python r15_cache.py
~~~

The [replay](r24_replay.py) uses archived CLI responses for shared seeds. The 536 additional events in [search_log.tsv](logs/search_log.tsv) include 217 forward runs and 47 backward runs, including replays. The [search driver](r24_source.py) uses [keyword lines 2036–2161](keywords.tsv). The [queue](r24_queue.py) serializes the citation directions with the INSPIRE keyword lane. After two exhausted Semantic Scholar requests, fresh citations used INSPIRE and new reference calls used the cache. All 47 primary bibliographies are retained, including [32 new extractions](r24_bibliography.py). An unindexed arXiv identifier can still appear in a literal reference. Those queries are counted separately.

For a fresh offline screen run `python screen.py` in place of the append command. Use `python r24_review.py 77` for a narrower review and `python r18_text.py 0802.0626 '305:317'` to inspect the stabilizer trace theorem. The [paper reader](r24_papers.py) stores searchable text and records PDF digests. The [archive checker](r24_archive.py) verifies the digests of losslessly compressed older PDFs against [the manifest](logs/r24_pdf.tsv). Current seed PDFs and direct links in adjacent thread notes retain their paths.

The [main checker](check_search.py) protects the first 1,026,733 report bytes and the header and 8,247 previous search events. It verifies quotations, searches, primary reference counts, archives and handoff length. It rebuilds the [individual](logs/coverage.tsv), [card and union](logs/card_coverage.tsv) and [supplemental](logs/additional_coverage.tsv) tables through 80. The local [exact tests](r24_checks.py) exercise all five cards, including the A470 transmissions, the B464 sign cancellation before and after C projection, triplet transfer, and the five-site character obstruction. They do not establish the thermodynamic estimates or native experimental control.
