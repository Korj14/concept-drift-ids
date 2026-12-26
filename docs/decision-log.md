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

## 22 December 2026 — APPRAISE selected as the independent dataset (SC5)

- **Decided by:** Claude, on the owner's instruction to assess the candidates and select one.
- **What:** SC5 uses APPRAISE (Komisarek et al., ARES 2023), NetFlow records from a commercial complex in Ljubljana. Its split, sampling, features, boundary and budget are fixed in [`study-protocol.md`](study-protocol.md) §11.5.
- **Why:** of the eligible datasets, it is the only one from a production network. UGR'16, LITNET-2020, Kyoto 2006+ and UNSW-NB15 fail a criterion; LUFlow and CSE-CIC-IDS2018 rank lower. The reasons are in §11.4 and in [`design-review.md`](design-review.md).
- **Evidence:** the criteria were committed first (`6660867`). APPRAISE's own file was counted; the other datasets were judged from published sources. No detector was trained.
- **Condition:** the authors' description of their labelling could not be read, because the publisher's site refuses automated access. In the file, every attack flow comes from one of five source addresses that send nothing else. A person must confirm the method in the paper before the freeze. If the paper contradicts it, the dataset is dropped and LUFlow is assessed next.
- **Supersedes:** nothing. The archived choice of UGR'16 was never in force here.

## 22 December 2026 — Study protocol v0.9: corrections after three reviews by Claude agents

- **Decided by:** Claude, on the owner's instruction to complete the design phase. Not independently reviewed.
- **What:** the decisions that change the design:
  - **One follow-up update** after each detected change, 15,000 rows later at the primary latency.
  - **Transactions are no longer cancelled** when the detector changes during validation.
  - **A rule is withdrawn only if the evidence shows it to be bad.** Thin evidence leaves it as it is.
  - **"Not evaluable" and "degenerate" results** are defined in advance, and an equivalence that rests on a few seeds is labelled.
  - **Claims beyond CIC-IDS2017** need SC5's own test to support them, not only the same sign.
  - **A cap of 12 opportunities in SC5,** whose stream is 3.7 times as long.
  - **The synthesis, not the scenario letters, sets the general headline,** and a relearned rule enters as a new rule. Both come from a third review, of v0.9 itself.
  - **Familywise error** across the two families is now stated as at most 0.135, not 0.10, because the direction labels of H3 and H3m are a second look at the data.
- **Why:** both reviews judged v0.8 not ready to freeze, and so did the third review of the first corrected version. The findings are listed in [`design-review.md`](design-review.md), Part 2.
- **Supersedes:** in protocol v0.8, the supersession rule, `evidence_insufficient` as a reason for withdrawal, and the claim map's wording. Also the figure 0.10 in the decision of 18 December 2026 on two endpoint families; the families themselves stay.

## 22 December 2026 — Independent human review of the design postponed

- **Decided by:** the owner ("skip human review for now").
- **What:** step 2.4 no longer has to come before the freeze. The review is postponed, not done and not cancelled. The pack in [`design-review.md`](design-review.md) stays ready.
- **Consequences,** set by Claude:
  - The design may be frozen without independent review. Every document that describes the design says so.
  - The review is most useful before Stage 5, while no outcome exists. A change made then is a recorded amendment to the frozen design. After outcomes are seen, a review can only criticise the design, not improve it.
  - The check of how APPRAISE was labelled is a separate matter, and is not waived. It moves from "before the freeze" to "before any SC5 run in Stage 5". Until then SC5 is conditional. If the paper contradicts the assumption, SC5 is replaced by a recorded amendment.
- **Supersedes:** the rule in the protocol (§10, §11.4) and in [`status.md`](status.md) that both must happen before the freeze.

## 22 December 2026 — Design frozen: study protocol 1.0

- **Decided by:** Claude, on the owner's instruction to complete the design phase and the decision above to postpone the human review.
- **What:** [`study-protocol.md`](study-protocol.md), version 1.0, with the specifications of SC1–SC5, is frozen. Git tag `design-v1.0`.
- **SHA-256** of the files as stored in Git:
  - `docs/study-protocol.md`: `61e19df0aec92541842bba942da51171a2971948f89ca970759a497e8489ca04`
  - `docs/research-gap.md` (governing): `3a28a891aeec9955100a975aa15c5f0587d630ef06f21c6645b1b7270c08ca5f`
- **State at the freeze:** no detector trained, no rule built, no outcome computed. No independent person has reviewed the design. SC5 is conditional on the labelling check.
- **Before the freeze,** a fourth Claude agent checked the latest corrections and found 13 defects, all corrected ([`design-review.md`](design-review.md)). The most important: the label for unreliable equivalence results did not work, and was replaced.
- **From now on,** every change to the design is a dated amendment, with its reason and a new hash.
- **Consequence:** Stage 2 is complete, and Stage 3 may start.

## 22 December 2026 — Round 7: loose ends closed, changes proposed but not made

- **Decided by:** the owner approved the work, and that changes to the gap, methods or design come in a separate later step. Claude carried it out.
- **What:** the open items from Stages 1 and 2 were worked through. Works that had been unread were opened, records and passages rechecked, and the thesis and the literature review corrected. Details: [`literature-review.md`](literature-review.md), Round 7, and thesis §2.1.11.1.
- **Not changed:** [`research-gap.md`](research-gap.md) and [`study-protocol.md`](study-protocol.md). Their hashes are those of the entry "Design frozen".
- **Proposals for the owner,** each with its evidence in the thesis:
  1. *K10 and kill condition (d).* Say what "governed" means, and that built intrusion detectors already remove rules. The open part is an isolated test of removal beside an adapting neural detector.
  2. *RQ2 expectation.* Call the prior evidence on removal mixed (MARTO, AVFDR, Tandon & Chan), not one-sided.
  3. *Neighbours and unread list.* Name Li et al. (2022), ADF-RL, MARTO and CRISPR-AF; update the list in §8 of the gap; cite Dhananjeyan *and Kumaran*.
  4. *SC4.* Its benign traffic comes from Thursday, whose afternoon holds an unlabelled port scan. Use corrected labels, or change the source: Thursday morning alone has too few usable rows (about 154,000 of the 180,000 needed).
  5. *SC1–SC4.* Decide whether DoS Hulk stays as an attack family, and make a run on the corrected dataset planned instead of optional.
- **Why 4 and 5 matter now:** they are best settled before Stage 3 builds the scenarios. A change is a dated amendment with a new hash.
- **Corrects:** the counts in the entry of 22 December 2026 on the trigger-against-schedule studies (23 studies with a verdict, 4 for the trigger). They are now 21 and 2; the other counts stand. The expected direction of RQ3 is unchanged.
- **Replaces:** nothing.

## 22 December 2026 — Changes after Round 7: gap Amendment 4 and protocol 1.1

- **Decided by:** Claude, on the owner's instruction to track the remaining loose ends and then make the changes proposed in the entry "Round 7".
- **First:** what could not be closed is listed in [`loose-ends.md`](loose-ends.md).
- **Research gap, Amendment 4** (§13):
  - the gap wording concedes one thing more: built intrusion detectors already remove or down-weight rules by age or poor performance. Its qualifiers and its five open questions are unchanged;
  - "governed" is defined, and a kill condition (e) is added for a test of rule removal beside an adapting neural detector;
  - the prior evidence for RQ2 is called mixed. The expected direction of RQ3 is unchanged;
  - an analysis on a corrected CIC-IDS2017 is required.
- **Study protocol, version 1.1** (§15), for SC1–SC4 only:
  - attack flows in which the attacker sent no payload are removed;
  - SC2's change is now from fully answered to not fully answered GoldenEye flows. The old change, short to long, was mostly an artefact: without the flows that carry no payload, the median distance falls from 0.40 to 0.09. The new one is 0.41;
  - SC4 takes its benign traffic from Thursday and Friday mornings (298,243 usable rows), not from all of Thursday;
  - DoS Hulk stays, because nothing else has enough rows. The reason and its meaning are stated;
  - the analysis on corrected data is planned instead of optional.
- **Unchanged:** arms, estimands, hypotheses, tests, margins and seeds. No detector was trained and no outcome computed. The choices rest on row counts, feature values and published error studies.
- **Not settled:** CRISPR-AF is still unread. If it meets condition (d) or (e), RQ2 and Amendment 4 are reassessed.
- **SHA-256** of the files as stored in Git:
  - `docs/study-protocol.md`: `11724f1f8f52884dd8b899f296bd1b6fa10ad0feaeb2d7f64a4b305a0c7b32fa`
  - `docs/research-gap.md`: `8b9faf9e25094a155f90b6d7ff4874cd52a406d5d1fab2d36adabb289ccfaba5`
- **Replaces:** the hashes in the entry "Design frozen", and proposals 1–5 of the entry "Round 7", which are now carried out. Git tag `design-v1.1`.

## 22 December 2026 — Loose ends worked through: sources read, references settled

- **Decided by:** Claude, on the owner's instruction to start on the loose ends that need no input.
- **Decided:**
  - 18 references that could not be identified in any index are removed from the thesis, with the 30 passages that named them. None carried an argument. [`references.md`](../thesis/references.md) lists them.
  - The 32 bundled entries are split, merged, or listed separately as groups that are not evidence.
- **Found while reading:**
  - *INSOMNIA.* The thesis said it handles delayed labels. It does not: it treats the time an update takes and the cost of labels. Corrected.
  - *AMRules, journal version.* It switches rule removal off. Removal made no significant difference, and did slightly worse on average. This speaks against a large benefit of removal in RQ2.
  - *Liu et al. (2022).* It supports the cleaning rules of protocol 1.1.
  - The count of unchecked passages given earlier (283) was wrong. It was 286.
- **Unchanged:** the research gap and the study protocol. The gap already concedes tests of rule removal inside rule learners, and already calls the prior evidence for RQ2 mixed. AMRules has no neural detector and no intrusion data, so no kill condition is met.
- **Replaces:** nothing. Open items: [`loose-ends.md`](loose-ends.md).

## 23 December 2026 — Loose ends, second pass: corrected dataset, passages, forward citations

- **Decided by:** Claude, on the owner's instruction to work through all remaining loose ends without stopping to ask.
- **Corrected CIC-IDS2017** (Liu et al. 2022): obtained from the authors' page. `CICIDS2017_improved.zip`, 343,549,013 bytes, SHA-256 `97fdb91d339e2d8cf5627f981b831e5e7e400b981c58181c451a38fd03c48883`; the files inside are dated 27 April 2023. Only rows were counted. All four scenarios SC1–SC4 can be built, so the planned analysis stands as frozen. The full-page size for SC2 is again 11,632 bytes. Assumed: the time stamps are UTC, and the morning ends at 16:00 UTC. *Feature list, fixed before any run:* the 68 columns that match the 68 features of protocol §5.1. The six columns the original files lack are left out, and so are the eight the protocol removes (thesis §2.12.3). Duplicates are found over the 76 columns that match the protocol's cleaning rule.
- **Trigger against schedule:** 22 studies carry a verdict, not 21, and 3 favour the trigger, not 2. Maranto & Thua (2026), known before from its abstract, has a periodic arm on intrusion traffic. Its trigger leads by 0.006 macro-F1; the pair is not tested, budgets are not given, and the arms update in different ways. It concerns a neural model, not a rule layer.
- **References:** one more is removed (a NOVA Lisbon thesis known only by its number), with 4 passages. Five Chinese records stay as search results that support no claim.
- **Corrected in the thesis:** FedTrident was described as drift-triggered retraining, Vinodhini & Dhas as a project-risk tool, and two frameworks as reviews. None carried an argument.
- **Forward citations:** of five key papers, swept in one index. No citing work maintains a rule layer beside an adapting detector, so no kill condition is met.
- **Unchanged:** the research gap, the study protocol and their hashes. The gap document still says 21 and 2; this entry gives the right figures until its next amendment (loose end L27).
- **Replaces:** the count of 21 studies in the entry of 22 December on Round 7. Open items: [`loose-ends.md`](loose-ends.md).

## 23 December 2026 — CRISPR-AF read (Amendment 5), housekeeping

- **Decided by:** Claude for the reading and Amendment 5, on the owner's instruction; the owner for the closed items.
- **CRISPR-AF** (Muruganandham et al. 2026), supplied by the owner and read in full, meets no kill condition. It evicts signatures that have stopped matching, whether or not they are right, and has no neural partner. RQ2 and Amendment 4 stand.
- **Research gap, Amendment 5** (§14): records this, and corrects the count of studies to 22, with 3 for the trigger. The gap wording, the questions, the expected directions and the design are unchanged. The protocol stays at version 1.1.
- **Closed by the owner as not relevant:** university thesis rules (L20) and a licence (L21).
- **Cleaned up:** no document in the repository is redundant or fully outdated. From the private folder, two exact duplicates of archived material and two superseded drafts went to the Recycle Bin.
- **Backup:** GitHub holds the repository only. `private/` and `data/` are excluded from it, and the repository is public, so L22 stays open.
- **SHA-256** of `docs/research-gap.md` as stored in Git: `41f647721799a731ad9e120bf07ed27177388f7734bbba81620c525398db11d1`
- **Replaces:** the hash of `research-gap.md` in the entry "Changes after Round 7", its item "Not settled", and the note on the gap document's count in the entry before this one.

## 23 December 2026 — Where project files live

- **Decided by:** the owner; carried out by Claude.
- **What:**
  - everything that bears on the project stays in the project folder; earlier material goes to the archive;
  - everything except the datasets goes on GitHub. Papers and notes go to a separate **private** repository, because this one is public and the papers may not be republished.
- **Done:**
  - `private/` is now a repository of its own, `concept-drift-ids-private`;
  - `private/archive/` moved out of the project folder to the local archive. Its documents and small result tables are on that repository's `archive` branch;
  - the large outputs of the earlier experiments stay on the local disk only. They exceed GitHub's file limit and are not used.
- **Replaces:** the location `private/archive/` in the entry of 19 December 2026, and the "Backup" item of the entry before this one.

## 23 December 2026 — APPRAISE labelling checked; SC5 no longer conditional

- **Checked by:** the owner, who read §3.1 of the paper (Komisarek et al., ARES 2023) in a browser.
- **Answers:** the malicious traffic came from machines set up for attacking, separate from normal users: yes. Labelling: manual. Anything that contradicts the rule "attack = sent by an attacking machine": no.
- **Agreement:** this matches Claude's earlier reading and the data file, in which all attack flows come from five addresses that have no benign flow.
- **Result:** the condition in protocol §11.4 is met and SC5 may be used in Stage 5. The protocol text is unchanged and stays at version 1.1.
- **Limit:** the paper does not say how the manual labelling was done. This is reported as a limitation.
- **Replaces:** the open condition on SC5 in the entries of 22 December 2026.

## 23 December 2026 — Five Chinese references removed

- **Decided by:** the owner, on Claude's recommendation.
- **What:** Cai Yun, Chen Decheng, He Guofeng, Qian Guangyu and Tang Han leave the thesis and the reference list, with the 14 passages that named them. They had been seen in CNKI during the search, but their records could not be opened again.
- **Effect:** no claim changes. The CNKI queries and their result counts stay in the review method, because they were run. The list now has 760 entries, none without a record, and 61 unchecked passages in 21 entries.
- **Replaces:** the decision in "Loose ends, second pass" to keep the five as search results.

## 23 December 2026 — Delany & Bridge read (Amendment 6)

- **Decided by:** Claude, on the owner's instruction to check the supplied chapter.
- **Result:** no kill condition is met. In their spam filter, adding misclassified examples cut the error from 15.9% to 2.3% and from 12.6% to 3.2%. Forgetting kept the size constant without a consistent further gain, and removing the least accurate cases raised false alarms on one mailbox (3.5% to 6.4%).
- **Bearing on RQ2:** it supports "learning matters more than removal". That is one side of evidence already called mixed, so no direction is registered.
- **HOIDS:** on hold until the paper arrives.
- **SHA-256** of `docs/research-gap.md` as stored in Git: `58f268a0a315b33bd24d093bd0ccae54161f90b6fc720e8fe7c0f6cf9f5caa89`
- **Replaces:** the hash of `research-gap.md` in the entry "CRISPR-AF read".

## 23 December 2026 — Key IEEE and ACM papers read (Amendment 7)

- **Decided by:** Claude, on the owner's instruction "Read the key ones".
- **What:** 25 papers that carry an argument and were known mostly from their abstracts were opened through the library. AEGIS was read in full; the other 24 were searched for the passages the thesis relies on.
- **Result:** no kill condition is met. The nearest new neighbour is Krishna & Reddy (2026), whose graph loses unused, weak links beside a neural network that keeps learning. They do not test that removal.
- **Wrong in the thesis, now corrected:**
  - Li, Wu & Tong (2026) were listed with a scheduled arm. The full text has none.
  - GDD-MKA was described as updating only after real drift. It updates in every window.
  - Splitting in Lughofer et al. (2018) was presented as an effect of its own. It is always switched on together with forgetting.
- **Bearing on RQ3:** 24 studies now carry a verdict, not 22. Huynh et al. (2026) is a tie with a cheaper trigger, and DARE (2026) favours a learned controller. In both, a plain drift trigger did not beat a schedule. The expected direction is unchanged.
- **Left at abstract level:** about 70 other IEEE and ACM entries. The thesis states their reading level.
- **SHA-256** of `docs/research-gap.md` as stored in Git: `a9834ae70873545f9ad17bbbd4c2184e581141eb56e6cbf0965929655e0c50cc`
- **Replaces:** the hash of `research-gap.md` in the entry "Delany & Bridge read", and the count of 22 in the entry that added Maranto & Thua.

## 23 December 2026 — Chapters 1–4 read through and corrected

- **Decided by:** Claude, on the owner's instruction "Do the read-through".
- **What:** the front matter and Chapters 1–4 were read from start to finish, to find contradictions, outdated statements, repetition and errors before the owner reads them. Claude read Chapters 1, 3 and 4 and part of Chapter 2; four Claude agents read the other ten sections of Chapter 2, and Claude compared their points with the text and the reference list. This is not a review by a person.
- **What was wrong:**
  - Many sentences dated from before Round 7. They called works unread that have since been read, or gave too low a reading level.
  - Some tables and texts disagreed. The scores of MARTO now follow its full text everywhere.
  - Figure 2.34 showed an older rule lifecycle than the frozen protocol. It now matches Figure 4.6.
  - Some counts were too low: datasets per work (Table 2.141, Figure 2.79) and reading levels (Figure 2.25).
  - Some cross-references pointed to the wrong table or to none.
- **Evidence for RQ3:** the count of 24 verdicts is unchanged. Read in full or searched, 17 now carry a verdict, not 16; the added one (Poenaru-Olaru et al., 2024) favours the schedule. The expected direction is unchanged.
- **Not settled:** the three classes recorded for Irwin & Friedman (2008) add up to 624 tests, not the 634 stated. The paper could not be opened again, so the thesis says so.
- **Unchanged:** the gap wording, the research questions, the kill conditions and the frozen protocol.

## 23 December 2026 — Documents brought up to date

- **Decided by:** Claude, on the owner's instruction to update the documents that need it.
- **Research gap, §11 only:** the reading levels in the list of key references were older than the reading done since. Nine are corrected upwards. A tenth was too high and is lowered: Simonetto et al. (2025) was read in its workshop version, not in the LNCS version. This is a correction, not an amendment: the gap wording, the questions, the claim rules, the kill conditions and the design are unchanged.
- **Other documents:** outdated lines corrected in the literature review, the status page, the loose ends and the design review pack.
- **SHA-256** of `docs/research-gap.md` as stored in Git: `89b0499209513dee226b6791746282bb0d40187a96afe2aab89d869e7703c892`
- **Replaces:** the hash of `research-gap.md` in the entry "Key IEEE and ACM papers read (Amendment 7)".

## 23 December 2026 — Chapters 1–4 accepted by the owner

- **Decided by:** the owner, who reports having read Chapters 1–4 and accepts them.
- **Effect:** loose end L18 is closed. The chapters stay drafts: they change with any amendment, and Chapter 2 is condensed at the end.
- **Not covered:** a review by someone outside the project (L3 for the design, L19 for Stage 1) is still open.
- **Replaces:** nothing.

## 23 December 2026 — No outside review

- **Decided by:** the owner ("eliminate the need for outside review").
- **What:** the study no longer waits for, or plans, a review by an independent person, neither of the design (step 2.4, loose end L3) nor of Stage 1 and its citations (L19). The pack for a reviewer is removed from [`design-review.md`](design-review.md); it stays in the Git history.
- **Consequences,** set by Claude:
  - Claude's positions on questions 12–16 and 37–42 in §14 of the protocol are final. Any later change is still a recorded amendment.
  - The thesis keeps saying that no independent person reviewed the design or the citation checks. That is a fact about the study, and a limitation.
  - The frozen protocol is not edited. Where it says "postponed", this entry holds.
- **Order of work:** the owner also decided that loose ends L13, L14 and L16 are done before Stage 3 starts.
- **Replaces:** the entry "Independent human review of the design postponed" (22 December 2026).

## 23 December 2026 — Last reading before Stage 3 (Amendment 8)

- **Decided by:** Claude, on the owner's instruction to finish loose ends L13, L14 and L16 before implementation.
- **What:**
  - 29 works on which the thesis leans most were read from beginning to end. Six Claude agents did the reading, and Claude checked the findings that carry weight against the papers. This is not a review by a person.
  - The 61 passages without a checked source are settled: 57 were compared with a source opened since, reworded to what could be read, or removed. The other 4 only say that HOIDS is unread.
  - The four background works: the originals of McCloskey & Cohen, Page and Shapley could not be opened, so their content was confirmed in later works that describe them. For Umer et al. the publisher's abstract was read.
- **Outcome:** no kill condition is met. The gap wording, the questions, the expected directions and the frozen protocol are unchanged.
- **What was wrong, main points:**
  - Ceschin et al. (2024) compare an online model with and without a drift detector, for label delays of 0 to 30 days. The detector helped with immediate labels and hurt from one day on. We had described it as gated against ungated updating, always worse.
  - Castro-Maldonado et al. (2026): the null result for rules follows from the paper's own formula and says nothing about rules. It had been used as evidence for RQ3 and RQ5.
  - Dhananjeyan & Kumaran (2026) had been used as evidence for RQ2; it concerns narrowing rules, not retiring them.
  - Al Bataineh et al. (2026) favour the schedule on one of two data sets, not in general, and have no retraining arm.
  - The thresholds of 7 and 22 retrainings in Simonetto et al. hold for one data set.
  - QuickSign reports no agreement between rules and teacher, and its rules run beside the detector.
- **Bearing on RQ3:** 23 studies carry a verdict, not 24: 6 for the schedule, 6 at rough parity with fewer updates, 3 for the trigger, 5 mixed, 3 for a learned controller. The support for the expected direction is somewhat weaker than stated before.
- **SHA-256** of `docs/research-gap.md` as stored in Git: `c6fb2fb2429acfcb5f6fa16c5d14f230c89d403b85b1fbf5391f52e4531d5d80`
- **Replaces:** the hash of `research-gap.md` in the entry "Documents brought up to date"; the count of 24 in the entry "Key IEEE and ACM papers read (Amendment 7)"; and the description of Ceschin et al. in earlier entries.

## 23 December 2026 — Redundant files removed

- **Decided by:** the owner, on a check of both repositories for redundancy by Claude.
- **What:**
  - `docs/literature-review.md` is now a short page that points to Chapter 2 of the thesis. Every source, name and figure in the old text is also in the thesis (checked by script). The last full version is in commit `1de1fb1`.
  - In the private repository: the leftover assets of a saved web page (Saqib et al., 2025; the article text was never in them) and two e-mail drafts for papers that have been read since.
- **Why:** the same review was told twice, and the rest was no longer of use.
- **Replaces:** nothing. Earlier entries that link to `literature-review.md` still lead to the review.

## 23 December 2026 — Map and handoff to Stage 3

- **Decided by:** the owner asked for a map and a handoff to a new chat; the content is Claude's.
- **What:** [`map.md`](map.md) says where everything is, what to read for which task, what Stage 3 builds, and known traps. The handoff text is in the private repository. A Claude agent without any background tested both. It found its way, and its corrections are in.
- **Implementation choices.** The protocol leaves some small choices open; the map lists them. Each is settled in this log before the part that uses it is frozen, and before any run on real data. A choice that contradicts the protocol needs an amendment instead.
- **Corrected:** four sentences of thesis Chapter 4 that were out of date or less exact than the protocol. Amendment 8 of the gap no longer calls Visman the nearest approach to condition (e): MARTO stays the closest case, as Amendment 4 says.
- **Open:** whether to add two comparisons to the design (loose end L28).
- **Unchanged:** the protocol, the gap wording, the questions and the kill conditions.
- **SHA-256** of `docs/research-gap.md` as stored in Git: `73c9139dac3a649a11b26da7d3dd54641ae8a3eddc3c2d526b2677ad3699b28d`
- **Replaces:** the hash of `research-gap.md` in the entry "Last reading before Stage 3 (Amendment 8)".

## 23 December 2026 — Dataset check before coding

- **Decided by:** the owner asked whether the datasets can carry the study. The check is Claude's; nothing is decided yet.
- **What:** the change over time was measured in CIC-IDS2017, APPRAISE and seven sample days of LUFlow, from feature distributions only. No detector was trained and no arm was scored. Method and figures: [`design-review.md`](design-review.md), Part 3.
- **Found:** the designed changes in CIC-IDS2017 are large. APPRAISE hardly changes, and its one new attack wave ends before one maintenance transaction can finish.
- **Declared:** any dataset added after this check is chosen with knowledge of these distributions, but of no outcome.
- **Open:** loose ends L28 to L31.
- **Unchanged:** the protocol, the gap and the scenarios.

## 23 December 2026 — Rule for adding datasets, written before the candidates are measured

- **Decided by:** the owner asked Claude to choose the best combination of datasets (loose end L29). The rule is Claude's.
- **Candidates:** LUFlow, and CSE-CIC-IDS2018 in the corrected version of Liu et al. They are the two datasets that protocol §11.4 found eligible beside APPRAISE.
- **Rule.** A candidate is added as a scenario of its own if its files show all of the following. Natural time order is kept, and the split and sampling use no label.
  1. It meets the seven eligibility criteria of protocol §11.3.
  2. **Real change.** In the stream after the boundary, benign or attack traffic differs from the same class in training by a mean Kolmogorov–Smirnov distance of at least 0.10, and at least three times the distance between the first and second half of training. This holds over at least 45,000 consecutive rows, the length of three maintenance transactions.
  3. **Not trivially easy.** No single feature separates attack from benign traffic in training with an AUROC of 0.99 or more.
  4. **Enough attacks.** At least 2,000 attack rows after the boundary.
- Every candidate that passes is added. If none passes, this is reported.
- **APPRAISE stays,** whatever the result, as the case with little change. Removing it now would mean choosing data by what they are expected to show.
- **Declared:** seven sample days of LUFlow had been measured when this was written (benign 0.09 to 0.13, malicious 0.09 to 0.15). CSE-CIC-IDS2018 had not been measured; only its attack schedule and a published remark about a change from 28 February 2018 were known. No detector has been trained on any of them.

## 23 December 2026 — How each candidate would be split, written before it is measured

- **Decided by:** Claude, under the rule above. If a candidate passes, this is its scenario.
- **CSE-CIC-IDS2018, corrected.** Flows marked "attempted" and exact repeats are removed. From each of the ten recorded days, the 40,000 flows with the smallest hash of their content are kept, label excluded, in order of time. *Training:* 14 and 15 February 2018. *Development:* 16 February. *Stream:* 20 February to 2 March. *Boundary:* the start of 28 February, the date for which others report a lasting change (GraphIDS code page).
- **LUFlow.** Flows marked "outlier" are removed, since their makers could not say what they are, and so are exact repeats. From each recorded day, the 2,000 flows with the smallest hash are kept, label excluded. *Training:* the first 30 recorded days, from 19 June 2020. *Development:* the next 10. *Stream:* the rest, to 17 February 2021. *Boundary:* after the first 20 days of the stream. It marks no event, because change is expected to be gradual. The three days of June 2022 are left out. *Features:* bytes, packets and bytes per packet in both directions, entropy, total entropy, mean time between packets, duration, and four protocol indicators. Addresses and ports are not used.
- **Known at this point:** the attack schedule of CSE-CIC-IDS2018, and the seven sample days of LUFlow.

## 24 December 2026 — LUFlow measured: it does not pass; how the rule is read

- **Decided by:** Claude, under the rule of 23 December. Written before CSE-CIC-IDS2018 is measured.
- **Files:** all 241 daily files, checked against the hashes in their repository. Sampled and split as fixed: 238 days, 476,000 rows, 134,489 attack rows after the boundary.
- **Result by criterion.**
  - *Not trivially easy:* met. The best single feature has an AUROC of 0.78.
  - *Enough attacks:* met.
  - *Real change:* **not met.** In consecutive blocks of 15,000 rows, benign traffic reaches both limits in two blocks (30,000 rows, 20 December 2020 to 6 January 2021; mean distance 0.23 and 0.24, 3.7 and 3.9 times the noise). The rule asks for 45,000 rows. After that, benign traffic is as it was before. Attack traffic reaches both limits in one block. Outside these two blocks, the mean distance after the boundary is 0.04 to 0.10 for benign traffic and 0.09 to 0.14 for attacks, at most 2.1 times the noise.
- **How the rule is read.** The rule did not say how the 45,000 rows are measured. The measuring script, written before the full data had arrived, uses blocks of 15,000 rows, so the change must hold in three blocks in a row. That reading is kept, and it applies to CSE-CIC-IDS2018 as well.
- **Declared:** the other reading would give another answer. If 45,000 rows are pooled into one window, LUFlow just passes in some windows (0.19 to 0.20, 3.0 to 3.2 times the noise). In blocks of 5,000 rows the change is not continuous either. The stricter reading is kept because the study needs a change that lasts, and this one is a passing episode of under three weeks.
- **Consequence:** LUFlow is not added.
- **Unchanged:** the protocol, the gap and the scenarios.

## 24 December 2026 — CSE-CIC-IDS2018 measured in natural order: it does not pass either

- **Decided by:** Claude, under the rule of 23 December.
- **File:** `CSECICIDS2018_improved.zip`, 10,426,851,729 bytes, SHA-256 `7f7b6f8065a88527bcb6e1579f088e1d0480a49903c5fd7e4e907ab238344f6e`. Sampled and split as fixed: ten days, 400,000 rows.
- **Result by criterion.**
  - *Real change:* met. From row 45,000 after the boundary, benign traffic differs from training by a mean distance of 0.10 to 0.13, 4.9 to 6.2 times the noise, in five blocks in a row.
  - *Not trivially easy:* **not met,** narrowly. `Fwd Seg Size Min` alone has an AUROC of 0.9901; the limit is 0.99.
  - *Enough attacks:* **not met.** 1,427 attack rows after the boundary; 2,000 are required. A larger sample per day would have more, but the sample was fixed first and is not changed. Attacks are only 1.1% of the training rows.
- **Consequence:** neither candidate is added as a scenario in natural order. APPRAISE stays the only one.
- **A correction to the measurement.** The first run put 23 February before 22 February, because of one flow with a stray time stamp, and counted blocks from the start of the stream. The figures above use the right order and count from the boundary, as the rule says. Counted that way, LUFlow still fails: two blocks in a row, not three.

## 24 December 2026 — Repeating two constructed scenarios on CSE-CIC-IDS2018: recipe and pass mark, written before they are measured

- **Decided by:** Claude, on the owner's request to choose the best combination of datasets.
- **Why.** SC1–SC4 are built streams, and all come from one dataset. The rule of 23 December was for scenarios in natural order. A built stream does not need lasting natural change or a natural attack share, because both are set by design. Repeating the design on a second network would show whether the results depend on CIC-IDS2017.
- **What it cannot show.** It is not natural drift, and the makers are the same as for CIC-IDS2017. Claims about natural environments still rest on SC5 alone.
- **Declared:** this idea came after both candidates had failed in natural order. The counts per class and day, and the figures in the entry above, were known. No detector has been trained.
- **Recipe.** Protocol §11.1 is used unchanged, on the corrected files, with "attempted" flows removed and the 68 features already fixed for the corrected CIC-IDS2017 (thesis §2.12.3).
  - **SC6 repeats SC3.** Benign traffic of Thursday 22 February 2018. Flows to port 443 are absent at first, then rise evenly to 25% of benign traffic over 30,000 rows. Attacks: DoS Hulk 50%, DDoS-LOIC-HTTP 50%.
  - **SC7 repeats SC4.** Benign traffic of Friday 23 February 2018, all services. Attacks: DoS Hulk and DDoS-LOIC-HTTP, 50% each. After the boundary SSH-BruteForce, unseen before, becomes 25% of attacks.
  - *Why these choices.* The two attack families are the counterparts of those in SC1–SC4. SSH-BruteForce is the only password-guessing attack left, because every FTP flow is marked "attempted". The two days are those with the fewest attacks. SC2 is not repeated, because it needs a size limit chosen by looking at the data; SC1 is exploratory.
- **Pass mark,** for each scenario on its own:
  1. every pool has the rows it needs after cleaning;
  2. the designed change is large: the median Kolmogorov–Smirnov distance over the features is at least 0.30, between port 443 and other benign traffic (SC6), and between SSH-BruteForce and each of the two flooding attacks (SC7);
  3. no single feature separates attack from benign traffic in the training partition with an AUROC of 0.99 or more.
- A scenario that passes is added by a dated amendment. One that fails is not. **No other design will be tried on this dataset,** whatever the result.

## 24 December 2026 — Datasets chosen; protocol 1.2

- **Decided by:** Claude, on the owner's instruction to choose the best combination of datasets (loose end L29).
- **Result of the pass mark.** Both constructed repeats pass. Every pool has far more rows than needed. The change measures 0.31 (SC6) and 0.78 and 1.00 (SC7); the limit is 0.30. The best single feature has an AUROC of 0.85 and 0.81; the limit is 0.99.
- **The datasets of the study:**
  - CIC-IDS2017: SC1–SC4, constructed;
  - CSE-CIC-IDS2018, corrected: SC6 and SC7, constructed, repeating SC3 and SC4;
  - APPRAISE: SC5, in natural order, as the calm case;
  - LUFlow: not used.
- **What changed in the protocol:** §15, version 1.2. The primary synthesis is SC2–SC7, and the former one is always shown beside it. Claims beyond CIC-IDS2017 on constructed streams need SC6 and SC7; claims about natural traffic still need SC5.
- **Declared:**
  - The pass mark had a blind spot. In a check made after it, a few values of one feature cover practically every attack row of 2018, and almost no benign row. In CIC-IDS2017 it is 91% to 100%. The scenarios are added all the same, because the pass mark was fixed first and is met. The weakness is stated in §11.6.
  - No natural stream with a large, lasting change was found. That remains a limit of the study.
- **Oversized packets (loose end L31).** Pietikäinen (2026) is added to the thesis. No extra run without packet-length features is planned, because the attacks of SC6 and SC7 hold no such packets.
- **Open:** L28 (two more comparisons) and L30 (an early check that an effect can appear), for the owner.
- **Unchanged:** the gap, the questions, the kill conditions, SC1–SC5, arms, hypotheses, tests and margins. No detector has been trained and no outcome computed.
- **SHA-256** of `docs/study-protocol.md` as stored in Git: `e56411c21c4af3d7f8454e094ee9dd8c6daf706eecf856a432066019e1393fd6`
- **Replaces:** the hash of the protocol in the entry "Changes after Round 7".

## 24 December 2026 — Two comparisons and an early check added; protocol 1.3

- **Decided by:** the owner, on Claude's proposal (loose ends L28 and L30). The specification is Claude's.
- **What:**
  - **M-reb**, an arm that replaces the whole rule layer at each M-drift opportunity.
  - **An adaptive random forest** (Gomes et al. 2017) as an established method from the literature, with default settings, on 10 seeds per scenario. *Why this one:* it is used in several of the reviewed intrusion-detection studies, it accepts late labels, and it comes with the library that the study already uses.
  - **An early check** in Stage 4, on CIC-IDS2017 rows that no scenario uses: frozen rules against no rules, 40 seeds on each of two streams. It says no-go only if stale rules change detection by less than 0.03 MCC, in either direction, in both. Only the verdict is given out.
- **Changed after an attack by a Claude agent** (not an independent review): 10 seeds became 40, the freedom after a no-go was limited, and two claim rules became stricter. Details: [`design-review.md`](design-review.md), Part 1.
- **Effect on the sentence "No pilot data are used" (§8.5):** it now concerns the seed count only.
- **Unchanged:** the gap, the questions, the kill conditions, scenarios, hypotheses, tests and margins. No detector has been trained and no outcome computed.
- **SHA-256** of `docs/study-protocol.md` as stored in Git: `2fa0ae87c5d267ccb811c6e797d0cd141fcb5e0c6002c93b7ed0016f90b54b0e`
- **Replaces:** the hash of the protocol in the entry "Datasets chosen; protocol 1.2".

## 24 December 2026 — One more concession in the gap wording (Amendment 9)

- **Decided by:** the owner, on Claude's proposal. The assessment of the paper is Claude's.
- **What:** Utsha et al. (2025, ICCIT; read in full) is added. In it, the rules of a neuro-symbolic intrusion detector are updated from external threat intelligence, after a check of precision and support, and may then be pruned. The first sentence of the gap wording now concedes this. Everything after "However" is word for word as before.
- **Why:** the paper does something that the wording did not credit. It meets none of the kill conditions (a) to (e): its neural part is fixed, it has no arm with frozen rules, no drift signal and no schedule, and it does not report what pruning does to detection (gap, §18).
- **How it was found:** through the reference list of an earlier, unpublished document. The seven search rounds had missed it. This is now stated in the gap document and in the thesis (§2.1.11.1), and the re-run of the search is widened (loose end L6).
- **Also added:** ReCDA (Yang et al. 2025), which adapts a model and has no rules (thesis §2.5.2.2). Works from the same list that are unread, or read only in part, are loose end L32.
- **Brought into line:** the abstract, Chapters 1 to 3, the references, the status page, the map and the loose ends. The dataset counts in thesis §2.12.2 rise accordingly (CIC-IDS2017 from 35 to 37 works, UNSW-NB15 from 25 to 26, NSL-KDD and KDD Cup 1999 from 16 to 17).
- **Unchanged:** the qualifiers of the gap, the ten conceded components, the questions, the expected directions, the kill conditions and the design. The study protocol is not touched. Its text names Amendments 1 to 8, which was right on its date.
- **SHA-256** of `docs/research-gap.md` as stored in Git: `8e515b70ff91b01e7d3092897c0dc6a7e9b244e98a51afd71954dba7dd7ad7d1`
- **Replaces:** the hash of `research-gap.md` in the entry "Map and handoff to Stage 3".

## 24 December 2026 — Utsha et al. read a second time

- **Decided by:** Claude, on the owner's instruction to check the update.
- **What was checked:** the paper on IEEE Xplore, against every sentence about it in the gap document and the thesis; its record and that of ReCDA on Crossref; all documents for agreement with each other.
- **Result:** Amendment 9 holds. No kill condition is met, and the gap wording is unchanged.
- **Added** to the gap (§18) and the thesis (§2.7.4.4): the paper follows detection over five updates (its Figure 4). The 85% it reports is the value before the first update, and the two systems beside it improve as well. The paper therefore does not show what its rule updates contribute.
- **Also:** two works that it cites for similar updates were not found by title in Crossref (loose end L32). The header of [`design-review.md`](design-review.md) named version 1.1 and now names 1.3.
- **Unchanged:** the questions, the kill conditions, the design and the study protocol.
- **SHA-256** of `docs/research-gap.md` as stored in Git: `dc0e737586d1b58610480e45a9a8f0a9435f2f1395e9f4fedd1aeef958e52aa5`
- **Replaces:** the hash of `research-gap.md` in the entry "One more concession in the gap wording (Amendment 9)".

## 24 December 2026 — Thesis Chapters 1 to 4: every section illustrated, Chapter 4 completed

- **Decided by:** the owner, who asked for all sections up to the end of design and methodology in full detail, with as many correct tables, diagrams and charts as possible. Carried out by Claude and Claude agents.
- **Why:** all sections existed, but about sixty longer ones had no table or figure, and Chapter 4 left out detail that was only in the protocol.
- **What:** tables and figures rose from 386 to 742 (387 tables, 355 figures). Chapter 4 has two new sections: the parts of the system and who may read what (§4.3.5), and the stages with their completion criteria (§4.13.2). The charts are drawn by one script, `thesis/figures/make_figures.py`.
- **How it was checked:** each group of new visuals was compared with the thesis and the protocol by an agent that had not made it. The calculated values were recomputed.
- **Errors found in older parts and corrected:**
  - Several drawings and sentences still showed the design before protocol 1.2 or 1.3.
  - Reactivation does not need an earlier withdrawal: a rule can also be out because it was replaced or merged (§2.11). A withdrawal reads fresh evidence, not the stored confidence (§2.11). No arm reads the validity measure (§2.6).
  - The gate of Fernández-Barrios et al. (2026) changed promotion by 0.38 to 1.67 points. The 1.89 points given before came from a control without drift (§2.9).
  - The evidence on withdrawing single rules was described too narrowly; it now names six works (§2.8). In EuroP4 '26 and LL-NS-XAI the drift signal is a threshold rule, not a statistical test (§2.13).
  - One mind map in §2.13 did not display on GitHub, and two charts had axes that misled.
- **What the visuals are not:** results. Each shows the design, a calculation, an invented example, a count of raw rows, or values published by others, and says which.
- **Unchanged:** the gap, the questions, the kill conditions, the design and the study protocol. No detector has been trained and no outcome computed.
- **Numbering:** almost all table and figure numbers in Chapters 1 to 4 changed. Numbers in earlier entries of this log refer to the numbering before this entry.

## 24 December 2026 — Stage 3: the choices that the protocol leaves open

- **Decided by:** Claude, on the owner's delegation (handoff to Stage 3). Made before any run on real data, and before the second detector was timed.
- **What this is:** settings and readings that the protocol does not fix. None contradicts it, so there is no amendment. No scenario was used to choose any of them.

**Synthetic data and tests**

| Question | Choice | Why |
|---|---|---|
| Which synthetic streams? | Three kinds. (1) Tiny cases worked out by hand. (2) Generated traffic with several benign services and attack families, at full size (200,000 rows, 68 features) and at a tenth of it, with no change or with one designed change: a new benign service at once or on a ramp, a changed attack family, a new attack family. (3) Tables of made-up seed results for the analysis | Each tests something else: the rules of the operator, the whole system, the statistics |
| Size of the planted effect | A mean difference of 0.06, seed-to-seed SD 0.04, 40 seeds | Twice the margin, with an SD that the design is meant to handle |
| When does a repeated simulation agree with the protocol's figure? | If the two differ by at most three combined simulation standard errors | Allows for chance only |

**Randomness**

| Question | Choice | Why |
|---|---|---|
| Names of the random streams | The list in `rulelayer/seeds.py`. A name used at an update or an opportunity contains its clock, never the arm | Two arms that open at one clock see the same evidence |
| Libraries that accept 32-bit seeds only | They get the first 32 of the 64 bits | Fixed rule |
| Explained and background rows (§5.1) | Disjoint. The explained rows are drawn first, half from each decision; a shortage in one class is filled from the other | "As far as available" needs a rule |
| Samples per explained row (GradientExplainer) | 200, the library default. The library computes row by row and takes about 30 seconds per call; the code draws the same random numbers and computes in batches. A test compares the two | Nothing is tuned; the result is the same |
| Mutual information (P2) | `mutual_info_classif` of scikit-learn with its defaults | The common estimator |

**Detectors, monitors, forest**

| Question | Choice | Why |
|---|---|---|
| Drift detector after a detection | The `ADWIN` class of river 0.27.0 empties its window after every detection, also after a fall that is ignored (§5.2). It is used as it is | The protocol names the class |
| Rise or fall? | Mean of the rows kept against mean of the rows dropped, from the window sums that the class reports | Equal to the wording of §5.2 |
| Follow-up after 10,000 rows | Not moved by the evidence-horizon factor | The factor varies the evidence of the rules, not the detector |
| Optimiser of the fallback for B2 | As B1: rates 0.001 and 0.0003, weight decay 0.0001 | It is a tabular MLP like B1 |
| When is B2 infeasible? | If it does not fit into 4 GB of graphics memory at batch size 512, or if its 70 runs need more than 168 hours of continuous computing on the owner's computer. In the second case the owner is asked first whether to rent a machine | Fixed before any timing |
| B2, details not in the protocol | As published: no normalisation before the first attention; no weight decay on tokens, normalisation and biases | "The published default" (§6) |
| Forest: a class it has not seen | Probability 0. It learns the training rows before it scores anything | It has then seen both classes |

**Rules and fusion**

| Question | Choice | Why |
|---|---|---|
| Two covering rules of equal confidence | The rule that comes first by its text is named as the deciding one. The decision is the same | Only the bookkeeping depends on it |
| Several matching rules with the same overlap | The first in the order of step 1 of §5.6 | The protocol's own order |
| A fused score exactly at τ | The code compares λ(p − τ) + (1 − λ)(s − τ) with 0 | The rounding of a sum cannot overturn an agreement |
| Threshold re-selected for each λ (sensitivity) | The symbolic score stays tied to the original τ. Only the cut on the hybrid score moves. It is chosen on development data with the initial rules | Otherwise the score and the threshold would chase each other |
| Step 2 of §5.6 | Pairs in the order of step 1, each looked at once, by the state that the previous action left | "Updated after each action" |

**Outcomes**

| Question | Choice | Why |
|---|---|---|
| From which row does "first invalid window" count? | From the row at which the last label of that window has matured (§7). A date after the end of the stream counts as censored | The same dating as for validity |
| Rules that return | Every active period of a rule is counted by itself, from its first active row to the publication that ends it | A rule withdrawn twice has two lags |
| Withdrawal lag | Keeps its sign. A negative lag means that the rule was withdrawn before its first invalid window was known | Hiding it would flatter the maintained arms |
| False withdrawal: "the window before" | The last window that had ended when the rule was withdrawn | |
| Reasons for withdrawal | Quality failure; atomic replacement (step 1); merge; demotion against a rule of the other class (step 2); rebuild | The fifth reason is not in §7 and is shown by itself |
| Windows with one class only | MCC, PR-AUC, precision, recall, F1, FPR and MCSC are "not available" and counted. With both classes but no predicted attack, precision and F1 are 0 | One rule for all scores |
| Temporal consistency across the boundary | Belongs to the region of the later window | |
| RQ5 moderator | Post region only. The window before may be the last one before the boundary. A rule that was not active then falls under "every other state" | |

**Analysis**

| Question | Choice | Why |
|---|---|---|
| Shapley interactions | The pairwise Shapley interaction index | The standard companion of the Shapley value |
| Test on 20%-trimmed means | Yuen's standard error (winsorised variance), t with h − 1 degrees of freedom, at the Holm level that the hypothesis was tested at | The usual one-sample version |
| Sign-flip test | p = (1 + count) / (1 + 100,000). For equivalence, the differences are shifted by the margin, once to each side | Never exactly 0 |
| Joint region of RQ4 | An ellipse from 10,000 draws of seeds: centre and covariance of the draws, scaled so that it holds 95% of them | Simple and reproducible |

**Data and sealing**

| Question | Choice | Why |
|---|---|---|
| Corrected CIC-IDS2017: order of the files, columns of the selection hash | Monday to Friday. The 76 matching columns. Pool names, scenario names and seeds as in the original | "By the same recipe" |
| Where are sealed results? | In `outputs/`, which Git ignores. Programs print only the status of a run. One program opens results. It asks for the record of Stage 6; after a no-go it opens the values of the early check only | Reading a result by accident must not be possible |
| What goes into Git? | The hashes of all sealed files | A later change would show |

- **A pointer that is off:** protocol §6 refers to §11.3 for the time units of SC5. They are in §11.5. The meaning is clear, so the text is left as it is.
- **Unchanged:** the gap, the questions, the design and the study protocol. No detector has been trained on real data and no outcome computed.

## 25 December 2026 — Stage 3: further choices, the second detector, and what stops a run

- **Decided by:** Claude, on the owner's delegation (handoff to Stage 3). Made on made-up traffic only, before the code was frozen and before any run on real data.
- **The second detector (B2) is feasible; its fallback is not needed.** By the rule written down before any timing (previous entry): it uses 1.93 GB of the 4 GB of graphics memory, and its 70 runs need about 30 hours, not more than 168. One run takes at most about 25 minutes. All timing is on made-up traffic at full size.
- **Failure or interruption?** The protocol keeps every failed seed and does not say what happens if the computer stops a run (no memory, disk full, power cut).
  - An *interruption* is a run stopped from outside. It has not ended. It is noted, and runs again with the same seed and the same code; nothing is drawn anew. Every run is put on record when it starts, so that a run that is cut off leaves a trace.
  - A *failure* is an error of the code or the data. It is kept and never repeated. The only exception is the early check, which protocol §10.1 repeats as a whole after a repair.
- **Order enforced by the program.** No run on a real scenario without the frozen code. No run of the study before the verdict of the early check; after a no-go or no verdict, only with the owner's decision on record. No seed beyond the first 40 before the seed rule has set the number.
- **One thread per run.** Every library computes with one thread. The number of threads can then not touch a result, and several runs fit into memory.
- **The rehearsal uses streams of the real shape.** The made-up counterpart of SC5 first had the shape of the other scenarios. It now has that of SC5: 443,500 stream rows, 16 features, whole numbers with many ties.
- **Simulations repeated.** The protocol does not state how much seeds vary in its simulation of effects carried by few seeds. Its figures are met at an SD of 0.01. The program shows them for 0.01 and 0.04.
- **Audit of the data** (requested by the owner on 24 December 2026, before the freeze). Result: the data stay as they are. All 13 streams were built twice and also rebuilt by separate code, with the same result. One flaw was found: seven of the eight original CIC-IDS2017 files hold large values with three digits only. Its largest effect is 0.004 standard deviations, so nothing is changed. Details and limits: [`design-review.md`](design-review.md), Part 4.
- **Cold reviews by Claude agents, one after the other.** The first read the code of the system and found nothing that can change a result. The second read the analysis code and found 14 deviations from the protocol. The third read the corrected analysis code and found ten more, most of them in the sentences of the synthesis; none of these ten changes a test or a pooled estimate. The fourth recomputed what the others had only read, found the numbers right, and found nine more faults. Two were serious: a tie between two operator groups was called "the largest share", and the verification of Stage 6 did not notice exchanged analysis code, copied seeds, a replaced failure, or a change after it had passed. The fifth read the sentences and found no wrong number, and twelve places where the text said less or something else than the protocol asks: an interval that decides but was not shown, a loss called "no measurable effect" in the synthesis, values not printed. Three more read version 1.4 of the protocol and its code (next entry). Every confirmed deviation is corrected and has a test. The reviews settled:

| Question | Choice | Why |
|---|---|---|
| An operator group has the same Shapley value in every seed of one scenario (§8.1, §8.2) | That scenario is left out of the synthesis of this group only, and is named. If fewer than three scenarios vary, the plain mean serves as the point estimate | "Not pooled" is said of the constant result, not of the whole claim. Reactivation will often be exactly 0 |
| Dominance across scenarios: "all but one" (§8.1) | Conditions 3 and 4 must hold in the *same* scenarios; one may fail either | The stricter reading |
| Is a rule invalid if its fidelity cannot be told? (§7) | Yes. Validity and fidelity are judged separately. Only the four combined states need both | §7 defines them separately |
| Evidence rows of a rule that is active for part of a window (§7) | The rows it covered while it was active | Only there did it share decisions |
| A rule renewed by a rebuild (§7) | Not withdrawn: it has no withdrawal lag | §7 |
| "In streams where maintenance itself showed no measurable effect" (§8.7) | Also for class-balanced rule coverage, and for a synthesis if no pooled scenario showed a gain | The same reasoning |
| Values of the early check after a "go" (§10.1) | Opened with the main results, after Stage 6 | "Reported either way" |
| Cost of an arm (§7) | Its own work, plus the shared evidence as if no other arm had used it | Otherwise the first arm would carry the cost of all |
| A leaf split exactly evenly (§5.1) | Class benign | The protocol names no rule |
| Evidence horizon of 5,000 rows (§6) | With about 500 attack decisions in the window, the background sample for the attribution is mostly benign, not half and half. This is stated beside the factor | It follows from the sampling rule above |
| H5 of a scenario in which no maintenance took place (§8.2, §8.4) | It is pooled, and named beside the synthesis. It does not carry a claim about the *maintained* hybrid to that scenario's data | Its rules were never maintained; the narrower reading |
| "Most of the improvement" in a wider claim (§8.1, §8.4) | Each scenario that the wider wording names must itself meet the condition for "most" | Condition 4 of §8.4 |
| SC6 and SC7 support a claim, SC2 to SC5 do not (§8.7) | The wider wording names CSE-CIC-IDS2018 only, and says that the rule is not met without SC6 and SC7 | "On constructed CIC-IDS2017 streams" needs the synthesis of SC2 to SC5 |
| H1 or HR misses its rule, other hypotheses meet theirs (§8.7, §9) | No headline; the others are still stated, each with its own scope, also when unfavourable | §9 asks for equal prominence |
| Corrected against original data (§11.5) | Only seeds that have both values | "The same seeds" |
| Two operator groups have exactly the same credit (§8.1, condition 4) | Neither has "the largest". No dominance is claimed | In made-up traffic, withdrawal and confidence refresh often have the same credit: a failed rule stops deciding either way |
| The largest share by a hair's breadth (§8.1, condition 4) | The rule stands as frozen: the largest point estimate, however small its lead. The sentence always names the runner-up and the difference, and all four shares are listed | In the rehearsal, withdrawal led by 0.000005 MCC |
| "No measurable effect" (§8.7), which by the protocol also covers a loss | If maintenance lowered the measure, the next sentence says so with the interval. For rule coverage the phrase reads "no measurable gain in it" | In the rehearsal the coverage had fallen by 0.17 to 0.28 in four streams |
| Rounding noise of about 1e-17 in differences of equal results | The value of every seed is rounded to 12 decimals before any test or comparison | Noise must neither break a tie nor look like variation |
| Comparing the four groups across scenarios when one of them is constant somewhere (§8.1, §8.4) | All four are compared by their plain means over the same scenarios | Otherwise they would be averaged over different streams |
| Claims of one sentence that were tested on different sets of scenarios (§8.7) | Each claim is given its own list of streams | A list that both share can be one on which neither was tested |
| What the verification of Stage 6 checks (§9) | Also: the part of the program that makes the runs is the one that made them, and the program that reads them is the frozen one; every run has all its files; no two seeds share a recording; nothing but interrupted runs was set aside; one upper limit for the seed numbers; the verdict of the early check follows from its runs, and a no-go has the owner's decision; no arm uses a group that is switched off. Records and notes are fingerprinted, and the analysis refuses if one has changed since | The protocol asks for integrity, isolation and completeness; it does not list the checks |
| Which interval stands beside a test (§8.2, §8.7) | Always the 95% interval, and beside it the one that matches the level of the test, whenever the two could be read differently | A result "not shown" must not stand beside an interval that seems to show it |
| Detector alone in the modules with another weight or another source of rules (§6; research gap, RQ5) | N is also compared there. It is the same run, because neither factor touches it | RQ5 asks for the maintained hybrid against the detector alone |
| All runs of an arm, or of a version of the data, fail (§8.6) | The verification passes, because failures are expected and listed. The analysis goes on. The scenario is void, or the version is reported as without a usable run | A failure must neither seal the results nor stop the analysis |
| Occupancy of the rule states (§7) | Shares over the active rules of all windows of a region; none, and counted, if no rule was active | §7 |
| Net corrected decisions by true class (§7, RQ5) | Per 1,000 rows of that class that such rules decided | Otherwise the smaller class would vanish |
| An opportunity that publishes only the record of an unresolved conflict (§7) | It has published something; churn is 0 all the same | The record is an effect of its group |
| An opportunity that opens at the very last row | It records the checkpoint before the last update. It can never complete, so nothing depends on it | |

## 25 December 2026 — The open criticisms answered with more data; protocol 1.4

- **Decided by:** the owner, that every criticism still open, those of the datasets included, gets a real answer or stops the work ("real, respectable solutions"). The solutions are Claude's. This reopens "the choice of datasets", which the handoff had called settled.
- **What was asked:** are the datasets, the statistics and the claims as strong as they can be made? Answer: not yet. One stream per scenario and seeds that vary only the training were the weakest point.
- **First: is there a better public dataset?** Another search on 24 December found none that joins real traffic, trustworthy labels per flow and a large lasting change. The new candidates and the reasons are in [`design-review.md`](design-review.md), Part 2. The datasets stay. What the study takes from them grows.

| Criticism | Answer | What remains |
|---|---|---|
| Each scenario is one stream. Its interval says nothing about other traffic of the same kind | SC5, SC6 and SC7 are repeated on eight further streams each. The stream is the unit (§11.7) | SC1–SC4 cannot be repeated: CIC-IDS2017 holds too few rows |
| Wider claims rest on single streams | No wider claim without the confirmation of the further streams (§8.4) | Small true effects may stay unconfirmed |
| The new attack is one hand-picked family | SC4 and SC7 are repeated with every other family that has 2,000 clean rows: nine more (§11.8) | The families were staged by the same makers |
| The labels of CIC-IDS2017 are known to hold errors | SC1–SC4 on the corrected data now with 40 seeds, 18 arms, all tests, and a synthesis of their own (§11.5) | The correction is by one group of authors |
| Many rows of these datasets repeat, so a high score may be recognition | All estimates also on the rows that equal no training row (§8.3) | Few rows remain in some streams: 9% before the change in SC6 |
| The synthesis knows only the variation between seeds | A sensitivity synthesis in which SC5–SC7 enter with the variation between streams (§8.4) | It sets no headline |
| 42 tests in six scenarios | Holm once more over all of them, beside the primary tests (§8.2) | The claims of the primary tests stay as registered |
| "No measurable effect" may hide a loss | "No measurable gain", and every loss is named (§8.7) | – |
| No rule for errors found after the freeze of the code | A rule (§9): corrected in the open; the runs stand only if the part that made them is unchanged | – |

- **Why now, although the design was frozen:** the reason is a weakness of the design, not a result. No detector has been trained on real data and no outcome computed. The choices rest on row counts, published work and made-up numbers. Everything is added or made stricter; no claim becomes easier.
- **Rejected:**
  - *Simulated traffic as evidence.* It would show what its author put in. It stays a test of the program.
  - *A dataset with weak labels because it is long and real* (MAWIFlow). Its labels are the output of detectors. A rule layer judged by them would be judged by other detectors.
  - *Pooling the further streams with the primary ones.* It would change the registered tests.
  - *Fewer rows per stream, to get repeats of SC1–SC4.* It would change what the scenarios are.
- **Cost:** 330 runs more, about five hours of computing with four runs side by side. The study now has 1,010 planned runs at 40 seeds, and at most 1,570 if the rule of §8.5 asks for more.
- **How the new streams were checked:** built by the program, built again by separately written code, and compared value by value: all 33 are equal (eight samples of SC5, 16 further streams of SC6 and SC7, nine versions with another new attack). The earlier streams have not changed: their hashes are the same. The audit of Part 4 of the design review was repeated for all 46 streams.
- **Read against the grain before the freeze** by three Claude agents without knowledge of the drafting: one for the design (19 findings, 4 serious) and two, one after the other, for the code (12 faults; then one grave fault, seven misleading sentences and an unfair comparison). None found a claim that version 1.4 makes easier. All findings are taken in; the list is in [`design-review.md`](design-review.md), Part 1.
- **A departure from an earlier entry.** "Rule for two scenarios on the corrected CSE-CIC-IDS2018" says: "No other design will be tried on this dataset, whatever the result." The further streams repeat the two designs and are no new ones. The six versions with another new attack do depart from that sentence. It was meant to rule out a search for a design that passes. That stays ruled out: the days and families follow from row counts fixed beforehand, all that qualify are used, and these runs can support no claim by themselves.
- **Amendment 10 to the research gap.** That document said "the seed is the inferential unit" without exception. Where a design is repeated on several streams, the stream is now the unit, and such intervals can only limit a claim. The gap wording is untouched. SHA-256 of `docs/research-gap.md` as stored in Git: `85a3068bd3ef14165db3f5570a8cc83a7bfe93f5c7a7e515285799263ccc8d79`.
- **Unchanged:** the gap wording, the questions, the kill conditions, the scenarios, arms, estimands, hypotheses, margins, primary tests, the seed rule and the early check.
- **SHA-256** of `docs/study-protocol.md` as stored in Git: `a53358e41b4a06d4a6548b331c5ce42dc6113acaf0bf02a53cca37d3a5331b43`. Git tag `design-v1.4`.
- **Replaces:** the hash of the protocol in the entry "Two comparisons and an early check added; protocol 1.3", and the extent of the corrected-data runs in the entry "Changes after Round 7".

## 25 December 2026 — Stage 3: what an eighth reading of the code settled

- **Decided by:** Claude, on the owner's delegation. A Claude agent without knowledge of the drafting read the newest parts of the program after protocol 1.4 had been fixed. It recomputed the numbers and found none wrong. It found three ways in which the results could have been lost or blocked, five gaps in what the verification notices, and seven sentences that said too much or too little. All are corrected, each with a test.
- **No change of the protocol.** Every point below is a gap that the protocol leaves open.

| Question | Settled | Why |
|---|---|---|
| A claim on the "largest share" in the wider wording (§8.7). The further streams have to confirm only the recovery and the order of withdrawal and addition | The condition stays. The sentence says that they confirm just this. The four shares on the further streams stand beside it, with a remark if another group leads there | "Confirmed" must not cover what was not asked |
| After a no-go the owner may amend the scenarios (§10.1). That changes the program that made the check | The runs of the check keep their version, on record. The report says that the scenarios were amended, and that the values of the check were known | Otherwise the verification would have refused all later runs |
| An error found after the freeze in the part that makes the runs, when the early check has already given its verdict (§9, §10.1) | "All runs" includes the check. It is run again with the corrected program, and its new verdict counts. Both verdicts are reported | §10.1 forbids a second try with the same program, not the repair of an error |
| An error found after the freeze in the seed rule (§8.5, §9) | The number of seeds is computed again. If it is larger, the missing seeds are run. If it is smaller, all runs stay | No run is ever dropped |
| An error found after the freeze in the verdict of the early check | If the corrected verdict differs, the owner decides, and the report gives both | §10.1 leaves what follows from a verdict to the owner |
| What counts as stopped by the computer (§8.6) | Also: a library that Windows cannot load, and a graphics card that no longer answers. An assertion on the card is an error of the code, and stays a failure | Windows reports a lack of memory in this form, too |
| What the fingerprint of the program covers | Also the list of streams with their hashes | Otherwise other streams could pass as the frozen ones |
| What every run checks before it computes | The hash of the stream, the boundary and the labels of the evaluator, against that list | The hash of the stream does not cover the file with the boundary |
| What the verification notices in addition | Two seeds with the same outcomes; one detector on two kinds of processor; a program that was changed on the disk while a run was under way | Each could have passed |
| Second detector without a graphics card | The run is refused, not carried out on the processor | The numbers differ slightly between the two |

## 25 December 2026 — Stage 3: what the ninth to eleventh readings of the code settled

- **Decided by:** Claude, on the owner's delegation. Another Claude agent read only the corrections of the eighth reading. Four of its eight points could have cost runs or blocked the results. All are corrected, each with a test. No change of the protocol.

| Question | Settled | Why |
|---|---|---|
| An early check made by another version of the part that makes the runs (§9, §10.1) | No run of the study starts on it. The folder of the earlier runs is renamed and kept, and everything begins anew, the check first. The report names the earlier set and its verdict | Before, this was noticed only when all runs had been made |
| The same program in another folder (§10.1) | It gets no second check, whatever the name of the folder | A new folder must not be a way to a second verdict |
| How the owner's decision on a verdict is recorded (§10.1) | With its words, the verdict it is about, the program that goes on, and whether scenarios were amended. The report quotes it. A decision covers the verdicts that were known when it was made, and no later one | Before, one word on record covered everything that came later, also a repair that was no amendment |
| An error found after an amendment | A repair like any other: all runs are repeated, the check included | The check would otherwise come from a program with the error |
| Second detector, if the graphics card is lost on the way (§6) | The run counts as interrupted. Without a card, these runs are left out and the others go on | PyTorch goes on with the processor and says nothing. The verification would then have refused all results |
| A stream file that cannot be read (§8.6) | An interruption: the run starts again when the file is right | It is no failure of the seed |
| A program that is exchanged on the disk while an older one is at work | The older one writes no verdict, no number of seeds, no verification and no report | The note would bear the name of a program that did not make it |
| An amendment of the scenarios, and later a repair (§10.1) | The report on the new set of runs still says that scenarios were amended with knowledge of the values | §10.1 asks for it in every report |
| A finished run whose files are damaged on the disk | It runs again with the same seed and code. The verification accepts it only if the detector did exactly the same again. The damaged files and their record are kept | Nothing is drawn anew. Without this, one damaged file would have stopped the whole programme |
| A run of the early check whose files were damaged after the verdict | The same. The verdict is computed again from the repeated run and has to stay the same | Before, nothing could have repaired it |
| A status record that is damaged on the disk | The run counts as interrupted and runs again | Nothing is known of it any more, and the same seed gives the same result |

- **A tenth reading,** of these corrections, found one more dead end: a verdict that is corrected before the owner has decided. It is closed. **An eleventh** found no way to a wrong result, one unlikely dead end (the last row but one) and six small points. The table gives the state after all three.
- **Stopping rule for these readings:** the code is frozen after the first reading that finds nothing that could block or falsify a result.

## 25 December 2026 — The code is frozen; Stage 3 is complete

- **Decided by:** Claude, on the owner's delegation (handoff to Stage 3).
- **What is frozen:** all files in `rulelayer/*.py`, the list of streams (`rulelayer/manifest.json`) and `requirements.txt`. SHA-256 over them: `a97cae33a2a64f3cf979976692fbc6548262b6dd0511007f042bd2a41d66ce30`, also in [`rulelayer/frozen.json`](../rulelayer/frozen.json). Git tag `code-v1.0`. It implements protocol 1.4 (tag `design-v1.4`).
- **Proof that the condition of protocol §10 is met:** 534 automatic tests pass, among them those that protocol §10 demands: the null construction, the planted effects, the identities between arms, the refusal of effects outside the mapping, and the repeated error rates (thesis Table 5.33).
- **When it was frozen:** after the twelfth cold reading, the first that found nothing that could block or falsify a result (the rule fixed in the entry before this one). It named five small points. Three are corrected, all in the part that only reads the runs: a repetition of the early check before its verdict is no longer called damage; a lost record of the check is made again; in a repeated run, an arm that had failed has to fail again. The part that makes the runs is unchanged since that reading (SHA-256 `34055120f6589b58de6eeb07c007a7208f34fc041b479ef250fcc392edd5148e`). Two points stay: a file that another program locks for a moment is taken for damaged, and its run is repeated; and the note of the early check is the only file whose loss would stop everything, so it is copied into the private repository right after the verdict and after every decision.
- **Also run, on made-up traffic only:**
  - The whole study at a tenth of the size, from the early check to the last sentence: 1,060 runs, none failed, with the frozen program. A rehearsal with an earlier version had given the same 1,060 recordings and the same results; only computing times differ.
  - Every kind of run at full size: 46 runs, none failed. They were made with the last version before the freeze, which differs from the frozen one only in how interruptions and damaged files are handled.
- **What it means:** a run on a real scenario starts only if the program has this fingerprint. A later correction needs an entry here that says what was wrong, which runs it touches, and whether anyone had seen a result. If the part of the program that makes the runs is changed, all runs are repeated (protocol §9).
- **The streams are frozen with it:** 46, by their fingerprints in [`rulelayer/manifest.json`](../rulelayer/manifest.json).
- **What it does not mean:** no independent person has read the code. No detector has been trained on real data, no rule made from it, and no score computed on it.
- **Next:** Stage 4. The computing plan from the measured times (thesis §5.12), then the early check on EC1 and EC2.

## 25 December 2026 — Stage 4: the computing plan, recorded before the early check

- **Decided by:** the owner decided to start Stage 4 with this plan and the early check; Claude wrote the plan, on the owner's delegation.
- **Basis:** 46 runs of every kind at full size on made-up traffic (thesis §5.12). No time was measured on real data.

| | 40 seeds per scenario | All scenarios at the upper limit of 120 seeds |
|---|---:|---:|
| Runs | 1,010 | 1,570 |
| Processor, one run after another | 26 hours | 57 hours |
| Processor, three runs side by side | 9 hours | 19 hours |
| Graphics card, one run after another, beside the processor | 15 hours | 15 hours |
| Disk (27 GB are free) | about 1.6 GB | about 2.2 GB |

- **Allowance:** real traffic can lead to more rules, and so to longer runs. With every time doubled, the longest case needs about 38 hours on the processor and 31 on the graphics card, side by side.
- **Verdict on the plan:** feasible. The measure is the same as for the second detector: 168 hours, one week. **Nothing is cut:** the weights 0.7 and 0.9, M-lag and M-lf run on all seeds, and the upper limit of §8.5 stays at 120 seeds.
- **How it is run:** three runs side by side on the processor and one on the graphics card. Memory is the limit: 14.5 GB, of which other programs hold most. The computer stays on mains power; on battery it goes to sleep after ten minutes, which would interrupt the runs but lose nothing that has ended.
- **Order:** early check (80 runs, about 15 minutes three at a time). After a *go*: the processor part and the graphics part of Stage 5 side by side. The program computes the seed numbers itself.
- **Checked before the first run, without training or scoring anything:**
  - The program is the frozen one (`a97cae33…`), the protocol is version 1.4 (`a53358e4…`), and all installed libraries have the listed versions.
  - EC1 and EC2 equal the frozen list: fingerprint, boundary and labels. Each has 200,000 different rows with no missing value, 10% attacks in every part, and none of the new kind in the stream before the boundary. After it, HTTPS makes up 25% of the benign rows in EC1, and FTP-Patator 25% of the attacks in EC2.
  - Neither shares a row with the other or with SC1–SC4.
  - No earlier run on real data exists (`outputs/study` is absent), and the clock of the computer agrees with that of GitHub.

## 25 December 2026 — Stage 4: the early check says go

- **Decided by:** the program, by the rule of protocol §10.1. Nobody has seen a value.
- **Verdict: go.** Given at 04:49:02 UTC, after 80 runs on EC1 and EC2 (seeds 8000–8039 and 9000–9039). None failed, none was interrupted. The computing plan had been committed before the first run.
- **What it means:** in at least one of the two streams, the rules took part in the decisions, and the effect of stale rules on detection is not shown to be smaller than 0.03 MCC. The size and the direction are not known, and an effect is not proved.
- **What follows:** nothing in the design changes. Stage 5 may start. The check is not repeated.
- **Proof:** SHA-256 over the sealed files `c1ad17575c5030a9f1fd4e31e87ca87e904084c18e49848b25e7aa65f98cc6a6`. The note with the fingerprints of all runs (SHA-256 `fbabb7f18b115785a2999901598ef13e4d5c817a1343f8f8dc9bd164fabd5932`) is copied to `private/early-check.json`. It holds no value.
- **Stage 4 is complete.** Its part of the thesis is written: [Chapter 6](../thesis/06-results.md), §§6.1–6.3.

## 25 December 2026 — A preprint before the experiments; Stage 5 runs one thing at a time

- **Decided by:** the owner asked for the preprint, to put the idea on record before anyone publishes in the same gap. How it is written is Claude's decision.
- **What:** version 1, 18 pages: [`preprint/`](../preprint/README.md), Git tag `preprint-v1`. SHA-256 of the PDF: `17de02f77ff84fa533d5b8aa4ba0031f794ec8c0a5b0e341bde54e0f600d476e`.
- **What it claims:** the problem, a formal model with five propositions, the controlled design, the 46 streams with their audit, the analysis plan and the verified program. It lists extensions of the design as described, not carried out.
- **What it does not claim:** a result on RQ1 to RQ5, or to be the first of anything beyond the gap wording, which it quotes in full. The abstract says that the outcomes follow in a separate report. Leaving this out would mislead readers. It could also cost the paper its place in an archive, and with it the date that protects the idea.
- **New in it:** a closed form for how far a rule can overrule the detector (Proposition 1). It follows from the fusion rule of the protocol and was checked on 40,000 random cases in exact arithmetic. It changes nothing in the design.
- **Checked:** the sentences about single papers against the reading notes; the main numbers, the hashes and the gap wording by script; every page by eye. Bibliographic details come from Crossref and arXiv where a record exists. All of this was done by Claude; no person has read the paper yet.
- **Declared in it:** that an archived earlier implementation had produced results on CIC-IDS2017 which were known when the design was made; that nothing of it is used; how AI was used; that nobody outside the project has reviewed design or code.
- **How Stage 5 runs:** one run at a time, the processor part first and the graphics part after it. The owner chose the smallest load on the computer. The seeds and the results do not depend on the order.
- **Replaces:** in the entry "Stage 4: the computing plan", three runs side by side on the processor with the graphics card beside them. The computing time becomes about 26 to 57 hours on the processor, then 15 on the graphics card.
- **Unchanged:** the gap, the questions, the design, the protocol and the frozen code.

## 25 December 2026 — Stage 5: the experiments start

- **Decided by:** the owner said to start, one run at a time.
- **Checked before the first run,** by reading only:
  - the program and the list of streams are the frozen ones (`a97cae33…`), and nothing in them has changed since the tag `code-v1.0`;
  - all 46 streams equal the frozen list: fingerprint, boundary and labels;
  - the early check stands: 80 runs, verdict *go*;
  - the computer is on mains power and does not go to sleep on it; the disk has 29 GB free, where the runs need about 2.
- **Planned:** 1,010 runs, of which 80 ended with the early check. That leaves 860 on the processor and 70 on the graphics card. The rule of protocol §8.5 may add up to 560 on the processor.
- **How it is run:** `rulelayer.programme run --part processor --workers 1`, and after it `--part graphics`. The program may be stopped and started again: a run that was cut off is repeated with the same seed, and a run that has ended is never repeated.
- **What is looked at meanwhile:** the state of each run (done, failed, interrupted), computing time, memory and temperature. No outcome.

## 25 December 2026 — Stage 5: the processor part has ended

- **Decided by:** the program, by the rule of protocol §8.5. Nobody has seen an outcome.
- **Runs:** 860 planned, 860 ended, from about 05:35 to 16:17 UTC, one at a time. None failed, none was interrupted, and no arm failed in any run. With the early check, 940 of the 1,010 runs are made.
- **Numbers of seeds:** 40 in each of the seven scenarios, which is the smallest number the rule allows. No scenario is labelled underpowered. No further runs are added.
- **What these numbers give away:** a little about H3, namely that the differences from seed to seed are small enough for 40 seeds. Protocol §8.5 (step 5) accepts this in advance. It is not a result, and the direction and size of any effect are not known.
- **Computing time:** just under 11 hours, where the plan expected about 26 for one run after another.
- **What follows:** the 70 runs with the second detector on the graphics card, alone. Nothing in the design or the program changes.
- **Proof:** `outputs/study/seed-numbers.json`, SHA-256 `a058dd390e45769c3de59d73efbbe789fc4d1b10c209fa04c329a368578c9c31`, copied to `private/seed-numbers.json`. It holds only the numbers, the label, the time and the hash of the program.

## 25 December 2026 — Stage 5: a pause when the computer gets too hot

- **Decided by:** the owner asked for it; the limits are Claude's choice.
- **What:** two small helpers beside the study, not in Git (`outputs/run-on-mains.py`, `outputs/heat-guard.py`). The first lets the graphics part run only on mains power. The second freezes the run if the graphics card is above 90 °C or the processor above 95 °C for 30 seconds, or at once at 95 °C and 100 °C. It goes on when the card is at 70 °C and the processor at 75 °C, after three minutes at the earliest. The makers' limits are higher: the card slows itself down at 97 °C and switches off at 100 °C, and the processor is rated up to 105 °C.
- **Effect on results: none on any prediction or score.** A frozen run goes on where it stood. In a test, a small training on the graphics card was frozen four times and ended with exactly the same weights as without a pause.
- **Effect on the measured times:** the wall-clock time of a frozen run includes the pause; its processor time does not. Every pause is logged (`outputs/stage5-heat.log`), and the write-up says so where it reports wall-clock times of the second detector.
- **Unchanged:** the design, the protocol, the frozen program and its settings.

## 25 December 2026 — Stage 5: the processor's turbo is off until the runs end

- **Decided by:** the owner, on Claude's proposal, after three heat pauses in the first quarter of an hour of the graphics part.
- **What:** the Windows setting "Processor performance boost mode" goes from *Aggressive* (2) to *Disabled* (0), on mains power only, from 20:15 local time. It is set back when the runs have ended.
- **Effect on results: none on any prediction or score.** The setting changes the speed of the processor, not what it computes.
- **Effect on the measured times:** the processor part ran with turbo, and the graphics part runs without it, except for the first minutes of its first run. So computing times of the two parts are not comparable with each other, and the write-up says so.
- **Unchanged:** the design, the protocol, the frozen program and its settings.

## 25 December 2026 — Correction to the entry above (turbo)

- **Two details were wrong.** The three heat pauses came within 21 minutes of the start of the graphics part, not within a quarter of an hour. And the first run (SC1, seed 1000) ran with turbo for almost all of its time, not only for its first minutes: it ended at 20:18 local time, under three minutes after the change, with most of that spent paused. It is the run whose wall-clock time also includes the three pauses. The other 69 runs start without turbo.
- **Seen after the change:** in the first three minutes of steady work, the processor stayed at 81 °C or below, where it had reached 96 to 98 °C before. The graphics card holds itself at 86 °C, as before.

## 26 December 2026 — Stage 5 is complete: all 1,010 runs have ended

- **Decided by:** nobody; this records what happened. Nobody has seen an outcome.
- **Graphics part:** 70 planned, 70 ended, from 16:53 UTC on 25 December to 09:07 UTC on 26 December, one at a time. None failed, and no arm failed in any run. One earlier attempt (SC1, seed 1000) had been cut off when the computer was on battery; it is set aside and was repeated with the same seed.
- **The whole stage:** 1,010 runs planned with the early check, 1,010 ended, none missing, none outside the plan. All were made by the frozen program (`a97cae33…`) with the same versions of all libraries.
- **What could touch the measured times, and no outcome:**
  - The three heat pauses, 12 minutes together, all lie in the first run of the graphics part.
  - The turbo of the processor was off from 17:16 UTC on 25 December until the runs ended. No pause was needed after that: from 20:31 local time on, the processor stayed at 91 °C or below and the graphics card at 87 °C or below. The turbo was set back to its old value (2) on 26 December.
  - The owner's computer was not idle beside the study. During the processor part, a sound service of the computer was found using about two processor cores; after the restart between the two parts it used none. So wall-clock times are those of a computer in daily use; the processor time of the runs is the cleaner measure.
- **Something seen in the open records:** in 19 of the 70 combinations of scenario and seed that ran with three label delays, the recording of the detector is identical under all three. By the design of the program this happens when the detector never updated itself, so that the delay had nothing to act on. All identical recordings belong to the same scenario and seed, so none is a mistake. Which combinations these are was not looked up. The thesis reports this (§6.4.5).
- **Fingerprints before the verification:** `private/stage5-runs.json` holds one for each of the 1,010 runs, and no value. SHA-256 of the note: `9a539b56bddf9b4f7ab702457f0869bed99b5fc36735002c57ff156157a7e972`. The 80 of the early check are the same as those committed on 25 December.
- **What follows:** Stage 6, the verification. Outcomes stay sealed until it has passed.
- **Unchanged:** the gap, the questions, the design, the protocol and the frozen code.

## 26 December 2026 — Stage 6: the verification has passed

- **Decided by:** the program, by its 13 checks (thesis, Tables 5.26 and 6.8). Nobody has seen an outcome.
- **Result: passed, no fault,** at 09:13:03 UTC, over all 1,010 runs. No run failed, and no arm failed in any run. Listed without being a fault: the one attempt that was cut off and repeated, and the two versions of Windows.
- **A second check without the study's program:** a separate script read all 3,900 sealed files (1.69 GB) again. All agree with the records, with the verification and with the note made at the end of Stage 5 (`private/stage5-runs.json`). None is missing, and none is there without a record.
- **Proof:** `outputs/study/verification.json`, SHA-256 `65d2b4316feb138e83c56af7c8bc0dfb597c1f8b0d5f0f2b3bcef3167a02c3ee`, copied to `private/verification.json`. Fingerprint over all sealed files: `dc65bf5cfb38bba927f03f7899bc23438ef8ae7f796181c35eb302920eb02bea`. The analysis refuses to run if a record or the program has changed since.
- **What follows:** Stage 7 opens the results, once, with the frozen program. From then on nothing in the design or the analysis can change unseen.
- **Unchanged:** the gap, the questions, the design, the protocol and the frozen code.

## 26 December 2026 — Stage 7: how the results will be checked and shown, fixed before they are opened

- **Decided by:** Claude, on the owner's instruction to fix both before the opening. Nobody has seen an outcome.
- **Checks before the opening:** all passed. The laptop is on mains power. Both repositories are clean and in step with GitHub. The program and the library list are those of the tag `code-v1.0`, and the program's fingerprint is `a97cae33…`. `outputs/study/verification.json` has the SHA-256 recorded on 26 December and says *passed*. The files `results.json` and `claims.md` do not exist yet.

**The independent recomputation.** A separate script, written from the text of the protocol, imports nothing from the study's program. It works in three layers: (1) all estimates, intervals, tests, labels, patterns and syntheses from the values per seed; (2) the values per seed from the sealed files of all runs; (3) for 52 runs, everything from the raw stream: the detector's outputs from its stored weights, every decision of every arm, and all scores. The 52 runs are listed in the script, so they cannot be picked by what they show. The script is `private/tools/recompute_results.py`, SHA-256 `a1998fdec741ed818ecf26cb6b77e8d7f2a6fd1f9e37943abc1bc6ec8210b81f`; any later change to it is logged.

*A difference beyond its limit counts as an error:*

| Quantity | Limit |
|---|---|
| Estimates, standard errors, interval ends; values per seed; scores | 0.000000001 |
| Pooled values of the synthesis (both sides search numerically) | 0.000001 |
| p-values | 1 part in a million, or both below 1e-12 |
| p-values of the sign-flip check (drawn at random on both sides) | five standard errors, plus 0.00002 |
| Raw outputs of the detector, recomputed from its weights | 0.001; a decision may differ only within 0.0001 of the threshold |
| Labels, outcomes, patterns, counts | must be equal |

*Test of the script, on made-up traffic only:* on unchanged data it finds nothing, in any layer. Thirteen planted faults were all found: for example two arms exchanged, one value off by a ten-millionth, a rule published 200 rows late, one row missing from the evidence, another threshold, one changed weight of the detector. In writing it, one fault turned up, and it was in the script: a standard error of the trimmed mean, not the one named in this log on 24 December. The study's program was right.

**The main outputs.** They are fixed by protocol §§8.1, 8.4 and 8.7:
1. the seven hypotheses H1, HR, H2, H3, H5, H2m and H3m in each scenario, with estimate, interval, adjusted p-value and outcome;
2. their synthesis over SC2–SC7, with SC2–SC5 always beside it;
3. the pattern letter of each scenario and of the synthesis, with its fixed sentence.

A detector or hybrid that is worse than the adaptive random forest also stands among the main results (§8.7). Everything else is secondary and is called so.

**The order of Chapter 6 from here on:**

| Part | Tables | Figures |
|---|---|---|
| Opening and checks | What was checked, and with what result; every "not evaluable" hypothesis and value that could not be computed, with the reason | – |
| Each scenario, SC1 to SC7, all in the same layout | (a) MCC before and after the change, MCSC and coverage of N, F, M-drift and M-per; (b) the seven hypotheses | MCC per window over the stream, for the same four arms: mean of all 40 seeds, with the range of the middle 90% |
| All scenarios side by side | Outcome of every hypothesis in every scenario; pattern letters | One chart per hypothesis with all scenarios and both syntheses |
| Synthesis | Every hypothesis: estimate, 95% interval, the 90% interval where the rule uses it, τ, I², prediction interval, the four conditions; the sensitivity syntheses | The sensitivity syntheses against the primary one |
| Secondary results | PR-AUC, F1, false-positive rate, precision, recall; total cost of rule authority; Shapley values with interactions, single-group and full-context effects; states and life of rules; withdrawal lag; the other triggers; the matched-transactions check; the rebuild arm | Shapley values by group and scenario; share of valid, invalid and undecided rules over time |
| RQ4 and RQ5 | Trade between detection and coverage, by arm; net corrected decisions by state of the rule | Detection against coverage, all arms, one panel per scenario |
| Factor modules, second detector, thresholds chosen again | One table per factor, all scenarios | One chart for all factors |
| Corrected data; further streams; other new attacks; rows unlike any training row | One table each | One chart of original against repeated estimates |
| Adaptive random forest | N, F and M-drift against it | One chart |
| Cost; early check | One table each | – |
| What the results say, and what they don't | RQ1 to RQ5 in one table | – |

**Rules for the display:**
- All scenarios appear in every table and chart, also those without an effect or not evaluable. All charts of one kind use the same scale, so a small effect looks small.
- Averages are over all seeds. No single seed or run is shown as an example of an effect.
- Unfavourable and missing results stand where the plan puts them, and as large as the others.
- Anything that the protocol does not name goes into a part of its own, is called *exploratory, after the results were seen*, and gets an entry here.
- A chart or table may be added, joined or left out later if it cannot be read otherwise. The reason is logged.
- **Unchanged:** the gap, the questions, the design, the protocol and the frozen code.

## 26 December 2026 — Stage 7: the results have been opened

- **Decided by:** the owner gave the permission in advance, on the condition that the checks of the entry above were done. They were done and committed first (`b17e92e`).
- **What:** the frozen program `a97cae33…` computed the results once, on 26 December 2026, from 10:54:23 to 10:54:55 UTC, without an error.
- **Fingerprints (SHA-256), recorded before anyone read a number:** `results.json` `e68822c2533ba6744d85d428cacdb01f7bde27090007f089bfe7ab5dbb552b68`; `claims.md` `de29ac9275778f666039f19c289aaa31ef52670b64ea18c7f46fb3589ac4ec60`. Both are copied to `private/results/`.
- **What follows:** the independent recomputation and the search for signs of a fault. The files become public after that, so that no unchecked result is published; the fingerprints above already fix what they say.
- **Unchanged:** the gap, the questions, the design, the protocol and the frozen code.

## 26 December 2026 — Stage 7: the numbers have been checked; the evidence is public

- **Decided by:** Claude, by the limits fixed before the opening. The script is unchanged since then.
- **Recomputation: no fault in any layer.**

| Layer | What was compared | Largest difference |
|---|---|---|
| 1. Statistics | All 49 hypotheses (seven in each scenario), the Shapley values, the patterns and nine syntheses, from the values per seed | 0.00000002, in a pooled value; estimates and intervals of single scenarios agree to the last digits |
| 2. Outcomes | 58,800 values per seed, from the files of all 280 main runs; the corrected data, the further streams, the other new attacks and the forest | none in the values per seed |
| 3. Raw traffic | 52 runs: about 2,100 values of MCC, and as many of each other score; 18,600 counts of evidence; 13,725 verdicts of the gate; the detector's outputs from its stored weights | none in the scores; 0.00002 in the outputs of the detector, and no decision differs |

- **Signs of a fault: none found.** What looked odd, and why it is no fault:
  - *SC6 and SC7: detection before the change is perfect or almost, and rules change almost no decision.* The protocol expected this (§11.6): the attacks of that dataset are scripted and vary little. The scores of 40 seeds take only two to four values in SC6, because at most a handful of the 80,000 rows are wrong.
  - *The drift signal never fired in SC6, and in 38 of 40 seeds of SC3.* There the detector had almost no errors to signal. This also explains the 19 of 70 cases noted on 26 December. By the rules of §8.2, five hypotheses are not evaluable in each of these two scenarios. The scheduled maintenance ran in both.
  - *The input-shift monitor never fired in SC2 and SC4.* Only attacks change there, and they are 10% of the traffic.
  - *In SC5 the drift signal fired 7 to 14 times,* although few or none had been expected.
  - *The cost of stale rules comes in steps, not as a bell curve:* in SC4 it is about 0.11 in 22 seeds, near 0 in 14, and between in 4; in SC2 the values gather near 0, 0.02, 0.04 and 0.12. The protocol foresaw this (§11.2) and asks for the distribution over seeds to be shown.
- **One addition to the display fixed before the opening:** a chart of the values of all seeds for H1 and HR in every scenario. Reason: §11.2 of the protocol asks for it, and the plan of this morning had missed it.
- **Published:** `results/`, with `results.json`, `claims.md` and `by-window.json` (values per window for the charts, collected from the sealed files by `private/tools/results_by_window.py`; SHA-256 `0c98a6e81adf9d2f398b4c597224495226c6df8582706846072a11fe1277820a`).
- **Unchanged:** the gap, the questions, the design, the protocol and the frozen code.

## 26 December 2026 — Stage 7: three exploratory analyses, made after the results were seen

- **Decided by:** Claude. **Not planned in the protocol, and made with knowledge of the results.** They explain; they confirm nothing. They stand in a part of their own in Chapter 6, are called exploratory wherever they are used, and never stand above a planned result.
- **Why:** the cost of stale rules is large in some scenarios and seeds and absent in others. A reader has to be told why, if the data can say it.
- **What was asked:**
  1. *Does the cost depend on the threshold τ of a seed?* With equal weights, the detector can overrule a benign rule of confidence c only if its probability is at least 2·τ·c (this follows from protocol §5.1). If τ is about 0.5 or more, that is nearly 1 or above it.
  2. *Which new attacks do the old rules call benign?* For every attack that is new after the boundary, in 14 streams.
  3. *How much of the positive H5 in SC5 rests on the first two windows after the boundary?* Asked because the chart per window shows the detector alone failing there.
- **Seen on the way, and reported with them:**
  - The seeds were first divided by the rule itself (2·τ·c above 1, with the largest confidence c of a benign rule). Two seeds of SC4 with τ = 0.50 lie just below that line (0.9994) and behave like those above it. After this was seen, part 2 was divided at τ = 0.50 instead. The dividing line was therefore chosen with knowledge of the values.
  - **The division does not explain every scenario.** In SC1 it runs the other way: the 28 seeds above the line have an H1 of −0.001, the 12 others +0.012.
  - For question 3, the frozen rules minus the detector alone, and the maintained rules minus the frozen ones, were calculated without the first windows as well.
- **No other question was tried.**
- **Proof:** `private/tools/explore_cost.py`; values per seed in `results/exploratory.json`.
- **Unchanged:** the gap, the questions, the design, the protocol and the frozen code.

## 26 December 2026 — Stage 7: Chapter 6 is written; one chart and three calculations added after the results were seen

- **Decided by:** Claude. This adds to the entry "three exploratory analyses" of the same day, whose sentence "No other question was tried" held when it was written and no longer does.
- **One chart added to the display** that was fixed before the opening: the share of rows that rules decide, per window, for every scenario (Figure 6.17). Reason: for RQ4 the protocol compares the curves of detection and of coverage window by window (§8.1), and the display plan had left the second curve out.
- **Three calculations added, all exploratory:**
  1. *The errors behind the cost, by the threshold of the seed.* The seeds of every scenario are now divided at τ = 0.50, the line chosen after the first division had been seen, and the table shows false alarms and missed attacks apart. The idea came from SC1, which ran the other way: with equal weights, a benign rule of full confidence cannot be overruled if τ is 0.5 or more, and an attack rule cannot if τ is 0.5 or less. This follows from protocol §5.6. In SC1 the cost lies in the 7 seeds with a low threshold, as false alarms, which fits. SC3 hardly differs between the groups, and in SC5 the five seeds with a high threshold gained from frozen rules.
  2. *What frozen rules say about each new attack, and how much of it is caught late,* also divided at τ = 0.50.
  3. *A diagnostic of the synthesis.* The estimate of the spread between scenarios has two nearly equally likely values in five of the pooled estimates (H1 without SC4; H3 in four syntheses). The program took the more likely one, as the protocol says. No outcome would change with the other. The intervals of these lines look more exact than the study is, and §6.19.4 says so.
- **Where they stand:** in a part of their own, §6.19. The answers to the questions are in §6.20.
- **How the tables were made:** all 54 tables of results are generated from the files in `results/` by `private/tools/chapter6_tables.py`. Its command `check` compares them with the chapter: all are there unchanged.
- **Proof:** `private/tools/explore_cost.py`, `private/tools/explore_pooling.py`; values in `results/exploratory.json`, new SHA-256 `1a21566a2b5250381ac3dd79f46cc25e2b98aa953dd903fba1b68a3afded3b2e`.
- **Unchanged:** the gap, the questions, the design, the protocol, the frozen code, `results.json` and `claims.md`.

## 26 December 2026 — Stage 7: Chapters 7 and 8 are written; two more exploratory calculations

- **Decided by:** Claude. This adds to the two entries on exploratory analyses of the same day.
- **Written:** Chapter 7 (discussion), Chapter 8 (conclusion) and the final abstract. The questions RQ1 to RQ5 are answered one by one. Every threat of Table 4.80 is taken up again, with what became of it (Table 7.8). Six more came up later (Table 7.9).
- **Two calculations added, both exploratory, made after the results were seen:**
  1. *The dividing line at a threshold of 0.50, applied to every stream with a new or changed attack* (Table 6.64). It had been drawn on the main streams. In SC4 it holds with all three other attacks and on the corrected data, where 4 instead of 22 seeds lie above it and the cost is a third as large. In SC7 it cannot be tested, because all seeds have a threshold of 0.50.
  2. *Which rules helped in SC5, and when* (§6.19.3). Asked because a draft of Chapter 7 assumed that they were benign rules; the check showed that this was wrong. All 13 cases with frozen rules are one event: a wave of 6,245 DDoS flows right after the boundary, an attack in no training row. In 13 seeds the detector caught 80.5% of the attacks in the first window. In all 40, the old rules called every flow of the wave an attack.
- **Added to Chapter 6 without a new calculation:** on the corrected data, the lead of withdrawing over adding in SC4 shrinks from 0.015 to 0.0001. The table had shown it, the text had not said it.
- **A weakness of the design, found while writing:** one bar for fidelity (90%) serves both classes of rules. For a benign rule that hides an attack of 2.5% of the traffic, agreement with a perfect detector is still about 97%, so this bar cannot find the fault. Validity has a bar for each class, and found it. No result changes. Said in §7.2.3.
- **Figures of Chapter 7:** two charts drawn from the result files, by `thesis/figures/make_figures.py`.
- **Proof:** `private/tools/explore_helpful_rules.py`, `private/tools/chapter6_tables.py` (now 55 tables; `check` finds all unchanged); values in `results/exploratory.json`, new SHA-256 `4125492f720e80cb44605954b2c4b2f08dae9e22c6452465d50a757349843d63`.
- **Unchanged:** the gap, the questions, the design, the protocol, the frozen code, `results.json` and `claims.md`.

## 26 December 2026 — Stage 7: the thesis is checked, and Chapter 2 is shorter

- **Decided by:** Claude, on the owner's instruction (step 7.8 of the handoff).
- **Numbers of Chapters 6 to 8.** Four fresh Claude agents, who had not written the text, compared them with `results/`. In the tables of results and in the quoted sentences of the program they found no wrong number. In the text around them they found many sentences that said more than the numbers show. More than 100 sentences, captions and labels were corrected. The important ones:
  - One maintenance step needs 20,000 labelled rows, not 10,000: 10,000 to build the rules and the next 10,000 to test them.
  - The loss of rule coverage passes in SC4. In SC2 it is small and *lasts*.
  - "None" and "equal" were replaced by "not shown" wherever that is all the test allows.
  - Reasons found after the results had been seen are now marked as such in every place, the abstract included.
  - The good result for rules on the unseen rows of SC5 is weaker than it was written: most of the attack rows left are one single event, and most of the difference arises before the change.
- **Chapters 1 to 5 against the results.** A fifth agent read them for contradictions. About 30 passages were corrected. The important ones:
  - Tables 1.9 and 3.15 called the state "invalid, but faithful" nearly harmless. In SC4 it did the greatest harm of the study (§7.2.3).
  - The analysis on the corrected data was described as in an old version of the protocol, with 4 arms and 10 seeds. It was run as version 1.4 says, with 18 arms and 40 seeds.
  - The common cap limits the number of maintenance steps and does not make it equal.
- **Added to Chapter 6.** The protocol or Chapter 4 announces them, `results.json` holds them, and the chapter had left them out. They are planned outcomes, not new calculations:
  - *Changed decisions* (protocol §7): how often the hybrid decides differently from the detector alone. With maintained rules, at most 0.24% of the rows, although the rules have a say on 82% to 98.5% (Table 6.47). This is unfavourable to the idea that coverage shows who decides, and §7.5.2 now says so.
  - The two halves of correct rule coverage (MCSC), for benign and for attack rows (Table 6.46).
  - The change of (M-drift − F) from before to after the boundary; M-lf minus M-per; H3, H2m and H3m on unseen rows; compatibility and temporal consistency.
  - The adaptive random forest was better than the maintained hybrid in SC4. The protocol wants this among the main results, so §6.20, §8.2 and the abstract now name it.
- **Tables renumbered.** Two tables were added, so the old Tables 6.46 to 6.67 are now 6.48 to 6.69. Table 6.64 of the entry before this one is now Table 6.66.
- **Chapter 2 went from about 260,000 to about 100,000 words** (loose end L23), with 129 instead of 252 tables and 75 instead of 252 figures. Rules for it: no work is left out because it counts against the thesis; every work named in the gap, in the protocol or in another chapter stays; reading levels stay; no new claim and no new number. Claude agents shortened one section each, and Claude the synthesis. Scripts compared every heading, name and number with the long version, and checked that each number still stands beside the name of the same work. The long version stays under the Git tag `chapter2-long`.
- **The gap wording is unchanged.** So are the ten conceded components (K1 to K10) and the verdicts of the 23 studies on trigger against schedule.
- **References.** All works stay in the list. Its section pointers were worked out again: 260 works are now cited only in the long version, and are marked so.
- **Proof:** the commit of this entry; `private/tools/chapter6_tables.py` (57 tables; `check` finds all unchanged), `check_condensed.py`, `check_structure.py`, `check_captions.py`, `check_references.py`.
- **Unchanged:** the gap, the questions, the design, the protocol, the frozen code, and all files in `results/`.

## 26 December 2026 — Stage 7: false claims found and removed

- **Decided by:** the owner asked for it, before any choice of a journal: every false claim is to go, every claim needs proof, and the wording must fit the kind of evidence. Claude decided what follows. The choice of a venue (step 7.8f) waits until the owner takes it up.
- **How it was done.** Six fresh Claude agents attacked the preprint and the thesis, each from one side: process, statistics, validity, literature (two), program. Claude compared each finding with the source before anything was changed. A seventh agent then read version 2 of the preprint against the repository and found 24 more points, among them the dropped expectation under 1; they are corrected too. No independent person took part.
- **False statements found, and corrected everywhere except in entries of this log and in the frozen protocol:**
  1. *"Nothing from the earlier project is used, neither as a pilot nor as a planning value."* Wrong. Drafts 0.1 to 0.6 of the protocol (18 and 19 December) used five runs of the earlier project, on one CIC-IDS2017 stream, as a pilot. From there come: three expectations of the first drafts (frozen rules cost detection; withdrawing recovers most of it; a signal has no advantage over a schedule), the use of Shapley values, the shape of H1, the context of the margin, the blinded seed rule, the dropping of a count-matched schedule, SC1 as exploratory, and the kinds of change of SC2 to SC4. The second expectation was dropped in version 0.7 of 19 December ("none registered"), while the version note said "No design choice changed". No reason was recorded; the governing document of that day points to the literature, which leans the other way. H2 was two-sided before and after. No code, run or number of the earlier project enters the results. The full disclosure is in the thesis, §4.13.3. The branch `archive` was opened for this disclosure only.
  2. *"All settings are conventional values; none was tuned."* Wrong. Equal weight for detector and rules (λ = 0.5) had been selected in the earlier project from six values, on development data of CIC-IDS2017, and other settings were taken over. True: no setting was tuned on a stream of this study.
  3. *That a fully confident benign rule can have the last word was new when it was found in this study.* Wrong. The earlier project had noted it on 7 October 2026.
  4. *Three statements on the formal model.* A rule at confidence 0.5 or less can still block a rule of the other class. A retained rule can matter if a rule of the other class comes or goes on its rows. A detector that does not adapt can show the cost of stale rules too.
  5. *"Taking a rule away removes no capability."* Wrong; SC5 shows the opposite.
  6. *"Noise gave a finding no more often than the 5% allowed."* It was 17 of 300, or 5.7%, which is compatible with 5%.
  7. *Literature.* Two works do not show what one sentence of the preprint said about late labels (Žliobaitė 2010; Grzenda et al. 2020). DeepWeave was described by its unfavourable half only. Several other sentences left out the setting of the work. Seven of the fourteen properties, not six, are met in full by none of the compared works. Five marks of Table 2.119 were wrong (DeepSense two; IDSForge, DeepWeave and Simonetto et al. one each). All five had given the other work too little.
- **Too strong, and reworded:** verified, natural stream, same budget, pre-registered, human-readable, independent recomputation, only systematic change, and others. The list with reasons is in `docs/evidence.md`, §2.6.
- **Sentences of the frozen protocol that are wrong.** The protocol is not edited. They are to be read as follows:

| Place | It says | Read |
|---|---|---|
| §5.2 (line 149) | The settings are conventional and were not tuned | Not tuned on a stream of this study; several taken over from the earlier project |
| §8.1 (line 352) | The margins were set before any outcome | Before any outcome of this study; five earlier runs were known |
| §8.5, §8.7 (lines 466, 502, 504) | Pre-registered; no pilot data for the seed count; before any outcome exists | Fixed in this public document before the first run of this study; no registry. The number of seeds uses no pilot data; the reason for a blinded rule came from the earlier runs |
| §8.7 (line 555) | Unchanged retained rules contribute nothing to a difference | Rows with the same cover and the same score get the same decision in both arms; the MCC still depends on them |
| §11.1 (line 640) | The designed change is the only systematic one | The only large one that the audit found |
| Question 37 (line 988) | APPRAISE was unknown to the author | It had not been named in this project before |

- **A fault in the frozen program, without effect on a result:** `cpu_seconds` in `results.json` adds up over the runs that one worker made (`rulelayer/run.py`, line 306). It must not be quoted. No text quotes it. The program stays as it is.
- **New:**
  - `docs/evidence.md`: the kinds of evidence, the words that each allows, and every main claim with its proof and its limit.
  - `results/check_claims.py`: compares the numbers in that register with the result files.
  - Tables of Chapter 6 now show the trimmed means and the sign-flip test, which the protocol names (§8.2) and the chapter had left out.
  - Amendment 11 to the governing document (§20).
  - **Version 2 of the preprint**, tag `preprint-v2`, with a paragraph on what it corrects. It replaces version 1, which stays under its tag and must not be submitted. It was written with the results known, and says so; it reports none of them.
- **The recomputation was repeated** with the script of 26 December (`a1998fde…`), this time with its output kept: no fault. It is a second program by the same assistant, not an independent check.
- **What cannot be proved,** and is now said as such: that nobody looked at the outcomes before the opening; that the literature searches missed nothing; that the program is free of errors.
- **Still open:** the numbers quoted from Qi et al. (2026) and from MARTO rest on reading notes. The page of the first was out of service on 26 December. Both are to be opened again before a paper is submitted.
- **Unchanged:** the gap wording, the questions, the design, the protocol, the frozen code, and `results.json`, `claims.md`, `exploratory.json` and `by-window.json`.

## 26 December 2026 — Outdated documents removed

- **Decided by:** the owner asked that documents wholly replaced by newer ones be removed, except those with historical or explanatory value. Claude chose which.
- **Removed here:** `docs/literature-review.md`, a page that only pointed to Chapter 2 of the thesis. Older entries of this log link to it; those links no longer open. Read [Chapter 2](../thesis/02-literature-review/README.md) instead. The link in `research-gap.md` now leads there; nothing else in that document changed.
- **Removed from the private repository:** the four gap reports of 15 December, replaced by Chapter 2, and the handoff to Stage 3, replaced by the one to Stage 7.
- **Kept for their explanatory value:** the record of the defense panel of 18 December (the reasons for the adopted gap), the notes of every search round, `design-review.md`, this log, all tags, and the branch `archive`.
- **To get a file back:** `git show 441a4bf:docs/literature-review.md`; for the private files, commit `ad2df21` of the private repository.
- **Replaces:** the statement of 23 December that `docs/literature-review.md` stays as a short page.

## 26 December 2026 — A condensed paper for a supervisor

- **Decided by:** the owner asked for a condensed version, close to a journal article, for an academic supervisor to review, with every decision on inclusion and omission checked by a fresh agent and that check audited by a third. Claude made the selection.
- **Made:** [`paper/`](../paper/README.md), ten pages of text and three of references, 43 references. No venue is chosen, and nothing is submitted.
- **The checks:** of 73 listed decisions, the second agent kept 45, changed 26 and reversed 2, and named 11 more that the list had left out and 14 faults in the text. The third agreed with 70 of these 98 verdicts, modified 25 and overturned 3. All 45 changes of its final list were made. One error that both had missed was corrected afterwards: the Discussion set the recovery against the cost H1 instead of the deficit after the change (0.026 and 0.063). All agents are instances of the same AI assistant; this is no independent review.
- **What the checks changed most:** the paper now says that in SC3, SC6 and SC7 no frozen rule was ever found invalid, so that these null results do not show failed rules to be harmless; that the lead of withdrawing in SC4 vanishes on corrected data; and that a later start of maintenance cost detection.
- **Corrected in the register:** maintenance made PR-AUC slightly worse in SC5 too, not only in SC2 ([`evidence.md`](evidence.md), R12).
- **Replaces:** in the status, "7.9 Not started".
