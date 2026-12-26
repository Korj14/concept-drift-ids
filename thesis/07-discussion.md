# Chapter 7 — Discussion

> **Manuscript status.** Complete as of 26 December 2026 (Stage 7). This chapter interprets the results of [Chapter 6](06-results.md). It contains no new test. Where it uses an analysis that was made after the results had been seen, it says *exploratory*. No independent person has reviewed it.

> **What goes with every result in this chapter.** Within one scenario, the chance of at least one false claim is at most 0.05 per family of tests and 0.10 over both; counted with the direction labels it is 0.06, 0.075 and 0.135 (§4.12). The tests of single scenarios are not adjusted across scenarios: the chance of at least one false claim over the six confirmatory ones could reach 0.81. Results of the synthesis are not adjusted either. All results assume that labels are complete, correct, and released after a fixed delay.

Chapter 6 reported what was measured. This chapter asks what it means. It answers the five questions one by one (§§7.2–7.6), sets out what was not expected (§7.7), draws consequences for practice and for research (§§7.8–7.9), and returns to the threats to validity that were listed before any outcome was seen (§7.10).

---

## 7.1 The findings in brief

**Table 7.1 — What was expected, and what was found**

| Question | Expected from the literature (Table 1.15) | Found | Did the expectation hold? |
|---|---|---|---|
| **RQ1.** Does staleness cost detection? | A positive cost | A cost in two of six confirmatory scenarios: 0.024 MCC in SC2 and 0.062 in SC4. Not shown in the other four. No general statement over all of them | In part. The cost exists, but it is an exception that needs certain conditions |
| **RQ2.** Which operations recover it? | None registered; prior ablations lean to learning over removing | Adding when a known attack changed (SC2), withdrawing when a new attack fell under an old rule (SC4) | The mixed evidence of the literature is found again, inside one study |
| **RQ3.** Does a drift signal beat a schedule? | No, or the schedule is at least as good | No benefit as large as 0.03 MCC, in every scenario where it could be tested | Yes |
| **RQ4.** What happens to transparency? | Detection rises, coverage falls | So in SC2 and SC4: lasting but small in SC2, deep but passing in SC4. Elsewhere hardly any movement | Yes where there was something to repair |
| **RQ5.** When do rules help? | Sign open. Copied rules only where they are right and disagree with the detector; rules learned from labels more often | The hybrid with maintenance stayed behind the detector in SC2, SC3 and SC4 (in SC3 the rules were hardly ever maintained), and was ahead in SC5, which further streams did not confirm. Rules learned from labels were not shown to help more | In part. The second half was not borne out, by estimates from 10 seeds |

One chain of events explains most of this table. Figure 7.1 draws it. The upper half was measured. The two conditions in the middle come from analyses made after the results had been seen (§6.19), and are therefore a proposal, not a finding.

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
    F -- "No, the rule has a veto" --> H["The new attack stays<br/>unseen until the rule<br/>is withdrawn or replaced"]
    H --> I["Maintenance wins back<br/>most of the loss"]
    classDef good fill:#e6f4ea,stroke:#137333,color:#202124
    classDef bad fill:#fdecea,stroke:#c5221f,color:#202124
    class E,G,I good
    class H bad
```

The most important sentence of the thesis follows from this picture. It is an explanation of the results, and has not been tested itself: **a stale rule does harm where it still has the last word about something that has changed.** Being old is not enough. Being wrong is not enough either, if the detector can overrule it.

The same mechanism can also help. In SC5, an attack that was in no training row fell under an old rule as well, and this rule happened to say "attack". Where the detector failed to recognise it, the rule did (§7.6.2). **An old rule goes on deciding about new traffic, whichever side of the rule this traffic happens to fall on.** In SC4 it was the wrong side, in SC5 the right one. Nothing in the rule tells which.

---

## 7.2 RQ1: What does staleness cost?

> *How do the rule layer's validity, and its fidelity to the adapting detector, decay rule by rule under concept drift with delayed labels, and what does stale symbolic authority cost relative to the same adaptive detector alone?*

### 7.2.1 The answer

**Outside SC5, most rules did not go stale, and where they did not, no cost was shown.** In SC3, SC6 and SC7, no frozen rule was ever found invalid, although the traffic had changed. A cost of staleness was shown in two of the six confirmatory scenarios. In both, an old rule covered much or nearly all of an attack that was new or had changed, and called it benign (the reason is exploratory, §6.19.1).

Judged without a threshold, by how well the traffic is ordered by suspicion, a small cost of stale rules appears in all scenarios (0.0001 to 0.008, §6.11.3). It is an estimate, and maintenance did not win it back.

**Where it cost something, it cost a lot, and in part of the runs only.** In SC4 the loss is 0.11 MCC in about half of the seeds, and close to zero in most others. In the seeds with a loss, frozen rules let practically every flow of the new attack pass, from the change to the end of the stream. The detector alone catches 99% of them after its updates.

The size of the mean, 0.062, is therefore a product of the design as much as of nature. The new attack is a quarter of all attacks, because the scenario was built so (§4.9). By the explanation of the next section, the rule had the last word in 22 of 40 seeds, because the threshold came out so. On the corrected version of the data it had it in 4 of 40, and the mean cost is 0.020. A reader should carry away the *mechanism* and the *condition*, not the number.

### 7.2.2 Who has the last word (exploratory)

Why did the same rules cost nothing in some seeds, and everything in others? The seeds see the same rows, and their rules say the same about the new attack. The difference that fits, in SC4 and less sharply in SC2, is the decision threshold τ.

**Figure 7.2 — The last word: what the detector needs to overrule a rule, and what happened in SC4 (left: calculated; right: exploratory, 40 seeds for each version of the data)**

![Two charts. Left: the probability the detector needs in order to overrule a fully confident benign rule rises with the threshold and reaches 1 at a threshold of 0.5, 0.7 or 0.9, depending on the weight of the detector. Right: the share of the new attack that is caught late in the stream with frozen rules, against the threshold of the seed. Below 0.5 nearly all marks lie near 98 percent, from 0.5 on all lie at zero](figures/disc-last-word.svg)

*Right: from 20,000 rows after the change. One mark at 0.49 lies at 67%, and one at 0.48 at zero.*

The left side of the figure is arithmetic. With equal weights, a fully confident benign rule can be overruled only if the detector's probability is at least 2τ. From τ = 0.5 on, that is impossible. The right side shows the runs. The division at 0.5 is almost perfect, on both versions of the data.

Three things follow.

1. **"Equal weight" is not a compromise.** With equal weights, a fully confident rule of one kind always has a veto: the benign rule if τ is 0.5 or more, the attack rule if τ is 0.5 or less. Which one it is, is decided by a number that nobody chooses with this in mind.
2. **The system can switch from harmless to harmful without any change in its rules.** A detector that is trained anew, with a slightly different threshold, may give its old rules a power that they did not have before.
3. **It can be checked in advance.** Nothing has to be measured. The threshold, the weight and the confidence of the rule are enough (§7.8). Real rules are slightly less than fully confident. Close to the dividing line, a detector that is almost certain can therefore still overrule them.

The first half of this was foreseen. The design says that benign rules hold strong authority, and that a stale one can hide attacks that the detector sees (§4.3.4). Table 3.14 gives the reach of a rule at each weight, for a threshold of 0.5. What had not been seen is that the threshold of each seed decides which side has the last word, and that this would divide the seeds so sharply.

The explanation has limits. It was found by looking at the results. The threshold was not assigned by chance, so seeds with a high one may differ in other ways too. In SC3 it explains nothing, and in SC5 the few seeds with a high threshold gained from their rules. In SC2, seeds without a veto lost something too (0.006). In SC7 every seed lies exactly on the dividing line, at 0.50, and there the outcome depended on the attack: old rules called two of them benign without exception, and one was mostly caught (DDoS-LOIC-UDP, 94.7%) and the other mostly missed (botnet, 13.7%) (§§6.19.1, 6.19.2).

### 7.2.3 Agreement with the detector did not reveal the bad rule

In SC4, the failed rules agreed with the detector in more than nine rows out of ten. By the measure of fidelity they looked healthy.

The reason is simple arithmetic, and it is a weakness of the measure as this study set it. The new attack makes up 2.5% of all rows. A benign rule that covers nearly all benign rows and the whole new attack is wrong on fewer than 3 of 100 rows. A detector that has learned the attack perfectly will disagree with it on just these rows. The rule therefore agrees with the detector on about 97% of its rows, far above the bar of 90%. **At this share of attacks, a fidelity bar of 90% could not have found the fault.**

The study had seen this problem for validity. A bar of 80% cannot find a bad benign rule when nine tenths of the traffic is benign, so benign rules got a bar of 98% (§4.7). It did not carry the thought over to fidelity, which kept one bar for both classes. The maintenance was not harmed by this, since a rule fails if *either* test fails, and the test against the labels worked. But the shares of "faithful" and "unfaithful" benign rules in §6.11.1 say little, and should be read with this in mind.

The consequence goes beyond this study. To watch whether explanations still agree with the model, without labels, is attractive and cheap. For a benign rule in traffic with few attacks, a high rate of agreement is what one gets even when the rule hides an attack.

### 7.2.4 How this fits what is known

- *Rules lose their use quickly in production.* Vermeer et al. (2022) found that the newest rules bring the most incidents, and that within several weeks a rule brings fewer. They measured activity. This study measured whether rules are right, and found most of them right to the end. The two do not contradict each other. A rule can fall silent and still be correct.
- *Decay is uneven.* In LUCID, a tree that tells types of devices apart, some leaves kept an accuracy of 0.93 while the traffic drifted, and the others fell to 0.60 (Lee et al., 2026). The stable leaves had been selected for their accuracy, so part of the contrast may come from that. Unevenness appears here too. On average, one failed rule per seed was enough for the whole loss in SC4, because it covered most of the traffic.
- *Coarse rules hide errors.* Qi et al. (2026) describe a rule table in which an early, wide rule went on serving later flows, until the detection rate fell to zero while the overall error looked small. SC4 shows the same pattern in a hybrid with an adapting detector: false alarms hardly moved, and one kind of attack disappeared from sight in about half of the runs.
- *Rules may stop helping under a shift.* This was said for a neural network with a built-in rule by Seo et al. (2021), who made the strength of the rule adjustable for this reason. The results on the weight λ (§7.6.3) point the same way.

---

## 7.3 RQ2: Which operations recover the cost?

> *Which lifecycle operations (addition and refinement, demotion and retirement, reactivation, confidence refresh) recover that cost, as established by counterfactual operator knockouts against a frozen-rule arm?*

### 7.3.1 The answer

**Two of the four operations do the work: adding and withdrawing. Which of them did more was not the same in both scenarios.** In SC2, where a known attack changed, adding and refining contributed more. In SC4, where a new attack fell under an old rule, withdrawing did. Refreshing the confidence of rules contributed little, and reactivating old ones nothing worth mentioning in detection. On the corrected data of SC4, however, refreshing contributed as much as either of the two.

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

The literature is divided (§2.11). Where removing and learning were ablated side by side, removing mostly contributed less: in the case base of Delany and Bridge (2007), nearly all of the improvement came with adding, and in the continual learner of Zhang et al. (2025) forgetting mattered less than selection. In signature sets and fraud rules, removing alone brought clear gains (Díaz-Verdejo et al., 2022; Aparício et al., 2020), but was not compared with adding.

Section 2.11 recorded an idea that could reconcile the two, and called it untested: *removing matters most where old knowledge has hard authority, and hardly at all where it is weighted down softly.* The results fit this idea in three points and leave it open in one.

- In SC4 the failed rule had hard authority in about half of the seeds, and withdrawing contributed most.
- On the corrected data, where few seeds gave the rule a veto (exploratory), the lead of withdrawing nearly vanished.
- With a weight of 0.9 for the detector, stale rules cost nothing that could be told from zero, and maintenance as a whole gained nothing that could be told from zero.
- SC2 does not fit. Withdrawing contributed less there, although the cost also lay mostly in the seeds with a veto (exploratory). One difference is that the old benign rules covered only 40% of the changed attack in SC2, and nearly all of the new one in SC4.

The idea was not tested directly, since the single operations were run at equal weights only. It is a good candidate for a study of its own.

**Reactivation** deserves a word of defence. Its value could hardly show here. No constructed scenario brings an old state of the traffic back, a rule can return only after it has been withdrawn, and a rule that is learned again counts as an addition (§4.6). In SC5, the natural stream, reactivating returned 0.027 of correct rule coverage. The study says nothing against keeping withdrawn rules on file.

### 7.3.4 Is the whole apparatus worth it?

A sober comparison belongs here. Throwing all rules away at each step and building new ones was not shown to detect worse than the careful maintenance of single rules, on average over four scenarios (+0.001 MCC, interval from −0.003 to +0.006, not adjusted). The single scenarios point in different directions: careful maintenance was better by 0.006 in SC5 and worse by 0.001 in SC2. What it kept in most scenarios is more coverage, and more rules that stay the same from step to step.

Whoever maintains rules one by one should therefore do so for the sake of the rules: to keep a history of each, to change little at a time, to let people get used to them. The study gives no reason to do it for the sake of detection.

---

## 7.4 RQ3: Is a drift signal worth more than a schedule?

> *Does a drift signal add value over a budget-matched schedule for maintaining a rule layer, as distinct from retraining a model?*

### 7.4.1 The answer

**Not in detection, by any amount that matters.** Any difference was smaller than 0.03 MCC in each of the five scenarios where the question could be tested, and in the synthesis (not adjusted). This is the most uniform result of the study.

It needs three remarks, or it says more than it should.

1. **In SC5 and SC7 the equivalence is trivial.** Maintenance showed no measurable gain there, and two arms without a gain say little about the best time to maintain. The question has weight only in SC2 and SC4, and in the exploratory SC1.
2. **The two did not do the same amount of work.** The design matched the upper limit of steps, not their number. In the constructed streams the signal led to two steps at most, the schedule to four. The signal stayed within the margin with about half of the maintenance.
3. **In SC4 the signal kept more correct rule coverage** (+0.063). This is the one place where it was better by more than the margin allows. In SC7 a small advantage was established as well (+0.018), below the margin of 0.05. The result of SC4 is not covered by the adjustment over the scenarios, and with corrected data it falls inside the margin.

### 7.4.2 How this fits what is known

For the retraining of models, the question has often been asked. Of 23 studies with a verdict, six favour the schedule, six find about the same quality with fewer updates for the trigger, and three favour the trigger. Five are mixed, and in three a learned controller did best (§2.9). The result of this study belongs to the second group. It comes close to Molina-Coronado et al. (2023), who found no significant difference for malware detectors, and 75% fewer retrainings with a trigger.

A possible reason, which this study did not test, is the one proposed for models: when labels are late, the signal is late, and it loses the advantage that it could have (Ceschin et al., 2024). In SC4, the new attack went almost unseen for 20,000 rows, with or without rules, because the detector itself had to wait for labels and then for enough rows to learn from. As long as the detector does not know an attack either, taking a rule away cannot help. (A method that learns row by row did somewhat better on this stream, §6.16.)

### 7.4.3 Not every signal will do

The label-free signal is the clearest negative result here. It watches the inputs and needs no labels. In SC2 and SC4, where only attacks changed, it never fired, and the whole gain of maintenance was lost. It fired where benign traffic changed. In SC1 and SC5 its estimated gain was about that of the signal from the errors. In SC3 there was no shown cost to repair.

This agrees with Pacheco and Pedroso (2026), in whose data the features that shifted most were not those whose meaning had changed. The cause here is plain. Attacks are a tenth of the traffic, and the changed ones a fortieth. A monitor of all inputs hardly sees them. It would be wrong to conclude that watching inputs is useless. In SC7 the same monitor did fire on a new attack. But it cannot be the only guard.

---

## 7.5 RQ4: What does maintenance do to transparency?

> *How does maintenance move the hybrid along its accuracy–transparency trade-off over time?*

### 7.5.1 The answer

**More detection was bought with less coverage, where there was something to buy.** In SC4 the share of rows on which rules had a say fell from 97% to about 25% for some 15,000 rows, and then returned to about 95%. Over the whole region after the change, this is a loss of 15 points. In SC2 the average loss was 5 points, and it did not go away: coverage fell to about 90% after 35,000 rows and stayed there to the end of the stream. Elsewhere, coverage moved by 2 points at most.

The price thus took two forms. In SC4 it was a deep *dip*: the rule layer withdrew from a region where it had failed, left it to the detector, and came back with new rules once there was enough evidence. In SC2 it was small and lasting: for part of the rows, no new rule passed the test in the time that was observed. The static studies from which the measure of coverage comes (Wang and Lin, 2021; Frost et al., 2024) cannot show this, because they have no time axis.

In SC5 the trade was a bad one: coverage fell by 2 points and no gain in detection was shown.

### 7.5.2 Coverage does not say who decided

**Figure 7.4 — What stale rules cost, and what the coverage shows, by the weight of the detector (after the change; 40 seeds; left with 95% intervals)**

![Two line charts over the weights 0.5, 0.7 and 0.9. Left: the cost of stale rules falls to a quarter (SC2) or a third (SC4) at 0.7, and to values that cannot be told from zero at 0.9. Right: the share of rows that rules decide stays at 97 percent at every weight](figures/disc-weight.svg)

This figure is the main warning of the chapter. As the weight of the detector grows, the influence of the rules all but disappears. Their coverage stays at 97%. **A hybrid can report that "97% of its decisions are covered by readable rules" while the rules change next to nothing.** The rule that is shown to the reader is then a comment on a decision that something else has made.

It holds at equal weights too. There, maintained rules had a say on 82% to 98.5% of the rows after the change, and changed at most 0.24% of the decisions (Table 6.47). Part of this is intended: a rule may only decide after a test for agreement with the detector.

This follows from the definition of coverage, and is no discovery. It is worth saying all the same, since coverage is a common measure of transparency for hybrids of rules and a black box (§2.10). In designs where the rule *does* decide the rows it covers, as in Wang and Lin (2021), the two coincide. With a weighted average they do not. A hybrid of this kind should report a second number beside its coverage, as the protocol of this study asked for (§4.11): the share of rows on which the decision would have been different without the rule. Useful too, but not measured here, would be the share on which the rule would have prevailed if the detector had disagreed.

### 7.5.3 What was not measured

Coverage is a property of the system. Whether a person understands a decision better because a rule is shown, whether they trust it more, and whether they should, was not asked. Nothing in this thesis supports a statement about people.

---

## 7.6 RQ5: When do rules help rather than harm?

> *Under what conditions does fused rule authority help rather than harm the adaptive detector?*

### 7.6.1 The answer

**In this study, rarely.** Even with maintenance, the hybrid stayed behind the detector alone in SC2 and SC4, by 0.010 and 0.004 MCC. In SC3 it was behind by 0.002, but there the signal led to almost no maintenance, so this describes rules that were not maintained; on the corrected data this small deficit becomes a small gain. To give an idea of the size: the largest of these losses, in SC2, corresponds to about 130 more missed attacks among 8,000, and 14 more false alarms among 72,000 benign flows. It was ahead in SC5, the natural stream, by 0.005. Eight further samples from the same recording did not confirm this (+0.001, interval from −0.001 to +0.003).

Where rules did help, they helped as a *safety net* (§7.6.2). Two other observations look like support for this, and are not. The advantage in SC5 was smaller when labels came at once (0.0003 instead of 0.0044, 10 seeds), but it was also smaller when they came later (0.0018), and neither change is established. And it was larger, 0.026, on the rows that the detector had not met in training, but four fifths of the attacks among these rows belong to the same single event.

**Table 7.3 — Conditions under which rules helped or harmed (summary of §§6.13–6.15, 6.19)**

| Condition | Effect of rules on the detector | Kind of evidence |
|---|---|---|
| An old benign rule covers a new or changed attack | Harm, up to 0.11 MCC in the seeds with a veto | Cost: tested. Condition: exploratory |
| The rule can be overruled: more weight for the detector; for a benign rule also a low threshold, for an attack rule a high one | Little or no harm. Whether help is lost as well was not established | Planned factor, estimate; threshold exploratory |
| An old attack rule covers a new attack that the detector misses | Help, for as long as the detector misses it | One event in SC5; exploratory |
| Labels arrive at once, or later | No difference established in SC5 | Planned factor, 10 seeds |
| Rules are learned from labels instead of copied from the detector | No clear difference | Planned factor, 10 seeds |
| A larger detector of another kind | Much the same picture: a cost in SC4, not established in SC2 | Planned factor, 10 seeds |
| Rows unlike any training row | In SC2 and SC4 more harm by stale rules. In SC5 more help, mostly in one event | Planned estimate |

### 7.6.2 The one time when rules helped (exploratory)

The help in SC5 can be traced to a single event. Right after the boundary, a wave of 6,245 DDoS flows begins, an attack that is in no training row. In 27 of 40 seeds, the detector recognised it at once. In the other 13, it caught only 80.5% of the attacks in the first window. In all 40 seeds, the old rules called every flow of the wave an attack, and the hybrid caught them all (§6.19.3).

Put beside SC4, this gives a natural experiment in luck.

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

### 7.6.3 The weight matters more than anything else

Of all design choices that were varied, the weight between detector and rules changed the result most (§6.14.1). This is good news and bad news. At 0.9, the danger of stale rules is gone, and so is the reason to maintain them. But then the rules have no influence left either, and the transparency they offer is only apparent (§7.5.2). **One cannot have rules that decide and rules that cannot do harm.** What can be chosen is how much of one is accepted for the other, and it should be chosen knowingly.

### 7.6.4 The expectation about the states of rules

The registered expectation was that copied rules help on rows where the rule is *valid but unfaithful*: right, and at odds with the detector. Such rules appeared in SC5 only, in 13 of 40 seeds with frozen rules. These are the 13 seeds of the event above. The 83 net corrected decisions per 1,000 rows (Table 6.48) are the trace of this one wave, seen in 13 training runs. They are not evidence about rules of this kind in general.

For benign rules, the rarity of this state is built into the bars. A valid benign rule is right on at least 98% of its rows. If it is also unfaithful, it disagrees with the detector on more than 10% of them, and then the detector must be wrong on about 8% or more. A detector as good as the ones in this study is hardly ever that bad on ordinary traffic.

**The second half of the expectation was not borne out.** Rules learned from the labels were expected to help more, because they do not inherit the errors of the detector. This was not seen, in estimates from 10 seeds that show no difference in either direction. A likely reason is that detector and labels agree on nearly all training rows, so that both ways start from similar rules. It was not tested.

### 7.6.5 How this fits what is known

The closest precedent points the other way. In the spam filter studied by Cormack and Lynam (2007), frozen rules written by experts improved an adaptive learner over eight months, from 1.74% error to 1.24%. Four differences could account for this. None was tested here.

**Table 7.5 — Why frozen rules helped a spam filter and not this detector: possible reasons**

| | Spam filter (Cormack and Lynam, 2007) | This study |
|---|---|---|
| Who made the rules | Experts, independently of the learner | An algorithm, from the same training data as the detector |
| How rules and learner are combined | Scores are added up | A weighted average; often one strong rule for most of the traffic |
| Strength of the learner | 1.74% error. It was among the better filters of its study, but still made errors to be corrected | MCC of 0.96 to 1.00 after the change: little room |
| Labels | At once | 5,000 rows late |

The third row may matter most. A detector that is nearly perfect cannot be helped much, but it can be hurt. DeepWeave (Saad et al., 2026) reports a large gain from rules for a detector with only 50 labelled examples per kind of attack, in one of its settings and with one way of combining the two; the rules had been drawn from a larger labelled pool. Rules may have their place where the detector is weak, and this study did not have a weak detector.

---

## 7.7 What was not expected

**Table 7.6 — Surprises, and what became of them**

| What was surprising | What was done about it | What remains |
|---|---|---|
| The effect in SC4 is not one effect but two groups of seeds | All values shown (Figure 6.13); reason sought (exploratory) | The threshold explains the division in SC4 on both versions of the data. It does not explain every scenario |
| In SC7, built like SC4, no cost was shown | Six other attacks had been planned for this question | Two of them cost as much as in SC4, two others 0.01 to 0.02. It depends on the attack, and on whether old rules cover it (exploratory) |
| The drift signal led to maintenance in 2 of 40 seeds in SC3, and never in SC6 | The rule for "not evaluable" had been fixed in advance | Five of the seven hypotheses have no answer in these two scenarios |
| The direction of the small results in SC1 and SC3 turns round on corrected data | Both versions reported side by side | Nothing should be built on differences of 0.002 MCC in these data |
| Maintenance made the rule layer slightly less valid in SC5 | Reported in §6.11.1 | New rules can pass the test and fail later. A test is no guarantee |
| A simple adaptive random forest was better in SC4 than the study's detector, and better than the hybrid with maintained rules | Reported in §§6.8.4 and 6.16 | Whether this comes from learning row by row or from the kind of model is open |
| Judged without a threshold, stale rules cost a little in every scenario, and maintenance shows no gain in any | Reported in §6.11.3 | The gain lies in decisions, not in the order of suspicion |

The last row needs emphasis, because it limits the headline. Someone who sorts alerts by score and works from the top would have noticed no benefit from the maintenance.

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

1. **Work out who has the last word.** For a weighted average, a fully confident benign rule has a veto if the threshold is at least as high as the weight of the detector. For an attack rule, the mirror image holds: a veto if the threshold is not above one minus this weight. This takes one line of arithmetic and should be repeated whenever the detector is trained anew.
2. **Look after the large benign rules first.** The harm came from single rules that call most of the traffic benign. Such a rule looks excellent by every average.
3. **Check rules against labels, and by kind of attack.** Agreement with the detector did not reveal the bad rule. A new attack of 2.5% of the traffic hardly moves an overall figure.
4. **When a rule has failed, withdraw it, then look for a better one.** In SC4, withdrawing restored detection, and adding brought the coverage back.
5. **A fixed schedule was good enough for detection.** If maintenance or labels are expensive, a signal from the detector's own errors saved about half of the steps in the constructed streams. Do not rely only on a monitor of the inputs.
6. **Test new rules on data that did not produce them.** Without a test, the gain shrank in SC4 and SC1.
7. **Budget for labels, not for computing.** The decisions about rules took fractions of a second, and the calculations behind them less than half a minute per stream. Each step needed 20,000 labelled flows: 10,000 to build new rules, and the next 10,000 to test them.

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

The third row deserves a comment on the method. In machine learning, results are often supported by repeated training on the same data. In SC5, such a repetition gave an interval that clearly excluded zero, and it was right about what it measured: on this stream, the hybrid was ahead. It said nothing about the next stream. The study had planned the further streams for just this reason (protocol §11.7), and they changed the conclusion.

---

## 7.10 Threats to validity, revisited

Table 4.80 listed the threats before any outcome was seen. Table 7.8 says what became of each. Table 7.9 adds those that came up later, in the audit of the data, during implementation, and in the results.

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
| No natural stream with a large, lasting change | SC5 is calm, as feared. H1 was not shown there | **Open.** The central question has no answer yet for natural traffic |
| Scripted attacks that are easy to recognise | Seen in SC6 and SC7, where the detector is nearly perfect and differences are a few rows in 80,000. With other attacks, SC7 did show large costs | **Open.** As planned, two of the seven scenarios showed hardly any movement |
| Errors in labels and features of CIC-IDS2017 | All tests repeated on corrected data: SC2 and SC4 stand, SC1 and SC3 do not | Handled for SC2 and SC4 |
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
| Many stream rows repeat training rows in all features except the times (41% to 93% in the constructed streams, 79% to 96% in SC5, by class) | Audit of the data | High scores are partly recognition. Without these rows, effects in SC2 and SC4 are *larger* (§6.15.4), so repetition did not create them |
| SC1 mixes numbers written with different precision | Audit | Bears on SC1 (and on one of the two streams of the early check). SC1 is exploratory and turned round on corrected data |
| Design, program, analysis and text were made with one AI assistant, which also reviewed them | `docs/design-review.md`, §5.15 | Fresh readings found many faults, but may share blind spots. **No independent person has checked the work.** Data, code and results are public so that someone can |
| Whoever runs the study can break the seal | §5.15 | Fingerprints were published before the results were read. This shows that nothing was changed later; it cannot show that nobody looked |
| The explanation by the threshold was found after the results | §6.19 | It fits a second version of the data, but needs a study that fixes it in advance |
| The synthesis rests on six scenarios that differ strongly | §6.19.4 | Its intervals are wide, and in some lines misleadingly narrow. It carries no claim except that on H3, which is not adjusted |

**Figure 7.6 — The threats that remain, by what they limit (author's judgement)**

```mermaid
flowchart LR
    subgraph A["Limit how far the results reach"]
        A1["Built streams,<br/>staged attacks"]
        A2["One natural stream,<br/>and a calm one"]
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

1. **Fix who has the last word.** Equal weight was chosen as the plainest value. It turned out to be the point where the power of the rules flips with the threshold. A better design would set the reach of a rule directly, for example "a rule can overrule the detector up to a probability of 0.8", and derive the weight from it.
2. **Fewer seeds, more streams.** Forty seeds on one stream measured the chance of training very exactly. Eight streams with five seeds told more about the question. For SC1 to SC4 the data did not allow it (protocol §11.7).
3. **Harder detection.** SC6 and SC7, as planned, were so easy for the detector that hardly any difference could appear. A check of the difficulty before the freeze, without looking at the arms, would have shown this. In SC7 there was a second reason: the old rules did not cover the planned attack (exploratory).
4. **Match the work, not only its limit.** A schedule with as many steps as the signal took would have answered RQ3 more sharply. In a paired design this is possible without looking ahead, by taking the number from another seed.
5. **Run the single operations at other weights.** This would have tested the idea of §7.3.3.

None of this was changed after the results were known. The design, the program and the analysis are those that were frozen in advance.

---

## 7.12 Summary

Stale rules cost detection in two of six confirmatory scenarios, and in the clearest one in about half of the runs. The explanation that fits, found after the results had been seen, is that a rule does harm where it still has the last word about something that has changed. Maintenance repaired most of the damage, by adding or by withdrawing rules. Between a drift signal and a fixed schedule, no difference as large as 0.03 MCC was found. The repair was paid with rule coverage: a deep and passing loss in SC4, a small and lasting one in SC2. Repaired rules did not make the detector better than it is alone, except on the one natural stream, and there the further samples did not confirm it.

The most useful result may be a warning that needs no experiment to be applied: in a weighted average, the weight, the threshold and the confidence of a rule together decide whether it is a partner, a ruler or a commentator, and the usual measure of transparency does not show which.

Chapter 8 draws the conclusion.
