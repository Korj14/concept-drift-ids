# Working in this repository

1. **Read [`docs/status.md`](docs/status.md) first.** It is the only statement of where the project stands. Keep it current. Then read [`docs/map.md`](docs/map.md): where everything is, and what to read for which task.
2. **Work in stage order.** A stage starts only when status.md shows the stage before it complete. Mark each step done only with proof (a document, a commit, a test result).
3. **Governing document:** [`docs/research-gap.md`](docs/research-gap.md). The study protocol must conform to it. Never weaken the gap wording or its qualifiers.
4. **Record decisions** in [`docs/decision-log.md`](docs/decision-log.md): date, who decided, what, why, and the entry it replaces. Do not edit old entries.
5. **Earlier work is archived** on the `archive` branch. Do not use its code or results, and do not cite it as evidence. If something from it is needed, make it again here.
6. **Keep it slim.** One branch, `main`. Few documents. When in doubt, leave it out.
7. **Keep out of this public repository:** private material (`private/`) and datasets (`data/`). Check before staging, and stage named files only. `private/` is a repository of its own, pushed to the private GitHub repository `concept-drift-ids-private`: commit and push it whenever it changes. Never make it public. Datasets go to neither.
8. **Report plainly.** Distinguish proposals, implementation, runs and findings. Report unfavourable results. Explain in plain language.
