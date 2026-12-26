# Project status

**Updated:** 26 December 2026. This page is the only statement of where the project stands. Read it first, then the [map](map.md).

**Title:** *Rule-Layer Maintenance in Hybrid Neural–Rule Network Intrusion Detection under Concept Drift*

The project runs in stages, one after another, like a waterfall. A stage starts only when the stage before it is complete.

## Where we are

**Stages 1 to 6 are complete, and their parts of the thesis are written. The design is frozen (protocol 1.4: version 1.0 with four dated amendments), without review by an independent person: the owner decided that the study does without one. The code is written, tested on made-up traffic and frozen, and the data are audited. The computing plan is recorded, and the early check says *go*. Stage 5, the experiments, ended on 26 December: all 1,010 planned runs are made, and none failed. The verification passed the same day without a fault. Stage 7 opened the results on 26 December, once, and a second program found no error in the numbers. They are public in [`results/`](../results/README.md) and explained in [Chapter 6](../thesis/06-results.md). The thesis is written to the end, and was checked as a whole against the results. What is left of Stage 7 is the paper. The choice of a venue was put off by the owner until every claim was checked against its evidence; that check is done.**

**The result, in short.** *Planned tests.* In two of six confirmatory scenarios, stale rules cost detection: 0.024 MCC in SC2 and 0.062 in SC4. In the other four, no cost was shown. Maintenance by signal won back about two thirds of the deficit in SC2 (0.016 of 0.026) and nearly all of it in SC4 (0.059 of 0.063), and in both the hybrid still stayed behind the detector alone (by 0.010 and 0.004). These results hold after adjustment over all six scenarios. On the corrected data the cost in SC4 rests on 5 of 40 seeds. In SC5 the hybrid was ahead by 0.005, with frozen rules nearly as much (0.004); eight further samples did not confirm it. Timing by a drift signal and by a schedule were equivalent within ±0.03 MCC in the five scenarios in which this could be tested. Over all scenarios together, no cost, no gain of maintenance and no direction for rules against no rules was established (not adjusted). It is a mixed result, and it is reported as one. *Exploratory, found afterwards:* a likely reason for the cost is an old benign rule that covers a new or changed attack and that the detector cannot overrule. *Labels are assumed complete and correct, and late by a fixed delay. The chance of at least one false claim is at most 0.05 per family of tests and 0.10 over both within a scenario (with direction labels 0.06, 0.075 and 0.135), and could reach 0.81 over six.*

**Every claim has been checked against its evidence.** On 26 December the owner asked, before any choice of a journal, that every false or unproven claim be removed. Six readings by Claude agents attacked the preprint and the thesis: process, statistics, validity, two on the literature, program; a seventh read the corrected preprint. They found false statements, the most serious that nothing of the earlier project had been used, when it had shaped the design and its expectations. All are corrected, and version 2 of the preprint replaces version 1. [`evidence.md`](evidence.md) lists what may be claimed, on what evidence and in what words.

**A preprint is written.** On 25 December the owner asked for one before the experiments start, to put the idea on record. It describes the problem, the design, the benchmark and the tested program, and says that the outcomes follow in a separate report: [`preprint/`](../preprint/README.md). It is public in this repository. **Version 2, of 26 December, corrects false statements of version 1; version 1 must not be submitted anywhere.** It is not on arXiv or Zenodo yet; only the owner can submit it (loose end L34). Stage 5 runs one thing at a time, by the owner's decision of the same day.

**The datasets, once more.** On 24 December the owner asked whether every criticism of the datasets and the statistics had a real answer. It had not. No better public dataset was found. The study therefore takes more from the ones it has: SC5, SC6 and SC7 are repeated on 24 further streams, SC4 and SC7 with nine other new attacks, and the analysis on corrected labels covers every hypothesis (protocol 1.4). What stays open: SC1–SC4 rest on one stream each, because CIC-IDS2017 holds too few rows, and all attacks were staged by the makers of the datasets.

The thesis is written alongside the work: when a stage finishes, its part of [`thesis/`](../thesis/00-front-matter.md) is written before the next stage goes on.

| Stage | What it produces | State |
|---|---|---|
| 1. Research definition | Title, literature review, research gap and questions, scope | **Complete** (with the open literature items below) |
| 2. Design | A complete, frozen study protocol and scenario specifications | **Complete**, frozen 22 December 2026; amended the same day and on 24 and 25 December |
| 3. Implementation | Code, tested on synthetic data | **Complete**, 25 December 2026; code frozen |
| 4. Compute planning and early check | A compute budget from synthetic timing; then a go or no-go from the early check (protocol §10.1) | **Complete**, 25 December 2026; verdict *go* |
| 5. Experiments | All runs recorded | **Complete**, 26 December 2026; 1,010 runs, none failed, outcomes sealed |
| 6. Verification | Integrity and completeness checked before outcomes are read | **Complete**, 26 December 2026; passed without a fault |
| 7. Analysis and write-up | Results and manuscript | **In progress** since 26 December 2026 |

## Stage 1: Research definition — complete

| Step | State | Proof |
|---|---|---|
| 1.1 Title | Done, 18 December 2026 | [`research-gap.md`](research-gap.md), header |
| 1.2 Literature review | Done, with a provisional close: six rounds, 15–18 December 2026, and a seventh on 22 and 23 December to close loose ends. One relevant paper that the rounds had missed was added on 24 December | [Thesis, Chapter 2](../thesis/02-literature-review/README.md) |
| 1.3 Research gap and research questions | Done, adopted by the owner on 18 December 2026 | [`research-gap.md`](research-gap.md) §§1–3 |
| 1.4 Amendment 1 (operator groups, RQ1 estimand, RQ2 primary) | Done, 18 December 2026, decided by Claude on the owner's delegation | [`research-gap.md`](research-gap.md) §9 |
| 1.5 Amendment 2 (scope and definitions) | Done, 18 December 2026, decided by Claude on the owner's delegation | [`research-gap.md`](research-gap.md) §10 |
| 1.5a Amendment 3 (when validity is measured) and Amendment 4 (what Round 7 changed) | Done, 22 December 2026, decided by Claude on the owner's instruction | [`research-gap.md`](research-gap.md) §§12–13 |
| 1.5b Amendments 5 to 8 (CRISPR-AF, Delany & Bridge, 25 key IEEE and ACM papers, then 29 key works read in full; counts and evidence corrected) | Done, 23 December 2026, decided by Claude on the owner's instruction | [`research-gap.md`](research-gap.md) §§14–17 |
| 1.5c Amendment 9 (one more concession in the gap wording: rules updated from threat intelligence, Utsha et al. 2025) | Done, 24 December 2026, decided by the owner on Claude's proposal. The paper was read a second time the same day, by another chat, and the reading held | [`research-gap.md`](research-gap.md) §18; decision log |
| 1.5d Amendment 10 (the unit of analysis where a design is repeated on several streams) | Done, 25 December 2026, decided by Claude on the owner's instruction. The gap wording is unchanged | [`research-gap.md`](research-gap.md) §19 |
| 1.6 Stage 1 chapters of the thesis | Draft written, 22 December 2026. Chapters 1–4 read from start to finish and corrected by Claude and Claude agents, then read and accepted by the owner, 23 December 2026. Tables, diagrams and charts added throughout on 24 December 2026, after the owner had read them. Not reviewed by anyone outside the project | [`thesis/`](../thesis/00-front-matter.md): front matter with a provisional abstract, introduction, literature review, problem statement, references |

**Checked on 19 December 2026:**
- The gap wording in [`research-gap.md`](research-gap.md) §2 is word-for-word identical to the owner's MAIN document, Section 3; the comparison was run by script. Amendments 4 and 9 have since added one concession each, so [`research-gap.md`](research-gap.md) is now the only source of the wording.
- The title is the same in every document.

**What "complete" does not mean here:**
- Open items are tracked in [`loose-ends.md`](loose-ends.md), with who has to act and by when. The most important unread work is HOIDS, requested from its authors on 23 December 2026.
- A re-run of the search is due between mid-January and mid-February 2027, and again before submission.
- The thesis citations were checked on 22 and 23 December 2026, by Claude and Claude agents, not by a person. Background works: all 107 checked then exist as cited; three old ones (McCloskey & Cohen, Page, Shapley) could not be opened beyond their first lines, and were confirmed through later works that describe them. Works from the literature search: 761 entries after merging, splitting, removing and adding. No work is left without a record (three matches are only probable); 24 were removed. Passages: 591 were wrong or overstated in the first check and were corrected; the 61 left over were settled on 23 December, except 4 that name HOIDS, which is unread. The 29 works the thesis leans on most were read in full. Two works were added on 24 December, outside this count. The counts and limits are in [`thesis/references.md`](../thesis/references.md).
- No one outside this project has reviewed stage 1, and by the owner's decision no such review is planned. The review panel and all ten amendments were Claude's work, on the owner's delegation; the owner approved the ninth before it was made.

## Stage 2: Design — complete

| Step | State | Proof or what is missing |
|---|---|---|
| 2.1 Study protocol complete | **Done**, 22 December 2026 (version 1.0), amended the same day (version 1.1), on 24 December (versions 1.2 and 1.3) and on 25 December (version 1.4) | [`study-protocol.md`](study-protocol.md). §14 lists how every open item was settled, and the position taken on eleven further questions |
| 2.2 Scenario specifications SC1–SC4 | **Done**, 22 December 2026 | [`study-protocol.md`](study-protocol.md) §11.1–11.2, checked against row counts of the raw files. SC2, SC4 and the cleaning rules were amended in version 1.1. The streams themselves are built in Stage 3 |
| 2.3 SC5 selection and specification | **Done**, 22 December 2026; its condition was met on 23 December | APPRAISE selected: [`study-protocol.md`](study-protocol.md) §11.3–11.5. The owner read how the paper says the flows were labelled and found no contradiction (decision log, 23 December 2026) |
| 2.3a Datasets checked for real change; SC6 and SC7 added | **Done**, 24 December 2026 | [`design-review.md`](design-review.md), Part 3; [`study-protocol.md`](study-protocol.md) §11.6; decision log, 23 and 24 December. No natural stream with a large, lasting change was found |
| 2.3b Rebuild arm, outside reference and early check added | **Done**, 24 December 2026 | [`study-protocol.md`](study-protocol.md) §§4, 4.1, 10.1; [`design-review.md`](design-review.md), Part 1 |
| 2.3c More evidence from the same datasets, for the criticisms still open | **Done**, 25 December 2026, asked for by the owner on 24 December | [`study-protocol.md`](study-protocol.md) §§8.2–8.4, 11.5, 11.7, 11.8 (version 1.4); [`design-review.md`](design-review.md), Parts 1 and 2; decision log |
| 2.4 Independent review of the design | **Dropped** by the owner, 23 December 2026. Not done | Decision log. The checks made by Claude agents are in [`design-review.md`](design-review.md); they are not an independent review |
| 2.5 Design frozen, with a recorded hash | **Done**, 22 December 2026 | Decision log, entries "Design frozen" and "Changes after Round 7"; Git tags `design-v1.0`, `design-v1.1`, `design-v1.2`, `design-v1.3` and `design-v1.4` |
| 2.6 Stage 2 chapter of the thesis | **Draft written**, 22 December 2026; read and accepted by the owner, 23 December 2026. Expanded on 24 and 25 December 2026 to show the whole design of protocol 1.4, with three new sections (§§4.3.5, 4.9.6 and 4.13.2); the owner has not read this part. With Chapters 5 and 6, the thesis has 490 tables and 393 figures | [`thesis/04-proposed-solution.md`](../thesis/04-proposed-solution.md). It changes with any amendment |

## Stage 3: Implementation — complete

The code is in [`rulelayer/`](../rulelayer/), its tests in [`tests/`](../tests/). Real rows are used only to build, count and hash the scenario streams. Everything else runs on synthetic (made-up) traffic.

| Step | State | Proof |
|---|---|---|
| 3.1 Environment: pinned versions, test runner, layout | **Done**, 24 December 2026 | [`requirements.txt`](../requirements.txt), [`pytest.ini`](../pytest.ini) |
| 3.2 Choices that the protocol leaves open | **Done**, 24 December 2026 | Decision log, "Stage 3: the choices that the protocol leaves open" |
| 3.3 The 46 scenario streams: SC1–SC7, EC1, EC2, SC1–SC4 on the corrected data, 24 further streams, nine versions with another new attack | **Done**, 24 and 25 December 2026. All row counts equal the protocol. Every stream was built twice with the same hashes. All were also rebuilt by separately written code: every value, label and position is equal | [`rulelayer/manifest.json`](../rulelayer/manifest.json); `private/tools/rebuild_2017.py`, `rebuild_sc5.py`, `rebuild_2018.py` |
| 3.3a Audit of the data (integrity, reliability, validity), asked for by the owner | **Done**, 24 December 2026; repeated on 25 December with the added streams. The data can be used as they are. One new flaw found (large values rounded in seven files of CIC-IDS2017), too small to matter; five limits to state | [`design-review.md`](design-review.md), Part 4; `private/data-audit/` |
| 3.4 Synthetic streams | **Done**, 24 December 2026. Five kinds of made-up traffic, in three sizes | [`rulelayer/synthetic.py`](../rulelayer/synthetic.py) |
| 3.5 Detector and its recording (Phase A) | **Done**, 24 December 2026 | [`tests/test_trajectory.py`](../tests/test_trajectory.py), [`test_detector.py`](../tests/test_detector.py), [`test_monitors.py`](../tests/test_monitors.py) |
| 3.6 Rules, gate, lifecycle operator, fusion | **Done**, 24 December 2026 | [`tests/test_rules.py`](../tests/test_rules.py), [`test_lifecycle.py`](../tests/test_lifecycle.py) |
| 3.7 All 21 arms on one recording (Phase B) | **Done**, 24 December 2026 | [`tests/test_arms.py`](../tests/test_arms.py) |
| 3.8 Factor modules, second detector, adaptive random forest | **Done**, 24 December 2026. The second detector is feasible (1.9 of 4 GB of graphics memory, about 15 hours for its 70 runs), so its fallback is not needed | [`tests/test_arms.py`](../tests/test_arms.py), [`test_forest.py`](../tests/test_forest.py); decision log |
| 3.9 Outcomes, analysis, claim map | **Done**, 25 December 2026. Twelve cold readings by Claude agents, one after the other, compared the program with the protocol, some of them only the latest corrections. The faults they found are corrected, each with a test: [Chapter 5](../thesis/05-implementation.md), §5.14 | [`tests/test_outcomes.py`](../tests/test_outcomes.py), [`test_stats.py`](../tests/test_stats.py), [`test_analysis.py`](../tests/test_analysis.py) |
| 3.10 Records, restart after an interruption, sealing, seed-number rule, verdict of the early check, verification | **Done**, 25 December 2026 | [`tests/test_run.py`](../tests/test_run.py), [`test_programme.py`](../tests/test_programme.py) |
| 3.11 Full run on synthetic data; code frozen; Chapter 5 of the thesis | **Done**, 25 December 2026. 534 tests pass, among them all that protocol §10 demands. The whole study was rehearsed on made-up traffic at a tenth of the size, from the early check to the last sentence: 1,060 runs, none failed. Every kind of run was also made at full size, with the last version before the freeze: 46 runs, none failed | Git tag `code-v1.0`; hash in [`rulelayer/frozen.json`](../rulelayer/frozen.json) and the decision log; [Chapter 5](../thesis/05-implementation.md) |

**What "complete" does not mean here:**
- No independent person has read the code. Program and tests were written by one AI assistant, and the cold readings were made by agents of the same kind.
- Tests on made-up traffic show that the program follows the protocol. They do not show what will happen on real traffic.

## Stage 4: Compute planning and early check — complete

| Step | State | Proof |
|---|---|---|
| 4.1 Computing plan, before any run on real data | **Done**, 25 December 2026. Feasible without cuts: about 9 processor hours with three runs side by side, and 15 on the graphics card; 19 and 15 if every scenario needs 120 seeds | Decision log, "Stage 4: the computing plan" |
| 4.2 Checks before the first run: program, libraries, the two streams, no earlier run | **Done**, 25 December 2026. Nothing found | The same entry |
| 4.3 Early check: 80 runs on EC1 and EC2 | **Done**, 25 December 2026. 80 ended, none failed or interrupted | Records in `outputs/study/status/` (not in Git); their fingerprints in `private/early-check.json` |
| 4.4 Verdict | **Done**, 25 December 2026: ***go*** | Decision log, "Stage 4: the early check says go" |
| 4.5 Part of the thesis | **Done**, 25 December 2026; not read by the owner yet | [Chapter 6](../thesis/06-results.md), §§6.1–6.3 |

**What the *go* does not mean:** it does not prove that stale rules change detection, and it says nothing about size, direction or maintenance.

## Stage 5: Experiments — complete

One run at a time: first the processor part, then the graphics part (decision log, 25 December 2026). Every run is kept, also a failed one. The outcomes stay sealed until Stage 6 has passed.

| Step | State | Proof |
|---|---|---|
| 5.1 Checks before the first run: program, libraries, all 46 streams | **Done**, 25 December 2026. Nothing found | Decision log, "Stage 5: the experiments start" |
| 5.2 Processor part: 860 runs | **Done**, 25 December 2026, in just under 11 hours. All 860 ended; none failed, none was interrupted, and no arm failed in any of them | Records in `outputs/study/status/` (not in Git); decision log, "Stage 5: the processor part has ended" |
| 5.3 Numbers of seeds fixed by the rule (protocol §8.5) | **Done**, 25 December 2026, by the program: 40 in each of the seven scenarios, none labelled underpowered. So no further runs are added | The same entry; `private/seed-numbers.json` |
| 5.4 Graphics part: 70 runs with the second detector | **Done**, 26 December 2026, in 16.2 hours. All 70 ended; none failed, and no arm failed in any of them. The first run was cut off once, because the computer was on battery, and was repeated with the same seed. Between the two parts, Windows was updated (build 26200 to 26300); the program and the graphics driver stayed the same. The first run was paused three times for heat; after that the processor's turbo was off until the runs ended | Records in `outputs/study/status/` (not in Git); decision log, 25 and 26 December |
| 5.5 All runs ended; states and counts recorded | **Done**, 26 December 2026. 1,010 planned, 1,010 ended, none missing, none outside the plan | Decision log, "Stage 5 is complete"; fingerprints of all runs, without values, in `private/stage5-runs.json` |
| 5.6 Part of the thesis | **Done**, 26 December 2026; not read by the owner yet | [Chapter 6](../thesis/06-results.md), §6.4 |

## Stage 6: Verification — complete

| Step | State | Proof |
|---|---|---|
| 6.1 Verification by the frozen program: 13 checks over all 1,010 runs | **Done**, 26 December 2026. **Passed**, no fault | `private/verification.json` (counts and fingerprints, no value); decision log, "Stage 6: the verification has passed" |
| 6.2 The sealed files read again by a separate script | **Done**, 26 December 2026. All 3,900 files agree with the records | The same entry |
| 6.3 Part of the thesis | **Done**, 26 December 2026; not read by the owner yet | [Chapter 6](../thesis/06-results.md), §6.5 |

**What "passed" does not mean:** it does not show that the program is free of errors, and it says nothing about the results.

## Stage 7: Analysis and write-up — in progress

| Step | State | Proof |
|---|---|---|
| 7.1 Checks before the opening; second program for a recomputation written and tested (by the same assistant); display of the results fixed | **Done**, 26 December 2026, before the opening | Decision log, "Stage 7: how the results will be checked and shown" |
| 7.2 Results opened, once, with the frozen program | **Done**, 26 December 2026, 10:54 UTC, without an error | Decision log, "Stage 7: the results have been opened" |
| 7.3 Output secured before it is interpreted | **Done**, 26 December 2026. Fingerprints recorded within a minute; that no number had been read before is our statement | The same entry |
| 7.4 Numbers recomputed and checked for signs of a fault; evidence published | **Done**, 26 December 2026. No fault in any of the three layers; repeated the same day with the same result, and the printed log kept in `private/results/` | Decision log, "Stage 7: the numbers have been checked"; [`results/`](../results/README.md) |
| 7.5 Owner told the result | **Done**, 26 December 2026, in the chat | – |
| 7.6 Results in the thesis (Chapter 6) | **Done**, 26 December 2026; not read by the owner yet. 61 new tables and 18 new figures; the 57 tables of results are generated from the result files | [Chapter 6](../thesis/06-results.md), §§6.6–6.20; decision log, "Stage 7: Chapter 6 is written" |
| 7.7 Discussion, conclusion and final abstract (Chapters 7 and 8) | **Done**, 26 December 2026; not read by the owner yet | [Chapter 7](../thesis/07-discussion.md), [Chapter 8](../thesis/08-conclusion.md), [abstract](../thesis/00-front-matter.md); decision log, "Stage 7: Chapters 7 and 8 are written" |
| 7.8a Every number of Chapters 6 to 8 checked against the result files by four fresh Claude agents | **Done**, 26 December 2026. No wrong number in the tables of results; more than 100 sentences, captions and labels said more than the numbers show or were unclear, and were corrected | Decision log, "Stage 7: the thesis is checked, and Chapter 2 is shorter" |
| 7.8b Chapters 1 to 5 read for contradictions with the results | **Done**, 26 December 2026. About 30 passages corrected; six things that the protocol or Chapter 4 announces were missing in Chapter 6 and were added | The same entry; [Chapter 6](../thesis/06-results.md), §6.12.1 |
| 7.8c Chapter 2 condensed | **Done**, 26 December 2026: from about 260,000 to about 100,000 words. The long version stays under the tag `chapter2-long` | [Chapter 2](../thesis/02-literature-review/README.md); the same entry |
| 7.8d Every claim checked against its evidence, false and unproven ones removed, in the thesis, the preprint and all public documents | **Done**, 26 December 2026, on the owner's instruction | [`evidence.md`](evidence.md); [`results/check_claims.py`](../results/check_claims.py); decision log, "Stage 7: false claims found and removed" |
| 7.8e Preprint, version 2 | **Done**, 26 December 2026; not submitted anywhere | [`preprint/`](../preprint/README.md), tag `preprint-v2` |
| 7.8f Form and venue of the paper | Proposed to the owner on 26 December 2026, then put off by the owner; the owner decides | – |
| 7.9 The paper | **First draft**, 26 December 2026: [`paper/main.pdf`](../paper/main.pdf), written for review by a supervisor at the owner's request, without a venue. Not submitted; not complete until 7.8f is decided and the comments are worked in. Before it is submitted, the literature search is repeated (L6), and the numbers quoted from two works are checked at the full texts (L36). With the paper, Stage 7 is complete (protocol §10) | [`paper/`](../paper/README.md); decision log, "A condensed paper for a supervisor" |

## Earlier work (archived)

Between October and December 2026, the project ran under an earlier design, with its own code, experiments and governance. On 19 December 2026 the owner decided to archive all of it and not to use its results (decision log, 19 December 2026). It is preserved, unchanged, on the `archive` branch, with every old branch tip and tag kept as an `archive/…` tag. No code, run or number of it enters the results of this study. It did shape the design; thesis [§4.13.3](../thesis/04-proposed-solution.md) discloses how.
