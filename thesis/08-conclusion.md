# Chapter 8 — Conclusion

> **Manuscript status.** Complete as of 26 December 2026 (Stage 7). It summarises Chapters 6 and 7 and adds no result. No independent person has reviewed it.

---

## 8.1 The problem, and what was done

Detectors of network attacks that are built with machine learning are hard to read, and the traffic that they watch keeps changing. A hybrid detector answers the first problem by letting a small set of readable rules share the decisions. The second problem then has two sides. The detector can be updated as labels arrive. But what happens to its rules?

This thesis asked what it costs if the rules stay as they were, which kind of maintenance repairs the damage, whether a drift signal is a better occasion for maintenance than a calendar, what maintenance does to transparency, and when rules help at all. A review of the literature found prior work on every component of such a system. It found no controlled comparison that answers these questions for rules that share decisions with a detector that is itself adapting (§3.3).

The answer was sought by experiment. For each run, one adapting detector was recorded once. Several arms, which differ only in what happens to the rules, were then compared on the same recording: 21 arms in the 280 main runs, which are 40 runs on each of seven streams of traffic. With the early check, the further versions of the streams and an established method from outside, there were 1,010 runs. Questions, comparisons, margins and even the sentences of the result were fixed before anyone had seen an outcome.

---

## 8.2 The answers

> **What goes with these answers.** Labels are assumed complete, correct, and released after a fixed delay. Within a scenario, the chance of at least one false claim is at most 0.05 per family of tests and 0.10 over both; counted with the direction labels it is 0.06, 0.075 and 0.135. Over the six confirmatory scenarios it could reach 0.81. Results over all scenarios together are not adjusted.

1. **Stale rules can cost detection, but only under certain conditions (RQ1).** A cost was shown in two of six confirmatory scenarios: 0.024 MCC when a known attack changed, and 0.062 when a new attack appeared. The likely reason, found afterwards: in both, an old rule covered much or nearly all of that attack and called it benign. In the other four scenarios no cost was shown. This is not evidence that there is none: judged by the order of suspicion instead of by decisions, a small cost appears in all of them.
2. **Adding and withdrawing rules repair most of the damage, and neither is always the better one (RQ2).** Adding did more in the scenario in which a known attack changed, withdrawing in the one in which a new attack fell under an old rule. The first result does not hold when adjusted over all scenarios. The second does, but on a corrected version of the data its lead shrinks to nearly nothing.
3. **A drift signal gave no benefit for detection that matters over a fixed schedule (RQ3).** Any difference was smaller than 0.03 MCC in each of the five scenarios in which it could be tested. The signal needed about half as many maintenance steps in the constructed streams.
4. **Detection was bought with rule coverage (RQ4).** With the new attack, the share of rows on which rules have a say fell from 97% to about 25%, and returned to about 95% after some 15,000 rows. With the changed attack it fell to about 90% and stayed there. Coverage says neither that people understand the system, nor that the rules really decide.
5. **Rules rarely helped the detector (RQ5).** The hybrid with maintenance stayed behind the detector alone in three of the six confirmatory scenarios; in one of these, SC3, the signal led to almost no maintenance. It was ahead on the natural stream, by 0.005, and eight further samples did not confirm it. An established method from outside, an adaptive random forest with default settings, was better than the hybrid with maintained rules in the scenario with the new attack, by 0.017, and better than the detector alone by 0.014 (ten runs, estimates). In no other scenario was it shown to be better.

**Except for the third answer, there is no general result over all scenarios.** The scenarios differ too much from each other. The exception, that signal and schedule were equivalent in detection where this could be tested, is not adjusted for the number of tests. This was provided for in the plan, and is reported as it is.

---

## 8.3 The conclusion in one paragraph

**A stale rule does harm where it still has the last word about something that has changed.** This is the explanation that fits the results best; it was found after they had been seen. Most old rules in the constructed streams were still right, and in part of the runs the detector could overrule the wrong ones. In the clearest case, harm came from single, large rules that covered a new attack, called it harmless, and could not be outvoted. Taking such a rule out of force, or putting a better one in its place, repaired most of the loss. That it could not be outvoted is a matter of simple arithmetic: with equal weights, the decision threshold gives fully confident rules of one kind a veto. A hybrid detector whose builder has not worked out who has the last word may contain such a veto without anybody knowing.

**Figure 8.1 — The conclusion as a chain of questions**

```mermaid
flowchart LR
    A["Has the traffic<br/>changed?"] -- yes --> B["Does an old rule<br/>cover the change?"]
    B -- yes --> C["Is the rule<br/>wrong there?"]
    C -- yes --> D["Does it have<br/>the last word?"]
    D -- yes --> E["Harm, until the rule<br/>is withdrawn or replaced"]
    A & B & C & D -- no --> F["Little or no harm<br/>in these experiments"]
    classDef good fill:#e6f4ea,stroke:#137333,color:#202124
    classDef bad fill:#fdecea,stroke:#c5221f,color:#202124
    class F good
    class E bad
```

*That stale rules cost detection in SC2 and SC4 was tested. That these four questions decide it is an explanation found after the results had been seen (§§6.19, 7.2.2).*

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
| C5 | When rules help or harm | A tested cost in two scenarios, and conditions for help and harm found afterwards | A confirmed case of help |
| C6 | A reusable design | Protocol, program, tests, lists of streams, results and all calculations, in a public repository | A design that has been checked by somebody else |

Two results were not planned as contributions, and may be the most useful ones in practice:

- **The veto in the weighted average.** Weight, threshold and the confidence of a rule together decide whether it can be outvoted. It can be calculated for any such system before it is used (§7.2.2).
- **Coverage is not influence.** A hybrid can report a rule coverage of 97% while its rules change next to nothing (§7.5.2).

Both follow from the definitions. What the experiments add is that the first divided the runs of SC4 sharply into harmless and harmful ones, those of SC2 less sharply, and those of other scenarios not (exploratory), and that the second happened at a weight that a builder might well choose.

---

## 8.6 Limits

Section 7.10 discusses them one by one. The five that matter most are these.

1. **Built streams.** Six of the seven streams were constructed to contain a change. They show what *can* happen, and not how often it does.
2. **One natural stream, and a calm one.** The central question, what stale rules cost in real traffic with a lasting change, has no answer yet. No public dataset was found that would allow one (protocol §12).
3. **One form of hybrid.** Rules with up to four conditions, a weighted average, two detectors. The veto is a property of this form.
4. **Ideal labels.** Complete, correct and late. In practice they are incomplete and sometimes wrong.
5. **No independent check.** Design, program, analysis and text were made with an AI assistant under the author's direction, and reviewed by further instances of the same kind of assistant. No independent person has examined them.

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
    T["This thesis:<br/>stale rules cost detection<br/>under certain conditions"] --> Q1["1 Test the condition<br/>in advance"]
    T --> Q2["2 Real traffic<br/>with a lasting change"]
    Q1 --> Q3["3 Operations at<br/>several weights"]
    Q1 --> Q5["5 Rules that abstain<br/>on the unknown"]
    Q2 --> Q4["4 Incomplete and<br/>wrong labels"]
    T --> Q6["6 Weak detectors"]
    Q5 --> Q7["7 People who<br/>use the rules"]
    Q4 --> Q7
```

The fifth question seems the most promising for building better systems. A rule in this study had a say on every row that met its conditions, whether or not the traffic there still resembled what it had been tested on. A rule layer that falls silent when it is asked about something new would leave the row to the detector *before* a label shows the mistake. Whether that can be done without giving up the coverage for which one has the rules is an open question.

---

## 8.8 Where everything is

**Table 8.4 — What can be checked, and where**

| What | Where |
|---|---|
| The gap, the protocol, all decisions with dates | [`docs/`](../docs/map.md) |
| The program, frozen before the experiments, with its tests | [`rulelayer/`](../rulelayer), [`tests/`](../tests), tag `code-v1.0` |
| Fingerprints of the sealed runs and of the result files, published before the results were read | [`docs/decision-log.md`](../docs/decision-log.md), 26 December 2026 |
| All results, including those not discussed in the text | [`results/`](../results/README.md) |
| The analyses made after the results had been seen | [`results/exploratory.json`](../results/exploratory.json), §6.19, decision log of 26 December 2026 |

---

## 8.9 Closing words

It would have been pleasant to report that rules, well cared for, make a detector both clearer and better. The experiments do not say so. They say that most of the harm done by old rules can be repaired, though not all of it, and that a simple schedule is good enough for this. They say that the repair costs some transparency. And they say that readable rules are something one chooses for the sake of reading them, and has to pay for with care.

What a rule says today about the traffic of tomorrow, it says without knowing it. A system that lets its rules speak should therefore know two things about each of them: when it was last checked, and whether anyone can overrule it.
