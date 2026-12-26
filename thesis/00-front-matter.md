# Rule-Layer Maintenance in Hybrid Neural–Rule Network Intrusion Detection under Concept Drift

**Author:** Mohammad Al-korj

**Status:** complete draft, 26 December 2026. All eight chapters are written. The study protocol, the program and the analysis were frozen before any outcome of this study was seen (results of an earlier project were known, §4.13.3), and all 1,010 runs passed their verification. The results are reported in [Chapter 6](06-results.md) and published in [`results/`](../results/README.md). [`docs/evidence.md`](../docs/evidence.md) names the evidence for each claim. No independent person has reviewed the design, the program or this text.

**Use of AI.** The literature searches, the design, the program, the analysis, the text of this draft and the reviews of all of them were made with an AI assistant (Claude) under the author's direction. The review has had no independent human check, and the citations were checked by the AI assistant, not by a person. That check covered whether each work found by the search exists as cited and whether it supports the passages citing it; one work (HOIDS, named in 4 passages) could not be read, and for a few others only a part or a later description could be read (see [References](references.md)).

---

## Abstract

**Background.** Machine-learning network intrusion detectors face two persistent problems: their decisions are opaque, and the traffic they classify can change over time (concept drift). One response to opacity is a **hybrid** detector, in which a small layer of short IF–THEN rules shares decision authority with a neural detector. When the neural detector is adapted to drift but its rules are not, the rules may become wrong about the traffic (invalid), and out of step with the detector (unfaithful), while still influencing decisions.

**Gap.** A literature review in seven search rounds, made with an AI assistant, found that every ingredient of such a system has prior work:
- drift-adaptive intrusion detectors;
- evolving rule-based detectors;
- neuro-symbolic detectors, including one whose rules are updated from threat intelligence;
- neural-to-rule distillation;
- validated, versioned rule lifecycles;
- drift-triggered regeneration of rule tables;
- the decay of production signature rules;
- static hybrid models;
- comparisons of triggered and scheduled model retraining.

Within its stated limits, the review found no controlled empirical evidence on how a validated rule layer that shares decision authority with an **adaptive** neural detector goes stale under drift with **delayed labels**, what that staleness costs, which maintenance operations recover it, whether a drift signal adds value over a budget-matched schedule for rule-layer maintenance, how maintenance moves the accuracy–transparency trade-off, and when rule authority helps or harms.

**Method.** The thesis runs a controlled, paired, seed-replicated experiment.
1. **Shared trajectory.** For each scenario and seed, one adaptive neural trajectory is computed and fixed. Rule-layer arms are then scored on it, so within a run, differences between rule-layer arms come from rule maintenance alone.
2. **Arms.** The arms are a neural-only reference, a frozen-rule hybrid, maintenance after a drift signal and on a schedule with the same upper limit of steps, and counterfactual knockouts of four lifecycle operator groups: addition and refinement, demotion and retirement, reactivation, and confidence refresh. An arm that rebuilds the whole rule layer and an adaptive random forest serve as further comparisons.
3. **Outcomes.** Detection (Matthews correlation coefficient) and transparency (rule coverage, and class-balanced correct symbolic coverage) are measured per window, together with per-rule validity against matured labels and per-rule fidelity to the current detector.
4. **Scenarios.** Four controlled drift scenarios on CIC-IDS2017, two of them repeated on CSE-CIC-IDS2018, and one stream sampled in time order from the recording of a production network with staged attacks, APPRAISE. Further streams with other traffic and other attacks show how far each result depends on the choice of the data.
5. **Analysis.** Hypotheses, equivalence margins, multiplicity control, a blinded sample-size re-estimation and the mapping from result patterns to headline claims were all fixed in a public repository before any outcome of this study was seen. An earlier project on one CIC-IDS2017 stream had shaped the design, and its results were known.

**Results.** Labels were assumed complete and correct, and released after a fixed delay. Forty training runs were made per scenario.
1. *Cost of unchanged rules.* Shown in two of six confirmatory scenarios: 0.024 MCC (95% interval 0.013 to 0.034) when a known attack changed, and 0.062 (0.045 to 0.079) when a new attack appeared. The second is about 0.11 in 22 of 40 runs and below 0.01 in 14. On a corrected version of the data the costs are 0.035 and 0.020, the latter resting on 5 of 40 runs. In the other four scenarios no cost was shown.
2. *Repair.* At the chosen threshold, maintenance won back 0.016 and 0.059 of these costs. The ordering of the traffic by suspicion (PR-AUC) did not improve. Adding rules contributed more in the first case, withdrawing them in the second. Of these two orders, only the second holds after adjustment over all scenarios, and its lead nearly vanishes on the corrected data.
3. *Occasion.* A drift signal and a fixed schedule were equivalent in detection within ±0.03 MCC in the four confirmatory scenarios in which this could be tested, and in the exploratory one. Where maintenance gained something, the mean differences were at most 0.004 (98% intervals). The schedule took more steps than the signal.
4. *Trade-off.* The repair lowered rule coverage: by 5 percentage points on average in the first case, to the end of the stream; by 15 in the second, as a short dip of about 70 points.
5. *Sign.* The hybrid with maintenance stayed behind the detector alone in three scenarios, in one of which hardly any maintenance took place. It was ahead on the recorded stream (+0.005), as were rules without maintenance, which eight further samples did not confirm. An established method from outside, an adaptive random forest with default settings, detected better than the hybrid with maintained rules in the second case (by 0.017, ten runs), and not better, or not measurably so, elsewhere.

No result holds over all six scenarios together. The costs, the repairs and the equivalences named here hold after adjustment over all six. Within one scenario, the chance of at least one false claim is at most 0.05 per family of tests and 0.10 over both (0.06, 0.075 and 0.135 with the direction labels); over six scenarios it could reach 0.81. These are upper bounds, valid if each test keeps its level. Results over all scenarios together are not adjusted.

**Conclusions.** Leaving the rules of a hybrid detector unchanged can cost detection. In two constructed streams it did, and maintenance won back much of the cost, but not all, and at the price of rule coverage. An exploratory pattern fits the clearer case: an old benign rule covered the new attack, and the decision threshold of the run settled whether the detector could overrule it. How far a rule can be overruled follows by calculation from weight, threshold and confidence, and rule coverage does not show it. The conclusions hold within the scope that was fixed in advance: binary flow-level detection, delayed but complete labels, drift that is not aimed at the detector, conjunctive rules in a weighted average, and transparency understood as rule coverage. Six of the seven streams were constructed, and all attacks were staged.

**Keywords.** network intrusion detection; concept drift; neuro-symbolic AI; hybrid models; rule maintenance; delayed labels; interpretability; controlled experiment.

---

## Contents

| Part | Status |
|---|---|
| [Front matter](00-front-matter.md) | Written |
| [Chapter 1 — Introduction](01-introduction.md) | Written (Stage 1) |
| [Chapter 2 — Literature review](02-literature-review/README.md) | Written (Stage 1) |
| [Chapter 3 — Problem statement](03-problem-statement.md) | Written (Stage 1) |
| [Chapter 4 — Proposed solution and methodology](04-proposed-solution.md) | Written (Stage 2), from the frozen protocol 1.4; not independently reviewed |
| [Chapter 5 — Implementation and verification](05-implementation.md) | Written (Stage 3); tests on made-up traffic only, not independently reviewed |
| [Chapter 6 — Results](06-results.md) | Written (Stages 4 to 7): computing plan, early check, runs, verification, and all results; not independently reviewed |
| [Chapter 7 — Discussion](07-discussion.md) | Written (Stage 7) |
| [Chapter 8 — Conclusion](08-conclusion.md) | Written (Stage 7) |
| [References](references.md) | Checked against sources; no work left without a record; one work, HOIDS, still unread |
| [Lists of tables and figures](lists-of-tables-and-figures.md) | Up to date with this draft |

### The thesis at a glance

**Table 0.1 — The thesis on one page**

| Question | Answer | Where |
|---|---|---|
| What is studied? | A network intrusion detector in which a small set of readable rules shares decisions with a neural detector that keeps adapting | §1.4 |
| What goes wrong? | The detector is updated and its rules are not, so rules can become wrong, or out of step, while still deciding | §1.5 |
| What is already known? | Every component of such a system, and that rules age | §2.13, Table 3.3 |
| What is not known? | What stale rule authority costs, which maintenance operations recover the cost, whether a drift signal beats a schedule for rules, how the trade-off moves, and when rule authority helps | §3.3 |
| How was it answered? | By a controlled, paired experiment in which every rule-layer arm ran on the same detector history | Chapter 4 |
| What would be a disappointing but valid answer? | That a schedule does as well as the drift signal, that maintenance recovers nothing, or that rules harm the detector | §3.7 |
| What was found? | Unchanged rules cost detection in two of six confirmatory scenarios. Maintenance won back about two thirds of the cost in one and nearly all of it in the other. Signal and schedule were equivalent in detection within ±0.03 MCC where this could be tested. Rules seldom made the detector better | Chapter 6, §8.2 |

**Figure 0.1 — How the chapters depend on each other**

```mermaid
flowchart TB
    C1["1 Introduction"] --> C2["2 Literature review"]
    C2 --> C3["3 Problem statement"]
    C3 --> C4["4 Proposed solution"]
    C4 --> C5["5 Implementation and<br/>verification"]
    C5 --> C6["6 Results"]
    C6 --> C7["7 Discussion"]
    C7 --> C8["8 Conclusion"]
    C2 -. "expected directions" .-> C6
    C3 -. "what counts as an answer" .-> C7
    classDef done fill:#e6f4ea,stroke:#137333,color:#202124
    class C1,C2,C3,C4,C5,C6,C7,C8 done
```

*All chapters are written in draft. No independent person has reviewed them.*

### Detailed contents

- Front matter
  - [Abstract](#abstract)
  - [Abbreviations](#abbreviations)
  - [Glossary](#glossary)
- [Chapter 1 — Introduction](01-introduction.md)
  - [1.1 Network intrusion detection and the move to machine learning](01-introduction.md#11-network-intrusion-detection-and-the-move-to-machine-learning)
    - [1.1.1 What a network intrusion detection system does](01-introduction.md#111-what-a-network-intrusion-detection-system-does)
    - [1.1.2 Two families of detector](01-introduction.md#112-two-families-of-detector)
    - [1.1.3 Two concerns with learned detectors](01-introduction.md#113-two-concerns-with-learned-detectors)
  - [1.2 Concept drift: the detector's world does not stand still](01-introduction.md#12-concept-drift-the-detectors-world-does-not-stand-still)
    - [1.2.1 What changes](01-introduction.md#121-what-changes)
    - [1.2.2 Why network traffic drifts](01-introduction.md#122-why-network-traffic-drifts)
    - [1.2.3 What the field does about it](01-introduction.md#123-what-the-field-does-about-it)
    - [1.2.4 The label arrives late](01-introduction.md#124-the-label-arrives-late)
  - [1.3 Transparency: why a rule layer](01-introduction.md#13-transparency-why-a-rule-layer)
    - [1.3.1 Two responses to opacity, and a middle ground](01-introduction.md#131-two-responses-to-opacity-and-a-middle-ground)
    - [1.3.2 Where the rules come from](01-introduction.md#132-where-the-rules-come-from)
    - [1.3.3 What a rule layer offers, and what it costs](01-introduction.md#133-what-a-rule-layer-offers-and-what-it-costs)
  - [1.4 The hybrid neural–rule detector studied in this thesis](01-introduction.md#14-the-hybrid-neuralrule-detector-studied-in-this-thesis)
    - [1.4.1 Architecture](01-introduction.md#141-architecture)
    - [1.4.2 A worked example](01-introduction.md#142-a-worked-example)
    - [1.4.3 Why this simple form](01-introduction.md#143-why-this-simple-form)
  - [1.5 The maintenance problem: rules go stale while the detector adapts](01-introduction.md#15-the-maintenance-problem-rules-go-stale-while-the-detector-adapts)
    - [1.5.1 The core observation](01-introduction.md#151-the-core-observation)
    - [1.5.2 Two ways to be stale: validity and fidelity](01-introduction.md#152-two-ways-to-be-stale-validity-and-fidelity)
    - [1.5.3 Evidence that rules decay in practice](01-introduction.md#153-evidence-that-rules-decay-in-practice)
    - [1.5.4 The maintenance dilemma](01-introduction.md#154-the-maintenance-dilemma)
  - [1.6 Why existing research does not answer these questions](01-introduction.md#16-why-existing-research-does-not-answer-these-questions)
    - [1.6.1 What has been done](01-introduction.md#161-what-has-been-done)
    - [1.6.2 What is missing](01-introduction.md#162-what-is-missing)
    - [1.6.3 Why the pieces do not add up to an answer](01-introduction.md#163-why-the-pieces-do-not-add-up-to-an-answer)
    - [1.6.4 What kind of claim this is](01-introduction.md#164-what-kind-of-claim-this-is)
  - [1.7 Aim, objectives and research questions](01-introduction.md#17-aim-objectives-and-research-questions)
    - [1.7.1 Aim](01-introduction.md#171-aim)
    - [1.7.2 Objectives](01-introduction.md#172-objectives)
    - [1.7.3 Research questions](01-introduction.md#173-research-questions)
    - [1.7.4 Results that would contradict the expectations](01-introduction.md#174-results-that-would-contradict-the-expectations)
  - [1.8 Scope and assumptions](01-introduction.md#18-scope-and-assumptions)
  - [1.9 Contributions, and the claims this thesis will not make](01-introduction.md#19-contributions-and-the-claims-this-thesis-will-not-make)
  - [1.10 Research approach](01-introduction.md#110-research-approach)
    - [1.10.1 A stage-gated project, written up as it goes](01-introduction.md#1101-a-stage-gated-project-written-up-as-it-goes)
    - [1.10.2 The experiment in outline](01-introduction.md#1102-the-experiment-in-outline)
    - [1.10.3 Guarding against self-deception](01-introduction.md#1103-guarding-against-self-deception)
  - [1.11 Significance](01-introduction.md#111-significance)
  - [1.12 Structure of the thesis](01-introduction.md#112-structure-of-the-thesis)
- [Chapter 2 — Literature review](02-literature-review/README.md)
  - [2.0 What this chapter does, and how to read it](02-literature-review/2.00-introduction.md#20-what-this-chapter-does-and-how-to-read-it)
  - [2.1 Method of the review](02-literature-review/2.01-review-method.md#21-method-of-the-review)
    - [2.1.1 Purpose: an adversarial search that tries to kill the gap](02-literature-review/2.01-review-method.md#211-purpose-an-adversarial-search-that-tries-to-kill-the-gap)
    - [2.1.2 Round 1 (15 December 2026): seven strands against the earlier wording](02-literature-review/2.01-review-method.md#212-round-1-15-december-2026-seven-strands-against-the-earlier-wording)
    - [2.1.3 Round 2 (15 December 2026): evolving fuzzy systems, forward citations and the closest full texts](02-literature-review/2.01-review-method.md#213-round-2-15-december-2026-evolving-fuzzy-systems-forward-citations-and-the-closest-full-texts)
    - [2.1.4 Round 3 (15 December 2026): Google Scholar, 2026 venue lists and the hinge item](02-literature-review/2.01-review-method.md#214-round-3-15-december-2026-google-scholar-2026-venue-lists-and-the-hinge-item)
    - [2.1.5 Round 4 (15–16 December 2026): ten strands, other languages, theses, patents and data planes](02-literature-review/2.01-review-method.md#215-round-4-1516-december-2026-ten-strands-other-languages-theses-patents-and-data-planes)
    - [2.1.6 The C1–C5 scoring scheme and the threat rule](02-literature-review/2.01-review-method.md#216-the-c1c5-scoring-scheme-and-the-threat-rule)
    - [2.1.7 Screening, grading and reading levels](02-literature-review/2.01-review-method.md#217-screening-grading-and-reading-levels)
    - [2.1.8 From scoring C1–C5 to testing the five claims of the revised gap](02-literature-review/2.01-review-method.md#218-from-scoring-c1c5-to-testing-the-five-claims-of-the-revised-gap)
    - [2.1.9 Evolution of the verdict](02-literature-review/2.01-review-method.md#219-evolution-of-the-verdict)
    - [2.1.10 Databases and sources: what could and could not be searched](02-literature-review/2.01-review-method.md#2110-databases-and-sources-what-could-and-could-not-be-searched)
    - [2.1.11 Coverage limits, blocked works and unread items](02-literature-review/2.01-review-method.md#2111-coverage-limits-blocked-works-and-unread-items)
    - [2.1.12 Items that required the author](02-literature-review/2.01-review-method.md#2112-items-that-required-the-author)
    - [2.1.13 The PRISMA-style flow of the search](02-literature-review/2.01-review-method.md#2113-the-prisma-style-flow-of-the-search)
    - [2.1.14 Cut-off dates, the planned refresh and the kill conditions](02-literature-review/2.01-review-method.md#2114-cut-off-dates-the-planned-refresh-and-the-kill-conditions)
    - [2.1.15 Integrity rules applied in the review](02-literature-review/2.01-review-method.md#2115-integrity-rules-applied-in-the-review)
    - [2.1.16 Limitations of the review method](02-literature-review/2.01-review-method.md#2116-limitations-of-the-review-method)
    - [2.1.17 What this strand establishes, and what it leaves open for this thesis](02-literature-review/2.01-review-method.md#2117-what-this-strand-establishes-and-what-it-leaves-open-for-this-thesis)
  - [2.2 Organising framework](02-literature-review/2.02-organising-framework.md#22-organising-framework)
    - [2.2.1 Why a framework is needed](02-literature-review/2.02-organising-framework.md#221-why-a-framework-is-needed)
    - [2.2.2 Seven strands, ten conceded components](02-literature-review/2.02-organising-framework.md#222-seven-strands-ten-conceded-components)
    - [2.2.3 Four questions that separate the works](02-literature-review/2.02-organising-framework.md#223-four-questions-that-separate-the-works)
    - [2.2.4 How to read the strand sections](02-literature-review/2.02-organising-framework.md#224-how-to-read-the-strand-sections)
  - [2.3 Background I — Network intrusion detection: from signatures to learning](02-literature-review/2.03-background-intrusion-detection.md#23-background-i--network-intrusion-detection-from-signatures-to-learning)
    - [2.3.1 Detection paradigms](02-literature-review/2.03-background-intrusion-detection.md#231-detection-paradigms)
    - [2.3.2 Flow-based detection](02-literature-review/2.03-background-intrusion-detection.md#232-flow-based-detection)
    - [2.3.3 The machine-learning turn and its critics](02-literature-review/2.03-background-intrusion-detection.md#233-the-machine-learning-turn-and-its-critics)
    - [2.3.4 Rare attacks: why accuracy misleads, for detectors and for rules](02-literature-review/2.03-background-intrusion-detection.md#234-rare-attacks-why-accuracy-misleads-for-detectors-and-for-rules)
    - [2.3.5 After the alert: triage, workload and labels](02-literature-review/2.03-background-intrusion-detection.md#235-after-the-alert-triage-workload-and-labels)
    - [2.3.6 Rules: what they are, how they are learned, how they are judged](02-literature-review/2.03-background-intrusion-detection.md#236-rules-what-they-are-how-they-are-learned-how-they-are-judged)
    - [2.3.7 What this background contributes to the thesis](02-literature-review/2.03-background-intrusion-detection.md#237-what-this-background-contributes-to-the-thesis)
  - [2.4 Background II — Concept drift and learning from non-stationary streams](02-literature-review/2.04-background-concept-drift.md#24-background-ii--concept-drift-and-learning-from-non-stationary-streams)
    - [2.4.1 Definitions](02-literature-review/2.04-background-concept-drift.md#241-definitions)
    - [2.4.2 Detecting drift](02-literature-review/2.04-background-concept-drift.md#242-detecting-drift)
    - [2.4.3 Adapting to drift](02-literature-review/2.04-background-concept-drift.md#243-adapting-to-drift)
    - [2.4.4 Evaluating under delayed labels](02-literature-review/2.04-background-concept-drift.md#244-evaluating-under-delayed-labels)
    - [2.4.5 What this background contributes to the thesis](02-literature-review/2.04-background-concept-drift.md#245-what-this-background-contributes-to-the-thesis)
  - [2.5 Concept drift in machine-learning intrusion and malware detection](02-literature-review/2.05-drift-in-intrusion-detection.md#25-concept-drift-in-machine-learning-intrusion-and-malware-detection)
    - [2.5.1 Scope, sources and reading conventions](02-literature-review/2.05-drift-in-intrusion-detection.md#251-scope-sources-and-reading-conventions)
    - [2.5.2 Drift-adaptive network intrusion detection at model level](02-literature-review/2.05-drift-in-intrusion-detection.md#252-drift-adaptive-network-intrusion-detection-at-model-level)
    - [2.5.3 Drift in malware detection](02-literature-review/2.05-drift-in-intrusion-detection.md#253-drift-in-malware-detection)
    - [2.5.4 Drift detection and explanation of drifting samples in security](02-literature-review/2.05-drift-in-intrusion-detection.md#254-drift-detection-and-explanation-of-drifting-samples-in-security)
    - [2.5.5 Retraining-policy comparisons within this strand](02-literature-review/2.05-drift-in-intrusion-detection.md#255-retraining-policy-comparisons-within-this-strand)
    - [2.5.6 How drift is evaluated in this strand](02-literature-review/2.05-drift-in-intrusion-detection.md#256-how-drift-is-evaluated-in-this-strand)
    - [2.5.7 Comparison matrix and complete inventory](02-literature-review/2.05-drift-in-intrusion-detection.md#257-comparison-matrix-and-complete-inventory)
    - [2.5.8 Synthesis: what model-level drift adaptation leaves open for a rule layer that shares authority](02-literature-review/2.05-drift-in-intrusion-detection.md#258-synthesis-what-model-level-drift-adaptation-leaves-open-for-a-rule-layer-that-shares-authority)
  - [2.6 Interpretable, evolving and online rule-based detectors](02-literature-review/2.06-evolving-rule-learners.md#26-interpretable-evolving-and-online-rule-based-detectors)
    - [2.6.1 Scope and why this strand matters](02-literature-review/2.06-evolving-rule-learners.md#261-scope-and-why-this-strand-matters)
    - [2.6.2 Evolving fuzzy and neuro-fuzzy systems](02-literature-review/2.06-evolving-rule-learners.md#262-evolving-fuzzy-and-neuro-fuzzy-systems)
    - [2.6.3 Belief rule bases and evidential reasoning](02-literature-review/2.06-evolving-rule-learners.md#263-belief-rule-bases-and-evidential-reasoning)
    - [2.6.4 Streaming rule learners](02-literature-review/2.06-evolving-rule-learners.md#264-streaming-rule-learners)
    - [2.6.5 Learning classifier systems, genetic programming, immune-inspired, rough-set and association-rule learners](02-literature-review/2.06-evolving-rule-learners.md#265-learning-classifier-systems-genetic-programming-immune-inspired-rough-set-and-association-rule-learners)
    - [2.6.6 Rule-based intrusion detectors with rule updating, including non-English work](02-literature-review/2.06-evolving-rule-learners.md#266-rule-based-intrusion-detectors-with-rule-updating-including-non-english-work)
    - [2.6.7 The operations these systems implement, mapped to the thesis's operator groups](02-literature-review/2.06-evolving-rule-learners.md#267-the-operations-these-systems-implement-mapped-to-the-thesiss-operator-groups)
    - [2.6.8 What is missing, and what the strand implies for the thesis](02-literature-review/2.06-evolving-rule-learners.md#268-what-is-missing-and-what-the-strand-implies-for-the-thesis)
  - [2.7 Neuro-symbolic intrusion detection and the distillation of neural detectors into rules](02-literature-review/2.07-neuro-symbolic-detection.md#27-neuro-symbolic-intrusion-detection-and-the-distillation-of-neural-detectors-into-rules)
    - [2.7.1 Scope, conceded components and how the evidence was read](02-literature-review/2.07-neuro-symbolic-detection.md#271-scope-conceded-components-and-how-the-evidence-was-read)
    - [2.7.2 Patterns of neural–symbolic integration in NIDS: how authority is shared](02-literature-review/2.07-neuro-symbolic-detection.md#272-patterns-of-neuralsymbolic-integration-in-nids-how-authority-is-shared)
    - [2.7.3 Distillation of neural detectors into trees, rules and signatures](02-literature-review/2.07-neuro-symbolic-detection.md#273-distillation-of-neural-detectors-into-trees-rules-and-signatures)
    - [2.7.4 Neuro-symbolic systems that adapt over time](02-literature-review/2.07-neuro-symbolic-detection.md#274-neuro-symbolic-systems-that-adapt-over-time)
    - [2.7.5 The closest flow-level neighbour: Young and Ji (2025)](02-literature-review/2.07-neuro-symbolic-detection.md#275-the-closest-flow-level-neighbour-young-and-ji-2025)
    - [2.7.6 What is left open](02-literature-review/2.07-neuro-symbolic-detection.md#276-what-is-left-open)
  - [2.8 Rule lifecycles, rule decay in operations, and drift-triggered regeneration of rule tables](02-literature-review/2.08-rule-lifecycles-and-decay.md#28-rule-lifecycles-rule-decay-in-operations-and-drift-triggered-regeneration-of-rule-tables)
    - [2.8.1 Scope, sources and reading levels](02-literature-review/2.08-rule-lifecycles-and-decay.md#281-scope-sources-and-reading-levels)
    - [2.8.2 Rule decay and maintenance in production rulesets](02-literature-review/2.08-rule-lifecycles-and-decay.md#282-rule-decay-and-maintenance-in-production-rulesets)
    - [2.8.3 Validated, versioned and rollback-capable rule lifecycles](02-literature-review/2.08-rule-lifecycles-and-decay.md#283-validated-versioned-and-rollback-capable-rule-lifecycles)
    - [2.8.4 Drift- or alarm-triggered regeneration of rule tables in programmable data planes](02-literature-review/2.08-rule-lifecycles-and-decay.md#284-drift--or-alarm-triggered-regeneration-of-rule-tables-in-programmable-data-planes)
    - [2.8.5 Label-free gates and the covariate-versus-concept problem](02-literature-review/2.08-rule-lifecycles-and-decay.md#285-label-free-gates-and-the-covariate-versus-concept-problem)
    - [2.8.6 LUCID: drift-triggered against periodic at equal retraining count, and the anchor/non-anchor split](02-literature-review/2.08-rule-lifecycles-and-decay.md#286-lucid-drift-triggered-against-periodic-at-equal-retraining-count-and-the-anchornon-anchor-split)
    - [2.8.7 What remains open](02-literature-review/2.08-rule-lifecycles-and-decay.md#287-what-remains-open)
  - [2.9 Drift-triggered versus scheduled updating under delayed labels](02-literature-review/2.09-triggered-versus-scheduled.md#29-drift-triggered-versus-scheduled-updating-under-delayed-labels)
    - [2.9.1 Scope, terms and sources](02-literature-review/2.09-triggered-versus-scheduled.md#291-scope-terms-and-sources)
    - [2.9.2 Model retraining: evidence that schedules are at least as good](02-literature-review/2.09-triggered-versus-scheduled.md#292-model-retraining-evidence-that-schedules-are-at-least-as-good)
    - [2.9.3 Where triggers win, and why](02-literature-review/2.09-triggered-versus-scheduled.md#293-where-triggers-win-and-why)
    - [2.9.4 Budget matching: which studies match budgets, and how](02-literature-review/2.09-triggered-versus-scheduled.md#294-budget-matching-which-studies-match-budgets-and-how)
    - [2.9.5 Delayed labels and their effect on triggered updating](02-literature-review/2.09-triggered-versus-scheduled.md#295-delayed-labels-and-their-effect-on-triggered-updating)
    - [2.9.6 Validation and promotion gates after a trigger](02-literature-review/2.09-triggered-versus-scheduled.md#296-validation-and-promotion-gates-after-a-trigger)
    - [2.9.7 Supervised versus label-free triggers and their failure modes](02-literature-review/2.09-triggered-versus-scheduled.md#297-supervised-versus-label-free-triggers-and-their-failure-modes)
    - [2.9.8 The rule-layer analogue: has anyone compared triggered and scheduled maintenance of a rule layer?](02-literature-review/2.09-triggered-versus-scheduled.md#298-the-rule-layer-analogue-has-anyone-compared-triggered-and-scheduled-maintenance-of-a-rule-layer)
    - [2.9.9 Implication for RQ3: the expected result is null or schedule-favouring](02-literature-review/2.09-triggered-versus-scheduled.md#299-implication-for-rq3-the-expected-result-is-null-or-schedule-favouring)
    - [2.9.10 What this strand establishes, and what it leaves open for this thesis](02-literature-review/2.09-triggered-versus-scheduled.md#2910-what-this-strand-establishes-and-what-it-leaves-open-for-this-thesis)
  - [2.10 Hybrid and partially interpretable models, and explanation quality over time](02-literature-review/2.10-hybrid-models-and-explanation.md#210-hybrid-and-partially-interpretable-models-and-explanation-quality-over-time)
    - [2.10.1 Scope, sources and relation to the governing gap](02-literature-review/2.10-hybrid-models-and-explanation.md#2101-scope-sources-and-relation-to-the-governing-gap)
    - [2.10.2 Hybrid and partially interpretable models](02-literature-review/2.10-hybrid-models-and-explanation.md#2102-hybrid-and-partially-interpretable-models)
    - [2.10.3 Rule authority fused with adaptive learners outside intrusion detection, and the open sign question](02-literature-review/2.10-hybrid-models-and-explanation.md#2103-rule-authority-fused-with-adaptive-learners-outside-intrusion-detection-and-the-open-sign-question)
    - [2.10.4 Measures of explanation quality over time and across updates](02-literature-review/2.10-hybrid-models-and-explanation.md#2104-measures-of-explanation-quality-over-time-and-across-updates)
    - [2.10.5 Explanation under drift in security and intrusion detection](02-literature-review/2.10-hybrid-models-and-explanation.md#2105-explanation-under-drift-in-security-and-intrusion-detection)
    - [2.10.6 What is open](02-literature-review/2.10-hybrid-models-and-explanation.md#2106-what-is-open)
  - [2.11 Operator attribution, governance of symbolic authority, cross-domain analogues, patents and theses](02-literature-review/2.11-attribution-and-governance.md#211-operator-attribution-governance-of-symbolic-authority-cross-domain-analogues-patents-and-theses)
    - [2.11.1 Operator attribution and ablation](02-literature-review/2.11-attribution-and-governance.md#2111-operator-attribution-and-ablation)
    - [2.11.2 Governance of symbolic authority and governed forgetting](02-literature-review/2.11-attribution-and-governance.md#2112-governance-of-symbolic-authority-and-governed-forgetting)
    - [2.11.3 Cross-domain analogues](02-literature-review/2.11-attribution-and-governance.md#2113-cross-domain-analogues)
    - [2.11.4 Patents](02-literature-review/2.11-attribution-and-governance.md#2114-patents)
    - [2.11.5 Theses](02-literature-review/2.11-attribution-and-governance.md#2115-theses)
    - [2.11.6 Other screened items](02-literature-review/2.11-attribution-and-governance.md#2116-other-screened-items)
    - [2.11.7 Synthesis](02-literature-review/2.11-attribution-and-governance.md#2117-synthesis)
  - [2.12 Datasets and evaluation methodology in the reviewed literature](02-literature-review/2.12-datasets-and-evaluation.md#212-datasets-and-evaluation-methodology-in-the-reviewed-literature)
    - [2.12.1 Scope and sources](02-literature-review/2.12-datasets-and-evaluation.md#2121-scope-and-sources)
    - [2.12.2 Flow and packet NIDS datasets used by the reviewed works](02-literature-review/2.12-datasets-and-evaluation.md#2122-flow-and-packet-nids-datasets-used-by-the-reviewed-works)
    - [2.12.3 CIC-IDS2017: why the dominant benchmark is also a validity threat](02-literature-review/2.12-datasets-and-evaluation.md#2123-cic-ids2017-why-the-dominant-benchmark-is-also-a-validity-threat)
    - [2.12.4 Alert-level, rule-ecosystem and cross-domain datasets](02-literature-review/2.12-datasets-and-evaluation.md#2124-alert-level-rule-ecosystem-and-cross-domain-datasets)
    - [2.12.5 Dataset critiques, label audits and temporal leakage](02-literature-review/2.12-datasets-and-evaluation.md#2125-dataset-critiques-label-audits-and-temporal-leakage)
    - [2.12.6 Evaluation designs of the closest works](02-literature-review/2.12-datasets-and-evaluation.md#2126-evaluation-designs-of-the-closest-works)
    - [2.12.7 Recurring evaluation weaknesses](02-literature-review/2.12-datasets-and-evaluation.md#2127-recurring-evaluation-weaknesses)
    - [2.12.8 Delayed-label and stream-evaluation methodology](02-literature-review/2.12-datasets-and-evaluation.md#2128-delayed-label-and-stream-evaluation-methodology)
    - [2.12.9 Statistical practice and the seed as the inferential unit](02-literature-review/2.12-datasets-and-evaluation.md#2129-statistical-practice-and-the-seed-as-the-inferential-unit)
    - [2.12.10 Candidate datasets for the independent second environment](02-literature-review/2.12-datasets-and-evaluation.md#21210-candidate-datasets-for-the-independent-second-environment)
    - [2.12.11 From evaluation weaknesses to design requirements](02-literature-review/2.12-datasets-and-evaluation.md#21211-from-evaluation-weaknesses-to-design-requirements)
    - [2.12.12 What this strand establishes, and what it leaves open for this thesis](02-literature-review/2.12-datasets-and-evaluation.md#21212-what-this-strand-establishes-and-what-it-leaves-open-for-this-thesis)
  - [2.13 Synthesis: the closest neighbours, what is occupied, and what remains open](02-literature-review/2.13-synthesis.md#213-synthesis-the-closest-neighbours-what-is-occupied-and-what-remains-open)
    - [2.13.1 The closest neighbours, one by one](02-literature-review/2.13-synthesis.md#2131-the-closest-neighbours-one-by-one)
    - [2.13.2 The comparison matrix](02-literature-review/2.13-synthesis.md#2132-the-comparison-matrix)
    - [2.13.3 Occupancy of the five research questions](02-literature-review/2.13-synthesis.md#2133-occupancy-of-the-five-research-questions)
    - [2.13.4 How the gap was narrowed](02-literature-review/2.13-synthesis.md#2134-how-the-gap-was-narrowed)
    - [2.13.5 The defence panel](02-literature-review/2.13-synthesis.md#2135-the-defence-panel)
    - [2.13.6 Threats from prior evidence](02-literature-review/2.13-synthesis.md#2136-threats-from-prior-evidence)
    - [2.13.7 Residual risks, unread items and monitoring](02-literature-review/2.13-synthesis.md#2137-residual-risks-unread-items-and-monitoring)
    - [2.13.8 Recorded inconsistencies and how they were resolved](02-literature-review/2.13-synthesis.md#2138-recorded-inconsistencies-and-how-they-were-resolved)
    - [2.13.9 Summary: what remains open](02-literature-review/2.13-synthesis.md#2139-summary-what-remains-open)
  - [2.14 Chapter summary](02-literature-review/2.14-summary.md#214-chapter-summary)
    - [2.14.1 The result in one paragraph](02-literature-review/2.14-summary.md#2141-the-result-in-one-paragraph)
    - [2.14.2 Strand by strand](02-literature-review/2.14-summary.md#2142-strand-by-strand)
    - [2.14.3 Question by question](02-literature-review/2.14-summary.md#2143-question-by-question)
    - [2.14.4 Lessons taken into the design](02-literature-review/2.14-summary.md#2144-lessons-taken-into-the-design)
    - [2.14.5 From the review to the problem statement](02-literature-review/2.14-summary.md#2145-from-the-review-to-the-problem-statement)
- [Chapter 3 — Problem statement](03-problem-statement.md)
  - [3.1 Purpose of this chapter](03-problem-statement.md#31-purpose-of-this-chapter)
  - [3.2 The problem in one sentence, and in one paragraph](03-problem-statement.md#32-the-problem-in-one-sentence-and-in-one-paragraph)
    - [3.2.1 One sentence](03-problem-statement.md#321-one-sentence)
    - [3.2.2 One paragraph](03-problem-statement.md#322-one-paragraph)
    - [3.2.3 Terms with one fixed meaning](03-problem-statement.md#323-terms-with-one-fixed-meaning)
  - [3.3 The governing gap statement (exact wording)](03-problem-statement.md#33-the-governing-gap-statement-exact-wording)
  - [3.4 Decomposition of the gap statement](03-problem-statement.md#34-decomposition-of-the-gap-statement)
    - [3.4.1 The concession clause: what prior work has already done](03-problem-statement.md#341-the-concession-clause-what-prior-work-has-already-done)
    - [3.4.2 The gap clause: every qualifier and what it excludes](03-problem-statement.md#342-the-gap-clause-every-qualifier-and-what-it-excludes)
    - [3.4.3 From the words of the gap to a number](03-problem-statement.md#343-from-the-words-of-the-gap-to-a-number)
    - [3.4.4 The four operator groups](03-problem-statement.md#344-the-four-operator-groups)
  - [3.5 Formal statement of the problem](03-problem-statement.md#35-formal-statement-of-the-problem)
    - [3.5.1 Data stream and labels](03-problem-statement.md#351-data-stream-and-labels)
    - [3.5.2 Neural detector](03-problem-statement.md#352-neural-detector)
    - [3.5.3 Rules and rule layer](03-problem-statement.md#353-rules-and-rule-layer)
    - [3.5.4 Hybrid decision](03-problem-statement.md#354-hybrid-decision)
    - [3.5.5 Maintenance policy](03-problem-statement.md#355-maintenance-policy)
    - [3.5.6 Constructs](03-problem-statement.md#356-constructs)
    - [3.5.7 The problem, formally](03-problem-statement.md#357-the-problem-formally)
    - [3.5.8 What follows from the definitions alone](03-problem-statement.md#358-what-follows-from-the-definitions-alone)
  - [3.6 The five sub-problems](03-problem-statement.md#36-the-five-sub-problems)
    - [P1 — Staleness and its cost (RQ1)](03-problem-statement.md#p1--staleness-and-its-cost-rq1)
    - [P2 — Which operations recover the cost (RQ2)](03-problem-statement.md#p2--which-operations-recover-the-cost-rq2)
    - [P3 — Trigger against schedule, for a rule layer (RQ3)](03-problem-statement.md#p3--trigger-against-schedule-for-a-rule-layer-rq3)
    - [P4 — The accuracy–transparency trajectory (RQ4)](03-problem-statement.md#p4--the-accuracytransparency-trajectory-rq4)
    - [P5 — When rule authority helps (RQ5)](03-problem-statement.md#p5--when-rule-authority-helps-rq5)
  - [3.7 What counts as an answer](03-problem-statement.md#37-what-counts-as-an-answer)
  - [3.8 Why the problem cannot be answered by simpler means](03-problem-statement.md#38-why-the-problem-cannot-be-answered-by-simpler-means)
  - [3.9 Boundaries of the problem](03-problem-statement.md#39-boundaries-of-the-problem)
    - [3.9.1 Assumptions](03-problem-statement.md#391-assumptions)
    - [3.9.2 Conditions that would narrow or kill the problem](03-problem-statement.md#392-conditions-that-would-narrow-or-kill-the-problem)
    - [3.9.3 Residual uncertainty about the gap](03-problem-statement.md#393-residual-uncertainty-about-the-gap)
  - [3.10 Summary](03-problem-statement.md#310-summary)
- [Chapter 4 — Proposed solution and methodology: a controlled study of rule-layer maintenance](04-proposed-solution.md)
  - [4.1 The solution in one paragraph](04-proposed-solution.md#41-the-solution-in-one-paragraph)
    - [4.1.1 How the solution answers the problem](04-proposed-solution.md#411-how-the-solution-answers-the-problem)
  - [4.2 Design principles](04-proposed-solution.md#42-design-principles)
  - [4.3 The system under study](04-proposed-solution.md#43-the-system-under-study)
    - [4.3.1 Preparing the data](04-proposed-solution.md#431-preparing-the-data)
    - [4.3.2 Training the detector and choosing the threshold](04-proposed-solution.md#432-training-the-detector-and-choosing-the-threshold)
    - [4.3.3 Distilling the initial rules](04-proposed-solution.md#433-distilling-the-initial-rules)
    - [4.3.4 How a rule and the detector share a decision](04-proposed-solution.md#434-how-a-rule-and-the-detector-share-a-decision)
    - [4.3.5 The parts of the system, their records, and who may read what](04-proposed-solution.md#435-the-parts-of-the-system-their-records-and-who-may-read-what)
  - [4.4 The two-phase design](04-proposed-solution.md#44-the-two-phase-design)
    - [4.4.1 How the detector adapts](04-proposed-solution.md#441-how-the-detector-adapts)
    - [4.4.2 Why each detected change leads to two updates](04-proposed-solution.md#442-why-each-detected-change-leads-to-two-updates)
    - [4.4.3 Seeds](04-proposed-solution.md#443-seeds)
  - [4.5 Arms](04-proposed-solution.md#45-arms)
    - [4.5.1 Two comparisons from outside the maintenance scheme](04-proposed-solution.md#451-two-comparisons-from-outside-the-maintenance-scheme)
  - [4.6 Operator groups and the rule lifecycle](04-proposed-solution.md#46-operator-groups-and-the-rule-lifecycle)
    - [4.6.1 Mapping of every transition to exactly one group](04-proposed-solution.md#461-mapping-of-every-transition-to-exactly-one-group)
    - [4.6.2 A worked example of the attribution](04-proposed-solution.md#462-a-worked-example-of-the-attribution)
    - [4.6.3 Rule lifecycle](04-proposed-solution.md#463-rule-lifecycle)
    - [4.6.4 What happens at the end of a validation](04-proposed-solution.md#464-what-happens-at-the-end-of-a-validation)
  - [4.7 The common evidence rule](04-proposed-solution.md#47-the-common-evidence-rule)
  - [4.8 Drift signals](04-proposed-solution.md#48-drift-signals)
  - [4.9 Scenarios](04-proposed-solution.md#49-scenarios)
    - [4.9.1 Building SC1–SC4](04-proposed-solution.md#491-building-sc1sc4)
    - [4.9.2 Choosing the independent dataset](04-proposed-solution.md#492-choosing-the-independent-dataset)
    - [4.9.3 Specification of SC5](04-proposed-solution.md#493-specification-of-sc5)
    - [4.9.4 The five mechanisms side by side](04-proposed-solution.md#494-the-five-mechanisms-side-by-side)
    - [4.9.5 The search for more change, and two repeated designs](04-proposed-solution.md#495-the-search-for-more-change-and-two-repeated-designs)
  - [4.10 Factor modules (D2)](04-proposed-solution.md#410-factor-modules-d2)
  - [4.11 Outcomes](04-proposed-solution.md#411-outcomes)
  - [4.12 Analysis plan](04-proposed-solution.md#412-analysis-plan)
    - [4.12.1 Confirmatory hypotheses](04-proposed-solution.md#4121-confirmatory-hypotheses)
    - [4.12.2 Tests and multiplicity](04-proposed-solution.md#4122-tests-and-multiplicity)
    - [4.12.3 When the experiment cannot answer](04-proposed-solution.md#4123-when-the-experiment-cannot-answer)
    - [4.12.4 Secondary contrasts](04-proposed-solution.md#4124-secondary-contrasts)
    - [4.12.5 Programme-level synthesis (D4)](04-proposed-solution.md#4125-programme-level-synthesis-d4)
    - [4.12.6 How many seeds: blinded sample-size re-estimation](04-proposed-solution.md#4126-how-many-seeds-blinded-sample-size-re-estimation)
    - [4.12.7 Missing and failed runs](04-proposed-solution.md#4127-missing-and-failed-runs)
    - [4.12.8 Outcome-to-claim map](04-proposed-solution.md#4128-outcome-to-claim-map)
  - [4.13 Information timing, blinding and integrity](04-proposed-solution.md#413-information-timing-blinding-and-integrity)
    - [4.13.1 An early check before the experiments](04-proposed-solution.md#4131-an-early-check-before-the-experiments)
    - [4.13.2 The stages, and what completes each](04-proposed-solution.md#4132-the-stages-and-what-completes-each)
  - [4.14 What is decided and what is still open](04-proposed-solution.md#414-what-is-decided-and-what-is-still-open)
    - [4.14.1 What the reviews by AI agents changed](04-proposed-solution.md#4141-what-the-reviews-by-ai-agents-changed)
    - [4.14.2 What was amended after the freeze](04-proposed-solution.md#4142-what-was-amended-after-the-freeze)
  - [4.15 Traceability: from research question to claim](04-proposed-solution.md#415-traceability-from-research-question-to-claim)
  - [4.16 Initial threats to validity](04-proposed-solution.md#416-initial-threats-to-validity)
  - [4.17 Data, ethics and reproducibility](04-proposed-solution.md#417-data-ethics-and-reproducibility)
  - [4.18 Chapter summary](04-proposed-solution.md#418-chapter-summary)
- [Chapter 5 — Implementation and verification](05-implementation.md)
  - [5.1 What this chapter answers](05-implementation.md#51-what-this-chapter-answers)
  - [5.2 The program at a glance](05-implementation.md#52-the-program-at-a-glance)
  - [5.3 Building the scenario streams](05-implementation.md#53-building-the-scenario-streams)
    - [5.3.1 From raw files to a stream](05-implementation.md#531-from-raw-files-to-a-stream)
    - [5.3.2 Can the streams be trusted?](05-implementation.md#532-can-the-streams-be-trusted)
    - [5.3.3 One flaw in the published files](05-implementation.md#533-one-flaw-in-the-published-files)
    - [5.3.4 What the data cannot do](05-implementation.md#534-what-the-data-cannot-do)
    - [5.3.5 More streams, because one is not enough](05-implementation.md#535-more-streams-because-one-is-not-enough)
  - [5.4 Made-up traffic for the tests](05-implementation.md#54-made-up-traffic-for-the-tests)
  - [5.5 Phase A: the detector and its recording](05-implementation.md#55-phase-a-the-detector-and-its-recording)
  - [5.6 Phase B: rules, gate, operator and arms](05-implementation.md#56-phase-b-rules-gate-operator-and-arms)
  - [5.7 Factor modules, second detector, outside reference](05-implementation.md#57-factor-modules-second-detector-outside-reference)
  - [5.8 Outcomes, statistics and the claim map](05-implementation.md#58-outcomes-statistics-and-the-claim-map)
    - [5.8.1 The two constructions that the protocol demands](05-implementation.md#581-the-two-constructions-that-the-protocol-demands)
    - [5.8.2 The claim map as a program](05-implementation.md#582-the-claim-map-as-a-program)
  - [5.9 Error rates, simulated again](05-implementation.md#59-error-rates-simulated-again)
  - [5.10 Records, interruptions and secrecy](05-implementation.md#510-records-interruptions-and-secrecy)
    - [5.10.1 One run, one record](05-implementation.md#5101-one-run-one-record)
    - [5.10.2 What may be read, and when](05-implementation.md#5102-what-may-be-read-and-when)
  - [5.11 Rehearsal of the whole study on made-up traffic](05-implementation.md#511-rehearsal-of-the-whole-study-on-made-up-traffic)
  - [5.12 Computing time](05-implementation.md#512-computing-time)
  - [5.13 Choices that the protocol left open](05-implementation.md#513-choices-that-the-protocol-left-open)
  - [5.14 Faults found on the way](05-implementation.md#514-faults-found-on-the-way)
  - [5.15 What the checks cannot exclude](05-implementation.md#515-what-the-checks-cannot-exclude)
  - [5.16 The freeze](05-implementation.md#516-the-freeze)
  - [5.17 Summary](05-implementation.md#517-summary)
- [Chapter 6 — Results](06-results.md)
  - [6.1 What was known before the results were opened](06-results.md#61-what-was-known-before-the-results-were-opened)
  - [6.2 The computing plan](06-results.md#62-the-computing-plan)
  - [6.3 The early check](06-results.md#63-the-early-check)
    - [6.3.1 What was run](06-results.md#631-what-was-run)
    - [6.3.2 The verdict](06-results.md#632-the-verdict)
  - [6.4 The experiments](06-results.md#64-the-experiments)
    - [6.4.1 What was run](06-results.md#641-what-was-run)
    - [6.4.2 What happened on the way](06-results.md#642-what-happened-on-the-way)
    - [6.4.3 The number of seeds](06-results.md#643-the-number-of-seeds)
    - [6.4.4 Computing time](06-results.md#644-computing-time)
    - [6.4.5 What was known before the seal was opened](06-results.md#645-what-was-known-before-the-seal-was-opened)
  - [6.5 The verification](06-results.md#65-the-verification)
  - [6.6 The results are opened and checked](06-results.md#66-the-results-are-opened-and-checked)
    - [6.6.1 How they were opened](06-results.md#661-how-they-were-opened)
    - [6.6.2 What could not be evaluated](06-results.md#662-what-could-not-be-evaluated)
  - [6.7 How to read the results](06-results.md#67-how-to-read-the-results)
    - [6.7.1 The comparisons](06-results.md#671-the-comparisons)
    - [6.7.2 The words for an outcome](06-results.md#672-the-words-for-an-outcome)
    - [6.7.3 Error rates and assumptions, for everything that follows](06-results.md#673-error-rates-and-assumptions-for-everything-that-follows)
  - [6.8 The results of each scenario](06-results.md#68-the-results-of-each-scenario)
    - [6.8.1 SC1: a new kind of benign traffic, at once (exploratory)](06-results.md#681-sc1-a-new-kind-of-benign-traffic-at-once-exploratory)
    - [6.8.2 SC2: a known attack changes](06-results.md#682-sc2-a-known-attack-changes)
    - [6.8.3 SC3: a new kind of benign traffic, slowly](06-results.md#683-sc3-a-new-kind-of-benign-traffic-slowly)
    - [6.8.4 SC4: a new attack](06-results.md#684-sc4-a-new-attack)
    - [6.8.5 SC5: recorded traffic](06-results.md#685-sc5-recorded-traffic)
    - [6.8.6 SC6: the design of SC3 on a second dataset](06-results.md#686-sc6-the-design-of-sc3-on-a-second-dataset)
    - [6.8.7 SC7: the design of SC4 on a second dataset](06-results.md#687-sc7-the-design-of-sc4-on-a-second-dataset)
  - [6.9 All scenarios side by side](06-results.md#69-all-scenarios-side-by-side)
  - [6.10 The synthesis over the scenarios](06-results.md#610-the-synthesis-over-the-scenarios)
    - [6.10.1 Does the choice of scenarios matter?](06-results.md#6101-does-the-choice-of-scenarios-matter)
  - [6.11 Secondary results](06-results.md#611-secondary-results)
    - [6.11.1 What happened to the rules (RQ1)](06-results.md#6111-what-happened-to-the-rules-rq1)
    - [6.11.2 Which errors change](06-results.md#6112-which-errors-change)
    - [6.11.3 A measure without a threshold](06-results.md#6113-a-measure-without-a-threshold)
    - [6.11.4 The total cost of letting rules decide](06-results.md#6114-the-total-cost-of-letting-rules-decide)
    - [6.11.5 Which operation does the work (RQ2)](06-results.md#6115-which-operation-does-the-work-rq2)
    - [6.11.6 Other occasions for maintenance (RQ3)](06-results.md#6116-other-occasions-for-maintenance-rq3)
    - [6.11.7 Maintaining single rules, or building the layer anew](06-results.md#6117-maintaining-single-rules-or-building-the-layer-anew)
  - [6.12 Detection against transparency (RQ4)](06-results.md#612-detection-against-transparency-rq4)
    - [6.12.1 How often do the rules change a decision?](06-results.md#6121-how-often-do-the-rules-change-a-decision)
  - [6.13 When do rules help the detector? (RQ5)](06-results.md#613-when-do-rules-help-the-detector-rq5)
  - [6.14 Would other choices have changed the result?](06-results.md#614-would-other-choices-have-changed-the-result)
    - [6.14.1 How much say the rules have](06-results.md#6141-how-much-say-the-rules-have)
    - [6.14.2 Another detector](06-results.md#6142-another-detector)
    - [6.14.3 Where the rules come from](06-results.md#6143-where-the-rules-come-from)
    - [6.14.4 Without a test for new rules](06-results.md#6144-without-a-test-for-new-rules)
    - [6.14.5 When the labels arrive](06-results.md#6145-when-the-labels-arrive)
    - [6.14.6 How much evidence is collected](06-results.md#6146-how-much-evidence-is-collected)
  - [6.15 Would other data have changed the result?](06-results.md#615-would-other-data-have-changed-the-result)
    - [6.15.1 The corrected data](06-results.md#6151-the-corrected-data)
    - [6.15.2 Further streams](06-results.md#6152-further-streams)
    - [6.15.3 Other new attacks](06-results.md#6153-other-new-attacks)
    - [6.15.4 Rows that a detector could simply recognise](06-results.md#6154-rows-that-a-detector-could-simply-recognise)
  - [6.16 Against a method from outside](06-results.md#616-against-a-method-from-outside)
  - [6.17 The cost in computing time](06-results.md#617-the-cost-in-computing-time)
  - [6.18 The values of the early check](06-results.md#618-the-values-of-the-early-check)
  - [6.19 Exploratory: where does the cost come from?](06-results.md#619-exploratory-where-does-the-cost-come-from)
    - [6.19.1 Which new attacks do the old rules call benign?](06-results.md#6191-which-new-attacks-do-the-old-rules-call-benign)
    - [6.19.2 Why does it hit some seeds and not others?](06-results.md#6192-why-does-it-hit-some-seeds-and-not-others)
    - [6.19.3 How much of the advantage in SC5 is one event?](06-results.md#6193-how-much-of-the-advantage-in-sc5-is-one-event)
    - [6.19.4 A weak spot of the synthesis](06-results.md#6194-a-weak-spot-of-the-synthesis)
  - [6.20 What the results say, and what they do not](06-results.md#620-what-the-results-say-and-what-they-do-not)
- [Chapter 7 — Discussion](07-discussion.md)
  - [7.1 The findings in brief](07-discussion.md#71-the-findings-in-brief)
  - [7.2 RQ1: What does staleness cost?](07-discussion.md#72-rq1-what-does-staleness-cost)
    - [7.2.1 The answer](07-discussion.md#721-the-answer)
    - [7.2.2 Who has the last word (exploratory)](07-discussion.md#722-who-has-the-last-word-exploratory)
    - [7.2.3 Agreement with the detector did not reveal the bad rule](07-discussion.md#723-agreement-with-the-detector-did-not-reveal-the-bad-rule)
    - [7.2.4 How this fits what is known](07-discussion.md#724-how-this-fits-what-is-known)
  - [7.3 RQ2: Which operations recover the cost?](07-discussion.md#73-rq2-which-operations-recover-the-cost)
    - [7.3.1 The answer](07-discussion.md#731-the-answer)
    - [7.3.2 Two ways to the same repair](07-discussion.md#732-two-ways-to-the-same-repair)
    - [7.3.3 How this fits what is known](07-discussion.md#733-how-this-fits-what-is-known)
    - [7.3.4 Is the whole apparatus worth it?](07-discussion.md#734-is-the-whole-apparatus-worth-it)
  - [7.4 RQ3: Is a drift signal worth more than a schedule?](07-discussion.md#74-rq3-is-a-drift-signal-worth-more-than-a-schedule)
    - [7.4.1 The answer](07-discussion.md#741-the-answer)
    - [7.4.2 How this fits what is known](07-discussion.md#742-how-this-fits-what-is-known)
    - [7.4.3 Not every signal will do](07-discussion.md#743-not-every-signal-will-do)
  - [7.5 RQ4: What does maintenance do to transparency?](07-discussion.md#75-rq4-what-does-maintenance-do-to-transparency)
    - [7.5.1 The answer](07-discussion.md#751-the-answer)
    - [7.5.2 Coverage does not say who decided](07-discussion.md#752-coverage-does-not-say-who-decided)
    - [7.5.3 What was not measured](07-discussion.md#753-what-was-not-measured)
  - [7.6 RQ5: When do rules help rather than harm?](07-discussion.md#76-rq5-when-do-rules-help-rather-than-harm)
    - [7.6.1 The answer](07-discussion.md#761-the-answer)
    - [7.6.2 The one time when rules helped (exploratory)](07-discussion.md#762-the-one-time-when-rules-helped-exploratory)
    - [7.6.3 The weight changed the results most](07-discussion.md#763-the-weight-changed-the-results-most)
    - [7.6.4 The expectation about the states of rules](07-discussion.md#764-the-expectation-about-the-states-of-rules)
    - [7.6.5 How this fits what is known](07-discussion.md#765-how-this-fits-what-is-known)
  - [7.7 What was not expected](07-discussion.md#77-what-was-not-expected)
  - [7.8 What it means for practice](07-discussion.md#78-what-it-means-for-practice)
  - [7.9 What it means for research](07-discussion.md#79-what-it-means-for-research)
  - [7.10 Threats to validity, revisited](07-discussion.md#710-threats-to-validity-revisited)
  - [7.11 What would be done differently](07-discussion.md#711-what-would-be-done-differently)
  - [7.12 Summary](07-discussion.md#712-summary)
- [Chapter 8 — Conclusion](08-conclusion.md)
  - [8.1 The problem, and what was done](08-conclusion.md#81-the-problem-and-what-was-done)
  - [8.2 The answers](08-conclusion.md#82-the-answers)
  - [8.3 The conclusion in one paragraph](08-conclusion.md#83-the-conclusion-in-one-paragraph)
  - [8.4 Were the objectives reached?](08-conclusion.md#84-were-the-objectives-reached)
  - [8.5 What the thesis contributes](08-conclusion.md#85-what-the-thesis-contributes)
  - [8.6 Limits](08-conclusion.md#86-limits)
  - [8.7 What should come next](08-conclusion.md#87-what-should-come-next)
  - [8.8 Where everything is](08-conclusion.md#88-where-everything-is)
  - [8.9 Closing words](08-conclusion.md#89-closing-words)
- [References](references.md)
- [Lists of tables and figures](lists-of-tables-and-figures.md)

---

## Abbreviations

**Table 0.2 — Abbreviations**

| Abbreviation | Meaning |
|---|---|
| ADWIN | Adaptive windowing, a drift detector (§2.4.2) |
| ARF | Adaptive random forest, the outside reference (§4.5.1) |
| AUPRC | Area under the precision–recall curve |
| DDM, EDDM | Drift detection method; early drift detection method |
| DiD | Difference-in-differences |
| FPR, TPR | False positive rate; true positive rate |
| HKSJ | Hartung–Knapp–Sidik–Jonkman confidence interval |
| IDS, NIDS | Intrusion detection system; network intrusion detection system |
| IPFIX | IP Flow Information Export |
| K1–K10 | The ten conceded components of the gap (Table 3.3) |
| LLM | Large language model |
| MCC | Matthews correlation coefficient |
| MCSC | Macro (class-balanced) correct symbolic coverage |
| ML | Machine learning |
| P1, P2 | Rule provenance: distilled from the detector; induced from labels |
| RQ | Research question |
| SC1–SC7 | The seven scenarios |
| SD | Standard deviation |
| SHAP, LIME | Two post-hoc explanation methods |
| SOC | Security operations centre |
| TOST | Two one-sided tests, a test of equivalence |

**Table 0.3 — The experimental arms**

| Arm | Rules | When maintained |
|---|---|---|
| N | None (neural detector alone) | — |
| F | The initial rules, frozen | Never |
| M-drift | Maintained with all four operator groups | When the supervised drift signal fires |
| M-per | Maintained with all four operator groups | On a schedule with the same cap |
| M-lag | Maintained with all four operator groups | A fixed number of rows after each M-drift opportunity |
| M-lf | Maintained with all four operator groups | When a label-free input monitor fires |
| M-reb | The whole layer is replaced by a newly distilled one | As M-drift |
| K-S | Maintained with only the operator groups in the set S | As M-drift |

**Notation.** The mathematical symbols are listed in Table 3.12.

---

## Glossary

**Table 0.4 — Glossary in plain language**

| Term | Meaning in this thesis |
|---|---|
| Abstention | The rule layer gives no opinion because rules of different classes cover the same row |
| Arm | One version of the system in the experiment |
| Budget-matched | Allowed the same number of maintenance opportunities |
| Concept drift | The statistical behaviour of the traffic, or its relation to the labels, changes over time |
| Coverage | The share of rows on which a rule took part in the decision |
| Decision authority | The power to change a decision, not only to describe it |
| Distillation | Learning rules that imitate a neural detector |
| Equivalence margin | The largest difference that will still be called "practically the same", fixed in advance |
| Faithful | Agrees with the current detector on the rows the rule covers |
| Flow | A summary of one network conversation: its duration, packets, bytes and similar counts |
| Frozen rules | Rules that are never changed after deployment |
| Harmful authority | A rule that is wrong where the detector is right, and changes the decision. The rule may be stale or fresh |
| Knockout | A version of the system with some maintenance operations switched off |
| Label latency | The delay before the true label of a row becomes known |
| Matured label | A label whose delay has passed |
| Neural trajectory | The complete history of the neural detector's states and scores over one stream |
| Operator group | A family of maintenance operations that is switched on or off together |
| Protective authority | A rule that is right where the detector is wrong, and changes the decision |
| Provenance | Where a rule came from |
| Rule | A readable IF–THEN statement with at most four conditions |
| Scenario | One data stream with a specified kind of drift |
| Seed | The number that fixes the random choices of one run; runs with different seeds are the replicates |
| Shapley value | A way to share out a joint result among contributors that accounts for how they interact |
| Stale | No longer valid, no longer faithful, or both |
| Stale authority | The authority of a rule that has gone stale. It harms where the rule is wrong, the detector is right, and the rule changes the decision |
| Transparency | Rule coverage, and nothing more |
| Valid | Correct on the rows the rule covers, judged by the true labels |
