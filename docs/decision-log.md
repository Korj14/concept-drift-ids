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

## 22 December 2026 — Stage 2 resumed

- **Decided by:** the owner.
- **What:** the hold on Stage 2 is lifted, and the open design points are to be settled.
- **Why:** the Stage 1 chapters of the thesis are in place.
- **Supersedes:** the hold in the entry "Thesis written alongside the work" (19 December 2026). The rest of that entry stays in force.

## 22 December 2026 — Study protocol v0.8: the open design points settled

- **Decided by:** Claude, on the owner's instruction to settle them. Not independently reviewed.
- **What:** 25 of the 31 open items are settled, 5 are prepared for the independent reviewer, and 1 (SC5) has its criteria fixed but no dataset yet. The full list is in [`study-protocol.md`](study-protocol.md) §14. The decisions that change the design:
  - **One decision threshold for every arm.** Before, the neural-only arm and the hybrids had different ones, which would have mixed a threshold effect into H1 and H5.
  - **A precision bar of 0.98 for benign rules** at 10% attacks (0.80 stays for attack rules). A benign rule that covers everything is already 90% precise, so 0.80 could never show one to be stale.
  - **A simpler acceptance gate.** The point estimates, support minimum and bootstrap criterion are dropped as redundant.
  - **A new hypothesis, HR** (M-drift against F): is anything recovered? Family A now has five hypotheses, and its strictest test level falls from 0.0125 to 0.01.
  - **H1 is two-sided.**
  - **New patterns D and E** in the outcome-to-claim map, for "recovery not shown" and "maintenance did harm".
  - **No dominance claim for MCSC,** because withdrawing a rule cannot raise MCSC except by ending a conflict.
  - **A random phase for the periodic schedule,** drawn per seed, so that it cannot line up with the drift by luck.
  - **SC1–SC4 are constructed streams that share no row.** FTP-Patator replaces Bot as the unseen family, because Bot has 1,412 usable rows and 2,000 are needed.
- **Why:** each item had to be settled before the design can be reviewed and frozen. The reasons are given in the protocol.
- **Evidence:** row counts and feature distributions of the raw CIC-IDS2017 files, and a simulation of the seed-count rule with invented, normally distributed numbers. No detector was trained and no outcome was computed.
- **Supersedes:** in the study protocol, the rule that λ-specific thresholds are used, the numeric gate of v0.7, and the four-hypothesis Family A. Of the decisions of 18 December 2026: the MCC and MCSC families stay, with HR added to the first; the conjunctive claim rule stays, with a shown recovery required and its MCSC version dropped.

## 22 December 2026 — Amendment 3 to the research gap document: when validity is measured

- **Decided by:** Claude, on the owner's instruction to settle the open design points, which named this one as needing an amendment.
- **What:** per-rule validity uses the labels of all rows a rule covered in a window, and is dated one label latency after the window ends ([`research-gap.md`](research-gap.md) §12).
- **Why:** under the old wording, "only labels matured by window w", almost no label would have been available.
- **Consequence:** the gap wording, its qualifiers, the research questions, the estimands and the claim rules are unchanged.
- **Supersedes:** the words "using only labels matured by window w" in §4 of that document.
