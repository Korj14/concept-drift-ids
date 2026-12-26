# Chapter 5 — Implementation and verification

> **Manuscript status.** Written on 24 and 25 December 2026, at the close of Stage 3 (implementation). It describes the program that carries out the design of Chapter 4, and how it was checked. **It holds no result of the study.** Every number in it is one of four things, and each table or figure says which: a count of raw data rows, a setting, a measurement on **made-up traffic**, or a simulation with invented numbers. When Stage 3 ended, no detector of this study had been trained on real traffic, no rule had been made from it, and no score had been computed on it. The program was written and tested by an AI assistant (Claude) under the author's direction. Twelve cold readings by other AI agents compared it with the protocol, some of them only its latest corrections. No independent person has reviewed it.

---

## 5.1 What this chapter answers

Chapter 4 says what the study will do. A design on paper can still go wrong when it is turned into a program: a label can be read one row too early, a rule can act before its evidence is complete, a test can be run at the wrong level. Such faults do not announce themselves. They produce plausible numbers. This chapter therefore answers three questions.

**Table 5.1 — The three questions of this chapter**

| Question | Short answer | Where |
|---|---|---|
| What was built? | One program of 21 parts that makes the streams, runs detector and rule layers, computes the outcomes, tests the hypotheses and writes the sentences allowed by the claim map | §§5.2–5.9 |
| How do we know that it does what the protocol says? | 534 automatic tests, second versions of critical parts, written by the same assistant without shared code, twelve comparisons with the protocol by fresh AI readers (some only of the latest corrections), repeated simulations, and a rehearsal of the whole study on made-up traffic | §§5.4–5.12 |
| What could still be wrong? | The points in §5.15, which no test can exclude | §5.15 |

**Figure 5.1 — From the design to the frozen program**

```mermaid
flowchart LR
    P["Frozen protocol 1.4<br/>(Chapter 4)"] --> C["Program"]
    O["Open choices settled<br/>and recorded (§5.13)"] --> C
    R["Raw datasets"] -->|"rows built, counted,<br/>hashed; never scored"| S["Scenario streams"]
    M["Made-up traffic"] --> T["Tests and rehearsal"]
    C --> T
    T -->|"faults found<br/>and corrected"| C
    T --> F["Frozen program:<br/>hash and tag"]
    S --> F
    F --> E["Stage 4:<br/>computing plan, early check"]
```

**Two words used throughout.** *Real rows* are flows from the three datasets. They were read to build, count and fingerprint the streams, and for nothing else. *Made-up traffic* (synthetic data) is drawn from a random-number generator. Everything that trains, decides or scores was run on made-up traffic only.

---

## 5.2 The program at a glance

**Table 5.2 — The parts of the program, in the order in which data pass through them**

| Part | What it does | Protocol |
|---|---|---|
| `settings.py` | Every number of the protocol in one place; the arms, groups, factor levels, scenarios and seed blocks | all |
| `seeds.py` | The named random streams | §§5.2, 5.5 |
| `scenarios.py` | Builds from the raw files: SC1–SC7, EC1, EC2, the corrected-data versions, the further streams, and the versions with another new attack | §§10.1, 11 |
| `synthetic.py` | Makes the made-up traffic | §9 |
| `streams.py` | Holds a stream, and releases labels and rows only when they are due | §§5.2, 9 |
| `monitors.py` | The error monitor, the label-free monitor, and the clocks of every arm | §§4, 5.2, 5.3 |
| `detector.py` | Preprocessing, the detectors B1 and B2, training, threshold, updates, attributions | §§5.1, 5.2, 6 |
| `trajectory.py` | Phase A: runs the detector over a stream and records everything | §5.2 |
| `rules.py` | Rules, their evidence, the gate, and how rules are made | §§5.1, 5.4, 6 |
| `lifecycle.py` | The maintenance operator, the group of every effect, and the rebuild step | §§3, 5.6 |
| `arms.py` | Phase B: replays all arms over one recording; fusion | §§4, 5.4, 5.6 |
| `forest.py` | The outside reference, an adaptive random forest | §4.1 |
| `outcomes.py` | Scores, coverage, states of rules, stability; the first part that knows the boundary | §7 |
| `stats.py` | The statistical tests and the synthesis model | §§8.2, 8.4 |
| `analysis.py` | Estimands, tests per scenario, synthesis, secondary estimates | §§8.1–8.6 |
| `claims.py` | From results to the sentences fixed in advance | §8.7 |
| `blinded.py` | The seed-number rule and the verdict of the early check | §§8.5, 10.1 |
| `simulations.py` | Repeats the simulated error rates | §§8.5, 10.1 |
| `store.py` | Files, hashes, sealed results | §9 |
| `run.py` | One run after another, with a record of each | §§8.6, 9, 11.7, 11.8 |
| `programme.py` | The whole programme: all runs, seed numbers, verdict, verification, opening of the results | §§8.5, 9, 10 |

**Figure 5.2 — The program in four layers**

```mermaid
flowchart TB
    subgraph L1["1 Data"]
        A1["scenarios"] --> A3["streams"]
        A2["synthetic"] --> A3
    end
    subgraph L2["2 The system under study"]
        B1["detector + monitors"] --> B2["trajectory<br/>(Phase A)"]
        B2 --> B3["rules + lifecycle"] --> B4["arms<br/>(Phase B)"]
    end
    subgraph L3["3 Evaluation"]
        C1["outcomes"] --> C2["stats + analysis"] --> C3["claims"]
    end
    subgraph L4["4 Order and secrecy"]
        D1["run"] --> D2["store<br/>(sealed results)"] --> D3["programme"]
        D4["blinded"] --> D3
    end
    A3 --> B1
    B4 --> C1
    L4 -. "decides what runs<br/>and what may be read" .-> L2
    L4 -.-> L3
```

Layer 2 never reads anything from layer 3. The place of the designed change (the *boundary*) is stored apart from the stream, in an object that only layer 3 loads. A test searches the program text of the monitors, the recording, the rules, the operator and the arms for any mention of it.

**Table 5.3 — The software environment (fixed versions)**

| Component | Version | Used for |
|---|---|---|
| Python | 3.12.10 | Everything |
| PyTorch | 2.11.0 | The neural detectors |
| scikit-learn | 1.10.0 | Decision trees, mutual information, average precision, covariance |
| river | 0.27.0 | The ADWIN drift monitor and the adaptive random forest |
| shap | 0.54.1 | Reference for the attributions (GradientExplainer) |
| SciPy | 1.18.1 | Distributions |
| NumPy | 2.5.5 | Arrays, random numbers |
| pytest | 9.2.0 | Tests |

**One seed, one result.** Every random choice draws from a stream of its own, whose seed is computed from the scenario, the study seed and a name, such as "rows drawn for the update at row 45,312". No name contains an arm. Two arms that open maintenance at the same row therefore see the same random draws. A test runs one seed twice from nothing and compares: the detector's recording, every rule, every transaction and every outcome are identical to the last digit.

---

## 5.3 Building the scenario streams

### 5.3.1 From raw files to a stream

**Figure 5.3 — The steps of the scenario builder**

```mermaid
flowchart TB
    R["Raw files, fingerprint checked"] --> N["Drop rows with impossible values"]
    N --> D["Drop repeats, and rows whose values occur<br/>with both a benign and an attack label"]
    D --> P["Drop attack flows without payload"]
    P --> V["Drop benign rows that occur both<br/>with and without HTTPS"]
    V --> POOL["Sort each pool by a hash<br/>of its feature values"]
    POOL --> TAKE["Take rows from the top:<br/>training, development, stream"]
    TAKE --> ORD["Shuffle within blocks of 2,000<br/>by the scenario's fixed random stream"]
    ORD --> OUT["Stream, and apart from it:<br/>boundary and kind of every row"]
    OUT --> H["Counts and fingerprints<br/>into the manifest"]
```

The sorting by hash replaces any human choice of rows: nobody can prefer a "good" row, and a second person gets the same stream.

**Table 5.4 — The streams that were built (counts of rows; no detector involved)**

| Stream | Source | Training | Development | Before the change | After the change | Features |
|---|---|---:|---:|---:|---:|---:|
| SC1–SC4 (each) | CIC-IDS2017 | 60,000 | 20,000 | 40,000 | 80,000 | 68 |
| SC5 | APPRAISE | 75,500 | 56,500 | 90,000 | 353,500 | 16 |
| SC6, SC7 (each) | CSE-CIC-IDS2018, corrected | 60,000 | 20,000 | 40,000 | 80,000 | 68 |
| EC1, EC2 (each) | CIC-IDS2017, rows not used by SC1–SC4 | 60,000 | 20,000 | 40,000 | 80,000 | 68 |
| SC1–SC4 again (each) | CIC-IDS2017, corrected | 60,000 | 20,000 | 40,000 | 80,000 | 68 |
| SC5-s1 to SC5-s8 (each) | APPRAISE, flows that SC5 does not use | 75,000–75,500 | 56,500 | 90,000 | 352,620–353,500 | 16 |
| SC6 and SC7 on eight other days (16 streams, each) | CSE-CIC-IDS2018, corrected | 60,000 | 20,000 | 40,000 | 80,000 | 68 |
| SC4 with another new attack (3 streams, each) | CIC-IDS2017 | 60,000 | 20,000 | 40,000 | 80,000 | 68 |
| SC7 with another new attack (6 streams, each) | CSE-CIC-IDS2018, corrected | 60,000 | 20,000 | 40,000 | 80,000 | 68 |

Together these are 46 streams: 13 of protocol 1.3 and 33 that version 1.4 added (§4.9.6). Section 5.3.5 describes the added ones.

### 5.3.2 Can the streams be trusted?

Before the program was frozen, the data were audited for three things. *Integrity*: are the files complete and undamaged? *Reliability*: does the same recipe always give the same streams, also in other hands? *Validity*: do the streams contain the change they were designed to contain, and no other? The audit read all 83,242,024 raw rows and every row of the 46 streams. No detector was trained for it and nothing was scored.

**Table 5.5 — The audit of the data (counts and distances of raw rows; no detector involved)**

| Question | Check | Result |
|---|---|---|
| **Integrity** | | |
| Are the raw files complete? | Every cell of every row read; check sums of the archives | No incomplete row; every feature cell is a number, or marked as missing or infinite |
| Are they the files that others use? | Rows of each class in the original CIC-IDS2017 | 2,830,743 rows; all 15 classes as published by Ahmim et al. (2018) |
| Are the streams undamaged? | Fingerprints, missing values, repeated rows | All 46 as recorded; no missing value; no source row used twice within a stream |
| Is there any row with two labels? | The feature values of all rows compared | None in the 37 constructed streams; 189 rows in SC5, 392 to 1,555 in each of its further samples |
| **Reliability** | | |
| Same recipe, same streams? | Every stream built a second time from the raw files | All fingerprints identical |
| Same protocol, other program? | All 46 streams built again by separate programs that share no code with the builder (written by the same assistant) | Every value, label, position and source line equal |
| **Validity** | | |
| Does the change start where it should? | Kinds of traffic counted in every block of 2,000 rows | All blocks before row 40,000 are alike; the first that differs begins at row 40,000 |
| Does everything else stay the same? | 289 comparisons of one kind of traffic in two parts of a stream | Largest KS distance 0.07. Three have p < 0.05 after correction for the number of features, where up to 14 would be no surprise; none remains after correction for the number of comparisons |
| Is the change large? | New traffic against old traffic of the same class | Median KS distance over the features between 0.29 and 1.00 |
| Is the order inside a block random? | Positions of the attacks, runs of equal labels | The places of the attacks: yes. The runs of equal labels: a little more uneven than usual (p = 0.02); see below |
| Are the labels believable? | Time, machines and ports of each attack family, where the files hold them | As described by the makers of the datasets |

The *KS distance* compares one feature in two groups of rows. It is 0 if the feature is distributed alike in both, and 1 if the groups do not overlap.

**One result needed a second look.** In 24 different orders of rows, equal labels follow each other a little less evenly than chance usually has it. One stream deviates by 3.0 standard deviations, and all 24 together are more uneven than 98 of 100 sets of random orders. Either the shuffle is faulty, or this is chance. The shuffle was therefore run under 4,000 names that the study does not use. Its orders are ordinary: 8 lie beyond 3 standard deviations, and 11 are expected. So it is chance, and small: 240 runs in 36,020. The orders follow from names that were fixed first, and none was drawn again.

**Figure 5.4 — What stays the same and what changes in the constructed streams of protocol 1.3 (raw rows, no detector)**

![Left: for each of the twelve constructed streams, the largest distance found in unchanged traffic, at most 0.07, beside the typical distance of the new traffic from the old, between 0.29 and 1.00. Right: the share of stream rows whose values, times left out, also occur in training, between 41 and 93 percent](figures/impl-audit.svg)

*Left: orange, the largest KS distance of any feature in ten comparisons of traffic that should not change; blue, the median KS distance of the designed change (the smallest, if there are several old kinds). Right: the share of rows after the boundary whose values, leaving out the features that measure time, also occur in some training row.*

### 5.3.3 One flaw in the published files

In seven of the eight original CIC-IDS2017 files, most columns hold large values with three digits only. A pause of 16.4 seconds stands there as 16,400,000 microseconds, where Monday's file would say, for example, 16,412,345. The project did not know this before the audit.

**Table 5.6 — Does the rounding matter?**

| Question | Answer |
|---|---|
| Which streams mix rounded and full values? | SC1 and EC1 only: benign traffic from Monday, attacks from other days |
| Could a detector tell attack from benign by the number of digits? | In principle. The values differ by at most 0.5%, which is at most 0.004 standard deviations of the training data, in about 10% of the rows |
| Does it coincide with the designed change? | No. The old and the new benign traffic of SC1 both come from Monday |
| Is there a check without it? | Yes. The corrected files, on which SC1 is repeated, do not have the flaw |

**Decision:** the data stay as published, and the flaw is reported. Changing them after the design was frozen would create a dataset that nobody else has, to remove an effect too small to matter.

### 5.3.4 What the data cannot do

**Table 5.7 — Limits of the streams that the audit found**

| Limit | Size | Consequence |
|---|---|---|
| Much of a stream repeats what training showed | Without the features that measure time, 53% to 93% of the rows equal some training row; in SC5 and its samples, 83% to 86%. By class, the range is wider (Figure 5.4) | High scores on unchanged traffic are partly recognition. All arms see the same rows, so no arm gains by it. All estimates are also made on the other rows (§4.12.4) |
| Impossible values remain | Negative header lengths or gaps between packets in at most 0.15% of the rows. One exception: with LOIC-UDP as the new attack of SC7, 960 of the 2,000 new attack rows, because a counter ran over | Errors of the tool that made the files; the cleaning rules remove missing values and negative durations only. The exception is named wherever that version is reported |
| SC5 has few different rows | 87% of its rows equal another one in all 16 features, and the same holds for its samples; 189 rows occur under both labels, 392 to 1,555 in a sample | At least 89 errors are unavoidable for any detector in SC5, 73 to 91 in a sample: 0.02% of the rows |
| Benign labels that may be wrong | In the corrected CIC-IDS2017, 4,128 benign flows have the attack machine at one end. The corrected SC2 holds 1,573 of them, 0.9% of its benign rows | A small, equal handicap for all arms. The original files hold no addresses, so they cannot be checked |
| Each attack family has one source | One to ten machines per family, one tool each | A new family is recognisably new. How gradual change in real networks would look is not tested |
| Dates that do not fit the file | 65 of 180,000 benign rows of SC7 are dated one or two days earlier | None; the builder goes by the file |

### 5.3.5 More streams, because one is not enough

While the program was being written, the author asked whether every criticism of the datasets had a real answer. The honest reply was no. Each scenario was a single stream. Forty seeds on it show how much the *training* varies, and nothing about how much the *choice of the traffic* matters. Version 1.4 of the protocol answers this with more streams (§4.9.6). They were built and checked like the others.

**Table 5.8 — The 33 streams added by version 1.4 (counts of raw rows; no detector involved)**

| Added | Streams | What is new in each | What is the same |
|---|---:|---|---|
| Further samples of SC5 | 8 | Every flow | The weeks, the attacks and their hours |
| SC6 and SC7 on other days | 16 | The day of the benign traffic, and every attack row | The design, the network, the attack tools |
| SC4 with another new attack | 3 | The family that appears after the change | All other rows, each at its place |
| SC7 with another new attack | 6 | The same | The same |

**How the rows were chosen.** By rules based on row counts, published in the same commit as the streams. A day is used if it is a full recorded day that no scenario uses. A family is used if it has 2,000 clean rows with payload. Everything that meets the rule is used, and nothing was dropped after a look at it.

**Figure 5.5 — How large is the designed change on other days? (raw rows, no detector)**

![Two groups of nine points. For SC6 and its eight further streams, and for SC7 and its eight, the median distance between the new traffic and the old. For SC6 it is 0.31 in the scenario and 0.34 to 0.45 on the other days. For SC7 all nine values lie between 0.83 and 0.88](figures/impl-further-streams.svg)

*Each point is one stream: the median KS distance over the features between the new traffic after the change and the old traffic of the same class (the smallest, if there are several old kinds). Dark: the scenario itself; light: its further streams. The values are measured in the built streams. Table 4.47 gives 0.78 for SC7, measured on the raw supply before the stream was built.*

**What the figure shows.** In the streams that repeat SC6, the change is larger on all eight other days (0.34 to 0.45) than in SC6 itself (0.31). This is a property of the days, not a choice, and none was left out. It can make a confirmation of SC6 somewhat easier, and the protocol says so. In the streams that repeat SC7, the change comes from the attack family and is the same on every day.

**What the added streams do not repair.** SC1 to SC4 rest on one stream each, because CIC-IDS2017 has too few rows for more. All attacks were staged by the makers of the datasets. And no public dataset was found that joins real traffic, trustworthy labels and a large, lasting change (§2.12.10).

---

## 5.4 Made-up traffic for the tests

Tests need traffic whose truth is known. The generator draws flows from clouds of points: four benign services and two attack families that are always present, and further clouds that appear, or move, at the boundary.

**Table 5.9 — The five kinds of made-up stream**

| Kind | What changes at the boundary | Real counterpart |
|---|---|---|
| `none` | Nothing | SC5, the calm case |
| `service` | A new benign service that resembles an attack family takes 25% of benign traffic at once | SC1, EC1 |
| `ramp` | The same, rising evenly | SC3, SC6 |
| `variant` | One attack family changes its appearance | SC2 |
| `family` | An attack family never seen before takes 25% of the attacks | SC4, SC7, EC2 |

Three sizes are used: a handful of rows worked out by hand; a tenth of the real size, for most tests; and the full size, for the timing and for checks of the whole path. At full size every made-up stream has the shape of its real counterpart: 200,000 rows and 68 features, or 575,500 rows and 16 features for SC5.

**What made-up traffic can and cannot show.** It can show that the program follows its rules: that a label is never read early, that all groups off equals the frozen rules, that a planted effect is found. It cannot show what will happen on real traffic. The clouds are simple, and their difficulty was not matched to any dataset. **Scores on made-up traffic are therefore never evidence about the research questions.**

---

## 5.5 Phase A: the detector and its recording

**Figure 5.6 — What happens at one row, in this order**

```mermaid
sequenceDiagram
    participant S as Stream
    participant D as Detector
    participant L as Label store
    participant M as Error monitor
    participant R as Recording
    S->>D: features of row t
    D->>R: score and decision for row t
    L->>M: label of row t − 5,000 is released
    M->>M: was that decision wrong? has the error rate risen?
    M-->>D: if risen and allowed: one update of 500 steps
    D->>R: new checkpoint, in force from row t + 1
```

**Table 5.10 — What Phase A records, and nothing else**

| Record | Use |
|---|---|
| Mean and spread of every feature in training | Preprocessing in Phase B |
| Threshold τ | Every arm |
| Score of every stream row, by the detector in force at that row | Fusion; the neural-only arm |
| Every checkpoint and the first row it predicts | Making candidate rules at a maintenance opportunity |
| Every update, with its cause: detection or follow-up | Clocks of M-drift |
| Training history, detections that were not used, times | Description only |

**How it was tested.** The tests of Table 5.11 do not ask whether the detector is good. They ask whether it obeys the timing rules.

**Table 5.11 — Tests of Phase A**

| Property | How it is tested |
|---|---|
| A row is scored by the checkpoint in force at that row | Every row scored again, one by one, from the stored checkpoints |
| Updates follow from released errors only | A second, plain version of the monitor walks through the stream and must find the same update rows |
| The past does not depend on the future | The stream is cut short; everything before the cut must stay the same |
| Labels and rows cannot be read early | The store refuses, and the refusal is tested at the exact row |
| Only a *rise* in errors counts; cooldown, follow-up and replacement | Constructed error series with known answers |
| Attributions equal those of the published library | Both computed on the same input, for all three networks |
| Threshold, MCC and preprocessing | Compared with the library or worked out by hand |
| Same seed, same recording; other seed, other recording | Fingerprints compared |

**A faster way to the same attributions.** The library computes the attributions (SHAP values) one row at a time, which takes about 30 seconds per maintenance opportunity. The program draws the same random numbers in the same order and computes them in large batches, which takes about 3 seconds. For the networks of the MLP type the two agree to eight decimal places; for the transformer, to five. Nothing about the method changes.

---

## 5.6 Phase B: rules, gate, operator and arms

**Figure 5.7 — One maintenance opportunity, shared by all arms that open at the same row**

```mermaid
flowchart TB
    T["Opportunity at row t"] --> G["Generation evidence:<br/>10,000 newest rows<br/>with released labels"]
    G --> C["Candidates: up to 16 rules<br/>from the current detector"]
    C --> V["Validation evidence:<br/>the next 10,000 rows,<br/>labels complete at t + 15,000"]
    V --> J["Gate: passed, failed or undecided,<br/>for every candidate and every known rule"]
    J --> K0["M-drift:<br/>all four groups"]
    J --> K1["14 knockouts:<br/>some groups"]
    J --> K2["M-reb: old layer out,<br/>passing candidates in"]
    K0 --> P["Published layer decides<br/>from row t + 15,001"]
    K1 --> P
    K2 --> P
```

The evidence behind the box "Gate" is computed once and shared. This is what makes the knockouts comparable: every arm judges the same evidence by the same rule, and so reaches the same verdicts.

**The safeguard in the operator.** The operator cannot change a rule layer directly. It has to *publish* an effect, and each kind of effect belongs to exactly one of the four operator groups. Publishing an effect whose group is switched off, or that is not in the list, stops the arm, which is then recorded as failed. Afterwards a separate check compares the old layer with the new one: every difference in the state or confidence of a rule must be explained by a published effect. (The full rebuild of M-reb stands outside the four groups and this check.)

**Table 5.12 — The effects and their groups, as coded**

| Group | Effects | Number |
|---|---|---:|
| G_add: addition and refinement | new addition; refined; refined predecessor; merge consolidation; merged; cross-class addition; cross-class demotion; record of an unresolved conflict | 8 |
| G_wd: withdrawal | quality failed; retired | 2 |
| G_re: reactivation | reactivated | 1 |
| G_cr: confidence refresh | confidence refreshed | 1 |
| none (M-reb only) | rebuilt | 1 |

**Table 5.13 — Properties of Phase B that were tested**

| Property | How it is tested |
|---|---|
| All groups off equals frozen rules (F) | Row by row, on every small run |
| All groups on equals M-drift | Row by row, on every small run |
| Knockouts see the same evidence and the same verdicts | The evidence of all 16 combinations compared |
| An effect outside the mapping stops the run | An invented effect is injected |
| Silent changes are caught | Changes without a matching published effect are injected: a rule that disappears, appears, changes its state, its confidence or its conditions |
| No arm changes the recording | Fingerprint before and after |
| Order and choice of arms do not matter | Arms run in other orders, and alone |
| A rule does not act before its evidence is complete | A second version walks row by row; and the stream is cut short |
| Agreement of rule and detector is never overturned | All combinations of score, confidence, τ and λ on a grid |
| M-reb without a passing candidate equals N until the next rebuild | Constructed case |
| Rules made from labels (P2) never touch the detector | The detector is replaced by one that raises an error |

**Second versions.** Two parts were written twice. For the operator, a second version follows the protocol's text line by line, without any of the shortcuts of the first. Both run on random rule layers under all 16 combinations of groups, and must agree in every state, confidence and count of failures. For whole arms, a second version decides one row after the other instead of whole ranges. It was compared for five of the 21 arms, on small made-up runs. The two versions were written by the same assistant, so a misreading of the protocol could be in both. The comparisons by fresh readers (§5.14) address that.

**Table 5.14 — What the 21 arms share, and what is their own**

| | Shared by all arms | Shared by M-drift, the knockouts and M-reb | Own |
|---|---|---|---|
| Detector, scores, threshold | ✓ | | |
| Initial rules (all but N) | ✓ | | |
| Rows at which opportunities open | | ✓ | M-per, M-lag, M-lf |
| Candidates and evidence at one opportunity | wherever the row is the same | ✓ | |
| What may be published | | | every arm |
| Published layers | | | every arm |

---

## 5.7 Factor modules, second detector, outside reference

**Table 5.15 — The factor levels as implemented**

| Factor | Level | New recording? | Arms | Seeds |
|---|---|---|---|---|
| Authority weight | λ = 0.7; 0.9 | No, scored again | F, M-drift, M-per; N is the same as at 0.5 | all |
| Rule origin | P1 without fidelity; P2 from labels | No | F, M-drift, M-per | first 10 |
| Gate | accept all | No | M-drift, M-per | first 10 |
| Evidence windows | 5,000; 15,000 rows | No | M-drift, M-per | first 10 |
| Label delay | 0; 10,000 rows | Yes | N, F, M-drift, M-per | first 10 |
| Detector | B2, a transformer | Yes | N, F, M-drift, M-per | first 10 |
| Corrected data | SC1–SC4 | Yes | 18: N, F, M-drift, M-per and all knockouts | first 40 |
| Further streams | SC5, SC6, SC7: eight each | Yes | The same 18 | first 5 |
| Other new attacks | SC4: three; SC7: six | Yes | The same 18 | first 10 |
| Trigger signal | M-lf (label-free) and M-per (schedule) | No | core arms | all |

The adaptive random forest is no factor. It is trained on the same features with the same label delay, and scored beside the arms on the first 10 seeds.

**Is the second detector feasible?** The protocol allows a simpler replacement if B2 cannot be computed. The rule for "cannot" was written down before any timing: more than 4 GB of graphics memory, or more than 168 hours for its 70 runs.

**Table 5.16 — Timing of the second detector on made-up traffic (NVIDIA RTX 3050 graphics card)**

| Quantity | Measured |
|---|---|
| One pass over 40,480 training rows, 68 features, with the development loss | 11.4 s |
| 100 update steps | 6.3 s |
| 20,000 rows scored | 1.5 s |
| Attributions for 100 rows | 4.0 s |
| Graphics memory at its highest | 1.93 GB (limit: 4 GB) |
| Estimate for one complete run | at most about 25 minutes |
| Estimate for all 70 runs | about 30 hours (limit: 168); three complete runs later took 14, 15 and 7 minutes, which gives about 15 hours (§5.12) |

**Decision: B2 is feasible, and the replacement is not needed.** The replacement stays in the program and is tested, but no run of the study uses it.

---

## 5.8 Outcomes, statistics and the claim map

**Figure 5.8 — From one run to a sentence**

```mermaid
flowchart LR
    R["One run:<br/>recording + 21 arms"] --> O["Outcomes per region,<br/>window, rule and arm"]
    O --> T["Table: one value<br/>per seed and arm"]
    T --> H["7 hypotheses,<br/>each scenario"]
    H --> Y["Synthesis across<br/>scenarios"]
    H --> W1["Sentences for<br/>one scenario"]
    Y --> W2["Headline"]
```

**Table 5.17 — How the outcome code was tested**

| Outcome | Test |
|---|---|
| MCC, average precision, F1, precision, recall, false-positive rate | Against the library, and against hand-worked cases with undefined scores |
| Coverage, changed decisions, MCSC | A second computation from lists of single rows |
| Four states of every rule in every window | The same second computation |
| Share of decisions made by invalid rules; net corrected decisions | The same second computation |
| Reasons for withdrawal; time to the first invalid window | The same second computation; every period of activity must have a reason for its end |
| Churn and compatibility | A transaction that published nothing must give 0 and 1 |
| λ = 1 | Must give exactly the neural-only arm |

**Table 5.18 — How the statistics were tested**

| Part | Reference |
|---|---|
| t-test, interval | SciPy |
| Equivalence test (TOST) | The larger of two one-sided tests by SciPy |
| Power of the equivalence test | The protocol's figures: 0.80 at an SD of 0.051 with 40 seeds, and 0.090 with 120 |
| 20%-trimmed test | Worked by hand |
| Holm's method | Worked by hand |
| Shapley values | The average over all 24 orders of the four groups |
| Random-effects synthesis (REML with the Hartung–Knapp–Sidik–Jonkman interval) | Its own estimating equation; the textbook answer for equal variances |
| Joint region of detection and coverage | It must hold 95% of simulated means |

### 5.8.1 The two constructions that the protocol demands

**The null construction.** Every arm is a copy of one arm. A sound analysis must then find nothing. It does: every difference is 0, no direction is claimed, the core pattern is C ("staleness did not measurably cost detection"), and no attribution to operator groups is made.

A second test adds noise without any effect, 300 times. A finding of any direction appeared in 17 of the 300 cases (5.7%), which agrees with the 5% that the design allows for the family; the test demands less than 8.8%.

**The planted effect.** Made-up seed results with a mean effect of 0.06 MCC, twice the margin, and a seed-to-seed SD of 0.04, for 40 seeds. All planted effects were found, with the right sign; the hypothesis without an effect was not rejected; and the estimates lay close to the truth.

**Table 5.19 — Planted effects and what the analysis said (made-up numbers)**

| Hypothesis | Planted | Verdict of the analysis |
|---|---:|---|
| H1, cost of stale rules | +0.06 | positive |
| HR, recovery by maintenance | +0.06 | positive |
| H2, withdrawal minus addition | +0.06 | positive |
| H3, signal minus schedule | +0.06 | superior |
| H5, maintained hybrid minus detector alone | 0 | not shown |
| H2m, the same as H2 for rule coverage | −0.06 | negative |
| H3m, the same as H3 for rule coverage | +0.12 | superior |

### 5.8.2 The claim map as a program

The sentences of the claim map are stored in the program word for word, and the program chooses among them. Nobody formulates a headline after seeing the results. Every pattern was tested with results made to fit it.

The program also adds what a reader needs in order not to be misled by a sentence that is true. Each addition was fixed before any run on real traffic.

**Table 5.20 — What the program adds to the sentences of the claim map**

| Sentence | What is added |
|---|---|
| "… contributed the largest share" | The runner-up and the difference, and the shares of all four operator groups, also on the further streams. If the claim counts as confirmed there, what those streams were asked: the recovery and the order of withdrawal and addition, not the shares |
| "… no measurable gain" from maintenance | If maintenance made it worse, that it did, with the interval |
| "The maintained hybrid was worse (or better) than the detector alone" | The scenarios in which no maintenance took place |
| Any claim across scenarios | The list of streams for every hypothesis, if they were not the same; whether the claim holds without SC6 and SC7 |
| "There is no general headline" | Every hypothesis that does meet its rule, also if it is unfavourable |
| Any wider claim | That it rests on tests of single scenarios, which could go wrong at least once with a chance of up to 0.81; and which of them hold after the adjustment over all 42 tests |
| A result of SC5, SC6 or SC7 | What the further streams say: confirmed or not, with their mean, their interval and the number of usable runs. A clear reversal also stands beside the headline |
| A result on data that also exist in another version | The estimates on the corrected data, with other new attacks, and on the rows unlike any training row, each beside its counterpart |
| Any run that was lost | How many seeds failed, which arms are missing, and which version of the data has no usable run |

**Figure 5.9 — How the program chooses the core pattern of one scenario**

```mermaid
flowchart TD
    A{"H1 and HR<br/>evaluable?"} -- no --> X["No pattern;<br/>results one by one"]
    A -- yes --> B{"H1 positive?"}
    B -- no --> C["C: staleness did not<br/>measurably cost detection"]
    B -- yes --> D{"HR?"}
    D -- "not shown" --> DD["D: cost, but no<br/>measurable recovery"]
    D -- negative --> E["E: maintenance<br/>made it worse"]
    D -- positive --> F{"H5 negative?"}
    F -- yes --> BB["B: cost reduced,<br/>not removed"]
    F -- no --> AA["A: maintenance<br/>recovers the cost"]
```

---

## 5.9 Error rates, simulated again

The protocol contains error rates from simulations made during the design. They were made by other code. The frozen program repeats them with 40,000 repetitions per cell, using the very functions that will analyse the study. The rule for "agrees" was fixed first: a difference of at most three combined simulation standard errors, after allowing for the rounding of the printed figure.

**Table 5.21 — The seed-number rule: protocol and frozen program (simulation, no data)**

| True seed-to-seed SD | False equivalence, protocol | program | Power, protocol | program | Seeds used on average (true difference 0) | Underpowered (true difference 0) |
|---:|---:|---:|---:|---:|---:|---:|
| 0.04 | 0.011 | 0.0103 | 0.98 | 0.978 | 40 | 0% |
| 0.05 | 0.010 | 0.0118 | 0.91 | 0.918 | 46 | 0% |
| 0.06 | 0.013 | 0.0125 | 0.88 | 0.882 | 61 | 0% |
| 0.08 | 0.010 | 0.0114 | 0.84 | 0.832 | 100 | 15% |
| 0.10 | 0.010 | 0.0107 | 0.64 | 0.631 | 118 | 83% |

**Figure 5.10 — False equivalence and power of the seed-number rule, protocol against program**

![Two bar charts. False equivalence lies between 0.010 and 0.013 in protocol and program, close to the nominal 0.01. Power falls from 0.98 at an SD of 0.04 to about 0.63 at 0.10, and both agree](figures/impl-seed-rule.svg)

*Left: how often the study would wrongly call the two arms equivalent when they differ by exactly the margin. Right: how often it would rightly do so when they do not differ.*

**Table 5.22 — If only a few seeds carry the whole difference (simulation, no data; true mean difference 0.03)**

| Seeds that carry the difference | False equivalence, protocol | program, SD 0.01 | program, SD 0.04 | Of these labelled, protocol | program, SD 0.01 | program, SD 0.04 |
|---:|---:|---:|---:|---:|---:|---:|
| 5% | 0.16 | 0.155 | 0.148 | 18–20% | 18% | 21% |
| 10% | 0.09 | 0.095 | 0.045 | 83–84% | 84% | 73% |
| 20% | 0.03 | 0.035 | 0.023 | all | 100% | 59% |
| 50% | 0.01 | 0.010 | 0.011 | – | 62% | 41% |

**Figure 5.11 — When a few seeds carry the whole difference**

![Two bar charts for 5, 10, 20 and 50 percent of seeds carrying the difference. Wrong claims of equivalence fall from about 0.15 to 0.01. The label catches about a fifth of them at 5 percent and most of them at 10 percent](figures/impl-few-seeds.svg)

**What this confirms.** The weakness named in the protocol is real, and the label "seed-dependent" is only a partial cure. If 5% of seeds carry the difference, false equivalence rises to about 15%, and the label catches only about a fifth of these cases. It works well from 10% upwards. The protocol's figures belong to seeds that otherwise hardly vary (an SD of 0.01); at an SD of 0.04 the error rate is lower, and so is the share that the label catches.

**Table 5.23 — The early check: how often it says "no-go" (simulation, no data)**

| True situation | Seeds per stream | Protocol | Program |
|---|---:|---:|---:|
| No effect, seed-to-seed SD 0.04 | 40 | 98% | 98.5% |
| No effect, seed-to-seed SD 0.04 | 10 | 5% | 5.1% |
| No effect, seed-to-seed SD 0.05 | 40 | 84% | 83.8% |
| No effect, seed-to-seed SD 0.05 | 10 | 1% | 0.5% |
| No effect, seed-to-seed SD 0.06 | 40 | 55% | 54.9% |
| No effect, seed-to-seed SD 0.06 | 10 | 0% | 0.0% |
| Mean effect 0.03, carried by 5% of seeds, other variation SD 0.01 | 40 | 2% | 1.6% |
| Mean effect 0.03, carried by 5% of seeds, other variation SD 0.01 | 10 | 36% | 35.8% |

---

## 5.10 Records, interruptions and secrecy

### 5.10.1 One run, one record

**Figure 5.12 — The life of one run**

```mermaid
stateDiagram-v2
    [*] --> Refused: not in the plan, too early,<br/>or the code is not the frozen one
    [*] --> Running
    Running --> Done: outcomes sealed,<br/>fingerprints recorded
    Running --> Failed: error of the code or the data
    Running --> Interrupted: no memory, disk full,<br/>graphics card lost, computer off
    Interrupted --> Running: same seed, same code
    Done --> [*]
    Failed --> [*]: kept, never repeated
```

**Table 5.24 — What is written for every run, and who may see it**

| Record | Content | Who may see it |
|---|---|---|
| Status | Scenario, job, seed, state, error message, versions, fingerprints of code, data and files; names of failed arms | Everybody, at any time |
| Recording | Phase A in full | Sealed |
| Arms | Every rule, transaction, verdict, effect and version | Sealed |
| Outcomes | All scores and measures | Sealed |

**A failed seed is never replaced.** If one arm fails, the others go on, and the seed leaves only the comparisons that need that arm. Before a run computes anything, it compares its data with the list of streams: the fingerprint, the place of the change and the labels. A run of the second detector that did not stay on the graphics card from beginning to end is not accepted. If a run is stopped from outside, it has not ended; it runs again with the same seed and the same code, so nothing is drawn anew. The interruption stays on record. If a finished run was damaged on the disk, it runs again too, and is accepted only if the detector did exactly the same as before; a fingerprint kept with the first record shows it. This was tried with deliberately damaged files, on the processor and on the graphics card.

### 5.10.2 What may be read, and when

**Table 5.25 — The four doors to a sealed result**

| Reader | When | What comes out |
|---|---|---|
| Verdict of the early check | Once, when all 80 runs have ended and are intact | One word: go, no-go, or no verdict |
| Values of the early check | After a *no-go* only | The values, for the decision log |
| Seed-number rule | When the first 40 seeds of a scenario have ended | The number of seeds, and whether the study is underpowered |
| Analysis | After the verification of Stage 6 has passed | Everything |

Results are compressed files, not readable at a glance. This is a seal against accident, not against intent: the program and the key are in the same hands. The fingerprints of all files are recorded with the verdict and with the verification, so a later change would show. The note of the early check is copied into the private repository right after the verdict and committed there. It holds the verdict and fingerprints, but no value; the date of the commit shows when the verdict was given.

**Figure 5.13 — The order that the program enforces**

```mermaid
flowchart LR
    F["Code frozen"] --> CH["Early check:<br/>80 runs"]
    CH --> V{"verdict"}
    V -- "go" --> R40["First 40 seeds, corrected data,<br/>further streams, other attacks"]
    V -- "no-go" --> AU["The author decides"]
    AU --> R40
    R40 --> N["Seed numbers"]
    N --> RR["Remaining seeds"]
    RR --> VE["Verification"]
    VE -- "passed" --> AN["Analysis"]
    VE -- "not passed" --> ST["Results stay sealed"]
```

Each arrow is a condition in the program. A run on SC3, for example, is refused if the code differs from the frozen version, if there is no verdict of the early check, or if its seed number has not been reached.

**Table 5.26 — What the verification of Stage 6 will check**

| Check | A fault would mean |
|---|---|
| Every planned run has a record, and there is none outside the plan | Missing or additional runs |
| All runs come from one version of the part that makes them, and this program has the same; the program that reads the results is the frozen one | A change on the way |
| Every sealed file is there and unchanged | Damage or tampering |
| No two seeds share one recording, or the same outcomes | A copied seed |
| Nothing was set aside and run again, except interrupted runs, and damaged ones that gave the same recording again | A failed seed that was replaced |
| The stored recording is the one that the arms read, before and after | An arm influenced the detector |
| One set of library versions, and one kind of processor for each detector; an update of the operating system is only reported | Another version of a library on the way; a second detector that moved from the graphics card to the processor |
| The data are those of the manifest, the boundary included | Another stream, or another place of the change |
| The numbers of seeds follow from the rule, computed again, with one upper limit for all scenarios | A number changed by hand |
| The early check came first, its files are those of the verdict, and the verdict, computed again, is the same; after a *no-go*, the decision of the author is on record, with the verdict it is about | Broken order, or a changed verdict |
| Inside every run: all arms present, no version acts before its evidence, transactions in order, the knockouts at the opportunities of M-drift, no effect of a group that is switched off | An error in the system |

The verification ends with one fingerprint over all records. The analysis computes it again and refuses if anything has changed since. A test carries out a whole study in miniature, damages a copy of it in more than 15 ways, one at a time, and requires that each is noticed. Three more tests go the other way. One lets each kind of arm or run fail in all seeds, one lets arms fail while a run is under way, and one lets runs, arms and single measures fail in random mixtures. The analysis must still end, and say what is missing. The runs in all these tests must also pass the verification itself. An earlier version of the tests went around it, and so missed that a single failed arm would have sealed the results for good (§5.14).

**If an error is found later.** The program carries two fingerprints: one of the part that makes the runs, one of the whole. If only the part that reads the runs is corrected, the runs stand, because the first fingerprint is unchanged. The corrected program is frozen again, verifies the runs again, names both versions in its report and keeps the earlier report. If the part that makes the runs is touched, no further run starts: the folder is kept under another name, all runs are repeated, the early check included, and the report names the earlier verdict beside the new one.

---

## 5.11 Rehearsal of the whole study on made-up traffic

Single parts can all be right and still not work together. So the whole study was carried out on made-up traffic with a tenth of the rows, in the order in which the real study will run, from the early check to the last sentence of the report. Nothing was switched off or passed over: the verification had to pass before the results could be opened. The names SC1 to SC7 stand here for made-up counterparts, which copy the kind of change and the shape of the real streams and nothing else. The numbers below come from the rehearsal with the frozen program.

**Table 5.27 — The rehearsal: what was run (made-up traffic, a tenth of the size)**

| Step of the study | In the rehearsal |
|---|---|
| Early check | 80 runs; verdict *go* |
| Core design, first 40 seeds of seven scenarios | 280 runs |
| Seed-number rule | 40 seeds for six scenarios, 90 for the counterpart of SC2: 50 more runs |
| Corrected data | 160 runs |
| Further streams | 120 runs on 24 streams |
| Other new attacks | 90 runs on 9 versions |
| Label delays, second detector, forest | 280 runs |
| Together | 1,060 runs in about 100 minutes: 34 for the 910 runs on the processor after the early check, four side by side, then 63 for the 70 runs on the graphics card, one after the other |
| Failures and interruptions | None |
| Verification | Passed, all 13 checks |
| Opening of the results | All tables, and a text of 284 lines, without a single value that could not be computed |
| Repetition | An earlier rehearsal with the same seeds had been made hours before, by a version whose differences concern interruptions, damaged files and some wordings. All 1,060 recordings are identical, also the 70 from the graphics card. Of 316,418 values in the results, only computing times, the date and the version of the program differ |
| Correction after the runs | Tried in that earlier rehearsal: one misplaced remark in the text was corrected in the part of the program that reads the results. Verification and analysis were repeated, and the runs stood |

**Table 5.28 — What the program concluded about the made-up streams (not about any dataset)**

| Counterpart of | Change built into the made-up stream | Seeds | Pattern | Attribution, as worded by the program | Tested results that the eight further streams confirm |
|---|---|---:|---|---|---|
| SC1 | New benign service, at once | 40 | B | More credit to withdrawal, but not robustly | – |
| SC2 | One attack family changes its appearance | 90 | B | Most of the improvement from withdrawal | – |
| SC3 | New benign service, gradually | 40 | A | Largest share from withdrawal | – |
| SC4 | New attack family | 40 | B | Most of the improvement from withdrawal | – |
| SC5 | None | 40 | none: no maintenance took place | Not evaluable | 0 of 1, because the rules were not maintained there |
| SC6 | New benign service, gradually | 40 | A | More credit to withdrawal, but not robustly | 5 of 6 |
| SC7 | New attack family | 40 | B | Most of the improvement from withdrawal | 7 of 7 |

**These lines say nothing about real traffic.** They show that the program reaches a conclusion for every stream, that the conclusions differ where the streams differ, and that the calm stream is recognised as such: signal-timed maintenance changed nothing in any of its 40 seeds, so there was nothing to claim about it.

**What one run looks like.** Figure 5.14 shows two single runs at full size (§5.12). In the left stream, a new benign service appears at the boundary. The detector fails, learns the service at its first update and recovers in part, to an MCC of about 0.77. The frozen rules do not: they still decide 95% of the rows and hold the hybrid at an MCC of about 0.53. The maintained rules return to the level of the detector as soon as the first transaction takes effect. In the right stream, an attack family changes its appearance, and all three recover, the frozen rules least. Both runs show the mechanism that the study is about. They do not show that it exists in real traffic: the made-up streams were built to contain it.

**Figure 5.14 — One run on each of two made-up streams (full size, one seed each; no result of the study)**

![Two columns of line charts. Left, a new benign service: MCC falls from 1 to about 0.48 at the boundary for all three arms; the detector alone and the maintained rules return to about 0.73 to 0.79 after row 60,000, the frozen rules stay at about 0.53 and still decide 95 percent of the rows, the maintained rules about 70 percent. Right, a changed attack family: MCC falls to 0.96 for the detector and 0.87 with rules, and returns to about 0.98 to 1.00](figures/impl-example-run.svg)

*Top: MCC per window of 5,000 rows. Bottom: share of rows decided by rules. Dotted lines: a maintenance transaction takes effect.*

**What the rehearsals taught.** The first rehearsal, with 730 runs and an unfinished version of the program, had led to six changes in wording. The most important: where maintenance had *lowered* the class-balanced correct rule coverage, the text spoke of "no measurable effect", because the protocol then used that phrase for "no gain or a loss". The program now names the loss, with its interval. In the last rehearsal this sentence was needed again: maintenance lowered that coverage in six of the seven made-up streams, by 0.02 to 0.28.

The rehearsals also showed three things to expect. All follow from the design and are no faults:
- **Withdrawal and confidence refresh can do the same job.** A rule that fails its check stops deciding if it is withdrawn, and also if its confidence is refreshed to a low value. In three of the seven made-up streams (the counterparts of SC1, SC3 and SC6), both groups were credited with practically the same amount. The rule of the protocol asks only which value is the largest. For the counterpart of SC3, withdrawal won by 0.000005 MCC. The rule stays as it was frozen, but the sentence names the runner-up and the difference, and the shares of all four groups are listed.
- **A calm stream gives no answer on maintenance.** If the errors never rise, signal-timed maintenance never starts. SC5 is the calm case of the study, and its hypotheses on maintenance may turn out "not evaluable" for this reason.
- **Another new attack can change the answer.** In four of the nine versions with another new attack, the sign of the comparison between withdrawal and addition (H2) differed from the scenario's own. In four versions, the error monitor started no maintenance in most of the seeds. This is what these versions are for: they show how far a result hangs on the chosen attack.

---

## 5.12 Computing time

Every kind of run was made at full size on made-up traffic: 46 runs, none failed or interrupted. The program was the last version before the freeze; what changed after it concerns only how interruptions and damaged files are handled, not what a run computes. The times below are measured on the computer that will run the study, with several runs side by side.

**Table 5.29 — Time for one run, and what the study would need (made-up traffic, full size)**

| Kind of run | Runs measured | Minutes per run, streams of 120,000 rows | Minutes per run, SC5 | Runs planned with 40 seeds | Hours, one after another |
|---|---:|---:|---:|---:|---:|
| Early check (two arms) | 4 | 0.5 | – | 80 | 0.7 |
| Core design: recording, 21 arms, and in the first 10 seeds the factor modules that share the recording | 9 | 3.2 | 3.4 | 280 | 15.1 |
| Label delay 0 (4 arms) | 7 | 1.2 | 1.2 | 70 | 1.4 |
| Label delay 10,000 (4 arms) | 7 | 1.1 | 1.2 | 70 | 1.3 |
| Corrected data (18 arms) | 4 | 1.0 | – | 160 | 2.8 |
| Further streams (18 arms) | 3 | 1.2 | 1.5 | 120 | 2.6 |
| Other new attacks (18 arms) | 2 | 1.0 | – | 90 | 1.4 |
| Adaptive random forest | 7 | 0.8 | 1.3 | 70 | 1.0 |
| Second detector (4 arms), on the graphics card | 3 | 14.3 | 6.5 | 70 | 15.4 |

**Figure 5.15 — Minutes for one run, by kind of run (made-up traffic, full size, streams of 120,000 rows)**

![Horizontal bars with the minutes that one run takes, for each kind of run; the second detector on the graphics card takes by far the longest](figures/impl-times.svg)

With 40 seeds per scenario, the runs on the processor add up to about 26 hours one after another; three or four can run side by side. The second detector needs about 15 hours on the graphics card, beside them. If the seed rule asks for more seeds, only the core design grows, at most threefold. Memory is the narrower limit: with four runs side by side, and a browser open, the computer's 14 GB were nearly full. The computing plan itself belongs to Stage 4.

---

## 5.13 Choices that the protocol left open

The protocol fixes the design. Some details only show when the program is written. They were settled, with reasons, in two entries of the decision log, before any run on real traffic. The first was written before the second detector was timed. None contradicts the protocol. Table 5.30 gives those that matter most.

**Table 5.30 — The most important choices made during implementation**

| Question | Choice | Why |
|---|---|---|
| Two rules of equal confidence cover a row: which one decided? | The first by its text | Only the bookkeeping depends on it; the decision is the same |
| A fused score that lies exactly on the threshold | Distances from the threshold are compared, not sums | Rounding cannot overturn an agreement |
| When is a rule's "first invalid window" known? | When the last label of that window has arrived | The study dates validity the same way |
| A rule withdrawn twice | Each period of activity counts by itself | It has two withdrawal lags |
| A rule withdrawn before its first invalid window was known | The lag is negative and keeps its sign | Hiding it would flatter the maintained arms |
| The drift monitor after a detected *fall* in errors | It starts again from an empty window, as the library's class does | The protocol names the class |
| What is an interruption, and what a failure? | Stopped by the computer: interruption, runs again. Error of code or data: failure, kept | The protocol forbids replacing failed seeds, and does not mention power cuts |

---

## 5.14 Faults found on the way

The checks found faults. They are listed because a list without any would be hard to believe, and because they show which checks earn their cost. All were corrected before the freeze, and each now has a test of its own.

**Table 5.31 — Faults found and corrected before the freeze**

| Fault | Found by | What it would have done |
|---|---|---|
| The analysis departed from the protocol in 14 points, most of them in the sentences. Examples: a qualifier missing where maintenance brought no gain; two conditions of the attribution to withdrawal checked in different scenarios instead of the same one; a bound for unseen seeds left out | Second reading, by a fresh AI agent | Sentences stronger or vaguer than the design allows |
| Ten more points in the corrected version. Examples: "the maintained hybrid" said of a stream in which nothing was maintained; "most of the improvement" extended to a stream that does not support "most"; pooled values missing from the text; the corrected data compared on one seed fewer than the original | Third reading, by another fresh agent | The same; and in one rare case a wrong remark that a sign differs |
| If one arm had failed in every seed of a scenario, the analysis would have stopped after the results had been opened | Sixth reading, and then the test written because of it, which found one more place of this kind | The worst fault of all: at that time a repair would have made the results unreadable, because the program had to be the one that made the runs |
| Twelve sentences said less or something else than the protocol asks. Examples: an interval that decides but was not shown; a loss called "no measurable effect" in the synthesis; reactivation reported as useless without the remark that it can only act after a withdrawal | Fifth reading | Misleading text; no wrong number |
| Eleven more faults in the code of version 1.4. Examples: the repeated synthesis named the wrong scenarios; further streams in which nothing was maintained could confirm a claim about maintenance; the spread between streams was overstated when some seeds were missing | Sixth reading, straight after that code was written | Confirmations without a basis, and claims credited to the wrong dataset |
| If F, M-drift or M-per had failed in a single run, the verification would have refused all results. It expected the values of that arm at other rule weights, which cannot exist | Seventh reading. The tests had gone around the verification | Results sealed for good because of one failure that the protocol expects |
| A Windows update in the course of the runs, or any correction of the program after the freeze, would have had the same effect | Looking for more faults of this kind | The same |
| Seven more sentences. Examples: further streams with hardly any initial rules "confirmed" a gain over frozen rules; a synthesis that could not be made was reported as a rule that was missed; failed runs were called a matter of the number of seeds | Seventh reading | Misleading text; no wrong number |
| On the rows unlike any training row, MCC was compared at another share of attacks | Seventh reading | A change in the estimate that says nothing about recognition |
| An amendment of the scenarios after a no-go of the early check, which the protocol allows, would have blocked all later results. A correction of the seed rule could have done the same | Eighth reading | Results sealed for good, noticed only after all runs |
| A lack of memory that Windows reports as "library cannot be loaded", and a graphics card that stopped answering, counted as failures of the run | Eighth reading | Seeds lost for good; with more than one in ten, a scenario without tests |
| The verification did not notice a changed boundary, a rewritten list of streams, copied outcomes beside an own recording, or a second detector that had silently moved to the processor | Eighth reading | A wrong number could have passed |
| "Confirmed on further streams" was said of the largest share, which those streams are not asked about; six smaller sentences | Eighth reading | A claim beyond its evidence |
| After a repair of the part that makes the runs, the early check has to be repeated. The program would have said so only at the end, after all other runs | Ninth reading | About 40 hours of computing for nothing |
| The correction for a lost graphics card did not work: every message of the card ends with a hint that holds the word on which "error of the code" was recognised. And if the card was lost between two runs, the next one went on silently on the processor | Ninth reading, by provoking a real error of the card | Seeds lost for good, or all results refused |
| A damaged stream file counted as a failure of the run | Ninth reading | Seeds lost for good through one flipped bit on the disk |
| One word on record as "decision of the owner" covered every later change | Ninth reading | A repair could have passed as an amendment |
| If a correction changed the verdict of the early check before the author had decided on the first one, no decision could be recorded that covered both, and the study could not go on | Tenth reading, by walking through every order of events with a small made-up study | A dead end before the first run |
| One interrupted run among the first 40 seeds ended the unattended programme; one damaged result file stopped it for good | Tenth reading | A lost night; or a seed that could never be completed |
| A file of the early check that was damaged after the verdict could not be repaired, and would have kept all results sealed; an unreadable record, or a file open in another program at the wrong moment, stopped the unattended programme | Eleventh reading | Unlikely; results sealed until the program had been corrected, or a lost night |
| If the early check had been repeated before its verdict, which the protocol allows after a repair, the report would have called this "files damaged on the disk" | Twelfth reading | A false sentence; no wrong number |
| A tie between two operator groups was reported as "the largest share" for the one that stood first in a list | Fourth reading, which recomputed the numbers | A claim of dominance without a basis, in the case that turned out to be common in made-up traffic |
| The verification before the results are opened did not notice an exchanged analysis program, a seed copied from another one, a failed run that had been replaced, or a change after it had passed | The fourth reading | The seal would have protected less than this thesis says |
| No test ran the verification and the opening of the results from beginning to end | The fourth reading, indirectly | Faults like the one above stayed unseen |
| Where maintenance had lowered the rule coverage, the text said "no measurable effect"; and it gave "the largest share" to a group that led by 0.000005 without saying so | Reading the text of the rehearsal | True by the letter of the rules, and misleading |
| A rule known to be invalid counted as "undecided" when its agreement with the detector could not be judged | The second reading | Too few invalid rules, and invalidity dated too late |
| A test on trimmed means gave no number when nearly all seeds had a difference of exactly 0 | The second reading, then a constructed case | An empty cell in place of a clear result |
| The shared evidence was charged to the first arm that asked for it | The second reading | Wrong costs per arm; no effect on detection |
| When memory ran out, the operating system stopped one worker, and with it the whole programme; the run that was cut off left no trace | The rehearsal, by accident | Lost time, and an interruption missing from the record |
| The made-up counterpart of SC5 had the shape of the other streams: 120,000 rows and 68 features instead of 443,500 and 16 | Proofreading of this chapter | The longest stream never rehearsed, and its computing time underestimated |
| The runs of the second detector blocked all others while the graphics card worked | The rehearsal | About 15 hours of needless waiting |
| A note of this project spoke of one flow with a wrong date in a file; there are 2,609 | The audit of the data | Nothing; the builder does not use dates |

**What this says about the method.** The tests written beside the program did not find the faults in the claim map, because program and test came from the same reading of the protocol. Fresh readers found them, one after the other: 14 points, then ten, nine and twelve, twelve again in the code that version 1.4 had added, then eleven, fifteen, eight, nine, seven and five. The kind of fault changed on the way, from missing qualifiers to rare cases and to the locks around the results. From the fourth reading on, wrong numbers turned up only in code written since the reading before. The seventh reading, too, found no wrong number, but one of the gravest faults of all, in old code: it had survived because the tests went around the very check that it broke. From the eighth on, the readers asked above all what could block or falsify the results after the runs, and found such cases, also in old code and in the corrections of the reading before. The rule for ending was therefore fixed in the decision log: the code is frozen after the first reading that finds nothing that could block or falsify a result. That was the twelfth. Three of its five small points were corrected in the part of the program that only reads the runs, each with a test; the part that makes the runs is exactly the one that was read. Two are left as they are: a file that another program locks for a moment is taken for damaged, which costs one run of time, and the note of the early check has no second copy, so one is made by hand (§5.10.2). All this is no proof that nothing is left. For this reason the part of the program that reads the runs can be corrected in the open after the freeze without losing them (§5.10.2). The rehearsal found what no test of a single part can show: how the whole behaves over hours on a computer that is also used for other things.

---

## 5.15 What the checks cannot exclude

**Table 5.32 — Remaining risks of the implementation**

| Risk | Why the tests do not exclude it | What reduces it |
|---|---|---|
| The same misreading of the protocol in program and test | Both were written by one assistant | Twelve fresh AI readers, one after the other, compared the code with the protocol, some of them only the latest corrections; the streams were rebuilt by a second program. Reader and author are the same kind of model, so shared blind spots remain |
| No independent person has read the code | The author decided to do without outside review | The code and the tests are public |
| Real traffic differs from made-up traffic | A rule layer may turn out empty, or the detector perfect | Such cases have fixed outcomes ("not evaluable", "degenerate"); the early check comes first |
| Errors in a library | Versions are fixed, not proved right | The parts that matter most are compared with a second computation |
| Another computer gives slightly different numbers | Rounding differs between processors and graphics cards | All runs are made on one computer; the versions are recorded and checked |
| The seal can be broken by whoever runs the study | Program and key are in the same hands | Fingerprints; the status files hold no result |

---

## 5.16 The freeze

Stage 3 ends only when the tests that the protocol names have passed (protocol §10). Table 5.33 sets them beside the tests that show each one.

**Table 5.33 — The tests that the protocol demands, and where they are**

| The protocol demands | Shown by (folder `tests/`) | Passed |
|---|---|---|
| No arm changes the detector's recording | `test_the_trajectory_is_left_as_it_was`; and in every run a fingerprint before and after | ✓ |
| All groups off equals F | `test_all_groups_off_is_f_row_by_row` | ✓ |
| All groups on equals M-drift | `test_all_groups_on_is_m_drift_row_by_row` | ✓ |
| Identities between combinations of groups | `test_every_coalition_publishes_only_its_own_groups`, `test_reactivation_alone_can_do_nothing`, `test_knockouts_see_identical_evidence` | ✓ |
| An effect outside the mapping fails | `test_an_unmapped_effect_stops_the_run`, `test_an_effect_outside_the_mapping_fails` | ✓ |
| Null construction: copies of one arm give no finding | `test_copies_of_one_arm_give_no_finding` | ✓ |
| Planted effects are found | `test_planted_effects_are_found` | ✓ |
| No failure can stop the analysis (added here) | `test_what_fails_in_every_seed_does_not_stop_the_analysis`, `test_no_mixture_of_failures_stops_the_analysis`, `test_arms_that_fail_while_they_run_pass_the_verification` | ✓ |
| A correction of the evaluation leaves the runs valid, a change of the runs does not (added here) | `test_the_part_that_reads_can_be_corrected_in_the_open`, `test_the_part_that_makes_the_runs_must_be_the_same`, `test_no_part_that_makes_the_runs_uses_a_part_that_reads_them` | ✓ |
| Error rates of the seed-number rule | `test_simulated_error_rates_repeat_those_of_the_protocol`, and Tables 5.21 to 5.23 | ✓ |

**Table 5.34 — All automatic tests, by file**

| File | What it tests | Tests |
|---|---|---:|
| `test_streams_and_seeds.py` | Streams, also the further ones, release of labels, made-up traffic, random streams | 25 |
| `test_monitors.py` | Error monitor, label-free monitor, clocks | 11 |
| `test_detector.py` | Both detectors, preprocessing, threshold, attributions | 15 |
| `test_trajectory.py` | The recording of Phase A | 20 |
| `test_rules.py` | Rules, evidence, gate | 10 |
| `test_lifecycle.py` | The maintenance operator, with its second version | 59 |
| `test_arms.py` | The arms and factor modules, with a second version row by row | 132 |
| `test_forest.py` | The outside reference | 2 |
| `test_outcomes.py` | Outcomes, with a second computation | 70 |
| `test_stats.py` | Statistics | 12 |
| `test_analysis.py` | Hypotheses, synthesis, further streams, claim map, simulations | 79 |
| `test_run.py` | Records, failures, interruptions, secrecy, comparison of the data with the list of streams, the graphics card | 37 |
| `test_programme.py` | A whole study in miniature, and the same study with failures planted in it, one by one and in random mixtures; corrections after the freeze | 62 |
| **Together** | | **534** |

**What "frozen" means.** One fingerprint (SHA-256) is computed over all program files, the list of streams and the list of library versions. It is written into the program's folder, the decision log and a tag in the public repository. A run on a real scenario starts only if the fingerprint computed at that moment equals the recorded one. Changing one character of the program therefore stops all real runs.

**Table 5.35 — The frozen version**

| Item | Value |
|---|---|
| Name | `code-v1.0` |
| Date | 25 December 2026 |
| SHA-256 of the program, the list of streams and the list of libraries | `a97cae33a2a64f3cf979976692fbc6548262b6dd0511007f042bd2a41d66ce30` |
| Study protocol it implements | version 1.4, tag `design-v1.4` |
| Streams it accepts | the 46 fingerprints in `rulelayer/manifest.json` |

If an error is found later, it is corrected in the open: a dated entry in the decision log says what was wrong, which runs it touched, and whether anyone had seen a result. Runs made by two versions of the part that makes them are never mixed; the program refuses. A correction in the part that only reads them leaves the runs valid (§5.10.2).

---

## 5.17 Summary

The design of Chapter 4 now exists as a program. All 46 streams are built, counted and fingerprinted: the nine of the study, the four corrected versions, 24 further streams and nine versions with another new attack. All were also rebuilt by separate code, value by value. The detector, its updates, the rule layer, the 21 arms, the factor modules, the outside reference, the outcomes, the tests and the claim map are coded, and 534 tests pass. The null construction gives no finding, the planted effect is found, and the simulated error rates of the protocol are reproduced. The whole study was rehearsed on made-up traffic, from the first run to the last sentence. The code is frozen.

At this point, nothing was known about the research questions. The next step was Stage 4: a computing plan from the times measured here, and then the early check. [Chapter 6](06-results.md) reports both, and then the results.
