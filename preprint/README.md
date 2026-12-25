# Preprint

**[Read the paper (PDF, 18 pages)](rule-layer-maintenance-preprint.pdf)**

*Rule-Layer Maintenance in Hybrid Neural–Rule Network Intrusion Detection under Concept Drift: Problem, Controlled Design and Verified Benchmark.* Mohammad Al-korj. Version 1, 25 December 2026.

The paper defines the problem of maintaining a rule layer that shares decisions with an adaptive neural detector, and gives a formal model, a controlled design, a benchmark of 46 streams with its audit, an analysis plan and a verified implementation. It reports no outcome on the research questions; the main experiment is reported separately.

**To cite it:**

```bibtex
@misc{alkorj2026rulelayer,
  author       = {Al-korj, Mohammad},
  title        = {Rule-Layer Maintenance in Hybrid Neural--Rule Network Intrusion Detection
                  under Concept Drift: Problem, Controlled Design and Verified Benchmark},
  year         = {2026},
  month        = dec,
  howpublished = {Preprint, version 1},
  url          = {https://github.com/Korj14/concept-drift-ids/tree/main/preprint}
}
```

**To build it again:** `latexmk -pdf main.tex` in [`source/`](source/). `make_figures.py` draws the three charts. A published version is not edited; a change becomes version 2.
