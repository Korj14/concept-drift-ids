# Chapter 6 — Results

> **Manuscript status.** Begun on 25 December 2026, at the close of Stage 4 (computing plan and early check). **It holds no result on any research question yet.** So far it reports what the study will cost in computing time, and one word: the verdict of the early check. The experiments of Stage 5, their verification and their analysis follow. The numbers are times measured on made-up traffic, counts of runs, and moments in time; each table says which. No independent person has reviewed it.

---

## 6.1 What is known at this point

**Table 6.1 — What Stage 4 has settled, and what it has not**

| Question | Answer after Stage 4 | Where |
|---|---|---|
| Can the study be computed on the computer at hand? | Yes, without cutting anything | §6.2 |
| Is there a reason to stop before the experiments? | No. The early check says *go* | §6.3 |
| Do stale rules cost anything, and how much? | Not known. The values of the early check are sealed | Stage 7 |
| Does maintenance help, and which kind? | Not known. No maintained rule layer has run on real traffic | Stage 7 |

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

## 6.4 What comes next

Stage 5 makes the remaining 930 runs, and more if the seed-number rule asks for them. Stage 6 verifies them before any outcome is read. Only then are the results opened, and this chapter goes on.
