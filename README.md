# Rule-Layer Maintenance in Hybrid Neural–Rule Network Intrusion Detection under Concept Drift

A study of a network intrusion detector in which a validated rule layer shares decisions with an adaptive neural detector. It asks how those rules go stale as traffic changes, and what maintaining them is worth.

**The paper:** [preprint, version 2, 26 December 2026 (PDF)](preprint/rule-layer-maintenance-preprint.pdf). It sets out the problem, the design, the benchmark and the tested program. It gives no results; those are in [`results/`](results/README.md) and in Chapter 6 of the thesis. [How to cite it, and what version 2 corrects](preprint/README.md).

**Where the project stands:** [`docs/status.md`](docs/status.md).

| Document | What it is |
|---|---|
| [`docs/status.md`](docs/status.md) | Stages and steps: what is done, what is not |
| [`docs/evidence.md`](docs/evidence.md) | What may be claimed, and on what evidence: every claim with its proof and its limits |
| [`docs/map.md`](docs/map.md) | Where everything is, what to read for which task, and known traps |
| [`preprint/`](preprint/README.md) | The preprint: PDF, citation and source |
| [`paper/`](paper/README.md) | The condensed paper with the results: a draft for review by a supervisor, not submitted |
| [`thesis/`](thesis/00-front-matter.md) | The thesis, written stage by stage alongside the work. Chapter 2 is the literature review behind the gap, Chapter 6 the results |
| [`results/`](results/README.md) | The numbers of the study, as the program wrote them. The result is mixed; [`docs/status.md`](docs/status.md) says in short what it is and what limits it |
| [`docs/research-gap.md`](docs/research-gap.md) | The research gap, research questions, claim rules and design requirements (governing) |
| [`docs/study-protocol.md`](docs/study-protocol.md) | The study design (version 1.4, frozen) |
| [`docs/design-review.md`](docs/design-review.md) | Record of the checks made on the design by Claude agents, of the datasets screened, and of the audit of the data |
| [`docs/decision-log.md`](docs/decision-log.md) | Decisions in force, with dates and reasons |
| [`docs/loose-ends.md`](docs/loose-ends.md) | What is left open, who has to act, and by when |
| [`rulelayer/`](rulelayer/), [`tests/`](tests/) | The code of the study (frozen, tag `code-v1.0`) and its tests |

**To run the tests** (Python 3.12.10; they need no dataset):

```
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python -m pytest
```

**Not in the repository:**
- `private/`: literature notes and papers, kept in a separate private repository;
- `data/`: datasets.

Both are ignored by this repository.

**Earlier work** (October–December 2026, under an earlier design) is archived on the `archive` branch. No code, run or number of it enters the results of this study. It did shape the design; [§4.13.3 of the thesis](thesis/04-proposed-solution.md) says how.
