# Design checks: reviews by Claude agents, and datasets screened

**Updated:** 25 December 2026. **Concerns:** [`study-protocol.md`](study-protocol.md), from its drafts to version 1.4.

**No independent person has reviewed the design, and none will be asked to.** The owner decided on 23 December 2026 that the study does without an outside review (decision log). The positions in the protocol's §14 on questions 12–16 and 37–42 are therefore final. The reviews below were done by Claude agents. They found real errors, but they come from the same kind of system that wrote the design and may share its blind spots. The thesis states this as a limitation.

## Part 1. Reviews by Claude agents

Drafts v0.1–v0.3 had two review passes, with 21 and 11 findings (protocol §15). Later rounds:

### Round on v0.8 (22 December 2026)

Two agents, one on the mechanism and one on the statistics. Both concluded *not ready to freeze*. Main findings, all corrected in v0.9:

| Finding | Correction | Protocol |
|---|---|---|
| After a sudden change, M-drift acts once, on evidence that is 89–94% out of date | One follow-up update | §5.2 |
| Cancelling a transaction at a neural update penalises the schedule more than the trigger | Transactions are not cancelled | §5.4 |
| A sound rule can be withdrawn for thin evidence | Third verdict, `undecided` | §5.4 |
| A replaced rule can return in the same step | Only rules already out at the opening may return | §5.6 |
| The order of events at one row is ambiguous | One stated order | §5.4 |
| "Same rule" and "accept-all" are not defined for every case | Defined | §5.6, §6 |
| ADWIN's version, direction and reset are unspecified | Specified; the version is pinned in Stage 3 | §5.2 |
| A test returns a result even if no maintenance took place | "Not evaluable" and "degenerate" | §8.2 |
| Equivalence can rest on a few seeds: up to 16% false equivalence at a nominal 1% | "Seed-dependent" label; mixtures added to the Stage 3 simulation | §8.2, §8.5 |
| Claim-map patterns contradict each other, and a failed synthesis could read as "no effect" | Order of reading fixed | §8.7 |
| Claims beyond CIC-IDS2017 need only the same sign in SC5 | SC5's own test must support them | §8.4 |
| The RQ5 moderator uses MCC on rows of almost one class | Net corrected decisions | §8.1 |
| P1 without fidelity has no frozen arm to compare with | Arm F° added | §6 |

The agents also recomputed the power figures, the equivalence simulation (200,000 repetitions), the gate minimums and the supply counts, and these were confirmed.

### Round on v0.9 (22 December 2026)

A new agent, who had not seen the earlier findings. It concluded *not ready to freeze*, with 2 blocking and 13 other findings, plus minor ones. All were corrected:

| Finding | Correction | Protocol |
|---|---|---|
| **Blocking:** the claim map forbade headlines that the synthesis rule allows | The synthesis sets the pattern, not the scenario letters | §8.7 |
| **Blocking:** a relearned rule was dropped if an old copy existed, so a failed rule could stay active | Candidates are no longer compared with rules that are out | §5.6 |
| Familywise error understated: 0.135, not 0.10; 0.54 over four scenarios, not 0.40 | Correct bounds stated | §8.2 |
| Holm undefined for hypotheses that are not evaluable; no rule if only some are evaluable | Defined | §8.2, §8.7 |
| Failure streak and order within two steps undefined | Defined | §5.6 |
| A false statement about the confidence of benign rules | Corrected | §5.6 |
| "Deployed decisions" could mean the hybrid's | Neural-only decisions, stated | §5.4 |
| Three undefined cases for neural updates | Defined | §5.2 |
| Churn, compatibility and consistency not computable as written | Formulas and row sets given | §7 |
| The compute-reduction order broke design requirement D2 | New order | §10 |
| The SC5 sample could not be reproduced from the text | Exact recipe given | §11.5 |
| B2's learning rate missing | Given | §6 |

It recounted about 30 SC5 figures from the raw file, and all reproduced. It worked through the clocks of every arm at every latency and horizon, and found no error. *Not done:* the equivalence simulation and the SC1–SC4 row counts were not repeated, and the published facts about the other datasets were not checked.

### Round on the corrections (22 December 2026)

A fourth agent checked v0.9 with the corrections above. It concluded *not ready to freeze*, with 2 blocking, 5 other and 6 minor findings, and 6 mismatches in the thesis chapter. All were corrected in version 1.0:

| Finding | Correction | Protocol |
|---|---|---|
| **Blocking:** the "seed-dependent" label missed every false equivalence it was made for, and marked nearly all sound ones | New rule, tested by simulation; its limits stated | §8.2, §8.5 |
| **Blocking:** the text still required the human review that the owner had postponed | Text matches the decision | Header, §10, §11.4 |
| "Degenerate" and "not evaluable" could both apply, with opposite results | Precedence set | §8.2 |
| Interval undefined for hypotheses that Holm does not reach | Defined | §8.2 |
| H5 judged by the frozen rules, although it concerns the maintained ones | Reworded | §8.2 |
| SC1–SC4 could not be rebuilt exactly from the text | Exact strings and orders | §11.1 |
| Lowering the maximum number of seeds would have disabled the "underpowered" label | n_max defined | §8.5, §10 |

It recounted the SC1–SC4 supply figures from all eight files and rebuilt the SC5 sample from the text alone; everything matched. *Not checked:* the published facts about the other datasets, and the distances between distributions in §11.2. The corrections of this last round were not reviewed again.

### Versions 1.2 and 1.3 (24 December 2026)

A fifth agent, which had not seen the drafting, attacked the two amendments of 24 December before version 1.3 was frozen. It is not an independent review. It reported 8 serious, 3 medium and 4 minor findings. All were accepted.

| Finding | Correction | Protocol |
|---|---|---|
| A calm scenario could license a wide claim that trigger and schedule are equal, because nothing happened in it | Equivalence without a gain from maintenance is called trivial and supports no wider claim | §8.4 |
| With 10 seeds, the early check would hardly ever say no-go (5% of cases at an SD of 0.04, with no true effect) | 40 seeds (98%). Simulation repeated, same figures | §10.1 |
| After a no-go, anything could have been changed with the values in view | Only scenarios may change, and those count as exploratory | §10.1 |
| No rule for crashed runs of the check; sealing had a gap; the compute plan could follow the verdict | Rules added; plan first, then check | §9, §10, §10.1 |
| The overlap between the check and SC2 and SC4 was not fully stated; its streams had no names for the hash recipe | Corrected | §10.1, §11.1 |
| The rebuild arm broke the rule that every published effect belongs to a group | One stated exception | §3 |
| The rebuild arm had a significance claim without safeguards | Direction only for the synthesis, under the consistency conditions | §8.7 |
| A result carried by SC6 and SC7 could have been credited to CIC-IDS2017 alone | Exact naming of the data | §8.7 |
| Counts of withdrawals and churn were not comparable for the rebuild arm; no wording for the forest | Defined | §7, §8.7 |

It checked the counts of leftover rows, the seed blocks, the clocks of the rebuild arm and the error bounds, and found them right. The corrections were not reviewed again.

### Version 1.4 (24 and 25 December 2026)

Eight agents who had not seen the drafting attacked version 1.4: one its text, then seven, one after the other, its code. It is not an independent review. None found a place where version 1.4 makes a claim easier. All findings were accepted, with one difference noted below.

**The text:** 4 serious, 9 medium and 6 minor findings.

| Finding | Correction | Protocol |
|---|---|---|
| A result that the further streams do not confirm was called one that "holds for the one stream only". That is itself a claim, and often a false one | "Was shown on the one stream; the further streams did not confirm it", with their interval. A reversed sign is stated, also beside the headline | §8.4 |
| Further streams in which nothing happened could confirm an equivalence, or a result on maintained rules | They confirm only if maintenance gained something there, or took place there | §8.4 |
| "At most 0.05 in the whole study" left out its conditions | It covers 42 named tests, and holds only if each test keeps its own level | §8.2 |
| The governing document names the seed as the only unit | Amendment 10 to the research gap | §8.1 |
| The list of what may not be cut for lack of computing time did not name the new runs | Named | §10 |
| Two counts in §11.2 dated from before the payload rule | Corrected: Bot 920, PortScan 733 | §11.2 |
| Names for seeds and pools could not be found in the text | Stated | §5.2, §11.1, §11.8 |
| The samples of SC5 show other flows, not other traffic | The wording of every claim says so | §8.4, §8.7 |
| Facts on the eight days were missing: attacks from the same day, a slightly larger change, few sources of attack rows | Stated; the audit of labels extended to all ten days | §11.7 |
| The table of chances was for one scenario, but the claim needs two | The chance for both is given. At a spread between streams of 0.04, a wide claim of equivalence is all but out of reach | §11.7 |
| An earlier promise, "no other design will be tried on this dataset", was not mentioned | Named, with the reason for the departure | §15 |
| A study of five deep-learning tasks was cited as a general law | Cited for what it shows | §11.7 |
| Corrected and original data were compared with unequal numbers of seeds | Compared with equal numbers | §11.5 |
| The primary synthesis does not know the variation between streams | A sensitivity synthesis that does | §8.4 |
| Many rows equal a training row, and no analysis asked what that means | All estimands also on the other rows | §8.3 |

**The code, first reading:** 12 faults, and 5 tests that would have passed with wrong code. The gravest: if one arm had failed in every seed of a scenario, the analysis would have stopped after the results had been opened, and a repair would have made them unreadable, because the program must be the one that made the runs. This fault was older than version 1.4. Two tests now let each kind of failure happen, one by one and in random mixtures, and demand a complete report. The others concerned what the report says: a repeated synthesis that named the wrong scenarios or overlooked a changed attribution, lost runs that were not reported, an interval that decides but was not shown, and estimates without their counterpart.

**The code, second reading, after these corrections:** one grave fault, seven misleading sentences, one contradiction in the protocol's text and two small points. All were accepted.
- *The grave fault:* if F, M-drift or M-per had failed in a single run, the verification would have refused all results for good. The program expected the values of that arm at other rule weights, which cannot exist. The tests had missed it, because they went around the verification. Now every failure they plant must pass the real verification.
- *Two more dead ends,* found while looking for others of this kind: an update of Windows in the course of the runs, and any correction of the program after the freeze. The first is now reported and is no fault. For the second the protocol had no rule; it has one now (§9).
- *The sentences:* further streams could "confirm" a gain over frozen rules although they had hardly any initial rules (§8.4); "no measurable gain" was said where one stream gives no interval; failed runs were called a matter of the number of seeds; a synthesis that could not be made was reported as a rule that was missed; streams without maintenance were said to stand against a claim on the maintained hybrid; scenarios without a synthesis were given a wrong reason or no name.
- *A comparison that was not fair:* on the rows unlike any training row, MCC was compared at another share of attacks. Each class is now weighted to its share among all rows (§8.3).

**The code, third reading, after version 1.4 had been fixed and before the freeze of the code:** no wrong number; three ways in which results could have been lost or blocked, five gaps in what the verification notices, seven misleading or missing sentences. All were accepted. How each was settled stands in the [decision log](decision-log.md), entry "Stage 3: what an eighth reading of the code settled". The two that matter most:
- *"Confirmed" said too much.* A claim that withdrawal has the largest share could read "confirmed on further streams", although those streams are asked only for the recovery and for the order of withdrawal and addition. The sentence now says so, and the shares on the further streams stand beside it.
- *An amendment after a no-go of the early check,* which §10.1 allows, would have made the verification refuse everything that came after it.

**The code, fourth reading, of the corrections only:** four of its eight points could have cost runs or blocked the results; all lay in what the third reading had led to, or beside it. All were accepted; decision log, entry "Stage 3: what the ninth to eleventh readings of the code settled". The most important: if the part that makes the runs had been corrected after the early check, the program would have noticed only at the very end that the check has to be repeated.

**The code, fifth reading, of the corrections of the fourth:** one dead end (a verdict corrected before the owner has decided could not be continued by any route), three places where the program misled or let something through, five small points. All were accepted; same entry. **A sixth reading** found nothing that could falsify a result, one unlikely dead end (a file of the early check that is damaged after the verdict) and six small points; all accepted. **A seventh reading** found nothing that could block or falsify a result, and five small points: three corrected, two left with a reason (entry "The code is frozen; Stage 3 is complete"). After it the code was frozen.

*The one difference.* The first agent proposed an interval for the spread between streams. The protocol gives instead the range that estimates from eight streams have for a known true value, because no simple interval is reliable after the seeds' share has been subtracted.

They recounted the supply figures, the table of chances, the numbers of tests and seeds and the rows of the built streams, and found them right.

## Part 2. Datasets screened for SC5

The main candidates are judged in the protocol, §11.4. The others were screened on 22 December 2026 from their published descriptions, not from their files. The table gives the deciding fact; other criteria were not always checked. Facts marked † are secondhand, mostly from the survey by Goldschmidt and Chudá (arXiv 2502.06688).

| Dataset | Criterion not met | Deciding fact |
|---|---|---|
| MAWILab | 4, 5 | 15 minutes per day; anomalies from combined detectors, not a label per flow † |
| CTU-13 | 5 | 13 separate scenarios, under 6 days in total † |
| CIDDS-001 | 3, 6 | Attacks only in the first two of four weeks; fewer than 10 usable fields |
| CIDDS-002 | 3 | The same fields; port scans only † |
| HIKARI-2021 | 5 | Sessions of 3–5 hours, 39 hours in total |
| TON_IoT | 5 | 6.5 days, with gaps † |
| LANL 2017 | 4 | No attack labels |
| LANL Cyber1 | 4 | Labels are for log-in events, not flows |
| CESNET-TimeSeries24 | 4 | Aggregated series without attack labels † |
| CESNET NetTiSA | 2 | Repackaged from existing datasets † |
| CESNET-CC25 | 6 | About 0.08% attacks |
| BCCC-cPacket-Cloud-DDoS-2024 | 5 | Four days |
| BCCC versions of CIC-IDS2017 and 2018 | 2 | The same captures as CIC-IDS2017, or by the same makers |
| SIMARGL2021 and 2022 | 5 | About 5 days †; normal and attack traffic in separate files (2022) |
| UWF-ZeekData22 | 6 | Almost all attacks are of one kind; sources disagree on the time span † |
| WitFoo Precinct 6 | 3, 6 | Security events without byte or packet counts; 0.21% malicious |
| AIT NetFlow | 5 | 4–6 days per testbed |
| CTU-SME-11 | none shown | Exactly 7 days, 11 devices, deliberately infected; attack share per day not published. Too short for the design |
| UWF-ZeekData24 | none shown | Four weeks without published dates; scripted attacks on a cyber range; the choice of benign rows is not explained |

The last two were not ruled out by a criterion. Both are testbeds, so APPRAISE ranks above them on provenance.

**Searched again on 24 December 2026,** because the owner asked whether better or newer data exist. The question was the same: real traffic, a trustworthy label for each flow, and a change that is large and lasting.

| Dataset | Criterion not met | Deciding fact |
|---|---|---|
| MAWIFlow (Schraven, Windmann & Niggemann, ICISSP 2026) | 4, 5 | Real traffic of a backbone link over many years, the most promising find. But a flow counts as an anomaly because four automatic detectors of the MAWILab project flagged it. That is the output of detectors, not a label. It covers 15 minutes per day, and MAWILab stopped its labels in December 2024 because their quality had declined |
| CESNET-TimeSeries26 (Koumar et al. 2026, arXiv 2610.14799) | 3, 4 | Real traffic of a national network, 995 days. Volumes per address and time step, not flows; no attack labels; scans were removed beforehand |
| Seven months of NetFlow from an enterprise network (Tharayil et al. 2025, *Understanding Orphan Flows*) | 1, 4 | The paper states no release of the data. Its labels name the service behind an address, not attacks |
| OD-IDS2022 (Patel, Mehtre & Wankar 2023, doi:10.1007/s41870-023-01464-8) | not settled | The paper could not be opened. The abstract of a later analysis by the same group names severe class imbalance and repeated records. No sign of real traffic over a long time |

**Result.** No public dataset was found that joins all three. This is a limit of the field at this date, and the study says so. It takes more from the datasets it has instead (protocol 1.4, §§11.7–11.8).

**One more trap checked.** Hasan (arXiv 2612.39747, 23 December 2026) shows that the extraction tool NTLFlowLyzer writes absolute times into the columns for gaps between packets, so that a detector can learn the date. The files used here were made with other tools: CICFlowMeter, which according to that paper writes 0 there, and NetFlow. A look at the built streams agrees: none of their time features holds a value of the size of a date.

## Part 3. Do the datasets change enough? (23 December 2026)

A check of the data before coding. It compares feature distributions with the Kolmogorov–Smirnov (KS) distance: 0 means identical, 1 means no overlap. **No detector was trained, no rule was built and no arm was scored.** Labels were used to separate attack from benign traffic. "Separability" is the best single feature's AUROC between attack and benign traffic *before* the change: 0.5 is chance, 1 is perfect.

| Dataset | Separability | Change measured |
|---|---|---|
| CIC-IDS2017 (SC1–SC4) | 0.87 to 0.93 | Large. HTTPS against other benign traffic: median KS 0.53 (Monday), 0.56 (Tuesday). FTP-Patator against Hulk: 0.84. GoldenEye not answered against answered: 32 of 66 features differ by at least 0.3 |
| APPRAISE (SC5) | 0.994 (bytes in) | **Almost none.** Weekly benign traffic against training: mean KS 0.02 to 0.03, largest feature 0.08 to 0.12. The two halves of the training week differ by 0.03 and 0.22. Reconnaissance: mean 0.02 to 0.03 |
| LUFlow (seven days, June 2020 to February 2021) | 0.83 (port), 0.79 (entropy) | Moderate. Benign: mean KS 0.09 to 0.13 against a noise level of 0.01. Malicious: 0.09 to 0.15 |

**GoldenEye, two counts.** Protocol §11.2 says 33 of 58 features differ by at least 0.3; the table says 32 of 66. Both are right (recomputed on 24 December 2026). The protocol counts the features that vary within GoldenEye, including the second copy of `Fwd Header Length`. The table counts those that vary in the six files read for this check, without that copy.

**What this means for SC5.** The one new attack wave, DDoS, spans stream rows 90,264 to 97,487: about 7,200 rows. One maintenance transaction needs 15,000 rows at the primary latency. No rule built or validated on that wave can be published before it ends. The other new attack has 123 rows. SC5 can therefore show whether maintenance does *harm* in calm traffic, but it is unlikely to show that maintenance *helps*. The protocol already warned that its drift may be mild (§11.5); this measures it.

**LUFlow's weaknesses.** Between 65% and 75% of the benign flows in the sampled days go to one port (9200). The label still largely says which machine was contacted. Malicious flows are 29% to 44% of a day, and "outlier" flows 6% to 26%.

**CSE-CIC-IDS2018, not measured at this point.** The makers of GraphIDS (NeurIPS 2025) report on their code page that benign traffic in its NetFlow version changes lastingly from 28 February 2018, together with the attack scenarios and victim machines. They give no figures there. Its terms allow redistribution with citation. It is a testbed by the makers of CIC-IDS2017.

**A new criticism of CIC-IDS2017.** Pietikäinen (arXiv 2612.12931, 8 December 2026) finds packets larger than a network frame in nearly all DoS Hulk and DDoS rows of the *corrected* version, against 12.5% of benign rows: a trace of how traffic was recorded. In the original files used here, after cleaning, the share is 94% for Hulk and 64% for DDoS, against 3% to 11% in the benign pools, and 27% and 36% in HTTPS. A detector could partly learn this trace.

### The choice that followed (24 December 2026)

The rules were committed before each measurement (decision log, 23 and 24 December 2026). LUFlow (241 files) and the corrected CSE-CIC-IDS2018 (ten days, 63.2 million flows) were then measured in full. The noise is the distance between the two halves of training.

| Criterion for a second stream in natural order | LUFlow | CSE-CIC-IDS2018 |
|---|---|---|
| Lasting change: mean KS at least 0.10 and three times the noise, over 45,000 rows in a row | **No.** Only 30,000 rows, 17 December 2020 to 3 January 2021; then back to normal | Yes, from row 45,000 after the boundary: benign 0.10 to 0.13, 4.9 to 6.2 times the noise |
| No single feature with an AUROC of 0.99 or more | Yes (0.78) | **No** (0.9901) |
| At least 2,000 attack rows after the boundary | Yes (134,489) | **No** (1,427) |

**Neither was added in natural order.** APPRAISE stays, as the calm case. The study therefore has no natural stream with a large, lasting change, and says so.

**Two constructed scenarios were added instead,** SC6 and SC7, which repeat SC3 and SC4 on CSE-CIC-IDS2018 (protocol §11.6). Both passed a pass mark fixed beforehand.

**A weakness that the pass mark missed.** It judged ease by AUROC, which looks at order only. A second look counted how many rows share the three commonest values of one feature (samples of up to 20,000 rows per group).

| Attack family | Best feature | Attack rows | Benign rows, at most |
|---|---|---|---|
| 2018: DoS Hulk; LOIC-HTTP; SSH-BruteForce | Longest packet; bytes sent; bytes returned | 100% each | 0.0% |
| 2017: DoS Hulk | Initial window, forward | 91% | 0.9% |
| 2017: DDoS | Longest forward packet | 100% | 11% |
| 2017: GoldenEye | Initial window, backward | 97% | 4% |
| 2017: FTP-Patator | Longest packet | 99.5% | 0.0% |

The attacks in both datasets are scripted and nearly uniform. A detector will probably be close to perfect on families it was trained on. What the study measures is what happens when something new arrives.

## Part 4. Audit of the data before the freeze of the code (24 December 2026)

The owner asked for the most rigorous checks possible of integrity, reliability and validity before the work goes on. The audit read every row of every raw file and of all 13 built streams. **No detector was trained, no rule was built and nothing was scored.**

**Verdict: the data can be used as they are.** No stream was changed. The audit found one flaw that was not on record here before, and five limits that the thesis must state.

| Question | Check | Result |
|---|---|---|
| **Integrity.** Are the raw files complete and readable? | Every cell read as a number, every row counted, archive check sums tested | Yes. 83,242,024 rows in 24 files. No incomplete row; every feature cell is a number, "NaN" or "Infinity" |
| Are the original CIC-IDS2017 files what others use? | Rows per class | 2,830,743 rows. The counts of all 15 classes equal those of Ahmim et al. (2018, arXiv 1812.09059, Table II) |
| Are the built streams intact? | Hashes, missing values, labels, repeats | 13 of 13 equal the manifest. No missing value. No source row used twice. No constructed stream holds the same feature values under both labels |
| **Reliability.** Does the same recipe give the same streams? | Built a second time from the raw files | 13 of 13 identical |
| Does separately written code give the same streams? | Rebuilt without the builder's code, compared value by value | 13 of 13: every value, label, position and source line equal |
| **Validity.** Does the change start where it should, and only there? | Composition of every block of 2,000 rows | In all 12 constructed streams, all blocks before row 40,000 are alike, and the first that differs starts at row 40,000 |
| Does the traffic that should stay the same stay the same? | 120 comparisons of the same kind of traffic between parts of a stream | None significant (smallest corrected p 0.07). Largest KS distance 0.07 |
| Is the designed change large? | New traffic against the old of the same class | Median KS 0.29 to 1.00 |
| Is the order within a block random? | Positions of the attacks; runs of equal labels | Yes, in all 12 (p from 0.37 to 0.99; z from −0.9 to 1.2) |
| Are the labels believable? | Times, machines, targets and ports in the corrected files | Yes. All attack families used here come from the machines, hit the servers and lie in the hours that the makers' web pages give. One exception: the SSH attack of 2017 goes on for an hour longer than the page says |

**The flaw.** In seven of the eight original CIC-IDS2017 files, most columns hold values from 10 million up (10 seconds and more, for times) with three digits only: 16,400,000 instead of, say, 16,412,345. Monday's file holds them in full.
- *Where it matters:* only SC1 and EC1 mix Monday's traffic with traffic from other files. There, the way a number is written could in principle tell attack from benign.
- *How much:* rounding Monday's values in the same way would change about 10% of the rows, and no value by more than 0.004 training standard deviations. Telling rounded from full numbers would take many cuts per feature; a rule of this study has one or two.
- *Decision:* the data stay as published. Both kinds of benign traffic in SC1 come from Monday, so the flaw does not touch the designed change. The corrected files, on which SC1 is repeated, do not have it.

**Limits to state in the thesis**
1. **Much of the stream repeats what training showed.** No two rows of a constructed stream are equal. But without the features that measure time, 41% to 93% of the stream rows equal some training row; in SC5 it is 79% to 96% (each class and region counted by itself; both classes together 53% to 93%, and 83% to 86% in SC5). High scores on unchanged traffic are therefore partly recognition. The study compares arms on the same rows, so this does not favour an arm.
2. **A few impossible values remain.** The cleaning rules remove missing values and negative durations. Negative header lengths and negative gaps between packets stay, in at most 0.15% of the rows of a stream. They are errors of the tool that made the files.
3. **SC5 has few different rows.** Its 16 features are coarse: 87% of its rows equal another row. Only 189 of 575,500 rows occur under both labels, so at least 89 errors are unavoidable for any detector: 0.02%.
4. **Labels follow machines.** Each attack family comes from one or a few machines. In the corrected CIC-IDS2017 files, 4,128 flows are labelled benign although one end is the attack machine; most were sent by an attacked server. SC2 on the corrected data holds 1,573 of them, 0.9% of its benign rows; SC3 and SC4 hold 60 and 23, SC1 none. They may be attack traffic with a wrong label. The original files have no addresses, so the same check is impossible there. In APPRAISE no benign flow touches an attack machine.
5. **A few flows carry another day's date.** The 23 February file of 2018 holds 2,609 flows dated 21 or 22 February; SC7 has 65 of them among 180,000 benign rows. The builder goes by the file, not by the date, and all of it is ordinary benign traffic.

### The same audit with the 33 added streams (25 December 2026)

Version 1.4 added 33 streams. The audit was repeated over all 46, and the labels of all ten recorded days of CSE-CIC-IDS2018 were checked. Again no detector was trained and nothing was scored.

**Verdict: the added streams are as designed.** None was changed. One of them has a flaw that must be read with it.

| Question | Result for all 46 streams |
|---|---|
| Intact? | 46 of 46 equal the manifest. No missing value. No source row used twice within a stream |
| Same recipe, same streams? | The 22 streams from CIC-IDS2017 and APPRAISE were built a second time and are identical; the 24 from CSE-CIC-IDS2018: identical too |
| Separately written code? | 46 of 46: every value, label, position and source line equal |
| Both labels on the same values? | None in the 37 constructed streams. 189 rows in SC5, 392 to 1,555 in its samples; at least 73 to 91 errors are unavoidable in each |
| Change where it should be? | In all 37 constructed streams the first block that differs starts at row 40,000 |
| Unchanged traffic the same? | 289 different comparisons. Largest KS distance 0.07. Three have p < 0.05 after correction for the number of features (smallest 0.033); up to 14 would be no surprise, and none remains after correction for the number of comparisons |
| Designed change large? | Median KS 0.29 to 1.00. SC6 on other days 0.34 to 0.45 (SC6: 0.31); SC7 on other days 0.83 to 0.88 (SC7: 0.83); another new attack 0.49 to 1.00 |
| Order within a block random? | The places of the attacks: yes, in all 24 different orders (smallest p 0.07). The runs of equal labels: a little more uneven than usual, see below |
| Labels believable? | Yes. Machines, targets, ports and hours fit the makers' description on all ten days. On nine days no benign flow touches an attack machine; on 14 February 10 of 5.9 million do |

**The order of the rows.** An order is random if equal labels follow each other as often as chance has it. In 24 different orders, one stream (SC6-thu15) deviates by 3.0 standard deviations, and all together are more uneven than 98 of 100 sets of random orders would be (p = 0.016). A faulty shuffle could cause this, and so could chance. So the builder's shuffle was run under 4,000 names that the study does not use: its orders are ordinary in mean and spread, with 8 beyond 3 standard deviations where 11 are expected. **It is chance.** The deviation is also small: 240 runs in 36,020. The orders follow from the names of the streams, which were fixed first. None is drawn again. The first version of this check had used a rougher formula and had counted some orders several times; it was replaced (`tools/audit_order.py`).

**The flaw: a counter that ran over.** With DDoS-LOIC-UDP as the new attack of SC7, 960 of the 2,000 new attack rows have a *negative* total header length. These flows send so many packets that the field, which holds at most 32,767, ran over. The feature is meaningless in this family. In all other streams, at most 0.15% of the rows hold a negative value. The version stays, because the rule for choosing families was fixed before anyone looked; the protocol now says so (§11.8).

**Dates.** Seven of the nine other files of 2018 also hold flows dated the following day, at most 2,970 of more than five million rows. The builder goes by the file.

The full numbers are in the private repository (`data-audit/`), with the programs that made them (`tools/audit_*.py`, `tools/rebuild_*.py`).
