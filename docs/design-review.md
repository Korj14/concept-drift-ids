# Design review: pack for the independent reviewer, and record of earlier checks

**Updated:** 23 December 2026. **Reviews:** [`study-protocol.md`](study-protocol.md), version 1.1, against [`research-gap.md`](research-gap.md).

**No independent person has reviewed the design yet.** The owner postponed that review on 22 December 2026, and the design was frozen without it. The review is still useful before Stage 5, while no outcome exists. Everything in Part 2 was done by Claude agents. They found real errors, but they come from the same kind of system that wrote the design and may share its blind spots. They do not count as step 2.4 of [`status.md`](status.md).

## Part 1. For the independent reviewer

**Who.** Someone who did not help write the design, and who knows experimental statistics or machine learning for network security. A supervisor or a colleague is suitable.

**What to read.** The protocol, §§2–8 and 11. The research gap document, §§1–4, gives the questions the design must answer. The protocol's §14 lists every decision.

**What to do:**
1. *(Done by the owner on 23 December 2026: no contradiction. A second reading is welcome, not required.)* **Read the labelling section of the APPRAISE paper** (doi:10.1145/3600160.3605094, free to read in a browser). In the data file, every attack flow comes from one of five source addresses, and these addresses have no benign flow. *Does the paper describe labelling that fits this?* If not, the dataset is dropped (protocol §11.4).
2. **Answer the eleven questions** below.
3. **Look for what nobody asked.** The most useful finding is a way in which the study could produce a wrong or empty answer.

| Protocol §14 | Question | Answer | Change needed |
|---|---|---|---|
| 12 | Is the mapping of rule changes to four groups right? | | |
| 13 | Is the rule for choosing the number of seeds sound? | | |
| 14 | Is the evidence rule fair to both timings, and are the precision bars reasonable? | | |
| 15 | Is it right that the 10-seed factor modules only estimate, and never confirm? | | |
| 16 | Should Amendment 1 stay? | | |
| 37 | Were the SC5 criteria applied fairly? | | |
| 38 | Is adding hypothesis HR right? | | |
| 39 | Is the follow-up update reasonable? | | |
| 40 | Is 500 flows per hour a fair sample of SC5? | | |
| 41 | Is SC2's change, by the server's answer, a fair shift of one attack family? | | |
| 42 | Are two pooled mornings a fair benign source for SC4, and is dropping attack flows without payload right? | | |

**Outcome.** One of: *sound*, *sound after the listed changes*, or *not sound*. With the reviewer's name, date and any connection to the author.

**After that.** Each change becomes a dated amendment to the frozen protocol, with a new hash in the decision log.

## Part 2. Reviews by Claude agents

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

## Part 3. Datasets screened for SC5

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
