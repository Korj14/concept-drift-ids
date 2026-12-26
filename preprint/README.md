# Preprint

**[Read the paper (PDF, 21 pages)](rule-layer-maintenance-preprint.pdf)**

*Rule-Layer Maintenance in Hybrid Neural–Rule Network Intrusion Detection under Concept Drift: Problem, Controlled Design and Benchmark.* Mohammad Al-korj. Version 2, 26 December 2026.

The paper defines the problem of maintaining a rule layer that shares decisions with an adaptive neural detector, and gives a formal model, a controlled design, a benchmark of 46 streams with its audit, an analysis plan and a tested implementation. It reports no outcome on the research questions; the main experiment is reported separately.

**What version 2 changes.** Version 1 appeared on 25 December 2026, before the main runs. Version 2 was written a day later, with the results known. The problem, the design, the analysis and the program are the same. It corrects statements that a check of every claim against its evidence found to be false or too strong. The most important one: version 1 said that nothing from an earlier project had been used. In fact that project shaped the design (Section 8 of the paper). The other corrections are listed in Section 1, under *About this version*. The evidence for each kind of claim is in [`docs/evidence.md`](../docs/evidence.md). Please read and cite version 2. Version 1 stays under the Git tag `preprint-v1`.

**To cite it:**

```bibtex
@misc{alkorj2026rulelayer,
  author       = {Al-korj, Mohammad},
  title        = {Rule-Layer Maintenance in Hybrid Neural--Rule Network Intrusion Detection
                  under Concept Drift: Problem, Controlled Design and Benchmark},
  year         = {2026},
  month        = dec,
  howpublished = {Preprint, version 2},
  url          = {https://github.com/Korj14/concept-drift-ids/tree/main/preprint}
}
```

**To build it again:** `latexmk -pdf main.tex` in [`source/`](source/). `make_figures.py` draws the three charts. A published version is not edited; a change becomes a new version.
