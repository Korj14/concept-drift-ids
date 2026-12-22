# Project status

**Updated:** 22 December 2026. This page is the only statement of where the project stands. Read it first.

**Title:** *Rule-Layer Maintenance in Hybrid Neural–Rule Network Intrusion Detection under Concept Drift*

The project runs in stages, one after another, like a waterfall. A stage starts only when the stage before it is complete.

## Where we are

**Stages 1 and 2 are complete, and their parts of the thesis are written. The design is frozen (protocol 1.0), but without review by an independent person: the owner postponed that. Stage 3 (Implementation) may start. Nothing has been implemented or run.**

The thesis is written alongside the work: when a stage finishes, its part of [`thesis/`](../thesis/00-front-matter.md) is written before the next stage goes on.

| Stage | What it produces | State |
|---|---|---|
| 1. Research definition | Title, literature review, research gap and questions, scope | **Complete** (with the open literature items below) |
| 2. Design | A complete, reviewed, frozen study protocol and scenario specifications | **Complete**, frozen 22 December 2026; independent review postponed by the owner |
| 3. Implementation | Code, tested on synthetic data | Not started |
| 4. Compute planning | A compute budget from synthetic timing | Not started |
| 5. Experiments | All runs recorded | Not started |
| 6. Verification | Integrity and completeness checked before outcomes are read | Not started |
| 7. Analysis and write-up | Results and manuscript | Not started |

## Stage 1: Research definition — complete

| Step | State | Proof |
|---|---|---|
| 1.1 Title | Done, 18 December 2026 | [`research-gap.md`](research-gap.md), header |
| 1.2 Literature review | Done, with a provisional close: six rounds, 15–18 December 2026, and a seventh on 22 December to close loose ends | [`literature-review.md`](literature-review.md) |
| 1.3 Research gap and research questions | Done, adopted by the owner on 18 December 2026 | [`research-gap.md`](research-gap.md) §§1–3 |
| 1.4 Amendment 1 (operator groups, RQ1 estimand, RQ2 primary) | Done, 18 December 2026, decided by Claude on the owner's delegation | [`research-gap.md`](research-gap.md) §9 |
| 1.5 Amendment 2 (scope and definitions) | Done, 18 December 2026, decided by Claude on the owner's delegation | [`research-gap.md`](research-gap.md) §10 |
| 1.6 Stage 1 chapters of the thesis | Draft written, 22 December 2026. Not yet reviewed by the owner or by anyone else | [`thesis/`](../thesis/00-front-matter.md): front matter with a provisional abstract, introduction, literature review, problem statement, references |

**Checked on 19 December 2026:**
- The gap wording in [`research-gap.md`](research-gap.md) §2 is word-for-word identical to the owner's MAIN document, Section 3; the comparison was run by script.
- The title is the same in every document.

**What "complete" does not mean here:**
- The literature review has one gap that matters. **CRISPR-AF** (Muruganandham et al., 2026), a firewall that maintains its own signature memory, is unread because the publisher blocks automated access. It bears on kill condition (d), hence RQ2.
- Most works listed as unread in [`research-gap.md`](research-gap.md) §8 were opened on 22 December 2026 (Young & Ji, pClass, GENEFIS, PANFIS, CLEX, Lebichot et al.), and Web of Science was searched. None meets a kill condition. Still not covered: Delany & Bridge beyond the abstract, HOIDS (copy requested), and Scopus. See [`literature-review.md`](literature-review.md), Round 7.
- **Changes to the gap and the design are proposed but not made.** Round 7 found evidence that some wording is too strong, and that the source data of SC1–SC4 have errors that matter, above all an unlabelled port scan in SC4's benign traffic. The owner decides on these in a separate step, before Stage 3 builds the scenarios (decision log, "Round 7").
- A re-run of the search is due between mid-January and mid-February 2027, and again before submission.
- The thesis citations were checked on 22 December 2026, by Claude and Claude agents, not by a person. All 105 background works cited then exist as cited (one more, the APPRAISE paper, was added later). For 72 of them the abstract was also read and fits the sentences citing them; 2 more were opened in full; for 29 only the record could be checked, so they must be opened before submission; 2 are covered by the literature search. The 927 entries from the literature search are 785 after merging repeats. Of these, 42 still have no confirmed record (68 at first) and 32 are bundles or pointers rather than single works. Each of the 785 was compared with the passages citing it: 591 passages were wrong or overstated and were corrected, and 401 could not be checked because the source could not be opened. Round 7 opened sources for 118 of them, so 283 remain. Both leftovers need checking by hand before submission. The counts and limits are in [`thesis/references.md`](../thesis/references.md).
- The check did not change the gap wording. It did find works that [`research-gap.md`](research-gap.md) does not name, above all a student project (dsm-t14) that compares responses to drift alarms in a rule base with a count-matched random trigger. Thesis §2.9.8 discusses it.
- No one outside this project has reviewed stage 1. The review panel and both amendments were Claude's work, on the owner's delegation.

## Stage 2: Design — complete, independent review postponed

| Step | State | Proof or what is missing |
|---|---|---|
| 2.1 Study protocol complete | **Done**, 22 December 2026 (version 1.0) | [`study-protocol.md`](study-protocol.md). §14 lists how every open item was settled, and nine questions for the reviewer |
| 2.2 Scenario specifications SC1–SC4 | **Done**, 22 December 2026 | [`study-protocol.md`](study-protocol.md) §11.1–11.2, checked against row counts of the raw files. The streams themselves are built in Stage 3 |
| 2.3 SC5 selection and specification | **Done**, 22 December 2026, with one condition open | APPRAISE selected: [`study-protocol.md`](study-protocol.md) §11.3–11.5. *Open, and required before any SC5 run in Stage 5:* a person must read how the paper says the flows were labelled. The publisher's site refuses automated access |
| 2.4 Independent review of the design | **Postponed** by the owner, 22 December 2026. Not done | Decision log. The pack is ready: [`design-review.md`](design-review.md), Part 1. The reviews by Claude agents, Part 2, do not count |
| 2.5 Design frozen, with a recorded hash | **Done**, 22 December 2026 | Decision log, entry "Design frozen"; Git tag `design-v1.0` |
| 2.6 Stage 2 chapter of the thesis | **Draft written**, 22 December 2026 | [`thesis/04-proposed-solution.md`](../thesis/04-proposed-solution.md). It changes with any amendment |

**Waiting for a person:** the APPRAISE labelling check, before Stage 5; and the independent review, best before Stage 5, while no outcome exists.

## Stages 3–7 — not started

Nothing has been coded, run or measured for this study.

## Earlier work (archived)

Between October and December 2026, the project ran under an earlier design, with its own code, experiments and governance. On 19 December 2026 the owner decided to archive all of it and not to use its results (decision log, 19 December 2026). It is preserved, unchanged, on the `archive` branch, with every old branch tip and tag kept as an `archive/…` tag. Nothing in this branch depends on it.
