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
