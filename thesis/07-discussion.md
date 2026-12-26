# Chapter 7 — Discussion

> **Manuscript status.** Complete as of 26 December 2026 (Stage 7). This chapter interprets the results of [Chapter 6](06-results.md). It contains no new test. Where it uses an analysis that was made after the results had been seen, it says *exploratory*. No independent person has reviewed it.

> **What goes with every result in this chapter.** Within one scenario, the chance of at least one false claim is at most 0.05 per family of tests and 0.10 over both; counted with the direction labels it is 0.06, 0.075 and 0.135 (§4.12). The tests of single scenarios are not adjusted across scenarios: the chance of at least one false claim over the six confirmatory ones could reach 0.81. Results of the synthesis are not adjusted either. These rates are bounds, and hold if each test keeps its level; for a test of equivalence this can fail if a few seeds carry the whole difference (protocol §8.5). All results assume that labels are complete, correct, and released after a fixed delay.

> **What "stale" means in "cost of stale rules".** H1 measures what it costs to leave the rules as they were after the change. Whether a rule was then *found* invalid is measured apart from it. The two do not always go together (§7.2.1).

Chapter 6 reported what was measured. This chapter asks what it means. It answers the five questions one by one (§§7.2–7.6), sets out what was not expected (§7.7), draws consequences for practice and for research (§§7.8–7.9), and returns to the threats to validity that were listed before any outcome was seen (§7.10).

---

## 7.1 The findings in brief

**Table 7.1 — What was expected, and what was found**

| Question | Expected (Table 1.15; for the origin, §4.13.3) | Found | Did the expectation hold? |
|---|---|---|---|
| **RQ1.** Does staleness cost detection? | A positive cost | A cost in two of six confirmatory scenarios: 0.024 MCC in SC2 and 0.062 in SC4. Not shown in the other four. No general statement over all of them | In part: in two streams yes, in four not shown |
| **RQ2.** Which operations recover it? | None registered; prior ablations lean to learning over removing | Adding contributed more when a known attack changed (SC2), withdrawing when a new attack appeared (SC4). Only the second holds over all six scenarios, and its lead vanishes on corrected data | The mixed evidence of the literature is found again, inside one study |
| **RQ3.** Does a drift signal beat a schedule? | No, or the schedule is at least as good | Equivalent within ±0.03 MCC where it could be tested. The mean difference was at most 0.004 (98% intervals). The schedule took more steps | Yes |
| **RQ4.** What happens to transparency? | Detection rises, coverage falls | So in SC2 and SC4: lasting but small in SC2, deep but passing in SC4. Elsewhere hardly any movement | Yes where there was something to repair |
| **RQ5.** When do rules help? | Sign open. Copied rules only where they are right and disagree with the detector; rules learned from labels more often | The hybrid with maintenance stayed behind the detector in SC2, SC3 and SC4 (in SC3 the rules were hardly ever maintained), and was ahead in SC5, which further streams did not confirm. Rules learned from labels were not shown to help more | In part. The second half was not borne out, by estimates from 10 seeds |

These are the results of the plan. Beside them stands a chain of events that fits much of the table. Figure 7.1 draws it. The upper half was measured. The two conditions in the middle come from analyses made after the results had been seen (§6.19), and are therefore a proposal, not a finding.

**Figure 7.1 — How a stale rule comes to cost detection (the two conditions are exploratory)**

```mermaid
flowchart TD
    A["Traffic changes"] --> B["The detector is updated<br/>when labels arrive,<br/>and learns the change"]
    A --> C["The rules stay<br/>as they were"]
    B --> D{"Condition 1:<br/>does an old rule cover<br/>the changed rows?"}
    C --> D
    D -- "No: SC7 as planned" --> E["The rules say nothing.<br/>The detector decides.<br/>No cost shown"]
    D -- "Yes: SC4,<br/>in part SC2" --> F{"Condition 2:<br/>can the detector<br/>overrule the rule?"}
    F -- "Yes" --> G["The new attack is caught.<br/>Little or no cost"]
    F -- "No, or hardly ever" --> H["The new attack stays<br/>unseen until the rule<br/>is withdrawn or replaced"]
    H --> I["Maintenance wins back<br/>much of the loss"]
    classDef good fill:#e6f4ea,stroke:#137333,color:#202124
    classDef bad fill:#fdecea,stroke:#c5221f,color:#202124
    class E,G,I good
    class H bad
```

One part of the picture needs no test, because it follows from the definitions: a rule can do harm only where it overturns a right decision of the detector. Being old is not enough. Being wrong is not enough either, if the detector can overrule the rule. What the runs add is that in SC4 the seeds divided along this line, at a threshold of 0.5 (exploratory, §7.2.2). Whether the line would be found again in a study that fixes it in advance is not known.

The same mechanism can also help. In SC5, an attack that was in no training row fell under an old rule as well, and this rule said "attack". Where the detector failed to recognise it, the rule did (exploratory, §7.6.2). An old rule goes on deciding about new traffic, whichever side of the rule this traffic falls on.

---

## 7.2 RQ1: What does staleness cost?

> *How do the rule layer's validity, and its fidelity to the adapting detector, decay rule by rule under concept drift with delayed labels, and what does stale symbolic authority cost relative to the same adaptive detector alone?*

### 7.2.1 The answer

**A cost of leaving the rules as they were was shown in two of the six confirmatory scenarios,** SC2 and SC4. In SC3, SC6 and SC7, no frozen rule was ever found invalid, although the traffic had changed, and no cost was shown. In SC2 and SC4, old benign rules covered 40% and 99.7% of the attack that was new or had changed (exploratory, §6.19.1).

Cost and proven invalidity do not coincide in every run. In SC2, 21 of 40 seeds had a cost of at least 0.01 MCC, but only 15 frozen rules in all 40 seeds were ever found invalid (Table 6.32). A rule can cost something before the tests can prove it wrong, or while the labels do not suffice for a verdict.

Judged without a threshold, by how well the traffic is ordered by suspicion (PR-AUC), the hybrid fell further behind the detector after the change in all scenarios, by 0.0001 to 0.008 (estimates, §6.11.3). It did so also in SC3, SC6 and SC7, where no rule was found invalid. This deficit is therefore not a measure of staleness. Maintenance did not reduce it in any scenario, and increased it a little in SC2 and SC5.

**In SC4 the cost was large in part of the runs and close to zero in others.** It is about 0.11 MCC in 22 of 40 seeds, and below 0.01 in 14. In the seeds with a loss, frozen rules let practically every flow of the new attack pass, from the change to the end of the stream. The detector alone catches 99% of them after its updates.

The size of the mean, 0.062, is therefore a product of the design as much as of nature, and describes no typical run. The new attack is a quarter of all attacks, because the scenario was built so (§4.9). On the corrected version of the data the mean cost is 0.020, and it rests on 5 of 40 seeds (§6.15.1). The number belongs to this stream and should not be carried over to others.

### 7.2.2 Who has the last word (exploratory)

Why did the same rules cost next to nothing in some seeds, and nearly the whole new attack in others? The seeds see the same rows, and their rules say the same about the new attack. The difference that fits, in SC4 and less sharply in SC2, is the decision threshold τ.

**Figure 7.2 — The last word: what the detector needs to overrule a rule, and what happened in SC4 (left: calculated; right: exploratory, 40 seeds for each version of the data)**

![Two charts. Left: the probability the detector needs in order to overrule a fully confident benign rule rises with the threshold and reaches 1 at a threshold of 0.5, 0.7 or 0.9, depending on the weight of the detector. Right: the share of the new attack that is caught late in the stream with frozen rules, against the threshold of the seed. Below 0.5 nearly all marks lie near 98 percent, from 0.5 on all lie at zero](figures/disc-last-word.svg)

*Right: from 20,000 rows after the change. One mark at 0.49 lies at 67%, and one at 0.48 at zero.*

The left side of the figure is arithmetic. With equal weights, a fully confident benign rule can be overruled only if the detector's probability is at least 2τ. Above τ = 0.5 that is impossible, and at exactly 0.5 only a probability of exactly 1 suffices. The right side shows the runs. In SC4 the seeds divide at 0.5 with two exceptions, on both versions of the data.

Three things follow.

1. **"Equal weight" is not a compromise.** With equal weights, a fully confident rule of one kind has a veto: the benign rule if τ is above 0.5, the attack rule if τ is 0.5 or less. For a rule of confidence c, the benign veto needs τ above 1/(2c). No rule in this study had a confidence of exactly 1; close to a threshold of 0.5, neither kind therefore has a full veto.
2. **The system can switch from harmless to harmful without any change in its rules.** A detector that is trained anew, with a slightly different threshold, may give its old rules a power that they did not have before.
3. **It can be checked in advance.** Nothing has to be measured. The threshold, the weight and the confidence of the rule are enough (§7.8).

The first half of this was foreseen. The design says that benign rules hold strong authority, and that a stale one can hide attacks that the detector sees (§4.3.4). Table 3.14 gives the reach of a rule at each weight, for a threshold of 0.5. That equal weight and a threshold above 0.5 give benign rules the last word had even been written down in the earlier project (§4.13.3). It was not carried into the design as a prediction. That the seeds of SC4 would divide along this line was seen only afterwards.

**What speaks against it.** It was found by looking at the results. A veto is not needed for harm: the largest cost of the study, 0.113 with the botnet in SC7, arose at a threshold of 0.50, where no rule had one. There the detector would have needed a probability of about 0.98 or more to prevail, and in 8 of 10 seeds it did not reach it. What counts is whether the detector's probability lies within the reach of the rule. A veto is only the extreme case. The threshold was not assigned by chance, so seeds with a high one may differ in other ways too. In SC3 it explains nothing, and in SC5 the few seeds with a high threshold gained from their rules. In SC2, seeds without a veto lost something too (0.006). In SC7 every seed lies exactly on the dividing line, at 0.50, and there the outcome depended on the attack: old rules called two of them benign without exception, and one was mostly caught (DDoS-LOIC-UDP, 94.7%) and the other mostly missed (botnet, 13.7%) (§§6.19.1, 6.19.2).

### 7.2.3 Agreement with the detector did not reveal the bad rule

In SC4, the failed rules agreed with the detector in more than nine rows out of ten. By the measure of fidelity they looked healthy.

The reason is simple arithmetic, and it is a weakness of the measure as this study set it. The new attack makes up 2.5% of all rows. A benign rule that covers nearly all benign rows and the whole new attack is wrong on fewer than 3 of 100 rows. A detector that has learned the attack perfectly will disagree with it on just these rows. The rule therefore agrees with the detector on about 97% of its rows, far above the bar of 90%. **At this share of attacks, a fidelity bar of 90% could not have found the fault.**

The study had seen this problem for validity. A bar of 80% cannot find a bad benign rule when nine tenths of the traffic is benign, so benign rules got a bar of 98% (§4.7). It did not carry the thought over to fidelity, which kept one bar for both classes. The maintenance was not harmed by this, since a rule fails if *either* test fails, and the test against the labels worked. But the shares of "faithful" and "unfaithful" benign rules in §6.11.1 say little, and should be read with this in mind.

The consequence goes beyond this study. To watch whether explanations still agree with the model, without labels, is attractive and cheap. For a benign rule in traffic with few attacks, a high rate of agreement is what one gets even when the rule hides an attack.

### 7.2.4 How this fits what is known

- *Rules lose their use quickly in production.* Vermeer et al. (2022) found that the newest rules bring the most incidents, and that within several weeks a rule brings fewer. They measured activity. This study measured whether rules are right, and found most of them right to the end. The two do not contradict each other. A rule can fall silent and still be correct.
- *Decay is uneven.* In LUCID, a tree that tells types of devices apart, some leaves had an accuracy of 0.93 during the drift, and the others 0.60 (Lee et al., 2026; no earlier value is given). The stable leaves had been selected for their accuracy, so part of the contrast may come from that. Unevenness appears here too. In SC4, on average one rule per seed was found invalid, and it covered most of the traffic.
- *Coarse rules hide errors.* Qi et al. (2026) describe a rule table in which an early, wide rule went on serving later flows, until the detection rate fell to zero while the overall error looked small. (This was with their own re-checking switched off; with it, the attacks were detected.) SC4 shows a similar pattern in a hybrid with an adapting detector: false alarms hardly moved, and one kind of attack disappeared from sight in about half of the runs.
- *How much a rule helps can change with the data.* In a neural network with a built-in rule, Seo et al. (2021, §4.3) found that the best strength of the rule differed between sets of patients. In their case the rule helped *more* on the other data. The results on the weight λ (§7.6.3) also show that the strength of the rules matters.

---

## 7.3 RQ2: Which operations recover the cost?

> *Which lifecycle operations (addition and refinement, demotion and retirement, reactivation, confidence refresh) recover that cost, as established by counterfactual operator knockouts against a frozen-rule arm?*

### 7.3.1 The answer

**Two of the four operations did most of the work: adding and withdrawing. Which of them did more was not the same in both scenarios.** In SC2, where a known attack changed, adding and refining contributed more. In SC4, where a new attack fell under an old rule, withdrawing did. Refreshing the confidence of rules contributed little, and reactivating old ones nothing worth mentioning in detection. On the corrected data of SC4, however, refreshing contributed as much as either of the two.

**The answer is less firm than the numbers look.**

**Table 7.2 — How far the answer to RQ2 carries**

| Check | SC2: adding ahead of withdrawing | SC4: withdrawing ahead of adding |
|---|---|---|
| Main analysis | Yes, by 0.006 MCC | Yes, by 0.015 MCC |
| Adjusted over all six scenarios | Does not hold | Holds |
| On the corrected data | Yes, by 0.025 | In the letter, by 0.0001. For practical purposes no longer |
| With another new attack | Not examined | Turns round with one attack of three (Slowloris) |
| Over all scenarios (not adjusted) | No general statement | No general statement |

### 7.3.2 Two ways to the same repair

In SC4, adding alone recovers 0.044 MCC and withdrawing alone 0.061. All four operations together recover 0.059. There the two are substitutes: they repair the same fault in two ways. Withdrawing takes the bad rule out, and the detector decides. Adding puts a better rule in its place, or one of the opposite class beside it, so that the rule layer abstains.

The difference shows on the other side of the balance. With withdrawing only, the rules kept a say on 37% of the rows. With all operations, it was 82%. In SC2 the difference was not seen: adding alone and withdrawing alone both cost 4 to 5 points of coverage. Adding alone won back 0.014 there and withdrawing alone 0.008, the latter not told apart from zero. Figure 7.3 sums up SC4.

**Figure 7.3 — What each operation did in SC4**

```mermaid
flowchart LR
    P["A rule has failed"] --> W["Withdraw it"]
    P --> A["Add or refine<br/>a rule"]
    W --> W1["Detection: repaired.<br/>All of the gain"]
    W --> W2["Coverage: lost.<br/>The rows go to<br/>the detector"]
    A --> A1["Detection: repaired<br/>in part, about<br/>three quarters"]
    A --> A2["Coverage: kept,<br/>but for one point"]
    classDef good fill:#e6f4ea,stroke:#137333,color:#202124
    classDef bad fill:#fdecea,stroke:#c5221f,color:#202124
    class W1,A1,A2 good
    class W2 bad
```

### 7.3.3 How this fits what is known

The literature is divided (§2.11). Two studies allow a rough comparison of learning and removing. In the case base of Delany and Bridge (2007), adding misclassified e-mails brought the error down from 15.9% to 2.3% and from 12.6% to 3.2%, and also removing old cases left it at about that level; removing alone was not tested. In the continual learner of Zhang et al. (2025), leaving out the selection of new examples cost 2.9 points of F1 on one dataset, and leaving out the forgetting of old ones 1.5. In other studies something was removed without a comparison with adding. Switching signatures off cut false alarms by 99% on one web trace and lost no true one (Díaz-Verdejo et al., 2022), and 50% to 80% of the rules against fraud could be switched off at about the same performance (Aparício et al., 2020).

Section 2.11 recorded an idea that could reconcile the two, and called it untested: *removing matters most where old knowledge has hard authority, and hardly at all where it is weighted down softly.* The results fit this idea in three points and leave it open in one.

- In SC4 the failed rule had hard authority in about half of the seeds, and withdrawing contributed most.
- On the corrected data, where the cost rests on 5 of 40 seeds, the lead of withdrawing nearly vanished.
- With a weight of 0.9 for the detector, stale rules cost nothing that could be told from zero, and maintenance as a whole gained nothing that could be told from zero.
- SC2 does not fit. Withdrawing contributed less there, although the cost also lay mostly in the seeds with a veto (exploratory). One difference is that the old benign rules covered only 40% of the changed attack in SC2, and nearly all of the new one in SC4.

One more thing has to be said. The first drafts of the design had expected withdrawing to lead, because it had done so in an earlier project on CIC-IDS2017 (§4.13.3). SC4 agrees with that, SC2 does not.

The idea was not tested directly, since the single operations were run at equal weights only. It is a good candidate for a study of its own.

**Reactivation** deserves a word of defence. Its value could hardly show here. No constructed scenario brings an old state of the traffic back, a rule can return only after it has been withdrawn, and a rule that is learned again counts as an addition (§4.6). In SC5, the stream sampled from a recording, reactivating returned 0.027 of correct rule coverage. The study says nothing against keeping withdrawn rules on file.

### 7.3.4 Is the whole apparatus worth it?

A sober comparison belongs here. Throwing all rules away at each step and building new ones was not shown to detect worse than the careful maintenance of single rules, on average over four scenarios (+0.001 MCC, interval from −0.003 to +0.006, not adjusted). The single scenarios point in different directions: careful maintenance was better by 0.006 in SC5 and worse by 0.001 in SC2. What it kept in most scenarios is more coverage, and more rules that stay the same from step to step.

Whoever maintains rules one by one should therefore do so for the sake of the rules: to keep a history of each, to change little at a time, to let people get used to them. The study gives no reason to do it for the sake of detection.

---

## 7.4 RQ3: Is a drift signal worth more than a schedule?

> *Does a drift signal add value over a budget-matched schedule for maintaining a rule layer, as distinct from retraining a model?*

### 7.4.1 The answer

**For detection, the two were equivalent within the planned margin of ±0.03 MCC, in all five scenarios where the question could be tested** (SC2, SC4, SC5, SC7 and the exploratory SC1), and in the synthesis (not adjusted).

It needs five remarks, or it says more than it should.

1. **The margin is a weak yardstick here, and the measured differences are a better one.** In SC2, 0.03 is more than the whole cost of stale rules (0.024). By this margin alone, even *no* maintenance would pass as equivalent to maintenance there. The intervals say more. Signal minus schedule was +0.0019 MCC in SC2 (98% interval 0.0000 to 0.0037) and +0.0003 in SC4 (−0.0022 to 0.0028), where maintenance gained 0.016 and 0.059. In SC2 a small advantage of the signal is possible, and appears on corrected data as well (+0.0032).
2. **In SC5 and SC7 the equivalence is trivial.** Maintenance showed no measurable gain there, and two arms without a gain say little about the best time to maintain. The question has weight only in SC2 and SC4, and in the exploratory SC1. The pooled value is dominated by SC7, and adds nothing to this.
3. **The two did not do the same amount of work.** The design matched the upper limit of steps, not their number. In four of the six constructed streams the signal led to two steps, and the schedule to four. In SC3 the signal hardly ever led to maintenance, and in SC6 never. The comparison is one of two policies, not of timing at equal effort.
4. **The test speaks about the mean over the seeds.** Up to 7.2% of all seeds could behave differently without one having been seen among 40.
5. **In SC4 the signal kept more correct rule coverage** (+0.063). The estimate exceeds the margin of 0.05; its interval, 0.043 to 0.082, does not lie wholly above it. In SC7 there was a small advantage as well (+0.018), which the further streams did not confirm. The result of SC4 is not covered by the adjustment over the scenarios, and with corrected data it falls inside the margin.

### 7.4.2 How this fits what is known

For the retraining of models, the question has often been asked. By our reading of 23 studies, the schedule or no update at all did at least as well in six, and the trigger reached about the same quality with fewer updates in six and was better in three. Five are mixed, and in three a learned controller did best (§2.9). Studies were counted, not weighed. The result of this study belongs to the second group. It comes close to Molina-Coronado et al. (2023), who report no significant difference for detectors of Android malware, and 75% fewer retrainings with a trigger. They name no test, and the trigger was 2.3% lower on average.

A possible reason, which this study did not test, is the one proposed for models: when labels are late, the signal is late, and it loses the advantage that it could have (Ceschin et al., 2024). In SC4, the new attack went almost unseen for 20,000 rows, with or without rules. As long as the detector does not recognise an attack either, taking a rule away cannot help. (A method that learns row by row did somewhat better on this stream, §6.16.)

### 7.4.3 Not every signal will do

The label-free signal watches the inputs and needs no labels. In SC2 and SC4, where only attacks changed, it never fired, and the whole gain of maintenance was lost. It fired where benign traffic changed. In SC1 and SC5 its estimated gain was about that of the signal from the errors. In SC3 there was no shown cost to repair.

This fits a conclusion that Pacheco and Pedroso (2026) drew from one of their data sources: the features that shifted most there were not those whose meaning had changed. They did not run such a monitor. Why the monitor stayed silent was not examined. That the changed attacks were only a fortieth of the traffic does not explain it, for in SC7 the share was the same, and there the same monitor fired. Only one such monitor was tried, over all features together.

---

## 7.5 RQ4: What does maintenance do to transparency?

> *How does maintenance move the hybrid along its accuracy–transparency trade-off over time?*

### 7.5.1 The answer

**Where maintenance improved detection, coverage fell.** In SC4 the share of rows on which rules had a say fell from 97% to about 25% for some 15,000 rows, and then returned to about 95%. Over the whole region after the change, this is a loss of 15 points. In SC2 the average loss was 5 points, and it did not go away: coverage fell to about 90% after 35,000 rows and stayed there to the end of the stream. Elsewhere, coverage moved by 2 points at most.

The price thus took two forms. In SC4 it was a deep *dip*: the rule layer withdrew from a region where it had failed, left it to the detector, and came back with new rules once there was enough evidence. In SC2 it was small and lasting: for part of the rows, no new rule passed the test in the time that was observed. The static studies from which the measure of coverage comes (Wang and Lin, 2021; Frost et al., 2024) cannot show this, because they have no time axis.

In SC5 the trade was a bad one: coverage fell by 2 points and no gain in detection was shown.

### 7.5.2 Coverage does not say who decided

**Figure 7.4 — What stale rules cost, and what the coverage shows, by the weight of the detector (after the change; 40 seeds; left with 95% intervals)**

![Two line charts over the weights 0.5, 0.7 and 0.9. Left: the cost of stale rules falls to a quarter (SC2) or a third (SC4) at 0.7, and to values that cannot be told from zero at 0.9. Right: the share of rows that rules decide stays at 97 percent at every weight](figures/disc-weight.svg)

As the weight of the detector grows, the influence of the rules all but disappears. Their coverage stays at 97%. **A hybrid can report that "97% of its decisions are covered by readable rules" while the rules change next to nothing.** The rule that is shown to the reader is then a comment on a decision that something else has made.

It holds at equal weights too. There, maintained rules had a say on 82% to 98.5% of the rows after the change, and changed at most 0.24% of the decisions (Table 6.47). Part of this is intended: a rule may only decide after a test for agreement with the detector.

This follows from the definition of coverage, and is no discovery. It is worth saying all the same, since coverage has been used as the measure of transparency for hybrids of rules and a black box (for example by Wang and Lin, 2021; §2.10). In designs where the rule *does* decide the rows it covers, as in Wang and Lin (2021), the two coincide. With a weighted average they do not. A hybrid of this kind should report a second number beside its coverage, as the protocol of this study asked for (§4.11): the share of rows on which the decision would have been different without the rule. Useful too, but not measured here, would be the share on which the rule would have prevailed if the detector had disagreed.

### 7.5.3 What was not measured

Coverage is a property of the system. Whether a person understands a decision better because a rule is shown, whether they trust it more, and whether they should, was not asked. Nothing in this thesis supports a statement about people.

---

## 7.6 RQ5: When do rules help rather than harm?

> *Under what conditions does fused rule authority help rather than harm the adaptive detector?*

### 7.6.1 The answer

**In this study, rarely.** Even with maintenance, the hybrid stayed behind the detector alone in SC2 and SC4, by 0.010 and 0.004 MCC. In SC3 it was behind by 0.002, but there the signal led to almost no maintenance, so this describes rules that were not maintained; on the corrected data this small deficit becomes a small gain. To give an idea of the size: the largest of these losses, in SC2, corresponds to about 130 more missed attacks among 8,000, and 14 more false alarms among 72,000 benign flows. It was ahead in SC5, the recorded stream, by 0.005. Eight further samples from the same recording did not confirm this: their mean is +0.001, and its interval, −0.001 to +0.003, does not contain 0.005.

Frozen rules were ahead there as well (+0.004), so this is not a gain of maintenance. Where rules did help, they helped as a *safety net* in one event (exploratory, §7.6.2). Two other observations look like support for this, and are not. The advantage in SC5 was smaller when labels came at once (0.0003 instead of 0.0044, 10 seeds), but it was also smaller when they came later (0.0018), and neither change is established. And it was larger, 0.026, on the rows that the detector had not met in training, but four fifths of the attacks among these rows belong to the same single event.

**Table 7.3 — Conditions under which rules helped or harmed (summary of §§6.13–6.15, 6.19)**

| Condition | Effect of rules on the detector | Kind of evidence |
|---|---|---|
| An old benign rule covers a new or changed attack | Harm, about 0.11 MCC in the seeds of SC4 with a veto | Cost: tested. Condition: exploratory |
| The rule can be overruled: more weight for the detector; for a benign rule also a low threshold, for an attack rule a high one | Little or no harm. Whether help is lost as well was not established | Planned factor, estimate; threshold exploratory |
| An old attack rule covers a new attack that the detector misses | Help, for as long as the detector misses it | One event in SC5; exploratory |
| Labels arrive at once, or later | No difference established in SC5 | Planned factor, 10 seeds |
| Rules are learned from labels instead of copied from the detector | No clear difference | Planned factor, 10 seeds |
| A larger detector of another kind | Much the same picture: a cost in SC4, not established in SC2 | Planned factor, 10 seeds |
| Rows unlike any training row | In SC2 and SC4 more harm by stale rules. In SC5 more help, mostly in one event | Planned estimate |

### 7.6.2 The one time when rules helped (exploratory)

The help in SC5 can be traced to a single event. Right after the boundary, a wave of 6,245 DDoS flows begins, an attack that is in no training row. In 27 of 40 seeds, the detector recognised it at once. In the other 13, it caught only 80.5% of the attacks in the first window. In all 40 seeds, the old rules called every flow of the wave an attack, and the hybrid caught them all (§6.19.3).

Put beside SC4, this shows the same situation with the opposite outcome.

**Table 7.4 — Two attacks that nobody had seen, and two old rules that covered them (exploratory)**

| | SC4: FTP password guessing | SC5: a wave of DDoS |
|---|---|---|
| Was it in the training data? | No | No |
| Did old rules cover it? | Yes, 99.7% of its rows | Yes, all of its rows |
| What did they say? | "Benign" | "Attack" |
| Did the detector recognise it at first? | Hardly: a part of it in 3 of 40 seeds | Yes in 27 of 40 seeds; in the 13 others it caught 80.5% of the attacks |
| Effect of the old rules | They hid the attack, in the seeds in which they had a veto | They caught it, in the seeds in which the detector did not |
| Did maintenance matter? | Yes: it removed the rule | No: the wave was over before a step that had seen it could end |

*"At first" means rows 40,000 to 60,000 in SC4, and the first 5,000 rows after the boundary in SC5. The 80.5% count all attacks in that window; 99% of them are DDoS. The counts in this table that Chapter 6 does not give were taken from the recorded runs and the stream.*

This is why the question "do rules help?" has no general answer here. A rule that was learned from old traffic has a definite opinion about new traffic, and no knowledge of it. A detector that learns rows as they come has the same weakness for a while, and then corrects it.

### 7.6.3 The weight changed the results most

Of all design choices that were varied, the weight between detector and rules changed the result most (§6.14.1). At 0.9, no cost of stale rules could be told from zero in these streams, and no gain of maintenance either. But then the rules have hardly any influence left, and their coverage does not show it (§7.5.2). This much follows from the definitions: **a rule that can overturn decisions can overturn right ones.** What can be chosen is how much of one is accepted for the other.

### 7.6.4 The expectation about the states of rules

The registered expectation was that copied rules help on rows where the rule is *valid but unfaithful*: right, and at odds with the detector. Such rules appeared in SC5 only, in 13 of 40 seeds with frozen rules. These are the 13 seeds of the event above. The 83 net corrected decisions per 1,000 rows (Table 6.48) are the trace of this one wave, seen in 13 training runs. They are not evidence about rules of this kind in general.

For benign rules, the rarity of this state is built into the bars. A valid benign rule is right on at least 98% of its rows. If it is also unfaithful, it disagrees with the detector on more than 10% of them, and then the detector must be wrong on about 8% or more. A detector as good as the ones in this study is hardly ever that bad on ordinary traffic.

**The second half of the expectation was not borne out.** Rules learned from the labels were expected to help more, because they do not inherit the errors of the detector. This was not seen, in estimates from 10 seeds that show no difference in either direction. A likely reason is that detector and labels agree on nearly all training rows, so that both ways start from similar rules. It was not tested.

### 7.6.5 How this fits what is known

The closest precedent that we found points the other way. In the spam filter studied by Cormack and Lynam (2007), frozen hand-written rules improved an adaptive learner over eight months of one person's mail, from 1.74% error to 1.24%. Four differences could account for this. None was tested here.

**Table 7.5 — Why frozen rules helped a spam filter and not this detector: possible reasons**

| | Spam filter (Cormack and Lynam, 2007) | This study |
|---|---|---|
| Who made the rules | People, independently of the learner | An algorithm, from the same training data as the detector |
| How rules and learner are combined | Scores are added up | A weighted average; often one strong rule for most of the traffic |
| Strength of the learner | 1.74% error, the third lowest of six learning filters. It still made errors to be corrected | MCC of 0.96 to 1.00 after the change: little room |
| Labels | At once | 5,000 rows late |

The third row may matter. A detector that is nearly perfect cannot be helped much, but it can be hurt. DeepWeave (Saad et al., 2026) reports large gains from rules for a detector with only 50 labelled examples per kind of attack: with several ways of combining the two on two of its three kinds of input, with smaller gains and also losses on the third. The rules had been drawn from a larger labelled pool. Rules may have their place where the detector is weak, and this study did not have a weak detector.

---

## 7.7 What was not expected

**Table 7.6 — Surprises, and what became of them**

| What was surprising | What was done about it | What remains |
|---|---|---|
| The effect in SC4 is not one effect but two groups of seeds | All values shown (Figure 6.13); reason sought (exploratory) | The threshold fits the division in SC4 on both versions of the data. It does not fit every scenario, and the largest cost, in SC7, arose without a veto |
| In SC7, built like SC4, no cost was shown | Six other attacks had been planned for this question | Two of them cost as much as in SC4, two others 0.01 to 0.02. It depends on the attack, and on whether old rules cover it (exploratory) |
| The drift signal led to maintenance in 2 of 40 seeds in SC3, and never in SC6 | The rule for "not evaluable" had been fixed in advance | Five of the seven hypotheses have no answer in these two scenarios |
| The direction of the small results in SC1 and SC3 turns round on corrected data | Both versions reported side by side | Nothing should be built on differences of 0.002 MCC in these data |
| Maintenance made the rule layer slightly less valid in SC5 | Reported in §6.11.1 | New rules can pass the test and fail later. A test is no guarantee |
| A simple adaptive random forest was better in SC4 than the study's detector, and better than the hybrid with maintained rules | Reported in §§6.8.4 and 6.16 | Whether this comes from learning row by row or from the kind of model is open |
| Judged without a threshold, the hybrid's deficit grew after the change in every scenario, and maintenance reduced it in none | Reported in §6.11.3 | The gain lies in decisions, not in the order of suspicion |

The last row needs emphasis, because it limits the main result. Someone who sorts alerts by score and works from the top would have noticed no benefit from the maintenance.

---

## 7.8 What it means for practice

**These are suggestions from an experiment, not tested advice.** Six of the seven streams were built, all attacks were staged, and only one form of rules and of combination was studied.

**Figure 7.5 — Questions to ask about a hybrid detector before trusting its rules**

```mermaid
flowchart TD
    Q1{"Is detection<br/>the only aim?"} -- Yes --> R1["Leave the rules out.<br/>They did not surpass the<br/>detector reliably"]
    Q1 -- "No, decisions<br/>must be readable" --> Q2{"Calculate: with this weight<br/>and threshold, can the detector<br/>ever overrule a confident rule?"}
    Q2 -- No --> R2["The rule has a veto.<br/>Accept it knowingly,<br/>or change the weight"]
    Q2 -- Yes --> Q3{"How often would<br/>it do so?"}
    Q3 -- "Nearly always" --> R3["The rules are commentary.<br/>Do not report coverage<br/>as if they decided"]
    Q3 -- "Sometimes" --> Q4{"Does one benign rule<br/>cover much of the traffic?"}
    R2 --> Q4
    Q4 -- Yes --> R4["Check this rule first,<br/>against labels of the newest attacks"]
    Q4 -- No --> R5["Check all rules<br/>on a schedule"]
```

1. **Work out who has the last word** (a calculation, valid for a score like the one of §4.3.4). For such a weighted average, a fully confident benign rule has a veto if the threshold is above the weight of the detector. For an attack rule, the mirror image holds: a veto if the threshold is not above one minus this weight. The value changes whenever the detector is trained anew.
2. **Look at the large benign rules first** (exploratory, SC4). In SC4, the rule that failed called most of the traffic benign, and agreed with the detector in more than nine rows out of ten. In SC1 it was attack rules that did the harm.
3. **Check rules against labels, and by kind of attack.** Agreement with the detector did not reveal the bad rule. A new attack of 2.5% of the traffic hardly moves an overall figure.
4. **When a rule has failed, withdraw it, then look for a better one** (SC4 only). There, withdrawing restored detection, and adding kept the coverage. In SC2 adding contributed more, and building the whole layer anew did as well on average.
5. **Signal or schedule made little difference to detection.** The means differed by at most 0.004 MCC where this could be tested. In four of the six constructed streams the signal took two steps and the schedule four; in the two others the signal hardly ever or never led to maintenance. A monitor of the inputs alone missed both changes that mattered.
6. **Test new rules on data that did not produce them.** Without a test, the gain shrank in SC4 and SC1.
7. **Budget for labels, not for computing.** The decisions about rules took fractions of a second, and the calculations behind them less than half a minute per stream. By design, each step used 20,000 labelled flows: 10,000 to build new rules, and the next 10,000 to test them. How few would do was examined only down to half of this (§6.14.6).

---

## 7.9 What it means for research

**Table 7.7 — Lessons for the study of hybrid detectors and of drift**

| Lesson | Seen in | Suggestion |
|---|---|---|
| The weight alone does not describe a fusion | The threshold decided which side had a veto (exploratory) | Report weight *and* threshold, per run |
| A mean over seeds can describe no run at all | SC4: two groups, 0.11 and 0 | Show the values of all seeds |
| More seeds do not replace more streams | SC5: 40 seeds showed an advantage, eight further samples did not confirm it | Spend computing time on other traffic before other seeds |
| A result for "a new attack" is a result for that attack | SC7: a cost from −0.004 to +0.113 with seven attacks | Vary the attack |
| Errors in a dataset can turn the sign of a small effect | SC1 and SC3 on corrected data | Repeat on corrected data; set a smallest effect that matters |
| Coverage can stay high while influence is gone | λ = 0.9 | Report how often the rule decided |
| A bar for agreement must fit the share of attacks | Fidelity of benign rules | Set bars by class |
| Frozen comparison arms and a fixed history of the detector keep causes apart | All comparisons of arms | The design can be reused; it is public, with its code |

The third row deserves a comment on the method. In machine learning, results are often supported by repeated training on the same data, with only the starting values varied (Bouthillier et al., 2021). In SC5, such a repetition gave an interval that clearly excluded zero, and it was right about what it measured: on this stream, the hybrid was ahead. It said nothing about the next stream. The study had planned the further streams for just this reason (protocol §11.7), and they changed the conclusion.

---

## 7.10 Threats to validity, revisited

Table 4.80 listed the threats before any outcome of this study was seen. Table 7.8 says what became of each. Table 7.9 adds those that came up later, in the audit of the data, during implementation, and in the results.

**Table 7.8 — The threats of Table 4.80 after the results**

| Threat | What happened | Weight now |
|---|---|---|
| Rule effects confounded with detector differences | All arms of a seed share one recorded detector; checked in every run | Removed |
| Timing confounded with the volume of maintenance | It happened: two steps at most by signal, four by schedule. The planned comparison at equal numbers was empty in the constructed streams | **Open.** H3 compares policies, not equal amounts of work |
| Timing by signal coincides with detector updates | As designed; M-lag shows that waiting costs 0.003 to 0.009 where rules do harm | Stated with RQ3 |
| Shapley credit tilted toward withdrawal by the structure of the operations | In SC2 the credit went to adding, so the tilt does not decide the result. In coverage, the opposite order is partly by construction | Small |
| Coverage is not comprehension | Unchanged. In addition, coverage is not influence (§7.5.2) | **Open** |
| Validity needs complete, correct, late labels | Assumption of the study, not tested | **Open** |
| MCSC could hide which class drives a change | Parts reported in the result files | Small |
| Too few seeds after correction | 40 seeds; no scenario needed more | Removed for effects of 0.03 MCC; smaller ones may be missed |
| Several families of tests | Error rates stated with the results | Stated |
| The CIC-IDS2017 streams share one network and one week | SC6 and SC7 add a second network from the same makers. The cost of SC4 was not found again with the planned attack, but with four of six others, two of them as large as in SC4 | **Open.** No claim beyond these streams |
| No recorded stream with a large, lasting change | SC5 is calm, as feared. H1 was not shown there | **Open.** The central question has no answer yet for traffic in its own order |
| Scripted attacks that are easy to recognise | Seen in SC6 and SC7, where the detector is nearly perfect and differences are a few rows in 80,000. With other attacks, SC7 did show large costs | **Open.** As planned, two of the seven scenarios showed hardly any movement |
| Errors in labels and features of CIC-IDS2017 | All tests repeated on corrected data: SC2 stands. SC4 keeps its direction, but cost and gain rest there on 5 of 40 seeds. SC1 and SC3 do not stand | Handled for SC2; in part for SC4 |
| One stream per scenario | Eight further streams: they confirmed none of the four results of SC5, and two of SC7, both on coverage | Handled for SC5 and SC7, and in part for SC6, where the rules were mostly not maintained; **open** for SC1 to SC4 |
| The unseen attack is one of many | Nine others tried: cost with every one in SC4, with some in SC7 | Handled, as estimates |
| SC5's attacks were staged, from five machines | Unchanged | Stated |
| SC5's labelling rule was inferred | No contradiction found by the author in the paper | Small |
| A test returns a number although nothing was maintained | It happened in SC3 and SC6, and was reported as "not evaluable" | Removed |
| One class of rules and one fusion | Unchanged. The mechanism of §7.2.2 is tied to weighted averaging | **Open** |
| Different thresholds between arms | One threshold for all; chosen again per arm as a check, with the same picture | Removed |
| A schedule that happens to fit the drift | Random phase per seed | Removed |
| Small rules lose "valid" for lack of rows | Undecided rules shown apart: up to 28% of the pairs after the change (SC5) | Stated |
| Complete labels are kinder than practice | Unchanged | **Open** |
| Definitional truths sold as findings | Marked where they occur (§§7.2.3, 7.5.2, 7.6.4) | Handled |
| Framing chosen after the results | The headline sentences were selected by the frozen program; explanations found later are marked exploratory | Handled |

**Table 7.9 — Threats that came up later**

| Threat | Source | Consequence |
|---|---|---|
| Hypotheses, margin and several settings were shaped by an earlier project on CIC-IDS2017, and this had not been said | Check of all claims before publication | Disclosed in §4.13.3. SC2 to SC7 are new streams, so their tests stand. The settings are not independent of the dataset of SC1 to SC4; equal weight had been chosen there because the hybrid did best with it |
| Many stream rows repeat training rows in all features except the times (41% to 93% in the constructed streams, 79% to 96% in SC5, by class) | Audit of the data | High scores are partly recognition. Without these rows, effects in SC2 and SC4 are *larger* (§6.15.4), so repetition did not create them |
| SC1 mixes numbers written with different precision | Audit | Bears on SC1 (and on one of the two streams of the early check). SC1 is exploratory and turned round on corrected data |
| Design, program, analysis and text were made with one AI assistant, which also reviewed them | `docs/design-review.md`, §5.15 | Fresh readings found many faults, but may share blind spots. **No independent person has checked the work.** Data, code and results are public so that someone can |
| Whoever runs the study can break the seal | §5.15 | Fingerprints were published before the results were read. This shows that nothing was changed later. It cannot show that nobody looked, since the files were compressed, not encrypted |
| The explanation by the threshold was found after the results | §6.19 | It fits a second version of the data, but needs a study that fixes it in advance |
| The synthesis rests on six scenarios that differ strongly | §6.19.4 | Its intervals are wide, and in some lines misleadingly narrow. It carries no claim except that on H3, which is not adjusted |

**Figure 7.6 — The threats that remain, by what they limit (author's judgement)**

```mermaid
flowchart LR
    subgraph A["Limit how far the results reach"]
        A1["Built streams,<br/>staged attacks"]
        A2["One recorded stream,<br/>and a calm one"]
        A3["One kind of rule,<br/>one way to combine"]
    end
    subgraph B["Limit what the words mean"]
        B1["Coverage is neither<br/>influence nor understanding"]
        B2["Labels complete<br/>and correct"]
    end
    subgraph C["Limit how sure one can be"]
        C1["No independent<br/>check by a person"]
        C2["Explanation found<br/>after the results"]
        C3["Chance of a false claim<br/>over six scenarios"]
    end
```

---

## 7.11 What would be done differently

A study teaches its author how it should have been planned. Five changes would come first.

1. **Fix who has the last word.** Equal weight was taken over from the earlier project (§4.13.3). It is also the point where the power of the rules flips with the threshold, which was known as arithmetic and not used in the design. A better design would set the reach of a rule directly, for example "a rule can overrule the detector up to a probability of 0.8", and derive the weight from it.
2. **Fewer seeds, more streams.** Forty seeds on one stream measured the chance of training very exactly. Eight streams with five seeds told more about the question. For SC1 to SC4 the data did not allow it (protocol §11.7).
3. **A check that old rules cover the change.** In SC7, no old rule covered the planned attack, and no cost was shown; with other attacks the cost reached 0.113 (exploratory). Whether the initial rules cover the changed rows could have been checked before the freeze, without looking at the arms.
4. **Match the work, not only its limit.** A schedule with as many steps as the signal took would have answered RQ3 more sharply. (An early draft had such an arm. It was dropped because in an earlier project the signal had always used all its steps, §4.13.3.) In a paired design this is possible without looking ahead, by taking the number from another seed.
5. **Run the single operations at other weights.** This would have tested the idea of §7.3.3.

None of this was changed after the results were known. The design, the program and the analysis are those that were frozen in advance.

---

## 7.12 Summary

Leaving the rules as they were cost detection in two of six confirmatory scenarios, in the clearer one in about half of the runs. Maintenance won back about two thirds of the cost in SC2 and nearly all of it in SC4, by adding or by withdrawing rules, but the hybrid stayed behind the detector alone. A drift signal and a fixed schedule were equivalent in detection where this could be tested, with mean differences of at most 0.004 MCC. The repair lowered rule coverage: deeply and for a time in SC4, a little and to the end of the stream in SC2. The hybrid was ahead of the detector alone only on the recorded stream, with or without maintenance, and the further samples did not confirm it.

Two things stand beside these results. An explanation that fits SC4, found afterwards, is that the threshold of a run decides whether the detector can overrule its rules. And by calculation, the weight, the threshold and the confidence of a rule together fix how far it can overrule the detector, while coverage, the measure of transparency used here, does not show it.

Chapter 8 draws the conclusion.
