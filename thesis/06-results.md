# Chapter 6 — Results

> **Manuscript status.** Complete as of 26 December 2026 (Stage 7, analysis). §§6.1–6.5 were written before the results were opened, at the close of Stages 4 to 6; wording and references were edited afterwards. They report the computing plan, the verdict of the early check, the 1,010 runs and their verification. §§6.6–6.20 report the results. Every result table was generated from the published result files by a script, and the result figures were drawn from the same files. No independent person has reviewed it.
>
> **The main result in one paragraph.** Leaving the rules as they were cost detection in two of six confirmatory scenarios: 0.024 MCC in SC2 and 0.062 in SC4, each a mean of 40 training runs on one constructed stream. In SC4 this was about 0.11 in 22 runs and below 0.01 in 14. Maintaining the rules won back about two thirds of the cost in SC2 and nearly all of it in SC4, at the chosen threshold and with equal weights; the ordering of the traffic by suspicion did not improve. Even maintained rules stayed behind the detector alone in both. On corrected data, SC2 stands, while in SC4 cost and gain rest on 5 of 40 runs. The hybrid was ahead on the recorded stream SC5, with or without maintenance, which further samples did not confirm, and by a meaningless amount in one constructed stream, where nothing had been maintained. Maintenance after a drift signal and on a fixed schedule were equivalent in detection within ±0.03 MCC in every scenario where this could be tested, with mean differences of at most 0.004. This last result also met the rule for a statement over the scenarios together (not adjusted), though only SC2 and SC4 carry information on it. The tests of single scenarios are not adjusted across scenarios: the chance of at least one false claim over six could reach 0.81.

---

## 6.1 What was known before the results were opened

**Table 6.1 — What Stages 4 to 6 have settled, and what they have not**

| Question | Answer after Stage 6 | Where |
|---|---|---|
| Can the study be computed on the computer at hand? | Yes, without cutting anything | §6.2 |
| Is there a reason to stop before the experiments? | No. The early check says *go* | §6.3 |
| Have all planned runs been made? | Yes: 1,010 of 1,010, and none failed | §6.4.1 |
| How many seeds does each scenario need? | 40, the smallest number that the rule allows, in all seven | §6.4.3 |
| Are the records complete and unchanged? | Yes. The verification has passed | §6.5 |
| Do stale rules cost anything, and how much? | Not known at that point; all outcomes were sealed | §§6.8–6.10 |
| Does maintenance help, and which kind? | Not known at that point; all outcomes were sealed | §§6.8–6.12 |

---

## 6.2 The computing plan

The protocol asks for a plan made from synthetic timing only, and recorded before the early check [protocol §10]. If the plan had not been feasible, the protocol says what is cut, and in which order (§4.13.2). The limit was one week of computing, 168 hours, as for the second detector.

**Table 6.2 — The computing plan (calculated from 46 full-size runs on made-up traffic, §5.12)**

| | 40 seeds in every scenario | 120 seeds in every scenario |
|---|---:|---:|
| Runs | 1,010 | 1,570 |
| Processor, one run after another | 26 hours | 57 hours |
| Processor, three runs side by side | 9 hours | 19 hours |
| The same, if every run takes twice as long | 18 hours | 38 hours |
| Graphics card, beside the processor | 15 hours | 15 hours |
| The same, if every run takes twice as long | 31 hours | 31 hours |
| Disk space | 1.6 GB | 2.2 GB |

The left column is the smallest study that the protocol allows, the right one the largest. Which of the two it comes near depends on how much the results vary from seed to seed. The seed-number rule decides that after the first 40 seeds, without giving out any value (§4.12.6). The doubling is an allowance: real traffic may lead to more rules than made-up traffic, and so to longer runs.

**The plan is feasible, and nothing is cut.** All rule weights and all arms run on all seeds, and the upper limit stays at 120 seeds.

**One change after the plan.** The plan foresaw three runs side by side on the processor, with the graphics card beside them. The author then chose the smallest load on the computer: one run at a time, the processor part first and the graphics part after it. That takes longer, as the line "one run after another" in Table 6.2 shows. It does not change a result, because every run draws its random numbers from its own scenario, seed and purpose, whatever runs before it or beside it.

---

## 6.3 The early check

### 6.3.1 What was run

Section 4.13.1 gives the design of the check and its rule. Before the first run, the following was confirmed without training or scoring anything: the program was the frozen one, the libraries had the listed versions, both streams equalled their fingerprints, and neither shared a row with the other or with SC1–SC4.

**Table 6.3 — The runs of the early check (counts; real traffic)**

| | EC1 | EC2 |
|---|---:|---:|
| Change at row 40,000 | HTTPS becomes 25% of benign traffic | FTP password guessing becomes 25% of attacks |
| Runs planned | 40 | 40 |
| Ended | 40 | 40 |
| Failed | 0 | 0 |
| Interrupted | 0 | 0 |
| Runs in which an arm failed | 0 | 0 |

**Figure 6.1 — The order of events on 25 December 2026 (time in UTC)**

```mermaid
flowchart LR
    A["Code frozen<br/>and tagged"] --> B["04:40:10<br/>Computing plan<br/>committed"]
    B --> C["04:40:44<br/>First run ends"]
    C --> D["04:48:46<br/>Last of 80 runs ends"]
    D --> E["04:49:02<br/>Verdict: go"]
    E --> F["04:49:16<br/>Fingerprints of the<br/>80 runs committed"]
```

The plan was committed to the public repository before the first run. The note of the check holds the verdict and the fingerprints of all 80 runs. It was copied into a second repository fourteen seconds after the verdict, so a later change of the sealed files would show.

### 6.3.2 The verdict

**The verdict is *go*.** The program gives out this one word; all values stayed sealed until the verification of Stage 6 had passed.

**Table 6.4 — What the verdict means, and what it does not**

| It means | It does not mean |
|---|---|
| In at least one of the two streams, the rules took part in the decisions | That the rules were good or bad |
| In that stream, the data do not show the effect of stale rules on detection to be smaller than 0.03 MCC | That an effect has been shown. If the results vary much from seed to seed (an SD of 0.06), a *go* comes about in 45% of cases even without one (simulation, §4.13.1) |
| The full study may find something to explain | That stale rules do harm. The direction plays no part in the rule. In this study it was not known then; in five runs of an earlier project it had been a cost (§4.13.3) |
| Stage 5 may start, with the design unchanged | Anything about maintenance. No maintained arm was run |

The check is not repeated. Its two streams are not scenarios of the study, and they do not enter the tests or the synthesis.

---

## 6.4 The experiments

### 6.4.1 What was run

Before the first run, the program, the libraries and all 46 streams were compared with the frozen versions; nothing differed. The 930 runs that follow the early check then went one at a time, on 25 and 26 December 2026.

**Table 6.5 — The runs of the study (counts; real traffic)**

| Kind of run | Streams | Seeds on each | Planned | Ended | Failed | Cut off, then repeated |
|---|---:|---:|---:|---:|---:|---:|
| Early check (§6.3) | 2 | 40 | 80 | 80 | 0 | 0 |
| Core design: the recording and 21 arms, with the factor modules that share the recording in the first 10 seeds | 7 | 40 | 280 | 280 | 0 | 0 |
| Label delay 0 | 7 | 10 | 70 | 70 | 0 | 0 |
| Label delay 10,000 | 7 | 10 | 70 | 70 | 0 | 0 |
| Corrected data | 4 | 40 | 160 | 160 | 0 | 0 |
| Further streams | 24 | 5 | 120 | 120 | 0 | 0 |
| Other new attacks | 9 | 10 | 90 | 90 | 0 | 0 |
| Adaptive random forest | 7 | 10 | 70 | 70 | 0 | 0 |
| Second detector, on the graphics card | 7 | 10 | 70 | 70 | 0 | 1 |
| **All** | | | **1,010** | **1,010** | **0** | **1** |

No arm failed inside any run, so no seed is missing from any comparison. All runs were made by the same frozen program with the same versions of all libraries.

### 6.4.2 What happened on the way

**Figure 6.2 — The course of Stage 5 (time in UTC)**

```mermaid
flowchart LR
    A["25 December, 05:35<br/>Processor part starts"] --> B["16:17<br/>860 runs ended,<br/>seed numbers fixed"]
    B --> C["16:53<br/>Graphics part starts,<br/>after a restart of<br/>the computer"]
    C --> D["17:16<br/>Processor's turbo<br/>switched off"]
    D --> E["26 December, 09:07<br/>70 runs ended"]
```

The study ran on an ordinary laptop, and four things happened that a reader should know of. Three of them cannot change a prediction or a score, because every run draws its random numbers from its own scenario, seed and purpose. For the fourth, the update of Windows, no change is expected. Some of them change how long a run took.

**Table 6.6 — Events during the runs, and what they touch**

| Event | What was done | Outcomes touched | Times touched |
|---|---|---|---|
| The computer was found on battery two minutes into the graphics part | The run (SC1, second detector, seed 1000) was stopped, set aside, and repeated from the start with the same seed. From then on the program ran on mains power only | No | No; the repeated run is timed anew |
| Windows was updated between the two parts (build 26200 to 26300) | Nothing. The program, the libraries and the driver of the graphics card stayed the same | No difference is expected. All 70 completed runs of the second detector ran after the update, so all its arms share the same system. Only the run that was cut off and set aside had begun before it | Possibly |
| The processor overheated three times during the first graphics run | The run was frozen for 3, 6 and 3 minutes, and went on where it stood. In a test beforehand, a small training that was frozen four times ended with exactly the same weights | No | Wall-clock time of this one run includes the pauses; its processor time does not |
| The processor's turbo was switched off for the rest of the graphics part | A setting of Windows. It lowers the speed of the processor, not what it computes. No pause was needed afterwards | No | Yes: 69 runs without turbo, one almost wholly with it, and the whole processor part with it |

For the cost outcome (§4.11), this means two things. Computing times of the two detectors are not compared with each other. And wall-clock times are those of a computer in daily use, with other programs beside the study; the processor time is the cleaner measure. Arms within one run are timed under the same conditions.

### 6.4.3 The number of seeds

After the first 40 seeds, the program computed how many each scenario needs (§4.12.6). **The answer is 40 in all seven, the smallest number that the rule allows.** No scenario is labelled underpowered, and no run was added.

This gives a little away: the differences between signal-driven and scheduled maintenance vary little enough from seed to seed for 40 seeds to suffice for H3. The protocol accepts this in advance [protocol §8.5]. It says nothing about the direction or the size of any effect.

### 6.4.4 Computing time

**Figure 6.3 — Hours of computing, planned and needed, one run after another (plan: made-up traffic; needed: real traffic)**

![Paired horizontal bars for eight kinds of run. On the processor every kind needed between about a third and three fifths of the planned time; the second detector on the graphics card needed about 16 hours where 15 were planned](figures/run-hours.svg)

The processor part took just under 11 hours, where the plan had about 26. The planned times had been measured with several runs side by side, which slows each of them down. The numbers of rules, which also matter for the time, were still sealed then; Table 6.33 gives them. The graphics part took 16.2 hours, where the plan had 15.4. Leaving out the paused first run, a run took between 9 and 11 minutes in SC5, and between 10 and 21 in the other scenarios.

### 6.4.5 What was known before the seal was opened

A blinded study should say what its authors could see. During the runs, only the following was looked at.

**Table 6.7 — What has been seen of the runs so far, and what it gives away**

| Seen | Gives away |
|---|---|
| State of each run, error messages (there were none), time at which it ended | How long a run took |
| Temperatures and load of the computer | Nothing about the study |
| Verdict of the early check | One word (§6.3.2) |
| Numbers of seeds | The spread behind H3 is small enough for 40 seeds |
| Fingerprints of the files | In 19 of the 70 combinations of scenario and seed that ran with three label delays, the recording of the detector is identical under all three. By the design of the program, this happens when the detector never updated itself, because the delay then has nothing to act on. Which combinations these are was not looked up |

The last row came up in a check that no two runs are alike by mistake. All identical recordings belong to the same scenario and seed, so none is a mistake.

At the end of the stage, the fingerprints of the sealed files of all 1,010 runs were written into a note and stored in a second repository, before the verification began. A later change of any of these files would show.

---

## 6.5 The verification

Before any outcome may be read, the frozen program checks all records. Table 5.26 (§5.10.2) lists what it looks at. It opens the sealed files, but gives out only counts and the names of faults. The verification ran on 26 December 2026, a few minutes after the last run had ended, and **it passed without a fault**.

**Table 6.8 — What the verification checked, and what it found (1,010 runs)**

| Check | Faults |
|---|---:|
| Every planned run has a record | 0 |
| No run lies outside the plan | 0 |
| One frozen program made all runs; no file has changed; no arm changed the recording of the detector; no two seeds are alike | 0 |
| Nothing but interrupted runs was set aside | 0 |
| One set of library versions | 0 |
| Each detector ran on one kind of processor | 0 |
| The data are those of the frozen list | 0 |
| One upper limit for the numbers of seeds | 0 |
| The numbers of seeds follow the rule | 0 |
| The early check came first | 0 |
| The verdict of the early check follows from its runs | 0 |
| Inside every run: all arms, their operator groups, all times and the recording are there | 0 |
| No record changed during the verification | 0 |

The record also lists what is no fault but should be known: the one attempt that was cut off and repeated, and the two versions of Windows (§6.4.2).

**A second check, without the study's program.** A short separate script read every sealed file again and computed its fingerprint. All 3,900 files, 1.69 GB, agree with the records, with the verification, and with the note made at the end of Stage 5. No file is missing, and none is there without a record.

**What a passed verification does not mean.** It shows that the records are complete, unchanged, and made by the program and on the data that were frozen. It does not show that the program is free of errors, and it says nothing about the results.

---

## 6.6 The results are opened and checked

### 6.6.1 How they were opened

The outcomes were opened on 26 December 2026. Before that, two things were written down and published: how the numbers would be checked, with a limit for every kind of error, and how the results would be shown in this chapter. That includes which tables and charts there would be, and that no scenario may be left out of any of them. The analysis then ran once, in under a minute. The fingerprints of its two files were public 39 seconds after the files had been written. To the author's knowledge nobody had read them by then; this cannot be proved, since the files were not encrypted.

A second program then calculated the numbers again. It was written from the text of the protocol and uses nothing of the study's own program. To test it, 13 faults had been planted beforehand in copies of records of made-up traffic. It found all 13, and it found none where nothing had been planted.

**Table 6.9 — The second calculation, and what it found**

| Layer | What was calculated again | Largest difference |
|---|---|---|
| 1. Statistics | All 49 hypotheses (seven in each of seven scenarios), the shares of the operator groups, the patterns and nine syntheses, from the values of each seed | 0.00000002, in one pooled value |
| 2. Outcomes | 58,800 values per seed, from the files of all 280 main runs; the corrected data, the further streams, the other new attacks and the forest | None in the values per seed |
| 3. Raw traffic | 52 runs from the first step on: the detector's outputs from its stored weights, every decision, every score, 18,600 counts of evidence and 13,725 verdicts of the gate | None in the scores; 0.00002 in the outputs of the detector, and no decision differs |

No fault was found. A search for signs of a fault, such as impossible values or seeds that repeat each other, found nothing that could not be explained. The decision log lists what looked odd, and why it is no fault.

**What this check does not cover.** Both programs were written with the same AI system, under the same author. A shared misreading of the protocol would therefore go unnoticed. Nobody outside the study has checked the numbers. All values are public in the folder `results/` of the repository, so that others can.

### 6.6.2 What could not be evaluated

No value was missing: every number that the protocol asks for could be calculated. No seed failed, and in no scenario did the seeds turn out too few. But ten of the 49 hypotheses could not be evaluated, for the reason in Table 6.10.

**Table 6.10 — Hypotheses that could not be evaluated, and why (estimates in MCC, for H2m and H3m in MCSC; no test)**

| Scenario | Hypotheses | Reason (protocol §8.2) | Estimates, for information |
|---|---|---|---|
| SC3 | HR, H2, H3, H2m, H3m | The drift signal led to no maintenance after the change in more than half of the seeds | HR −0.00001 [−0.00002, +0.00000]; H2 +0.00001 [−0.00000, +0.00002]; H3 −0.00037 [−0.00094, +0.00020]; H2m +0.00013 [−0.00020, +0.00046]; H3m +0.02154 [+0.01795, +0.02513] |
| SC6 | HR, H2, H3, H2m, H3m | The drift signal led to no maintenance after the change in more than half of the seeds | HR 0 in every seed; H2 0 in every seed; H3 +0.00001 [−0.00000, +0.00002]; H2m 0 in every seed; H3m −0.00394 [−0.00581, −0.00208] |

The drift signal watches the errors of the detector. In SC6 it never fired. In SC3 it fired in only 2 of the 40 seeds. The new benign traffic of these two scenarios gave the detector almost no trouble. Maintenance that waits for the signal then hardly ever starts, and M-drift is the same as frozen rules in 38 and in all 40 seeds. For the hypotheses about signal-timed maintenance, there is nothing to test. The schedule did maintain in both scenarios, so for H3 and H3m the table gives the estimates. **This is a finding about the signal, not a gap in the data:** it stays silent when the detector copes, whatever the state of the rules.

---

## 6.7 How to read the results

### 6.7.1 The comparisons

All four arms of a run see the same traffic, have the same detector and use the same threshold. They differ only in their rules (§4.5). N has none. F keeps the first rules unchanged. M-drift maintains them after a signal of the detector, and M-per on a fixed schedule.

**Table 6.11 — The seven hypotheses in plain words**

| Name | Compares | A positive value means | Question |
|---|---|---|---|
| H1 | Detector minus frozen rules, after the change; from this, the same difference before the change is taken away | Rules that went stale cost detection | RQ1 |
| HR | Maintained minus frozen rules, after the change | Maintenance improves detection | RQ2 |
| H2 | The share of withdrawing rules in that improvement, minus the share of adding rules | Withdrawing contributes more | RQ2 |
| H3 | Maintenance after a signal minus maintenance on a schedule | The signal is better. The test asks whether the two are equal within ±0.03 | RQ3 |
| H5 | Maintained rules minus the detector alone, after the change | Rules help the detector | RQ5 |
| H2m, H3m | As H2 and H3, but in correct rule coverage (MCSC) instead of detection; margin of H3m ±0.05 | As above | RQ2, RQ3 |

Detection is measured with MCC. It is 1 when every decision is right, and 0 when the decisions are no better than chance. *Coverage* is the share of rows that rules decide. *MCSC* counts only rows that rules decide correctly, and gives attacks and benign traffic equal weight.

**What a difference of 0.06 means.** In SC4, frozen rules lower the MCC by 0.063 after the change. Behind this number stand the attacks that are missed: the detector alone overlooks 6.5% of them, the hybrid with frozen rules 17.2%. A difference of 0.0001, on the other hand, amounts to one or two wrong decisions among 80,000.

### 6.7.2 The words for an outcome

**Table 6.12 — What the words for an outcome mean**

| Word | Meaning |
|---|---|
| positive, negative | The test shows a difference in this direction |
| not shown | The test shows no difference. It does **not** show that there is none |
| equivalent | The test shows that the mean difference is smaller than the margin |
| equivalent, small difference | The same, but the difference itself is also established: it is there, and smaller than the margin |
| equivalent, seed-dependent | Equivalent on average, but at least one seed lies far outside: by more than twice the margin and far from the others (§8.2 of the protocol) |
| superior, inferior | Equivalence was not shown, and an interval shows the direction. It does not mean that the difference is larger than the margin |
| not evaluable | The comparison did not take place (§6.6.2) |
| pattern A to E | The combination of H1, HR and H5, with a sentence that was written before any result of this study existed (Table 4.69) |

### 6.7.3 Error rates and assumptions, for everything that follows

These statements belong to every result in this chapter:

- **Within one scenario,** the chance of at least one false claim is at most 0.05 in each of the two families of hypotheses (detection; rule coverage), and 0.10 over both. If the words *superior* and *inferior* are counted, it is 0.06, 0.075 and 0.135. These are upper bounds. They hold if each test keeps its own level, which the test of equivalence may fail to do if a few seeds carry the whole difference (protocol §8.5).
- **Across scenarios,** the tests of a single scenario are not adjusted. Over six confirmatory scenarios, the chance of at least one false claim could reach 0.81. For this reason, the last column of each table of hypotheses says whether the result also holds when it is adjusted over all six.
- **The synthesis** over the scenarios is not adjusted either.
- **Labels** are assumed to be complete and correct, and to arrive after a fixed delay of 5,000 rows. No real network is so orderly. Late, missing or wrong labels would change the results in ways that were not studied.
- **Scope:** drift that no attacker steers, detection of two classes (attack or benign), and transparency only in the sense that rules decide a row. Whether people understand the rules was not studied.

**Two checks stand beside every test** (protocol §8.2). They do not replace it. The *sign-flip test* asks the same question without assuming anything about the shape of the distribution. The *trimmed mean* leaves out the highest and the lowest fifth of the 40 seeds, and says what the middle of them shows. Where few seeds carry an effect, it can vanish from the trimmed mean although the test shows it. That is no refutation, but it has to be said. §6.9 lists all cases in which test and checks disagree.

**What "cost of stale rules" means.** H1 measures what it costs to leave the rules unchanged after the change. Whether a rule was also *found* invalid is a second question (§6.11.1).

The sentences in quotation blocks below were fixed in the protocol before the experiments, and the frozen program chose and filled them in. They are given word for word.

A note on the numbers: intervals are 95% intervals. *+0.0000* means that the value is too small for four decimals; an exact zero is written *0*.

---

## 6.8 The results of each scenario

The seven parts below have the same layout: a chart of detection along the stream, a table of the four arms, a table of the seven hypotheses, and what they say. All charts have the same scale, so that a small effect looks small.

### 6.8.1 SC1: a new kind of benign traffic, at once (exploratory)

From row 40,000 on, a quarter of the benign traffic is HTTPS, which the training data did not contain.

**Figure 6.4 — SC1: detection along the stream (MCC per window of 5,000 rows; lines: means of 40 seeds; shaded for N and F: the middle 90% of the seeds)**

![Step chart of MCC along 120,000 rows. All four arms drop from nearly 1.00 to about 0.97 at the boundary and recover to about 0.99. From about row 65,000 on, frozen rules stay slightly below the other three](figures/res-windows-sc1.svg)

**Table 6.13 — SC1: detection and coverage before and after the change (mean of 40 seeds ± half of the 95% interval)**

| Arm | MCC before | MCC after | Rows decided by rules, before | after | MCSC before | after |
|---|---:|---:|---:|---:|---:|---:|
| N, detector alone | 0.9982 ± 0.0001 | 0.9866 ± 0.0004 | 0 | 0 | 0 | 0 |
| F, frozen rules | 0.9966 ± 0.0003 | 0.9823 ± 0.0026 | 0.963 ± 0.021 | 0.958 ± 0.020 | 0.944 ± 0.021 | 0.941 ± 0.020 |
| M-drift, maintained by signal | 0.9966 ± 0.0003 | 0.9854 ± 0.0007 | 0.963 ± 0.021 | 0.961 ± 0.007 | 0.944 ± 0.021 | 0.925 ± 0.007 |
| M-per, maintained on a schedule | 0.9965 ± 0.0003 | 0.9853 ± 0.0010 | 0.964 ± 0.021 | 0.961 ± 0.006 | 0.944 ± 0.021 | 0.928 ± 0.007 |

**Table 6.14 — SC1: the seven hypotheses (exploratory scenario)**

| Hypothesis | Estimate and 95% interval | Interval that matches the test | p, adjusted | p, sign-flip | Trimmed mean and 95% interval | Outcome | Holds over all six |
|---|---:|---:|---:|---:|---:|---:|---:|
| H1: cost of stale rules | +0.0027 [+0.0002, +0.0052] | [+0.0002, +0.0052] (95%) | 0.039 | 0.038 | −0.0000 [−0.0014, +0.0013] | positive | – |
| HR: gain of maintenance | +0.0031 [+0.0012, +0.0050] | [+0.0007, +0.0054] (98.3%) | 0.007 | <0.001 | +0.0012 [+0.0003, +0.0021] | positive | – |
| H2: withdrawing minus adding | +0.0019 [+0.0003, +0.0035] | [+0.0001, +0.0038] (97.5%) | 0.039 | 0.011 | +0.0006 [+0.0001, +0.0011] | positive | – |
| H3: signal minus schedule | +0.0001 [−0.0003, +0.0005] | [−0.0004, +0.0006] (98%) | <0.001 | <0.001 | −0.0001 [−0.0004, +0.0002] | equivalent | – |
| H5: maintained hybrid minus detector | −0.0012 [−0.0018, −0.0007] | [−0.0019, −0.0006] (98.8%) | <0.001 | <0.001 | −0.0009 [−0.0012, −0.0006] | negative | – |
| H2m: withdrawing minus adding, in MCSC | −0.0601 [−0.0696, −0.0505] | [−0.0696, −0.0505] (95%) | <0.001 | <0.001 | −0.0632 [−0.0660, −0.0604] | negative | – |
| H3m: signal minus schedule, in MCSC | −0.0035 [−0.0090, +0.0020] | [−0.0090, +0.0020] (95%) | <0.001 | <0.001 | −0.0049 [−0.0094, −0.0005] | equivalent | – |

**What this says** (exploratory). Stale rules cost a little detection, 0.003 MCC. Maintenance took that back. But the hybrid stayed slightly below the detector alone, also with maintenance. The fixed sentences read:

> Pattern B. Stale rule authority costs detection. Maintenance reduces the cost of rule authority but does not remove it, and RQ4 quantifies the trade it buys.

> Withdrawing rules that failed validation contributed the largest share of the improvement over frozen rules. Its Shapley value is +0.002 MCC; the next is confidence refresh with +0.001, a difference of +0.001.

**How firm it is.** Not very. SC1 is exploratory by design, and cannot set a headline. The effects are small, and the cost rests on a few seeds: its trimmed mean is zero (−0.0000 [−0.0014, +0.0013]). On the corrected version of the data, the cost of stale rules turns round and becomes a small gain (§6.15.1). The chance of at least one false claim over six scenarios could reach 0.81.

### 6.8.2 SC2: a known attack changes

The attack GoldenEye is known from training, where the attacked server answered its connections in full. From row 40,000 on it does not, and the same attack looks different in the data.

**Figure 6.5 — SC2: detection along the stream (as Figure 6.4)**

![Step chart of MCC. All arms drop to about 0.90 at the boundary. The detector alone returns to about 0.99 from row 60,000 on. Frozen rules stay at about 0.96 with a wide band down to 0.84. The two maintained arms rise in steps to about 0.985](figures/res-windows-sc2.svg)

**Table 6.15 — SC2: detection and coverage before and after the change (mean of 40 seeds ± half of the 95% interval)**

| Arm | MCC before | MCC after | Rows decided by rules, before | after | MCSC before | after |
|---|---:|---:|---:|---:|---:|---:|
| N, detector alone | 0.9952 ± 0.0003 | 0.9799 ± 0.0015 | 0 | 0 | 0 | 0 |
| F, frozen rules | 0.9932 ± 0.0004 | 0.9542 ± 0.0115 | 0.985 ± 0.002 | 0.972 ± 0.001 | 0.972 ± 0.002 | 0.852 ± 0.002 |
| M-drift, maintained by signal | 0.9932 ± 0.0004 | 0.9699 ± 0.0036 | 0.985 ± 0.002 | 0.925 ± 0.013 | 0.972 ± 0.002 | 0.846 ± 0.010 |
| M-per, maintained on a schedule | 0.9932 ± 0.0004 | 0.9680 ± 0.0043 | 0.984 ± 0.002 | 0.925 ± 0.016 | 0.972 ± 0.002 | 0.851 ± 0.010 |

**Table 6.16 — SC2: the seven hypotheses**

| Hypothesis | Estimate and 95% interval | Interval that matches the test | p, adjusted | p, sign-flip | Trimmed mean and 95% interval | Outcome | Holds over all six |
|---|---:|---:|---:|---:|---:|---:|---:|
| H1: cost of stale rules | +0.0236 [+0.0128, +0.0344] | [+0.0102, +0.0369] (98.3%) | <0.001 | <0.001 | +0.0152 [+0.0058, +0.0246] | positive | yes |
| HR: gain of maintenance | +0.0157 [+0.0072, +0.0242] | [+0.0059, +0.0254] (97.5%) | 0.001 | <0.001 | +0.0081 [+0.0021, +0.0141] | positive | yes |
| H2: withdrawing minus adding | −0.0058 [−0.0098, −0.0019] | [−0.0098, −0.0019] (95%) | 0.005 | 0.004 | −0.0043 [−0.0079, −0.0007] | negative | no |
| H3: signal minus schedule | +0.0019 [+0.0003, +0.0034] | [+0.0000, +0.0037] (98%) | <0.001 | <0.001 | +0.0011 [−0.0001, +0.0024] | equivalent | yes |
| H5: maintained hybrid minus detector | −0.0100 [−0.0129, −0.0071] | [−0.0138, −0.0062] (98.8%) | <0.001 | <0.001 | −0.0074 [−0.0104, −0.0044] | negative | yes |
| H2m: withdrawing minus adding, in MCSC | −0.0236 [−0.0510, +0.0039] | [−0.0510, +0.0039] (95%) | 0.090 | 0.118 | −0.0037 [−0.0111, +0.0037] | not shown | – |
| H3m: signal minus schedule, in MCSC | −0.0052 [−0.0167, +0.0062] | [−0.0167, +0.0062] (95%) | <0.001 | <0.001 | −0.0070 [−0.0141, +0.0001] | equivalent, seed-dependent | yes |

**What this says.** After the change, the detector learns the new form of the attack within 20,000 rows. The frozen rules do not learn. The hybrid with frozen rules falls behind by a further 0.024 MCC. (That old rules go on calling part of the attack benign, and overrule the detector there, was looked at afterwards, §6.19.1.) Maintenance takes back 0.016. But the maintained hybrid is still 0.010 below the detector alone.

> Pattern B. Stale rule authority costs detection. Maintenance reduces the cost of rule authority but does not remove it, and RQ4 quantifies the trade it buys.

> Most of the improvement over frozen rules comes from adding and refining rules, and more than from withdrawing rules that failed validation. This agrees with most prior ablations; the evidence is mixed. Its Shapley value is +0.010 MCC; the next is withdrawal with +0.004, a difference of +0.006.

In plain words: here it was mainly the *new* rules that helped, more than taking old ones away.

**How firm it is.** The cost, the gain and the remaining deficit also hold when adjusted over all six scenarios, and on the corrected data. The order of adding and withdrawing does not hold after that adjustment, but it is the same on the corrected data. Without any adjustment over the scenarios, the chance of at least one false claim could reach 0.81. The averages hide a wide spread: in 3 of the 40 seeds the cost was above 0.12, and in 19 it was below 0.01 (Figure 6.13). The trimmed means are therefore smaller, 0.015 for the cost and 0.008 for the gain, and still above zero. Judged without a threshold, maintenance brought no gain here, but a loss of 0.002 (§6.11.3). SC2 is one constructed stream.

### 6.8.3 SC3: a new kind of benign traffic, slowly

HTTPS again, but its share grows slowly over 30,000 rows from row 40,000 on.

**Figure 6.6 — SC3: detection along the stream (as Figure 6.4)**

![Step chart of MCC. All four lines stay between 0.99 and 1.00 for the whole stream](figures/res-windows-sc3.svg)

**Table 6.17 — SC3: detection and coverage before and after the change (mean of 40 seeds ± half of the 95% interval)**

| Arm | MCC before | MCC after | Rows decided by rules, before | after | MCSC before | after |
|---|---:|---:|---:|---:|---:|---:|
| N, detector alone | 0.9993 ± 0.0001 | 0.9979 ± 0.0002 | 0 | 0 | 0 | 0 |
| F, frozen rules | 0.9978 ± 0.0004 | 0.9959 ± 0.0005 | 0.994 ± 0.000 | 0.982 ± 0.000 | 0.982 ± 0.001 | 0.976 ± 0.001 |
| M-drift, maintained by signal | 0.9978 ± 0.0004 | 0.9959 ± 0.0005 | 0.994 ± 0.000 | 0.982 ± 0.000 | 0.982 ± 0.001 | 0.976 ± 0.001 |
| M-per, maintained on a schedule | 0.9978 ± 0.0004 | 0.9962 ± 0.0007 | 0.993 ± 0.001 | 0.967 ± 0.005 | 0.982 ± 0.001 | 0.955 ± 0.004 |

**Table 6.18 — SC3: the seven hypotheses**

| Hypothesis | Estimate and 95% interval | Interval that matches the test | p, adjusted | p, sign-flip | Trimmed mean and 95% interval | Outcome | Holds over all six |
|---|---:|---:|---:|---:|---:|---:|---:|
| H1: cost of stale rules | +0.0005 [−0.0001, +0.0012] | [−0.0003, +0.0014] (98.8%) | 0.448 | 0.113 | +0.0002 [−0.0002, +0.0006] | not shown | – |
| HR: gain of maintenance | −0.0000 [−0.0000, +0.0000] | – | – | – | – | not evaluable | – |
| H2: withdrawing minus adding | +0.0000 [−0.0000, +0.0000] | – | – | – | – | not evaluable | – |
| H3: signal minus schedule | −0.0004 [−0.0009, +0.0002] | – | – | – | – | not evaluable | – |
| H5: maintained hybrid minus detector | −0.0020 [−0.0025, −0.0015] | [−0.0027, −0.0014] (99%) | <0.001 | <0.001 | −0.0016 [−0.0017, −0.0014] | negative | yes |
| H2m: withdrawing minus adding, in MCSC | +0.0001 [−0.0002, +0.0005] | – | – | – | – | not evaluable | – |
| H3m: signal minus schedule, in MCSC | +0.0215 [+0.0179, +0.0251] | – | – | – | – | not evaluable | – |

**What this says.** Hardly anything happened. The detector lost almost nothing, so the drift signal stayed silent in 38 of 40 seeds, and there it led to no maintenance. The schedule maintained as always. No cost of stale rules was shown. The hybrid was 0.002 below the detector alone, a deficit that was already there before the change.

> No core pattern is assigned: the drift signal did not lead to maintenance.

> H1: not shown (+0.001, 95% interval [-1e-04, +0.001]; the interval that matches the test, 98.8%, is [-3e-04, +0.001]).

> H5: negative (-0.002, 95% interval [-0.002, -0.002]; the interval that matches the test, 99%, is [-0.003, -0.001]).

> H5 then describes rules that were not maintained after the boundary.

The deficit of the hybrid also holds when adjusted over all six scenarios. On the corrected data, however, it turns into a small gain (§6.15.1). The chance of at least one false claim over six scenarios could reach 0.81.

### 6.8.4 SC4: a new attack

From row 40,000 on, password guessing against an FTP server appears, an attack that was not in the training data.

**Figure 6.7 — SC4: detection along the stream (as Figure 6.4)**

![Step chart of MCC. All arms drop to about 0.85 at the boundary and stay there until row 60,000. Then the detector alone and the arm maintained by signal jump to about 0.99, and the scheduled arm follows. Frozen rules only reach about 0.91, with a band from 0.84 to 0.99](figures/res-windows-sc4.svg)

**Table 6.19 — SC4: detection and coverage before and after the change (mean of 40 seeds ± half of the 95% interval)**

| Arm | MCC before | MCC after | Rows decided by rules, before | after | MCSC before | after |
|---|---:|---:|---:|---:|---:|---:|
| N, detector alone | 0.9974 ± 0.0001 | 0.9602 ± 0.0014 | 0 | 0 | 0 | 0 |
| F, frozen rules | 0.9956 ± 0.0008 | 0.8969 ± 0.0171 | 0.970 ± 0.004 | 0.971 ± 0.003 | 0.940 ± 0.012 | 0.825 ± 0.009 |
| M-drift, maintained by signal | 0.9956 ± 0.0008 | 0.9562 ± 0.0006 | 0.970 ± 0.004 | 0.822 ± 0.013 | 0.940 ± 0.012 | 0.807 ± 0.009 |
| M-per, maintained on a schedule | 0.9956 ± 0.0008 | 0.9559 ± 0.0019 | 0.970 ± 0.004 | 0.728 ± 0.035 | 0.940 ± 0.012 | 0.744 ± 0.021 |

**Table 6.20 — SC4: the seven hypotheses**

| Hypothesis | Estimate and 95% interval | Interval that matches the test | p, adjusted | p, sign-flip | Trimmed mean and 95% interval | Outcome | Holds over all six |
|---|---:|---:|---:|---:|---:|---:|---:|
| H1: cost of stale rules | +0.0617 [+0.0445, +0.0788] | [+0.0395, +0.0838] (98.8%) | <0.001 | <0.001 | +0.0668 [+0.0376, +0.0960] | positive | yes |
| HR: gain of maintenance | +0.0593 [+0.0423, +0.0764] | [+0.0383, +0.0804] (98.3%) | <0.001 | <0.001 | +0.0632 [+0.0342, +0.0922] | positive | yes |
| H2: withdrawing minus adding | +0.0154 [+0.0109, +0.0198] | [+0.0102, +0.0205] (97.5%) | <0.001 | <0.001 | +0.0153 [+0.0082, +0.0224] | positive | yes |
| H3: signal minus schedule | +0.0003 [−0.0017, +0.0023] | [−0.0022, +0.0028] (98%) | <0.001 | <0.001 | −0.0012 [−0.0018, −0.0006] | equivalent | yes |
| H5: maintained hybrid minus detector | −0.0040 [−0.0055, −0.0025] | [−0.0055, −0.0025] (95%) | <0.001 | <0.001 | −0.0028 [−0.0037, −0.0019] | negative | yes |
| H2m: withdrawing minus adding, in MCSC | −0.3778 [−0.3833, −0.3723] | [−0.3841, −0.3715] (97.5%) | <0.001 | <0.001 | −0.3775 [−0.3823, −0.3728] | negative | yes |
| H3m: signal minus schedule, in MCSC | +0.0626 [+0.0434, +0.0817] | [+0.0466, +0.0785] (90%) | 0.904 | 0.904 | +0.0524 [+0.0270, +0.0779] | superior | outside |

**What this says.** This is where stale rules did the most harm. For 20,000 rows the new attack goes almost unseen, with or without rules (MCC about 0.85). Then the detector has learned it, and alone it returns to 0.99. The hybrid with frozen rules stays at 0.91. Its old rules go on calling the new attack benign, and in about half of the seeds they overrule the detector (§6.19.2, exploratory). Maintenance ends this: with it the hybrid reaches 0.99.

> Pattern B. Stale rule authority costs detection. Maintenance reduces the cost of rule authority but does not remove it, and RQ4 quantifies the trade it buys.

> Most of the improvement over frozen rules comes from withdrawing rules that failed validation, which hands their rows back to the adaptive detector, and more than from learning new rules. Its Shapley value is +0.036 MCC; the next is addition with +0.020, a difference of +0.015.

In plain words: here the most useful step was to take the misleading rule *away*, so that the detector could decide again.

**Signal or schedule.** In detection the two were equivalent. In correct rule coverage, maintenance by signal was better, by 0.063:

> Timing rule maintenance by the supervised drift signal gave no benefit as large as 0.03 MCC over a fixed schedule, in line with much of the model-retraining literature; but in the other measure: maintenance timed with detector updates by the supervised signal outperformed a fixed schedule in class-balanced correct rule coverage. For H3: Up to 7.2% of all seeds could behave differently without one having been seen.

The words "in line with much of the model-retraining literature" belong to the sentence that was fixed beforehand. Behind them stand 23 studies on the retraining of models: in six the trigger reached about the same quality with fewer updates, and in six the schedule, or no update, did at least as well (§2.9).

**Against a detector without any rules, of another kind.** This comparison is an estimate, but the protocol asks for it here whenever it is unfavourable:

> The detector alone detected worse than an adaptive random forest with default settings (-0.014, 95% interval [-0.016, -0.011]; 10 seeds, an estimate without a test).

> The maintained hybrid detected worse than an adaptive random forest with default settings (-0.017, 95% interval [-0.019, -0.015]; 10 seeds, an estimate without a test).

An off-the-shelf method that learns row by row thus did better on this stream after the change than the detector of the study, with or without rules. It is not a better detector in every respect: it found more attacks, but also raised more than twice as many false alarms (0.14% against 0.06% of the benign rows).

**How firm it is.** All results of this scenario also hold when adjusted over all six, except *superior*, which lies outside that adjustment. The cost appears with three other new attacks as well (§6.15.3). On the corrected data the test still shows it, but a third as large, and carried by 5 of the 40 seeds (§6.15.1). Two other results change there: the lead of withdrawing over adding shrinks from 0.015 to 0.0001, and the signal is no longer better than the schedule in correct rule coverage, but equivalent (§6.15.1). It comes in two lumps rather than evenly: about 0.11 in 22 seeds, and near zero in 14. §6.19 looks for the reason. Without adjustment, the chance of at least one false claim over six scenarios could reach 0.81.

### 6.8.5 SC5: recorded traffic

The only stream whose order nobody arranged: 443,500 rows from a production network in their order in time, sampled at 500 flows per hour, with the boundary at row 90,000. The benign traffic is real. The attacks were staged by the makers of the dataset.

**Figure 6.8 — SC5: detection along the stream (as Figure 6.4)**

![Step chart of MCC over 443,500 rows. All arms move together between about 0.95 and 0.99. Just before the boundary they dip; in the first window after it, the detector alone falls to 0.87, with a band that reaches 0.64, below the edge of the chart, while the arms with rules stay near 1.00](figures/res-windows-sc5.svg)

**Table 6.21 — SC5: detection and coverage before and after the change (mean of 40 seeds ± half of the 95% interval)**

| Arm | MCC before | MCC after | Rows decided by rules, before | after | MCSC before | after |
|---|---:|---:|---:|---:|---:|---:|
| N, detector alone | 0.9658 ± 0.0029 | 0.9685 ± 0.0029 | 0 | 0 | 0 | 0 |
| F, frozen rules | 0.9674 ± 0.0028 | 0.9729 ± 0.0031 | 0.972 ± 0.011 | 0.971 ± 0.011 | 0.963 ± 0.006 | 0.961 ± 0.006 |
| M-drift, maintained by signal | 0.9659 ± 0.0026 | 0.9738 ± 0.0031 | 0.969 ± 0.008 | 0.951 ± 0.005 | 0.961 ± 0.004 | 0.936 ± 0.005 |
| M-per, maintained on a schedule | 0.9660 ± 0.0027 | 0.9738 ± 0.0030 | 0.969 ± 0.009 | 0.949 ± 0.003 | 0.962 ± 0.005 | 0.937 ± 0.005 |

**Table 6.22 — SC5: the seven hypotheses**

| Hypothesis | Estimate and 95% interval | Interval that matches the test | p, adjusted | p, sign-flip | Trimmed mean and 95% interval | Outcome | Holds over all six |
|---|---:|---:|---:|---:|---:|---:|---:|
| H1: cost of stale rules | −0.0029 [−0.0053, −0.0004] | [−0.0059, +0.0002] (98.3%) | 0.075 | 0.025 | −0.0026 [−0.0054, +0.0002] | not shown | – |
| HR: gain of maintenance | +0.0009 [−0.0009, +0.0027] | [−0.0014, +0.0031] (98.3%) | 0.545 | 0.335 | +0.0017 [+0.0002, +0.0032] | not shown | – |
| H2: withdrawing minus adding | −0.0009 [−0.0026, +0.0007] | [−0.0029, +0.0011] (98.3%) | 0.545 | 0.271 | −0.0018 [−0.0037, +0.0001] | not shown | – |
| H3: signal minus schedule | +0.0000 [−0.0005, +0.0005] | [−0.0006, +0.0006] (98%) | <0.001 | <0.001 | +0.0001 [−0.0002, +0.0004] | equivalent | yes |
| H5: maintained hybrid minus detector | +0.0053 [+0.0030, +0.0076] | [+0.0023, +0.0082] (98.8%) | <0.001 | <0.001 | +0.0045 [+0.0010, +0.0080] | positive | yes |
| H2m: withdrawing minus adding, in MCSC | −0.0688 [−0.0940, −0.0436] | [−0.0940, −0.0436] (95%) | <0.001 | <0.001 | −0.0542 [−0.0930, −0.0155] | negative | yes |
| H3m: signal minus schedule, in MCSC | −0.0009 [−0.0071, +0.0053] | [−0.0071, +0.0053] (95%) | <0.001 | <0.001 | +0.0012 [−0.0060, +0.0084] | equivalent | yes |

**What this says.** No cost of stale rules was shown, and no gain from maintenance. The hybrid was slightly better than the detector alone, by 0.005. This is no gain of maintenance: frozen rules were ahead by 0.004 as well.

> Pattern C. Under these drifts, rule-layer staleness did not measurably cost detection beyond the cost of fusion itself. Maintenance made no measurable difference.

> The maintained hybrid was better than the detector alone (+0.005, 95% interval [+0.003, +0.008]; the interval that matches the test, 98.8%, is [+0.002, +0.008]).

**How firm it is.** The advantage of the hybrid holds within the study's own tests, also when adjusted over all six scenarios. But it was not found again in eight further samples of the same recording:

> H5, positive, was shown on the one stream of SC5. The further streams did not confirm it (+0.001, 95% interval [-0.001, +0.003]).

> Not confirmed is not refuted.

The chart shows where the advantage comes from: mostly from the first 5,000 rows after the boundary, in which the detector alone does badly and the rules hold. An analysis made after the results had been seen (§6.19.3) traces it to one event. It is not a steady advantage. The chance of at least one false claim over six scenarios could reach 0.81.

### 6.8.6 SC6: the design of SC3 on a second dataset

**Figure 6.9 — SC6: detection along the stream (as Figure 6.4)**

![Step chart of MCC. All four lines lie on 1.00 for the whole stream](figures/res-windows-sc6.svg)

**Table 6.23 — SC6: detection and coverage before and after the change (mean of 40 seeds ± half of the 95% interval)**

| Arm | MCC before | MCC after | Rows decided by rules, before | after | MCSC before | after |
|---|---:|---:|---:|---:|---:|---:|
| N, detector alone | 0.99998 ± 0.00003 | 0.99985 ± 0.00001 | 0 | 0 | 0 | 0 |
| F, frozen rules | 0.99997 ± 0.00003 | 0.99986 ± 0.00000 | 0.989 ± 0.001 | 0.985 ± 0.005 | 0.984 ± 0.001 | 0.983 ± 0.003 |
| M-drift, maintained by signal | 0.99997 ± 0.00003 | 0.99986 ± 0.00000 | 0.989 ± 0.001 | 0.985 ± 0.005 | 0.984 ± 0.001 | 0.983 ± 0.003 |
| M-per, maintained on a schedule | 0.99997 ± 0.00003 | 0.99985 ± 0.00001 | 0.989 ± 0.001 | 0.987 ± 0.002 | 0.984 ± 0.001 | 0.987 ± 0.001 |

**Table 6.24 — SC6: the seven hypotheses**

| Hypothesis | Estimate and 95% interval | Interval that matches the test | p, adjusted | p, sign-flip | Trimmed mean and 95% interval | Outcome | Holds over all six |
|---|---:|---:|---:|---:|---:|---:|---:|
| H1: cost of stale rules | −0.00003 [−0.00006, −0.00001] | [−0.00007, +0.00000] (98.8%) | 0.059 | 0.015 | −0.00001 [−0.00003, +0.00000] | not shown | – |
| HR: gain of maintenance | 0 in every seed | – | – | – | – | not evaluable | – |
| H2: withdrawing minus adding | 0 in every seed | – | – | – | – | not evaluable | – |
| H3: signal minus schedule | +0.00001 [−0.00000, +0.00002] | – | – | – | – | not evaluable | – |
| H5: maintained hybrid minus detector | +0.00002 [+0.00001, +0.00003] | [+0.00001, +0.00003] (99%) | 0.002 | 0.001 | +0.00001 [−0.00001, +0.00003] | positive | yes |
| H2m: withdrawing minus adding, in MCSC | 0 in every seed | – | – | – | – | not evaluable | – |
| H3m: signal minus schedule, in MCSC | −0.00394 [−0.00581, −0.00208] | – | – | – | – | not evaluable | – |

**What this says.** The detector makes almost no mistake, before or after the change. The signal never fired, so signal-timed maintenance never took place. The schedule maintained as always, which raised correct rule coverage by 0.004. The result for H5 is *positive*, but its size is meaningless: 0.00002 MCC, less than one row in 80,000.

> No core pattern is assigned: the drift signal did not lead to maintenance.

> H1: not shown (-3e-05, 95% interval [-6e-05, -7e-06]; the interval that matches the test, 98.8%, is [-7e-05, +8e-07]).

> H5: positive (+2e-05, 95% interval [+9e-06, +3e-05]; the interval that matches the test, 99%, is [+6e-06, +3e-05]).

> H5 then describes rules that were not maintained after the boundary.

> H5, positive, was shown on the one stream of SC6. The further streams cannot confirm it, because on all of them the rules were mostly not maintained (+1e-04, 95% interval [-8e-05, +4e-04]).

A stream on which everybody is nearly perfect cannot tell the arms apart. SC6 says little about rules, for or against them. The chance of at least one false claim over six scenarios could reach 0.81.

### 6.8.7 SC7: the design of SC4 on a second dataset

From row 40,000 on, password guessing against an SSH server appears as a new attack.

**Figure 6.10 — SC7: detection along the stream (as Figure 6.4)**

![Step chart of MCC. All four arms fall together to 0.86 at the boundary, return to about 0.98 one window later and to 1.00 from row 60,000 on. The lines lie on top of each other](figures/res-windows-sc7.svg)

**Table 6.25 — SC7: detection and coverage before and after the change (mean of 40 seeds ± half of the 95% interval)**

| Arm | MCC before | MCC after | Rows decided by rules, before | after | MCSC before | after |
|---|---:|---:|---:|---:|---:|---:|
| N, detector alone | 0.99999 ± 0.00001 | 0.98865 ± 0.00148 | 0 | 0 | 0 | 0 |
| F, frozen rules | 0.99990 ± 0.00006 | 0.98859 ± 0.00149 | 0.994 ± 0.001 | 0.969 ± 0.001 | 0.990 ± 0.001 | 0.866 ± 0.001 |
| M-drift, maintained by signal | 0.99990 ± 0.00006 | 0.98862 ± 0.00149 | 0.994 ± 0.001 | 0.984 ± 0.002 | 0.990 ± 0.001 | 0.943 ± 0.007 |
| M-per, maintained on a schedule | 0.99990 ± 0.00006 | 0.98866 ± 0.00148 | 0.994 ± 0.001 | 0.980 ± 0.002 | 0.990 ± 0.001 | 0.924 ± 0.009 |

**Table 6.26 — SC7: the seven hypotheses**

| Hypothesis | Estimate and 95% interval | Interval that matches the test | p, adjusted | p, sign-flip | Trimmed mean and 95% interval | Outcome | Holds over all six |
|---|---:|---:|---:|---:|---:|---:|---:|
| H1: cost of stale rules | −0.00004 [−0.00007, −0.00001] | [−0.00007, +0.00000] (98.8%) | 0.066 | 0.017 | −0.00003 [−0.00005, −0.00001] | not shown | – |
| HR: gain of maintenance | +0.00003 [−0.00002, +0.00007] | [−0.00003, +0.00009] (98.8%) | 0.517 | 0.289 | +0.00001 [−0.00004, +0.00005] | not shown | – |
| H2: withdrawing minus adding | −0.00002 [−0.00006, +0.00002] | [−0.00007, +0.00004] (98.8%) | 0.517 | 0.394 | −0.00001 [−0.00005, +0.00004] | not shown | – |
| H3: signal minus schedule | −0.00004 [−0.00007, −0.00000] | [−0.00008, +0.00000] (98%) | <0.001 | <0.001 | −0.00003 [−0.00005, −0.00001] | equivalent | yes |
| H5: maintained hybrid minus detector | −0.00003 [−0.00006, +0.00000] | [−0.00007, +0.00001] (98.8%) | 0.252 | 0.078 | −0.00002 [−0.00006, +0.00003] | not shown | – |
| H2m: withdrawing minus adding, in MCSC | −0.07649 [−0.08331, −0.06966] | [−0.08435, −0.06862] (97.5%) | <0.001 | <0.001 | −0.07979 [−0.08663, −0.07295] | negative | yes |
| H3m: signal minus schedule, in MCSC | +0.01843 [+0.00919, +0.02767] | [+0.01073, +0.02613] (90%) | <0.001 | <0.001 | +0.01677 [+0.00792, +0.02561] | equivalent, small difference | yes |

**What this says.** The new attack causes a sharp drop, as in SC4. But the four arms fall and recover together. No cost of rules and no gain of maintenance was shown in detection; the estimates are below 0.0001. Maintenance does gain in coverage: maintained rules decide 98.4% of the rows, frozen ones 96.9%, since new rules for the new attack are added.

> Pattern C. Under these drifts, rule-layer staleness did not measurably cost detection beyond the cost of fusion itself. Maintenance made no measurable difference.

> The maintained hybrid was not measurably different from the detector alone (-3e-05, 95% interval [-6e-05, +4e-06]; the interval that matches the test, 98.8%, is [-7e-05, +1e-05]).

**The design of SC4 therefore did not give the result of SC4 on the second dataset.** The reason seems simple: the old rules of SC7 do not cover this attack at all, so they cannot misjudge it (§6.19.1, exploratory). The signal was slightly better than the schedule in correct rule coverage, by 0.018. The interval of this difference excludes zero, and it is smaller than the margin; the further streams did not confirm the advantage itself (§6.15.2). With six other new attacks in the same place, the cost ranges from none to 0.113 (§6.15.3). The chance of at least one false claim over six scenarios could reach 0.81.

---

## 6.9 All scenarios side by side

**Table 6.27 — Outcome of every hypothesis in every scenario (estimate in MCC; H2m and H3m in MCSC)**

|  | SC1 | SC2 | SC3 | SC4 | SC5 | SC6 | SC7 |
|---|---|---|---|---|---|---|---|
| H1 | positive, +0.0027 | positive, +0.0236 | not shown, +0.0005 | positive, +0.0617 | not shown, −0.0029 | not shown, −0.0000 | not shown, −0.0000 |
| HR | positive, +0.0031 | positive, +0.0157 | not evaluable | positive, +0.0593 | not shown, +0.0009 | not evaluable | not shown, +0.0000 |
| H2 | positive, +0.0019 | negative, −0.0058 | not evaluable | positive, +0.0154 | not shown, −0.0009 | not evaluable | not shown, −0.0000 |
| H3 | equivalent, +0.0001 | equivalent, +0.0019 | not evaluable | equivalent, +0.0003 | equivalent, +0.0000 | not evaluable | equivalent, −0.0000 |
| H5 | negative, −0.0012 | negative, −0.0100 | negative, −0.0020 | negative, −0.0040 | positive, +0.0053 | positive, +0.0000 | not shown, −0.0000 |
| H2m | negative, −0.0601 | not shown, −0.0236 | not evaluable | negative, −0.3778 | negative, −0.0688 | not evaluable | negative, −0.0765 |
| H3m | equivalent, −0.0035 | equivalent, seed-dependent, −0.0052 | not evaluable | superior, +0.0626 | equivalent, −0.0009 | not evaluable | equivalent, small difference, +0.0184 |
| **Pattern** | **B** (exploratory) | **B** | **none** | **B** | **C** | **none** | **C** |

*Estimates in MCC; H2m and H3m in correct rule coverage. SC1 is exploratory. The tests of single scenarios are not adjusted across scenarios: the chance of at least one false claim over six could reach 0.81.*

**Figure 6.11 — The five hypotheses on detection, all scenarios and both syntheses (difference in MCC with 95% interval; hollow: not evaluable; light blue: exploratory; grey band: margin of equivalence; the syntheses are not adjusted)**

![Five panels with one point and interval per scenario. H1 and HR are clearly above zero in SC2 and SC4 and near zero elsewhere. H2 is below zero in SC2 and above it in SC4. H3 lies on zero everywhere. H5 is slightly below zero in SC1 to SC4 and slightly above in SC5. The intervals of both syntheses include zero. They are wide, except for H3, where they are very narrow](figures/res-hypotheses-mcc.svg)

**Figure 6.12 — The two hypotheses on correct rule coverage (as Figure 6.11, difference in MCSC)**

![Two panels. H2m is far below zero in SC4 at minus 0.38 and moderately below in SC1, SC5 and SC7. H3m lies near zero, except in SC4 with plus 0.06](figures/res-hypotheses-mcsc.svg)

Three things stand out.

1. **The cost of stale rules is not a general cost.** It was shown in SC2 and SC4, and in the exploratory SC1. It was not shown in SC3, SC5, SC6 and SC7.
2. **Maintenance helped where stale rules had done harm,** in SC2 and SC4, and in the exploratory SC1. In SC5 and SC7, where no cost was shown, no gain was shown either. In SC3 and SC6 its gain could not be tested.
3. **Even maintained rules did not reach the detector alone** in SC2 and SC4, nor in the exploratory SC1. In SC5 the hybrid was ahead, which the further streams did not confirm. In SC3 it was behind, and in SC6 ahead by a meaningless amount; in these two, the rules were in fact hardly maintained or not at all.

**The spread over the seeds.** The protocol expected that the seeds of one scenario might fall into groups, and asks for the values of all seeds (Figure 6.13). They do. In SC4 the cost is about 0.11 in 22 seeds and near zero in 14, with 4 in between. The mean of 0.062 describes hardly any single run. A reader should take it as "in about half of the runs a large cost, in the others little or none".

**Where the checks disagree with the test.** All tables of hypotheses give the p-value of the sign-flip test and the trimmed mean beside the planned test. On the original data the sign-flip test agrees everywhere. The trimmed means keep the direction of H1, HR, H2 and H5 in SC2 and SC4, and their intervals exclude zero there. They differ in these cases:

- *SC1, H1:* the trimmed mean of the cost is zero. A few seeds carry it.
- *SC4, H3:* the trimmed mean is −0.0012 [−0.0018, −0.0006], a small advantage of the schedule, where the mean is +0.0003 with an interval that includes zero. *SC2, H3:* the mean favours the signal by 0.0019; the interval of the trimmed mean, −0.0001 to 0.0024, includes zero. Equivalence holds in both.
- *SC5, H1 and HR* (both "not shown"): the mean of H1 is −0.0029 with a 95% interval that excludes zero, a gain through old rules; that of the trimmed mean includes zero. For HR it is the reverse, +0.0017 [0.0002, 0.0032].
- *SC6, H5,* and *SC1, H3m:* differences without any practical size.

On the corrected data, the main disagreement is in SC4 (§6.15.1).

**Figure 6.13 — The values of all 40 seeds for H1 and HR in every scenario (difference in MCC; line: mean)**

![Two strip charts. In SC4 the dots form one group near zero and one near 0.11, in SC2 groups near 0, 0.02, 0.04 and 0.12. In SC1 and SC5 the dots reach up to about 0.02 to either side. In SC3, SC6 and SC7 they lie close to zero](figures/res-seeds.svg)

---

## 6.10 The synthesis over the scenarios

The synthesis asks whether the scenarios together support one general statement. Its rules were fixed in advance (§4.12.5). For a direction, the pooled interval must exclude zero, all scenarios but one at most must point the same way, and none may clearly point the other way. **No result in this part is adjusted.**

**Table 6.28 — The synthesis over SC2 to SC7 (not adjusted)**

| Hypothesis | Pooled estimate and 95% interval | 90% interval, used by the rule | τ | I² | 95% prediction interval | Scenarios pooled | Result |
|---|---:|---:|---:|---:|---:|---:|---:|
| H1: cost of stale rules | +0.0128 [−0.0130, +0.0386] | – | 0.0236 | 100% | [−0.058, +0.084] | 6 | misses its rule |
| HR: gain of maintenance | +0.0180 [−0.0254, +0.0615] | – | 0.0264 | 100% | [−0.110, +0.146] | 4 | misses its rule |
| H2: withdrawing minus adding | +0.0021 [−0.0123, +0.0165] | – | 0.0088 | 99% | [−0.041, +0.045] | 4 | misses its rule |
| H3: signal minus schedule | −0.0000 [−0.0001, +0.0000] | [−0.0001, +0.0000] | 0.0000 | 0% | [−0.000, +0.000] | 4 | meets its rule |
| H5: maintained hybrid minus detector | −0.0017 [−0.0069, +0.0035] | – | 0.0048 | 100% | [−0.016, +0.013] | 6 | misses its rule |
| H2m: withdrawing minus adding, in MCSC | −0.1369 [−0.3958, +0.1220] | – | 0.1624 | 100% | [−0.919, +0.645] | 4 | misses its rule |
| H3m: signal minus schedule, in MCSC | +0.0179 [−0.0306, +0.0664] | [−0.0179, +0.0538] | 0.0294 | 97% | [−0.124, +0.160] | 4 | misses its rule |

**Table 6.29 — The same over SC2 to SC5 alone (not adjusted)**

| Hypothesis | Pooled estimate and 95% interval | 90% interval, used by the rule | τ | I² | 95% prediction interval | Scenarios pooled | Result |
|---|---:|---:|---:|---:|---:|---:|---:|
| H1: cost of stale rules | +0.0199 [−0.0268, +0.0666] | – | 0.0286 | 100% | [−0.118, +0.158] | 4 | misses its rule |
| HR: gain of maintenance | +0.0245 [−0.0504, +0.0993] | – | 0.0294 | 98% | – | 3 | misses its rule |
| H2: withdrawing minus adding | +0.0028 [−0.0246, +0.0302] | – | 0.0108 | 98% | – | 3 | misses its rule |
| H3: signal minus schedule | +0.0006 [−0.0020, +0.0032] | [−0.0012, +0.0024] | 0.0008 | 62% | – | 3 | meets its rule |
| H5: maintained hybrid minus detector | −0.0026 [−0.0126, +0.0073] | – | 0.0061 | 99% | [−0.032, +0.027] | 4 | misses its rule |
| H2m: withdrawing minus adding, in MCSC | −0.1570 [−0.6366, +0.3225] | – | 0.1927 | 100% | – | 3 | misses its rule |
| H3m: signal minus schedule, in MCSC | +0.0181 [−0.0754, +0.1116] | [−0.0453, +0.0815] | 0.0367 | 98% | – | 3 | misses its rule |

*τ is the spread between the scenarios, and I² the share of all variation that is due to it. The prediction interval says where a further scenario of this kind could lie. With so few scenarios it is very wide, and with three the protocol does not report it. For H5, two of the scenarios (SC3 and SC6) describe rules that were mostly not maintained after the change.*

> Core patterns by scenario: SC1 (exploratory) B, SC2 B, SC3 none, SC4 B, SC5 C, SC6 none, SC7 C.

> Heterogeneous or inconclusive: H1 misses its rule (+0.013, 95% interval [-0.013, +0.039]); HR misses its rule (+0.018, 95% interval [-0.025, +0.062]). There is no general headline. The results of each scenario are the result. This is not evidence of no effect.

In plain words: the study does **not** support the sentence "stale rules cost detection" as a general statement, and not its opposite either. In two confirmatory scenarios the cost is clear, in four it was not shown. The average over them is not established (not adjusted).

**Signal or schedule.** Here alone, the synthesis meets its rule: the mean difference lies within the margin (not adjusted):

> Timing rule maintenance by the supervised drift signal gave no benefit as large as 0.03 MCC over a fixed schedule, in line with much of the model-retraining literature, on average across the pooled streams (CIC-IDS2017: SC2, SC4; APPRAISE: SC5; CSE-CIC-IDS2018: SC7); but in the other measure: whether signal-timed and scheduled maintenance are equivalent within ±0.05 in class-balanced correct rule coverage is heterogeneous or inconclusive (+0.018, 90% interval [-0.018, +0.054]: the 90% interval of the synthesis leaves the margin; the estimate leaves the margin, or its 90% interval twice the margin, in SC4; one of the two was better by its own test in SC4). For H3: In a pooled scenario without an outlying seed, up to 7.2% of all seeds could behave differently without one having been seen. Trivial, because maintenance showed no measurable gain there: SC5.

This adds little to the single scenarios. The estimate is close to zero because SC7, with its tiny spread, carries nearly all the weight, and there maintenance gained nothing that could be measured. Without the second dataset it is +0.0006 [−0.0020, +0.0032], still far inside the margin of ±0.03 (not adjusted). Only SC2 and SC4, in which maintenance gained something, say something about the best time for it. The program states a further limit: SC7 showed the equivalence on its own stream, but its further streams did not confirm it, so no wider claim rests on it. For correct rule coverage the rule is missed, because the signal was better in SC4.

**The other hypotheses** (not adjusted). Withdrawing or adding: positive in SC4, negative in SC2, so no general answer. Rules or no rules (H5): slightly negative on average, but not established.

### 6.10.1 Does the choice of scenarios matter?

**Table 6.30 — Every synthesis: pooled estimate with 95% interval (not adjusted; three decimals)**

| Scenarios pooled | H1 | HR | H2 | H3 | H5 | H2m | H3m |
|---|---:|---:|---:|---:|---:|---:|---:|
| SC2 to SC7 (primary) | +0.013 [−0.013, +0.039] | +0.018 [−0.025, +0.062] | +0.002 [−0.012, +0.016] | −0.000 [−0.000, +0.000] | −0.002 [−0.007, +0.003] | −0.137 [−0.396, +0.122] | +0.018 [−0.031, +0.066] |
| SC2 to SC5 | +0.020 [−0.027, +0.067] | +0.024 [−0.050, +0.099] | +0.003 [−0.025, +0.030] | +0.001 [−0.002, +0.003] | −0.003 [−0.013, +0.007] | −0.157 [−0.637, +0.323] | +0.018 [−0.075, +0.112] |
| with SC1 added | +0.011 [−0.010, +0.032] | +0.015 [−0.015, +0.045] | +0.002 [−0.008, +0.012] | −0.000 [−0.000, +0.000] | −0.002 [−0.006, +0.003] | −0.122 [−0.302, +0.059] | +0.013 [−0.021, +0.048] |
| without SC2 | +0.011 [−0.023, +0.044] | +0.019 [−0.064, +0.103] | +0.005 [−0.018, +0.027] | −0.000 [−0.000, +0.000] | −0.000 [−0.004, +0.004] | −0.175 [−0.613, +0.264] | +0.026 [−0.054, +0.106] |
| without SC3 | +0.016 [−0.018, +0.049] | +0.018 [−0.025, +0.062] | +0.002 [−0.012, +0.016] | −0.000 [−0.000, +0.000] | −0.002 [−0.009, +0.005] | −0.137 [−0.396, +0.122] | +0.018 [−0.031, +0.066] |
| without SC4 | −0.000 [−0.000, +0.000] | +0.005 [−0.016, +0.025] | −0.002 [−0.009, +0.005] | +0.000 [−0.002, +0.003] | −0.001 [−0.008, +0.005] | −0.058 [−0.128, +0.012] | +0.004 [−0.027, +0.035] |
| without SC5 | +0.016 [−0.016, +0.049] | +0.024 [−0.052, +0.100] | +0.003 [−0.024, +0.030] | +0.001 [−0.002, +0.003] | −0.003 [−0.008, +0.002] | −0.159 [−0.634, +0.315] | +0.025 [−0.060, +0.109] |
| without SC6 | +0.016 [−0.018, +0.049] | +0.018 [−0.025, +0.062] | +0.002 [−0.012, +0.016] | −0.000 [−0.000, +0.000] | −0.002 [−0.009, +0.005] | −0.137 [−0.396, +0.122] | +0.018 [−0.031, +0.066] |
| without SC7 | +0.016 [−0.018, +0.049] | +0.024 [−0.050, +0.099] | +0.003 [−0.025, +0.030] | +0.001 [−0.002, +0.003] | −0.002 [−0.009, +0.005] | −0.157 [−0.637, +0.323] | +0.018 [−0.075, +0.112] |
| corrected data for SC2 to SC4 | +0.008 [−0.008, +0.024] | +0.010 [−0.011, +0.031] | −0.006 [−0.026, +0.013] | +0.001 [−0.002, +0.003] | −0.001 [−0.006, +0.004] | −0.142 [−0.426, +0.142] | +0.007 [−0.016, +0.030] |
| further streams for SC5 to SC7 | +0.013 [−0.012, +0.039] | +0.018 [−0.026, +0.062] | +0.002 [−0.012, +0.017] | +0.000 [−0.001, +0.002] | −0.002 [−0.007, +0.002] | −0.123 [−0.399, +0.154] | +0.017 [−0.030, +0.065] |

**Figure 6.14 — Every synthesis beside the primary one (pooled difference in MCC with 95% interval, not adjusted; black: primary; grey band: margin of H3)**

![Five panels with eleven syntheses each. All intervals for H1, HR, H2 and H5 include zero. Without SC4, those for H1 and HR shrink towards zero. H3 lies inside the margin in every line](figures/res-sensitivity.svg)

No choice of scenarios gives H1, HR, H2 or H5 a general direction, and none takes H3 out of its margin (not adjusted). What looks like a cost on average rests mostly on SC4: without it, the pooled cost is close to zero, although SC2 with its cost of 0.024 is still among the scenarios. The reason is that SC6 and SC7 then take nearly all the weight; with another spread between the scenarios, which fits the data almost as well, the estimate is +0.003 [−0.009, +0.015] (§6.19.4). H3m meets its rule in two of the other syntheses, without SC4 and with the corrected data. The fixed sentence on the corrected data reads:

> The synthesis with SC2, SC3, SC4 on the corrected data: pattern none (original: none). It differs: H3m meets its rule, instead of: misses its rule.

---
## 6.11 Secondary results

Everything in §§6.11 to 6.13 is an estimate with a 95% interval. There are no tests, the intervals are not adjusted for their number, and nothing here may stand above a result of §§6.8 to 6.10. All values of SC1 are exploratory.

### 6.11.1 What happened to the rules (RQ1)

For each rule and each window of 5,000 rows, the study asks two questions afterwards. Is the rule *valid*, that is, right often enough (80% for attack rules, 98% for benign rules)? And is it *faithful*, that is, does it agree with the detector in at least 90% of its rows? If the rows do not suffice for an answer, the rule is *undecided*. Below 25 rows nothing is said.

**Figure 6.15 — States of the rules along the stream (share of the active rules; means of 40 seeds; above: frozen; below: maintained by signal)**

![Fourteen small area charts. Most of the area is blue, valid. Red, invalid, appears after the boundary with frozen rules in SC4 throughout, as a thinner band in SC2, in SC1 now and then, and not at all in SC3, SC6 and SC7. With maintenance, the red in SC4 ends after about 20,000 rows; in SC5, red appears that frozen rules do not show](figures/res-rule-states.svg)

**Table 6.31 — States of the rules: share of the pairs of rule and window in each seed, averaged over the seeds, and share of the rules' decisions that invalid rules made**

| Scenario | Arm | valid, faithful | valid, unfaithful | invalid, faithful | invalid, unfaithful | undecided | too few rows | Decisions by invalid rules |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| SC1 | F, before | 91.2% | 0.0% | 0.0% | 0.0% | 1.5% | 7.2% | 0.0% |
|  | F, after | 72.8% | 0.0% | 0.0% | 4.4% | 15.6% | 7.2% | 0.5% |
|  | M-drift, after | 82.7% | 0.0% | 0.0% | 1.1% | 9.7% | 6.6% | 0.1% |
|  | M-per, after | 75.8% | 0.0% | 0.0% | 0.8% | 14.2% | 9.2% | 0.1% |
| SC2 | F, before | 76.2% | 0.0% | 0.0% | 0.0% | 16.3% | 7.5% | 0.0% |
|  | F, after | 70.3% | 0.0% | 1.6% | 1.7% | 18.7% | 7.7% | 6.7% |
|  | M-drift, after | 67.1% | 0.0% | 0.4% | 0.2% | 20.6% | 11.7% | 1.9% |
|  | M-per, after | 65.1% | 0.0% | 0.6% | 0.2% | 21.0% | 13.1% | 2.2% |
| SC3 | F, before | 70.7% | 0.0% | 0.0% | 0.0% | 0.8% | 28.5% | 0.0% |
|  | F, after | 69.1% | 0.0% | 0.0% | 0.0% | 2.4% | 28.5% | 0.0% |
|  | M-drift, after | 69.2% | 0.0% | 0.0% | 0.0% | 2.5% | 28.3% | 0.0% |
|  | M-per, after | 65.8% | 0.0% | 0.0% | 0.1% | 11.3% | 22.8% | 0.0% |
| SC4 | F, before | 88.8% | 0.0% | 0.0% | 0.0% | 10.4% | 0.8% | 0.0% |
|  | F, after | 57.3% | 0.0% | 21.8% | 0.0% | 20.0% | 0.8% | 82.3% |
|  | M-drift, after | 72.9% | 0.0% | 4.5% | 0.0% | 20.8% | 1.8% | 24.3% |
|  | M-per, after | 70.9% | 0.0% | 4.6% | 0.0% | 14.4% | 10.2% | 27.5% |
| SC5 | F, before | 50.0% | 0.0% | 1.2% | 0.0% | 30.1% | 18.7% | 0.0% |
|  | F, after | 52.3% | 0.1% | 0.0% | 0.0% | 27.7% | 20.0% | 0.0% |
|  | M-drift, after | 48.9% | 0.1% | 5.9% | 0.7% | 27.2% | 17.2% | 1.3% |
|  | M-per, after | 51.8% | 0.1% | 1.8% | 0.4% | 25.7% | 20.2% | 1.2% |
| SC6 | F, before | 98.3% | 0.0% | 0.0% | 0.0% | 1.7% | 0.0% | 0.0% |
|  | F, after | 99.7% | 0.0% | 0.0% | 0.0% | 0.3% | 0.0% | 0.0% |
|  | M-drift, after | 99.7% | 0.0% | 0.0% | 0.0% | 0.3% | 0.0% | 0.0% |
|  | M-per, after | 87.8% | 0.0% | 0.0% | 0.0% | 4.9% | 7.4% | 0.0% |
| SC7 | F, before | 83.3% | 0.0% | 0.0% | 0.0% | 16.6% | 0.1% | 0.0% |
|  | F, after | 83.3% | 0.0% | 0.0% | 0.0% | 16.6% | 0.1% | 0.0% |
|  | M-drift, after | 77.4% | 0.0% | 0.0% | 0.0% | 16.2% | 6.4% | 0.0% |
|  | M-per, after | 78.1% | 0.0% | 0.0% | 0.0% | 15.7% | 6.2% | 0.0% |

**Outside SC5, most rules stay valid.** In SC3, SC6 and SC7, no frozen rule was ever found invalid, although the traffic changed.

**In SC4 a single failed rule per seed, on average, is enough.** After the change, about one frozen rule in five is invalid. But it is the rule that covers most of the traffic: invalid rules make 82% of all decisions of the rule layer. With maintenance by signal it is still 24%, since the rule stays in force until its failure has been proved.

**Invalid does not mean unfaithful.** In SC4 the invalid rules agree with the detector in at least nine rows out of ten, and still fail the bar. Agreement with the detector would therefore not have revealed them. Labels did.

**An unfavourable result in SC5:** maintenance made the rule layer slightly *less* valid there. After the change, frozen rules that were invalid made 0.0% of the decisions; with maintenance it was 1.3%. Some of the rules that were added passed the gate and turned invalid later. (Frozen rules did fail in SC5 as well, 40 of 198, but in a window before the change, and they decided almost no rows.)

**Table 6.32 — The life of the rules, all 40 seeds together (medians, with the number of cases in brackets)**

| Scenario | Arm | Periods of activity | Ever known to be invalid | Of these, never withdrawn | Rows until known to be invalid | Rows from then to withdrawal | Withdrawn for failing | Replaced or merged |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| SC1 | F | 169 | 18.3% | 100.0% | 64,999 (31) | – | 0 | 0 |
|  | M-drift | 284 | 10.9% | 0.0% | 64,999 (31) | −3,208 (31) | 30 | 68 |
|  | M-per | 378 | 7.9% | 0.0% | 64,999 (30) | 132 (30) | 33 | 116 |
| SC2 | F | 206 | 7.3% | 100.0% | 54,999 (15) | – | 0 | 0 |
|  | M-drift | 438 | 3.4% | 0.0% | 54,999 (15) | 20,512 (15) | 13 | 81 |
|  | M-per | 584 | 2.9% | 5.9% | 49,999 (17) | 12,460 (16) | 13 | 207 |
| SC3 | F | 240 | 0.0% | – | – | – | 0 | 0 |
|  | M-drift | 248 | 0.0% | – | – | – | 0 | 7 |
|  | M-per | 687 | 0.9% | 0.0% | 42,184 (6) | −2,186 (6) | 12 | 313 |
| SC4 | F | 186 | 21.5% | 100.0% | 49,999 (40) | – | 0 | 0 |
|  | M-drift | 324 | 12.3% | 0.0% | 49,999 (40) | 10,352 (40) | 37 | 32 |
|  | M-per | 411 | 10.5% | 0.0% | 49,999 (43) | 10,311 (43) | 37 | 74 |
| SC5 | F | 198 | 20.2% | 100.0% | 74,999 (40) | – | 0 | 0 |
|  | M-drift | 516 | 24.4% | 15.1% | 74,999 (126) | 58,392 (107) | 110 | 206 |
|  | M-per | 444 | 28.6% | 39.4% | 70,060 (127) | 23,545 (77) | 70 | 160 |
| SC6 | F | 174 | 0.0% | – | – | – | 0 | 0 |
|  | M-drift | 174 | 0.0% | – | – | – | 0 | 0 |
|  | M-per | 286 | 0.0% | – | – | – | 0 | 50 |
| SC7 | F | 206 | 0.0% | – | – | – | 0 | 0 |
|  | M-drift | 333 | 0.0% | – | – | – | 0 | 56 |
|  | M-per | 367 | 0.0% | – | – | – | 1 | 92 |

*A "period of activity" begins when a rule enters the layer and ends when it leaves it. "Known to be invalid" is counted from the start of the stream, at the row where the last label of the window has arrived. A negative number in the next column means that maintenance withdrew the rule before that.*

**How long a bad rule stays.** In SC4, maintenance by signal withdrew the failed rule a median of 10,352 rows after its failure could be known. A check needs 10,000 rows of evidence with their labels, which takes about 15,000 rows. It had begun some 4,650 rows before the failure could be known, because the detector had been updated. In SC5, the median is 58,392 rows, and 15.1% of the failed rules were never withdrawn: failing in one window is not the same as failing over 10,000 rows.

**Withdrawn although valid.** With maintenance by signal, most rules that left the layer were not thrown out for failing (190 of 644 were). They were replaced by a new version, or merged with another. SC4 is the exception: 37 of 69 were withdrawn for failing. In SC5, a rule was also taken out of force in 4 cases (3 on the schedule) because a better rule of the other class covered the same rows; the table leaves these out. With maintenance by signal, no rule of the constructed scenarios was withdrawn *for failing* that had been valid in the window before. In SC5 it happened to 18 of 110.

Table 6.33 shows how often the detector was updated, and Table 6.34 what maintenance did. In the constructed scenarios, the signal led to two maintenance steps at most, and the schedule always to four.

**Table 6.33 — The detector: updates in the whole stream, and rules at the start (means of 40 seeds)**

| Scenario | Updates per seed | Rows from the change to the first update after it | Rules at the start |
|---|---:|---:|---:|
| SC1 | 2.00 | 6,771 (in 40 seeds) | 4.22 |
| SC2 | 2.00 | 5,670 (in 40 seeds) | 5.15 |
| SC3 | 0.10 | 48,871 (in 2 seeds) | 6.00 |
| SC4 | 2.00 | 5,319 (in 40 seeds) | 4.65 |
| SC5 | 10.35 | 21,070 (in 40 seeds) | 4.95 |
| SC6 | 0.00 | none | 4.35 |
| SC7 | 2.00 | 5,383 (in 40 seeds) | 5.15 |

**Table 6.34 — What maintenance did (mean number per seed over the whole stream)**

| Scenario | Arm | Opportunities | Completed | Candidates tested | Rules added | Refined | Withdrawn for failing | Reactivated | Confidences refreshed | Detector changed during it |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SC1 | M-drift | 2.00 | 2.00 | 13.15 | 2.50 | 1.45 | 0.75 | 0.00 | 5.78 | 0.00 |
|  | M-per | 4.00 | 4.00 | 23.52 | 4.38 | 2.17 | 0.82 | 0.30 | 14.75 | 0.97 |
| SC2 | M-drift | 2.00 | 2.00 | 13.50 | 4.90 | 1.88 | 0.33 | 0.05 | 8.62 | 0.00 |
|  | M-per | 4.00 | 4.00 | 26.25 | 6.55 | 4.03 | 0.33 | 0.95 | 17.60 | 0.82 |
| SC3 | M-drift | 0.10 | 0.07 | 0.47 | 0.12 | 0.07 | 0.00 | 0.00 | 0.23 | 0.00 |
|  | M-per | 4.00 | 4.00 | 30.65 | 6.45 | 5.67 | 0.30 | 0.50 | 18.25 | 0.00 |
| SC4 | M-drift | 2.00 | 2.00 | 10.00 | 2.90 | 0.60 | 0.93 | 0.05 | 6.75 | 0.00 |
|  | M-per | 4.00 | 4.00 | 21.35 | 4.55 | 1.62 | 0.93 | 0.17 | 18.43 | 0.97 |
| SC5 | M-drift | 10.10 | 10.07 | 43.67 | 4.15 | 3.00 | 2.75 | 1.65 | 38.85 | 3.38 |
|  | M-per | 12.00 | 12.00 | 45.77 | 3.55 | 2.25 | 1.75 | 0.90 | 42.60 | 2.95 |
| SC6 | M-drift | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
|  | M-per | 4.00 | 4.00 | 26.65 | 3.95 | 0.70 | 0.00 | 0.17 | 18.00 | 0.00 |
| SC7 | M-drift | 2.00 | 2.00 | 14.97 | 2.65 | 1.05 | 0.00 | 0.05 | 9.62 | 0.00 |
|  | M-per | 4.00 | 4.00 | 27.50 | 3.85 | 1.43 | 0.03 | 0.20 | 19.77 | 1.00 |

### 6.11.2 Which errors change

**Table 6.35 — Kinds of error after the change (means of 40 seeds)**

| Scenario | Arm | Recall | Precision | F1 | PR-AUC | False alarms per benign row |
|---|---|---:|---:|---:|---:|---:|
| SC1 | N | 0.9948 | 0.9811 | 0.9879 | 0.9988 | 0.213% |
|  | F | 0.9937 | 0.9747 | 0.9840 | 0.9934 | 0.290% |
|  | M-drift | 0.9920 | 0.9818 | 0.9868 | 0.9936 | 0.205% |
|  | M-per | 0.9924 | 0.9812 | 0.9868 | 0.9931 | 0.212% |
| SC2 | N | 0.9726 | 0.9912 | 0.9818 | 0.9954 | 0.096% |
|  | F | 0.9285 | 0.9906 | 0.9572 | 0.9927 | 0.100% |
|  | M-drift | 0.9566 | 0.9895 | 0.9725 | 0.9907 | 0.115% |
|  | M-per | 0.9531 | 0.9897 | 0.9708 | 0.9910 | 0.112% |
| SC3 | N | 0.9993 | 0.9969 | 0.9981 | 0.9999 | 0.034% |
|  | F | 0.9979 | 0.9947 | 0.9963 | 0.9999 | 0.060% |
|  | M-drift | 0.9979 | 0.9946 | 0.9963 | 0.9999 | 0.060% |
|  | M-per | 0.9990 | 0.9942 | 0.9966 | 0.9996 | 0.065% |
| SC4 | N | 0.9346 | 0.9944 | 0.9636 | 0.9807 | 0.058% |
|  | F | 0.8280 | 0.9934 | 0.9003 | 0.9760 | 0.064% |
|  | M-drift | 0.9279 | 0.9940 | 0.9598 | 0.9753 | 0.063% |
|  | M-per | 0.9271 | 0.9944 | 0.9595 | 0.9763 | 0.059% |
| SC5 | N | 0.9735 | 0.9706 | 0.9717 | 0.9967 | 0.369% |
|  | F | 0.9757 | 0.9763 | 0.9756 | 0.9972 | 0.299% |
|  | M-drift | 0.9821 | 0.9714 | 0.9765 | 0.9967 | 0.360% |
|  | M-per | 0.9824 | 0.9711 | 0.9765 | 0.9963 | 0.363% |
| SC6 | N | 1.0000 | 0.9997 | 0.9999 | 1.0000 | 0.003% |
|  | F | 1.0000 | 0.9998 | 0.9999 | 0.9997 | 0.003% |
|  | M-drift | 1.0000 | 0.9998 | 0.9999 | 0.9997 | 0.003% |
|  | M-per | 1.0000 | 0.9998 | 0.9999 | 0.9996 | 0.003% |
| SC7 | N | 0.9799 | 0.9997 | 0.9897 | 0.9931 | 0.003% |
|  | F | 0.9798 | 0.9998 | 0.9897 | 0.9854 | 0.003% |
|  | M-drift | 0.9799 | 0.9996 | 0.9897 | 0.9853 | 0.004% |
|  | M-per | 0.9800 | 0.9997 | 0.9897 | 0.9856 | 0.003% |

**In SC2 and SC4, stale rules let attacks through.** The share of attacks that are found (*recall*) is lower with frozen rules: 0.828 against 0.935 in SC4. False alarms hardly change. **In SC1 it is the other way round:** frozen rules raise the false alarms from 0.21% to 0.29% of the benign rows, and miss hardly more attacks. Both fit the kind of change: new attacks are missed, and new benign traffic is reported.

### 6.11.3 A measure without a threshold

MCC judges decisions at one threshold. PR-AUC judges how well the scores order the rows, over all thresholds.

**Table 6.36 — The estimands of the hypotheses on PR-AUC instead of MCC (estimates with 95% intervals, no tests)**

| Scenario | H1 | HR | H2 | H3 | H5 |
|---|---:|---:|---:|---:|---:|
| SC1 | +0.0041 [+0.0034, +0.0048] | +0.0002 [−0.0001, +0.0005] | +0.0002 [−0.0000, +0.0005] | +0.0005 [+0.0003, +0.0008] | −0.0051 [−0.0057, −0.0046] |
| SC2 | +0.0027 [+0.0022, +0.0031] | −0.0019 [−0.0023, −0.0016] | +0.0006 [+0.0002, +0.0010] | −0.0003 [−0.0007, +0.0000] | −0.0047 [−0.0054, −0.0040] |
| SC3 | +0.0001 [+0.0001, +0.0002] | +0.0000 [−0.0000, +0.0000] | −0.0000 [−0.0000, +0.0000] | +0.0002 [+0.0001, +0.0004] | −0.0000 [−0.0001, −0.0000] |
| SC4 | +0.0045 [+0.0038, +0.0052] | −0.0007 [−0.0014, +0.0001] | +0.0063 [+0.0053, +0.0074] | −0.0010 [−0.0019, −0.0000] | −0.0054 [−0.0062, −0.0046] |
| SC5 | +0.0030 [+0.0026, +0.0035] | −0.0005 [−0.0008, −0.0002] | −0.0004 [−0.0007, −0.0001] | +0.0004 [+0.0001, +0.0007] | +0.0000 [−0.0004, +0.0004] |
| SC6 | +0.0003 [+0.0001, +0.0004] | 0 in every seed | 0 in every seed | +0.0002 [+0.0001, +0.0002] | −0.0003 [−0.0004, −0.0001] |
| SC7 | +0.0077 [+0.0072, +0.0082] | −0.0000 [−0.0000, −0.0000] | +0.0000 [+0.0000, +0.0000] | −0.0002 [−0.0006, +0.0002] | −0.0077 [−0.0082, −0.0072] |

**This changes the picture.** The hybrid with frozen rules now falls further behind the detector in every scenario, also where MCC showed no cost, though by little everywhere. This cannot simply be called a cost of staleness, since it also happens in SC3, SC6 and SC7, where no frozen rule was ever found invalid. And maintenance shows no gain in any scenario, a small loss in SC2 and SC5, and a tiny one in SC7. And the hybrid is behind the detector alone everywhere except in SC5, where no difference was shown. A likely reason is that rules give the same few scores to thousands of rows, and so spoil their order. The study did not test this.

**The consequence:** the gain of maintenance (HR) is a gain in *decisions at the chosen threshold*. It is not a better ordering of the traffic by suspicion. An analyst who works through a list from the top would not notice it.

### 6.11.4 The total cost of letting rules decide

H1 counts only what is added by the change. The first column here is the whole difference after it.

**Table 6.37 — The total cost of rule authority after the change, and what maintenance changes (differences in MCC with 95% intervals)**

| Scenario | Detector minus frozen rules (N − F) | Detector minus maintained rules (N − M-drift) | M-per minus F |
|---|---:|---:|---:|
| SC1 | +0.0043 [+0.0019, +0.0067] | +0.0012 [+0.0007, +0.0018] | +0.0030 [+0.0013, +0.0047] |
| SC2 | +0.0256 [+0.0147, +0.0366] | +0.0100 [+0.0071, +0.0129] | +0.0138 [+0.0055, +0.0221] |
| SC3 | +0.0020 [+0.0015, +0.0025] | +0.0020 [+0.0015, +0.0025] | +0.0004 [−0.0002, +0.0009] |
| SC4 | +0.0634 [+0.0466, +0.0801] | +0.0040 [+0.0025, +0.0055] | +0.0590 [+0.0424, +0.0757] |
| SC5 | −0.0044 [−0.0070, −0.0019] | −0.0053 [−0.0076, −0.0030] | +0.0009 [−0.0009, +0.0026] |
| SC6 | −0.0000 [−0.0000, −0.0000] | −0.0000 [−0.0000, −0.0000] | −0.0000 [−0.0000, +0.0000] |
| SC7 | +0.0001 [+0.0000, +0.0001] | +0.0000 [−0.0000, +0.0001] | +0.0001 [+0.0000, +0.0001] |

Maintenance lowers the cost of rules in SC2 from 0.026 to 0.010, and in SC4 from 0.063 to 0.004. It does not remove it in either.

**Did maintenance already help before the change?** In the six constructed scenarios it could not: the signal led to no completed step before the change. In SC5 it is different. Before the boundary, maintenance by signal had made detection slightly *worse* (0.9659 against 0.9674). From before to after, its difference from frozen rules thus improved by 0.0023 [+0.0008, +0.0039], although no gain after the boundary was shown.

### 6.11.5 Which operation does the work (RQ2)

The Shapley value divides the difference between maintained and frozen rules fairly among the four groups of operations. The parts add up to the whole.

**Table 6.38 — How the difference between maintained and frozen rules divides among the operator groups: Shapley values in MCC**

| Scenario | Adding | Withdrawing | Reactivating | Refreshing confidence |
|---|---:|---:|---:|---:|
| SC1 | +0.0001 [−0.0003, +0.0005] | +0.0020 [+0.0005, +0.0034] | 0 in every seed | +0.0010 [+0.0003, +0.0017] |
| SC2 | +0.0103 [+0.0060, +0.0146] | +0.0045 [−0.0005, +0.0095] | +0.0000 [−0.0000, +0.0000] | +0.0008 [+0.0001, +0.0015] |
| SC3 | −0.0000 [−0.0000, +0.0000] | 0 in every seed | 0 in every seed | 0 in every seed |
| SC4 | +0.0204 [+0.0143, +0.0265] | +0.0358 [+0.0253, +0.0462] | −0.0000 [−0.0000, +0.0000] | +0.0032 [−0.0003, +0.0066] |
| SC5 | +0.0009 [−0.0008, +0.0026] | −0.0000 [−0.0004, +0.0004] | −0.0000 [−0.0001, −0.0000] | +0.0000 [−0.0001, +0.0001] |
| SC6 | 0 in every seed | 0 in every seed | 0 in every seed | 0 in every seed |
| SC7 | +0.0000 [−0.0000, +0.0001] | 0 in every seed | 0 in every seed | +0.0000 [+0.0000, +0.0000] |

**Table 6.39 — How the difference between maintained and frozen rules divides among the operator groups: Shapley values in class-balanced correct rule coverage (MCSC)**

| Scenario | Adding | Withdrawing | Reactivating | Refreshing confidence |
|---|---:|---:|---:|---:|
| SC1 | +0.0219 [+0.0113, +0.0325] | −0.0382 [−0.0450, −0.0314] | 0 in every seed | 0 in every seed |
| SC2 | +0.0088 [−0.0048, +0.0225] | −0.0147 [−0.0298, +0.0003] | +0.0002 [−0.0001, +0.0004] | 0 in every seed |
| SC3 | −0.0001 [−0.0005, +0.0002] | 0 in every seed | 0 in every seed | 0 in every seed |
| SC4 | +0.1800 [+0.1733, +0.1867] | −0.1978 [−0.2015, −0.1940] | +0.0000 [−0.0000, +0.0001] | 0 in every seed |
| SC5 | +0.0084 [+0.0011, +0.0157] | −0.0603 [−0.0806, −0.0401] | +0.0269 [+0.0176, +0.0362] | 0 in every seed |
| SC6 | 0 in every seed | 0 in every seed | 0 in every seed | 0 in every seed |
| SC7 | +0.0765 [+0.0697, +0.0833] | 0 in every seed | +0.0001 [−0.0001, +0.0003] | 0 in every seed |

**Figure 6.16 — How the gain divides among the four groups of operations (Shapley values with 95% intervals; left: detection, right: correct rule coverage)**

![Two bar charts. Left: in SC4, withdrawing has the longest bar and adding a little more than half of it; in SC2, adding is longer than withdrawing; elsewhere almost nothing. Right: in SC4, adding is about plus 0.18 and withdrawing about minus 0.20; in SC7, only adding is above zero](figures/res-shapley.svg)

**Two operations matter: adding and withdrawing.** Which of them contributed more was not the same in both scenarios: in SC2, where a known attack changes, it was adding; in SC4, where a new attack appears, withdrawing. Each rests on one stream, and only the result of SC4 holds when the tests are adjusted over all six scenarios (Tables 6.16 and 6.20). Refreshing the confidence contributes little, and reactivating nothing worth mentioning in detection. In SC1, whose whole gain is only 0.003, two thirds of it came from withdrawing and one third from refreshing.

**In rule coverage the two pull in opposite directions.** Withdrawing gives rows back to the detector, and lowers it. Adding covers new rows, and raises it. This follows partly from what the operations are, and is no discovery. The fixed sentence for SC4 says so too:

> In terms of class-balanced correct rule coverage, addition contributed more than withdrawal, partly by construction.

Reactivating had one visible effect: in SC5 it returned 0.027 of correct rule coverage.

A caution goes with these numbers. Reactivation can act only on rules that another group has withdrawn before, and a rule that is learned again counts as an addition. The small value of reactivation is therefore partly a matter of construction.

**Table 6.40 — Each operator group alone (gain over frozen rules), and what is lost when it is taken out of all four (MCC)**

| Scenario | Group | Adding | Withdrawing | Reactivating | Refreshing confidence |
|---|---|---:|---:|---:|---:|
| SC1 | alone | +0.0002 [−0.0003, +0.0007] | +0.0030 [+0.0010, +0.0050] | 0 in every seed | +0.0020 [+0.0005, +0.0035] |
|  | taken out of all | +0.0000 [−0.0004, +0.0004] | +0.0010 [−0.0002, +0.0022] | 0 in every seed | +0.0000 [−0.0000, +0.0001] |
| SC2 | alone | +0.0145 [+0.0066, +0.0224] | +0.0083 [−0.0010, +0.0176] | 0 in every seed | +0.0013 [+0.0002, +0.0024] |
|  | taken out of all | +0.0061 [+0.0027, +0.0095] | +0.0007 [−0.0006, +0.0020] | +0.0000 [−0.0000, +0.0000] | +0.0004 [+0.0000, +0.0007] |
| SC4 | alone | +0.0445 [+0.0317, +0.0572] | +0.0607 [+0.0434, +0.0781] | 0 in every seed | +0.0084 [−0.0008, +0.0176] |
|  | taken out of all | −0.0016 [−0.0023, −0.0009] | +0.0129 [+0.0086, +0.0172] | −0.0000 [−0.0001, +0.0000] | +0.0000 [−0.0000, +0.0001] |
| SC5 | alone | +0.0009 [−0.0008, +0.0025] | +0.0002 [+0.0001, +0.0002] | 0 in every seed | +0.0000 [−0.0000, +0.0001] |
|  | taken out of all | +0.0008 [−0.0010, +0.0027] | −0.0003 [−0.0010, +0.0004] | −0.0001 [−0.0001, −0.0000] | −0.0001 [−0.0004, +0.0001] |
| SC7 | alone | +0.0000 [−0.0000, +0.0001] | 0 in every seed | 0 in every seed | +0.0000 [−0.0000, +0.0000] |
|  | taken out of all | +0.0000 [−0.0000, +0.0001] | 0 in every seed | 0 in every seed | +0.0000 [−0.0000, +0.0000] |

**Table 6.41 — Shapley interactions of the operator groups in MCC (positive: together more than the sum)**

| Scenario | Adding and withdrawing | Adding and refreshing | Withdrawing and refreshing | Withdrawing and reactivating |
|---|---:|---:|---:|---:|
| SC1 | −0.0001 [−0.0003, +0.0000] | −0.0001 [−0.0003, +0.0001] | −0.0019 [−0.0033, −0.0005] | 0 in every seed |
| SC2 | −0.0075 [−0.0162, +0.0011] | −0.0009 [−0.0016, −0.0002] | −0.0001 [−0.0001, +0.0000] | 0 in every seed |
| SC4 | −0.0427 [−0.0554, −0.0301] | −0.0033 [−0.0067, +0.0002] | −0.0051 [−0.0109, +0.0007] | 0 in every seed |
| SC5 | −0.0001 [−0.0008, +0.0006] | +0.0000 [−0.0002, +0.0002] | −0.0002 [−0.0004, +0.0000] | −0.0001 [−0.0002, −0.0001] |
| SC7 | 0 in every seed | −0.0000 [−0.0000, +0.0000] | 0 in every seed | 0 in every seed |

**The two operations replace each other.** In SC4, adding alone recovers 0.044 and withdrawing alone 0.061. All four groups together recover 0.059, not the sum. The interaction is accordingly negative (−0.043 [−0.055, −0.030]). If adding is taken out of the four, detection even becomes a little better; if withdrawing is taken out, it becomes worse. So withdrawing alone would have done for detection in SC4. But it leaves far fewer rows to the rules (§6.12).

### 6.11.6 Other occasions for maintenance (RQ3)

**Table 6.42 — Two other triggers of maintenance, each minus M-drift (after the change, with 95% intervals)**

| Scenario | Maintenance starts | MCC | MCSC | Coverage |
|---|---|---:|---:|---:|
| SC1 | 10,000 rows later (M-lag) | −0.0004 [−0.0008, −0.0000] | +0.0033 [−0.0030, +0.0095] | −0.0013 [−0.0050, +0.0024] |
|  | by a change in the inputs (M-lf) | −0.0001 [−0.0004, +0.0001] | +0.0016 [−0.0052, +0.0084] | −0.0012 [−0.0062, +0.0037] |
| SC2 | 10,000 rows later (M-lag) | −0.0028 [−0.0046, −0.0009] | +0.0134 [+0.0042, +0.0226] | +0.0109 [−0.0008, +0.0226] |
|  | by a change in the inputs (M-lf) | −0.0157 [−0.0242, −0.0072] | +0.0057 [−0.0029, +0.0143] | +0.0463 [+0.0336, +0.0590] |
| SC3 | 10,000 rows later (M-lag) | +0.0000 [−0.0000, +0.0000] | +0.0000 [−0.0002, +0.0002] | −0.0000 [−0.0001, +0.0000] |
|  | by a change in the inputs (M-lf) | +0.0005 [+0.0001, +0.0010] | −0.0329 [−0.0351, −0.0307] | −0.0325 [−0.0344, −0.0306] |
| SC4 | 10,000 rows later (M-lag) | −0.0086 [−0.0113, −0.0059] | −0.0170 [−0.0222, −0.0119] | −0.0071 [−0.0135, −0.0008] |
|  | by a change in the inputs (M-lf) | −0.0593 [−0.0764, −0.0423] | +0.0177 [+0.0083, +0.0271] | +0.1492 [+0.1356, +0.1627] |
| SC5 | 10,000 rows later (M-lag) | +0.0006 [−0.0002, +0.0013] | +0.0041 [−0.0000, +0.0082] | −0.0023 [−0.0059, +0.0012] |
|  | by a change in the inputs (M-lf) | +0.0006 [−0.0002, +0.0014] | +0.0076 [+0.0031, +0.0121] | +0.0090 [+0.0044, +0.0136] |
| SC6 | 10,000 rows later (M-lag) | 0 in every seed | 0 in every seed | 0 in every seed |
|  | by a change in the inputs (M-lf) | −0.0000 [−0.0000, +0.0000] | +0.0047 [+0.0025, +0.0070] | +0.0034 [−0.0005, +0.0073] |
| SC7 | 10,000 rows later (M-lag) | −0.0000 [−0.0001, +0.0000] | −0.0200 [−0.0281, −0.0120] | −0.0034 [−0.0052, −0.0016] |
|  | by a change in the inputs (M-lf) | −0.0000 [−0.0001, +0.0000] | −0.0081 [−0.0148, −0.0013] | −0.0012 [−0.0027, +0.0003] |

**Waiting costs something where rules do harm.** If maintenance starts 10,000 rows later, detection falls by 0.009 in SC4 and by 0.003 in SC2.

**A signal that watches only the inputs is not enough.** It needs no labels, which makes it attractive. But in SC2 and SC4 it never fired, and maintenance did not happen: the whole gain was lost. Only attacks change there. But this does not explain the silence, for in SC7, where also only attacks change and in the same proportion, it did fire. In the other four scenarios, its difference in detection from the signal by errors is small (Table 6.42). In SC3, where that signal stayed silent, it lowered the coverage by 3 points for a gain of 0.0005 MCC. Against the schedule the picture is the same: in detection it is behind by 0.014 [−0.022, −0.006] in SC2 and by 0.059 [−0.076, −0.042] in SC4, and in the five other scenarios the interval of the difference includes zero.

Signal and schedule also differ in how often they maintain. A comparison of only those seeds in which both did so equally often was planned as a check:

**Table 6.43 — Signal minus schedule in the seeds in which both completed equally many maintenance steps (a description, no test)**

| Scenario | Seeds | MCC | MCSC |
|---|---:|---:|---:|
| SC1 | 0 | – | – |
| SC2 | 0 | – | – |
| SC3 | 0 | – | – |
| SC4 | 0 | – | – |
| SC5 | 7 | +0.0009 [−0.0005, +0.0023] | +0.0074 [−0.0040, +0.0188] |
| SC6 | 0 | – | – |
| SC7 | 0 | – | – |

It says almost nothing. In the constructed scenarios, there is no such seed: the schedule always maintained four times, the signal twice at most. **In the four constructed scenarios in which H3 could be tested, the equivalence therefore compares two maintenance steps by signal with four on a schedule,** of which three ended after the change. One may read it in favour of the signal, which stayed within the margin with fewer steps. But the design matches only the upper limit of the two, not the number of steps that they take (§4.5).

### 6.11.7 Maintaining single rules, or building the layer anew

The simplest alternative to all this is to throw the rules away at every occasion and to build new ones.

**Table 6.44 — Single rules maintained (M-drift) minus the whole layer rebuilt (M-reb), after the change (estimates, not adjusted)**

| Scenario | MCC | MCSC | Coverage | Churn |
|---|---:|---:|---:|---:|
| SC1 | +0.0003 [+0.0000, +0.0005] | +0.0110 [+0.0075, +0.0145] | +0.0029 [+0.0009, +0.0049] | −0.0003 [−0.0004, −0.0002] |
| SC2 | −0.0007 [−0.0009, −0.0004] | +0.0327 [+0.0259, +0.0395] | +0.0503 [+0.0433, +0.0574] | −0.0002 [−0.0003, −0.0002] |
| SC4 | +0.0002 [−0.0003, +0.0007] | +0.0468 [+0.0390, +0.0546] | +0.0228 [+0.0149, +0.0306] | −0.0004 [−0.0005, −0.0003] |
| SC5 | +0.0056 [+0.0042, +0.0070] | +0.0423 [+0.0233, +0.0612] | +0.0538 [+0.0208, +0.0867] | −0.0012 [−0.0019, −0.0005] |
| SC7 | +0.0000 [−0.0000, +0.0001] | −0.0044 [−0.0099, +0.0011] | +0.0051 [+0.0037, +0.0066] | −0.0000 [−0.0000, +0.0000] |
| **SC2, SC4, SC5 and SC7 pooled** | +0.0012 [−0.0033, +0.0058] | +0.0288 [−0.0090, +0.0667] | +0.0309 [−0.0062, +0.0680] | −0.0004 [−0.0011, +0.0004] |

> Rule-by-rule maintenance against rebuilding the whole layer, MCC. The study did not distinguish the two, on average across the pooled streams (CIC-IDS2017: SC2, SC4; APPRAISE: SC5; CSE-CIC-IDS2018: SC7), +0.001, 95% interval [-0.003, +0.006]; SC2 to SC5 alone do not meet the rule (+0.002, 95% interval [-0.007, +0.010]) (an estimate, not adjusted, and outside the stated error rates); difference in class-balanced correct rule coverage: +0.029 [-0.009, +0.067]; difference in coverage: +0.031 [-0.006, +0.068]; difference in churn: -4e-04 [-0.001, +4e-04]; share of post-region rows on which the rebuilt layer was empty: 0.0%. Maintenance rule by rule is not recommended for its detection.

In plain words: for detection, the whole apparatus of adding, withdrawing, reactivating and refreshing was not shown to be better than simply building the rules anew (not adjusted). In SC5 it was better by 0.006, in SC2 worse by 0.001. What it kept in most scenarios is coverage: more rows remained with the rules, and more of them were decided correctly by a rule. Over the scenarios, this is not established either (not adjusted).

**Two outcomes that show nothing of interest.** The protocol also names *compatibility* (does a new version of the rules still decide correctly what the old one did?) and *temporal consistency* (does the rule layer give a row the same class from one window to the next?). Both are above 0.999 on average in every arm and scenario in which they can be calculated. The values are in the result files.

---

## 6.12 Detection against transparency (RQ4)

A hybrid decides part of the rows by rules that can be read. *Transparency* here means only this share. What does maintenance do to both sides at once?

**Figure 6.17 — The share of rows that rules decide, along the stream (means of 40 seeds)**

![Seven step charts. In SC4 the share falls with maintenance by signal from 97% to about 25% between rows 60,000 and 75,000 and returns to about 95%; on a schedule the dip is longer. In SC2 it falls from 97% to about 90%. In SC5 it dips to 89% once with maintenance by signal. In the other scenarios it stays above 95%](figures/res-coverage.svg)

**Figure 6.18 — Detection and coverage of every arm against frozen rules after the change (ellipses: joint 95% regions over the seeds; grey: other knockouts; dashed: the detector alone)**

![Seven panels. In SC4, maintenance by signal lies at plus 0.06 MCC and minus 15 points of coverage, withdrawing only at the same height but minus 60 points, adding only at plus 0.04 and almost no loss. In SC2 the arms that add or withdraw lie between plus 0.01 and 0.02 at minus 4 to 10 points. In the other scenarios nearly all points lie at the origin](figures/res-tradeoff.svg)

**Table 6.45 — What each arm trades against frozen rules after the change (95% intervals; the areas add up the differences of all rows)**

| Scenario | Arm | Change in MCC, mean of the windows | Change in the share decided by rules | Area, MCC times rows | Area, coverage times rows |
|---|---|---:|---:|---:|---:|
| SC1 | Detector alone | +0.0044 [+0.0020, +0.0068] | −0.958 [−0.978, −0.938] | 350.1 | −76,628 |
|  | Maintained by signal | +0.0031 [+0.0012, +0.0051] | +0.003 [−0.010, +0.017] | 251.4 | 275 |
|  | Maintained on a schedule | +0.0031 [+0.0014, +0.0048] | +0.004 [−0.010, +0.018] | 245.7 | 288 |
|  | Whole layer rebuilt | +0.0029 [+0.0010, +0.0048] | +0.001 [−0.014, +0.015] | 231.1 | 46 |
|  | Withdrawing only | +0.0031 [+0.0011, +0.0051] | −0.014 [−0.017, −0.012] | 246.8 | −1,125 |
|  | Adding only | +0.0002 [−0.0003, +0.0007] | +0.011 [−0.002, +0.024] | 17.4 | 873 |
| SC2 | Detector alone | +0.0256 [+0.0147, +0.0365] | −0.972 [−0.973, −0.971] | 2,045.2 | −77,735 |
|  | Maintained by signal | +0.0155 [+0.0071, +0.0239] | −0.046 [−0.059, −0.034] | 1,239.9 | −3,703 |
|  | Maintained on a schedule | +0.0136 [+0.0054, +0.0218] | −0.047 [−0.063, −0.032] | 1,090.9 | −3,774 |
|  | Whole layer rebuilt | +0.0162 [+0.0077, +0.0246] | −0.097 [−0.112, −0.081] | 1,292.2 | −7,730 |
|  | Withdrawing only | +0.0082 [−0.0010, +0.0174] | −0.049 [−0.101, +0.002] | 655.5 | −3,946 |
|  | Adding only | +0.0144 [+0.0066, +0.0222] | −0.040 [−0.051, −0.029] | 1,149.7 | −3,216 |
| SC3 | Detector alone | +0.0020 [+0.0015, +0.0025] | −0.982 [−0.982, −0.982] | 160.5 | −78,559 |
|  | Maintained by signal | −0.0000 [−0.0000, +0.0000] | +0.000 [−0.000, +0.000] | −0.5 | 3 |
|  | Maintained on a schedule | +0.0004 [−0.0002, +0.0009] | −0.015 [−0.020, −0.010] | 29.5 | −1,204 |
|  | Whole layer rebuilt | −0.0000 [−0.0000, +0.0000] | +0.000 [−0.000, +0.000] | −0.7 | 1 |
|  | Withdrawing only | 0 in every seed | 0 in every seed | 0.0 | 0 |
|  | Adding only | −0.0000 [−0.0000, +0.0000] | +0.000 [−0.000, +0.000] | −0.5 | 3 |
| SC4 | Detector alone | +0.0627 [+0.0462, +0.0792] | −0.971 [−0.975, −0.968] | 5,015.3 | −77,712 |
|  | Maintained by signal | +0.0586 [+0.0418, +0.0755] | −0.149 [−0.163, −0.136] | 4,690.2 | −11,934 |
|  | Maintained on a schedule | +0.0583 [+0.0418, +0.0748] | −0.244 [−0.278, −0.209] | 4,664.6 | −19,489 |
|  | Whole layer rebuilt | +0.0584 [+0.0417, +0.0751] | −0.172 [−0.189, −0.155] | 4,675.6 | −13,755 |
|  | Withdrawing only | +0.0600 [+0.0428, +0.0771] | −0.596 [−0.601, −0.592] | 4,798.1 | −47,719 |
|  | Adding only | +0.0435 [+0.0310, +0.0560] | −0.011 [−0.017, −0.005] | 3,480.4 | −877 |
| SC5 | Detector alone | −0.0011 [−0.0033, +0.0011] | −0.971 [−0.981, −0.960] | −388.3 | −343,079 |
|  | Maintained by signal | +0.0012 [−0.0010, +0.0033] | −0.020 [−0.033, −0.007] | 412.9 | −7,011 |
|  | Maintained on a schedule | +0.0011 [−0.0010, +0.0032] | −0.022 [−0.033, −0.010] | 397.2 | −7,648 |
|  | Whole layer rebuilt | −0.0054 [−0.0080, −0.0027] | −0.074 [−0.108, −0.039] | −1,892.6 | −26,022 |
|  | Withdrawing only | +0.0002 [+0.0002, +0.0003] | −0.031 [−0.043, −0.019] | 82.4 | −10,830 |
|  | Adding only | +0.0011 [−0.0008, +0.0031] | −0.009 [−0.022, +0.005] | 395.0 | −3,076 |
| SC6 | Detector alone | −0.0000 [−0.0000, −0.0000] | −0.985 [−0.990, −0.980] | −1.5 | −78,764 |
|  | Maintained by signal | 0 in every seed | 0 in every seed | 0.0 | 0 |
|  | Maintained on a schedule | −0.0000 [−0.0000, +0.0000] | +0.003 [−0.001, +0.006] | −1.0 | 229 |
|  | Whole layer rebuilt | 0 in every seed | 0 in every seed | 0.0 | 0 |
|  | Withdrawing only | 0 in every seed | 0 in every seed | 0.0 | 0 |
|  | Adding only | 0 in every seed | 0 in every seed | 0.0 | 0 |
| SC7 | Detector alone | +0.0001 [+0.0000, +0.0001] | −0.969 [−0.970, −0.968] | 4.4 | −77,541 |
|  | Maintained by signal | +0.0000 [−0.0000, +0.0001] | +0.015 [+0.013, +0.016] | 2.2 | 1,187 |
|  | Maintained on a schedule | +0.0001 [+0.0000, +0.0001] | +0.010 [+0.008, +0.013] | 5.1 | 824 |
|  | Whole layer rebuilt | −0.0000 [−0.0001, +0.0001] | +0.010 [+0.008, +0.011] | −0.4 | 777 |
|  | Withdrawing only | 0 in every seed | 0 in every seed | 0.0 | 0 |
|  | Adding only | +0.0000 [−0.0000, +0.0001] | +0.015 [+0.013, +0.016] | 1.9 | 1,182 |

*The change in MCC is the mean over the windows after the change. It can differ from the differences in §6.8, which come from all rows of the region at once. In SC5 the two differ visibly for the detector alone (−0.001 here, −0.004 there), since one bad window weighs less among 71.*

**The trade is real, but it is short.** In SC4, maintenance by signal costs 15 points of coverage on average. Along the stream, this is a deep and passing dip: the rules decide about a quarter of the rows for 15,000 rows, and more than 90% afterwards. During the dip the detector decides alone. On a schedule, the dip begins earlier and lasts longer, and so costs more on average (24 points).

**Among the arms with rules, withdrawing without adding gives the best detection in SC4, and the worst transparency.** It leaves the rules only 37% of the rows. Adding alone keeps the coverage but recovers less. The full maintenance lies between the two: nearly the detection of the first, and most of the coverage of the second.

**Where no change in detection was shown, coverage changes little.** In SC7 maintenance even gains 1.5 points.

The outcome that the study expected for this question, more detection and less coverage, was thus seen in SC2 and SC4. With maintenance by signal, coverage did not fall in SC1, SC3, SC6 and SC7. In SC5 it fell by 2 points, and no gain in detection was shown for it.

**What the averages hide.** Correct rule coverage (MCSC) is the mean of two shares, one for benign and one for attack rows. The two can move in opposite directions:

**Table 6.46 — The two halves of correct rule coverage (MCSC) after the change: share of the rows of each class that a rule decides correctly (means of 40 seeds)**

| Scenario | Benign rows: frozen rules | by signal | on a schedule | Attack rows: frozen rules | by signal | on a schedule |
|---|---:|---:|---:|---:|---:|---:|
| SC1 | 95.6% | 96.8% | 96.7% | 92.7% | 88.2% | 89.0% |
| SC2 | 98.8% | 93.8% | 93.5% | 71.6% | 75.5% | 76.8% |
| SC3 | 98.2% | 98.2% | 96.9% | 97.1% | 97.1% | 94.1% |
| SC4 | 97.6% | 81.6% | 71.5% | 67.3% | 79.7% | 77.4% |
| SC5 | 96.9% | 95.3% | 95.1% | 95.3% | 91.9% | 92.3% |
| SC6 | 98.5% | 98.5% | 98.7% | 98.2% | 98.2% | 98.8% |
| SC7 | 99.5% | 99.4% | 99.3% | 73.7% | 89.1% | 85.6% |

In SC4, maintenance by signal raised the share of attack rows that a rule decides correctly by 12 points, and lowered that of benign rows by 16. In SC2 it was 4 points up and 5 down. The mean shows only a small loss in both. For the attacks, the maintained rules thus cover more correctly than the frozen ones did, and for the benign traffic less.

### 6.12.1 How often do the rules change a decision?

Coverage counts the rows on which a rule has a say. It does not tell whether the result would have been another one without the rule. For this the protocol has a second outcome: the share of rows on which the hybrid decides differently from the detector alone.

**Table 6.47 — How often the hybrid decides differently from the detector alone (share of all rows, means of 40 seeds)**

| Scenario | Frozen rules, before the change | after | Maintained by signal, before | after | Maintained on a schedule, before | after |
|---|---:|---:|---:|---:|---:|---:|
| SC1 | 0.05% | 0.18% | 0.05% | 0.09% | 0.05% | 0.10% |
| SC2 | 0.06% | 0.52% | 0.06% | 0.24% | 0.06% | 0.27% |
| SC3 | 0.03% | 0.05% | 0.03% | 0.05% | 0.03% | 0.04% |
| SC4 | 0.04% | 1.11% | 0.04% | 0.10% | 0.04% | 0.11% |
| SC5 | 0.10% | 0.27% | 0.04% | 0.14% | 0.06% | 0.14% |
| SC6 | 0.0005% | 0.0005% | 0.0005% | 0.0005% | 0.0005% | 0.0006% |
| SC7 | 0.0020% | 0.0023% | 0.0020% | 0.0026% | 0.0020% | 0.0021% |

**The rules have a say on nearly all rows, and change hardly any decision.** With maintenance, they decide between 82% and 98.5% of the rows after the change, on average. They change at most 0.24% of the decisions, and in SC6 and SC7 fewer than 1 in 30,000. The highest value is that of frozen rules in SC4, 1.11%, and there most changes were for the worse (§6.13).

This has a simple reason. Before a rule may decide, it is tested for agreement with the detector. Rules that pass nearly always say what the detector says. The small share holds at equal weights for rules and detector, not only when the rules have little weight (§6.14.1). It does not mean that the rules are harmless: one row in a hundred is enough for a whole kind of attack. But "a rule decides this row" does not mean "without the rule, the decision would be another".

---

## 6.13 When do rules help the detector? (RQ5)

The expectation was that rules copied from a detector can only help on rows where a rule is right and *disagrees* with the detector. The first half follows from the definitions (§3.5.8). What the data can say is how often there are such rules, and whether they still help one window later.

**Table 6.48 — Net corrected decisions per 1,000 rows that rules decided, by the state of the rule in the window before**

| Scenario | Arm | Seeds with a valid but unfaithful rule | Rows decided by such rules | Net for them | Rows decided by all other rules | Net for them |
|---|---|---:|---:|---:|---:|---:|
| SC1 | F | 0 of 40 | 0 | no such row | 3,065,123 | −0.83 [−1.30, −0.36] |
|  | M-drift | 0 of 40 | 0 | no such row | 3,076,104 | −0.23 [−0.33, −0.12] |
| SC2 | F | 0 of 40 | 0 | no such row | 3,109,397 | −4.57 [−6.48, −2.66] |
|  | M-drift | 0 of 40 | 0 | no such row | 2,961,277 | −1.91 [−2.47, −1.35] |
| SC3 | F | 0 of 40 | 0 | no such row | 3,142,351 | −0.37 [−0.46, −0.28] |
|  | M-drift | 0 of 40 | 0 | no such row | 3,142,483 | −0.37 [−0.46, −0.28] |
| SC4 | F | 0 of 40 | 0 | no such row | 3,108,478 | −11.02 [−13.93, −8.12] |
|  | M-drift | 0 of 40 | 0 | no such row | 2,631,108 | −0.82 [−1.10, −0.55] |
| SC5 | F | 13 of 40 | 32,050 | +83.0 [+65.9, +100.1] | 13,691,095 | +0.68 [+0.25, +1.11] |
|  | M-drift | 15 of 40 | 32,164 | +84.2 [+60.0, +108.3] | 13,410,525 | +0.88 [+0.50, +1.26] |
| SC6 | F | 0 of 40 | 0 | no such row | 3,150,556 | +0.00 [+0.00, +0.01] |
|  | M-drift | 0 of 40 | 0 | no such row | 3,150,556 | +0.00 [+0.00, +0.01] |
| SC7 | F | 0 of 40 | 0 | no such row | 3,101,627 | −0.01 [−0.02, −0.00] |
|  | M-drift | 0 of 40 | 0 | no such row | 3,149,102 | −0.01 [−0.01, +0.00] |

*Net: decisions that the rules corrected, minus decisions that they spoiled, per 1,000 rows that rules decided.*

**Such rules are rare.** A rule that was right but disagreed with the detector was found only in SC5, in 13 of 40 seeds with frozen rules and in 15 with maintenance, and there for very few rows. In these seeds it helped a lot: about 83 corrected decisions per 1,000. An analysis made after the results had been seen traces this to one episode (§6.19.3).

**All other rules did net harm in SC1 to SC4,** most with frozen rules in SC4 (−11 per 1,000), and less with maintenance (−0.8). In SC6 and SC7 they changed next to nothing. In SC5 they helped a little per 1,000 rows. Since they decide nearly all rows, this makes up most of the help in that scenario: 236 of 303 net corrected decisions per seed with frozen rules, 291 of 358 with maintenance. Most of this, too, belongs to the same episode (§6.19.3): the table goes by the state in the window *before*, and when the episode began, the rules did not yet disagree with the detector.

**Table 6.49 — The same by the origin of the rules (10 seeds)**

| Scenario | Arm | Distilled, no fidelity test: valid but unfaithful | all others | Learned from labels: valid but unfaithful | all others |
|---|---|---:|---:|---:|---:|
| SC1 | F | no such row | −0.72 [−1.81, +0.37] | no such row | −1.03 [−2.16, +0.09] |
|  | M-drift | no such row | −0.53 [−1.45, +0.38] | no such row | −1.03 [−2.35, +0.29] |
| SC2 | F | no such row | −5.93 [−12.33, +0.47] | no such row | −2.91 [−5.01, −0.81] |
|  | M-drift | +105.9 – (1 seeds) | −2.15 [−3.79, −0.51] | +107.1 – (1 seeds) | −1.37 [−1.97, −0.76] |
| SC3 | F | no such row | −0.43 [−0.66, −0.20] | no such row | −0.31 [−0.60, −0.03] |
|  | M-drift | no such row | −0.43 [−0.66, −0.20] | no such row | −0.31 [−0.60, −0.03] |
| SC4 | F | no such row | −13.45 [−19.84, −7.06] | no such row | −13.41 [−19.71, −7.12] |
|  | M-drift | no such row | −0.70 [−1.01, −0.38] | no such row | −0.62 [−0.91, −0.33] |
| SC5 | F | +75.7 [+70.1, +81.4] (3 seeds) | +0.85 [−0.43, +2.12] | +75.7 [+70.1, +81.4] (3 seeds) | +0.93 [+0.13, +1.72] |
|  | M-drift | +75.7 [+70.1, +81.4] (3 seeds) | +0.70 [−0.09, +1.49] | +84.7 [+56.1, +113.2] (4 seeds) | +1.10 [+0.35, +1.85] |
| SC6 | F | no such row | +0.01 [+0.00, +0.01] | no such row | +0.01 [+0.00, +0.02] |
|  | M-drift | no such row | +0.01 [+0.00, +0.01] | no such row | +0.01 [+0.00, +0.02] |
| SC7 | F | no such row | −0.02 [−0.04, +0.01] | no such row | +0.01 [+0.01, +0.02] |
|  | M-drift | no such row | −0.01 [−0.03, +0.01] | 0 in every seed (10 seeds) | −0.00 [−0.01, +0.00] |

Rules learned from the labels instead of copied from the detector were expected to help more. This was not seen (see also §6.14.3). In SC7, rules that were right but disagreed with the detector turned up in all 10 seeds with such rules, and changed no decision on balance.

**Against the expectation:** it fits SC1 to SC4, where all other rules did harm. It does not strictly fit SC5, where the other rules helped a little as well, and it does not hold for rules learned from labels.

**The answer in short:** rules seldom helped. The help that was seen in SC5 came mostly when the detector itself was in trouble for a while and the rules were not. That happened in one stream, for a short time, and was found after the results had been seen (§6.19.3).

---

## 6.14 Would other choices have changed the result?

Each of the following tables changes one choice of the study and leaves all others as they are. These are estimates without tests. Most rest on 10 seeds instead of 40, so their intervals are wider, and a value whose interval includes zero does not mean that the effect has gone. Where the text says that a difference is "established" or "not established" here, it means only that its 95% interval excludes or includes zero. The intervals are not adjusted for their number, so a few of them will exclude zero by chance. SC1 is exploratory.

**Figure 6.19 — The gain of maintenance under every other choice (M-drift minus F in MCC, 95% interval; black and shaded: the main configuration)**

![Seven panels with eleven lines each. In SC4 the gain stays between 0.05 and 0.09 for most choices, falls to 0.02 with a detector weight of 0.7 and to zero with 0.9. In SC2 it is about 0.02 for most and zero with a weight of 0.9. In the other scenarios it is near zero throughout](figures/res-factors.svg)

### 6.14.1 How much say the rules have

**Table 6.50 — The weight of the detector in a shared decision: 0.7 and 0.9 instead of 0.5 (MCC, 40 seeds)**

| Scenario | Level | Cost of stale rules (H1) | Gain of maintenance (M-drift − F) | the same, minus the reference | Signal minus schedule | Maintained hybrid minus detector | Decided by rules |
|---|---|---:|---:|---:|---:|---:|---:|
| SC1 | 0.7 | +0.0000 [−0.0005, +0.0006] | +0.0003 [−0.0001, +0.0007] | −0.0028 [−0.0045, −0.0010] | −0.0000 [−0.0001, +0.0001] | −0.0001 [−0.0004, +0.0001] | 96.1% |
|  | 0.9 | +0.0000 [−0.0001, +0.0001] | −0.0000 [−0.0001, +0.0001] | −0.0031 [−0.0050, −0.0012] | −0.0000 [−0.0000, +0.0000] | +0.0001 [+0.0000, +0.0001] | 96.1% |
| SC2 | 0.7 | +0.0058 [−0.0005, +0.0121] | +0.0040 [−0.0013, +0.0094] | −0.0116 [−0.0181, −0.0052] | +0.0004 [−0.0003, +0.0011] | −0.0024 [−0.0039, −0.0009] | 92.5% |
|  | 0.9 | +0.0002 [−0.0000, +0.0003] | +0.0000 [−0.0000, +0.0001] | −0.0156 [−0.0241, −0.0072] | −0.0000 [−0.0001, +0.0000] | −0.0001 [−0.0002, +0.0000] | 92.5% |
| SC3 | 0.7 | +0.0006 [+0.0001, +0.0011] | −0.0000 [−0.0000, +0.0000] | +0.0000 [−0.0000, +0.0000] | +0.0002 [−0.0002, +0.0005] | −0.0009 [−0.0015, −0.0004] | 98.2% |
|  | 0.9 | +0.0002 [−0.0001, +0.0004] | −0.0000 [−0.0000, +0.0000] | −0.0000 [−0.0000, +0.0000] | +0.0000 [−0.0002, +0.0003] | −0.0002 [−0.0006, +0.0001] | 98.2% |
| SC4 | 0.7 | +0.0202 [+0.0068, +0.0335] | +0.0187 [+0.0055, +0.0319] | −0.0406 [−0.0573, −0.0239] | +0.0008 [−0.0009, +0.0024] | −0.0018 [−0.0032, −0.0005] | 82.2% |
|  | 0.9 | +0.0005 [−0.0003, +0.0012] | −0.0001 [−0.0001, −0.0000] | −0.0594 [−0.0764, −0.0424] | −0.0000 [−0.0001, +0.0000] | −0.0005 [−0.0012, +0.0003] | 82.2% |
| SC5 | 0.7 | −0.0020 [−0.0043, +0.0003] | +0.0003 [−0.0011, +0.0017] | −0.0006 [−0.0015, +0.0004] | +0.0001 [−0.0003, +0.0006] | +0.0033 [+0.0013, +0.0053] | 95.1% |
|  | 0.9 | −0.0009 [−0.0023, +0.0005] | +0.0002 [−0.0004, +0.0007] | −0.0007 [−0.0022, +0.0008] | +0.0000 [−0.0003, +0.0004] | +0.0010 [−0.0002, +0.0023] | 95.1% |
| SC6 | 0.7 | −0.0000 [−0.0000, +0.0000] | 0 in every seed | 0 in every seed | 0 in every seed | +0.0000 [+0.0000, +0.0000] | 98.5% |
|  | 0.9 | −0.0000 [−0.0000, +0.0000] | 0 in every seed | 0 in every seed | 0 in every seed | +0.0000 [−0.0000, +0.0000] | 98.5% |
| SC7 | 0.7 | −0.0000 [−0.0000, +0.0000] | +0.0000 [−0.0000, +0.0000] | −0.0000 [−0.0001, +0.0000] | −0.0000 [−0.0000, +0.0000] | +0.0000 [−0.0000, +0.0000] | 98.4% |
|  | 0.9 | −0.0000 [−0.0000, +0.0000] | −0.0000 [−0.0000, +0.0000] | −0.0000 [−0.0001, +0.0000] | −0.0000 [−0.0000, +0.0000] | +0.0000 [−0.0000, +0.0000] | 98.4% |

**This is the choice that matters most.** If the detector has a weight of 0.7 instead of 0.5, the cost of stale rules in SC4 falls from 0.062 to 0.020. With 0.9, no cost is left that could be told from zero, in SC2 or in SC4. Nor is a gain of maintenance shown. The remaining deficit against the detector shrinks as well.

**But the share of rows "decided by rules" does not fall,** and this is a trap. It counts the rows on which a rule has a say. With a weight of 0.9, the rule still has a say on just as many rows, but all arms detect almost exactly what the detector alone detects. The explanation that a rule gives then belongs to a decision that the detector has made. The coverage number does not show this. It follows from its definition.

**Table 6.51 — The threshold chosen again for each arm and weight (MCC after the change, 40 seeds)**

| Scenario | Weight of the detector | F | M-drift | M-drift − F | M-per − F |
|---|---|---:|---:|---:|---:|
| SC1 | 0.5 | 0.9739 | 0.9822 | +0.0083 [+0.0060, +0.0106] | +0.0077 [+0.0055, +0.0100] |
|  | 0.7 | 0.9868 | 0.9868 | −0.0000 [−0.0002, +0.0002] | +0.0000 [−0.0002, +0.0002] |
|  | 0.9 | 0.9869 | 0.9869 | +0.0000 [−0.0000, +0.0001] | +0.0000 [+0.0000, +0.0001] |
| SC2 | 0.5 | 0.9608 | 0.9709 | +0.0101 [+0.0068, +0.0135] | +0.0090 [+0.0057, +0.0123] |
|  | 0.7 | 0.9723 | 0.9758 | +0.0035 [+0.0019, +0.0051] | +0.0029 [+0.0015, +0.0043] |
|  | 0.9 | 0.9786 | 0.9788 | +0.0002 [−0.0000, +0.0005] | +0.0002 [−0.0001, +0.0005] |
| SC3 | 0.5 | 0.9964 | 0.9964 | +0.0000 [−0.0000, +0.0000] | +0.0007 [+0.0002, +0.0012] |
|  | 0.7 | 0.9983 | 0.9983 | 0 in every seed | −0.0000 [−0.0001, +0.0000] |
|  | 0.9 | 0.9980 | 0.9980 | 0 in every seed | −0.0000 [−0.0000, +0.0000] |
| SC4 | 0.5 | 0.8776 | 0.9568 | +0.0792 [+0.0645, +0.0938] | +0.0799 [+0.0653, +0.0945] |
|  | 0.7 | 0.9529 | 0.9589 | +0.0060 [−0.0016, +0.0137] | +0.0061 [−0.0016, +0.0138] |
|  | 0.9 | 0.9603 | 0.9602 | −0.0001 [−0.0001, −0.0000] | +0.0001 [−0.0001, +0.0003] |
| SC5 | 0.5 | 0.9735 | 0.9730 | −0.0004 [−0.0026, +0.0018] | −0.0005 [−0.0027, +0.0017] |
|  | 0.7 | 0.9727 | 0.9726 | −0.0001 [−0.0013, +0.0011] | −0.0003 [−0.0014, +0.0009] |
|  | 0.9 | 0.9693 | 0.9692 | −0.0001 [−0.0005, +0.0004] | −0.0001 [−0.0005, +0.0004] |
| SC6 | 0.5 | 0.9999 | 0.9999 | 0 in every seed | −0.0000 [−0.0000, +0.0000] |
|  | 0.7 | 0.9999 | 0.9999 | 0 in every seed | 0 in every seed |
|  | 0.9 | 0.9999 | 0.9999 | 0 in every seed | 0 in every seed |
| SC7 | 0.5 | 0.9887 | 0.9886 | −0.0001 [−0.0001, −0.0000] | −0.0000 [−0.0001, +0.0000] |
|  | 0.7 | 0.9887 | 0.9887 | +0.0000 [−0.0000, +0.0000] | +0.0000 [−0.0000, +0.0000] |
|  | 0.9 | 0.9887 | 0.9887 | −0.0000 [−0.0000, +0.0000] | +0.0000 [−0.0000, +0.0000] |

In the main analysis all arms share one threshold. If each arm chooses its own, the gain of maintenance in SC4 is a little larger (0.079) and in SC2 a little smaller (0.010).

### 6.14.2 Another detector

**Table 6.52 — The second detector, an FT-Transformer (MCC, 10 seeds)**

| Scenario | Level | Cost of stale rules (H1) | Gain of maintenance (M-drift − F) | the same, minus the reference | Signal minus schedule | Maintained hybrid minus detector | Decided by rules |
|---|---|---:|---:|---:|---:|---:|---:|
| SC1 | FT-Transformer | +0.0014 [−0.0008, +0.0035] | +0.0008 [−0.0001, +0.0018] | −0.0016 [−0.0061, +0.0030] | +0.0001 [−0.0007, +0.0009] | −0.0011 [−0.0031, +0.0009] | 95.6% |
| SC2 | FT-Transformer | +0.0210 [−0.0081, +0.0501] | +0.0173 [−0.0072, +0.0419] | −0.0054 [−0.0438, +0.0330] | +0.0038 [−0.0018, +0.0094] | −0.0054 [−0.0103, −0.0005] | 88.8% |
| SC3 | FT-Transformer | +0.0001 [−0.0001, +0.0002] | 0 in every seed | +0.0000 [−0.0000, +0.0000] | −0.0000 [−0.0001, +0.0000] | −0.0001 [−0.0002, +0.0000] | 94.9% |
| SC4 | FT-Transformer | +0.1032 [+0.0766, +0.1297] | +0.0935 [+0.0694, +0.1176] | +0.0188 [−0.0277, +0.0654] | +0.0021 [−0.0042, +0.0083] | −0.0113 [−0.0178, −0.0049] | 86.9% |
| SC5 | FT-Transformer | +0.0004 [−0.0116, +0.0124] | +0.0067 [+0.0025, +0.0110] | +0.0075 [+0.0036, +0.0114] | +0.0002 [−0.0002, +0.0007] | +0.0060 [−0.0039, +0.0158] | 94.7% |
| SC6 | FT-Transformer | −0.0001 [−0.0002, +0.0001] | 0 in every seed | 0 in every seed | −0.0000 [−0.0001, +0.0000] | −0.0000 [−0.0001, +0.0001] | 97.3% |
| SC7 | FT-Transformer | +0.0000 [−0.0000, +0.0001] | −0.0001 [−0.0001, −0.0000] | −0.0002 [−0.0003, −0.0000] | +0.0000 [−0.0001, +0.0001] | −0.0001 [−0.0001, +0.0000] | 97.7% |

With the larger detector of another kind, the picture is much the same: a cost in SC4 (+0.103 [+0.077, +0.130]), one in SC2 that points the same way but is not established with 10 seeds, and none established elsewhere. The gain in SC5 (+0.007 [+0.002, +0.011]) is new; the first detector showed none.

### 6.14.3 Where the rules come from

**Table 6.53 — Where the rules come from (MCC, 10 seeds; the reference of the second level is the first)**

| Scenario | Level | Cost of stale rules (H1) | Gain of maintenance (M-drift − F) | the same, minus the reference | Signal minus schedule | Maintained hybrid minus detector | Decided by rules |
|---|---|---:|---:|---:|---:|---:|---:|
| SC1 | distilled, no fidelity test | +0.0024 [−0.0032, +0.0079] | +0.0010 [−0.0007, +0.0027] | −0.0014 [−0.0049, +0.0021] | −0.0002 [−0.0011, +0.0007] | −0.0028 [−0.0074, +0.0019] | 96.0% |
|  | learned from labels | +0.0026 [−0.0033, +0.0086] | +0.0000 [−0.0013, +0.0014] | −0.0009 [−0.0033, +0.0015] | −0.0004 [−0.0012, +0.0004] | −0.0053 [−0.0121, +0.0014] | 98.4% |
| SC2 | distilled, no fidelity test | +0.0317 [−0.0053, +0.0686] | +0.0228 [−0.0058, +0.0514] | +0.0000 [−0.0007, +0.0007] | +0.0018 [−0.0030, +0.0066] | −0.0111 [−0.0197, −0.0025] | 92.5% |
|  | learned from labels | +0.0140 [+0.0023, +0.0257] | +0.0092 [+0.0005, +0.0179] | −0.0136 [−0.0347, +0.0076] | +0.0006 [−0.0011, +0.0024] | −0.0069 [−0.0100, −0.0038] | 90.5% |
| SC3 | distilled, no fidelity test | +0.0006 [−0.0011, +0.0023] | −0.0000 [−0.0000, +0.0000] | 0 in every seed | +0.0019 [−0.0006, +0.0043] | −0.0023 [−0.0036, −0.0011] | 98.2% |
|  | learned from labels | +0.0004 [−0.0004, +0.0011] | +0.0000 [−0.0000, +0.0000] | +0.0000 [−0.0000, +0.0001] | +0.0012 [−0.0007, +0.0031] | −0.0017 [−0.0032, −0.0001] | 98.8% |
| SC4 | distilled, no fidelity test | +0.0761 [+0.0383, +0.1139] | +0.0744 [+0.0373, +0.1114] | −0.0003 [−0.0009, +0.0004] | +0.0034 [−0.0046, +0.0115] | −0.0032 [−0.0046, −0.0018] | 80.9% |
|  | learned from labels | +0.0754 [+0.0373, +0.1134] | +0.0754 [+0.0371, +0.1136] | +0.0010 [−0.0009, +0.0029] | +0.0028 [−0.0011, +0.0067] | −0.0033 [−0.0049, −0.0018] | 94.9% |
| SC5 | distilled, no fidelity test | −0.0043 [−0.0096, +0.0010] | −0.0008 [−0.0056, +0.0040] | +0.0000 [−0.0000, +0.0000] | −0.0009 [−0.0025, +0.0007] | +0.0044 [−0.0004, +0.0091] | 95.3% |
|  | learned from labels | −0.0053 [−0.0100, −0.0005] | +0.0012 [−0.0006, +0.0029] | +0.0020 [−0.0032, +0.0071] | −0.0005 [−0.0016, +0.0006] | +0.0065 [+0.0018, +0.0112] | 96.6% |
| SC6 | distilled, no fidelity test | −0.0001 [−0.0001, +0.0000] | 0 in every seed | 0 in every seed | +0.0000 [−0.0000, +0.0001] | +0.0000 [+0.0000, +0.0001] | 98.8% |
|  | learned from labels | −0.0000 [−0.0001, +0.0001] | 0 in every seed | 0 in every seed | −0.0000 [−0.0001, +0.0000] | +0.0001 [+0.0000, +0.0001] | 99.8% |
| SC7 | distilled, no fidelity test | −0.0000 [−0.0001, +0.0001] | +0.0000 [−0.0001, +0.0002] | −0.0000 [−0.0001, +0.0000] | −0.0012 [−0.0035, +0.0010] | −0.0000 [−0.0002, +0.0001] | 98.7% |
|  | learned from labels | −0.0002 [−0.0004, −0.0001] | −0.0001 [−0.0001, −0.0000] | −0.0001 [−0.0003, −0.0000] | −0.0000 [−0.0001, +0.0000] | −0.0000 [−0.0001, +0.0000] | 98.0% |

Without the test of agreement with the detector, hardly anything changes. For rules learned from the labels, the estimated cost of going stale is lower in SC2 (0.014 against 0.032), but the difference is not established. In SC4 it is lower by 0.0007 only. No difference in the gain of maintenance was established, apart from a meaningless 0.0001 in SC7. In coverage there are some. The largest is in SC4, where no difference in the gain was shown: rules learned from labels kept 95% of the rows after the change, the others 81%. In SC3, SC5, SC6 and SC7 the difference is about one percentage point.

### 6.14.4 Without a test for new rules

**Table 6.54 — Every new rule accepted without a test (MCC, 10 seeds)**

| Scenario | Level | Gain of maintenance (M-drift − F) | the same, minus the reference | Signal minus schedule | Maintained hybrid minus detector | Decided by rules |
|---|---|---:|---:|---:|---:|---:|
| SC1 | accept all | −0.0011 [−0.0063, +0.0041] | −0.0035 [−0.0056, −0.0014] | +0.0011 [−0.0038, +0.0061] | −0.0048 [−0.0067, −0.0029] | 98.1% |
| SC2 | accept all | +0.0155 [−0.0102, +0.0411] | −0.0073 [−0.0149, +0.0003] | +0.0005 [−0.0074, +0.0085] | −0.0183 [−0.0315, −0.0052] | 99.3% |
| SC3 | accept all | −0.0002 [−0.0005, +0.0002] | −0.0001 [−0.0005, +0.0002] | +0.0050 [+0.0009, +0.0090] | −0.0024 [−0.0036, −0.0013] | 98.2% |
| SC4 | accept all | +0.0517 [+0.0254, +0.0780] | −0.0229 [−0.0334, −0.0124] | +0.0105 [+0.0027, +0.0183] | −0.0258 [−0.0366, −0.0150] | 98.6% |
| SC5 | accept all | +0.0009 [−0.0034, +0.0053] | +0.0018 [−0.0011, +0.0046] | +0.0026 [−0.0002, +0.0054] | +0.0061 [+0.0007, +0.0115] | 99.3% |
| SC6 | accept all | 0 in every seed | 0 in every seed | +0.0001 [+0.0000, +0.0002] | +0.0000 [+0.0000, +0.0001] | 98.8% |
| SC7 | accept all | −0.0000 [−0.0002, +0.0001] | −0.0001 [−0.0002, −0.0000] | −0.0015 [−0.0038, +0.0008] | −0.0001 [−0.0002, −0.0000] | 99.2% |

If every new rule is accepted unchecked, the rules decide more rows in five of the seven scenarios, and the gain of maintenance shrinks in SC4 (by 0.023) and in SC1 (by 0.004). In SC2 the estimate points the same way, in SC5 the other way; neither is established. **Where maintenance had much to repair, testing new rules before they are used paid off.** Its price is coverage.

### 6.14.5 When the labels arrive

**Table 6.55 — Labels at once, or after 10,000 rows instead of 5,000 (MCC, 10 seeds)**

| Scenario | Level | Cost of stale rules (H1) | Gain of maintenance (M-drift − F) | the same, minus the reference | Signal minus schedule | Maintained hybrid minus detector | Decided by rules |
|---|---|---:|---:|---:|---:|---:|---:|
| SC1 | at once | +0.0031 [−0.0019, +0.0082] | +0.0031 [−0.0012, +0.0075] | +0.0008 [−0.0004, +0.0019] | +0.0004 [−0.0009, +0.0018] | −0.0013 [−0.0023, −0.0004] | 95.0% |
|  | 10,000 rows | +0.0024 [−0.0027, +0.0075] | +0.0024 [−0.0007, +0.0055] | +0.0000 [−0.0012, +0.0012] | +0.0004 [−0.0004, +0.0012] | −0.0013 [−0.0035, +0.0008] | 94.0% |
| SC2 | at once | +0.0331 [−0.0063, +0.0725] | +0.0299 [−0.0056, +0.0654] | +0.0071 [−0.0000, +0.0143] | +0.0056 [−0.0004, +0.0115] | −0.0054 [−0.0097, −0.0010] | 91.7% |
|  | 10,000 rows | +0.0298 [−0.0047, +0.0643] | +0.0190 [−0.0071, +0.0452] | −0.0037 [−0.0079, +0.0005] | +0.0006 [−0.0044, +0.0056] | −0.0129 [−0.0221, −0.0038] | 91.6% |
| SC3 | at once | +0.0006 [−0.0010, +0.0023] | −0.0000 [−0.0001, +0.0001] | −0.0000 [−0.0001, +0.0000] | −0.0001 [−0.0016, +0.0015] | −0.0023 [−0.0035, −0.0012] | 98.2% |
|  | 10,000 rows | +0.0006 [−0.0010, +0.0023] | 0 in every seed | +0.0000 [−0.0000, +0.0000] | +0.0005 [−0.0015, +0.0025] | −0.0023 [−0.0034, −0.0011] | 98.2% |
| SC4 | at once | +0.0891 [+0.0466, +0.1317] | +0.0864 [+0.0438, +0.1289] | +0.0117 [+0.0058, +0.0176] | +0.0063 [+0.0002, +0.0124] | −0.0042 [−0.0070, −0.0014] | 86.2% |
|  | 10,000 rows | +0.0642 [+0.0330, +0.0955] | +0.0638 [+0.0325, +0.0950] | −0.0109 [−0.0165, −0.0053] | +0.0038 [−0.0058, +0.0134] | −0.0019 [−0.0037, −0.0000] | 77.5% |
| SC5 | at once | +0.0022 [−0.0002, +0.0046] | +0.0017 [−0.0032, +0.0066] | +0.0025 [−0.0005, +0.0055] | +0.0004 [−0.0003, +0.0011] | +0.0003 [+0.0000, +0.0007] | 95.3% |
|  | 10,000 rows | −0.0001 [−0.0043, +0.0041] | −0.0007 [−0.0055, +0.0042] | +0.0002 [−0.0040, +0.0043] | +0.0008 [−0.0006, +0.0023] | +0.0018 [−0.0025, +0.0061] | 95.0% |
| SC6 | at once | −0.0001 [−0.0001, +0.0000] | 0 in every seed | 0 in every seed | +0.0000 [−0.0000, +0.0000] | +0.0000 [+0.0000, +0.0001] | 98.8% |
|  | 10,000 rows | −0.0001 [−0.0001, +0.0000] | 0 in every seed | 0 in every seed | +0.0000 [−0.0000, +0.0001] | +0.0000 [+0.0000, +0.0001] | 98.8% |
| SC7 | at once | −0.0001 [−0.0002, +0.0000] | +0.0000 [−0.0001, +0.0002] | −0.0000 [−0.0001, +0.0001] | −0.0000 [−0.0001, +0.0001] | +0.0000 [−0.0001, +0.0001] | 98.5% |
|  | 10,000 rows | −0.0000 [−0.0001, +0.0000] | +0.0001 [+0.0000, +0.0002] | +0.0000 [−0.0001, +0.0001] | −0.0000 [−0.0001, +0.0001] | +0.0000 [−0.0001, +0.0001] | 97.8% |

Labels that come at once raise the gain of maintenance in SC4 by 0.012, and labels that come twice as late lower it by 0.011. The cost of stale rules is there in all three cases. In SC5, the advantage of the hybrid over the detector is 0.0044 in these 10 seeds. It is smaller if labels come at once (0.0003), and also if they come later (0.0018). Neither change is established, so this table does not explain the advantage.

### 6.14.6 How much evidence is collected

**Table 6.56 — Evidence from 5,000 or 15,000 rows instead of 10,000 (MCC, 10 seeds)**

| Scenario | Level | Gain of maintenance (M-drift − F) | the same, minus the reference | Signal minus schedule | Maintained hybrid minus detector | Decided by rules |
|---|---|---:|---:|---:|---:|---:|
| SC1 | 5,000 rows | +0.0031 [−0.0012, +0.0075] | +0.0008 [+0.0001, +0.0014] | +0.0004 [−0.0020, +0.0029] | −0.0005 [−0.0018, +0.0007] | 94.3% |
|  | 15,000 rows | +0.0022 [−0.0018, +0.0062] | −0.0001 [−0.0006, +0.0004] | +0.0006 [−0.0004, +0.0017] | −0.0014 [−0.0029, +0.0001] | 95.0% |
| SC2 | 5,000 rows | +0.0251 [−0.0054, +0.0556] | +0.0024 [+0.0002, +0.0045] | +0.0041 [−0.0009, +0.0092] | −0.0087 [−0.0156, −0.0018] | 90.9% |
|  | 15,000 rows | +0.0217 [−0.0064, +0.0498] | −0.0010 [−0.0028, +0.0007] | +0.0020 [−0.0024, +0.0064] | −0.0121 [−0.0211, −0.0031] | 91.4% |
| SC3 | 5,000 rows | −0.0001 [−0.0002, +0.0001] | −0.0000 [−0.0001, +0.0001] | +0.0000 [−0.0012, +0.0012] | −0.0023 [−0.0035, −0.0012] | 98.2% |
|  | 15,000 rows | 0 in every seed | +0.0000 [−0.0000, +0.0000] | +0.0002 [−0.0013, +0.0016] | −0.0023 [−0.0034, −0.0011] | 98.2% |
| SC4 | 5,000 rows | +0.0721 [+0.0365, +0.1078] | −0.0025 [−0.0044, −0.0007] | −0.0029 [−0.0049, −0.0009] | −0.0054 [−0.0073, −0.0034] | 82.2% |
|  | 15,000 rows | +0.0699 [+0.0354, +0.1043] | −0.0048 [−0.0074, −0.0021] | +0.0027 [−0.0035, +0.0090] | −0.0076 [−0.0103, −0.0050] | 75.0% |
| SC5 | 5,000 rows | −0.0006 [−0.0055, +0.0043] | +0.0002 [−0.0011, +0.0015] | +0.0005 [−0.0028, +0.0037] | +0.0046 [−0.0010, +0.0101] | 94.3% |
|  | 15,000 rows | −0.0002 [−0.0053, +0.0048] | +0.0006 [−0.0006, +0.0018] | −0.0004 [−0.0017, +0.0009] | +0.0049 [+0.0006, +0.0092] | 95.1% |
| SC6 | 5,000 rows | 0 in every seed | 0 in every seed | +0.0001 [−0.0000, +0.0002] | +0.0000 [+0.0000, +0.0001] | 98.8% |
|  | 15,000 rows | 0 in every seed | 0 in every seed | +0.0000 [−0.0000, +0.0001] | +0.0000 [+0.0000, +0.0001] | 98.8% |
| SC7 | 5,000 rows | +0.0001 [+0.0000, +0.0002] | +0.0000 [−0.0001, +0.0002] | +0.0001 [−0.0000, +0.0002] | +0.0000 [−0.0001, +0.0002] | 98.6% |
|  | 15,000 rows | +0.0001 [−0.0000, +0.0002] | +0.0000 [−0.0000, +0.0001] | −0.0000 [−0.0001, +0.0001] | +0.0000 [−0.0000, +0.0001] | 97.9% |

Both less and more evidence than 10,000 rows did slightly worse in SC4. In SC2, 5,000 rows did slightly better. All these differences are below 0.005.

---
## 6.15 Would other data have changed the result?

**Figure 6.20 — The cost of stale rules (H1) as planned, and with other data (95% intervals)**

![Sixteen pairs of intervals. On the corrected data the cost rises in SC2 to 0.035 and falls in SC4 to 0.020; SC1 and SC3 turn slightly negative. On the further streams of SC5 to SC7 it lies at zero. Other new attacks in SC4 give 0.06 to 0.08. In SC7 the botnet gives 0.11 and the port scan 0.06, the others between about zero and 0.02](figures/res-robustness.svg)

### 6.15.1 The corrected data

CIC-IDS2017 is known for errors in its labels and features. A corrected version exists, and the four scenarios were repeated on it. These tests carry the same error rates as those on the original data, and are not adjusted across scenarios either: the chance of at least one false claim over six scenarios could reach 0.81. The same holds for the further streams of §6.15.2. In all of §6.15, SC1 is exploratory.

**Table 6.57 — The four scenarios from CIC-IDS2017 repeated on the corrected version of the data (40 seeds; another outcome in bold)**

| Scenario | Hypothesis | Original data | Outcome | Corrected data | p, sign-flip | Trimmed mean and 95% interval | Outcome |
|---|---|---:|---:|---:|---:|---:|---:|
| SC1, pattern B → none | H1 | +0.0027 [+0.0002, +0.0052] | positive | −0.0016 [−0.0019, −0.0013] | <0.001 | −0.0014 [−0.0016, −0.0012] | **negative** |
|  | HR | +0.0031 [+0.0012, +0.0050] | positive | +0.0000 [−0.0000, +0.0000] | – | – | **not evaluable** |
|  | H2 | +0.0019 [+0.0003, +0.0035] | positive | −0.0000 [−0.0000, +0.0000] | – | – | **not evaluable** |
|  | H3 | +0.0001 [−0.0003, +0.0005] | equivalent | −0.0005 [−0.0006, −0.0003] | – | – | **not evaluable** |
|  | H5 | −0.0012 [−0.0018, −0.0007] | negative | +0.0019 [+0.0016, +0.0021] | <0.001 | +0.0017 [+0.0015, +0.0019] | **positive** |
|  | H2m | −0.0601 [−0.0696, −0.0505] | negative | −0.0001 [−0.0002, +0.0001] | – | – | **not evaluable** |
|  | H3m | −0.0035 [−0.0090, +0.0020] | equivalent | −0.0026 [−0.0042, −0.0009] | – | – | **not evaluable** |
| SC2, pattern B → B | H1 | +0.0236 [+0.0128, +0.0344] | positive | +0.0348 [+0.0289, +0.0407] | <0.001 | +0.0412 [+0.0325, +0.0499] | positive |
|  | HR | +0.0157 [+0.0072, +0.0242] | positive | +0.0275 [+0.0224, +0.0326] | <0.001 | +0.0331 [+0.0251, +0.0411] | positive |
|  | H2 | −0.0058 [−0.0098, −0.0019] | negative | −0.0255 [−0.0306, −0.0204] | <0.001 | −0.0298 [−0.0379, −0.0217] | negative |
|  | H3 | +0.0019 [+0.0003, +0.0034] | equivalent | +0.0032 [+0.0019, +0.0045] | <0.001 | +0.0020 [+0.0008, +0.0033] | equivalent, small difference |
|  | H5 | −0.0100 [−0.0129, −0.0071] | negative | −0.0073 [−0.0082, −0.0064] | <0.001 | −0.0079 [−0.0089, −0.0069] | negative |
|  | H2m | −0.0236 [−0.0510, +0.0039] | not shown | −0.0161 [−0.0204, −0.0118] | <0.001 | −0.0157 [−0.0213, −0.0100] | **negative** |
|  | H3m | −0.0052 [−0.0167, +0.0062] | equivalent, seed-dependent | −0.0063 [−0.0128, +0.0002] | <0.001 | −0.0076 [−0.0154, +0.0001] | **equivalent** |
| SC3, pattern none → none | H1 | +0.0005 [−0.0001, +0.0012] | not shown | −0.0012 [−0.0014, −0.0009] | <0.001 | −0.0012 [−0.0014, −0.0011] | **negative** |
|  | HR | −0.0000 [−0.0000, +0.0000] | not evaluable | −0.0000 [−0.0000, +0.0000] | – | – | not evaluable |
|  | H2 | +0.0000 [−0.0000, +0.0000] | not evaluable | +0.0000 [−0.0000, +0.0000] | – | – | not evaluable |
|  | H3 | −0.0004 [−0.0009, +0.0002] | not evaluable | −0.0001 [−0.0002, −0.0000] | – | – | not evaluable |
|  | H5 | −0.0020 [−0.0025, −0.0015] | negative | +0.0013 [+0.0010, +0.0015] | <0.001 | +0.0014 [+0.0012, +0.0016] | **positive** |
|  | H2m | +0.0001 [−0.0002, +0.0005] | not evaluable | +0.0004 [−0.0002, +0.0011] | – | – | not evaluable |
|  | H3m | +0.0215 [+0.0179, +0.0251] | not evaluable | +0.0136 [+0.0103, +0.0169] | – | – | not evaluable |
| SC4, pattern B → B | H1 | +0.0617 [+0.0445, +0.0788] | positive | +0.0198 [+0.0056, +0.0341] | <0.001 | +0.0020 [−0.0038, +0.0079] | positive |
|  | HR | +0.0593 [+0.0423, +0.0764] | positive | +0.0136 [+0.0018, +0.0254] | 0.060 | −0.0001 [−0.0001, −0.0000] | positive |
|  | H2 | +0.0154 [+0.0109, +0.0198] | positive | +0.0001 [+0.0000, +0.0002] | 0.008 | +0.0001 [+0.0000, +0.0001] | positive |
|  | H3 | +0.0003 [−0.0017, +0.0023] | equivalent | −0.0004 [−0.0015, +0.0006] | <0.001 | +0.0002 [+0.0001, +0.0004] | equivalent |
|  | H5 | −0.0040 [−0.0055, −0.0025] | negative | −0.0065 [−0.0098, −0.0031] | <0.001 | −0.0020 [−0.0060, +0.0020] | negative |
|  | H2m | −0.3778 [−0.3833, −0.3723] | negative | −0.4059 [−0.4101, −0.4018] | <0.001 | −0.4057 [−0.4118, −0.3996] | negative |
|  | H3m | +0.0626 [+0.0434, +0.0817] | superior | +0.0245 [+0.0024, +0.0466] | 0.013 | +0.0200 [−0.0154, +0.0553] | **equivalent** |

**In SC2, the main results stand:** pattern B on both versions, with the same direction for H1, HR, H2 and H5, and both checks agree. The cost rises from 0.024 to 0.035, and the gain from 0.016 to 0.028.

**In SC4, the planned tests give the same outcomes, but on weaker ground.** The cost falls from 0.062 to 0.020, and the gain from 0.059 to 0.014. Both rest on 5 of the 40 seeds, in which the hybrid with frozen rules catches less than half of the new attack late in the stream (exploratory, §6.19.2). In the middle of the seeds there is nothing left: the trimmed mean is +0.002 [−0.004, +0.008] for the cost and −0.0001 for the gain. The sign-flip test confirms the cost (p < 0.001), but not the gain (p = 0.06). On the corrected data, the remaining deficit of the hybrid also vanishes from the trimmed mean. The lead of withdrawing over adding in SC4 shrinks even more, from 0.015 to 0.0001. It is still told apart from zero, but it is too small to matter. There, refreshing the confidence contributes as much as each of these two (0.0046 of 0.0136): any one of the three operations alone recovers the whole gain. The advantage of the signal over the schedule in correct rule coverage also shrinks, from 0.063 to 0.025, and the outcome changes from *superior* to *equivalent*.

**In SC1 and SC3, the small results do not stand.** On the corrected data the estimate of the cost turns negative in both, a small gain, and rules help the detector a little instead of hurting it. (In SC3 a cost had not been shown on the original data either.) The results of these two scenarios depend on the version of the data, and nothing should be built on them.

The fixed sentences, first for SC1, then for SC3:

> The same tests on the corrected data, 40 seeds: pattern none (original, 40 seeds: B). Other outcomes than on the original data with as many seeds: H1 negative (original: positive); HR not evaluable (original: positive); H2 not evaluable (original: positive); H3 not evaluable (original: equivalent); H5 positive (original: negative); H2m not evaluable (original: negative); H3m not evaluable (original: equivalent).

> The same tests on the corrected data, 40 seeds: pattern none (original, 40 seeds: none). Other outcomes than on the original data with as many seeds: H1 negative (original: not shown); H5 positive (original: negative).

### 6.15.2 Further streams

Forty seeds on one stream show how much a result depends on chance in training. They do not show whether it depends on the traffic that happened to be drawn. For this, SC5 to SC7 were repeated on eight further streams each.

**Table 6.58 — SC5 to SC7 on eight further streams each (five seeds per stream; intervals over the streams)**

| Scenario | Hypothesis | Main stream, 40 seeds | Outcome there | Mean over 8 further streams | Streams with a value above 0 |
|---|---|---:|---:|---:|---:|
| SC5 | H1 | −0.0029 [−0.0053, −0.0004] | not shown | +0.0001 [−0.0027, +0.0030] | 6 of 8 |
|  | HR | +0.0009 [−0.0009, +0.0027] | not shown | −0.0003 [−0.0036, +0.0029] | 5 of 8 |
|  | H2 | −0.0009 [−0.0026, +0.0007] | not shown | −0.0000 [−0.0020, +0.0019] | 3 of 8 |
|  | H3 | +0.0000 [−0.0005, +0.0005] | equivalent | −0.0001 [−0.0010, +0.0009] | 3 of 8 |
|  | H5 | +0.0053 [+0.0030, +0.0076] | positive | +0.0009 [−0.0013, +0.0031] | 3 of 8 |
|  | H2m | −0.0688 [−0.0940, −0.0436] | negative | −0.0055 [−0.0319, +0.0208] | 5 of 8 |
|  | H3m | −0.0009 [−0.0071, +0.0053] | equivalent | +0.0033 [−0.0001, +0.0066] | 6 of 8 |
| SC6 | H1 | −0.00003 [−0.00006, −0.00001] | not shown | −0.00013 [−0.00033, +0.00007] | 3 of 8 |
|  | HR | 0 in every seed | not evaluable | 0 in every seed | not evaluable |
|  | H2 | 0 in every seed | not evaluable | 0 in every seed | not evaluable |
|  | H3 | +0.00001 [−0.00000, +0.00002] | not evaluable | +0.00003 [−0.00000, +0.00005] | not evaluable |
|  | H5 | +0.00002 [+0.00001, +0.00003] | positive | +0.00015 [−0.00008, +0.00037] | 6 of 8 |
|  | H2m | 0 in every seed | not evaluable | 0 in every seed | not evaluable |
|  | H3m | −0.00394 [−0.00581, −0.00208] | not evaluable | −0.00023 [−0.00433, +0.00388] | not evaluable |
| SC7 | H1 | −0.00004 [−0.00007, −0.00001] | not shown | −0.00010 [−0.00022, +0.00001] | 2 of 8 |
|  | HR | +0.00003 [−0.00002, +0.00007] | not shown | −0.00015 [−0.00025, −0.00005] | 0 of 8 |
|  | H2 | −0.00002 [−0.00006, +0.00002] | not shown | +0.00015 [+0.00005, +0.00025] | 8 of 8 |
|  | H3 | −0.00004 [−0.00007, −0.00000] | equivalent | −0.00007 [−0.00012, −0.00002] | 0 of 8 |
|  | H5 | −0.00003 [−0.00006, +0.00000] | not shown | −0.00008 [−0.00017, +0.00002] | 2 of 8 |
|  | H2m | −0.07649 [−0.08331, −0.06966] | negative | −0.08270 [−0.09443, −0.07098] | 0 of 8 |
|  | H3m | +0.01843 [+0.00919, +0.02767] | equivalent, small difference | +0.01212 [−0.00201, +0.02625] | 5 of 8 |

> H3, equivalent, was shown on the one stream of SC5. The further streams did not confirm it (-9e-05, 95% interval [-0.001, +0.001], 90% interval [-0.001, +0.001]). Maintenance showed no measurable gain there, so equivalence would be trivial.

> H2m, negative, was shown on the one stream of SC5. The further streams did not confirm it (-0.006, 95% interval [-0.032, +0.021]).

> H3m, equivalent, was shown on the one stream of SC5. The further streams did not confirm it (+0.003, 95% interval [-1e-04, +0.007], 90% interval [+0.001, +0.006]). Maintenance showed no measurable gain there, so equivalence would be trivial.

And for SC7:

> The further streams confirm the outcome of H2m, H3m.

> H3, equivalent, was shown on the one stream of SC7. The further streams did not confirm it (-7e-05, 95% interval [-1e-04, -2e-05], 90% interval [-1e-04, -3e-05]). Maintenance showed no measurable gain there, so equivalence would be trivial.

**In plain words:** none of the four results of SC5 was confirmed. The one that matters most is the advantage of the hybrid over the detector alone. It was 0.005 on the main stream. On the further ones it is +0.001 on average, with an interval that includes zero, and above zero in only three of eight. The equivalences were not refuted: their values lie far inside the margin on the further streams too. They fail the rule because maintenance showed no measurable gain in detection there. That two arms without a gain differ little says nothing about when to maintain.

In SC7, the two results on rule coverage were confirmed: addition ahead of withdrawal, and the equivalence of signal and schedule. The small advantage of the signal within that equivalence was not (+0.012 [−0.002, +0.026]). On its further streams, maintenance made detection worse in all eight, but by 0.00015, about two wrong decisions among 80,000.

### 6.15.3 Other new attacks

SC4 and SC7 each use one new attack. Nine further versions put another one in its place, three in SC4 and six in SC7, with 10 seeds each. Everything else stays the same.

**Table 6.59 — SC4 and SC7 with another new attack (10 seeds, estimates with 95% intervals)**

| Scenario | New attack | H1 | HR | H2 | H3 | H5 | H2m |
|---|---|---:|---:|---:|---:|---:|---:|
| SC4 | as planned (FTP password guessing) | +0.0761 [+0.0382, +0.1139] | +0.0746 [+0.0379, +0.1113] | +0.0203 [+0.0101, +0.0306] | +0.0038 [−0.0042, +0.0117] | −0.0029 [−0.0040, −0.0017] | −0.3756 [−0.3847, −0.3665] |
|  | SSH password guessing | +0.0755 [+0.0385, +0.1125] | +0.0744 [+0.0382, +0.1105] | +0.0203 [+0.0103, +0.0303] | +0.0004 [−0.0037, +0.0046] | −0.0025 [−0.0046, −0.0005] | −0.3727 [−0.3821, −0.3633] |
|  | Slowloris | +0.0602 [+0.0305, +0.0899] | +0.0434 [+0.0194, +0.0675] | −0.0262 [−0.0410, −0.0114] | +0.0013 [−0.0063, +0.0090] | −0.0182 [−0.0266, −0.0097] | −0.0041 [−0.0211, +0.0129] |
|  | SlowHTTPTest | +0.0723 [+0.0376, +0.1071] | +0.0626 [+0.0316, +0.0936] | +0.0245 [+0.0108, +0.0381] | −0.0018 [−0.0105, +0.0068] | −0.0111 [−0.0227, +0.0005] | −0.3016 [−0.3221, −0.2810] |
| SC7 | as planned (SSH password guessing) | −0.0000 [−0.0001, +0.0001] | +0.0001 [−0.0000, +0.0002] | −0.0001 [−0.0002, +0.0000] | −0.0000 [−0.0001, +0.0000] | −0.0000 [−0.0001, +0.0001] | −0.0767 [−0.0973, −0.0562] |
|  | Slowloris | +0.0093 [+0.0040, +0.0147] | +0.0026 [+0.0018, +0.0035] | −0.0000 [−0.0004, +0.0004] | −0.0042 [−0.0081, −0.0004] | −0.0068 [−0.0120, −0.0017] | −0.0135 [−0.0285, +0.0014] |
|  | GoldenEye | −0.0037 [−0.0056, −0.0019] | +0.0000 [−0.0000, +0.0001] | −0.0000 [−0.0001, +0.0000] | +0.0004 [−0.0001, +0.0010] | +0.0037 [+0.0019, +0.0054] | −0.0049 [−0.0099, +0.0002] |
|  | DDoS-HOIC | +0.0182 [−0.0056, +0.0420] | +0.0112 [−0.0053, +0.0277] | −0.0004 [−0.0009, +0.0001] | −0.0056 [−0.0124, +0.0011] | −0.0071 [−0.0158, +0.0016] | −0.1173 [−0.1911, −0.0435] |
|  | DDoS-LOIC-UDP | +0.0162 [+0.0025, +0.0298] | +0.0053 [−0.0062, +0.0168] | +0.0001 [+0.0001, +0.0002] | −0.0037 [−0.0069, −0.0005] | −0.0109 [−0.0166, −0.0053] | −0.3565 [−0.3942, −0.3188] |
|  | botnet | +0.1130 [+0.0888, +0.1372] | +0.0935 [+0.0683, +0.1187] | +0.0027 [−0.0015, +0.0069] | −0.0037 [−0.0094, +0.0021] | −0.0196 [−0.0274, −0.0119] | −0.3065 [−0.3492, −0.2638] |
|  | port scan | +0.0575 [+0.0543, +0.0608] | +0.0543 [+0.0487, +0.0599] | +0.0187 [+0.0064, +0.0310] | +0.0090 [+0.0007, +0.0172] | −0.0033 [−0.0077, +0.0011] | −0.2398 [−0.3248, −0.1549] |

> These versions share all other rows with the scenario. They are estimates and enter no synthesis.

**In SC4, the cost appears with every new attack,** at 0.06 to 0.08. **In SC7, it depends on the attack.** The planned one gives nothing, GoldenEye a small gain, HOIC an estimate that is not established. Slowloris and LOIC-UDP cost about 0.01 and 0.02, the port scan 0.058, and the botnet 0.113, the largest cost over all rows of any stream in the study. (The value for LOIC-UDP needs care: in 960 of the 2,000 rows of this attack, the total header length is negative, an error of the tool that made the files, §5.3 and protocol §11.8.)

This is important for reading SC7. On its own, it looks as if stale rules were harmless on the second dataset. They are not: with the botnet and the port scan they did as much harm as in SC4. **On the second dataset, too, stale rules can cost detection; it depends on the attack.** The kind of attack alone does not settle it either. Guessing SSH passwords costs 0.076 in SC4 and nothing in SC7, Slowloris 0.060 and 0.009. What differs is whether the old rules cover the attack (§6.19.1, exploratory). These are estimates, made to see how far a result reaches. They enter no synthesis.

In SC4, the order of adding and withdrawing turns round with one of the three attacks (Slowloris). The answer to RQ2 thus depends on the attack as well.

### 6.15.4 Rows that a detector could simply recognise

In these datasets, many rows of the stream equal some row of the training data in every feature except the times. Such rows can be recognised instead of judged. This table leaves them out.

**Table 6.60 — Only rows that equal no training row in the features that do not measure time (estimates with 95% intervals)**

| Scenario | Benign rows left, after the change | Attack rows left | H1 | HR | H2 | H3 | H5 | H2m | H3m |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SC1 | 47.3% | 43.6% | +0.0070 [+0.0020, +0.0119] | +0.0079 [+0.0041, +0.0117] | +0.0051 [+0.0019, +0.0084] | +0.0006 [−0.0001, +0.0013] | +0.0002 [−0.0012, +0.0017] | +0.0056 [−0.0009, +0.0120] | −0.0059 [−0.0102, −0.0016] |
| SC2 | 43.6% | 58.7% | +0.0422 [+0.0229, +0.0614] | +0.0285 [+0.0130, +0.0440] | −0.0112 [−0.0181, −0.0043] | +0.0040 [+0.0012, +0.0067] | −0.0157 [−0.0199, −0.0115] | −0.0343 [−0.0620, −0.0065] | −0.0077 [−0.0228, +0.0073] |
| SC3 | 44.1% | 43.4% | +0.0015 [+0.0003, +0.0027] | −0.0000 [−0.0000, +0.0000] | +0.0000 [−0.0000, +0.0000] | +0.0003 [−0.0007, +0.0014] | −0.0030 [−0.0044, −0.0017] | +0.0003 [−0.0004, +0.0009] | +0.0245 [+0.0190, +0.0299] |
| SC4 | 44.5% | 57.4% | +0.1142 [+0.0827, +0.1457] | +0.1116 [+0.0797, +0.1436] | +0.0253 [+0.0178, +0.0328] | +0.0029 [−0.0004, +0.0062] | −0.0041 [−0.0066, −0.0016] | −0.4278 [−0.4339, −0.4216] | +0.0761 [+0.0551, +0.0972] |
| SC5 | 15.3% | 20.7% | −0.0958 [−0.1272, −0.0644] | +0.0147 [+0.0085, +0.0209] | −0.0127 [−0.0174, −0.0080] | +0.0006 [−0.0011, +0.0022] | +0.0259 [+0.0140, +0.0379] | +0.0085 [−0.0166, +0.0335] | +0.0104 [−0.0007, +0.0215] |
| SC6 | 27.2% | 7.5% | −0.0002 [−0.0005, +0.0001] | 0 in every seed | 0 in every seed | +0.0001 [−0.0000, +0.0003] | +0.0000 [−0.0000, +0.0001] | 0 in every seed | −0.0311 [−0.0389, −0.0233] |
| SC7 | 23.6% | 30.3% | −0.0010 [−0.0017, −0.0004] | +0.0001 [−0.0000, +0.0003] | −0.0001 [−0.0002, +0.0001] | −0.0001 [−0.0002, +0.0000] | −0.0000 [−0.0001, +0.0001] | −0.2547 [−0.2775, −0.2320] | +0.0632 [+0.0336, +0.0927] |

**In SC2 and SC4, all effects on detection become larger** without these rows: the cost of stale rules is +0.114 in SC4 and +0.042 in SC2. The easy rows had diluted them.

**In SC5, the picture changes, and in favour of rules.** Only 15% of the benign and 21% of the attack rows remain. On these, rules cost much *less* after the change than before it (−0.096). Maintenance gains 0.015, and the maintained hybrid is 0.026 ahead of the detector alone. This looks like a strong hint that rules can help on natural traffic, but two facts weaken it. First, 6,245 of the 7,909 attack rows that remain after the change are one wave of DDoS, the same single event as in §6.19.3. Second, the −0.096 comes mostly from *before* the change. There the rules cost 0.085, a value that rests on 321 attack rows. After it, frozen rules are ahead by 0.011. The further streams did not confirm the advantage over all rows, and they were not examined for this part of them.

---

## 6.16 Against a method from outside

The adaptive random forest is a well-known method for changing data. It learns from every row as soon as its label arrives. Here it ran with its default settings, and with the same late labels.

**Table 6.61 — The adaptive random forest, and the three arms minus it (MCC, 10 seeds, estimates without tests)**

| Scenario | Forest, before | Forest, after | N minus forest, after | F minus forest | M-drift minus forest |
|---|---:|---:|---:|---:|---:|
| SC1 | 0.9481 | 0.9209 | +0.0663 [+0.0332, +0.0993] | +0.0626 [+0.0271, +0.0981] | +0.0650 [+0.0314, +0.0986] |
| SC2 | 0.9742 | 0.9513 | +0.0270 [+0.0127, +0.0412] | −0.0069 [−0.0475, +0.0338] | +0.0159 [−0.0009, +0.0327] |
| SC3 | 0.9777 | 0.9635 | +0.0344 [+0.0254, +0.0433] | +0.0321 [+0.0236, +0.0406] | +0.0321 [+0.0236, +0.0406] |
| SC4 | 0.9857 | 0.9724 | −0.0137 [−0.0160, −0.0114] | −0.0912 [−0.1272, −0.0553] | −0.0166 [−0.0186, −0.0146] |
| SC5 | 0.9316 | 0.9517 | +0.0192 [−0.0061, +0.0446] | +0.0244 [+0.0004, +0.0484] | +0.0236 [−0.0027, +0.0499] |
| SC6 | 0.9987 | 0.9985 | +0.0013 [+0.0009, +0.0018] | +0.0014 [+0.0009, +0.0018] | +0.0014 [+0.0009, +0.0018] |
| SC7 | 0.9983 | 0.9893 | −0.0007 [−0.0037, +0.0024] | −0.0007 [−0.0039, +0.0024] | −0.0007 [−0.0037, +0.0024] |

**Figure 6.21 — The arms of the study minus the adaptive random forest after the change (MCC, 10 seeds, 95% intervals, no tests)**

![Seven groups of three intervals. In SC1 and SC3 all three arms are ahead, by 0.03 to 0.07. In SC4 all are behind: the detector by 0.014, the maintained hybrid by 0.017, frozen rules by 0.09. In SC5 and SC7 the intervals of the detector and the maintained hybrid include zero](figures/res-arf.svg)

The detector of the study was better in SC1, SC2, SC3 and SC6. No difference was established in SC5 and SC7. **In SC4 it was worse, and so was the maintained hybrid.** The forest learns from every row as soon as its label arrives, the detector in two steps. But it is also another kind of model, so the study cannot say which of the two makes the difference.

> Late labels are a known handicap for a forest with drift detectors.

This comparison says whether the study worked with a weak detector. By and large it did not. It does not say which method is best, since neither side was tuned for the other's strengths.

---

## 6.17 The cost in computing time

**Table 6.62 — Computing time per seed on one processor core: the detector, the first rules, and maintenance (decisions about rules + collecting their evidence; first detector)**

| Scenario | Training the detector, s | Its stream with updates, s | First rules, s | M-drift | M-per | M-reb |
|---|---:|---:|---:|---:|---:|---:|
| SC1 | 8.2 | 2.6 | 2.8 | 9 ms + 5.2 s | 21 ms + 10.4 s | 5 ms + 5.2 s |
| SC2 | 6.6 | 2.6 | 3.0 | 12 ms + 5.3 s | 25 ms + 10.6 s | 5 ms + 5.3 s |
| SC3 | 8.5 | 0.7 | 2.9 | 1 ms + 0.3 s | 30 ms + 10.6 s | 0 ms + 0.3 s |
| SC4 | 8.0 | 2.5 | 2.9 | 7 ms + 5.2 s | 19 ms + 10.5 s | 4 ms + 5.2 s |
| SC5 | 2.8 | 11.8 | 2.6 | 41 ms + 24.6 s | 45 ms + 29.4 s | 13 ms + 24.6 s |
| SC6 | 11.0 | 0.5 | 2.4 | 0 ms + 0.0 s | 15 ms + 8.8 s | 0 ms + 0.0 s |
| SC7 | 11.8 | 2.2 | 2.5 | 8 ms + 4.5 s | 17 ms + 9.0 s | 5 ms + 4.5 s |

**The decisions about rules cost next to nothing:** a few hundredths of a second for a whole stream. **What costs is the evidence** that these decisions rest on: comparing every rule with the rows that it covered, and training the trees from which new rules come. In SC5 this takes 25 to 29 seconds for 443,500 rows. In four of the constructed scenarios, maintenance on a schedule costs twice as much as by signal, because it takes place twice as often. In SC3 and SC6 the signal cost next to nothing, because it hardly ever fired.

Three remarks belong to these times. They are processor times of the first detector, whose runs were made one after another on a laptop. The times of the two detectors are not compared with each other, because they ran on different hardware. And the times of the second detector, on the graphics card, are not given here: the fast mode of the processor (*turbo*) was switched off for almost all of its runs. Its first run had it on nearly throughout, and its wall-clock time includes three pauses of 12 minutes in total for cooling (§6.4.2).

The larger cost is not in the table. It is the *labels*: every step of maintenance builds its new rules from 10,000 labelled rows and tests all rules on the next 10,000. In a real network, somebody has to provide these labels.

---

## 6.18 The values of the early check

Before the experiments, a check on two streams of its own had asked one thing: is there any cost of stale rules at all, or can the study stop here (§6.3)? Only its verdict, *go*, was known. These are its values.

**Table 6.63 — The two streams of the early check (40 seeds; MCC and coverage with half of the 95% interval)**

| Stream | N before | N after | F before | F after | Decided by rules, before | after | H1 with 95% interval |
|---|---:|---:|---:|---:|---:|---:|---:|
| EC1 | 0.9981 ± 0.0001 | 0.9830 ± 0.0014 | 0.9976 ± 0.0003 | 0.9748 ± 0.0041 | 0.968 ± 0.011 | 0.959 ± 0.011 | +0.0078 [+0.0046, +0.0109] |
| EC2 | 0.9954 ± 0.0002 | 0.9585 ± 0.0002 | 0.9927 ± 0.0003 | 0.9108 ± 0.0172 | 0.985 ± 0.004 | 0.986 ± 0.004 | +0.0450 [+0.0276, +0.0624] |

Both streams showed a cost of stale rules, 0.008 and 0.045 MCC. The rules decided almost all rows before the change, as the check required. These numbers belong to no scenario and enter no synthesis.

---

## 6.19 Exploratory: where does the cost come from?

**Nothing in this part was planned.** The questions arose when the results had been seen. The answers can suggest an explanation, but they confirm nothing. The decision log lists all calculations of this kind that were recorded, also those that did not fit. No others are known to the author.

### 6.19.1 Which new attacks do the old rules call benign?

**Table 6.64 — Exploratory: what the frozen rules say about the rows of the new attack, and how many of them are caught from 20,000 rows after the change**

| New attack | Seeds | Rules say benign | say attack | say nothing | Caught by the detector alone | Caught with frozen rules | H1 (MCC) |
|---|---:|---:|---:|---:|---:|---:|---:|
| SC2: GoldenEye, changed | 40 | 40.3% | 0.0% | 59.7% | 97.8% | 78.1% | +0.0236 |
| SC2, corrected data | 40 | 38.3% | 0.0% | 61.7% | 98.7% | 70.7% | +0.0348 |
| SC4: FTP password guessing | 40 | 99.7% | 0.1% | 0.2% | 99.2% | 43.8% | +0.0617 |
| SC4, corrected data | 40 | 100.0% | 0.0% | 0.0% | 99.8% | 87.2% | +0.0198 |
| SC4: SSH password guessing | 10 | 99.9% | 0.0% | 0.1% | 97.8% | 28.9% | +0.0755 |
| SC4: Slowloris | 10 | 75.7% | 8.4% | 15.9% | 91.0% | 39.5% | +0.0602 |
| SC4: SlowHTTPTest | 10 | 95.9% | 0.7% | 3.4% | 96.1% | 30.3% | +0.0723 |
| SC7: SSH password guessing | 40 | 0.0% | 0.0% | 100.0% | 100.0% | 100.0% | −0.0000 |
| SC7: GoldenEye | 10 | 3.7% | 70.3% | 26.0% | 99.8% | 99.8% | −0.0037 |
| SC7: Slowloris | 10 | 78.6% | 1.2% | 20.2% | 98.3% | 95.0% | +0.0093 |
| SC7: DDoS-HOIC | 10 | 29.0% | 0.0% | 71.0% | 99.9% | 89.6% | +0.0182 |
| SC7: DDoS-LOIC-UDP | 10 | 100.0% | 0.0% | 0.0% | 99.9% | 94.7% | +0.0162 |
| SC7: botnet | 10 | 100.0% | 0.0% | 0.0% | 99.0% | 13.7% | +0.1130 |
| SC7: port scan | 10 | 92.7% | 6.5% | 0.8% | 62.4% | 13.4% | +0.0575 |

*For LOIC-UDP, nearly half of the rows have a faulty header length (§6.15.3).*

The table suggests a simple condition: stale rules cost detection only when an old benign rule covers the new attack. In SC4 this was so for nearly all rows of the new attack, and with the planned attack of SC7 for none. Where the rules said nothing, the detector was free to learn, and did.

The condition is necessary here, but not sufficient. In SC7 the rules also called LOIC-UDP benign, always, and Slowloris mostly. Still, the hybrid caught about 95% of both (§6.19.2 returns to this).

### 6.19.2 Why does it hit some seeds and not others?

All seeds of a scenario see the same rows. What differs is the detector, and with it the threshold τ, which each seed chooses for itself on the development data. It lay between 0.14 and 0.78 in SC4.

In the main analysis, a rule and the detector have equal weight. From this it follows by calculation (§3.5.8, Table 3.14, for τ = 0.5) that a benign rule with full confidence can be overruled only if the detector's probability is at least 2τ. If τ is above 0.5, no probability is high enough: **the rule has a veto.** (At exactly 0.5, only a probability of exactly 1 would do.) For an attack rule it is the reverse. It has a veto if τ is 0.5 or less. With equal weights, a rule of full confidence thus has a veto on one of the two sides, and which side it is depends on the seed. Real rules are not quite so confident: in SC4 at most 0.9998 for benign rules, and down to 0.90 for attack rules. Close to a threshold of 0.5 they can therefore be overruled by a detector that is almost certain.

**Table 6.65 — Exploratory: the threshold τ of a seed, and what frozen rules add to the errors of the detector after the change (means)**

| Scenario | τ, lowest to highest | Seeds with τ below 0.5 | H1 | More false alarms, share of benign rows | More missed attacks, share of attacks | Seeds with τ of 0.5 or more | H1 | More false alarms | More missed attacks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SC1 | 0.26 to 0.82 | 7 | +0.0173 | 0.41% | −0.2% | 33 | −0.0004 | 0.01% | 0.2% |
| SC2 | 0.11 to 0.71 | 26 | +0.0055 | 0.02% | 1.2% | 14 | +0.0572 | −0.02% | 10.4% |
| SC3 | 0.07 to 0.74 | 24 | +0.0016 | 0.05% | 0.0% | 16 | −0.0011 | −0.01% | 0.3% |
| SC4 | 0.14 to 0.78 | 18 | +0.0037 | 0.03% | 0.9% | 22 | +0.1091 | −0.01% | 18.6% |
| SC5 | 0.04 to 0.52 | 35 | −0.0017 | −0.08% | −0.0% | 5 | −0.0110 | −0.01% | −1.6% |
| SC6 | 0.50 to 0.54 | 0 | – | – | – | 40 | −0.0000 | −0.00% | 0.0% |
| SC7 | 0.50 to 0.50 | 0 | – | – | – | 40 | −0.0000 | −0.00% | 0.0% |

The data fit this. In SC4, the cost is +0.109 in the 22 seeds with a threshold of 0.5 or more, and +0.004 in the 18 others. Late in the stream, the hybrid with frozen rules catches 0.4% of the new attack in the first group, and 97.0% in the second. The detector alone catches 99% in both. SC2 shows the same division, less sharply. In SC1 it is the other way round, as it should be: there the new traffic is benign, attack rules do the harm, and the cost lies in the 7 seeds with a *low* threshold, as false alarms.

**Does it hold where it was not found?** The dividing line was drawn on the main streams. Table 6.66 applies it to all other streams with a new or changed attack.

**Table 6.66 — Exploratory: the same dividing line in every stream with a new or changed attack: the share caught from 20,000 rows after the change**

| New attack | Seeds with τ below 0.5 | Rules say benign | Caught by the detector alone | Caught with frozen rules | Seeds with τ of 0.5 or more | Rules say benign | Caught by the detector alone | Caught with frozen rules |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SC2: GoldenEye, changed | 26 | 35.4% | 98.6% | 93.4% | 14 | 49.3% | 96.5% | 49.5% |
| SC2, corrected data | 10 | 37.5% | 99.1% | 97.0% | 30 | 38.6% | 98.6% | 61.9% |
| SC4: FTP password guessing | 18 | 99.7% | 99.4% | 97.0% | 22 | 99.7% | 99.0% | 0.4% |
| SC4, corrected data | 36 | 100.0% | 99.8% | 96.9% | 4 | 100.0% | 99.7% | 0.0% |
| SC4: SSH password guessing | 3 | 99.9% | 98.6% | 96.2% | 7 | 99.9% | 97.4% | 0.0% |
| SC4: Slowloris | 3 | 64.8% | 96.3% | 90.6% | 7 | 80.4% | 88.7% | 17.6% |
| SC4: SlowHTTPTest | 3 | 94.3% | 98.3% | 94.1% | 7 | 96.5% | 95.1% | 3.0% |
| SC7: SSH password guessing | 0 | – | – | – | 40 | 0.0% | 100.0% | 100.0% |
| SC7: GoldenEye | 0 | – | – | – | 10 | 3.7% | 99.8% | 99.8% |
| SC7: Slowloris | 0 | – | – | – | 10 | 78.6% | 98.3% | 95.0% |
| SC7: DDoS-HOIC | 0 | – | – | – | 10 | 29.0% | 99.9% | 89.6% |
| SC7: DDoS-LOIC-UDP | 0 | – | – | – | 10 | 100.0% | 99.9% | 94.7% |
| SC7: botnet | 0 | – | – | – | 10 | 100.0% | 99.0% | 13.7% |
| SC7: port scan | 0 | – | – | – | 10 | 92.7% | 62.4% | 13.4% |

In SC4 it holds with every attack, and on the corrected data. There, only 4 of the 40 seeds have a threshold of 0.5 or more, instead of 22. This fits the smaller cost on the corrected data (0.020 instead of 0.062). In SC2 it is the other way round: 30 seeds instead of 14, and a larger cost. The three other attacks of SC4 are a weaker test than the corrected data, because they use the same detectors as the main stream.

In SC7 the line cannot be tested, since every seed has a threshold of 0.50. At exactly this value the rule has not quite a veto. The detector wins if its probability is at least as high as the confidence of the rule, which is 0.98 or more. Whether that is why Slowloris and LOIC-UDP were mostly caught there, and the botnet was not, was not examined.

**What this means.** "Equal weight" sounds like a compromise. By the calculation above, it gives fully confident rules of one class the last word, however sure the detector is: benign rules in some seeds, attack rules in others. That benign rules have such a veto at equal weights and a threshold above 0.5 had been noted before this study, in the earlier project (§4.13.3). New here is that it divides the seeds of SC4. With a weight of 0.7 for the detector, a benign rule has a veto only if τ is above 0.7, which is so in 7 of the 40 seeds of SC4. With 0.9 it would have to be above 0.9, which never occurs. This would explain why the cost shrinks with the weight as it does in §6.14.1.

**What it does not explain.** A veto is not needed for harm. The largest cost of the study, 0.113 with the botnet in SC7, arose where no rule had one. Two dividing lines were tried, the second after the first had been seen. In SC3 the two groups hardly differ. In SC5, the five seeds with a high threshold even gained from frozen rules. In SC6 and SC7 all seeds lie on one side. Nor was the threshold assigned by chance: it comes from the training of the seed, and seeds with a high threshold may differ in other ways too.

### 6.19.3 How much of the advantage in SC5 is one event?

**Table 6.67 — Exploratory: SC5 without the first windows after the change (differences in MCC with 95% intervals, 40 seeds)**

| Difference | Whole region after the change | Without the first 5,000 rows | Without the first 10,000 rows |
|---|---:|---:|---:|
| M-drift − N | +0.0053 [+0.0030, +0.0076] | +0.0013 [+0.0003, +0.0023] | +0.0001 [−0.0009, +0.0011] |
| F − N | +0.0044 [+0.0019, +0.0070] | +0.0003 [−0.0018, +0.0024] | −0.0010 [−0.0032, +0.0012] |
| M-drift − F | +0.0009 [−0.0009, +0.0027] | +0.0010 [−0.0010, +0.0030] | +0.0011 [−0.0010, +0.0032] |

The advantage of the hybrid over the detector alone in SC5 falls from 0.005 to 0.001 if the first 5,000 rows after the boundary are left out, and to zero without the first 10,000. In that first window the detector alone does badly in some of the seeds, and the rules do not. **The rules served as a safety net in one bad moment (exploratory).** That is a real kind of help. But one moment on one stream does not show how often it can be counted on.

**What the moment was.** Right after the boundary, a wave of DDoS begins: 6,245 flows within about 7,200 rows. No row of this attack was in the training data. In 27 of the 40 seeds the detector recognised it anyway, and caught 99.5% of the attacks in the first window. In the 13 others it caught 80.5%. The frozen rules called every flow of the wave an attack, in all 40 seeds, and the hybrid caught them all.

These 13 seeds are the 13 in which a frozen rule was found to be "valid but unfaithful" (Table 6.48). The help that this table counts therefore comes from one attack rule per seed and one event, not from many cases. In principle this is SC4 over again: an attack that nobody had seen falls entirely under an old rule. There the old rule happened to say "benign". Here it happened to say "attack".

### 6.19.4 A weak spot of the synthesis

The synthesis estimates how far the scenarios lie apart. When the numbers were checked, it turned out that in some of the pooled estimates two different answers fit the data nearly as well. The table has five lines, but three of those for H3 are the same calculation: SC3 and SC6 cannot be evaluated for H3, so leaving them out changes nothing.

**Table 6.68 — Diagnostic: syntheses in which the spread between scenarios has two almost equally likely values**

| Hypothesis | Scenarios pooled | τ, more likely | log-likelihood | Pooled estimate | τ, less likely | log-likelihood | Pooled estimate |
|---|---|---:|---:|---:|---:|---:|---:|
| H1 | without SC4 | 0.0000 | 16.86 | −0.0000 [−0.0001, +0.0000] | 0.0086 | 15.62 | +0.0031 [−0.0091, +0.0154] |
| H3 | SC2 to SC7 (primary) | 0.0000 | 19.10 | −0.0000 [−0.0001, +0.0000] | 0.0004 | 18.99 | +0.0002 [−0.0009, +0.0013] |
| H3 | without SC3 | 0.0000 | 19.10 | −0.0000 [−0.0001, +0.0000] | 0.0004 | 18.99 | +0.0002 [−0.0009, +0.0013] |
| H3 | without SC4 | 0.0007 | 12.29 | +0.0004 [−0.0019, +0.0027] | 0.0000 | 12.26 | −0.0000 [−0.0002, +0.0001] |
| H3 | without SC6 | 0.0000 | 19.10 | −0.0000 [−0.0001, +0.0000] | 0.0004 | 18.99 | +0.0002 [−0.0009, +0.0013] |

The reason is that SC7, and for H1 also SC6, vary so little from seed to seed that they claim nearly all the weight, as soon as the spread between the scenarios is taken to be small. The program chose the more likely answer, as the protocol says. No conclusion changes with the other one: H1 stays without a direction, and H3 stays far inside its margin. But the narrow intervals in these lines, such as ±0.0001 for H3, look far more exact than the study is.

---

## 6.20 What the results say, and what they do not

**Table 6.69 — The five research questions, and what the results answer**

| Question | Answer | How firm |
|---|---|---|
| **RQ1.** How do rules go stale, and what does it cost? | Outside SC5, most rules stay valid. Leaving the rules unchanged cost 0.024 MCC in SC2 and 0.062 in SC4. In the other four confirmatory scenarios no cost was shown. In SC2 and SC4, old benign rules covered 40% and 99.7% of the changed or new attack (exploratory) | Both hold when adjusted over all six. On the corrected data SC2 holds; SC4 passes the test, but rests on 5 of 40 seeds. Each is one constructed stream. There is no general statement over all scenarios (not adjusted) |
| **RQ2.** Which operations repair it? | Adding rules in SC2, where a known attack changes; withdrawing them in SC4, where a new attack falls under an old rule. In SC4, either replaces much of the other. Refreshing and reactivating contributed little on the original data | SC4 holds when adjusted over all six, SC2 does not. On the corrected data the lead of withdrawing in SC4 shrinks to 0.0001, refreshing contributes as much as either, and the lead of adding in SC2 grows. The order depends on the attack. Over the scenarios together, rebuilding the whole layer was not shown to be worse in detection (not adjusted); in SC5 it was worse by 0.006 |
| **RQ3.** Does a drift signal beat a schedule? | In detection the two were equivalent within ±0.03 MCC in every scenario where it could be tested; the mean differences were at most 0.004 (98% intervals). In correct rule coverage the signal was better in SC4 | Only SC2 and SC4 carry information, because maintenance gained something there. The schedule took twice as many steps. For detection, the only synthesis that meets its rule (not adjusted). The further streams did not confirm it for SC5 and SC7, since maintenance showed no measurable gain there. The better coverage in SC4 lies outside the adjustment over six scenarios, and on the corrected data the two are equivalent |
| **RQ4.** What happens to transparency? | Where maintenance improved detection, coverage fell: in SC2 by 5 points, and in SC4 by 15 on average and by 70 for a short time. Elsewhere coverage changed by 2 points at most | An estimate. Coverage says how many rows rules decide, not whether anybody understands them |
| **RQ5.** When do rules help the detector? | Seldom in these streams. The hybrid with maintenance stayed behind the detector alone in SC2, SC3 and SC4. It was ahead in SC5, as were frozen rules, and by a meaningless 0.00002 in SC6. In SC3 and SC6, hardly any or no maintenance by signal took place | The advantage in SC5 was not confirmed on further streams. It comes mostly from one bad moment of the detector (exploratory). The deficit in SC3 turns round on the corrected data |

*The chance of at least one false claim is at most 0.10 within a scenario and could reach 0.81 over six. Labels are assumed complete, correct, and late by a fixed 5,000 rows.*

**The method from outside.** In SC4, the adaptive random forest was better than the hybrid with maintained rules, by 0.017 [0.015, 0.019], and better than the detector alone, by 0.014 (ten seeds, estimates). The protocol asks for this among the main results (§4.5.1). In no other scenario was it shown to be better than either (§6.16).

**What the results do not say:**

- *They do not say that rules are harmless where no cost was shown.* On those four streams, the test intervals leave no room for a cost above 0.0014 MCC. But this holds for these streams only. In SC7, other attacks in the same stream did cost detection.
- *They do not say how often this happens in practice.* Six of the seven streams were built, to contain a change of a certain kind. SC5 is the only one that keeps the order of a recording, as a sample, and its attacks were staged.
- *They do not say that maintenance is worth its effort.* Repaired rules came close to the detector alone. They did not surpass it, except in SC5, which was not confirmed, and by a meaningless amount in SC6. Whoever wants only detection can leave the rules out. Rules need another reason, such as the wish to have decisions that can be read.
- *They do not say that people understand the system better.* Nobody was asked.

Chapter 7 discusses what follows from this.
