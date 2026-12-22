# Project status

**Updated:** 22 December 2026. This page is the only statement of where the project stands. Read it first.

**Title:** *Rule-Layer Maintenance in Hybrid Neural–Rule Network Intrusion Detection under Concept Drift*

The project runs in stages, one after another, like a waterfall. A stage starts only when the stage before it is complete.

## Where we are

**Stage 1 is complete, and its part of the thesis is written. Stage 2 (Design) is drafted to the end, and its thesis chapter is written. It is not complete: a person must confirm one fact about the independent dataset and review the design, and then the design is frozen. Nothing has been implemented or run.**

The thesis is written alongside the work: when a stage finishes, its part of [`thesis/`](../thesis/00-front-matter.md) is written before the next stage goes on.

| Stage | What it produces | State |
|---|---|---|
| 1. Research definition | Title, literature review, research gap and questions, scope | **Complete** (with the open literature items below) |
| 2. Design | A complete, reviewed, frozen study protocol and scenario specifications | **In progress**: steps 2.1 to 2.3 and 2.6 drafted; 2.4 and 2.5 wait for a person |
| 3. Implementation | Code, tested on synthetic data | Not started |
| 4. Compute planning | A compute budget from synthetic timing | Not started |
| 5. Experiments | All runs recorded | Not started |
| 6. Verification | Integrity and completeness checked before outcomes are read | Not started |
| 7. Analysis and write-up | Results and manuscript | Not started |

## Stage 1: Research definition — complete

| Step | State | Proof |
|---|---|---|
| 1.1 Title | Done, 18 December 2026 | [`research-gap.md`](research-gap.md), header |
| 1.2 Literature review | Done, with a provisional close: six rounds, 15–18 December 2026 | [`literature-review.md`](literature-review.md) |
| 1.3 Research gap and research questions | Done, adopted by the owner on 18 December 2026 | [`research-gap.md`](research-gap.md) §§1–3 |
| 1.4 Amendment 1 (operator groups, RQ1 estimand, RQ2 primary) | Done, 18 December 2026, decided by Claude on the owner's delegation | [`research-gap.md`](research-gap.md) §9 |
| 1.5 Amendment 2 (scope and definitions) | Done, 18 December 2026, decided by Claude on the owner's delegation | [`research-gap.md`](research-gap.md) §10 |
| 1.6 Stage 1 chapters of the thesis | Draft written, 22 December 2026. Not yet reviewed by the owner or by anyone else | [`thesis/`](../thesis/00-front-matter.md): front matter with a provisional abstract, introduction, literature review, problem statement, references |

**Checked on 19 December 2026:**
- The gap wording in [`research-gap.md`](research-gap.md) §2 is word-for-word identical to the owner's MAIN document, Section 3; the comparison was run by script.
- The title is the same in every document.

**What "complete" does not mean here:**
- The literature review has known gaps. Some full texts are unread (Young & Ji, whose reply to a request is pending; pClass, GENEFIS and PANFIS; CLEX; Lebichot et al.; Delany & Bridge), and Web of Science and Scopus could not be searched. Any of these could narrow one research question ([`research-gap.md`](research-gap.md) §8).
- A re-run of the search is due between mid-January and mid-February 2027, and again before submission.
- The thesis citations were checked on 22 December 2026, by Claude and Claude agents, not by a person. All 105 background works cited then exist as cited (one more, the APPRAISE paper, was added later). For 73 of them the abstract was also read and fits the sentences citing them; for 30 only the record could be checked, so they must be opened before submission; 2 are covered by the literature search. The 927 entries from the literature search are 785 after merging repeats. Of these, 68 have no confirmed record and 32 are bundles or pointers rather than single works. Each of the 785 was compared with the passages citing it: 591 passages were wrong or overstated and were corrected, and 401 could not be checked because the source could not be opened. Both leftovers need checking by hand before submission. The counts and limits are in [`thesis/references.md`](../thesis/references.md).
- The check did not change the gap wording. It did find works that [`research-gap.md`](research-gap.md) does not name, above all a student project (dsm-t14) that compares responses to drift alarms in a rule base with a count-matched random trigger. Thesis §2.9.8 discusses it.
- No one outside this project has reviewed stage 1. The review panel and both amendments were Claude's work, on the owner's delegation.

## Stage 2: Design — in progress

| Step | State | Proof or what is missing |
|---|---|---|
| 2.1 Study protocol complete | **Drafted**, 22 December 2026 (v0.9) | [`study-protocol.md`](study-protocol.md). §14 lists how every open item was settled, and nine questions for the reviewer |
| 2.2 Scenario specifications SC1–SC4 | **Drafted**, 22 December 2026 | [`study-protocol.md`](study-protocol.md) §11.1–11.2, checked against row counts of the raw files. The streams themselves are built in Stage 3 |
| 2.3 SC5 selection and specification | **Drafted**, 22 December 2026, with one condition open | APPRAISE selected: [`study-protocol.md`](study-protocol.md) §11.3–11.5. *Open:* a person must read how the paper says the flows were labelled. The publisher's site refuses automated access |
| 2.4 Independent review of the design | **Needs a person.** The review pack is ready | [`design-review.md`](design-review.md), Part 1. The reviews by Claude agents, Part 2, do not count |
| 2.5 Design frozen, with a recorded hash | Not started. Follows 2.4 | — |
| 2.6 Stage 2 chapter of the thesis | **Draft written**, 22 December 2026 | [`thesis/04-proposed-solution.md`](../thesis/04-proposed-solution.md). It changes if the review changes the protocol |

**What Stage 3 waits for:** steps 2.4 and 2.5.

## Stages 3–7 — not started

Nothing has been coded, run or measured for this study.

## Earlier work (archived)

Between October and December 2026, the project ran under an earlier design, with its own code, experiments and governance. On 19 December 2026 the owner decided to archive all of it and not to use its results (decision log, 19 December 2026). It is preserved, unchanged, on the `archive` branch, with every old branch tip and tag kept as an `archive/…` tag. Nothing in this branch depends on it.
