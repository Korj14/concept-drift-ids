# Chapter 4 — Proposed solution and methodology: a controlled study of rule-layer maintenance

> **Manuscript status.** Written in outline at the close of Stage 1, and in full on 22 December 2026, when the design was completed and frozen. Two kinds of content appear, and each statement is marked by its source:
> - **[Decided]** — fixed in Stage 1 by the research gap's design requirements D1–D7 and Amendments 1 to 4 ([`docs/research-gap.md`](../docs/research-gap.md)). These do not change without a recorded amendment.
> - **[Protocol]** — taken from the study protocol, version 1.4 ([`docs/study-protocol.md`](../docs/study-protocol.md)), frozen on 22 December 2026 and amended the same day and on 24 and 25 December 2026 (§4.14.2). Several reviews by AI agents have corrected it, but **no independent person has reviewed it**, and the author decided to do without such a review. Any later change is a recorded amendment.
>
> Where the two differ, the protocol decides. The program that carries out this design is described in [Chapter 5](05-implementation.md), and the results in [Chapter 6](06-results.md). The numbers in this chapter are counts of raw data, calculations from the design, or invented examples, and each is labelled.

---

## 4.1 The solution in one paragraph

The thesis answers the five research questions with a **controlled, paired, seed-replicated experiment**. For each scenario and random seed:
1. One neural detector is trained, and one rule layer is distilled from it.
2. One adaptive neural trajectory is computed over a time-ordered flow stream with delayed labels, and then fixed.
3. A family of **rule-layer arms** is scored on that same fixed trajectory. The arms differ only in how the rule layer is maintained:
   - not at all (neural-only);
   - frozen;
   - at drift-signal events;
   - on a budget-matched schedule;
   - with any subset of the four lifecycle operator groups disabled;
   - rebuilt from scratch at drift-signal events.
4. Every maintained arm uses one common evidence rule, so arms differ only in *when* maintenance runs and *which* transitions it may publish.
5. Outcomes are measured per window: detection, coverage, class-balanced correct symbolic coverage, per-rule validity and per-rule fidelity.
6. Outcomes are compared within seed and analysed under a plan fixed in advance, with multiplicity control and a fixed mapping from result patterns to headline claims.

There are seven scenarios: four constructed CIC-IDS2017 streams, two constructed CSE-CIC-IDS2018 streams that repeat two of the four, and one stream sampled in time order from a recording of a production network, in an independent dataset, APPRAISE. Three of them are repeated on 24 further streams with other traffic, and two are repeated with nine other new attacks.

**Table 4.1 — The study in numbers (from the frozen protocol)**

| Quantity | Value | Section |
|---|---|---|
| Datasets | 3: CIC-IDS2017, CSE-CIC-IDS2018 (corrected), APPRAISE | §4.9 |
| Scenarios | 7: six constructed, one sampled from a recording in its order in time | §4.9 |
| Further streams | 24: eight each for SC5, SC6 and SC7, with other traffic | §4.9.6 |
| Other new attacks | 9: three in SC4, six in SC7 | §4.9.6 |
| Rule-layer arms | 21: N, F, M-drift, M-per, M-lag, M-lf, M-reb and 14 knockouts | §4.5 |
| External reference | 1: an adaptive random forest | §4.5.1 |
| Operator groups | 4, giving 16 combinations | §4.6 |
| Factor modules | 7 | §4.10 |
| Confirmatory hypotheses | 7: five on detection, two on rule coverage | §4.12.1 |
| Seeds per scenario | 40 to 120, set by a blinded rule | §4.12.6 |
| Rows per constructed scenario | 200,000: 60,000 for training, 20,000 for development, 120,000 in the stream | §4.9.1 |
| Label latency | 5,000 rows | §4.4 |
| Maintenance opportunities per arm | At most 4 per stream; 12 in SC5 | §4.5 |
| Smallest differences worth acting on | 0.03 MCC; 0.05 MCSC | §4.12.1 |

### 4.1.1 How the solution answers the problem

The word "solution" needs care. The problem of Chapter 3 is a lack of evidence, so its solution is **a study that produces that evidence**, not a new detector or a better rule-maintenance method. Table 4.2 matches each element of the problem with the element of the design that addresses it.

**Table 4.2 — From each part of the problem to the part of the solution**

| What is missing (Chapter 3) | What the solution provides | Section |
|---|---|---|
| A way to see the rule layer's effect apart from the detector's | One neural trajectory, computed once and shared by all arms | §4.4 |
| The cost of stale authority against the same detector alone | Arms N and F, and a difference-in-differences | §4.5, §4.12 |
| Knowledge of which operations recover the cost | Four operator groups that can be switched off independently; all 16 combinations | §4.6 |
| A fair comparison of trigger and schedule for rules | Same cap, same evidence rule, different clocks (the number of steps can still differ) | §4.5, §4.7 |
| The trade-off as a trajectory | Per-window detection and coverage for every arm | §4.11 |
| The conditions under which rules help | Factor modules for provenance, weight, latency, gate, capacity and evidence horizon | §4.10 |
| Validity and fidelity rule by rule | Two Wilson-bounded measures per rule and window | §4.11 |
| Protection against convenient readings | Hypotheses, margins and an outcome-to-claim map fixed beforehand | §4.12, §4.13 |

**Figure 4.1 — What is held fixed and what varies**

```mermaid
flowchart LR
    subgraph Fixed["Held fixed within a scenario and seed"]
        A["Data stream and label delay"]
        B["Neural detector states θ_t"]
        C["Initial rules R₀"]
        D["Evidence rule and acceptance gate"]
        E["Cap on opportunities"]
    end
    subgraph Varied["The treatment"]
        F["When maintenance opportunities open"]
        G["Which operator groups may publish"]
    end
    Fixed --> O["Outcome of each arm"]
    Varied --> O
    O --> X["Difference between two arms<br/>= effect of the rule-maintenance policy"]
```

(The neural-only arm N has no rules at all, so N against a hybrid compares *having* a rule layer with not having one. All arms share one decision threshold; see §3.5.8.)

---

## 4.2 Design principles

**Table 4.3 — Design requirements and how the solution meets each**

| Requirement (research gap §5) | Status | How the solution meets it |
|---|---|---|
| **D1 Arms** on one shared adaptive neural trajectory per seed: N, F, M-drift, M-per and the 14 knockouts | [Decided] | Two-phase design (§4.4): Phase A computes the trajectory once; Phase B scores every arm read-only on it |
| **D2 Factors**, each with its own contrast: trigger signal, rule provenance, authority weight, label latency, validation gate, detector capacity | [Decided] list; [Protocol] levels | Factor modules varied one at a time from the primary configuration (§4.10) |
| **D3 Scenarios**: at least three controlled drift types, plus an independent second flow dataset chosen against prior criteria | [Decided] | SC1–SC4 on CIC-IDS2017; SC6 and SC7 on CSE-CIC-IDS2018; SC5 on APPRAISE, a production network in another country (§4.9) |
| **D4 Statistics**: seeds chosen by power (at least 10), a synthesis fixed in advance, per-scenario reporting, effect sizes first | [Decided] requirement; [Protocol] procedure | Blinded sample-size re-estimation from 40 seeds (§4.12.6); random-effects synthesis (§4.12.5) |
| **D5 Information timing**: only past information; boundary evaluator-only; preprocessing fitted on training data | [Decided] | Test-then-update; delayed labels; evaluator-only boundary (§4.13) |
| **D6 Outcomes** per window and seed: detection, staleness constructs, transparency constructs, trigger timing, lifecycle events, compute cost | [Decided] | Outcome set (§4.11) |
| **D7 Integrity**: every run retained, analysis frozen before outcomes, figures from recorded evidence, nulls reported | [Decided] | Blinding and verification before unsealing (§4.13) |

**Figure 4.2 — Where each requirement acts along the study**

```mermaid
flowchart LR
    S["Scenarios<br/>D3"] --> A["Phase A:<br/>one shared detector history<br/>D1, D5"]
    A --> B["Phase B:<br/>rule-layer arms<br/>D1, D5"]
    B --> O["Outcomes per<br/>window and seed<br/>D6"]
    O --> T["Analysis over seeds<br/>and scenarios<br/>D4"]
    T --> H["Claims"]
    F["Factor modules<br/>D2"] -.-> A
    F -.-> B
    I["Integrity: everything kept,<br/>frozen, sealed<br/>D7"] -.-> O
    I -.-> T
```

---

## 4.3 The system under study

**Figure 4.3 — Components of the hybrid detector and where each is produced**

```mermaid
flowchart TB
    subgraph Offline["Before the stream (training and development partitions only)"]
        P["Preprocessing<br/>fitted on training partition"] --> B1["Detector B1 (MLP)<br/>128 → 64 units, ReLU, dropout 0.10<br/>threshold maximises development MCC"]
        B1 --> SUR["Surrogate tree, depth 4,<br/>fitted to B1's decisions"]
        SUR --> EX["Rule extraction"]
        EX --> GATE0["Acceptance gate"]
        GATE0 --> R0["Initial rule layer R₀<br/>(provenance P1: distilled)"]
        B1 --> TH["One threshold τ for every arm<br/>(the neural-only threshold)"]
    end
    subgraph Online["During the stream"]
        X["x_t"] --> NN["Neural detector θ_t<br/>(adapted at drift events)"]
        X --> RL["Rule layer R_t"]
        NN --> FU["Fusion on resolved-covered rows:<br/>λ·p_N + (1−λ)·p_R, λ = 0.5"]
        RL --> FU
        FU --> D["Decision ŷ_t = 1[s_t ≥ τ]"]
    end
    R0 --> RL
    B1 --> NN
    TH --> D
```

**Table 4.4 — Components**

| Component | Specification | Status |
|---|---|---|
| Task | Binary (benign or attack) classification of flow records | [Decided] (Amendment 2, S4) |
| Primary detector B1 | MLP, hidden layers of 128 and 64 units, ReLU, dropout 0.10; 68 flow features in the constructed scenarios and 16 in SC5; AdamW, at most 50 epochs, early stopping on development loss | [Protocol] |
| Capacity alternative B2 | FT-Transformer (Gorishniy et al., 2021): 3 blocks, token dimension 192, 8 heads; fallback is a residual MLP if infeasible | [Protocol] |
| Rule class | Conjunctive, axis-aligned, at most 4 conditions | [Decided] (Amendment 2, S4) |
| Rule provenance P1 | Distilled: a depth-4 surrogate tree fitted to the detector's decisions | [Decided] factor; [Protocol] details |
| Rule provenance P2 | Label-induced: a depth-4 tree fitted to training labels on the 12 features with the highest mutual information with the label; no detector input; no fidelity criterion in its gate | [Protocol] |
| Authority | Convex fusion with weight λ on resolved-covered rows; abstention to the detector on cross-class conflict | [Decided] (Amendment 2, S4) |
| λ | 0.5 primary; 0.7 and 0.9 as factor levels | [Decided] levels (D2) |
| Explainer used in rule generation | SHAP (GradientExplainer for both detectors) | [Protocol] |

### 4.3.1 Preparing the data

Every choice in this section uses training data only, or facts that hold for the whole file format [Protocol, protocol §5.1].

**Table 4.5 — From raw columns to model inputs (SC1–SC4)**

| Step | What is done | Why |
|---|---|---|
| 1 | Start from the 78 feature columns of the CIC-IDS2017 files | — |
| 2 | Remove `Destination Port` | It names a service, and SC1, SC3 and SC6 are built by withholding a service. The detector would be told the answer |
| 3 | Remove one duplicated column and eight columns that never vary | They carry no information. **68 features remain** |
| 4 | Replace each value x by sign(x)·ln(1 + \|x\|) | Flow sizes and durations span many orders of magnitude |
| 5 | Subtract the training mean and divide by the training standard deviation | Puts features on one scale without looking at later data |
| 6 | Limit the result to the range −10 to 10 | Keeps one extreme flow from dominating an update |

The transform keeps the order of values. A rule learned on transformed values can therefore be written in the original units, which is how an analyst would read it.

**Figure 4.4 — From 78 columns to 68 features**

```mermaid
flowchart LR
    A["78 feature columns"] -->|"minus 1"| B["Destination Port:<br/>names the service"]
    B -->|"minus 1"| C["Second copy of<br/>Fwd Header Length"]
    C -->|"minus 8"| D["Columns that never vary"]
    D --> E["68 features"]
```

In formula form, with $`m_j`$ and $`s_j`$ the mean and standard deviation of the transformed feature $`j`$ in the training partition:

```math
z_j = \min\!\left(10,\ \max\!\left(-10,\ \frac{\mathrm{sign}(x_j)\,\ln(1+|x_j|) - m_j}{s_j}\right)\right).
```

A feature that is constant in training becomes 0. The value −1 in the two columns for the initial TCP window means "not present" and is kept as it is. Table 4.6 follows five values through the steps.

**Table 4.6 — Five values of one feature through the transform (calculated; the training mean of 6 and standard deviation of 2 are invented)**

| Raw value x | sign(x)·ln(1 + \|x\|) | Standardised value |
|---|---|---|
| −1 | −0.69 | −3.35 |
| 0 | 0.00 | −3.00 |
| 100 | 4.62 | −0.69 |
| 10,000 | 9.21 | 1.61 |
| 1,000,000 | 13.82 | 3.91 |

Raw values from 0 to one million end up within seven units of each other, and their order is unchanged.

### 4.3.2 Training the detector and choosing the threshold

The detector is trained once per seed, with AdamW, for at most 50 epochs. Training stops when the development loss has not fallen for five epochs, and the best checkpoint is kept [Protocol].

**Table 4.7 — Training settings of the primary detector B1 ([Protocol], protocol §5.1)**

| Setting | Value |
|---|---|
| Loss | Binary cross-entropy, without class weights |
| Optimiser | AdamW, learning rate 0.001, weight decay 0.0001 |
| Batch size | 512 rows |
| Length | At most 50 epochs; stops after 5 epochs without a lower development loss |
| Checkpoint kept | The one with the lowest development loss |
| Regularisation | Dropout 0.10 |
| Threshold τ | The value from 0.01, 0.02, …, 0.99 with the highest development MCC; ties go to the value nearest 0.5, then to the lower one |
| Decision | Attack if the score is at least τ |

These settings are fixed in the protocol for every scenario. Only the stopping point and τ are chosen on development data, once per seed.

**Figure 4.5 — The primary detector, layer by layer (numbers of weights calculated, bias terms included)**

```mermaid
flowchart LR
    I["Input:<br/>68 features"] --> H1["Hidden layer 1:<br/>128 units, ReLU, dropout<br/>8,832 weights"]
    H1 --> H2["Hidden layer 2:<br/>64 units, ReLU, dropout<br/>8,256 weights"]
    H2 --> O["Output:<br/>one attack score, 0 to 1<br/>65 weights"]
    O --> T["Score at least τ:<br/>attack"]
```

The detector is small: 17,153 weights with 68 features, and 10,497 with the 16 features of SC5. Whether the results depend on this choice is what the capacity module looks at (§4.10).

**One threshold for every arm.** The detector gives a score between 0 and 1, and the threshold τ turns it into a decision. τ is chosen to maximise the development MCC of the *neural-only* detector, and every arm then uses it. The reason is a trap that an earlier draft fell into. If the hybrids had their own threshold, they would decide differently from the neural-only arm even on rows that no rule covers. Part of the "effect of rules" would then be an effect of thresholds.

### 4.3.3 Distilling the initial rules

**Figure 4.6 — From detector to initial rule layer**

```mermaid
flowchart LR
    D["Trained detector"] --> S["SHAP values on 1,000<br/>training rows"]
    S --> F["12 features the detector<br/>relies on most"]
    F --> T["Decision tree, depth ≤ 4,<br/>fitted to the detector's decisions"]
    D --> T
    T --> L["Each leaf becomes one rule<br/>(≤ 4 conditions)"]
    L --> G{"Passes the gate on<br/>development data?"}
    G -- yes --> R["Initial rule layer R₀"]
    G -- no --> X["Discarded"]
```

A tree of depth 4 has at most 16 leaves, so the initial rule layer has at most 16 rules. It may have fewer, or none. A seed with an empty rule layer is kept and reported, because leaving it out would make rule layers look more reliable than they are.

**Table 4.8 — Distillation step by step ([Protocol], protocol §5.1)**

| Step | What is done | Settings |
|---|---|---|
| 1. Choose features | Rank the features by the mean absolute SHAP value of the detector's logit (its output before it becomes a score between 0 and 1), and keep the 12 highest | GradientExplainer; 1,000 training rows explained against 100 background rows; half of each sample from each detector decision, as far as available |
| 2. Fit the tree | Fit a decision tree on those 12 features to the detector's *decisions*, not to the labels | Gini criterion; depth at most 4; at least 50 training rows per leaf |
| 3. Read off the rules | Each leaf becomes one rule: the conditions on the way from the root, and the leaf's majority decision as its class | Repeated bounds on one feature are reduced to the tightest |
| 4. Check | Each rule must pass the acceptance gate (§4.7) | On the development partition |

Figure 4.7 and Table 4.9 show steps 2 and 3 on a small invented tree.

**Figure 4.7 — A small surrogate tree (invented)**

```mermaid
flowchart TD
    A{"Packets per second<br/>above 900?"} -- "no" --> R1["Leaf 1: benign"]
    A -- "yes" --> B{"Bytes returned<br/>above 200?"}
    B -- "no" --> R2["Leaf 2: attack"]
    B -- "yes" --> C{"Packets per second<br/>above 5,000?"}
    C -- "yes" --> R3["Leaf 3: attack"]
    C -- "no" --> R4["Leaf 4: benign"]
```

**Table 4.9 — The four rules read from that tree (invented)**

| Leaf | Path from the root | Rule after reduction | Conditions |
|---|---|---|---|
| 1 | packets per second ≤ 900 | IF packets per second ≤ 900 THEN benign | 1 |
| 2 | > 900, bytes returned ≤ 200 | IF packets per second > 900 AND bytes returned ≤ 200 THEN attack | 2 |
| 3 | > 900, bytes returned > 200, > 5,000 | IF packets per second > 5,000 AND bytes returned > 200 THEN attack | 2: the bound of 900 is dropped, because 5,000 is tighter |
| 4 | > 900, bytes returned > 200, ≤ 5,000 | IF packets per second > 900 AND packets per second ≤ 5,000 AND bytes returned > 200 THEN benign | 3 |

The leaves of one tree never overlap, so the initial rules cannot contradict each other. Rules that enter later come from other trees and can.

### 4.3.4 How a rule and the detector share a decision

Each rule carries a **confidence** c: the lower confidence bound of its precision when it was last checked. The rule's score is built from c so that it lies on the rule's own side of the threshold, and the final score is a weighted average of the rule's score and the detector's. At λ = 0.5 the two have equal weight.

Written out [Protocol, protocol §5.6], with $`p_N`$ the detector's score:

```math
u = \min\!\big(1, \max(0, \tfrac{c - 0.5}{0.5})\big), \qquad
p_R = \begin{cases} \tau + (1-\tau)\,u & \text{attack rule}\\ \tau - \tau\,u & \text{benign rule}\end{cases}, \qquad
s = \lambda\, p_N + (1-\lambda)\, p_R .
```

The row is called an attack if $`s \ge \tau`$. If several active rules of one class cover a row, the highest confidence is used.

**Table 4.10 — What the fusion does, for a threshold of 0.5 and λ = 0.5 (calculated, not data)**

| Rule | Confidence c | Rule's score | Detector's score | Fused score | Decision | Who decided it |
|---|---|---|---|---|---|---|
| attack | 0.85 | 0.85 | 0.80 | 0.825 | attack | Both agree |
| attack | 0.85 | 0.85 | 0.30 | 0.575 | attack | The rule overrules the detector |
| attack | 0.85 | 0.85 | 0.10 | 0.475 | benign | The detector overrules the rule |
| benign | 0.985 | 0.015 | 0.80 | 0.408 | benign | The rule overrules the detector |
| benign | 0.985 | 0.015 | 0.99 | 0.503 | attack | The detector overrules the rule |

Three consequences follow, and all of them matter for reading the results later:
- **When rule and detector agree, the rule changes nothing.** A rule that copies the detector perfectly gives an explanation, but it can neither help nor harm detection.
- **Benign rules hold strong authority.** They must be at least 98% precise to be admitted, so their score lies close to 0. In the example, with a threshold of 0.5, the detector overrules one only when its own score is above 0.985. A benign rule that has gone stale can therefore hide attacks that the detector sees. This is one way in which stale rule authority can cost detection.
- **Refreshing confidence can do little for good benign rules.** While they pass, their confidence can move only between 0.98 and 1. A small effect of the refresh group G_cr is expected for this reason alone.

Figure 4.8 shows the same arithmetic for every possible pair of values. The black dots are the five rows of Table 4.10.

**Figure 4.8 — Who decides a covered row, at a threshold of 0.5 and λ = 0.5 (calculated, not data)**

![Two panels. Left, the rule says attack: at detector scores of 0.5 and above, rule and detector agree; below 0.5 the rule wins if the detector's score is at least one minus the rule's confidence. Right, the rule says benign: below 0.5 they agree; from 0.5 up the rule wins if the detector's score is below the rule's confidence.](figures/fusion-regions.svg)

*The orange area is where a rule changes the decision. It is large above the dashed bars, where admitted rules lie. For a benign rule at its bar of 0.98, it reaches from a detector score of 0.50 up to 0.98. How many decisions fell there is reported in §6.12.1.*

**Figure 4.9 — How far a rule can overrule the detector, by weight λ (calculated for a threshold of 0.5; attack rule with confidence 0.80, benign rule with 0.98)**

![A band around the threshold that narrows as λ grows. At λ 0.5 rules can change decisions with detector scores from 0.20 to 0.98, at 0.7 from 0.37 to 0.71, at 0.9 from 0.47 to 0.55.](figures/authority-by-lambda.svg)

*The two rules are taken at their admission bars. At λ = 0.9 a rule only settles cases in which the detector is nearly undecided. This is why the authority weight is one of the factors (§4.10).*

If rules of both classes cover a row, the rule layer abstains and the detector decides.

### 4.3.5 The parts of the system, their records, and who may read what

The sections above describe the parts one by one. This section puts them together as one system. It shows the logical design; Chapter 5 describes the program.

**Figure 4.10 — Parts of the experimental system and the data between them**

```mermaid
flowchart TB
    ST["Scenario stream<br/>rows in fixed order"] --> DET["Detector"]
    ST --> LAB["Label store:<br/>releases each label<br/>5,000 rows later"]
    DET --> MON["Error monitor"]
    LAB --> MON
    MON --> UPD["Neural updater"]
    LAB --> UPD
    UPD --> DET
    DET ==> TRAJ["Stored trajectory:<br/>scores, decisions,<br/>checkpoints, events"]
    TRAJ --> OPP["Opportunity control:<br/>events or clocks, cap, hold rule"]
    OPP --> GEN["Rule generator"]
    TRAJ --> GEN
    GEN --> GATE["Gate and<br/>lifecycle operator"]
    LAB --> GEN
    LAB --> GATE
    TRAJ --> GATE
    LAB --> EV
    ST -->|"inputs, for the<br/>label-free signal"| OPP
    GATE --> RB["Published rule layer"]
    RB --> FUS["Fusion"]
    TRAJ --> FUS
    FUS --> EV["Evaluator:<br/>sealed outcomes"]
```

The upper half, up to the stored trajectory, is Phase A. The lower half is Phase B, and it runs once per arm (§4.4). No arrow leads from the lower half back to the detector. Every part also reads the features of the rows it works on; these arrows are left out.

**Table 4.11 — Who may read what while a stream runs ([Decided] D5; [Protocol] §§5.2–5.4 and 9)**

| Part | Features of rows already seen | Detector's decisions | Labels already released | Labels not yet released | Later rows | The boundary |
|---|---|---|---|---|---|---|
| Detector, when it predicts | The current row | — | No | No | No | No |
| Supervised error monitor | No | Yes, those of the current checkpoint | Yes | No | No | No |
| Neural updater | Yes, and training rows | No | Yes | No | No | No |
| Label-free monitor | Yes | No | No | No | No | No |
| Rule generator | Yes | Yes, re-scored with the captured checkpoint | Yes | No | No | No |
| Gate and lifecycle operator | Yes | Yes, the stored ones | Yes | No | No | No |
| Schedule of M-per | No | No | No | No | No | No |
| Fusion | The current row | Yes, the current score | No | No | No | No |
| Evaluator, after the run | Yes | Yes | Yes | All labels | All rows | **Yes** |

Only the evaluator knows the boundary and sees all labels, and nothing it computes flows back into a run. Two automated results leave it early: the number of seeds and the verdict of the early check (§4.13).

**Figure 4.11 — The records the system will keep (logical view)**

```mermaid
classDiagram
    class Trajectory {
        scenario
        seed
        factor level
    }
    class Checkpoint {
        first row it predicts
    }
    class MonitorEvent {
        row
        detection or follow-up
    }
    class Arm {
        policy
        groups switched on
        cap
    }
    class Transaction {
        row opened
        completed or censored
        verdict on each rule and candidate
    }
    class Transition {
        kind
        operator group, none for a rebuild
    }
    class Rule {
        conditions, at most 4
        class
        confidence
        state
        failure streak
    }
    class RuleLayerVersion {
        first row it decides
    }
    Trajectory "1" --> "many" Checkpoint
    Trajectory "1" --> "many" MonitorEvent
    Trajectory "1" --> "many" Arm : read by
    Arm "1" --> "0 to 4; in SC5 0 to 12" Transaction
    Transaction "1" --> "0 or more" Transition
    Transition "many" --> "1" Rule
    Arm "1" --> "many" RuleLayerVersion
    RuleLayerVersion "many" --> "many" Rule : active rules
```

Because every transition is stored with its group, and every rule-layer version with the row from which it acts, any decision can be traced back to the rule, the evidence and the operation behind it.

---

## 4.4 The two-phase design

The core methodological device is the separation of the **neural trajectory** (Phase A) from the **rule-layer arms** (Phase B).

**Figure 4.12 — Phase A and Phase B**

```mermaid
flowchart LR
    subgraph PA["Phase A — once per scenario and seed (no rule layer)"]
        direction TB
        A1["Stream rows arrive<br/>test-then-update"] --> A2["Neural prediction p_N(x_t)<br/>stored"]
        A2 --> A3["Labels released after<br/>latency L = 5,000 rows"]
        A3 --> A4["ADWIN on delayed hard error<br/>δ = 0.002, checked every 32 rows"]
        A4 -- "error rises" --> A5["Neural update<br/>(500 steps: half recent rows,<br/>half training rows)"]
        A5 -. "15,000 rows later" .-> A6["One follow-up update"]
        A5 --> A1
    end
    PA ==> FIX["Fixed neural trajectory<br/>θ_t, stored decisions, monitor events"]
    subgraph PB["Phase B — read-only, every arm"]
        direction TB
        FIX --> N["N"]
        FIX --> F["F"]
        FIX --> MD["M-drift"]
        FIX --> MP["M-per"]
        FIX --> ML["M-lag"]
        FIX --> MLF["M-lf"]
        FIX --> K["K-S × 14"]
        FIX --> MR["M-reb"]
        FIX --> FAC["Factor arms that need no new<br/>Phase A (provenance, gate,<br/>horizon, λ)"]
    end
```

**Why this matters.** Within a scenario, seed and factor level, every arm reads the same detector states and the same stored neural decisions. A difference between two rule-layer arms can therefore come **only** from the rule layer. This includes N, because every arm uses the same threshold. The latency and capacity modules compute their own Phase A for each level, and arms are compared within a level. A difference in the neural trajectory between any two arms is treated as a critical defect [Protocol §5.2].

**Table 4.12 — What Phase A provides and what Phase B does with it**

| Computed once in Phase A | Used in Phase B for |
|---|---|
| Score and decision of the detector for every row | Arm N; the detector's share in every fused score; fidelity on the validation rows |
| Every checkpoint, with the row from which it acts | Re-scoring the generation rows; SHAP values for candidate rules |
| Events of the supervised monitor (updates and follow-ups) | Opening the opportunities of M-drift, M-reb and the knockouts; M-lag's clocks follow from them |
| The release of each label | The evidence of every maintained arm |

### 4.4.1 How the detector adapts

**The signal.** The monitor ADWIN (Bifet & Gavaldà, 2007) watches the detector's errors as their labels arrive. It compares older with newer errors and reports a change when the difference is too large to be chance. Only a *rise* in the error rate counts [Protocol].

**The update.** The detector continues training for 500 small steps. Half of each batch comes from the latest 10,000 labelled rows, and half from a fixed sample of the training data. The second half keeps the detector from forgetting what it knew.

**The pause.** After an update, the next must wait one label latency (and at least 1,000 rows). Until then no label exists for any prediction of the new detector, so nothing is known about it.

**Table 4.13 — Settings of neural adaptation ([Protocol], protocol §5.2)**

| Element | Setting |
|---|---|
| Monitor | ADWIN from the library `river`, δ = 0.002, a check every 32 rows, other parameters at their defaults |
| What it reads | The detector's hard errors, as labels arrive; after an update, only rows predicted by the new checkpoint |
| What counts | A rise: the mean of the retained window is above the mean before the cut. A fall is ignored |
| Least evidence | A detection with fewer than 2,000 matured rows is discarded, with no reset and no follow-up |
| Update | 500 steps on all layers; AdamW with a fresh state, learning rate 0.0003, weight decay 0.0001; dropout on |
| Batch | 256 rows, drawn with replacement: 128 from the latest 10,000 matured rows, 128 from a fixed random sample of 10,000 training rows |
| Pause | max(latency, 1,000) rows; a detection during the pause triggers an update when it ends |
| Follow-up | One more update, 15,000 rows later at the primary latency (latency + 10,000); an update triggered by a new detection replaces a pending follow-up; a follow-up schedules none |
| Takes effect | From the next prediction; training time is measured but does not delay the stream |
| Never changes | The threshold τ and the preprocessing |
| Number of updates | Not capped; reported |

**Figure 4.13 — States of the adaptation process**

```mermaid
stateDiagram-v2
    [*] --> Watching
    Watching --> Watching: a fall in errors, or too few matured rows
    Watching --> Updating: a rise in errors
    Watching --> Updating: follow-up is due
    Updating --> Pause: monitor is reset, new checkpoint acts from the next row
    Pause --> Pause: a detection is remembered
    Pause --> Watching: pause over, nothing remembered
    Pause --> Updating: pause over, a detection is remembered
```

**Figure 4.14 — Phase A as a procedure (protocol §5.2 in outline)**

```text
for each row t of the stream:
    1  predict row t with the current checkpoint; store score and decision
    2  release the label of row t − L
    3  if the current checkpoint predicted row t − L: give the monitor its error (1 = wrong, 0 = right)
    4  if the monitor reports a rise:
           fewer than 2,000 matured rows  →  discard the detection
           otherwise                      →  a detection is waiting
    5  if a detection is waiting and the pause is over:
           update the detector; reset the monitor; start a pause
           schedule one follow-up at t + L + 10,000 (it replaces any pending one)
       else if a follow-up is due at t:
           update the detector; reset the monitor; start a pause
    6  a new checkpoint acts from row t + 1; the event is stored
```

*L is the label latency, 5,000 rows in the primary configuration. The boundary does not occur anywhere in the procedure.*

### 4.4.2 Why each detected change leads to two updates

Labels arrive 5,000 rows late. When a sudden change is detected, almost everything the system can learn from is therefore still from *before* the change. Table 4.14 works through one case. It assumes that the monitor reacts 600 labelled rows after the first label from the new traffic arrives. That is an assumption for the example, not a measurement.

**Table 4.14 — One sudden change at row 40,000, followed through (calculated from the design; the detection time is assumed)**

| Row | Event | Evidence used | Share from after the change |
|---|---|---|---|
| 40,000 | The traffic changes | — | — |
| 45,000 | The first label of a changed row arrives | — | — |
| 45,600 | The monitor reports a change. The detector is updated, and M-drift opens an opportunity | Labelled rows 30,601–40,600 | **6%** |
| 45,601–55,600 | Validation rows arrive | — | 100% |
| 60,600 | The last validation label arrives, and transitions are published. The follow-up update runs, and M-drift opens a second opportunity | Labelled rows 45,601–55,600 | **100%** |
| 75,600 | The second transaction is published | Validated on rows 60,601–70,600 | 100% |
| 119,999 | End of the stream | 44,399 rows remain to show the effect | — |

Without the follow-up, new rules would be learned from evidence that is 94% out of date, and the monitor would then often stay silent. Signal-timed maintenance would look worse than it needs to, for a reason that has nothing to do with timing by a signal. The first opportunity is still useful: its validation rows are all new, so rules that have gone stale can be withdrawn at row 60,600.

**Figure 4.15 — How fresh the evidence for new rules is, by the row at which an opportunity opens (calculated for a sudden change at row 40,000)**

![A line that is at 0 percent until row 45,000, rises evenly to 100 percent at row 55,000 and stays there. The detection of the example, at row 45,600, lies at 6 percent; the follow-up at row 60,600 lies at 100 percent.](figures/evidence-share.svg)

*The first 5,000 rows after the change bring no label from the new traffic. Only from row 55,000 on do all of the latest 10,000 labelled rows come from after the change.*

The follow-up gives M-drift two opportunities per detected change. That is a judgement: without the second opportunity, signal-timed maintenance would act once, on evidence from before the shift.

### 4.4.3 Seeds

**Seeds** [Protocol]:
- Disjoint seed blocks per scenario: SC1 1000–1119, SC2 2000–2119, SC3 3000–3119, SC4 4000–4119, SC5 5000–5119, SC6 6000–6119, SC7 7000–7119.
- A seed controls detector initialisation, dropout, minibatch order, surrogate fitting, attribution sampling, replay and anchor sampling, and the phase of the M-per clocks. The RNG seeds for replay and anchor sampling are derived as SHA-256 of `"v2:<scenario>:<seed>:<stream>"`, truncated to 64 bits.
- The data stream itself is fixed per scenario.

**Table 4.15 — What differs between two seeds of one scenario, and what does not**

| Differs from seed to seed | The same for every seed |
|---|---|
| Initial weights, dropout and batch order of the detector | The rows of the stream and their order |
| Fitting of the surrogate tree; rows sampled for SHAP values | The training and development partitions |
| Rows drawn for updates (recent and training rows) | Every setting and threshold rule |
| Start of the clocks of M-per | The boundary |

The intervals over seeds therefore describe how much the *procedure* varies on one fixed stream. They say nothing about how much *environments* vary, or how much the choice of the traffic matters. That is why several scenarios are needed, why three of them are repeated on further streams (§4.9.6), and why their combination is read with care (§4.12.5).

**Table 4.16 — Seed blocks ([Protocol], protocol §5.5)**

| Used for | Seeds | How many are run |
|---|---|---|
| SC1 to SC7 | 1000–1119, 2000–2119, …, 7000–7119 | The first 40 of each block, then up to 120 (§4.12.6) |
| Factor modules with new runs; other new attacks; adaptive random forest | The first 10 of each block | 10 |
| Corrected dataset | The first 40 of each block | 40 |
| Further streams (§4.9.6) | Five each, from the start of the block + 200 + 10k for stream k, for example 6210–6214 | 5 |
| Early check (§4.13.1) | 8000–8039 and 9000–9039 | 40 each |

---

## 4.5 Arms

**Table 4.17 — Arms**

| Arm | Rule layer | Opportunities open at | Role | Status |
|---|---|---|---|---|
| **N** | none (λ = 1) | — | Neural-only reference | [Decided] |
| **F** | R₀, frozen | — | Frozen-rule comparator; the empty coalition | [Decided] |
| **M-drift** | R₀, all four groups | Neural updates: those triggered by the shared supervised error monitor, and their follow-ups | Primary maintained arm; the full coalition | [Decided] |
| **M-per** | R₀, all four groups | Equally spaced clocks, as many as the cap, with a random start per seed (Table 4.19) | Budget-matched schedule comparator | [Decided] arm; [Protocol] clocks |
| **M-lag** | R₀, all four groups | Each opened M-drift opportunity's clock + 10,000 rows; clocks past the end of the stream are dropped | Secondary: timing by the signal versus immediacy after a neural update | [Protocol] |
| **M-lf** | R₀, all four groups | Events of the label-free input-shift monitor (no neural update) | Secondary: trigger-signal contrast (D2) | [Decided] factor; [Protocol] monitor |
| **M-reb** | R₀, then replaced as a whole | As M-drift | Secondary: maintaining single rules against distilling a new layer each time | [Protocol] |
| **K-S** | R₀, groups S on | As M-drift | 14 non-empty proper subsets of {G_add, G_wd, G_re, G_cr} | [Decided] |

**Table 4.18 — What each comparison isolates, and what it cannot**

| Comparison | Isolates | Does not isolate |
|---|---|---|
| N against F, post minus pre | The change in the cost of rule authority after the drift | The reason a particular rule failed |
| M-drift against F | The total value of maintenance under this policy | The contribution of single operations |
| 16 coalitions | The contribution of each operator group, averaged over all combinations | Operations inside a group (e.g. addition from refinement) |
| M-drift against M-per | Timing by the supervised signal, synchronised with neural updates | Drift detection as such |
| M-lag against M-drift | The effect of acting later than the signal (descriptive) | A causal role of the signal |
| M-lf against M-drift | A different signal (descriptive) | The effect of being synchronised with neural updates, which also differs |
| M-drift against M-reb (§4.5.1) | The value of keeping, checking and replacing rules one by one, at the same moments and on the same evidence | Why single rules differ |
| M-drift against N | The net effect of a maintained rule layer | Which rows or rules produced it |

**Figure 4.16 — The arms and the comparisons between them**

```mermaid
flowchart LR
    N["N<br/>detector alone"] --- |"H1, change after the drift"| F["F<br/>frozen rules"]
    F --- |"HR"| MD["M-drift<br/>all groups, by signal"]
    N --- |"H5"| MD
    MD --- |"H3, H3m"| MP["M-per<br/>all groups, by schedule"]
    F --- |"H2, H2m: Shapley values"| K["14 knockouts<br/>some groups, by signal"]
    K --- |"H2, H2m"| MD
    MD -.- |"estimate"| ML["M-lag<br/>later than the signal"]
    MD -.- |"estimate"| MF["M-lf<br/>label-free signal"]
    MD -.- |"estimate"| MR["M-reb<br/>rebuilt each time"]
```

*Solid lines: comparisons with a hypothesis test. Dotted lines: estimates only.*

**Budget matching** [Protocol]:
- Every maintained arm has the same cap on opportunities, **4** per stream in the constructed scenarios and **12** in SC5, and uses the **same evidence rule** (§4.7).
- Realised counts are reported, not forced equal: opened, completed and censored transactions.
- A sensitivity analysis restricted to seeds in which M-drift and M-per completed the same number of transactions is reported descriptively.

**Table 4.19 — The clocks of the schedule, M-per (calculated from the design)**

| | SC1–SC4, SC6, SC7 | SC5 |
|---|---|---|
| Rows in the stream | 120,000 | 443,500 |
| Cap on opportunities | 4 | 12 |
| Distance between clocks | 20,000 rows | 31,678 rows (63 hours) |
| First clock, drawn per seed | row 20,000 to 39,999 | row 31,678 to 63,355 |
| Last clock, at the latest | row 99,999 | row 411,813 |

**Why the start is random.** A fixed schedule would always meet the drift at the same distance. In an earlier draft, one clock always fell 8,000 rows after the change, by accident of the numbers. A good result for the schedule could then have been luck. With a random start, the comparison averages over all the ways a schedule can meet a drift.

Figure 4.17 puts the arms on one time axis. It continues the example of Table 4.14.

**Figure 4.17 — When the maintained arms act after a sudden change at row 40,000 (calculated from the design; the detection at row 45,600 is assumed)**

![Bars on a time axis from row 0 to 120,000. M-drift opens at 45,600 and 60,600, M-lag at 55,600 and 70,600. M-per opens four times, 20,000 rows apart, starting at the earliest at row 20,000 and at the latest at row 39,999. Each bar lasts 15,000 rows and ends with publication.](figures/timing-example.svg)

*Depending on its start, the schedule opens its next opportunity between 0 and 19,999 rows after the change. If it opens at row 40,000, its candidate rules come only from old traffic, but its validation rows are all new.*

**Figure 4.18 — When each arm acts on one stream (schematic)**

```mermaid
timeline
    title Schematic stream (logical time →), boundary is evaluator-only
    Training and development : Preprocessing, B1, R₀, thresholds
    Early stream (pre region) : N, F unchanged : M-per clock 1
    Boundary b : drift begins (unseen by every arm)
    After the boundary : supervised monitor fires → neural update + M-drift opportunity, and again at the follow-up : M-lag opens 10,000 rows later : M-lf fires on input shift
    Mid stream : M-per clocks 2 and 3
    Late stream : further monitor events (cap of 4 per arm) : M-per clock 4
```

### 4.5.1 Two comparisons from outside the maintenance scheme

All the arms above are versions of one idea: keep a rule layer and change single rules. A reader may ask two simpler questions, and the design answers them since version 1.3 [Protocol, protocol §§4, 4.1].

**Why not rebuild all the rules each time?** The arm **M-reb** does that. It acts at the same moments as M-drift, uses the same evidence, the same candidate rules and the same gate. But it throws the old layer away and installs whatever passed. If nothing passes, the layer is empty and the detector decides alone. If M-reb does as well as M-drift, then keeping track of single rules brings no gain in detection, and the thesis will say so. What may still speak for maintenance is stability: how much the rules change between versions. That is reported beside it.

**Figure 4.19 — The same evidence, two ways of using it**

```mermaid
flowchart TD
    E["Opportunity: same clock, same evidence,<br/>same candidates, same gate"] --> P{"Validation completed"}
    P -- "M-drift" --> M1["Compare candidates and old rules,<br/>one by one"]
    M1 --> M2["Add, replace, merge, withdraw,<br/>reactivate, refresh"]
    M2 --> M3["Old rules that still hold<br/>stay in the layer"]
    P -- "M-reb" --> R1["Drop the whole old layer"]
    R1 --> R2["Install every candidate<br/>that passed the gate"]
    R2 --> R3["Empty layer if none passed:<br/>the detector decides alone"]
```

**Table 4.20 — Maintaining and rebuilding compared ([Protocol], protocol §4)**

| | M-drift: maintain | M-reb: rebuild |
|---|---|---|
| When it acts | At updates of the detector | The same |
| Evidence, candidates, gate | Common evidence rule | The same |
| An old rule that still holds | Stays, unless a better related rule replaces it or a larger one absorbs it | Is dropped; may return only if the new tree finds it again |
| Memory of failures, reactivation | Yes | No |
| Operator groups | Four, can be switched off | Do not apply; takes no part in RQ2 |
| If nothing passes | Rules that did not fail stay | Empty rule layer; such cases are counted |
| Status in the analysis | Main arm | Estimate with interval; no hypothesis |

**How good is the system compared with something established?** An **adaptive random forest** (Gomes et al., 2017) runs on the same streams, with the same features and the same late labels. It is a known method for changing streams, and several of the reviewed intrusion-detection studies use it (§2.5). Every setting is the default of the software library. It is a point of reference, not an arm: it has no rules and is another kind of model, so the comparison says nothing about rule maintenance. It runs on 10 seeds per scenario. If it detects better than the hybrid, this is stated among the main results. One weakness is known beforehand: in one study with late labels, such a forest did better without its drift detectors (Ceschin et al., 2024).

Both comparisons give estimates only. They add no hypothesis, and the wording for each possible result is fixed (protocol §8.7).

**Table 4.21 — The adaptive random forest as a reference ([Protocol], protocol §4.1)**

| Aspect | Setting |
|---|---|
| Method | Gomes et al. (2017): a forest in which each tree has its own drift detectors and is replaced when they fire |
| Implementation | `ARFClassifier` of the library `river`, every parameter at its default: 10 trees, ADWIN for warnings and for drift |
| Data | The same features, preprocessing and label latency as the detector |
| Order of work | Learns the training partition once, in row order; then predicts each row before it learns the row whose label has just arrived |
| Threshold | Chosen on the development partition by the same rule, on its own scores |
| Seeds | The first 10 of each block |
| Reported | N, F and M-drift against the forest, before and after the change, with 95% intervals |
| Not claimed | Anything about rule maintenance, or about beating the best methods known |

---

## 4.6 Operator groups and the rule lifecycle

### 4.6.1 Mapping of every transition to exactly one group

**Table 4.22 — Operator groups (complete mapping, [Decided] groups; [Protocol] mapping)**

| Group | Transitions and side effects published only when the group is on |
|---|---|
| **G_add — integration and re-evaluation** | `new_addition`; `refined` with its paired `refined_predecessor` (one atomic replacement); `merge_consolidation` with the `merged` inputs (atomic); cross-class replacement in which the candidate dominates and the incumbent is demoted (atomic); publication of an `unresolved_cross_class_conflict` relation; every outcome of re-evaluating existing rules against each other |
| **G_wd — failure withdrawal** | Demotion of an active incumbent after a failed validation (`quality_failed`); retirement after the second consecutive failure (`retired`) |
| **G_re — reactivation** | `demoted → active` and `retired → active` (`reactivated`) |
| **G_cr — confidence refresh** | Updating a retained rule's confidence at completed opportunities |

**Rules of the mapping** [Protocol]:
- **Evidence does not depend on the flags.** Candidate generation and validation run in every maintained arm whatever the flags. The flags control only what is *published*, so the evidence is identical across knockouts.
- **The operator acts only on the published state.** A failed validation whose demotion cannot be published (G_wd off) is logged as `withdrawal_suppressed`, and the rule's failure streak does not advance.
- **Atomic replacements are not split** across groups.
- **Completeness.** If any effect outside this table is published, the implementation tests fail.
- **Identities.** All groups off ≡ F; all groups on ≡ M-drift.
- **Structural dependency.** G_re can act only on rules withdrawn through G_wd or by G_add (a replacement, a merge or a re-evaluation). A coalition with G_re but neither of the others equals the same coalition without G_re. This is reported as a structural property, not a finding.

**Figure 4.20 — The 16 combinations of the four operator groups**

![A lattice with five levels. At the bottom no group is on, which is arm F; at the top all four are on, which is arm M-drift. Lines join combinations that differ by one group. The combinations “re” and “re, cr” are marked as equal by structure to the same combination without “re”.](figures/coalitions.svg)

*Each line adds one group. The Shapley value of a group averages its effect over all the lines that add it, weighted by the number of orders in which that can happen (§3.5.6).*

**Table 4.23 — What still happens when a group is switched off ([Protocol], protocol §3)**

| Group off | Still happens | Does not happen |
|---|---|---|
| G_add | Candidates are generated and validated | No candidate enters; no rule is replaced or merged; no rule is demoted because of a rule of the other class |
| G_wd | Every rule is checked; a failure is logged as `withdrawal_suppressed` | No demotion or retirement for failing; the count of failures does not advance |
| G_re | Rules that are out are checked again each time | None of them returns |
| G_cr | Every rule is checked | Confidence stays as it was when the rule was last published |

### 4.6.2 A worked example of the attribution

The idea of sharing out recovery among operations is easier to see with numbers. The values in Table 4.24 are **invented**. They describe a case in which withdrawal and addition reinforce each other, and reactivation is useful only if withdrawal is on.

**Table 4.24 — Invented post-drift MCC of the 16 coalitions (illustration only, not results)**

| Groups on | MCC | Groups on | MCC |
|---|---|---|---|
| none (= F) | 0.60 | add, wd | 0.72 |
| add | 0.64 | add, re | 0.64 |
| wd | 0.66 | add, cr | 0.65 |
| re | 0.60 | wd, re | 0.68 |
| cr | 0.61 | wd, cr | 0.67 |
| add, wd, re | 0.74 | re, cr | 0.61 |
| add, wd, cr | 0.73 | add, re, cr | 0.65 |
| wd, re, cr | 0.69 | all (= M-drift) | 0.75 |

The whole recovery is 0.75 − 0.60 = 0.15. The Shapley values divide it as follows.

**Table 4.25 — Three ways to credit the same operations (calculated from Table 4.24)**

| Group | Effect alone (added to F) | Effect of removing it from M-drift | Shapley value |
|---|---|---|---|
| Addition and refinement | 0.04 | 0.06 | 0.05 |
| Withdrawal | 0.06 | 0.10 | 0.08 |
| Reactivation | 0.00 | 0.02 | 0.01 |
| Confidence refresh | 0.01 | 0.01 | 0.01 |
| **Sum** | 0.11 | 0.19 | **0.15 = whole recovery** |

In this example the interactions are positive and pairwise. Effects measured alone then add up to too little, because they miss the interactions, and effects of removal add up to too much, because they count each interaction twice. (With negative interactions the errors reverse.) Of the three, only the Shapley values always add up to the recovery that was actually obtained (§3.5.8, Property 4). The example also shows the tilt discussed in §3.6: half of the value created by reactivation is credited to withdrawal, on which it depends. This is why a claim that withdrawal *dominates* needs more than the largest Shapley value (§4.12.1).

**Figure 4.21 — The three ways of giving credit, side by side (invented numbers of Table 4.25)**

![Grouped bars for the four operator groups and their sum. The effects measured alone sum to 0.11, the effects of removal to 0.19, and the Shapley values to 0.15, which is the recovery obtained.](figures/shapley-example.svg)

### 4.6.3 Rule lifecycle

**Figure 4.22 — Rule states and transitions, with the group that publishes each ([Protocol]; full specification in the study protocol, §5.6)**

```mermaid
stateDiagram-v2
    [*] --> Candidate: generated at an opportunity<br/>(from matured-label evidence)
    Candidate --> Rejected: fails acceptance gate
    Candidate --> Active: passes gate<br/>[G_add, as new_addition / refined / merge]
    Active --> Active: confidence refresh [G_cr]
    Active --> Demoted: first failed validation [G_wd]
    Active --> Demoted: replaced, merged, or beaten by a rule of the other class [G_add]
    Demoted --> Retired: second consecutive failure [G_wd]
    Demoted --> Active: re-validates [G_re]
    Retired --> Active: re-validates [G_re]
    Rejected --> [*]
```

Only **Active** rules take part in fusion. Demotion removes a rule from fusion at once, handing its rows back to the neural detector. Demoted and retired rules are not forgotten: they are checked again at every later opportunity and can return.

Table 4.26 follows one invented rule through four opportunities, in three arms. The verdicts are the same in all three, because evidence does not depend on the groups.

**Table 4.26 — The life of one rule in three arms (invented verdicts; states follow protocol §5.6)**

| Opportunity | Verdict | All groups on | G_wd off | G_re off |
|---|---|---|---|---|
| Before | — | Active, 0 failures | Active, 0 failures | Active, 0 failures |
| 1 | Failed | Demoted, 1 failure | Active; withdrawal suppressed, still 0 | Demoted, 1 failure |
| 2 | Failed | Retired, 2 failures | Active; withdrawal suppressed, still 0 | Retired, 2 failures |
| 3 | Undecided | Retired, still 2 | Active | Retired, still 2 |
| 4 | Passed | **Active again**, 0 failures | Active | **Stays retired**, 0 failures |

It is assumed that no other rule replaces this one or already does its work.

**Table 4.27 — What each verdict means for a rule, by its state (all groups on)**

| State when the opportunity opened | Passed | Undecided | Failed |
|---|---|---|---|
| Active | Stays, failures set to 0; a better related candidate can still replace it, and a larger rule can absorb it | Stays, failures unchanged; a better related candidate can still replace it | Replaced if a passing candidate is the same or related; otherwise demoted |
| Demoted | Returns, unless an active rule already does its work | Stays demoted | Retired once it has 2 failures in a row |
| Retired | Returns, unless an active rule already does its work | Stays retired | Stays retired |

*A failed active rule can also be demoted because a passing rule of the other class covers much the same traffic. A rule that was replaced or merged without failing starts its time outside with 0 failures.*

### 4.6.4 What happens at the end of a validation

When the last validation label has arrived, every candidate and every existing rule is checked, and the changes are made in a fixed order [Protocol, protocol §5.6]. The order matters, because one change can make another unnecessary.

**Table 4.28 — The five steps of the lifecycle operator**

| Step | What happens | Group |
|---|---|---|
| 1. New rules | Each candidate that passed is compared with the existing rules. It is added, replaces a rule, or is dropped as a repeat | G_add |
| 2. Existing pairs | If at least 95% of a rule's rows are covered by another of the same class, and both passed, it is merged into it. If two rules of opposite classes overlap by at least half, and one passed and the other failed, the failed one is demoted | G_add |
| 3. Withdrawal | Active rules that failed are demoted. Rules that were already demoted are retired at their second failure in a row | G_wd |
| 4. Return | Rules that were already out and now pass become active again, unless an active rule already does their work | G_re |
| 5. Refresh | The confidence of the remaining active rules is updated | G_cr |

**When are two rules "the same"?** The rules come from different trees, so their conditions almost never match exactly, even when they mean the same thing. They are therefore compared by the traffic they cover. If two rules of one class share at least 95% of their rows, they are the same rule. From 50% to 95% they are related, and the better one is kept.

The share is the **Jaccard index** J of the validation rows the two rules cover: the rows covered by both, divided by the rows covered by at least one.

**Table 4.29 — How the overlap of two rules is read (invented row counts; limits from protocol §5.6)**

| Rows of rule A | Rows of rule B | Covered by both | J | Reading for two rules of one class |
|---|---|---|---|---|
| 1,000 | 1,000 | 980 | 0.96 | The same rule |
| 1,000 | 900 | 850 | 0.81 | Related: a candidate replaces an active rule only if that rule failed or the candidate is more precise |
| 1,000 | 900 | 300 | 0.19 | Different rules: both can stay |
| 1,000 | 200 | 195 | 0.19 | Different by J, but 97.5% of B lies inside A: if both are active and passed, B is merged into A |

For two rules of *opposite* classes, a J of at least 0.50 matters only if one passed and the other failed. The failed one is then demoted. Otherwise both stay, and on the rows that both cover the rule layer abstains.

**Figure 4.23 — What happens to a candidate rule that passed the gate**

```mermaid
flowchart TD
    C["Candidate passed"] --> A{"Same as an active rule?"}
    A -- yes --> A1{"Did that rule fail?"}
    A1 -- yes --> REP["Replaces it"]
    A1 -- no --> DROP["Dropped"]
    A -- no --> R{"Related to an active rule?"}
    R -- yes --> R1{"That rule failed, or<br/>candidate more precise?"}
    R1 -- yes --> REP
    R1 -- no --> DROP
    R -- no --> O{"Overlaps a failed rule<br/>of the other class?"}
    O -- yes --> SW["Added, and that<br/>rule demoted"]
    O -- no --> ADD["Added as a new rule"]
```

Candidates are not compared with rules that are already out. If the tree finds an old rule again, it enters as a new one, and the old copy stays out. Reactivation is therefore credited only with rules that were not learned again at the same opportunity. This is a property of the design, and it is stated beside every result on reactivation.

If a group is switched off in a knockout arm, candidates are still generated and validated, but the steps of that group are not published. The evidence is then the same in all 16 combinations. The operator always acts on the rules that arm has published, never on a hidden rule base with all groups on.

---

## 4.7 The common evidence rule

Every maintained arm uses one evidence rule, whatever opens its opportunities [Protocol §5.4]. This removes any difference in evidence rules between the drift-triggered and scheduled arms. They can still differ in how many opportunities open and complete, which is reported (§4.5).

**Figure 4.24 — Order of events at an opportunity opened at clock t**

```mermaid
sequenceDiagram
    autonumber
    participant S as Stream
    participant NN as Neural detector (Phase A, fixed)
    participant L as Label store
    participant OP as Rule-maintenance operator
    participant RL as Published rule layer
    S->>NN: prediction for row t committed
    L->>L: labels due at t released
    NN->>NN: monitor read, any neural update made
    OP->>RL: any transaction due at t is completed and published
    Note over OP: a new opportunity is opened LAST
    OP->>NN: capture the detector effective for prediction t+1
    OP->>L: generation evidence: latest 10,000 labelled rows
    OP->>OP: generate candidates (depth-4 tree, ≤ 4 conditions)
    S->>NN: next 10,000 rows predicted (validation evidence)
    Note over S,NN: the detector may change here, stored decisions are kept as made
    L->>OP: last validation label arrives, 5,000 rows later
    OP->>OP: gate and incumbent checks
    OP->>RL: publish only transitions whose group is ON
```

One transaction therefore takes 15,000 rows from opening to publication at the primary latency: 10,000 rows of validation evidence and 5,000 rows of waiting for labels.

**Figure 4.25 — The five steps at every row t ([Protocol], protocol §5.4)**

```mermaid
flowchart LR
    A["1. Row t is<br/>predicted"] --> B["2. Labels due<br/>at t are released"]
    B --> C["3. Monitors are read;<br/>the detector may be updated"]
    C --> D["4. A transaction whose last label<br/>came in is completed and published"]
    D --> E["5. A new opportunity<br/>may be opened"]
    E --> F["New checkpoints and rules<br/>act from row t + 1"]
```

The order settles cases that would otherwise be open. A transaction that ends at row t is published before a new one can open at t. Together with the hold rule (§4.8) and the spacing of M-per's clocks, this means that two transactions of one arm never overlap. And because the detector is updated in step 3, an opportunity opened in step 5 already works with the new detector.

**Figure 4.26 — Phase B as a procedure, for one maintained arm (protocol §§5.3–5.6 in outline)**

```text
start with the active rules R0 and no transaction
for each row t of the stream:
    1  decide row t: fuse the stored score with the active rules that cover it
    2  release the label of row t − L
    3  note whether this arm is due to act: its signal has fired now or is being held, or its clock has come
    4  if a transaction is pending and its last validation label came in at t:
           give every candidate and every existing rule its verdict
           publish the changes whose operator group is on (M-reb: replace the whole layer)
           the transaction is completed
    5  if the arm is due, no transaction is pending, 10,000 labels have matured
       and the cap is not used up:
           capture the detector that will predict row t + 1
           build candidate rules on the latest 10,000 labelled rows
           rows t + 1 to t + 10,000 become the validation rows
       else if a signal is waiting: hold it (one at most; a later signal replaces it)
    6  published rules act from row t + 1
at the end of the stream: a transaction still pending is counted as censored
```

**Table 4.30 — Three checks with one gate, and how their evidence differs**

| | Initial rules R₀ | Candidate rules | Existing rules |
|---|---|---|---|
| Built from | Training partition, 60,000 rows in the constructed scenarios | Latest 10,000 labelled rows | — |
| Detector whose decisions the tree copies | The trained one | The one captured at the opportunity | — |
| Screen before validation | None | At least 25 rows covered; precision and fidelity in the sample at or above their bars | None |
| Checked on | Development partition | The next 10,000 rows of the stream | The same 10,000 rows |
| Possible verdicts | Passed or not | Passed or not | Passed, undecided or failed |

**If the detector changes during validation.** Earlier drafts cancelled the transaction. That rule was dropped after review, because it did not treat the arms alike. M-drift opens its opportunities at updates, while the clocks of M-per ignore them, so the schedule would have lost more transactions for a reason unrelated to timing. Now the transaction continues. The stored decisions of both detector versions are used, and a rule that fits only the old version loses fidelity and fails in the ordinary way.

**Table 4.31 — The acceptance gate ([Protocol])**

| Criterion | Threshold |
|---|---|
| Covered rows | ≥ 25 |
| Precision, one-sided Wilson 95% lower bound | ≥ 0.80 for an attack rule; ≥ 0.98 for a benign rule |
| Fidelity to the detector's stored decisions on the validation rows, one-sided Wilson 95% lower bound | ≥ 0.90 |
| Rule length | ≤ 4 conditions |

**Why benign rules face a higher bar.** At 10% attacks, a benign rule that covers all traffic is already 90% precise. A bar of 0.80 would accept it, and could never show it to be stale.

**What the gate implies for small rules.** With a perfect record, an attack rule needs 25 covered rows, which is what the fidelity bound requires (Table 2.26), and a benign rule needs 133. An earlier draft added point estimates, a support minimum and a bootstrap criterion. They were dropped, because the first two never decided anything and the third tested the same uncertainty twice.

**Figure 4.27 — The Wilson lower bound of a rule that has made no mistake (calculated)**

![A curve that rises with the number of covered rows. It crosses 0.90 at 25 rows and 0.98 at 133 rows.](figures/wilson-support.svg)

**Passing, failing, and neither.** A rule that does not pass has not necessarily failed. The gate asks whether the evidence shows the rule to be *good*. Withdrawal asks whether it shows the rule to be *bad*. Between the two lies a zone in which the evidence is too thin to say, and there the rule is left as it is.

**Table 4.32 — Three possible verdicts on an existing rule (calculated with one-sided 95% Wilson bounds; fidelity assumed to be in order)**

| Rule | Covered rows | Correct | Precision | Lower bound | Upper bound | Bar | Verdict |
|---|---|---|---|---|---|---|---|
| attack | 25 | 25 | 1.000 | 0.902 | 1.000 | 0.80 | Passed |
| attack | 100 | 90 | 0.900 | 0.840 | 0.939 | 0.80 | Passed |
| attack | 100 | 82 | 0.820 | 0.749 | 0.875 | 0.80 | Undecided: not withdrawn for this |
| attack | 100 | 70 | 0.700 | 0.620 | 0.769 | 0.80 | Failed: demoted |
| benign | 132 | 132 | 1.000 | 0.980 (just below) | 1.000 | 0.98 | Undecided |
| benign | 133 | 133 | 1.000 | 0.980 (just above) | 1.000 | 0.98 | Passed |
| benign | 9,000 | 8,850 | 0.983 | 0.981 | 0.985 | 0.98 | Passed |
| benign | 9,000 | 8,770 | 0.974 | 0.972 | 0.977 | 0.98 | Failed: demoted |

An earlier draft counted thin evidence as failure. A sound rule could then be withdrawn only because 10,000 stream rows gave it less evidence than the 20,000 development rows that had admitted it, and this would have looked like staleness.

**Figure 4.28 — Verdict by observed precision and number of covered rows (calculated; fidelity assumed to be in order)**

![Two panels, for attack rules and benign rules. The zone “undecided” lies between “passed” above and “failed” below. It is wide for few rows and narrows as rows are added.](figures/verdict-zones.svg)

*The black dots are the rules of Table 4.32. The scales of the two panels differ. For an attack rule with 25 rows, the grey zone reaches from a precision of about 0.67 to about 0.93. With 10,000 rows it almost vanishes.*

The P2 (label-induced) rules have no fidelity criterion. The accept-all level of the validation-gate factor publishes every candidate without the gate.

---

## 4.8 Drift signals

**Table 4.33 — The two drift signals**

| Signal | Input | Method | Triggers neural update? | Used by | Status |
|---|---|---|---|---|---|
| Supervised neural-error monitor | Neural-only delayed hard error (matured labels) | ADWIN (Bifet & Gavaldà, 2007), δ = 0.002, checked every 32 rows; rises only; one follow-up update | **Yes** | Phase A; M-drift; M-lag (derived); knockouts | [Decided] type (gap §4 clarification 1); [Protocol] settings |
| Label-free input-shift monitor | Squared Mahalanobis distance of preprocessed features (training mean; Ledoit–Wolf shrinkage covariance), mapped through its empirical CDF on the development partition | ADWIN, δ = 0.002, every 32 rows; change in either direction; reset after each detection; one follow-up opportunity, as for the supervised monitor | No | M-lf | [Protocol] |

**Hold rule** [Protocol]. In every triggered arm, a signal that arrives while a transaction is pending, or before 10,000 labels have matured, is held, and opens an opportunity as soon as that is possible. At most one signal is held, and a later one replaces it, so several signals during one transaction lead to one opportunity.

**Table 4.34 — The hold rule in one example (invented signals; rows calculated from the design)**

| Row | Event | Consequence |
|---|---|---|
| 46,000 | A signal arrives | An opportunity opens; it will take until row 61,000 |
| 52,000 | A second signal | Held |
| 58,000 | A third signal | Replaces the second one |
| 61,000 | The transaction is completed and published | The held signal opens the next opportunity in the same row |

Up to row 61,000, three signals led to two opportunities. Only opportunities that open count against the cap. The follow-up of the last detection, due at row 73,000, is left out here.

**Figure 4.29 — How the label-free monitor turns a row into a signal ([Protocol], protocol §5.3)**

```mermaid
flowchart LR
    A["New row,<br/>preprocessed"] --> B["Distance from the training data<br/>(squared Mahalanobis distance)"]
    B --> C["Rank among the distances of the<br/>development rows, 0 to 1"]
    C --> D{"ADWIN: has the level changed,<br/>up or down?"}
    D -- "no" --> E["Next row"]
    D -- "yes" --> F["Signal now, and one follow-up<br/>15,000 rows later: M-lf may act;<br/>the detector is not updated"]
```

**Table 4.35 — What each signal can and cannot notice (from the definitions and the sources cited below)**

| | Supervised error monitor | Label-free monitor |
|---|---|---|
| Needs labels | Yes | No |
| Can react to a change | One label latency later at the earliest | As soon as changed rows arrive |
| Notices | A rise in the detector's errors | A change in how far the inputs lie from the training data, up or down |
| Is blind to | Any change that does not raise the detector's errors | A change in what the inputs *mean*, if the inputs look the same; a change in the inputs that leaves these distances as they were |
| May fire without need | By chance, like any statistical test | By chance, and on shifts that do no harm |
| Drives neural updates | Yes | No |

**Threats from the literature** (Chapter 2, §2.9):
- A label-free gate can miss a change in $`P(y \mid X)`$ altogether: in one study it left all four label-free proxies unchanged (Solozobov, 2026; read at abstract level). It can also fire on shifts that do no harm, because it does not see errors.
- Features with the largest covariate shift may be anti-correlated with those whose class relationship changes (Pacheco & Pedroso, 2026), so a $`P(X)`$ gate can miss the drift that matters.

M-lf is therefore secondary and descriptive.

---

## 4.9 Scenarios

**Table 4.36 — Scenarios ([Decided] mechanisms; [Protocol] roles and attack-family choices)**

| ID | Mechanism label (Amendment 2) | Dataset | Role |
|---|---|---|---|
| SC1 | Sudden covariate shift of the benign source | CIC-IDS2017 (constructed stream) | Exploratory: the hypotheses came from earlier results on a stream of this kind (§4.13.3); pooled only in sensitivity analyses |
| SC2 | Class-conditional shift of one attack family (DoS GoldenEye, from fully answered to not fully answered) | CIC-IDS2017 | Confirmatory |
| SC3 | Gradual covariate shift of the benign source; post region from the start of the ramp | CIC-IDS2017 | Confirmatory |
| SC4 | Introduction of an unseen attack family (FTP-Patator) | CIC-IDS2017 | Confirmatory |
| SC5 | Natural drift (mechanism not asserted) | APPRAISE, in its order in time, 500 flows per hour | Confirmatory; the only stream whose order is not constructed. "Natural" in this thesis means only that: its attacks were staged |
| SC6 | As SC3 | CSE-CIC-IDS2018, corrected (constructed stream) | Confirmatory; repeats SC3 on a second dataset |
| SC7 | As SC4, with SSH-BruteForce as the unseen family | CSE-CIC-IDS2018, corrected (constructed stream) | Confirmatory; repeats SC4 on a second dataset |

### 4.9.1 Building SC1–SC4

The first four scenarios are **constructed** [Protocol, protocol §11.1–11.2]. Their rows are real CIC-IDS2017 flows, but the order of the rows is built. The designed change is then the only large one that the audit of the streams found (§5.3.2), which is what a controlled experiment needs. The price is realism: bursts of traffic and slow changes are absent. SC5 keeps the order and the slow changes of a recording. Its bursts are flattened, because it holds 500 flows of every hour.

**Table 4.37 — Partitions of each constructed scenario**

| Partition | Rows | Attacks (10%) | Used for |
|---|---|---|---|
| Training | 60,000 | 6,000 | Preprocessing, detector, distilling rules |
| Development | 20,000 | 2,000 | Early stopping, threshold, admitting the initial rules |
| Stream, before the change | 40,000 | 4,000 | Pre region |
| Stream, after the change | 80,000 | 8,000 | Post region |

**Figure 4.30 — A constructed scenario drawn to scale**

![A bar divided into training, development, and the stream with its pre region of 8 windows and its post region of 16 windows. The boundary lies between the two regions. An arrow shows the label latency, as long as one window.](figures/scenario-anatomy.svg)

**Order within the stream.** The stream is filled in blocks of 2,000 rows. Each block holds exactly 200 attacks and 1,800 benign rows, in the shares that the design asks for, and in a random order that is fixed once per scenario [Protocol, protocol §11.1]. The share of attacks is therefore nearly the same in every window.

**Table 4.38 — What one block of 2,000 rows holds (calculated from protocol §11.1–11.2 and §11.6)**

| Scenario | Before the change | After the change |
|---|---|---|
| SC1 | 1,800 benign rows without HTTPS | 1,350 without HTTPS, 450 HTTPS |
| SC3, SC6 | 1,800 benign rows without HTTPS | 15 HTTPS rows in the first block, 45 in the second, and so on up to 435 in the fifteenth; 450 from then on |
| SC2 | 75 Hulk, 75 DDoS, 50 GoldenEye fully answered | 75 Hulk, 75 DDoS, 50 GoldenEye not fully answered |
| SC4, SC7 | 100 Hulk, 100 DDoS | 75 Hulk, 75 DDoS, 50 password guessing |

*Only the class that changes is shown. In SC1, SC3 and SC6 the 200 attacks stay half Hulk and half DDoS. In SC2, SC4 and SC7 the 1,800 benign rows come from one unchanged pool. In SC6 and SC7, "DDoS" means DDoS-LOIC-HTTP.*

**Table 4.39 — The designed changes**

| ID | Benign traffic from | Attacks before the change | What changes at row 40,000 |
|---|---|---|---|
| SC1 | Monday | DoS Hulk and DDoS, half each | HTTPS, absent until then, becomes 25% of benign traffic at once |
| SC2 | Wednesday | DoS Hulk 37.5%, DDoS 37.5%, GoldenEye flows that the server answered *in full* 25% | The GoldenEye flows become ones that the server did *not* answer in full |
| SC3 | Tuesday | DoS Hulk and DDoS, half each | As SC1, but HTTPS rises evenly to 25% over 30,000 rows |
| SC4 | Thursday morning and Friday morning | DoS Hulk and DDoS, half each | FTP-Patator, a password-guessing attack never seen before, becomes 25% of attacks |
| SC6 | Thursday 22 February 2018 | DoS Hulk and DDoS-LOIC-HTTP, half each | As SC3 |
| SC7 | Friday 23 February 2018 | DoS Hulk and DDoS-LOIC-HTTP, half each | SSH-BruteForce, also password guessing and never seen before, becomes 25% of attacks |

**Figure 4.31 — The designed change in each constructed stream (calculated from the design)**

![Four panels of stacked shares over the 120,000 rows of the stream. SC1: HTTPS jumps from 0 to 25 percent of benign traffic at row 40,000. SC3 and SC6: HTTPS rises in steps to 25 percent by row 70,000. SC2: the quarter of attacks that is GoldenEye changes from fully answered to not fully answered. SC4 and SC7: password guessing takes a quarter of the attacks.](figures/stream-composition.svg)

*The upper panels show shares of benign traffic, the lower ones shares of attacks. Everything else in each stream stays as it was.*

**How the rows are chosen.** Broken rows, repeated rows, and rows whose features appear under both labels are removed first. Attack rows in which the attacker sent no payload are dropped too: they are failed attempts or leftovers of the extraction tool, not attacks. The remaining rows are sorted by a hash of their content and taken from the top. This is as good as a random draw, but anyone can repeat it exactly. No row is used twice, in one scenario or across scenarios.

**Figure 4.32 — From the raw files to a stream that anyone can rebuild**

```mermaid
flowchart TB
    A["Raw files,<br/>identified by SHA-256"] --> B["Remove rows with non-finite values<br/>or a negative duration"]
    B --> C["Keep one of identical rows; remove rows<br/>whose features occur under both labels"]
    C --> D["Remove attack rows without<br/>attacker payload"]
    D --> E["For the HTTPS split: remove benign rows whose<br/>features occurred both with and without port 443<br/>before repeats were removed"]
    E --> F["Pools, one per kind of traffic,<br/>each sorted by hash"]
    F --> G["Deal the main attacks out to the scenarios in turn;<br/>take rows from the top:<br/>training, development, stream"]
    G --> H["Fixed random order<br/>within blocks of 2,000"]
    H --> I["List of source rows,<br/>stored and hashed"]
```

**Choices that the data forced**, all made from row counts and feature values, without training any detector:
- *HTTPS instead of another day.* The first idea was to change the day from which benign traffic comes. That hardly changes the traffic. The typical distance between feature distributions (the median Kolmogorov–Smirnov distance, where 0 means identical and 1 means no overlap) was only 0.03 to 0.07. Bringing in HTTPS at its natural share gives 0.12 to 0.14.
- *FTP-Patator instead of Bot.* After cleaning, the Bot family has 1,412 rows, and 2,000 are needed.
- *GoldenEye by the server's answer.* The first version split this family into short and long flows. A quarter of its flows (2,572 of 10,286) have no attacker payload. Without them, the short and long halves hardly differ: the median distance falls from 0.40 to 0.09. Most of that change was therefore an artefact of bad flows. The new split follows two natural groups: 5,129 flows in which the server returned the full page, and 2,585 in which it returned less. Their median distance is 0.41. It is still a constructed shift, but it resembles an attack that starts to overload its target.
- *Two mornings for SC4.* Thursday afternoon holds a port scan that the dataset labels benign. Thursday morning alone has too few rows (140,865 of the 180,000 needed), so Friday morning's 157,378 are added. No other scenario uses them.
- *DoS Hulk stays.* The tool was set up wrongly by the makers of the dataset. Only Hulk and DDoS have enough rows to be the main attacks, so it cannot be replaced. "DoS Hulk" here means the recorded flood of web requests, not a working Hulk attack.

**Figure 4.33 — How large the designed changes are (measured on feature values; no detector involved)**

![Bars. New traffic against the traffic it is compared with: SC1 0.53, SC3 0.56, SC6 0.31, SC2 0.41, SC4 0.84, SC7 0.78. Whole benign mix, changed against unchanged: another day instead 0.03 to 0.07, HTTPS at its natural share 0.12 on Tuesday and 0.14 on Monday.](figures/change-sizes.svg)

*Median Kolmogorov–Smirnov distance over the features: 0 means identical, 1 means no overlap. The two groups of bars answer different questions. The upper one compares the new rows alone with older rows. The lower one compares whole benign mixtures: another day's traffic, or the same day with HTTPS added at its natural share of 24% to 29%. The values come from samples, and the sets of features compared differ slightly between scenarios. Sources: protocol §§11.2 and 11.6; design review, Part 3.*

**Figure 4.34 — Rows needed and rows available after cleaning (counted from the files)**

![For each pool, a dot for the rows needed and a dot for the rows available, on a logarithmic scale. Every pool holds more than is needed. The tightest is GoldenEye, not fully answered, with 1.3 times the need.](figures/row-supply.svg)

*The number at the right is the supply divided by the need. SC1 to SC4 share the pools of Hulk and DDoS. SC6 and SC7 share two pools of their own. Sources: protocol §§11.2 and 11.6.*

**What these scenarios cannot show.** None of them returns to an earlier state. A small effect of reactivation therefore says nothing about recurring drift. In SC1 and SC3 the new traffic is benign, so it can make attack rules wrong but cannot make a benign rule less precise.

**Table 4.40 — Which rules the new rows can make wrong (follows from the definitions of §3.5.6)**

| Scenarios | The new rows are | Attack rules that cover them | Benign rules that cover them | Any rule that covers them |
|---|---|---|---|---|
| SC1, SC3, SC6 | Benign (HTTPS) | Lose precision | Do not lose precision | Can become unfaithful, if the detector decides otherwise |
| SC2 | Attacks of a known family in a new form | Do not lose precision | Lose precision | The same |
| SC4, SC7 | Attacks of an unseen family | Do not lose precision | Lose precision | The same |

*This concerns the new rows themselves. They take the place of old rows: other benign traffic in SC1, SC3 and SC6, fully answered GoldenEye in SC2, Hulk and DDoS in SC4 and SC7. That can move the precision of a rule slightly, even of one that covers none of the new rows.*

**Known errors.** CIC-IDS2017 (Sharafaldin, Lashkari & Ghorbani, 2018) has documented labelling and feature-extraction errors (Engelen, Rimmer & Joosen, 2021; Liu et al., 2022; Lanvin et al., 2023). The choices above remove the ones that matter most here. To test what is left, SC1–SC4 are built again from the corrected dataset of Liu et al. (2022) and run with the 18 arms that the hypotheses and the Shapley shares need, on 40 seeds each. The files were obtained on 23 December 2026, and a count of their rows shows that all four scenarios can be built (§2.12.3). This is a planned sensitivity analysis: all tests are repeated on it, with a synthesis of its own, and it never replaces a primary result and is never pooled with one [Protocol §§11.2 and 15].

### 4.9.2 Choosing the independent dataset

The first four scenarios share one network, one week and one flow extractor. Without a second dataset, every finding could be a property of CIC-IDS2017. The choice of that dataset is also a point at which a study can quietly be steered, so it followed a fixed order [Protocol, protocol §11.3–11.4]:
1. The criteria were written and committed to the public repository.
2. Candidates were then assessed from published descriptions, licences and error audits, and for the leading one from the file itself.
3. No detector was trained and no arm was scored.
4. Rejections were kept, with their reasons ([`docs/design-review.md`](../docs/design-review.md)).

**Table 4.41 — What the independent dataset had to offer**

| # | Criterion |
|---|---|
| 1 | Public, with terms that permit research use |
| 2 | Captured on a different network from CIC-IDS2017 |
| 3 | Flow records with at least 10 usable features |
| 4 | A benign or attack label for each flow, with a documented method |
| 5 | Timestamps with a natural order, over at least 7 days |
| 6 | At least 200,000 rows, with both classes throughout and at least 1% attacks |
| 7 | No published audit showing it to be unusable |

Among those eligible, real production traffic ranked before a testbed of another institution, and that before a testbed by the makers of CIC-IDS2017.

**Table 4.42 — The main candidates**

| Candidate | Verdict | Deciding fact |
|---|---|---|
| **APPRAISE** (Komisarek et al., 2023) | **Selected**; its one condition is met (see below) | Production network in Ljubljana; attacks on every recorded day from 17 February to the end of the stream; CC BY 4.0 |
| LUFlow | Eligible, ranked second | "Benign" is the traffic of the laboratory's own services and "malicious" is honeypot traffic. The label largely says which machine was contacted |
| CSE-CIC-IDS2018 | Eligible, ranked last | Made by the makers of CIC-IDS2017 |
| UGR'16 | Not eligible | No terms of use are stated for the flows; unlabelled attacks were later found in the "background" class |
| LITNET-2020 | Not eligible | Six of its attack files each cover one clock hour, on scattered dates |
| Kyoto 2006+ | Not eligible | No terms of use found; about 80% attacks |
| UNSW-NB15 | Not eligible | Two capture sessions about 26 days apart |

About twenty more datasets were screened, and none clearly passed every criterion. That is itself informative. Public flow data with a natural order, real traffic, clear labels and clear terms are rare, and Chapter 2 found few drift studies that use such data (§2.12).

**Figure 4.35 — How the independent dataset was chosen**

```mermaid
flowchart TB
    A["Seven criteria and a ranking,<br/>committed before any candidate<br/>was assessed against them"] --> B["Main candidates assessed;<br/>about twenty more screened"]
    B --> C{"All seven<br/>criteria met?"}
    C -- "no" --> X["Not eligible: UGR'16, LITNET-2020,<br/>Kyoto 2006+, UNSW-NB15; and none of<br/>about twenty others clearly passed"]
    C -- "yes" --> D["Eligible: APPRAISE, LUFlow,<br/>CSE-CIC-IDS2018 (corrected)"]
    D --> E["Ranked: real production traffic first,<br/>makers of CIC-IDS2017 last"]
    E --> F["APPRAISE, on one condition:<br/>its labelling section is read"]
    F --> G["Condition met on<br/>23 December 2026"]
```

One fact is declared with this choice. An earlier, archived assessment had selected UGR'16, and the author of the criteria knew that result when writing them. No independent person has checked that the criteria do not favour it [Protocol, protocol §11.3].

**The condition, now met.** The file shows a simple pattern: every attack flow comes from one of five source addresses, and those five addresses have no benign flow at all. The labels therefore mean "sent by an attack machine". Because this was inferred from the data, the protocol required a person to compare it with the paper before any run on SC5. The author did so on 23 December 2026. Section 3.1 of the paper describes separate attacking machines and manual labelling, and nothing in it contradicts the rule. One limit remains: the paper does not explain how the manual labelling was done, so individual labels cannot be checked.

### 4.9.3 Specification of SC5

APPRAISE holds 15.1 million flow records, from 18 January to 12 April 2023, from the network of a commercial complex. Its benign traffic is real. Its attacks were staged by the dataset's makers.

**Two properties of the raw file would have spoiled the experiment.** Both were found by counting:
- *Records exported twice.* On about a dozen days, most records appear twice. This would look like a sudden doubling of traffic, a drift that never happened. Exact repeats are removed.
- *Weekly scans of enormous size.* On most Saturdays, about 250,000 scan flows arrive within a few hours, against a normal day of about 140,000 flows in all. In a stream measured in rows, these few hours would fill a large part of the study.

The second is solved by **taking 500 flows from every clock hour**, chosen by a hash of their content. Rows then measure time: 500 rows are one recorded hour. The mix of traffic within each hour stays about as it was, apart from repeated records, which are dropped.

**Figure 4.36 — Records per day in the raw APPRAISE file (counted from the file, repeats included)**

![Bars for each recorded day from 18 January to 12 April 2023. Normal days lie near 140,000 records. Most Saturdays reach 310,000 to 390,000, and two reach more than 700,000. Several weekdays in late February and late March lie near 280,000. No data from 11 to 16 February and from 12 to 14 March. A dashed line near the bottom shows the most that is kept, 12,000 records a day, and only within the periods marked above the chart.](figures/sc5-raw-days.svg)

*Both problems are visible: weeks in which the weekday count doubles, and the peaks on Saturdays. The peak on Wednesday 1 March is the day on which the DDoS attacks begin. The line at the bottom shows how much is kept, the same for every full day of the three periods marked above the chart.*

**Table 4.43 — SC5 in numbers (counted from the file)**

| Partition | Dates (2023, UTC) | Rows | Attacks |
|---|---|---|---|
| Training | 4–10 February | 75,500 | 4,239 (5.6%) |
| Development | 17–21 February | 56,500 | 5,137 (9.1%) |
| Stream, pre region | 22 February to 1 March, 12:00 | 90,000 | Reconnaissance only |
| Stream, post region | 1 March, 12:00, to 3 April | 353,500 | Reconnaissance, then also DDoS and password guessing |

**Figure 4.37 — SC5 over time**

```mermaid
timeline
    title SC5 (APPRAISE), 2023
    4–10 February : Training : reconnaissance attacks
    10–17 February : No recording
    17–21 February : Development : reconnaissance attacks
    22 February – 1 March : Stream, pre region : reconnaissance attacks
    1 March, 12.00 : Boundary : first DDoS attacks (known to the evaluator only)
    11–15 March : No recording
    15 March : first password guessing
    3 April : End of stream
```

**The boundary** is the start of the first hour with an attack type not seen before. This makes the pre and post regions comparable with those of SC4. It is a fact about the dataset, not a choice made to produce a result.

**Figure 4.38 — Share of attacks in each window of the SC5 stream (counted from the sampled file)**

![Bars for 89 windows. Reconnaissance is near 9 percent almost everywhere, with a few windows near 18 percent. In the two windows right after the boundary most attacks are DDoS, and the share of attacks reaches 83 and 49 percent. Password guessing is too rare to be seen.](figures/sc5-windows.svg)

*The stream has 443,500 rows and 46,533 attacks (10.5%): 40,165 reconnaissance, 6,245 DDoS and 123 password guessing. The chart shows why this stream is called calm. Apart from the DDoS wave of about 7,200 rows and six windows with about twice the usual reconnaissance, the share of attacks hardly moves. One maintenance transaction needs 15,000 rows, so no rule learned from that wave can be published before it is over.*

**Sixteen features** are used: packet and byte counts in both directions, duration, mean packet sizes, five TCP flags and four protocol indicators. Addresses are left out, because the attack machines could be recognised by them. Ports, application names and running counters are left out for similar reasons.

**Table 4.44 — The features of SC5 ([Protocol], protocol §11.5)**

| Group | Features | Number |
|---|---|---|
| Volume | Packets in, packets out, bytes in, bytes out | 4 |
| Time | Duration | 1 |
| Packet size | Mean bytes per packet, in and out (0 without packets) | 2 |
| TCP flags | FIN, SYN, RST, PSH, ACK | 5 |
| Protocol | TCP, UDP, ICMP, other | 4 |
| **Total** | | **16** |
| Left out | Addresses, ports, application names, flow number, count of exported flows, times | — |

**Table 4.45 — What rows mean in time in SC5**

| Quantity | Rows | Recorded time |
|---|---|---|
| Label latency (primary) | 5,000 | 10 hours |
| Window for per-window outcomes | 5,000 | 10 hours |
| Validation evidence | 10,000 | 20 hours |
| One transaction, from opening to publication | 15,000 | 30 hours |
| Distance between M-per clocks | 31,678 | 63 hours |

**Limits stated in advance:**
- The drift is mild. A check on 23 December 2026 found that benign traffic hardly changes from week to week (a mean Kolmogorov–Smirnov distance of 0.02 to 0.03, no more than noise). Reconnaissance stays the main attack throughout, password guessing is rare, and the one DDoS wave ends before a single maintenance transaction can finish. SC5 can show whether maintenance does harm in calm traffic. It is unlikely to show a benefit.
- The attacks come from five machines and follow a schedule set by the dataset's makers.
- The network carries much building-control traffic. SC5 is one more environment, not a sample of all environments.

### 4.9.4 The five mechanisms side by side

**Figure 4.39 — Scenario mechanisms as changes to the stream (schematic)**

```mermaid
flowchart LR
    subgraph SC1["SC1 sudden benign shift"]
        a1["benign traffic<br/>without HTTPS"] -->|"at b"| a2["25% of benign<br/>traffic is HTTPS"]
    end
    subgraph SC2["SC2 attack-family shift"]
        b1["attack family as trained"] -->|"at b"| b2["same family, changed<br/>class-conditional profile"]
    end
    subgraph SC3["SC3 gradual benign shift"]
        c1["benign traffic<br/>without HTTPS"] -->|"ramp from b"| c2["HTTPS share<br/>rises evenly"] --> c3["25% of benign<br/>traffic is HTTPS"]
    end
    subgraph SC4["SC4 unseen family"]
        d1["known attacks"] -->|"at b"| d2["known attacks +<br/>unseen family"]
    end
    subgraph SC5["SC5 natural drift"]
        e1["natural time order<br/>of an independent dataset"]
    end
```

SC6 and SC7 use the mechanisms of SC3 and SC4.

### 4.9.5 The search for more change, and two repeated designs

SC5 turned out to be calm, so a further dataset was looked for before any code was written [Protocol, protocol §11.6]. The rule was written before the full measurements; seven sample days of LUFlow had been measured before it. A second natural stream had to show a clear change that lasts for 45,000 rows, had to have at least 2,000 attacks after the change, and must not be solvable with one feature. LUFlow and the corrected CSE-CIC-IDS2018 were then measured in full, and **neither passed**:
- *LUFlow* changes clearly for only 30,000 rows, around the turn of the year 2020–2021, and then returns to normal.
- *CSE-CIC-IDS2018* does change lastingly in its last recorded days. But the fixed sample holds only 1,427 attacks after the change, and one feature alone separates attacks from benign traffic (AUROC 0.9901; the limit was 0.99).

This is a finding about public data as much as about this study: a natural stream with clear labels and a large, lasting change was not found.

**Table 4.46 — Two more natural streams against the rule fixed beforehand (measured 24 December 2026; design review, Part 3)**

| Condition | LUFlow | CSE-CIC-IDS2018, corrected |
|---|---|---|
| A clear change that lasts for 45,000 rows | **No**: 30,000 rows, then back to normal | Yes, from row 45,000 after the boundary |
| No single feature with an AUROC of 0.99 or more | Yes: 0.78 | **No**: 0.9901 |
| At least 2,000 attacks after the change | Yes: 134,489 | **No**: 1,427 |
| Verdict | Not added | Not added in natural order |

**What was done instead.** SC3 and SC4 were repeated on CSE-CIC-IDS2018, as SC6 and SC7. In a constructed stream, the size of the change and the share of attacks are set by design, so the two failed conditions do not matter. The recipe is that of §4.9.1, and a pass mark was again fixed first. Both scenarios met it. The idea came after the two failures, and this is stated so that readers can judge it.

**Table 4.47 — The pass mark for SC6 and SC7 ([Protocol], protocol §11.6; measured 24 December 2026)**

| Check | Pass mark | SC6 | SC7 |
|---|---|---|---|
| Rows of every kind | At least the number needed | Yes, for every pool | Yes, for every pool |
| Size of the change (median Kolmogorov–Smirnov distance) | At least 0.30 | 0.31 | 0.78 from Hulk; 1.00 from LOIC-HTTP |
| Best single feature in training (AUROC) | Below 0.99 | 0.85 | 0.81 |

SC6 passes the second check only just. Its change is the smallest of the designed ones (Figure 4.33).

**Figure 4.40 — How the seven scenarios came about**

```mermaid
flowchart TB
    A["SC1 to SC4: built from CIC-IDS2017,<br/>one network, one week"]
    A -- "one dataset is not enough" --> B["SC5: APPRAISE,<br/>a natural stream from elsewhere"]
    B -- "it hardly changes" --> C["LUFlow and CSE-CIC-IDS2018 measured in full,<br/>by a rule fixed in advance"]
    C -- "neither passes" --> D["SC6 and SC7: two designs repeated on<br/>CSE-CIC-IDS2018, by a new pass mark"]
    D -- "both pass" --> E["Seven scenarios; SC5 stays<br/>as the calm natural case"]
```

**What SC6 and SC7 add.** They were added to show whether a result depends on CIC-IDS2017. How far they could is reported in §§6.8 and 6.9. Their attack rows also hold none of the oversized packets that mark most flooding attacks in CIC-IDS2017 (§2.12.3).

**What they do not add:**
- They are not natural drift, and the dataset has the same makers as CIC-IDS2017.
- Their attacks are easy to recognise. A few values of one feature cover practically every attack row and almost no benign row. In CIC-IDS2017 the same check gives 91% to 100%. The pass mark did not look for this. Detection close to perfect before the change is likely in all constructed scenarios. The question of the study is what happens when something new arrives.

### 4.9.6 Would the result be the same with other traffic, or another attack?

Up to version 1.3 of the protocol, each scenario was one stream. Its 40 to 120 seeds repeat the training of the detector, not the choice of the traffic. A reader could therefore ask three questions that the design did not answer:
- Would another sample of the same kind of traffic give the same result?
- Would another unseen attack?
- Would the result survive the known label errors of CIC-IDS2017?

These are fair questions. In a study of five deep-learning tasks, drawing the data again changed the results more than any other source of chance, the random start of the model included (Bouthillier et al., 2021). In intrusion detection, how well unseen attacks are found depends strongly on which attack is held out (Sarhan et al., 2023). Version 1.4 answers all three with more data from the same recordings [Protocol, protocol §§11.5, 11.7, 11.8].

**Table 4.48 — What is repeated, and what each repetition varies ([Protocol], version 1.4)**

| Repetition | Varies | Keeps | Runs | Use |
|---|---|---|---|---|
| Seeds of a scenario | Training of the detector | Every row | 40 to 120 per scenario | The confirmatory tests |
| **Further streams** of SC6 and SC7 | Benign traffic (another recorded day) and the attack rows | The design of the change, the attack families | 8 streams × 5 seeds each | A wider claim needs their confirmation |
| **Further streams** of SC5 | The flows drawn from each recorded hour | The weeks, the attacks and their times | 8 streams × 5 seeds | The same, for natural traffic |
| **Other new attacks** in SC4 and SC7 | The attack family that is new after the boundary: 9 others | Every other row, in the same place | 9 versions × 10 seeds | Estimates beside the scenario |
| **Corrected data** for SC1–SC4 | Labels and flow extraction | The recipe | 4 × 40 seeds | The same tests, beside the originals |

**Figure 4.41 — Four things that could have been different, and what repeats them**

```mermaid
flowchart LR
    R["Result of one scenario"] --> A["Training of the detector"]
    R --> B["Choice of the traffic"]
    R --> C["Choice of the new attack"]
    R --> D["Labels of the dataset"]
    A --> A1["40 to 120 seeds"]
    B --> B1["8 further streams for<br/>SC5, SC6 and SC7"]
    C --> C1["3 other families in SC4,<br/>6 in SC7"]
    D --> D1["SC1 to SC4 on<br/>corrected data"]
```

**How the further streams are read.** The unit is the stream. The five seeds of a stream are averaged first; the interval is then taken over the eight averages. It covers the choice of the traffic and the training together. A claim that goes beyond CIC-IDS2017, or to natural traffic, is made only if this interval agrees with the scenario's own test. Without that agreement, the text says that the result "was shown on the one stream" of the scenario and that the further streams did not confirm it. If they point clearly the other way, that is said beside the headline too. Streams in which no maintenance took place, or in which it gained nothing, confirm nothing about maintenance; and a gain over frozen rules is confirmed only by streams that had rules to begin with. The further streams can only take a claim away. They do not enter the primary synthesis and set no headline.

**Figure 4.42 — How likely eight further streams are to confirm a true effect (simulation with invented normal numbers, 100,000 repetitions)**

![Two panels, for a seed-to-seed SD of 0.04 and of 0.06. In each, three rising curves show the chance of confirmation against the true effect, for an SD between streams of 0, 0.02 and 0.04. An effect of 0.06 is confirmed in 85 to 100 percent of cases, an effect of 0.03 in 33 to 98 percent.](figures/further-streams.svg)

*Dashed line: 0.80. Small effects may stay unconfirmed although they are real. "Not confirmed" is therefore never read as "refuted".*

A wider claim about constructed streams needs both SC6 and SC7. If the two are independent, its chance is the product of two such values, for example 0.73 instead of 0.85.

**What the further streams do not cover.** The eight days of SC6 and SC7 lie within 17 days of one network, and each attack family comes from a single recorded run of 13 to 90 minutes. Mainly the benign traffic is drawn anew. For SC5, the samples hold other flows of the same weeks.

**What cannot be repeated.** CIC-IDS2017 holds too few rows for further streams of SC1–SC4. SC1 could have one more, and the early check uses those rows (§4.13.1). The results of these four scenarios stay results for one stream each.

**Table 4.49 — The criticisms that version 1.4 answers, and what remains of them**

| Criticism | Answer in the design | What remains |
|---|---|---|
| One stream per scenario; seeds repeat only the training | Eight further streams for SC5, SC6 and SC7 | SC1–SC4 cannot be repeated |
| Wider claims rest on single streams | No wider claim without the further streams | A small true effect may stay unconfirmed |
| One hand-picked unseen attack | Every other family with 2,000 clean rows | All families were staged by the makers of the datasets |
| Label errors in CIC-IDS2017 | All tests repeated on corrected data, with 40 seeds | One group of authors made the correction |
| 42 tests in six scenarios | Holm's method once more over all of them (§4.12.2) | It stands beside the primary tests and does not replace them |
| Many rows repeat, so detection may be recognition | All estimands also on the rows that equal no training row (§4.12.4) | Few rows remain in some streams: 9% before the change in SC6 |
| The synthesis knows only the variation between seeds | Repeated with the variation between streams for SC5, SC6 and SC7 (§4.12.5) | A sensitivity analysis; it sets no headline |
| No natural stream with a large, lasting change | Searched again on 24 December 2026: none found among public data (§2.12.10) | A limit of the field, stated with every result |

---

## 4.10 Factor modules (D2)

Each factor is varied one at a time from the primary configuration, on all seven scenarios, with the first 10 seeds of each block, except the trigger-signal and authority-weight factors, which use all seeds. Interactions are not estimated. The factor modules are **estimation-only**: effect sizes with 95% intervals, and no confirmatory tests.

**Table 4.50 — Factor modules ([Decided] factors; [Protocol] levels and arms)**

| Factor | Levels (primary first) | What changes | Arms |
|---|---|---|---|
| Trigger signal | supervised error; label-free input shift; schedule | Phase B only | M-drift, M-lf, M-per (core arms, all seeds) |
| Rule provenance | P1 distilled; P2 label-induced | Phase B only | F′, M-drift′, M-per′ (P2); F°, M-drift°, M-per° (P1 without any fidelity criterion). The contrast is P2 against P1°, so origin is not confounded with the gate |
| Authority weight | λ = 0.5; 0.7; 0.9 | Re-scoring; same threshold | F, M-drift, M-per (all seeds) |
| Validation gate | on; accept-all | Phase B only | M-drift^acc, M-per^acc |
| Label latency | 5,000; 0; 10,000 rows | A new Phase A per level | N, F, M-drift, M-per |
| Evidence horizon [Protocol factor, not in D2] | 10,000; 5,000; 15,000-row windows | Phase B only | M-drift, M-per |
| Detector capacity | B1 MLP; B2 FT-Transformer | A new Phase A; R₀ re-distilled from B2 | N, F, M-drift, M-per |

**Table 4.51 — What each factor module asks**

| Factor | Question in plain words |
|---|---|
| Trigger signal | Does it matter whether maintenance follows the detector's errors, a change in the inputs, or the clock? |
| Rule provenance | Do rules learned from the labels age differently from rules copied from the detector? |
| Authority weight | How do cost and benefit change when rules have less say? |
| Validation gate | What changes if every new rule is accepted unchecked? |
| Label latency | What if labels came at once, or twice as late? |
| Evidence horizon | Would less or more evidence per opportunity be better? |
| Detector capacity | Does the picture hold for a different and larger kind of detector? |

**Figure 4.43 — One factor at a time, from one primary configuration**

```mermaid
flowchart TB
    P["Primary configuration:<br/>error signal, distilled rules, λ 0.5, gate on,<br/>latency 5,000, horizon 10,000, MLP"]
    P --> T["Trigger: label-free signal,<br/>schedule"]
    P --> R["Provenance: label-induced rules;<br/>distilled rules without<br/>a fidelity criterion"]
    P --> W["Weight:<br/>λ 0.7 and 0.9"]
    P --> G["Gate:<br/>accept all"]
    P --> L["Latency:<br/>0 and 10,000 rows"]
    P --> H["Horizon:<br/>5,000 and 15,000 rows"]
    P --> C["Capacity:<br/>FT-Transformer"]
```

**Table 4.52 — Where the detector's judgement enters each kind of rule layer ([Protocol], protocol §6)**

| Step | P1: distilled (primary) | P1°: distilled, no fidelity criterion | P2: induced from labels |
|---|---|---|---|
| Choice of 12 features | By SHAP values of the detector | By SHAP values of the detector | By mutual information with the label |
| What the tree is fitted to | The detector's decisions | The detector's decisions | The labels |
| Fidelity in screen, gate and failure rule | Yes | No | No |
| Precision, coverage and length criteria | Yes | Yes | Yes |
| Fidelity measured as an outcome | Yes | Yes | Yes |

The comparison of origins is P2 against P1°. The two differ only in where the rules come from. P2 against P1 would mix the origin with the gate.

**Table 4.53 — The two detectors of the capacity module ([Protocol], protocol §§5.1 and 6)**

| Setting | B1 (primary) | B2 |
|---|---|---|
| Kind | MLP | FT-Transformer (Gorishniy et al., 2021): each feature becomes a token, and tokens attend to each other |
| Size | Hidden layers of 128 and 64 units | 3 blocks, token dimension 192, 8 heads, feed-forward factor 4/3 |
| Dropout | 0.10 | Attention 0.2; feed-forward 0.1; residual 0 |
| Training | Learning rate 0.001, weight decay 0.0001 | Learning rate 0.0001, weight decay 0.00001 |
| Adaptation, learning rate | 0.0003 | 0.00003, the same ratio to training |
| Batch size, epochs, early stopping | As in Table 4.7 | The same |
| If timing shows it to be infeasible | — | A residual MLP: 3 blocks, width 256, batch normalisation, dropout 0.10. Decided before the experiments, and no claim beyond MLPs is then made |

In SC5 the latency levels of 5,000, 0 and 10,000 rows mean 10, 0 and 20 recorded hours.

---

## 4.11 Outcomes

**Table 4.54 — Outcomes, per scenario, seed and arm ([Decided] set, D6; [Protocol] definitions)**

| Family | Outcome | Definition (Chapter 3, §3.5.6) |
|---|---|---|
| Detection | MCC | Over the pre and post regions, and per window |
| Detection | PR-AUC | Average precision of the hybrid score |
| Detection | Secondary | F1, false-positive rate, precision, recall |
| Transparency | Coverage | Share of rows decided with rule authority |
| Transparency | Changed decisions | Share of rows on which the hybrid decides differently from the detector alone |
| Transparency | Temporal consistency | Share of rows whose rule-based class stays the same from one window's rule base to the next |
| Transparency | MCSC | Class-balanced correct symbolic coverage, with its components always reported |
| Transparency | Churn, compatibility | Between successive published rule-layer versions (Fard et al., 2016; Bansal et al., 2019) |
| Staleness | V_r(w), F_r(w) | Wilson lower bounds of class precision (all labels of the window, once matured) and of agreement with the deployed neural decision |
| Staleness | States | Valid/invalid/indeterminate × faithful/unfaithful/indeterminate; NA below 25 covered rows |
| Staleness | Derived | Occupancy of each state; time to first invalid state; share of rule-authority decisions made by invalid rules; withdrawal lag; false withdrawals; withdrawals by reason |
| Trigger and lifecycle | Events | Detector events relative to the boundary (evaluator-only); transactions by outcome; every transition with its group; rule-layer versions |
| Cost | Compute | Wall-clock and CPU time per phase and arm; candidate evaluations |

**Windows** [Protocol]: non-overlapping windows of 5,000 rows that never cross the boundary. The final, shorter window of each region is kept and flagged. Window means are row-weighted.

**Figure 4.44 — The outcomes by the question they answer**

```mermaid
mindmap
  root((Outcomes))
    Does it detect?
      MCC
      PR-AUC
      F1, precision, recall, false positives
    How much do rules cover?
      Coverage
      Changed decisions
      MCSC
      Temporal consistency
      Churn and compatibility
    Are the rules stale?
      Validity
      Fidelity
      Rule states
      Withdrawal lag
    What did maintenance do?
      Transactions
      Transitions by group
      Rule-layer versions
    What did it cost?
      Time per phase and arm
      Candidate evaluations
```

**Table 4.55 — Windows per scenario (calculated)**

| Scenario | Pre region | Post region | Last window |
|---|---|---|---|
| SC1–SC4, SC6, SC7 | 40,000 rows, 8 windows | 80,000 rows, 16 windows | Full length |
| SC5 | 90,000 rows, 18 windows | 353,500 rows, 71 windows | 3,500 rows, flagged |

**Figure 4.45 — When the validity of a rule in window w is known**

```mermaid
sequenceDiagram
    participant S as Stream
    participant L as Labels
    participant E as Evaluator
    S->>E: rows of window w, with the rules' and the detector's decisions
    Note over E: fidelity in w can be computed at the end of w
    S->>S: 5,000 more rows arrive
    L->>E: last label of window w is released
    Note over E: validity in w is dated to this row
```

*Validity needs labels and fidelity does not. When window w ends, almost none of its labels have arrived, so validity is dated one latency later (Amendment 3). It is the evaluator's measure; no arm reads it.*

**Table 4.56 — What is reported when a measure cannot be computed ([Protocol], protocol §7)**

| Situation | Treatment |
|---|---|
| A window or region holds only one true class | MCC and MCSC are NA, left out of window means, and counted. This cannot happen in the constructed scenarios |
| Both classes occur, but only one is predicted | MCC is 0 |
| Fewer than 25 covered rows | The state of the rule is NA |
| No rules, or no decisions with rule authority | Shares over them are NA, and counted |
| No rows for temporal consistency, churn or compatibility | NA, and counted |
| A rule never becomes invalid, or is never withdrawn | Censored at the end of the stream; times are summarised by medians and the censored share |

**Figure 4.46 — The four staleness states as a quadrant (schematic; thresholds are those of the protocol)**

```mermaid
quadrantChart
    title Rule state in a window (schematic, not data)
    x-axis "Unfaithful" --> "Faithful"
    y-axis "Invalid" --> "Valid"
    quadrant-1 "Valid and faithful"
    quadrant-2 "Valid but unfaithful"
    quadrant-3 "Invalid and unfaithful"
    quadrant-4 "Faithful but invalid"
```

A rule is *valid* when its lower bound is at least its class bar (0.80 for attack rules, 0.98 for benign rules) and *invalid* when its upper bound is below it; the same holds for *faithful* and *unfaithful* at 0.90. Rules whose interval contains the threshold are *indeterminate*, and rules with too few rows are *NA*. Neither falls in a quadrant.

---

## 4.12 Analysis plan

### 4.12.1 Confirmatory hypotheses

**Table 4.57 — Confirmatory hypotheses ([Decided] quantities per research question; [Protocol] contrast Δ₂, families, tests and margins)**

| Family | H | RQ | Estimand | Test |
|---|---|---|---|---|
| A (MCC) | H1 | RQ1 | Δ₁ = [MCC(N) − MCC(F)]_post − [MCC(N) − MCC(F)]_pre | Two-sided |
| A (MCC) | HR | RQ2 | Δ_R = MCC(M-drift) − MCC(F), post region: is anything recovered? | Two-sided |
| A (MCC) | H2 | RQ2 | Δ₂ = φ(G_wd) − φ(G_add), exact four-player Shapley values, post region | Two-sided |
| A (MCC) | H3 | RQ3 | Δ₃ = MCC(M-drift) − MCC(M-per), post region | Equivalence within ±0.03 (TOST) |
| A (MCC) | H5 | RQ5 | Δ₅ = MCC(M-drift) − MCC(N), post region | Two-sided |
| B (MCSC) | H2m | RQ2 | φ_MCSC(G_wd) − φ_MCSC(G_add), post region | Two-sided |
| B (MCSC) | H3m | RQ3 | MCSC(M-drift) − MCSC(M-per), post region | Equivalence within ±0.05 (TOST) |

**RQ4** is estimation-only. It reports the post-region means of ΔMCC_w and Δcoverage_w against F, the areas between trajectories, and a joint 95% bootstrap region over seeds. **The RQ5 moderator analysis** counts, per 1,000 rows, the detector's errors that a rule corrected minus the right decisions that it spoiled. It classifies each rule's state from window w − 1 evidence and scores the rows it decides in window w, so the state is not selected on the outcome being scored.

**Dominance claim rule** [Decided, Amendment 1: agreement in sign of the single-group contrast; Protocol: the other conditions]. "Withdrawal dominance" is claimed only if all four of these hold:
1. HR rejects with Δ_R > 0;
2. H2 rejects with Δ₂ > 0;
3. the single-group contrast MCC(K-{G_wd}) − MCC(K-{G_add}) is positive;
4. φ(G_wd) has the largest point estimate of the four groups.

Addition dominance follows the same rule with the two groups exchanged. "Most of the recovery" also needs the group's share to be shown to exceed one half of Δ_R. No dominance is claimed for MCSC: withdrawing a rule cannot raise MCSC, except by ending a conflict, so a negative H2m is partly true by construction.

**Figure 4.47 — From test results to a sentence about withdrawal and addition**

```mermaid
flowchart TD
    A{"H2: do the credits of withdrawal<br/>and addition differ?"} -- "not shown" --> E["Shares reported as estimated;<br/>no dominance wording"]
    A -- "shown" --> B{"HR: is a recovery<br/>shown?"}
    B -- "no" --> R["More credit,<br/>but not robustly"]
    B -- "yes" --> C{"Same direction when each<br/>group acts alone?"}
    C -- "no" --> R
    C -- "yes" --> D{"Largest share of<br/>all four groups?"}
    D -- "no" --> R
    D -- "yes" --> F{"Share shown to exceed<br/>half of the recovery?"}
    F -- "no" --> G["The largest share of<br/>the improvement"]
    F -- "yes" --> H["Most of the<br/>improvement"]
```

*For one scenario, and for MCC only. For the pooled scenarios, HR and H2 must each meet the rule of §4.12.5, and the two questions about direction and largest share must be answered yes for the pooled estimates and in every pooled scenario, or in all but one if there are four or more.*

**What the margin means.** The margin of 0.03 MCC is a judgement about the smallest difference worth acting on. It was made before any outcome of this study, but with results of an earlier project in view (§4.13.3). Figure 4.48 translates it into missed attacks.

**Figure 4.48 — MCC and recall when 10% of the rows are attacks (calculated)**

![Three rising lines for false-positive rates of 0.5, 1 and 2 percent. At a rate of 1 percent, a loss of 0.03 MCC from a recall of 90 percent equals a loss of 5 points of recall.](figures/margin-meaning.svg)

**Table 4.58 — The two margins in plain terms ([Protocol], protocol §8.1)**

| Margin | Equals roughly |
|---|---|
| 0.03 MCC | 5 points of recall, or a rise of 0.7 points in the false-positive rate (10% attacks, recall 0.80 to 0.95, false-positive rate 0.5% to 2%) |
| 0.05 MCSC | 5 points of class-balanced correct rule coverage, or 10 points in one class alone |
| For comparison: missing a quarter of all attacks | About 0.14 MCC |

### 4.12.2 Tests and multiplicity

**Table 4.59 — Statistical procedures ([Protocol])**

| Element | Procedure |
|---|---|
| Unit | The seed; windows, rules, transactions and bootstrap draws are never replicates |
| Primary test | Paired t-test on seed-level differences, with t-intervals |
| Equivalence | Two one-sided tests (Schuirmann, 1987), at the Holm-adjusted level α′, reported with the matching 1 − 2α′ interval |
| Robustness | Sign-flip randomisation test (100,000 flips, fixed RNG seed); 20%-trimmed mean |
| Multiplicity | Holm (1979) at familywise α = 0.05, separately within Family A and within Family B, per scenario. The familywise error across both families is at most 0.10 for the seven tests, and at most 0.135 if the direction labels of H3 and H3m are counted. This is stated wherever results are reported. No gatekeeping |
| Reporting | Effect sizes and intervals for every estimand, always |

**How Holm's procedure works here.** Within a family, the p-values are sorted from the smallest to the largest. The smallest is tested at the strictest level. If it rejects, the next one is tested at a slightly milder level, and so on. At the first one that does not reject, the procedure stops.

**Table 4.60 — Levels at which the hypotheses are tested (calculated from α = 0.05)**

| Position after sorting | Family A (H1, HR, H2, H3, H5) | Family B (H2m, H3m) |
|---|---|---|
| Smallest p-value | 0.0100 | 0.0250 |
| Second | 0.0125 | 0.0500 |
| Third | 0.0167 | — |
| Fourth | 0.0250 | — |
| Largest | 0.0500 | — |

The size of a family never changes. A hypothesis that is not evaluable (§4.12.3) keeps its place, with a p-value of 1.

**Table 4.61 — How large the chance of a false claim can be ([Protocol], protocol §8.2)**

| Set of claims | Upper bound |
|---|---|
| Family A, or Family B, within one scenario | 0.05 each |
| Both families, seven tests, within one scenario | 0.10 |
| The same, with the direction labels of H3 and H3m counted | 0.135 (0.06 for A and 0.075 for B) |
| At least one false claim somewhere in six confirmatory scenarios | 0.81 could be reached |

The last line is the reason why a claim from a single scenario is weak, and why general headlines depend on the synthesis (§4.12.5). Since version 1.4, Holm's procedure is also applied once more to all six confirmatory scenarios together: to the 30 tests of Family A and to the 12 of Family B. Each scenario's report says which of its results survive. Among these 42 tests, the chance of even one false claim is at most 0.05 per family, however the scenarios depend on each other, as long as each single test keeps its own level (Dror et al., 2017, use the same idea to say on which datasets an effect holds).

**Figure 4.49 — Classifying an equivalence result (H3, H3m), in order of precedence**

```mermaid
flowchart TD
    S["Seed-level differences Δ₃"] --> T{"TOST rejects at its<br/>Holm-adjusted level?"}
    T -- Yes --> E1{"99% CI (H3m: 97.5%)<br/>excludes 0?"}
    E1 -- Yes --> EQ2["Equivalent, with a<br/>small difference"]
    E1 -- No --> EQ["Equivalent"]
    T -- No --> U{"99% CI (H3m: 97.5%)<br/>entirely above 0?"}
    U -- Yes --> SUP["Superior (M-drift better)"]
    U -- No --> L{"Same CI entirely<br/>below 0?"}
    L -- Yes --> INF["Inferior (schedule better)"]
    L -- No --> INC["Inconclusive"]
```

**Figure 4.50 — One example of each outcome (invented differences, 40 seeds, tested at the strictest level)**

![Five horizontal intervals against a shaded band from −0.03 to 0.03. Equivalent: inside the band and across zero. Equivalent with a small difference: inside the band and wholly above zero. Superior: wholly above zero and reaching past the edge of the band. Inferior: the mirror image. Inconclusive: across zero and across the edge of the band.](figures/equivalence-examples.svg)

*"Inconclusive" and "equivalent" are different results. Both intervals contain 0. Only the second is narrow enough to rule out a difference as large as the margin.*

**Table 4.62 — Why these statistical tools**

| Tool | Problem it solves | Source |
|---|---|---|
| Matthews correlation coefficient | Accuracy and F1 can look good on imbalanced data | Matthews (1975); Chicco & Jurman (2020) |
| Precision–recall area | ROC curves can look good on skewed data | Davis & Goadrich (2006); Saito & Rehmsmeier (2015) |
| Wilson lower bound | A rule covering few rows can look perfect by chance | Wilson (1927); Brown, Cai & DasGupta (2001) |
| Difference-in-differences | A deficit after drift may have existed before it | Adopted in Amendment 1 |
| Shapley value | Operations interact, so single ablations mislead | Shapley (1953); Keinan et al. (2004) |
| Two one-sided tests | "Not significant" is not evidence of no difference | Schuirmann (1987); Lakens (2017) |
| Holm's procedure | Several hypotheses raise the chance of a false positive | Holm (1979) |
| Hartung–Knapp–Sidik–Jonkman interval | Few scenarios make the usual random-effects interval too narrow | Hartung & Knapp (2001); Sidik & Jonkman (2002); IntHout, Ioannidis & Borm (2014) |
| Blinded re-estimation of sample size | The variance is unknown, and looking at results to learn it would bias them | Kieser & Friede (2003) |
| A plan fixed in advance, after the logic of preregistration, and a claim map | Explanations fitted after the fact pass for predictions | Nosek et al. (2018) |

### 4.12.3 When the experiment cannot answer

A test always gives a number, even when the thing it should test never happened. The design therefore fixes in advance when a hypothesis is **not evaluable** [Protocol, protocol §8.2].

**Table 4.63 — Results that are not answers**

| Situation | Rule | What is reported |
|---|---|---|
| The frozen rules decide almost nothing: under 1% of the rows before the change, in more than half of the seeds | H1 and H5 are not evaluable | "No effective initial rule layer" |
| M-drift completes no transaction opened after the change, in more than half of the seeds | HR, H2, H2m, H3 and H3m are not evaluable | "The drift signal did not lead to maintenance". This is a finding about the signal |
| Every seed gives exactly the same difference | Decided by the constant itself; not pooled | Labelled "degenerate" |
| At least one seed is an extreme outlier beyond twice the margin, or a trimmed test disagrees | An equivalence result is qualified | "Equivalent on average, but seed-dependent" |

**Figure 4.51 — In which order a result is qualified**

```mermaid
flowchart TD
    A["A hypothesis in one scenario"] --> B{"Did the thing it is<br/>about take place?"}
    B -- "no" --> C["Not evaluable: no test result,<br/>not pooled, reason stated"]
    B -- "yes" --> D{"Do the seeds differ<br/>at all?"}
    D -- "no" --> E["Degenerate: decided by the<br/>constant, not pooled"]
    D -- "yes" --> F["Test as planned"]
    F --> G{"Equivalent?"}
    G -- "yes" --> H{"Extreme seeds, or does the<br/>trimmed test disagree?"}
    H -- "yes" --> I["Equivalent on average,<br/>but seed-dependent"]
    H -- "no" --> J["Equivalent, with the share of unusual<br/>seeds that could have been missed"]
    G -- "no, or another test" --> K["Reported as found"]
```

The last rule answers a known weakness. If the drift monitor fires in only a few seeds, those seeds carry the whole difference, and the usual test can wrongly declare the arms equivalent. In a simulation with invented numbers, this happened in 16% of cases when 5% of seeds carried the difference, against the intended 1%. The label is only a partial cure, and the thesis should not pretend otherwise. An earlier version of it failed when it was tested: it missed every false equivalence of this kind and marked nearly all sound ones. The present version catches about a fifth of them when 5% of seeds carry the difference, 83–84% at 10%, and all at 20%. Most of the misses cannot be avoided. If none of the unusual seeds happened to be run, nothing in the data can reveal them. Every equivalence is therefore reported with the share of unusual seeds that the experiment could have missed: up to 7.2% with 40 seeds, and 2.5% with 120.

**Figure 4.52 — Share of unusual seeds that a run without any of them cannot exclude, in percent (calculated, one-sided 95% bound)**

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#3b82d0, #d9622b, #4c9a6a"}}}}%%
xychart-beta
    x-axis "Seeds run" ["10", "20", "40", "60", "80", "100", "120"]
    y-axis "Percent of all seeds" 0 --> 30
    bar [25.9, 13.9, 7.2, 4.9, 3.7, 3.0, 2.5]
```

*The bound is 1 − 0.05^(1/n) for n seeds.*

### 4.12.4 Secondary contrasts

These are estimation-only and carry no p-value-based claims [Protocol §8.3]:
- PR-AUC versions of the estimands;
- the total post-region N − F;
- M-lag − M-drift, M-lf − M-drift and M-lf − M-per;
- M-drift − M-reb, and N, F and M-drift against the adaptive random forest (§4.5.1);
- exact Shapley values with interactions;
- single-group contrasts and full-context effects;
- all factor contrasts;
- the matched-transaction sensitivity analysis;
- the analysis on the corrected dataset (§4.9.1), with all tests, and with a synthesis of its own;
- the further streams and the other new attacks (§4.9.6);
- all estimands on the rows that equal no training row, times left out;
- M-per − F, and the pre-to-post change of M-drift − F;
- the main arms with a threshold re-selected for each λ.

**Table 4.64 — What the secondary contrasts are for**

| Contrast | Question it helps to answer |
|---|---|
| PR-AUC versions | Do the findings depend on the one threshold? |
| Total N − F after the change | What does rule authority cost in all, fresh and stale together? |
| M-lag, M-lf | Does acting later, or on another signal, look different? |
| M-reb | Is keeping track of single rules worth it for detection? |
| Adaptive random forest | How does the system stand against an established method? |
| Shapley values with interactions; single-group and full-context effects | How do the operator groups work together? |
| Factor contrasts | Under which conditions does the picture change? |
| Matched transactions | Does the comparison of signal and schedule rest on unequal amounts of maintenance? |
| Corrected dataset | Do label and feature errors matter? |
| Further streams | Does the result depend on the sample of traffic? |
| Other new attacks | Does it depend on the attack that is new? |
| Rows unlike any training row, with each class weighted to its share among all rows | Does it rest on rows that the detector has already seen? |
| M-per − F; change of M-drift − F | Does scheduled maintenance help at all? Did maintenance already help before the change? |
| Threshold re-selected for each λ | Does the common threshold favour one weight? |

### 4.12.5 Programme-level synthesis (D4)

**Table 4.65 — Synthesis across scenarios ([Protocol])**

| Element | Specification |
|---|---|
| Model | Random-effects meta-analysis per confirmatory estimand; REML for τ²; Hartung–Knapp–Sidik–Jonkman interval with q replaced by max(1, q), on t with k − 1 df (Hartung & Knapp, 2001; Sidik & Jonkman, 2002) |
| Heterogeneity | τ² and I² always reported; a prediction interval only if k ≥ 4 |
| Primary pool | SC2–SC7; at least three evaluable scenarios are required. The pool of the first frozen design, SC2–SC5, is always shown beside it |
| Sensitivity pools | Adding SC1; leaving each scenario out in turn; SC2–SC4 on the corrected data in place of the original; SC5–SC7 with the mean of their further streams, whose standard error covers the choice of the traffic |
| Consistent-direction claim (H1, HR, H2, H5, H2m) | HKSJ 95% CI excludes 0, **and** the same sign in every pooled scenario (all but one if k ≥ 4), **and** no scenario's 95% CI entirely of the opposite sign, **and**, for a wider claim, own tests that reject in the same direction, confirmed by the further streams (§4.9.6): SC6 and SC7 for constructed streams beyond CIC-IDS2017, SC5 for natural traffic |
| Equivalence claim (H3, H3m) | HKSJ 90% CI within the margin, **and** every scenario's estimate within the margin and its 90% CI within twice the margin, **and** no scenario classified superior or inferior, **and**, for a wider claim, SC6 and SC7 (constructed streams) or SC5 (natural traffic) themselves equivalent, confirmed by their further streams. A scenario in which maintenance gained nothing measurable cannot support a wider claim: there, equivalence is trivial |
| Multiplicity | Synthesis intervals are not adjusted across estimands, and this is stated with every result |
| Interpretation | A summary across *these streams*, not a population of environments. SC6 and SC7 repeat two designs on data by the same makers; only SC5 bears on natural traffic elsewhere |

**Figure 4.53 — When a direction may be claimed for the pooled scenarios**

```mermaid
flowchart TD
    A{"At least three evaluable<br/>scenarios?"} -- "no" --> X["No synthesis; scenarios<br/>reported singly"]
    A -- "yes" --> B{"95% interval of the pooled<br/>effect excludes 0?"}
    B -- "no" --> Y["Heterogeneous<br/>or inconclusive"]
    B -- "yes" --> C{"Same sign in every scenario (all but one if<br/>four or more), and none with its 95% interval<br/>wholly on the other side?"}
    C -- "no" --> Y
    C -- "yes" --> E["Direction claimed on average<br/>across these streams"]
    E -. "SC6 and SC7 each also reject in the same<br/>direction, and their further streams confirm it" .-> G["May name constructed streams<br/>of both datasets"]
    E -. "SC5 also rejects in the same direction,<br/>and its further streams confirm it" .-> H["May name<br/>natural traffic"]
```

**Table 4.66 — What the pooled scenarios share, and what they do not**

| Scenarios | Share | Differ in |
|---|---|---|
| SC1–SC4 | Network, capture week, flow extractor, two attack families | Rows (none is used twice); benign capture days; the designed change |
| SC6, SC7 | A second network, two attack families, the makers of CIC-IDS2017 | Recorded day; the designed change |
| SC3 and SC6; SC4 and SC7 | The design of the change | Dataset, network and year |
| SC5 | No network, makers or files with the others | Order of the recording; real benign traffic; other features |

SC1 is pooled only in sensitivity analyses. The other six are not six independent pieces of evidence, and the text says so wherever they are combined.

### 4.12.6 How many seeds: blinded sample-size re-estimation

**Figure 4.54 — Blinded sample-size re-estimation ([Protocol]; Kieser & Friede, 2003)**

```mermaid
flowchart TD
    A["Run seeds 1–40 of each scenario's block, all arms"] --> B["Automated evaluator computes the blinded<br/>second moment of the H3 differences about 0:<br/>s²_b = Σd² / (n₀ − 1)"]
    B --> C["Output n_final and the underpowered flag only (no mean, SD or test)"]
    C --> D{"Smallest multiple of 10 giving 0.80 TOST power<br/>at true mean 0, margin 0.03, α = 0.01, SD = s_b"}
    D -- "≤ 120" --> E["Run seeds up to n_final (bounded to [40, 120])"]
    D -- "> 120" --> F["Run 120, declare H3 underpowered<br/>for that scenario BEFORE unblinding"]
    E & F --> G["Rule never changed after step 2"]
```

The lumped variance $`s^2_b`$ is never smaller than the ordinary sample variance of the same differences, and on average it is not smaller than the true variance. In a single study it can still fall below the true variance, so the target power is not guaranteed. The idea follows Kieser and Friede (2003), but it is applied here to paired differences, so it is not their estimator. The power of H1, HR, H2, H5 and the Family-B hypotheses at n = 40 is unknown, and stated as such. A preliminary simulation with normally distributed differences gave false-equivalence rates of 0.010 to 0.013 at a nominal 0.010, and power of at least 0.84 up to a seed-to-seed SD of 0.08 (protocol §8.5). It is repeated with the final analysis code in Stage 3.

**Figure 4.55 — How the rule for the number of seeds behaved in the preliminary simulation (invented, normally distributed differences; protocol §8.5)**

![Four small bar charts over true seed-to-seed standard deviations from 0.04 to 0.10. False equivalence stays between 0.010 and 0.013. Power falls from 0.98 to 0.64. The mean number of seeds rises from 40 to 118. The share labelled underpowered is 0 up to 0.06, 15 percent at 0.08 and 83 percent at 0.10.](figures/reestimation-simulation.svg)

*False equivalence is measured at a true difference of 0.03, where the dashed line marks the nominal 0.010. The other three panels assume a true difference of 0; the dashed line for power is the target of 0.80. Up to an SD of 0.08 the rule reaches the target by adding seeds. At 0.10 even 120 seeds are too few, and the rule says "underpowered" in most cases.*

**What the seed range can resolve.** Whether the equivalence test can succeed depends on how much the difference between M-drift and M-per varies from seed to seed. That variation was known only from five runs of an earlier project, too few to rely on; they were the reason for choosing a rule instead of a fixed number (§4.13.3). The rule itself uses no value from them. Table 4.67 therefore turns the question round and states the largest seed-to-seed standard deviation at which each seed count would still give a power of 0.80.

**Table 4.67 — Largest seed-to-seed SD of the difference at which equivalence can be shown with power 0.80 (calculated for a true difference of 0; not based on any data)**

| Seeds | H3, margin 0.03 MCC, α = 0.01 | H3, margin 0.03 MCC, α = 0.05 | H3m, margin 0.05 MCSC, α = 0.025 |
|---|---|---|---|
| 10 | 0.022 | 0.030 | 0.043 |
| 20 | 0.035 | 0.044 | 0.065 |
| 40 | 0.051 | 0.064 | 0.095 |
| 80 | 0.073 | 0.091 | 0.136 |
| 120 | 0.090 | 0.112 | 0.168 |

(α = 0.01 is the strictest Holm level among five hypotheses in Family A, and α = 0.025 the strictest among two in Family B.) If the difference between the two arms varies by more than about nine points of MCC between seeds, even the maximum of 120 seeds would leave H3 underpowered. The design would then say so before unblinding, as Figure 4.54 requires.

**Figure 4.56 — Chance of showing equivalence, by seed-to-seed SD and number of seeds (calculated for a true difference of 0, margin 0.03, α = 0.01)**

![Five falling curves for 40, 60, 80, 100 and 120 seeds. The curve for 40 seeds crosses the target of 0.80 at an SD of 0.051, the curve for 120 seeds at 0.090.](figures/tost-power.svg)

**The size of the study.** The design also implies an amount of computation, for which Stage 4 made a plan. Table 4.68 counts it.

**Table 4.68 — Runs implied by the design (calculated from Table 4.17, Table 4.50 and §4.9.1; seven scenarios unless stated)**

| Component | Per seed and scenario | At 40 seeds | At 120 seeds |
|---|---|---|---|
| Neural trajectories (Phase A), core | 1 | 280 | 840 |
| Core arms scored (N, F, M-drift, M-per, M-lag, M-lf, M-reb and 14 knockouts) | 21 | 5,880 | 17,640 |
| Re-scorings for λ = 0.7 and 0.9 (F, M-drift, M-per) | 6 | 1,680 | 5,040 |
| Factor modules: extra neural trajectories, 10 seeds (two latency levels, one capacity level) | 3 | 210 | 210 |
| Factor modules: extra arms scored, 10 seeds (provenance 6, gate 2, latency 8, horizon 4, capacity 4) | 24 | 1,680 | 1,680 |
| Corrected dataset (§4.9.1), SC1–SC4 only, 40 seeds: neural trajectories | 1 | 160 | 160 |
| Corrected dataset, SC1–SC4 only, 40 seeds: arms scored (N, F, M-drift, M-per and 14 knockouts) | 18 | 2,880 | 2,880 |
| Further streams (§4.9.6), 24 streams, 5 seeds: neural trajectories | 1 | 120 | 120 |
| Further streams, arms scored (the same 18) | 18 | 2,160 | 2,160 |
| Other new attacks (§4.9.6), 9 versions, 10 seeds: neural trajectories | 1 | 90 | 90 |
| Other new attacks, arms scored (the same 18) | 18 | 1,620 | 1,620 |
| Adaptive random forest, 10 seeds | 1 | 70 | 70 |
| Early check (§4.13.1), 2 streams, 40 seeds: neural trajectories | 1 | 80 | 80 |
| Early check, arms scored (N, F) | 2 | 160 | 160 |

**Figure 4.57 — The computation at 40 seeds per scenario (from Table 4.68)**

![Two bar charts. Neural trajectories: core design 280, latency and capacity modules 210, corrected 2017 data 160, further streams 120, other new attacks 90, early check 80. Scorings of rule-layer arms: core design 5,880, corrected data 2,880, further streams 2,160, factor modules 1,680, re-scoring for other weights 1,680, other new attacks 1,620, early check 160.](figures/run-counts.svg)

*The 70 runs of the adaptive random forest are not shown. Together this makes 940 neural trajectories and 16,060 scorings.*

Training and updating neural detectors is expected to be the main cost, and it grows with the number of *trajectories*, not with the number of arms. Sharing one trajectory among 21 arms therefore makes the comparison fair and should also help to make 14 knockout arms affordable. Generating rules and computing attributions add costs that grow with the number of arms. Chapter 5 gives the times measured on made-up traffic.

### 4.12.7 Missing and failed runs

- Every run is retained; a failed seed is never replaced.
- A seed is excluded from the confirmatory contrasts if one of the arms they need has failed: N, F, M-drift, M-per or a knockout. Every exclusion is reported.
- If more than 10% of a scenario's seeds are excluded, its confirmatory tests are void, and it is reported descriptively only.

**Figure 4.58 — What happens when a run fails ([Protocol], protocol §8.6)**

```mermaid
flowchart TD
    A["A run crashes, breaks an integrity<br/>rule or lacks output"] --> B["Kept and reported;<br/>the seed is never replaced"]
    B --> C{"Which arm failed?"}
    C -- "N, F, M-drift, M-per<br/>or a knockout" --> D["The seed leaves the<br/>confirmatory contrasts"]
    C -- "another arm,<br/>or the forest" --> E["The seed leaves only the<br/>contrasts of that arm"]
    D --> F{"More than 10% of the<br/>scenario's seeds gone?"}
    F -- "no" --> G["Tests go ahead with<br/>the remaining seeds"]
    F -- "yes" --> H["Tests void: described only,<br/>left out of the synthesis"]
```

A transaction that the end of the stream cuts off is not a failure. It is a normal event of the design, and it is counted as "censored".

---

### 4.12.8 Outcome-to-claim map

The map fixed, before any outcome of this study existed, what may be said for each pattern of results [Protocol §8.7]. Table 4.69 gives the core patterns and Table 4.70 the wording added for single questions.

**Table 4.69 — Core patterns of the outcome-to-claim map**

| Pattern | Result | Headline |
|---|---|---|
| **A** | H1 positive; HR positive; H5 not negative | A rule layer sharing authority with an adaptive detector goes stale at a measurable cost. Maintaining the rules improves detection over frozen rules after the shift, and keeps a rule-based account for a stated share of decisions. If H5 is positive: the hybrid also detects better than the detector alone. If H5 is not shown: no detection loss against the detector alone was shown, with the interval in the same sentence |
| **B** (cautionary) | H1 positive; HR positive; H5 negative | Stale rule authority costs detection. Maintenance reduces the cost of rule authority but does not remove it, and RQ4 quantifies the trade it buys |
| **C** | H1 not positive | Under these drifts, rule-layer staleness did not measurably cost detection beyond the cost of fusion itself. One more sentence says whether maintenance improved on frozen rules, made no measurable difference, or did harm |
| **D** | H1 positive; HR not shown | Stale rule authority costs detection, and this maintenance did not measurably improve on frozen rules |
| **E** | H1 positive; HR negative | Stale rule authority costs detection, and maintaining the rules made detection worse |

**Figure 4.59 — Which pattern a scenario receives**

```mermaid
flowchart TD
    Z{"H1 and HR both<br/>evaluable?"} -- "no" --> X["No pattern; results<br/>reported singly"]
    Z -- "yes" --> A{"H1: does staleness<br/>cost detection?"}
    A -- "not shown,<br/>or negative" --> C["Pattern C, with one<br/>sentence on HR"]
    A -- "positive" --> B{"HR: does maintenance<br/>improve on frozen rules?"}
    B -- "negative" --> E["Pattern E"]
    B -- "not shown" --> D["Pattern D"]
    B -- "positive" --> H{"H5: maintained rules against<br/>the detector alone?"}
    H -- "negative" --> BB["Pattern B<br/>(cautionary)"]
    H -- "positive, or<br/>not shown" --> AA["Pattern A"]
```

Every pattern has a sentence that was written before any result of this study existed. None of them is a failure of the study.

**Table 4.70 — Wording added for RQ2 and RQ3 in the map**

| Question | Result | Wording | Condition or limit |
|---|---|---|---|
| RQ2 | Withdrawal-dominance rule met | Most of the improvement over frozen rules comes from withdrawing rules that failed validation, which hands their rows back to the detector, and more than from learning new rules | Only if its share is shown to exceed one half; otherwise "the largest share" |
| RQ2 | Addition-dominance rule met | The same two wordings, for learning new rules | Agrees with most prior ablations; the evidence is mixed |
| RQ2 | H2 rejects, but the dominance rule is not met | [Group] receives more Shapley credit than [the other], but not robustly | — |
| RQ2 | H2 does not reject | Attribution reported as estimated; no dominance wording | — |
| RQ3 | Equivalent | Timing maintenance by the supervised drift signal gave no benefit as large as 0.03 MCC over a fixed schedule, in line with much of the model-retraining literature | A smaller difference may still exist |
| RQ3 | Superior | Maintenance timed with detector updates by the supervised signal outperformed a fixed schedule | No attribution to drift detection as such |
| RQ3 | Inferior | A fixed schedule outperformed signal-timed maintenance | — |
| RQ3 | Inconclusive | The study could not distinguish the two within ±0.03 MCC | — |
| Any | A result of SC5, SC6 or SC7 that the further streams do not confirm | It was shown on the one stream of that scenario; the further streams did not confirm it | Never read as refuted; a clear reversal is stated beside the headline |

**How the map is read.** Each scenario is classified on its own first. A general headline then depends on the synthesis rules of §4.12.5, not on counting letters. H1 and HR must both meet them. If either does not, the result is "heterogeneous or inconclusive", which is never read as evidence of no effect. Pattern D, and pattern C with H1 not shown, can therefore describe a single scenario but never the whole study.

Three qualifiers apply to every headline:
- If H1 or HR misses its synthesis rule, there is no general headline; the disagreement is the result.
- The headline names its data. A claim from the synthesis reads "on average across the pooled streams" and lists them by dataset. "On constructed CIC-IDS2017 streams" is used only if SC2–SC5 meet the rule without SC6 and SC7. Wider wording needs the own tests of SC6 and SC7 (for CSE-CIC-IDS2018) or of SC5 (for the natural traffic of APPRAISE), and the confirmation of their further streams, for every claim in the sentence.
- Every headline carries the scope of Amendment 2.

---

## 4.13 Information timing, blinding and integrity

**Table 4.71 — Safeguards ([Decided] D5, D7; [Protocol] procedures)**

| Safeguard | Rule |
|---|---|
| No look-ahead | No detector, scheduler, updater, operator or threshold uses the boundary, future labels or future rows |
| Training-only fitting | Preprocessing, detector training, R₀ and thresholds use training and development data only |
| Phase isolation | Phase A is fixed before Phase B; Phase B is read-only |
| Blinding | No outcome is computed or viewed until the design and the analysis code are frozen. Outcomes stay sealed until verification passes. The exceptions are the automated n_final, the automated verdict of the early check (§4.13.1) and, only if that verdict is "no-go", the values of the check |
| Analysis code tested first | On synthetic streams, including a null construction (all arms copies of one arm) and a planted-effect construction |
| Errors found after the freeze | Corrected in the open: a dated entry in the decision log, a new frozen version, and every earlier report kept. If the part that makes the runs changes, all runs are repeated; if only the part that reads them changes, they stand, and a fingerprint proves it |
| Reporting | Figures and reports generated only from recorded evidence; null, inferior and heterogeneous results reported with equal prominence |

**Figure 4.60 — From frozen design to opened results**

```mermaid
sequenceDiagram
    participant D as Design and code
    participant R as Runs
    participant V as Sealed store
    participant P as People and AI assistants
    D->>D: design frozen, hash recorded (done)
    D->>D: code tested on synthetic streams, then frozen
    D->>D: computing plan recorded
    D->>R: early check
    R->>V: values of the check, sealed
    V-->>P: one word only: go or no-go
    D->>R: 40 seeds per scenario, all arms
    R->>V: outcomes, sealed
    V-->>P: number of seeds and underpowered flag only
    D->>R: remaining seeds
    R->>V: outcomes, sealed
    P->>V: verification of integrity, isolation, completeness
    V->>P: seal opened, analysis exactly as planned
```

*Shown for a "go". After a "no-go", the values of the early check are opened (§4.13.1).*

**Table 4.72 — What anyone may see before the seal is opened**

| Item | Visible? |
|---|---|
| Whether a run has finished, and its error messages | Yes |
| The number of seeds each scenario needs, and the underpowered flag | Yes |
| The verdict of the early check | Yes: one word |
| The values of the early check | Only after a no-go |
| Any score, count of rules or updates, difference, interval or test result | No |

### 4.13.1 An early check before the experiments

The attacks in the constructed streams are easy to recognise (§4.9.5). It is possible that the detector and the frozen rules both stay close to perfect after the change. The full study would then have nothing to explain, and this would be known only after about a thousand runs. An early check guards against that [Protocol, protocol §10.1].

**What is run.** Two streams are built from CIC-IDS2017 rows that no scenario uses. In one, HTTPS appears (as in SC1); in the other, password guessing on FTP (as in SC4). Only the detector and the frozen rules are run, with 40 seeds each. No maintained arm is run.

**Table 4.73 — The two streams of the early check ([Protocol], protocol §10.1)**

| | EC1 | EC2 |
|---|---|---|
| Built like | SC1 | SC4 |
| Benign traffic from | Monday, rows left over | Wednesday, rows left over |
| Benign rows left over; needed | 164,609 without HTTPS and 113,514 with it; 162,000 and 18,000 | 199,437; 180,000 |
| Change at row 40,000 | HTTPS becomes 25% of benign traffic at once | FTP-Patator becomes 25% of attacks |
| Rows of the new attack left over; needed | — | 3,915; 2,000 |
| What it shares with the scenarios (never a row) | Main attack families; benign day and change of SC1 | Main attack families; benign day of SC2, new attack family of SC4 |
| Seeds | 8000–8039 | 9000–9039 |

**The rule.** The check says *no-go* only if both streams show that stale rules change detection by less than 0.03 MCC, in either direction, or that the rules hardly decide anything. Otherwise it says *go*. A large effect against the expectation is also a go, so the check cannot favour the hoped-for result.

**What is seen.** After a *go*, only that word is given out; the values stay sealed with all other outcomes. After a *no-go*, the values are opened, and the author decides whether to run the study and expect a null result, or to amend it. An amendment made then may change only the scenarios, and every scenario it touches counts as exploratory.

**Figure 4.61 — The early check and what follows from it**

```mermaid
flowchart TD
    A["All code frozen;<br/>computing plan recorded"] --> B["EC1 and EC2:<br/>arms N and F, 40 seeds each"]
    B --> C{"In both streams: is the effect shown to be<br/>smaller than 0.03, or do the<br/>rules hardly decide anything?"}
    C -- "no" --> G["Go: values stay sealed,<br/>design unchanged"]
    G --> S5["Stage 5"]
    C -- "yes" --> N["No-go: values are opened<br/>and recorded"]
    N --> O{"The author decides"}
    O -- "run as planned" --> S5b["Stage 5, a null result<br/>is expected"]
    O -- "amend" --> M["Only scenarios may be changed or added;<br/>those count as exploratory"]
    M --> S5c["Stage 5 with the<br/>amended design"]
    B -. "over 10% of a stream's<br/>seeds still fail" .-> VV["No verdict: the author decides<br/>without seeing any value"]
```

**What it cannot do.** A *go* does not promise an effect. If there is none, the check notices in about 98% of cases when seeds vary little (an SD of 0.04), but in only about 55% when they vary more (0.06). These figures come from a simulation without real data.

**Figure 4.62 — How often the early check says "no-go" (simulation without real data, protocol §10.1)**

![Left: if there is no effect, 40 seeds say no-go in 98, 84 and 55 percent of cases at standard deviations of 0.04, 0.05 and 0.06; 10 seeds in 5, 1 and 0 percent. Right: if 5 percent of seeds carry an effect, 40 seeds wrongly say no-go in 2 percent of cases, 10 seeds in 36 percent.](figures/early-check.svg)

*This is why the check uses 40 seeds. With 10, it would hardly ever have stopped a study that had nothing to find.*

### 4.13.2 The stages, and what completes each

**Table 4.74 — Stages from the design to the thesis ([Protocol], protocol §10)**

| Stage | Content | Complete when |
|---|---|---|
| 2. Design | Protocol, specifications of SC1–SC7, freeze | Frozen with a recorded hash |
| 3. Implementation | Phases A and B, all arms and factor levels, the forest, the streams, the analysis code | The synthetic tests pass (Table 4.75) |
| 4. Computing plan and early check | A plan from timing on synthetic data; then the early check | The plan was recorded before the check, and the verdict is recorded |
| 5. Experiments | The first 40 seeds of every scenario, the runs on corrected data, the blinded rule, the remaining seeds | All runs are recorded, failures included |
| 6. Verification | Integrity, isolation and completeness, before any outcome is read | A verification record exists |
| 7. Analysis and writing | Exactly as planned in §4.12 | The thesis is finished |

**Table 4.75 — What the synthetic tests of Stage 3 must show ([Protocol], protocol §§3, 8.5, 9 and 10)**

| Property | Why it matters |
|---|---|
| No arm can change the detector's trajectory | Otherwise differences between arms would not come from the rules alone |
| All groups off gives exactly F; all groups on gives exactly M-drift | The attribution of RQ2 rests on these two ends |
| Every combination of groups behaves as its definition says | The same |
| Publishing an effect that belongs to no group makes the tests fail (one stated exception: `rebuilt` in M-reb) | No effect may escape the attribution |
| If every arm is a copy of one arm, the analysis finds no difference between them | The analysis invents no effects |
| If an effect is planted, the analysis finds it | The analysis can find effects |
| The rule for the number of seeds behaves as simulated beforehand | The error rates stated in §4.12.6 hold for the real code |

If the plan of Stage 4 turns out to be too expensive, the protocol also fixes what is cut, and in which order: the weights 0.7 and 0.9 to 10 seeds; then M-lag and after it M-lf to 10 seeds; then the maximum number of seeds, never below 40. No factor of requirement D2 may be dropped, and neither may M-reb or the forest.

### 4.13.3 What was known when the design was made

"Fixed before any outcome" means, everywhere in this thesis, *before any outcome of this study*. It does not mean that the design was made without knowledge. An earlier project of the same author on the same subject had produced results: five seeds on one stream built from CIC-IDS2017, in which HTTPS traffic appears suddenly, as in SC1, and repetitions of them with other weights, label delays, drift monitors and gates. The author and the AI assistant knew these results when the design was written.

The first drafts of the protocol (versions 0.1 to 0.6, 18 and 19 December 2026) used them openly as a pilot. On 19 December the project was started afresh. The numbers were removed from the protocol, and its version note says that no design choice changed. The old drafts and results are public on the branch [`archive`](https://github.com/Korj14/concept-drift-ids/tree/archive) of the repository, where the influence can be traced. No number from there is repeated here, because those results are no evidence for anything in this thesis.

What came into the design from the earlier project:

- **Three expectations.** The first drafts expected that frozen rules cost detection, that withdrawing recovers most of the cost, and that a drift signal has no advantage over a schedule. All three had been seen in the earlier project. The second was dropped with the fresh start on 19 December ("none registered"). The governing document gave the literature as its reference, which leans the other way; the version note of the protocol said that no design choice had changed. The test of H2 was two-sided before and after. The first and the third stayed; both have support in the literature too (Table 1.15). In this study withdrawing came out ahead in SC4, and adding in SC2 (§7.3.1).
- **The division of the gain.** Shapley values had been used there as well, to divide the gain of maintenance among kinds of rows.
- **The definition of H1.** Rules had cost detection there even before the change. This is why H1 subtracts the difference before the change from the one after it (§3.6).
- **The margin of 0.03 MCC.** The drafts set it beside half of the effect that maintenance had had there, and beside the spread of the detector between runs, with the remark that these do not derive it.
- **The rule for the number of seeds.** Five runs gave too uncertain a picture of the spread. This is why a fixed number of 40 was replaced by the blinded rule of §4.12.6.
- **The comparison with a schedule.** A schedule with exactly as many steps as the signal was dropped, because the signal had always used all its steps there. In this study it did not (§6.11.6), so the two arms differ in the amount of work.
- **The role of SC1.** A stream of this kind had raised the hypotheses, and cannot confirm them. SC1 is exploratory for this reason.
- **The changes of SC2 to SC4.** A changed GoldenEye attack, a slow arrival of benign traffic and an unseen attack had been planned there as replications. They were never run, and the streams of this study were built anew.
- **Settings.** The size of the network, the depth of the trees, the bars of the test for rules, the settings of the drift detector, the delays of the labels and equal weight for detector and rules were taken over. Equal weight had been chosen there, from six weights between 0.5 and 1, because the hybrid scored best with it on development data of CIC-IDS2017.
- **The veto.** That equal weight and a threshold above 0.5 give a fully confident benign rule the last word had been written down there on 7 October 2026.

**What follows from this.** No setting was tuned on a stream of this study, and no run, number or line of code of the earlier project enters its results. But the design is not independent of CIC-IDS2017, on which SC1 to SC4 are built. The results of SC2 to SC7 come from streams that no one had run before. They are tests of hypotheses that had been formed elsewhere, which is what a confirmatory test is. They are not a test of settings chosen blindly.

**A correction.** Until 26 December 2026, several documents of this project, among them version 1 of the preprint, said that nothing from the earlier project had been used, neither as a pilot nor as a planning value. For code and evidence this is true. For the planning it was wrong. A check of all claims before publication found the error; the decision log of that day records it.

---

## 4.14 What is decided and what is still open

Writing this thesis alongside the work, and a critical reading by AI reviewers, produced a list of 31 open points in the draft design. Draft v0.8 of the protocol settled 25 of them on 22 December 2026, and five more that came up on the way. Draft v0.9, of the same day, selected the independent dataset and corrected the errors found by three further AI reviews. After a fourth, version 1.0 was frozen. Versions 1.1 to 1.4 amend it (§4.14.2). Table 4.76 shows the state of each point. The decisions were taken by the AI assistant on the author's instruction, and nobody independent has checked them.

**Table 4.76 — The design points, and how each was settled ([Protocol], version 1.4)**

| # | Point | Settled as | State |
|---|---|---|---|
| 1 | Lifecycle operator | Written in full (protocol §5.6) | Settled |
| 2 | Extraction of the initial rules | Leaves of a depth-4 tree on the 12 features with the highest SHAP values | Settled |
| 3 | Training of B1 | AdamW, at most 50 epochs, early stopping | Settled |
| 4 | Neural adaptation | 500 steps on half recent and half training rows; a pause of one label latency between updates; one follow-up update | Settled |
| 5 | M-per clocks | Equally spaced, with a random phase per seed | Settled |
| 6 | Specifications of SC1–SC4 | Written (protocol §11) | Settled |
| 7 | SC5 | APPRAISE selected and specified; its labelling description read by the author on 23 December 2026 | Settled |
| 8 | Preprocessing and features | 68 features, signed logarithm, standardised on training data | Settled |
| 9 | One-sided H1 | Made two-sided | Settled |
| 10 | Equivalence margins | Kept; 0.03 MCC equals about 5 points of recall at 10% attacks | Settled |
| 11 | n₀ = 40 | Kept; detects a standardised effect of 0.56 at the strictest level | Settled |
| 12 | Four-group mapping | Kept | Settled |
| 13 | Re-estimation rule and its bounds | Kept | Settled |
| 14 | Common evidence rule | Kept | Settled |
| 15 | Whether D4 covers the 10-seed factor modules | No, they are estimation only | Settled |
| 16 | Whether to keep Amendment 1 | Kept | Settled |
| 17 | "H1 positive, recovery not shown" was missing from the claim map | Patterns D and E added | Settled |
| 18 | Different thresholds for N and the hybrids | One threshold for every arm | Settled |
| 19 | Bounds in the acceptance gate | One-sided; redundant criteria dropped | Settled |
| 20 | No recurring drift in SC1–SC4 | Stated as a limit | Settled |
| 21 | Length of the post region | 80,000 rows | Settled |
| 22 | RQ5 expectation partly true by definition | Definitional and empirical parts separated | Settled |
| 23 | Wording "most of the recovery" | Needs more than half of a shown recovery; addition dominance named | Settled |
| 24 | When validity is measured | One label latency after the window; Amendment 3 | Settled |
| 25 | How recovery is judged | A hypothesis of its own, HR | Settled |
| 26 | Combining confidences | The highest confidence; the score stays on the rule's side of the threshold | Settled |
| 27 | Windows with one class | NA, or 0 if only one class is predicted | Settled |
| 28 | Claim about the blinded variance | Corrected | Settled |
| 29 | Equivalence intervals | Matched to the level of the test | Settled |
| 30 | Empty clause in the dominance rule | Removed | Settled |
| 31 | When a transaction is superseded | Never: the rule was removed | Settled |
| 32 | *New:* a precision bar of 0.80 cannot expose a stale benign rule | A bar of 0.98 for benign rules | Settled |
| 33 | *New:* withdrawal cannot raise MCSC | No dominance claim for MCSC | Settled |
| 34 | *New:* an early drift signal could waste one of M-drift's four slots | It is held until there is enough evidence | Settled |
| 35 | *New:* different explainers for B1 and B2 | One explainer | Settled |
| 36 | *New:* synthesis intervals are not adjusted for multiplicity | Stated with every result | Settled |

Points 12 to 16 are judgements, and so are six further positions: that the SC5 criteria were applied fairly; that adding HR is right, although it makes the strictest test level 0.01 instead of 0.0125; that the follow-up update is reasonable; that 500 flows per hour is a fair sample of SC5; that SC2's change by the server's answer is a fair shift of one attack family; and that two pooled mornings, and dropping attack flows without payload, are right for SC1–SC4. The reasons are in the protocol, §14. The protocol addresses these questions to an independent reviewer. The author has since decided to do without one, so the positions stand as they are, unchecked by anyone independent.

**Figure 4.63 — What is done, and what can still change the design**

```mermaid
flowchart TB
    P["Protocol 1.4 with SC1–SC7<br/>(steps 2.1–2.3a)"] --> F["Design frozen, hash recorded<br/>(step 2.5)"]
    F --> I["Stage 3 may start"]
    I --> E["Stage 5: experiments"]
    R["Any later change"] -. "only by<br/>recorded amendment" .-> F
    L["Labelling section of the<br/>APPRAISE paper read"] -- "done,<br/>23 December 2026" --> E
```

**What the freeze is worth.** GitHub's own record of the pushes shows that the design was public from 22 December 2026, its last version from 24 December, 22:09 UTC, and the frozen program from 25 December, 01:55 UTC. The first run of the study ended at 04:40 UTC that day, by the clock of the author's computer ([`docs/evidence.md`](../docs/evidence.md) lists the times). The freeze does not show that the design was made without knowledge (§4.13.3), nor that its rules are good. No independent person has checked them, and the design was written by an AI assistant.

### 4.14.1 What the reviews by AI agents changed

AI agents have attacked the design in several rounds. They are not independent reviews. They are reported because the errors they found show where a design of this kind can fail without anyone noticing.

**Table 4.77 — Flaws found in drafts v0.8 and v0.9 that could have spoiled the study**

| Flaw | What would have happened | Correction |
|---|---|---|
| After a sudden change, M-drift acted once, on evidence about 90% out of date | Signal-timed maintenance would have looked useless | One follow-up update (§4.4.2) |
| An update during validation cancelled the transaction | The schedule would have lost transactions for a reason unrelated to timing | Transactions are never cancelled (§4.7) |
| Thin evidence counted as failure | Sound rules would have been withdrawn, and this would have looked like staleness | A third verdict, "undecided" (§4.7) |
| A rule just replaced could return in the same step | Two copies of one rule could have been active | Only rules that were out at the start may return |
| No rule for experiments in which nothing happened | "No difference" could have been reported as equivalence | "Not evaluable" and "degenerate" results (§4.12.3) |
| Equivalence could rest on a few seeds | False equivalence in up to 16% of cases, instead of 1% | The label "seed-dependent" (§4.12.3) |
| Two parts of the claim map contradicted each other (also in the first corrected version) | The headline could have been chosen after the results, or never given | One rule for how the map is read (§4.12.8) |
| A relearned rule was dropped if an old copy existed (first corrected version of v0.9) | A failed rule could have stayed active, and relearning would have been credited to reactivation | Candidates are not compared with rules that are out (§4.6.4) |

### 4.14.2 What was amended after the freeze

The design was frozen on 22 December 2026 as version 1.0 and amended the same day. The literature check had opened published error studies of CIC-IDS2017, and three of its errors reached into SC1–SC4. No detector of this study had been trained, so no outcome of this study could have influenced the changes. They are: the payload rule; a new definition of SC2's change; a new benign source for SC4; and a planned analysis on the corrected dataset (all in §4.9.1). The arms, estimands, hypotheses, tests, margins and seeds did not change.

A second amendment (version 1.2, 24 December 2026) added SC6 and SC7 and widened the synthesis and the claim rules to them (§4.9.5). It also states that SC5 hardly changes. Again no detector of this study had been trained. SC1–SC5, the arms, hypotheses, tests and margins stayed as they were.

A third amendment (version 1.3, the same day) added the two comparisons of §4.5.1 and the early check of §4.13.1. An AI agent then attacked the second and third amendments. Two of its findings show what could have gone wrong. With the 10 seeds first planned, the early check would hardly ever have said *no-go*, whatever the truth; it now has 40. And a calm stream such as SC5 could have "confirmed" that trigger and schedule are equal, simply because maintenance did nothing there; such a result is now called trivial and supports no wider claim.

A fourth amendment (version 1.4, 25 December 2026, while the program was being written) answers the criticisms of Table 4.49. It adds further streams, other new attacks, a full analysis on corrected data and an adjustment over the whole study. Three AI agents attacked it before it was frozen. Among their findings: a result that is not confirmed was at first worded as one that "holds for one stream only", which would itself have been a claim, and often a false one. No detector of this study had been trained on real data. Everything in it adds evidence or makes a claim harder; nothing makes one easier.

**The lesson of SC2.** Version 1.0 chose its shift by a large distance between two sets of flows, without asking what caused it. The cause was mostly broken flows. Had the study run that way, SC2 would have measured how rules cope with extraction errors.

**Table 4.78 — The frozen design and its amendments**

| Version | Date | What changed | What stayed the same |
|---|---|---|---|
| 1.0 | 22 December 2026 | Frozen | — |
| 1.1 | 22 December 2026 | How SC1–SC4 are built; a planned analysis on corrected data | Arms, estimands, hypotheses, tests, margins, seeds |
| 1.2 | 24 December 2026 | SC6 and SC7 added; synthesis and claim rules extended to them | Arms, estimands, hypotheses, tests, margins, SC1–SC5 |
| 1.3 | 24 December 2026 | M-reb, the adaptive random forest and the early check added; two claim rules made stricter | Hypotheses, estimands, tests, margins, scenarios, seeds, all earlier arms |
| 1.4 | 25 December 2026 | SC5–SC7 repeated on 24 further streams; wider claims need their confirmation; nine other new attacks; corrected data with 40 seeds and all tests; Holm over all 42 tests beside the primary ones; estimates without the rows known from training; a synthesis with the variation between streams | Scenarios, arms, estimands, hypotheses, margins, primary tests, seed rule, early check |

No detector of this study had been trained on real traffic, and no outcome of it computed, before any of these changes. Results of the earlier project were known throughout (§4.13.3).

**Figure 4.64 — The design from first draft to version 1.4**

```mermaid
timeline
    title The study design in December 2026
    18–19 December : Drafts 0.1 to 0.7
    22 December : Drafts 0.8 and 0.9, APPRAISE selected : Version 1.0 frozen : Version 1.1, cleaner SC1 to SC4
    23 December : Labelling section of the APPRAISE paper read : SC5 found to be calm
    24 December : LUFlow and CSE-CIC-IDS2018 measured : Version 1.2, SC6 and SC7 : Version 1.3, M-reb, forest and early check
    25 December : Version 1.4, further streams and other attacks
```

---

## 4.15 Traceability: from research question to claim

**Table 4.79 — Traceability matrix**

| RQ | Arms needed | Estimand | Test | Possible headlines |
|---|---|---|---|---|
| RQ1 | N, F | Δ₁ (DiD); V_r(w), F_r(w), states | H1 (Holm, Family A) | Staleness costs / does not measurably cost beyond fusion |
| RQ2 | F, M-drift, 14 K-S | Shapley φ_g (MCC, MCSC) | H2, H2m (Holm) + conjunctive rule | Withdrawal dominance / not robust / estimated only |
| RQ3 | M-drift, M-per (+ M-lag, M-lf) | Δ₃ (MCC, MCSC) | H3, H3m (TOST) | Equivalent / superior / inferior / inconclusive |
| RQ4 | All maintained arms, F | Areas between MCC and coverage trajectories | Estimation | Trajectories with joint uncertainty |
| RQ5 | M-drift, N + factor arms | Δ₅; moderators | H5 (Holm) + estimation | Helped / no detectable difference / harmed, with moderators |

**Figure 4.65 — From raw traffic to a headline: the full chain, and who may see what**

```mermaid
flowchart TB
    A["Dataset"] --> B["Scenario stream,<br/>delayed labels"]
    B --> C["Phase A"]
    C --> D["Phase B, all arms"]
    D --> E["Sealed outcomes"]
    E --> F["Verification:<br/>integrity, isolation, completeness"]
    F --> G["Unsealing"]
    G --> H["Analysis fixed<br/>in advance"]
    H --> I["Outcome-to-claim map"]
    I --> J["Headline and qualifiers"]
    E -. "only n_final leaves the seal" .-> K["Seed count"]
    K -.-> C
```

---

## 4.16 Initial threats to validity

**Table 4.80 — Threats identified before any outcome of this study was seen (revisited in §7.10)**

| Type | Threat | Mitigation in the design |
|---|---|---|
| Internal | Rule effects confounded with detector differences | Shared fixed neural trajectory |
| Internal | Trigger timing confounded with the volume of maintenance | Cap and common evidence rule; matched-transaction sensitivity analysis |
| Internal | M-drift timing coincides with neural updates | Reported as "timed with detector updates"; M-lag and M-lf as descriptive contrasts |
| Internal | Shapley credit tilted toward withdrawal by structural dependency | Conjunctive claim rule |
| Construct | Coverage is not human comprehensibility | Transparency explicitly means "rule coverage" (Amendment 2, S5) |
| Construct | Validity depends on complete, correct, delayed labels | Assumption A1, stated with every result |
| Construct | MCSC could hide which class drives a change | Components always reported |
| Statistical conclusion | Few seeds cannot reject after correction | At least 10 seeds; blinded re-estimation from 40 |
| Statistical conclusion | Multiple families | Holm within each; familywise error across both (≤ 0.135, all labels counted) stated |
| External | CIC-IDS2017 streams are constructed, and share a network, a capture week and two attack families | SC6 and SC7 repeat two designs on a second dataset; SC5 is the only natural stream; synthesis read as a summary across these streams |
| External | No natural stream with a large, lasting change was found; SC5 is calm | Stated with every result; claims about natural traffic need SC5's own test |
| Internal | Attacks in the constructed streams are scripted and easy to recognise | Stated in advance (§4.9.5); the effects of interest are differences between arms after the change |
| External | CIC-IDS2017 label and feature errors | Payload rule and choice of half-days (§4.9.1); all tests repeated on the corrected dataset |
| Statistical conclusion | One stream per scenario: seeds do not cover the choice of the traffic | Eight further streams for SC5, SC6 and SC7, with the stream as the unit; not possible for SC1–SC4, and said so |
| External | The unseen attack is one family of many | Nine other families in SC4 and SC7 (§4.9.6) |
| External | SC5's attacks were staged, from five machines | Addresses are not used as features; stated with every SC5 result |
| Construct | SC5's labelling rule was inferred from the data, and the paper gives no labelling procedure | The author compared the rule with the paper: no contradiction (23 December 2026) |
| Statistical conclusion | A test returns a number although no maintenance took place | "Not evaluable" fixed in advance (§4.12.3) |
| External | One rule class and one fusion rule | Scope limits (Amendment 2, S4) |
| Internal | Neural-only and hybrid arms could decide differently on uncovered rows | One threshold for every arm |
| Internal | A schedule may happen to line up with the drift | Random phase per seed |
| Construct | A small rule may lose "valid" status for lack of rows | Indeterminate and NA states kept separate and reported |
| External | Complete labels are more favourable than practice | Stated with every result (Amendment 2, S2) |
| Interpretive | Definitional truths reported as findings | §3.5.8 lists them in advance |
| Interpretive | Framing chosen after results | Outcome-to-claim map fixed in advance |

**Figure 4.66 — The main threats, grouped by what they endanger**

```mermaid
mindmap
  root((Threats))
    Is the cause right?
      Detector differences
      Unequal amounts of maintenance
      Signal tied to neural updates
      Credit tilted to withdrawal
      Scripted, easy attacks
    Is the right thing measured?
      Coverage is not comprehension
      Validity needs late, correct labels
      Labelling of SC5
    Are the statistics sound?
      Few seeds
      One stream per scenario
      Many hypotheses
      Tests without maintenance
    Does it hold elsewhere?
      Constructed streams
      Calm natural stream
      Errors in the dataset
      One rule class, one fusion rule
    Is it told honestly?
      Definitions sold as findings
      Framing after the results
```

---

## 4.17 Data, ethics and reproducibility

**Table 4.81 — Data, ethics and reproducibility commitments**

| Topic | Commitment |
|---|---|
| Data | Existing research datasets only; no traffic is captured for this study. The independent dataset, APPRAISE, is published under CC BY 4.0. CSE-CIC-IDS2018 may be used and passed on with citation; its corrected version states no terms of its own |
| Personal data | No attempt is made to identify people or organisations from addresses in the datasets |
| Dual use | The study concerns defence. It publishes no attack tool and no method for evading a detector |
| Reproducibility | The design, code, seeds and the record of every run, including failures, are kept. Datasets are not redistributed; instructions for obtaining and preparing them are given |
| Fixed in advance | The design was frozen with a recorded hash on 22 December 2026 in a public repository, before any detector of this study was trained. No registry was used |
| Use of AI | The literature search, design, program, analysis, text and reviews were made with an AI assistant under the author's direction; this is stated wherever it bears on the evidence (§2.1.16) |
| Independence | No independent person has reviewed the design, and none will: the author decided to do without such a review. This is a limitation of the study |

---

## 4.18 Chapter summary

The solution to a lack of controlled evidence is a controlled study. One adaptive detector history per seed is shared by every arm, so that rule-maintenance policies can be compared with everything else held still. Four switchable groups of operations make recovery attributable, a common budget and evidence rule limit how far trigger and schedule can differ in anything but their timing, and an analysis plan written beforehand decides what each pattern of results will be allowed to mean. The arms, factors, estimands and integrity requirements are decided. The evidence rule, the operator mapping, the tests, the margins, the seed rule and all seven scenarios are specified in version 1.4 of the protocol, which is frozen. How the independent dataset was labelled has been checked against its paper. No independent person has reviewed the design, and none will; this is stated as a limitation. What the experiments show is reported in Chapter 6.

**Table 4.82 — The methodology on one page: what is fixed here, and what other stages add**

| Part of the methodology | Fixed in this chapter | Added elsewhere |
|---|---|---|
| Data | Seven scenarios, down to the choice of every row | The built streams, their hashes and their audit (Chapter 5) |
| Detector and its adaptation | All settings | Pinned library versions (Chapter 5) |
| Rules and their lifecycle | Generation, gate, operator, order of steps | The tested code (Chapter 5) |
| Arms and factors | 21 arms, one external reference, seven factor modules | The second detector B2 is feasible and needs no fallback (Chapter 5) |
| Outcomes and analysis | Measures, hypotheses, tests, margins, claim map | The frozen analysis code (Chapter 5) |
| Number of seeds | The rule, between 40 and 120 | The number (set in Stage 5, blinded: 40 in every scenario) |
| Computing | The order of cuts, if needed | The plan and the early check (Stage 4) |
| Results | None | Stages 5 to 7 |
