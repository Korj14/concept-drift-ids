# Chapter 3 — Problem statement

> **Manuscript status.** Written at the close of Stage 1 (Research definition), 19 December 2026. The problem, the gap wording, the research questions, the constructs and the claim rules in this chapter were **adopted** on 18 December 2026 (research gap v2, with Amendments 1 and 2). They are not provisional. The numerical design parameters quoted in §3.6 (thresholds, window sizes) belong to the draft study protocol (v0.7) and are marked as such. They are confirmed or changed when the design is frozen in Stage 2.

---

## 3.1 Purpose of this chapter

Chapter 2 established what prior work has and has not done. This chapter states the problem the thesis solves:
- exactly, with no room for a second reading;
- in three equivalent forms, as one sentence (§3.2), as the governing gap statement (§3.3), and as a formal definition (§3.5);
- decomposed into its five sub-problems (§3.6).

It then defines what will count as an answer (§3.7), explains why the problem cannot be answered by simpler means (§3.8), and fixes its boundaries (§3.9).

---

## 3.2 The problem in one sentence, and in one paragraph

**One sentence.**

> It is not known, from controlled evidence, how a validated symbolic rule layer that shares decision authority with an adaptive neural detector in a flow-level network intrusion detection system goes stale under concept drift with delayed labels, what that staleness costs, which maintenance operations recover the cost, whether a drift signal adds value over a schedule for that maintenance, how maintenance moves the system's accuracy–transparency trade-off, and when the rule layer's authority helps rather than harms.

**One paragraph.**

A hybrid network intrusion detector lets a small set of human-readable rules share decisions with a neural detector. The neural detector is adapted when traffic drifts; the rules may not be. Once the two diverge, the rules may become **wrong about the traffic** (invalid) and **out of step with the detector** they were distilled from (unfaithful), while still influencing decisions. Prior research has built each ingredient of such a system:
- drift-adaptive detectors;
- evolving rule-based detectors;
- neural-to-rule distillation;
- validated, versioned rule lifecycles;
- drift-triggered regeneration of rule tables;
- static hybrid models.

It has also shown that production signature rules decay in *activity*. But no study was found that **isolates the rule layer** of such a hybrid, on **one shared adaptive neural trajectory**, under **delayed labels**, against the comparators needed to attribute effects:
- a neural-only reference;
- a frozen-rule hybrid;
- a budget-matched periodic maintenance schedule;
- counterfactual knockouts of each maintenance operation.

No study was found that measures rule **validity and fidelity** over time while doing so. Without that evidence, a security team cannot tell whether to freeze, schedule or trigger rule maintenance, which maintenance actions matter, or whether to let rules share authority at all.

---

## 3.3 The governing gap statement (exact wording)

The following wording was adopted by the project owner on 18 December 2026. It is reproduced **verbatim** from the governing document ([`docs/research-gap.md`](../docs/research-gap.md) §2). **It must not be paraphrased, shortened or weakened in any part of this thesis or any derived publication.**

> Prior work has separately demonstrated concept-drift-aware adaptation of predictive intrusion-detection models; online and evolving fuzzy, belief-rule and other interpretable detectors, including rule growing, pruning, merging and recall; neuro-symbolic intrusion detection; distillation of neural intrusion detectors into decision-tree or signature rules; validated, versioned and rollback-capable rule lifecycles; drift- or alarm-triggered regeneration of rule tables, including in programmable data planes; the decay, low productivity and rare purging of signature and filter rules in production; static hybrid models in which an interpretable rule layer covers part of the input and defers the rest to a black-box model; and, for model retraining, comparisons of drift-triggered and scheduled updating under delayed labels. Governed forgetting of symbolic authority in neurosymbolic systems has also been proposed conceptually. However, there is no controlled empirical evidence for a hybrid flow-level network intrusion detector in which a validated symbolic rule layer shares decision authority with an adaptive neural detector on (1) how the rule layer's validity, and its fidelity to the adapting detector, decay rule by rule under concept drift with delayed labels, and what stale symbolic authority costs relative to the same adaptive detector alone; (2) which lifecycle operations (addition and refinement, demotion and retirement, reactivation) recover that cost, as established by counterfactual operator knockouts against a frozen-rule arm; (3) whether a drift signal adds value over a budget-matched schedule for maintaining a rule layer, as distinct from retraining a model; (4) how maintenance moves the hybrid along its accuracy–transparency trade-off over time; and (5) under what conditions fused rule authority helps rather than harms the adaptive detector. Each is assessed on a shared adaptive neural trajectory against a neural-only reference, a frozen-rule comparator and a budget-matched periodic comparator.

**Note on clause (2).** Amendment 1 (18 December 2026) adopted a fourth operator group, **confidence refresh** of retained rules. The gap sentence was deliberately left unchanged; the research questions and the design use four groups. §3.4.3 explains why.

---

## 3.4 Decomposition of the gap statement

### 3.4.1 The concession clause: what prior work has already done

The gap statement concedes ten components to prior work: nine in its first sentence (K1–K9) and the conceptual proposal of governed forgetting in its second (K10). Each is credited in Chapter 2. Table 3.1 lists them with the representative works and states what each concession means for this thesis.

**Table 3.1 — The ten conceded components**

| # | Conceded component (gap wording) | Representative prior work (Chapter 2) | What this thesis therefore does **not** claim |
|---|---|---|---|
| K1 | Concept-drift-aware adaptation of predictive intrusion-detection models | Andresini et al. (2021); Xavier et al. (2024); CARAVAN (Zhang et al., 2024); the drift-adaptive NIDS literature | That adapting a NIDS to drift is new |
| K2 | Online and evolving fuzzy, belief-rule and other interpretable detectors, including rule growing, pruning, merging and recall | pClass (Pratama et al., 2015); eT2Class (2016); eT2RFNN (2017); SPAFIS (2024); S3PAFES (2025); AMRules; the evolving fuzzy line surveyed by Škrjanc et al. (2019) | That rule growing, pruning, merging or reactivation is new |
| K3 | Neuro-symbolic intrusion detection | Young & Ji (2025); DeepSense (Firouzi & Ghorbani, 2026) and RuleSense (Firouzi, Dadkhah, Molyneaux & Ghorbani, 2026); IDSForge (2026); others in Chapter 2 | That combining neural and symbolic components in a NIDS is new |
| K4 | Distillation of neural intrusion detectors into decision-tree or signature rules | QuickSign (Guo et al., 2026); MEID (Fan et al., 2026) | That extracting rules from a neural NIDS is new |
| K5 | Validated, versioned and rollback-capable rule lifecycles | RuleGuild (Anser, Ekstedt & Johnson, 2026); Adaptive In-Network Random Forests (Zaganjori et al., EuroP4 '26); patent CN122496333B | That a validated, versioned rule lifecycle is new |
| K6 | Drift- or alarm-triggered regeneration of rule tables, including in programmable data planes | Xavier et al. (2024); COML-IDS (Golchin et al., 2024); Saqib, Elbiaze & Glitho (2025); LUCID (Lee et al., 2026); EuroP4 '26 | That drift-gated rule replacement is new |
| K7 | The decay, low productivity and rare purging of signature and filter rules in production | Vermeer, van Eeten & Gañán (2022); Katz & Livshits (2018); Long & Evans (2026); Dhananjeyan (2026); Asad, Adhikari & Gashi (2024) | That rules decay is a new observation |
| K8 | Static hybrid models in which an interpretable rule layer covers part of the input and defers the rest to a black-box model | Wang & Lin (2021); Frost et al. (2024) | That a coverage-based transparency measure or a hybrid rule/black-box model is new |
| K9 | For model retraining, comparisons of drift-triggered and scheduled updating under delayed labels | Simonetto et al. (2025); Sadeghian et al. (2026); Ceschin et al. (2024; gated against ungated, no scheduled arm); Dasari (2026); Yang & Mathioudakis (2026, no label delay) | That comparing triggers and schedules is new |
| K10 | Governed forgetting of symbolic authority in neurosymbolic systems, proposed conceptually | Shahzad (2026) | That the *idea* of governing symbolic authority over time is new |

### 3.4.2 The gap clause: every qualifier and what it excludes

The second sentence states what is missing. **Every qualifier in it is part of the novelty boundary.** Removing any one of them would make the claim false, because prior work would then occupy it. Table 3.2 lists the qualifiers, their exact meaning in this thesis, and what happens without them.

**Table 3.2 — The qualifiers of the gap clause**

| Qualifier (exact words) | Meaning in this thesis | Prior work that occupies the claim **without** this qualifier |
|---|---|---|
| "no controlled empirical evidence" | An **evidence** claim, bounded by six search rounds (Chapter 2). It does not claim that no related *system* exists, and it is not a proof of non-existence | Systems with every listed ingredient exist (K1–K10) |
| "hybrid" | Both a neural detector and a rule layer take part in decisions | Rule-only evolving detectors (K2); neural-only adaptive detectors (K1) |
| "flow-level network intrusion detector" | The detector classifies network flow records as benign or attack | Alert-level triage (Visman, 2026); device-telemetry IIoT detection (DeepSense); device-type classification (LUCID); 6G resource management (LL-NS-XAI) |
| "validated symbolic rule layer" | Rules enter decisions only after passing an acceptance gate on held-out evidence | Rule tables regenerated without validation (some data-plane work) |
| "**shares decision authority**" | On covered rows the decision is a fusion of neural and rule scores. The rule layer **changes decisions**; it is not a post-hoc explanation | Distilled rules that only explain the neural decision (MEID) or replace it as a deployed signature set (QuickSign), rather than sharing authority with it; rules that *are* the whole detector (data-plane trees) |
| "**adaptive** neural detector" | The neural detector itself is updated over time in response to drift | COML-IDS, whose shared detector is **fixed** |
| "validity, and its fidelity to the adapting detector" | Two distinct per-rule quality measures: correctness against matured labels, and agreement with the current detector | Activity-based decay studies (firing, alerts, edits: K7) |
| "decay rule by rule" | Measured per rule and per window, not only in aggregate | LUCID's aggregate anchor-versus-non-anchor accuracy split |
| "under concept drift with **delayed labels**" | Labels mature after a fixed delay; validity uses only matured labels | Studies with immediate labels (most data-plane work; LUCID) |
| "what stale symbolic authority costs relative to the **same adaptive detector alone**" | The comparator for cost is the neural-only arm on the **same** trajectory | Comparisons against a different or static detector |
| "lifecycle operations … recover that cost" | The object is the *recovery* attributable to each operation group | Ablations that remove one operation at a time with no frozen baseline |
| "**counterfactual operator knockouts against a frozen-rule arm**" | Every subset of operation groups is switched off, on the same trajectory, with the empty set equal to frozen rules | Single-operator ablations (eT2RFNN, S3PAFES, SSF) |
| "a drift signal adds value over a **budget-matched schedule**" | Same cap of maintenance opportunities, same evidence rule; only timing differs | Comparisons without budget matching (Sadeghian et al., 2026; CARAVAN) |
| "for maintaining a **rule layer**, as distinct from retraining a model" | The unit maintained is the rule layer; the neural trajectory is identical across the compared arms | Model-retraining trigger studies (K9) |
| "accuracy–transparency trade-off **over time**" | Per-window trajectories of detection and coverage | Static trade-offs (K8) |
| "under what conditions fused rule authority helps rather than harms" | The sign of the hybrid-versus-neural difference, across moderators | Cormack & Lynam (2007), in spam filtering, with frozen rules |
| "on a **shared adaptive neural trajectory**" | One neural trajectory per scenario and seed, computed once and read by every arm | Designs in which rules and model are co-trained, so effects cannot be separated (IDSForge; Visman) |
| "against a neural-only reference, a frozen-rule comparator and a budget-matched periodic comparator" | All three comparators are present in every scenario | Designs lacking any one of them (every closest neighbour lacks at least one; Chapter 2, §2.13) |

### 3.4.3 The four operator groups

The gap statement names three lifecycle operation groups. The research questions and the design use **four**. Amendment 1 adopted the fourth group, after the gap wording was fixed, for a structural reason.

**Table 3.3 — Operator groups**

| Group | Gap wording | What it publishes | Why it is a separate group |
|---|---|---|---|
| G_add | "addition and refinement" | New rules; refinements of existing rules; merges; cross-class replacements; conflict relations; the outcomes of re-evaluating rules against each other | Learning new symbolic knowledge |
| G_wd | "demotion and retirement" | Withdrawal of active rules that fail validation, first by demotion and then by retirement | Removing stale authority and handing rows back to the neural detector |
| G_re | "reactivation" | Return of demoted or retired rules that re-validate | Recall of knowledge that became valid again (recurring drift) |
| G_cr | *(added by Amendment 1)* | Updating the confidence score of retained rules | Without it, switching every group off does not reproduce the frozen-rule arm, so the knockout design would have no valid baseline. Refreshing confidence also has a publishable effect of its own that belongs to none of the other three groups |

---

## 3.5 Formal statement of the problem

### 3.5.1 Data stream and labels

Let a scenario be a time-ordered stream of flow records

```math
\mathcal{S} = \big( (x_t, y_t) \big)_{t=1}^{T}, \qquad x_t \in \mathbb{R}^{d}, \quad y_t \in \{0, 1\},
```

where $`y_t = 1`$ denotes an attack. Time $`t`$ is **logical time**, the row index (Amendment 2, S6). The label $`y_t`$ is **released** at time $`t + L`$, where $`L`$ is the label latency, in rows. At time $`t`$, the set of **matured labels** is $`\{ y_u : u + L \le t \}`$.

A scenario has an evaluator-only **boundary** $`b`$ where its controlled change begins. The **pre region** is $`\{t < b\}`$ and the **post region** is $`\{t \ge b\}`$. For a gradual shift, $`b`$ is the start of the ramp. The boundary is never available to any detector, scheduler, updater or operator.

### 3.5.2 Neural detector

The neural detector is a parametric model $`f_\theta : \mathbb{R}^d \to [0, 1]`$ giving the neural probability of attack $`p_N(x) = f_\theta(x)`$. Its parameters change over time, $`\theta_t`$, piecewise constant between **neural updates**. Updates are triggered by a supervised error monitor on matured labels. The deployed neural decision is $`\hat{y}^{N}_t = \mathbb{1}[p_N(x_t) \ge \tau_N]`$. The sequence $`(\theta_t)_{t=1}^{T}`$ is the **neural trajectory**. It is computed once per scenario and seed, without any rule layer, and fixed.

### 3.5.3 Rules and rule layer

A **rule** $`r`$ is a triple $`(\mathrm{cond}_r, c_r, q_r)`$:
- $`\mathrm{cond}_r(x) = \bigwedge_{k=1}^{m_r} \big( x_{j_k} \,\square_k\, a_k \big)`$ is a conjunction of $`m_r \le 4`$ axis-aligned conditions, with $`\square_k \in \{\le, >\}`$;
- $`c_r \in \{0, 1\}`$ is the rule's class;
- $`q_r \in [0, 1]`$ is its confidence.

The **rule layer** at time $`t`$ is the set $`\mathcal{R}_t`$ of **active** rules. The cover of a row is

```math
\mathrm{Cov}_t(x) = \{ r \in \mathcal{R}_t : \mathrm{cond}_r(x) \text{ is true} \}.
```

A row is **resolved-covered** if $`\mathrm{Cov}_t(x) \neq \emptyset`$ and all rules in it share the same class. If rules of different classes cover it, the rule layer **abstains**. The symbolic score $`p_R(x) \in [0,1]`$ is derived from the classes and confidences of the covering rules. Its exact aggregation is part of the lifecycle-operator specification, which is completed and frozen in Stage 2 (study protocol §14, item 1).

### 3.5.4 Hybrid decision

For fusion weight $`\lambda \in [0, 1]`$ (primary value 0.5), the hybrid score and decision are

```math
s_t =
\begin{cases}
\lambda \, p_N(x_t) + (1 - \lambda) \, p_R(x_t) & \text{if } x_t \text{ is resolved-covered by } \mathcal{R}_t,\\[2pt]
p_N(x_t) & \text{otherwise,}
\end{cases}
\qquad
\hat{y}_t = \mathbb{1}[ s_t \ge \tau_\lambda ],
```

where $`\tau_\lambda`$ is selected on development data before the stream. Rows in the first case are **decided with rule authority**. Setting $`\lambda = 1`$ gives the neural-only detector $`N`$.

### 3.5.5 Maintenance policy

A **maintenance policy** $`\pi`$ decides two things:
- **when** a rule-maintenance opportunity opens: never; at drift-signal events; on a fixed schedule;
- **which** lifecycle transitions may be published: a subset $`S \subseteq G = \{G_{add}, G_{wd}, G_{re}, G_{cr}\}`$.

All opportunities in all maintained arms use one **common evidence rule**, so policies differ only in timing and in the permitted transitions. Each arm has a cap of four opportunities per stream (study protocol draft v0.7, §5.4). Applied to the fixed neural trajectory and the initial rule layer $`\mathcal{R}_0`$, a policy yields a rule-layer trajectory $`(\mathcal{R}^{\pi}_t)`$ and a decision sequence $`(\hat{y}^{\pi}_t)`$.

**Table 3.4 — The arms as maintenance policies**

| Arm | When opportunities open | Permitted groups $`S`$ | Role |
|---|---|---|---|
| $`N`$ | — (no rule layer; $`\lambda = 1`$) | — | Neural-only reference |
| $`F`$ | never | $`\emptyset`$ | Frozen-rule comparator |
| $`M`$-drift | at events of the shared supervised drift monitor | $`G`$ (all four) | Primary maintained arm |
| $`M`$-per | four equally spaced logical clocks | $`G`$ | Budget-matched schedule |
| $`K\text{-}S`$ | as $`M`$-drift | each non-empty proper subset $`S \subset G`$ (14 arms) | Counterfactual knockouts |

By construction, $`K\text{-}\emptyset \equiv F`$ and $`K\text{-}G \equiv M`$-drift.

### 3.5.6 Constructs

**Matthews correlation coefficient** over a set of rows, from the confusion counts:

```math
\mathrm{MCC} = \frac{TP \cdot TN - FP \cdot FN}{\sqrt{(TP+FP)(TP+FN)(TN+FP)(TN+FN)}}.
```

**Wilson lower bound.** For $`k`$ successes in $`n`$ trials, with $`\hat{p} = k/n`$ and one-sided $`z = 1.645`$:

```math
\mathrm{WL}(k, n) = \frac{\hat{p} + \frac{z^2}{2n} - z\sqrt{\frac{\hat{p}(1-\hat{p})}{n} + \frac{z^2}{4n^2}}}{1 + \frac{z^2}{n}}.
```

The Wilson upper bound $`\mathrm{WU}(k, n)`$ takes $`+z`$ in place of $`-z`$.

**Per-rule validity in window $`w`$.** Let $`C_r(w)`$ be the rows rule $`r`$ covered in window $`w`$ whose labels have matured by the end of window $`w+1`$. Then

```math
V_r(w) = \mathrm{WL}\big( \left\lvert \{ t \in C_r(w) : y_t = c_r \} \right\rvert,\; |C_r(w)| \big).
```

**Per-rule fidelity in window $`w`$.** Let $`D_r(w)`$ be all rows rule $`r`$ covered in window $`w`$. Then

```math
F_r(w) = \mathrm{WL}\big( \left\lvert \{ t \in D_r(w) : \hat{y}^{N}_t = c_r \} \right\rvert,\; |D_r(w)| \big),
```

using the neural decision deployed and stored at row $`t`$.

**Rule state.** With validity threshold $`\nu`$ and fidelity threshold $`\phi`$ (draft values $`\nu = 0.80`$ and $`\phi = 0.90`$), and a minimum of 25 covered rows:
- a rule is *valid* if $`V_r(w) \ge \nu`$, *invalid* if the Wilson upper bound is below $`\nu`$, and *indeterminate* otherwise;
- *faithful*, *unfaithful* and *indeterminate* follow by the same construction against $`\phi`$;
- below the minimum support, the state is NA.

Crossing the two gives the four determinate states of Table 1.3.

**Coverage**, the transparency measure, over a set of rows $`W`$:

```math
\mathrm{Cov}(W) = \frac{1}{|W|} \sum_{t \in W} \mathbb{1}[\, x_t \text{ decided with rule authority} \,].
```

**Macro correct symbolic coverage (MCSC).** For class $`c \in \{0, 1\}`$, let $`\mathrm{CSC}_c`$ be the share of rows with $`y_t = c`$ that receive a resolved, *correct* symbolic prediction. Uncovered, abstained and symbolically wrong rows count as zero. Then

```math
\mathrm{MCSC} = \tfrac{1}{2}\big( \mathrm{CSC}_0 + \mathrm{CSC}_1 \big).
```

**Shapley value of operator group $`g`$** (Shapley, 1953), where $`v(S)`$ is a post-region outcome (MCC or MCSC) of arm $`K\text{-}S`$:

```math
\varphi_g = \sum_{S \subseteq G \setminus \{g\}} \frac{|S|! \, (|G| - |S| - 1)!}{|G|!} \Big[ v(S \cup \{g\}) - v(S) \Big], \qquad |G| = 4.
```

### 3.5.7 The problem, formally

For each scenario, with seeds as the inferential unit and every quantity a paired within-seed difference averaged over seeds, the thesis estimates the following:

**Table 3.5 — The formal estimands**

| Sub-problem | Estimand | Hypothesis test |
|---|---|---|
| P1 (RQ1) | $`\Delta_1 = [\mathrm{MCC}(N) - \mathrm{MCC}(F)]_{\text{post}} - [\mathrm{MCC}(N) - \mathrm{MCC}(F)]_{\text{pre}}`$, together with the trajectories of $`V_r(w)`$, $`F_r(w)`$ and the rule states | H1: $`\Delta_1 > 0`$ (one-sided in the draft; to be justified or made two-sided in Stage 2) |
| P2 (RQ2) | $`\Delta_2 = \varphi_{G_{wd}} - \varphi_{G_{add}}`$ for post-region MCC; the same for MCSC | H2, H2m: two-sided, with a conjunctive claim rule for "withdrawal dominance" |
| P3 (RQ3) | $`\Delta_3 = \mathrm{MCC}(M\text{-drift}) - \mathrm{MCC}(M\text{-per})`$, post region; the same for MCSC | H3: equivalence within ±0.03 MCC (TOST); H3m: equivalence within ±0.05 MCSC |
| P4 (RQ4) | The area between the per-window MCC trajectories of each arm and of $`F`$, and the same for coverage, post region | Estimation only, with a joint 95% bootstrap region over seeds |
| P5 (RQ5) | $`\Delta_5 = \mathrm{MCC}(M\text{-drift}) - \mathrm{MCC}(N)`$, post region, and its variation across moderators | H5: two-sided |

**Figure 3.1 — The formal problem as a pipeline**

```mermaid
flowchart LR
    S["Scenario stream S<br/>(x_t, y_t), t = 1..T<br/>boundary b (evaluator only)"] --> A["Phase A (once per seed)<br/>neural trajectory θ_t<br/>with delayed labels (latency L)"]
    A --> B0["Arm N<br/>λ = 1"]
    A --> B1["Arm F<br/>R₀ frozen"]
    A --> B2["Arm M-drift<br/>all groups, drift-timed"]
    A --> B3["Arm M-per<br/>all groups, scheduled"]
    A --> B4["14 knockout arms K-S"]
    B0 & B1 & B2 & B3 & B4 --> O["Per-window outcomes<br/>MCC, coverage, MCSC,<br/>V_r(w), F_r(w), states"]
    O --> E["Paired, seed-level<br/>estimands Δ₁ … Δ₅"]
```

---

## 3.6 The five sub-problems

### P1 — Staleness and its cost (RQ1)

*Problem.* Measure, rule by rule and window by window, how validity and fidelity evolve after drift when the rule layer is frozen. Measure what the stale rule layer costs relative to the same adaptive detector without rules.

*Why a difference-in-differences.* Fusing rules can cost detection **before** any drift, for example if fusion with fresh rules is itself slightly harmful. The post-region difference $`N - F`$ alone would then mix the cost of fusing *fresh* rules with the cost of *stale* rules. Subtracting the pre-region difference isolates the change attributable to the period after drift (Amendment 1, D-2). The post-only difference is still reported, labelled the **cost of rule authority**.

**Figure 3.2 — Schematic of the difference-in-differences (invented shape, not data)**

```mermaid
xychart-beta
    title "Schematic only: how Δ₁ is read (not results)"
    x-axis ["pre-1", "pre-2", "pre-3", "post-1", "post-2", "post-3", "post-4"]
    y-axis "MCC (schematic)" 0 --> 1
    line [0.90, 0.90, 0.90, 0.74, 0.82, 0.86, 0.88]
    line [0.89, 0.89, 0.89, 0.70, 0.72, 0.73, 0.74]
```

*Reading the schematic.* The upper line is the neural-only arm $`N`$ and the lower line is the frozen-rule hybrid $`F`$. Before the boundary the gap between them is small; this is the pre-region cost of fusion. After the boundary $`N`$ adapts and recovers while $`F`$ is held back by stale rules. $`\Delta_1`$ is the post-region gap minus the pre-region gap. **The values are invented to show the reading; they are not results.**

### P2 — Which operations recover the cost (RQ2)

*Problem.* Among the four operator groups, attribute the recovery of post-region detection (and of MCSC) to each group.

*Why Shapley over knockouts.* The groups interact. Reactivation can act only on rules that something else withdrew; addition can replace an incumbent. A single-group ablation therefore depends on which other groups are present. The Shapley value averages each group's marginal contribution over all $`2^3 = 8`$ coalitions of the other groups, using all $`2^4 = 16`$ arms. Because reactivation depends on withdrawal, Shapley credit can tilt toward withdrawal; the conjunctive claim rule (Chapter 4) guards against reading that tilt as dominance.

**Figure 3.3 — The 16 coalitions of operator groups (knockout lattice)**

```mermaid
flowchart BT
    E["∅ = F (frozen)"]
    A["{add}"]
    W["{wd}"]
    R["{re}"]
    C["{cr}"]
    AW["{add, wd}"]
    AR["{add, re}"]
    AC["{add, cr}"]
    WR["{wd, re}"]
    WC["{wd, cr}"]
    RC["{re, cr}"]
    AWR["{add, wd, re}"]
    AWC["{add, wd, cr}"]
    ARC["{add, re, cr}"]
    WRC["{wd, re, cr}"]
    ALL["{add, wd, re, cr} = M-drift"]
    E --> A & W & R & C
    A --> AW & AR & AC
    W --> AW & WR & WC
    R --> AR & WR & RC
    C --> AC & WC & RC
    AW --> AWR & AWC
    AR --> AWR & ARC
    AC --> AWC & ARC
    WR --> AWR & WRC
    WC --> AWC & WRC
    RC --> ARC & WRC
    AWR & AWC & ARC & WRC --> ALL
```

### P3 — Trigger against schedule, for a rule layer (RQ3)

*Problem.* Determine whether opening maintenance opportunities at drift-signal events gives a different post-region outcome from opening the same number of opportunities on a fixed schedule, under the same evidence rule.

*Why equivalence testing.* For model retraining, the literature mostly finds schedules at least as good as triggers (Chapter 2, §2.9). The informative question is therefore whether the two are **equivalent within a margin that matters**, not merely whether they differ. A two one-sided tests (TOST) procedure (Schuirmann, 1987) supports a positive claim of equivalence.

*Confound fixed by design.* In the primary drift-triggered arm, the drift signal is the same one that triggers neural updates. An $`M`$-drift advantage is therefore an advantage of **maintenance timed with detector updates by the supervised signal**, not of drift detection as such. Two secondary arms help interpret it. $`M`$-lag delays each $`M`$-drift opportunity by 10,000 rows; $`M`$-lf uses a label-free input-shift signal that does not trigger neural updates.

### P4 — The accuracy–transparency trajectory (RQ4)

*Problem.* Describe how each maintenance policy moves the hybrid's detection quality and its rule coverage over time, relative to the frozen arm.

*Why trajectories, not a ratio.* Coverage differences can be near zero, which makes a ratio unstable. The thesis reports the two areas between trajectories, and their joint uncertainty.

### P5 — When rule authority helps (RQ5)

*Problem.* Determine the sign and size of the maintained hybrid's difference from the neural-only detector, and how it varies with:
- rule provenance (distilled from the detector, or induced from labels);
- authority weight $`\lambda`$;
- label latency;
- detector capacity.

*Why the sign is open.* In spam filtering, frozen expert rules fused with an adaptive learner helped (Cormack & Lynam, 2007). With rules *distilled from* the detector, the rules may add little the detector does not already know, except where they are valid but unfaithful.

---

## 3.7 What counts as an answer

Each sub-problem has an answer whatever the data show. Table 3.6 lists the possible outcomes and the statement each licenses. The full pre-registered outcome-to-claim map is in Chapter 4.

**Table 3.6 — Outcomes and what they license**

| Sub-problem | Possible outcome | Statement licensed |
|---|---|---|
| P1 | $`\Delta_1 > 0`$, rejected under Holm | "Stale rule authority costs detection beyond the cost of fusion itself" |
| P1 | Not rejected | "Under these drifts, staleness did not measurably cost detection beyond the cost of fusion"; RQ2 is then reported without any recovery claim |
| P2 | H2 rejects with $`\Delta_2 > 0`$, the single-group contrast agrees, and $`\varphi_{G_{wd}}`$ is the largest | "Most of the recovery comes from withdrawing stale rules" |
| P2 | H2 rejects, but either of the other two conditions fails | "Withdrawal receives more Shapley credit than addition, but not robustly" |
| P2 | Not rejected | Attribution reported as estimated; no dominance wording |
| P3 | Equivalent | "Timing by the drift signal gave no benefit over a fixed schedule" |
| P3 | Superior / inferior | "Signal-timed maintenance outperformed a schedule" / "A schedule outperformed signal-timed maintenance" |
| P3 | Inconclusive | "The study could not distinguish the two within ±0.03 MCC" |
| P4 | Any | The estimated trajectories and their joint uncertainty |
| P5 | Interval above 0 / includes 0 / below 0 | "Maintained rule authority helped / made no detectable difference / harmed", with moderators |

**Figure 3.4 — How the thesis headline is selected (pre-registered)**

```mermaid
flowchart TD
    Q1{"H1: is the cost of<br/>staleness positive?"} -- No --> C["Pattern C:<br/>staleness not shown to cost<br/>detection beyond fusion"]
    Q1 -- Yes --> Q2{"Does maintenance recover it?<br/>(M-drift − F > 0)"}
    Q2 -- Yes --> Q3{"H5: is maintained hybrid<br/>below neural-only?"}
    Q3 -- "No (interval includes 0 or above)" --> A["Pattern A:<br/>staleness costs, maintenance recovers,<br/>no detectable loss vs neural-only"]
    Q3 -- "Yes (interval below 0)" --> B["Pattern B (cautionary):<br/>staleness costs, maintenance reduces<br/>but does not remove it"]
    Q2 -- "No" --> B2["Reported as found:<br/>staleness costs, recovery not shown"]
    A & B & B2 & C --> O["Overlays: RQ2 dominance wording, RQ3 four-way outcome,<br/>scope qualifiers (Amendment 2), 'on CIC-IDS2017 streams' if SC5 absent or disagrees"]
```

**Note on the branch "recovery not shown".** The pre-registered map in the draft protocol defines patterns A, B and C. It does not name the case "H1 positive but M-drift − F not above 0" separately. The headline in that case, "staleness costs; recovery not shown", is this chapter's reading. It is listed for the Stage-2 review so that the map is closed before the design is frozen.

---

## 3.8 Why the problem cannot be answered by simpler means

Several simpler designs suggest themselves. Each fails because of a specific confound. Table 3.7 lists them.

**Table 3.7 — Confounds and how the design removes them**

| Simpler design | Confound | How the design removes it |
|---|---|---|
| Compare a hybrid with maintained rules to a hybrid with frozen rules, each with its own training run | The neural detectors differ between runs, so differences cannot be attributed to the rules | One **shared neural trajectory** per seed, fixed before any rule-layer arm runs (Phase A / Phase B) |
| Retrain the neural model and regenerate the rules together | Rule effects and model effects are confounded | The neural trajectory is computed **without** any rule layer and read-only thereafter |
| Compare drift-triggered maintenance to a schedule with no budget cap | The triggered arm may simply do more maintenance | Same **cap** (four opportunities) and same **evidence rule** in both arms; realised counts reported |
| Measure staleness only as firing rates | Rules that fire often can be wrong; rules that rarely fire can be right | Per-rule **validity** (matured labels) and **fidelity** (current detector) |
| Remove one operator at a time | Interactions are ignored; no common baseline | All **16 coalitions**, with the empty set equal to frozen rules |
| Evaluate post-drift MCC only | Mixes the cost of fusion with the cost of staleness | **Difference-in-differences** |
| Use windows or rules as replicates | Not independent; inflates confidence | **Seed** as the inferential unit |
| Report whichever framing the results favour | Interpretation after the fact | Pre-registered **outcome-to-claim map** |
| Let the detector or scheduler see the drift boundary | Information leakage | The boundary is **evaluator-only** |

**Figure 3.5 — The causal structure the design must respect**

```mermaid
flowchart LR
    D["Drift in traffic"] --> E["Neural error rises"]
    E --> U["Neural update<br/>(shared trajectory)"]
    D --> RV["Rule validity falls"]
    U --> RF["Rule fidelity changes<br/>(detector moved)"]
    RV --> H["Hybrid decisions"]
    RF --> H
    U --> H
    M["Rule maintenance policy<br/>(the treatment)"] --> RL["Rule layer state"]
    RL --> H
    E -. "M-drift timing<br/>shares this signal" .-> M
    H --> Y["Outcomes: MCC, coverage,<br/>MCSC, validity, fidelity"]
    classDef treat fill:#fdecea,stroke:#c5221f
    class M treat
```

Holding the neural trajectory fixed cuts every path from the treatment back into the detector. The only remaining path from the maintenance policy to the outcomes runs through the rule layer.

---

## 3.9 Boundaries of the problem

### 3.9.1 Assumptions

**Table 3.8 — Assumptions on which every finding depends**

| # | Assumption | Source | If violated |
|---|---|---|---|
| A1 | Labels are complete and correct, released after a fixed delay | Amendment 2, S2 | Validity and every maintained arm are mis-specified; claims do not transfer to label-scarce or noisy-label settings |
| A2 | Drift is non-adversarial | Amendment 2, S3 | No claim about attackers adapting to the rules or detector |
| A3 | Attack prevalence is held near-constant in controlled scenarios | Amendment 2, S1 | No claim about prevalence change |
| A4 | Binary flow classification | Amendment 2, S4 | No claim about multiclass detection |
| A5 | Conjunctive rules of at most four conditions, fused convexly | Amendment 2, S4 | No claim about other rule classes or authority-sharing mechanisms |
| A6 | Logical (row) time for CIC-IDS2017 scenarios | Amendment 2, S6 | No wall-clock or deployment-time claim |
| A7 | Inference is conditional on each fixed stream | Study protocol (draft), §5.5 | Seed-level intervals describe algorithmic variability, not a population of environments |

### 3.9.2 Conditions that would narrow or kill the problem

A published or preprinted study that did any of the following would require the affected research question to be reassessed, and the reassessment to be reported rather than hidden:
- **(a)** runs frozen-rule and maintained-rule arms on a shared adaptive detector, with rule-layer quality outcomes over time (affects RQ1);
- **(b)** compares drift-triggered with budget-matched periodic *rule-layer* maintenance (affects RQ3);
- **(c)** runs combinatorial operator knockouts against a frozen-rule arm (affects RQ2);
- **(d)** empirically implements governed symbolic forgetting in intrusion detection (affects the framing).

### 3.9.3 Residual uncertainty about the gap

**Table 3.9 — Unread items that could narrow one research question**

| Item | Why unread | Could affect |
|---|---|---|
| Young & Ji (2025), CommNet | Closed access; author request sent 15 Dec 2026, no reply yet | RQ3 or RQ5 |
| pClass, GENEFIS, PANFIS full texts | Closed access | RQ2's design-novelty claim |
| CLEX (Cossu et al., 2024); Lebichot et al. (2024); Delany & Bridge (2007) | Downloads blocked | Framing of RQ3 or RQ4 |
| Web of Science Core Collection; Scopus | No institutional access | Any |

The search is re-run between mid-January and mid-February 2027, and again before submission.

---

## 3.10 Summary

**Table 3.10 — The problem at a glance**

| Element | Statement |
|---|---|
| System | Hybrid flow-level NIDS: an adaptive neural detector plus a validated rule layer sharing decision authority by convex fusion on covered rows |
| Phenomenon | Rule staleness under drift with delayed labels, measured as per-rule validity and fidelity |
| Gap | No controlled empirical evidence on five questions (RQ1–RQ5) on a shared adaptive trajectory against neural-only, frozen-rule and budget-matched periodic comparators, plus operator knockouts |
| Not claimed | Any novelty of mechanism; anything about human comprehension; robustness to attack |
| Answer form | Paired, seed-level estimands with pre-registered tests, margins, multiplicity control and an outcome-to-claim map |
| Boundaries | Assumptions A1–A7; kill conditions (a)–(d); unread items in Table 3.9 |
