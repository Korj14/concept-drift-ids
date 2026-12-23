# Chapter 4 — Proposed solution and methodology: a controlled study of rule-layer maintenance

> **Manuscript status.** Written in outline at the close of Stage 1, and in full on 22 December 2026, when the design was completed and frozen. Two kinds of content appear, and each statement is marked by its source:
> - **[Decided]** — fixed in Stage 1 by the research gap's design requirements D1–D7 and Amendments 1 to 4 ([`docs/research-gap.md`](../docs/research-gap.md)). These do not change without a recorded amendment.
> - **[Protocol]** — taken from the study protocol, version 1.3 ([`docs/study-protocol.md`](../docs/study-protocol.md)), frozen on 22 December 2026 and amended the same day and on 24 December 2026 (§4.14.2). Several reviews by AI agents have corrected it, but **no independent person has reviewed it**, and the author decided to do without such a review. Any later change is a recorded amendment.
>
> Where the two differ, the protocol decides. No component of the solution has been implemented or run. The numbers in this chapter are counts of raw data, calculations from the design, or invented examples, and each is labelled.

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
6. Outcomes are compared within seed and analysed under a pre-registered plan, with multiplicity control and a fixed mapping from result patterns to headline claims.

There are seven scenarios: four constructed CIC-IDS2017 streams, two constructed CSE-CIC-IDS2018 streams that repeat two of the four, and one stream in natural time order from an independent dataset, APPRAISE.

### 4.1.1 How the solution answers the problem

The word "solution" needs care. The problem of Chapter 3 is a lack of evidence, so its solution is **a study that produces that evidence**, not a new detector or a better rule-maintenance method. Table 4.1 matches each element of the problem with the element of the design that addresses it.

**Table 4.1 — From each part of the problem to the part of the solution**

| What is missing (Chapter 3) | What the solution provides | Section |
|---|---|---|
| A way to see the rule layer's effect apart from the detector's | One neural trajectory, computed once and shared by all arms | §4.4 |
| The cost of stale authority against the same detector alone | Arms N and F, and a difference-in-differences | §4.5, §4.12 |
| Knowledge of which operations recover the cost | Four operator groups that can be switched off independently; all 16 combinations | §4.6 |
| A fair comparison of trigger and schedule for rules | Same cap, same evidence rule, different clocks | §4.5, §4.7 |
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

**Table 4.2 — Design requirements and how the solution meets each**

| Requirement (research gap §5) | Status | How the solution meets it |
|---|---|---|
| **D1 Arms** on one shared adaptive neural trajectory per seed: N, F, M-drift, M-per and the 14 knockouts | [Decided] | Two-phase design (§4.4): Phase A computes the trajectory once; Phase B scores every arm read-only on it |
| **D2 Factors**, each with its own contrast: trigger signal, rule provenance, authority weight, label latency, validation gate, detector capacity | [Decided] list; [Protocol] levels | Factor modules varied one at a time from the primary configuration (§4.10) |
| **D3 Scenarios**: at least three controlled drift types, plus an independent second flow dataset chosen against prior criteria | [Decided] | SC1–SC4 on CIC-IDS2017; SC6 and SC7 on CSE-CIC-IDS2018; SC5 on APPRAISE, a production network in another country (§4.9) |
| **D4 Statistics**: seeds chosen by power (at least 10), a pre-registered synthesis, per-scenario reporting, effect sizes first | [Decided] requirement; [Protocol] procedure | Blinded sample-size re-estimation from 40 seeds (§4.12.6); random-effects synthesis (§4.12.5) |
| **D5 Information timing**: only past information; boundary evaluator-only; preprocessing fitted on training data | [Decided] | Test-then-update; delayed labels; evaluator-only boundary (§4.13) |
| **D6 Outcomes** per window and seed: detection, staleness constructs, transparency constructs, trigger timing, lifecycle events, compute cost | [Decided] | Outcome set (§4.11) |
| **D7 Integrity**: every run retained, analysis frozen before outcomes, figures from recorded evidence, nulls reported | [Decided] | Blinding and verification before unsealing (§4.13) |

---

## 4.3 The system under study

**Figure 4.2 — Components of the hybrid detector and where each is produced**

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

**Table 4.3 — Components**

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

**Table 4.4 — From raw columns to model inputs (SC1–SC4)**

| Step | What is done | Why |
|---|---|---|
| 1 | Start from the 78 feature columns of the CIC-IDS2017 files | — |
| 2 | Remove `Destination Port` | It names a service, and SC1, SC3 and SC6 are built by withholding a service. The detector would be told the answer |
| 3 | Remove one duplicated column and eight columns that never vary | They carry no information. **68 features remain** |
| 4 | Replace each value x by sign(x)·ln(1 + \|x\|) | Flow sizes and durations span many orders of magnitude |
| 5 | Subtract the training mean and divide by the training standard deviation | Puts features on one scale without looking at later data |
| 6 | Limit the result to the range −10 to 10 | Keeps one extreme flow from dominating an update |

The transform keeps the order of values. A rule learned on transformed values can therefore be written in the original units, which is how an analyst would read it.

### 4.3.2 Training the detector and choosing the threshold

The detector is trained once per seed, with AdamW, for at most 50 epochs. Training stops when the development loss has not fallen for five epochs, and the best checkpoint is kept [Protocol].

**One threshold for every arm.** The detector gives a score between 0 and 1, and the threshold τ turns it into a decision. τ is chosen to maximise the development MCC of the *neural-only* detector, and every arm then uses it. The reason is a trap that an earlier draft fell into. If the hybrids had their own threshold, they would decide differently from the neural-only arm even on rows that no rule covers. Part of the "effect of rules" would then be an effect of thresholds.

### 4.3.3 Distilling the initial rules

**Figure 4.3 — From detector to initial rule layer**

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

### 4.3.4 How a rule and the detector share a decision

Each rule carries a **confidence** c: the lower confidence bound of its precision when it was last checked. The rule's score is built from c so that it lies on the rule's own side of the threshold, and the final score is a weighted average of the rule's score and the detector's. At λ = 0.5 the two have equal weight.

**Table 4.5 — What the fusion does, for a threshold of 0.5 and λ = 0.5 (calculated, not data)**

| Rule | Confidence c | Rule's score | Detector's score | Fused score | Decision | Who decided it |
|---|---|---|---|---|---|---|
| attack | 0.85 | 0.85 | 0.80 | 0.825 | attack | Both agree |
| attack | 0.85 | 0.85 | 0.30 | 0.575 | attack | The rule overrules the detector |
| attack | 0.85 | 0.85 | 0.10 | 0.475 | benign | The detector overrules the rule |
| benign | 0.985 | 0.015 | 0.80 | 0.408 | benign | The rule overrules the detector |
| benign | 0.985 | 0.015 | 0.99 | 0.503 | attack | The detector overrules the rule |

Three consequences follow, and all of them matter for reading the results later:
- **When rule and detector agree, the rule changes nothing.** A rule that copies the detector perfectly gives an explanation, but it can neither help nor harm detection.
- **Benign rules hold strong authority.** They must be at least 98% precise to be admitted, so their score lies close to 0. In the example, the detector overrules one only when its own score is above 0.985. A benign rule that has gone stale can therefore hide attacks that the detector sees. This is one way in which stale rule authority can cost detection.
- **Refreshing confidence can do little for good benign rules.** While they pass, their confidence can move only between 0.98 and 1. A small effect of the refresh group G_cr is expected for this reason alone.

If rules of both classes cover a row, the rule layer abstains and the detector decides.

---

## 4.4 The two-phase design

The core methodological device is the separation of the **neural trajectory** (Phase A) from the **rule-layer arms** (Phase B).

**Figure 4.4 — Phase A and Phase B**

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

### 4.4.1 How the detector adapts

**The signal.** The monitor ADWIN (Bifet & Gavaldà, 2007) watches the detector's errors as their labels arrive. It compares older with newer errors and reports a change when the difference is too large to be chance. Only a *rise* in the error rate counts [Protocol].

**The update.** The detector continues training for 500 small steps. Half of each batch comes from the latest 10,000 labelled rows, and half from a fixed sample of the training data. The second half keeps the detector from forgetting what it knew.

**The pause.** After an update, the next must wait one label latency (and at least 1,000 rows). Until then no label exists for any prediction of the new detector, so nothing is known about it.

### 4.4.2 Why each detected change leads to two updates

Labels arrive 5,000 rows late. When a sudden change is detected, almost everything the system can learn from is therefore still from *before* the change. Table 4.6 works through one case. It assumes that the monitor reacts 600 labelled rows after the first label from the new traffic arrives. That is an assumption for the example, not a measurement.

**Table 4.6 — One sudden change at row 40,000, followed through (calculated from the design; the detection time is assumed)**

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

The follow-up gives M-drift two opportunities per detected change. That is a judgement: without the second opportunity, signal-timed maintenance would act once, on evidence from before the shift.

### 4.4.3 Seeds

**Seeds** [Protocol]:
- Disjoint seed blocks per scenario: SC1 1000–1119, SC2 2000–2119, SC3 3000–3119, SC4 4000–4119, SC5 5000–5119, SC6 6000–6119, SC7 7000–7119.
- A seed controls detector initialisation, dropout, minibatch order, surrogate fitting, attribution sampling, replay and anchor sampling, and the phase of the M-per clocks. The RNG seeds for replay and anchor sampling are derived as SHA-256 of `"v2:<scenario>:<seed>:<stream>"`, truncated to 64 bits.
- The data stream itself is fixed per scenario.

---

## 4.5 Arms

**Table 4.7 — Arms**

| Arm | Rule layer | Opportunities open at | Role | Status |
|---|---|---|---|---|
| **N** | none (λ = 1) | — | Neural-only reference | [Decided] |
| **F** | R₀, frozen | — | Frozen-rule comparator; the empty coalition | [Decided] |
| **M-drift** | R₀, all four groups | Neural updates: those triggered by the shared supervised error monitor, and their follow-ups | Primary maintained arm; the full coalition | [Decided] |
| **M-per** | R₀, all four groups | Equally spaced clocks, as many as the cap, with a random start per seed (Table 4.9) | Budget-matched schedule comparator | [Decided] arm; [Protocol] clocks |
| **M-lag** | R₀, all four groups | Each opened M-drift opportunity's clock + 10,000 rows; clocks past the end of the stream are dropped | Secondary: timing by the signal versus immediacy after a neural update | [Protocol] |
| **M-lf** | R₀, all four groups | Events of the label-free input-shift monitor (no neural update) | Secondary: trigger-signal contrast (D2) | [Decided] factor; [Protocol] monitor |
| **M-reb** | R₀, then replaced as a whole | As M-drift | Secondary: maintaining single rules against distilling a new layer each time | [Protocol] |
| **K-S** | R₀, groups S on | As M-drift | 14 non-empty proper subsets of {G_add, G_wd, G_re, G_cr} | [Decided] |

**Table 4.8 — What each comparison isolates, and what it cannot**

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

**Budget matching** [Protocol]:
- Every maintained arm has the same cap on opportunities, **4** per stream in the constructed scenarios and **12** in SC5, and uses the **same evidence rule** (§4.7).
- Realised counts are reported, not forced equal: opened, completed and censored transactions.
- A sensitivity analysis restricted to seeds in which M-drift and M-per completed the same number of transactions is reported descriptively.

**Table 4.9 — The clocks of the schedule, M-per (calculated from the design)**

| | SC1–SC4, SC6, SC7 | SC5 |
|---|---|---|
| Rows in the stream | 120,000 | 443,500 |
| Cap on opportunities | 4 | 12 |
| Distance between clocks | 20,000 rows | 31,678 rows (63 hours) |
| First clock, drawn per seed | row 20,000 to 39,999 | row 31,678 to 63,355 |
| Last clock, at the latest | row 99,999 | row 411,813 |

**Why the start is random.** A fixed schedule would always meet the drift at the same distance. In an earlier draft, one clock always fell 8,000 rows after the change, by accident of the numbers. A good result for the schedule could then have been luck. With a random start, the comparison averages over all the ways a schedule can meet a drift.

**Figure 4.5 — When each arm acts on one stream (schematic)**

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

**How good is the system compared with something established?** An **adaptive random forest** (Gomes et al., 2017) runs on the same streams, with the same features and the same late labels. It is a known method for changing streams, and several of the reviewed intrusion-detection studies use it (§2.5). Every setting is the default of the software library. It is a point of reference, not an arm: it has no rules and is another kind of model, so the comparison says nothing about rule maintenance. It runs on 10 seeds per scenario. If it detects better than the hybrid, this is stated among the main results. One weakness is known beforehand: in one study with late labels, such a forest did better without its drift detectors (Ceschin et al., 2024).

Both comparisons give estimates only. They add no hypothesis, and the wording for each possible result is fixed (protocol §8.7).

---

## 4.6 Operator groups and the rule lifecycle

### 4.6.1 Mapping of every transition to exactly one group

**Table 4.10 — Operator groups (complete mapping, [Decided] groups; [Protocol] mapping)**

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

### 4.6.2 A worked example of the attribution

The idea of sharing out recovery among operations is easier to see with numbers. The values in Table 4.11 are **invented**. They describe a case in which withdrawal and addition reinforce each other, and reactivation is useful only if withdrawal is on.

**Table 4.11 — Invented post-drift MCC of the 16 coalitions (illustration only, not results)**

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

**Table 4.12 — Three ways to credit the same operations (calculated from Table 4.11)**

| Group | Effect alone (added to F) | Effect of removing it from M-drift | Shapley value |
|---|---|---|---|
| Addition and refinement | 0.04 | 0.06 | 0.05 |
| Withdrawal | 0.06 | 0.10 | 0.08 |
| Reactivation | 0.00 | 0.02 | 0.01 |
| Confidence refresh | 0.01 | 0.01 | 0.01 |
| **Sum** | 0.11 | 0.19 | **0.15 = whole recovery** |

In this example the interactions are positive and pairwise. Effects measured alone then add up to too little, because they miss the interactions, and effects of removal add up to too much, because they count each interaction twice. (With negative interactions the errors reverse.) Of the three, only the Shapley values always add up to the recovery that was actually obtained (§3.5.8, Property 4). The example also shows the tilt discussed in §3.6: half of the value created by reactivation is credited to withdrawal, on which it depends. This is why a claim that withdrawal *dominates* needs more than the largest Shapley value (§4.12.1).

### 4.6.3 Rule lifecycle

**Figure 4.6 — Rule states and transitions, with the group that publishes each ([Protocol]; full specification in the study protocol, §5.6)**

```mermaid
stateDiagram-v2
    [*] --> Candidate: generated at an opportunity<br/>(from matured-label evidence)
    Candidate --> Rejected: fails acceptance gate
    Candidate --> Active: passes gate<br/>[G_add: new_addition / refined / merge]
    Active --> Active: confidence refresh [G_cr]
    Active --> Demoted: first failed validation [G_wd]
    Active --> Demoted: replaced, merged, or beaten by a rule of the other class [G_add]
    Demoted --> Retired: second consecutive failure [G_wd]
    Demoted --> Active: re-validates [G_re]
    Retired --> Active: re-validates [G_re]
    Rejected --> [*]
```

Only **Active** rules take part in fusion. Demotion removes a rule from fusion at once, handing its rows back to the neural detector. Demoted and retired rules are not forgotten: they are checked again at every later opportunity and can return.

### 4.6.4 What happens at the end of a validation

When the last validation label has arrived, every candidate and every existing rule is checked, and the changes are made in a fixed order [Protocol, protocol §5.6]. The order matters, because one change can make another unnecessary.

**Table 4.13 — The five steps of the lifecycle operator**

| Step | What happens | Group |
|---|---|---|
| 1. New rules | Each candidate that passed is compared with the existing rules. It is added, replaces a rule, or is dropped as a repeat | G_add |
| 2. Existing pairs | If at least 95% of a rule's rows are covered by another of the same class, and both passed, it is merged into it. If two rules of opposite classes overlap by at least half, and one passed and the other failed, the failed one is demoted | G_add |
| 3. Withdrawal | Active rules that failed are demoted. Rules that were already demoted are retired at their second failure in a row | G_wd |
| 4. Return | Rules that were already out and now pass become active again, unless an active rule already does their work | G_re |
| 5. Refresh | The confidence of the remaining active rules is updated | G_cr |

**When are two rules "the same"?** The rules come from different trees, so their conditions almost never match exactly, even when they mean the same thing. They are therefore compared by the traffic they cover. If two rules of one class share at least 95% of their rows, they are the same rule. From 50% to 95% they are related, and the better one is kept.

**Figure 4.7 — What happens to a candidate rule that passed the gate**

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

**Figure 4.8 — Order of events at an opportunity opened at clock t**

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

**If the detector changes during validation.** Earlier drafts cancelled the transaction. That rule was dropped after review, because it did not treat the arms alike. M-drift opens its opportunities at updates, while the clocks of M-per ignore them, so the schedule would have lost more transactions for a reason unrelated to timing. Now the transaction continues. The stored decisions of both detector versions are used, and a rule that fits only the old version loses fidelity and fails in the ordinary way.

**Table 4.14 — The acceptance gate ([Protocol])**

| Criterion | Threshold |
|---|---|
| Covered rows | ≥ 25 |
| Precision, one-sided Wilson 95% lower bound | ≥ 0.80 for an attack rule; ≥ 0.98 for a benign rule |
| Fidelity to the detector's stored decisions on the validation rows, one-sided Wilson 95% lower bound | ≥ 0.90 |
| Rule length | ≤ 4 conditions |

**Why benign rules face a higher bar.** At 10% attacks, a benign rule that covers all traffic is already 90% precise. A bar of 0.80 would accept it, and could never show it to be stale.

**What the gate implies for small rules.** With a perfect record, an attack rule needs 25 covered rows, which is what the fidelity bound requires (Table 2.35), and a benign rule needs 133. An earlier draft added point estimates, a support minimum and a bootstrap criterion. They were dropped, because the first two never decided anything and the third tested the same uncertainty twice.

**Passing, failing, and neither.** A rule that does not pass has not necessarily failed. The gate asks whether the evidence shows the rule to be *good*. Withdrawal asks whether it shows the rule to be *bad*. Between the two lies a zone in which the evidence is too thin to say, and there the rule is left as it is.

**Table 4.15 — Three possible verdicts on an existing rule (calculated with one-sided 95% Wilson bounds; fidelity assumed to be in order)**

| Rule | Covered rows | Correct | Precision | Lower bound | Upper bound | Bar | Verdict |
|---|---|---|---|---|---|---|---|
| attack | 25 | 25 | 1.000 | 0.902 | 1.000 | 0.80 | Passed |
| attack | 100 | 90 | 0.900 | 0.840 | 0.939 | 0.80 | Passed |
| attack | 100 | 82 | 0.820 | 0.749 | 0.875 | 0.80 | Undecided: stays as it is |
| attack | 100 | 70 | 0.700 | 0.620 | 0.769 | 0.80 | Failed: demoted |
| benign | 132 | 132 | 1.000 | 0.980 (just below) | 1.000 | 0.98 | Undecided |
| benign | 133 | 133 | 1.000 | 0.980 (just above) | 1.000 | 0.98 | Passed |
| benign | 9,000 | 8,850 | 0.983 | 0.981 | 0.985 | 0.98 | Passed |
| benign | 9,000 | 8,770 | 0.974 | 0.972 | 0.977 | 0.98 | Failed: demoted |

An earlier draft counted thin evidence as failure. A sound rule could then be withdrawn only because 10,000 stream rows gave it less evidence than the 20,000 development rows that had admitted it, and this would have looked like staleness.

The P2 (label-induced) rules have no fidelity criterion. The accept-all level of the validation-gate factor publishes every candidate without the gate.

---

## 4.8 Drift signals

**Table 4.16 — The two drift signals**

| Signal | Input | Method | Triggers neural update? | Used by | Status |
|---|---|---|---|---|---|
| Supervised neural-error monitor | Neural-only delayed hard error (matured labels) | ADWIN (Bifet & Gavaldà, 2007), δ = 0.002, checked every 32 rows; rises only; one follow-up update | **Yes** | Phase A; M-drift; M-lag (derived); knockouts | [Decided] type (gap §4 clarification 1); [Protocol] settings |
| Label-free input-shift monitor | Squared Mahalanobis distance of preprocessed features (training mean; Ledoit–Wolf shrinkage covariance), mapped through its empirical CDF on the development partition | ADWIN, δ = 0.002, every 32 rows; change in either direction; reset after each detection; one follow-up opportunity, as for the supervised monitor | No | M-lf | [Protocol] |

**Hold rule** [Protocol]. In every triggered arm, a signal that arrives while a transaction is pending, or before 10,000 labels have matured, is held, and opens an opportunity as soon as that is possible. At most one signal is held, and a later one replaces it, so several signals during one transaction lead to one opportunity.

**Threats from the literature** (Chapter 2, §2.9):
- A label-free gate can miss a change in $`P(y \mid X)`$ altogether: in one study it left all four label-free proxies unchanged (Solozobov, 2026; read at abstract level). It can also fire on shifts that do no harm, because it does not see errors.
- Features with the largest covariate shift may be anti-correlated with those whose class relationship changes (Pacheco & Pedroso, 2026), so a $`P(X)`$ gate can miss the drift that matters.

M-lf is therefore secondary and descriptive.

---

## 4.9 Scenarios

**Table 4.17 — Scenarios ([Decided] mechanisms; [Protocol] roles and attack-family choices)**

| ID | Mechanism label (Amendment 2) | Dataset | Role |
|---|---|---|---|
| SC1 | Sudden covariate shift of the benign source | CIC-IDS2017 (constructed stream) | Hypothesis-generating; pooled only in sensitivity analyses |
| SC2 | Class-conditional shift of one attack family (DoS GoldenEye, from fully answered to not fully answered) | CIC-IDS2017 | Confirmatory |
| SC3 | Gradual covariate shift of the benign source; post region from the start of the ramp | CIC-IDS2017 | Confirmatory |
| SC4 | Introduction of an unseen attack family (FTP-Patator) | CIC-IDS2017 | Confirmatory |
| SC5 | Natural drift (mechanism not asserted) | APPRAISE, in natural time order | Confirmatory; the only natural stream |
| SC6 | As SC3 | CSE-CIC-IDS2018, corrected (constructed stream) | Confirmatory; repeats SC3 on a second dataset |
| SC7 | As SC4, with SSH-BruteForce as the unseen family | CSE-CIC-IDS2018, corrected (constructed stream) | Confirmatory; repeats SC4 on a second dataset |

### 4.9.1 Building SC1–SC4

The first four scenarios are **constructed** [Protocol, protocol §11.1–11.2]. Their rows are real CIC-IDS2017 flows, but the order of the rows is built. This makes the designed change the only systematic one, which is what a controlled experiment needs. The price is realism: bursts of traffic and slow natural changes are absent. SC5 supplies those.

**Table 4.18 — Partitions of each constructed scenario**

| Partition | Rows | Attacks (10%) | Used for |
|---|---|---|---|
| Training | 60,000 | 6,000 | Preprocessing, detector, distilling rules |
| Development | 20,000 | 2,000 | Early stopping, threshold, admitting the initial rules |
| Stream, before the change | 40,000 | 4,000 | Pre region |
| Stream, after the change | 80,000 | 8,000 | Post region |

**Table 4.19 — The designed changes**

| ID | Benign traffic from | Attacks before the change | What changes at row 40,000 |
|---|---|---|---|
| SC1 | Monday | DoS Hulk and DDoS, half each | HTTPS, absent until then, becomes 25% of benign traffic at once |
| SC2 | Wednesday | DoS Hulk 37.5%, DDoS 37.5%, GoldenEye flows that the server answered *in full* 25% | The GoldenEye flows become ones that the server did *not* answer in full |
| SC3 | Tuesday | DoS Hulk and DDoS, half each | As SC1, but HTTPS rises evenly to 25% over 30,000 rows |
| SC4 | Thursday morning and Friday morning | DoS Hulk and DDoS, half each | FTP-Patator, a password-guessing attack never seen before, becomes 25% of attacks |
| SC6 | Thursday 22 February 2018 | DoS Hulk and DDoS-LOIC-HTTP, half each | As SC3 |
| SC7 | Friday 23 February 2018 | DoS Hulk and DDoS-LOIC-HTTP, half each | SSH-BruteForce, also password guessing and never seen before, becomes 25% of attacks |

**How the rows are chosen.** Broken rows, repeated rows, and rows whose features appear under both labels are removed first. Attack rows in which the attacker sent no payload are dropped too: they are failed attempts or leftovers of the extraction tool, not attacks. The remaining rows are sorted by a hash of their content and taken from the top. This is as good as a random draw, but anyone can repeat it exactly. No row is used twice, in one scenario or across scenarios.

**Choices that the data forced**, all made from row counts and feature values, without training any detector:
- *HTTPS instead of another day.* The first idea was to change the day from which benign traffic comes. That hardly changes the traffic. The typical distance between feature distributions (the median Kolmogorov–Smirnov distance, where 0 means identical and 1 means no overlap) was only 0.03 to 0.07. Bringing in HTTPS at its natural share gives 0.12 to 0.14.
- *FTP-Patator instead of Bot.* After cleaning, the Bot family has 1,412 rows, and 2,000 are needed.
- *GoldenEye by the server's answer.* The first version split this family into short and long flows. A quarter of its flows (2,572 of 10,286) have no attacker payload. Without them, the short and long halves hardly differ: the median distance falls from 0.40 to 0.09. Most of that change was therefore an artefact of bad flows. The new split follows two natural groups: 5,129 flows in which the server returned the full page, and 2,585 in which it returned less. Their median distance is 0.41. It is still a constructed shift, but it resembles an attack that starts to overload its target.
- *Two mornings for SC4.* Thursday afternoon holds a port scan that the dataset labels benign. Thursday morning alone has too few rows (140,865 of the 180,000 needed), so Friday morning's 157,378 are added. No other scenario uses them.
- *DoS Hulk stays.* The tool was set up wrongly by the makers of the dataset. Only Hulk and DDoS have enough rows to be the main attacks, so it cannot be replaced. "DoS Hulk" here means the recorded flood of web requests, not a working Hulk attack.

**What these scenarios cannot show.** None of them returns to an earlier state. A small effect of reactivation therefore says nothing about recurring drift. In SC1 and SC3 the new traffic is benign, so it can make attack rules wrong but cannot make a benign rule less precise.

**Known errors.** CIC-IDS2017 (Sharafaldin, Lashkari & Ghorbani, 2018) has documented labelling and feature-extraction errors (Engelen, Rimmer & Joosen, 2021; Liu et al., 2022; Lanvin et al., 2023). The choices above remove the ones that matter most here. To test what is left, SC1–SC4 are built again from the corrected dataset of Liu et al. (2022) and run with arms N, F, M-drift and M-per on the first 10 seeds of each block. The files were obtained on 23 December 2026, and a count of their rows shows that all four scenarios can be built (§2.12.3). This is a planned sensitivity analysis: it gives estimates only, is never pooled, and never replaces a primary result [Protocol §11.2].

### 4.9.2 Choosing the independent dataset

The first four scenarios share one network, one week and one flow extractor. Without a second dataset, every finding could be a property of CIC-IDS2017. The choice of that dataset is also a point at which a study can quietly be steered, so it followed a fixed order [Protocol, protocol §11.3–11.4]:
1. The criteria were written and committed to the public repository.
2. Candidates were then assessed from published descriptions, licences and error audits, and for the leading one from the file itself.
3. No detector was trained and no arm was scored.
4. Rejections were kept, with their reasons ([`docs/design-review.md`](../docs/design-review.md)).

**Table 4.20 — What the independent dataset had to offer**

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

**Table 4.21 — The main candidates**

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

**The condition, now met.** The file shows a simple pattern: every attack flow comes from one of five source addresses, and those five addresses have no benign flow at all. The labels therefore mean "sent by an attack machine". Because this was inferred from the data, the protocol required a person to compare it with the paper before any run on SC5. The author did so on 23 December 2026. Section 3.1 of the paper describes separate attacking machines and manual labelling, and nothing in it contradicts the rule. One limit remains: the paper does not explain how the manual labelling was done, so individual labels cannot be checked.

### 4.9.3 Specification of SC5

APPRAISE holds 15.1 million flow records, from 18 January to 12 April 2023, from the network of a commercial complex. Its benign traffic is real. Its attacks were staged by the dataset's makers.

**Two properties of the raw file would have spoiled the experiment.** Both were found by counting:
- *Records exported twice.* On about a dozen days, most records appear twice. This would look like a sudden doubling of traffic, a drift that never happened. Exact repeats are removed.
- *Weekly scans of enormous size.* On most Saturdays, about 250,000 scan flows arrive within a few hours, against a normal day of about 140,000 flows in all. In a stream measured in rows, these few hours would fill a large part of the study.

The second is solved by **taking 500 flows from every clock hour**, chosen by a hash of their content. Rows then measure time: 500 rows are one recorded hour. The mix of traffic within each hour stays as it was.

**Table 4.22 — SC5 in numbers (counted from the file)**

| Partition | Dates (2023, UTC) | Rows | Attacks |
|---|---|---|---|
| Training | 4–10 February | 75,500 | 4,239 (5.6%) |
| Development | 17–21 February | 56,500 | 5,137 (9.1%) |
| Stream, pre region | 22 February to 1 March, 12:00 | 90,000 | Reconnaissance only |
| Stream, post region | 1 March, 12:00, to 3 April | 353,500 | Reconnaissance, then also DDoS and password guessing |

**Figure 4.9 — SC5 over time**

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

**Sixteen features** are used: packet and byte counts in both directions, duration, mean packet sizes, five TCP flags and four protocol indicators. Addresses are left out, because the attack machines could be recognised by them. Ports, application names and running counters are left out for similar reasons.

**Table 4.23 — What rows mean in time in SC5**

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

**Figure 4.10 — Scenario mechanisms as changes to the stream (schematic)**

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

SC5 turned out to be calm, so a further dataset was looked for before any code was written [Protocol, protocol §11.6]. The rule came first. A second natural stream had to show a clear change that lasts for 45,000 rows, had to have at least 2,000 attacks after the change, and must not be solvable with one feature. LUFlow and the corrected CSE-CIC-IDS2018 were then measured in full, and **neither passed**:
- *LUFlow* changes clearly for only 30,000 rows, around the turn of the year 2020–2021, and then returns to normal.
- *CSE-CIC-IDS2018* does change lastingly in its last recorded days. But the fixed sample holds only 1,427 attacks after the change, and one feature alone separates attacks from benign traffic (AUROC 0.9901; the limit was 0.99).

This is a finding about public data as much as about this study: a natural stream with clear labels and a large, lasting change was not found.

**What was done instead.** SC3 and SC4 were repeated on CSE-CIC-IDS2018, as SC6 and SC7. In a constructed stream, the size of the change and the share of attacks are set by design, so the two failed conditions do not matter. The recipe is that of §4.9.1, and a pass mark was again fixed first. Both scenarios met it. The idea came after the two failures, and this is stated so that readers can judge it.

**What SC6 and SC7 add.** They show whether a result depends on CIC-IDS2017. Their attack rows also hold none of the oversized packets that mark most flooding attacks in CIC-IDS2017 (§2.12.3).

**What they do not add:**
- They are not natural drift, and the dataset has the same makers as CIC-IDS2017.
- Their attacks are easy to recognise. A few values of one feature cover practically every attack row and almost no benign row. In CIC-IDS2017 the same check gives 91% to 100%. The pass mark did not look for this. Detection close to perfect before the change is likely in all constructed scenarios. The question of the study is what happens when something new arrives.

---

## 4.10 Factor modules (D2)

Each factor is varied one at a time from the primary configuration, on all seven scenarios, with the first 10 seeds of each block, except the trigger-signal and authority-weight factors, which use all seeds. Interactions are not estimated. The factor modules are **estimation-only**: effect sizes with 95% intervals, and no confirmatory tests.

**Table 4.24 — Factor modules ([Decided] factors; [Protocol] levels and arms)**

| Factor | Levels (primary first) | What changes | Arms |
|---|---|---|---|
| Trigger signal | supervised error; label-free input shift; schedule | Phase B only | M-drift, M-lf, M-per (core arms, all seeds) |
| Rule provenance | P1 distilled; P2 label-induced | Phase B only | F′, M-drift′, M-per′ (P2); F°, M-drift°, M-per° (P1 without any fidelity criterion). The contrast is P2 against P1°, so origin is not confounded with the gate |
| Authority weight | λ = 0.5; 0.7; 0.9 | Re-scoring; same threshold | F, M-drift, M-per (all seeds) |
| Validation gate | on; accept-all | Phase B only | M-drift^acc, M-per^acc |
| Label latency | 5,000; 0; 10,000 rows | A new Phase A per level | N, F, M-drift, M-per |
| Evidence horizon [Protocol factor, not in D2] | 10,000; 5,000; 15,000-row windows | Phase B only | M-drift, M-per |
| Detector capacity | B1 MLP; B2 FT-Transformer | A new Phase A; R₀ re-distilled from B2 | N, F, M-drift, M-per |

---

## 4.11 Outcomes

**Table 4.25 — Outcomes, per scenario, seed and arm ([Decided] set, D6; [Protocol] definitions)**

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

**Figure 4.11 — The four staleness states as a quadrant (schematic; thresholds are those of the protocol)**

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

**Table 4.26 — Confirmatory hypotheses ([Decided] quantities per research question; [Protocol] contrast Δ₂, families, tests and margins)**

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

### 4.12.2 Tests and multiplicity

**Table 4.27 — Statistical procedures ([Protocol])**

| Element | Procedure |
|---|---|
| Unit | The seed; windows, rules, transactions and bootstrap draws are never replicates |
| Primary test | Paired t-test on seed-level differences, with t-intervals |
| Equivalence | Two one-sided tests (Schuirmann, 1987), at the Holm-adjusted level α′, reported with the matching 1 − 2α′ interval |
| Robustness | Sign-flip randomisation test (100,000 flips, fixed RNG seed); 20%-trimmed mean |
| Multiplicity | Holm (1979) at familywise α = 0.05, separately within Family A and within Family B, per scenario. The familywise error across both families is at most 0.10 for the seven tests, and at most 0.135 if the direction labels of H3 and H3m are counted. This is stated wherever results are reported. No gatekeeping |
| Reporting | Effect sizes and intervals for every estimand, always |

**Figure 4.12 — Classifying an equivalence result (H3, H3m), in order of precedence**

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

**Table 4.28 — Why these statistical tools**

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
| Preregistration and a claim map | Explanations fitted after the fact pass for predictions | Nosek et al. (2018) |

### 4.12.3 When the experiment cannot answer

A test always gives a number, even when the thing it should test never happened. The design therefore fixes in advance when a hypothesis is **not evaluable** [Protocol, protocol §8.2].

**Table 4.29 — Results that are not answers**

| Situation | Rule | What is reported |
|---|---|---|
| The frozen rules decide almost nothing: under 1% of the rows before the change, in more than half of the seeds | H1 and H5 are not evaluable | "No effective initial rule layer" |
| M-drift completes no transaction opened after the change, in more than half of the seeds | HR, H2, H2m, H3 and H3m are not evaluable | "The drift signal did not lead to maintenance". This is a finding about the signal |
| Every seed gives exactly the same difference | Decided by the constant itself; not pooled | Labelled "degenerate" |
| At least one seed is an extreme outlier beyond twice the margin, or a trimmed test disagrees | An equivalence result is qualified | "Equivalent on average, but seed-dependent" |

The last rule answers a known weakness. If the drift monitor fires in only a few seeds, those seeds carry the whole difference, and the usual test can wrongly declare the arms equivalent. In a simulation with invented numbers, this happened in 16% of cases when 5% of seeds carried the difference, against the intended 1%. The label is only a partial cure, and the thesis should not pretend otherwise. An earlier version of it failed when it was tested: it missed every false equivalence of this kind and marked nearly all sound ones. The present version catches about a fifth of them when 5% of seeds carry the difference, 83–84% at 10%, and all at 20%. Most of the misses cannot be avoided. If none of the unusual seeds happened to be run, nothing in the data can reveal them. Every equivalence is therefore reported with the share of unusual seeds that the experiment could have missed: up to 7.2% with 40 seeds, and 2.5% with 120.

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
- the sensitivity analysis on the corrected dataset (§4.9.1);
- M-per − F, and the pre-to-post change of M-drift − F;
- the main arms with a threshold re-selected for each λ.

### 4.12.5 Programme-level synthesis (D4)

**Table 4.30 — Synthesis across scenarios ([Protocol])**

| Element | Specification |
|---|---|
| Model | Random-effects meta-analysis per confirmatory estimand; REML for τ²; Hartung–Knapp–Sidik–Jonkman interval with q replaced by max(1, q), on t with k − 1 df (Hartung & Knapp, 2001; Sidik & Jonkman, 2002) |
| Heterogeneity | τ² and I² always reported; a prediction interval only if k ≥ 4 |
| Primary pool | SC2–SC7; at least three evaluable scenarios are required. The pool of the first frozen design, SC2–SC5, is always shown beside it |
| Sensitivity pools | Adding SC1; leaving each scenario out in turn |
| Consistent-direction claim (H1, HR, H2, H5, H2m) | HKSJ 95% CI excludes 0, **and** the same sign in every pooled scenario (all but one if k ≥ 4), **and** no scenario's 95% CI entirely of the opposite sign, **and**, for a wider claim, own tests that reject in the same direction: SC6 and SC7 for constructed streams beyond CIC-IDS2017, SC5 for natural traffic |
| Equivalence claim (H3, H3m) | HKSJ 90% CI within the margin, **and** every scenario's estimate within the margin and its 90% CI within twice the margin, **and** no scenario classified superior or inferior, **and**, for a wider claim, SC6 and SC7 (constructed streams) or SC5 (natural traffic) themselves equivalent. A scenario in which maintenance gained nothing measurable cannot support a wider claim: there, equivalence is trivial |
| Multiplicity | Synthesis intervals are not adjusted across estimands, and this is stated with every result |
| Interpretation | A summary across *these streams*, not a population of environments. SC6 and SC7 repeat two designs on data by the same makers; only SC5 bears on natural traffic elsewhere |

### 4.12.6 How many seeds: blinded sample-size re-estimation

**Figure 4.13 — Blinded sample-size re-estimation ([Protocol]; Kieser & Friede, 2003)**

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

**What the seed range can resolve.** Whether the equivalence test can succeed depends on how much the difference between M-drift and M-per varies from seed to seed. That variation is unknown. Table 4.31 therefore turns the question round and states the largest seed-to-seed standard deviation at which each seed count would still give a power of 0.80.

**Table 4.31 — Largest seed-to-seed SD of the difference at which equivalence can be shown with power 0.80 (calculated for a true difference of 0; not based on any data)**

| Seeds | H3, margin 0.03 MCC, α = 0.01 | H3, margin 0.03 MCC, α = 0.05 | H3m, margin 0.05 MCSC, α = 0.025 |
|---|---|---|---|
| 10 | 0.022 | 0.030 | 0.043 |
| 20 | 0.035 | 0.044 | 0.065 |
| 40 | 0.051 | 0.064 | 0.095 |
| 80 | 0.073 | 0.091 | 0.136 |
| 120 | 0.090 | 0.112 | 0.168 |

(α = 0.01 is the strictest Holm level among five hypotheses in Family A, and α = 0.025 the strictest among two in Family B.) If the difference between the two arms varies by more than about nine points of MCC between seeds, even the maximum of 120 seeds would leave H3 underpowered. The design would then say so before unblinding, as Figure 4.13 requires.

**The size of the study.** The design also implies an amount of computation, which Stage 4 must plan for. Table 4.32 counts it.

**Table 4.32 — Runs implied by the design (calculated from Table 4.7, Table 4.24 and §4.9.1; seven scenarios unless stated)**

| Component | Per seed and scenario | At 40 seeds | At 120 seeds |
|---|---|---|---|
| Neural trajectories (Phase A), core | 1 | 280 | 840 |
| Core arms scored (N, F, M-drift, M-per, M-lag, M-lf, M-reb and 14 knockouts) | 21 | 5,880 | 17,640 |
| Re-scorings for λ = 0.7 and 0.9 (F, M-drift, M-per) | 6 | 1,680 | 5,040 |
| Factor modules: extra neural trajectories, 10 seeds (two latency levels, one capacity level) | 3 | 210 | 210 |
| Factor modules: extra arms scored, 10 seeds (provenance 6, gate 2, latency 8, horizon 4, capacity 4) | 24 | 1,680 | 1,680 |
| Corrected dataset (§4.9.1), SC1–SC4 only, 10 seeds: neural trajectories | 1 | 40 | 40 |
| Corrected dataset, SC1–SC4 only, 10 seeds: arms scored (N, F, M-drift, M-per) | 4 | 160 | 160 |
| Adaptive random forest, 10 seeds | 1 | 70 | 70 |
| Early check (§4.13.1), 2 streams, 40 seeds: neural trajectories | 1 | 80 | 80 |
| Early check, arms scored (N, F) | 2 | 160 | 160 |

Training and updating neural detectors is expected to be the main cost, and it grows with the number of *trajectories*, not with the number of arms. Sharing one trajectory among 21 arms therefore makes the comparison fair and should also help to make 14 knockout arms affordable. Generating rules and computing attributions add costs that grow with the number of arms. Nothing has been timed; Stage 4 must measure it.

### 4.12.7 Missing and failed runs

- Every run is retained; a failed seed is never replaced.
- A seed is excluded from the confirmatory contrasts if one of the arms they need has failed: N, F, M-drift, M-per or a knockout. Every exclusion is reported.
- If more than 10% of a scenario's seeds are excluded, its confirmatory tests are void, and it is reported descriptively only.

---

### 4.12.8 Outcome-to-claim map

The map fixes, before any outcome exists, what may be said for each pattern of results [Protocol §8.7]. Table 4.33 gives the core patterns and Table 4.34 the wording added for single questions.

**Table 4.33 — Core patterns of the outcome-to-claim map**

| Pattern | Result | Headline |
|---|---|---|
| **A** | H1 positive; HR positive; H5 not negative | A rule layer sharing authority with an adaptive detector goes stale at a measurable cost. Maintaining the rules improves detection over frozen rules after the shift, and keeps a rule-based account for a stated share of decisions. If H5 is positive: the hybrid also detects better than the detector alone. If H5 is not shown: no detection loss against the detector alone was shown, with the interval in the same sentence |
| **B** (cautionary) | H1 positive; HR positive; H5 negative | Stale rule authority costs detection. Maintenance reduces the cost of rule authority but does not remove it, and RQ4 quantifies the trade it buys |
| **C** | H1 not positive | Under these drifts, rule-layer staleness did not measurably cost detection beyond the cost of fusion itself. One more sentence says whether maintenance improved on frozen rules, made no measurable difference, or did harm |
| **D** | H1 positive; HR not shown | Stale rule authority costs detection, and this maintenance did not measurably improve on frozen rules |
| **E** | H1 positive; HR negative | Stale rule authority costs detection, and maintaining the rules made detection worse |

**Table 4.34 — Wording added for RQ2 and RQ3 in the map**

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

**How the map is read.** Each scenario is classified on its own first. A general headline then depends on the synthesis rules of §4.12.5, not on counting letters. H1 and HR must both meet them. If either does not, the result is "heterogeneous or inconclusive", which is never read as evidence of no effect. Pattern D, and pattern C with H1 not shown, can therefore describe a single scenario but never the whole study.

Three qualifiers apply to every headline:
- If H1 or HR misses its synthesis rule, there is no general headline; the disagreement is the result.
- The headline names its data. "On constructed CIC-IDS2017 streams" is used only if SC2–SC5 meet the rule without SC6 and SC7. Wider wording needs the own tests of SC6 and SC7 (for CSE-CIC-IDS2018) or of SC5 (for natural traffic), for every claim in the sentence.
- Every headline carries the scope of Amendment 2.

---

## 4.13 Information timing, blinding and integrity

**Table 4.35 — Safeguards ([Decided] D5, D7; [Protocol] procedures)**

| Safeguard | Rule |
|---|---|
| No look-ahead | No detector, scheduler, updater, operator or threshold uses the boundary, future labels or future rows |
| Training-only fitting | Preprocessing, detector training, R₀ and thresholds use training and development data only |
| Phase isolation | Phase A is fixed before Phase B; Phase B is read-only |
| Blinding | No outcome is computed or viewed until the design and the analysis code are frozen. Outcomes stay sealed until verification passes. The exceptions are the automated n_final, the automated verdict of the early check (§4.13.1) and, only if that verdict is "no-go", the values of the check |
| Analysis code tested first | On synthetic streams, including a null construction (all arms copies of one arm) and a planted-effect construction |
| Reporting | Figures and reports generated only from recorded evidence; null, inferior and heterogeneous results reported with equal prominence |

### 4.13.1 An early check before the experiments

The attacks in the constructed streams are easy to recognise (§4.9.5). It is possible that the detector and the frozen rules both stay close to perfect after the change. The full study would then have nothing to explain, and this would be known only after thousands of runs. An early check guards against that [Protocol, protocol §10.1].

**What is run.** Two small streams are built from CIC-IDS2017 rows that no scenario uses. In one, HTTPS appears (as in SC1); in the other, password guessing on FTP (as in SC4). Only the detector and the frozen rules are run, with 40 seeds each. No maintained arm is run.

**The rule.** The check says *no-go* only if both streams show that stale rules change detection by less than 0.03 MCC, in either direction, or that the rules hardly decide anything. Otherwise it says *go*. A large effect against the expectation is also a go, so the check cannot favour the hoped-for result.

**What is seen.** After a *go*, only that word is given out; the values stay sealed with all other outcomes. After a *no-go*, the values are opened, and the author decides whether to run the study and expect a null result, or to amend it. An amendment made then may change only the scenarios, and every scenario it touches counts as exploratory.

**What it cannot do.** A *go* does not promise an effect. If there is none, the check notices in about 98% of cases when seeds vary little (an SD of 0.04), but in only about 55% when they vary more (0.06). These figures come from a simulation without real data.

---

## 4.14 What is decided and what is still open

Writing this thesis alongside the work, and a critical reading by AI reviewers, produced a list of 31 open points in the draft design. Draft v0.8 of the protocol settled 25 of them on 22 December 2026, and five more that came up on the way. Draft v0.9, of the same day, selected the independent dataset and corrected the errors found by three further AI reviews. After a fourth, version 1.0 was frozen. Version 1.1 amends it (§4.14.2). Table 4.36 shows the state of each point. The decisions were taken by the AI assistant on the author's instruction, and nobody independent has checked them.

**Table 4.36 — The design points, and how each was settled ([Protocol], version 1.3)**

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

**Figure 4.14 — What is done, and what can still change the design**

```mermaid
flowchart TB
    P["Protocol 1.3 with SC1–SC7<br/>(steps 2.1–2.3a)"] --> F["Design frozen, hash recorded<br/>(step 2.5)"]
    F --> I["Stage 3 may start"]
    I --> E["Stage 5: experiments"]
    R["Any later change"] -. "only by<br/>recorded amendment" .-> F
    L["Labelling section of the<br/>APPRAISE paper read"] -- "done,<br/>23 December 2026" --> E
```

**What the freeze is worth.** It proves that the rules were written before any outcome existed. It does not prove that they are good rules. No independent person has checked them, and the design was written by an AI assistant.

### 4.14.1 What the reviews by AI agents changed

AI agents have attacked the design in several rounds. They are not independent reviews. They are reported because the errors they found show where a design of this kind can fail without anyone noticing.

**Table 4.37 — Flaws found in drafts v0.8 and v0.9 that could have spoiled the study**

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

The design was frozen on 22 December 2026 as version 1.0 and amended the same day. The literature check had opened published error studies of CIC-IDS2017, and three of its errors reached into SC1–SC4. No detector had been trained, so no outcome could have influenced the changes. They are: the payload rule; a new definition of SC2's change; a new benign source for SC4; and a planned analysis on the corrected dataset (all in §4.9.1). The arms, estimands, hypotheses, tests, margins and seeds did not change.

A second amendment (version 1.2, 24 December 2026) added SC6 and SC7 and widened the synthesis and the claim rules to them (§4.9.5). It also states that SC5 hardly changes. Again no detector had been trained. SC1–SC5, the arms, hypotheses, tests and margins stayed as they were.

A third amendment (version 1.3, the same day) added the two comparisons of §4.5.1 and the early check of §4.13.1. An AI agent then attacked the second and third amendments. Two of its findings show what could have gone wrong. With the 10 seeds first planned, the early check would hardly ever have said *no-go*, whatever the truth; it now has 40. And a calm stream such as SC5 could have "confirmed" that trigger and schedule are equal, simply because maintenance did nothing there; such a result is now called trivial and supports no wider claim.

**The lesson of SC2.** Version 1.0 chose its shift by a large distance between two sets of flows, without asking what caused it. The cause was mostly broken flows. Had the study run that way, SC2 would have measured how rules cope with extraction errors.

---

## 4.15 Traceability: from research question to claim

**Table 4.38 — Traceability matrix**

| RQ | Arms needed | Estimand | Test | Possible headlines |
|---|---|---|---|---|
| RQ1 | N, F | Δ₁ (DiD); V_r(w), F_r(w), states | H1 (Holm, Family A) | Staleness costs / does not measurably cost beyond fusion |
| RQ2 | F, M-drift, 14 K-S | Shapley φ_g (MCC, MCSC) | H2, H2m (Holm) + conjunctive rule | Withdrawal dominance / not robust / estimated only |
| RQ3 | M-drift, M-per (+ M-lag, M-lf) | Δ₃ (MCC, MCSC) | H3, H3m (TOST) | Equivalent / superior / inferior / inconclusive |
| RQ4 | All maintained arms, F | Areas between MCC and coverage trajectories | Estimation | Trajectories with joint uncertainty |
| RQ5 | M-drift, N + factor arms | Δ₅; moderators | H5 (Holm) + estimation | Helped / no detectable difference / harmed, with moderators |

**Figure 4.15 — From raw traffic to a headline: the full chain, and who may see what**

```mermaid
flowchart TB
    A["Dataset"] --> B["Scenario stream,<br/>delayed labels"]
    B --> C["Phase A"]
    C --> D["Phase B, all arms"]
    D --> E["Sealed outcomes"]
    E --> F["Verification:<br/>integrity, isolation, completeness"]
    F --> G["Unsealing"]
    G --> H["Pre-registered analysis"]
    H --> I["Outcome-to-claim map"]
    I --> J["Headline and qualifiers"]
    E -. "only n_final leaves the seal" .-> K["Seed count"]
    K -.-> C
```

---

## 4.16 Initial threats to validity

**Table 4.39 — Threats identified before any data are seen (to be revisited in Chapter 7)**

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
| External | CIC-IDS2017 label and feature errors | Payload rule and choice of half-days (§4.9.1); planned sensitivity analysis on the corrected dataset |
| External | SC5's attacks were staged, from five machines | Addresses are not used as features; stated with every SC5 result |
| Construct | SC5's labelling rule was inferred from the data, and the paper gives no labelling procedure | The author compared the rule with the paper: no contradiction (23 December 2026) |
| Statistical conclusion | A test returns a number although no maintenance took place | "Not evaluable" fixed in advance (§4.12.3) |
| External | One rule class and one fusion rule | Scope limits (Amendment 2, S4) |
| Internal | Neural-only and hybrid arms could decide differently on uncovered rows | One threshold for every arm |
| Internal | A schedule may happen to line up with the drift | Random phase per seed |
| Construct | A small rule may lose "valid" status for lack of rows | Indeterminate and NA states kept separate and reported |
| External | Complete labels are more favourable than practice | Stated with every result (Amendment 2, S2) |
| Interpretive | Definitional truths reported as findings | §3.5.8 lists them in advance |
| Interpretive | Framing chosen after results | Pre-registered outcome-to-claim map |

---

## 4.17 Data, ethics and reproducibility

**Table 4.40 — Data, ethics and reproducibility commitments**

| Topic | Commitment |
|---|---|
| Data | Existing research datasets only; no traffic is captured for this study. The independent dataset, APPRAISE, is published under CC BY 4.0. CSE-CIC-IDS2018 may be used and passed on with citation; its corrected version states no terms of its own |
| Personal data | No attempt is made to identify people or organisations from addresses in the datasets |
| Dual use | The study concerns defence. It publishes no attack tool and no method for evading a detector |
| Reproducibility | The design, code, seeds and the record of every run, including failures, are kept. Datasets are not redistributed; instructions for obtaining and preparing them are given |
| Preregistration | The design was frozen with a recorded hash on 22 December 2026, before any detector was trained |
| Use of AI | The literature search, drafting and review so far were carried out with an AI assistant under the author's direction; this is stated wherever it bears on the evidence (§2.1.16) |
| Independence | No independent person has reviewed the design, and none will: the author decided to do without such a review. This is a limitation of the study |

---

## 4.18 Chapter summary

The solution to a lack of controlled evidence is a controlled study. One adaptive detector history per seed is shared by every arm, so that rule-maintenance policies can be compared with everything else held still. Four switchable groups of operations make recovery attributable, a common budget and evidence rule make trigger and schedule comparable, and an analysis plan written beforehand decides what each pattern of results will be allowed to mean. The arms, factors, estimands and integrity requirements are decided. The evidence rule, the operator mapping, the tests, the margins, the seed rule and all seven scenarios are specified in version 1.3 of the protocol, which is frozen. How the independent dataset was labelled has been checked against its paper. No independent person has reviewed the design, and none will; this is stated as a limitation. Nothing has been implemented or run.
