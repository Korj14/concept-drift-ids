# Results of the study

The outputs of the frozen program (tag `code-v1.0`), made once on 26 December 2026, 10:54 UTC. What they mean is explained in [Chapter 6 of the thesis](../thesis/06-results.md). The decision log records how they were opened and checked.

| File | What it holds |
|---|---|
| [`claims.md`](claims.md) | The statements for each scenario and for the synthesis, in the wording fixed before any result existed (protocol §8.7) |
| [`results.json`](results.json) | All numbers: estimates, intervals and tests, all secondary results, and the main values of every seed (`by_seed`) |
| [`exploratory.json`](exploratory.json) | Values of the analyses that were **not planned** and were made after the results were seen: why the cost differs between seeds, what old rules say about new attacks, the first windows of SC5 and the attack that begins there, and a diagnostic of the synthesis (decision log, 26 December 2026, three entries) |
| [`by-window.json`](by-window.json) | MCC, coverage and class-balanced correct rule coverage per window of the stream, for N, F, M-drift and M-per (mean over the 40 seeds, 5th and 95th percentile), and the state of the rules. Collected afterwards from the outcomes of the runs, for the charts |

SHA-256, recorded in the decision log before the files were read:
- `results.json`: `e68822c2533ba6744d85d428cacdb01f7bde27090007f089bfe7ab5dbb552b68`
- `claims.md`: `de29ac9275778f666039f19c289aaa31ef52670b64ea18c7f46fb3589ac4ec60`

**Checked** by a separate script that shares no code with the study's program: all tests and syntheses from the values per seed, all values per seed from the outcomes of the runs, and 52 runs from the raw traffic. It found no difference beyond the limits set before the opening. It was written by the same AI assistant as the program, so it is not an independent review.
