# Chapter 4 — Proposed solution: a controlled study of rule-layer maintenance

> **Manuscript status.** Written at the close of Stage 1, 19 December 2026. Two kinds of content appear in this chapter, and each statement is marked by its source:
> - **[Decided]** — fixed in Stage 1 by the research gap's design requirements D1–D7, Amendment 1 or Amendment 2 ([`docs/research-gap.md`](../docs/research-gap.md)). These do not change without a recorded amendment.
> - **[Draft]** — taken from the study protocol, draft v0.7 ([`docs/study-protocol.md`](../docs/study-protocol.md)). It is not yet independently reviewed or frozen, and Stage 2 confirms or changes it. Items still to be specified are listed in §4.14.
>
> No component of the solution has been implemented or run.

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
   - with any subset of the four lifecycle operator groups disabled.
4. Every maintained arm uses one common evidence rule, so arms differ only in *when* maintenance runs and *which* transitions it may publish.
5. Outcomes are measured per window: detection, coverage, class-balanced correct symbolic coverage, per-rule validity and per-rule fidelity.
6. Outcomes are compared within seed and analysed under a pre-registered plan, with multiplicity control and a fixed mapping from result patterns to headline claims.

There are five scenarios: four controlled CIC-IDS2017 streams and one independent dataset with natural temporal order.

---

## 4.2 Design principles

**Table 4.1 — Design requirements and how the solution meets each**

| Requirement (research gap §5) | Status | How the solution meets it |
|---|---|---|
| **D1 Arms** on one shared adaptive neural trajectory per seed: N, F, M-drift, M-per and the 14 knockouts | [Decided] | Two-phase design (§4.4): Phase A computes the trajectory once; Phase B scores every arm read-only on it |
| **D2 Factors**, each with its own contrast: trigger signal, rule provenance, authority weight, label latency, validation gate, detector capacity | [Decided] list; [Draft] levels | Factor modules varied one at a time from the primary configuration (§4.10) |
| **D3 Scenarios**: at least three controlled drift types, plus an independent second flow dataset chosen against prior criteria | [Decided] | SC1–SC4 on CIC-IDS2017 and SC5 independent (§4.9) |
| **D4 Statistics**: seeds chosen by power (at least 10), a pre-registered synthesis, per-scenario reporting, effect sizes first | [Decided] | Blinded sample-size re-estimation from 40 seeds (§4.12.5); random-effects synthesis (§4.12.4) |
| **D5 Information timing**: only past information; boundary evaluator-only; preprocessing fitted on training data | [Decided] | Test-then-update; delayed labels; evaluator-only boundary (§4.13) |
| **D6 Outcomes** per window and seed: detection, staleness constructs, transparency constructs, trigger timing, lifecycle events, compute cost | [Decided] | Outcome set (§4.11) |
| **D7 Integrity**: every run retained, analysis frozen before outcomes, figures from recorded evidence, nulls reported | [Decided] | Blinding and verification before unsealing (§4.13) |

---

## 4.3 The system under study

**Figure 4.1 — Components of the hybrid detector and where each is produced**

```mermaid
flowchart TB
    subgraph Offline["Before the stream (training and development partitions only)"]
        P["Preprocessing<br/>fitted on training partition"] --> B1["Detector B1 (MLP)<br/>128 → 64 units, ReLU, dropout 0.10<br/>threshold maximises development MCC"]
        B1 --> SUR["Surrogate tree, depth 4,<br/>fitted to B1's decisions"]
        SUR --> EX["Rule extraction"]
        EX --> GATE0["Acceptance gate"]
        GATE0 --> R0["Initial rule layer R₀<br/>(provenance P1: distilled)"]
        B1 --> TH["Fusion threshold τ_λ<br/>selected on development data, per λ"]
    end
    subgraph Online["During the stream"]
        X["x_t"] --> NN["Neural detector θ_t<br/>(adapted at drift events)"]
        X --> RL["Rule layer R_t"]
        NN --> FU["Fusion on resolved-covered rows:<br/>λ·p_N + (1−λ)·p_R, λ = 0.5"]
        RL --> FU
        FU --> D["Decision ŷ_t = 1[s_t ≥ τ_λ]"]
    end
    R0 --> RL
    B1 --> NN
    TH --> D
```

**Table 4.2 — Components**

| Component | Specification | Status |
|---|---|---|
| Task | Binary (benign or attack) classification of flow records | [Decided] (Amendment 2, S4) |
| Primary detector B1 | MLP, hidden layers of 128 and 64 units, ReLU, dropout 0.10, one input per flow feature | [Draft]; training settings open (§4.14) |
| Capacity alternative B2 | FT-Transformer (Gorishniy et al., 2021): 3 blocks, token dimension 192, 8 heads; fallback is a residual MLP if infeasible | [Draft] |
| Rule class | Conjunctive, axis-aligned, at most 4 conditions | [Decided] (Amendment 2, S4) |
| Rule provenance P1 | Distilled: a depth-4 surrogate tree fitted to the detector's decisions | [Decided] factor; [Draft] details |
| Rule provenance P2 | Label-induced: a depth-4 tree fitted to training labels on the 12 features with the highest mutual information with the label; no detector input; no fidelity criterion in its gate | [Draft] |
| Authority | Convex fusion with weight λ on resolved-covered rows; abstention to the detector on cross-class conflict | [Decided] (Amendment 2, S4) |
| λ | 0.5 primary; 0.7 and 0.9 as factor levels | [Decided] levels (D2) |
| Explainer used in rule generation | SHAP; GradientExplainer for B2 | [Draft] |

---

## 4.4 The two-phase design

The core methodological device is the separation of the **neural trajectory** (Phase A) from the **rule-layer arms** (Phase B).

**Figure 4.2 — Phase A and Phase B**

```mermaid
flowchart LR
    subgraph PA["Phase A — once per scenario and seed (no rule layer)"]
        direction TB
        A1["Stream rows arrive<br/>test-then-update"] --> A2["Neural prediction p_N(x_t)<br/>stored"]
        A2 --> A3["Labels released after<br/>latency L = 5,000 rows"]
        A3 --> A4["ADWIN on delayed hard error<br/>δ = 0.002, checked every 32 rows"]
        A4 -- "detection" --> A5["Neural update<br/>(replay + anchor, settings open)"]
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
        FIX --> FAC["Factor-module arms"]
    end
```

**Why this matters.** Every arm reads the same detector states and the same stored neural decisions. A difference between two arms on the same seed can therefore come **only** from the rule layer. A difference in the neural trajectory between any two arms is treated as a critical defect [Draft §5.2].

**Seeds** [Draft]:
- Disjoint seed blocks per scenario: SC1 1000–1119, SC2 2000–2119, SC3 3000–3119, SC4 4000–4119, SC5 5000–5119.
- A seed controls detector initialisation, dropout, minibatch order, surrogate fitting, attribution and bootstrap sampling, and replay and anchor sampling. The RNG seeds for replay and anchor sampling are derived as SHA-256 of `"v2:<scenario>:<seed>:<stream>"`, truncated to 64 bits.
- The data stream itself is fixed per scenario.

---

## 4.5 Arms

**Table 4.3 — Arms**

| Arm | Rule layer | Opportunities open at | Role | Status |
|---|---|---|---|---|
| **N** | none (λ = 1) | — | Neural-only reference | [Decided] |
| **F** | R₀, frozen | — | Frozen-rule comparator; the empty coalition | [Decided] |
| **M-drift** | R₀, all four groups | Events of the shared supervised neural-error monitor (which also trigger neural updates) | Primary maintained arm; the full coalition | [Decided] |
| **M-per** | R₀, all four groups | Four logical clocks equally spaced over the stream | Budget-matched schedule comparator | [Decided] arm; [Draft] clocks |
| **M-lag** | R₀, all four groups | Each opened M-drift opportunity's clock + 10,000 rows | Secondary: timing by the signal versus immediacy after a neural update | [Draft] |
| **M-lf** | R₀, all four groups | Events of the label-free input-shift monitor (no neural update) | Secondary: trigger-signal contrast (D2) | [Decided] factor; [Draft] monitor |
| **K-S** | R₀, groups S on | As M-drift | 14 non-empty proper subsets of {G_add, G_wd, G_re, G_cr} | [Decided] |

**Budget matching** [Draft]:
- Every maintained arm has a cap of **4 opportunities** per stream and uses the **same evidence rule** (§4.7).
- Realised counts are reported, not forced equal: opened, completed, superseded and censored transactions.
- A sensitivity analysis restricted to seeds in which M-drift and M-per completed the same number of transactions is reported descriptively.

**Figure 4.3 — When each arm acts on one stream (schematic)**

```mermaid
timeline
    title Schematic stream (logical time →), boundary is evaluator-only
    Training and development : Preprocessing, B1, R₀, thresholds
    Early stream (pre region) : N, F unchanged : M-per clock 1
    Boundary b : drift begins (unseen by every arm)
    After the boundary : supervised monitor fires → neural update + M-drift opportunity : M-lag opens 10,000 rows later : M-lf fires on input shift
    Mid stream : M-per clocks 2 and 3
    Late stream : further monitor events (cap of 4 per arm) : M-per clock 4
```

---

## 4.6 Operator groups and the rule lifecycle

### 4.6.1 Mapping of every transition to exactly one group

**Table 4.4 — Operator groups (complete mapping, [Decided] groups; [Draft] mapping)**

| Group | Transitions and side effects published only when the group is on |
|---|---|
| **G_add — integration and re-evaluation** | `new_addition`; `refined` with its paired `refined_predecessor` (one atomic replacement); `merge_consolidation` with the `merged` inputs (atomic); cross-class replacement in which the candidate dominates and the incumbent is demoted (atomic); publication of an `unresolved_cross_class_conflict` relation; every outcome of re-evaluating existing rules against each other |
| **G_wd — failure withdrawal** | Demotion of an active incumbent after a failed completed validation; retirement after the second consecutive failure (`retired`, `retired_failed`), whether the failure is `quality_failed` or `evidence_insufficient` |
| **G_re — reactivation** | `demoted → active` and `retired → active` (`reactivated`), including when an exact semantic match reappears |
| **G_cr — confidence refresh** | Updating a retained rule's confidence at completed opportunities |

**Rules of the mapping** [Draft]:
- **Evidence does not depend on the flags.** Candidate generation, validation and bootstrap evaluation run in every maintained arm whatever the flags. The flags control only what is *published*, so the evidence is identical across knockouts.
- **The operator acts only on the published state.** A failed validation whose demotion cannot be published (G_wd off) is logged as `withdrawal_suppressed`, and the rule's failure streak does not advance.
- **Atomic replacements are not split** across groups.
- **Completeness.** If any effect outside this table is published, the implementation tests fail.
- **Identities.** All groups off ≡ F; all groups on ≡ M-drift.
- **Structural dependency.** G_re can act only on rules withdrawn through G_wd or an atomic G_add replacement. A coalition with G_re but neither of the others equals the same coalition without G_re. This is reported as a structural property, not a finding.

### 4.6.2 Rule lifecycle

**Figure 4.4 — Rule states and transitions, with the group that publishes each ([Draft]; full specification open, §4.14 item 1)**

```mermaid
stateDiagram-v2
    [*] --> Candidate: generated at an opportunity<br/>(from matured-label evidence)
    Candidate --> Rejected: fails acceptance gate
    Candidate --> Active: passes gate<br/>[G_add: new_addition / refined / merge]
    Active --> Active: confidence refresh [G_cr]
    Active --> Demoted: first failed completed validation [G_wd]
    Active --> Demoted: replaced by a dominating cross-class candidate [G_add, atomic]
    Active --> Replaced: refined or merged into a successor [G_add, atomic]
    Demoted --> Retired: second consecutive failure [G_wd]
    Demoted --> Active: re-validates [G_re]
    Retired --> Active: re-validates / exact semantic match reappears [G_re]
    Rejected --> [*]
    Replaced --> [*]
```

Only **Active** rules take part in fusion. Demotion removes a rule from fusion at once, handing its rows back to the neural detector.

---

## 4.7 The common evidence rule

Every maintained arm uses one evidence rule, whatever opens its opportunities [Draft §5.4]. This guarantees that the drift-triggered and scheduled arms differ only in timing.

**Figure 4.5 — Order of events at an opportunity opened at clock t**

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
    NN->>NN: any neural update caused by clock t takes effect
    Note over OP: opportunity opened LAST
    OP->>NN: snapshot the checkpoint effective for prediction t+1
    OP->>L: generation evidence: most recent 10,000 matured-label rows
    alt fewer than 10,000 matured rows
        OP-->>RL: insufficient_generation_rows — slot spent, nothing published
    else enough rows
        OP->>OP: generate candidates (depth-4 tree, ≤ 4 conditions)
        S->>NN: next 10,000 rows predicted by the snapshot (validation evidence)
        alt a different checkpoint takes effect first
            OP-->>RL: superseded — slot spent, nothing published
        else validation window completes (labels used as they mature)
            OP->>OP: apply acceptance gate and incumbent checks
            OP->>RL: publish only transitions whose group is ON
        end
    end
```

**Table 4.5 — The acceptance gate ([Draft])**

| Criterion | Threshold |
|---|---|
| Point precision | ≥ 0.80 |
| Wilson 95% lower bound of precision | ≥ 0.80 |
| Point fidelity to the snapshot detector | ≥ 0.90 |
| Wilson 95% lower bound of fidelity | ≥ 0.90 |
| Covered rows | ≥ 25 |
| Support | ≥ 0.001 |
| Bootstrap persistence of the full gate | ≥ 0.90 |
| Rule length | ≤ 4 conditions |

The P2 (label-induced) gate drops both fidelity criteria. The accept-all level of the validation-gate factor publishes every structurally valid candidate.

---

## 4.8 Drift signals

**Table 4.6 — The two drift signals**

| Signal | Input | Method | Triggers neural update? | Used by | Status |
|---|---|---|---|---|---|
| Supervised neural-error monitor | Neural-only delayed hard error (matured labels) | ADWIN (Bifet & Gavaldà, 2007), δ = 0.002, checked every 32 rows | **Yes** | Phase A; M-drift; M-lag (derived); knockouts | [Decided] type (gap §4 clarification 1); [Draft] settings |
| Label-free input-shift monitor | Squared Mahalanobis distance of preprocessed features (training mean; Ledoit–Wolf shrinkage covariance), mapped through its empirical CDF on the development partition | ADWIN, δ = 0.002, every 32 rows; reset after each detection | No | M-lf | [Draft] |

**Disarm rule** [Draft]. In every triggered arm, a detection while a transaction is pending is logged and does not consume a slot.

**Threats from the literature** (Chapter 2, §2.9):
- A label-free gate can fire on benign shifts (Solozobov, 2026).
- Features with the largest covariate shift may be anti-correlated with those whose class relationship changes (Pacheco & Pedroso, 2026), so a $`P(X)`$ gate can miss the drift that matters.

M-lf is therefore secondary and descriptive.

---

## 4.9 Scenarios

**Table 4.7 — Scenarios ([Decided] mechanisms and roles; [Draft] attack-family choices; specifications open)**

| ID | Mechanism label (Amendment 2) | Dataset | Role |
|---|---|---|---|
| SC1 | Sudden covariate shift of the benign source | CIC-IDS2017 (pseudo-chronological stream) | Hypothesis-generating; pooled only in sensitivity analyses |
| SC2 | Class-conditional shift of one attack family (candidate: DoS GoldenEye) | CIC-IDS2017 | Confirmatory |
| SC3 | Gradual covariate shift of the benign source; post region from the start of the ramp | CIC-IDS2017 | Confirmatory |
| SC4 | Introduction of an unseen attack family (candidate: Bot) | CIC-IDS2017 | Confirmatory |
| SC5 | Natural drift (mechanism not asserted) | Independent dataset with natural temporal order, to be selected | Confirmatory; the only environmental replication |

**CIC-IDS2017** (Sharafaldin, Lashkari & Ghorbani, 2018) has documented labelling and feature-extraction errors (Engelen, Rimmer & Joosen, 2021; Lanvin et al., 2023). Corrected variants may be used **only** as labelled sensitivity analyses [Draft §11].

**SC5 selection procedure** [Draft §11]:
1. Selection criteria are written and frozen before any candidate is chosen.
2. At least three candidates are assessed from source facts: CSE-CIC-IDS2018, UNSW-NB15 and a NetFlow dataset from a production network. Published label-error audits are part of the assessment.
3. No detector is trained and no arm is scored during selection.
4. The eligible candidate with the strongest independent-environment provenance is chosen. On a tie, the one with the least distortive feature mapping wins.
5. If no candidate is eligible, dropping SC5 changes D3 and needs the owner's decision; the environmental claim then narrows.

**Figure 4.6 — Scenario mechanisms as changes to the stream (schematic)**

```mermaid
flowchart LR
    subgraph SC1["SC1 sudden benign shift"]
        a1["benign source A"] -->|"at b"| a2["benign source B"]
    end
    subgraph SC2["SC2 attack-family shift"]
        b1["attack family as trained"] -->|"at b"| b2["same family, changed<br/>class-conditional profile"]
    end
    subgraph SC3["SC3 gradual benign shift"]
        c1["benign A"] -->|"ramp from b"| c2["mixture A→B"] --> c3["benign B"]
    end
    subgraph SC4["SC4 unseen family"]
        d1["known attacks"] -->|"at b"| d2["known attacks +<br/>unseen family"]
    end
    subgraph SC5["SC5 natural drift"]
        e1["natural time order<br/>of an independent dataset"]
    end
```

---

## 4.10 Factor modules (D2)

Each factor is varied one at a time from the primary configuration, on all five scenarios, with the first 10 seeds of each block. Interactions are not estimated. The factor modules are **estimation-only**: effect sizes with 95% intervals, and no confirmatory tests.

**Table 4.8 — Factor modules ([Decided] factors; [Draft] levels and arms)**

| Factor | Levels (primary first) | What changes | Arms |
|---|---|---|---|
| Trigger signal | supervised error; label-free input shift; schedule | Phase B only | M-drift, M-lf, M-per (core arms, all seeds) |
| Rule provenance | P1 distilled; P2 label-induced | Phase B only | F′, M-drift′, M-per′ (P2); M-drift° and M-per° (P1 with both fidelity criteria removed from the gate). The contrast is P2 against P1°, so origin is not confounded with the gate |
| Authority weight | λ = 0.5; 0.7; 0.9 | Re-scoring; threshold re-selected on development data | F, M-drift, M-per (all seeds) |
| Validation gate | on; accept-all | Phase B only | M-drift^acc, M-per^acc |
| Label latency | 5,000; 0; 10,000 rows | A new Phase A per level | N, F, M-drift, M-per |
| Evidence horizon | 10,000; 5,000; 15,000-row windows | Phase B only | M-drift, M-per |
| Detector capacity | B1 MLP; B2 FT-Transformer | A new Phase A; R₀ re-distilled from B2 | N, F, M-drift, M-per |

---

## 4.11 Outcomes

**Table 4.9 — Outcomes, per scenario, seed and arm ([Decided] set, D6; [Draft] definitions)**

| Family | Outcome | Definition (Chapter 3, §3.5.6) |
|---|---|---|
| Detection | MCC | Over the pre and post regions, and per window |
| Detection | PR-AUC | Average precision of the hybrid score |
| Detection | Secondary | F1, false-positive rate, precision, recall |
| Transparency | Coverage | Share of rows decided with rule authority |
| Transparency | MCSC | Class-balanced correct symbolic coverage, with its components always reported |
| Transparency | Churn, compatibility | Between successive published rule-layer versions (Fard et al., 2016; Bansal et al., 2019) |
| Staleness | V_r(w), F_r(w) | Wilson lower bounds of class precision (matured labels) and of agreement with the deployed neural decision |
| Staleness | States | Valid/invalid/indeterminate × faithful/unfaithful/indeterminate; NA below 25 covered rows |
| Staleness | Derived | Occupancy of each state; time to first invalid state; share of rule-authority decisions made by invalid rules; withdrawal lag; withdrawals by reason |
| Trigger and lifecycle | Events | Detector events relative to the boundary (evaluator-only); transactions by outcome; every transition with its group; rule-layer versions |
| Cost | Compute | Wall-clock and CPU time per phase and arm; candidate evaluations |

**Windows** [Draft]: non-overlapping windows of 5,000 rows that never cross the boundary. The final, shorter window of each region is kept and flagged. Window means are row-weighted.

**Figure 4.7 — The four staleness states as a quadrant (schematic; thresholds are draft values)**

```mermaid
quadrantChart
    title Rule state in a window (schematic, not data)
    x-axis "Unfaithful (F below 0.90)" --> "Faithful (F at or above 0.90)"
    y-axis "Invalid (V below 0.80)" --> "Valid (V at or above 0.80)"
    quadrant-1 "Valid and faithful"
    quadrant-2 "Valid but unfaithful"
    quadrant-3 "Invalid and unfaithful"
    quadrant-4 "Faithful but invalid"
```

---

## 4.12 Analysis plan

### 4.12.1 Confirmatory hypotheses

**Table 4.10 — Confirmatory hypotheses ([Decided] estimands; [Draft] tests and margins)**

| Family | H | RQ | Estimand | Test |
|---|---|---|---|---|
| A (MCC) | H1 | RQ1 | Δ₁ = [MCC(N) − MCC(F)]_post − [MCC(N) − MCC(F)]_pre | One-sided, Δ₁ > 0 (justification open) |
| A (MCC) | H2 | RQ2 | Δ₂ = φ(G_wd) − φ(G_add), exact four-player Shapley values, post region | Two-sided |
| A (MCC) | H3 | RQ3 | Δ₃ = MCC(M-drift) − MCC(M-per), post region | Equivalence within ±0.03 (TOST) |
| A (MCC) | H5 | RQ5 | Δ₅ = MCC(M-drift) − MCC(N), post region | Two-sided |
| B (MCSC) | H2m | RQ2 | φ_MCSC(G_wd) − φ_MCSC(G_add), post region | Two-sided |
| B (MCSC) | H3m | RQ3 | MCSC(M-drift) − MCSC(M-per), post region | Equivalence within ±0.05 (TOST) |

**RQ4** is estimation-only. It reports the post-region means of ΔMCC_w and Δcoverage_w against F, the areas between trajectories, and a joint 95% bootstrap region over seeds. **The RQ5 moderator analysis** classifies each rule's state from window w − 1 evidence and scores the rows it decides in window w, so the state is not selected on the outcome being scored.

**Withdrawal-dominance claim rule** [Decided, Amendment 1]. "Withdrawal dominance" is claimed only if all three of these hold:
1. H2 rejects with Δ₂ > 0;
2. the single-group contrast MCC(K-{G_wd}) − MCC(K-{G_add}) has a positive point estimate, and its 95% interval is not entirely below 0;
3. φ(G_wd) has the largest point estimate of the four groups.

### 4.12.2 Tests and multiplicity

**Table 4.11 — Statistical procedures ([Draft])**

| Element | Procedure |
|---|---|
| Unit | The seed; windows, rules, transactions and bootstrap draws are never replicates |
| Primary test | Paired t-test on seed-level differences, with t-intervals |
| Equivalence | Two one-sided tests (Schuirmann, 1987), with a 90% interval |
| Robustness | Sign-flip randomisation test (100,000 flips, fixed RNG seed); 20%-trimmed mean |
| Multiplicity | Holm (1979) at familywise α = 0.05, separately within Family A and within Family B, per scenario. The familywise error across both families is at most 0.10, and this is stated wherever results are reported. No gatekeeping |
| Reporting | Effect sizes and intervals for every estimand, always |

**Figure 4.8 — Classifying an equivalence result (H3, H3m), in order of precedence**

```mermaid
flowchart TD
    S["Seed-level differences Δ₃"] --> T{"TOST rejects<br/>(90% CI inside ±margin)?"}
    T -- Yes --> E1{"95% CI excludes 0?"}
    E1 -- Yes --> EQ2["Equivalent, with a difference<br/>smaller than the margin"]
    E1 -- No --> EQ["Equivalent"]
    T -- No --> U{"95% CI entirely above 0?"}
    U -- Yes --> SUP["Superior (M-drift better)"]
    U -- No --> L{"95% CI entirely below 0?"}
    L -- Yes --> INF["Inferior (schedule better)"]
    L -- No --> INC["Inconclusive"]
```

### 4.12.3 Secondary contrasts

These are estimation-only and carry no p-value-based claims [Draft §8.3]:
- PR-AUC versions of the estimands;
- the total post-region N − F;
- M-lag − M-drift, M-lf − M-drift and M-lf − M-per;
- exact Shapley values with interactions;
- single-group contrasts and full-context effects;
- all factor contrasts;
- the matched-transaction sensitivity analysis;
- the ratio of Δ₃ to the scenario's M-drift − F effect.

### 4.12.4 Programme-level synthesis (D4)

**Table 4.12 — Synthesis across scenarios ([Draft])**

| Element | Specification |
|---|---|
| Model | Random-effects meta-analysis per confirmatory estimand; REML for τ²; Hartung–Knapp–Sidik–Jonkman interval with q replaced by max(1, q), on t with k − 1 df (Hartung & Knapp, 2001; Sidik & Jonkman, 2002) |
| Heterogeneity | τ² and I² always reported; a prediction interval only if k ≥ 4 |
| Primary pool | SC2–SC4, plus SC5 if its pre and post regions are comparable |
| Sensitivity pools | Adding SC1; leaving each scenario out in turn |
| Consistent-direction claim (H1, H2, H5, H2m) | HKSJ 95% CI excludes 0, **and** the same sign in every pooled scenario (all but one if k ≥ 4), **and** no scenario's 95% CI entirely of the opposite sign, **and**, for any claim beyond CIC-IDS2017, SC5 agrees |
| Equivalence claim (H3, H3m) | HKSJ 90% CI within the margin, **and** every scenario's 90% CI within twice the margin, **and** no scenario classified superior or inferior |
| Interpretation | A summary across *these streams*, not a population of environments; only SC5 bears on environmental generality |

### 4.12.5 How many seeds: blinded sample-size re-estimation

**Figure 4.9 — Blinded sample-size re-estimation ([Draft]; Kieser & Friede, 2003)**

```mermaid
flowchart TD
    A["Run seeds 1–40 of each scenario's block, all arms"] --> B["Automated evaluator computes the blinded<br/>second moment of the H3 differences about 0:<br/>s²_b = Σd² / (n₀ − 1)"]
    B --> C["Output n_final only (no mean, SD or test)"]
    C --> D{"Smallest multiple of 10 giving 0.80 TOST power<br/>at true mean 0, margin 0.03, α = 0.0125, SD = s_b"}
    D -- "≤ 120" --> E["Run seeds up to n_final (bounded to [40, 120])"]
    D -- "> 120" --> F["Run 120, declare H3 underpowered<br/>for that scenario BEFORE unblinding"]
    E & F --> G["Rule never changed after step 2"]
```

The lumped variance $`s^2_b`$ is never smaller than the true variance, so using it is conservative. The power of H1, H2, H5 and the Family-B hypotheses at n = 40 is unknown, and stated as such. The re-estimation's type-I error and power are simulated on synthetic data before the design is frozen.

### 4.12.6 Missing and failed runs

- Every run is retained; a failed seed is never replaced.
- A seed with any failed arm is excluded from every within-seed contrast, and the exclusion is reported.
- If more than 10% of a scenario's seeds fail, its confirmatory tests are void, and it is reported descriptively only.

---

## 4.13 Information timing, blinding and integrity

**Table 4.13 — Safeguards ([Decided] D5, D7; [Draft] procedures)**

| Safeguard | Rule |
|---|---|
| No look-ahead | No detector, scheduler, updater, operator or threshold uses the boundary, future labels or future rows |
| Training-only fitting | Preprocessing, detector training, R₀ and thresholds use training and development data only |
| Phase isolation | Phase A is fixed before Phase B; Phase B is read-only |
| Blinding | No outcome is computed or viewed until the design and the analysis code are frozen. Outcomes stay sealed until verification passes. The single exception is the automated n_final |
| Analysis code tested first | On synthetic streams, including a null construction (all arms copies of one arm) and a planted-effect construction |
| Reporting | Figures and reports generated only from recorded evidence; null, inferior and heterogeneous results reported with equal prominence |

---

## 4.14 What is decided and what is still open

**Table 4.14 — Open items, and the stage that closes each**

| # | Open item | Kind | Closed in |
|---|---|---|---|
| 1 | Full lifecycle operator: states, transition conditions, conflict resolution and abstention, merge and refinement, reactivation match, symbolic-score aggregation | Mechanism | Stage 2 |
| 2 | R₀ extraction details; SHAP sample sizes; feature selection | Mechanism | Stage 2 |
| 3 | B1 training: optimiser, learning rate, batch size, epochs, early stopping, threshold tie-break | Mechanism | Stage 2 |
| 4 | Neural adaptation: replay buffer, anchor set, optimiser, update budget, what an update trains | Mechanism | Stage 2 |
| 5 | Exact positions of the four M-per clocks | Mechanism | Stage 2 |
| 6 | Scenario specifications SC1–SC4, including confirmation of the attack families | Scenario | Stage 2 |
| 7 | SC5 criteria, selection and specification | Scenario | Stage 2 |
| 8 | Preprocessing steps and feature set per scenario | Mechanism | Stage 2 |
| 9 | Justification of the one-sided H1 test (otherwise two-sided) | Justification | Stage 2 |
| 10 | Justification of the ±0.03 MCC and ±0.05 MCSC margins | Justification | Stage 2 |
| 11 | Justification of n₀ = 40 | Justification | Stage 2 |
| 12 | Review of the four-group mapping | Review | Stage 2 (independent review) |
| 13 | Review of the re-estimation rule and its bounds | Review | Stage 2 |
| 14 | Review of the common evidence rule | Review | Stage 2 |
| 15 | Whether "seeds chosen by power" (D4) covers the 10-seed factor modules | Review | Stage 2 |
| 16 | Whether to keep Amendment 1 | Review | Stage 2 |
| 17 | The outcome-to-claim map does not name the case "H1 positive, but M-drift − F not above 0" (found while writing Chapter 3, §3.7) | Gap in the map | Stage 2 |

---

## 4.15 Traceability: from research question to claim

**Table 4.15 — Traceability matrix**

| RQ | Arms needed | Estimand | Test | Possible headlines |
|---|---|---|---|---|
| RQ1 | N, F | Δ₁ (DiD); V_r(w), F_r(w), states | H1 (Holm, Family A) | Staleness costs / does not measurably cost beyond fusion |
| RQ2 | F, M-drift, 14 K-S | Shapley φ_g (MCC, MCSC) | H2, H2m (Holm) + conjunctive rule | Withdrawal dominance / not robust / estimated only |
| RQ3 | M-drift, M-per (+ M-lag, M-lf) | Δ₃ (MCC, MCSC) | H3, H3m (TOST) | Equivalent / superior / inferior / inconclusive |
| RQ4 | All maintained arms, F | Areas between MCC and coverage trajectories | Estimation | Trajectories with joint uncertainty |
| RQ5 | M-drift, N + factor arms | Δ₅; moderators | H5 (Holm) + estimation | Helped / no detectable difference / harmed, with moderators |

---

## 4.16 Initial threats to validity

**Table 4.16 — Threats identified before any data are seen (to be revisited in Chapter 7)**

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
| Statistical conclusion | Multiple families | Holm within each; familywise error across both (≤ 0.10) stated |
| External | CIC-IDS2017 streams are pseudo-chronological and share data | SC5 as the only environmental replication; synthesis read as a summary across these streams |
| External | CIC-IDS2017 label and feature errors | Corrected variants as labelled sensitivity analyses |
| External | One rule class and one fusion rule | Scope limits (Amendment 2, S4) |
| Interpretive | Framing chosen after results | Pre-registered outcome-to-claim map |
