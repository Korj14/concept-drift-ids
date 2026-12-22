# Decision log

The decisions in force, newest last. Each records its date, who decided, and why. A changed decision gets a new entry that names the entry it replaces; old entries are not edited.

---

## 15–18 December 2026 — Literature review

- **Decided by:** Claude ran six adversarial search rounds; the owner reviewed the results.
- **What:** The search phase closed provisionally on 16 December 2026. Rounds 5–6 (18 December 2026) tested the revised research questions.
- **Why:** to establish what prior work occupies, before fixing the research gap.
- **Evidence:** [`literature-review.md`](literature-review.md).

## 18 December 2026 — Research gap v2 and title adopted

- **Decided by:** the owner.
- **What:**
  - the research gap wording;
  - the five research questions and their claim rules;
  - design requirements D1–D7;
  - the title *Rule-Layer Maintenance in Hybrid Neural–Rule Network Intrusion Detection under Concept Drift*.
- **Why:** the earlier wording was partly occupied by prior work. A defense-panel review found three wrong statements in the earlier proposal, and a confirmatory design that could not reject.
- **Evidence:** [`research-gap.md`](research-gap.md).

## 18 December 2026 — Amendment 1

- **Decided by:** Claude, on the owner's explicit delegation.
- **What:**
  - four operator groups, adopted;
  - RQ1 as a difference-in-differences, adopted;
  - single-group RQ2 primary, rejected, with Shapley values kept and a conjunctive claim rule added.
- **Why and evidence:** [`research-gap.md`](research-gap.md) §9.

## 18 December 2026 — Amendment 2: scope and definitions

- **Decided by:** Claude, on the owner's standing delegation.
- **What:** drift terminology and mechanism labels; complete, delayed labels; a non-adversarial threat model; binary flow classification with conjunctive rules and convex fusion; transparency as rule coverage; logical time; interpretation fixed in advance.
- **Why and evidence:** [`research-gap.md`](research-gap.md) §10.

## 18–19 December 2026 — Study protocol design choices

- **Decided by:** Claude, on the owner's standing delegation.
- **What:**
  - two endpoint families (MCC and MCSC), with Holm within each;
  - margins of 0.03 MCC and 0.05 MCSC, as judgements;
  - B2 as an FT-Transformer, with a residual-MLP fallback;
  - an evidence-horizon factor;
  - no within-seed bootstrap inference, and no operational claim;
  - a pre-registered outcome-to-claim map.
- **Evidence:** [`study-protocol.md`](study-protocol.md) §13.
- **Status:** these choices are part of a draft that has not been independently reviewed.

## 19 December 2026 — Reset: earlier work archived

- **Decided by:** the owner, who instructed it and gave full permission to execute.
- **What:**
  - Everything from the project's earlier way of working is archived: code, tests, CI, data manifests, results, frozen protocols, governance registers and records, and the private governing Word documents. Only the research definition and the design drafts made from 15 December 2026 onward stay in use.
  - The earlier results are not used for anything, including priors, pilots or planning values. Anything needed is made again.
  - All release-gating rules are removed. The stage plan in [`status.md`](status.md) replaces them: each stage starts when the one before it is complete.
- **Why:** the old code, its results and its governance machinery were holding the project back, and the project has a new title and thesis.
- **Where the archive is:**
  - **GitHub:** the `archive` branch, which holds the last integration state and so contains the old `main` and governance work. Every old branch tip and tag is kept as an `archive/branch/…` or `archive/tag/…` tag.
  - **Private files:** `private/archive/`.
  - **Heavy local outputs:** `C:\Dev\concept-drift-ids-local-archive\`.
- **Consequences:**
  - The study protocol becomes draft v0.7. Its rules that were cited from archived documents, and its pilot-based numbers, are listed as still to be specified (protocol §14).
  - The SC5 dataset assessment of 19 December 2026 is archived. SC5 selection is redone against new criteria.
  - The owner's MAIN document is archived. [`research-gap.md`](research-gap.md) is now the governing document. Its gap wording was checked to be identical to MAIN Section 3.
- **Supersedes:** every governance rule, gate and record of the earlier work.

## 19 December 2026 — Thesis written alongside the work

- **Decided by:** the owner.
- **What:**
  - Work in progress (Stage 2) is put on hold until the Stage 1 parts of the thesis are written.
  - From now on, when a stage finishes, its part of the thesis is written.
  - The first parts are the title, contents, provisional abstract, introduction, literature review, problem statement and proposed solution.
  - The text is deliberately long, with many tables and diagrams. It can be condensed later.
- **Why:** to remove any doubt about which stage the project is in.
- **Consequence:** the draft is in [`thesis/`](../thesis/00-front-matter.md). Writing it exposed a missing case in the outcome-to-claim map, now protocol §14 item 17.

## 22 December 2026 — Ceschin citation corrected in the research gap document

- **Decided by:** the owner, on Claude's recommendation.
- **What:** the RQ3 claim rule in [`research-gap.md`](research-gap.md) §2 no longer cites Ceschin et al. (2024) as evidence that schedules are at least as good as triggers. It is now described as related evidence: detector-gated against ungated updating.
- **Why:** the citation check found that the study has no scheduled arm.
- **Consequence:** the adopted gap wording, its qualifiers, the research questions and the expected direction of RQ3 are unchanged.
- **Supersedes:** nothing. It corrects one citation in the document adopted on 18 December 2026.

## 22 December 2026 — "Largely settled" softened in the RQ3 claim rule

- **Decided by:** the owner, on Claude's recommendation.
- **What:** the RQ3 claim rule in [`research-gap.md`](research-gap.md) §2 now says that trigger-versus-schedule is "well studied" for model retraining, with schedules often at least as good as triggers, "with exceptions". It used to say "largely settled". The literature review and the thesis are changed to match, except where they record what was decided or said earlier.
- **Why:** after the citation check, 7 of the 23 studies with a verdict favour the schedule (or updating without a trigger), 4 favour the trigger, 4 are ties with a cheaper trigger, 5 are mixed and 3 favour a learned controller (thesis §2.9).
- **Consequence:** the adopted gap wording, its qualifiers, the research questions and the expected direction of RQ3 are unchanged.
- **Supersedes:** the words "largely settled" in the RQ3 claim rule adopted on 18 December 2026.
