# Chapter 1 — Introduction

> **Manuscript status.** Written at the close of Stage 1 (Research definition) and expanded on 22 December 2026. This chapter states the motivation, the problem, the research questions and the intended contributions as they were adopted in Stage 1. It does not report any result; for those, see [Chapter 6](06-results.md) and [Chapter 8](08-conclusion.md). Wherever a later stage could change a statement, the text says so. Numbers in worked examples are invented for illustration and are labelled as such.

**The chapter in brief.** Network intrusion detectors that learn from data are opaque, and the traffic they classify keeps changing. One practical answer to opacity is to let a small set of readable rules share decisions with the learned detector. One practical answer to change is to keep adapting that detector. This thesis is about what happens when both answers are used together: the detector moves, the rules may not, and the rules keep their share of the decision. The chapter explains why this matters (§§1.1–1.5), why existing research does not settle it (§1.6), and what the thesis asks, covers, contributes and declines to claim (§§1.7–1.12).

**Figure 1.1 — The argument of this chapter in six steps**

```mermaid
flowchart TD
    A["(1) Learned intrusion detectors are opaque,<br/>and traffic changes (§1.1, §1.2)"] --> B["(2) A readable rule layer that shares<br/>decisions answers opacity (§1.3)"]
    A --> C["(3) Adapting the neural detector<br/>answers change (§1.2)"]
    B --> D["(4) In a hybrid, the two answers collide:<br/>the detector moves, the rules may not (§1.4, §1.5)"]
    C --> D
    D --> E["(5) Every ingredient has prior work,<br/>but the controlled whole was not found (§1.6)"]
    E --> F["(6) Five research questions, answered by<br/>one controlled, paired experiment (§1.7 to §1.10)"]
```

---

## 1.1 Network intrusion detection and the move to machine learning

### 1.1.1 What a network intrusion detection system does

A **network intrusion detection system (NIDS)** watches the traffic of a network and raises an alert when that traffic shows signs of an attack or a policy violation. The idea is old. Denning (1987) proposed a general model of intrusion detection in which abnormal patterns of system use are recognised against statistical profiles of subjects and objects. Heberlein et al. (1990) carried the idea of comparing current with historical usage from the audit records of a host to the traffic of a local network.

A detector is one component of a longer process. Something must observe the traffic, something must decide, a person must judge the alert, and the judgement should find its way back to the detector. Figure 1.2 shows that loop, because the timing of its last step, the return of a confirmed label, shapes everything this thesis studies.

**Figure 1.2 — The life of an alert, and the late return of its label**

```mermaid
flowchart TB
    T["Traffic"] --> F["Flow records"]
    F --> D["Detector<br/>decides now"]
    D -->|"alert"| Q["Alert queue"]
    Q --> A["Analyst triage"]
    A --> C["Confirmed attack<br/>or false alarm"]
    C -. "label returns after a delay" .-> M["Maintenance of the detector<br/>and, if anyone does it, of its rules"]
    M -.-> D
    D -->|"no alert"| S["Silence: a missed attack may<br/>surface much later, or never"]
    S -. "label returns later still" .-> M
```

### 1.1.2 Two families of detector

Two broad families of detectors are usually distinguished (Sommer & Paxson, 2010).

- **Misuse (signature) detection** matches traffic against explicit descriptions of known attacks. Snort (Roesch, 1999), Bro/Zeek (Paxson, 1999) and Suricata are widely known open systems. Their signatures and scripts are written and maintained by people. They are inspectable by construction: an analyst can read the rule that fired and judge whether the alert is plausible.
- **Anomaly and learning-based detection** builds a model of benign or malicious traffic from data and flags deviations or attack-like patterns. A large literature applies machine learning (ML) to this task (Buczak & Guven, 2016; Molina-Coronado et al., 2020), including neural networks (Mirsky et al., 2018). Much of it works on **flow records**: summaries of a conversation between two endpoints, such as packet counts, byte counts, durations, inter-arrival statistics and flag counts (Sperotto et al., 2010; Ring et al., 2019).

The two families fail in different ways, which is one reason to combine them.

**Table 1.1 — How the two families fail, and what a hybrid hopes to gain and risks**

| | Signature rules | Learned (neural) detector | Hybrid of the two |
|---|---|---|---|
| Unknown attacks | Missed until someone writes a rule | May be caught if they resemble the training data | Inherits the detector's reach where no rule applies |
| Reason for a decision | The rule that fired | Not available from the model itself | The rule, on the share of traffic that rules cover |
| When traffic changes | Rules stay as written until a person edits them | Can be retrained or updated from new data | **The two parts change at different speeds** |
| Who maintains it | Analysts and rule vendors | Data pipeline | Two maintenance processes that must stay consistent |
| Typical silent failure | A rule that no longer matches anything, or matches the wrong thing | Errors that rise after drift | A stale rule that pulls a correct detector towards a wrong decision |

The last row of the last column is the subject of the thesis.

### 1.1.3 Two concerns with learned detectors

Learning-based detectors promise to generalise beyond the signatures that someone has already written. They also have well-documented weaknesses. Sommer and Paxson (2010) argued that finding attacks is fundamentally different from the tasks at which machine learning succeeds: errors are expensive; there is a "semantic gap" between a statistical anomaly and an actionable security finding; benign traffic is highly diverse; and sound evaluation is difficult. Gates and Taylor (2006) had already questioned whether assumptions made for anomaly detection on a single host carry over to networks at all. Later systematisations examined the pitfalls of machine learning in security generally (Arp et al., 2022) and the distance between published NIDS results and practical deployment (Apruzzese et al., 2023). Two recurring concerns motivate this thesis directly:

1. **Non-stationarity.** Traffic, services, users and attackers change over time. A detector trained on yesterday's traffic is used on tomorrow's.
2. **Opacity.** A deep model's decision is not, by itself, an explanation that an analyst can check, act on, or audit later.

The second concern has an operational side. In a study of security operations centre (SOC) practitioners, Alahmadi, Axon and Martinovic (2022) report that analysts must validate alarms by hand, that this is tedious work that can lead to alarm burnout, and that *explainable* is one of five properties practitioners need in an alarm for quick and effective validation.

Figure 1.3 sorts the criticisms of this section by source. The last branch is not a source: it holds the two concerns that this thesis takes up. Table 1.2 then looks at those two more closely.

**Figure 1.3 — Criticisms of learned detectors named in this section, and the two concerns taken up here**

```mermaid
mindmap
  root((Criticisms of learned detectors))
    Sommer and Paxson 2010
      Errors are expensive
      Semantic gap between anomaly and finding
      Benign traffic is highly diverse
      Sound evaluation is difficult
    Gates and Taylor 2006
      Host assumptions may not carry over to networks
    Arp et al. 2022
      Pitfalls of machine learning in security
    Apruzzese et al. 2023
      Distance from published results to deployment
    Taken up in this thesis
      Non-stationarity
      Opacity
```

**Table 1.2 — The two concerns that motivate this thesis**

| Concern | What goes wrong | Why it matters for a NIDS | Representative sources |
|---|---|---|---|
| Non-stationarity (concept drift) | The joint distribution of traffic features and labels changes after training, so a fixed model's errors can grow | Attack campaigns, software updates, new services and user behaviour all shift traffic; a stale detector can miss attacks or flood analysts with false alarms | Widmer & Kubat (1996); Gama et al. (2014); Pendlebury et al. (2019); Andresini et al. (2021a) |
| Opacity | The detector's reasons for a decision cannot be read off the model | Analysts must triage, justify and audit alerts; an unexplained alert is harder to validate or dismiss | Sommer & Paxson (2010); Rudin (2019); Guidotti et al. (2018); Alahmadi, Axon & Martinovic (2022) |
| Both together | A transparent layer added to an adaptive detector can itself go out of date | The explanation an analyst reads may describe a model that no longer exists, or a traffic regime that has passed | This thesis (Chapter 3) |

Each concern has a large literature of its own. For a flow-level detector in which a validated rule layer shares decisions with an adaptive neural detector under delayed labels, the review in Chapter 2 found no controlled study of the third row.

---

## 1.2 Concept drift: the detector's world does not stand still

### 1.2.1 What changes

In the stream-learning literature, **concept drift** is a change over time in the joint distribution $`P_t(X, y)`$ of inputs $`X`$ and labels $`y`$ (Gama et al., 2014). Moreno-Torres et al. (2012) unify the related vocabulary of **dataset shift** and distinguish:

- **covariate shift**: $`P(X)`$ changes while $`P(y \mid X)`$ does not;
- **prior-probability shift**: $`P(y)`$ changes;
- **concept shift** (often called "real" concept drift): $`P(y \mid X)`$ changes;
- **class-conditional shift**: $`P(X \mid y)`$ changes for one class, such as one attack family.

The scenarios of this thesis are named after how the change is *constructed*. The name does not assert that $`P(y \mid X)`$ stayed fixed (§1.8).

Drift is also described by its temporal shape: **sudden** (abrupt), **gradual** (old and new concepts alternate during a transition), **incremental** (a continuous slide), and **recurring** (old concepts return) (Gama et al., 2014; Webb et al., 2016; Lu et al., 2019).

**Figure 1.4 — Forms of drift by mechanism and by temporal shape**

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

### 1.2.2 Why network traffic drifts

In network security, all of these can occur, and not only through an attacker who is trying to evade the detector. Table 1.3 lists ordinary causes; it is our own analysis. The two right-hand columns separate two effects that are usually discussed as one: what a change does to the neural detector, and what it does to a rule.

**Table 1.3 — Ordinary causes of change in network traffic, and their possible effect on a neural detector and on a rule (author's analysis)**

| Cause | Mechanism it resembles | Possible effect on the neural detector | Possible effect on a rule such as "IF duration < a AND packets > b THEN attack" |
|---|---|---|---|
| A new benign service or application is deployed | Covariate shift | Unfamiliar inputs; false alarms may rise | Benign flows may start to satisfy the conditions: precision falls while the rule fires *more* |
| A software update changes packet sizes or timing | Covariate shift | Feature values move away from the training data | Flows may cross a fixed threshold in either direction |
| An attack tool changes its configuration | Class-conditional shift | Known attacks look different; misses may rise | Attack flows may leave the rule's region: the rule falls silent |
| An attack family not seen before appears | New sub-population of the attack class | No training examples of it | No rule describes it, unless an old one matches by accident |
| A campaign starts or ends | Prior-probability shift | The best threshold moves | Precision changes although the rule and both class profiles are unchanged |
| An old service or campaign returns | Recurring drift | The updated detector may have forgotten it | **A withdrawn rule may become right again** |

In security, one of the parties producing the data, the attacker, also has an incentive to change it (Sommer & Paxson, 2010). That adversarial case is excluded from this thesis (§1.8). Non-adversarial change is enough to raise the problem.

### 1.2.3 What the field does about it

For classifiers of Android malware, Pendlebury et al. (2019) showed that ignoring time inflates performance estimates, and proposed time-aware evaluation constraints. Jordaney et al. (2017) and Barbero et al. (2022) studied the detection of drifting samples with conformal evaluation. Yang et al. (2021) proposed detecting and explaining drifting samples. Andresini et al. (2021a) proposed a network intrusion detector that continuously updates its model under drift, and Chen, Ding and Wagner (2023) studied continuous learning for malware detection. This thesis takes two things from them: **a deployed detector meets traffic that changes, and has to be evaluated over time, not on a shuffled split.**

Figure 1.5 sorts the works by what they contribute to that premise. All of them concern the learned model.

**Figure 1.5 — What the works of this section do about drift, and the premise taken from them (author's grouping)**

```mermaid
flowchart LR
    A["Evaluate with time in mind<br/>Pendlebury et al. (2019)"] --> P["Premise adopted here:<br/>a deployed detector must be adapted,<br/>and adaptation must be<br/>evaluated over time"]
    B["Detect drifting samples<br/>with conformal evaluation<br/>Jordaney et al. (2017)<br/>Barbero et al. (2022)"] --> P
    C["Detect and explain<br/>drifting samples<br/>Yang et al. (2021)"] --> P
    D["Keep updating the model<br/>Andresini et al. (2021a), intrusions<br/>Chen, Ding and Wagner (2023), malware"] --> P
```

### 1.2.4 The label arrives late

The **delayed-label** setting makes adaptation harder. In operational security, ground truth can arrive late or not at all: an alert is confirmed or dismissed after triage, and an attack may be discovered long after it happened. For malware, Ceschin et al. (2024, §7.3) report delays from days to more than two years. A detector that depends on labels to notice its own degradation therefore notices it late. Stream-learning research has studied which changes can be detected without labels (Žliobaitė, 2010) and how to evaluate when labels are delayed (Grzenda, Gomes & Bifet, 2020).

The delay is felt more than once. Figure 1.6 traces the chain for a rule. Even a maintenance process that reacts to the first possible signal cannot correct a rule before the evidence against it has matured, a replacement has been generated, and that replacement has been checked on data that did not produce it.

**Figure 1.6 — Why a stale rule stays in force for a while even under prompt maintenance (schematic; durations not to scale)**

```mermaid
flowchart TB
    A["Traffic changes"] --> B["First wrong decisions<br/>(nobody knows yet)"]
    B -->|"label latency L"| C["First labels that<br/>reveal the errors"]
    C -->|"evidence accumulates"| D["Monitor signals drift"]
    D --> E["Detector updated"]
    D --> G["Candidate rules generated from<br/>rows whose labels have matured"]
    G -->|"validation rows must be<br/>predicted, then labelled"| H["Rules accepted,<br/>withdrawn or refreshed"]
    B -. "stale rules keep their authority throughout" .-> H
```

This thesis fixes a concrete delay, assumes that labels are complete and correct when they arrive, and varies the delay as one of its design factors (Chapter 4).

---

## 1.3 Transparency: why a rule layer

### 1.3.1 Two responses to opacity, and a middle ground

There are two broad responses to opacity.
- **Post-hoc explanation** of the black box: local surrogates such as LIME (Ribeiro, Singh & Guestrin, 2016) and Anchors (Ribeiro, Singh & Guestrin, 2018), and additive feature attributions such as SHAP (Lundberg & Lee, 2017).
- **Inherently interpretable models**, whose decision logic is itself readable: rule lists (Letham et al., 2015), decision sets (Lakkaraju, Bach & Leskovec, 2016), small trees and additive models. Rudin (2019) argued that high-stakes decisions should use these instead of explained black boxes.

The vocabulary needs care. Lipton (2018) showed that the literature gives diverse and sometimes conflicting reasons for wanting interpretability, and that "transparency" and "post-hoc explanation" are different things. Doshi-Velez and Kim (2017) noted how little agreement there is on how interpretability should be measured. This thesis therefore avoids the general word and measures one narrow, countable property: the share of decisions in which a readable rule took part.

Between the two sits a pragmatic middle ground that is natural in intrusion detection: **a layer of human-readable rules that takes part in the decision alongside a learned detector.** ("Human-readable" describes the form of the rules here: IF–THEN, with at most four conditions. Whether people understand them better was not tested.)

**Figure 1.7 — Where a hybrid sits between a black box and a rule set**

```mermaid
flowchart LR
    A["Black box alone<br/>no rule takes part<br/>coverage 0"] --> B["Black box with post-hoc<br/>explanation<br/>rules or scores describe,<br/>but do not decide"]
    B --> C["<b>Hybrid with shared authority</b><br/>rules take part in the decision<br/>on the rows they cover<br/>coverage between 0 and 1"]
    C --> D["Interpretable model alone<br/>rules decide everything<br/>coverage 1"]
    classDef here fill:#e8f0fe,stroke:#3367d6,color:#202124
    class C here
```

### 1.3.2 Where the rules come from

The rules in such a layer can be:
- **distilled** from the neural detector, by fitting a small tree or rule set to the detector's decisions (Craven & Shavlik, 1996; Frosst & Hinton, 2017). The term comes from the transfer of knowledge from a large model to a smaller one (Hinton, Vinyals & Dean, 2015). Recent NIDS examples of extracting rules from neural detectors include QuickSign (Guo et al., 2026) and MEID (Fan et al., 2026);
- **induced from labels**, independently of the detector. This has a long history in intrusion detection: Lee and Stolfo (2000) learned detection rules from audit data with data-mining algorithms;
- **written by analysts**, as in signature systems.

**Table 1.4 — Three origins of rules, and how each can be expected to age (author's analysis)**

| Origin | What the rule encodes | Fresh rule: agreement with the detector | Fresh rule: correctness | When the detector is updated | In this thesis |
|---|---|---|---|---|---|
| Distilled from the detector | What the detector *believed* at one moment | High by construction | As good as the detector was in that region | The rule describes a predecessor | Primary provenance (P1) |
| Induced from labels | What the labelled data *showed* over one period | Not guaranteed | High on the period it was learned from | Unaffected in itself; agreement may change | Design factor (P2) |
| Written by analysts | What an expert *knows* about an attack | Not guaranteed | Depends on the expert and the environment | Unaffected in itself | Out of scope; reviewed in §2.8 |

### 1.3.3 What a rule layer offers, and what it costs

**Table 1.5 — What a rule layer offers, compared with post-hoc explanation of a black box**

| Property | Rule layer sharing the decision | Post-hoc explanation of a black box |
|---|---|---|
| Is the explanation part of the actual decision logic? | Yes, on the rows the rules cover: the rule took part in the decision | No: the explanation approximates the model and may be unfaithful to it (Guidotti et al., 2018; Rudin, 2019) |
| Can it be versioned, reviewed, rolled back and audited? | Yes: each rule is a discrete artefact with a history | Only indirectly: explanations are regenerated per decision |
| Does it have a form analysts already use? | Yes: it reads like a simple signature ("if duration < a and packets > b then attack") | Partly: feature attributions must be interpreted |
| Can it fail silently? | **Yes: a rule can become wrong while still firing** | Yes: an explanation can be unfaithful without being noticed |
| Does it need maintenance under drift? | **Yes**, and this is the subject of the thesis | Its target, the model, needs maintenance; explanations are recomputed from the current model |

One limit must be stated at once. On covered rows the final score combines the rule with the neural probability, so the rule is *part of* the reason for the decision, not all of it. This is why the thesis speaks of "transparency (rule coverage)" and never of unqualified explainability, and why it makes no claim about whether analysts understand or trust the rules (§1.8).

The academic notion of **partially interpretable** or **hybrid** models makes the middle ground precise. In the hybrid models of Wang and Lin (2021), an interpretable model decides the inputs it covers and defers the rest to a black box, and **transparency** is the share of inputs the interpretable part covers. Frost et al. (2024) study partially interpretable models with guarantees on coverage and accuracy. Both treat the setting as **static**: the data distribution does not change after training. In a static world a rule that was right stays right. The present question only arises once that assumption is dropped.

---

## 1.4 The hybrid neural–rule detector studied in this thesis

### 1.4.1 Architecture

This thesis studies a specific and deliberately simple architecture: the **hybrid neural–rule NIDS**. It belongs to the wider family of neuro-symbolic systems, which combine learning in neural networks with symbolic representation and reasoning (Kautz, 2022; Garcez & Lamb, 2023). Within that family it is a modest member: its symbolic part is a set of threshold rules, not a reasoning engine.

**Figure 1.8 — The hybrid neural–rule detector**

```mermaid
flowchart TB
    F["Flow record x_t<br/>(numeric flow features)"] --> N["Adaptive neural detector<br/>neural probability p_N(x_t)"]
    F --> R["Rule layer<br/>conjunctive rules, ≤ 4 conditions each<br/>(e.g. IF duration < a AND packets > b THEN attack)"]
    R --> C{"Is x_t covered by a<br/>resolved active rule?"}
    C -- "No (or rules conflict)" --> O1["Score s_t = p_N(x_t)<br/>(neural score alone)"]
    C -- "Yes" --> O2["Score s_t = λ · p_N(x_t) + (1 − λ) · p_R(x_t)<br/>(shared authority, λ = 0.5 primary)"]
    O1 --> T["Threshold τ → decision:<br/>benign / attack"]
    O2 --> T
    T --> A["Decision, plus the rule that took part<br/>(the inspectable account)"]
    N -. "updated over time<br/>(drift-triggered adaptation)" .-> N
    R -. "maintained or frozen:<br/>the object of study" .-> R
```

Four features of this architecture matter for everything that follows.

1. **Shared decision authority.** On the rows a rule covers, the final score is a convex combination of the neural probability and the rule's symbolic score, with weight $`\lambda`$ on the neural part. Elsewhere, the score is the neural probability alone. The rule layer therefore *can change decisions*; it is not only a commentary on them. How often it did is measured in §6.12.1.
2. **An adaptive neural detector.** The neural detector is updated over time in response to drift. The rule layer and the detector therefore evolve on **different clocks**, unless the rule layer is deliberately maintained.
3. **A small, readable rule class.** Rules are conjunctions of at most four axis-aligned conditions on flow features, the kind a depth-4 decision tree produces. They are short enough to read.
4. **Abstention on conflict.** When rules of different classes cover the same row, the rule layer abstains and the neural score is used. Withdrawing a rule likewise hands its rows back to the neural detector.

### 1.4.2 A worked example

Table 1.6 follows single flows through the hybrid. The numbers are **invented** to show the mechanism. For the example only, suppose the symbolic score of an attack rule with confidence $`q`$ is $`q`$, and that of a benign rule is $`1 - q`$. The frozen design uses a different score, which always lies on the rule's own side of the threshold (study protocol, §5.6). The weight is $`\lambda = 0.5`$ and the threshold 0.5.

**Table 1.6 — Five flows through the hybrid (invented numbers, not results)**

| Case | True class | $`p_N`$ | Covering rule | $`p_R`$ | Fused score | Decision | What happened |
|---|---|---|---|---|---|---|---|
| 1. No rule applies | attack | 0.90 | none | — | 0.90 | attack ✔ | The detector is used alone |
| 2. Fresh rule, both agree | attack | 0.90 | attack, 0.95 | 0.95 | 0.925 | attack ✔ | Same decision, now with a readable rule attached |
| 3. **Stale benign rule** | attack | 0.90 | benign, 0.95 | 0.05 | 0.475 | benign ✘ | The adapted detector was right; the stale rule overruled it |
| 4. Same flow, rule withdrawn | attack | 0.90 | none | — | 0.90 | attack ✔ | Withdrawal hands the row back |
| 5. **Protective rule** | attack | 0.20 | attack, 0.92 | 0.92 | 0.56 | attack ✔ | The detector has lost something the rule still knows |

Cases 3 and 5 are the same event seen from two sides: a rule and the detector disagree, and the rule wins. Whether that is harm or help depends only on which of the two is right. This is the reason the thesis measures both whether a rule is *right* and whether it *agrees with the detector*. Section 3.5.8 turns the observation into a formal statement.

Figure 1.9 draws the five cases. All five flows are attacks, so a bar that ends below the threshold is a wrong decision.

**Figure 1.9 — Fused score of the five cases of Table 1.6, with the detector's own score and the threshold (invented numbers, not results)**

![Paired bars for the five cases: the detector's own score and the fused score, against a threshold of 0.5. Case 3 falls from 0.90 to 0.475, below the threshold. Case 5 rises from 0.20 to 0.56, above it.](figures/five-cases.svg)

*In case 3 the rule pulls the score below the threshold; in case 5 it lifts it above.*

### 1.4.3 Why this simple form

**Table 1.7 — Design choices of the system under study, and the reason for each**

| Choice | Alternative not taken | Reason |
|---|---|---|
| Rules share the decision by a weighted sum | Rules override, gate or route | A single weight makes the degree of authority a quantity that can be varied; findings are conditional on this form (Amendment 2, S4) |
| One neural detector, computed once per seed | Detector and rules trained together | Joint training would mix the effects of the two parts (§3.8) |
| Short conjunctions on flow features | Fuzzy, belief-rule or first-order rules | They are readable and are what a small tree yields; other formalisms are reviewed in §2.6 and §2.7 |
| Abstain when rules conflict | Vote among rules | Disagreement among rules does not decide the case; the detector is the fallback |
| Distilled rules as the primary origin | Label-induced rules only | Distilled rules begin faithful, so loss of fidelity can be observed from the start; label-induced rules are a design factor |

The design choices are fixed in the scope definitions of §1.8 and Chapter 3. The detailed mechanism is set out in Chapter 4.

---

## 1.5 The maintenance problem: rules go stale while the detector adapts

### 1.5.1 The core observation

The motivation of the thesis is a simple observation with uncomfortable consequences.

> **When the neural detector adapts to drift and the rule layer does not, the rules that share decision authority may become wrong about the traffic, and may stop agreeing with the detector they were meant to explain. They continue to influence decisions while being wrong.**

Figure 1.10 illustrates the sequence.

**Figure 1.10 — How a rule layer goes stale under drift**

```mermaid
sequenceDiagram
    autonumber
    participant Traffic as Traffic stream
    participant NN as Neural detector
    participant RL as Rule layer
    participant HD as Hybrid decision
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
    RL-->>HD: shared score pulls decisions toward stale rules
    Note over NN,RL: Question: what does this cost, and which maintenance<br/>actions (add, withdraw, reactivate, refresh) recover it?
```

### 1.5.2 Two ways to be stale: validity and fidelity

Staleness has two distinct dimensions, and this thesis keeps them apart throughout.
- **Validity**: is the rule correct about the traffic it covers, judged against labels that have matured?
- **Fidelity**: does the rule agree with the *current*, adapted neural detector on the traffic it covers? Fidelity needs no labels. It is an explanation-quality measure (Guidotti et al., 2018).

They can fail separately, because different events cause them to fail. Traffic can move under a rule while the detector stands still; the detector can be updated while the traffic under the rule stands still.

**Table 1.8 — What can make a rule stale, and which measure sees it**

| Event | Validity | Fidelity | Visible without labels? |
|---|---|---|---|
| Traffic in the rule's region changes class mix; detector not yet updated | Falls | May hold: rule and detector are wrong together | No |
| Detector updated after such a change | Already fallen | Falls, if the detector has learned the change | The loss of fidelity is; the loss of validity is not |
| Detector updated because of a change *elsewhere*, and shifts in this region too | Holds | Falls | Fidelity only |
| Traffic shifts to a part of the region where the rule imitates the detector poorly; detector not updated | May hold or fall | Falls | Fidelity only |
| Traffic leaves the rule's region | Cannot be judged: too few rows | Cannot be judged | Yes, as falling coverage |
| Old conditions return | Rises again | Depends on whether the detector relearned them | No |

Crossing the two measures gives four states. One of them, "valid but unfaithful", is especially interesting: the rule knows something correct that the adapted detector has lost.

**Table 1.9 — The four states of a rule under drift**

| | **Faithful** (agrees with the adapted detector) | **Unfaithful** (disagrees with it) |
|---|---|---|
| **Valid** (correct on the traffic) | *Valid and faithful.* The healthy state: the rule is right and explains the detector | *Valid but unfaithful.* The rule is mostly right and often disagrees with the detector. It **may** be protecting the hybrid, if it is right on the rows where they disagree |
| **Invalid** (wrong on the traffic) | *Faithful but invalid.* The rule agrees with the detector and is too often wrong. Usually the detector is wrong with it. But a benign rule must be right on 98% of its rows, so it can be invalid at 97%, and its few disagreements with the detector can hold a whole attack. That was the costliest case in the main scenarios (§7.2.3) | *Invalid and unfaithful.* The rule is too often wrong and often disagrees with the detector: **stale authority** that can harm decisions, if the detector is right where they disagree |

### 1.5.3 Evidence that rules decay in practice

Operational evidence suggests that rule decay is real, and that withdrawal is the neglected part of maintenance.
- **Signature rulesets.** Vermeer, van Eeten and Gañán (2022) followed about 130,000 rules of a managed security provider over 2008–2021. New rules produced the most incidents per week and their productivity fell within weeks; about 85% of rules never fired; rules were rarely deleted.
- **Rule repositories.** Long and Evans (2026) report, for 6,859 Sigma and Splunk rules, that about 56% had their detection logic revised at least once; an edit was later exactly undone in 9% of the edited Sigma rules and 25% of the Splunk rules. Dhananjeyan and Kumaran (2026) counted, with an automatic detector of precision 0.83, that exclusions in the SigmaHQ repository were added 1,642 times and withdrawn 304 times over nine years.
- **Simulated maintenance.** Katz and Livshits (2018) show, on simulated traces calibrated to signature lifespans, that choosing a sampling rate for each signature, a soft form of disabling, reduces false positives by about 20% at the price of a moderate rise in false negatives.

**Figure 1.11 — Exclusions (false-positive suppressions inside rules) are added far more readily than they are withdrawn: the SigmaHQ repository over nine years (as reported by Dhananjeyan and Kumaran, 2026)**

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#3b82d0, #d9622b, #4c9a6a"}}}}%%
xychart-beta
    title "Exclusion changes, SigmaHQ (Dhananjeyan and Kumaran, 2026)"
    x-axis ["added", "withdrawn"]
    y-axis "Number of changes" 0 --> 1800
    bar [1642, 304]
```

That evidence concerns **activity**: firing rates, alert counts, edits. It does not measure whether a rule has become **invalid**, or **unfaithful to an adaptive ML detector with which it shares decisions**. Those are the quantities that matter in a hybrid. Chapter 2 reviews this evidence in detail (§2.8).

### 1.5.4 The maintenance dilemma

Maintaining rules is not free of risk either. Every maintenance action can do damage, and so can inaction.

**Table 1.10 — What each maintenance action is for, and how it can go wrong**

| Action | Purpose | How it can go wrong |
|---|---|---|
| Do nothing | Stability: the rules analysts know stay in place | Stale rules keep their authority |
| Add or refine rules | Describe new traffic | New rules learned from little, late or transitional evidence may be wrong from the start |
| Withdraw rules | Remove wrong authority | Coverage shrinks, so fewer decisions carry a rule; a rule may be withdrawn on noise |
| Reactivate rules | Recover knowledge that is right again | The resemblance to old conditions may be superficial |
| Refresh confidence | Weight a retained rule by current evidence | A wrong rule may be weakened when it should be withdrawn |

Timing is a second dilemma. Maintenance triggered by a drift alarm promises to act when needed, but the alarm depends on late labels and may be false. Maintenance on a schedule is simple and predictable, but may act too early or too late. Which is better is an empirical matter. For *models*, no way is best throughout: by our reading of 23 published comparisons, the schedule or no update did at least as well in six, and the trigger reached about the same quality with fewer updates in six (§2.9). For a *rule layer* no such comparison with a matched budget was found.

Table 1.11 sets the two ways of timing side by side.

**Table 1.11 — Two ways to time rule maintenance: what each promises, how it can fail, and what is known**

| Timing | What it promises | How it can fail | Published comparisons for *models* (§2.9) | For a *rule layer* |
|---|---|---|---|---|
| On a drift alarm | To act when action is needed | The alarm depends on late labels, and may be false | Favoured only in some studies | No comparison with a matched budget found |
| On a schedule | To be simple and predictable | It may act too early or too late | Often favoured, or no difference found, with exceptions | No comparison with a matched budget found |

These dilemmas raise practical questions that a security team adopting a hybrid detector must answer.

**Table 1.12 — Practical maintenance questions and the research questions that answer them**

| A practitioner asks… | …which this thesis turns into | RQ |
|---|---|---|
| "If we never touch the rules after deployment, what does that cost us once traffic changes?" | The cost of stale symbolic authority, measured against the same adaptive detector without rules | RQ1 |
| "If we maintain the rules, which actions matter: writing new rules, retiring bad ones, bringing old ones back, or re-weighting the ones we keep?" | The contribution of each lifecycle operation, established by counterfactual knockouts | RQ2 |
| "Should rule maintenance be triggered by a drift alarm, or should we just do it on a schedule?" | Drift-triggered against budget-matched periodic maintenance of the rule layer | RQ3 |
| "If we maintain the rules, do we lose transparency, because fewer decisions are made by rules?" | The trajectory of the hybrid along its accuracy–transparency trade-off over time | RQ4 |
| "Should we let rules share authority with the detector at all?" | The conditions under which fused rule authority helps or harms the adaptive detector | RQ5 |

---

## 1.6 Why existing research does not answer these questions

### 1.6.1 What has been done

Chapter 2 reports seven adversarial literature search rounds (15–23 December 2026; the last one mainly opened works that had been left unread) and reviews what they found. The conclusion, stated in full in Chapter 3, is that **every component of the problem has prior work, but no study was found that does the whole**. Prior work has separately demonstrated each of the following:
- drift-aware adaptation of predictive intrusion detectors;
- online and evolving fuzzy, belief-rule and other interpretable detectors, including rule growing, pruning, merging and recall;
- neuro-symbolic intrusion detection, including rule updates from external threat intelligence with an acceptance check and optional pruning;
- distillation of neural intrusion detectors into decision-tree or signature rules;
- validated, versioned and rollback-capable rule lifecycles;
- drift- or alarm-triggered regeneration of rule tables, including in programmable data planes;
- the decay, low productivity and rare purging of signature and filter rules in production;
- static hybrid models in which an interpretable layer covers part of the input and defers the rest to a black box;
- comparisons of drift-triggered and scheduled *model retraining* under delayed labels.

Governed forgetting of symbolic authority in neurosymbolic systems has also been proposed conceptually (Shahzad, 2026). Some built intrusion detectors already remove rules by age or poor performance (§2.11.2.3); no study was found that tests what such removal contributes on its own beside an adapting neural detector.

### 1.6.2 What is missing

What is missing is **controlled empirical evidence** for the specific situation of §1.4–1.5: a validated symbolic rule layer that **shares decision authority** with an **adaptive** neural detector, on **time-ordered flow data with delayed labels**, compared against neural-only, frozen-rule, budget-matched periodic and counterfactual-operator comparators.

**Figure 1.12 — Each component exists; the controlled whole was not found**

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
        A9["Governed symbolic forgetting<br/>(as a concept)"]
    end
    subgraph Missing["Not found: the controlled empirical whole"]
        G["Validated rule layer SHARING AUTHORITY with an ADAPTIVE neural detector,<br/>flow-level NIDS, DELAYED labels, on a SHARED neural trajectory, against<br/>neural-only + frozen-rule + budget-matched periodic + operator-knockout comparators,<br/>measuring per-rule VALIDITY and FIDELITY over time"]
    end
    A1 & A2 & A3 & A4 & A5 & A6 & A7 & A8 & A9 --> G
```

### 1.6.3 Why the pieces do not add up to an answer

It might be thought that the answer could be assembled from the parts. It cannot, because each part leaves out exactly what another part would need. Table 1.13 shows this for well-known representatives. The full comparison, with reading levels, is in §2.13.

**Table 1.13 — Why no single neighbour answers the question (selection; full matrix in Table 2.119)**

| Neighbour | What it contributes | Why it does not answer the question |
|---|---|---|
| Vermeer, van Eeten & Gañán (2022) | Long-run decay of production signature rules | Measures activity, not validity or fidelity; no learned detector shares the decision |
| QuickSign (Guo et al., 2026); MEID (Fan et al., 2026) | Rules extracted from neural intrusion detectors | The rules run beside the detector or explain it; they do not share authority with it as it adapts |
| IDSForge (Fu et al., 2026) | Rules and a neural detector that evolve together on analyst feedback | Rule and model updates are coupled, and the only ablation of its update step freezes the model, not the rules, so the effect of maintaining the rules is not isolated |
| COML-IDS (Golchin et al., 2024) | Frozen against alert-updated rules in the network, beside the same second detector | That second detector is fixed, not adaptive; there is no scheduled arm and no rule-quality measure |
| LUCID (Lee et al., 2026) | Drift-triggered against periodic retraining at equal count | Classifies device types with immediate labels; no neural detector shares authority with the rules |
| Wang & Lin (2021); Frost et al. (2024) | A precise notion of coverage-based transparency | Static: no drift and no time |
| Cormack & Lynam (2007) | Frozen hand-written rules fused with an adaptive learner | Spam filtering; the rules are never maintained |
| Simonetto et al. (2025); Sadeghian et al. (2026) | Triggered against scheduled updating with late labels | The object retrained is a model, not a rule layer |
| Shahzad (2026) | The idea that symbolic authority should be governed and retired | Conceptual: no implementation and no empirical result |

The common obstacle is **isolation**. To say what *the rule layer* costs or gains, one must hold the detector still, in the sense that every variant sees the identical sequence of detector states, and vary only the rules. No study was found that does this for a rule layer sharing authority with an **adaptive** neural detector.

### 1.6.4 What kind of claim this is

"No study was found" is a statement about a finite search, not a proof that nothing exists. Its limits are reported rather than hidden: some full texts could not be opened, the citation database Scopus could not be searched and Web of Science only with seven queries, and the searches and readings were done with an AI assistant without independent human double-screening (§2.1.10, §2.1.11, §2.1.16). The conditions under which the gap would have to be narrowed or withdrawn are fixed in advance (§3.9.2).

---

## 1.7 Aim, objectives and research questions

### 1.7.1 Aim

> **To produce controlled, longitudinal empirical evidence on how a validated symbolic rule layer that shares decision authority with an adaptive neural detector in a flow-level network intrusion detection system goes stale under concept drift with delayed labels, what that staleness costs, and what maintaining the rule layer is worth.**

### 1.7.2 Objectives

**Table 1.14 — Objectives, with the thesis stage and chapter that deliver each**

| # | Objective | Delivered in stage | Chapter |
|---|---|---|---|
| O1 | Establish, by an adversarial literature review, exactly which parts of the problem prior work occupies and which remain open | 1 Research definition (**complete**, with listed open items) | 2 |
| O2 | State the research gap, research questions, constructs, claim rules and scope without ambiguity | 1 Research definition (**complete**) | 3 |
| O3 | Specify a controlled experimental design that isolates the rule layer's contribution on a shared adaptive neural trajectory | 2 Design (complete; frozen 22 December 2026, last amended 25 December) | 4 |
| O4 | Implement the hybrid detector, the rule-maintenance operator and the evaluation harness, and verify them on synthetic data | 3 Implementation (complete) | 5 |
| O5 | Run the experiments that were fixed in advance on seven scenarios: four controlled CIC-IDS2017 streams, two of them repeated on CSE-CIC-IDS2018, and one independent dataset | 5 Experiments (complete) | 6 |
| O6 | Analyse the results exactly as fixed in advance and report them, including null and unfavourable results | 7 Analysis and write-up | 6–7 |
| O7 | Interpret the findings for researchers and practitioners and state their limits | 7 Analysis and write-up | 7–8 |

### 1.7.3 Research questions

The five questions, in full. Each concerns a hybrid flow-level network intrusion detector in which a validated symbolic rule layer shares decision authority with an adaptive neural detector.

> **RQ1 — Staleness and its cost.** How do the rule layer's validity, and its fidelity to the adapting detector, decay rule by rule under concept drift with delayed labels, and what does stale symbolic authority cost relative to the same adaptive detector alone?
>
> **RQ2 — Recovery.** Which lifecycle operations (addition and refinement, demotion and retirement, reactivation, confidence refresh) recover that cost, as established by counterfactual operator knockouts against a frozen-rule arm?
>
> **RQ3 — Timing.** Does a drift signal add value over a budget-matched schedule for maintaining a rule layer, as distinct from retraining a model?
>
> **RQ4 — Trade-off.** How does maintenance move the hybrid along its accuracy–transparency trade-off over time?
>
> **RQ5 — Sign of rule authority.** Under what conditions does fused rule authority help rather than harm the adaptive detector?

**Table 1.15 — The five research questions, how each is measured, and what is expected**

| RQ | Short form | Primary estimand (Chapter 4 defines each term) | Expected direction |
|---|---|---|---|
| **RQ1** | Does staleness occur, and what does it cost? | Difference-in-differences: $`[\text{MCC}(N) - \text{MCC}(F)]_{\text{post}} - [\text{MCC}(N) - \text{MCC}(F)]_{\text{pre}}`$ | A positive cost |
| **RQ2** | Which operations recover it? | Shapley value of each operator group, from counterfactual knockouts against a frozen-rule arm | None registered. The evidence is mixed: prior ablations mostly found removal contributing less than learning, but not all did |
| **RQ3** | Trigger or schedule? | $`\text{MCC}(M\text{-drift}) - \text{MCC}(M\text{-per})`$, tested for equivalence within ±0.03 (margin of the frozen protocol) | Null, or schedule at least as good (as in 12 of 23 studies of model retraining, §2.9) |
| **RQ4** | What happens to the trade-off? | Two signed areas against the frozen arm: one between MCC trajectories, one between coverage trajectories | Maintenance raises MCC and lowers coverage |
| **RQ5** | When does rule authority help? | Sign and size of $`\text{MCC}(\text{maintained hybrid}) - \text{MCC}(N)`$, across moderators | Sign open. Surrogate rules are expected to help only where they are valid but unfaithful; label-induced rules are expected to help more |

The expectations rest on the literature. Those for RQ1 and RQ3 had also been suggested by an earlier project of the author, and for RQ2 the first drafts had expected withdrawal to lead, for the same reason; §4.13.3 tells the whole story.

Here *N* is the neural-only detector, *F* the hybrid with frozen rules, *M-drift* the hybrid with drift-triggered rule maintenance, and *M-per* the hybrid with rule maintenance on a budget-matched schedule. **MCC** is the Matthews correlation coefficient (Matthews, 1975), a single-number summary of binary classification that is high only if all four cells of the confusion matrix are good, which makes it more reliable than accuracy or F1 when classes are imbalanced (Chicco & Jurman, 2020).

**Figure 1.13 — How the research questions depend on one another**

```mermaid
flowchart LR
    RQ1["RQ1<br/>Does staleness occur,<br/>and what does it cost?"] --> RQ2["RQ2<br/>Which maintenance operations<br/>recover the cost?"]
    RQ1 --> RQ3["RQ3<br/>Does a drift trigger beat<br/>a matched schedule?"]
    RQ2 --> RQ4["RQ4<br/>What does maintenance do to<br/>the accuracy–transparency trade-off?"]
    RQ3 --> RQ4
    RQ1 --> RQ5["RQ5<br/>When does rule authority<br/>help rather than harm?"]
    RQ4 --> RQ5
    classDef lead fill:#e8f0fe,stroke:#3367d6,color:#202124
    class RQ1,RQ2 lead
```

RQ1 and RQ2 lead the contribution whatever their outcome; RQ3–RQ5 qualify it. This order was fixed before any result of this study existed (outcome-to-claim map, §4.12.8), so that the framing cannot be chosen after the results are known.

RQ2 names four operations where the gap statement names three. Confidence refresh was added by Amendment 1, so that every maintenance change belongs to exactly one group (§3.4.4).

### 1.7.4 Results that would contradict the expectations

A question is only worth asking if the answer could come out the other way. Table 1.16 states, for each question, a result that would contradict the expectation, and confirms that it would be reported.

**Table 1.16 — What would count against each expectation**

| RQ | Expectation | A result that would contradict it | What the thesis would then say |
|---|---|---|---|
| RQ1 | Stale rules cost detection | The difference-in-differences is not above zero | Under these drifts, staleness did not measurably cost detection beyond the cost of fusion |
| RQ2 | None registered; the literature leans to learning over removal | Withdrawal receives most of the credit and passes the claim rule | Withdrawal contributed the largest share of the recovery, or "most" of it if its share is shown to exceed one half |
| RQ3 | No benefit of the trigger | Triggered maintenance is superior | Maintenance timed with detector updates outperformed a schedule |
| RQ4 | Detection up, coverage down | Coverage rises, or detection does not | The estimated trajectories, whatever their shape |
| RQ5 | Sign open. Distilled rules are expected to help only on valid-but-unfaithful rows, and label-induced rules to help more | Distilled rules help equally in other states, or label-induced rules do not help more | Rule authority helped, harmed, or made no detectable difference |

---

## 1.8 Scope and assumptions

The scope was fixed in Amendment 2 to the research gap (18 December 2026), before any outcome of this study existed. It is reproduced here because every finding of the thesis is conditional on it.

**Table 1.17 — Scope: what is studied and what is not**

| Dimension | In scope | Out of scope | Consequence for claims |
|---|---|---|---|
| Drift | Non-adversarial change in $`P_t(X, y)`$, labelled by construction mechanism: sudden or gradual covariate shift of the benign source; class-conditional shift of one attack family; introduction of an unseen attack family; natural drift in an independent dataset | Adversarial adaptation to the detector or rules; prior-probability shift (attack prevalence held near-constant in controlled scenarios) | No robustness-to-attack claim; no prevalence-change claim; no result is called "real concept drift" without an outcome-independent diagnostic |
| Labels | Complete and correct labels released after a fixed delay | Label scarcity, selective or budgeted labelling, label noise, partial verification | Every maintained arm and RQ1 validity depend on this assumption |
| Task | Binary (benign or attack) classification of flow records | Multiclass detection; packet-payload inspection; host-based detection | Results speak to binary flow detection only |
| Rule class | Conjunctive, axis-aligned rules of at most four conditions | Other formalisms (fuzzy, belief-rule, first-order, signatures with payload patterns) | Other rule formalisms are discussed in Chapter 2, not tested |
| Authority | Convex score fusion with weight λ on covered rows; abstention to the detector on cross-class conflict | Override, gating, cascades, learning to defer | RQ5 is conditional on fusion |
| Transparency | The share of decisions made with rule authority (coverage), refined by class-balanced correct symbolic coverage (MCSC) and qualified by fidelity | Human comprehension, trust, analyst workload | Write "transparency (rule coverage)", never unqualified "explainability" |
| Time | Logical time (row index); in the independent dataset, 500 rows are one recorded hour | Wall-clock deployment time | No deployment-time claim |
| Environments | Four controlled CIC-IDS2017 streams, two of them repeated on CSE-CIC-IDS2018, and one independent dataset with natural temporal order | Live production deployment | No claim of environmental generality without the independent dataset |

**Why these limits are reasonable, and what they cost.** The strongest assumption is the second row. Real label streams are incomplete and sometimes wrong. Complete, correct and late labels are the *most favourable* setting in which delayed-label maintenance can be studied: missing or wrong labels would add further sources of error to every maintained arm. The thesis therefore cannot say how maintenance performs when labels are scarce. It isolates the effect of delay from the effect of scarcity, and leaves the second to later work.

**Figure 1.14 — The scope as nested limits: each ring narrows what a finding can claim**

```mermaid
flowchart TB
    subgraph A["Machine-learning detectors under change"]
        subgraph B["Network intrusion detection, flow level, binary"]
            subgraph C["Hybrid: adaptive neural detector + rule layer sharing authority by convex fusion"]
                subgraph D["Non-adversarial drift; complete, correct labels after a fixed delay"]
                    E["<b>What a finding of this thesis is about</b>"]
                end
            end
        end
    end
```

---

## 1.9 Contributions, and the claims this thesis will not make

The contribution is **empirical and controlled**. It does not rest on the novelty of a mechanism. Table 1.18 lists the intended contributions next to the specific prior work each one must be distinguished from. Table 1.19 lists the claims that the thesis rules out in advance.

**Table 1.18 — Intended contributions (what became of each: Table 8.2)**

| # | Contribution | Distinguished from |
|---|---|---|
| C1 | A rule-by-rule, longitudinal measurement of **validity and fidelity** of a rule layer sharing authority with an adaptive neural detector under drift with delayed labels, with the **cost of stale authority** measured as a difference-in-differences against the same detector alone | Rule-decay studies: Vermeer et al. (2022), which measures activity (firing and alerts), and Katz & Livshits (2018), which uses simulated true and false positives of signatures; neither measures validity and fidelity inside a hybrid |
| C2 | **Combinatorial counterfactual knockouts** of four rule-lifecycle operator groups against a frozen-rule arm on a shared adaptive trajectory, with Shapley attribution | Single-operator ablations of evolving rule systems (e.g. eT2RFNN, S3PAFES, SSF); Shapley attribution over knockouts as a method (Keinan et al., 2004) |
| C3 | A **rule-layer** comparison of drift-triggered and budget-matched periodic maintenance | Triggered-versus-scheduled comparisons for **model retraining** (Simonetto et al., 2025; Sadeghian et al., 2026; Ceschin et al., 2024, with against without a drift detector only) |
| C4 | A **drift-time** account of the hybrid's accuracy–transparency trade-off in NIDS | Static hybrid transparency (Wang & Lin, 2021; Frost et al., 2024); explanation consistency under updates outside NIDS (Matsuno, 2024; Suzuki, 2026; Bansal et al., 2019) |
| C5 | Evidence on **when fused rule authority helps or harms** an adaptive detector, with moderators | Frozen hand-written rules fused with an adaptive spam filter (Cormack & Lynam, 2007) |
| C6 | A reusable **experimental design**, frozen before any outcome of this study, for isolating a rule layer's contribution on a shared adaptive trajectory | The conceptual proposal of lifecycle-ablation baselines for governed symbolic forgetting (Shahzad, 2026), which has no implementation |

(These contribution numbers are unrelated to the C1–C5 scoring scheme of an earlier gap wording, which appears only in Chapter 2 and is always labelled there.)

**Figure 1.15 — From research question to contribution**

```mermaid
flowchart LR
    RQ1 --> C1["C1 validity and fidelity over time,<br/>cost of stale authority"]
    RQ2 --> C2["C2 operator knockouts<br/>with Shapley attribution"]
    RQ3 --> C3["C3 trigger against schedule<br/>for a rule layer"]
    RQ4 --> C4["C4 trade-off over drift time"]
    RQ5 --> C5["C5 when rule authority<br/>helps or harms"]
    D["Shared-trajectory design"] --> C6["C6 reusable design"]
    D --> C1 & C2 & C3 & C4 & C5
```

**Table 1.19 — Claims this thesis will not make (binding)**

| Prohibited claim | Why |
|---|---|
| "The first adaptive neuro-symbolic IDS" | Neuro-symbolic IDS and adaptive rule-based IDS exist (Chapter 2) |
| "The first rule-evolving IDS" | Evolving fuzzy and rule-based IDS exist (e.g. SPAFIS, S3PAFES, IDSForge) |
| "The first study of rule staleness" | Rule decay is documented as activity (Vermeer et al., 2022, and others) |
| "The first framework for symbolic forgetting" | Proposed conceptually by Shahzad (2026); built detectors that remove rules by age or performance also exist (§2.11.2.3) |
| "Novel drift-gated rule lifecycle" | Drift-gated, validated, versioned, rollback-capable rule lifecycles exist, including in data planes (Chapter 2) |
| "Rules improve detection" (as a premise) | The rule layer is studied as an inspectable, versioned decision surface; its effect on detection is an outcome, not an assumption |
| Any claim about human comprehension, trust or analyst workload | Transparency is measured as rule coverage only |
| Any robustness-to-attack claim | Drift is non-adversarial by scope |

---

## 1.10 Research approach

### 1.10.1 A stage-gated project, written up as it goes

The project follows a **sequential, stage-gated (waterfall) lifecycle**. Each stage starts only when the one before it is complete, and this manuscript is written alongside the work: when a stage finishes, its part of the thesis is written. The current state is kept in [`docs/status.md`](../docs/status.md).

**Figure 1.16 — Project stages and the chapters each stage produces**

```mermaid
flowchart LR
    S1["Stage 1<br/>Research definition<br/>✅ complete"] --> S2["Stage 2<br/>Design<br/>✅ complete"]
    S2 --> S3["Stage 3<br/>Implementation<br/>(synthetic tests)<br/>✅ complete"]
    S3 --> S4["Stage 4<br/>Compute planning<br/>and early check<br/>✅ complete"]
    S4 --> S5["Stage 5<br/>Experiments<br/>✅ complete"]
    S5 --> S6["Stage 6<br/>Verification<br/>✅ complete"]
    S6 --> S7["Stage 7<br/>Analysis and write-up"]
    S1 -. writes .-> C1["Ch. 1 Introduction<br/>Ch. 2 Literature review<br/>Ch. 3 Problem statement<br/>Ch. 4 Proposed solution (first outline)<br/>Abstract (provisional)"]
    S2 -. completes .-> C4["Ch. 4 Proposed solution<br/>(frozen design)"]
    S3 -. writes .-> C5["Ch. 5 Implementation<br/>and verification"]
    S5 -. feeds .-> C6["Ch. 6 Results"]
    S7 -. writes .-> C7["Ch. 6 Results, Ch. 7 Discussion,<br/>Ch. 8 Conclusion, final abstract"]
```

### 1.10.2 The experiment in outline

The empirical method is a **controlled, paired, seed-replicated experiment**.
1. **Shared neural trajectory.** For each scenario and seed, one adaptive neural trajectory is computed and fixed.
2. **Rule-layer arms.** Every rule-layer arm is scored on that same trajectory. Arms differ only in how the rule layer is maintained, so a difference between two rule-layer arms is attributable to rule maintenance, not to differences in the neural detector.
3. **Inferential unit.** The seed is the inferential unit. Three of the seven scenarios are also repeated on eight further streams each, where the stream is the unit. A claim beyond one stream needs their agreement.
4. **Fixed in advance.** Hypotheses, margins, multiplicity corrections and the mapping from result patterns to headline claims were frozen on 22 December 2026 in a public repository, before any outcome of this study existed. This follows the logic of preregistration (Nosek et al., 2018), but no registry was used, and results of an earlier project were known (§4.13.3). Dated amendments up to 25 December, also made before any outcome of this study, added scenarios, comparisons and further streams, and extended the mapping; hypotheses, margins and tests stayed as they were.

**Figure 1.17 — The experiment in one picture: one detector history, many rule policies**

```mermaid
flowchart LR
    S["One time-ordered stream<br/>with delayed labels"] --> T["One adaptive neural trajectory<br/>computed once per seed, then fixed"]
    T --> N["No rules<br/><b>N</b>"]
    T --> F["Frozen rules<br/><b>F</b>"]
    T --> MD["Maintained at drift signals<br/><b>M-drift</b>"]
    T --> MP["Maintained on a schedule<br/><b>M-per</b>"]
    T --> K["Maintained with some<br/>operations switched off<br/><b>14 knockouts</b>"]
    T --> X["Secondary arms,<br/>estimation only<br/><b>M-lag, M-lf, M-reb</b>"]
    N & F --> R1["RQ1"]
    F & K & MD --> R2["RQ2"]
    MD & MP --> R3["RQ3"]
    F & MD & MP & K --> R4["RQ4"]
    N & MD --> R5["RQ5"]
```

### 1.10.3 Guarding against self-deception

An experiment with many arms, several outcomes and a preferred story offers many ways to be fooled. Table 1.20 lists the main ones and the guard against each. Chapter 4 gives the detail.

**Table 1.20 — Ways to be misled, and the guard adopted**

| Way to be misled | Guard |
|---|---|
| Attributing to rules what a luckier detector did | One shared neural trajectory for every arm |
| Blaming staleness for a cost that fusion always had | Difference-in-differences against the pre-drift period |
| Crediting a trigger for simply doing more maintenance | Same cap of opportunities and same evidence rule for trigger and schedule. The cap limits the number of maintenance steps and does not make it equal: the schedule used more (§6.11.6) |
| Reading "not significant" as "no difference" | Equivalence testing with a margin set beforehand |
| Counting windows or rules as independent evidence | The seed is the unit |
| Taking one stream of traffic for all traffic | Further streams that can take a wider claim away; other new attacks; corrected labels |
| Choosing the story after seeing the results | An outcome-to-claim map written beforehand |
| Tuning the design on its own results | Outcomes sealed until design, code and verification are complete |

---

## 1.11 Significance

**Table 1.21 — Who benefits from the answers, and how**

| Audience | What they gain |
|---|---|
| Researchers in ML-based intrusion detection | Evidence on whether hybrid neural–rule detectors need rule maintenance under drift, and a design for measuring it |
| Researchers in neuro-symbolic AI | An empirical test, in one demanding domain, of the idea that symbolic authority must be governed over time (Shahzad, 2026) |
| Stream-learning researchers | A rule-layer counterpart to the triggered-versus-scheduled retraining question |
| Explainable-AI researchers | A longitudinal, drift-time account of a transparency–accuracy trade-off, and a validity–fidelity decomposition of rule staleness |
| Security operations teams | Evidence, within the stated scope, relevant to whether to freeze, schedule or trigger rule maintenance in a hybrid detector, and to which maintenance actions matter |
| Auditors and reviewers of security ML | A way to ask whether the explanation attached to an alert still describes a valid rule and the current detector |

The wider point concerns maintenance as such. Sculley et al. (2015) argued that machine-learning systems tend to incur large ongoing maintenance costs, and that entangled components are one reason. A hybrid detector entangles two components on purpose. Whether the second component's upkeep pays for itself is a question any such system must face, and it can be answered only if the two can be told apart.

**Every outcome is useful.** The study does not need a favourable result to matter. Table 1.22 sets out what each main outcome would suggest to someone running such a detector, within the scope of §1.8.

**Table 1.22 — What each outcome would suggest in practice (written before any result of this study existed; §8.2 says what was found)**

| If the study finds… | …then, within scope, it would suggest |
|---|---|
| Staleness costs detection and maintenance recovers it | A hybrid's rules need a maintenance process as much as its model does |
| Staleness costs detection and maintenance recovers only part | Rule authority has a lasting price; whether to pay it depends on how much coverage it buys (RQ4) |
| No cost of staleness is shown | No case for maintenance was made under these drifts. Whether frozen rules are acceptable depends on how large a cost the interval still allows |
| A schedule does as well as a trigger | The simpler process is enough; a drift alarm for rules is not worth its complexity |
| Withdrawal does most of the work | Effort should go to removing stale rules |
| Rule authority harms overall | Rules may serve better as commentary than as decision-makers |

---

## 1.12 Structure of the thesis

**Table 1.23 — Chapters, their content and their status**

| Chapter | Content | Status (26 Dec 2026) |
|---|---|---|
| Front matter | Title, abstract, contents, abbreviations, notation, glossary | **Written** |
| 1 Introduction | Motivation, problem, aim, research questions, scope, contributions | **Written (Stage 1)** |
| 2 Literature review | Background and an adversarial review of prior work, organised in strands | **Written (Stage 1)** |
| 3 Problem statement | The exact gap, decomposed and formalised | **Written (Stage 1)** |
| 4 Proposed solution | The study design that answers the research questions | **Written in full (Stage 2)**, from the frozen protocol 1.4; not independently reviewed |
| 5 Implementation and verification | The program, the audit of the data, and the tests on made-up traffic | **Written (Stage 3)**; not independently reviewed |
| 6 Results | The computing plan, the early check, the runs, their verification, and all results | **Written (Stages 4 to 7)**; not independently reviewed |
| [7 Discussion](07-discussion.md) | Interpretation, threats to validity, implications | **Written (Stage 7)** |
| [8 Conclusion](08-conclusion.md) | Answers to RQ1–RQ5, limitations, future work | **Written (Stage 7)** |
| References | All works cited, with their verification status | **Checked against sources** |

The thesis is long, and few readers need all of it. Table 1.24 suggests routes.

**Table 1.24 — Reading routes**

| Reader | Route |
|---|---|
| Wants the idea in ten minutes | Abstract; §1.4.2; §1.5; Table 1.15 |
| Wants the result in ten minutes | Abstract; §§8.2–8.3; §6.20 |
| Wants the exact claim | §3.2; §3.3; Table 3.4 |
| Doubts the novelty | §2.1.16; §2.13; §3.9 |
| Doubts the design | §3.8; §4.4; §4.12; §4.16 |
| New to intrusion detection or drift | §2.3; §2.4; the glossary in the [front matter](00-front-matter.md) |
| Looking for one prior work | [References](references.md), then the section of Chapter 2 that cites it |
