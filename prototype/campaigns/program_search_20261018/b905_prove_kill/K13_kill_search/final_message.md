STATUS: NOT-KILLED best=32:20,40:25,48:30,56:35,64:40,88:55,128:80,512:320; unresolved=3; classes_closed=175/175

All 14 classes were closed **one at a time**, each with exact rank \(5c/8\), an individual certificate, and independent finite verification. See the [ledger](<work>/b905-kill/K13/results/classes_round7.json).

**BW40 remains unfinished: none of its four branches is closed.** The new reverse bounds give 26 for the E7 branches and 32 for D8/D9, conditional on the unproved base maximum being 25. A D9 neighbour attains 25; its exact maximum remains unknown.

The [report](<work>/b905-kill/K13/K13_REPORT.tex), TODO, and reproduction instructions are updated. Checks pass in `instrMCPdev`; the report compiles. No KILL is claimed.