# Chapter 1 — Introduction

> **Manuscript status.** Written at the close of Stage 1 (Research definition), 19 December 2026. This chapter states the motivation, the problem, the research questions and the intended contributions as they were adopted in Stage 1. It does not report any result, because no experiment has been run. Wherever a later stage could change a statement, the text says so.

---

## 1.1 Network intrusion detection and the move to machine learning

A **network intrusion detection system (NIDS)** watches the traffic of a network and raises an alert when that traffic shows signs of an attack or a policy violation. The idea is old. Denning (1987) proposed a general model of intrusion detection based on statistical profiles of normal behaviour. In the decades since, two broad families of detectors have shaped practice.

- **Misuse (signature) detection** matches traffic against explicit descriptions of known attacks. Snort (Roesch, 1999), Bro/Zeek (Paxson, 1999) and Suricata are the best-known open systems. Their signatures and scripts are written, reviewed, versioned and retired by people. They are inspectable by construction: an analyst can read the rule that fired and judge whether the alert is plausible.
- **Anomaly and learning-based detection** builds a model of benign or malicious traffic from data and flags deviations. Since the 2010s this family has been dominated by machine learning (ML) and, increasingly, deep neural networks trained on **flow records**: summaries of a conversation between two endpoints, such as packet counts, byte counts, durations, inter-arrival statistics and flag counts (Buczak & Guven, 2016; Ring et al., 2019).

Learning-based detectors promise to generalise beyond the signatures that someone has already written. They have well-documented weaknesses. Sommer and Paxson (2010) argued that intrusion detection is an unusually hard setting for machine learning: errors are expensive; the "semantic gap" between a statistical anomaly and an actionable security finding is wide; benign traffic is highly diverse; and sound evaluation is difficult. Later systematisations reinforced the point for security ML in general (Arp et al., 2022) and for NIDS in particular (Apruzzese et al., 2023). Two of the recurring concerns motivate this thesis directly:

1. **Non-stationarity.** Traffic, services, users and attackers change over time. A detector trained on yesterday's traffic is evaluated on tomorrow's.
2. **Opacity.** A deep model's decision is not, by itself, an explanation that an analyst can check, act on, or audit later.

**Table 1.1 — The two concerns that motivate this thesis**

| Concern | What goes wrong | Why it matters for a NIDS | Representative sources |
|---|---|---|---|
| Non-stationarity (concept drift) | The joint distribution of traffic features and labels changes after training, so a fixed model's errors grow | Attack campaigns, software updates, new services and user behaviour all shift traffic; a stale detector misses attacks or floods analysts with false alarms | Widmer & Kubat (1996); Gama et al. (2014); Pendlebury et al. (2019); Andresini et al. (2021) |
| Opacity | The detector's reasons for a decision cannot be read off the model | Analysts must triage, justify and audit alerts; regulators and incident reviews ask *why* a decision was made; an unexplained alert is harder to trust or dismiss | Sommer & Paxson (2010); Rudin (2019); Guidotti et al. (2018) |
| Both together | A transparent layer added to an adaptive detector can itself go out of date | The explanation an analyst reads may describe a model that no longer exists, or a traffic regime that has passed | This thesis (Chapter 3) |

---

## 1.2 Concept drift: the detector's world does not stand still

In the stream-learning literature, **concept drift** is a change over time in the joint distribution $`P_t(X, y)`$ of inputs $`X`$ and labels $`y`$ (Gama et al., 2014). Moreno-Torres et al. (2012) unify the related vocabulary of **dataset shift** and distinguish:

- **covariate shift**: $`P(X)`$ changes while $`P(y \mid X)`$ does not;
- **prior-probability shift**: $`P(y)`$ changes;
- **concept shift** (often called "real" concept drift): $`P(y \mid X)`$ changes.

Drift is also described by its temporal shape: **sudden** (abrupt), **gradual** (old and new concepts alternate during a transition), **incremental** (a continuous slide), and **recurring** (old concepts return) (Gama et al., 2014; Webb et al., 2016; Lu et al., 2019).

**Figure 1.1 — Forms of drift by mechanism and by temporal shape**

```mermaid
flowchart LR
    D["Concept drift:<br/>P_t(X, y) changes over time"] --> M["By mechanism<br/>(what changes)"]
    D --> S["By temporal shape<br/>(how it changes)"]
    M --> M1["Covariate shift<br/>P(X) changes,<br/>P(y | X) stable"]
    M --> M2["Prior-probability shift<br/>P(y) changes"]
    M --> M3["Concept shift ('real drift')<br/>P(y | X) changes"]
    S --> S1["Sudden"]
    S --> S2["Gradual"]
    S --> S3["Incremental"]
    S --> S4["Recurring"]
```

In network security, all three mechanisms occur.
- **Covariate shift** happens when the benign traffic mix changes: a new service is deployed, a working pattern changes, or the network's population changes.
- **Prior-probability shift** happens when an attack campaign starts or stops.
- **Concept shift** happens when the same feature values come to mean something different, for example when an attack family adopts the timing profile of a benign protocol.

Security ML is particularly exposed because one of the parties producing the data, the attacker, has an incentive to change it. The adversarial case is excluded from this thesis (§1.8), but even non-adversarial change is enough to degrade a detector.

For the evaluation of security classifiers, Pendlebury et al. (2019) showed that ignoring time leads to inflated performance estimates, and proposed time-aware evaluation constraints. Jordaney et al. (2017) and Barbero et al. (2022) studied the detection of drifting samples with conformal evaluation. Yang et al. (2021) proposed detecting and explaining drifting samples. Andresini et al. (2021) addressed drift robustness specifically for network intrusion detection, and Chen, Ding and Wagner (2023) for continual learning in malware detection. These works share a premise this thesis adopts: **a deployed detector must be adapted, and adaptation must be evaluated over time, not on a shuffled split.**

The **delayed-label** setting makes adaptation harder. In operational security, ground truth arrives late, if at all: an alert is confirmed or dismissed after triage, and an attack may be discovered weeks later. A detector that depends on labels to detect its own degradation therefore detects it late. Stream-learning research has studied which changes can be detected without labels (Žliobaitė, 2010) and how to evaluate under delayed labels (Grzenda, Gomes & Bifet, 2020). This thesis fixes a concrete delay and treats it as a moderator (Chapter 4).

---

## 1.3 Transparency: why a rule layer

There are two broad responses to opacity.
- **Post-hoc explanation** of the black box: local surrogates such as LIME (Ribeiro, Singh & Guestrin, 2016) and Anchors (Ribeiro, Singh & Guestrin, 2018), and additive feature attributions such as SHAP (Lundberg & Lee, 2017).
- **Inherently interpretable models**, whose decision logic is itself readable: rule lists, decision sets, small trees and additive models. Rudin (2019) argued that high-stakes decisions should use these instead.

Between the two sits a pragmatic middle ground that is particularly natural in intrusion detection: **a layer of human-readable rules that takes part in the decision alongside a learned detector.** The rules can be:
- **distilled** from the neural detector, by fitting a small tree or rule set to the detector's decisions (Craven & Shavlik, 1996; Frosst & Hinton, 2017). Recent NIDS examples include QuickSign (Guo et al., 2026) and MEID (Fan et al., 2026);
- **induced from labels**, independently of the detector;
- **written by analysts**, as in signature systems.

Such a rule layer offers several things a post-hoc explanation does not.

**Table 1.2 — What a rule layer offers, compared with post-hoc explanation of a black box**

| Property | Rule layer sharing the decision | Post-hoc explanation of a black box |
|---|---|---|
| Is the explanation the actual decision logic? | Yes, on the rows the rules cover: the rule took part in the decision | No: the explanation approximates the model locally and may be unfaithful to it (Guidotti et al., 2018; Rudin, 2019) |
| Can it be versioned, reviewed, rolled back and audited? | Yes: each rule is a discrete artefact with a history | Only indirectly: explanations are regenerated per decision |
| Does it carry operational meaning for analysts? | Yes: it reads like a signature ("if duration < a and packets > b then attack") | Partly: feature attributions must be interpreted |
| Can it fail silently? | **Yes: a rule can become wrong while still firing** | Yes: an explanation can be unfaithful without being noticed |
| Does it need maintenance under drift? | **Yes**, and this is the subject of the thesis | Its target, the model, needs maintenance; the explainer usually does not |

The academic notion of **partially interpretable** or **hybrid** models makes this middle ground precise. In the hybrid models of Wang and Lin (2021), an interpretable model decides the inputs it covers and defers the rest to a black box. **Transparency** is the share of inputs the interpretable part covers. Frost et al. (2024) give guarantees on coverage and accuracy for partially interpretable models. Both treat the setting as **static**: the data distribution does not change after training.

---

## 1.4 The hybrid neural–rule detector studied in this thesis

This thesis studies a specific and deliberately simple architecture: the **hybrid neural–rule NIDS**.

**Figure 1.2 — The hybrid neural–rule detector**

```mermaid
flowchart TB
    F["Flow record x_t<br/>(numeric flow features)"] --> N["Adaptive neural detector<br/>neural probability p_N(x_t)"]
    F --> R["Rule layer<br/>conjunctive rules, ≤ 4 conditions each<br/>(e.g. IF duration < a AND packets > b THEN attack)"]
    R --> C{"Is x_t covered by a<br/>resolved active rule?"}
    C -- "No (or rules conflict)" --> O1["Score s_t = p_N(x_t)<br/>(neural decides alone)"]
    C -- "Yes" --> O2["Score s_t = λ · p_N(x_t) + (1 − λ) · p_R(x_t)<br/>(shared authority, λ = 0.5 primary)"]
    O1 --> T["Threshold τ → decision:<br/>benign / attack"]
    O2 --> T
    T --> A["Alert, plus the rule that took part<br/>(the inspectable account)"]
    N -. "updated over time<br/>(drift-triggered adaptation)" .-> N
    R -. "maintained or frozen:<br/>the object of study" .-> R
```

Four features of this architecture matter for everything that follows.

1. **Shared decision authority.** On the rows a rule covers, the final score is a convex combination of the neural probability and the rule's symbolic score, with weight $`\lambda`$ on the neural part. Elsewhere, the neural detector decides alone. The rule layer therefore *changes decisions*; it is not a commentary on them.
2. **An adaptive neural detector.** The neural detector is updated over time in response to drift. The rule layer and the detector therefore evolve on **different clocks**, unless the rule layer is deliberately maintained.
3. **A small, readable rule class.** Rules are conjunctions of at most four axis-aligned conditions on flow features, the kind a depth-4 decision tree produces. They are short enough to read.
4. **Abstention on conflict.** When rules of different classes cover the same row, the rule layer abstains and the neural detector decides. Withdrawing a rule hands its rows back to the neural detector.

The design choices behind these features are fixed in the scope definitions of §1.8 and Chapter 3. The detailed mechanism is set out in Chapter 4.

---

## 1.5 The maintenance problem: rules go stale while the detector adapts

The motivation of the thesis is a simple observation with uncomfortable consequences.

> **When the neural detector adapts to drift and the rule layer does not, the rules that share decision authority may become wrong about the traffic, and may stop agreeing with the detector they were meant to explain. They continue to influence decisions while being wrong.**

Figure 1.3 illustrates the sequence.

**Figure 1.3 — How a rule layer goes stale under drift**

```mermaid
sequenceDiagram
    autonumber
    participant Traffic as Traffic stream
    participant NN as Neural detector
    participant RL as Rule layer
    participant Lab as Delayed labels
    Note over NN,RL: t₀: detector trained, rules distilled from it.<br/>Rules are valid and faithful.
    Traffic->>NN: pre-shift flows
    Traffic->>RL: pre-shift flows (some covered by rules)
    Note over Traffic: Drift begins (e.g. an attack family changes)
    Traffic->>NN: post-shift flows (errors rise)
    Lab-->>NN: labels arrive after a delay
    NN->>NN: error monitor fires → detector adapted
    Traffic->>RL: post-shift flows still covered by old rules
    Note over RL: Unless maintained, the rules keep their authority:<br/>some are now invalid (wrong about the traffic)<br/>and/or unfaithful (disagree with the adapted detector)
    RL-->>NN: shared score pulls decisions toward stale rules
    Note over NN,RL: Question: what does this cost, and which maintenance<br/>actions (add, withdraw, reactivate, refresh) recover it?
```

The staleness has two distinct dimensions, and this thesis keeps them apart throughout.
- **Validity**: is the rule correct about the traffic it covers, judged against labels that have matured?
- **Fidelity**: does the rule agree with the *current*, adapted neural detector on the traffic it covers? Fidelity needs no labels. It is an explanation-quality measure (Guidotti et al., 2018).

Crossing the two gives four states. One of them, "valid but unfaithful", is especially interesting: the rule knows something correct that the adapted detector has lost.

**Table 1.3 — The four states of a rule under drift**

| | **Faithful** (agrees with the adapted detector) | **Unfaithful** (disagrees with it) |
|---|---|---|
| **Valid** (correct on the traffic) | *Valid and faithful.* The healthy state: the rule is right and explains the detector | *Valid but unfaithful.* The rule is right and the detector is not. The rule may be **protecting** the hybrid from the detector's errors |
| **Invalid** (wrong on the traffic) | *Faithful but invalid.* The rule faithfully explains a detector that is itself wrong. Here the explanation is accurate but the decision is wrong | *Invalid and unfaithful.* The rule is wrong and disagrees with the detector: pure **stale authority** that can only harm decisions |

Operational evidence suggests that rule decay is real.
- **Signature rulesets.** Vermeer, van Eeten and Gañán (2022) quantified the evolution of rulesets, alerts and incidents in operational network intrusion detection.
- **Other rule-based filters.** Studies of signature and filter rules (Katz & Livshits, 2018; Long & Evans, 2026; Dhananjeyan, 2026) document rules that rarely fire, decline in productivity, are seldom purged, or are repeatedly revised and sometimes reverted.

That evidence concerns **activity**: firing rates, alert counts, edits. It does not measure whether a rule has become **invalid**, or **unfaithful to an adaptive ML detector with which it shares decisions**. Those are the quantities that matter in a hybrid. Chapter 2 reviews this evidence in detail.

The maintenance problem then raises a set of practical design questions that a security team adopting a hybrid detector must answer.

**Table 1.4 — Practical maintenance questions and the research questions that answer them**

| A practitioner asks… | …which this thesis turns into | RQ |
|---|---|---|
| "If we never touch the rules after deployment, what does that cost us once traffic changes?" | The cost of stale symbolic authority, measured against the same adaptive detector without rules | RQ1 |
| "If we maintain the rules, which actions matter: writing new rules, retiring bad ones, bringing old ones back, or re-weighting the ones we keep?" | The contribution of each lifecycle operation, established by counterfactual knockouts | RQ2 |
| "Should rule maintenance be triggered by a drift alarm, or should we just do it on a schedule?" | Drift-triggered against budget-matched periodic maintenance of the rule layer | RQ3 |
| "If we maintain the rules, do we lose transparency, because fewer decisions are made by rules?" | The trajectory of the hybrid along its accuracy–transparency trade-off over time | RQ4 |
| "Should we let rules share authority with the detector at all?" | The conditions under which fused rule authority helps or harms the adaptive detector | RQ5 |

---

## 1.6 Why existing research does not answer these questions

Chapter 2 reviews six adversarial literature search rounds (15–18 December 2026). The conclusion, stated in full in Chapter 3, is that **every component of the problem has prior work, but no study was found that does the whole**. Prior work has separately demonstrated each of the following:
- drift-aware adaptation of predictive intrusion detectors;
- online and evolving fuzzy, belief-rule and other interpretable detectors, including rule growing, pruning, merging and recall;
- neuro-symbolic intrusion detection;
- distillation of neural intrusion detectors into decision-tree or signature rules;
- validated, versioned and rollback-capable rule lifecycles;
- drift- or alarm-triggered regeneration of rule tables, including in programmable data planes;
- the decay, low productivity and rare purging of signature and filter rules in production;
- static hybrid models in which an interpretable layer covers part of the input and defers the rest to a black box;
- comparisons of drift-triggered and scheduled *model retraining* under delayed labels.

Governed forgetting of symbolic authority in neurosymbolic systems has also been proposed conceptually (Shahzad, 2026).

What is missing is **controlled empirical evidence** for the specific situation of §1.4–1.5: a validated symbolic rule layer that **shares decision authority** with an **adaptive** neural detector, on **time-ordered flow data with delayed labels**, compared against neural-only, frozen-rule, budget-matched periodic and counterfactual-operator comparators.

**Figure 1.4 — Each component exists; the controlled whole does not**

```mermaid
flowchart TB
    subgraph Occupied["Occupied by prior work (credited in Chapter 2)"]
        A1["Drift adaptation of<br/>ML intrusion detectors"]
        A2["Evolving / online<br/>rule-based detectors"]
        A3["Neuro-symbolic IDS,<br/>distillation into rules"]
        A4["Validated, versioned,<br/>rollback-capable rule lifecycles"]
        A5["Drift-triggered regeneration<br/>of rule tables (data planes)"]
        A6["Rule decay as activity<br/>(firing, alerts, edits)"]
        A7["Static hybrid / partially<br/>interpretable models"]
        A8["Triggered vs scheduled<br/>model retraining"]
        A9["Governed symbolic forgetting<br/>(conceptual only)"]
    end
    subgraph Missing["Not found: the controlled empirical whole"]
        G["Validated rule layer SHARING AUTHORITY with an ADAPTIVE neural detector,<br/>flow-level NIDS, DELAYED labels, on a SHARED neural trajectory, against<br/>neural-only + frozen-rule + budget-matched periodic + operator-knockout comparators,<br/>measuring per-rule VALIDITY and FIDELITY over time"]
    end
    A1 & A2 & A3 & A4 & A5 & A6 & A7 & A8 & A9 --> G
```

---

## 1.7 Aim, objectives and research questions

### 1.7.1 Aim

> **To produce controlled, longitudinal empirical evidence on how a validated symbolic rule layer that shares decision authority with an adaptive neural detector in a flow-level network intrusion detection system goes stale under concept drift with delayed labels, what that staleness costs, and what maintaining the rule layer is worth.**

### 1.7.2 Objectives

**Table 1.5 — Objectives, with the thesis stage and chapter that deliver each**

| # | Objective | Delivered in stage | Chapter |
|---|---|---|---|
| O1 | Establish, by an adversarial literature review, exactly which parts of the problem prior work occupies and which remain open | 1 Research definition (**complete**) | 2 |
| O2 | State the research gap, research questions, constructs, claim rules and scope without ambiguity | 1 Research definition (**complete**) | 3 |
| O3 | Specify a controlled experimental design that isolates the rule layer's contribution on a shared adaptive neural trajectory | 2 Design (in progress) | 4 |
| O4 | Implement the hybrid detector, the rule-maintenance operator and the evaluation harness, and verify them on synthetic data | 3 Implementation | 5 (to be written) |
| O5 | Run the pre-registered experiments on four controlled CIC-IDS2017 scenarios and one independent dataset | 5 Experiments | 6 (to be written) |
| O6 | Analyse the results exactly as pre-registered and report them, including null and unfavourable results | 7 Analysis and write-up | 6–7 (to be written) |
| O7 | Interpret the findings for researchers and practitioners and state their limits | 7 Analysis and write-up | 7–8 (to be written) |

### 1.7.3 Research questions

**Table 1.6 — The five research questions**

| RQ | Question (short form) | Primary estimand (Chapter 4 defines each term) | Expected direction, from the literature |
|---|---|---|---|
| **RQ1** | How do the rule layer's validity and fidelity decay, rule by rule, under drift with delayed labels, and what does stale symbolic authority cost relative to the same adaptive detector alone? | Difference-in-differences: $`[\text{MCC}(N) - \text{MCC}(F)]_{\text{post}} - [\text{MCC}(N) - \text{MCC}(F)]_{\text{pre}}`$ | A positive cost |
| **RQ2** | Which lifecycle operations (addition and refinement, demotion and retirement, reactivation, confidence refresh) recover that cost? | Shapley value of each operator group, from counterfactual knockouts against a frozen-rule arm | None registered. Prior ablations found removal contributing less than learning |
| **RQ3** | Does a drift signal add value over a budget-matched schedule for maintaining a rule layer, as distinct from retraining a model? | $`\text{MCC}(M\text{-drift}) - \text{MCC}(M\text{-per})`$, tested for equivalence within ±0.03 | Null, or schedule at least as good (the model-retraining norm) |
| **RQ4** | How does maintenance move the hybrid along its accuracy–transparency trade-off over time? | Area between the per-window MCC and coverage trajectories of each arm and the frozen arm | Maintenance raises MCC and lowers coverage |
| **RQ5** | Under what conditions does fused rule authority help rather than harm the adaptive detector? | Sign and size of $`\text{MCC}(\text{maintained hybrid}) - \text{MCC}(N)`$, across moderators | Uncertain. Surrogate rules may help only where they are valid but unfaithful; label-induced rules may help more |

Here *N* is the neural-only detector, *F* the hybrid with frozen rules, *M-drift* the hybrid with drift-triggered rule maintenance, and *M-per* the hybrid with rule maintenance on a budget-matched schedule. **MCC** is the Matthews correlation coefficient (Matthews, 1975), a single-number summary of binary classification that remains informative under class imbalance (Chicco & Jurman, 2020).

**Figure 1.5 — How the research questions depend on one another**

```mermaid
flowchart LR
    RQ1["RQ1<br/>Does staleness occur,<br/>and what does it cost?"] --> RQ2["RQ2<br/>Which maintenance operations<br/>recover the cost?"]
    RQ1 --> RQ3["RQ3<br/>Does a drift trigger beat<br/>a matched schedule?"]
    RQ2 --> RQ4["RQ4<br/>What does maintenance do to<br/>the accuracy–transparency trade-off?"]
    RQ3 --> RQ4
    RQ1 --> RQ5["RQ5<br/>When does rule authority<br/>help rather than harm?"]
    RQ4 --> RQ5
    classDef lead fill:#e8f0fe,stroke:#3367d6
    class RQ1,RQ2 lead
```

RQ1 and RQ2 lead the contribution whatever their outcome; RQ3–RQ5 qualify it. This order is pre-registered (Chapter 4, outcome-to-claim map) so that the framing cannot be chosen after the results are known.

---

## 1.8 Scope and assumptions

The scope was fixed in Amendment 2 to the research gap (18 December 2026), before any outcome existed. It is reproduced here because every finding of the thesis is conditional on it.

**Table 1.7 — Scope: what is studied and what is not**

| Dimension | In scope | Out of scope | Consequence for claims |
|---|---|---|---|
| Drift | Non-adversarial change in $`P_t(X, y)`$, labelled by construction mechanism: sudden or gradual covariate shift of the benign source; class-conditional shift of one attack family; introduction of an unseen attack family; natural drift in an independent dataset | Adversarial adaptation to the detector or rules; prior-probability shift (attack prevalence held near-constant in controlled scenarios) | No robustness-to-attack claim; no prevalence-change claim; no result is called "real concept drift" without an outcome-independent diagnostic |
| Labels | Complete and correct labels released after a fixed delay | Label scarcity, selective or budgeted labelling, label noise, partial verification | Every maintained arm and RQ1 validity depend on this assumption |
| Task | Binary (benign or attack) classification of flow records | Multiclass detection; packet-payload inspection; host-based detection | Results speak to binary flow detection only |
| Rule class | Conjunctive, axis-aligned rules of at most four conditions | Other formalisms (fuzzy, belief-rule, first-order, signatures with payload patterns) | Other rule formalisms are discussed in Chapter 2, not tested |
| Authority | Convex score fusion with weight λ on covered rows; abstention to the detector on cross-class conflict | Override, gating, cascades, learning to defer | RQ5 is conditional on fusion |
| Transparency | The share of decisions made with rule authority (coverage), refined by class-balanced correct symbolic coverage (MCSC) and qualified by fidelity | Human comprehension, trust, analyst workload | Write "transparency (rule coverage)", never unqualified "explainability" |
| Time | Logical time (row index) for CIC-IDS2017 scenarios; the independent dataset states its own units | Wall-clock deployment time | No deployment-time claim |
| Environments | Four controlled CIC-IDS2017 streams and one independent dataset with natural temporal order | Live production deployment | No claim of environmental generality without the independent dataset |

---

## 1.9 Contributions, and the claims this thesis will not make

The contribution is **empirical and controlled**. It does not rest on the novelty of a mechanism. Table 1.8 lists the intended contributions next to the specific prior work each one must be distinguished from. Table 1.9 lists the claims that the thesis rules out in advance.

**Table 1.8 — Intended contributions (subject to the results)**

| # | Contribution | Distinguished from |
|---|---|---|
| C1 | A rule-by-rule, longitudinal measurement of **validity and fidelity** of a rule layer sharing authority with an adaptive neural detector under drift with delayed labels, with the **cost of stale authority** measured as a difference-in-differences against the same detector alone | Rule-decay studies: Vermeer et al. (2022), which measures activity (firing and alerts), and Katz & Livshits (2018), which uses simulated true and false positives of signatures; neither measures validity and fidelity inside a hybrid |
| C2 | **Combinatorial counterfactual knockouts** of four rule-lifecycle operator groups against a frozen-rule arm on a shared adaptive trajectory, with Shapley attribution | Single-operator ablations of evolving rule systems (e.g. eT2RFNN, S3PAFES, SSF); Shapley attribution over knockouts as a method (Keinan et al., 2004) |
| C3 | A **rule-layer** comparison of drift-triggered and budget-matched periodic maintenance | Triggered-versus-scheduled comparisons for **model retraining** (Simonetto et al., 2025; Sadeghian et al., 2026; Ceschin et al., 2024, gated against ungated only) |
| C4 | A **drift-time** account of the hybrid's accuracy–transparency trade-off in NIDS | Static hybrid transparency (Wang & Lin, 2021; Frost et al., 2024); explanation consistency under updates outside NIDS (Matsuno, 2024; Suzuki, 2026; Bansal et al., 2019) |
| C5 | Evidence on **when fused rule authority helps or harms** an adaptive detector, with moderators | Frozen expert rules fused with an adaptive spam filter (Cormack & Lynam, 2007) |
| C6 | A pre-registered, reusable **experimental design** for isolating a rule layer's contribution on a shared adaptive trajectory | The conceptual proposal of lifecycle-ablation baselines for governed symbolic forgetting (Shahzad, 2026), which has no implementation |

**Table 1.9 — Claims this thesis will not make (binding)**

| Prohibited claim | Why |
|---|---|
| "The first adaptive neuro-symbolic IDS" | Neuro-symbolic IDS and adaptive rule-based IDS exist (Chapter 2) |
| "The first rule-evolving IDS" | Evolving fuzzy and rule-based IDS exist (e.g. SPAFIS, S3PAFES, IDSForge) |
| "The first study of rule staleness" | Rule decay is documented as activity (Vermeer et al., 2022, and others) |
| "The first framework for symbolic forgetting" | Proposed conceptually by Shahzad (2026) |
| "Novel drift-gated rule lifecycle" | Drift-gated, validated, versioned, rollback-capable rule lifecycles exist, including in data planes (Chapter 2) |
| "Rules improve detection" (as a premise) | The rule layer is studied as an inspectable, versioned decision surface; its effect on detection is an outcome, not an assumption |
| Any claim about human comprehension, trust or analyst workload | Transparency is measured as rule coverage only |
| Any robustness-to-attack claim | Drift is non-adversarial by scope |

---

## 1.10 Research approach

The project follows a **sequential, stage-gated (waterfall) lifecycle**. Each stage starts only when the one before it is complete, and this manuscript is written alongside the work: when a stage finishes, its part of the thesis is written. The current state is kept in [`docs/status.md`](../docs/status.md).

**Figure 1.6 — Project stages and the chapters each stage produces**

```mermaid
flowchart LR
    S1["Stage 1<br/>Research definition<br/>✅ complete"] --> S2["Stage 2<br/>Design<br/>⏸ on hold (in progress)"]
    S2 --> S3["Stage 3<br/>Implementation<br/>(synthetic tests)"]
    S3 --> S4["Stage 4<br/>Compute planning"]
    S4 --> S5["Stage 5<br/>Experiments"]
    S5 --> S6["Stage 6<br/>Verification"]
    S6 --> S7["Stage 7<br/>Analysis and write-up"]
    S1 -. writes .-> C1["Ch. 1 Introduction<br/>Ch. 2 Literature review<br/>Ch. 3 Problem statement<br/>Ch. 4 Proposed solution (outline)<br/>Abstract (provisional)"]
    S2 -. completes .-> C4["Ch. 4 Proposed solution<br/>(frozen design)"]
    S3 -. writes .-> C5["Ch. 5 Implementation<br/>and verification"]
    S5 -. feeds .-> C6["Ch. 6 Results"]
    S7 -. writes .-> C7["Ch. 6 Results, Ch. 7 Discussion,<br/>Ch. 8 Conclusion, final abstract"]
```

The empirical method is a **controlled, paired, seed-replicated experiment**.
1. **Shared neural trajectory.** For each scenario and seed, one adaptive neural trajectory is computed and fixed.
2. **Rule-layer arms.** Every rule-layer arm is scored on that same trajectory. Arms differ only in how the rule layer is maintained, so any difference between them is attributable to rule maintenance, not to differences in the neural detector.
3. **Inferential unit.** The seed is the inferential unit.
4. **Fixed in advance.** Hypotheses, margins, multiplicity corrections and the mapping from result patterns to headline claims are fixed before any outcome exists.

Chapter 4 gives the design.

---

## 1.11 Significance

**Table 1.10 — Who benefits from the answers, and how**

| Audience | What they gain |
|---|---|
| Researchers in ML-based intrusion detection | Evidence on whether hybrid neural–rule detectors need rule maintenance under drift, and a design for measuring it |
| Researchers in neuro-symbolic AI | An empirical test, in one demanding domain, of the idea that symbolic authority must be governed over time (Shahzad, 2026) |
| Stream-learning researchers | A rule-layer counterpart to the triggered-versus-scheduled retraining question |
| Explainable-AI researchers | A longitudinal, drift-time account of a transparency–accuracy trade-off, and a validity–fidelity decomposition of rule staleness |
| Security operations teams | Practical guidance on whether to freeze, schedule or trigger rule maintenance in a hybrid detector, and on which maintenance actions matter |
| Auditors and reviewers of security ML | A way to ask whether the explanation attached to an alert still describes a valid rule and the current detector |

---

## 1.12 Structure of the thesis

**Table 1.11 — Chapters, their content and their status**

| Chapter | Content | Status (19 Dec 2026) |
|---|---|---|
| Front matter | Title, contents, abstract | Abstract **provisional**; completed at the end |
| 1 Introduction | Motivation, problem, aim, research questions, scope, contributions | **Written (Stage 1)** |
| 2 Literature review | Background and an adversarial review of prior work across nine strands | **Written (Stage 1)** |
| 3 Problem statement | The exact gap, decomposed and formalised | **Written (Stage 1)** |
| 4 Proposed solution | The study design that answers the research questions | **Written as an outline (Stage 1)**; its detail is completed and frozen in Stage 2 |
| 5 Implementation and verification | The software and its synthetic verification | Not started (Stage 3) |
| 6 Results | The pre-registered analyses | Not started (Stages 5–7) |
| 7 Discussion | Interpretation, threats to validity, implications | Not started (Stage 7) |
| 8 Conclusion | Answers to RQ1–RQ5, limitations, future work | Not started (Stage 7) |
| References | All works cited, with their verification status | **Started** |
