# What may be claimed, and on what evidence

This page binds every text that leaves this repository: the paper, the preprint, the thesis, the README. Part 1 says which kind of evidence each kind of sentence needs. Part 2 lists every claim the paper may make, with its proof, the words that are allowed and the objection it has to survive. A sentence that has no row in Part 2 and is not covered by Part 1 does not go into the paper.

## 1. The rule: kind of claim, evidence, words

| Kind | What the sentence says | Evidence it needs | Words allowed | Words not allowed |
|---|---|---|---|---|
| **D** Definition or calculation | Something follows from the definitions | The derivation is printed, or is one line of arithmetic | "follows", "is", "by calculation" | "we found", "the experiments show" |
| **C** Count or measurement of data, code or runs | A number that anybody can count again | The file, and the program or command that counts it | The number, in the past tense, with what was counted | A round word instead of the number ("most", "nearly all") without the number beside it |
| **T** Planned test | An outcome of one of the seven hypotheses in one scenario | `results.json`, with estimate, interval, adjusted p, and whether it holds over all six scenarios | "was shown", "was not shown", "was equivalent within ±0.03" with the interval | "no effect", "equal", "the same"; a result without its scenario |
| **E** Planned estimate without a test | A secondary outcome the protocol names | `results.json`, with interval and number of seeds | "was estimated at", "the interval excludes zero" | "was shown", "significant", "established" |
| **X** Exploratory | Anything calculated or noticed after the results were seen | `exploratory.json` or a named script, and its entry in the decision log | "exploratory", "fits", "a likely reason" | "explains", "because"; a place in a headline, or before a planned result |
| **K** Cause | A made B happen | B was compared with only A changed. Here, that holds for the rule layer, the maintenance policy, the operator groups and the planned factors, and for nothing else | "changed", "cost", "won back", for these only | "causes", "because of" for the threshold, the kind of attack, the detector's failure |
| **L** Literature | What another work did or found | The source was opened, and the passage is recorded with how far the work was read | "X et al. report …", with their setting | A general law from one work; "it is well known" |
| **A** Absence | Nobody has done this | The searches, their dates, what could not be searched or read | "we found no …", "to our knowledge" with the searches | "there is no", "the first", "never been", "novel" |
| **P** Process | What was done, when, in which order, and what was known then | A commit whose arrival GitHub recorded, a file hash, a record of the runs. Where the only evidence is our word, the sentence says so | "was committed on … before …"; "we state that nobody opened …" | "preregistered" (no registry was used); "before any outcome was seen" without "of this study" |
| **V** Verification | Something was checked | What was compared with what, by whom or by which program, and with which result | "checked by a second program written by the same assistant"; "no difference was found" | "verified" or "independent" without who and how; "proven", "error-free" |
| **G** General or practical statement | It holds beyond these streams, or somebody should do something | Its own planned support (protocol §8.4). Otherwise it is marked as a suggestion | "in these streams", "suggests" | "in practice", "in general", "detectors should" |

Four rules hold for all kinds:

1. **A number stands with its scope:** which scenario, how many seeds or streams, before or after the change.
2. **What counts against a claim stands beside it,** not in another section.
3. **Proportions such as "most of the cost" need the two numbers** in the same place.
4. **If the evidence for a sentence cannot be named in one line, the sentence goes.**

---

## 2. The register: every claim the paper may make

### 2.1 Results (kinds T, E and X)

What goes with every row, and has to be said once in every text that uses one:

- Labels are assumed complete and correct, and released after a fixed delay of 5,000 rows.
- Within a scenario, the chance of at least one false claim is at most 0.05 per family of tests and 0.10 over both; with the direction labels it is 0.06, 0.075 and 0.135. Over the six confirmatory scenarios it could reach 0.81. These are upper bounds. They hold if each test keeps its level.
- "Holds over all six" means: also after a Holm adjustment over the 30 tests on detection of the six scenarios.
- Results of the synthesis are not adjusted.
- Unless a row says otherwise: 40 seeds, 95% interval, difference in MCC after the change. The interval covers the chance of training, not the choice of the traffic. SC1 to SC4 are one stream each.

The table is written by [`results/check_claims.py`](../results/check_claims.py) from the published result files. `python results/check_claims.py` compares it with them, and needs nothing but Python.

<!-- claims: start (written by results/check_claims.py) -->
| ID | Kind | The claim, in the words allowed | What has to stand beside it | Where |
|---|---|---|---|---|
| R1 | T | A cost of leaving the rules as they were was shown in two of six confirmatory scenarios. The lead of the detector alone over the hybrid with frozen rules grew after the change by 0.024 [0.013, 0.034] MCC in SC2, and by 0.062 [0.045, 0.079] in SC4. Both hold after adjustment over all six scenarios. | One constructed stream each; the interval covers the chance of training only. The mean of SC4 describes no typical run: the cost is above 0.1 in 22 of 40 seeds, and below 0.01 in 14. On corrected data the cost is 0.035 [0.029, 0.041] and 0.020 [0.006, 0.034]. In SC4 it then rests on 5 of 40 seeds: the trimmed mean is 0.002 [−0.004, 0.008], and for the gain of maintenance the sign-flip test gives p = 0.06. | H1; Tables 6.27, 6.57; Figure 6.13 |
| R2 | T | In the other four confirmatory scenarios no cost was shown (estimates: SC3 +0.0005, SC5 −0.0029, SC6 −0.00003, SC7 −0.00004). | No interval of these four reaches above 0.0012. This holds for these streams and not for others: with other new attacks, SC7 did show a cost (R15). | H1; Table 6.27 |
| R3 | T | In these two scenarios, signal-timed maintenance detected better than frozen rules: by 0.016 [0.007, 0.024] MCC in SC2 and 0.059 [0.042, 0.076] in SC4. Both hold over all six scenarios. | Whole region after the change. In SC5 and SC7 no gain was shown; in SC3 and SC6 the signal led to no maintenance in more than half of the seeds, so the question could not be tested. | HR; Table 6.27 |
| R4 | T | Maintenance did not remove the whole deficit. After the change, the detector alone was ahead of frozen rules by 0.026 MCC in SC2 and 0.063 in SC4, and ahead of maintained rules by 0.010 [0.007, 0.013] and 0.004 [0.003, 0.006]. Of the deficit, 61% and 94% were won back. | The two shares are ratios of means, without an interval. In SC2 the word is "about two thirds of the cost", not "most". They hold for the chosen threshold and equal weights (R12, R14). | H5, N − F; Tables 6.27, 6.37 |
| R5 | T | In SC5, a sample of recorded traffic in its original time order, the maintained hybrid was ahead of the detector alone by 0.005 [0.003, 0.008] MCC. Eight further samples of the same recording did not confirm it (0.001 [−0.001, 0.003]). | The two halves are never separated. Frozen rules were ahead as well (0.004 [0.002, 0.007]), so this is no gain of maintenance. It goes back mostly to one wave of attacks (exploratory, X3). | H5; Table 6.58 |
| R6 | T | Signal-timed and scheduled maintenance were equivalent in detection within the planned margin of ±0.03 MCC in all five scenarios in which this could be tested (SC1, exploratory, among them). The measured differences are far smaller than the margin: SC2 +0.0019, SC4 +0.0003, and no 98% interval reaches 0.004. | The margin alone is a weak statement, because it is larger than the whole cost in SC2; so the intervals are always given. The statement concerns the mean over seeds; up to 7.2% of seeds could behave differently without one having been seen. It says something only where maintenance gained something (SC2, SC4, and SC1). The schedule used 4 steps and the signal 2. The interval of SC2 leaves room for a small advantage of the signal. | H3; Tables 6.14 to 6.26, 6.34 |
| R7 | T | In correct rule coverage, the signal was better than the schedule in SC4, by 0.063 [0.043, 0.082]. | This label lies outside the adjustment over the scenarios. On corrected data the difference is 0.024 [0.002, 0.047] and counts as equivalent. | H3m; Tables 6.27, 6.57 |
| R8 | T | Which operation contributed more differs between the two scenarios: adding rules in SC2 (by 0.0058 [0.0019, 0.0098] MCC), withdrawing them in SC4 (by 0.0154 [0.0109, 0.0198]). | Only the result of SC4 holds over all six scenarios. On corrected data its lead is 0.0001. | H2; Tables 6.27, 6.57 |
| R9 | T | Over all scenarios together, no direction was established: neither a cost (H1 +0.013 [−0.013, 0.039]), nor a gain of maintenance (+0.018 [−0.025, 0.062]), nor an advantage or a disadvantage of maintained rules (−0.002 [−0.007, 0.003]). Only the equivalence of signal and schedule in detection meets its rule. | Not adjusted. The equivalence is dominated by SC7, whose spread is tiny; without the second dataset it holds too. This is not evidence of no effect. | Synthesis; Tables 6.28 to 6.30 |
| R10 | E | The repair lowered rule coverage: by 4.6 percentage points on average in SC2 and by 14.9 in SC4. | In SC4 this was a dip that closed again, in SC2 it lasted to the end of the stream (Figure 6.17). Coverage is a property of the system; no person was asked. | M-drift − F; Table 6.45, Figure 6.17 |
| R11 | E | Maintained rules had a say on 82% to 98.5% of the rows after the change, and changed at most 0.24% of the decisions. | At equal weights for detector and rules. Means over the seeds, per scenario. | Tables 6.13 to 6.25, 6.47 |
| R12 | E | Judged by PR-AUC, which uses no threshold, the hybrid's deficit against the detector grew after the change in every scenario (by 0.0001 to 0.0077). Maintenance improved it in none, and made it slightly worse in SC2 (−0.0019 [−0.0023, −0.0016]) and SC5 (−0.0005 [−0.0008, −0.0002]). | It is not called a cost of staleness: it grew also in SC3, SC6 and SC7, where no frozen rule was ever found invalid. It limits R3: the gain lies in the decisions, not in the order of suspicion. It is always reported with them. | Table 6.36 |
| R13 | E | In SC4, an adaptive random forest with default settings detected better than the maintained hybrid, by 0.017 [0.015, 0.019] MCC, and better than the detector alone, by 0.014 [0.011, 0.016]. | Ten seeds. In no other scenario was it shown to be better than the maintained hybrid. | Table 6.61 |
| R14 | E | With a weight of 0.9 for the detector instead of 0.5, the estimated cost of stale rules falls to 0.0002 [−0.0000, 0.0003] MCC in SC2 and 0.0005 [−0.0003, 0.0012] in SC4. | "No cost could be told from zero", not "no cost". The rules then change next to no decision, while their coverage stays at 97%. | Table 6.50, Figure 7.4 |
| R15 | E | The cost depends on the attack. With 3 other new attacks, SC4 gives 0.060 to 0.075 MCC. With 6 others, SC7 gives −0.004 to 0.113, while with its planned attack no cost was shown. | Ten seeds each; these versions share all other rows with their scenario. | Table 6.59 |
| R16 | E | The cost is not an effect of rows that repeat training rows. On the others alone, it is estimated larger: 0.042 [0.023, 0.061] in SC2 and 0.114 [0.083, 0.146] in SC4. | "Equal" leaves out the features that measure time. Each class is weighted to its share among all rows. | Table 6.60 |
| R17 | E | Maintaining single rules was not shown to detect better than building the whole layer anew (+0.001 [−0.003, 0.006] MCC, pooled over four scenarios). | Not adjusted. In SC5 it was better by 0.006, in SC2 worse by 0.0007. | Table 6.44 |
| R18 | E | A signal that watches only the inputs never led to maintenance in SC2 and SC4, the two scenarios in which maintenance gained something. | One such monitor, over all features together. In SC7, where also only attacks change, it did fire. | Table 6.42 |
| X1 | X | The cost fits one condition: that an old benign rule covers the changed rows. In SC4 the old rules called 99.7% of the new attack benign; in SC7, where the planned attack cost nothing, 0%. | Found by looking at the results. The condition is not sufficient: in SC7 the rules also called two other attacks benign, always; the hybrid still caught 95% of one and 14% of the other. | Table 6.64 |
| X2 | X | In SC4, the cost fits a second condition: that the detector cannot overrule the rule. In the 22 seeds with a decision threshold of 0.5 or more, frozen rules let the new attack pass (late in the stream 0.4% were caught, mean cost 0.109 MCC). In the 18 others, 97% were caught (mean cost 0.004). | The threshold was not assigned by chance, so no cause is shown. That a fully confident benign rule cannot be overruled there is a calculation (D6), and was known before (P3). The corrected data fit it too (0% in 4 seeds, 97% in 36). It does not fit SC3 and SC5, divides SC2 less sharply, and cannot be tested in SC6 and SC7. The largest cost of the study, with the botnet in SC7, arose where no rule had a veto. | Tables 6.65, 6.66 |
| X3 | X | The advantage of the hybrid in SC5 falls mostly into one wave of an attack that was in no training row. The old rules called all of it an attack in every seed; in 13 of 40 seeds the detector caught only 81% of the attacks in the first window. | One event on one stream. It does not show how often rules help in this way. | §6.19.3, Table 6.67 |
<!-- claims: end -->

### 2.2 What follows from the definitions (kind D)

These need no experiment and may never be sold as findings. *c* is the confidence of a rule, τ the decision threshold, λ the weight of the detector.

| ID | Claim | Proof | What must not be made of it |
|---|---|---|---|
| D1 | A rule that agrees with the detector does not change its decision | Thesis §3.5.8, Property 1 | "Covered rows are decided by rules" |
| D2 | A rule can help or harm only where it overturns a decision of the detector | Properties 2 and 3 | "The experiments show that only rules with the last word do harm" |
| D3 | A rule with a confidence of 0.5 or less never overrules the detector by itself. It can still cancel a rule of the other class, because rules in conflict abstain | Example: τ = λ = 0.5, detector 0.2, attack rule 0.95 alone: attack. With a benign rule of 0.5 beside it: benign | "Refreshing the confidence can do what withdrawing does"; "it changes no decision" |
| D4 | Rows on which two arms have the same resolved rules and the same score get the same decision. They add nothing to a difference in the number of right decisions | Property 5 | "Retained rules contribute zero": a new rule of the other class can cancel them. Nor "contribute nothing to the difference in MCC": the MCC is not a sum over rows |
| D5 | The Shapley values of the four groups add up to the whole gain | Property 4 | A ranking without its limits: reactivation needs a withdrawal first, and a rule that is learned again counts as added |
| D6 | With λ = 0.5, a benign rule has a veto if τ > 1/(2c), and an attack rule if τ ≤ 1 − 1/(2c). For c = 1 the line is at 0.5 | Thesis §7.2.2; one line of algebra from §4.3 | "Rules of one kind always have a veto": no rule in this study had c = 1, and close to 0.5 neither kind has one |
| D7 | Coverage counts the rows on which rules have a say, not those on which they change the decision | Definition, §4.11 | "97% of the decisions are made by rules"; "transparency" for anything but coverage |
| D8 | Withdrawing a rule cannot raise correct rule coverage, except by ending a conflict | Protocol §8.1 | A finding about withdrawal and transparency |
| D9 | Among 40 seeds, up to 7.2% of all seeds could behave differently without one having been seen | 1 − 0.05^(1/40) | – |

### 2.3 Data, runs and program (kinds C and V)

| ID | Claim | Proof | What has to be said with it |
|---|---|---|---|
| C1 | 46 streams were built from four datasets; 83,242,024 rows in 24 files were read | [`rulelayer/manifest.json`](../rulelayer/manifest.json) | The nine versions with another new attack share 198,000 of 200,000 rows with their base stream |
| C2 | Six of the seven streams are constructed. SC5 is sampled from a recording: 500 flows per hour, in time order | Protocol §§11.1 to 11.6 | All attacks were staged by the makers of the datasets. SC5 changes little |
| C3 | Many stream rows equal a training row in all features except the times: 41% to 93% in the constructed streams, 79% to 96% in SC5, by class | [`design-review.md`](design-review.md), Part 4 | R16 |
| C4 | CIC-IDS2017 has known errors in labels and features. SC1 to SC4 were run again on the corrected version | Thesis §§4.9.2, 6.15.1 | R1 with its values on corrected data |
| C5 | 1,010 runs were planned and made. None failed; one was cut off and repeated with the same seed | Decision log, 26 December 2026; one fingerprint over all sealed files. The records themselves (1.6 GB) are not public yet | "The records are available on request" until they are deposited |
| C6 | 21 arms; 280 main runs, 40 per scenario; 534 automatic tests; 5,942 lines of program and 4,124 of tests | `code-v1.0`; `pytest` | – |
| C7 | Computing times by phase: thesis Table 6.62 | `results.json` | Never quote `whole run / cpu_seconds`: this field counts all runs of one process together. The first graphics run includes three heat pauses. Times of the two detectors are not compared |
| V1 | The lifecycle operator was written twice and gave the same state, confidence and count of failures on random rule layers, under all 16 combinations of groups | `tests/test_lifecycle.py` | Both versions by the same assistant |
| V2 | Five of the 21 arms, and the outcomes of four, equal a second plain version on small made-up runs | `tests/test_arms.py`, `tests/test_outcomes.py` | The same |
| V3 | All 46 streams were rebuilt from the raw files by a second program. Every value, label and position was equal | `private/tools/rebuild_*.py` | Written by the same assistant; not public yet |
| V4 | The results were recomputed by a second program that imports nothing from the first: all statistics from the values per seed, all values per seed from the files of the runs, 52 runs from the raw traffic. No difference beyond the limits, which had been published before the opening | `private/tools/recompute_results.py`, fingerprint in the decision log in the commit `b17e92e` | The same |
| V5 | On 300 simulated studies without any effect, a direction was found in 17 (5.7%; 5% allowed) | `tests/test_analysis.py` | One simulated setting. Error rates in other settings: thesis Tables 5.21 to 5.23 |
| V6 | Twelve readings by fresh AI agents compared the program with the protocol, some of them only the latest corrections | Decision log, 25 December 2026 | They are the same kind of model as the author of the program |
| V7 | **No independent person has checked design, program, analysis or text** | – | Said in every text |

### 2.4 What was done when, and what was known then (kind P)

Times are UTC. "Public" is the time at which GitHub received the commit, from GitHub's own [activity record](https://github.com/Korj14/concept-drift-ids/activity?ref=main), which the author cannot change. "Laptop" is the clock of the author's computer, which proves nothing by itself.

| Step | Commit | Public | Known at that time |
|---|---|---|---|
| Results of the earlier project | branch `archive` | October 2026 | Five runs on one stream of the kind of SC1 (P3) |
| Fresh start with gap and draft protocol. The old history was moved to `archive` five minutes earlier, and `main` was overwritten | `aeeecee` | 19 December, 03:16:55 | The same |
| Rules for choosing SC5, before the candidates were assessed against them | `6660867` | 22 December, 15:10:25 | The author of the rules knew that an earlier assessment had chosen another dataset |
| Design 1.0, frozen | `84ea8dd` | 22 December, 15:58:33 | The same |
| Design 1.1, 1.2, 1.3 | `cfd0826`, `7bee4e5`, `9a9fe5e` | 22 December, 18:51:16; 23 December, 23:01:49 and 23:49:08 | No detector of this study trained |
| Design 1.4, the one that was used | `193e046` | 24 December, 22:09:02 | Program partly written; runs on made-up traffic only |
| Program frozen; tag `code-v1.0` | `0704a62`; `dc26615` | 25 December, 01:55:09; 03:41:54 | The same |
| Computing plan | `c72322b` | 25 December, 04:40:09 | The first run on real traffic ended at 04:40:44 (laptop) |
| Early check says *go* | `1386c06` | 25 December, 04:50:31 | One word |
| Main runs start | `c17a64c` | 25 December, 05:34:57 | The same |
| All 1,010 runs ended; verification passed | `57a8e74`; `db0ed71` | 26 December, 09:12:06; 09:14:09 | No outcome released |
| How results are checked and shown | `b17e92e` | 26 December, 10:54:19 | The program computed the results from 10:54:23 to 10:54:55 (laptop) |
| Fingerprints of the result files | `90c8182` | 26 December, 10:55:33 | To our knowledge nobody had read them |
| Results public | `f5b755b` | 26 December, 10:58:24 | Everything |
| First exploratory analyses | `930cd5f` | 26 December, 11:03:39 | Everything |

| ID | Claim | Proof | What must not be said |
|---|---|---|---|
| P1 | Design, analysis and wording rules were fixed in a public repository before any outcome *of this study* was seen | The table above; tags `design-v1.0` to `v1.4` | "Preregistered": no registry was used. "Before any outcome was seen", without "of this study" |
| P2 | The program was not changed after the freeze | One fingerprint in tag, runs and results; `git diff code-v1.0 -- rulelayer tests` is empty | – |
| P3 | An earlier project shaped the design: three expectations of the first drafts (frozen rules cost detection, withdrawing repairs most, a signal has no advantage over a schedule), of which the second was dropped on 19 December without a note of the change; the definition of H1, the seed rule, the look at the margin, the role of SC1, and several settings, among them equal weight. No code, run or number of it enters the results | Thesis §4.13.3; branch `archive` | "Nothing from it was used"; "no setting was tuned" without "on a stream of this study"; "conventional values" |
| P4 | Nobody read an outcome before the opening | **Our word only.** The files were compressed and fingerprinted, not encrypted | "Blinded", "sealed" without this sentence |
| P5 | Later analyses are marked as exploratory, and all that we made and know of are listed | Decision log, 26 December 2026 | "Complete list" without "that we know of" |
| P6 | Design, program, analysis, text and their reviews were made with an AI assistant (Claude, Anthropic) under the author's direction. Many decisions were taken by the assistant on the author's delegation | Decision log, line "Decided by" | "AI was used for language editing" or any narrower wording |

### 2.5 Literature and gap (kinds L and A)

| ID | Claim | Proof | What must not be said |
|---|---|---|---|
| L1 | In the literature that we searched, we found no controlled comparison of rule maintenance beside an adapting detector for flow records | [`research-gap.md`](research-gap.md) §2; search rounds in thesis §2.1; matrix in Table 2.119 | "There is none", "it is unknown", "the first", "novel" |
| L2 | The search has known limits: Scopus was not available; Google Scholar was read on first pages only; Web of Science and CNKI were asked a few questions each; many of the 761 entries were read only as abstracts; HOIDS, a relevant paper, is unread | Thesis §§2.1 and [`references.md`](../thesis/references.md) | "Systematic review"; "exhaustive" |
| L3 | Every building block has prior work: fading and withdrawing rules, validated and versioned rules, updates at drift signals, fused decisions, repeated tests of rules, trigger against schedule for models | Thesis Table 1.12, §3.2 (K1 to K10) | Any of them as a contribution |
| L4 | For the retraining of models, neither trigger nor schedule is better throughout. By our reading of 23 studies: about the same quality with fewer updates in six; schedule or no update at least as good in six; trigger better in three; mixed in five; a learned controller best in three | Thesis §2.9, Table 2.78 | "The literature favours schedules". Studies were counted, not weighed, and one of the three is known only from a search snippet |
| L5 | Rules of one managed security provider mostly never raised an alert (Vermeer et al., 2022). Other works on ageing rules are simulations or studies of public repositories | Thesis §2.8 | "Documented in production" for all of them |
| L6 | Frozen hand-written rules helped an adaptive spam filter: 1.24% error against 1.74% (Cormack and Lynam, 2007) | Thesis §2.10.3.1 | Without its setting: one person's mail, immediate labels |
| L7 | A static hybrid gains from rules when labels are few, and loses with some ways of combining (DeepWeave, 2026) | Thesis §2.7 | Only one of the two halves |
| L8 | Every work cited in the paper exists: each record was compared with Crossref, arXiv or the publisher on 26 December 2026. The sentences that carry an argument were compared with the source again, except those on Qi et al. (2026) and MARTO, whose full texts could not be opened that day and rest on our reading notes | Decision log, 26 December 2026 | "All sources were read in full" |

### 2.6 Sentences that were wrong or too strong, and what is true

Found on 26 December 2026, when every claim was attacked before the paper was written. The left column must not come back.

| No longer said | Why | What is true |
|---|---|---|
| "Nothing from the earlier project was used, neither as a pilot nor as a planning value" | False. The public drafts 0.1 to 0.6 used it as a pilot | P3 |
| "All settings are conventional values; none was tuned" | False. Equal weight had been selected in the earlier project, on development data of CIC-IDS2017 | No setting was tuned on a stream of this study |
| "Taking a rule away removes no capability" | False. In SC5, old rules caught attacks that 13 of 40 detectors partly missed | Its rows go back to the detector |
| "A detector that does not adapt cannot show the cost" | False. Others have shown it with a fixed classifier | Adaptation is one way in which a cost can arise |
| "Retained rules contribute exactly zero" | False if a rule of the other class comes or goes, and for the MCC | D4 |
| "A refreshed rule at confidence 0.5 changes no decision" | False beside a rule of the other class | D3 |
| "Stale rules cost detection only under certain conditions" | The conditions were found afterwards | R1, X1, X2 |
| "A stale rule does harm where it has the last word" as the main conclusion | Half definition, half exploratory | D2, X2 |
| "Maintenance won back most of the cost" | True for SC4 only | R3: 0.016 of 0.024, and 0.059 of 0.062 |
| "In SC2 and SC4 the main results stand on corrected data" | In SC4 they rest on 5 of 40 seeds | R1 |
| "No difference that matters between signal and schedule"; "a schedule is good enough" | The margin is wider than the whole cost in SC2 | R6, with the intervals |
| "A small cost of stale rules in every scenario" (PR-AUC) | It also appears where no rule was found invalid | R12 |
| "Budget-matched schedule" without more | Only the upper limit was equal | The schedule made four steps, the signal two |
| "Natural stream" without more | A sample of a recording with staged attacks | C2 |
| "Pre-registered" | No registry | P1 |
| "Verified", "independent recomputation" without more | Same assistant, second program | V1 to V7 |

### 2.7 The questions a reviewer will ask

| Question | Answer | Where |
|---|---|---|
| Is the effect not simply built into the streams? | The change is built in; the cost is not. In four of six scenarios with a change, none was shown. But the size depends on the construction, and nothing is said about how often this happens | R1, R2, C2 |
| Two streams of one flawed dataset? | Yes. SC2 and SC4 are the only confirmatory costs, one stream each. On corrected data SC2 stands, and SC4 rests on 5 of 40 seeds. With other attacks on a second dataset, the estimates go from −0.004 to 0.113 | R1, R15 |
| Is the equivalence of signal and schedule empty? | By the margin alone, nearly. By the intervals, no: the mean differences are at most 0.004 where maintenance gained 0.016 and 0.059. It compares two policies with the same upper limit, not timing at equal effort | R6 |
| Is the explanation not a tautology? | Half of it is: a rule can harm only where it overturns a right decision. That the threshold divided the seeds of SC4 is an observation made afterwards. It is offered as a hypothesis | D2, X2 |
| Were margin, settings and expectations chosen with knowledge of results? | Of an earlier project, yes, and it is disclosed. Of this study, no | P3 |
| Why does H2 have no expected direction, when the first drafts had one? | The earlier project had seen withdrawing in front, and the drafts expected the same. The literature leans the other way, and the expectation was dropped before this study had a program. The test was two-sided before and after. SC4 agrees with the old expectation, SC2 does not | P3, R8 |
| Why should the reader believe the sealed results were not looked at? | The reader need not. The design, the program and the statistics are frozen and public, so looking could have changed nothing that is in them | P2, P4 |
| Who checked it? | No independent person. Everything needed to do so is public, except what §2.3 marks as not public yet | V7 |
| Why not simply leave the rules out? | For detection alone, this study gives no reason to keep them | R4, R5 |
| Is the detector too weak, or the comparison unfair? | An untuned adaptive random forest was better in SC4, by 0.017, and was not shown to be better elsewhere | R13 |
| Do people understand the system better with rules? | Not asked. Transparency means rule coverage here, and coverage does not show influence | D7, R11 |
