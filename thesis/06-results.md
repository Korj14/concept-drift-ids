# Chapter 6 — Results

> **Manuscript status.** Begun on 25 December 2026, at the close of Stage 4 (computing plan and early check), and continued on 26 December, at the close of Stage 5 (experiments) and Stage 6 (verification). **It holds no result on any research question yet.** So far it reports the computing plan, the one-word verdict of the early check, how the 1,010 runs were made, and that their verification has passed. The outcomes are still sealed, and nobody has read them. The analysis follows. The numbers are computing times, counts of runs, and moments in time; each table says which. No independent person has reviewed it.

---

## 6.1 What is known at this point

**Table 6.1 — What Stages 4 to 6 have settled, and what they have not**

| Question | Answer after Stage 6 | Where |
|---|---|---|
| Can the study be computed on the computer at hand? | Yes, without cutting anything | §6.2 |
| Is there a reason to stop before the experiments? | No. The early check says *go* | §6.3 |
| Have all planned runs been made? | Yes: 1,010 of 1,010, and none failed | §6.4.1 |
| How many seeds does each scenario need? | 40, the smallest number that the rule allows, in all seven | §6.4.3 |
| Are the records complete and unchanged? | Yes. The verification has passed | §6.5 |
| Do stale rules cost anything, and how much? | Not known. All outcomes are sealed | Stage 7 |
| Does maintenance help, and which kind? | Not known. The maintained rule layers have run on real traffic, and their outcomes are sealed | Stage 7 |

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
    B --> C["04:40:18<br/>First run starts"]
    C --> D["04:48:48<br/>80 runs ended"]
    D --> E["04:49:02<br/>Verdict: go"]
    E --> F["04:49:16<br/>Fingerprints of the<br/>80 runs committed"]
```

The plan was committed to the public repository before the first run. The note of the check holds the verdict and the fingerprints of all 80 runs. It was copied into a second repository fourteen seconds after the verdict, so a later change of the sealed files would show.

### 6.3.2 The verdict

**The verdict is *go*.** The program gives out this one word; all values stay sealed until the verification of Stage 6 has passed.

**Table 6.4 — What the verdict means, and what it does not**

| It means | It does not mean |
|---|---|
| In at least one of the two streams, the rules took part in the decisions | That the rules were good or bad |
| In that stream, the data do not show the effect of stale rules on detection to be smaller than 0.03 MCC | That an effect has been shown. If the results vary much from seed to seed (an SD of 0.06), a *go* comes about in 45% of cases even without one (simulation, §4.13.1) |
| The full study may find something to explain | That stale rules do harm. The direction plays no part in the rule, and is not known |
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

The study ran on an ordinary laptop, and four things happened that a reader should know of. None of them can change a prediction or a score, because every run draws its random numbers from its own scenario, seed and purpose. Some of them change how long a run took.

**Table 6.6 — Events during the runs, and what they touch**

| Event | What was done | Outcomes touched | Times touched |
|---|---|---|---|
| The computer was found on battery two minutes into the graphics part | The run (SC1, second detector, seed 1000) was stopped, set aside, and repeated from the start with the same seed. From then on the program ran on mains power only | No | No; the repeated run is timed anew |
| Windows was updated between the two parts (build 26200 to 26300) | Nothing. The program, the libraries and the driver of the graphics card stayed the same | No difference is expected. The second detector ran only after the update, so all its arms share the same system | Possibly |
| The processor overheated three times during the first graphics run | The run was frozen for 3, 6 and 3 minutes, and went on where it stood. In a test beforehand, a small training that was frozen four times ended with exactly the same weights | No | Wall-clock time of this one run includes the pauses; its processor time does not |
| The processor's turbo was switched off for the rest of the graphics part | A setting of Windows. It lowers the speed of the processor, not what it computes. No pause was needed afterwards | No | Yes: 69 runs without turbo, one almost wholly with it, and the whole processor part with it |

For the cost outcome (§4.11), this means two things. Computing times of the two detectors are not compared with each other. And wall-clock times are those of a computer in daily use, with other programs beside the study; the processor time is the cleaner measure. Arms within one run are timed under the same conditions.

### 6.4.3 The number of seeds

After the first 40 seeds, the program computed how many each scenario needs (§4.12.6). **The answer is 40 in all seven, the smallest number that the rule allows.** No scenario is labelled underpowered, and no run was added.

This gives a little away: the differences between signal-driven and scheduled maintenance vary little enough from seed to seed for 40 seeds to suffice for H3. The protocol accepts this in advance [protocol §8.5]. It says nothing about the direction or the size of any effect.

### 6.4.4 Computing time

**Figure 6.3 — Hours of computing, planned and needed, one run after another (plan: made-up traffic; needed: real traffic)**

![Paired horizontal bars for eight kinds of run. On the processor every kind needed between about a third and three fifths of the planned time; the second detector on the graphics card needed about 16 hours where 15 were planned](figures/run-hours.svg)

The processor part took just under 11 hours, where the plan had about 26. The planned times had been measured with several runs side by side, which slows each of them down. Whether the rule layers on real traffic were also smaller is not known, since the numbers of rules are sealed. The graphics part took 16.2 hours, where the plan had 15.4. Leaving out the paused first run, a run took between 9 and 11 minutes in SC5, and between 10 and 21 in the other scenarios.

### 6.4.5 What is known before the seal is opened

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

## 6.6 What comes next

Stage 7 opens the results. The frozen program computes them once, as the protocol lays down (§4.12), and writes the statements that the claim map fixed in advance. This chapter then goes on.
