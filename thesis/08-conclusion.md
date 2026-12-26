# Chapter 8 — Conclusion

> **Manuscript status.** Complete as of 26 December 2026 (Stage 7). It summarises Chapters 6 and 7 and adds no result. No independent person has reviewed it.

---

## 8.1 The problem, and what was done

Detectors of network attacks that are built with machine learning are hard to read, and the traffic that they watch can change. A hybrid detector responds to the first problem by letting a small set of short IF–THEN rules share the decisions. The second problem then has two sides. The detector can be updated as labels arrive. But what happens to its rules?

This thesis asked what it costs if the rules stay as they were, which kind of maintenance repairs the damage, whether a drift signal is a better occasion for maintenance than a calendar, what maintenance does to transparency, and when rules help at all. A review of the literature found prior work on every component of such a system. It found no controlled comparison that answers these questions for rules that share decisions with a detector that is itself adapting (§3.3).

The answer was sought by experiment. For each run, one adapting detector was recorded once. Several arms, which differ only in what happens to the rules, were then compared on the same recording: 21 arms in the 280 main runs, which are 40 runs on each of seven streams of traffic. With the early check, the further versions of the streams and an established method from outside, there were 1,010 runs. Questions, comparisons, margins and even the sentences of the result were fixed, in a public repository, before any outcome of this study was seen. Results of an earlier project on one stream of CIC-IDS2017 were known then, and shaped the design (§4.13.3).

---

## 8.2 The answers

> **What goes with these answers.** Labels are assumed complete, correct, and released after a fixed delay. Within a scenario, the chance of at least one false claim is at most 0.05 per family of tests and 0.10 over both; counted with the direction labels it is 0.06, 0.075 and 0.135. Over the six confirmatory scenarios it could reach 0.81. These rates are upper bounds that hold if each test keeps its level. Results over all scenarios together are not adjusted. A scenario is one stream of traffic; its interval covers the chance of training a detector, not the choice of the traffic.

1. **Leaving rules as they are can cost detection (RQ1).** A cost was shown in two of six confirmatory scenarios: 0.024 MCC [0.013, 0.034] when a known attack changed, and 0.062 [0.045, 0.079] when a new attack appeared. Both hold after adjustment over all six. The second is a mean of two groups: about 0.11 in 22 of 40 runs, and below 0.01 in 14. On a corrected version of the data the costs are 0.035 and 0.020, and the 0.020 rests on 5 of 40 runs. In the other four scenarios no cost was shown, and the test intervals exclude one above 0.0014 MCC. That holds for these streams only: with other new attacks, one of the four did show a cost.
2. **Adding and withdrawing rules repair much of the damage, and neither is always the better one (RQ2).** At the chosen threshold and with equal weights, maintenance won back 0.016 of the 0.024, and 0.059 of the 0.062. The ordering of the traffic by suspicion did not improve. Adding contributed more in the scenario in which a known attack changed, withdrawing in the one in which a new attack appeared. The first of these two orders does not hold when adjusted over all scenarios. The second does, but on the corrected data its lead shrinks to nearly nothing.
3. **Maintenance after a drift signal and on a fixed schedule were equivalent in detection within ±0.03 MCC, where this could be tested (RQ3).** The mean differences were far smaller than this margin: 0.002 and 0.0003 in the two scenarios in which maintenance gained something, and at most 0.004 by the 98% intervals. In these, the signal took two steps and the schedule four. Up to 7.2% of all training runs could behave differently without one having been seen.
4. **Where maintenance improved detection, rule coverage fell (RQ4).** With the new attack, the share of rows on which rules have a say fell from 97% to about 25%, and returned to about 95% after some 15,000 rows. With the changed attack it fell to about 90% and stayed there. Coverage says neither that people understand the system, nor that the rules really decide.
5. **Rules seldom helped the detector in these streams (RQ5).** The hybrid with maintenance stayed behind the detector alone in three of the six confirmatory scenarios; in one of these, SC3, the signal led to almost no maintenance. It was ahead on the recorded stream, by 0.005, as were rules that were not maintained (0.004). Eight further samples did not confirm this: their mean is 0.001, and its interval excludes 0.005. An established method from outside, an adaptive random forest with default settings, was better than the hybrid with maintained rules in the scenario with the new attack, by 0.017, and better than the detector alone by 0.014 (ten runs, estimates). In no other scenario was it shown to be better.

**No result holds over all six confirmatory scenarios.** The scenarios differ too much from each other. The third answer met its rule for a general statement (not adjusted), but it could be tested in only four of the six, and only two of these carry information. That there might be no general statement was provided for in the plan, and is reported as it is.

---

## 8.3 The conclusion in one paragraph

**In two of six constructed or recorded streams, leaving the rules of a hybrid detector unchanged after a change in the traffic cost detection. Maintaining them won back much of it, whether after a drift signal or on a schedule, at the price of rule coverage, and the detector alone remained slightly better.** This is what was tested.

An explanation that fits the clearer of the two cases was found afterwards, and is not tested. There, one large old rule covered the new attack and called it benign. Whether this did harm went with the threshold of the run: with equal weights, a threshold above 0.5 leaves the detector almost no way to overrule a confident benign rule. That much is arithmetic, and had been noted before the study. That the runs divided along this line is an observation in one scenario. It does not explain all results: the largest cost of the study, with another attack, arose where no rule had such a veto.

**Figure 8.1 — An explanation to be tested, as a chain of questions (exploratory)**

```mermaid
flowchart LR
    A["Has the traffic<br/>changed?"] -- yes --> B["Does an old rule<br/>cover the change?"]
    B -- yes --> C["Is the rule<br/>wrong there?"]
    C -- yes --> D["Is the detector unable<br/>to overrule it?"]
    D -- yes --> E["Harm, until the rule<br/>is withdrawn or replaced"]
    A & B & C & D -- no --> F["Little or no harm<br/>in these experiments"]
    classDef good fill:#e6f4ea,stroke:#137333,color:#202124
    classDef bad fill:#fdecea,stroke:#c5221f,color:#202124
    class F good
    class E bad
```

*That unchanged rules cost detection in SC2 and SC4 was tested. That these four questions decide it is a proposal made after the results had been seen (§§6.19, 7.2.2).*

---

## 8.4 Were the objectives reached?

**Table 8.1 — The seven objectives of §1.7.2**

| # | Objective | Reached? | Where |
|---|---|---|---|
| O1 | Establish what prior work occupies and what remains open | Yes, with one work still unread (HOIDS) and some databases not searched | Chapter 2 |
| O2 | State gap, questions, constructs, claim rules and scope | Yes | Chapter 3 |
| O3 | Specify a controlled design that isolates the rule layer | Yes; without an independent review | Chapter 4 |
| O4 | Implement and verify it on made-up data | Yes: 534 automatic tests, and a rehearsal of the whole study | Chapter 5 |
| O5 | Run the planned experiments | Yes: 1,010 of 1,010 runs, none failed | §§6.2–6.5 |
| O6 | Analyse as planned, and report unfavourable results too | Yes. Analyses added later are marked | §§6.6–6.20 |
| O7 | Interpret the findings and state their limits | Yes | Chapter 7, this chapter |

---

## 8.5 What the thesis contributes

The contribution is empirical. Every component of the system has prior work, which is credited in Chapter 2. Table 8.2 sets the results beside the contributions that were intended before the experiments (Table 1.18).

**Table 8.2 — Intended contributions, and what came of them**

| # | Intended | What the thesis now offers | What it does not offer |
|---|---|---|---|
| C1 | Validity and fidelity of each rule over time, and the cost of stale rules | Both, for seven streams. The cost was shown in two of six confirmatory ones | A general size of the cost. The bar for fidelity was too coarse for benign rules (§7.2.3) |
| C2 | The share of each maintenance operation in the repair | Shares of the four groups of operations, calculated from all 16 combinations, in every scenario in which maintenance took place | A general order of the operations |
| C3 | Drift signal against schedule, for rules | A controlled comparison, with equivalence within 0.03 MCC where it could be tested | A comparison at equal numbers of steps |
| C4 | Detection and transparency over time | Trajectories: a deep but passing loss of coverage in SC4, a small but lasting one in SC2 | Anything about human understanding |
| C5 | When rules help or harm | A tested cost in two scenarios, and possible conditions for help and harm, found afterwards | A confirmed case of help |
| C6 | A reusable design | Protocol, program, tests, lists of streams, results and all calculations, in a public repository | A design that has been checked by somebody else |

Two observations were not planned as contributions. Both follow from the definitions, and need no experiment:

- **The veto in the weighted average.** Weight, threshold and the confidence of a rule together fix how far the detector can overrule it. This can be calculated for any such system before it is used (§7.2.2).
- **Coverage is not influence.** A hybrid can report a rule coverage of 97% while its rules change next to nothing (§7.5.2).

What the experiments add is exploratory for the first: it divided the runs of SC4 sharply into harmless and harmful ones, those of SC2 less sharply, and those of other scenarios not. For the second, they show the size: with a weight of 0.9 for the detector, coverage stayed at 97% while no cost and no gain of rules could be told from zero.

---

## 8.6 Limits

Section 7.10 discusses them one by one. The seven that matter most are these.

1. **Built streams.** Six of the seven streams were constructed to contain a change. They show what *can* happen, and not how often it does. The two scenarios with a cost are one stream each, both from CIC-IDS2017, a dataset with known errors. On its corrected version, the cost in SC4 rests on 5 of 40 runs.
2. **One recorded stream, and a calm one.** The central question, what stale rules cost in real traffic with a lasting change, has no answer yet. No public dataset was found that would allow one (protocol §12).
3. **One form of hybrid.** Rules with up to four conditions, a weighted average, two detectors. The veto is a property of this form.
4. **Ideal labels.** Complete, correct and late. In practice they can be incomplete or wrong.
5. **Signal and schedule differ in the amount of work.** Only its upper limit was the same. The comparison is one of two policies.
6. **The design was shaped by an earlier project** on CIC-IDS2017, whose results were known (§4.13.3). No setting was tuned on a stream of this study.
7. **No independent check.** Design, program, analysis and text were made with an AI assistant under the author's direction, and reviewed by further instances of the same kind of assistant. No independent person has examined them.

---

## 8.7 What should come next

**Table 8.3 — Open questions, in the order in which they should be taken up**

| # | Question | Why | What it would take |
|---|---|---|---|
| 1 | Does the threshold decide which rules do harm, if this is fixed in advance? | The explanation was found after the results | A new study with the reach of rules as a planned factor, on other streams than these |
| 2 | Does the same happen in real traffic with a lasting change? | The main gap that remains | A dataset with real traffic, trustworthy labels and a long recording |
| 3 | Does withdrawing matter most where rules have hard authority? | The results fit the idea, one scenario does not (§7.3.3) | The 14 combinations at several weights |
| 4 | How does maintenance fare with few, late and partly wrong labels? | The most favourable case was studied | The same design with labels left out or changed |
| 5 | Can a rule layer notice that a rule speaks about something unknown to it? | Old rules decided about new attacks as if they knew them (§7.6.2) | Rules that abstain outside the region in which they were tested |
| 6 | Do rules help a weak detector more than a strong one? | The detectors here left little room for help | Detectors trained with few labels |
| 7 | Do people decide better with rules that are maintained? | Never asked here | A study with analysts |

**Figure 8.2 — How the open questions build on this thesis**

```mermaid
flowchart TB
    T["This thesis:<br/>unchanged rules cost detection<br/>in two of six scenarios"] --> Q1["1 Test the condition<br/>in advance"]
    T --> Q2["2 Real traffic<br/>with a lasting change"]
    Q1 --> Q3["3 Operations at<br/>several weights"]
    Q1 --> Q5["5 Rules that abstain<br/>on the unknown"]
    Q2 --> Q4["4 Incomplete and<br/>wrong labels"]
    T --> Q6["6 Weak detectors"]
    Q5 --> Q7["7 People who<br/>use the rules"]
    Q4 --> Q7
```

The fifth question may be the most useful one for building better systems (the author's judgement). A rule in this study had a say on every row that met its conditions, whether or not the traffic there still resembled what it had been tested on. A rule layer that falls silent when it is asked about something new would leave the row to the detector *before* a label shows the mistake. Whether that can be done without giving up the coverage for which one has the rules is an open question.

---

## 8.8 Where everything is

**Table 8.4 — What can be checked, and where**

| What | Where |
|---|---|
| The gap, the protocol, all decisions with dates | [`docs/`](../docs/map.md) |
| The program, frozen before the experiments, with its tests | [`rulelayer/`](../rulelayer), [`tests/`](../tests), tag `code-v1.0` |
| Every claim with its kind of evidence, its proof and its limits | [`docs/evidence.md`](../docs/evidence.md) |
| One fingerprint over all sealed runs, and those of the result files, published right after the files were written | [`docs/decision-log.md`](../docs/decision-log.md), 26 December 2026 |
| All results, including those not discussed in the text | [`results/`](../results/README.md) |
| The analyses made after the results had been seen | [`results/exploratory.json`](../results/exploratory.json), §6.19, decision log of 26 December 2026 |

---

## 8.9 Closing words

The experiments do not show that maintained rules make a detector better. In the two streams in which old rules did harm, much of it could be repaired, though not all, and it made little difference to detection whether a signal or a calendar chose the moment. The repair lowered the share of rows on which rules have a say.

Whoever builds a hybrid of this kind for the sake of its rules can take two questions from this work, both of which can be answered for a given system: when was each rule last checked against labels, and can the detector overrule it?
